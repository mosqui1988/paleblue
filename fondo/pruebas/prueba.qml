import QtQuick
// Carga main.qml con un WallpaperItem simulado.
// qml6 -I stub prueba.qml -- w= h= salida=prefijo capturas=ms,ms rafaga=N cada=ms fin=ms cfg.Clave=valor
Window {
    id: win
    readonly property var a: {
        var o = {}, l = Qt.application.arguments, on = false
        for (var i = 0; i < l.length; i++) {
            if (l[i] === "--") { on = true; continue }
            if (!on) continue
            var k = l[i].indexOf("="); if (k > 0) o[l[i].slice(0, k)] = l[i].slice(k + 1)
        }
        return o
    }
    width: Number(a.w || 1920); height: Number(a.h || 1200)
    visible: true; color: "black"; title: "PaleBlue (prueba)"
    Loader {
        id: ld
        anchors.fill: parent
        source: "../paquete/org.paleblue.wallpaper/contents/ui/main.qml"
        onLoaded: {
            var c = {}
            for (var k in win.a) if (k.indexOf("cfg.") === 0) {
                var v = win.a[k]; c[k.slice(4)] = v === "true" ? true : (v === "false" ? false : v)
            }
            item.configuration = c
        }
    }
    function estado(p) {
        var i = ld.item
        if (!i) { console.log("ERROR: main.qml no carga"); Qt.exit(1); return }
        console.log(p, "lienzo", i.lw + "x" + i.lh, "factor", i.factor, "dpr", i.dpr, "pintadas", i.pintadas, "pausado", i.pausado, "modo", i.modo, "giro", i.giro.toFixed(1),
                    "ubic", i.ubicacion[0].toFixed(1) + "," + i.ubicacion[1].toFixed(1), "naves", Object.keys(i.vuelo).join("+"),
                    "planetas", i.astro ? i.astro.planetas.filter(function (q) { return q.visible }).map(function (q) { return q.nombre }).join("+") : "-")
    }
    function captura(nombre) {
        var s = Qt.size(win.width, win.height)       // Qt lo multiplica por la escala
        ld.item.grabToImage(function (r) { r.saveToFile(a.salida + "-" + nombre + ".png") }, s)
    }
    property var tiempos: (a.capturas || "").split(",").filter(function (s) { return s.length }).map(Number)
    property int i: 0
    property int rafaga: 0
    property real ultima: 0
    property real t0: Date.now()
    Timer {
        interval: 20; running: true; repeat: true
        onTriggered: {
            var el = Date.now() - win.t0
            if (win.i < win.tiempos.length && el >= win.tiempos[win.i]) { win.estado("captura " + win.i); win.captura(win.i); win.i++ }
            if (win.a.rafaga && win.rafaga < Number(win.a.rafaga) && el >= Number(win.a.inicio || 2000) && el - win.ultima >= Number(win.a.cada || 100)) {
                win.ultima = el; win.captura("r" + String(win.rafaga).padStart(4, "0")); win.rafaga++
            }
            if (el >= Number(win.a.fin || 4000)) { win.estado("fin"); Qt.quit() }
        }
    }
}
