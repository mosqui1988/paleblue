#!/usr/bin/env python3
"""Mismo recorte de la escena con lienzo 960x600 (píxel 2x) y 1920x1200 (píxel 1x), a tamaño real.
Uso: comparar-resolucion.py salida.png 2027-06-21T11:00Z lat lon"""
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import maqueta  # noqa: E402
from carpetas import FUENTE  # noqa: E402
from paleta import RAMPAS, TEXTO  # noqa: E402

BASE = {n: getattr(maqueta, n) for n in ('LW', 'LH', 'CX', 'CY', 'R', 'F')}


def pinta(k, t, lat, lon):
    for n, v in BASE.items():
        setattr(maqueta, n, v * k)
    im = Image.fromarray(maqueta.render(t, lat, lon)).resize((1920, 1200), Image.NEAREST)
    return im.crop((940, 330, 1580, 930))          # península y Baleares, sin ampliar


def main(salida, cuando, lat, lon):
    t = datetime.fromisoformat(cuando)
    hoja = Image.new('RGB', (640 * 2 + 48, 660), RAMPAS['espacio'][2])
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(FUENTE, 22)
    for i, (k, nombre) in enumerate([(1, 'A · 960x600, píxel 2x (ahora)'), (2, 'B · 1920x1200, píxel 1x')]):
        x = 16 + i * 656
        hoja.paste(pinta(k, t, lat, lon), (x, 48))
        d.text((x, 14), nombre, font=f, fill=TEXTO)
    hoja.save(salida)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
