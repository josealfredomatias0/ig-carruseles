# Uso: python3 motor_3d/overlays.py CARPETA/reel3d.json CARPETA/words.json -> CARPETA/sheet.png y CARPETA/plan.json
import json, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = 1080
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"

def font(size, var="ExtraBold"):
    f = ImageFont.truetype(MONT, size)
    try: f.set_variation_by_name(var)
    except Exception: pass
    return f

words = json.load(open(sys.argv[2]))
words = [w for w in words if w.get("type", "word") == "word" and not w["text"].startswith("[")]

import sys, os
SPEC = json.load(open(sys.argv[1])); BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
CHUNKS = [(c["texto"], c["claves"], c.get("estilo", "y")) for c in SPEC["subtitulos"]]
# asignar palabras con tiempos
i = 0; chunks = []
for txt, keys, st in CHUNKS:
    toks = txt.split(); ws = []
    for tk in toks:
        w = words[i]; assert w["text"] == tk, (w["text"], tk); ws.append(w); i += 1
    chunks.append({"toks": toks, "keys": keys, "st": st, "ws": ws})
assert i == len(words), (i, len(words))
END = round(words[-1]["end"] + 0.35, 2)

YEL = (255, 210, 63); RED = (232, 52, 58); WHITE = (255, 255, 255); DIM = (255, 255, 255, 120)
F = font(84); SP = F.getlength(" "); LH = 102; MAXW = 960; STROKE = 9

def layout(toks):
    lines = [[]]; wcur = 0
    for t in toks:
        tw = F.getlength(t)
        if lines[-1] and wcur + SP + tw > MAXW:
            lines.append([]); wcur = 0
        wcur += (SP if lines[-1] else 0) + tw; lines[-1].append(t)
    return lines

def render_chunk(c, bright):
    lines = layout(c["toks"]); H = len(lines) * LH + 40
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    boxes = []; k = 0
    for li, ln in enumerate(lines):
        lw = sum(F.getlength(t) for t in ln) + SP * (len(ln) - 1)
        x = (W - lw) / 2; y = 20 + li * LH
        for t in ln:
            tw = F.getlength(t); key = t in c["keys"]
            if key and c["st"] == "r" and bright:
                d.rounded_rectangle([x - 12, y + 6, x + tw + 12, y + LH - 2], 14, fill=RED)
            col = (YEL if key and c["st"] == "y" else WHITE) if bright else ((176, 150, 80) if key else (150, 154, 168))
            d.text((x, y), t, font=F, fill=col, stroke_width=0 if (bright and key and c["st"] == "r") else STROKE, stroke_fill=(10, 10, 20))
            boxes.append([int(x - 16), 0, int(x + tw + 16), H]); k += 1
            x += tw + SP
    # caja vertical por linea
    bi = 0
    for li, ln in enumerate(lines):
        for t in ln:
            boxes[bi][1] = 8 + li * LH; boxes[bi][3] = 8 + li * LH + LH + 16; bi += 1
    # sombra suave
    sh = im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda a: int(a * .55))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.putalpha(sh)
    return Image.alpha_composite(base, im), boxes

