import QtQuick
// Ventana que tapa el fondo durante unos segundos (para probar la pausa).
Window {
    visible: true; color: "#202020"; title: "tapa"; width: 600; height: 400
    visibility: Qt.application.arguments.indexOf("completa") >= 0 ? Window.FullScreen : Window.Maximized
    Timer { interval: 4000; running: true; onTriggered: Qt.quit() }
}
