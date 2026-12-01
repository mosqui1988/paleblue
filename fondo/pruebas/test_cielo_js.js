// Calendario del cielo contra fuentes oficiales. Uso: node fondo/pruebas/test_cielo_js.js
// Eclipses: NASA GSFC (SEdecade2021 / LEdecade2021), 2026-2030. Lluvias: IMO, calendario 2026.
const C = require('./cargar.js')('cielo.js');
let fallos = 0, casos = 0;
const ok = (v, q) => { casos++; if (!v) { fallos++; console.log('FALLO', q); } };
const SOL = ['2026-02-17T12:13', '2026-08-12T17:47', '2027-02-06T16:00', '2027-08-02T10:07', '2028-01-26T15:08',
             '2028-07-22T02:56', '2029-01-14T17:13', '2029-06-12T04:06', '2029-07-11T15:37', '2029-12-05T15:03',
             '2030-06-01T06:29', '2030-11-25T06:51'];
const LUNA = ['2026-03-03T11:34', '2026-08-28T04:14', '2027-02-20T23:14', '2027-07-18T16:04', '2027-08-17T07:14',
              '2028-01-12T04:14', '2028-07-06T18:20', '2028-12-31T16:53', '2029-06-26T03:23', '2029-12-20T22:43',
              '2030-06-15T18:34', '2030-12-09T22:28'];
const VAL = [40.42, -3.70];
const ev = C.proximos(Date.UTC(2026, 0, 1), VAL[0], VAL[1], 365 * 5);
for (const [lista, tipo] of [[SOL, 'eclipse-sol'], [LUNA, 'eclipse-luna']]) {
    const mios = ev.filter(e => e.tipo === tipo);
    ok(mios.length === lista.length, `${tipo}: ${mios.length} encontrados, NASA ${lista.length}`);
    for (const f of lista) {
        const t = Date.parse(f + 'Z'), cerca = mios.find(e => Math.abs(e.t - t) < 6 * 3600000);
        ok(!!cerca, `${tipo} ${f} no encontrado`);
    }
}
// visibles desde Madrid (NASA: regiones de visibilidad)
const vis = d => { const e = ev.find(x => x.tipo === 'eclipse-sol' && Math.abs(x.t - Date.parse(d + 'Z')) < 8 * 3600000); return e && e.visible; };
ok(vis('2026-08-12T17:47'), 'eclipse 12-08-2026 visible en Madrid');
ok(vis('2027-08-02T10:07'), 'eclipse 02-08-2027 visible en Madrid');
ok(vis('2028-01-26T15:08'), 'eclipse 26-01-2028 visible en Madrid');
ok(!vis('2026-02-17T12:13'), 'eclipse 17-02-2026 NO visible en Madrid');
ok(!vis('2028-07-22T02:56'), 'eclipse 22-07-2028 NO visible en Madrid');
ok(!vis('2029-06-12T04:06'), 'eclipse 12-06-2029 NO visible en Madrid');
// lluvias 2026 (IMO): fecha del máximo
const LL = { QUA: '2026-01-03', LYR: '2026-04-22', ETA: '2026-05-06', PER: '2026-08-13', ORI: '2026-10-21', LEO: '2026-11-17', GEM: '2026-12-14' };
for (const [id, d] of Object.entries(LL)) {
    const e = ev.find(x => x.tipo === 'lluvia' && x.id === id && new Date(x.t).getUTCFullYear() === 2026);
    ok(e && Math.abs(e.t - Date.parse(d + 'T12:00Z')) < 0.75 * 86400000, `lluvia ${id} ${d}: ${e && new Date(e.t).toISOString()}`);
}
// estaciones 2026 (USNO, Earth's Seasons): ±20 min. Hemisferio norte y sur.
const EST = [['2026-03-20T14:46', 'primavera'], ['2026-06-21T08:24', 'verano'], ['2026-09-23T00:05', 'otono'], ['2026-12-21T20:50', 'invierno']];
const ev26 = C.proximos(Date.UTC(2026, 0, 1), VAL[0], VAL[1], 365);
for (const [f, cual] of EST) {
    const e = ev26.find(x => x.tipo === 'estacion' && Math.abs(x.t - Date.parse(f + 'Z')) < 20 * 60000);
    ok(!!e && e.cual === cual, `estación ${f} ${cual}`);
}
const sur = C.proximos(Date.UTC(2026, 0, 1), -33.9, 151.2, 365).find(x => x.tipo === 'estacion' && x.solsticio);
ok(sur && sur.cual === 'invierno', 'Sídney: el solsticio de junio es invierno');
// superluna: la llena del 24-12-2026 es la más cercana del año; la del 29-06-2026 (apogeo) no
const llenas = ev26.filter(x => x.tipo === 'llena');
const llena = d => llenas.find(x => Math.abs(x.t - Date.parse(d + 'Z')) < 2 * 86400000);
ok(llena('2026-12-24T01:28') && llena('2026-12-24T01:28').superluna, 'superluna 24-12-2026');
ok(llena('2026-06-29T23:57') && !llena('2026-06-29T23:57').superluna, 'la llena de junio 2026 no es superluna');
// conjunciones: separaciones dentro del umbral y nunca cerca del Sol
const conj = ev26.filter(x => x.tipo === 'conjuncion');
ok(conj.length > 0 && conj.length < 40, `conjunciones 2026: ${conj.length}`);
ok(conj.every(x => x.sep < (x.a === 'Moon' ? 2 : 1.5)), 'separaciones bajo el umbral');
// planetas visibles: lista de nombres conocidos
ok(C.visiblesEstaNoche(Date.UTC(2026, 11, 1, 17), VAL[0], VAL[1]).every(n => C.BRILLANTES.includes(n)), 'visibles esta noche');
console.log(casos, 'casos,', fallos, 'fallos');
process.exit(fallos ? 1 : 0);
