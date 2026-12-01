#!/usr/bin/env python3
"""Maqueta de la PROPUESTA de primeros iconos. Uso: iconos.py salida.png"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from carpetas import COLORES, FUENTE, carpeta  # noqa: E402
from paleta import RAMPAS, TEXTO  # noqa: E402

AZUL = COLORES['Azul']
TINTA, CLARO = AZUL[0], (240, 244, 246)


def nuevo():
    im = Image.new('RGBA', (32, 32))
    return im, ImageDraw.Draw(im)


def emblema(d, tipo, c, borde):
    """Símbolo de 11x11 en la tapa, a la izquierda; con contorno para leerse en pequeño."""
    def dibuja(dx, dy, col):
        def P(*p): d.polygon([(x + dx, y + dy) for x, y in p], fill=col)
        def R(a, b, e, f): d.rectangle([a + dx, b + dy, e + dx, f + dy], fill=col)
        if tipo == 'personal':
            P((4, 19), (9, 15), (10, 15), (15, 19)); R(6, 19, 8, 24); R(11, 19, 13, 24); R(9, 19, 10, 20)
        elif tipo == 'descargas':
            R(8, 15, 11, 19); P((5, 19), (14, 19), (10, 23), (9, 23)); R(5, 25, 14, 25)
        elif tipo == 'documentos':
            P((5, 15), (11, 15), (14, 18), (14, 25), (5, 25))
            if col == c:  # renglones, solo sobre el relleno
                for y in (19, 21, 23):
                    d.line([(7 + dx, y + dy), (12 + dx, y + dy)], fill=borde)
        elif tipo == 'imagenes':
            P((4, 24), (8, 18), (11, 22), (13, 20), (16, 24)); R(12, 15, 14, 17)
        elif tipo == 'musica':
            R(8, 15, 9, 23); R(14, 15, 15, 22); R(8, 15, 15, 16); R(5, 22, 8, 24); R(11, 21, 14, 23)
        elif tipo == 'videos':
            P((6, 15), (15, 20), (6, 25))
        elif tipo == 'escritorio':
            R(4, 15, 15, 22); R(8, 23, 11, 24); R(6, 25, 13, 25)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        dibuja(dx, dy, borde)
    dibuja(0, 0, c)


def variante(tipo):
    im = carpeta(AZUL)
    d = ImageDraw.Draw(im)
    d.rectangle([3, 15, 11, 24], fill=AZUL[2])  # quita las estrellas
    emblema(d, tipo, CLARO, AZUL[0])
    return im


def abierta():
    cont, sombra, base, luz, brillo = AZUL
    im, d = nuevo()
    d.polygon([(2, 6), (3, 5), (11, 5), (14, 8), (27, 8), (28, 9), (28, 27), (2, 27)], fill=sombra, outline=cont)
    d.rectangle([6, 10, 24, 22], fill=CLARO, outline=cont)
    for y in (12, 14):
        d.line([(9, y), (20, y)], fill=RAMPAS['hielo'][0])
    d.polygon([(6, 16), (30, 16), (31, 17), (27, 27), (2, 27), (2, 26)], fill=base, outline=cont)
    d.line([(7, 17), (29, 17)], fill=brillo)
    for punto in ((19, 25), (19, 24), (20, 23), (21, 22), (22, 21), (23, 20), (24, 20), (25, 19), (26, 19), (27, 19)):
        d.point(punto, fill=brillo)
    return im


def papelera():
    g = COLORES['Gris']
    im, d = nuevo()
    d.rectangle([12, 3, 19, 6], fill=g[2], outline=g[0])
    d.polygon([(7, 10), (24, 10), (22, 29), (9, 29)], fill=g[2], outline=g[0])
    d.rectangle([5, 6, 26, 10], fill=g[3], outline=g[0])
    d.line([(6, 7), (25, 7)], fill=g[4])
    for x in (11, 15, 19):
        d.rectangle([x, 13, x + 1, 25], fill=g[1])
    return im


def terminal():
    e, a = RAMPAS['espacio'], RAMPAS['aurora']
    im, d = nuevo()
    d.rounded_rectangle([1, 4, 30, 27], 3, fill=e[0], outline=COLORES['Gris'][3])
    d.rectangle([2, 5, 29, 8], fill=COLORES['Gris'][2])
    for x, c in ((4, (224, 90, 88)), (7, (246, 202, 84)), (10, a[2])):
        d.rectangle([x, 6, x + 1, 7], fill=c)
    d.line([(6, 13), (10, 17), (6, 21)], fill=a[2], width=2)
    d.rectangle([13, 20, 21, 21], fill=a[3])
    return im


def archivos():
    c = COLORES['Ámbar']
    im, d = nuevo()
    d.rectangle([5, 2, 26, 29], fill=c[2], outline=c[0])
    d.line([(6, 3), (25, 3)], fill=c[4])
    for y in (5, 13, 21):
        d.rectangle([8, y, 23, y + 6], fill=c[3], outline=c[0])
        d.rectangle([13, y + 2, 18, y + 3], fill=c[0])
    return im


def navegador():
    o, v = RAMPAS['oceano'], RAMPAS['verde']
    im, d = nuevo()
    d.ellipse([5, 5, 26, 26], fill=o[2], outline=o[0])
    d.polygon([(9, 9), (14, 7), (17, 10), (14, 13), (15, 16), (11, 17), (8, 13)], fill=v[3])
    d.polygon([(17, 17), (22, 16), (23, 19), (19, 24), (17, 21)], fill=v[2])
    d.arc([6, 6, 25, 25], 180, 280, fill=o[4])
    # órbita inclinada: media delante y satélite
    ang = math.radians(-24)
    for i in range(0, 360, 3):
        t = math.radians(i)
        x, y = 15.5 + 15 * math.cos(t), 15.5 + 5 * math.sin(t)
        X = 15.5 + (x - 15.5) * math.cos(ang) - (y - 15.5) * math.sin(ang)
        Y = 15.5 + (x - 15.5) * math.sin(ang) + (y - 15.5) * math.cos(ang)
        if math.sin(t) > 0 or math.hypot(X - 15.5, Y - 15.5) > 11:
            d.point((round(X), round(Y)), fill=RAMPAS['cian'][2])
    d.rectangle([26, 6, 29, 9], fill=RAMPAS['ambar'][2], outline=o[0])
    return im


def ajustes():
    c = COLORES['Violeta']
    im, d = nuevo()
    pts = []
    for i in range(8):
        base = i * math.pi / 4
        for da, r in ((-0.26, 11), (-0.17, 15), (0.17, 15), (0.26, 11)):
            pts.append((15.5 + r * math.cos(base + da), 15.5 + r * math.sin(base + da)))
    d.polygon(pts, fill=c[2], outline=c[0])
    d.ellipse([8, 8, 23, 23], fill=c[3], outline=c[1])
    d.ellipse([12, 12, 19, 19], fill=(0, 0, 0, 0), outline=c[0])
    return im


def editor():
    h, n = RAMPAS['hielo'], COLORES['Naranja']
    im, d = nuevo()
    d.polygon([(5, 2), (19, 2), (25, 8), (25, 29), (5, 29)], fill=h[3], outline=TINTA)
    d.polygon([(19, 2), (19, 8), (25, 8)], fill=h[1], outline=TINTA)
    for y in (8, 12, 16, 20):
        d.line([(8, y), (16, y)], fill=h[0])
    d.polygon([(13, 24), (15, 19), (26, 8), (30, 12), (19, 23)], fill=n[2], outline=n[0])
    d.polygon([(13, 24), (15, 19), (19, 23)], fill=RAMPAS['arena'][3], outline=n[0])
    d.point((14, 23), fill=n[0])
    d.line([(17, 19), (27, 9)], fill=n[4])
    return im


def tienda():
    c = [(48, 14, 62), (128, 54, 108), (206, 82, 110), (242, 130, 124)]
    im, d = nuevo()
    d.arc([10, 3, 21, 17], 180, 360, fill=c[3], width=2)
    d.polygon([(5, 10), (26, 10), (28, 29), (3, 29)], fill=c[2], outline=c[0])
    d.line([(6, 11), (25, 11)], fill=c[3])
    # cohete
    d.polygon([(15, 13), (16, 13), (18, 17), (18, 23), (13, 23), (13, 17)], fill=CLARO)
    d.polygon([(13, 20), (10, 25), (13, 24)], fill=CLARO)
    d.polygon([(18, 20), (21, 25), (18, 24)], fill=CLARO)
    d.rectangle([15, 17, 16, 18], fill=c[1])
    d.rectangle([14, 24, 17, 26], fill=RAMPAS['ambar'][2])
    return im


CARPETAS = [('Normal', lambda: carpeta(AZUL)), ('Abierta', abierta)] + [
    (n, lambda t=t: variante(t)) for n, t in (
        ('Personal', 'personal'), ('Descargas', 'descargas'), ('Documentos', 'documentos'),
        ('Imágenes', 'imagenes'), ('Música', 'musica'), ('Vídeos', 'videos'), ('Escritorio', 'escritorio'))]
APPS = [('Papelera', papelera), ('Terminal', terminal), ('Archivos', archivos), ('Navegador', navegador),
        ('Ajustes', ajustes), ('Editor', editor), ('Tienda', tienda)]


def main(salida):
    fondo = RAMPAS['espacio'][1]
    hoja = Image.new('RGB', (1280, 800), fondo)
    d = ImageDraw.Draw(hoja)
    f, fp = ImageFont.truetype(FUENTE, 22), ImageFont.truetype(FUENTE, 16)
    for titulo, lista, y0, cols in (('CARPETAS', CARPETAS, 20, 9), ('APLICACIONES', APPS, 330, 7)):
        d.text((32, y0), titulo, font=f, fill=TEXTO)
        paso = 1216 // cols
        for i, (nombre, fn) in enumerate(lista):
            cx = 32 + i * paso + paso // 2
            grande = fn().resize((128, 128), Image.NEAREST)
            hoja.paste(grande, (cx - 64, y0 + 44), grande)
            d.text((cx, y0 + 184), nombre, font=fp, fill=TEXTO, anchor='ma')
            chico = fn()
            hoja.paste(chico.resize((64, 64), Image.NEAREST), (cx - 32, y0 + 214), chico.resize((64, 64), Image.NEAREST))
    # barra a tamaño real
    d.text((32, 646), 'A 32 px', font=f, fill=TEXTO)
    d.rectangle([0, 684, 1280, 780], fill=RAMPAS['espacio'][3])
    for i, (_, fn) in enumerate(CARPETAS + APPS):
        g = fn()
        hoja.paste(g, (40 + i * 76, 716), g)
    hoja.save(salida)


if __name__ == '__main__':
    main(sys.argv[1])
