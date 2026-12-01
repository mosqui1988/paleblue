/*
    PaleBlue · fondo animado para Plasma 6.

    - Un lienzo de baja resolución (alto ~540-720) ampliado por un factor ENTERO de píxeles del monitor.
    - shaders/escena.frag dibuja cielo, estrellas, Sol, Luna, planetas y Tierra; se repinta 2 veces por
      segundo (12 en demo). Naves y rótulos son imágenes sueltas encima, a 10 por segundo.
    - Se para con una ventana maximizada o a pantalla completa, con la sesión bloqueada y con batería < 20 %.
    - Sin red. Ubicación: ajustes -> ~/.config/paleblue/config.json -> ciudad de la zona horaria.
*/
import QtQuick
import QtQuick.Window
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.core as PlasmaCore
import "../code/escena.js" as E
import "../code/naves.js" as N
import "../code/cielo.js" as C
import "../code/astro.js" as A
import "../code/iss.js" as I
import "../code/paleta.js" as P

WallpaperItem {
    id: root

    // ------------------------------------------------------------ ajustes
    readonly property var c: root.configuration
    function cfg(k, def) { return c && c[k] !== undefined && c[k] !== "" ? c[k] : def }
    readonly property bool demo: cfg("Demo", false) === true
    readonly property bool marcaAqui: cfg("MarcaAqui", true) === true && !demo
    readonly property bool etiquetas: cfg("Etiquetas", true) === true
    readonly property string fechaForzada: cfg("FechaForzada", "")
    readonly property var forzadas: String(cfg("Forzar", "")).split(",")
    readonly property string idioma: {
        var v = cfg("Idioma", "auto")
        var l = v === "auto" ? Qt.locale().name.slice(0, 2) : v
        return ["es", "it", "de", "fr", "pt"].indexOf(l) >= 0 ? l : "en"
    }

    // ------------------------------------------------------------ ubicación
    property var ubicFichero: null
    property var ubicZona: null
    readonly property var ubicacion: {
        var la = parseFloat(cfg("Latitud", "")), lo = parseFloat(cfg("Longitud", ""))
        if (!isNaN(la) && !isNaN(lo)) return [la, lo]
        if (ubicFichero) return ubicFichero
        if (ubicZona) return ubicZona
        return [40, -new Date().getTimezoneOffset() / 4]
    }
    onUbicacionChanged: { pinta(); calculaCalendario() }

    // ------------------------------------------------------------ lienzo: factor entero en píxeles del monitor
    // Screen.devicePixelRatio miente con escalado fraccionario (da 2 al 125 %): se mide capturando una
    // regla de 400 unidades y mirando cuántos píxeles salen.
    property real dpr: Screen.devicePixelRatio
    Item { id: regla; width: 400; height: 4 }
    Image {
        id: medida
        visible: false
        cache: false
        property var captura: null        // se guarda para que la imagen siga viva
        onStatusChanged: if (status === Image.Ready && implicitWidth > 0) root.dpr = implicitWidth / 400
    }
    function mide() { regla.grabToImage(function (r) { medida.captura = r; medida.source = r.url }) }
    Timer { id: medir; interval: 600; running: true; onTriggered: root.mide() }
    onWidthChanged: medir.restart()
    onHeightChanged: medir.restart()
    readonly property int anchoFisico: Math.round(width * dpr)
    readonly property int altoFisico: Math.round(height * dpr)
    readonly property int factor: Math.max(1, Math.floor(altoFisico / 540 + 0.25))
    readonly property int lw: Math.max(1, Math.ceil(anchoFisico / factor))
    readonly property int lh: Math.max(1, Math.ceil(altoFisico / factor))
    readonly property var disp: E.disposicion(lw, lh)
    onDispChanged: pinta()

    // ------------------------------------------------------------ tiempo
    readonly property real arranque: Date.now()
    property real origenSim: arranque
    function reinicia() { origenSim = fechaForzada ? Date.parse(fechaForzada) : arranque; pinta() }
    onFechaForzadaChanged: reinicia()
    onDemoChanged: reinicia()
    function instante() {
        var pasado = Date.now() - arranque
        if (demo) return origenSim + pasado * 960          // 24 h en 90 s
        return fechaForzada ? origenSim + pasado : Date.now()
    }

    // ------------------------------------------------------------ pausa
    property bool bloqueada: false
    property bool bateriaBaja: false
    readonly property bool tapado: vigia.item ? vigia.item.tapado : false
    readonly property bool pausado: cfg("Pausar", true) === true && (tapado || bloqueada || bateriaBaja)
    onPausadoChanged: if (!pausado) pinta()
    Loader {
        id: vigia
        source: "Tapado.qml"
        onLoaded: item.pantalla = Qt.binding(function () { return Qt.rect(Screen.virtualX, Screen.virtualY, Screen.width, Screen.height) })
    }

    P5Support.DataSource {
        id: orden
        engine: "executable"
        onNewData: (cmd, d) => { disconnectSource(cmd); root.recibe(cmd, d["stdout"] || "") }
    }
    readonly property string cmdUbic: "cat \"${XDG_CONFIG_HOME:-$HOME/.config}/paleblue/config.json\" 2>/dev/null; echo; echo @@; "
        // zone1970.tab no trae los alias (Arctic/Longyearbyen, Antarctica/McMurdo...): si no está, se mira zone.tab.
        // readlink sin -f: con -f algunas distros resuelven el alias a otra zona (Longyearbyen -> Berlín).
        + "z=$(readlink /etc/localtime | sed 's#.*/zoneinfo/##'); for t in zone1970.tab zone.tab; do c=$(awk -F'\\t' -v z=\"$z\" '$1 !~ /^#/ && $3 == z {print $2; exit}' /usr/share/zoneinfo/$t 2>/dev/null); [ -n \"$c\" ] && break; done; echo \"$c\"; echo @@; echo \"$z\""
    readonly property string cmdEstado: "busctl --user call org.freedesktop.ScreenSaver /ScreenSaver org.freedesktop.ScreenSaver GetActive 2>/dev/null; echo @@; "
        + "for b in /sys/class/power_supply/BAT*; do [ -r \"$b/capacity\" ] && echo \"$(cat \"$b/capacity\") $(cat \"$b/status\")\"; done"
    function recibe(cmd, salida) {
        if (salida.indexOf("LANZ@@") === 0) { leeLanzamientos(salida.slice(6)); return }
        if (salida.indexOf("ISS@@") === 0) { var nuevo = salida.slice(5); if (nuevo !== tleIss) { tleIss = nuevo; calculaCalendario() } return }
        var p = salida.split("@@")
        if (cmd === cmdUbic) {
            try {
                var j = JSON.parse(p[0])
                // "zona": tu ciudad vale mientras el equipo siga en esa zona horaria; si viajas, manda la zona
                var zonaAhora = (p[2] || "").trim()
                var enCasa = !j.zona || !zonaAhora || j.zona === zonaAhora
                ubicFichero = enCasa && isFinite(j.lat) && isFinite(j.lon) ? [Number(j.lat), Number(j.lon)] : null
                tiempoActivo = j.tiempo === true
                avisosActivos = j.avisos !== false
                claroOscuro = j.claroOscuro === true
                cadaGiro = isFinite(j.giro) && j.giro >= 0 ? Number(j.giro) : 30
                lanzamientosActivos = j.lanzamientos === true
                issActiva = j.iss === true
            } catch (e) { issActiva = false; ubicFichero = null; tiempoActivo = false; avisosActivos = true; claroOscuro = false; cadaGiro = 30; lanzamientosActivos = false }
            ubicZona = E.iso6709(p[1] || "")
        } else {
            bloqueada = (p[0] || "").indexOf("b true") >= 0
            var m = /(\d+) Discharging/.exec(p[1] || "")
            bateriaBaja = !!m && Number(m[1]) < 20
        }
    }
    Timer { interval: 10000; running: true; repeat: true; triggeredOnStart: true; onTriggered: { orden.connectSource(root.cmdEstado); root.mide() } }
    Timer { interval: 600000; running: true; repeat: true; triggeredOnStart: true; onTriggered: orden.connectSource(root.cmdUbic) }

    // ------------------------------------------------------------ tiempo real (opcional, con red)
    // Solo si config.json lleva "tiempo": true. Pregunta a Open-Meteo (gratis, sin clave, datos CC BY 4.0)
    // cada 15 min con tu posición REDONDEADA a 0,1° (unos 10 km). Sin red, no llueve y nada más cambia.
    property bool tiempoActivo: false
    property real lluviaReal: 0          // 0 nada, 0.4 llovizna, 0.7 lluvia, 0.85 fuerte, 1 tormenta
    readonly property real lluvia: {
        var f = parseFloat(cfg("LluviaForzada", ""))
        if (!isNaN(f)) return f
        return demo || !tiempoActivo ? 0 : lluviaReal
    }
    onLluviaChanged: pinta()
    function codigoALluvia(c) {
        if (c >= 95) return 1
        if (c === 65 || c === 67 || c === 82) return 0.85
        if ((c >= 61 && c <= 67) || (c >= 80 && c <= 82)) return 0.7
        if ((c >= 51 && c <= 57) || (c >= 71 && c <= 77) || c === 85 || c === 86) return 0.4
        return 0
    }
    function preguntaTiempo() {
        if (!tiempoActivo || demo) return
        var la = (Math.round(ubicacion[0] * 10) / 10).toFixed(1), lo = (Math.round(ubicacion[1] * 10) / 10).toFixed(1)
        var x = new XMLHttpRequest()
        x.onreadystatechange = function () {
            if (x.readyState !== XMLHttpRequest.DONE) return
            try {
                var c = JSON.parse(x.responseText).current
                lluviaReal = c.precipitation > 0 ? Math.max(codigoALluvia(c.weather_code), 0.4) : codigoALluvia(c.weather_code)
            } catch (e) { lluviaReal = 0 }      // sin red o respuesta rara: como si no lloviera
        }
        x.open("GET", "https://api.open-meteo.com/v1/forecast?latitude=" + la + "&longitude=" + lo + "&current=weather_code,precipitation")
        x.send()
    }
    onTiempoActivoChanged: preguntaTiempo()
    Timer { interval: 900000; running: root.tiempoActivo && !root.demo; repeat: true; onTriggered: root.preguntaTiempo() }

    // ------------------------------------------------------------ escena
    property int pintadas: 0
    property var astro: null

    function pinta() {
        if (!listo || !disp) return
        var t = instante()
        var v = vistaAhora()
        vistaActual = v
        var o = E.calcula(t, v[0], v[1] - giro, disp, demo ? 1 : 120)
        if (giro !== 0 || v[0] !== ubicacion[0] || v[1] !== ubicacion[1]) o.usuario = A.vector(ubicacion[0], ubicacion[1])   // la lluvia sigue en casa
        function m4(m) { return Qt.matrix4x4(m[0][0], m[0][1], m[0][2], 0, m[1][0], m[1][1], m[1][2], 0, m[2][0], m[2][1], m[2][2], 0, 0, 0, 0, 1) }
        function v4(a, w) { return Qt.vector4d(a[0], a[1], a[2], w === undefined ? (a[3] || 0) : w) }
        escena.camM = m4(o.M); escena.camC = m4(o.GM)
        escena.lienzo = Qt.vector4d(lw, lh, disp.CX, disp.CY)
        escena.optica = Qt.vector4d(disp.R, disp.F, E.DIST, disp.k)
        escena.solT = v4(o.sol, o.fase); escena.lunaT = v4(o.lunaU, 0); escena.usuario = v4(o.usuario, lluvia)
        escena.solP = v4(o.solP); escena.lunaP = v4(o.lunaP); escena.lunaL = v4(o.lunaL, 0)
        escena.capaA = v4(o.capaA, 0); escena.capaB = v4(o.capaB, 0)
        var seg = (Date.now() - arranque) / 1000
        escena.tiempo = Qt.vector4d(o.diaAno, o.aurora, Math.floor(seg * 2), Math.floor(seg / 3))
        for (var i = 0; i < 7; i++) {
            var q = o.planetas[i]
            escena["plan" + i] = Qt.vector4d(q.x, q.y, q.tam, 0)
        }
        astro = o
        pintadas++
        foto.scheduleUpdate()
    }
    property bool listo: false
    readonly property bool texturas: mapa.status === Image.Ready && relieve.status === Image.Ready && estrellas.status === Image.Ready && planetas.status === Image.Ready
    onTexturasChanged: arrancaSiListo()
    Component.onCompleted: { vueltaVista = vueltaYa; arrancaSiListo() }
    function arrancaSiListo() { if (texturas && !listo) { listo = true; reinicia() } }

    Timer { interval: root.demo ? 83 : 500; running: !root.pausado && !root.girando && !root.viajando; repeat: true; onTriggered: root.pinta() }

    // ------------------------------------------------------------ viaje a otro sitio
    // config «Destino» = "lat;lon;NOMBRE" (lo escribe el widget PaleBlue; vacío = casa). Al cambiar, la
    // Tierra rueda hasta allí por el camino más corto y se ve el cielo de ese sitio, con su nombre.
    readonly property string destinoTxt: String(cfg("Destino", ""))
    readonly property var destino: {
        var v = destinoTxt.split(";"), la = parseFloat(v[0]), lo = parseFloat(v[1])
        if (!isFinite(la) || !isFinite(lo) || Math.abs(la) > 90) return null
        return { lat: la, lon: A.norm180(lo), nombre: rotulable(v[2] || "", 24) }
    }
    // texto que el abecedario pixel sabe pintar: mayúsculas sin tildes (salvo Ñ), cifras y - . / :
    function rotulable(txt, max) {
        var n = String(txt).toUpperCase().replace(/Ñ/g, "\u0001").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\u0001/g, "Ñ")
        return n.split("").filter(function (c) { return " ABCDEFGHIJKLMNÑOPQRSTUVWXYZ0123456789-./:".indexOf(c) >= 0 }).join("").replace(/ +/g, " ").trim().slice(0, max)
    }
    // a dónde mira la cámara: un lanzamiento en curso, si no el destino del widget, si no tu ciudad
    readonly property var meta: lanzActivo ? [lanzActivo.lat, lanzActivo.lon] : destino ? [destino.lat, destino.lon] : ubicacion
    readonly property string metaClave: meta[0].toFixed(3) + "," + meta[1].toFixed(3)
    property var vistaActual: null
    property var viajeDesde: null
    property real inicioViaje: -1
    property real duraViaje: -1         // -1 = por calcular
    readonly property bool viajando: inicioViaje >= 0
    function dLon(a, b) { var d = ((b - a) % 360 + 540) % 360 - 180; return d }       // de a a b por el lado corto
    onMetaClaveChanged: {
        // el punto de salida se toma ya (lo que se ve ahora); la duración, en la primera pintada del viaje,
        // cuando «meta» ya tiene el destino nuevo
        if (!vistaActual || !listo) return
        viajeDesde = [vistaActual[0], vistaActual[1] - giro]
        inicioGiro = -1; giro = 0; baseGira = -1
        duraViaje = -1
        inicioViaje = Date.now()
    }
    function vistaAhora() {
        if (inicioViaje < 0 || !viajeDesde) return meta
        if (duraViaje < 0) {
            var dist = Math.max(Math.abs(meta[0] - viajeDesde[0]), Math.abs(dLon(viajeDesde[1], meta[1])))
            duraViaje = 3000 + dist / 180 * 6000
            inicioViaje = Date.now()
        }
        var p = (Date.now() - inicioViaje) / duraViaje
        if (p >= 1) { inicioViaje = -1; return meta }
        var e = p * p * (3 - 2 * p)
        return [viajeDesde[0] + (meta[0] - viajeDesde[0]) * e, viajeDesde[1] + dLon(viajeDesde[1], meta[1]) * e]
    }

    // ------------------------------------------------------------ lanzamientos de SpaceX (opcional, con red)
    // config.json "lanzamientos": true. Datos: Launch Library 2 (The Space Devs), sin clave, 15 consultas/hora.
    // Caché compartida en ~/.cache/paleblue (varias pantallas o reinicios no repiten consultas): se renueva
    // cada hora, y cada 10 min si falta menos de una hora para un lanzamiento. Solo cuentan los que tienen
    // hora al minuto (o al segundo) y estado Go o TBC. Un minuto antes, la Tierra rueda hasta la plataforma;
    // en T-0 despega un cohete; a los 4 min vuelve sola. No se envía nada tuyo.
    property bool lanzamientosActivos: false
    property var lanzamientos: []          // [{ t, nombre, cohete, lat, lon }]
    property var lanzActivo: null
    property real segLanz: -1              // segundos desde T-0 (negativo = cuenta atrás)
    readonly property real lanzPrueba: Number(cfg("LanzamientoPrueba", -1))   // solo pruebas: segundos
    readonly property string urlLanz: "https://ll.thespacedevs.com/2.3.0/launches/upcoming/?lsp__id=121&limit=6&mode=normal&ordering=net&format=json"
    function cmdLanz(min) {
        return "f=\"${XDG_CACHE_HOME:-$HOME/.cache}/paleblue/lanzamientos.json\"; mkdir -p \"$(dirname \"$f\")\"; "
            + "[ -n \"$(find \"$f\" -mmin -" + min + " 2>/dev/null)\" ] || { curl -s --max-time 20 -o \"$f.tmp\" '" + urlLanz + "' && mv \"$f.tmp\" \"$f\"; }; "
            + "echo LANZ@@; cat \"$f\" 2>/dev/null"
    }
    function pideLanzamientos() {
        if (!lanzamientosActivos || demo) return
        var cerca = lanzamientos.some(function (l) { var d = l.t - Date.now(); return d > -600000 && d < 3600000 })
        orden.connectSource(cmdLanz(cerca ? 10 : 60))
    }
    function leeLanzamientos(txt) {
        try {
            var r = JSON.parse(txt).results || [], out = []
            for (var i = 0; i < r.length; i++) {
                var x = r[i], pr = x.net_precision ? x.net_precision.abbrev : "", st = x.status ? x.status.abbrev : ""
                if ((pr !== "SEC" && pr !== "MIN") || (st !== "Go" && st !== "TBC") || !x.pad) continue
                var la = parseFloat(x.pad.latitude), lo = parseFloat(x.pad.longitude)
                if (!isFinite(la) || !isFinite(lo)) continue
                out.push({ t: Date.parse(x.net), lat: la, lon: lo,
                           nombre: rotulable(x.mission && x.mission.name ? x.mission.name : x.name, 22),
                           cohete: rotulable(x.rocket && x.rocket.configuration ? x.rocket.configuration.name : "", 14) })
            }
            lanzamientos = out
            calculaCalendario()
        } catch (e) { }
    }
    Timer { interval: 300000; running: root.lanzamientosActivos && root.listo; repeat: true; triggeredOnStart: true; onTriggered: root.pideLanzamientos() }
    onLanzamientosActivosChanged: pideLanzamientos()
    function revisaLanzamiento() {
        var ahora = Date.now(), lista = lanzamientos
        if (lanzPrueba > 0) lista = lista.concat([{ t: arranque + lanzPrueba * 1000, lat: 28.562, lon: -80.577, nombre: "DEMO", cohete: "FALCON 9" }])
        var activo = null
        for (var i = 0; i < lista.length; i++) {
            var d = (ahora - lista[i].t) / 1000
            if (d >= -75 && d <= 240) { activo = lista[i]; break }
        }
        // empieza solo si se está viendo el escritorio; si ya había empezado, termina aunque se tape
        if (activo && !lanzActivo && pausado) activo = null
        if ((activo ? activo.t : -1) !== (lanzActivo ? lanzActivo.t : -1)) lanzActivo = activo
        segLanz = lanzActivo ? (ahora - lanzActivo.t) / 1000 : -1
    }
    Timer { interval: root.lanzActivo && root.segLanz > -2 && root.segLanz < 45 ? 33 : 1000; running: (root.lanzamientosActivos || root.lanzPrueba > 0) && root.listo; repeat: true; onTriggered: root.revisaLanzamiento() }
    function cuentaLanz() {
        var s = Math.round(segLanz), a = Math.abs(s)
        return "T" + (s < 0 ? "-" : "+") + Math.floor(a / 60) + ":" + ("0" + (a % 60)).slice(-2)
    }

    // ------------------------------------------------------------ pasos de la ISS (opcional, con red)
    // config.json "iss": true. Órbita (TLE) de CelesTrak, guardada en ~/.cache/paleblue y renovada como mucho
    // cada 6 h (CelesTrak la actualiza cada 2 h y pide no bajar más a menudo). Los pasos se calculan aquí
    // (code/iss.js, SGP4): solo los que se ven a simple vista desde tu ciudad. No se envía nada tuyo.
    property bool issActiva: false
    property string tleIss: ""
    readonly property string cmdIss: "f=\"${XDG_CACHE_HOME:-$HOME/.cache}/paleblue/iss.tle\"; mkdir -p \"$(dirname \"$f\")\"; "
        + "[ -n \"$(find \"$f\" -mmin -360 2>/dev/null)\" ] || { curl -s --max-time 20 -o \"$f.tmp\" 'https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE' "
        + "&& grep -q '^1 25544' \"$f.tmp\" && mv \"$f.tmp\" \"$f\"; rm -f \"$f.tmp\"; }; echo ISS@@; cat \"$f\" 2>/dev/null"
    function pideIss() { if (issActiva && !demo) orden.connectSource(cmdIss) }
    Timer { interval: 1800000; running: root.issActiva && root.listo; repeat: true; triggeredOnStart: true; onTriggered: root.pideIss() }
    onIssActivaChanged: pideIss()

    // ------------------------------------------------------------ vuelta al mundo
    // Modos (config «Modo», lo cambian el menú del botón derecho y el widget PaleBlue):
    //   quieto: siempre en tu ciudad · cada: una vuelta cada `cadaGiro` min (config.json "giro", 30 por
    //   defecto; 0 = nunca) · gira: gira siempre, una vuelta cada GIRA_MS, a 15 fps para gastar poco.
    // «VueltaYa» es un contador: cada vez que sube, una vuelta ahora (en cualquier modo).
    // La vuelta dura duraGiro ms a 30 fps, de oeste a este como la de verdad, y acaba en tu ciudad.
    readonly property int duraGiro: 60000
    readonly property int giraMs: 600000
    readonly property string modo: { var m = String(cfg("Modo", "cada")); return m === "quieto" || m === "gira" ? m : "cada" }
    property real cadaGiro: 30
    property real giro: 0                 // grados recorridos (0 = en casa)
    property real inicioGiro: -1
    property real giroDesde: 0            // la vuelta va de giroDesde a 360
    property real baseGira: -1            // modo gira: instante en que giro valía 0
    readonly property bool girando: !lanzActivo && (inicioGiro >= 0 || (modo === "gira" && !pausado))
    readonly property bool enCasa: giro < 2 || giro > 358
    function empiezaGiro() {
        if (!listo || pausado || inicioGiro >= 0 || lanzActivo) return
        if (modo === "gira") { baseGira = Date.now() - (360 - giro) / 360 * giraMs; return }   // en gira, «vuelta ya» = ir a casa y seguir
        giroDesde = 0; inicioGiro = Date.now()
    }
    function avanzaGiro() {
        if (inicioGiro >= 0) {
            var dura = duraGiro * Math.max((360 - giroDesde) / 360, 0.15)
            var p = (Date.now() - inicioGiro) / dura
            if (p >= 1 || pausado) { inicioGiro = -1; giro = 0 }
            else giro = giroDesde + (360 - giroDesde) * p * p * (3 - 2 * p)          // arranca y frena suave
        } else if (modo === "gira") {
            if (baseGira < 0) baseGira = Date.now() - giro / 360 * giraMs
            giro = ((Date.now() - baseGira) / giraMs * 360) % 360
        }
        pinta()
    }
    onModoChanged: {
        baseGira = -1
        if (modo !== "gira" && giro !== 0 && inicioGiro < 0) { giroDesde = giro; inicioGiro = Date.now() }   // termina la vuelta suave hasta casa
        pinta()
    }
    property int vueltaVista: -1
    readonly property int vueltaYa: Number(cfg("VueltaYa", 0))
    onVueltaYaChanged: { if (vueltaVista >= 0) empiezaGiro(); vueltaVista = vueltaYa }
    readonly property real giroPrueba: Number(cfg("Giro", -1))      // solo pruebas: minutos (admite 0.05)
    Timer {
        interval: (root.giroPrueba > 0 ? root.giroPrueba : Math.max(root.demo ? 1 : root.cadaGiro, 1)) * 60000
        running: root.modo === "cada" && (root.cadaGiro > 0 || root.demo || root.giroPrueba > 0) && root.listo && !root.pausado
        repeat: true; onTriggered: root.empiezaGiro()
    }
    Timer { interval: root.inicioGiro >= 0 || root.viajando ? 33 : 66; running: root.girando || root.viajando; repeat: true; onTriggered: root.avanzaGiro() }

    function ponModo(m) { if (configuration) configuration.Modo = m }
    contextualActions: [
        PlasmaCore.Action { text: root.nombres.mQuieto; icon.name: "media-playback-pause"; checkable: true; checked: root.modo === "quieto"; onTriggered: root.ponModo("quieto") },
        PlasmaCore.Action { text: root.nombres.mCada; icon.name: "view-refresh"; checkable: true; checked: root.modo === "cada"; onTriggered: root.ponModo("cada") },
        PlasmaCore.Action { text: root.nombres.mGira; icon.name: "media-playlist-repeat"; checkable: true; checked: root.modo === "gira"; onTriggered: root.ponModo("gira") },
        PlasmaCore.Action { text: root.nombres.mVuelta; icon.name: "media-playback-start"; onTriggered: { if (root.configuration) root.configuration.VueltaYa = root.vueltaYa + 1 } }
    ]

    // ------------------------------------------------------------ calendario del cielo (sin red)
    // Próximos eventos en un recuadro HUD y avisos del sistema el mismo día (el eclipse que se ve aquí,
    // también la víspera). config.json: "avisos": false los apaga; "calendario" en Etiquetas.
    property bool avisosActivos: true
    property var calendario: []
    property var visibles: []              // planetas que se ven esta noche (del más brillante al menos)
    readonly property var meses: ({
        es: ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"],
        en: ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"],
        it: ["GEN", "FEB", "MAR", "APR", "MAG", "GIU", "LUG", "AGO", "SET", "OTT", "NOV", "DIC"],
        de: ["JAN", "FEB", "MÄR", "APR", "MAI", "JUN", "JUL", "AUG", "SEP", "OKT", "NOV", "DEZ"],
        fr: ["JANV", "FÉVR", "MARS", "AVR", "MAI", "JUIN", "JUIL", "AOÛT", "SEPT", "OCT", "NOV", "DÉC"],
        pt: ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"] })
    function fechaCorta(t, conAno) {
        var d = new Date(t), h = ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2)
        return d.getDate() + " " + meses[idioma][d.getMonth()] + (conAno ? " " + d.getFullYear() : "") + " · " + h
    }
    function nombreEvento(e) {
        var n = nombres
        if (e.tipo === "llena") return e.superluna ? n.superluna : n.llena
        if (e.tipo === "estacion") return n["est_" + e.cual]
        if (e.tipo === "conjuncion") return (e.a === "Moon" ? n.luna : nombres[e.a]) + n.y + nombres[e.b]
        if (e.tipo === "nueva") return n.nueva
        if (e.tipo === "lluvia") return e.lluvia[idioma]
        if (e.tipo === "lanzamiento") return (e.cohete ? e.cohete + " · " : "") + e.nombre
        if (e.tipo === "iss") return "ISS"
        return (e.tipo === "eclipse-sol" ? n.eclipseSol : n.eclipseLuna)
    }
    function lineaEvento(e) {
        var lejos = e.t - instante() > 200 * 86400000
        var extra = e.tipo === "lluvia" ? " · " + e.zhr + "/H"
                  : e.tipo.indexOf("eclipse") === 0 ? " · " + (e.visible ? nombres.seVe : nombres.noSeVe)
                  : e.tipo === "conjuncion" ? " · " + e.sep.toFixed(1) + "°"
                  : e.tipo === "iss" ? " · " + Math.max(1, Math.round((e.fin - e.t) / 60000)) + " MIN · " + Math.round(e.altMax) + "°" : ""
        return nombreEvento(e) + " · " + fechaCorta(e.t, lejos) + extra
    }
    function calculaCalendario() {
        if (!listo) return
        var t = instante()
        var ev = C.proximos(t, ubicacion[0], ubicacion[1], 62)
        visibles = C.visiblesEstaNoche(t, ubicacion[0], ubicacion[1])
        var lz = lanzamientosActivos ? lanzamientos.filter(function (l) { return l.t > t && l.t - t < 62 * 86400000 })
            .map(function (l) { return { t: l.t, tipo: "lanzamiento", nombre: l.nombre, cohete: l.cohete } }) : []
        var iss = issActiva && tleIss ? I.pasos(tleIss, t, ubicacion[0], ubicacion[1], 72).map(function (x) { return { t: x.t, fin: x.fin, altMax: x.altMax, tipo: "iss" } }) : []
        ev = ev.concat(iss).sort(function (a, b) { return a.t - b.t })          // la ISS también avisa el mismo día
        // como mucho un lanzamiento y un paso de la ISS en el recuadro (los próximos), para no tapar el cielo
        calendario = ev.filter(function (e) { return e.tipo !== "nueva" && e.tipo !== "iss" }).concat(lz.slice(0, 1), iss.slice(0, 1))
            .sort(function (a, b) { return a.t - b.t }).slice(0, 3)
        if (!demo && avisosActivos) avisa(t, ev)
    }
    function avisa(t, ev) {
        var hoy = new Date(t).toDateString(), manana = new Date(t + 86400000).toDateString()
        for (var i = 0; i < ev.length; i++) {
            var e = ev[i], dia = new Date(e.t).toDateString()
            if (e.tipo === "nueva") continue
            var importante = e.tipo.indexOf("eclipse") === 0 && e.visible
            if (dia !== hoy && !(importante && dia === manana)) continue
            var id = e.tipo + "-" + new Date(e.t).toISOString().slice(0, 10) + (dia === hoy ? "" : "-vispera")
            var titulo = (dia === hoy ? nombres.hoy : nombres.manana) + ": " + nombreEvento(e)
            var cuerpo = lineaEvento(e)
            // mkdir es atómico: con varias pantallas (varios fondos) solo avisa uno, y una sola vez
            orden.connectSource("d=\"${XDG_CACHE_HOME:-$HOME/.cache}/paleblue/avisos\"; mkdir -p \"$d\"; mkdir \"$d/" + id
                + "\" 2>/dev/null && { notify-send -a PaleBlue -i start-here-kde \"" + titulo + "\" \"" + cuerpo
                + "\" 2>/dev/null || kdialog --title PaleBlue --passivepopup \"" + titulo + "\" 10; }; true")
        }
    }
    Timer { interval: root.demo ? 20000 : 3600000; running: root.listo; repeat: true; triggeredOnStart: true; onTriggered: root.calculaCalendario() }

    // ------------------------------------------------------------ claro u oscuro según el sol (opcional)
    // config.json "claroOscuro": true. Solo cambia entre los dos esquemas de PaleBlue: si tienes otro
    // esquema puesto, no lo toca. Claro desde que el Sol pasa de -6° (amanece) hasta que vuelve a bajar.
    property bool claroOscuro: false
    function revisaClaroOscuro() {
        if (!claroOscuro || demo) return
        var alt = A.altAz(A.vectorSol(Date.now()), ubicacion[0], ubicacion[1]).alt
        var quiero = alt > -6 ? "PaleBlueClaro" : "PaleBlue"
        orden.connectSource("c=$(kreadconfig6 --file kdeglobals --group General --key ColorScheme); case \"$c\" in PaleBlue|PaleBlueClaro) [ \"$c\" = " + quiero + " ] || plasma-apply-colorscheme " + quiero + " >/dev/null 2>&1;; esac; true")
    }
    onClaroOscuroChanged: revisaClaroOscuro()
    Timer { interval: 60000; running: root.claroOscuro && !root.demo; repeat: true; onTriggered: root.revisaClaroOscuro() }

    // ------------------------------------------------------------ naves
    property var vuelo: ({})
    property int latido: 0
    function mueve() {
        var s = (Date.now() - arranque) / 1000, o = {}
        for (var i = 0; i < N.LISTA.length; i++) {
            var e = N.LISTA[i], a = N.avance(e, s, demo ? 6 : 1, forzadas.indexOf(e.id) >= 0)
            if (a.p >= 0) o[e.id] = N.posicion(e.id, a.p, a.ciclo, lw, lh)
        }
        if (JSON.stringify(o) !== JSON.stringify(vuelo)) vuelo = o
        latido = Math.floor(s * 2)
    }
    Timer { interval: 100; running: !root.pausado; repeat: true; onTriggered: root.mueve() }

    // ------------------------------------------------------------ dibujo
    Rectangle { anchors.fill: parent; color: P.COLORES[0] }
    Image { id: mapa; source: "../texturas/mapa.png"; visible: false; smooth: false; asynchronous: true }
    Image { id: relieve; source: "../texturas/relieve.png"; visible: false; smooth: false; asynchronous: true }
    Image { id: estrellas; source: "../texturas/estrellas.png"; visible: false; smooth: false }
    Image { id: planetas; source: "../texturas/planetas.png"; visible: false; smooth: false }

    readonly property var textos: ({
        es: { superluna: "SUPERLUNA", luna: "LUNA", y: " Y ", estaNoche: "ESTA NOCHE:", est_primavera: "EQUINOCCIO DE PRIMAVERA", est_verano: "SOLSTICIO DE VERANO", est_otono: "EQUINOCCIO DE OTOÑO", est_invierno: "SOLSTICIO DE INVIERNO", aqui: "ESTÁS AQUÍ", llena: "LUNA LLENA", nueva: "LUNA NUEVA", eclipseSol: "ECLIPSE DE SOL", eclipseLuna: "ECLIPSE DE LUNA", seVe: "SE VE AQUÍ", noSeVe: "NO SE VE AQUÍ", hoy: "HOY", manana: "MAÑANA", cielo: "PRÓXIMO EN EL CIELO", datosLanz: "LANZAMIENTO · THE SPACE DEVS", mQuieto: "PaleBlue: quedarse en mi ciudad", mCada: "PaleBlue: una vuelta de vez en cuando", mGira: "PaleBlue: girar siempre", mVuelta: "PaleBlue: dar una vuelta ahora", lluvia: "LLUVIA · OPEN-METEO", Mercury: "MERCURIO", Venus: "VENUS", Mars: "MARTE", Jupiter: "JÚPITER", Saturn: "SATURNO", Uranus: "URANO", Neptune: "NEPTUNO" },
        en: { superluna: "SUPERMOON", luna: "MOON", y: " AND ", estaNoche: "TONIGHT:", est_primavera: "SPRING EQUINOX", est_verano: "SUMMER SOLSTICE", est_otono: "AUTUMN EQUINOX", est_invierno: "WINTER SOLSTICE", aqui: "YOU ARE HERE", llena: "FULL MOON", nueva: "NEW MOON", eclipseSol: "SOLAR ECLIPSE", eclipseLuna: "LUNAR ECLIPSE", seVe: "VISIBLE HERE", noSeVe: "NOT VISIBLE HERE", hoy: "TODAY", manana: "TOMORROW", cielo: "NEXT IN THE SKY", datosLanz: "LAUNCH · THE SPACE DEVS", mQuieto: "PaleBlue: stay on my city", mCada: "PaleBlue: spin now and then", mGira: "PaleBlue: keep spinning", mVuelta: "PaleBlue: spin once now", lluvia: "RAIN · OPEN-METEO", Mercury: "MERCURY", Venus: "VENUS", Mars: "MARS", Jupiter: "JUPITER", Saturn: "SATURN", Uranus: "URANUS", Neptune: "NEPTUNE" },
        it: { superluna: "SUPERLUNA", luna: "LUNA", y: " E ", estaNoche: "STANOTTE:", est_primavera: "EQUINOZIO DI PRIMAVERA", est_verano: "SOLSTIZIO ESTIVO", est_otono: "EQUINOZIO AUTUNNALE", est_invierno: "SOLSTIZIO INVERNALE", aqui: "SEI QUI", llena: "LUNA PIENA", nueva: "LUNA NUOVA", eclipseSol: "ECLISSI DI SOLE", eclipseLuna: "ECLISSI DI LUNA", seVe: "VISIBILE QUI", noSeVe: "NON VISIBILE QUI", hoy: "OGGI", manana: "DOMANI", cielo: "PROSSIMO IN CIELO", datosLanz: "LANCIO · THE SPACE DEVS", mQuieto: "PaleBlue: resta sulla mia città", mCada: "PaleBlue: un giro ogni tanto", mGira: "PaleBlue: gira sempre", mVuelta: "PaleBlue: fai un giro ora", lluvia: "PIOGGIA · OPEN-METEO", Mercury: "MERCURIO", Venus: "VENERE", Mars: "MARTE", Jupiter: "GIOVE", Saturn: "SATURNO", Uranus: "URANO", Neptune: "NETTUNO" },
        de: { superluna: "SUPERMOND", luna: "MOND", y: " UND ", estaNoche: "HEUTE NACHT:", est_primavera: "FRÜHLINGSANFANG", est_verano: "SOMMERSONNENWENDE", est_otono: "HERBSTANFANG", est_invierno: "WINTERSONNENWENDE", aqui: "DU BIST HIER", llena: "VOLLMOND", nueva: "NEUMOND", eclipseSol: "SONNENFINSTERNIS", eclipseLuna: "MONDFINSTERNIS", seVe: "HIER SICHTBAR", noSeVe: "HIER NICHT SICHTBAR", hoy: "HEUTE", manana: "MORGEN", cielo: "DEMNÄCHST AM HIMMEL", datosLanz: "START · THE SPACE DEVS", mQuieto: "PaleBlue: bei meiner Stadt bleiben", mCada: "PaleBlue: ab und zu drehen", mGira: "PaleBlue: immer drehen", mVuelta: "PaleBlue: jetzt einmal drehen", lluvia: "REGEN · OPEN-METEO", Mercury: "MERKUR", Venus: "VENUS", Mars: "MARS", Jupiter: "JUPITER", Saturn: "SATURN", Uranus: "URANUS", Neptune: "NEPTUN" },
        fr: { superluna: "SUPERLUNE", luna: "LUNE", y: " ET ", estaNoche: "CETTE NUIT :", est_primavera: "ÉQUINOXE DE PRINTEMPS", est_verano: "SOLSTICE D’ÉTÉ", est_otono: "ÉQUINOXE D’AUTOMNE", est_invierno: "SOLSTICE D’HIVER", aqui: "VOUS ÊTES ICI", llena: "PLEINE LUNE", nueva: "NOUVELLE LUNE", eclipseSol: "ÉCLIPSE DE SOLEIL", eclipseLuna: "ÉCLIPSE DE LUNE", seVe: "VISIBLE ICI", noSeVe: "PAS VISIBLE ICI", hoy: "AUJOURD’HUI", manana: "DEMAIN", cielo: "PROCHAINEMENT DANS LE CIEL", datosLanz: "LANCEMENT · THE SPACE DEVS", mQuieto: "PaleBlue : rester sur ma ville", mCada: "PaleBlue : un tour de temps en temps", mGira: "PaleBlue : tourner sans arrêt", mVuelta: "PaleBlue : faire un tour maintenant", lluvia: "PLUIE · OPEN-METEO", Mercury: "MERCURE", Venus: "VÉNUS", Mars: "MARS", Jupiter: "JUPITER", Saturn: "SATURNE", Uranus: "URANUS", Neptune: "NEPTUNE" },
        pt: { superluna: "SUPERLUA", luna: "LUA", y: " E ", estaNoche: "ESTA NOITE:", est_primavera: "EQUINÓCIO DE PRIMAVERA", est_verano: "SOLSTÍCIO DE VERÃO", est_otono: "EQUINÓCIO DE OUTONO", est_invierno: "SOLSTÍCIO DE INVERNO", aqui: "ESTÁS AQUI", llena: "LUA CHEIA", nueva: "LUA NOVA", eclipseSol: "ECLIPSE SOLAR", eclipseLuna: "ECLIPSE LUNAR", seVe: "VISÍVEL AQUI", noSeVe: "NÃO VISÍVEL AQUI", hoy: "HOJE", manana: "AMANHÃ", cielo: "PRÓXIMO NO CÉU", datosLanz: "LANÇAMENTO · THE SPACE DEVS", mQuieto: "PaleBlue: ficar na minha cidade", mCada: "PaleBlue: uma volta de vez em quando", mGira: "PaleBlue: girar sempre", mVuelta: "PaleBlue: dar uma volta agora", lluvia: "CHUVA · OPEN-METEO", Mercury: "MERCÚRIO", Venus: "VÉNUS", Mars: "MARTE", Jupiter: "JÚPITER", Saturn: "SATURNO", Uranus: "ÚRANO", Neptune: "NEPTUNO" }
    })
    readonly property var nombres: textos[idioma]

    // rótulos de los planetas visibles, apartando los que se pisen
    readonly property var rotulos: {
        var out = []
        if (!astro || !etiquetas) return out
        for (var i = 0; i < astro.planetas.length; i++) {
            var p = astro.planetas[i]
            if (!p.visible) continue
            var texto = nombres[p.nombre], ancho = texto.length * 7
            // a la derecha, a la izquierda, debajo o encima del planeta: el primer hueco libre
            var sitios = [[p.x + p.sw + 4, p.y - 7], [p.x - p.sw - 4 - ancho, p.y - 7], [p.x - ancho / 2, p.y + p.sh + 3], [p.x - ancho / 2, p.y - p.sh - 17]]
            var x = sitios[0][0], y = sitios[0][1]
            for (var k = 0; k < sitios.length; k++) {
                var sx = Math.round(sitios[k][0]), sy = sitios[k][1]
                var libre = sx >= 2 && sx + ancho <= lw - 2
                    && Math.hypot(sx + ancho - disp.CX, sy + 7 - disp.CY) > disp.R
                    && !out.some(function (r) { return sy < r.y + 14 && r.y < sy + 14 && sx < r.x + r.ancho + 4 && r.x < sx + ancho + 4 })
                    && !astro.planetas.some(function (q) { return q.visible && q !== p && q.x + q.sw > sx && q.x - q.sw < sx + ancho && q.y + q.sh > sy && q.y - q.sh < sy + 14 })
                if (libre) { x = sx; y = sy; break }
            }
            out.push({ texto: texto, x: x, y: y, ancho: ancho })
        }
        return out
    }

    Item {
        id: lienzo
        width: root.lw
        height: root.lh
        transform: Scale { xScale: root.factor / root.dpr; yScale: root.factor / root.dpr }
        layer.enabled: true
        layer.smooth: false
        layer.textureSize: Qt.size(root.lw, root.lh)

        ShaderEffect {
            id: escena
            width: root.lw
            height: root.lh
            vertexShader: "../shaders/escena.vert.qsb"
            fragmentShader: "../shaders/escena.frag.qsb"
            blending: false
            property var mapa: root.mapa_
            property var relieve: root.relieve_
            property var estrellas: root.estrellas_
            property var planetas: root.planetas_
            property matrix4x4 camM
            property matrix4x4 camC
            property vector4d lienzo
            property vector4d optica
            property vector4d solT
            property vector4d lunaT
            property vector4d usuario
            property vector4d solP
            property vector4d lunaP
            property vector4d lunaL
            property vector4d capaA
            property vector4d capaB
            property vector4d tiempo
            property vector4d plan0
            property vector4d plan1
            property vector4d plan2
            property vector4d plan3
            property vector4d plan4
            property vector4d plan5
            property vector4d plan6
        }
        ShaderEffectSource {
            id: foto
            width: root.lw
            height: root.lh
            sourceItem: escena
            hideSource: true
            live: false
            smooth: false
            textureSize: Qt.size(root.lw, root.lh)
            visible: false
        }
        // las ciudades titilan: capa aparte, 8 veces por segundo, sin recalcular la escena
        ShaderEffect {
            id: brillo
            width: root.lw
            height: root.lh
            vertexShader: "../shaders/brillo.vert.qsb"
            fragmentShader: "../shaders/brillo.frag.qsb"
            property var src: foto
            property real tic: 0
            property vector2d lienzo: Qt.vector2d(root.lw, root.lh)
            Timer {
                // con el Sol muy alto no se ve ninguna ciudad: no se gasta
                interval: 125; repeat: true
                running: !root.pausado && !!root.astro && root.astro.altSol < 40
                onTriggered: brillo.tic = (brillo.tic + 1) % 4800
            }
        }

        Repeater {
            model: root.rotulos
            Rotulo { required property var modelData; x: modelData.x; y: modelData.y; texto: modelData.texto }
        }

        // recuadro HUD con lo próximo en el cielo (abajo a la derecha, por encima de una barra inferior)
        Item {
            id: hud
            visible: root.etiquetas && root.calendario.length > 0
            readonly property var lineas: (root.visibles.length ? [root.nombres.estaNoche + " " + root.visibles.map(function (n) { return root.nombres[n] }).join(" · ")] : [])
                .concat(root.calendario.map(function (e) { return root.lineaEvento(e) }))
            readonly property int ancho: Math.max(root.nombres.cielo.length, Math.max.apply(null, lineas.map(function (l) { return l.length }).concat([0]))) * 7 + 12
            width: ancho
            height: 14 * (lineas.length + 1) + 12
            x: root.lw - width - 12
            y: root.lh - height - Math.round(36 * root.disp.k)
            Rectangle { anchors.fill: parent; color: P.COLORES[P.BASE.espacio]; opacity: 0.78 }
            Rectangle { x: 0; y: 0; width: parent.width; height: 1; color: P.COLORES[P.BASE.cian + 2] }       // borde iluminado desde arriba
            Rectangle { x: 0; y: 1; width: 1; height: parent.height - 1; color: P.COLORES[P.BASE.oceano + 2] }
            Rectangle { x: parent.width - 1; y: 1; width: 1; height: parent.height - 1; color: P.COLORES[P.BASE.oceano + 2] }
            Rectangle { x: 0; y: parent.height - 1; width: parent.width; height: 1; color: P.COLORES[P.BASE.oceano + 1] }
            Rotulo { x: 6; y: 5; texto: root.nombres.cielo }
            Rectangle { x: 6; y: 20; width: parent.width - 12; height: 1; color: P.COLORES[P.BASE.oceano + 1] }
            Repeater {
                model: hud.lineas
                Rotulo { required property var modelData; required property int index; x: 6; y: 24 + index * 14; texto: modelData }
            }
        }

        // «estás aquí»: un píxel que late sobre tu ciudad (o sobre el destino, con su nombre)
        Item {
            visible: (root.destino || root.lanzActivo ? root.etiquetas : root.marcaAqui) && !root.viajando && root.inicioGiro < 0 && (root.modo !== "gira" || root.enCasa)
            x: root.disp.ux
            y: root.disp.uy
            Rectangle { x: -1; y: -1; width: 3; height: 3; color: P.COLORES[P.BASE.cian + 3] }
            Repeater {
                model: [[0, -4], [0, 4], [-4, 0], [4, 0]]
                Rectangle {
                    required property var modelData
                    visible: root.latido % 2 === 0
                    x: modelData[0]; y: modelData[1]; width: 1; height: 1
                    color: P.COLORES[P.BASE.cian + 3]
                }
            }
            Rectangle { x: -16; y: 0; width: 10; height: 1; color: P.COLORES[P.BASE.cian + 2] }
            Rotulo { x: -18 - width; y: -7; texto: root.lanzActivo ? root.lanzActivo.nombre + " · " + root.cuentaLanz() : root.destino ? (root.destino.nombre || "·") : root.nombres.aqui }
            Rotulo { visible: !root.destino && !root.lanzActivo && root.lluvia > 0 && root.etiquetas; x: -18 - width; y: 8; texto: root.nombres.lluvia }
            Rotulo { visible: !!root.lanzActivo; x: -18 - width; y: 8; texto: root.nombres.datosLanz }
        }

        // cohete: despega en T-0 desde la plataforma (que está donde la marca), acelera y se tumba hacia el
        // este (a la derecha: el norte está arriba). Estela de humo que se desvanece. Todo en píxeles de lienzo.
        Item {
            id: cohete
            visible: !!root.lanzActivo && !root.viajando && root.segLanz >= 0 && root.segLanz < 45
            x: root.disp.ux
            y: root.disp.uy
            function pos(t) { t = Math.max(t, 0); return [0.02 * t * t * t, -(1.2 * t * t + 2 * t)] }   // [este, arriba]
            readonly property var ahora: pos(root.segLanz)
            readonly property real angulo: { var t = Math.max(root.segLanz, 0.1); return Math.atan2(0.06 * t * t, 2.4 * t + 2) * 180 / Math.PI }
            // humo en la plataforma, los primeros segundos
            Repeater {
                model: [[-5, 0], [-3, -1], [3, -1], [5, 0], [-7, 1], [7, 1]]
                Rectangle {
                    required property var modelData
                    readonly property real crece: Math.min(root.segLanz / 3, 1)
                    visible: root.segLanz < 12
                    opacity: Math.max(0, 1 - root.segLanz / 12) * 0.8
                    x: modelData[0] * (1 + crece) - 1; y: modelData[1] - crece * 2; width: 3; height: 2
                    color: P.COLORES[P.BASE.hielo + 1]
                }
            }
            // estela: dónde estuvo el cohete hace 0,4 s, 0,8 s...
            Repeater {
                model: 24
                Rectangle {
                    required property int index
                    readonly property real tt: root.segLanz - (index + 1) * 0.4
                    readonly property var p: cohete.pos(tt)
                    visible: tt > 0
                    x: Math.round(p[0]) - 1; y: Math.round(p[1]) + 7
                    width: index < 4 ? 3 : 4; height: 3
                    opacity: (1 - index / 24) * 0.75
                    color: index < 2 ? P.COLORES[P.BASE.ambar + 3] : P.COLORES[P.BASE.hielo + 1]
                }
            }
            Item {
                x: Math.round(cohete.ahora[0]); y: Math.round(cohete.ahora[1])
                rotation: cohete.angulo
                scale: 2                        // cada píxel del dibujo, 2 del lienzo: se ve sin perder el estilo
                transformOrigin: Item.Bottom
                width: 1; height: 1
                Rectangle { x: -1; y: -9; width: 3; height: 9; color: P.COLORES[P.BASE.hielo + 3] }       // cuerpo
                Rectangle { x: 0; y: -10; width: 1; height: 1; color: P.COLORES[P.BASE.hielo + 2] }        // punta
                Rectangle { x: -1; y: -6; width: 3; height: 1; color: P.COLORES[P.BASE.hielo + 1] }        // franja
                Rectangle { x: -2; y: -2; width: 1; height: 2; color: P.COLORES[P.BASE.hielo + 1] }        // aletas
                Rectangle { x: 2; y: -2; width: 1; height: 2; color: P.COLORES[P.BASE.hielo + 1] }
                Rectangle { x: -1; y: 0; width: 3; height: 2 + (root.latido % 2); color: P.COLORES[P.BASE.ambar + 3] }   // llama
                Rectangle { x: 0; y: 1; width: 1; height: 2 + (root.latido % 3); color: P.COLORES[P.BASE.ambar + 1] }
            }
        }

        Image {
            visible: !!root.vuelo.cometa
            x: visible ? root.vuelo.cometa[0] : 0
            y: visible ? root.vuelo.cometa[1] : 0
            source: "../texturas/cometa.png"; smooth: false
        }
        Image {
            visible: !!root.vuelo.fugaz
            x: visible ? root.vuelo.fugaz[0] : 0
            y: visible ? root.vuelo.fugaz[1] : 0
            source: "../texturas/fugaz.png"; smooth: false
        }
        Image {
            visible: !!root.vuelo.satelite
            x: visible ? root.vuelo.satelite[0] : 0
            y: visible ? root.vuelo.satelite[1] : 0
            source: "../texturas/satelite" + (root.latido % 3 === 0 ? 1 : 0) + ".png"; smooth: false
        }
        Image {
            visible: !!root.vuelo.transbordador
            x: visible ? root.vuelo.transbordador[0] : 0
            y: visible ? root.vuelo.transbordador[1] : 0
            source: "../texturas/transbordador" + (root.latido % 2) + ".png"; smooth: false
        }
        Item {
            visible: !!root.vuelo.iss
            x: visible ? root.vuelo.iss[0] : 0
            y: visible ? root.vuelo.iss[1] : 0
            Image { source: "../texturas/iss.png"; smooth: false }
            Rotulo { visible: root.etiquetas; x: 3; y: 12; texto: "ISS" }
        }
    }

    // el shader necesita las imágenes con otro nombre dentro de su propio ámbito
    readonly property Image mapa_: mapa
    readonly property Image relieve_: relieve
    readonly property Image estrellas_: estrellas
    readonly property Image planetas_: planetas
}
