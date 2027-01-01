#!/usr/bin/env python3
"""Portada con el tema para los reels tutorial (formato app azul).

Uso: python3 tools/portada_tema.py CARPETA/portada.json CARPETA/cover.jpg

portada.json:
{"chip": "IA PARA TU DINERO",
 "titulo": ["¿CUÁNTO TE", "CUESTA TU", "*PRÉSTAMO*", "DE VERDAD?"],   # 3-4 líneas, máx. ~11 letras; *x* = amarillo
 "tarjeta": {"etiqueta": "OFERTA DE PRÉSTAMO · EJEMPLO",
             "filas": [["Cuota", "RD$2,100", "hl"], ["Total a pagar", "¿?", "q"]]},  # 1-3 filas; estilo hl (amarillo), q (rojo), ok (check verde) o ""
 "pastilla": "4 pasos con ChatGPT · gratis"}

El título y la tarjeta quedan dentro del recorte cuadrado del perfil (y 420-1500).
La portada dice el TEMA a primera vista, pero nunca la respuesta del video.
"""
import html, json, re, sys, pathlib

spec = json.load(open(sys.argv[1]))
out = pathlib.Path(sys.argv[2])
E = html.escape
def hl(t): return re.sub(r"\*(.+?)\*", r"<span class='o'>\1</span>", E(t))

lines = spec["titulo"]
size = 128 if len(lines) >= 4 else 150
longest = max(len(re.sub(r"\*", "", l)) for l in lines)
if longest > 11: size = int(size * 11 / longest)
card = spec.get("tarjeta")
rows = "".join(f"<div class='row'><span>{E(a)}</span><span class='{c}'>{E(b)}</span></div>" for a, b, c in (card or {}).get("filas", []))
card_html = f"<div class='card'><div class='lab'>{E(card.get('etiqueta',''))}</div>{rows}</div>" if card else ""
pill = f"<div class='pill'>{E(spec['pastilla'])}</div>" if spec.get("pastilla") else ""

doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;color:#fff;font-family:'Inter Display','Inter',sans-serif;
background:radial-gradient(70% 45% at 20% 15%,#1b3a8f 0%,#0c1638 45%,#060914 85%),#060914}}
.g{{position:absolute;inset:0;background:radial-gradient(60% 40% at 85% 80%,rgba(30,200,140,.22),transparent 70%)}}
.wrap{{position:absolute;top:330px;left:60px;right:60px;display:flex;flex-direction:column;align-items:center;gap:46px}}
.chip{{font:800 34px Inter;letter-spacing:.08em;padding:14px 30px;border-radius:40px;background:rgba(56,214,255,.12);border:2px solid rgba(56,214,255,.5);color:#bfefff;white-space:nowrap}}
.chip i{{display:inline-block;width:16px;height:16px;border-radius:50%;background:#38d6ff;box-shadow:0 0 14px #38d6ff;margin-right:14px;vertical-align:middle}}
.t{{text-align:center;font:900 {size}px/0.98 'Inter Display';letter-spacing:-.045em;margin-top:-10px}}
.o{{color:#FFD23F}}
.card{{width:820px;background:#F5F7FF;color:#0c1433;border-radius:40px;padding:40px 48px;box-shadow:0 30px 80px rgba(0,0,0,.5);margin-top:10px}}
.row{{display:flex;justify-content:space-between;align-items:center;font:800 56px Inter;padding:14px 0}}
.row+.row{{border-top:3px dashed #c9d2ee}}
.lab{{font:700 30px Inter;color:#6b7699;letter-spacing:.06em}}
.hl{{background:#FFD23F;padding:2px 16px;border-radius:12px}}
.q{{color:#E23B3B;font-size:74px}}
.ok{{color:#1fae5b;font-size:64px}}
.pill{{white-space:nowrap;font:800 50px Inter;padding:20px 40px;border-radius:60px;background:rgba(61,220,132,.15);color:#3DDC84;border:3px solid #3DDC84}}
.h{{position:absolute;bottom:120px;width:100%;text-align:center;font:600 30px Inter;color:#8fa0d0}}
</style></head><body><div class="g"></div><div class="wrap">
<div class="chip"><i></i>{E(spec.get('chip',''))}</div>
<div class="t">{'<br>'.join(hl(l) for l in lines)}</div>{card_html}{pill}</div>
<div class="h">@josealfredomatias1</div></body></html>"""

tmp = out.with_suffix(".html"); tmp.write_text(doc, encoding="utf-8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(tmp.resolve().as_uri()); pg.wait_for_timeout(400)
    bottom = pg.evaluate("document.querySelector('.wrap').getBoundingClientRect().bottom")
    pg.screenshot(path=str(out), type="jpeg", quality=92); b.close()
tmp.unlink()
print(f"PORTADA {out} (contenido hasta y={bottom:.0f}; ideal <= 1560)")
if bottom > 1560: print("AVISO: demasiado contenido, acorta el título o quita una fila")
