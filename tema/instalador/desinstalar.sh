#!/usr/bin/env bash
# PaleBlue - DESINSTALAR: revierte tus ajustes y borra todos los ficheros que instalo PaleBlue.
#   ./desinstalar.sh [--grafico] [--todo]     --todo borra tambien ~/.config/paleblue (tu ciudad)
set -uo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; GRAFICO=0; TODO=0
for a in "$@"; do case "$a" in --grafico) GRAFICO=1;; --todo) TODO=1;; esac; done
. "$AQUI/comun.sh"

if [ "$GRAFICO" = 1 ]; then
  YES="$(t 'Desinstalar' 'Uninstall')"; NO="$(t 'Cancelar' 'Cancel')"
  dialogo yesno "$(t 'Se restauraran tus ajustes de antes y se borrara PaleBlue del equipo (tema, fondo, iconos, cursor, fuentes y datos).' 'Your previous settings will be restored and PaleBlue will be deleted (theme, wallpaper, icons, cursor, fonts and data).')" || exit 0
  kdialog --title "$TITULO" --yesno "$(t '¿Borrar tambien tu ciudad guardada para PaleBlue (~/.config/paleblue)?' 'Also delete your saved PaleBlue city (~/.config/paleblue)?')" --yes-label "$(t 'Si, borrar' 'Yes, delete')" --no-label "$(t 'No, conservar' 'No, keep')" && TODO=1
fi

if [ -e "$COPIA/manifiesto" ]; then "$AQUI/revertir.sh" --silencioso
else echo "$(t 'No hay copia de ajustes: se borran solo los ficheros.' 'No settings backup: only files are deleted.')"; fi

info "$(t 'Borrando ficheros de PaleBlue' 'Deleting PaleBlue files')"
if [ -e "$LISTA" ]; then
  while IFS= read -r p; do
    [ -z "$p" ] && continue
    # seguridad: solo rutas dentro de las carpetas del usuario y con el nombre de PaleBlue
    case "$p" in "$DATA"/*|"$HOME"/.icons/*) case "$p" in *[Pp]ale[Bb]lue*|*paleblue*) rm -rf "$p";; esac;; esac
  done < "$LISTA"
fi
fc-cache -f "$DATA/fonts" >/dev/null 2>&1 || true
[ "$TODO" = 1 ] && rm -rf "$CONF/paleblue"
# la carpeta de datos propia, al final (este script esta dentro de ella cuando se ejecuta desde el menu)
case "$RAIZ" in */paleblue) rm -rf "$RAIZ";; esac
dialogo msgbox "$(t 'PaleBlue desinstalado. Tu escritorio esta como antes.' 'PaleBlue uninstalled. Your desktop is back as it was.')"
exit 0
