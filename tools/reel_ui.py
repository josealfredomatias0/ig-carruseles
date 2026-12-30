"""Reel tutorial estilo "app oscura" (1080x1920, 30 fps): un narrador, tarjetas tipo interfaz que cambian cada 1-2 s,
subtítulos de 2-3 palabras con la palabra clave en naranja y cierre "comentario -> DM".
Inspirado en los formatos que mejor funcionaron (CABEZA, FÁBRICA y referencias del usuario).

Uso: python3 tools/reel_ui.py CARPETA/reel_ui.json CARPETA [--revisar]
Salida: CARPETA/reel_ui.mp4, CARPETA/cover_ui.jpg, CARPETA/ui_check/escenaN.jpg, CARPETA/reel_ui_timing.json

Voz: Kokoro (gratis, local) "em_alex" por defecto. Con "voice_files" (lista de audios por frase) usa otra voz.

JSON:
{"voice":"em_alex","speed":1.1,"chip":"IA PARA TU NEGOCIO","cover_scene":0,
 "scenes":[{"say":["Frase uno.", {"say":"cinco mil pesos","cap":"*RD$5,000*"}], "step":"PASO 1", "html":"..."}]}
- "say": frases de la voz, en orden; números en letras. "cap" cambia el subtítulo; *palabra* = naranja.
  Sin "cap", las palabras entre *asteriscos* en "say" se resaltan (los asteriscos no se leen).
- En "html", {tN} = segundo (con "s") en que empieza la frase N de la escena; {nN} sin "s"; {eN} = fin de la frase N.
- Contador: <span class='count' data-to='5000' data-from='0' data-d='{n0}' data-pre='RD$'></span>
- Escritura: <span class='type' data-d='{n0}' data-cps='28'>texto</span>
Clases: title (título 2 líneas), o (naranja), dim, panel (tarjeta oscura), white (tarjeta blanca), row, pill,
 chat > msg.me / msg.ia, big (cifra gigante), led (línea de libro: .k concepto, .v cifra), stamp (sello rojo),
 bars > bar(.lab,.track>span), avatar, dots (escribiendo), check.
Animaciones (con style='--d:{t0}'): in, pop, left, right, slam, shake, grow, strike, glowp.
Zona útil: y 250-1180; subtítulo en y≈1270. Derecha libre (botones de Instagram): últimos 140 px.
"""
import json, sys, pathlib, shutil, subprocess, re, wave
import numpy as np
from playwright.sync_api import sync_playwright

W, H, FPS, SR = 1080, 1920, 30, 24000
HANDLE = "@josealfredomatias1"
CACHE = pathlib.Path.home() / ".cache/kokoro"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
ORA = "#FF7A1A"