def badge(text, kind):
    if kind == "toy":
        # numero 3D tipo juguete: cara crema y canto rojo (extrusion)
        fs = 250
        while font(fs, "Black").getlength(text) > 900: fs -= 10
        f = font(fs, "Black"); tw = int(f.getlength(text)); H = 360; Wd = max(tw + 140, 400); x = (Wd - tw) // 2; y0 = 20; DEP = 26
        im = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 14, y0 + DEP + 18), text, font=f, fill=(0, 0, 0, 110))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
        for k in range(DEP, 0, -1):
            c = int(150 + 50 * (1 - k / DEP)); d.text((x + k * 0.35, y0 + k), text, font=f, fill=(c, 28, 40), stroke_width=4, stroke_fill=(c, 28, 40))
        mask = Image.new("L", (Wd, H), 0); ImageDraw.Draw(mask).text((x, y0), text, font=f, fill=255, stroke_width=4, stroke_fill=255)
        grad = Image.new("RGBA", (Wd, H)); gd = ImageDraw.Draw(grad)
        for yy in range(H):
            t = yy / H; gd.line([(0, yy), (Wd, yy)], fill=(255, int(250 - 25 * t), int(238 - 45 * t), 255))
        im.paste(grad, (0, 0), mask)
        return im
    if kind == "titulo":
        # franja roja arriba, tipo titulo del video
        fs = 64
        while font(fs, "Black").getlength(text) > 900: fs -= 2
        f = font(fs, "Black"); tw = int(f.getlength(text)); pad = 40; H = 124; Wd = tw + pad * 2
        im = Image.new("RGBA", (Wd + 40, H + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 30, 20 + Wd, 30 + H - 10], 26, fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 16, 20 + Wd, 16 + H - 10], 26, fill=RED, outline=WHITE, width=5)
        d.text((20 + pad, 16 + (H - 10) / 2), text, font=f, fill=WHITE, anchor="lm")
        return im
    if kind == "gold":
        f = font(230, "Black"); tw = int(f.getlength(text)); H = 330; Wd = max(tw + 120, 400)
        im = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = (Wd - tw) // 2
        glow = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).text((x, 20), text, font=f, fill=(255, 190, 60, 255))
        glow = glow.filter(ImageFilter.GaussianBlur(22))
        # degradado dorado
        mask = Image.new("L", (Wd, H), 0); ImageDraw.Draw(mask).text((x, 20), text, font=f, fill=255)
        grad = Image.new("RGBA", (Wd, H)); gd = ImageDraw.Draw(grad)
        for yy in range(H):
            t = yy / H; gd.line([(0, yy), (Wd, yy)], fill=(255, int(240 - 70 * t), int(170 - 140 * t), 255))
        txt = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); txt.paste(grad, (0, 0), mask)
        d2 = Image.new("RGBA", (Wd, H), (0, 0, 0, 0)); ImageDraw.Draw(d2).text((x, 20), text, font=f, fill=(0, 0, 0, 0), stroke_width=6, stroke_fill=(90, 45, 0, 255))
        return Image.alpha_composite(Image.alpha_composite(glow, d2), txt)
    fs = 120 if kind != "big" else 200
    while font(fs, "Black").getlength(text) > 880: fs -= 6
    f = font(fs, "Black"); tw = int(f.getlength(text)); pad = 50
    H = 190 if kind != "big" else 290; Wd = tw + pad * 2
    im = Image.new("RGBA", (Wd + 40, H + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = RED if kind in ("red", "big") else (20, 24, 48)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 26, 20 + Wd, 26 + H - 10], 36, fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    d.rounded_rectangle([20, 14, 20 + Wd, 14 + H - 10], 36, fill=fill, outline=(255, 255, 255), width=6)
    d.text((20 + pad, 14 + (H - 10) / 2), text, font=f, fill=WHITE, anchor="lm")
    return Image.alpha_composite(sh, im)

def wt(word_index):
    return words[word_index]["start"]
def find(tok, after=0.0):
    for w in words:
        if w["text"].strip("¿?,.:…") == tok and w["start"] >= after: return w["start"]
    raise KeyError(tok)

BADGES = [(b["texto"], b["tipo"], 0.0 if b.get("palabra") is None else find(b["palabra"], b.get("despues", 0.0)), b.get("hasta"), b.get("y", 1050)) for b in SPEC["cifras"]]
SCENES = [(e["img"], 0.0 if i == 0 else find(e["palabra"], e.get("despues", 0.0)), e.get("z0", 1.0), e.get("z1", 1.2), tuple(e.get("d", [0, 0]))) for i, e in enumerate(SPEC["escenas"])]

tiles = []
caps = []
for ci, c in enumerate(chunks):
    t0 = c["ws"][0]["start"]; t1 = chunks[ci + 1]["ws"][0]["start"] if ci + 1 < len(chunks) else END
    dim, boxes = render_chunk(c, SPEC.get("karaoke", True) is False); br, _ = render_chunk(c, True)
    tiles += [dim, br]
    caps.append({"t0": round(t0, 3), "t1": round(t1, 3), "dim": len(tiles) - 2, "br": len(tiles) - 1,
                 "words": [{"t": round(w["start"], 3), "box": b} for w, b in zip(c["ws"], boxes)]})
bad = []
for k, (txt, kind, t0, t1, y) in enumerate(BADGES):
    # dura hasta el cambio de escena siguiente
    nxt = [s[1] for s in SCENES if s[1] > t0 + 0.05]
    t1 = t1 if t1 is not None else (nxt[0] if nxt else END)
    if txt == "NO": t1 = round(t0 + 1.9, 3)
    tiles.append(badge(txt, kind)); bad.append({"t0": round(t0, 3), "t1": round(t1, 3), "tile": len(tiles) - 1, "y": y})

# empaquetar en columnas de alto max 4000
SH = 4000; cols = []; x = 0; y = 0; colw = 0; rects = []
for im in tiles:
    if y + im.height > SH: x += colw + 4; y = 0; colw = 0
    rects.append([x, y, im.width, im.height]); y += im.height + 4; colw = max(colw, im.width)
SW = x + colw
sheet = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
for im, r in zip(tiles, rects): sheet.paste(im, (r[0], r[1]))
sheet.save(os.path.join(BASE, "sheet.png"))
plan = {"fps": 30, "dur": END, "cap_y": SPEC.get("cap_y", 230), "grad": SPEC.get("degradado", True), "rects": rects, "caps": caps, "badges": bad,
        "scenes": [{"img": s[0], "t0": round(s[1], 3), "z0": s[2], "z1": s[3], "d": s[4]} for s in SCENES]}
json.dump(plan, open(os.path.join(BASE, "plan.json"), "w"), separators=(",", ":"))
print("sheet", sheet.size, "tiles", len(tiles), "plan bytes", len(json.dumps(plan, separators=(",", ":"))), "dur", END)
