// Pasos visibles de la ISS contra Heavens-Above (Roma 41.9N 12.5E, consultado el 2026-12-01).
// TLE de CelesTrak (datos públicos de la US Space Force) del 30-11-2026. Uso: node fondo/pruebas/test_iss_js.js
const I = require('./cargar.js')('iss.js');
let fallos = 0, casos = 0;
const ok = (v, q) => { casos++; if (!v) { fallos++; console.log('FALLO', q); } };
const TLE = `1 25544U 98067A   26334.87779108  .00004122  00000+0  81088-4 0  9992
2 25544  51.6310 195.1609 0007424  82.3738 277.8093 15.49664959597596`;
const p = I.pasos(TLE, Date.UTC(2026, 11, 1, 0), 41.9, 12.5, 240);
const hay = (iso, minAlt) => p.some(x => Math.abs(x.t - Date.parse(iso)) < 5 * 60000 && x.altMax >= minAlt - 3);
// Heavens-Above (CET): 1-12 17:06-17:12 (84°), 3-12 17:07-17:13 (33°), 10-12 06:38-06:43 (20°). Aquí se cuenta desde
// que el Sol baja de -6°, así que el inicio puede ir unos minutos más tarde.
ok(hay('2026-12-01T16:11:00Z', 25), 'Roma 1-12 tarde');
ok(hay('2026-12-03T16:10:00Z', 28), 'Roma 3-12 tarde');
ok(hay('2026-12-10T05:38:40Z', 18), 'Roma 10-12 madrugada');
// pasos de día o bajos (Heavens-Above: 1-12 10:37 de día, 5-12 17:08 a 12°) no salen
ok(!p.some(x => Math.abs(x.t - Date.parse('2026-12-01T09:37:00Z')) < 10 * 60000), 'de día no se ve');
ok(!p.some(x => Math.abs(x.t - Date.parse('2026-12-05T16:09:00Z')) < 10 * 60000), 'paso bajo (12°) descartado');
ok(p.length === 3, 'Roma: 3 pasos visibles en 10 días, salen ' + p.length);
ok(I.pasos('basura', Date.now(), 0, 0, 1).length === 0, 'TLE roto: sin pasos y sin error');
console.log(casos, 'casos,', fallos, 'fallos');
process.exit(fallos ? 1 : 0);
