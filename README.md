# PaleBlue

> **La Tierra real, en pixel art animado, como fondo de tu escritorio KDE Plasma 6.** El Sol, la Luna y los planetas están donde están de verdad en tu cielo; el día y la noche avanzan con la hora real; te avisa de eclipses, lluvias de estrellas, superlunas y pasos de la ISS, y cuando despega un cohete de SpaceX, la Tierra rueda sola hasta la plataforma para que lo veas salir.

![PaleBlue: una vuelta al mundo en pixel art, con América de noche, Asia y vuelta a Europa](capturas/vuelta.gif)

**Instalación rápida:** descarga `paleblue-1.0.0.tar.gz` desde [Releases](../../releases), descomprímelo y ejecuta `./instalar.sh` (o `./instalar.sh --grafico` para hacerlo con ventanas). **Sin `sudo`, sin root:** todo va a tu carpeta personal, antes guarda una copia de tus ajustes y se quita con un clic.

SHA-256 del paquete 1.0.0: `dba4c0935347aa4fa2cd280f7a23ec7adf3b2131a4fa0d87f6dc13991859b46a`

Licencia: GPL-3.0-or-later (código y arte). Las piezas de terceros mantienen la suya: ver [Licencias y créditos](#licencias-y-créditos).

**Índice:** [Capturas](#capturas) · [Qué incluye](#qué-incluye) · [Requisitos](#requisitos) · [Instalar](#instalar) · [Usar y configurar](#usar-y-configurar) · [Deshacer](#deshacer) · [Privacidad y red](#privacidad-y-red) · [Cómo está hecho](#cómo-está-hecho) · [Pruebas](#pruebas) · [Licencias](#licencias-y-créditos) · [English](#english)

---

## Capturas

### Tu escritorio

![Escritorio KDE Plasma 6 con PaleBlue: la Tierra de fondo, ventanas con el tema, los botones y el recuadro del cielo](capturas/escritorio.png)

### Día y noche reales

La luz, las nubes, las auroras y las ciudades encendidas siguen la **hora real**. El Sol, la Luna (con su fase) y los planetas aparecen donde los verías desde tu ciudad.

![Un día acelerado: el atardecer avanza sobre Europa](capturas/dia.gif)

### Ir a cualquier sitio

Escribe una ciudad (o «lat, lon») en el botón **IR A** y la Tierra rueda hasta allí por el camino más corto; ves el cielo de ese lugar. **⌂ CASA** te devuelve.

![Viaje de Madrid a Tokio: la Tierra rueda hasta Japón de noche](capturas/viaje.gif)

### Cada lanzamiento de SpaceX

Un minuto antes de cada lanzamiento con hora confirmada, la Tierra va a la plataforma (Cabo Cañaveral, Vandenberg, Starbase…), cuenta atrás y despega un cohete. A los 4 minutos vuelve sola.

![Lanzamiento de demostración desde Florida: cuenta atrás, despegue y estela](capturas/lanzamiento.gif)

### Lo que pasa en tu cielo

![Botones del widget y recuadro «Próximo en el cielo» con planetas visibles, ISS, un lanzamiento y las Gemínidas](capturas/recuadro-y-botones.png)

---

## Qué incluye

**Fondo animado** (`org.paleblue.wallpaper`)
- La Tierra en pixel art (960×600 escalado a píxel entero): relieve, hielo, nubes que se mueven, crepúsculo, auroras, ciudades que titilan de noche.
- Sol, Luna (fase y posición) y planetas reales, calculados en tu equipo (contrastado con JPL Horizons y la NASA).
- **Recuadro «Próximo en el cielo»**: planetas visibles esta noche, lunas llenas y superlunas, eclipses (y si se ven desde tu ciudad), lluvias de estrellas, solsticios y equinoccios, conjunciones, pasos de la ISS y lanzamientos. Avisos del sistema el mismo día.
- **Rotación**: quieto en tu ciudad, una vuelta cada X minutos, o girando siempre (despacio, a pocos fotogramas por segundo).
- Opcional: lluvia real sobre tu ciudad, pasos de la ISS, lanzamientos de SpaceX, claro de día y oscuro de noche.
- 6 idiomas: español, inglés, italiano, alemán, francés y portugués (según el idioma del sistema).
- Se pausa con la pantalla bloqueada, con una ventana a pantalla completa o con batería baja.

**Widget de botones** (`org.paleblue.controles`), encima del recuadro: IR A · ⌂ CASA · QUIETO · CADA 30' · GIRA · ▶ VUELTA. (El fondo de Plasma no recibe clics; por eso es un widget. Las mismas opciones, salvo IR A, están en el menú del botón derecho del escritorio.)

**Resto del tema**: colores oscuro y claro, decoración de ventanas, tema de Plasma (escritorios virtuales como pantallitas numeradas), iconos propios con 8 colores de carpeta, cursor, Konsole, Kate/KWrite, pantalla de arranque y bloqueo. Tu barra no se sustituye: solo se agrupan las ventanas de la misma aplicación.

## Requisitos

- **KDE Plasma 6** (probado en Plasma 6.8 sobre CachyOS; escalas 100 % y 125 %; barra arriba y abajo).
- Herramientas que suelen venir con Plasma: `kwriteconfig6`, `kreadconfig6`, `qdbus6` (o `qdbus`), `fc-cache`. El instalador te dice cuáles faltan y el comando para tu distribución; **nunca ejecuta `sudo`**.
- Opcional, para lo que usa red: `curl`.

## Instalar

```sh
tar xzf paleblue-1.0.0.tar.gz
cd paleblue
./instalar.sh            # o: ./instalar.sh --grafico   (con ventanas de KDE)
```

Opciones: `--sin-fondo` (todo menos el fondo animado), `--claro` (colores claros), `--sin-aplicar` (solo copia los ficheros).

## Usar y configurar

Tu ciudad sale de la **zona horaria** del sistema (por ejemplo, `Europe/Madrid` → Madrid). Para afinarla y activar extras, crea `~/.config/paleblue/config.json`:

```json
{
  "lat": 41.9, "lon": 12.5, "zona": "Europe/Rome",
  "giro": 30,
  "tiempo": true,
  "iss": true,
  "lanzamientos": true,
  "avisos": true,
  "claroOscuro": false
}
```

| Clave | Qué hace |
|---|---|
| `lat`, `lon` | Tu ciudad. Con `zona`, solo vale mientras el equipo esté en esa zona horaria (si viajas, manda la zona). |
| `giro` | Minutos entre vueltas en el modo «CADA» (30 por defecto; `0` = nunca). |
| `tiempo` | Lluvia real sobre tu ciudad (Open-Meteo, cada 15 min). |
| `iss` | Pasos visibles de la ISS en el recuadro y avisos. |
| `lanzamientos` | Lanzamientos de SpaceX: el próximo en el recuadro y la animación en directo. |
| `avisos` | `false` para no recibir avisos del sistema. |
| `claroOscuro` | Colores claros de día y oscuros de noche, con el sol de tu ciudad. |

**Color de carpetas:** clic derecho en una carpeta → «Color de carpeta».

## Deshacer

- Menú de aplicaciones → **«Quitar PaleBlue»**: vuelve todo exactamente como estaba (o `~/.local/share/paleblue/revertir.sh`).
- **«Desinstalar PaleBlue»**: además borra sus ficheros (o `~/.local/share/paleblue/desinstalar.sh`).

## Privacidad y red

**Sin red funciona todo lo astronómico.** Lo que usa internet viene **apagado** y lo enciendes tú en `config.json`:

| Qué | Servicio | Qué se envía | Frecuencia |
|---|---|---|---|
| Lluvia real (`tiempo`) | [Open-Meteo](https://open-meteo.com) | tu posición redondeada a ~10 km | cada 15 min |
| ISS (`iss`) | [CelesTrak](https://celestrak.org) | nada tuyo (descarga la órbita de la ISS) | como mucho cada 6 h |
| Lanzamientos (`lanzamientos`) | [Launch Library 2](https://thespacedevs.com/llapi) (The Space Devs) | nada tuyo | cada hora (cada 10 min si falta menos de una hora) |
| Botón IR A con un nombre | [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api) | solo el texto que escribes | cuando lo usas |

Las respuestas se guardan en `~/.cache/paleblue/`: con varias pantallas o tras reiniciar no se repiten consultas. Open-Meteo guarda sus registros hasta 90 días.

## Cómo está hecho

- **Python** (Pillow, numpy) genera los mapas, estrellas, iconos, cursor, ventanas y tema de Plasma a partir de datos abiertos (`fondo/construir.py`, `tema/`).
- **QML + un shader** pintan la escena: luz del Sol por píxel, nubes, crepúsculo, auroras; una capa aparte hace titilar las ciudades a 8 fps.
- **JavaScript** calcula la astronomía (`code/astro.js`, `cielo.js`) y los pasos de la ISS con SGP4 (`code/iss.js`, [satellite.js](https://github.com/shashwatak/satellite-js)).
- Construir: `bash tema/empaquetar.sh` → `paquete/paleblue/`.

## Pruebas

```sh
node fondo/pruebas/test_astro_js.js    # Sol, Luna y planetas contra JPL Horizons
node fondo/pruebas/test_cielo_js.js    # eclipses (NASA 2026-2030), lluvias (IMO), estaciones (USNO)
node fondo/pruebas/test_iss_js.js      # pasos de la ISS contra Heavens-Above
node fondo/pruebas/test_escena_js.js   # geometría de la escena en 7 ciudades
bash tema/probar-instalador.sh         # instalar, reinstalar, quitar y desinstalar en una casa falsa
```

## Licencias y créditos

- **PaleBlue** (código y arte): GPL-3.0-or-later, ver [LICENSE](LICENSE).
- **Departure Mono** (fuente), © Helena Zhang: SIL Open Font License 1.1 (incluida junto a la fuente).
- **Mapas**: [Natural Earth](https://www.naturalearthdata.com) (dominio público) y relieve ETOPO5 de NOAA NCEI (National Geophysical Data Center, 1993, doi:10.7289/V5D798BF; sin copyright en EE. UU.).
- **Estrellas**: Yale Bright Star Catalogue, 5.ª ed. (Hoffleit y Warren, 1991; CDS V/50).
- **Tabla lunar**: de *astronomia* (MIT, © Sonia Keys y Commenthol), en `code/LICENSE-astronomia.txt`.
- **SGP4**: satellite.js 5.0.0 (MIT), en `code/LICENSE-satellite.txt`.
- **Datos en línea** (solo si los activas): Open-Meteo (CC BY 4.0; lugares de GeoNames, CC BY 4.0), CelesTrak, Launch Library 2 de The Space Devs.
- Nada de esto está afiliado a SpaceX, la NASA, la ISS ni KDE.

---

## English

**PaleBlue** is an animated pixel-art Earth wallpaper and full theme for **KDE Plasma 6**. The Sun, Moon and planets are where they really are in your sky; day and night follow the real clock; a "next in the sky" box lists visible planets, eclipses, meteor showers, supermoons, conjunctions, ISS passes and SpaceX launches — and a minute before each launch the Earth rolls to the pad and a rocket lifts off. A small widget lets you go to any city, spin the globe or keep it still.

Install: download `paleblue-1.0.0.tar.gz` from [Releases](../../releases), extract and run `./instalar.sh` (no `sudo`; everything goes to your home folder and a backup is made first). Remove it from the applications menu («Quitar PaleBlue» / «Desinstalar PaleBlue»). Network features (rain, ISS, launches) are **off by default**; enable them in `~/.config/paleblue/config.json` (see the table above). UI in English, Spanish, Italian, German, French and Portuguese. Licence: GPL-3.0-or-later.
