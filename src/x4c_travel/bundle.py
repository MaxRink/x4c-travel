"""Bundle-v1 reference encoder, verifier and two-slot publisher.

This module implements ``spec/bundle-v1.md``.  It is intentionally strict and
dependency-free.  The HMAC in the envelope is a reference-kit authenticator,
not a production security design; see the spec's key-custody section.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from . import cbor

MAGIC = b"X4CT1"
SCHEMA = 1
MANIFEST_LIMIT = 16 * 1024
TRANSFER_LIMIT = 4 * 1024 * 1024
ITEM_LIMIT = 32
ASSET_LIMIT = 64
REVOCATION_LIMIT = 64
FRAME_SIZES = {(480, 800), (800, 480)}
FRAME_BYTES = 480 * 800 // 8
MAX_STRING = 256

KINDS = {
    "personal-id",
    "bc100-bound",
    "interrail-mobile",
    "event",
    "boarding",
    "rotating",
    "voucher",
    "request",
    "bonus-proof",
    "app-only",
    "itinerary",
    "book-link",
    "payer",
    "synthetic",
}
SOURCES = {"manual", "pdf", "pkpass", "image", "feed", "synthetic"}
AUTHORITIES = {"details", "issuer-only", "conditional-static", "pilot"}
SENSITIVITIES = {"public", "personal", "bearer"}
STATUSES = {"available", "unverified", "withdrawn"}
ROLES = {"details", "symbol"}
KIND_AUTHORITIES = {
    "synthetic": {"details", "conditional-static"},
    "itinerary": {"details"},
    "book-link": {"details"},
    "app-only": {"issuer-only"},
    "rotating": {"issuer-only"},
    "payer": {"issuer-only"},
    "interrail-mobile": {"issuer-only"},
    "bonus-proof": {"details", "conditional-static"},
    "voucher": {"details", "conditional-static"},
    "request": {"details", "conditional-static"},
    "boarding": {"details", "conditional-static"},
    "event": {"details", "conditional-static"},
    "personal-id": {"conditional-static", "pilot"},
    "bc100-bound": {"issuer-only", "pilot"},
}

ROOT_KEYS = {"v", "sender", "recipient", "generation", "created", "items", "assets", "revoked"}
ITEM_KEYS = {
    "id",
    "rev",
    "kind",
    "source",
    "authority",
    "sensitivity",
    "status",
    "checked",
    "start",
    "end",
    "refreshBy",
    "leg",
    "label",
    "views",
    "reviewed",
}
ASSET_KEYS = {"id", "owner", "role", "width", "height", "size", "sha256"}
REVOCATION_KEYS = {"id", "rev"}


class BundleError(ValueError):
    """A bundle is malformed, unauthenticated, or violates a v1 limit."""


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BundleError(message)


def _id(value: object, field: str) -> bytes:
    _require(isinstance(value, (bytes, bytearray)) and len(value) == 16, f"{field} must be 16 bytes")
    return bytes(value)


def _uint(value: object, field: str, *, positive: bool = False) -> int:
    _require(isinstance(value, int) and not isinstance(value, bool), f"{field} must be an integer")
    _require(0 <= value <= 0xFFFFFFFFFFFFFFFF, f"{field} out of range")
    if positive:
        _require(value > 0, f"{field} must be positive")
    return value


def _text(value: object, field: str, limit: int = MAX_STRING) -> str:
    _require(isinstance(value, str) and 0 < len(value.encode("utf-8")) <= limit, f"bad {field}")
    return value


def _time(value: object, field: str) -> int | None:
    if value is None:
        return None
    _require(isinstance(value, int) and not isinstance(value, bool), f"{field} must be an integer")
    _require(-(1 << 63) <= value <= (1 << 63) - 1, f"{field} out of signed 64-bit range")
    return value


def _required_time(value: object, field: str) -> int:
    result = _time(value, field)
    _require(result is not None, f"{field} must not be null")
    return result


@dataclass(frozen=True)
class Asset:
    """A validated asset descriptor plus its exact bytes."""

    id: bytes
    owner: bytes
    role: str
    width: int | None
    height: int | None
    data: bytes


def _asset_descriptor(asset: Asset) -> dict:
    _id(asset.id, "asset id")
    _id(asset.owner, "asset owner")
    _require(isinstance(asset.role, str) and asset.role in ROLES, "bad asset role")
    _require(isinstance(asset.data, (bytes, bytearray)), "asset data must be bytes")
    _require(len(asset.data) <= TRANSFER_LIMIT, "asset too large")
    if asset.role == "symbol":
        _require(
            isinstance(asset.width, int) and not isinstance(asset.width, bool)
            and isinstance(asset.height, int) and not isinstance(asset.height, bool)
            and (asset.width, asset.height) in FRAME_SIZES,
            "symbol must be a valid frame",
        )
        _require(len(asset.data) == FRAME_BYTES, "symbol frame must be 48000 bytes")
        _require(asset.data != b"" and any(asset.data), "symbol frame must not be blank")
    else:
        _require(asset.width is None and asset.height is None, "details asset has dimensions")
        try:
            asset.data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise BundleError("details asset is not UTF-8") from exc
    return {
        "id": asset.id,
        "owner": asset.owner,
        "role": asset.role,
        "width": asset.width,
        "height": asset.height,
        "size": len(asset.data),
        "sha256": hashlib.sha256(asset.data).digest(),
    }


def _validate_item(item: Mapping, *, asset_by_id: dict[bytes, Asset]) -> None:
    _require(isinstance(item, dict), "item must be a map")
    _require(set(item) == ITEM_KEYS, f"item keys must be exactly {sorted(ITEM_KEYS)}")
    iid = _id(item["id"], "item id")
    _uint(item["rev"], "item rev", positive=True)
    _require(item["kind"] in KINDS, f"bad kind {item['kind']}")
    _require(item["source"] in SOURCES, f"bad source {item['source']}")
    _require(item["authority"] in AUTHORITIES, f"bad authority {item['authority']}")
    _require(
        item["authority"] in KIND_AUTHORITIES[item["kind"]],
        f"authority {item['authority']} is not allowed for kind {item['kind']}",
    )
    _require(item["sensitivity"] in SENSITIVITIES, f"bad sensitivity {item['sensitivity']}")
    _require(item["status"] in STATUSES, f"bad status {item['status']}")
    _required_time(item["checked"], "checked")
    start = _time(item["start"], "start")
    end = _time(item["end"], "end")
    _time(item["refreshBy"], "refreshBy")
    if start is not None and end is not None:
        _require(start <= end, "start after end")
    if item["leg"] is not None:
        _id(item["leg"], "leg")
    _text(item["label"], "label")
    _require(isinstance(item["reviewed"], bool), "reviewed must be boolean")
    views = item["views"]
    _require(isinstance(views, list) and 1 <= len(views) <= 8, "views must be 1..8")
    _require(len({bytes(v) for v in views if isinstance(v, (bytes, bytearray))}) == len(views), "duplicate view")
    for view_id in views:
        _id(view_id, "view id")
        _require(view_id in asset_by_id, "missing asset view")
        _require(asset_by_id[view_id].owner == iid, "asset owner mismatch")
    if item["kind"] == "payer":
        raise BundleError("payer codes are rejected by bundle v1")
    symbol_views = [asset_by_id[v] for v in views if asset_by_id[v].role == "symbol"]
    if symbol_views:
        _require(item["status"] != "withdrawn", "withdrawn item cannot show a symbol")
        _require(item["reviewed"], "symbol requires reviewed=true")
        _require(item["authority"] in {"conditional-static", "pilot"}, "symbol authority is too weak")
        if item["kind"] in {"itinerary", "book-link", "app-only", "rotating", "interrail-mobile", "bonus-proof", "request"}:
            raise BundleError(f"{item['kind']} cannot carry a symbol in v1")
        if item["kind"] == "bc100-bound":
            _require(item["authority"] == "pilot", "bc100 symbol only in pilot mode")
        if item["kind"] in {"boarding", "event"}:
            _require(item["authority"] == "conditional-static", "admission symbol needs conditional-static")
        if item["kind"] in {"voucher", "synthetic"}:
            _require(item["authority"] == "conditional-static", f"{item['kind']} symbol needs conditional-static")
        allowed_sensitivity = {"personal", "bearer"}
        if item["kind"] == "synthetic":
            allowed_sensitivity.add("public")
        _require(item["sensitivity"] in allowed_sensitivity, "symbol sensitivity mismatch")


def validate_manifest(manifest: Mapping, assets: Mapping[bytes, Asset]) -> None:
    """Validate a decoded manifest and its exact asset bytes."""
    _require(isinstance(manifest, dict), "manifest must be a map")
    _require(set(manifest) == ROOT_KEYS, f"root keys must be exactly {sorted(ROOT_KEYS)}")
    _require(
        isinstance(manifest["v"], int)
        and not isinstance(manifest["v"], bool)
        and manifest["v"] == SCHEMA,
        "unsupported schema",
    )
    _id(manifest["sender"], "sender")
    _id(manifest["recipient"], "recipient")
    _uint(manifest["generation"], "generation", positive=True)
    _required_time(manifest["created"], "created")
    items = manifest["items"]
    descriptors = manifest["assets"]
    revoked = manifest["revoked"]
    _require(isinstance(items, list) and len(items) <= ITEM_LIMIT, "too many items")
    _require(isinstance(descriptors, list) and len(descriptors) <= ASSET_LIMIT, "too many assets")
    _require(isinstance(revoked, list) and len(revoked) <= REVOCATION_LIMIT, "too many revocations")

    asset_by_id: dict[bytes, Asset] = {}
    for descriptor in descriptors:
        _require(isinstance(descriptor, dict) and set(descriptor) == ASSET_KEYS, "bad asset descriptor keys")
        aid = _id(descriptor["id"], "asset id")
        _require(aid not in asset_by_id, "duplicate asset")
        _require(aid in assets, "asset missing from envelope")
        asset = assets[aid]
        _require(asset.id == aid, "asset identity mismatch")
        _require(descriptor["size"] == len(asset.data), "asset size mismatch")
        _require(descriptor["sha256"] == hashlib.sha256(asset.data).digest(), "asset digest mismatch")
        expected = _asset_descriptor(asset)
        _require(descriptor == expected, "asset descriptor mismatch")
        asset_by_id[aid] = asset

    item_ids: set[bytes] = set()
    referenced: set[bytes] = set()
    for item in items:
        try:
            _validate_item(item, asset_by_id=asset_by_id)
        except BundleError:
            raise
        except (KeyError, TypeError, ValueError, IndexError) as exc:
            raise BundleError("malformed item") from exc
        iid = item["id"]
        _require(iid not in item_ids, "duplicate item")
        item_ids.add(iid)
        referenced.update(item["views"])
    _require(referenced == set(asset_by_id), "orphan asset or missing view")

    revoked_ids: set[bytes] = set()
    for entry in revoked:
        _require(isinstance(entry, dict) and set(entry) == REVOCATION_KEYS, "bad revocation keys")
        rid = _id(entry["id"], "revocation id")
        _require(rid not in item_ids, "revoked id also present as item")
        _require(rid not in revoked_ids, "duplicate revocation")
        _uint(entry["rev"], "revocation rev", positive=True)
        revoked_ids.add(rid)


def _envelope_mac(key: bytes, manifest_bytes: bytes, asset_blob: bytes) -> bytes:
    mac = hmac.new(key, digestmod=hashlib.sha256)
    mac.update(b"X4CT1-bundle-v1\x00")
    mac.update(len(manifest_bytes).to_bytes(4, "big"))
    mac.update(manifest_bytes)
    mac.update(asset_blob)
    return mac.digest()


def build_bundle(root: Mapping, assets: list[Asset], key: bytes) -> bytes:
    """Build a signed v1 bundle from a root map and explicit asset list."""
    _require(isinstance(key, (bytes, bytearray)) and len(key) >= 16, "auth key must be at least 16 bytes")
    _require(isinstance(assets, list), "assets must be a list")
    descriptors = [_asset_descriptor(asset) for asset in assets]
    by_id = {asset.id: asset for asset in assets}
    _require(len(by_id) == len(assets), "duplicate asset id")
    manifest = dict(root)
    manifest["v"] = SCHEMA
    manifest["assets"] = descriptors
    validate_manifest(manifest, by_id)
    manifest_bytes = cbor.dumps(manifest)
    _require(len(manifest_bytes) <= MANIFEST_LIMIT, "manifest exceeds 16 KiB")
    # Keep the envelope order identical to the descriptor order.
    blob = b"".join(by_id[descriptor["id"]].data for descriptor in descriptors)
    _require(len(blob) <= TRANSFER_LIMIT, "assets exceed 4 MiB")
    tag = _envelope_mac(key, manifest_bytes, blob)
    return MAGIC + len(manifest_bytes).to_bytes(4, "big") + manifest_bytes + blob + tag


def parse_bundle(data: bytes, key: bytes) -> tuple[dict, dict[bytes, Asset]]:
    """Verify the envelope and return the manifest plus exact assets."""
    _require(isinstance(data, bytes), "bundle must be bytes")
    _require(len(data) >= len(MAGIC) + 4 + 32, "bundle too short")
    _require(data[: len(MAGIC)] == MAGIC, "bad magic")
    offset = len(MAGIC)
    manifest_len = int.from_bytes(data[offset : offset + 4], "big")
    offset += 4
    _require(0 < manifest_len <= MANIFEST_LIMIT, "bad manifest length")
    manifest_end = offset + manifest_len
    _require(manifest_end + 32 <= len(data), "truncated bundle")
    _require(len(data) - offset - 32 <= TRANSFER_LIMIT, "bundle exceeds transfer cap")
    manifest_bytes = data[offset:manifest_end]
    body = data[offset:-32]
    tag = data[-32:]
    expected = _envelope_mac(key, manifest_bytes, body[manifest_len:])
    _require(hmac.compare_digest(tag, expected), "authentication failed")
    try:
        manifest = cbor.loads(manifest_bytes)
    except cbor.CBORError as exc:
        raise BundleError(f"invalid manifest CBOR: {exc}") from exc
    _require(isinstance(manifest, dict), "manifest is not a map")
    asset_blob = body[manifest_len:]
    assets: dict[bytes, Asset] = {}
    pos = 0
    descriptors = manifest.get("assets")
    _require(isinstance(descriptors, list), "bad asset list")
    for descriptor in descriptors:
        _require(isinstance(descriptor, dict), "bad asset descriptor")
        aid = descriptor.get("id")
        _id(aid, "asset id")
        size = descriptor.get("size")
        _require(isinstance(size, int) and not isinstance(size, bool) and 0 <= size <= TRANSFER_LIMIT, "bad asset size")
        chunk = asset_blob[pos : pos + size]
        _require(len(chunk) == size, "truncated asset")
        width = descriptor.get("width")
        height = descriptor.get("height")
        role = descriptor.get("role")
        assets[aid] = Asset(aid, descriptor.get("owner"), role, width, height, chunk)
        pos += size
    _require(pos == len(asset_blob), "trailing asset bytes")
    validate_manifest(manifest, assets)
    return manifest, assets


def manifest_digest(manifest: Mapping) -> bytes:
    return hashlib.sha256(cbor.dumps(manifest)).digest()


# --- Two-slot publisher ---------------------------------------------------


@dataclass(frozen=True)
class StoreResult:
    generation: int
    slot: str
    manifest_sha256: str


class TwoSlotStore:
    """Crash-safe two-slot publication over a dictionary-backed filesystem."""

    def __init__(self, files: dict[str, bytes] | None = None, *, require_floor: bool = True):
        self.files = files if files is not None else {}
        self.require_floor = require_floor

    def initialize(self, generation: int = 0) -> None:
        _require(generation >= 0, "bad floor")
        self.files["state/floor"] = generation.to_bytes(8, "big")

    def _floor(self) -> int:
        raw = self.files.get("state/floor")
        if raw is None or len(raw) != 8:
            return -1
        return int.from_bytes(raw, "big")

    def _slot_prefix(self, slot: str) -> str:
        return f"travel-data/{slot}"

    def _read_commit(self, slot: str) -> dict | None:
        raw = self.files.get(self._slot_prefix(slot) + "/commit.cbor")
        if raw is None:
            return None
        try:
            commit = cbor.loads(raw)
        except cbor.CBORError:
            return None
        if not isinstance(commit, dict) or commit.get("v") != SCHEMA:
            return None
        return commit

    def publish(self, data: bytes, key: bytes) -> StoreResult:
        manifest, assets = parse_bundle(data, key)
        generation = manifest["generation"]
        floor = self._floor()
        _require(floor >= 0, "generation floor missing or corrupt")
        _require(generation > floor, "generation must exceed floor")
        current = self.load_best(key)
        active_slot = current[2] if current else None
        slot = "a" if active_slot != "a" else "b"
        prefix = self._slot_prefix(slot)
        for path in [p for p in self.files if p.startswith(prefix + "/")]:
            del self.files[path]
        for asset in assets.values():
            self.files[f"{prefix}/assets/{sha256_hex(asset.data)}"] = asset.data
        manifest_bytes = cbor.dumps(manifest)
        digest = sha256_hex(manifest_bytes)
        self.files[f"{prefix}/manifest.cbor"] = manifest_bytes
        commit = {"v": SCHEMA, "generation": generation, "manifest_sha256": hashlib.sha256(manifest_bytes).digest()}
        self.files[f"{prefix}/commit.cbor"] = cbor.dumps(commit)
        self.files["state/floor"] = generation.to_bytes(8, "big")
        return StoreResult(generation=generation, slot=slot, manifest_sha256=digest)

    def _load_slot(self, slot: str, key: bytes) -> tuple[dict, dict[bytes, Asset], str] | None:
        prefix = self._slot_prefix(slot)
        commit = self._read_commit(slot)
        if not commit or not isinstance(commit.get("generation"), int) or commit["generation"] <= 0:
            return None
        manifest_bytes = self.files.get(prefix + "/manifest.cbor")
        if manifest_bytes is None or hashlib.sha256(manifest_bytes).digest() != commit.get("manifest_sha256"):
            return None
        try:
            manifest = cbor.loads(manifest_bytes)
        except cbor.CBORError:
            return None
        assets: dict[bytes, Asset] = {}
        for descriptor in manifest.get("assets", []):
            if not isinstance(descriptor, dict):
                return None
            digest = descriptor.get("sha256")
            if not isinstance(digest, (bytes, bytearray)):
                return None
            blob = self.files.get(prefix + "/assets/" + bytes(digest).hex())
            if blob is None or len(blob) != descriptor.get("size") or hashlib.sha256(blob).digest() != digest:
                return None
            assets[descriptor["id"]] = Asset(
                descriptor["id"], descriptor["owner"], descriptor["role"],
                descriptor["width"], descriptor["height"], blob,
            )
        try:
            validate_manifest(manifest, assets)
        except BundleError:
            return None
        if manifest.get("generation") != commit["generation"]:
            return None
        return manifest, assets, slot

    def load_best(self, key: bytes) -> tuple[dict, dict[bytes, Asset], str] | None:
        floor = self._floor()
        if floor < 0:
            return None
        candidates = []
        for slot in ("a", "b"):
            loaded = self._load_slot(slot, key)
            if loaded and loaded[0]["generation"] >= floor:
                candidates.append(loaded)
        if not candidates:
            return None
        candidates.sort(key=lambda entry: entry[0]["generation"], reverse=True)
        return candidates[0]


# --- Fixture helper -------------------------------------------------------

SENDER = bytes.fromhex("00112233445566778899aabbccddeeff")
RECIPIENT = bytes.fromhex("ffeeddccbbaa99887766554433221100")
ITEM = bytes.fromhex("0123456789abcdeffedcba9876543210")
REVOKED = bytes.fromhex("fedcba98765432100123456789abcdef")
DETAILS = bytes.fromhex("11111111111111111111111111111111")
FRAME = bytes.fromhex("22222222222222222222222222222222")
FRAME_ALT = bytes.fromhex("33333333333333333333333333333333")


def synthetic_assets(generation: int = 1) -> tuple[dict, list[Asset]]:
    """A public, clearly fake snapshot used by tests and the starter kit."""
    text = (
        "SYNTHETIC TEST ITEM — NOT A TICKET\n"
        "This fixture exists only to exercise the reader and verifier.\n"
        "Nothing here is valid for travel, admission or payment.\n"
    ).encode("utf-8")
    frame = bytearray(FRAME_BYTES)
    frame[0:64] = b"\xff" * 64  # a visible black bar, not a readable symbol
    assets = [
        Asset(DETAILS, ITEM, "details", None, None, text),
        Asset(FRAME, ITEM, "symbol", 480, 800, bytes(frame)),
    ]
    root = {
        "v": SCHEMA,
        "sender": SENDER,
        "recipient": RECIPIENT,
        "generation": generation,
        "created": 1_766_000_000,
        "items": [
            {
                "id": ITEM,
                "rev": generation,
                "kind": "synthetic",
                "source": "synthetic",
                "authority": "conditional-static",
                "sensitivity": "public",
                "status": "available",
                "checked": 1_766_000_000,
                "start": None,
                "end": None,
                "refreshBy": None,
                "leg": None,
                "label": "SYNTHETIC test card",
                "views": [DETAILS, FRAME],
                "reviewed": True,
            }
        ],
        "revoked": [{"id": REVOKED, "rev": 1}],
    }
    return root, assets
