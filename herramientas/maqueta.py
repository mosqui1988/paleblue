#!/usr/bin/env python3
"""Maqueta fija de la escena de PaleBlue para una fecha, hora y lugar cualquiera.

Uso: .venv/bin/python herramientas/maqueta.py 2026-11-29T16:30Z 40.42 -3.70 salida.png
No toca el reloj del sistema. Es la herramienta de la «hoja de contactos».

Cámara real en perspectiva, fija en el espacio sobre el usuario (gira con la Tierra).
Sol, Luna, estrellas y Vía Láctea se colocan por su dirección verdadera: solo se ven
cuando caen dentro del encuadre, y se mueven de forma continua.
"""
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import astro  # noqa: E402
from paleta import RAMPAS  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
LW, LH, PX = 960, 600, 2          # lienzo lógico y tamaño de píxel
CX, CY, R = 1180, 560, 900         # globo en pantalla: centro y radio (cortado por la derecha y abajo)
DONDE = (-0.60, 0.29)              # posición del usuario en el disco (x, y normalizados)
DIST = 2.2                         # distancia de la cámara al centro de la Tierra, en radios terrestres
F = R / math.tan(math.asin(1 / DIST))  # focal en píxeles lógicos
MODO_CIELO = 'ventana'             # 'ventana': Sol y Luna cuando están en el cielo del usuario; 'camara': geometría exacta
LUNA_ESCALA = 2.5                  # la Luna a tamaño real mediría ~13 píxeles: se aumenta para leer la fase

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32
POLO_GAL = None
CENTRO_GAL = None


