#!/usr/bin/env python3
"""Genera herramientas/tablas.py a partir de datos-fuente/astro/ (nada tecleado a mano)."""
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
js = (RAIZ / 'datos-fuente' / 'astro' / 'moonposition.js').read_text()


def filas(nombre):
    cuerpo = re.search(r'const %s = \[(.*?)\n  \]\n' % nombre, js, re.S).group(1)
    return [json.loads(f) for f in re.findall(r'\[[-\d, ]+\]', cuerpo)]


def polinomio(nombre):
    args = re.search(r'const %s = base\.horner\(\s*T,(.*?)\)\n' % nombre, js, re.S).group(1)
    out = []
    for a in filter(None, (x.strip() for x in args.split(','))):
        signo = -1 if a.startswith('-') else 1
        a = a.lstrip('-')
        m = re.fullmatch(r'D2R / (\d+)', a)
        out.append(signo / int(m.group(1)) if m else signo * float(re.fullmatch(r'([\d.]+) \* D2R', a).group(1)))
    return out


tabla = html.unescape(re.sub('<[^>]+>', '', re.findall(
    r'<pre[^>]*>(.*?)</pre>', (RAIZ / 'datos-fuente' / 'astro' / 'approx.html').read_text(), re.S)[0]))
lineas = tabla.splitlines()
planetas = {}
for i, lin in enumerate(lineas):
    m = re.match(r'(Mercury|Venus|EM Bary|Mars|Jupiter|Saturn|Uranus|Neptune)\s+(-?\d.*)', lin)
    if m and '=' not in lin:
        planetas[m.group(1)] = ([float(x) for x in m.group(2).split()], [float(x) for x in lineas[i + 1].split()])

ta, tb = filas('ta'), filas('tb')
assert len(ta) == 60 and len(tb) == 60 and len(planetas) == 8, (len(ta), len(tb), len(planetas))
polis = {k: polinomio(n) for k, n in (('L', 'l_'), ('D', 'd'), ('M', 'm'), ('Mm', 'm_'), ('F', 'f'))}
assert [len(p) for p in polis.values()] == [5, 5, 4, 5, 5], polis

(RAIZ / 'herramientas' / 'tablas.py').write_text(
    '"""GENERADO por generar-tablas.py. No editar.\n'
    'Luna: Meeus, Astronomical Algorithms cap. 47, transcrito en commenthol/astronomia\n'
    '(MIT, (c) 2013 Sonia Keys, (c) 2016 Commenthol; datos-fuente/astro/LICENSE-astronomia.txt).\n'
    'Planetas: JPL, Approximate Positions of the Planets, tabla 1 (1800-2050)."""\n'
    f'LUNA_POLI = {polis!r}\nLUNA_LR = {ta!r}\nLUNA_B = {tb!r}\nPLANETAS = {planetas!r}\n')
print('ok', len(ta), len(tb), list(planetas))

# la misma tabla para el fondo (QML)
js_out = RAIZ / 'fondo' / 'paquete' / 'org.paleblue.wallpaper' / 'contents' / 'code' / 'tablas.js'
js_out.write_text(
    '.pragma library\n// GENERADO por herramientas/generar-tablas.py. No editar.\n'
    '// Luna: Meeus cap. 47, transcrito en commenthol/astronomia (MIT, ver LICENSE-astronomia.txt).\n'
    '// Planetas: JPL, Approximate Positions of the Planets, tabla 1.\n'
    f'var LUNA_POLI = {json.dumps(polis)};\nvar LUNA_LR = {json.dumps(ta)};\n'
    f'var LUNA_B = {json.dumps(tb)};\nvar PLANETAS = {json.dumps(planetas)};\n')
print('ok', js_out.name)
