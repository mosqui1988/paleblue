#!/usr/bin/env bash
# Prueba el ciclo instalar -> quitar -> reinstalar -> desinstalar en una casa FALSA (nunca toca tu escritorio).
# Comprueba que: los ajustes cambian al instalar, quedan IDENTICOS tras quitar, y no queda nada tras desinstalar.
set -uo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; PKG="$R/paquete/paleblue"
T="$(mktemp -d "${TMPDIR:-/tmp}/paleblue-prueba.XXXXXX")"; H="$T/home"
mkdir -p "$H/.config" "$H/.local/share"
cd "$H/.config"
printf '[General]\nColorScheme=BreezeDark\nfont=Noto Sans,10\n[Icons]\nTheme=breeze-dark\n' > kdeglobals
printf '[Theme]\nname=breeze-dark\n' > plasmarc
printf '[Mouse]\ncursorTheme=breeze_cursors\n' > kcminputrc
printf '[org.kde.kdecoration2]\ntheme=Breeze\n' > kwinrc
printf '[Containments][1]\nplugin=org.kde.panel\n' > plasma-org.kde.plasma.desktop-appletsrc
cp -a "$H/.config" "$T/original"
export HOME="$H" XDG_DATA_HOME="$H/.local/share" XDG_CONFIG_HOME="$H/.config" PALEBLUE_PRUEBA=1 LANG=es_ES.UTF-8
ok=0; mal=0
ver() { if [ "$1" = 0 ]; then echo "  OK   $2"; ok=$((ok+1)); else echo "  FALLA $2"; mal=$((mal+1)); fi; }
cd "$PKG"
echo "== 1. instalar"
./instalar.sh >"$T/inst1.log" 2>&1; ver $? "instalar.sh termina sin error"
grep -q "ColorScheme=PaleBlue" "$H/.config/kdeglobals"; ver $? "esquema de colores aplicado"
grep -q "cursorTheme=PaleBlue-cursors" "$H/.config/kcminputrc"; ver $? "cursor aplicado"
grep -q "__aurorae__svg__PaleBlue" "$H/.config/kwinrc"; ver $? "decoracion de ventanas aplicada"
[ -e "$H/.local/share/color-schemes/PaleBlue.colors" ]; ver $? "fichero de colores copiado"
[ -e "$H/.local/share/konsole/PaleBlue.profile" ]; ver $? "perfil de Konsole copiado"
[ -e "$H/.local/share/paleblue/revertir.sh" ]; ver $? "scripts de quitar/desinstalar disponibles tras instalar"
[ -e "$H/.local/share/applications/paleblue-quitar.desktop" ]; ver $? "acceso 'Quitar' en el menu"
grep -q "Color Theme=PaleBlue" "$H/.config/kwriterc"; ver $? "tema del editor aplicado"
[ -x "$H/.local/share/kio/servicemenus/paleblue-color-carpeta.desktop" ] && ! grep -q __RAIZ__ "$H/.local/share/kio/servicemenus/paleblue-color-carpeta.desktop"; ver $? "menu de color de carpeta ejecutable y con su ruta"
mkdir -p "$H/prueba-carpeta"; sh "$H/.local/share/paleblue/color-carpeta.sh" red "$H/prueba-carpeta"; grep -q "Icon=folder-red" "$H/prueba-carpeta/.directory"; ver $? "cambiar color de una carpeta"
sh "$H/.local/share/paleblue/color-carpeta.sh" normal "$H/prueba-carpeta"; ! grep -q "Icon=" "$H/prueba-carpeta/.directory"; ver $? "quitar el color de una carpeta"
[ -e "$H/.local/share/plasma/wallpapers/org.paleblue.wallpaper/metadata.json" ]; ver $? "fondo animado copiado"
echo "== 2. quitar (revertir)"
"$H/.local/share/paleblue/revertir.sh" >"$T/rev.log" 2>&1; ver $? "revertir.sh termina sin error"
diff -r "$T/original" "$H/.config" -x paleblue >"$T/diff.txt" 2>&1; ver $? "los ajustes quedan IDENTICOS a los originales"
[ -s "$T/diff.txt" ] && head -20 "$T/diff.txt"
[ -e "$H/.local/share/color-schemes/PaleBlue.colors" ]; ver $? "los ficheros de PaleBlue siguen ahi (se puede reinstalar)"
echo "== 3. reinstalar (la copia original se conserva)"
./instalar.sh >"$T/inst2.log" 2>&1; ver $? "reinstalar sin error"
grep -q "ColorScheme=PaleBlue" "$H/.config/kdeglobals"; ver $? "vuelve a aplicarse"
echo "== 4. desinstalar"
"$H/.local/share/paleblue/desinstalar.sh" >"$T/des.log" 2>&1; ver $? "desinstalar.sh termina sin error"
diff -r "$T/original" "$H/.config" -x paleblue >"$T/diff2.txt" 2>&1; ver $? "ajustes identicos a los originales tras desinstalar"
resto="$(find "$H/.local/share" "$H/.icons" -iname '*paleblue*' 2>/dev/null | head)"
[ -z "$resto" ]; ver $? "no queda ningun fichero de PaleBlue en .local/share ni .icons"
[ -n "$resto" ] && echo "$resto"
echo; echo "Resultado: $ok correctas, $mal fallos.   (casa falsa: $T)"
[ "$mal" = 0 ]
