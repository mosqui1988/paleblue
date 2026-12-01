.pragma library
.import "astro.js" as A
// Geometría de la escena para un instante: lo que el shader necesita y dónde va cada cosa.

var DIST = 2.2;
var DONDE = [-0.60, 0.29];       // posición del usuario en el disco
var LUNA_ESCALA = 2.5;

function disposicion(lw, lh) {
    var k = lh / 600, R = 900 * k;
    var cx = lw + 220 * k, cy = lh - 40 * k;
    return { lw: lw, lh: lh, k: k, R: R, CX: cx, CY: cy, F: R / Math.tan(Math.asin(1 / DIST)),
             ux: Math.round(cx + DONDE[0] * R), uy: Math.round(cy - DONDE[1] * R) };
}

function mm(a, b) {
    var o = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) for (var k = 0; k < 3; k++) o[i][j] += a[i][k] * b[k][j];
    return o;
}
function mv(m, v) { return [A.punto(m[0], v), A.punto(m[1], v), A.punto(m[2], v)]; }
function tr(m) { return [[m[0][0], m[1][0], m[2][0]], [m[0][1], m[1][1], m[2][1]], [m[0][2], m[1][2], m[2][2]]]; }
function rotz(g) { var a = g * A.RAD; return [[Math.cos(a), -Math.sin(a), 0], [Math.sin(a), Math.cos(a), 0], [0, 0, 1]]; }
function rotacion(a, b) {
    var v = A.cruz(a, b), s = Math.sqrt(A.punto(v, v)), c = A.punto(a, b), I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
    if (s < 1e-9) return I;
    var k = [[0, -v[2] / s, v[1] / s], [v[2] / s, 0, -v[0] / s], [-v[1] / s, v[0] / s, 0]], k2 = mm(k, k);
    for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) I[i][j] += s * k[i][j] + (1 - c) * k2[i][j];
    return I;
}

// matriz cámara -> Tierra: el usuario queda en DONDE, con el norte hacia arriba
function camara(lat, lon, d) {
    var up = A.vector(lat, lon), lo = lon * A.RAD;
    var este = [-Math.sin(lo), Math.cos(lo), 0], norte = A.cruz(up, este);
    var m0 = tr([este, norte, up]);
    var r = A.unit([(d.ux - d.CX) / d.F, (d.CY - d.uy) / d.F, -1]);
    var od = DIST * r[2], t = -od - Math.sqrt(Math.max(od * od - (DIST * DIST - 1), 0));
    var q = [t * r[0], t * r[1], DIST + t * r[2]];
    return mm(m0, rotacion(q, [0, 0, 1]));
}

function enVentana(alt, az, d, margen) {
    var y = (560 - Math.max(alt, -8) / 90 * 520) * d.k + (d.lh - 600 * d.k);
    var borde = d.CX - Math.sqrt(Math.max(d.R * d.R - (y - d.CY) * (y - d.CY), 0));
    var xe = borde + 30 * d.k, xo = 70 * d.k;
    // sale por detrás del borde; a partir de 15° de altura nunca queda escondido tras el planeta
    var hueco = margen === undefined ? 24 * d.k : margen;
    var x = Math.min(xe + (az - 90) / 180 * (xo - xe), xe - (30 * d.k + hueco) * Math.min(Math.max(alt, 0) / 15, 1));
    return [x, y];
}

// si el Sol pasa por el norte (hemisferio sur) se mira al norte: el este sigue a la derecha
function azPantalla(az, lat, decSol) { return lat > decSol ? az : A.mod(180 - az, 360); }

function capaNubes(dias, k) {
    var f = dias / 3 + k / 2, ciclo = Math.floor(f);
    return [(f - ciclo) * 3, 1 - Math.abs(2 * (f - ciclo) - 1), ((ciclo * 2 + k) % 9973) * 13];
}

var PLANETAS = {                  // número de dibujo en planetas.png, medio ancho y medio alto
    Mercury: [1, 3, 3], Venus: [2, 5, 5], Mars: [3, 4, 4], Jupiter: [4, 7, 7],
    Saturn: [5, 12, 6], Uranus: [6, 4, 7], Neptune: [7, 4, 4]
};

