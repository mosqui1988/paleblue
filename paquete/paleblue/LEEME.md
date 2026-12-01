# PaleBlue

La Tierra vista desde el espacio, en pixel art, para KDE Plasma 6. El Sol, la Luna y los planetas
están donde están de verdad en tu cielo; las nubes, las naves y el cometa son decorativos.

## Instalar
Doble clic en `instalar.sh` (o `./instalar.sh --grafico`). Sin sudo: todo va a tu carpeta personal.
Antes guarda una copia de tus ajustes. Opciones: `--sin-fondo`, `--claro`, `--sin-aplicar`.

Qué pone: colores (oscuro o claro), ventanas, tema de Plasma, iconos (el resto, de Breeze),
cursor, terminal (Konsole), editor (Kate y KWrite), pantalla de arranque, fondo animado
(también en el bloqueo, sin la marca «estás aquí») y agrupa las ventanas de la misma aplicación
en tu barra. Tu barra no se sustituye.

**Color de carpetas:** clic derecho en una carpeta → «Color de carpeta».

**Tu ciudad:** sale de la zona horaria. Para afinarla, crea `~/.config/paleblue/config.json`:
`{"lat": 41.9, "lon": 12.5, "zona": "Europe/Rome"}`
Con `"zona"`, tu ciudad solo vale mientras el equipo esté en esa zona horaria: si viajas y cambia la
zona, la Tierra se centra sola en la ciudad de la nueva zona.

**Lluvia real (opcional, con internet):** añade `"tiempo": true`. Cada 15 minutos pregunta a
[Open-Meteo](https://open-meteo.com) (datos CC BY 4.0, gratis para uso no comercial) con tu posición
redondeada a unos 10 km; Open-Meteo guarda esas coordenadas en sus registros hasta 90 días.
Si llueve, salen nubes translúcidas sobre tu zona (y rayos si hay tormenta). Sin red, no pasa nada.

**Calendario del cielo (sin internet):** abajo a la derecha, lo próximo: luna llena, eclipses (y si
se ven desde tu ciudad) y lluvias de estrellas. El mismo día te avisa (el eclipse que se ve, también la
víspera). Para no recibir avisos: `"avisos": false`. Eclipses comprobados contra la NASA (2026-2030);
lluvias, contra el calendario de la IMO.

**Claro de día, oscuro de noche:** `"claroOscuro": true` cambia los colores con el sol de tu ciudad
(solo entre los dos esquemas de PaleBlue; si pones otro, no lo toca).

**Lanzamientos de SpaceX (opcional, con internet):** añade `"lanzamientos": true`. Un minuto antes de cada
lanzamiento con hora confirmada, la Tierra rueda hasta la plataforma, cuenta atrás y despega un cohete; a los
4 minutos vuelve sola. El próximo sale en el recuadro del cielo. Datos de
[Launch Library 2](https://thespacedevs.com/llapi) (The Space Devs): una consulta por hora (cada 10 min si
falta menos de una hora), guardada en `~/.cache/paleblue`; no se envía nada tuyo.

**Pasos de la ISS (opcional, con internet):** añade `"iss": true`. Calcula cuándo pasa la Estación Espacial
por tu cielo y se ve a simple vista (de noche para ti y con la ISS al sol); el próximo sale en el recuadro y te
avisa ese día. Órbita de [CelesTrak](https://celestrak.org) (como mucho una descarga cada 6 h); cálculo con
[satellite.js](https://github.com/shashwatak/satellite-js) (MIT) en tu equipo.

**Botones (widget PaleBlue, encima del recuadro del cielo):** QUIETO (siempre en tu ciudad), CADA 30'
(una vuelta de vez en cuando; los minutos, con `"giro"` en config.json), GIRA (gira siempre, despacio) y
▶ VUELTA (una vuelta ahora). IR A: escribe una ciudad o «lat, lon» y la Tierra rueda hasta allí; ⌂ CASA
te devuelve. Las coordenadas no necesitan red; un nombre se busca en Open-Meteo (solo se envía lo que
escribes; datos de lugares de [GeoNames](https://www.geonames.org), CC BY 4.0). Lo mismo, salvo IR A, en
el menú del botón derecho del escritorio. El widget se puede mover o quitar como cualquier otro.

## Quitar
Menú de aplicaciones → «Quitar PaleBlue» (vuelve todo como estaba) o «Desinstalar PaleBlue» (además lo borra).

## Probado
CachyOS con Plasma 6.8 (en una sesión aislada). Sin probar todavía en Fedora ni openSUSE.

---
**EN:** run `./instalar.sh --grafico`. No sudo, everything goes to your home folder and a backup is
made first. Remove it from the applications menu («Remove PaleBlue» / «Uninstall PaleBlue»).
