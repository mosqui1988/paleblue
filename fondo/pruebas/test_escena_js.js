// Comprueba dónde cae cada cosa. Uso: node fondo/pruebas/test_escena_js.js
const cargar = require('./cargar.js');
const E = cargar('escena.js'), A = cargar('astro.js');
let fallos = 0, casos = 0;
const ok = (v, que) => { casos++; if (!v) { fallos++; if (fallos < 8) console.log('FALLO', que); } };
const lugares = [[40.42, -3.70], [35.68, 139.69], [-34.6, -58.38], [-33.87, 151.21], [64.15, -21.94], [-0.18, -78.47], [-18.14, 178.44]];
for (const [lw, lh] of [[960, 600], [1280, 720], [960, 540], [1366, 768], [1720, 720]]) {
    const d = E.disposicion(lw, lh);
    // el usuario cae dentro de la pantalla y su punto del globo es el suyo
    ok(d.ux > 0 && d.ux < lw && d.uy > 0 && d.uy < lh, 'usuario fuera ' + lw);
    for (const [lat, lon] of lugares) {
        const M = E.camara(lat, lon, d);
        const r = A.unit([(d.CX - 0.60 * d.R - d.CX) / d.F, 0.29 * d.R / d.F, -1]);
        const od = E.DIST * r[2], t = -od - Math.sqrt(od * od - (E.DIST ** 2 - 1));
        const p = [t * r[0], t * r[1], E.DIST + t * r[2]];
        const nt = [0, 1, 2].map(i => A.punto(M[i], p));
        ok(A.punto(nt, A.vector(lat, lon)) > 0.99999, `usuario mal centrado ${lat},${lon}`);
        // Sol y Luna: por encima de 15° siempre fuera del planeta y dentro de la pantalla en vertical
        for (let h = 0; h < 24 * 30; h += 7) {
            const ms = Date.UTC(2027, (h / 24 | 0) % 12, 1) + h * 3600000;
            const o = E.calcula(ms, lat, lon, d, 120);
            for (const [quien, alt, pos, radio] of [['sol', o.altSol, o.solP, 6 * d.k],
                    ['luna', A.altAz(A.vectorLuna(ms), lat, lon).alt, o.lunaP, o.lunaP[2]]]) {
                if (alt <= 15) continue;
                const [x, y] = pos;
                ok(Math.hypot(x - d.CX, y - d.CY) >= d.R + radio - 1, `${quien} tapado alt ${alt.toFixed(0)} ${lat}`);
                ok(y > 0 && y < lh, `${quien} fuera en vertical alt ${alt.toFixed(0)} y ${y.toFixed(0)}`);
            }
        }
    }
}
ok(JSON.stringify(E.iso6709('+4024-00341').map(v => v.toFixed(2))) === '["40.40","-3.68"]', 'iso6709 corto');
ok(JSON.stringify(E.iso6709('-335200+1511300').map(v => v.toFixed(2))) === '["-33.87","151.22"]', 'iso6709 largo');
ok(E.iso6709('') === null, 'iso6709 vacío');
console.log(casos, 'casos,', fallos, 'fallos');
process.exit(fallos ? 1 : 0);
