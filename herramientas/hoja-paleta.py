#!/usr/bin/env python3
"""Hoja de la propuesta de paleta: dos momentos de la escena + muestras por rampa."""
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import maqueta  # noqa: E402
from paleta import RAMPAS, TEXTO, TENUE  # noqa: E402

FUENTE = Path.home() / '.local/share/fonts/neongrid/DepartureMono-Regular.otf'
NOMBRES = {
    'espacio': 'Espacio profundo', 'oceano': 'Océano', 'verde': 'Vegetación', 'arena': 'Secano y desierto',
    'hielo': 'Hielo y nubes', 'noche': 'Cara de noche', 'crepusculo': 'Crepúsculo', 'cian': 'Atmósfera y HUD',
    'ambar': 'Luces de ciudad',
}


def main(salida, lat, lon, t_tarde, t_noche):
    a = Image.fromarray(maqueta.render(datetime.fromisoformat(t_tarde), lat, lon))
    b = Image.fromarray(maqueta.render(datetime.fromisoformat(t_noche), lat, lon))
    fondo = RAMPAS['espacio'][1]
    W = 1920 + 48
    hoja = Image.new('RGB', (W, 600 + 380), fondo)
    hoja.paste(a, (16, 16)); hoja.paste(b, (16 + 960 + 16, 16))
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(str(FUENTE), 22); fp = ImageFont.truetype(str(FUENTE), 16)
    d.text((28, 24), 'ATARDECER', font=f, fill=TEXTO)
    d.text((28 + 976, 24), 'NOCHE', font=f, fill=TEXTO)
    y = 600 + 40
    col = 0
    for i, (k, rampa) in enumerate(RAMPAS.items()):
        x0 = 24 + (i % 3) * 640
        y0 = y + (i // 3) * 104
        d.text((x0, y0), NOMBRES[k].upper(), font=f, fill=TEXTO)
        for j, c in enumerate(rampa):
            d.rectangle([x0 + j * 112, y0 + 32, x0 + j * 112 + 104, y0 + 72], fill=c)
            d.text((x0 + j * 112, y0 + 76), '#%02X%02X%02X' % c, font=fp, fill=TENUE)
        col += 1
    hoja.save(salida)


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5])
