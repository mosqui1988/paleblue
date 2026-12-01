#!/usr/bin/env bash
# PaleBlue: genera todas las piezas y monta paquete/paleblue/ (lo que se instala).
# Necesita Python 3 con Pillow y numpy, y qsb de Qt 6 (solo para construir).  Uso: bash tema/empaquetar.sh
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"; R="$(dirname "$T")"; P="$R/paquete/paleblue"; S="$P/share"
python3 "$R/herramientas/colores.py"
python3 "$R/fondo/construir.py" --solo-shaders >/dev/null
python3 "$T/aurorae/generar.py"
python3 "$T/plasma/generar.py"
python3 "$T/cursor/generar.py" >/dev/null
python3 "$T/iconos/generar.py"

mkdir -p "$S/color-schemes" "$S/konsole" "$S/org.kde.syntax-highlighting/themes" "$S/fonts/paleblue" "$S/kio" "$S/plasma/look-and-feel" "$S/plasma/wallpapers"
cp "$T"/colores/PaleBlue*.colors "$S/color-schemes/"
cp "$T/colores/PaleBlue.colorscheme" "$T/colores/PaleBlue.profile" "$S/konsole/"
cp "$T/colores/PaleBlue.theme" "$S/org.kde.syntax-highlighting/themes/"
cp "$T/tipografias/departure-mono/"* "$S/fonts/paleblue/"
cp "$T/servicemenu/"* "$S/kio/"
rm -rf "$S/plasma/wallpapers/org.paleblue.wallpaper" "$S/plasma/look-and-feel/org.paleblue.desktop"
cp -a "$R/fondo/paquete/org.paleblue.wallpaper" "$S/plasma/wallpapers/"
rm -rf "$S/plasma/plasmoids/org.paleblue.controles"; mkdir -p "$S/plasma/plasmoids"; cp -a "$T/widget/org.paleblue.controles" "$S/plasma/plasmoids/"
L="$S/plasma/look-and-feel/org.paleblue.desktop"; cp -a "$T/look-and-feel" "$L"
mkdir -p "$L/contents/splash/images" "$L/contents/previews"
cp "$S/icons/PaleBlue/32x32/places/start-here.png" "$L/contents/splash/images/tierra.png"
python3 - "$T" "$L" "$R" <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFont
T, L, R = sys.argv[1:4]
f = ImageFont.truetype(f'{T}/tipografias/departure-mono/DepartureMono-Regular.otf', 11)
m = Image.new('1', (8 * 7 + 2, 14)); d = ImageDraw.Draw(m); d.fontmode = '1'; d.text((1, 0), 'PALEBLUE', font=f, fill=1)
im = Image.new('RGBA', m.size, (0, 0, 0, 0)); im.paste(Image.new('RGBA', m.size, (110, 212, 246, 255)), (0, 0), m)
im.save(f'{L}/contents/splash/images/nombre.png')
# vista previa del tema global: la escena de día
v = Image.open(f'{R}/maquetas/14-italia-dia.png').convert('RGB')
v.resize((v.width // 2, v.height // 2), Image.NEAREST).save(f'{L}/contents/previews/fullscreenpreview.jpg', quality=92)
v.resize((v.width // 6, v.height // 6), Image.BOX).save(f'{L}/contents/previews/preview.png')
PY
cp "$T"/instalador/*.sh "$P/"; cp "$T/instalador/LEEME.md" "$P/" 2>/dev/null || true
chmod +x "$P"/*.sh "$S/kio/color-carpeta.sh"
# privacidad: nada personal dentro del paquete
if grep -rIil -e "$(id -un)" -e /home/ "$P" | grep -v '\.png$'; then echo "AVISO: datos personales en el paquete" >&2; exit 1; fi
du -sh "$P"
