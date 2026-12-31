# Capa de texto de la portada. Uso: python3 motor_3d/portada.py CARPETA/reel3d.json -> CARPETA/portada_capa.png
import json, os, sys
SPEC = json.load(open(sys.argv[1]))["portada"]; BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def font(s, v="Black"):
    f = ImageFont.truetype(MONT, s); f.set_variation_by_name(v); return f
W, H = 1080, 1920
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
# oscurecer arriba y centro para que se lea
g = np.zeros((H, W, 4), np.uint8)
for y in range(H):
    a = 0
    if y < 1300: a = int(135 * (1 - max(0, y - 400) / 900) ** 1.2) if y > 400 else 135
    g[y, :, 3] = a
im = Image.alpha_composite(im, Image.fromarray(g, "RGBA"))
d = ImageDraw.Draw(im)
def line(txt, y, size, col, stroke=12):
    f = font(size); w = f.getlength(txt)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(((W - w) / 2, y + 10), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    global im
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).text(((W - w) / 2, y), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(12, 12, 24))
# etiqueta superior
f = font(54, "ExtraBold"); t = SPEC["etiqueta"]; w = f.getlength(t)
d = ImageDraw.Draw(im); d.rounded_rectangle([(W - w) / 2 - 30, 430, (W + w) / 2 + 30, 520], 24, fill=(232, 52, 58))
d.text((W / 2, 475), t, font=f, fill="white", anchor="mm")
y = 590
for i, ln in enumerate(SPEC["lineas"]):
    big = i == SPEC.get("resaltada", -1)
    size = 178 if big else 150
    while font(size).getlength(ln) > 1000: size -= 6
    line(ln, y, size, (255, 210, 63) if big else "white")
    y += int(size * 1.14)
im.save(os.path.join(BASE, "portada_capa.png"))
