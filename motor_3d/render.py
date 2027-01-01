# Render del reel: imagenes con movimiento + subtitulos karaoke + cifras. Uso: python3 render.py plan.json sheet.png imgdir out.mp4 [voz] [musica] [--frames t1,t2,...]
import json, sys, subprocess, math, os
import numpy as np
from PIL import Image

plan = json.load(open(sys.argv[1])); sheet = Image.open(sys.argv[2]).convert("RGBA")
imgdir = sys.argv[3]; out = sys.argv[4]
voz = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "-" else None
mus = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != "-" else None
frames_only = None
if "--frames" in sys.argv: frames_only = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]
W, H = 1080, 1920; FPS = 24; DUR = plan["dur"]
tiles = [sheet.crop((x, y, x + w, y + h)) for x, y, w, h in plan["rects"]]

def load(name):
    for ext in ("", ".png", ".jpg", ".webp", ".jpeg"):
        p = os.path.join(imgdir, name + ext)
        if os.path.exists(p): return Image.open(p).convert("RGB")
    raise FileNotFoundError(name)
SC = plan["scenes"]
BIG = 1.32
imgs = {s["img"]: load(s["img"]).resize((int(W * BIG), int(H * BIG)), Image.LANCZOS) for s in SC}

# degradado oscuro arriba (subtitulos) y abajo (interfaz)
g = np.zeros((H, W, 4), np.uint8)
for yy in range(H):
    a = 0
    if yy < 700: a = int(150 * (1 - yy / 700) ** 1.4)
    if yy > 1450: a = max(a, int(120 * ((yy - 1450) / 470) ** 1.5))
    g[yy, :, 3] = a
grad = Image.fromarray(g, "RGBA")

def ease(t): return t * t * (3 - 2 * t)

def scene_frame(si, t):
    s = SC[si]; t0 = s["t0"]; t1 = SC[si + 1]["t0"] if si + 1 < len(SC) else DUR
    p = min(1, max(0, (t - t0) / max(.01, t1 - t0))); p = ease(p)
    z = s["z0"] + (s["z1"] - s["z0"]) * p
    im = imgs[s["img"]]; IW, IH = im.size
    vw = min(IW, IW / z); vh = vw * H / W
    dx, dy = s["d"]
    cx = IW / 2 + dx * IW * p; cy = IH / 2 + dy * IH * p
    x0 = min(max(0, cx - vw / 2), IW - vw); y0 = min(max(0, cy - vh / 2), IH - vh)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))

XF = 0.22
def bg(t):
    si = max(i for i, s in enumerate(SC) if s["t0"] <= t + 1e-6)
    f = scene_frame(si, t)
    if si > 0 and t - SC[si]["t0"] < XF:
        a = (t - SC[si]["t0"]) / XF
        f = Image.blend(scene_frame(si - 1, t), f, ease(a))
    return f

def pop(t, t0, d=0.22):
    k = min(1, max(0, (t - t0) / d)); return 1 - (1 - k) ** 3

def frame(t):
    f = bg(t).convert("RGBA")
    if plan.get("grad", True): f = Image.alpha_composite(f, grad)
    for c in plan["caps"]:
        if c["t0"] <= t < c["t1"]:
            dim = tiles[c["dim"]]; br = tiles[c["br"]]
            layer = dim.copy()
            for w in c["words"]:
                if t >= w["t"] - 0.03:
                    b = w["box"]; layer.paste(br.crop(b), (b[0], b[1]), br.crop(b))
            k = pop(t, c["t0"], 0.18); s = 0.86 + 0.14 * k
            if s < 0.999:
                layer = layer.resize((int(layer.width * s), int(layer.height * s)), Image.BILINEAR)
            x = (W - layer.width) // 2; y = plan["cap_y"] + (dim.height - layer.height) // 2
            if k < 1: layer.putalpha(layer.split()[3].point(lambda a, k=k: int(a * min(1, k * 1.6))))
            f.alpha_composite(layer, (x, y))
    for b in plan["badges"]:
        if b["t0"] <= t < b["t1"]:
            im = tiles[b["tile"]]; k = pop(t, b["t0"], 0.28)
            s = 0.4 + 0.6 * k + 0.08 * math.sin(k * math.pi)
            fade = min(1, (b["t1"] - t) / 0.15)
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            if fade < 1: im2.putalpha(im2.split()[3].point(lambda a, fd=fade: int(a * fd)))
            f.alpha_composite(im2, ((W - im2.width) // 2, max(0, b["y"] - im2.height // 2)))
    return f.convert("RGB")

if frames_only:
    ims = [frame(t).resize((270, 480)) for t in frames_only]
    G = Image.new("RGB", (270 * min(8, len(ims)), 480 * math.ceil(len(ims) / 8)))
    for i, im in enumerate(ims): G.paste(im, ((i % 8) * 270, (i // 8) * 480))
    G.save(out); frame(frames_only[0]).save(out.replace(".jpg", "_0.jpg")); sys.exit()

N = int(math.ceil(DUR * FPS))
vid = os.path.join(os.environ.get("TMPDIR", "/tmp"), "video_tmp.mp4")
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "ultrafast", "-crf", "17", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
def _fr(n): return frame(n / FPS).tobytes()
import multiprocessing as mp
with mp.get_context("fork").Pool(max(1, (os.cpu_count() or 2))) as pool:
    for n, buf in enumerate(pool.imap(_fr, range(N), chunksize=8)):
        p.stdin.write(buf)
        if n % 150 == 0: print("frame", n, "/", N, flush=True)
p.stdin.close(); p.wait()
if voz:
    ins = ["-i", vid, "-i", voz]; fl = "[1:a]aresample=44100,apad=pad_dur=1[v]"
    if mus:
        ins += ["-i", mus]
        fl = (f"[1:a]aresample=44100,apad=pad_dur=1,asplit[v][sc];[2:a]aresample=44100,volume=0.30,afade=t=out:st={DUR-1.2}:d=1.2[m0];"
              "[m0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[m];[v][m]amix=inputs=2:normalize=0:duration=first[mx];[mx]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        fl += ";[v]loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", out], check=True)
else:
    os.replace(vid, out)
print("LISTO", out, flush=True)
