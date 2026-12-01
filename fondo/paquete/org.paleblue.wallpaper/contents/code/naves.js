.pragma library
// Naves, cometa y estrellas fugaces. Todo DECORATIVO: no son posiciones reales.
// Periodos primos entre sí para que no se note el bucle. s = segundos desde que arrancó el fondo.

var LISTA = [
    { id: 'satelite',      periodo: 211,  desfase: 6,    dura: 70 },
    { id: 'fugaz',         periodo: 47,   desfase: 18,   dura: 1.2 },
    { id: 'iss',           periodo: 677,  desfase: 45,   dura: 60 },
    { id: 'transbordador', periodo: 1409, desfase: 420,  dura: 80 },
    { id: 'cometa',        periodo: 2503, desfase: 900,  dura: 260 }
];

function azar(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

// avance 0..1 del paso en curso, o -1 si ahora no está; forzada: siempre en marcha
function avance(e, s, acelera, forzada) {
    var per = forzada ? e.dura : Math.max(e.periodo / acelera, e.dura * 1.5);
    var x = s - (forzada ? 0 : e.desfase / acelera);
    if (x < 0) return { p: -1, ciclo: 0 };
    var c = Math.floor(x / per), p = (x - c * per) / e.dura;
    return { p: p <= 1 ? p : -1, ciclo: c };
}

// esquina superior izquierda del dibujo, en píxeles enteros
function posicion(id, p, ciclo, lw, lh) {
    var x, y;
    if (id === 'iss') { x = -30 + p * (lw + 60); y = lh * (0.20 + 0.30 * p - 0.10 * Math.sin(Math.PI * p)); }
    else if (id === 'satelite') { x = lw * (0.02 + 0.10 * azar(ciclo)) + p * lw * 0.55; y = -8 + p * lh * (0.35 + 0.4 * azar(ciclo + 7)); }
    else if (id === 'transbordador') { x = -32 + p * lw * 0.80; y = lh * 0.78 - p * lh * 0.86; }
    else if (id === 'cometa') { x = lw * (0.04 + 0.22 * p); y = lh * (0.10 + 0.07 * p); }
    else { x = lw * (0.04 + 0.45 * azar(ciclo)) + p * 90; y = lh * (0.04 + 0.35 * azar(ciclo + 3)) + p * 45; }
    return [Math.round(x), Math.round(y)];
}