// t en ms UTC; factorNubes acelera las nubes (a velocidad real no se verían moverse)
function calcula(t, lat, lon, d, factorNubes) {
    var up = A.vector(lat, lon);
    var M = camara(lat, lon, d), G = rotz(A.gmst(t)), GM = mm(G, M), Mt = tr(M);
    var s = A.vectorSol(t), decSol = A.sol(t).dec;
    var o = { M: M, GM: GM, sol: s, usuario: up };

    var hs = A.altAz(s, lat, lon);
    var ps = hs.alt > -3 ? enVentana(hs.alt, azPantalla(hs.az, lat, decSol), d) : null;
    o.altSol = hs.alt;
    o.solP = ps ? [ps[0], ps[1], 1, hs.alt] : [0, 0, 0, hs.alt];

    var lv = A.vectorLuna(t);
    var lc = mv(Mt, lv); lc[2] -= DIST;
    var hl = A.altAz(lv, lat, lon);
    var rl = d.F * 0.2725 / Math.sqrt(A.punto(lc, lc)) * LUNA_ESCALA;
    var pl = hl.alt > -3 ? enVentana(hl.alt, azPantalla(hl.az, lat, decSol), d, rl + 8 * d.k) : null;
    var w = A.unit([lv[0] - up[0], lv[1] - up[1], lv[2] - up[2]]), uw = A.punto(up, w);
    var arriba = A.unit([up[0] - uw * w[0], up[1] - uw * w[1], up[2] - uw * w[2]]);
    var este = A.unit(A.cruz(arriba, w));
    var base = [este, arriba, [-w[0], -w[1], -w[2]]];
    var norte = mv(base, [0, 0, 1]);
    o.lunaL = mv(base, s);
    o.lunaU = A.unit(lv);
    o.fase = A.fase(t);
    o.lunaP = pl ? [pl[0], pl[1], rl, Math.atan2(norte[0], norte[1])] : [0, 0, 0, 0];

    var dias = A.dias(t);
    var dn = A.mod(dias * factorNubes, 3000);
    o.capaA = capaNubes(dn, 0); o.capaB = capaNubes(dn, 1);
    var f = new Date(t);
    o.diaAno = Math.floor((t - Date.UTC(f.getUTCFullYear(), 0, 1)) / 86400000) + 1;
    o.aurora = A.mod(dn * 0.8, 256);

    o.planetas = [];
    for (var i = 0; i < A.NOMBRES_PLANETAS.length; i++) {
        var n = A.NOMBRES_PLANETAS[i], p = A.planeta(n, t), est = PLANETAS[n];
        var h = A.altAz(A.vectorCielo(p.ra, p.dec, t), lat, lon);
        var pos = h.alt > 0 ? enVentana(h.alt, azPantalla(h.az, lat, decSol), d) : null;
        var visible = !!pos && pos[0] > est[1] + 2 && pos[0] < d.lw - est[1] - 2 && pos[1] > est[2] + 2 && pos[1] < d.lh - est[2] - 2
            && Math.hypot(pos[0] - d.CX, pos[1] - d.CY) > d.R + est[1] + 2
            && !(ps && Math.hypot(pos[0] - ps[0], pos[1] - ps[1]) < 70 * d.k)
            && !(pl && Math.hypot(pos[0] - pl[0], pos[1] - pl[1]) < rl + est[1] + 2);
        o.planetas.push({ nombre: n, visible: visible, x: visible ? Math.floor(pos[0]) : 0, y: visible ? Math.floor(pos[1]) : 0,
                          tam: visible ? est[0] : 0, sw: est[1], sh: est[2], alt: h.alt, az: h.az });
    }
    return o;
}

// "+3928-00022" (ISO 6709, como en zone1970.tab) -> [lat, lon]
function iso6709(s) {
    var m = /^([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?$/.exec(s.trim());
    if (!m) return null;
    var lat = (+m[2] + m[3] / 60 + (+m[4] || 0) / 3600) * (m[1] === '-' ? -1 : 1);
    var lon = (+m[6] + m[7] / 60 + (+m[8] || 0) / 3600) * (m[5] === '-' ? -1 : 1);
    return [lat, lon];
}
