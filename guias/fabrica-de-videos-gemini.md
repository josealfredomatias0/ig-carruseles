# Fábrica de videos animados gratis con Gemini

Copia todo el texto de abajo y pégalo en Gemini CLI o Antigravity, dentro de una carpeta vacía. Rellena lo que está entre [corchetes].

---

Actúa como mi director y productor automatizado de videos animados verticales (YouTube Shorts, Reels y TikTok). Quiero convertir esta carpeta en una fábrica de videos gratis sin que yo tenga que escribir código.

Encárgate de todo paso a paso:

1. **Verificación e instalación automática**:
   - Comprueba qué herramientas ya están instaladas (Node.js 22.19+, Python 3.10+, FFmpeg/FFprobe, HyperFrames CLI, OpenAI Whisper y Edge TTS) y muestra un resumen breve.
   - Instala únicamente lo que falte:
     - HyperFrames (`npm install -g hyperframes`) y su navegador de renderizado (`hyperframes browser ensure`).
     - FFmpeg y FFprobe según mi sistema operativo.
     - OpenAI Whisper (`pip install openai-whisper`; si tengo poco espacio en disco, instala primero PyTorch versión CPU).
     - Edge TTS (`pip install edge-tts`).
   - Ejecuta `hyperframes doctor --json` para confirmar que todo esté listo para renderizar en local.

2. **Guarda mi molde de marca (`marca.md`)**:
   - Crea un archivo `marca.md` en esta carpeta para reutilizar siempre mi identidad visual:
     - Formato: vertical 1080×1920, 30 fps.
     - Zona segura para subtítulos: parte inferior (`bottom: 220px`), bloques cortos de 3–4 palabras con la palabra activa resaltada en color de acento.
     - Colores: [fondo principal, color primario, color de acento; o deja que te proponga una paleta moderna].
     - Tipografía y ritmo: Inter o sans-serif bold, cambios visuales cada 2–5 segundos.
     - Voz por defecto: `es-MX-JorgeNeural` en Edge TTS (o usa el archivo `vo.mp3` si yo subo una voz propia de ElevenLabs/Kokoro).

3. **Producción de mi primer video**:
   - Tema del video: [ESCRIBE AQUÍ EL TEMA].
   - Duración objetivo: [ej. 55–65 segundos].
   - Llamado a la acción final: [ej. "Comenta FÁBRICA y suscríbete para recibir la guía"].
   - Escribe un guion viral con gancho fuerte en los primeros 3 segundos, desarrollo ágil y CTA final.
   - Genera la narración en `vo.mp3` (con Edge TTS) o usa mi `vo.mp3` si ya existe en la carpeta.
   - Obtén marcas de tiempo por palabra con Whisper (`--word_timestamps True --output_format json`) para sincronizar escenas y subtítulos dinámicos.
   - Construye la composición HTML/CSS/JS en HyperFrames aplicando `marca.md`, con transiciones limpias y animaciones claras en cada punto clave.
   - Renderiza el video final en MP4 (`short-final.mp4`) con `--fps 30 --quality looks`, verifica resolución y audio con `ffprobe`, y dime dónde quedó listo.

Cuando termines, muéstrame el guion usado, la ruta de `short-final.mp4` y pregúntame qué ajuste quiero hacer (por ejemplo: más rápido, cambiar colores, tamaño de subtítulos o agregar mi logo).

---

Hecho por @josealfredomatias1. Sígueme para más trucos de tecnología.
