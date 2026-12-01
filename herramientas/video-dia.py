#!/usr/bin/env python3
"""Vídeo de 24 horas comprimidas. Uso: video-dia.py salida.mp4 lat lon AAAA-MM-DD utc_offset [segundos] [fps]"""
import os
import subprocess

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # un hilo por proceso: si no, 16 procesos se pisan
import sys
from datetime import datetime, timedelta, timezone
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import maqueta  # noqa: E402
from paleta import TEXTO  # noqa: E402

FUENTE = str(Path.home() / '.local/share/fonts/neongrid/DepartureMono-Regular.otf')


def cuadro(args):
    i, t, local, lat, lon, tmp = args
    im = Image.fromarray(maqueta.render(t, lat, lon)).resize((maqueta.LW * 2, maqueta.LH * 2), Image.NEAREST)
    ImageDraw.Draw(im).text((40, 36), local.strftime('%H:%M'), font=ImageFont.truetype(FUENTE, 44), fill=TEXTO)
    im.save(f'{tmp}/f{i:04d}.png')


def main():
    sal, lat, lon, dia, off = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5])
    seg = float(sys.argv[6]) if len(sys.argv) > 6 else 10
    fps = int(sys.argv[7]) if len(sys.argv) > 7 else 12
    n = int(seg * fps)
    tz = timezone(timedelta(hours=off))
    t0 = datetime.fromisoformat(dia).replace(tzinfo=tz)
    tmp = Path(sal).with_suffix('.cuadros'); tmp.mkdir(exist_ok=True)
    trabajos = [(i, (t0 + timedelta(days=i / n)).astimezone(timezone.utc), t0 + timedelta(days=i / n), lat, lon, tmp)
                for i in range(n)]
    os.nice(10)  # prioridad baja: que el escritorio siga respondiendo
    with Pool(max(2, (os.cpu_count() or 4) // 2)) as p:
        p.map(cuadro, trabajos)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/f%04d.png',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', sal], check=True)
    print('vídeo en', sal, n, 'cuadros')


if __name__ == '__main__':
    main()