CSS = """
:root{--acc:#FF7A1A}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;position:relative;color:#fff;font-family:'Inter Display','Inter',sans-serif;
 background:#0B0908}
.bg{position:absolute;inset:0;background:radial-gradient(90% 55% at 50% 38%,#3a1f0e 0%,#1a0f09 45%,#0B0908 80%)}
.glow{position:absolute;width:760px;height:760px;border-radius:50%;background:#FF7A1A;opacity:.13;filter:blur(140px);
 left:160px;top:260px;animation:gl 7s ease-in-out infinite alternate;animation-delay:var(--start)}
@keyframes gl{to{transform:translate(-160px,240px) scale(1.2)}}
.grain{position:absolute;inset:0;opacity:.06;background-image:radial-gradient(#fff 1px,transparent 1px);background-size:6px 6px}
.prog{position:absolute;left:60px;right:60px;top:70px;height:8px;border-radius:8px;background:rgba(255,255,255,.12);overflow:hidden}
.prog span{display:block;height:100%;width:var(--p);background:linear-gradient(90deg,#FF7A1A,#FFC46B);border-radius:8px}
.chip{position:absolute;left:60px;top:106px;font:700 30px 'Inter';letter-spacing:.04em;color:#F3E9DF;
 border:2px solid rgba(255,255,255,.16);border-radius:40px;padding:10px 24px 10px 20px;display:flex;gap:12px;align-items:center}
.chip i{width:14px;height:14px;border-radius:50%;background:#FF7A1A;display:block;box-shadow:0 0 14px #FF7A1A}
.step{position:absolute;right:60px;top:106px;font:800 30px 'Inter';letter-spacing:.06em;color:#1a0f09;background:#FF7A1A;
 border-radius:14px;padding:10px 20px}
.handle{position:absolute;left:0;right:0;top:1820px;text-align:center;font:600 28px 'Inter';color:rgba(255,255,255,.35)}
.stage{position:absolute;left:70px;right:140px;top:250px;height:930px;display:flex;flex-direction:column;justify-content:center;gap:30px;
 animation:out .22s ease-in forwards;animation-delay:var(--outd)}
@keyframes out{to{opacity:0;transform:translateY(-30px) scale(.97)}}
.title{font:800 104px/1.02 'Inter Display';letter-spacing:-.035em;text-align:center}
.sub{font:600 42px/1.3 'Inter';color:#CDBFB2;text-align:center}
.o{color:#FF7A1A}.dim{color:#8E8278}.red{color:#FF4D4D}.grn{color:#3DDC84}
.panel{background:linear-gradient(180deg,#1f1712,#15100c);border:2px solid rgba(255,255,255,.09);border-radius:34px;padding:38px 40px;
 box-shadow:0 30px 80px rgba(0,0,0,.5)}
.white{background:#FBF7F2;color:#1a0f09;border-radius:34px;padding:34px 38px;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.ph{display:flex;align-items:center;gap:16px;font:700 34px 'Inter';color:#F3E9DF;margin-bottom:22px}
.ph .dot{width:16px;height:16px;border-radius:50%;background:#FF7A1A}
.ph .r{margin-left:auto;color:#8E8278;font-weight:600;font-size:28px}
.row{display:flex;gap:24px;align-items:center}
.pill{display:inline-block;background:rgba(255,122,26,.16);color:#FFB070;border:2px solid rgba(255,122,26,.5);font:700 32px 'Inter';
 padding:10px 22px;border-radius:40px}
.big{font:800 190px/1 'Inter Display';letter-spacing:-.05em;color:#FF7A1A;text-align:center}
.big small{font-size:70px;color:#fff;letter-spacing:-.02em}
.mid{font:800 110px/1 'Inter Display';letter-spacing:-.04em}
.lab{font:600 32px 'Inter';color:#A89A8E}
.led{display:flex;align-items:center;justify-content:space-between;font:700 44px 'Inter';padding:22px 4px;border-bottom:2px solid rgba(255,255,255,.07)}
.led:last-child{border-bottom:none}
.led .k{display:flex;align-items:center;gap:18px;color:#F3E9DF}
.led .k b{width:56px;height:56px;border-radius:16px;background:rgba(255,255,255,.07);display:grid;place-items:center;font-size:30px}
.led .v{color:#FF4D4D;font-weight:800}
.chat{display:flex;flex-direction:column;gap:22px}
.msg{max-width:84%;font:600 40px/1.3 'Inter';padding:24px 30px;border-radius:30px}
.msg.me{align-self:flex-end;background:#FF7A1A;color:#1a0f09;border-bottom-right-radius:8px}
.msg.ia{align-self:flex-start;background:#2a211b;color:#F3E9DF;border:2px solid rgba(255,255,255,.08);border-bottom-left-radius:8px}
.who{font:700 26px 'Inter';color:#8E8278;margin:0 6px -10px}
.who.r{align-self:flex-end}
.avatar{width:96px;height:96px;border-radius:50%;background:linear-gradient(135deg,#FFB070,#FF7A1A);display:grid;place-items:center;
 font:800 46px 'Inter';color:#1a0f09;flex:none}
.stamp{align-self:center;font:900 120px/1 'Inter Display';letter-spacing:-.03em;color:#FF4D4D;border:10px solid #FF4D4D;border-radius:26px;
 padding:14px 40px;transform:rotate(-7deg);background:rgba(255,77,77,.08)}
.bars{display:flex;flex-direction:column;gap:34px}
.bar .lab{display:flex;justify-content:space-between;font:700 40px 'Inter';color:#F3E9DF;margin-bottom:14px}
.bar .track{height:64px;border-radius:18px;background:rgba(255,255,255,.07);overflow:hidden}
.bar .track span{display:block;height:100%;border-radius:18px}
.dots{display:inline-flex;gap:10px;padding:26px 30px;background:#2a211b;border-radius:30px;align-self:flex-start}
.dots i{width:16px;height:16px;border-radius:50%;background:#A89A8E;animation:bl 1s infinite}
.dots i:nth-child(2){animation-delay:.15s}.dots i:nth-child(3){animation-delay:.3s}
@keyframes bl{50%{opacity:.25;transform:translateY(-6px)}}
.ic{display:flex;justify-content:center}
.cap{position:absolute;left:60px;right:140px;top:1240px;text-align:center;font:800 76px/1.1 'Inter Display';letter-spacing:-.03em;
 color:#fff;text-shadow:0 6px 28px rgba(0,0,0,.9)}
.cap b{color:#FF7A1A}
.cap span{display:inline-block}
.flash{position:absolute;inset:0;background:#FF7A1A;opacity:0;pointer-events:none;animation:fl .35s ease-out both;animation-delay:var(--fd,99s)}
@keyframes fl{0%{opacity:.35}100%{opacity:0}}
.in,.pop,.left,.right,.slam,.shake,.grow,.strike,.glowp,.fade{animation-fill-mode:both}
.in{animation:in .42s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0s)}
.fade{animation:fade .4s ease both;animation-delay:var(--d,0s)}
.pop{animation:pop .5s cubic-bezier(.3,1.6,.5,1) both;animation-delay:var(--d,0s)}
.slam{animation:slam .42s cubic-bezier(.2,.9,.3,1) both;animation-delay:var(--d,0s)}
.left{animation:left .42s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0s)}
.right{animation:right .42s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0s)}
.grow{transform-origin:left;animation:grow .9s cubic-bezier(.2,.8,.2,1) both;animation-delay:var(--d,0s)}
.shake{animation:slam .35s ease-out both,shake .4s ease-in-out 2;animation-delay:var(--d,0s),calc(var(--d,0s) + .35s)}
.strike{position:relative}
.strike:after{content:'';position:absolute;left:-4%;top:52%;height:12px;width:108%;background:#FF4D4D;border-radius:8px;transform-origin:left;
 transform:scaleX(0) rotate(-4deg);animation:stk .35s ease-out forwards;animation-delay:var(--s,99s)}
@keyframes stk{to{transform:scaleX(1) rotate(-4deg)}}
.glowp{animation:gp 1.2s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes gp{50%{box-shadow:0 0 0 14px rgba(255,122,26,.25),0 30px 80px rgba(0,0,0,.5)}}
.gone{animation:gone .3s ease-in forwards;animation-delay:var(--g,99s)}
@keyframes gone{to{opacity:0;height:0;margin:0;padding:0;transform:scale(.9)}}
@keyframes in{from{opacity:0;transform:translateY(60px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}}
@keyframes slam{from{opacity:0;transform:scale(1.9)}to{opacity:1;transform:none}}
@keyframes left{from{opacity:0;transform:translateX(-160px)}to{opacity:1;transform:none}}
@keyframes right{from{opacity:0;transform:translateX(160px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes shake{0%,100%{transform:rotate(-7deg)}25%{transform:translateX(-14px) rotate(-9deg)}75%{transform:translateX(14px) rotate(-5deg)}}
"""

