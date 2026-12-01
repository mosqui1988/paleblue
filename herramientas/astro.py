#!/usr/bin/env python3
"""Astronomía de PaleBlue (solo biblioteca estándar).

Sol: fórmulas de baja precisión del Astronomical Almanac (error ~0,01°).
Luna: Meeus. Planetas: JPL. Pruebas contra JPL Horizons en pruebas/.
"""
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import tablas  # noqa: E402

J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)


def dias_j2000(t: datetime) -> float:
    return (t - J2000).total_seconds() / 86400.0


def _norm180(x):
    return (x + 180.0) % 360.0 - 180.0


def sol(t: datetime):
    """Devuelve (declinación°, ascensión recta°, GMST°) para el instante t (UTC)."""
    n = dias_j2000(t)
    L = 280.460 + 0.9856474 * n
    g = math.radians(357.528 + 0.9856003 * n)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * n)
    dec = math.degrees(math.asin(math.sin(eps) * math.sin(lam)))
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)))
    gmst = (18.697374558 + 24.06570982441908 * n) % 24.0 * 15.0
    return dec, ra, gmst


def punto_subsolar(t: datetime):
    """(latitud°, longitud°) del punto de la Tierra con el Sol en el cenit."""
    dec, ra, gmst = sol(t)
    return dec, _norm180(ra - gmst)


def vector(lat, lon):
    """Vector unitario terrestre (x hacia lon 0, z hacia el polo norte)."""
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def altura_sol(t: datetime, lat, lon):
    """Altura del Sol sobre el horizonte, en grados."""
    s = vector(*punto_subsolar(t))
    p = vector(lat, lon)
    return math.degrees(math.asin(max(-1, min(1, sum(a * b for a, b in zip(s, p))))))


DELTA_T = 69.2          # segundos entre el tiempo terrestre y UTC (aprox., años 2020)
RADIO_TIERRA = 6378.14  # km


def _poli(c, T):
    return sum(k * T ** i for i, k in enumerate(c))


def _ecuatorial(lam, bet, eps):
    """Eclípticas (rad) -> (ascensión recta°, declinación°)."""
    x = math.cos(bet) * math.cos(lam)
    y = math.cos(eps) * math.cos(bet) * math.sin(lam) - math.sin(eps) * math.sin(bet)
    z = math.sin(eps) * math.cos(bet) * math.sin(lam) + math.cos(eps) * math.sin(bet)
    return math.degrees(math.atan2(y, x)), math.degrees(math.asin(max(-1, min(1, z))))


def _oblicuidad(t):
    return math.radians(23.439 - 0.0000004 * dias_j2000(t))


def luna(t: datetime):
    """Luna geocéntrica (Meeus, cap. 47).
    Devuelve (ascensión recta°, declinación°, distancia en radios terrestres)."""
    T = (dias_j2000(t) + DELTA_T / 86400.0) / 36525.0
    L, D, M, Mm, F = (math.radians(_poli(tablas.LUNA_POLI[k], T) % 360) for k in ('L', 'D', 'M', 'Mm', 'F'))
    E = 1 - 0.002516 * T - 0.0000074 * T * T
    A1, A2, A3 = (math.radians(a + b * T) for a, b in ((119.75, 131.849), (53.09, 479264.29), (313.45, 481266.484)))
    sl = 3958 * math.sin(A1) + 1962 * math.sin(L - F) + 318 * math.sin(A2)
    sr = 0.0
    sb = (-2235 * math.sin(L) + 382 * math.sin(A3) + 175 * math.sin(A1 - F) + 175 * math.sin(A1 + F)
          + 127 * math.sin(L - Mm) - 115 * math.sin(L + Mm))
    for d, m, mm, f, cl, cr in tablas.LUNA_LR:
        a = d * D + m * M + mm * Mm + f * F
        sl += cl * E ** abs(m) * math.sin(a); sr += cr * E ** abs(m) * math.cos(a)
    for d, m, mm, f, cb in tablas.LUNA_B:
        sb += cb * E ** abs(m) * math.sin(d * D + m * M + mm * Mm + f * F)
    nutacion = -0.00478 * math.sin(math.radians(125.04 - 1934.136 * T))
    lam = L + math.radians(sl * 1e-6 + nutacion)
    ra, dec = _ecuatorial(lam, math.radians(sb * 1e-6), _oblicuidad(t))
    return ra, dec, (385000.56 + sr * 1e-3) / RADIO_TIERRA


