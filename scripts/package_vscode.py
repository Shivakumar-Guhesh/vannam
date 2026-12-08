#!/usr/bin/env python3
"""Generate the VS Code extension icon (if missing/requested) and package a local .vsix."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VSCODE_DIR = ROOT / "themes" / "vscode"
DIST_DIR = ROOT / "dist"


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
    return struct.pack("!I", len(data)) + chunk_type + data + struct.pack("!I", crc)


def _rounded_rect_alpha(
    x: float, y: float, cx: float, cy: float, hw: float, hh: float, r: float
) -> float:
    dx = max(abs(x - cx) - (hw - r), 0.0)
    dy = max(abs(y - cy) - (hh - r), 0.0)
    dist = math.hypot(dx, dy) - r
    return max(0.0, min(1.0, 0.5 - dist))


def _blend(
    dst: tuple[float, float, float, float], src: tuple[int, int, int], alpha: float
) -> tuple[float, float, float, float]:
    if alpha <= 0.0:
        return dst
    dr, dg, db, da = dst
    sr, sg, sb = src
    out_a = alpha + da * (1.0 - alpha)
    if out_a <= 0.0:
        return (0.0, 0.0, 0.0, 0.0)
    out_r = (sr * alpha + dr * da * (1.0 - alpha)) / out_a
    out_g = (sg * alpha + dg * da * (1.0 - alpha)) / out_a
    out_b = (sb * alpha + db * da * (1.0 - alpha)) / out_a
    return (out_r, out_g, out_b, out_a)


def generate_icon(out_path: Path, size: int = 256) -> None:
    dark_bg = (26, 26, 26)      # #1a1a1a
    light_bg = (248, 249, 251)  # #f8f9fb
    border_col = (58, 59, 52)   # #3a3b34
    bars = [
        ((255, 67, 132), 54.0),   # #ff4384 magenta
        ((253, 151, 31), 66.0),   # #fd971f orange
        ((166, 226, 46), 76.0),   # #a6e22e green
        ((102, 217, 239), 66.0),  # #66d9ef cyan
        ((174, 129, 255), 54.0),  # #ae81ff violet
    ]

    mid = (size - 1) / 2.0
    raw = bytearray()

    for y in range(size):
        raw.append(0)
        for x in range(size):
            # Outer rounded card
            dx = max(abs(x - mid) - (116.0 - 44.0), 0.0)
            dy = max(abs(y - mid) - (116.0 - 44.0), 0.0)
            dist = math.hypot(dx, dy) - 44.0
            card_a = max(0.0, min(1.0, 0.5 - dist))

            if card_a <= 0.0:
                raw.extend((0, 0, 0, 0))
                continue

            # Diagonal Dark / Light split
            diag = (x + y) - (size - 1)
            light_t = max(0.0, min(1.0, 0.5 + diag * 0.7071))
            bg_r = dark_bg[0] * (1.0 - light_t) + light_bg[0] * light_t
            bg_g = dark_bg[1] * (1.0 - light_t) + light_bg[1] * light_t
            bg_b = dark_bg[2] * (1.0 - light_t) + light_bg[2] * light_t
            pixel = (bg_r, bg_g, bg_b, card_a)

            # Subtle border on outer 2.5px
            if dist > -2.5:
                border_a = max(0.0, min(1.0, (dist + 2.5) / 1.5)) * card_a
                pixel = _blend(pixel, border_col, border_a)

            # Centered 5-bar Vannam palette swatch
            for idx, (col, half_h) in enumerate(bars):
                cx = 60.0 + idx * 34.0
                bar_a = _rounded_rect_alpha(float(x), float(y), cx, mid, 12.0, half_h, 12.0)
                if bar_a > 0.0:
                    pixel = _blend(pixel, col, bar_a)

            raw.extend(
                (
                    max(0, min(255, round(pixel[0]))),
                    max(0, min(255, round(pixel[1]))),
                    max(0, min(255, round(pixel[2]))),
                    max(0, min(255, round(pixel[3] * 255.0))),
                )
            )

    ihdr = struct.pack("!IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 9)
    png_bytes = b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            _png_chunk(b"IHDR", ihdr),
            _png_chunk(b"IDAT", idat),
            _png_chunk(b"IEND", b""),
        ]
    )
    out_path.write_bytes(png_bytes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Package the Vannam VS Code extension.")
    parser.add_argument(
        "--icon-only",
        action="store_true",
        help="Only regenerate themes/vscode/icon.png without running vsce.",
    )
    args = parser.parse_args(argv)

    generate_icon(VSCODE_DIR / "icon.png")
    print(f"Generated {(VSCODE_DIR / 'icon.png').relative_to(ROOT)}")
    if args.icon_only:
        return 0

    # Ensure generated theme JSONs are in sync with tokens/
    check_proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build.py"), "--check"],
        check=False,
    )
    if check_proc.returncode != 0:
        return check_proc.returncode

    # Keep extension LICENSE synced with repo LICENSE
    shutil.copyfile(ROOT / "LICENSE", VSCODE_DIR / "LICENSE")

    manifest = json.loads((VSCODE_DIR / "package.json").read_text(encoding="utf-8"))
    vsix_name = f"{manifest['name']}-{manifest['version']}.vsix"
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    out_vsix = DIST_DIR / vsix_name

    vsce_bin = shutil.which("vsce")
    cmd = (
        [vsce_bin, "package", "--out", str(out_vsix)]
        if vsce_bin
        else ["npx", "--yes", "@vscode/vsce", "package", "--out", str(out_vsix)]
    )
    proc = subprocess.run(cmd, cwd=VSCODE_DIR, check=False)
    if proc.returncode != 0:
        return proc.returncode

    print(f"Packaged {out_vsix.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
