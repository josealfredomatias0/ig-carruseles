# Escribe los model_parameters de los nodos sandbox de ElevenLabs (render y portada).
# Uso: python3 motor_3d/nodo.py CARPETA  -> CARPETA/nodo_render.json y CARPETA/nodo_portada.json
import json, os, sys
C = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(C, "plan.json")))
imgs = [s["img"] for s in plan["scenes"]]
rp = open(os.path.join(HERE, "render.py")).read()
rp = rp.split("if frames_only:")[0] + "N = int" + rp.split("\nN = int", 1)[1]
links = "".join(f'ln -sf "${{{n.upper()}}}" imgs/{n}\n' for n in imgs)
script = ('set -euo pipefail\ncd "${TMPDIR:-/tmp}"; mkdir -p imgs\n' + links +
          "cat > render.py <<'PYEOF'\n" + rp + "PYEOF\n"
          'PLANF="$(mktemp)"; if [ -f "$PLAN" ]; then cp "$PLAN" "$PLANF"; else printf \'%s\' "$PLAN" > "$PLANF"; fi\n'
          'python3 render.py "$PLANF" "$SHEET" imgs "$OUT/reel.mp4" "$VOZ" "$MUS"\n')
assets = {n: {"kind": "image"} for n in imgs}
assets.update({"voz": {"kind": "audio"}, "mus": {"kind": "audio"}, "sheet": {"kind": "image"},
               "plan": {"kind": "text", "reference": {"inline_text": json.dumps(plan, separators=(",", ":"))}}})
render = {"description": "Monta el reel 3D: imágenes con movimiento, subtítulos karaoke, cifras, voz y música.",
          "timeout_seconds": 180, "size": "large", "assets": assets,
          "output": {"filename": "reel.mp4", "content_schema": {"type": "video"}}, "script": script}
portada = {"description": "Pone la pregunta del video sobre la primera imagen y exporta la portada.", "timeout_seconds": 60,
           "assets": {"fondo": {"kind": "image"}, "capa": {"kind": "image"}},
           "output": {"filename": "portada.jpg", "content_schema": {"type": "image"}},
           "script": "set -euo pipefail\npython3 - <<'PY'\nimport os\nfrom PIL import Image\nW, H = 1080, 1920\nbg = Image.open(os.environ['FONDO']).convert('RGB')\nr = max(W / bg.width, H / bg.height)\nbg = bg.resize((round(bg.width * r), round(bg.height * r)), Image.LANCZOS)\nx = (bg.width - W) // 2; y = (bg.height - H) // 2\nbg = bg.crop((x, y, x + W, y + H)).convert('RGBA')\ncapa = Image.open(os.environ['CAPA']).convert('RGBA').resize((W, H))\nImage.alpha_composite(bg, capa).convert('RGB').save(os.path.join(os.environ['OUT'], 'portada.jpg'), quality=93)\nPY\n"}
json.dump(render, open(os.path.join(C, "nodo_render.json"), "w"), ensure_ascii=False)
json.dump(portada, open(os.path.join(C, "nodo_portada.json"), "w"), ensure_ascii=False)
print("ok", len(imgs), "imagenes; puertos:", ", ".join(imgs), "+ voz, mus, sheet")
