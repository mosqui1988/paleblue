#!/usr/bin/env python3
"""Genera todo lo que el fondo lleva dentro: texturas, estrellas, naves, letras y shaders.

Uso: python3 fondo/construir.py   (necesita Pillow y numpy; solo para construir)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'herramientas'))
from paleta import RAMPAS  # noqa: E402
import astro  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
FUENTES = RAIZ / 'fondo' / 'fuentes'
CONT = RAIZ / 'fondo' / 'paquete' / 'org.paleblue.wallpaper' / 'contents'
TEX = CONT / 'texturas'
PLANA = [c for r in RAMPAS.values() for c in r]
BASE = {}
n = 0
for nombre, r in RAMPAS.items():
    BASE[nombre] = n
    n += len(r)
assert n < 128 and len(set(PLANA)) == n


def col(rampa, i):
    return tuple(RAMPAS[rampa][i]) + (255,)


def paleta_glsl():
    osc, cla = list(range(n)), list(range(n))
    for nombre, r in RAMPAS.items():
        b = BASE[nombre]
        for i in range(len(r)):
            osc[b + i] = b + max(i - 1, 0)
            cla[b + i] = b + min(i + 1, len(r) - 1)
    out = [f'const int {k.upper()} = {v};' for k, v in BASE.items()]
    out.append(f'const vec3 PAL[{n}] = vec3[{n}](' + ', '.join(
        'vec3(%d.,%d.,%d.)/255.' % c for c in PLANA) + ');')
    out.append(f'const int OSC[{n}] = int[{n}](' + ', '.join(map(str, osc)) + ');')
    out.append(f'const int CLA[{n}] = int[{n}](' + ', '.join(map(str, cla)) + ');')
    out.append(f'const bool CLARA[{n}] = bool[{n}](' + ', '.join(
        'true' if sum(c) > 300 else 'false' for c in PLANA) + ');')
    return '\n'.join(out)


def mapas():
    m = RAIZ / 'mapas'
    dia = np.asarray(Image.open(m / 'dia.png').convert('RGB'))
    idx = np.full(dia.shape[:2], 255, np.uint8)
    for i, c in enumerate(PLANA):
        idx[np.all(dia == c, axis=-1)] = i
    assert idx.max() < n, 'el mapa de día tiene colores fuera de la paleta'
    tierra = np.asarray(Image.open(m / 'tierra.png')) > 127
    a = np.stack([idx + 128 * tierra, np.asarray(Image.open(m / 'luces.png')),
                  np.asarray(Image.open(m / 'resplandor.png'))], -1).astype(np.uint8)
    Image.fromarray(a).save(TEX / 'mapa.png', optimize=True)
    rel = np.load(m / 'relieve.npy').astype(int) + 128
    alt = np.clip(np.load(m / 'altura.npy') / 32, 0, 255)
    b = np.stack([rel[..., 0], rel[..., 1], alt], -1).astype(np.uint8)
    Image.fromarray(b).save(TEX / 'relieve.png', optimize=True)


def cara(v):
    a = np.abs(v)
    if a[0] >= a[1] and a[0] >= a[2]:
        return (0 if v[0] > 0 else 1), 0
    if a[1] >= a[2]:
        return (2 if v[1] > 0 else 3), 1
    return (4 if v[2] > 0 else 5), 2


def uv_en(v, c):
    eje = c // 2
    otros = [i for i in range(3) if i != eje]
    return v[otros] / abs(v[eje])


def estrellas():
    """Yale Bright Star Catalog en una rejilla de cubo: 6 caras x 32 x 32 celdas, 16 huecos."""
    lista = []
    for lin in open(RAIZ / 'datos-fuente' / 'estrellas' / 'bsc5.dat', encoding='latin-1'):
        try:
            ra = (int(lin[75:77]) + int(lin[77:79]) / 60 + float(lin[79:83]) / 3600) * 15
            de = int(lin[84:86]) + int(lin[86:88]) / 60 + int(lin[88:90]) / 3600
            de = -de if lin[83] == '-' else de
            mag = float(lin[102:107])
        except ValueError:
            continue
        try:
            bv = float(lin[109:114])
        except ValueError:
            bv = 0.6
        lista.append((mag, bv, np.array(astro.vector(de, ra))))
    lista.sort(key=lambda e: e[0])              # las brillantes entran primero en cada celda
    celdas = [[] for _ in range(6 * 32 * 32)]
    perdidas = 0
    for mag, bv, v in lista:
        destinos = {}
        for dx in (-.003, 0, .003):             # también en las celdas vecinas que toque su cruz
            for dy in (-.003, 0, .003):
                for dz in (-.003, 0, .003):
                    w = v + (dx, dy, dz)
                    c, _ = cara(w)
                    iu, iv = np.clip(np.floor((uv_en(w, c) + 1) * 16).astype(int), 0, 31)
                    destinos[(c * 32 + iv) * 32 + iu] = c
        clase = 4 if mag <= 0.5 else 3 if mag <= 2 else 2 if mag <= 4 else 1
        color = 0 if bv < 0 else 1 if bv < 0.6 else 2 if bv < 1.2 else 3
        for celda, c in destinos.items():
            if len(celdas[celda]) >= 16:
                perdidas += 1
                continue
            u, w_ = np.round((uv_en(v, c) + 2) / 4 * 65535).astype(int)
            celdas[celda].append((u, w_, clase, color))
    tex = np.zeros((6 * 32 * 32 // 128, 128 * 32, 3), np.uint8)
    for i, cel in enumerate(celdas):
        fila, x = i // 128, (i % 128) * 32
        for k, (u, w_, clase, color) in enumerate(cel):
            tex[fila, x + k * 2] = (u >> 8, u & 255, w_ >> 8)
            tex[fila, x + k * 2 + 1] = (w_ & 255, clase, color)
    Image.fromarray(tex).save(TEX / 'estrellas.png', optimize=True)
    print('estrellas', len(lista), 'sin sitio', perdidas)


def dibujo(filas, leyenda):
    h, w = len(filas), max(map(len, filas))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for y, f in enumerate(filas):
        for x, ch in enumerate(f):
            if ch != '.':
                im.putpixel((x, y), leyenda[ch])
    return im


def naves():
    L = {'B': col('hielo', 3), 'h': col('hielo', 1), 'g': col('hielo', 0), 'o': col('espacio', 4),
         'a': col('oceano', 2), 'A': col('oceano', 3), 'y': col('ambar', 2), 'Y': col('ambar', 3),
         'r': col('crepusculo', 3), 'R': col('crepusculo', 2), 'c': col('cian', 2), 'C': col('cian', 3),
         'm': col('crepusculo', 1)}
    iss = [
        'aAaA..aAaA.......aAaA..aAaA',
        'AaAa..AaAa.......AaAa..AaAa',
        'aAaA..aAaA...h...aAaA..aAaA',
        'AaAa..AaAa..hBh..AaAa..AaAa',
        '.o......o...hBh...o......o.',
        'gggggggggggBBBBBggggggggggg',
        '.o......o..hBBBh..o......o.',
        'aAaA..aAaA..ghg..aAaA..aAaA',
        'AaAa..AaAa...g...AaAa..AaAa',
        'aAaA..aAaA.......aAaA..aAaA',
        'AaAa..AaAa.......AaAa..AaAa']
    transbordador = [
        '....hh...................',
        '....hBh..................',
        '....hBBh.................',
        '...ghBBBhhhhhhhhhhh......',
        '..ogBBBBBBBBBBBBBBBhh....',
        '..ogBBBBBBBBBBBBBBoCoBh..',
        '..oghhhhhhhhhhhhhhhhhhho.',
        '...oooBBBBBBBBhooooooo...',
        '......ohhhhhhhho.........',
        '........oooooooo.........']
    for i, llama in enumerate((['y', 'Y'], ['Y', 'y'])):
        im = Image.new('RGBA', (29, len(transbordador)), (0, 0, 0, 0))
        im.paste(dibujo(transbordador, L), (4, 0))
        for y in (4, 5, 6):
            largo = (4, 6, 4)[y - 4] - i
            for k in range(largo):
                im.putpixel((5 - k, y), L[llama[1] if k < 2 else 'r' if k > 3 else llama[0]])
        im.save(TEX / f'transbordador{i}.png')
    satelite = [
        'aAa...h...aAa',
        'AaA..hBh..AaA',
        'aAaggBBBggaAa',
        'AaA..hBh..AaA',
        'aAa...g...aAa']
    dibujo(iss, L).save(TEX / 'iss.png')
    dibujo(satelite, L).save(TEX / 'satelite0.png')
    im = dibujo(satelite, L)
    im.putpixel((6, 0), L['r'])                  # baliza que parpadea
    im.save(TEX / 'satelite1.png')

    # cometa: cabeza a la derecha, cola de iones y de polvo tramadas
    W, H = 96, 34
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
    com = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cx, cy = W - 6, 24
    for y in range(H):
        for x in range(W):
            d = cx - x
            b = bayer[y % 4, x % 4]
            if d > 0:
                ion = np.exp(-((y - (cy - d * 0.23)) / (0.8 + d * 0.035)) ** 2) * (1 - d / 90)
                polvo = np.exp(-((y - (cy - d * 0.05 - (d / 34) ** 2)) / (1.2 + d * 0.07)) ** 2) * (1 - d / 66)
                if ion > 0.15 + b * 0.8:
                    com.putpixel((x, y), L['C'] if d < 14 else L['c'] if d < 48 else col('cian', 1))
                if polvo > 0.15 + b * 0.8:
                    com.putpixel((x, y), L['Y'] if d < 10 else L['y'] if d < 30 else L['m'])
            r = np.hypot(x - cx, y - cy)
            if r < 4.2 and r > 2.2 and b < 0.6:
                com.putpixel((x, y), L['c'])
            if r <= 2.2:
                com.putpixel((x, y), L['B'] if r <= 1.2 else L['C'])
    com.save(TEX / 'cometa.png')

    # estrella fugaz: trazo en diagonal hacia abajo y a la derecha
    f = Image.new('RGBA', (26, 13), (0, 0, 0, 0))
    for k in range(26):
        f.putpixel((k, k // 2), L['B'] if k > 21 else L['h'] if k > 14 else L['g'] if k > 7 else L['o'])
    f.save(TEX / 'fugaz.png')


PLANETAS = ('Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune')
CELDA = (25, 17)                                 # una celda por planeta, centro en (12, 8)


def planetas():
    """Los planetas no van a escala: lo bastante grandes y distintos para reconocerlos."""
    W, H = CELDA
    tex = np.zeros((H, W * len(PLANETAS), 3), np.uint8)

    def pone(i, x, y, rampa, tono):
        tex[8 + y, i * W + 12 + x, 0] = BASE[rampa] + tono + 1      # 0 = transparente

    def disco(i, r, color):
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r + r * 0.8:
                    rampa, tono = color(x, y)
                    luz = -(x + y) / r                           # luz desde arriba a la izquierda
                    tono += 1 if luz > 0.75 else -1 if luz < -0.55 else 0
                    pone(i, x, y, rampa, max(0, min(tono, len(RAMPAS[rampa]) - 1)))

    # Mercurio: pequeño, gris, con cráteres
    disco(0, 3, lambda x, y: ('hielo', 0) if (x, y) in ((-1, -1), (1, 1), (2, -1), (-2, 1)) else ('hielo', 1))
    # Venus: crema, nubes en diagonal
    disco(1, 5, lambda x, y: ('ambar', 2) if (x + 2 * y) % 7 in (0, 1) else ('ambar', 3))
    # Marte: rojizo, manchas oscuras y casquete polar
    manchas = {(-3, -1), (-2, -1), (-2, 0), (-1, 0), (0, 0), (0, 1), (2, 1), (1, 2), (2, 2)}
    disco(2, 4, lambda x, y: ('hielo', 3) if y <= -3 else ('crepusculo', 1) if (x, y) in manchas else ('crepusculo', 3))
    # Júpiter: el mayor, a bandas y con la mancha roja
    bandas = {-5: 1, -4: 1, -2: 0, -1: 3, 0: 3, 2: 0, 4: 1, 5: 1}
    disco(3, 7, lambda x, y: ('crepusculo', 3) if (x, y) in ((1, 2), (2, 2), (0, 3), (1, 3), (2, 3), (3, 3)) else
          ('arena', 3) if bandas.get(y, 2) == 3 else ('arena', bandas.get(y, 2)))
    # Saturno: anillo inclinado que pasa por detrás arriba y por delante abajo
    disco(4, 5, lambda x, y: ('ambar', 1) if y in (-2, 1) else ('ambar', 2))
    ang = np.radians(-16)
    for y in range(-8, 9):
        for x in range(-12, 13):
            u = x * np.cos(ang) + y * np.sin(ang)
            v = -x * np.sin(ang) + y * np.cos(ang)
            fuera, dentro = np.hypot(u / 11.8, v / 4.2), np.hypot(u / 7.6, v / 2.2)
            if fuera <= 1 and dentro > 1 and (v > 0 or x * x + y * y > 30):
                pone(4, x, y, 'arena', 3 if fuera < 0.82 else 2)
    # Urano: turquesa liso con un anillo fino casi vertical
    disco(5, 4, lambda x, y: ('cian', 2))
    for x, y in ((2, -7), (1, -6), (1, -5), (-1, 5), (-1, 6), (-2, 7), (3, -6), (3, -5), (-3, 5), (-3, 6)):
        pone(5, x, y, 'hielo', 1)
    # Neptuno: azul, con una nube clara y una mancha oscura
    disco(6, 4, lambda x, y: ('hielo', 2) if y == -2 and -2 <= x <= 1 else
          ('oceano', 1) if (x, y) in ((0, 1), (1, 1), (2, 1)) else ('cian', 0))
    Image.fromarray(tex).save(TEX / 'planetas.png', optimize=True)


CARACTERES = ' ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚ0123456789:·-.°/%+ÀÂÃÄÇÈÊËÎÏÔÕÖÙÛÜŒ’'


def letras():
    """Departure Mono (OFL) convertida a mapa de bits: así el píxel queda exacto en cualquier pantalla."""
    ruta = Path.home() / '.local/share/fonts/pixelzen/DepartureMono-Regular.otf'
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ruta
    fuente = ImageFont.truetype(str(ruta), 11)
    cw, ch = 7, 14
    im = Image.new('RGBA', (cw * len(CARACTERES), ch * 2), (0, 0, 0, 0))
    for fila, color in enumerate((col('cian', 3), col('espacio', 0))):
        for i, c in enumerate(CARACTERES):
            m = Image.new('1', (cw, ch), 0)
            d = ImageDraw.Draw(m)
            d.fontmode = '1'
            d.text((0, 0), c, font=fuente, fill=1)
            im.paste(Image.new('RGBA', (cw, ch), color), (i * cw, fila * ch), m)
    im.save(TEX / 'letras.png')
    (CONT / 'code' / 'letras.js').write_text(
        f".pragma library\n// GENERADO por fondo/construir.py\nvar CARACTERES = '{CARACTERES}';\nvar ANCHO = {cw};\nvar ALTO = {ch};\n")


def paleta_js():
    campos = ', '.join(f'{k}: {v}' for k, v in BASE.items())
    colores = ', '.join("'#%02x%02x%02x'" % c for c in PLANA)
    (CONT / 'code' / 'paleta.js').write_text(
        f".pragma library\n// GENERADO por fondo/construir.py\nvar BASE = {{ {campos} }};\nvar COLORES = [{colores}];\n")


def shaders():
    for base in ('escena', 'brillo'):
        src = (FUENTES / f'{base}.frag.in').read_text().replace('//@PALETA@', paleta_glsl())
        (FUENTES / f'{base}.frag').write_text(src)
        # vértice propio con las MISMAS versiones y el mismo bloque: el de Qt por defecto es GLSL 100 y
        # no enlaza con un fragmento 300 es (NVIDIA lo tolera, otras controladoras no tienen por qué)
        bloque = src[src.index('layout(std140'):src.index('};', src.index('layout(std140')) + 2]
        (FUENTES / f'{base}.vert').write_text(
            '#version 440\n// GENERADO por fondo/construir.py\n'
            'layout(location = 0) in vec4 qt_Vertex;\nlayout(location = 1) in vec2 qt_MultiTexCoord0;\n'
            'layout(location = 0) out vec2 qt_TexCoord0;\n' + bloque + '\n'
            'void main() {\n    qt_TexCoord0 = qt_MultiTexCoord0;\n    gl_Position = qt_Matrix * qt_Vertex;\n}\n')
        for nombre, extra in ((f'{base}.vert', ['-b']), (f'{base}.frag', [])):
            subprocess.run(['/usr/lib/qt6/bin/qsb', '--glsl', '300 es,330', *extra, '-o',
                            str(CONT / 'shaders' / f'{nombre}.qsb'), str(FUENTES / nombre)], check=True)


if __name__ == '__main__':
    pasos = [paleta_js, shaders] if '--solo-shaders' in sys.argv else [mapas, estrellas, naves, planetas, letras, paleta_js, shaders]
    for p in pasos:
        p()
        print('ok', p.__name__)
