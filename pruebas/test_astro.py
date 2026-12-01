#!/usr/bin/env python3
"""Astronomía contra JPL Horizons (sin red). Uso: python3 pruebas/test_astro.py"""
import json
import math
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'herramientas'))
import astro  # noqa: E402

REF = json.loads((AQUI / 'referencias.json').read_text())
fecha = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00'))  # noqa: E731
PEOR = {}


def separacion(ra1, de1, ra2, de2):
    a, b = astro.vector(de1, ra1), astro.vector(de2, ra2)
    return math.degrees(math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, b))))))


def apunta(clave, valor):
    PEOR[clave] = max(PEOR.get(clave, 0), valor)


class Posiciones(unittest.TestCase):
    def comprueba(self, nombre, calcula, tolerancia):
        for t, ra, dec in REF['posiciones'][nombre]:
            err = separacion(*calcula(fecha(t))[:2], ra, dec)
            apunta(f'{nombre} (grados)', err)
            with self.subTest(cuerpo=nombre, t=t):
                self.assertLess(err, tolerancia)

    def test_sol(self):
        self.comprueba('sol', lambda t: (astro.sol(t)[1], astro.sol(t)[0]), 0.03)

    def test_luna(self):
        self.comprueba('luna', astro.luna, 0.05)

    def test_fase(self):
        for t, iluminada in REF['fase']:
            err = abs(astro.fase(fecha(t)) - iluminada)
            apunta('fase (fraccion)', err)
            with self.subTest(t=t):
                self.assertLess(err, 0.01)

    def test_planetas(self):
        for n in astro.NOMBRES_PLANETAS:
            self.comprueba(n, lambda t, n=n: astro.planeta(n, t), 0.25)


class SalidasYPuestas(unittest.TestCase):
    def comprueba(self, cuerpo, tolerancia_min):
        casos = 0
        for c in (x for x in REF['eventos'] if x['cuerpo'] == cuerpo):
            t0 = fecha(c['desde'] + 'T00:00Z')
            nuestros = astro.eventos(cuerpo, t0 - timedelta(hours=1), c['lat'], c['lon'], horas=26)
            for tipo, cuando in c['eventos']:
                difs = [abs((t - fecha(cuando)).total_seconds()) / 60 for k, t in nuestros if k == tipo]
                err = min(difs, default=1e9)
                casos += 1
                apunta(f"{cuerpo} {c['ciudad']} (min)", err)
                with self.subTest(ciudad=c['ciudad'], cuerpo=cuerpo, tipo=tipo, cuando=cuando):
                    self.assertLess(err, tolerancia_min)
            # y al revés: nada de salidas o puestas que JPL no tenga (salvo pegadas a los extremos)
            for k, t in nuestros:
                if t0 + timedelta(minutes=10) < t < t0 + timedelta(hours=23, minutes=50):
                    with self.subTest(ciudad=c['ciudad'], sobra=k, cuando=t):
                        self.assertTrue(any(k == tipo and abs((t - fecha(q)).total_seconds()) < 600
                                            for tipo, q in c['eventos']))
        self.assertGreater(casos, 40)

    def test_sol(self):
        self.comprueba('sol', 2)

    def test_luna(self):
        self.comprueba('luna', 5)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    for k, v in sorted(PEOR.items()):
        print(f'peor error {k}: {v:.3f}')
    sys.exit(not r.wasSuccessful())
