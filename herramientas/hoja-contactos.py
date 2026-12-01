#!/usr/bin/env python3
"""Amanecer, mediodía, atardecer y noche en las 4 estaciones.
Uso: hoja-contactos.py salida.png lat lon zona (p. ej. Europe/Madrid)"""
import os
import sys
from datetime import datetime, timedelta, timezone
from multiprocessing import Pool
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import astro  # noqa: E402
import maqueta  # noqa: E402
from carpetas import FUENTE  # noqa: E402
from paleta import RAMPAS, TEXTO  # noqa: E402

DIAS = [('PRIMAVERA', (2027, 3, 20)), ('VERANO', (2027, 6, 21)), ('OTOÑO', (2027, 9, 23)), ('INVIERNO', (2027, 12, 21))]
MOMENTOS = ['AMANECER', 'MEDIODÍA', 'ATARDECER', 'NOCHE']


def momentos(fecha, lat, lon, zona):
    t0 = datetime(*fecha, tzinfo=zona).astimezone(timezone.utc)
    ts = [t0 + timedelta(minutes=m) for m in range(1440)]
    alt = [astro.altura_sol(t, lat, lon) for t in ts]
    arriba = [i for i, a in enumerate(alt) if a > -0.833]
    return [ts[arriba[0]], ts[max(range(1440), key=alt.__getitem__)], ts[arriba[-1]], ts[30]]


def pinta(a):
    t, lat, lon = a
    return Image.fromarray(maqueta.render(t, lat, lon)).resize((480, 300), Image.NEAREST)


def main(salida, lat, lon, nombre_zona):
    zona = ZoneInfo(nombre_zona)
    trabajos = [(t, lat, lon) for _, f in DIAS for t in momentos(f, lat, lon, zona)]
    os.nice(10)
    with Pool(8) as p:
        imgs = p.map(pinta, trabajos)
    hoja = Image.new('RGB', (170 + 4 * 488, 50 + 4 * 308), RAMPAS['espacio'][2])
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(FUENTE, 22)
    for c, m in enumerate(MOMENTOS):
        d.text((170 + c * 488 + 240, 14), m, font=f, fill=TEXTO, anchor='ma')
    for i, (im, (t, _, _)) in enumerate(zip(imgs, trabajos)):
        x, y = 170 + (i % 4) * 488, 50 + (i // 4) * 308
        hoja.paste(im, (x, y))
        d.text((x + 10, y + 8), t.astimezone(zona).strftime('%H:%M'), font=f, fill=TEXTO)
        if i % 4 == 0:
            d.text((16, y + 140), DIAS[i // 4][0], font=f, fill=TEXTO)
    hoja.save(salida)


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
