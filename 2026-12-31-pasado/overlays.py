# Genera la hoja de subtitulos y cifras (sheet.png) y el plan del render (plan.json)
import json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = 1080
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"

def font(size, var="ExtraBold"):
    f = ImageFont.truetype(MONT, size)
    try: f.set_variation_by_name(var)
    except Exception: pass
    return f

words = json.load(open("words.json"))
words = [w for w in words if w.get("type", "word") == "word" and not w["text"].startswith("[")]

# (indice de la primera palabra, palabras clave, estilo de clave)
CHUNKS = [
 ("En esta isla ya es", ["isla"], "y"),
 ("dos mil veintisiete.", ["veintisiete."], "y"),
 ("Es Kiribati.", ["Kiribati."], "y"),
 ("Allí el Año Nuevo llega", ["Año", "Nuevo"], "y"),
 ("antes que en ningún otro lugar.", ["antes"], "r"),
 ("Pero si esa noche vuelas al este", ["este"], "y"),
 ("y cruzas la línea de cambio de fecha,", ["línea"], "y"),
 ("aterrizas en dos mil veintiséis.", ["veintiséis."], "r"),
 ("Samoa hizo lo contrario:", ["Samoa"], "y"),
 ("en dos mil once se saltó", ["saltó"], "y"),
 ("el treinta de diciembre.", ["treinta", "diciembre."], "y"),
 ("Ese día nunca existió allí.", ["nunca"], "r"),
 ("Stephen Hawking hizo una fiesta", ["fiesta"], "y"),
 ("para viajeros del tiempo,", ["tiempo,"], "y"),
 ("mandó las invitaciones después…", ["después…"], "r"),
 ("y no llegó nadie.", ["nadie."], "y"),
 ("Entonces, ¿se puede volver al pasado o no?", ["pasado"], "y"),
 ("No.", ["No."], "r"),
 ("Solo cambias el calendario:", ["calendario:"], "y"),
 ("tu reloj y tu cuerpo siguen avanzando.", ["avanzando."], "y"),
 ("Eso sí: puedes celebrar", ["celebrar"], "y"),
 ("el Año Nuevo dos veces.", ["dos", "veces."], "r"),
]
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
            col = (YEL if key and c["st"] == "y" else WHITE) if bright else ((255, 210, 63, 150) if key else DIM)
            d.text((x, y), t, font=F, fill=col, stroke_width=STROKE if (bright and not (key and c["st"] == "r")) else (STROKE if not bright else 0), stroke_fill=(10, 10, 20, 255 if bright else 150))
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
    f = font(120 if kind != "big" else 200, "Black"); tw = int(f.getlength(text)); pad = 50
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

BADGES = [
 ("2027", "gold", find("veintisiete"), None, 1060),
 ("UTC+14", "pill", find("antes"), None, 1050),
 ("-1 DÍA", "red", find("cruzas"), None, 1050),
 ("2026", "gold", find("dos", 13.0), None, 1060),
 ("SAMOA, 2011", "pill", find("once"), None, 1050),
 ("30 DIC.", "red", find("treinta"), None, 1050),
 ("28 JUN. 2009", "pill", find("fiesta"), None, 1050),
 ("0 INVITADOS", "red", find("nadie"), None, 1050),
 ("NO", "big", find("No", 31.9), None, 1000),
 ("x2", "gold", find("dos", 39.0), None, 1060),
]
SCENES = [  # imagen, inicio, zoom ini, zoom fin, desplazamiento (dx,dy) en fraccion
 ("i1", 0.0, 1.20, 1.04, (0.0, 0.03)),
 ("i2", find("Es"), 1.0, 1.22, (0.0, 0.0)),
 ("i3", find("Pero"), 1.05, 1.22, (0.03, -0.02)),
 ("i4", find("aterrizas"), 1.18, 1.04, (0.0, 0.02)),
 ("i5", find("Samoa"), 1.04, 1.2, (-0.03, 0.0)),
 ("i6", find("el", 18.0), 1.0, 1.25, (0.0, -0.02)),
 ("i7", find("Stephen"), 1.18, 1.03, (0.0, 0.03)),
 ("i8", find("mandó"), 1.02, 1.2, (0.02, 0.0)),
 ("i9", find("Entonces"), 1.0, 1.3, (0.0, 0.0)),
 ("i10", find("No", 31.9), 1.15, 1.03, (0.0, -0.02)),
 ("i11", find("Eso"), 1.04, 1.18, (0.0, 0.02)),
]

tiles = []
caps = []
for ci, c in enumerate(chunks):
    t0 = c["ws"][0]["start"]; t1 = chunks[ci + 1]["ws"][0]["start"] if ci + 1 < len(chunks) else END
    dim, boxes = render_chunk(c, False); br, _ = render_chunk(c, True)
    tiles += [dim, br]
    caps.append({"t0": round(t0, 3), "t1": round(t1, 3), "dim": len(tiles) - 2, "br": len(tiles) - 1,
                 "words": [{"t": round(w["start"], 3), "box": b} for w, b in zip(c["ws"], boxes)]})
bad = []
for k, (txt, kind, t0, t1, y) in enumerate(BADGES):
    # dura hasta el cambio de escena siguiente
    nxt = [s[1] for s in SCENES if s[1] > t0 + 0.05]
    t1 = nxt[0] if nxt else END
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
sheet.save("sheet.png")
plan = {"fps": 30, "dur": END, "cap_y": 230, "rects": rects, "caps": caps, "badges": bad,
        "scenes": [{"img": s[0], "t0": round(s[1], 3), "z0": s[2], "z1": s[3], "d": s[4]} for s in SCENES]}
json.dump(plan, open("plan.json", "w"), separators=(",", ":"))
print("sheet", sheet.size, "tiles", len(tiles), "plan bytes", len(json.dumps(plan, separators=(",", ":"))), "dur", END)
