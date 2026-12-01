.pragma library
.import "astro.js" as A
// PaleBlue: calendario del cielo, sin red. Lunas llenas y nuevas, eclipses (y si se ven desde tu
// ciudad) y lluvias de estrellas. Probado contra la NASA (eclipses 2026-2030) en pruebas/test_cielo_js.js.

// Lluvias de estrellas principales: calendario de la IMO 2026 (máximo por longitud del Sol, así vale
// para cualquier año), ZHR = meteoros por hora en cielo ideal con el radiante en el cénit.
var LLUVIAS = [
    { id: 'QUA', es: 'CUADRÁNTIDAS', en: 'QUADRANTIDS', it: 'QUADRANTIDI', de: 'QUADRANTIDEN', fr: 'QUADRANTIDES', pt: 'QUADRÂNTIDAS', sol: 283.15, zhr: 80 },
    { id: 'LYR', es: 'LÍRIDAS', en: 'LYRIDS', it: 'LIRIDI', de: 'LYRIDEN', fr: 'LYRIDES', pt: 'LÍRIDAS', sol: 32.32, zhr: 18 },
    { id: 'ETA', es: 'ETA ACUÁRIDAS', en: 'ETA AQUARIIDS', it: 'ETA AQUARIDI', de: 'ETA-AQUARIIDEN', fr: 'ÊTA AQUARIDES', pt: 'ETA AQUÁRIDAS', sol: 45.5, zhr: 50 },
    { id: 'PER', es: 'PERSEIDAS', en: 'PERSEIDS', it: 'PERSEIDI', de: 'PERSEIDEN', fr: 'PERSÉIDES', pt: 'PERSEIDAS', sol: 140.0, zhr: 100 },
    { id: 'ORI', es: 'ORIÓNIDAS', en: 'ORIONIDS', it: 'ORIONIDI', de: 'ORIONIDEN', fr: 'ORIONIDES', pt: 'ORIÓNIDAS', sol: 208, zhr: 20 },
    { id: 'LEO', es: 'LEÓNIDAS', en: 'LEONIDS', it: 'LEONIDI', de: 'LEONIDEN', fr: 'LÉONIDES', pt: 'LEÓNIDAS', sol: 235.27, zhr: 15 },
    { id: 'GEM', es: 'GEMÍNIDAS', en: 'GEMINIDS', it: 'GEMINIDI', de: 'GEMINIDEN', fr: 'GÉMINIDES', pt: 'GEMÍNIDAS', sol: 262.2, zhr: 150 }
];

var H = 3600000, DIA = 86400000;

function elongacion(t) { return A.mod(A.luna(t).lam - A.sol(t).lam, 360); }   // 0 nueva, 180 llena

// instante en que f(t) (ángulo 0..360) pasa por `obj`, buscando desde t0 hacia delante
function cruce(f, obj, t0, paso, hasta) {
    var d0 = A.norm180(f(t0) - obj);
    for (var t = t0 + paso; t <= hasta; t += paso) {
        var d1 = A.norm180(f(t) - obj);
        if (d0 < 0 && d1 >= 0 && d1 - d0 < 90) {
            var a = t - paso, b = t;
            for (var i = 0; i < 30; i++) { var m = (a + b) / 2; if (A.norm180(f(m) - obj) < 0) a = m; else b = m; }
            return (a + b) / 2;
        }
        d0 = d1;
    }
    return null;
}

// separación aparente Sol-Luna vista desde (lat, lon) y altura del Sol, en grados
function separacion(t, lat, lon) {
    var s = A.altAz(A.vectorSol(t), lat, lon), l = A.altAz(A.vectorLuna(t), lat, lon);
    var r = Math.PI / 180;
    var c = Math.sin(s.alt * r) * Math.sin(l.alt * r) + Math.cos(s.alt * r) * Math.cos(l.alt * r) * Math.cos((s.az - l.az) * r);
    return { sep: Math.acos(A.lim(c)) / r, altSol: s.alt, altLuna: l.alt };
}

// ¿se ve el eclipse de Sol desde aquí? Busca ±3 h alrededor de la luna nueva la menor separación
function solarAqui(t, lat, lon) {
    var mejor = null;
    for (var dt = -3 * H; dt <= 3 * H; dt += 5 * 60000) {
        var x = separacion(t + dt, lat, lon);
        if (x.altSol > 0 && (!mejor || x.sep < mejor.sep)) { mejor = x; mejor.t = t + dt; }
    }
    if (!mejor || mejor.sep > 0.53) return null;                    // radios del Sol y la Luna ~0,53°
    return { t: mejor.t, cubierto: Math.max(0, Math.min(1, (0.53 - mejor.sep) / 0.53)) };
}

// separación angular (grados) entre dos puntos (ra, dec en grados)
function sepRaDec(a, b) {
    var r = Math.PI / 180;
    var c = Math.sin(a.dec * r) * Math.sin(b.dec * r) + Math.cos(a.dec * r) * Math.cos(b.dec * r) * Math.cos((a.ra - b.ra) * r);
    return Math.acos(A.lim(c)) / r;
}
var BRILLANTES = ['Venus', 'Jupiter', 'Mars', 'Saturn', 'Mercury'];
var SUPERLUNA_KM = 360000;          // luna llena más cerca que esto (distancia al centro de la Tierra)

