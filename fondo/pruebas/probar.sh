#!/bin/sh
# Ejecuta un guion dentro de un KWin --virtual con D-Bus y HOME propios (no toca el escritorio real).
# Uso: probar.sh <carpeta-temporal> <guion.sh>   (PB_W/PB_H = pantalla virtual; mayor que la ventana)
T="$1"; mkdir -p "$T/home/.config" "$T/home/.local/share" "$T/home/.cache"
export PB_GUION="$2" PB_LOG="$T/salida.log"
env -u WAYLAND_DISPLAY -u DISPLAY HOME="$T/home" XDG_CONFIG_HOME="$T/home/.config" XDG_DATA_HOME="$T/home/.local/share" \
    XDG_CACHE_HOME="$T/home/.cache" QT_FORCE_STDERR_LOGGING=1 QT_QPA_PLATFORM=wayland KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 \
    timeout "${PB_LIMITE:-300}" dbus-run-session -- kwin_wayland --virtual --socket "pb-prueba-$$" \
    --scale "${PB_ESCALA:-1}" --width "${PB_W:-2700}" --height "${PB_H:-1600}" --no-lockscreen --no-global-shortcuts --no-kactivities \
    --exit-with-session "$(dirname "$(readlink -f "$0")")/sesion.sh" > "$T/kwin.log" 2>&1
