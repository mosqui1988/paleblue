#!/usr/bin/env python3
"""Paleta de interfaz de PaleBlue: los papeles de color que usan los generadores
(ventanas, Plasma, cursor) sacados de las rampas de la escena (herramientas/paleta.py).
Uso: python3 tema/paleta.py   -> contraste de cada texto sobre cada fondo"""
import importlib.util
import os

# la paleta de la escena se llama igual (paleta.py): se carga con otro nombre
_ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'herramientas', 'paleta.py')
_spec = importlib.util.spec_from_file_location('paleta_escena', _ruta)
_esc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_esc)
RAMPAS, TENUE, TEXTO = _esc.RAMPAS, _esc.TENUE, _esc.TEXTO

R = RAMPAS
PAL = {
    # superficies: el azul marino del espacio, nunca negro
    'fondo':   R['espacio'][1],
    'panel':   R['espacio'][2],
    'boton':   R['espacio'][3],
    'alterno': (16, 19, 46),
    'texto':   TEXTO,
    'tenue':   TENUE,
    # acentos: cian de la atmósfera (principal) y naranja del atardecer (atención)
    'cian':    R['cian'][2],
    'magenta': R['crepusculo'][3],
    'verde':   R['aurora'][2],
    'ambar':   R['ambar'][2],
    'rojo':    R['crepusculo'][2],
    'violeta': R['hielo'][0],          # estructura / inactivo
    'violeta_claro': R['hielo'][1],
    'magenta_t': R['crepusculo'][4],
    'rojo_t':  (255, 134, 146),
    'sel':     R['oceano'][1],
}


def _lin(c):
    c /= 255
    return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4


def lum(rgb):
    r, g, b = (_lin(v) for v in rgb)
    return .2126 * r + .7152 * g + .0722 * b


def contraste(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


if __name__ == '__main__':
    for t in ('texto', 'tenue', 'cian', 'magenta_t', 'verde', 'ambar', 'rojo_t', 'violeta_claro'):
        print(f'{t:14}' + ''.join(f"{contraste(PAL[t], PAL[f]):7.1f}" for f in ('fondo', 'panel', 'boton')))
    print('texto sobre selección', round(contraste(PAL['texto'], PAL['sel']), 1))
