.pragma library
.import "astro.js" as A
.import "sgp4.js" as S
// PaleBlue: pasos visibles de la ISS sobre tu ciudad, a partir de su órbita (TLE de CelesTrak) con SGP4.
// Se ve cuando: está a más de 10° de altura, en tu cielo ya es de noche (Sol por debajo de -6°) y la ISS
// está al sol (fuera de la sombra de la Tierra). Sin red una vez descargada la órbita.

var sat = S.satellite;
var RAD = Math.PI / 180, RT = 6378.137;

function satrec(tle) {
    var l = String(tle).split(/\r?\n/).map(function (x) { return x.trim(); }).filter(function (x) { return /^[12] /.test(x); });
    if (l.length < 2) return null;
    try { var r = sat.twoline2satrec(l[0], l[1]); return r && !r.error ? r : null; } catch (e) { return null; }
}

// dirección del Sol en el mismo sistema que la ISS (ecuatorial, de la fecha)
function solEci(t) {
    var s = A.sol(t), ra = s.ra * RAD, de = s.dec * RAD;
    return [Math.cos(de) * Math.cos(ra), Math.cos(de) * Math.sin(ra), Math.sin(de)];
}
// ¿la ISS está en la sombra de la Tierra? (sombra cilíndrica: de sobra para esto)
function enSombra(r, s) {
    var d = r.x * s[0] + r.y * s[1] + r.z * s[2];
    if (d > 0) return false;
    var px = r.x - d * s[0], py = r.y - d * s[1], pz = r.z - d * s[2];
    return Math.sqrt(px * px + py * py + pz * pz) < RT;
}

// estado en el instante t: altura (grados) sobre (lat, lon) y si se ve
function estado(rec, t, lat, lon) {
    var f = new Date(t), pv = sat.propagate(rec, f);
    if (!pv || !pv.position || typeof pv.position !== 'object') return null;
    var gmst = sat.gstime(f);
    var obs = { latitude: lat * RAD, longitude: lon * RAD, height: 0 };
    var la = sat.ecfToLookAngles(obs, sat.eciToEcf(pv.position, gmst));
    var alt = la.elevation / RAD;
    var visible = alt > 10 && A.altAz(A.vectorSol(t), lat, lon).alt < -6 && !enSombra(pv.position, solEci(t));
    return { alt: alt, visible: visible };
}

// Pasos visibles en las próximas `horas`: [{ t (inicio visible), fin, altMax }], solo los que suben de 20°.
function pasos(tle, t0, lat, lon, horas) {
    var rec = satrec(tle), out = [], paso = 20000, actual = null;
    if (!rec) return out;
    for (var t = t0; t <= t0 + (horas || 72) * 3600000; t += paso) {
        var e = estado(rec, t, lat, lon);
        if (!e) continue;
        if (e.visible) {
            if (!actual) actual = { t: t, fin: t, altMax: e.alt };
            actual.fin = t; actual.altMax = Math.max(actual.altMax, e.alt);
        } else if (actual) {
            if (actual.altMax >= 20 && actual.fin - actual.t >= 60000) out.push(actual);
            actual = null;
        }
    }
    if (actual && actual.altMax >= 20) out.push(actual);
    return out;
}
