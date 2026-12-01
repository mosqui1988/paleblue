#!/bin/sh
# Enseña el fondo en una ventana normal, SIN instalar nada ni tocar el escritorio.
# Uso: sh fondo/ver.sh [demo|naves] [latitud longitud]     (cerrar la ventana para salir)
D="$(dirname "$(readlink -f "$0")")/pruebas"
EXTRA=""
case "$1" in
    demo)  EXTRA="cfg.Demo=true"; shift ;;
    naves) EXTRA="cfg.Forzar=iss,satelite,transbordador,cometa,fugaz"; shift ;;
esac
[ -n "$2" ] && EXTRA="$EXTRA cfg.Latitud=$1 cfg.Longitud=$2"
exec qml6 -I "$D/stub" "$D/prueba.qml" -- w=1600 h=900 fin=36000000 cfg.Pausar=false $EXTRA
