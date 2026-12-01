import QtQuick
import "../code/letras.js" as L
// Texto en mapa de bits (Departure Mono) con sombra de 1 píxel.
Item {
    id: rot
    property string texto: ""
    width: texto.length * L.ANCHO + 1
    height: L.ALTO + 1
    Repeater {
        model: rot.texto.length * 2
        Image {
            required property int index
            readonly property bool sombra: index < rot.texto.length
            readonly property int pos: index % Math.max(rot.texto.length, 1)
            readonly property int letra: Math.max(L.CARACTERES.indexOf(rot.texto.charAt(pos)), 0)
            x: pos * L.ANCHO + (sombra ? 1 : 0)
            y: sombra ? 1 : 0
            source: "../texturas/letras.png"
            sourceClipRect: Qt.rect(letra * L.ANCHO, sombra ? L.ALTO : 0, L.ANCHO, L.ALTO)
            smooth: false
        }
    }
}
