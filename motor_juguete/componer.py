# Une los fotogramas 3D (f_00000.jpg...) con subtítulos y cifras (sheet.png + plan.json de motor_3d/overlays.py).
# Uso: python3 motor_juguete/componer.py DIR_FOTOGRAMAS plan.json sheet.png salida.mp4 [voz.mp3] [--fps 24]
import json, sys, subprocess, math, os
from PIL import Image
fdir, planf, sheetf, out = sys.argv[1:5]
voz = sys.argv[5] if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else None
FPS = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 24
plan = json.load(open(planf)); sheet = Image.open(sheetf).convert("RGBA")
tiles = [sheet.crop((x, y, x + w, y + h)) for x, y, w, h in plan["rects"]]
W, H = 1080, 1920; DUR = plan["dur"]
def pop(t, t0, d=0.22):
    k = min(1, max(0, (t - t0) / d)); return 1 - (1 - k) ** 3
def frame(n):
    t = n / FPS
    p = os.path.join(fdir, f"f_{min(n, NF - 1):05d}.jpg")
    f = Image.open(p).convert("RGBA")
    for c in plan["caps"]:
        if c["t0"] <= t < c["t1"]:
            dim = tiles[c["dim"]]; br = tiles[c["br"]]; layer = dim.copy()
            for w in c["words"]:
                if t >= w["t"] - 0.03:
                    b = w["box"]; layer.paste(br.crop(b), (b[0], b[1]), br.crop(b))
            k = pop(t, c["t0"], 0.18); s = 0.86 + 0.14 * k
            if s < 0.999: layer = layer.resize((int(layer.width * s), int(layer.height * s)), Image.BILINEAR)
            x = (W - layer.width) // 2; y = plan["cap_y"] + (dim.height - layer.height) // 2
            if k < 1: layer.putalpha(layer.split()[3].point(lambda a, k=k: int(a * min(1, k * 1.6))))
            f.alpha_composite(layer, (x, y))
    for b in plan["badges"]:
        if b["t0"] <= t < b["t1"]:
            im = tiles[b["tile"]]; k = pop(t, b["t0"], 0.28)
            s = 0.4 + 0.6 * k + 0.08 * math.sin(k * math.pi); fade = min(1, (b["t1"] - t) / 0.15)
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            if fade < 1: im2.putalpha(im2.split()[3].point(lambda a, fd=fade: int(a * fd)))
            f.alpha_composite(im2, ((W - im2.width) // 2, max(0, b["y"] - im2.height // 2)))
    return f.convert("RGB").tobytes()
NF = len([x for x in os.listdir(fdir) if x.startswith("f_")]); N = int(math.ceil(DUR * FPS))
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if voz: cmd += ["-i", voz, "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-t", str(DUR), "-movflags", "+faststart", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
import multiprocessing as mp
with mp.get_context("fork").Pool(os.cpu_count() or 2) as pool:
    for n, buf in enumerate(pool.imap(frame, range(N), chunksize=8)):
        p.stdin.write(buf)
p.stdin.close(); p.wait(); print("LISTO", out, N, "frames")