CSS += """
.tiles{display:grid;grid-template-columns:repeat(2,220px);gap:26px;justify-content:center}
.tile{width:220px;height:220px;border-radius:40px;display:grid;place-items:center;font:900 140px 'Inter Display';
 box-shadow:inset 0 -14px 0 rgba(0,0,0,.18),inset 0 8px 0 rgba(255,255,255,.35),0 24px 50px rgba(0,0,0,.45)}
.tile.solo{width:170px;height:170px;font-size:110px;border-radius:32px;margin:0 auto}
.c1{background:#FF7A1A;color:#1a0f09}.c2{background:#FBF7F2;color:#1a0f09}.c3{background:#3a2a20;color:#FF7A1A}.c4{background:#FFC46B;color:#1a0f09}
.sheet{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.sheet i{height:46px;border-radius:6px;background:rgba(255,255,255,.08)}
"""

THEMES = {"azul": """
:root{--acc:#FFD23F}
body{background:#060914}
.bg{background:radial-gradient(70% 45% at 20% 15%,#1b3a8f 0%,#0c1638 45%,#060914 85%)}
.glow{background:#2f6bff;opacity:.22;left:-120px;top:120px}
.grain{background:radial-gradient(60% 40% at 85% 80%,rgba(30,200,140,.22),transparent 70%);opacity:1}
.prog span{background:linear-gradient(90deg,#3b82f6,#FFD23F,#3DDC84)}
.chip i{background:#38d6ff;box-shadow:0 0 14px #38d6ff}
.step{background:#3b82f6;color:#fff}
.o{color:#FFD23F}
.cap b{color:#FFD23F}
.cap span{background:rgba(5,9,25,.72);padding:10px 26px;border-radius:22px;-webkit-box-decoration-break:clone}
.panel{background:linear-gradient(180deg,#14204a,#0c1433);border-color:rgba(120,160,255,.18)}
.ph .dot{background:#38d6ff}
.pill{background:rgba(255,210,63,.14);color:#FFE27A;border-color:rgba(255,210,63,.55)}
.big{color:#FFD23F}
.msg.me{background:#3b6cf6;color:#fff}
.msg.ia{background:#1c2a5c;border-color:rgba(120,160,255,.2)}
.avatar{background:linear-gradient(135deg,#7aa8ff,#3b6cf6);color:#fff}
.dots{background:#1c2a5c}
.flash{background:#3b82f6}
.c1{background:#2f6bff;color:#fff}.c2{background:#FFD23F;color:#1a1a1a}.c3{background:#F5F7FF;color:#1a1a1a}.c4{background:#22c55e;color:#fff}
.glowp{animation-name:gpb}
@keyframes gpb{50%{box-shadow:0 0 0 14px rgba(255,210,63,.25),0 30px 80px rgba(0,0,0,.5)}}
"""}