def _heliocentrico(nombre, T):
    """Posición eclíptica J2000 en unidades astronómicas (método de JPL)."""
    a, e, I, L, peri, nodo = (v + c * T for v, c in zip(*tablas.PLANETAS[nombre]))
    w = math.radians(peri - nodo)
    M = math.radians((L - peri + 180) % 360 - 180)
    E = M + e * math.sin(M)
    for _ in range(8):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E)
    O, i = math.radians(nodo), math.radians(I)
    cw, sw, cO, sO, ci = math.cos(w), math.sin(w), math.cos(O), math.sin(O), math.cos(i)
    return ((cw * cO - sw * sO * ci) * x + (-sw * cO - cw * sO * ci) * y,
            (cw * sO + sw * cO * ci) * x + (-sw * sO + cw * cO * ci) * y,
            sw * math.sin(i) * x + cw * math.sin(i) * y)


NOMBRES_PLANETAS = ('Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune')


def planeta(nombre, t: datetime):
    """(ascensión recta°, declinación°, distancia en au), equinoccio de la fecha. Válido 1800-2050."""
    T = (dias_j2000(t) + DELTA_T / 86400.0) / 36525.0
    x, y, z = (p - q for p, q in zip(_heliocentrico(nombre, T), _heliocentrico('EM Bary', T)))
    lam = math.atan2(y, x) + math.radians(1.396971 * T + 0.0003086 * T * T)   # precesión
    dist = math.sqrt(x * x + y * y + z * z)
    ra, dec = _ecuatorial(lam, math.asin(z / dist), _oblicuidad(t))
    return ra, dec, dist


def gmst(t: datetime):
    return (18.697374558 + 24.06570982441908 * dias_j2000(t)) % 24.0 * 15.0


def vector_luna(t: datetime):
    """Vector terrestre (radios terrestres) hacia la Luna."""
    ra, dec, d = luna(t)
    v = vector(dec, _norm180(ra - gmst(t)))
    return tuple(d * a for a in v)


def fase(t: datetime):
    """Fracción iluminada de la Luna (0 nueva, 1 llena)."""
    s = vector(*punto_subsolar(t))
    m = vector_luna(t); n = math.sqrt(sum(a * a for a in m))
    e = math.acos(max(-1, min(1, sum(a * b / n for a, b in zip(s, m)))))
    return (1 - math.cos(e)) / 2


def alt_az(v, lat, lon):
    """Altura y acimut (0 = N, 90 = E) de un vector terrestre visto desde (lat, lon).
    Si v es la posición de la Luna (radios terrestres) se corrige la paralaje."""
    up = vector(lat, lon)
    lo = math.radians(lon)
    este = (-math.sin(lo), math.cos(lo), 0.0)
    norte = (up[1] * este[2] - up[2] * este[1], up[2] * este[0] - up[0] * este[2], up[0] * este[1] - up[1] * este[0])
    d = [a - b for a, b in zip(v, up)] if sum(a * a for a in v) > 4 else list(v)
    n = math.sqrt(sum(a * a for a in d)); d = [a / n for a in d]
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))  # noqa: E731
    return math.degrees(math.asin(dot(d, up))), math.degrees(math.atan2(dot(d, este), dot(d, norte))) % 360


def eventos(cuerpo, t0: datetime, lat, lon, horas=24):
    """Salidas y puestas ('r'/'s') de 'sol' o 'luna' en [t0, t0+horas): borde superior con refracción."""
    def h(t):
        v = vector(*punto_subsolar(t)) if cuerpo == 'sol' else vector_luna(t)
        return alt_az(v, lat, lon)[0] + 0.833
    out = []
    a, ha = t0, h(t0)
    for k in range(1, horas * 6 + 1):
        b = t0 + timedelta(minutes=10 * k); hb = h(b)
        if (ha < 0) != (hb < 0):
            x, y = a, b
            for _ in range(12):
                m = x + (y - x) / 2
                x, y = (m, y) if (h(m) < 0) == (ha < 0) else (x, m)
            out.append(('r' if ha < 0 else 's', x))
        a, ha = b, hb
    return out


if __name__ == '__main__':
    t = datetime.now(timezone.utc) if len(sys.argv) < 2 else datetime.fromisoformat(sys.argv[1])
    print('subsolar', punto_subsolar(t))


