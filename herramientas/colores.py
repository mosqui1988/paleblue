#!/usr/bin/env python3
"""Genera los esquemas de color PaleBlue (oscuro y claro) y comprueba que se leen.

Uso: python3 herramientas/colores.py
"""
import sys
from pathlib import Path

from paleta import RAMPAS, TENUE, TEXTO

RAIZ = Path(__file__).resolve().parent.parent
P = RAMPAS
E, O, H, C = P['espacio'], P['oceano'], P['hielo'], P['cian']

# fondos y letras de cada variante
OSCURO = dict(
    nombre='PaleBlue', titulo='PaleBlue oscuro',
    Window=(E[2], E[1]), View=(E[1], (16, 19, 46)), Button=(E[3], E[2]), Header=(E[2], E[1]),
    Tooltip=(E[0], E[1]), Complementary=(E[1], E[0]),
    texto=TEXTO, tenue=TENUE, activo=P['ambar'][2], enlace=C[2], visitado=(190, 170, 255),
    mal=(255, 134, 146), regular=P['ambar'][2], bien=P['aurora'][2], foco=C[2], pasar=C[1],
    seleccion=(O[2], O[1]), selTexto=H[3],
    barra=(E[1], E[2]), barraLetra=(TEXTO, TENUE))
CLARO = dict(
    nombre='PaleBlueClaro', titulo='PaleBlue claro',
    Window=(H[2], (206, 220, 236)), View=(H[3], (230, 237, 244)), Button=((228, 236, 245), H[2]),
    Header=(H[2], (206, 220, 236)), Tooltip=(H[3], H[2]), Complementary=(E[2], E[1]),
    texto=E[2], tenue=E[4], activo=(128, 54, 108), enlace=O[2], visitado=(96, 52, 140),
    mal=(168, 36, 66), regular=(140, 74, 24), bien=(24, 104, 78), foco=O[2], pasar=C[1],
    seleccion=(O[2], O[1]), selTexto=H[3],
    barra=(H[2], H[1]), barraLetra=(E[2], E[3]))

PAPELES = ('ForegroundActive', 'ForegroundInactive', 'ForegroundLink', 'ForegroundNegative',
           'ForegroundNeutral', 'ForegroundNormal', 'ForegroundPositive', 'ForegroundVisited')


def rgb(c):
    return ','.join(map(str, c))


