.pragma library
.import "tablas.js" as TB
// Astronomía de PaleBlue: copia fiel de herramientas/astro.py (se prueba contra JPL en
// fondo/pruebas/test_astro_js.js). El instante t son milisegundos UTC (Date.getTime()).

var J2000 = Date.UTC(2000, 0, 1, 12);
var DELTA_T = 69.2;
var RADIO_TIERRA = 6378.14;
var RAD = Math.PI / 180;
var NOMBRES_PLANETAS = ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'];

function mod(a, n) { return ((a % n) + n) % n; }
function dias(t) { return (t - J2000) / 86400000; }
function norm180(x) { return mod(x + 180, 360) - 180; }
function lim(x) { return Math.max(-1, Math.min(1, x)); }
function punto(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function cruz(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function unit(v) { var n = Math.sqrt(punto(v, v)); return [v[0] / n, v[1] / n, v[2] / n]; }

function vector(lat, lon) {
    var la = lat * RAD, lo = lon * RAD;
    return [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)];
}

function gmst(t) { return mod(18.697374558 + 24.06570982441908 * dias(t), 24) * 15; }

function sol(t) {
    var n = dias(t);
    var L = 280.460 + 0.9856474 * n, g = (357.528 + 0.9856003 * n) * RAD;
    var lam = (L + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * RAD;
    var eps = (23.439 - 0.0000004 * n) * RAD;
    return { dec: Math.asin(Math.sin(eps) * Math.sin(lam)) / RAD,
             ra: Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)) / RAD, gmst: gmst(t),
             lam: mod(lam / RAD, 360) };                       // longitud eclíptica (grados)
}

function puntoSubsolar(t) { var s = sol(t); return [s.dec, norm180(s.ra - s.gmst)]; }
function vectorSol(t) { var p = puntoSubsolar(t); return vector(p[0], p[1]); }

function poli(c, T) { var s = 0; for (var i = 0; i < c.length; i++) s += c[i] * Math.pow(T, i); return s; }

function ecuatorial(lam, bet, eps) {
    var x = Math.cos(bet) * Math.cos(lam);
    var y = Math.cos(eps) * Math.cos(bet) * Math.sin(lam) - Math.sin(eps) * Math.sin(bet);
    var z = Math.sin(eps) * Math.cos(bet) * Math.sin(lam) + Math.cos(eps) * Math.sin(bet);
    return [Math.atan2(y, x) / RAD, Math.asin(lim(z)) / RAD];
}

function oblicuidad(t) { return (23.439 - 0.0000004 * dias(t)) * RAD; }

function luna(t) {
    var T = (dias(t) + DELTA_T / 86400) / 36525;
    function ang(k) { return mod(poli(TB.LUNA_POLI[k], T), 360) * RAD; }
    var L = ang('L'), D = ang('D'), M = ang('M'), Mm = ang('Mm'), F = ang('F');
    var E = 1 - 0.002516 * T - 0.0000074 * T * T;
    var A1 = (119.75 + 131.849 * T) * RAD, A2 = (53.09 + 479264.29 * T) * RAD, A3 = (313.45 + 481266.484 * T) * RAD;
    var sl = 3958 * Math.sin(A1) + 1962 * Math.sin(L - F) + 318 * Math.sin(A2), sr = 0;
    var sb = -2235 * Math.sin(L) + 382 * Math.sin(A3) + 175 * Math.sin(A1 - F) + 175 * Math.sin(A1 + F)
             + 127 * Math.sin(L - Mm) - 115 * Math.sin(L + Mm);
    var i, q, a;
    for (i = 0; i < TB.LUNA_LR.length; i++) {
        q = TB.LUNA_LR[i]; a = q[0] * D + q[1] * M + q[2] * Mm + q[3] * F;
        var e = Math.pow(E, Math.abs(q[1]));
        sl += q[4] * e * Math.sin(a); sr += q[5] * e * Math.cos(a);
    }
    for (i = 0; i < TB.LUNA_B.length; i++) {
        q = TB.LUNA_B[i];
        sb += q[4] * Math.pow(E, Math.abs(q[1])) * Math.sin(q[0] * D + q[1] * M + q[2] * Mm + q[3] * F);
    }
    var nutacion = -0.00478 * Math.sin((125.04 - 1934.136 * T) * RAD);
    var lam = L + (sl * 1e-6 + nutacion) * RAD;
    var eq = ecuatorial(lam, sb * 1e-6 * RAD, oblicuidad(t));
    return { ra: eq[0], dec: eq[1], dist: (385000.56 + sr * 1e-3) / RADIO_TIERRA,
             lam: mod(lam / RAD, 360), bet: sb * 1e-6 };      // eclípticas (grados)
}