def C(rampa, i):
    return np.array(RAMPAS[rampa][i], np.uint8)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def rotz(grados):
    a = math.radians(grados)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def rotacion(a, b):
    """Matriz que lleva el vector unitario a al b (Rodrigues)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = np.cross(a, b); s = np.linalg.norm(v); c = a @ b
    if s < 1e-9:
        return np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]) / s
    return np.eye(3) + s * k + (1 - c) * k @ k


def rayo(px, py):
    """Dirección (cámara) del rayo que pasa por el píxel lógico (px, py)."""
    return unit(np.stack([(px - CX) / F, (CY - py) / F, -np.ones_like(np.asarray(px, float))], -1))


def impacto(d):
    """Corte del rayo con la Tierra (radio 1, centro en el origen, cámara en (0,0,DIST))."""
    od = DIST * d[..., 2]
    disc = od * od - (DIST * DIST - 1)
    t = -od - np.sqrt(np.clip(disc, 0, None))
    p = np.array([0, 0, DIST]) + t[..., None] * d
    return disc > 0, p


def proyectar(v):
    """Dirección o posición relativa a la cámara -> píxel lógico (None si está detrás)."""
    if v[2] >= 0:
        return None
    return CX + F * v[0] / -v[2], CY - F * v[1] / -v[2]


def camara(lat, lon):
    """Matriz cámara -> Tierra: el usuario queda en DONDE, con el norte hacia arriba."""
    up = np.array(astro.vector(lat, lon))
    este = np.array([-math.sin(math.radians(lon)), math.cos(math.radians(lon)), 0.0])
    norte = np.cross(up, este)
    m0 = np.column_stack([este, norte, up])
    _, q = impacto(rayo(np.array(CX + DONDE[0] * R), np.array(CY - DONDE[1] * R)))
    return m0 @ rotacion(q, [0, 0, 1])


def ruido3(p, escala, semilla=0):
    """Ruido de valor 3D sencillo; p: (..., 3)."""
    p = p * escala + semilla * 17.3
    i = np.floor(p).astype(np.int64); f = p - i
    f = f * f * (3 - 2 * f)

    def h(ix, iy, iz):
        n = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (semilla * 2654435761)
        n = (n ^ (n >> 13)) * 1274126177
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

    x, y, z = i[..., 0], i[..., 1], i[..., 2]
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    lerp = lambda a, b, t: a + (b - a) * t  # noqa: E731
    c00 = lerp(h(x, y, z), h(x + 1, y, z), fx); c10 = lerp(h(x, y + 1, z), h(x + 1, y + 1, z), fx)
    c01 = lerp(h(x, y, z + 1), h(x + 1, y, z + 1), fx); c11 = lerp(h(x, y + 1, z + 1), h(x + 1, y + 1, z + 1), fx)
    return lerp(lerp(c00, c10, fy), lerp(c01, c11, fy), fz)


_MAPAS = None


def cargar_mapas():
    global _MAPAS
    if _MAPAS is None:
        dia = np.asarray(Image.open(RAIZ / 'mapas' / 'dia.png').convert('RGB'))
        tierra = np.asarray(Image.open(RAIZ / 'mapas' / 'tierra.png')) > 127
        luces = np.asarray(Image.open(RAIZ / 'mapas' / 'luces.png'))
        resplandor = np.asarray(Image.open(RAIZ / 'mapas' / 'resplandor.png'))
        altura = np.load(RAIZ / 'mapas' / 'altura.npy')
        relieve = np.load(RAIZ / 'mapas' / 'relieve.npy')
        _MAPAS = (dia, tierra, luces, resplandor, altura, relieve)
    return _MAPAS


_ESTRELLAS = None


def estrellas():
    """Estrellas reales (Yale Bright Star Catalog, J2000) + polvo de estrellas tenues decorativas.
    Devuelve (vectores en el cielo, magnitud, índice de color B-V)."""
    global _ESTRELLAS
    if _ESTRELLAS is None:
        vs, mags, bvs = [], [], []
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
            vs.append(astro.vector(de, ra)); mags.append(mag); bvs.append(bv)
        rng = np.random.default_rng(11)
        polvo = unit(rng.normal(size=(180000, 3)))       # decorativas, más tenues que magnitud 6,5
        _ESTRELLAS = (np.vstack([np.array(vs), polvo]),
                      np.concatenate([mags, rng.uniform(6.6, 8.0, len(polvo))]),
                      np.concatenate([bvs, rng.uniform(0.0, 1.2, len(polvo))]))
    return _ESTRELLAS


def mas_oscuro(col):
    """Lleva cada color al tono anterior de su rampa (sombra)."""
    out = col.copy()
    for rampa in RAMPAS.values():
        for i in range(1, len(rampa)):
            m = np.all(col == rampa[i], axis=-1)
            out[m] = rampa[i - 1]
    return out


def mas_claro(col):
    """Lleva cada color al tono siguiente de su rampa (luz)."""
    out = col.copy()
    for rampa in RAMPAS.values():
        for i in range(len(rampa) - 1):
            m = np.all(col == rampa[i], axis=-1)
            out[m] = rampa[i + 1]
    return out


def viento(lat):
    """Deriva de las nubes en grados de longitud por día (+ hacia el este)."""
    return np.interp(np.abs(lat), [0, 20, 30, 45, 60, 75, 90], [-9, -9, 6, 16, 12, 4, 0])


def _capa_nubes(nt, lat, edad, semilla):
    a = np.radians(-viento(lat) * edad)
    ca, sa = np.cos(a), np.sin(a)
    p = np.stack([nt[..., 0] * ca - nt[..., 1] * sa, nt[..., 0] * sa + nt[..., 1] * ca, nt[..., 2]], -1)
    w = np.stack([ruido3(p, 3.0, semilla + 5), ruido3(p, 3.0, semilla + 6), ruido3(p, 3.0, semilla + 7)], -1) - 0.5
    q = p + w * 0.22
    return ruido3(q, 6.0, semilla + 1) * 0.55 + ruido3(q, 15.0, semilla + 2) * 0.30 + ruido3(q, 40.0, semilla + 4) * 0.15


def nubes(nt, lat, dias, u):
    """Nubes que circulan y cambian de forma: dos capas que se relevan cada PERIODO días,
    así el viento no las estira sin fin."""
    PERIODO = 3.0
    total = np.zeros(nt.shape[:-1])
    for k in (0, 1):
        fase = dias / PERIODO + k / 2
        ciclo = int(math.floor(fase)); edad = (fase - ciclo) * PERIODO
        peso = 1 - abs(2 * (fase - ciclo) - 1)          # sube y baja: 0 -> 1 -> 0
        total = total + peso * _capa_nubes(nt, lat, edad, (ciclo * 2 + k) % 9973 * 13)
    n = 0.5 + (total - 0.5) * 1.35                        # la mezcla aplana el contraste: se recupera
    n = n + np.interp(np.abs(lat), [0, 8, 22, 32, 50, 65, 90], [0.06, 0.04, -0.07, -0.02, 0.06, 0.04, -0.04])
    n = n - np.clip(2.0 - (1 - nt @ u) / 0.012, 0, 1) * 0.32   # claro sobre el usuario
    return n


def az_pantalla(az, lat, dec_sol):
    """Si el Sol pasa por el norte (hemisferio sur), se mira al norte: el este sigue a la derecha."""
    return az if lat > dec_sol else (180 - az) % 360


def en_ventana(alt, az, margen=24):
    """Lleva altura/acimut del cielo del usuario a la zona de cielo de la pantalla.
    Este = junto al borde de la Tierra (sale de detrás), sur = centro, oeste = izquierda."""
    y = 560 - max(alt, -8) / 90 * 520
    borde = CX - math.sqrt(max(R * R - (y - CY) ** 2, 0))
    x_este, x_oeste = borde + 30, 70
    x = x_este + (az - 90) / 180 * (x_oeste - x_este)
    # sale por detrás del borde; a partir de 15° de altura nunca queda escondido tras el planeta
    x = min(x, borde + 30 - (30 + margen) * min(max(alt, 0) / 15, 1))
    return x, y


def render(t: datetime, lat, lon):
    yy, xx = np.mgrid[0:LH, 0:LW]
    bay = BAYER[yy % 4, xx % 4]
    img = np.zeros((LH, LW, 3), np.uint8)

    M = camara(lat, lon)                          # cámara -> Tierra (fija sobre el usuario)
    G = rotz(astro.gmst(t))                       # Tierra -> cielo (gira un día sidéreo)
    s = np.array(astro.vector(*astro.punto_subsolar(t)))
    scam = M.T @ s
    d = rayo(xx + 0.5, yy + 0.5)

    # --- cielo: Vía Láctea real (plano galáctico) con tramado
    global POLO_GAL, CENTRO_GAL
    POLO_GAL = np.array(astro.vector(27.128, 192.859))   # ascensión recta/declinación en el cielo
    CENTRO_GAL = np.array(astro.vector(-28.936, 266.405))
    dcielo = d @ (G @ M).T
    b = np.degrees(np.arcsin(np.clip(dcielo @ POLO_GAL, -1, 1)))
    hacia_centro = np.clip(dcielo @ CENTRO_GAL, -1, 1)
    via = np.exp(-(b / 11.0) ** 2) * (0.55 + 0.45 * hacia_centro)
    via = via * (0.45 + 0.75 * ruido3(dcielo, 5.0, 9)) - 0.25 * np.exp(-(b / 2.5) ** 2) * ruido3(dcielo, 14.0, 3)
    img[:] = C('espacio', 0)
    img[via > 0.18 + bay * 0.25] = C('espacio', 1)
    img[via > 0.42 + bay * 0.25] = C('espacio', 2)
    img[via > 0.70 + bay * 0.20] = C('espacio', 3)

    # --- estrellas reales: fijas en el cielo, giran con él; tamaño por brillo, color por temperatura
    v, mag, bv = estrellas()
    vc = v @ (G @ M)                               # cielo -> cámara
    vis = vc[:, 2] < -0.3
    vc, mag, bv = vc[vis], mag[vis], bv[vis]
    ex = (CX + F * vc[:, 0] / -vc[:, 2]).astype(int); ey = (CY - F * vc[:, 1] / -vc[:, 2]).astype(int)
    ok = (ex >= 2) & (ex < LW - 2) & (ey >= 2) & (ey < LH - 2)
    ex, ey, mag, bv = ex[ok], ey[ok], mag[ok], bv[ok]
    orden = np.argsort(-mag)                       # las brillantes se pintan encima
    ex, ey, mag, bv = ex[orden], ey[orden], mag[orden], bv[orden]
    minuto_e = int(astro.dias_j2000(t) * 1440)
    titila = ((ex * 7 + ey * 13 + minuto_e) % 11) == 0
    color = np.where((bv < 0.0)[:, None], C('cian', 3), np.where((bv < 0.6)[:, None], C('hielo', 3),
                     np.where((bv < 1.2)[:, None], C('ambar', 3), C('crepusculo', 4))))
    tenue = mag > 6.5
    img[ey[tenue], ex[tenue]] = np.where((mag[tenue] < 7.0)[:, None], C('espacio', 4), C('espacio', 3))
    m4 = (mag > 4.0) & ~tenue
    img[ey[m4], ex[m4]] = np.where(titila[m4][:, None], C('espacio', 4), C('hielo', 1))
    m2 = (mag <= 4.0) & (mag > 2.0)
    img[ey[m2], ex[m2]] = np.where(titila[m2][:, None], C('hielo', 1), color[m2])
    m1 = mag <= 2.0
    for dx_, dy_ in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        img[ey[m1] + dy_, ex[m1] + dx_] = np.where(titila[m1][:, None], C('espacio', 4), C('hielo', 0))
    m0 = mag <= 0.5                                  # las más brillantes (Sirio, Vega...): cruz más larga
    for dx_, dy_ in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        img[ey[m0] + dy_, ex[m0] + dx_] = C('espacio', 4)
    img[ey[m1], ex[m1]] = color[m1]

    # --- Sol: dirección real; solo si cae delante de la cámara
    alt_s = None
    if MODO_CIELO == 'ventana':
        alt_s, az_s = astro.alt_az(s, lat, lon)
        pos_sol = en_ventana(alt_s, az_pantalla(az_s, lat, astro.sol(t)[0])) if alt_s > -3 else None
    else:
        pos_sol = proyectar(scam)
    if pos_sol:
        sx, sy = pos_sol
        rs = np.hypot(xx + 0.5 - sx, yy + 0.5 - sy)
        fuera_disco = math.hypot(sx - CX, sy - CY) > R * 0.98
        halo = np.exp(-rs / (60.0 if MODO_CIELO == 'camara' else 26.0))
        if fuera_disco and MODO_CIELO == 'camara':
            halo = halo + 0.5 * np.exp(-np.abs(yy + 0.5 - sy) / 2.5) * np.exp(-np.abs(xx + 0.5 - sx) / 240.0)
        for umbral, col in [(0.10, ('crepusculo', 1)), (0.22, ('crepusculo', 2)), (0.40, ('crepusculo', 3)),
                            (0.62, ('crepusculo', 4)), (0.85, ('ambar', 3))]:
            img[halo > umbral + (bay - 0.5) * 0.10] = C(*col)
        img[rs < 8] = C('ambar', 3)
        img[rs < 6] = np.array([255, 250, 236], np.uint8)

    # --- Luna: posición real (con paralaje), fase y orientación reales
    luna_cam = M.T @ np.array(astro.vector_luna(t)) - np.array([0, 0, DIST])
    if MODO_CIELO == 'ventana':
        alt_l, az_l = astro.alt_az(astro.vector_luna(t), lat, lon)
        pos_luna = en_ventana(alt_l, az_pantalla(az_l, lat, astro.sol(t)[0]), F * 0.2725 / np.linalg.norm(luna_cam) * LUNA_ESCALA + 8) if alt_l > -3 else None
    else:
        pos_luna = proyectar(luna_cam)
    if pos_luna:
        lx, ly = pos_luna
        rl = F * 0.2725 / np.linalg.norm(luna_cam) * LUNA_ESCALA
        if -rl < lx < LW + rl and -rl < ly < LH + rl:
            dx_ = (xx + 0.5 - lx) / rl; dy_ = (ly - (yy + 0.5)) / rl
            r2l = dx_ ** 2 + dy_ ** 2
            disco = r2l < 1
            nl = np.stack([dx_, dy_, np.sqrt(np.clip(1 - r2l, 0, 1))], -1)
            if MODO_CIELO == 'ventana':
                # tal como la ves desde tu ciudad: cenit arriba, este a la derecha (como en la pantalla)
                arriba = np.array(astro.vector(lat, lon))
                w = unit(np.array(astro.vector_luna(t)) - arriba)
                up_s = unit(arriba - (arriba @ w) * w)
                este_s = unit(np.cross(up_s, w))
                base = np.stack([este_s, up_s, -w])           # filas: x, y, hacia ti
                iluminada = nl @ (base @ s)
                norte = base @ np.array([0, 0, 1.0])
            else:
                iluminada = nl @ scam
                norte = (G @ M).T @ np.array([0, 0, 1.0])
            # mares: en coordenadas de la Luna, con el norte del cielo arriba
            ang = math.atan2(norte[0], norte[1])
            mx_ = dx_ * math.cos(ang) - dy_ * math.sin(ang); my_ = dx_ * math.sin(ang) + dy_ * math.cos(ang)
            mar = np.zeros_like(dx_, bool)
            for cxm, cym, rm in [(-0.30, 0.45, 0.26), (0.20, 0.40, 0.16), (0.36, 0.12, 0.20), (0.66, 0.30, 0.11),
                                 (-0.58, 0.05, 0.33), (-0.15, -0.35, 0.16), (0.55, -0.08, 0.13), (-0.05, 0.15, 0.10)]:
                mar |= (mx_ - cxm) ** 2 + (my_ - cym) ** 2 < rm * rm
            col = np.where(mar[..., None], C('hielo', 0), C('hielo', 2))
            col = np.where(((iluminada < 0.12) & (iluminada > -0.02) & (bay < 0.5))[..., None], C('hielo', 0), col)
            col = np.where((iluminada <= -0.02)[..., None], C('espacio', 2), col)
            img[disco] = col[disco]
            borde_l = disco & (r2l > 0.80) & (iluminada > 0)
            img[borde_l] = C('hielo', 3)

    # --- Tierra: corte del rayo con la esfera
    dentro, pc = impacto(d)
    mu = -(pc * d).sum(-1)                         # 1 de frente, 0 en el borde
    nt = pc @ M.T
    luz = nt @ s
    vista = -(d @ M.T)                             # hacia la cámara, en la Tierra
    dia, tierra, luces, resplandor, altura, relieve = cargar_mapas()
    H, W = tierra.shape
    la = np.degrees(np.arcsin(np.clip(nt[..., 2], -1, 1)))
    lo = np.degrees(np.arctan2(nt[..., 1], nt[..., 0]))
    my = np.clip(((90 - la) / 180 * H).astype(int), 0, H - 1)
    mx = (((lo + 180) / 360 * W).astype(int)) % W
    col_dia = dia[my, mx]
    es_tierra = tierra[my, mx]
    lz = luces[my, mx]
    brillo_ciudad = resplandor[my, mx]
    alt_m = altura[my, mx]
    rel = relieve[my, mx].astype(np.float32) / 127

    # ejes locales (este, norte) de cada punto
    lor = np.radians(lo); lar = np.radians(la)
    este = np.stack([-np.sin(lor), np.cos(lor), np.zeros_like(lor)], -1)
    norte = np.stack([-np.sin(lar) * np.cos(lor), -np.sin(lar) * np.sin(lor), np.cos(lar)], -1)
    s_e = este @ s; s_n = norte @ s                # sol proyectado en el suelo

    # nieve según la estación (climatología aproximada, no el tiempo real)
    doy = t.timetuple().tm_yday
    invierno = math.cos(2 * math.pi * (doy - 20) / 365.25)          # +1 enero, -1 julio
    inv = np.where(la >= 0, invierno, -invierno)
    linea_nieve = np.clip(5200 - 62 * np.abs(la) - 1100 * inv, 300, None)
    t_llano = np.clip((np.abs(la) - (60 - 9 * inv) + (ruido3(nt, 22.0, 11) - 0.5) * 16 + 5) / 12, 0, 1)
    llano_nevado = t_llano * t_llano * (3 - 2 * t_llano)
    nieve = es_tierra & ((alt_m > linea_nieve + (bay - 0.5) * 300) | (bay < llano_nevado * (0.5 + 0.5 * inv)))
    col_dia = np.where(nieve[..., None], np.where((alt_m > linea_nieve + 600)[..., None], C('hielo', 3), C('hielo', 2)), col_dia)

    # relieve iluminado por el sol real: una cara se aclara y la otra se oscurece
    luz_suelo = luz + rel[..., 0] * s_e + rel[..., 1] * s_n - (1 - np.sqrt(np.clip(1 - (rel ** 2).sum(-1), 0, 1))) * luz
    dif = (luz_suelo - luz) / np.maximum(np.abs(luz), 0.12)
    col_dia = np.where((es_tierra & (dif > 0.10 + bay * 0.25) & (luz > 0))[..., None], mas_claro(col_dia), col_dia)
    col_dia = np.where((es_tierra & (dif < -0.10 - bay * 0.25))[..., None], mas_oscuro(col_dia), col_dia)
    col_dia = np.where((es_tierra & (dif < -0.55 - bay * 0.3))[..., None], mas_oscuro(col_dia), col_dia)

    # nubes con volumen y sombra
    u = np.array(astro.vector(lat, lon))
    dias = astro.dias_j2000(t) % 3650
    s_tan = s[None, None, :] - (nt @ s)[..., None] * nt          # dirección del sol sobre la superficie
    s_tan = s_tan / np.maximum(np.linalg.norm(s_tan, axis=-1, keepdims=True), 1e-6)
    nube = np.where(dentro, nubes(nt, la, dias, u), 0)
    hacia_sol = np.where(dentro, nubes(unit(nt + s_tan * 0.006), la, dias, u), 0)
    desplaz = np.clip(0.004 / np.maximum(luz, 0.12), 0, 0.03)[..., None]
    sombra_n = np.where(dentro, nubes(unit(nt + s_tan * desplaz), la, dias, u), 0)
    hay_nube = nube > 0.58 + bay * 0.05
    nube_densa = nube > 0.65 + bay * 0.03
    gradiente = hacia_sol - nube                     # < 0: el lado del sol está más despejado -> borde iluminado

    cd = col_dia.copy()
    en_sombra = ~hay_nube & (sombra_n > 0.62) & (luz > 0)
    cd = np.where(en_sombra[..., None], mas_oscuro(cd), cd)

    # reflejo del sol en el mar
    refl = 2 * luz[..., None] * nt - s[None, None, :]
    espec = np.clip((refl * vista).sum(-1), 0, 1)
    mar_libre = ~es_tierra & ~hay_nube & (luz > 0.02)
    chispa = ((((xx * 73856093) ^ (yy * 19349663)) * 1274126177 >> 16) & 1023) / 1023.0
    fuerza_r = np.clip(luz / 0.35, 0, 1)             # con el sol bajo, apenas
    cerca = np.clip((espec - 0.975) / 0.025, 0, 1) * fuerza_r
    cd = np.where((mar_libre & (cerca * 0.7 > bay))[..., None], C('oceano', 3), cd)
    cd = np.where((mar_libre & (cerca ** 2 * 0.35 > chispa))[..., None], C('cian', 3), cd)

    col_nube = np.where(nube_densa[..., None], C('hielo', 3), C('hielo', 2))
    col_nube = np.where(((gradiente > 0.035 + bay * 0.03) & nube_densa)[..., None], C('hielo', 1), col_nube)
    col_nube = np.where(((gradiente > 0.07 + bay * 0.03))[..., None], C('hielo', 0), col_nube)
    col_nube = np.where(((gradiente < -0.03 - bay * 0.03) & ~nube_densa)[..., None], C('hielo', 3), col_nube)
    cd = np.where(hay_nube[..., None], col_nube, cd)

    s1 = mas_oscuro(cd)
    s2 = mas_oscuro(s1)
    s2 = np.where(hay_nube[..., None], C('hielo', 0), s2)

    # noche (+ luz de luna según la fase)
    luna_v = np.array(astro.vector_luna(t)); luna_u = luna_v / np.linalg.norm(luna_v)
    fase_l = astro.fase(t)
    luz_luna = nt @ luna_u
    n1 = np.where(es_tierra[..., None], C('noche', 3), C('noche', 1))
    n2 = np.where(es_tierra[..., None], C('noche', 2), C('noche', 0))
    lunada = (luz_luna > 0.25) & (bay < fase_l * 0.4 * np.clip(luz_luna, 0, 1))
    n2 = np.where((lunada & es_tierra)[..., None], C('noche', 3), n2)
    n2 = np.where((lunada & ~es_tierra)[..., None], C('noche', 1), n2)
    n1 = np.where(hay_nube[..., None], C('noche', 3), n1)
    nube_noche = np.where((nube_densa & (bay < 0.6))[..., None], C('noche', 3), C('noche', 2))
    nube_noche = np.where((lunada & nube_densa)[..., None], C('noche', 3), nube_noche)
    n2 = np.where(hay_nube[..., None], nube_noche, n2)

    clara = (cd.astype(int).sum(-1) > 300) | (es_tierra & (rel[..., 0] * s_e + rel[..., 1] * s_n > 0.02))
    def ocaso(tierra_luz, tierra_sombra, mar, nube_c):
        o = np.where(es_tierra[..., None], np.where(clara[..., None], C(*tierra_luz), C(*tierra_sombra)), C(*mar))
        return np.where(hay_nube[..., None], C(*nube_c), o)
    s1 = np.where((es_tierra & ~hay_nube & (bay < 0.45))[..., None],
                  np.where(clara[..., None], C('crepusculo', 3), C('arena', 0)), s1)    # hora dorada
    s2 = ocaso(('crepusculo', 3), ('arena', 0), ('oceano', 0), ('ambar', 3))
    pasos = [cd, s1, s2,
             ocaso(('crepusculo', 2), ('crepusculo', 1), ('noche', 2), ('crepusculo', 4)),
             ocaso(('crepusculo', 1), ('crepusculo', 0), ('noche', 1), ('crepusculo', 2)), n1, n2]
    umbrales = np.array([0.28, 0.16, 0.07, 0.015, -0.035, -0.09, -0.15])
    f = np.interp(-luz, -umbrales, np.arange(len(umbrales)))
    nivel = np.clip(np.floor(f + bay - 0.5).astype(int), 0, len(pasos) - 1)
    nivel = np.where(f >= len(pasos) - 1, len(pasos) - 1, nivel)
    g = cd.copy()
    for i, col in enumerate(pasos):
        m = nivel == i
        g[m] = col[m]
    tinte = np.clip(1 - np.abs(f - 2.4) / 0.9, 0, 1) * 0.4      # sube y baja suave, sin bordes rectos
    g = np.where((hay_nube & (bay < tinte))[..., None], C('crepusculo', 4), g)

    # reflejo de la Luna en el mar de noche
    refl_l = 2 * luz_luna[..., None] * nt - luna_u[None, None, :]
    espec_l = np.clip((refl_l * vista).sum(-1), 0, 1)
    mar_noche = ~es_tierra & ~hay_nube & (luz < -0.12) & (luz_luna > 0.05)
    g = np.where((mar_noche & (espec_l > 0.990 - 0.012 * fase_l - bay * 0.006))[..., None], C('noche', 3), g)
    g = np.where((mar_noche & (espec_l > 0.9975 - 0.002 * fase_l) & (fase_l > 0.3))[..., None], C('hielo', 0), g)

    # ciudades: resplandor tramado + luces que se encienden con la sombra + algún parpadeo
    enciende = np.clip(-luz / 0.12, 0, 1)
    noche_ok = (enciende > bay) & ~nube_densa
    g = np.where((noche_ok & (brillo_ciudad > 70 + bay * 120) & (lz == 0))[..., None], C('ambar', 0), g)
    on = (lz > 0) & noche_ok
    minuto = int(astro.dias_j2000(t) * 1440)
    parpadeo = ((xx * 7919 + yy * 104729 + minuto * 31) % 97) == 0
    g = np.where((on & (lz >= 200))[..., None], C('ambar', 2), g)
    g = np.where((on & (lz < 200))[..., None], C('ambar', 1), g)
    g = np.where((on & (lz == 255) & (bay < 0.3))[..., None], C('ambar', 3), g)
    g = np.where((on & parpadeo)[..., None], C('ambar', 0), g)
    # bajo nubes finas, las ciudades se ven apagadas
    g = np.where((hay_nube & ~nube_densa & (lz > 0) & (enciende > bay) & (bay < 0.5))[..., None], C('ambar', 0), g)

    # relámpagos: destellos sueltos dentro de nubes densas en la cara de noche
    rng_r = np.random.default_rng(minuto // 3)
    cand = np.argwhere(dentro & nube_densa & (luz < -0.1) & (np.abs(la) < 45))
    if len(cand):
        for cy_, cx_ in cand[rng_r.integers(0, len(cand), min(4, len(cand)))]:
            if rng_r.random() < 0.5:
                g[max(cy_ - 2, 0):cy_ + 3, max(cx_ - 2, 0):cx_ + 3] = np.where(
                    (bay[max(cy_ - 2, 0):cy_ + 3, max(cx_ - 2, 0):cx_ + 3] < 0.5)[..., None], C('hielo', 1),
                    g[max(cy_ - 2, 0):cy_ + 3, max(cx_ - 2, 0):cx_ + 3])
                g[cy_, cx_] = C('hielo', 3)

    # auroras: óvalo alrededor del polo magnético, solo de noche, cortinas que ondulan
    for polo in (np.array(astro.vector(80.7, -72.7)), np.array(astro.vector(-80.7, 107.3))):
        ang = np.degrees(np.arccos(np.clip(nt @ polo, -1, 1)))
        cort = ruido3(nt * np.array([1, 1, 0.3]) + dias * 0.8, 9.0, 21)
        banda = np.exp(-((ang - 22 - (cort - 0.5) * 6) / 2.6) ** 2) * np.clip(-luz / 0.15, 0, 1)
        banda = banda * (0.5 + cort)
        g = np.where((dentro & (banda > 0.30 + bay * 0.35))[..., None], C('aurora', 1), g)
        g = np.where((dentro & (banda > 0.70 + bay * 0.25))[..., None], C('aurora', 2), g)
        g = np.where((dentro & (banda > 1.05 + bay * 0.15))[..., None], C('aurora', 3), g)

    # neblina de atmósfera sobre el borde iluminado (más ancha y tramada)
    borde = dentro & (luz > -0.02)
    g = np.where((borde & (mu < 0.22 * bay))[..., None], C('cian', 1), g)
    g = np.where((borde & (mu < 0.07 * bay))[..., None], C('cian', 2), g)
    g = np.where((dentro & (luz <= -0.02) & (mu < 0.05 * bay))[..., None], C('noche', 3), g)
    img[dentro] = g[dentro]

    # --- atmósfera exterior: 6 píxeles tramados; azul de día, naranja en el ocaso, tenue de noche
    rpx = np.hypot(xx + 0.5 - CX, yy + 0.5 - CY)
    rr = rpx - R
    fuera = (rr >= 0) & (rr < 7)
    c = math.sqrt(1 - 1 / DIST ** 2)
    nb = np.stack([(xx + 0.5 - CX) / rpx * c, (CY - yy - 0.5) / rpx * c, np.full(rpx.shape, 1 / DIST)], -1)
    luz_b = (nb @ M.T) @ s
    caida = 1 - rr / 7                                  # 1 junto al borde, 0 fuera
    dia_b = fuera & (luz_b > 0.05)
    oca_b = fuera & (luz_b <= 0.05) & (luz_b > -0.15)
    noc_b = fuera & (luz_b <= -0.15)
    img[dia_b & (caida > bay * 1.1)] = C('cian', 0)
    img[dia_b & (caida > 0.35 + bay * 0.6)] = C('cian', 1)
    img[dia_b & (caida > 0.78 + bay * 0.2)] = C('cian', 2)
    img[oca_b & (caida > bay * 1.1)] = C('crepusculo', 0)
    img[oca_b & (caida > 0.35 + bay * 0.6)] = C('crepusculo', 2)
    img[oca_b & (caida > 0.78 + bay * 0.2)] = C('crepusculo', 3)
    img[noc_b & (caida > 0.55 + bay * 0.6)] = C('espacio', 3)

    # --- destello del Sol cuando está bajo (amanecer y atardecer): estrella de 8 puntas
    if pos_sol and alt_s is not None and alt_s < 8:
        fuerza = 1 - abs(alt_s - 1) / 9
        if fuerza > 0:
            sx_, sy_ = int(sx), int(sy)
            for ddx, ddy, largo in [(1, 0, 90), (-1, 0, 90), (0, 1, 40), (0, -1, 40),
                                    (1, 1, 22), (-1, -1, 22), (1, -1, 22), (-1, 1, 22)]:
                L = int(largo * fuerza)
                for k in range(3, L):
                    px_, py_ = sx_ + ddx * k, sy_ + ddy * k
                    if 0 <= px_ < LW and 0 <= py_ < LH and not dentro[py_, px_] and BAYER[py_ % 4, px_ % 4] < 1 - k / L:
                        img[py_, px_] = C('ambar', 3) if k < L * 0.4 else C('crepusculo', 4)
    return img


def guardar(img, ruta):
    Image.fromarray(img).resize((LW * PX, LH * PX), Image.NEAREST).save(ruta)


if __name__ == '__main__':
    t = datetime.fromisoformat(sys.argv[1].replace('Z', '+00:00'))
    lat, lon = float(sys.argv[2]), float(sys.argv[3])
    guardar(render(t, lat, lon), sys.argv[4])