def contraste(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def letras(v, grupo):
    if grupo == 'Complementary':          # zonas oscuras también en el tema claro
        v = OSCURO
    return dict(zip(PAPELES, (v['activo'], v['tenue'], v['enlace'], v['mal'], v['regular'],
                              v['texto'], v['bien'], v['visitado'])))


def esquema(v):
    oscuro = v['nombre'] == 'PaleBlue'
    s = ['[ColorEffects:Disabled]', f"Color={rgb(v['Window'][0])}", 'ColorAmount=0', 'ColorEffect=0',
         'ContrastAmount=0.65', 'ContrastEffect=1', 'IntensityAmount=0.1', 'IntensityEffect=2', '',
         '[ColorEffects:Inactive]', 'ChangeSelectionColor=true', f"Color={rgb(v['tenue'])}",
         'ColorAmount=0.025', 'ColorEffect=2', 'ContrastAmount=0.1', 'ContrastEffect=2', 'Enable=false',
         'IntensityAmount=0', 'IntensityEffect=0', '']
    peor = []
    for g in ('View', 'Window', 'Button', 'Header', 'Tooltip', 'Complementary', 'Selection'):
        if g == 'Selection':
            fondo, alt = v['seleccion']
            t = {k: v['selTexto'] for k in PAPELES}
            t.update(ForegroundNegative=(255, 214, 220), ForegroundNeutral=P['ambar'][3],
                     ForegroundPositive=P['aurora'][3])
        else:
            fondo, alt = v[g]
            t = letras(v, g)
        peor += [(round(contraste(c, f), 2), g, k) for k, c in t.items() for f in (fondo, alt)]
        s += [f'[Colors:{g}]', f'BackgroundAlternate={rgb(alt)}', f'BackgroundNormal={rgb(fondo)}',
              f"DecorationFocus={rgb(v['foco'])}", f"DecorationHover={rgb(v['pasar'])}"]
        s += [f'{k}={rgb(t[k])}' for k in PAPELES] + ['']
    a, i = v['barra']
    ta, ti = v['barraLetra']
    s += ['[General]', f"ColorScheme={v['nombre']}", f"Name={v['titulo']}", 'shadeSortColumn=true', '',
          '[KDE]', f"contrast={4 if oscuro else 7}", '',
          '[WM]', f'activeBackground={rgb(a)}', f"activeBlend={rgb(v['foco'])}", f'activeForeground={rgb(ta)}',
          f'inactiveBackground={rgb(i)}', f"inactiveBlend={rgb(v['tenue'])}", f'inactiveForeground={rgb(ti)}']
    return '\n'.join(s) + '\n', sorted(peor)[:4]


if __name__ == '__main__':
    flojos = 0
    for v in (OSCURO, CLARO):
        texto, peor = esquema(v)
        (RAIZ / 'tema' / 'colores' / f"{v['nombre']}.colors").write_text(texto)
        print(v['nombre'], 'contraste más bajo:', peor)
        flojos += peor[0][0] < 4.5


# ---------------------------------------------------------------- terminal y editor
def ansi():
    """16 colores de terminal sacados de las rampas (normal, intenso)."""
    return [  # negro, rojo, verde, amarillo, azul, magenta, cian, blanco
        (E[2], E[4]), (P['crepusculo'][2], (255, 134, 146)), (P['aurora'][1], P['aurora'][2]),
        (P['ambar'][1], P['ambar'][2]), (O[3], O[4]), ((150, 110, 200), (190, 170, 255)),
        (C[1], C[2]), (H[1], H[3])]


def konsole():
    s = ['[General]', 'Description=PaleBlue', 'Opacity=0.96', 'Blur=true', '',
         f'[Background]\nColor={rgb(E[1])}', f'[BackgroundIntense]\nColor={rgb(E[2])}',
         f'[BackgroundFaint]\nColor={rgb(E[1])}',
         f'[Foreground]\nColor={rgb(TEXTO)}', f'[ForegroundIntense]\nColor={rgb(H[3])}',
         f'[ForegroundFaint]\nColor={rgb(TENUE)}']
    for i, (n, b) in enumerate(ansi()):
        s += [f'[Color{i}]\nColor={rgb(n)}', f'[Color{i}Intense]\nColor={rgb(b)}', f'[Color{i}Faint]\nColor={rgb(n)}']
    return '\n'.join(s) + '\n'


PERFIL = '''[Appearance]
ColorScheme=PaleBlue
Font=Departure Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1

[Cursor Options]
CursorShape=0

[General]
Name=PaleBlue
Parent=FALLBACK/

[Scrolling]
ScrollBarPosition=2
'''


def editor():
    """Tema de KSyntaxHighlighting (Kate, KWrite, KDevelop)."""
    import json
    h = lambda c: '#%02x%02x%02x' % tuple(c)
    A, CR, AU = P['ambar'], P['crepusculo'], P['aurora']
    estilo = lambda c, **k: dict({'text-color': h(c)}, **k)
    t = {
        'metadata': {'name': 'PaleBlue', 'revision': 1, 'license': 'MIT', 'author': 'PaleBlue'},
        'text-styles': {
            'Normal': estilo(TEXTO), 'Keyword': estilo(C[2], bold=True), 'Function': estilo(O[4]),
            'Variable': estilo(H[1]), 'ControlFlow': estilo(C[2], bold=True), 'Operator': estilo(H[2]),
            'BuiltIn': estilo(C[3]), 'Extension': estilo(O[4]), 'Preprocessor': estilo(CR[3]),
            'Attribute': estilo(A[2]), 'Char': estilo(A[3]), 'SpecialChar': estilo(CR[4]),
            'String': estilo(A[2]), 'VerbatimString': estilo(A[2]), 'SpecialString': estilo(CR[4]),
            'Import': estilo(AU[2]), 'DataType': estilo(AU[2]), 'DecVal': estilo(CR[4]),
            'BaseN': estilo(CR[4]), 'Float': estilo(CR[4]), 'Constant': estilo(CR[4], bold=True),
            'Comment': estilo(TENUE, italic=True), 'Documentation': estilo(TENUE),
            'Annotation': estilo(AU[2]), 'CommentVar': estilo(C[2]), 'RegionMarker': estilo(C[1]),
            'Information': estilo(A[2]), 'Warning': estilo(CR[3]), 'Alert': estilo((255, 134, 146), bold=True),
            'Error': estilo((255, 134, 146), underline=True), 'Others': estilo(AU[2])},
        'editor-colors': {
            'BackgroundColor': h(E[1]), 'CodeFolding': h(E[3]), 'BracketMatching': h(E[4]),
            'CurrentLine': h(E[2]), 'IconBorder': h(E[1]), 'IndentationLine': h(E[3]),
            'LineNumbers': h(E[4]), 'CurrentLineNumber': h(C[2]), 'MarkBookmark': h(O[1]),
            'MarkBreakpointActive': h(CR[2]), 'MarkBreakpointReached': h(A[1]), 'MarkBreakpointDisabled': h(E[4]),
            'MarkExecution': h(AU[1]), 'MarkWarning': h(A[1]), 'MarkError': h(CR[2]),
            'ModifiedLines': h(A[1]), 'ReplaceHighlight': h(AU[0]), 'SavedLines': h(AU[1]),
            'SearchHighlight': h(O[1]), 'TextSelection': h(O[1]), 'Separator': h(E[3]),
            'SpellChecking': h(CR[2]), 'TabMarker': h(E[3]), 'TemplateBackground': h(E[2]),
            'TemplatePlaceholder': h(E[3]), 'TemplateFocusedPlaceholder': h(E[4]),
            'TemplateReadOnlyPlaceholder': h(E[2]), 'WordWrapMarker': h(E[3])},
    }
    return json.dumps(t, indent=2) + '\n'


def terminal_y_editor():
    d = RAIZ / 'tema' / 'colores'
    (d / 'PaleBlue.colorscheme').write_text(konsole())
    (d / 'PaleBlue.profile').write_text(PERFIL)
    (d / 'PaleBlue.theme').write_text(editor())
    peor = min((contraste(c, E[1]), i) for i, (n, b) in enumerate(ansi()) for c in (n, b) if i)
    print('terminal: contraste más bajo sobre el fondo', round(peor[0], 2), 'color', peor[1])


if __name__ == '__main__':
    terminal_y_editor()
    sys.exit(1 if flojos else 0)
