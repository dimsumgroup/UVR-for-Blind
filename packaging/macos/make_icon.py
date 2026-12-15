#!/usr/bin/env python3
"""Generate a clean, distinct app icon (.icns) for the UVR for Blind macOS community build.

Uses PySide6 QPainter so no external image libraries are needed, and avoids reusing the
trademarked official UVR logo.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QApplication


def render_icon(size: int) -> QImage:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)

    margin = size * 0.08
    rect = QRectF(margin, margin, size - 2 * margin, size - 2 * margin)
    radius = size * 0.22

    # High-contrast deep slate-blue gradient rounded square
    grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
    grad.setColorAt(0.0, QColor("#132A4A"))
    grad.setColorAt(1.0, QColor("#0B1628"))
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    p.fillPath(path, grad)

    # Accessible high-contrast cyan focus ring
    ring_pen = QPen(QColor("#38BDF8"), max(2.0, size * 0.032))
    p.setPen(ring_pen)
    p.drawRoundedRect(rect.adjusted(size * 0.03, size * 0.03, -size * 0.03, -size * 0.03), radius * 0.9, radius * 0.9)

    # Bold symmetric audio waveform bars (clear visual cue for audio separation)
    heights = [0.20, 0.38, 0.56, 0.34, 0.48, 0.28]
    count = len(heights)
    span = size * 0.54
    left = (size - span) / 2.0
    step = span / (count - 1)
    bar_w = max(2.0, size * 0.06)
    center_y = size * 0.50

    bar_pen = QPen(QColor("#F8FAFC"), bar_w, Qt.SolidLine, Qt.RoundCap)
    p.setPen(bar_pen)
    for i, h in enumerate(heights):
        x = left + i * step
        half = (size * h) / 2.0
        p.drawLine(QPointF(x, center_y - half), QPointF(x, center_y + half))

    p.end()
    return img


def main() -> int:
    out_icns = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("packaging/macos/app_icon.icns")
    out_icns.parent.mkdir(parents=True, exist_ok=True)
    iconset = out_icns.with_suffix(".iconset")
    iconset.mkdir(parents=True, exist_ok=True)

    _app = QApplication.instance() or QApplication([])
    sizes = [16, 32, 64, 128, 256, 512]
    for s in sizes:
        render_icon(s).save(str(iconset / f"icon_{s}x{s}.png"))
        render_icon(s * 2).save(str(iconset / f"icon_{s}x{s}@2x.png"))

    if sys.platform == "darwin":
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out_icns)], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
