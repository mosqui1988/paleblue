// PaleBlue: pantalla de arranque. La Tierra en pixel art y una fila de puntos que se encienden por etapas.
import QtQuick

Rectangle {
    id: root
    color: "#0c0f24"
    property int stage

    readonly property int escala: Math.max(4, Math.floor(Math.min(width, height) / 160))

    Image {
        id: tierra
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -root.escala * 8
        source: "images/tierra.png"
        width: 32 * root.escala
        height: 32 * root.escala
        smooth: false
    }
    Image {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: tierra.bottom
        anchors.topMargin: root.escala * 6
        source: "images/nombre.png"
        width: implicitWidth * Math.max(1, Math.floor(root.escala / 2))
        height: implicitHeight * Math.max(1, Math.floor(root.escala / 2))
        smooth: false
    }
    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: root.escala * 16
        spacing: root.escala * 2
        Repeater {
            model: 6
            Rectangle {
                required property int index
                width: root.escala * 2
                height: width
                color: index < root.stage ? "#6ed4f6" : "#202450"
            }
        }
    }
}
