#!/usr/bin/env python3
"""Genera los mapas equirectangulares de PaleBlue a partir de Natural Earth (dominio público).

Salida en mapas/: dia.png (colores de la paleta), tierra.png (máscara), luces.png (0-255).
Uso: .venv/bin/python herramientas/construir-mapas.py [ancho]
"""
import sys
from pathlib import Path

import numpy as np
import shapefile
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from paleta import RAMPAS  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
RAIZ = Path(__file__).resolve().parent.parent
NE = RAIZ / 'datos-fuente' / 'ne'
SAL = RAIZ / 'mapas'
W = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
BAKED = 0  # 1 = usar el sombreado fijo del ráster; 0 = lo calcula la escena con el sol real
H = W // 2


def xy(lon, lat):
    return ((lon + 180.0) / 360.0 * W, (90.0 - lat) / 180.0 * H)


def rasterizar(shp, valor=255, base=None):
    img = base or Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    for forma in shapefile.Reader(str(shp)).shapes():
        partes = list(forma.parts) + [len(forma.points)]
        for a, b in zip(partes[:-1], partes[1:]):
            pts = [xy(*p) for p in forma.points[a:b]]
            if len(pts) > 2:
                d.polygon(pts, fill=valor)
    return img


def main():
    SAL.mkdir(exist_ok=True)
    tierra = rasterizar(NE / 'ne_10m_land' / 'ne_10m_land.shp')
    rasterizar(NE / 'ne_50m_lakes' / 'ne_50m_lakes.shp', 0, tierra)
    t = np.array(tierra) > 127

    # color de tierra: Natural Earth I reducido y llevado al color más cercano de la paleta
    ne1 = Image.open(next((NE / 'NE1_50M_SR_W').rglob('*.tif'))).convert('RGB').resize((W, H), Image.LANCZOS)
    c = np.asarray(ne1).astype(np.float32)
    # El ráster es muy pálido: se clasifica por «verdor» y el relieve elige el tono de la rampa.
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    verdor = (g - r) + 0.5 * (g - b)
    lum = c.mean(-1)
    lum_suave = np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.BoxBlur(6)), np.float32)
    paso = np.where(lum - lum_suave > 5, 1, np.where(lum - lum_suave < -5, -1, 0))
    lat = (90.0 - (np.arange(H) + 0.5) / H * 180.0)[:, None]
    agua = (b > g + 10) & (g > r + 20)  # mares interiores que la máscara cuenta como tierra (Caspio)
    hielo = ((b > r + 4) & (b >= g) & (lum > 200) & (np.abs(lat) > 50)) | (lat < -62)
    clases = [  # (condición, rampa, tono base)
        (verdor > 32, 'verde', 1),
        ((verdor > 22) & (verdor <= 32), 'verde', 2),
        ((verdor > 12) & (verdor <= 22), 'arena', 1),
        ((verdor > 3) & (verdor <= 12), 'arena', 2),
        (verdor <= 3, 'arena', 3),
    ]
    dia = np.zeros((H, W, 3), np.uint8)
    for cond, rampa, base in clases + [(hielo, 'hielo', 2)]:
        tonos = np.array(RAMPAS[rampa], np.uint8)
        idx = np.clip(base + paso * BAKED, 0, len(tonos) - 1)
        dia[cond] = tonos[idx[cond]]
    dia[agua & ~hielo] = RAMPAS['oceano'][2]

    # océano: más claro cerca de la costa
    cerca = np.array(tierra.filter(ImageFilter.MaxFilter(5))) > 127
    medio = np.array(tierra.resize((W // 8, H // 8), Image.BOX).filter(ImageFilter.MaxFilter(5))
                     .filter(ImageFilter.GaussianBlur(1.5)).resize((W, H), Image.BICUBIC)) > 30
    oc = RAMPAS['oceano']
    mar = np.empty_like(dia)
    mar[:] = oc[1]
    mar[medio] = oc[2]
    mar[cerca] = oc[3]
    dia = np.where(t[:, :, None], dia, mar)
    Image.fromarray(dia).save(SAL / 'dia.png')
    tierra.save(SAL / 'tierra.png')

    # luces: zonas urbanas + ciudades por población
    urb = rasterizar(NE / 'ne_10m_urban_areas' / 'ne_10m_urban_areas.shp', 140)
    d = ImageDraw.Draw(urb)
    r = shapefile.Reader(str(NE / 'ne_10m_populated_places_simple' / 'ne_10m_populated_places_simple.shp'))
    campos = [f[0] for f in r.fields[1:]]
    ip = campos.index('pop_max')
    for rec, sh in zip(r.records(), r.shapes()):
        pop = max(rec[ip] or 0, 0)
        x, y = xy(*sh.points[0])
        if pop < 60000:
            continue
        rad = 0.5 + (pop / 1e6) ** 0.5 * W / 4096 * 0.9
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=255 if pop > 1e6 else 230)
    urb.save(SAL / 'luces.png')
    # resplandor alrededor de las ciudades
    urb.filter(ImageFilter.GaussianBlur(W / 900)).save(SAL / 'resplandor.png')

    # alturas (ETOPO5, NOAA): normales del relieve y altura para la nieve
    h = np.fromfile(RAIZ / 'datos-fuente' / 'etopo' / 'ETOPO5.DAT', '>i2').reshape(2160, 4320)
    h = np.roll(h, 2160, axis=1).astype(np.float32)          # empieza en 180° O como los demás mapas
    h = np.asarray(Image.fromarray(h, 'F').resize((W, H), Image.BILINEAR))
    tierra_h = np.where(t, np.maximum(h, 0), 0)
    np.save(SAL / 'altura.npy', tierra_h.astype(np.int16))
    lat_r = np.radians(lat)
    dx = 2 * np.pi * 6371000 * np.maximum(np.cos(lat_r), 0.05) / W
    dy = np.pi * 6371000 / H
    EXAG = 14.0
    ge = np.gradient(tierra_h, axis=1) / dx * EXAG
    gn = -np.gradient(tierra_h, axis=0) / dy * EXAG
    nz = 1 / np.sqrt(1 + ge * ge + gn * gn)
    rel = np.stack([-ge * nz, -gn * nz], -1)
    np.save(SAL / 'relieve.npy', np.clip(rel * 127, -127, 127).astype(np.int8))
    print('mapas en', SAL, W, 'x', H)


if __name__ == '__main__':
    main()
