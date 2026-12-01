// Prueba del viaje: arranca en casa y a los 3 s pone Destino (como haría el widget). Captura en ráfaga.
// qml6 -I stub viaje.qml -- salida=prefijo destino="lat;lon;NOMBRE" fin=ms
import QtQuick
Window {
    id: win
    width: Number(a.w || 960); height: Number(a.h || 600); visible: true
    property var a: { var o = {}; Qt.application.arguments.forEach(function (x) { var i = x.indexOf("="); if (i > 0) o[x.slice(0, i)] = x.slice(i + 1) }); return o }
    Loader { id: ld; anchors.fill: parent; source: "../paquete/org.paleblue.wallpaper/contents/ui/main.qml"
             onLoaded: item.configuration = { Pausar: false, MarcaAqui: false, Latitud: win.a.lat || "", Longitud: win.a.lon || "" } }
    property real t0: Date.now()
    property int n: 0
    Timer { interval: Number(win.a.cada || 250); running: true; repeat: true
        onTriggered: {
            var el = Date.now() - win.t0, i = ld.item
            if (el > 3000 && i.configuration.Destino === undefined) i.configuration = { Pausar: false, MarcaAqui: false, Latitud: win.a.lat || "", Longitud: win.a.lon || "", Destino: win.a.destino }
            if (el > 2500 && win.n % 1 === 0) i.grabToImage(function (r) { r.saveToFile(win.a.salida + "-" + String(win.n).padStart(3, "0") + ".png") })
            if (el > 2500 && win.n % 2 === 0) console.log("t", el, "viajando", i.viajando, "dura", i.duraViaje, "ini", i.inicioViaje > 0 ? el - (i.inicioViaje - win.t0) : -1, "desde", JSON.stringify(i.viajeDesde), "vista", i.vistaActual ? i.vistaActual[0].toFixed(1) + "," + i.vistaActual[1].toFixed(1) : "-", "destino", JSON.stringify(i.destino))
            win.n++
            if (el > Number(win.a.fin || 14000)) Qt.quit()
        }
    }
}
