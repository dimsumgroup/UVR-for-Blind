#!/usr/bin/env python3
"""Generate a distinct custom macOS app icon for UVR for Blind using Pillow (no PySide6).

Respects upstream UVR's trademark notice by rendering an original high-contrast accessible
waveform emblem rather than reusing UVR's official logo.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ICON_SIZES = (16, 32, 64, 128, 256, 512, 1024)


def draw_icon(size: int = 1024) -> Image.Image:
    """Draw a high-contrast accessible waveform emblem at ``size`` x ``size``."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = int(size * 0.06)
    radius = int(size * 0.22)
    # Deep navy rounded background with high-contrast gold border
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(12, 24, 48, 255),
        outline=(255, 214, 10, 255),
        width=max(2, int(size * 0.025)),
    )

    # Outer concentric sound ring
    ring_pad = int(size * 0.16)
    draw.ellipse(
        [ring_pad, ring_pad, size - ring_pad, size - ring_pad],
        outline=(56, 189, 248, 220),
        width=max(2, int(size * 0.02)),
    )

    # Five high-contrast vertical equalizer/stem bars representing separated audio tracks
    heights = (0.28, 0.50, 0.64, 0.44, 0.24)
    colors = (
        (56, 189, 248, 255),
        (255, 255, 255, 255),
        (255, 214, 10, 255),
        (255, 255, 255, 255),
        (56, 189, 248, 255),
    )
    bar_w = int(size * 0.075)
    gap = int(size * 0.045)
    total_w = len(heights) * bar_w + (len(heights) - 1) * gap
    start_x = (size - total_w) // 2
    cy = size // 2

    for idx, (h_frac, color) in enumerate(zip(heights, colors)):
        x0 = start_x + idx * (bar_w + gap)
        x1 = x0 + bar_w
        half_h = int(size * h_frac * 0.5)
        y0 = cy - half_h
        y1 = cy + half_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=bar_w // 2, fill=color)

    return img


def build_icns(output_icns: Path) -> Path:
    output_icns = Path(output_icns)
    output_icns.parent.mkdir(parents=True, exist_ok=True)

    master = draw_icon(1024)
    png_preview = output_icns.with_suffix(".png")
    master.save(png_preview, format="PNG")

    if sys.platform != "darwin" or shutil.which("iconutil") is None:
        return png_preview

    iconset = output_icns.with_suffix(".iconset")
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir(parents=True, exist_ok=True)

    pairs = (
        (16, "icon_16x16.png"),
        (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"),
        (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"),
        (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"),
        (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"),
        (1024, "icon_512x512@2x.png"),
    )
    for px, name in pairs:
        resized = master.resize((px, px), Image.Resampling.LANCZOS)
        resized.save(iconset / name, format="PNG")

    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(output_icns)], check=True)
    shutil.rmtree(iconset, ignore_errors=True)
    return output_icns


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    target = Path(args[0]) if args else Path(__file__).resolve().parent / "uvr_for_blind.icns"
    out = build_icns(target)
    print(f"Generated icon: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
