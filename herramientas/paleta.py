#!/usr/bin/env python3
"""Paleta PROPUESTA de PaleBlue (aprobada en maqueta).

Rampas de 4-5 tonos con el matiz girado: sombras hacia azul/violeta, luces hacia cálido.
Nunca negro ni blanco puros.
"""

RAMPAS = {
    # espacio profundo: azul marino, nunca negro
    'espacio':   [(7, 9, 24), (12, 15, 36), (20, 24, 56), (32, 36, 80), (52, 52, 108)],
    # océano de día (de profundo a costa)
    'oceano':    [(16, 40, 96), (22, 62, 132), (34, 92, 166), (60, 134, 196), (104, 180, 214)],
    # vegetación (sombra azulada -> luz amarilla)
    'verde':     [(30, 62, 64), (48, 92, 62), (84, 124, 66), (132, 154, 78)],
    # secano y desierto
    'arena':     [(112, 84, 74), (156, 116, 82), (198, 156, 102), (228, 196, 134)],
    # hielo y nubes
    'hielo':     [(132, 150, 190), (178, 196, 222), (216, 228, 240), (240, 244, 246)],
    # cara de noche: la tierra se adivina
    'noche':     [(9, 14, 38), (16, 24, 58), (28, 38, 82), (44, 54, 108)],
    # crepúsculo (de noche a sol)
    'crepusculo': [(62, 36, 92), (128, 54, 108), (206, 82, 110), (242, 130, 84), (255, 186, 110)],
    # atmósfera y HUD
    'cian':      [(28, 92, 156), (48, 150, 214), (110, 212, 246), (196, 242, 255)],
    # auroras (verde que tira a cian, nunca neón puro)
    'aurora':    [(28, 84, 82), (44, 150, 112), (96, 220, 150), (186, 255, 204)],
    # luces de ciudad
    'ambar':     [(150, 82, 40), (226, 140, 52), (255, 198, 96), (255, 238, 176)],
}

# texto de interfaz
TEXTO = (228, 238, 252)
TENUE = (150, 166, 204)


def todos():
    out = []
    for r in RAMPAS.values():
        out += r
    return out


if __name__ == '__main__':
    print(len(todos()), 'colores')
