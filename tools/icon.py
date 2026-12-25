#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a blue branching stream network.

Drawn for this mirror; it is not a USGS logo. stac-js rejects SVG icons,
hence PNG.

    python3 tools/icon.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
img = Image.new("RGBA", (S, S), "#eef5fb")
d = ImageDraw.Draw(img)
# A main stem from the top left to the outlet at the bottom right, with
# tributaries that thin upstream (Strahler order drawn as width).
main = [(40, 40), (78, 92), (110, 120), (150, 160), (190, 196), (222, 222)]
d.line(main, fill="#0b4f8a", width=22, joint="curve")
for path, w in (([(120, 30), (118, 80), (110, 120)], 13),
                ([(220, 70), (180, 110), (150, 160)], 15),
                ([(36, 150), (90, 170), (150, 160)], 11),
                ([(200, 28), (182, 58), (180, 110)], 7),
                ([(70, 222), (120, 200), (190, 196)], 9)):
    d.line(path, fill="#2b7cc4", width=w, joint="curve")
d.ellipse([206, 206, 240, 240], fill="#0b4f8a")
out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
out.paste(img, (0, 0), mask)
OUT.parent.mkdir(parents=True, exist_ok=True)
out.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
