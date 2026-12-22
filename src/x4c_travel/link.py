"""Provisional link-v1 framing and an in-memory transfer peer.

This is a host-side protocol model, not a BLE implementation.  It deliberately
does not perform cryptography: the production design must use LE Secure
Connections plus a reviewed application layer.  The fake peer exists to prove
offset, resume, digest and commit behaviour before any radio code is added.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Mapping

from . import bundle, cbor

SERVICE_UUID = "7d3a0001-6f2a-4d5f-8a6b-1c2d3e4f5a6b"
RX_UUID = "7d3a0002-6f2a-4d5f-8a6b-1c2d3e4f5a6b"
TX_UUID = "7d3a0003-6f2a-4d5f-8a6b-1c2d3e4f5a6b"
STATUS_UUID = "7d3a0004-6f2a-4d5f-8a6b-1c2d3e4f5a6b"

HELLO = 0x01
PLAN = 0x02
STATUS = 0x03
BEGIN = 0x04
DATA = 0x05
ACK = 0x06
VERIFY = 0x07
COMMIT = 0x08
ABORT = 0x09
REVOKE = 0x0A

MAX_RECORD = 4096
MAX_FRAGMENT = 512
SEQUENCE_MOD = 1 << 16


class LinkError(ValueError):
    """A frame, record or transfer violates link v1."""


def max_fragment(mtu: int) -> int:
    """Opaque bytes per ATT value after the 2-byte sequence header."""
    if mtu < 5:
        raise LinkError("ATT MTU too small")
    return min(mtu - 3, MAX_FRAGMENT) - 2


def encode_segment(sequence: int, fragment: bytes, mtu: int = 23) -> bytes:
    if not 0 <= sequence < SEQUENCE_MOD:
        raise LinkError("sequence out of range")
    limit = max_fragment(mtu)
    if len(fragment) > limit:
        raise LinkError("fragment exceeds MTU")
    return sequence.to_bytes(2, "big") + fragment


class SegmentReassembler:
    def __init__(self) -> None:
        self.expected = 0
        self.buffer = bytearray()
        self.closed = False

    def feed(self, segment: bytes, mtu: int = 23) -> bytes:
        if self.closed:
            raise LinkError("session closed")
        if len(segment) < 2 or len(segment) - 2 > max_fragment(mtu):
            raise LinkError("bad segment length")
        seq = int.from_bytes(segment[:2], "big")
        if seq != self.expected:
            raise LinkError("sequence gap or duplicate")
        self.buffer.extend(segment[2:])
        self.expected = (self.expected + 1) % SEQUENCE_MOD
        if self.expected == 0:
            self.closed = True
        return bytes(self.buffer)


def encode_record(record_type: int, body: bytes) -> bytes:
    if not 0 <= record_type <= 0xFF:
        raise LinkError("bad record type")
    if len(body) > MAX_RECORD:
        raise LinkError("record too long")
    return bytes([record_type]) + len(body).to_bytes(2, "big") + body


class RecordDecoder:
    def __init__(self) -> None:
        self.buffer = bytearray()

    def feed(self, data: bytes) -> list[tuple[int, bytes]]:
        self.buffer.extend(data)
        out: list[tuple[int, bytes]] = []
        while len(self.buffer) >= 3:
            body_len = int.from_bytes(self.buffer[1:3], "big")
            if body_len > MAX_RECORD:
                raise LinkError("record too long")
            if len(self.buffer) < 3 + body_len:
                break
            record_type = self.buffer[0]
            body = bytes(self.buffer[3 : 3 + body_len])
            del self.buffer[: 3 + body_len]
            out.append((record_type, body))
        return out


def encode_message(record_type: int, body: Mapping) -> bytes:
    return encode_record(record_type, cbor.dumps(body))


def decode_message(record_type: int, body: bytes) -> dict:
    try:
        value = cbor.loads(body)
    except cbor.CBORError as exc:
        raise LinkError(f"bad CBOR body: {exc}") from exc
    if not isinstance(value, dict):
        raise LinkError("message body is not a map")
    return value


def digest(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


@dataclass
class SenderTransfer:
    bundle_bytes: bytes
    key: bytes
    mtu: int = 23
    chunk_size: int = 15
    manifest: dict | None = None
    assets: dict[bytes, bundle.Asset] | None = None
    state: str = "hello"
    need: list[bytes] = field(default_factory=list)
    current: bytes | None = None
    offset: int = 0
    messages: int = 0
    committed_generation: int | None = None

    def __post_init__(self) -> None:
        self.manifest, self.assets = bundle.parse_bundle(self.bundle_bytes, self.key)
        self.manifest_bytes = cbor.dumps(self.manifest)
        self.manifest_digest = digest(self.manifest_bytes)
        if self.chunk_size < 1:
            raise LinkError("bad chunk size")

    def hello_body(self) -> dict:
        return {
            "v": 1,
            "writer": self.manifest["sender"],
            "reader": self.manifest["recipient"],
            "generation": self.manifest["generation"],
            "manifest": self.manifest_digest,
            "free": bundle.TRANSFER_LIMIT,
            "max_record": MAX_RECORD,
            "objects": [
                {"digest": descriptor["sha256"], "size": descriptor["size"]}
                for descriptor in self.manifest["assets"]
            ],
        }

    def begin_body(self, object_digest: bytes) -> dict:
        descriptor = next(d for d in self.manifest["assets"] if d["sha256"] == object_digest)
        return {"object": object_digest, "size": descriptor["size"], "offset": 0}

    def data_body(self) -> dict | None:
        if self.current is None:
            return None
        descriptor = next(d for d in self.manifest["assets"] if d["sha256"] == self.current)
        raw = self.assets[descriptor["id"]].data
        if self.offset >= len(raw):
            return None
        chunk = raw[self.offset : self.offset + self.chunk_size]
        body = {"object": self.current, "offset": self.offset, "bytes": chunk}
        self.offset += len(chunk)
        return body

    def verify_body(self) -> dict:
        return {
            "manifest": self.manifest_bytes,
            "assets": [descriptor["sha256"] for descriptor in self.manifest["assets"]],
        }

    def commit_body(self) -> dict:
        return {"generation": self.manifest["generation"], "manifest": self.manifest_digest}


class FakeReceiver:
    """In-memory receiver backed by TwoSlotStore; no authentication."""

    def __init__(self, store: bundle.TwoSlotStore, key: bytes):
        self.store = store
        self.key = key
        self.pending: dict | None = None
        self.expected: dict[bytes, int] = {}
        self.staged: dict[bytes, bytearray] = {}
        self.offsets: dict[bytes, int] = {}
        self.manifest_bytes: bytes | None = None
        self.manifest_digest: bytes | None = None
        self.committed: int | None = None

    def handle(self, record_type: int, body: Mapping) -> dict:
        if record_type == HELLO:
            self.pending = dict(body)
            current = self.store.load_best(self.key)
            current_gen = current[0]["generation"] if current else 0
            current_digest = digest(cbor.dumps(current[0])) if current else None
            self.manifest_bytes = None
            self.manifest_digest = body["manifest"]
            self.expected = {item["digest"]: item["size"] for item in body["objects"]}
            if current_gen == body["generation"] and current_digest == body["manifest"]:
                return {"accept": True, "need": [], "status": {"generation": current_gen, "manifest": current_digest}}
            return {
                "accept": True,
                "need": list(self.expected),
                "status": {"generation": current_gen, "manifest": current_digest},
            }
        if record_type == BEGIN:
            object_digest = body["object"]
            if object_digest not in self.expected or body.get("size") != self.expected[object_digest]:
                raise LinkError("unknown or wrong-sized object")
            self.staged[object_digest] = bytearray()
            self.offsets[object_digest] = 0
            return {"object": object_digest, "durable": 0}
        if record_type == DATA:
            object_digest = body["object"]
            if object_digest not in self.expected:
                raise LinkError("data for unknown object")
            offset = body["offset"]
            if offset != len(self.staged[object_digest]):
                raise LinkError("non-contiguous data")
            chunk = body["bytes"]
            if len(chunk) + offset > self.expected[object_digest]:
                raise LinkError("object overflow")
            self.staged[object_digest].extend(chunk)
            self.offsets[object_digest] = len(self.staged[object_digest])
            return {"object": object_digest, "durable": self.offsets[object_digest]}
        if record_type == VERIFY:
            manifest_bytes = body["manifest"]
            if not isinstance(manifest_bytes, bytes) or digest(manifest_bytes) != self.manifest_digest:
                raise LinkError("manifest digest mismatch")
            self.manifest_bytes = manifest_bytes
            # Stage buffers are keyed by digest, so compare actual bytes by digest.
            for object_digest, expected_size in self.expected.items():
                raw = bytes(self.staged.get(object_digest, b""))
                if len(raw) != expected_size or digest(raw) != object_digest:
                    raise LinkError("asset verification failed")
            return {"ok": True}
        if record_type == COMMIT:
            if self.manifest_bytes is None:
                raise LinkError("commit before verify")
            manifest = cbor.loads(self.manifest_bytes)
            assets = []
            for descriptor in manifest["assets"]:
                raw = bytes(self.staged[descriptor["sha256"]])
                assets.append(
                    bundle.Asset(
                        descriptor["id"],
                        descriptor["owner"],
                        descriptor["role"],
                        descriptor["width"],
                        descriptor["height"],
                        raw,
                    )
                )
            root = {k: v for k, v in manifest.items() if k != "assets"}
            envelope = bundle.build_bundle(root, assets, self.key)
            result = self.store.publish(envelope, self.key)
            self.committed = result.generation
            return {"generation": result.generation, "manifest": result.manifest_sha256}
        raise LinkError(f"unexpected record type {record_type}")


class FakeTransfer:
    """Drive a sender/receiver pair with a bounded number of messages."""

    def __init__(self, sender: SenderTransfer, receiver: FakeReceiver):
        self.sender = sender
        self.receiver = receiver
        self.phase = "hello"
        self.current_object: bytes | None = None
        self.error: str | None = None

    def run(self, steps: int = 10_000) -> str:
        for _ in range(steps):
            try:
                if self.phase == "hello":
                    self.receiver.handle(HELLO, self.sender.hello_body())
                    current = self.receiver.store.load_best(self.sender.key)
                    current_digest = digest(cbor.dumps(current[0])) if current else None
                    if current and current[0]["generation"] == self.sender.manifest["generation"] and current_digest == self.sender.manifest_digest:
                        self.phase = "done"
                        return "unchanged"
                    self.sender.need = list(self.receiver.expected)
                    self.phase = "begin"
                elif self.phase == "begin":
                    if not self.sender.need:
                        self.phase = "verify"
                        continue
                    self.current_object = self.sender.need.pop(0)
                    self.sender.current = self.current_object
                    self.sender.offset = 0
                    self.receiver.handle(BEGIN, self.sender.begin_body(self.current_object))
                    self.phase = "data"
                elif self.phase == "data":
                    body = self.sender.data_body()
                    if body is None:
                        self.phase = "begin"
                        continue
                    self.receiver.handle(DATA, body)
                elif self.phase == "verify":
                    self.receiver.handle(VERIFY, self.sender.verify_body())
                    self.phase = "commit"
                elif self.phase == "commit":
                    result = self.receiver.handle(COMMIT, self.sender.commit_body())
                    self.sender.committed_generation = result["generation"]
                    self.phase = "done"
                    return "committed"
                elif self.phase == "done":
                    return "done"
            except LinkError as exc:
                self.error = str(exc)
                self.phase = "failed"
                return "failed"
        return "paused"
