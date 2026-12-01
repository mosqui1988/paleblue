#!/usr/bin/env python3
"""Maqueta de la PROPUESTA de carpetas en 8 colores. Uso: carpetas.py salida.png"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from paleta import RAMPAS, TEXTO, TENUE  # noqa: E402

FUENTE = str(Path.home() / '.local/share/fonts/neongrid/DepartureMono-Regular.otf')

# contorno, sombra, base, luz, brillo (sombras hacia violeta, luces hacia cálido)
COLORES = {
    'Azul':    [(14, 26, 66), (28, 66, 138), (40, 106, 184), (76, 156, 214), (168, 220, 240)],
    'Cian':    [(12, 40, 66), (22, 98, 132), (36, 150, 176), (92, 204, 214), (196, 244, 240)],
    'Verde':   [(14, 38, 48), (34, 88, 70), (62, 134, 76), (120, 180, 90), (210, 232, 150)],
    'Ámbar':   [(62, 36, 44), (160, 104, 46), (214, 156, 52), (246, 202, 84), (255, 238, 170)],
    'Naranja': [(58, 24, 48), (154, 66, 52), (214, 104, 52), (244, 148, 74), (255, 208, 144)],
    'Rojo':    [(48, 14, 48), (122, 34, 66), (182, 52, 70), (224, 90, 88), (255, 170, 150)],
    'Violeta': [(30, 18, 62), (78, 48, 122), (116, 76, 170), (160, 118, 208), (224, 192, 244)],
    'Gris':    [(24, 28, 52), (68, 78, 108), (104, 118, 148), (148, 164, 190), (216, 226, 238)],
}


def carpeta(c):
    cont, sombra, base, luz, brillo = c
    im = Image.new('RGBA', (32, 32))
    d = ImageDraw.Draw(im)
    # trasera con pestaña
    d.polygon([(2, 6), (3, 5), (11, 5), (14, 8), (28, 8), (29, 9), (29, 26), (2, 26)], fill=sombra, outline=cont)
    d.line([(3, 6), (11, 6)], fill=base)
    # tapa delantera
    d.polygon([(1, 12), (2, 11), (29, 11), (30, 12), (30, 26), (29, 27), (2, 27), (1, 26)], fill=base, outline=cont)
    d.line([(2, 12), (29, 12)], fill=brillo)
    d.line([(2, 13), (29, 13)], fill=luz)
    # sello: limbo de un planeta con su atmósfera, abajo a la derecha
    cx, cy, r = 31, 33, 15
    for y in range(14, 27):
        for x in range(2, 30):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if dist <= r - 1:
                im.putpixel((x, y), sombra + (255,))
            elif dist <= r:
                im.putpixel((x, y), brillo + (255,))
            elif dist <= r + 1.6 and (x + y) % 2 == 0:
                im.putpixel((x, y), luz + (255,))
    d.point([(5, 17), (9, 22)], fill=luz)  # dos estrellas
    d.line([(2, 26), (29, 26)], fill=sombra)
    return im


def main(salida):
    fondo = RAMPAS['espacio'][1]
    hoja = Image.new('RGB', (1280, 800), fondo)
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(FUENTE, 22)
    d.text((40, 28), 'CARPETAS · PROPUESTA', font=f, fill=TEXTO)
    for i, (nombre, c) in enumerate(COLORES.items()):
        x, y = 64 + (i % 4) * 304, 84 + (i // 4) * 260
        g = carpeta(c).resize((192, 192), Image.NEAREST)
        hoja.paste(g, (x, y), g)
        d.text((x + 96, y + 200), f'{i + 1} {nombre.upper()}', font=f, fill=TEXTO, anchor='ma')
    for fila, (esc, y, bg) in enumerate([(2, 624, fondo), (1, 724, RAMPAS['oceano'][2])]):
        d.rectangle([0, y - 12, 1280, y + 32 * esc + 12], fill=bg)
        d.text((40, y + 16 * esc), f'{32 * esc} px', font=f, fill=TEXTO if fila else TENUE, anchor='lm')
        for i, c in enumerate(COLORES.values()):
            g = carpeta(c).resize((32 * esc, 32 * esc), Image.NEAREST)
            hoja.paste(g, (180 + i * 130, y), g)
    hoja.save(salida)


if __name__ == '__main__':
    main(sys.argv[1])
