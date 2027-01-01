# Motor juguete (3D hecho con código, sin créditos)

Escenas 3D estilo juguete (colores vivos de día, figuras redondeadas, personaje fijo: niño de camiseta naranja, shorts verdes y mochila azul), renderizadas en esta máquina con three.js + Playwright. NO usa ElevenLabs: allí solo se hace la voz. Ejemplo completo: `2027-01-01-fb/juguete/` (escenas.json, reel3d.json, words.json).

## Pasos
1. `cd motor_juguete && npm i` (una vez por sesión).
2. `CARPETA/escenas.json`: `{"dur": s, "escenas": [{"tipo", "t0", "t1", "opc"}]}`; `t0`/`t1` = cuándo entra y sale cada escena (segundos de la voz, de words.json). Tipos: `ciudad` (opc `noche`, `celular`, `mordida` = sol con la luna empezando a taparlo, `pose`), `desierto` (pirámides, la luna tapa el sol), `eclipse` (eclipse total), `reloj` (reloj de arena y hojas volando), `planeta` (globo; opc `franja` = franja de sombra y el niño la señala), `playa`. Poses: normal, arriba, celular, senala, cabeza, mejillas. Para otro tema, añade en `escena.js` un `B.nuevo = (o) => {...}` con los props que hay (kid, phone, house, tree, palm, cloud, lamp, stars, sun, moonBall, corona, globe, band, hourglass, page, qmark, pyramid, dune, ground) o props nuevos hechos con esferas, cápsulas y cajas redondeadas.
3. Prueba rápida: `node motor_juguete/render.js CARPETA/escenas.json DIR --frames 1,5,10` y mira las imágenes con Read (el niño entero, nada tapado por subtítulos ni números).
4. Subtítulos y números: `CARPETA/reel3d.json` con `"karaoke": false, "cap_y": 1130, "degradado": false`, cifras tipo "toy" (y 345) y "titulo" (y 105, `"palabra": null, "hasta": s`); `python3 motor_3d/overlays.py CARPETA/reel3d.json CARPETA/words.json`.
5. Render: `node motor_juguete/render.js CARPETA/escenas.json CARPETA/fotogramas` (~4 min para 35 s) y `python3 motor_juguete/componer.py CARPETA/fotogramas CARPETA/plan.json CARPETA/sheet.png CARPETA/reel.mp4 [voz.mp3]` (30 s). Sin voz sale mudo.
6. Portada: `python3 motor_3d/portada.py CARPETA/reel3d.json` y pega portada_capa.png sobre un fotograma del gancho.
No subas `fotogramas/` al repo.
