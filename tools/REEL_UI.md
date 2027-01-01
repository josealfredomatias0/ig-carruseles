# Reel tutorial formato "app azul" (tools/reel_ui.py)

Formato elegido por el usuario el 30 dic. 2026 para los tutoriales de la mañana, inspirado en FÁBRICA (el reel con más guías pedidas).
Un solo narrador (la voz clonada del usuario), tarjetas tipo app sobre fondo azul marino, subtítulos de 1-3 palabras con la clave en amarillo,
algo nuevo cada 1-2 s, insignia PASO 1-4 arriba a la derecha y cierre comentario "GUÍA" -> "Comentario enviado" -> DM "Ver la guía".
MODELO COMPLETO: `2026-12-30/pasos_azul.json` (copia sus tarjetas y cambia el contenido). Guion modelo: `2026-12-30/guion_pasos.json`.

## Estructura didáctica (55-62 s, 140-165 palabras), un bloque = una escena
1. GANCHO (máx. 3.5 s): el problema que duele, dicho al espectador ("Vendiste cien empanadas y quizás perdiste dinero.").
2. LO MEJOR: qué IA lo resuelve y que es gratis ("Y lo mejor: Gemini o ChatGPT te … gratis").
3. SIN…: quita las excusas ("Sin pagar nada y sin saber de …").
4. PROMESA: "Solo cuatro pasos, y al final te digo/enseño [la respuesta]". Fichas 1-4.
5-8. PASO 1 a PASO 4: una acción concreta por paso, que se ve en pantalla (chat, lista, tabla, botón). Paso 2 suele ser "el truco".
9. TIP EXTRA: un consejo corto y útil (verificar, ahorrar, evitar un error).
10. RESPUESTA (desde el 70 %): el resultado del ejemplo con cifras (tag EJEMPLO si es inventado).
11. CIERRE (máx. 5 s): "¿Quieres [lo que reciben]? Comenta GUÍA y sígueme para recibirlo gratis."
Cronómetro del skill guion-reel-viral: con más de 45 s el tramo máximo sin novedad es 12 s; marca como "giro" el bloque LO MEJOR,
la PROMESA, cada PASO y el TIP.

## Spec
`{"theme":"azul","voz":"elevenlabs","voice_timing":"voz_timing.json","velocidad":1.1,"chip":"IA PARA TU NEGOCIO","out":"reel_mudo","cover_scene":0,"cover_ms":300,"scenes":[...]}`
- Cada escena: `say` = lista de frases (con *palabras clave* para resaltarlas; los asteriscos no se leen), `step` ("PASO 1", "TIP EXTRA",
  "LA RESPUESTA", "GRATIS"), `html` (tarjetas). `{"say":"...","cap":"..."}` cambia el subtítulo (cifras: "*RD$250*").
- {tN}/{nN}/{eN} = inicio/inicio sin "s"/fin de la frase N de la escena, para que cada tarjeta entre cuando la voz la nombra.
- Clases: title, sub, o (amarillo en azul), panel, white, row, pill, chat > msg.me / msg.ia, big (cifra gigante), led (.k/.v), stamp,
  bars > bar, avatar, dots, tiles > tile c1-c4, tile solo, sheet, strike (--s), gone (--g). Animaciones: in, fade, pop, slam, left, right,
  grow, shake, glowp. NO pongas `glowp` en el mismo elemento que `pop`/`in` (anula la entrada): envuélvelo en un div con la entrada.
- Contadores: `data-to` (0 -> N) o `data-seq='5000:0,250:{n1}'` (varios saltos).
- Zona útil y 250-1180; subtítulo en y≈1270; deja libre la derecha (140 px). Sin emojis, logos ni marcas dibujadas (nombres en texto sí).

## Voz del usuario (ElevenLabs) — UNA toma por ESCENA
1. Diseño sin gastar: `"voz":"elevenlabs"` sin `voice_timing` + `--revisar` (tiempos estimados) -> `CARPETA/reel_mudo_revision.jpg`.
2. Por escena: creative_generate_speech con prompt = las frases de `say` unidas con un espacio y SIN asteriscos (idéntico),
   voice_id "Hk0CZXdUDPdFOzYsbwEJ", model_id "eleven_v4", generations_count 1, todas en el mismo turno y el mismo flow.
3. `voz_timing.json`: por escena `{"dur","words":[...]}` (media[].words de creative_get_flow_run_status, emparejando por prompt).
4. Render: `python3 tools/reel_ui.py CARPETA/reel_ui.json CARPETA` (en segundo plano; ~15 s de render por cada segundo de video:
   un reel de 58 s tarda unos 14 min). Sale `reel_mudo.mp4` (solo música) y `reel_mudo_timing.json` con `starts_ms` y `velocidad`.
   Ajusta "velocidad" (1.05-1.15) ANTES del render para que el gancho quede en 3.5 s o menos.
5. Mezcla en ElevenLabs con el nodo sandbox y `motor_sketch/mezcla.sh` EXACTAMENTE como en motor_sketch/GUIA.md (R = velocidad,
   una entrada aK por escena, starts = starts_ms). Comprobación de silencios obligatoria. master_url = reel final.
Probado de punta a punta el 30 dic. 2026 (pruebas/2026-12-30-ui-voz).

## Voz gratis (pruebas)
Sin "voz" ni "voice_timing": Kokoro "em_alex" local (se descarga de GitHub). Edge TTS está bloqueado en este entorno.

## Portada con el tema (desde el 1 ene. 2027, pedido del usuario)
El usuario quiere que la portada diga el tema a primera vista. `CARPETA/portada.json` + `python3 tools/portada_tema.py CARPETA/portada.json CARPETA/cover.jpg`
(chip, título de 3-4 líneas con la palabra clave entre *asteriscos* para el amarillo, tarjeta de ejemplo con 1-3 filas y una incógnita "¿?", pastilla "4 pasos con [IA] · gratis").
Nunca la respuesta del video. Modelo: `2027-01-01/portada.json`. Esa portada es la que va como thumbnailUrl; el primer cuadro del video sigue siendo el gancho.