// mínimos de separación < umbral, buscando cada `paso`; solo si los dos están a más de 20° del Sol (se ven)
function acercamientos(fa, fb, t0, fin, paso, umbral) {
    var out = [], s0 = null, s1 = sepRaDec(fa(t0), fb(t0));
    for (var t = t0 + paso; t <= fin; t += paso) {
        var s2 = sepRaDec(fa(t), fb(t));
        if (s0 !== null && s1 < s0 && s1 <= s2 && s1 < umbral + 1) {
            var a = t - 2 * paso, b = t;                             // afina el mínimo (sección dorada sencilla)
            for (var i = 0; i < 30; i++) {
                var m1 = a + (b - a) / 3, m2 = b - (b - a) / 3;
                if (sepRaDec(fa(m1), fb(m1)) < sepRaDec(fa(m2), fb(m2))) b = m2; else a = m1;
            }
            var tm = (a + b) / 2, sm = sepRaDec(fa(tm), fb(tm)), so = A.sol(tm), sol = { ra: so.ra, dec: so.dec };
            if (sm < umbral && sepRaDec(fa(tm), sol) > 20 && sepRaDec(fb(tm), sol) > 20) out.push({ t: tm, sep: sm });
        }
        s0 = s1; s1 = s2;
    }
    return out;
}

// Eventos desde t0 durante `dias`. Cada uno: { t, tipo, nombre?, zhr?, visible?, ... }
// tipos: llena (superluna: true), nueva, eclipse-luna, eclipse-sol, lluvia, estacion (cual: primavera|verano|
// otono|invierno, solsticio: bool), conjuncion (a, b: 'Moon' o nombre de planeta, sep en grados)
function proximos(t0, lat, lon, dias) {
    var fin = t0 + dias * DIA, out = [];
    [['nueva', 0], ['llena', 180]].forEach(function (f) {
        var t = t0;
        while (true) {
            var c = cruce(elongacion, f[1], t, 12 * H, fin);
            if (c === null) break;
            out.push({ t: c, tipo: f[0], superluna: f[0] === 'llena' && A.luna(c).dist * A.RADIO_TIERRA < SUPERLUNA_KM });
            var b = Math.abs(A.luna(c).bet);
            if (f[0] === 'llena' && b < 1.55)        // también penumbrales
                out.push({ t: c, tipo: 'eclipse-luna', visible: A.altAz(A.vectorLuna(c), lat, lon).alt > 0 });
            if (f[0] === 'nueva' && b < 1.55) {
                var aqui = solarAqui(c, lat, lon);
                out.push({ t: aqui ? aqui.t : c, tipo: 'eclipse-sol', visible: !!aqui, cubierto: aqui ? aqui.cubierto : 0 });
            }
            t = c + 5 * DIA;
        }
    });
    LLUVIAS.forEach(function (ll) {
        // la IMO da la longitud del Sol en J2000; la de A.sol es de la fecha (precesión: 50,3" al año)
        var c = cruce(function (t) { return A.sol(t).lam - 0.013972 * A.dias(t) / 365.25; }, ll.sol, t0, DIA / 2, fin);
        if (c !== null) out.push({ t: c, tipo: 'lluvia', id: ll.id, lluvia: ll, zhr: ll.zhr });
    });
    // estaciones: el Sol cruza 0°, 90°, 180°, 270° de longitud; en el hemisferio sur, al revés
    var norte = ['primavera', 'verano', 'otono', 'invierno'], sur = ['otono', 'invierno', 'primavera', 'verano'];
    [0, 90, 180, 270].forEach(function (l, i) {
        var c = cruce(function (t) { return A.sol(t).lam; }, l, t0, DIA, fin);
        if (c !== null) out.push({ t: c, tipo: 'estacion', cual: (lat >= 0 ? norte : sur)[i], solsticio: i % 2 === 1 });
    });
    // conjunciones: la Luna junto a un planeta brillante (< 2°) y dos planetas juntos (< 1,5°)
    function fLuna(t) { var l = A.luna(t); return { ra: l.ra, dec: l.dec }; }
    function fPlan(n) { return function (t) { var p = A.planeta(n, t); return { ra: p.ra, dec: p.dec }; }; }
    BRILLANTES.slice(0, 4).forEach(function (n) {
        acercamientos(fLuna, fPlan(n), t0, fin, 2 * H, 2).forEach(function (x) { out.push({ t: x.t, tipo: 'conjuncion', a: 'Moon', b: n, sep: x.sep }); });
    });
    for (var i = 0; i < BRILLANTES.length; i++) for (var j = i + 1; j < BRILLANTES.length; j++) {
        var a = BRILLANTES[i], b = BRILLANTES[j];
        acercamientos(fPlan(a), fPlan(b), t0, fin, 12 * H, 1.5).forEach(function (x) { out.push({ t: x.t, tipo: 'conjuncion', a: a, b: b, sep: x.sep }); });
    }
    out.sort(function (a, b) { return a.t - b.t; });
    return out;
}

// Planetas que se ven esta noche desde (lat, lon): los que pasan de 10° de altura con el Sol por debajo
// de -6°, entre t0 y 18 h después (cada 20 min). Devuelve nombres, del más brillante al menos.
function visiblesEstaNoche(t0, lat, lon) {
    var vistos = {};
    for (var t = t0; t <= t0 + 18 * H; t += 20 * 60000) {
        if (A.altAz(A.vectorSol(t), lat, lon).alt > -6) continue;
        BRILLANTES.forEach(function (n) {
            var p = A.planeta(n, t);
            if (!vistos[n] && A.altAz(A.vectorCielo(p.ra, p.dec, t), lat, lon).alt > 10) vistos[n] = true;
        });
    }
    return BRILLANTES.filter(function (n) { return vistos[n]; });
}
