// Astronomía del fondo contra JPL Horizons (sin red). Uso: node fondo/pruebas/test_astro_js.js
const fs = require('fs'), path = require('path');
const A = require('./cargar.js')('astro.js');
const REF = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'pruebas', 'referencias.json')));
const peor = {}; let fallos = 0, casos = 0;
function mira(clave, err, tol) {
    casos++; peor[clave] = Math.max(peor[clave] || 0, err);
    if (!(err < tol)) { fallos++; if (fallos < 10) console.log('FALLO', clave, err); }
}
const sep = (a, b) => Math.acos(Math.max(-1, Math.min(1, A.punto(a, b)))) * 180 / Math.PI;
for (const [nombre, filas] of Object.entries(REF.posiciones))
    for (const [s, ra, dec] of filas) {
        const t = Date.parse(s);
        const c = nombre === 'sol' ? A.sol(t) : nombre === 'luna' ? A.luna(t) : A.planeta(nombre, t);
        mira(nombre + ' (grados)', sep(A.vector(c.dec, c.ra), A.vector(dec, ra)),
             nombre === 'sol' ? 0.03 : nombre === 'luna' ? 0.05 : 0.25);
    }
for (const [s, f] of REF.fase) mira('fase', Math.abs(A.fase(Date.parse(s)) - f), 0.01);
for (const c of REF.eventos) {
    const t0 = Date.parse(c.desde + 'T00:00Z');
    const mios = A.eventos(c.cuerpo, t0 - 3600000, c.lat, c.lon, 26);
    for (const [tipo, cuando] of c.eventos) {
        const d = mios.filter(e => e[0] === tipo).map(e => Math.abs(e[1] - Date.parse(cuando)) / 60000);
        mira(c.cuerpo + ' salida/puesta (min)', d.length ? Math.min(...d) : 1e9, c.cuerpo === 'sol' ? 2 : 5);
    }
    for (const [k, t] of mios)
        if (t > t0 + 600000 && t < t0 + 85800000)
            mira(c.cuerpo + ' evento de sobra', c.eventos.some(([tp, q]) => tp === k && Math.abs(t - Date.parse(q)) < 600000) ? 0 : 1, 0.5);
}
for (const [k, v] of Object.entries(peor)) console.log('peor', k, v.toFixed(3));
console.log(casos, 'casos,', fallos, 'fallos');
process.exit(fallos || casos < 100 ? 1 : 0);
