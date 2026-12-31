# Portada hecha en local: fondo dibujado + capa de texto (portada_capa.png)
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
random.seed(2027)
W, H = 1080, 1920
y = np.linspace(0, 1, H)[:, None]
top = np.array([8, 10, 40]); mid = np.array([38, 30, 110]); hor = np.array([210, 110, 90])
sky = np.where(y < .62, top + (mid - top) * (y / .62), mid + (hor - mid) * ((y - .62) / .1).clip(0, 1))
img = np.ascontiguousarray(np.repeat(sky[:, None, :], W, axis=1).astype(np.uint8))
im = Image.fromarray(img, "RGB").convert("RGBA")
d = ImageDraw.Draw(im)
for _ in range(260):  # estrellas
    x, yy = random.randint(0, W), random.randint(0, 1150); r = random.choice([1, 1, 2])
    d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, random.randint(120, 255)))
def burst(cx, cy, R, col, n=46):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    for k in range(n):
        a = 2 * math.pi * k / n + random.uniform(-.05, .05); rr = R * random.uniform(.75, 1)
        for s in range(14):
            t = s / 14; px = cx + math.cos(a) * rr * t; py = cy + math.sin(a) * rr * t + 30 * t * t
            rad = 2 + 4 * t
            g.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col + (int(255 * (.35 + .65 * t)),))
    glow = lay.filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(glow, lay)
for cx, cy, R, col in [(250, 300, 210, (255, 205, 90)), (820, 240, 170, (255, 120, 120)), (560, 1180, 120, (255, 230, 150)),
                       (150, 1150, 110, (140, 200, 255)), (930, 1120, 130, (255, 190, 80))]:
    im = Image.alpha_composite(im, burst(cx, cy, R, col))
d = ImageDraw.Draw(im)
HY = 1380  # horizonte
for yy in range(HY, H):  # mar
    t = (yy - HY) / (H - HY)
    d.line([(0, yy), (W, yy)], fill=(int(30 - 20 * t), int(30 - 15 * t), int(90 - 50 * t), 255))
for _ in range(220):  # reflejos
    x = random.randint(0, W); yy = random.randint(HY + 5, H); w = random.randint(10, 60)
    d.line([(x, yy), (x + w, yy)], fill=(255, 190, 110, random.randint(40, 140)), width=2)
# isla
d.ellipse([170, HY - 90, 930, HY + 70], fill=(10, 14, 30, 255))
for i in range(14):  # casitas con luces
    x = 260 + i * 44; d.rectangle([x, HY - 60 - (i % 3) * 8, x + 30, HY - 20], fill=(18, 22, 44, 255))
    d.rectangle([x + 9, HY - 48 - (i % 3) * 8, x + 21, HY - 36 - (i % 3) * 8], fill=(255, 190, 90, 255))
def palm(x, base, h, lean):
    pts = [(x + lean * (t / 10) ** 1.5 * h * .4, base - h * t / 10) for t in range(11)]
    d.line(pts, fill=(8, 10, 22, 255), width=14)
    tx, ty = pts[-1]
    for a in [-160, -125, -90, -55, -20, 15, 200]:
        r = math.radians(a); ex = tx + math.cos(r) * 110; ey = ty + math.sin(r) * 45 + 45
        d.line([(tx, ty), ((tx + ex) / 2, ty - 25), (ex, ey)], fill=(8, 10, 22, 255), width=12, joint="curve")
palm(290, HY - 40, 210, 1); palm(370, HY - 50, 160, -.6); palm(800, HY - 40, 190, -1)
capa = Image.open("portada_capa.png").convert("RGBA")
out = Image.alpha_composite(im, capa).convert("RGB")
out.save("portada.jpg", quality=93)
