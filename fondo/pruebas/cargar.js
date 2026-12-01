// Carga las bibliotecas QML (.pragma library / .import) en node para probarlas.
const fs = require('fs'), path = require('path'), vm = require('vm');
const CODE = path.join(__dirname, '..', 'paquete', 'org.paleblue.wallpaper', 'contents', 'code');
const cache = {};
function cargar(nombre) {
    if (cache[nombre]) return cache[nombre];
    const ctx = vm.createContext({ Math, Date, console });
    const fuente = fs.readFileSync(path.join(CODE, nombre), 'utf8')
        .replace(/^\.pragma library$/m, '')
        .replace(/^\.import "([^"]+)" as (\w+)$/gm, (_, f, id) => { ctx[id] = cargar(f); return ''; });
    vm.runInContext(fuente, ctx, { filename: nombre });
    return (cache[nombre] = ctx);
}
module.exports = cargar;
