#!/bin/sh
# PaleBlue: cambia el color de una o varias carpetas (lo usa el menú de clic derecho de Dolphin).
# Uso: color-carpeta.sh blue|cyan|green|yellow|orange|red|violet|grey|normal CARPETA...
# Solo escribe el fichero .directory de cada carpeta (lo mismo que hace Dolphin al cambiar un icono).
c="$1"; shift
for d in "$@"; do
  [ -d "$d" ] && [ -w "$d" ] || continue
  if [ "$c" = normal ]; then
    kwriteconfig6 --file "$d/.directory" --group "Desktop Entry" --key Icon --delete
  else
    kwriteconfig6 --file "$d/.directory" --group "Desktop Entry" --key Icon "folder-$c"
  fi
done
