# Motor de sketches (HyperFrames)

Convierte un JSON en un reel vertical 1080x1920 con personajes animados que hablan (boca sincronizada), fondos, tarjetas, celular que se toca solo, subtítulos por palabra y efectos de sonido. Ejemplos completos: `ejemplos/whatsapp.json` (estafa, con voz real), `ejemplos/noticia.json`, `ejemplos/tutorial.json`.

Instalar (una vez por sesión): `cd motor_sketch && PUPPETEER_SKIP_DOWNLOAD=1 npm i`

## Uso
1. `python3 motor_sketch/sketch_engine.py CARPETA/sketch.json CARPETA/reel_mudo.mp4 --revisar` crea `CARPETA/reel_mudo_revision.jpg` (fotogramas) y `CARPETA/cover.jpg` (portada, cuadro 0). Corrige todos los AVISO.
2. El mismo comando sin `--revisar` hace el render: tarda unas 9-10 veces la duración (35 s = 5-6 min). Lánzalo en segundo plano y espera a "LISTO". También crea `reel_mudo_timing.json` con `starts_ms` y `velocidad`.

Sin `voice_timing` el motor inventa tiempos: sirve para probar el diseño ANTES de gastar créditos de voz.

## Formato
`{"voice_timing": "voz_timing.json" (ruta relativa al spec), "duracion_max": 35, "escenas": [...]}`
`voz_timing.json`: una entrada por escena, `{"dur": n, "words": [{"text","start","end"}]}`. Las etiquetas entre corchetes se ignoran.

Cada escena = una sola voz:
- `who`: "narrador" (voz en off; nadie mueve la boca) o el personaje que habla (debe estar en pantalla).
- `say`: texto hablado exacto. `pausa`: segundos extra al final.
- `layout`: `solo` (por defecto; `char`, `bg`, `mood`) · `duo` (pantalla en diagonal: `char`/`bg`/`mood` arriba, `char2`/`bg2`/`mood2` abajo; ideal para el gancho) · `celular` (`paginas`) · `limpio` (solo tarjetas grandes al centro).
- `titulo`: ["LÍNEA 1","LÍNEA 2"], máx. ~13 letras por línea; sustituye a los subtítulos. Solo en el gancho.
- `tag`: etiqueta amarilla de arriba, máx. ~24 letras.
- `alto`: "¡PARA!" congela la escena en rojo con señal de alto (máx. 9 letras, 1 tarjeta corta). Una vez por reel.
- `cards`: tarjetas. En `solo` 1, o 2 burbujas; en `limpio` 1-3.

Personajes: estafador (capucha), tia, primo, chica, tecnico (gorra), jefe (traje), periodista, abuelo, robot (la IA).
Fondos: cuarto (monitores), sala, calle, oficina, noticias, verde, azul, rojo.
Ánimos: evil, nice, shock, sad, proud, angry, serio.

Tiempos (`at`, `at2`, `ats`): segundos desde el inicio de la escena o una palabra de `say` ("codigo", "pin+0.3"), sin importar tildes.

| tipo | campos |
|---|---|
| burbuja | texto (máx. 28 letras), nombre, lado "izq"/"der" |
| aviso | titulo, texto (máx. 45), nota (roja), icono: llave candado escudo alerta dinero ojo reloj chip bateria wifi mundo balanza |
| cifra | hasta (cuenta desde `desde`) o texto; prefijo, sufijo, nota, miles:false para años |
| lista | titulo, items (máx. 24 letras; 3 en limpio, 2 en solo), numerada, marca "x", ats |
| interruptor | titulo, texto; se enciende en at2 |
| pin | titulo, texto, error (se pone rojo en at2) |
| gigante | piezas ["4","8","2"], ats |
| sello | texto (REAL, EXAGERADO, A MEDIAS...), color |
| lados | a:{titulo,texto}, b:{titulo,texto} |
| enviar | a: "Tía"; el botón cambia en at2 |

`paginas` del celular (2-4, separadas al menos 0.5 s): `{"titulo","filas":[...],"toca":índice,"at"}`; la última `{"titulo","texto","pin":true|false,"final":true,"at"}`.

## Unir las voces en ElevenLabs (0 créditos)
1. Sube `reel_mudo.mp4` a GitHub y usa creative_attach_reference_file (url fija de raw.githubusercontent.com con el SHA, flow_id) -> node_id del video.
2. creative_add_flow_node: node_type "sandbox", model_id "eleven_sandbox", label "Unir video y voz", model_parameters = {"description": "Pone cada voz en su escena del sketch y exporta el video final.", "timeout_seconds": 60, "assets": {"video": {"kind": "video"}, "a0": {"kind": "audio"}, ... una por escena ..., "starts": {"kind": "text", "reference": {"inline_text": "<starts_ms separados por espacios>"}}}, "output": {"filename": "reel.mp4", "content_schema": {"type": "video"}}, "script": <script>}. En el script cambia solo R (la "velocidad" de reel_mudo_timing.json):

```bash
set -euo pipefail
read -r -a S <<< "$(cat "$STARTS" 2>/dev/null || echo "$STARTS")"
R=1.12; I=(-i "$VIDEO"); F=""; M=""
for k in ${!S[@]}; do V="A$k"; I+=(-i "${!V}"); F="$F[$((k+1)):a]aresample=44100,loudnorm=I=-16:TP=-2,aresample=44100,atempo=$R,aformat=channel_layouts=mono,adelay=${S[$k]}[x$k];"; M="$M[x$k]"; done
ffmpeg -y -loglevel error "${I[@]}" -filter_complex "$F[0:a]aformat=channel_layouts=mono[fx];$M[fx]amix=inputs=$((${#S[@]}+1)):normalize=0:duration=longest,apad,loudnorm=I=-14:TP=-1.5,aresample=44100,aformat=channel_layouts=stereo[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT/reel.mp4"
```
3. creative_connect_flow_nodes: video -> puerto "video"; la voz de la escena k (desde 0) -> puerto "ak".
4. creative_run_flow_nodes con ese nodo y sondea creative_get_flow_run_status hasta completed. Toma `master_url` (o `url`) del video: es el enlace para Metricool. Comprueba duration_secs contra la "duracion" del timing.
No uses creative_execute_sandbox para esto: su resultado no da un enlace al MP4.

## Personaje, fondo o ícono nuevo
Si la historia lo necesita, añade una línea a `PERS` (usa `gente({...})`: piel, pelo, ropa, corte largo/corto/canas/gorra, traje camiseta/traje/chaleco, lentes, barba, aretes) o a `FONDO` en `personajes.js`, o a `ICON` en `motor.js`, y su nombre a la lista del principio de `sketch_engine.py`. Dibujos propios: nunca una persona real, un personaje conocido, un logo ni una marca. Revisa con --revisar antes de usarlo.