JS = """
window.__tick=(ms,gms,tot)=>{
 document.body.style.setProperty('--p',(100*gms/tot).toFixed(2)+'%');
 document.querySelectorAll('[data-to]').forEach(e=>{const d=parseFloat(e.dataset.d||0)*1000,du=parseFloat(e.dataset.dur||.8)*1000;
  let p=Math.min(1,Math.max(0,(ms-d)/du));p=1-Math.pow(1-p,3);const f=parseFloat(e.dataset.from||0),dec=parseInt(e.dataset.dec||0);
  e.textContent=(e.dataset.pre||'')+(f+(parseFloat(e.dataset.to)-f)*p).toLocaleString('en-US',{minimumFractionDigits:dec,maximumFractionDigits:dec})+(e.dataset.suf||'');});
 document.querySelectorAll('[data-seq]').forEach(e=>{const s=e.dataset.seq.split(',').map(x=>x.split(':').map(parseFloat));let v=s[0][0];
  for(let i=1;i<s.length;i++){const [to,at]=s[i];const p=Math.min(1,Math.max(0,(ms-at*1000)/600));if(p<=0)break;const q=1-Math.pow(1-p,3);v=s[i-1][0]+(to-s[i-1][0])*q;}
  e.textContent=(e.dataset.pre||'')+Math.round(v).toLocaleString('en-US');});
 document.querySelectorAll('.type').forEach(e=>{if(!e.dataset.full)e.dataset.full=e.textContent;const d=parseFloat(e.dataset.d||0)*1000,c=parseFloat(e.dataset.cps||26);
  const n=Math.max(0,Math.floor((ms-d)/1000*c));e.textContent=e.dataset.full.slice(0,n)+(n<e.dataset.full.length&&ms>=d?'|':'');});
 const c=document.getElementById('cap');let t='';for(const [a,b,x] of window.__caps){if(ms>=a&&ms<b){t=x;break;}}
 let a0=0;for(const [a,b,x] of window.__caps){if(ms>=a&&ms<b){a0=a;break;}}
 if(c.dataset.t!==t){c.dataset.t=t;c.innerHTML=t?'<span>'+t+'</span>':'';}
 const sp=c.firstChild;if(sp){const q=Math.min(1,(ms-a0)/120);sp.style.transform='scale('+(0.88+0.12*q)+')';sp.style.opacity=0.35+0.65*q;}
};
"""


