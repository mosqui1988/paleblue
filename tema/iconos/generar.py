#!/usr/bin/env python3
"""Tema de iconos PaleBlue a partir de los dibujos aprobados (herramientas/carpetas.py e iconos.py).

Uso: python3 tema/iconos/generar.py   -> paquete/paleblue/share/icons/PaleBlue/
Pixel art en rejilla de 32: se guarda a 32, 64, 96, 128 y 256 (escala entera, sin suavizar).
Lo que no está dibujado lo pone Breeze (Inherits).
"""
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'herramientas'))
import carpetas  # noqa: E402
import iconos  # noqa: E402
from paleta import RAMPAS  # noqa: E402

OUT = RAIZ / 'paquete/paleblue/share/icons/PaleBlue'
TAMANOS = (32, 64, 96, 128, 256)
# nombre de color en el tema -> nombre que usan Dolphin y el resto de KDE
COLOR_KDE = {'Azul': 'blue', 'Cian': 'cyan', 'Verde': 'green', 'Ámbar': 'yellow', 'Naranja': 'orange',
             'Rojo': 'red', 'Violeta': 'violet', 'Gris': 'grey'}


def tierra():
    """Botón del menú: la Tierra (océano, dos continentes, nube y atmósfera en el lado iluminado)."""
    im = Image.new('RGBA', (32, 32))
    R = RAMPAS
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            d = (dx * dx + dy * dy) ** .5
            if d > 14.5:
                if d < 15.6 and dx + dy < -6:
                    im.putpixel((x, y), R['cian'][1] + (255,))      # halo de atmósfera
                continue
            luz = -(dx + dy) / 29
            k = 3 if luz > .22 else 2 if luz > -.12 else 1 if luz > -.35 else 0
            col = R['oceano'][k]
            u, v = x / 32, y / 32
            if (u - .36) ** 2 / .022 + (v - .4) ** 2 / .045 < 1 or (u - .66) ** 2 / .016 + (v - .7) ** 2 / .02 < 1:
                col = R['verde'][min(k, 3)]
                if (u - .4) ** 2 / .006 + (v - .48) ** 2 / .01 < 1:
                    col = R['arena'][min(k + 1, 3)]
            if (u - .62) ** 2 / .02 + (v - .27) ** 2 / .003 < 1 or (u - .3) ** 2 / .012 + (v - .78) ** 2 / .002 < 1:
                col = R['hielo'][min(k + 1, 3)]
            if d > 13.5:
                col = R['cian'][2] if luz > -.05 else R['oceano'][0]
            im.putpixel((x, y), col + (255,))
    return im


def papelera_llena():
    im = iconos.papelera()
    d = ImageDraw.Draw(im)
    H = RAMPAS['hielo']
    for (x, y) in ((11, 4), (13, 3), (16, 4), (18, 3), (20, 4)):            # papeles asomando
        d.rectangle([x, y, x + 2, y + 3], fill=H[3], outline=H[0])
    return im


def hoja(color, emblema):
    """Documento: hoja con la esquina doblada; la franja de color y el emblema cambian la silueta."""
    im = Image.new('RGBA', (32, 32))
    d = ImageDraw.Draw(im)
    H, E = RAMPAS['hielo'], RAMPAS['espacio']
    d.polygon([(6, 2), (20, 2), (26, 8), (26, 29), (6, 29)], fill=H[3], outline=E[3])
    d.polygon([(20, 2), (20, 8), (26, 8)], fill=H[1], outline=E[3])
    d.rectangle([7, 24, 25, 28], fill=color[1])
    d.line([(7, 24), (25, 24)], fill=color[0])
    emblema(d, color)
    return im


def _lineas(d, c):
    for y in (11, 14, 17, 20):
        d.line([(9, y), (22 if y != 20 else 17, y)], fill=RAMPAS['hielo'][0])


def _foto(d, c):
    d.rectangle([3, 9, 23, 22], fill=RAMPAS['oceano'][3], outline=RAMPAS['espacio'][3])
    d.polygon([(4, 21), (10, 14), (14, 18), (17, 15), (22, 21)], fill=RAMPAS['verde'][2])
    d.rectangle([17, 11, 19, 13], fill=RAMPAS['ambar'][2])


def _nota(d, c):
    a = RAMPAS['crepusculo']
    d.rectangle([13, 8, 14, 20], fill=a[1]); d.rectangle([13, 8, 22, 10], fill=a[1])
    d.rectangle([21, 8, 22, 18], fill=a[1])
    d.ellipse([8, 18, 14, 23], fill=a[2], outline=a[0]); d.ellipse([16, 16, 22, 21], fill=a[2], outline=a[0])


def _pelicula(d, c):
    e = RAMPAS['espacio']
    d.rectangle([2, 9, 28, 22], fill=e[2])
    for x in range(4, 28, 4):
        d.rectangle([x, 10, x + 1, 11], fill=RAMPAS['hielo'][2]); d.rectangle([x, 20, x + 1, 21], fill=RAMPAS['hielo'][2])
    d.polygon([(12, 13), (12, 18), (17, 15)], fill=RAMPAS['cian'][2])


