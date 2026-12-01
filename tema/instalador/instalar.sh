#!/usr/bin/env bash
# PaleBlue - instalador. Solo toca tu usuario (sin sudo) y se puede deshacer.
#   ./instalar.sh                 instala y aplica el tema completo (KDE Plasma 6)
#   ./instalar.sh --grafico       lo mismo con ventanas de KDE (lo que hace el doble clic)
#   ./instalar.sh --sin-aplicar   solo copia los ficheros, sin cambiar tus ajustes
#   ./instalar.sh --sin-fondo     no pone el fondo animado (ni en el escritorio ni en el bloqueo)
#   ./instalar.sh --claro         usa el esquema de colores claro
# Para volver atras: Quitar PaleBlue (menu) o ./revertir.sh  |  quitarlo del todo: ./desinstalar.sh
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
APLICAR=1; SIN_FONDO=0; CLARO=0; GRAFICO=0
for a in "$@"; do case "$a" in
  --grafico) GRAFICO=1;; --sin-aplicar) APLICAR=0;; --sin-fondo) SIN_FONDO=1;; --claro) CLARO=1;;
  -h|--help) sed -n 2,9p "$0"; exit 0;; *) echo "Opcion desconocida: $a" >&2; exit 2;; esac; done
# shellcheck source=comun.sh
. "$AQUI/comun.sh"

# ---- 1. Comprobaciones ----
if [ "$APLICAR" = 1 ] && viva && ! plasma6; then
  fallo "$(t 'PaleBlue necesita KDE Plasma 6 y no lo detecto en este equipo (si tienes Plasma 5, no es compatible). No he tocado nada.' 'PaleBlue needs KDE Plasma 6 and I cannot detect it on this system (Plasma 5 is not supported). Nothing was changed.')"
fi
falta=(); for c in kwriteconfig6 kreadconfig6 fc-cache; do command -v "$c" >/dev/null 2>&1 || falta+=("$c"); done
if [ ${#falta[@]} -gt 0 ]; then
  case "$(familia)" in debian) p="kde-cli-tools libkf6config-bin fontconfig";; fedora) p="kf6-kconfig fontconfig";; *) p="kconfig fontconfig";; esac
  fallo "$(t 'Faltan estas herramientas:' 'Missing tools:') ${falta[*]}
$(t 'Instalalas tu mismo (PaleBlue nunca ejecuta sudo) con algo como:' 'Install them yourself (PaleBlue never runs sudo) with something like:')
  $(comando_deps "$p")"
fi

# ---- 2. Que se va a hacer (en modo grafico se pregunta) ----
if [ "$GRAFICO" = 1 ]; then
  sel="$(kdialog --title "$TITULO" --checklist "$(t 'Se instalara PaleBlue: colores, ventanas, barra, iconos, cursor, terminal y editor.
Antes se guarda una copia de tus ajustes y se puede deshacer. No usa sudo.

Marca lo que quieres:' 'PaleBlue will be installed: colors, windows, panel, icons, cursor, terminal and editor.
A backup of your settings is made first and it can be undone. No sudo.

Choose:')" \
      fondo "$(t 'Fondo animado de la Tierra (tambien en el bloqueo)' 'Animated Earth wallpaper (also on the lock screen)')" on \
      claro "$(t 'Colores claros en las ventanas' 'Light window colors')" off)" || exit 0
  case "$sel" in *fondo*) :;; *) SIN_FONDO=1;; esac
  case "$sel" in *claro*) CLARO=1;; esac
fi

# ---- 3. Pasos ----
hacer_copia() {
  [ -e "$COPIA/manifiesto" ] && { info "$(t 'Ya hay copia del estado original: se conserva' 'Original-state backup already exists: kept')"; return 0; }
  mkdir -p "$COPIA/conf"; : > "$COPIA/manifiesto.tmp"
  for f in "${FICHEROS_CONF[@]}"; do
    if [ -e "$CONF/$f" ]; then mkdir -p "$COPIA/conf/$(dirname "$f")"; cp -a "$CONF/$f" "$COPIA/conf/$f"; echo "tenia $f" >> "$COPIA/manifiesto.tmp"
    else echo "nuevo $f" >> "$COPIA/manifiesto.tmp"; fi
  done
  date -Iseconds > "$COPIA/fecha"; mv "$COPIA/manifiesto.tmp" "$COPIA/manifiesto"   # el manifiesto existe solo si la copia esta completa
  info "$(t 'Copia de tus ajustes guardada en' 'Backup of your settings saved in') $COPIA"
}