def ensure_tts():
    try:
        import kokoro_onnx, soundfile  # noqa
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "kokoro-onnx", "soundfile", "--break-system-packages"], check=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = CACHE / f
        if not p.exists() or p.stat().st_size < 1_000_000:
            subprocess.run(["curl", "-sSL", "-m", "600", "-o", str(p), MODEL_URL + f], check=True)
    from kokoro_onnx import Kokoro
    return Kokoro(str(CACHE / "kokoro-v1.0.onnx"), str(CACHE / "voices-v1.0.bin"))


def hl(s):
    return re.sub(r"\*(.+?)\*", r"<b>\1</b>", s)


def chunks(text, maxw=3):
    """Trozos de 1-3 palabras; corta en puntuación. Mantiene *resaltados* (también si abarcan varias palabras)."""
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= maxw or re.search(r"[.,;:!?…»]\**$", w):
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    if len(out) > 1 and len(out[-1].split()) == 1 and not re.search(r"[.!?]", out[-2][-1:]):
        last = out.pop(); out[-1] += " " + last
    # equilibra asteriscos partidos entre trozos
    fixed, open_ = [], False
    for p in out:
        q = ("*" if open_ else "") + p
        open_ = q.count("*") % 2 == 1
        fixed.append(q + ("*" if open_ else ""))
    return fixed


def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    return a if len(idx) == 0 else a[max(0, idx[0] - 500): idx[-1] + 1500]


