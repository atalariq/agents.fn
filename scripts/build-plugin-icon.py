#!/usr/bin/env python3
"""Draw the plugin icon that Claude shows in a plugin list.

The icon is a card holding three instruction lines, one of them in the accent
colour. It is drawn from scratch so the repository owns the artwork and the PNG
is reproducible: run this file again and you get the same bytes.

Claude accepts a square PNG or JPEG of 512 to 2048 px under 2 MB, so the file
is 1024 px and written next to the manifests it belongs to.
"""

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / ".claude-plugin" / "icon.png"

SIZE = 1024
BACKGROUND = (0x0B, 0x0B, 0x0D)
CARD = (0xF4, 0xF4, 0xF2)
LINE = (0x0B, 0x0B, 0x0D)
ACCENT = (0xD9, 0x77, 0x06)


def cover(distance):
    """Turn a signed distance in pixels into an antialiased coverage value."""
    return min(1.0, max(0.0, 0.5 - distance))


def rounded_rect(x, y, cx, cy, half_w, half_h, radius):
    dx = abs(x - cx) - (half_w - radius)
    dy = abs(y - cy) - (half_h - radius)
    outside = math.hypot(max(dx, 0.0), max(dy, 0.0))
    inside = min(max(dx, dy), 0.0)
    return outside + inside - radius


def blend(pixel, color, alpha):
    if alpha <= 0:
        return pixel
    return tuple(
        round(base + (new - base) * alpha) for base, new in zip(pixel, color, strict=True)
    )


def render():
    half = SIZE / 2
    card_half = SIZE * 0.3125  # 640 px side
    card_radius = 140.0
    bars = [
        # centre y, half width
        (SIZE * 0.415, SIZE * 0.185),
        (SIZE * 0.500, SIZE * 0.146),
        (SIZE * 0.585, SIZE * 0.108),
    ]
    bar_half_h = 28.0
    bar_radius = 28.0
    rows = []
    for y in range(SIZE):
        py = y + 0.5
        row = bytearray()
        for x in range(SIZE):
            px = x + 0.5
            pixel = BACKGROUND
            card = cover(rounded_rect(px, py, half, half, card_half, card_half, card_radius))
            pixel = blend(pixel, CARD, card)
            for index, (cy, bar_half_w) in enumerate(bars):
                bar = cover(
                    rounded_rect(px, py, half, cy, bar_half_w, bar_half_h, bar_radius)
                )
                color = ACCENT if index == len(bars) - 1 else LINE
                pixel = blend(pixel, color, bar * card)
            row.extend(pixel)
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main():
    write_png(TARGET, render())
    print(f"icon ok: {TARGET.relative_to(ROOT)} ({TARGET.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