copiar() { # copiar ORIGEN_REL DESTINO  y lo anota en la lista (para desinstalar)
  local o="$AQUI/$1" d="$2"
  [ -e "$o" ] || { echo "   (omitido, no existe en el paquete: $1)"; return 0; }
  rm -rf "$d"; mkdir -p "$(dirname "$d")"; cp -a "$o" "$d"; echo "$d" >> "$LISTA.nuevo"
}

principal() {
  mkdir -p "$RAIZ"; : > "$LISTA.nuevo"
  [ -e "$LISTA" ] && cat "$LISTA" >> "$LISTA.nuevo"
  [ "$APLICAR" = 1 ] && hacer_copia

  info "$(t 'Copiando ficheros' 'Copying files')"
  for e in PaleBlue PaleBlueClaro; do copiar "share/color-schemes/$e.colors" "$DATA/color-schemes/$e.colors"; done
  copiar share/konsole/PaleBlue.colorscheme "$DATA/konsole/PaleBlue.colorscheme"
  copiar share/konsole/PaleBlue.profile "$DATA/konsole/PaleBlue.profile"
  copiar share/org.kde.syntax-highlighting/themes/PaleBlue.theme "$DATA/org.kde.syntax-highlighting/themes/PaleBlue.theme"
  copiar share/aurorae/themes/PaleBlue "$DATA/aurorae/themes/PaleBlue"
  copiar share/plasma/desktoptheme/PaleBlue "$DATA/plasma/desktoptheme/PaleBlue"
  copiar share/plasma/look-and-feel/org.paleblue.desktop "$DATA/plasma/look-and-feel/org.paleblue.desktop"
  [ "$SIN_FONDO" = 1 ] || copiar share/plasma/wallpapers/org.paleblue.wallpaper "$DATA/plasma/wallpapers/org.paleblue.wallpaper"
  [ "$SIN_FONDO" = 1 ] || copiar share/plasma/plasmoids/org.paleblue.controles "$DATA/plasma/plasmoids/org.paleblue.controles"
  copiar share/icons/PaleBlue "$DATA/icons/PaleBlue"
  copiar share/icons/PaleBlue-cursors "$DATA/icons/PaleBlue-cursors"
  copiar share/fonts/paleblue "$DATA/fonts/paleblue"
  for s in comun.sh instalar.sh revertir.sh desinstalar.sh LEEME.md; do [ -e "$AQUI/$s" ] && cp -a "$AQUI/$s" "$RAIZ/$s"; done
  cp -a "$AQUI/share/kio/color-carpeta.sh" "$RAIZ/color-carpeta.sh"
  chmod +x "$RAIZ"/*.sh
  # menu de clic derecho en las carpetas (KDE solo lo carga si es ejecutable)
  mkdir -p "$DATA/kio/servicemenus"; m="$DATA/kio/servicemenus/paleblue-color-carpeta.desktop"
  sed "s|__RAIZ__|$RAIZ|g" "$AQUI/share/kio/paleblue-color-carpeta.desktop" > "$m"; chmod +x "$m"; echo "$m" >> "$LISTA.nuevo"
  # accesos del menu para quitar/desinstalar sin buscar la carpeta del paquete
  mkdir -p "$DATA/applications"
  for x in quitar:revertir desinstalar:desinstalar; do
    n="${x%%:*}"; s="${x##*:}"; f="$DATA/applications/paleblue-$n.desktop"
    if [ "$n" = quitar ]; then nom="$(t 'Quitar' 'Remove')"; else nom="$(t 'Desinstalar' 'Uninstall')"; fi
    printf '[Desktop Entry]\nType=Application\nName=%s PaleBlue\nComment=PaleBlue\nExec=%s --grafico\nIcon=preferences-desktop-theme\nTerminal=false\nCategories=Settings;\n' \
      "$nom" "$RAIZ/$s.sh" > "$f"; echo "$f" >> "$LISTA.nuevo"
  done
  # cursor: algunas aplicaciones solo lo buscan en ~/.icons
  if [ -d "$DATA/icons/PaleBlue-cursors" ]; then mkdir -p "$HOME/.icons"; ln -sfn "$DATA/icons/PaleBlue-cursors" "$HOME/.icons/PaleBlue-cursors"; echo "$HOME/.icons/PaleBlue-cursors" >> "$LISTA.nuevo"; fi
  sort -u "$LISTA.nuevo" > "$LISTA"; rm -f "$LISTA.nuevo"
  fc-cache -f "$DATA/fonts" >/dev/null 2>&1 || true

  if [ "$APLICAR" = 0 ]; then info "$(t 'Copiado. No se ha cambiado ningun ajuste.' 'Copied. No setting was changed.')"; return 0; fi

  info "$(t 'Aplicando ajustes' 'Applying settings')"
  local K="kwriteconfig6" esquema=PaleBlue
  [ "$CLARO" = 1 ] && esquema=PaleBlueClaro
  $K --file kdeglobals --group General --key ColorScheme "$esquema"
  $K --file kdeglobals --group Icons --key Theme PaleBlue
  $K --file kdeglobals --group KDE --key LookAndFeelPackage org.paleblue.desktop
  $K --file plasmarc --group Theme --key name PaleBlue
  $K --file kcminputrc --group Mouse --key cursorTheme PaleBlue-cursors
  $K --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
  $K --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__PaleBlue
  $K --file ksplashrc --group KSplash --key Theme org.paleblue.desktop
  $K --file ksplashrc --group KSplash --key Engine KSplashQML
  $K --file konsolerc --group "Desktop Entry" --key DefaultProfile PaleBlue.profile
  for e in katerc kwriterc; do $K --file "$e" --group "KTextEditor Renderer" --key "Color Theme" PaleBlue; done
  if [ "$SIN_FONDO" = 0 ]; then
    $K --file kscreenlockerrc --group Greeter --key WallpaperPlugin org.paleblue.wallpaper
    # privacidad: con el equipo bloqueado, quien pase por delante no ve «estás aquí»
    $K --file kscreenlockerrc --group Greeter --group Wallpaper --group org.paleblue.wallpaper --group General --key MarcaAqui false
  fi

  if viva; then
    plasma-apply-colorscheme "$esquema" >/dev/null 2>&1 || true
    plasma-apply-desktoptheme PaleBlue >/dev/null 2>&1 || true
    plasma-apply-cursortheme breeze_cursors >/dev/null 2>&1 || true; sleep 1   # fuerza el evento de cambio (si no, KWin no recarga)
    plasma-apply-cursortheme PaleBlue-cursors >/dev/null 2>&1 || true
    command -v dbus-send >/dev/null 2>&1 && {
      dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:0 2>/dev/null || true
      dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:4 int32:0 2>/dev/null || true; }
    kwin_recargar
    [ "$SIN_FONDO" = 0 ] && shell_script 'var ds = desktops(); for (var i = 0; i < ds.length; i++) { ds[i].wallpaperPlugin = "org.paleblue.wallpaper"; }'
    # botones del fondo (el fondo no recibe clics): encima del recuadro «PRÓXIMO EN EL CIELO», a la derecha.
    # Mismas cuentas que main.qml, en píxeles físicos: factor = floor(alto/540 + 0.25); recuadro de 4 líneas
    # = 82 px de lienzo, a 12 del borde derecho y a 36·lh/600 del de abajo. Plasma ignora la x,y de addWidget
    # en el escritorio: la posición va en la clave ItemGeometries-<ancho>x<alto> (píxeles lógicos) del escritorio.
    # Solo si no está ya puesto.
    escala="$(kscreen-doctor -j 2>/dev/null | grep -o '"scale": *[0-9.]*' | head -1 | grep -o '[0-9.]*$')"; escala="${escala:-1}"
    # sitio(d) -> [x, y, ancho, alto] del widget en coordenadas del escritorio (lógicas, tras las barras de arriba/izquierda)
    SITIO="var ESCALA = $escala;"' function sitio(d) {
        var g = screenGeometry(d.screen), alto = g.height * ESCALA;
        var f = Math.max(1, Math.floor(alto / 540 + 0.25)), lh = Math.ceil(alto / f);
        var w = 560, h = 64;
        var x = Math.round(g.width - 12 * f / ESCALA - w), y = Math.round(g.height - (Math.round(36 * lh / 600) + 82 + 4) * f / ESCALA - h);
        var ps = panels(), arriba = 0, izq = 0;
        for (var p = 0; p < ps.length; p++) if (ps[p].screen == d.screen) { if (ps[p].location == "top") arriba += ps[p].height; if (ps[p].location == "left") izq += ps[p].height; }
        return [x - izq, y - arriba, w, h, g]; }'
    [ "$SIN_FONDO" = 0 ] && shell_script "$SITIO"' var ds = desktops(); for (var i = 0; i < ds.length; i++) { var d = ds[i];
        var ya = false, ws = d.widgets(); for (var j = 0; j < ws.length; j++) if (String(ws[j].type) == "org.paleblue.controles") ya = true;
        if (ya) continue;
        var s = sitio(d); d.addWidget("org.paleblue.controles", s[0], s[1], s[2], s[3]); }'
    # Plasma a veces guarda 0,0 justo después de añadirlo: se espera y se corrige si sigue ahí (raíz del grupo)
    sleep 2
    [ "$SIN_FONDO" = 0 ] && shell_script "$SITIO"' var ds = desktops(); for (var i = 0; i < ds.length; i++) { var d = ds[i];
        var s = sitio(d), g = s[4], ws = d.widgets(); d.currentConfigGroup = [];
        var claves = ["ItemGeometries-" + Math.round(g.width) + "x" + Math.round(g.height), "ItemGeometriesHorizontal"];
        for (var j = 0; j < ws.length; j++) { if (String(ws[j].type) != "org.paleblue.controles") continue;
            for (var k = 0; k < claves.length; k++) { var v = String(d.readConfig(claves[k], "")), re = new RegExp("Applet-" + ws[j].id + ":(-?[0-9]+),(-?[0-9]+),[^;]*;");
                var m = re.exec(v); if (m && (m[1] != "0" || m[2] != "0")) continue;
                d.writeConfig(claves[k], v.replace(re, "") + "Applet-" + ws[j].id + ":" + s[0] + "," + s[1] + "," + s[2] + "," + s[3] + ",0;"); } } }'
    # tu barra se queda como esta; solo se agrupan las ventanas de la misma aplicacion y el menu lleva la Tierra
    shell_script 'var ps = panels(); for (var i = 0; i < ps.length; i++) { var ws = ps[i].widgets();
      for (var j = 0; j < ws.length; j++) { var w = ws[j], t = String(w.type); w.currentConfigGroup = ["General"];
        if (t == "org.kde.plasma.taskmanager" || t == "org.kde.plasma.icontasks") { w.writeConfig("groupingStrategy", 1); w.writeConfig("groupPopups", true); }
        if (t == "org.kde.plasma.pager") { w.writeConfig("displayedText", 0); w.writeConfig("showWindowOutlines", false); }
        if (t == "org.kde.plasma.kickoff" || t == "org.kde.plasma.kicker" || t == "org.kde.plasma.kickerdash") w.writeConfig("icon", "start-here-kde"); } }'
    # el tema de Plasma y los iconos de la barra solo se ven enteros tras reiniciar el escritorio (probado)
    info "$(t 'Reiniciando el escritorio (unos segundos)' 'Restarting the desktop shell (a few seconds)')"; reiniciar_plasma
  fi
}

if [ "$GRAFICO" = 1 ]; then
  LOG="$(mktemp "${TMPDIR:-/tmp}/paleblue-instalar.XXXXXX")"
  kdialog --title "$TITULO" --passivepopup "$(t 'Instalando PaleBlue... unos segundos.' 'Installing PaleBlue... a few seconds.')" 8 2>/dev/null &
  set +e; ( set -e; principal ) >"$LOG" 2>&1; rc=$?; set -e
  [ $rc -eq 0 ] || fallo "$(t 'No se ha podido instalar. Tus ajustes originales no se han perdido.' 'Installation failed. Your original settings are safe.')

$(tail -n 6 "$LOG")

$(t 'Registro completo:' 'Full log:') $LOG"
  dialogo msgbox "$(t 'Listo. PaleBlue esta instalado.

Tu ciudad sale de la zona horaria. Para afinarla, escribe en ~/.config/paleblue/config.json:
  {"lat": 41.9, "lon": 12.5}

Para volver a como estaba:  Quitar PaleBlue
Para borrarlo del todo:       Desinstalar PaleBlue
(los dos estan en el menu de aplicaciones)' 'Done. PaleBlue is installed.

Your city comes from the time zone. To set it exactly, write in ~/.config/paleblue/config.json:
  {"lat": 41.9, "lon": 12.5}

To go back to how it was:  Remove PaleBlue
To delete it completely:     Uninstall PaleBlue
(both are in the applications menu)')"
else
  principal
  echo "$(t 'Listo. Para volver atras:' 'Done. To go back:') $RAIZ/revertir.sh   |   $(t 'quitarlo del todo:' 'remove completely:') $RAIZ/desinstalar.sh"
fi
