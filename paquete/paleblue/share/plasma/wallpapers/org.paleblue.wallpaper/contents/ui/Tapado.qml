import QtQuick
import org.kde.taskmanager as TaskManager
// ¿Hay una ventana maximizada o a pantalla completa tapando el fondo en esta pantalla?
Item {
    id: raiz
    property rect pantalla
    property bool tapado: false
    function revisa() {
        for (var i = 0; i < lista.count; i++) {
            var o = lista.objectAt(i)
            if (o && o.tapa) { tapado = true; return }
        }
        tapado = false
    }
    TaskManager.VirtualDesktopInfo { id: escritorios }
    TaskManager.ActivityInfo { id: actividades }
    TaskManager.TasksModel {
        id: tareas
        screenGeometry: raiz.pantalla
        virtualDesktop: escritorios.currentDesktop
        activity: actividades.currentActivity
        filterByScreen: true
        filterByVirtualDesktop: true
        filterByActivity: true
        filterMinimized: true
        groupMode: TaskManager.TasksModel.GroupDisabled
    }
    Instantiator {
        id: lista
        model: tareas
        delegate: QtObject {
            required property var model
            readonly property bool tapa: model.IsFullScreen === true || model.IsMaximized === true
            onTapaChanged: Qt.callLater(raiz.revisa)
        }
        onObjectAdded: Qt.callLater(raiz.revisa)
        onObjectRemoved: Qt.callLater(raiz.revisa)
    }
}
