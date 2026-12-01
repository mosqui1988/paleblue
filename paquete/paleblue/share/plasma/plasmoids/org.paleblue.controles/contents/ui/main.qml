// PaleBlue: botones para el fondo (el fondo no recibe clics: el escritorio se los queda).
// Lee y cambia la configuración del fondo («Modo», «VueltaYa») con el guion de Plasma, igual que el
// instalador: el fondo reacciona al momento. Mismas opciones en el menú del botón derecho del escritorio.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: raiz
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    Plasmoid.status: escribiendo ? PlasmaCore.Types.AcceptingInputStatus : PlasmaCore.Types.ActiveStatus

    readonly property string idioma: { var l = Qt.locale().name.slice(0, 2); return ["es", "it", "de", "fr", "pt"].indexOf(l) >= 0 ? l : "en" }
    readonly property var t: ({
        es: { quieto: "QUIETO", cada: "CADA ", gira: "GIRA", vuelta: "VUELTA", nunca: "NUNCA",
              aQuieto: "Quedarse en mi ciudad", aCada: "Una vuelta de vez en cuando", aGira: "Girar siempre", aVuelta: "Dar una vuelta ahora",
              sinFondo: "El fondo PaleBlue no está puesto",
              ir: "IR A", casa: "⌂ CASA", aIr: "Rodar hasta otro sitio: escribe una ciudad o «lat, lon» y pulsa Intro", aCasa: "Volver a mi ciudad",
              pista: "ciudad o lat, lon", buscando: "BUSCANDO…", noHay: "NO ENCONTRADO", sinRed: "SIN CONEXIÓN",
              datos: "Búsqueda: Open-Meteo, datos de GeoNames (CC BY 4.0)" },
        it: { quieto: "FERMO", cada: "OGNI ", gira: "GIRA", vuelta: "GIRO", nunca: "MAI",
              aQuieto: "Resta sulla mia città", aCada: "Un giro ogni tanto", aGira: "Gira sempre", aVuelta: "Fai un giro ora",
              sinFondo: "Lo sfondo PaleBlue non è attivo",
              ir: "VAI A", casa: "⌂ CASA", aIr: "Ruota fino a un altro posto: scrivi una città o «lat, lon» e premi Invio", aCasa: "Torna alla mia città",
              pista: "città o lat, lon", buscando: "CERCO…", noHay: "NON TROVATO", sinRed: "SENZA RETE",
              datos: "Ricerca: Open-Meteo, dati GeoNames (CC BY 4.0)" },
        de: { quieto: "STOPP", cada: "ALLE ", gira: "DREHEN", vuelta: "JETZT", nunca: "NIE",
              aQuieto: "Bei meiner Stadt bleiben", aCada: "Ab und zu einmal drehen", aGira: "Immer drehen", aVuelta: "Jetzt einmal drehen",
              sinFondo: "Das PaleBlue-Hintergrundbild ist nicht aktiv",
              ir: "GEHE ZU", casa: "⌂ ZUHAUSE", aIr: "Zu einem anderen Ort rollen: Stadt oder „Breite, Länge“ eingeben und Enter drücken", aCasa: "Zurück zu meiner Stadt",
              pista: "Stadt oder Breite, Länge", buscando: "SUCHE…", noHay: "NICHT GEFUNDEN", sinRed: "OFFLINE",
              datos: "Suche: Open-Meteo, Daten von GeoNames (CC BY 4.0)" },
        fr: { quieto: "FIXE", cada: "TOUS LES ", gira: "TOURNER", vuelta: "UN TOUR", nunca: "JAMAIS",
              aQuieto: "Rester sur ma ville", aCada: "Un tour de temps en temps", aGira: "Tourner sans arrêt", aVuelta: "Faire un tour maintenant",
              sinFondo: "Le fond d’écran PaleBlue n’est pas actif",
              ir: "ALLER À", casa: "⌂ MAISON", aIr: "Rouler jusqu’à un autre lieu : tapez une ville ou « lat, lon » puis Entrée", aCasa: "Revenir à ma ville",
              pista: "ville ou lat, lon", buscando: "RECHERCHE…", noHay: "INTROUVABLE", sinRed: "HORS LIGNE",
              datos: "Recherche : Open-Meteo, données GeoNames (CC BY 4.0)" },
        pt: { quieto: "PARADO", cada: "CADA ", gira: "GIRAR", vuelta: "VOLTA", nunca: "NUNCA",
              aQuieto: "Ficar na minha cidade", aCada: "Uma volta de vez em quando", aGira: "Girar sempre", aVuelta: "Dar uma volta agora",
              sinFondo: "O fundo PaleBlue não está ativo",
              ir: "IR PARA", casa: "⌂ CASA", aIr: "Rodar até outro lugar: escreve uma cidade ou «lat, lon» e carrega Enter", aCasa: "Voltar à minha cidade",
              pista: "cidade ou lat, lon", buscando: "A PROCURAR…", noHay: "NÃO ENCONTRADO", sinRed: "SEM LIGAÇÃO",
              datos: "Pesquisa: Open-Meteo, dados GeoNames (CC BY 4.0)" },
        en: { quieto: "STAY", cada: "EVERY ", gira: "SPIN", vuelta: "SPIN NOW", nunca: "NEVER",
              aQuieto: "Stay on my city", aCada: "Spin now and then", aGira: "Keep spinning", aVuelta: "Spin once now",
              sinFondo: "The PaleBlue wallpaper is not active",
              ir: "GO TO", casa: "⌂ HOME", aIr: "Roll to another place: type a city or “lat, lon” and press Enter", aCasa: "Back to my city",
              pista: "city or lat, lon", buscando: "SEARCHING…", noHay: "NOT FOUND", sinRed: "OFFLINE",
              datos: "Search: Open-Meteo, GeoNames data (CC BY 4.0)" }
    })[idioma]

    property string modo: ""          // "" = aún no se sabe o el fondo no está puesto
    property int vueltas: 0
    property real minutos: 30
    property string destino: ""       // "lat;lon;NOMBRE" o "" (en casa)
    property bool escribiendo: false
    property string aviso: ""         // BUSCANDO… / NO ENCONTRADO / SIN CONEXIÓN

    // --- guion de Plasma: cada escritorio con el fondo PaleBlue
    readonly property string grupo: 'd.currentConfigGroup = ["Wallpaper", "org.paleblue.wallpaper", "General"];'
    function guion(cuerpo) {
        var js = 'var ds = desktops(); for (var i = 0; i < ds.length; i++) { var d = ds[i]; if (d.wallpaperPlugin != "org.paleblue.wallpaper") continue; ' + grupo + cuerpo + ' }'
        // comillas simples para el shell: el guion solo usa comillas dobles
        return "Q=$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus); \"$Q\" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '" + js + "'"
    }
    function lee() {
        orden.connectSource(guion('print("M=" + d.readConfig("Modo", "cada") + ";V=" + d.readConfig("VueltaYa", 0) + ";D=" + d.readConfig("Destino", "") + "|"); break;')
            + "; echo; cat \"${XDG_CONFIG_HOME:-$HOME/.config}/paleblue/config.json\" 2>/dev/null")
    }
    function ponModo(m) { modo = m; orden.connectSource(guion('d.writeConfig("Modo", "' + m + '");')) }
    function ponDestino(la, lo, nombre) {
        var v = la.toFixed(3) + ";" + lo.toFixed(3) + ";" + String(nombre).replace(/[;"'\\|]/g, " ").slice(0, 40)
        destino = v; aviso = ""; escribiendo = false
        orden.connectSource(guion('d.writeConfig("Destino", "' + v + '");'))
    }
    function casa() { destino = ""; orden.connectSource(guion('d.writeConfig("Destino", "");')) }
    // «lat, lon» sin red; si no, se pregunta a Open-Meteo (solo se manda lo escrito, nunca tu ubicación)
    function busca(texto) {
        var q = String(texto).trim()
        var m = /^(-?\d+(?:[.,]\d+)?)\s*[,; ]\s*(-?\d+(?:[.,]\d+)?)$/.exec(q)
        if (m) {
            var la = parseFloat(m[1].replace(",", ".")), lo = parseFloat(m[2].replace(",", "."))
            if (Math.abs(la) <= 90 && Math.abs(lo) <= 180) { ponDestino(la, lo, la.toFixed(1) + " " + lo.toFixed(1)); return }
        }
        if (q.length < 2) return
        aviso = t.buscando
        var url = "https://geocoding-api.open-meteo.com/v1/search?count=1&format=json&language=" + idioma + "&name=" + encodeURIComponent(q).replace(/'/g, "%27")
        orden.connectSource("curl -s --max-time 8 '" + url + "' || echo SIN_RED")
    }
    function vueltaYa() { vueltas++; orden.connectSource(guion('d.writeConfig("VueltaYa", ' + vueltas + ');')) }

    P5Support.DataSource {
        id: orden
        engine: "executable"
        onNewData: (cmd, d) => {
            disconnectSource(cmd)
            var out = d["stdout"] || ""
            var m = /M=(\w+);V=(\d+);/.exec(out)
            if (cmd.indexOf("geocoding-api.open-meteo.com") >= 0) {
                if (out.indexOf("SIN_RED") >= 0 || out.trim() === "") { raiz.aviso = raiz.t.sinRed; return }
                try {
                    var r = JSON.parse(out).results
                    if (r && r.length) raiz.ponDestino(r[0].latitude, r[0].longitude, r[0].name)
                    else raiz.aviso = raiz.t.noHay
                } catch (e) { raiz.aviso = raiz.t.noHay }
                return
            }
            if (cmd.indexOf("readConfig") >= 0) {
                raiz.modo = m ? m[1] : ""
                if (m) raiz.vueltas = Number(m[2])
                var dd = /;D=([^|]*)\|/.exec(out)
                raiz.destino = dd ? dd[1] : ""
                try { var j = JSON.parse(out.slice(out.indexOf("{"))); if (isFinite(j.giro) && j.giro >= 0) raiz.minutos = Number(j.giro) } catch (e) {}
            }
        }
    }
    Component.onCompleted: lee()
    Timer { interval: 5000; running: true; repeat: true; onTriggered: raiz.lee() }   // si se cambia desde el menú

    // --- dibujo: botones pixel con los colores de PaleBlue
    // de tema/paleta.py (PAL): fondo, violeta (inactivo), cian (activo), texto
    readonly property color cFondo: "#0c0f24"
    readonly property color cBorde: "#8496be"
    readonly property color cCian: "#6ed4f6"
    readonly property color cTexto: "#e4eefc"

    fullRepresentation: Item {
        Layout.preferredWidth: fila.implicitWidth
        Layout.preferredHeight: fila.implicitHeight
        Layout.minimumWidth: fila.implicitWidth
        Layout.minimumHeight: fila.implicitHeight
        Row {
            id: fila
            anchors.right: parent.right
            anchors.bottom: parent.bottom       // pegado abajo: justo encima del recuadro del cielo
            spacing: 6
            visible: raiz.modo !== ""
            // campo para escribir el sitio (aparece al pulsar IR A)
            Rectangle {
                visible: raiz.escribiendo
                width: 170; height: casilla.implicitHeight + 8
                color: Qt.rgba(0.047, 0.059, 0.141, 0.92); border.width: 2; border.color: raiz.cCian
                QQC.TextField {
                    id: casilla
                    anchors.fill: parent; anchors.margins: 2
                    background: null
                    color: raiz.cTexto
                    placeholderText: raiz.aviso !== "" ? raiz.aviso : raiz.t.pista
                    placeholderTextColor: raiz.aviso !== "" ? "#ff8692" : raiz.cBorde
                    font.family: "Departure Mono"; font.pixelSize: 11
                    onAccepted: { raiz.busca(text); text = "" }
                    Keys.onEscapePressed: { raiz.escribiendo = false; raiz.aviso = "" }
                    onVisibleChanged: if (visible) forceActiveFocus()
                }
            }
            Repeater {
                model: [
                    { id: "ir", texto: raiz.t.ir, ayuda: raiz.t.aIr + "\n" + raiz.t.datos },
                    { id: "casa", texto: raiz.t.casa, ayuda: raiz.t.aCasa },
                    { id: "quieto", texto: raiz.t.quieto, ayuda: raiz.t.aQuieto },
                    { id: "cada", texto: raiz.minutos > 0 ? raiz.t.cada + raiz.minutos + "'" : raiz.t.nunca, ayuda: raiz.t.aCada },
                    { id: "gira", texto: raiz.t.gira, ayuda: raiz.t.aGira },
                    { id: "vuelta", texto: "▶ " + raiz.t.vuelta, ayuda: raiz.t.aVuelta }
                ]
                Rectangle {
                    id: boton
                    required property var modelData
                    readonly property bool activo: modelData.id === raiz.modo || (modelData.id === "ir" && (raiz.escribiendo || raiz.destino !== ""))
                    visible: modelData.id !== "casa" || raiz.destino !== ""
                    width: letrero.implicitWidth + 16; height: letrero.implicitHeight + 8
                    color: activo ? Qt.rgba(0.43, 0.83, 0.96, 0.30) : (zona.containsMouse ? Qt.rgba(0.43, 0.83, 0.96, 0.15) : Qt.rgba(0.047, 0.059, 0.141, 0.85))
                    border.width: 2
                    border.color: activo || zona.containsMouse ? raiz.cCian : raiz.cBorde
                    Text {
                        id: letrero
                        anchors.centerIn: parent
                        text: boton.modelData.texto
                        font.family: "Departure Mono"
                        font.pixelSize: 11
                        color: boton.activo ? "#ffffff" : raiz.cTexto
                        renderType: Text.NativeRendering
                    }
                    MouseArea {
                        id: zona
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            var id = boton.modelData.id
                            if (id === "vuelta") raiz.vueltaYa()
                            else if (id === "ir") { raiz.escribiendo = !raiz.escribiendo; raiz.aviso = "" }
                            else if (id === "casa") raiz.casa()
                            else raiz.ponModo(id)
                        }
                    }
                    PlasmaCore.ToolTipArea { anchors.fill: parent; mainText: boton.modelData.ayuda }
                }
            }
        }
        Text {
            visible: raiz.modo === ""
            anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
            text: raiz.t.sinFondo; color: raiz.cTexto; font.family: "Departure Mono"; font.pixelSize: 11
        }
    }
}
