#!/usr/bin/env python3
"""Baja de JPL Horizons los valores de comprobación a pruebas/referencias.json (se hace una vez).
Solo usa ciudades genéricas de prueba."""
import json
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

CIUDADES = {'Madrid': (40.42, -3.70), 'Tokio': (35.68, 139.69), 'Buenos Aires': (-34.60, -58.38),
            'Sídney': (-33.87, 151.21), 'Reikiavik': (64.15, -21.94), 'Quito': (-0.18, -78.47),
            'Suva': (-18.14, 178.44)}
FECHAS = ['2027-03-20', '2027-06-21', '2027-09-23', '2027-12-21']
CUERPOS = {'sol': '10', 'luna': '301', 'Mercury': '199', 'Venus': '299', 'Mars': '499', 'Jupiter': '599',
           'Saturn': '699', 'Uranus': '799', 'Neptune': '899'}
MESES = dict(zip('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(), range(1, 13)))


def horizons(**p):
    base = {'format': 'text', 'EPHEM_TYPE': 'OBSERVER', 'CSV_FORMAT': 'YES', 'ANG_FORMAT': 'DEG'}
    q = urllib.parse.urlencode({**base, **{k: f"'{v}'" for k, v in p.items()}})
    txt = urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + q, timeout=60).read().decode()
    time.sleep(0.5)
    filas = txt.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
    out = []
    for f in filas:
        c = [x.strip() for x in f.split(',')]
        a, m, d = c[0].split()[0].split('-')
        out.append((f'{a}-{MESES[m]:02d}-{int(d):02d}T{c[0].split()[1]}Z', c[1:]))
    return out


def main():
    ref = {'fuente': 'JPL Horizons', 'posiciones': {}, 'eventos': []}
    for nombre, num in CUERPOS.items():
        dias = []
        for f in FECHAS + ['2027-01-15', '2027-05-05', '2027-08-02', '2027-11-11']:
            sig = (date.fromisoformat(f) + timedelta(days=1)).isoformat()
            t, c = horizons(COMMAND=num, CENTER='500@399', START_TIME=f, STOP_TIME=sig, STEP_SIZE='1d',
                            QUANTITIES='2')[0]
            dias.append((t, float(c[2]), float(c[3])))
        ref['posiciones'][nombre] = dias
    ref['fase'] = []
    for f in FECHAS + ['2027-01-15', '2027-05-05', '2027-08-02', '2027-11-11']:
        sig = (date.fromisoformat(f) + timedelta(days=1)).isoformat()
        t, c = horizons(COMMAND='301', CENTER='500@399', START_TIME=f, STOP_TIME=sig, STEP_SIZE='1d', QUANTITIES='10')[0]
        ref['fase'].append((t, float(c[2]) / 100))
    for ciudad, (lat, lon) in CIUDADES.items():
        for cuerpo in ('sol', 'luna'):
            for f in FECHAS:
                sig = (date.fromisoformat(f) + timedelta(days=1)).isoformat()
                filas = horizons(COMMAND=CUERPOS[cuerpo], CENTER='coord@399', COORD_TYPE='GEODETIC',
                                 SITE_COORD=f'{lon},{lat},0', START_TIME=f, STOP_TIME=sig, STEP_SIZE='1m',
                                 QUANTITIES='4', R_T_S_ONLY='TVH')
                ev = [(c[1], t) for t, c in filas if c[1] in ('r', 's')]
                ref['eventos'].append({'ciudad': ciudad, 'lat': lat, 'lon': lon, 'cuerpo': cuerpo,
                                       'desde': f, 'eventos': ev})
        print(ciudad, 'ok', flush=True)
    Path(__file__).with_name('referencias.json').write_text(json.dumps(ref, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