def _caja(d, c):
    a = RAMPAS['arena']
    d.rectangle([4, 11, 27, 23], fill=a[2], outline=a[0])
    d.rectangle([4, 11, 27, 14], fill=a[3], outline=a[0])
    d.rectangle([14, 11, 17, 23], fill=a[1])


def _codigo(d, c):
    k = RAMPAS['aurora'][1]
    d.line([(12, 11), (8, 15), (12, 19)], fill=k, width=2)
    d.line([(19, 11), (23, 15), (19, 19)], fill=k, width=2)
    d.line([(17, 10), (14, 20)], fill=RAMPAS['cian'][1], width=1)


def _pdf(d, c):
    _lineas(d, c)
    d.rectangle([3, 13, 17, 20], fill=RAMPAS['crepusculo'][2], outline=RAMPAS['crepusculo'][1])
    for x in (5, 9, 13):
        d.rectangle([x, 15, x + 2, 18], fill=RAMPAS['hielo'][3])


def iconos_tema():
    """{(contexto, nombre): imagen}. Contextos: places, apps, mimetypes."""
    I = {}
    for nombre, c in carpetas.COLORES.items():
        I[('places', f'folder-{COLOR_KDE[nombre]}')] = carpetas.carpeta(c)
    I[('places', 'folder')] = carpetas.carpeta(carpetas.COLORES['Azul'])
    I[('places', 'folder-open')] = iconos.abierta()
    for n, tipo in (('user-home', 'personal'), ('folder-download', 'descargas'), ('folder-documents', 'documentos'),
                    ('folder-pictures', 'imagenes'), ('folder-music', 'musica'), ('folder-videos', 'videos'),
                    ('user-desktop', 'escritorio')):
        I[('places', n)] = iconos.variante(tipo)
    I[('places', 'user-trash')] = iconos.papelera()
    I[('places', 'user-trash-full')] = papelera_llena()
    I[('places', 'start-here-kde')] = I[('places', 'start-here')] = tierra()
    for nombres, fn in ((('utilities-terminal', 'org.kde.konsole', 'konsole'), iconos.terminal),
                        (('system-file-manager', 'org.kde.dolphin', 'dolphin'), iconos.archivos),
                        (('internet-web-browser', 'applications-internet'), iconos.navegador),
                        (('preferences-system', 'systemsettings', 'org.kde.systemsettings'), iconos.ajustes),
                        (('accessories-text-editor', 'org.kde.kwrite', 'kwrite', 'org.kde.kate', 'kate'), iconos.editor),
                        (('system-software-install', 'org.kde.discover', 'plasmadiscover'), iconos.tienda)):
        im = fn()
        for n in nombres:
            I[('apps', n)] = im
    R = RAMPAS
    for nombres, col, emb in ((('text-plain', 'text-x-generic', 'text-markdown'), R['hielo'], _lineas),
                              (('image-x-generic', 'image-png', 'image-jpeg'), R['verde'], _foto),
                              (('audio-x-generic', 'audio-mpeg', 'audio-flac'), R['crepusculo'], _nota),
                              (('video-x-generic', 'video-mp4', 'video-x-matroska'), R['cian'], _pelicula),
                              (('package-x-generic', 'application-zip', 'application-x-tar', 'application-x-compressed-tar'), R['arena'], _caja),
                              (('text-x-script', 'text-x-python', 'application-javascript', 'text-x-csrc', 'application-x-shellscript'), R['aurora'], _codigo),
                              (('application-pdf',), R['crepusculo'], _pdf)):
        im = hoja(col, emb)
        for n in nombres:
            I[('mimetypes', n)] = im
    return I


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    I = iconos_tema()
    for (ctx, nombre), im in I.items():
        assert im.size == (32, 32), nombre
        for t in TAMANOS:
            d = OUT / f'{t}x{t}' / ctx
            d.mkdir(parents=True, exist_ok=True)
            im.resize((t, t), Image.NEAREST).save(d / f'{nombre}.png', optimize=True)
    dirs = [f'{t}x{t}/{c}' for t in TAMANOS for c in ('apps', 'mimetypes', 'places')]
    tipo = {'apps': 'Applications', 'mimetypes': 'MimeTypes', 'places': 'Places'}
    txt = ['[Icon Theme]', 'Name=PaleBlue', 'Comment=Iconos pixel art de PaleBlue (el resto, de Breeze)',
           'Inherits=breeze-dark,breeze,hicolor', 'DisplayDepth=32', 'Example=folder',
           'FollowsColorScheme=false', f'Directories={",".join(dirs)}', '']
    for d in dirs:
        t, c = d.split('/')
        n = int(t.split('x')[0])
        txt += [f'[{d}]', f'Size={n}', f'Context={tipo[c]}', 'Type=Scalable', f'MinSize={max(16, n * 2 // 3)}',
                f'MaxSize={n * 3 // 2}', '']
    (OUT / 'index.theme').write_text('\n'.join(txt))
    print('iconos:', len(I), 'nombres,', len(set(map(id, I.values()))), 'dibujos ->', OUT)


if __name__ == '__main__':
    main()