function heliocentrico(nombre, T) {
    var p = TB.PLANETAS[nombre], v = [];
    for (var j = 0; j < 6; j++) v.push(p[0][j] + p[1][j] * T);
    var a = v[0], e = v[1], I = v[2], L = v[3], peri = v[4], nodo = v[5];
    var w = (peri - nodo) * RAD;
    var M = (mod(L - peri + 180, 360) - 180) * RAD;
    var E = M + e * Math.sin(M);
    for (var k = 0; k < 8; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    var x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E);
    var O = nodo * RAD, i = I * RAD;
    var cw = Math.cos(w), sw = Math.sin(w), cO = Math.cos(O), sO = Math.sin(O), ci = Math.cos(i);
    return [(cw * cO - sw * sO * ci) * x + (-sw * cO - cw * sO * ci) * y,
            (cw * sO + sw * cO * ci) * x + (-sw * sO + cw * cO * ci) * y,
            sw * Math.sin(i) * x + cw * Math.sin(i) * y];
}

function planeta(nombre, t) {
    var T = (dias(t) + DELTA_T / 86400) / 36525;
    var p = heliocentrico(nombre, T), q = heliocentrico('EM Bary', T);
    var x = p[0] - q[0], y = p[1] - q[1], z = p[2] - q[2];
    var lam = Math.atan2(y, x) + (1.396971 * T + 0.0003086 * T * T) * RAD;
    var dist = Math.sqrt(x * x + y * y + z * z);
    var eq = ecuatorial(lam, Math.asin(z / dist), oblicuidad(t));
    return { ra: eq[0], dec: eq[1], dist: dist };
}

// vector terrestre hacia un punto del cielo (ascensión recta, declinación)
function vectorCielo(ra, dec, t) { return vector(dec, norm180(ra - gmst(t))); }

function vectorLuna(t) {
    var m = luna(t), v = vectorCielo(m.ra, m.dec, t);
    return [v[0] * m.dist, v[1] * m.dist, v[2] * m.dist];
}

function fase(t) {
    var e = Math.acos(lim(punto(vectorSol(t), unit(vectorLuna(t)))));
    return (1 - Math.cos(e)) / 2;
}

// altura y acimut (0 = N, 90 = E); un vector largo (la Luna, en radios) se corrige de paralaje
function altAz(v, lat, lon) {
    var up = vector(lat, lon), lo = lon * RAD;
    var este = [-Math.sin(lo), Math.cos(lo), 0], norte = cruz(up, este);
    var d = punto(v, v) > 4 ? [v[0] - up[0], v[1] - up[1], v[2] - up[2]] : v;
    d = unit(d);
    return { alt: Math.asin(lim(punto(d, up))) / RAD, az: mod(Math.atan2(punto(d, este), punto(d, norte)) / RAD, 360) };
}

function eventos(cuerpo, t0, lat, lon, horas) {
    function h(t) { return altAz(cuerpo === 'sol' ? vectorSol(t) : vectorLuna(t), lat, lon).alt + 0.833; }
    var out = [], a = t0, ha = h(t0), n = (horas || 24) * 6;
    for (var k = 1; k <= n; k++) {
        var b = t0 + 600000 * k, hb = h(b);
        if ((ha < 0) !== (hb < 0)) {
            var x = a, y = b;
            for (var j = 0; j < 12; j++) { var m = x + (y - x) / 2; if ((h(m) < 0) === (ha < 0)) x = m; else y = m; }
            out.push([ha < 0 ? 'r' : 's', x]);
        }
        a = b; ha = hb;
    }
    return out;
}
