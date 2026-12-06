#!/usr/bin/env python3
"""make_comparison.py — Panel visual (comparativa.jpg) de métodos para una carpeta de data/st3lla_sr/eval/<caso>/.

Uso: .venv/bin/python scripts/copernicus/make_comparison.py data/st3lla_sr/eval/fuentecen_2023_vs_ancla2020
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ITEMS = [
    ("verdad.jpg", "VERDAD PNOA (no se usa como entrada)"),
    ("bicubic.jpg", "Sentinel-2 fecha nueva (bicúbica)"),
    ("pnoa_ancla.jpg", "PNOA ancla tal cual"),
    ("fusion_b18.jpg", "Fusión B-18 (puerta por umbral)"),
    ("fusion_b21.jpg", "FUSIÓN B-21 (puerta aprendida)"),
    ("fusion_b21_puerta_cambio.png", "Puerta B-21: blanco = P(cambio) (solo S2 + PNOA ancla)"),
]


def font(size):
    for f in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/HelveticaNeue.ttc"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def main(case_dir, box=(250, 250, 762, 762), tile=400):
    fnt = font(15)
    tiles = []
    for fn, label in ITEMS:
        path = os.path.join(case_dir, fn)
        if not os.path.exists(path):
            continue
        im = Image.open(path).convert("RGB").crop(box).resize((tile, tile), Image.LANCZOS)
        c = Image.new("RGB", (tile, tile + 30), (15, 18, 24))
        c.paste(im, (0, 30))
        ImageDraw.Draw(c).text((8, 7), label, fill=(232, 232, 232), font=fnt)
        tiles.append(c)
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    out = Image.new("RGB", (cols * (tile + 10) - 10, rows * (tile + 40) - 10), (15, 18, 24))
    for i, t in enumerate(tiles):
        out.paste(t, ((i % cols) * (tile + 10), (i // cols) * (tile + 40)))
    dst = os.path.join(case_dir, "comparativa.jpg")
    out.save(dst, quality=92)
    print(dst)


if __name__ == "__main__":
    main(sys.argv[1])
