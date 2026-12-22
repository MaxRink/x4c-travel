"""Frame rendering helpers for the X4C 480x800 / 800x480 1-bit display.

Pure-stdlib bitmap composition is separated from optional optical encoders
(``segno`` for QR and ``aztec_code_generator`` for Aztec).  The output frame
is row-major 1 bpp, MSB first, 1 = black, exactly 48,000 bytes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

WIDTH = 480
HEIGHT = 800
FRAME_BYTES = WIDTH * HEIGHT // 8


class FrameError(ValueError):
    """Invalid frame geometry or symbol matrix."""


@dataclass(frozen=True)
class RenderedSymbol:
    frame: bytes
    width: int
    height: int
    scale: int
    origin_x: int
    origin_y: int
    symbol_columns: int
    symbol_rows: int
    quiet_zone: int


def blank_frame(width: int = WIDTH, height: int = HEIGHT, *, black: bool = False) -> bytes:
    if (width, height) not in {(480, 800), (800, 480)}:
        raise FrameError("unsupported frame size")
    size = width * height // 8
    return bytes([0xFF if black else 0x00]) * size


def set_pixel(buf: bytearray, width: int, x: int, y: int, black: bool = True) -> None:
    if not (0 <= x < width) or not (0 <= y < len(buf) * 8 // width):
        raise FrameError("pixel outside frame")
    index = y * width + x
    mask = 0x80 >> (index & 7)
    if black:
        buf[index >> 3] |= mask
    else:
        buf[index >> 3] &= ~mask & 0xFF


def fill_rect(buf: bytearray, width: int, x: int, y: int, w: int, h: int, black: bool = True) -> None:
    height = len(buf) * 8 // width
    if x < 0 or y < 0 or w < 0 or h < 0 or x + w > width or y + h > height:
        raise FrameError("rectangle outside frame")
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_pixel(buf, width, xx, yy, black)


def render_matrix(
    matrix: Sequence[Sequence[int]],
    *,
    width: int = WIDTH,
    height: int = HEIGHT,
    quiet_zone: int = 4,
    min_margin: int = 8,
    top_reserved: int = 0,
    bottom_reserved: int = 0,
) -> RenderedSymbol:
    """Render a binary module matrix at the largest integer scale that fits.

    ``matrix`` uses truthy = black.  White surround comes from the blank frame;
    quiet_zone is included in the fit calculation, not drawn as a border.
    """
    if (width, height) not in {(480, 800), (800, 480)}:
        raise FrameError("unsupported frame size")
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0
    if rows == 0 or cols == 0 or any(len(row) != cols for row in matrix):
        raise FrameError("ragged or empty matrix")
    if quiet_zone < 0 or min_margin < 0:
        raise FrameError("negative margin")
    usable_w = width - 2 * min_margin
    usable_h = height - top_reserved - bottom_reserved - 2 * min_margin
    if usable_w <= 0 or usable_h <= 0:
        raise FrameError("no room for symbol")
    scale = min(usable_w // (cols + 2 * quiet_zone), usable_h // (rows + 2 * quiet_zone))
    if scale < 1:
        raise FrameError("symbol does not fit at integer scale")
    total_w = (cols + 2 * quiet_zone) * scale
    total_h = (rows + 2 * quiet_zone) * scale
    area_top = top_reserved + min_margin
    area_h = height - top_reserved - bottom_reserved - 2 * min_margin
    origin_x = (width - total_w) // 2 + quiet_zone * scale
    origin_y = area_top + (area_h - total_h) // 2 + quiet_zone * scale
    buf = bytearray(blank_frame(width, height))
    for r, row in enumerate(matrix):
        for c, value in enumerate(row):
            if value:
                fill_rect(
                    buf,
                    width,
                    origin_x + c * scale,
                    origin_y + r * scale,
                    scale,
                    scale,
                    True,
                )
    return RenderedSymbol(
        frame=bytes(buf),
        width=width,
        height=height,
        scale=scale,
        origin_x=origin_x,
        origin_y=origin_y,
        symbol_columns=cols,
        symbol_rows=rows,
        quiet_zone=quiet_zone,
    )


def frame_to_pbm(frame: bytes, width: int = WIDTH, height: int = HEIGHT) -> bytes:
    """Portable bitmap preview (PBM P4, 1 = black) for bench fixtures."""
    if len(frame) != width * height // 8 or (width, height) not in {(480, 800), (800, 480)}:
        raise FrameError("bad frame length")
    return f"P4\n{width} {height}\n".encode("ascii") + frame


def crop_frame(
    frame: bytes,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    frame_width: int = WIDTH,
    frame_height: int = HEIGHT,
) -> bytes:
    """Crop to a packed 1-bpp rectangle (used by diagnostics, not decode)."""
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > frame_width or y + h > frame_height:
        raise FrameError("crop outside frame")
    out = bytearray((w * h + 7) // 8)
    for yy in range(h):
        for xx in range(w):
            idx = (y + yy) * frame_width + (x + xx)
            if frame[idx >> 3] & (0x80 >> (idx & 7)):
                j = yy * w + xx
                out[j >> 3] |= 0x80 >> (j & 7)
    return bytes(out)


# --- Optional optical encoders -------------------------------------------


def qr_matrix(text: str | bytes, *, error: str = "m") -> list[list[int]]:
    try:
        import segno  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise FrameError("install optional 'segno' to encode QR fixtures") from exc
    qr = segno.make(text, error=error, micro=False, boost_error=False)
    return [[1 if cell else 0 for cell in row] for row in qr.matrix]


def aztec_matrix(data: str | bytes) -> list[list[int]]:
    try:
        from aztec_code_generator import AztecCode  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise FrameError("install optional 'aztec_code_generator' to encode Aztec fixtures") from exc
    az = AztecCode(data)
    # aztec_code_generator matrix uses 1 for dark modules.
    return [[1 if cell else 0 for cell in row] for row in az.matrix]
