"""Minimal deterministic CBOR codec for the X4C travel bundle.

This is deliberately small and strict rather than general.  It implements the
subset in ``spec/bundle-v1.md``: definite-length integers, byte strings, text
strings, arrays, maps, booleans and null.  Floats, tags, indefinite lengths and
other simple values are rejected.  Map keys are emitted in the bytewise
lexicographic order required by RFC 8949 core deterministic encoding.

The module has no third-party dependencies so the offline verifier can run on a
fresh laptop or CI host.
"""

from __future__ import annotations

from typing import Any

MAX_DEPTH = 16
MAX_CONTAINER_ITEMS = 100_000
MAX_BYTES = 16 * 1024 * 1024


class CBORError(ValueError):
    """Raised when a value is not strict bundle-v1 CBOR."""


def _head(major: int, value: int) -> bytes:
    if value < 0:
        raise CBORError("negative argument to _head")
    if value < 24:
        return bytes([(major << 5) | value])
    if value <= 0xFF:
        return bytes([(major << 5) | 24, value])
    if value <= 0xFFFF:
        return bytes([(major << 5) | 25]) + value.to_bytes(2, "big")
    if value <= 0xFFFFFFFF:
        return bytes([(major << 5) | 26]) + value.to_bytes(4, "big")
    if value <= 0xFFFFFFFFFFFFFFFF:
        return bytes([(major << 5) | 27]) + value.to_bytes(8, "big")
    raise CBORError("integer out of range")


def _encode(value: Any, out: bytearray, depth: int) -> None:
    if depth > MAX_DEPTH:
        raise CBORError("nesting too deep")
    if value is False:
        out.append(0xF4)
    elif value is True:
        out.append(0xF5)
    elif value is None:
        out.append(0xF6)
    elif isinstance(value, bool):  # pragma: no cover - bool is checked above
        raise CBORError("ambiguous boolean")
    elif isinstance(value, int):
        if value >= 0:
            out.extend(_head(0, value))
        else:
            out.extend(_head(1, -1 - value))
    elif isinstance(value, bytes):
        if len(value) > MAX_BYTES:
            raise CBORError("byte string too large")
        out.extend(_head(2, len(value)))
        out.extend(value)
    elif isinstance(value, str):
        raw = value.encode("utf-8")
        if len(raw) > MAX_BYTES:
            raise CBORError("text string too large")
        out.extend(_head(3, len(raw)))
        out.extend(raw)
    elif isinstance(value, (list, tuple)):
        if len(value) > MAX_CONTAINER_ITEMS:
            raise CBORError("array too large")
        out.extend(_head(4, len(value)))
        for item in value:
            _encode(item, out, depth + 1)
    elif isinstance(value, dict):
        if len(value) > MAX_CONTAINER_ITEMS:
            raise CBORError("map too large")
        encoded = []
        for key, item in value.items():
            if not isinstance(key, (str, bytes, int)) or isinstance(key, bool):
                raise CBORError("unsupported map key type")
            key_bytes = bytearray()
            _encode(key, key_bytes, depth + 1)
            item_bytes = bytearray()
            _encode(item, item_bytes, depth + 1)
            encoded.append((bytes(key_bytes), bytes(item_bytes)))
        encoded.sort(key=lambda pair: pair[0])
        out.extend(_head(5, len(encoded)))
        for key_bytes, item_bytes in encoded:
            out.extend(key_bytes)
            out.extend(item_bytes)
    else:
        raise CBORError(f"unsupported type: {type(value).__name__}")


def dumps(value: Any) -> bytes:
    """Encode *value* as deterministic CBOR."""
    out = bytearray()
    _encode(value, out, 0)
    return bytes(out)


class _Reader:
    __slots__ = ("data", "pos")

    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def read(self, count: int) -> bytes:
        end = self.pos + count
        if end > len(self.data):
            raise CBORError("truncated CBOR")
        chunk = self.data[self.pos:end]
        self.pos = end
        return chunk

    def byte(self) -> int:
        return self.read(1)[0]

    def argument(self, info: int) -> int:
        if info < 24:
            return info
        if info == 24:
            return self.byte()
        if info == 25:
            return int.from_bytes(self.read(2), "big")
        if info == 26:
            return int.from_bytes(self.read(4), "big")
        if info == 27:
            return int.from_bytes(self.read(8), "big")
        if info == 31:
            raise CBORError("indefinite length is not allowed")
        raise CBORError(f"reserved additional information {info}")

    def item(self, depth: int) -> Any:
        if depth > MAX_DEPTH:
            raise CBORError("nesting too deep")
        initial = self.byte()
        major = initial >> 5
        info = initial & 0x1F
        if major == 7:
            if info == 20:
                return False
            if info == 21:
                return True
            if info == 22:
                return None
            raise CBORError("unsupported simple value")
        value = self.argument(info)
        if major == 0:
            return value
        if major == 1:
            return -1 - value
        if major == 2:
            if value > MAX_BYTES:
                raise CBORError("byte string too large")
            return self.read(value)
        if major == 3:
            if value > MAX_BYTES:
                raise CBORError("text string too large")
            raw = self.read(value)
            try:
                return raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise CBORError("invalid UTF-8 text") from exc
        if major == 4:
            if value > MAX_CONTAINER_ITEMS:
                raise CBORError("array too large")
            return [self.item(depth + 1) for _ in range(value)]
        if major == 5:
            if value > MAX_CONTAINER_ITEMS:
                raise CBORError("map too large")
            result = {}
            previous: bytes | None = None
            for _ in range(value):
                start = self.pos
                key = self.item(depth + 1)
                key_bytes = self.data[start:self.pos]
                if previous is not None and key_bytes <= previous:
                    raise CBORError("map keys are not in deterministic order")
                previous = key_bytes
                if not isinstance(key, (str, bytes, int)) or isinstance(key, bool):
                    raise CBORError("unsupported map key type")
                if key in result:
                    raise CBORError("duplicate map key")
                result[key] = self.item(depth + 1)
            return result
        raise CBORError(f"unsupported major type {major}")


def loads(data: bytes) -> Any:
    """Decode strict deterministic CBOR, rejecting trailing bytes."""
    if not isinstance(data, (bytes, bytearray)):
        raise CBORError("CBOR input must be bytes")
    reader = _Reader(bytes(data))
    value = reader.item(0)
    if reader.pos != len(reader.data):
        raise CBORError("trailing bytes after CBOR value")
    # Re-encoding catches non-canonical integer widths and map order.
    if dumps(value) != bytes(data):
        raise CBORError("input is not canonical CBOR")
    return value