def main(src, outdir, rev):
    data = json.loads(pathlib.Path(src).read_text())
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    vt = None
    if data.get("voice_timing"):
        vt = json.loads((pathlib.Path(src).parent / data["voice_timing"]).read_text())
        if len(vt) != len(data["scenes"]): sys.exit(f"voice_timing tiene {len(vt)} escenas y el spec {len(data['scenes'])}")
    externa = vt is not None or data.get("voz") == "elevenlabs"
    tts = None if externa else ensure_tts()
    voice, speed = data.get("voice", "em_alex"), data.get("speed", 1.1)
    R = data.get("velocidad", 1.0)  # solo voz externa: el audio se acelera con atempo=R al mezclar
    GAP, PRE, POST = 0.06, 0.12, 0.22
    plan, track, t_abs, voz, vstarts = [], [], 0.0, [], []
    for si, s in enumerate(data["scenes"]):
        lines = [l if isinstance(l, dict) else {"say": l} for l in s["say"]]
        t0 = (0.08 if si == 0 else PRE); starts, ends, caps = [], [], []
        if externa:
            # Una toma de voz por escena: say de la escena = frases unidas con espacio (texto IDÉNTICO al prompt).
            full = " ".join(l["say"].replace("*", "") for l in lines); voz.append(full)
            if vt:
                WD = [w for w in vt[si]["words"] if w.get("type", "word") == "word" and w["text"].strip() and not re.match(r"^\[.*\]$", w["text"].strip())]
            else:  # estimado para revisar el diseño sin gastar créditos
                WD, tt = [], 0.0
                for w in full.split(): d = .1 + .055 * len(w); WD.append({"text": w, "start": tt, "end": tt + d}); tt += d + .06
            k = 0
            for ln in lines:
                toks = ln["say"].split(); n = len(toks)
                ws = WD[min(k, len(WD) - 1): min(k + n, len(WD))] or WD[-1:]
                k += n
                st, en = t0 + ws[0]["start"] / R, t0 + ws[-1]["end"] / R
                starts.append(st); ends.append(en)
                if "cap" in ln:
                    parts = chunks(ln["cap"]); wts = [len(p.replace("*", "")) + 3 for p in parts]; tot = sum(wts); c0 = st
                    for p, wt in zip(parts, wts):
                        c1 = c0 + (en - st) * wt / tot; caps.append([int(c0 * 1000), int(c1 * 1000) + 30, hl(p)]); c0 = c1
                else:
                    parts = chunks(ln["say"]); j = 0
                    for p in parts:
                        m = len(p.split()); a_ = ws[min(j, len(ws) - 1)]["start"]; b_ = ws[min(j + m, len(ws)) - 1]["end"]; j += m
                        caps.append([int((t0 + a_ / R) * 1000), int((t0 + b_ / R) * 1000) + 120, hl(p)])
            for c, c2 in zip(caps, caps[1:]): c[1] = max(c[1], c2[0])  # sin huecos entre trozos
            vstarts.append(int((t_abs + t0) * 1000))
            dur = round(ends[-1] + POST + s.get("pausa", 0), 3)
        else:
            t = t0
            for ln in lines:
                txt = ln["say"].replace("*", "")
                a, sr = tts.create(txt, voice=voice, speed=ln.get("speed", speed), lang="es")
                a = trim(np.asarray(a, dtype=np.float32)); d = len(a) / sr
                starts.append(t); ends.append(t + d); track.append((t_abs + t, a)); voz.append(txt)
                parts = chunks(ln.get("cap", ln["say"]))
                wts = [len(p.replace("*", "")) + 3 for p in parts]; tot = sum(wts); c0 = t
                for p, wt in zip(parts, wts):
                    c1 = c0 + d * wt / tot; caps.append([int(c0 * 1000), int(c1 * 1000) + 30, hl(p)]); c0 = c1
                t += d + GAP + ln.get("pausa", 0)
            dur = round(t - GAP + POST + s.get("pausa", 0), 3)
        html = s["html"]
        for i, (st, en) in enumerate(zip(starts, ends)):
            html = html.replace("{t%d}" % i, f"{st:.2f}s").replace("{n%d}" % i, f"{st:.2f}").replace("{e%d}" % i, f"{en:.2f}s")
        plan.append(dict(html=html, dur=dur, caps=caps, start=t_abs, step=s.get("step", ""), flash=s.get("flash", si > 0)))
        t_abs += dur
    total = t_abs
    timing = {"duracion": round(total, 2), "escenas": [{"ini": round(p["start"], 2), "dur": p["dur"]} for p in plan]}
    if externa: timing.update({"starts_ms": vstarts, "velocidad": R})
    (out / (data.get("out", "reel_ui") + "_timing.json")).write_text(json.dumps(timing, ensure_ascii=False))
    (out / (data.get("out", "reel_ui") + "_voz.txt")).write_text("\n".join(voz))
    print(f"duracion {total:.1f}s | escenas", " ".join(f"{p['start']:.1f}" for p in plan) + (f" | starts_ms {' '.join(map(str, vstarts))} | velocidad {R}" if externa else ""))

    def doc(sc, outd, cover=False):
        step = f"<div class='step'>{sc['step']}</div>" if sc["step"] else ""
        fd = "0s" if sc["flash"] and not cover else "99s"
        return (f"<html><head><meta charset='utf-8'><style>{CSS}{THEMES.get(data.get('theme'), '')}</style></head>"
                f"<body style='--start:-{sc['start']:.2f}s;--outd:{outd};--fd:{fd}'>"
                f"<div class='bg'></div><div class='glow'></div><div class='grain'></div>"
                f"<div class='prog'><span></span></div><div class='chip'><i></i>{data.get('chip', 'IA QUE SÍ SE USA')}</div>{step}"
                f"<div class='stage'>{sc['html']}</div><div class='cap' id='cap'></div><div class='handle'>{HANDLE}</div>"
                + ("<div class='flash'></div>" if fd == "0s" else "") +
                f"<script>window.__caps={json.dumps(sc['caps'] if not cover else [])};{JS}</script></body></html>")

    NM = data.get("out", "reel_ui"); tmp = out / ("_frames_" + NM); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    chk = out / ("_check_" + NM); shutil.rmtree(chk, ignore_errors=True); chk.mkdir()
    idx = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        for si, sc in enumerate(plan):
            last = si == len(plan) - 1
            pg.set_content(doc(sc, "999s" if last else f"{sc['dur'] - 0.22:.2f}s")); pg.wait_for_timeout(200)
            pg.evaluate("document.getAnimations().forEach(a=>a.pause())")
            nf = int(round(sc["dur"] * FPS))
            sel = range(nf) if not rev else [int(nf * 0.35), max(0, nf - 9)]
            for fi in sel:
                ms = fi * 1000 / FPS
                pg.evaluate(f"document.getAnimations().forEach(a=>a.currentTime={ms});window.__tick({ms},{sc['start'] * 1000 + ms},{total * 1000})")
                if rev:
                    pg.screenshot(path=str(chk / f"escena{si + 1}_{'a' if fi == sel[0] else 'b'}.jpg"), type="jpeg", quality=80)
                    continue
                f = tmp / f"f{idx:05d}.jpg"; pg.screenshot(path=str(f), type="jpeg", quality=92)
                if fi == max(0, nf - 9): shutil.copy(f, chk / f"escena{si + 1}.jpg")
                idx += 1
        cs = data.get("cover_scene", 0); sc = plan[cs]
        pg.set_content(doc(sc, "999s", cover=True)); pg.wait_for_timeout(200)
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={data.get('cover_ms', 60000)}}});window.__tick({data.get('cover_ms', 60000)},0,{total * 1000})")
        pg.screenshot(path=str(out / (data.get("out", "reel_ui") + "_cover.jpg")), type="jpeg", quality=92)
        b.close()
    if rev:
        ims = sorted(chk.glob("escena*_*.jpg"), key=lambda p: (int(re.search(r"escena(\d+)", p.name)[1]), p.name))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", str(chk / "escena*_*.jpg"), "-vf",
                        "scale=270:-1,tile=8x3", "-frames:v", "1", str(out / (NM + "_revision.jpg"))], check=False)
        print("REVISION", out / (NM + "_revision.jpg")); shutil.rmtree(tmp); return

    n = int(total * SR) + SR
    v = np.zeros(n, dtype=np.float32)
    for t0, a in track:
        i = int(t0 * SR); v[i:i + len(a)] += a[: n - i]
    if not externa: v = v / max(1e-6, np.abs(v).max()) * 0.9
    vw = out / ("_voz_" + NM + ".wav")
    with wave.open(str(vw), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((v * 32767).astype("<i2").tobytes())
    sys.path.insert(0, str(pathlib.Path(__file__).parent)); from reel import music
    mw = out / ("_music_" + NM + ".wav"); music(mw, total)
    mp4 = out / (data.get("out", "reel_ui") + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%05d.jpg"),
                    "-i", str(vw), "-i", str(mw), "-filter_complex",
                    "[1:a]aresample=44100[v];[2:a]volume=" + ("0.10" if not externa else "0.06") + "[m];[v][m]amix=inputs=2:duration=first:normalize=0,"
                    + ("acompressor=threshold=0.3:ratio=3,loudnorm=I=-14:TP=-1.5[a]" if not externa else "anull[a]"),
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-t", f"{total:.2f}", "-movflags", "+faststart", str(mp4)], check=True)
    shutil.rmtree(tmp); vw.unlink(); mw.unlink()
    print("LISTO", mp4, f"{total:.1f}s", idx, "frames")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--revisar" in sys.argv)
