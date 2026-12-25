#!/usr/bin/env python3
"""Motor de sketches (HyperFrames). Ver GUIA.md.
  python3 motor_sketch/sketch_engine.py SPEC.json SALIDA.mp4 --revisar   -> fotogramas de control (sin render)
  python3 motor_sketch/sketch_engine.py SPEC.json SALIDA.mp4             -> render final (sin voz, con efectos de sonido)
Escribe SALIDA_timing.json con starts_ms, velocidad y duracion."""
import sys, os, json, re, shutil, subprocess, unicodedata, wave, glob, html
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
PERS = 'estafador tia robot primo chica tecnico jefe periodista abuelo chico'.split()
FONDOS = 'cuarto sala calle oficina noticias verde azul rojo'.split()
TIPOS = 'burbuja aviso cifra lista interruptor pin gigante sello lados enviar'.split()
MOODS = 'evil nice shock sad proud angry serio'.split()
nrm = lambda t: re.sub(r'[^a-z0-9ñ]', '', unicodedata.normalize('NFD', t.lower().replace('ñ', '\0')).encode('ascii', 'ignore').decode().replace('\0', 'n'))
def fallo(m): sys.exit('ERROR EN EL SPEC: ' + m)

def main():
    spec, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); rev = '--revisar' in sys.argv
    sp = json.load(open(spec)); E = sp['escenas']
    vt = json.load(open(os.path.join(os.path.dirname(spec), sp['voice_timing']))) if sp.get('voice_timing') else None
    if vt and len(vt) != len(E): fallo(f'voice_timing tiene {len(vt)} escenas y el spec {len(E)}')
    crudo = []
    for i, e in enumerate(E):
        if vt: w = [(x['text'], x['start'], x['end']) for x in vt[i]['words'] if x.get('type', 'word') == 'word' and x['text'].strip() and not re.match(r'^\[.*\]$', x['text'].strip())]
        else:
            t, w = .05, []
            for p in re.sub(r'\[[^\]]*\]', '', e['say']).split(): d = .12 + .052 * len(p); w.append((p, t, t + d)); t += d + .07
        if not w: fallo(f'escena {i+1} sin palabras')
        crudo.append(w)
    pausa = lambda i: .13 + (.15 if i + 1 < len(E) and E[i + 1].get('alto') else 0) + E[i].get('pausa', 0)
    bruto = sum(w[-1][2] for w in crudo); gaps = sum(pausa(i) for i in range(len(E))) + .55
    objetivo, R = sp.get('duracion_max', 35), sp.get('velocidad')
    if not R: R = min(1.12, max(1.04, bruto / max(1, objetivo - gaps)))
    t, L, ST = .2, [], []  # aire inicial: sin el, el telefono se come la primera palabra
    for i, w in enumerate(crudo): ST.append(t); L.append([[p, round(t + a / R, 3), round(t + b / R, 3)] for p, a, b in w]); t = L[-1][-1][2] + pausa(i)
    END = round(t + .5, 3); snd = []
    def cuando(i, v, d=0):
        if v is None: return round(ST[i] + d, 3)
        if isinstance(v, (int, float)): return round(ST[i] + v, 3)
        m = re.match(r'^(.*?)([+-]\d*\.?\d+)?$', v); k = nrm(m[1]); W = L[i]
        x = next((a for p, a, b in W if nrm(p) == k), None) or next((a for p, a, b in W if nrm(p).startswith(k)), None)
        if x is None: fallo(f'escena {i+1}: "at": "{v}" no es una palabra de "say" ({" ".join(p for p,_,_ in W)})')
        return round(max(ST[i], x + float(m[2] or 0)), 3)
    S = []
    for i, e in enumerate(E):
        s = {k: v for k, v in e.items() if k != 'say'}; s['who'] = e.get('who', 'narrador'); s['layout'] = e.get('layout', 'solo'); s['t0'] = round(ST[i], 3); s['words'] = L[i]
        if s['layout'] not in ('solo', 'duo', 'celular', 'limpio'): fallo(f'escena {i+1}: layout {s["layout"]}')
        if s['layout'] in ('solo', 'duo'):
            for k in ('char',) + (('char2',) if s['layout'] == 'duo' else ()):
                if s.get(k) not in PERS: fallo(f'escena {i+1}: {k} debe ser uno de {PERS}')
        if s['who'] != 'narrador' and s['who'] not in (s.get('char'), s.get('char2')): fallo(f'escena {i+1}: habla {s["who"]} pero no sale en pantalla')
        for k in ('bg', 'bg2'):
            if s.get(k) and s[k] not in FONDOS: fallo(f'escena {i+1}: {k} debe ser uno de {FONDOS}')
        for k in ('mood', 'mood2'):
            if s.get(k) and s[k] not in MOODS: fallo(f'escena {i+1}: {k} debe ser uno de {MOODS}')
        for c in s.get('cards', []):
            if c.get('tipo') not in TIPOS: fallo(f'escena {i+1}: tarjeta {c.get("tipo")}; usa {TIPOS}')
            c['t'] = cuando(i, c.get('at'), .05); fin = L[i][-1][2]
            n = len(c.get('items', c.get('piezas', [])))
            if n: a = c.get('ats'); c['ts'] = [cuando(i, x) for x in a] if a else [round(c['t'] + .25 + k * max(.3, (fin - c['t'] - .5) / max(1, n)), 3) for k in range(n)]
            if n and len(c['ts']) != n: fallo(f'escena {i+1}: "ats" debe tener {n} valores')
            c['t2'] = cuando(i, c['at2']) if c.get('at2') is not None else round(c['t'] + .7, 3)
            snd.append((c['t'], 'bajo' if c['tipo'] == 'sello' else 'pop'))
            snd += [(x, 'tic') for x in c.get('ts', [])]
            if c['tipo'] in ('interruptor', 'enviar', 'pin'): snd.append((c['t2'], 'error' if c.get('error') else 'ok'))
        if s['layout'] == 'celular':
            P = s.get('paginas') or fallo(f'escena {i+1}: falta "paginas"')
            for k, p in enumerate(P): p['t'] = ST[i] if not k else cuando(i, p.get('at'), 1.2 * k); snd.append((p['t'], 'tic' if k else 'pop'))
            for p, q in zip(P, P[1:]):
                if q['t'] - p['t'] < .5: print(f'AVISO escena {i+1}: la pagina "{q["titulo"]}" llega {q["t"]-p["t"]:.2f}s despues de la anterior (min 0.5)')
        if s.get('alto'): snd.append((ST[i], 'alto'))
        S.append(s)
    if END > sp.get('duracion_max', 35) + 1: print(f'AVISO: dura {END:.1f}s (max {sp.get("duracion_max", 35)}); acorta el guion')
    d = out[:-4] + '_hf'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); shutil.copytree(f'{AQUI}/assets', f'{d}/assets')
    rd = lambda f: open(f'{AQUI}/{f}').read()
    data = json.dumps({'scenes': S, 'end': END}, ensure_ascii=False).replace('</', '<\\/')
    open(f'{d}/index.html', 'w').write(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Sketch</title><style>{rd("estilo.css")}</style></head><body><div id="root" data-composition-id="root" data-start="0" data-duration="{END}" data-width="1080" data-height="1920"><div id="stage"></div><div id="caps"></div></div><script src="assets/gsap.min.js"></script><script>const DATA={data};\n{rd("personajes.js")}\n{rd("motor.js")}</script></body></html>')
    json.dump({'starts_ms': [int(x * 1000) for x in ST], 'velocidad': round(R, 4), 'duracion': END}, open(out[:-4] + '_timing.json', 'w'))
    print(f'duracion {END:.1f}s | velocidad de voz {R:.3f} | starts_ms {" ".join(str(int(x*1000)) for x in ST)}')
    chrome = os.environ.get('CHROME_PATH') or shutil.which('google-chrome') or shutil.which('chromium')
    dom = subprocess.run([chrome, '--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files', '--virtual-time-budget=6000', '--window-size=1080,1920', '--dump-dom', f'file://{d}/index.html'], capture_output=True, text=True, timeout=120).stdout
    m = re.search(r'data-avisos="([^"]*)"', dom)
    if not m: sys.exit('ERROR: la composicion no cargo (revisa comillas o caracteres raros en el spec)')
    for a in json.loads(html.unescape(m[1])): print('AVISO', a)
    hf = ['npx', '--no-install', 'hyperframes'] if os.path.isdir(f'{AQUI}/node_modules/hyperframes') else ['npx', '-y', 'hyperframes']
    if rev:
        T = []
        for i, w in enumerate(L):
            f = w[-1][2]; T += [round(ST[i] + (f - ST[i]) * .5, 2), round(f - .04, 2)]
        T = [0] + T; shutil.rmtree(f'{d}/snap', ignore_errors=True)
        r = subprocess.run(hf + ['snapshot', d, '-o', f'{d}/snap', '--no-end', '--at', ','.join(map(str, T))], cwd=AQUI, capture_output=True, text=True)
        F = sorted(x for x in glob.glob(f'{d}/snap/frame-*.png'))
        if not F: sys.exit('ERROR snapshot: ' + (r.stdout + r.stderr)[-1500:])
        from PIL import Image
        n = 6; sh = Image.new('RGB', (n * 330, -(-len(F) // n) * 587))
        for k, p in enumerate(F): sh.paste(Image.open(p).convert('RGB').resize((330, 587)), (k % n * 330, k // n * 587))
        sh.save(out[:-4] + '_revision.jpg', quality=88); shutil.copy(F[0], f'{d}/portada.png'); Image.open(F[0]).convert('RGB').save(os.path.join(os.path.dirname(out), 'cover.jpg'), quality=92)
        print('REVISION:', out[:-4] + '_revision.jpg', '| portada: cover.jpg'); return
    r = subprocess.run(hf + ['render', d, '-o', f'{d}/v.mp4', '--fps', '30', '--quality', 'high'], cwd=AQUI, capture_output=True, text=True)
    if not os.path.exists(f'{d}/v.mp4'): sys.exit('ERROR render: ' + (r.stdout + r.stderr)[-2000:])
    sr = 44100; y = np.zeros(int(END * sr))
    def tono(t0, fs, dur, v):
        n = int(dur * sr); x = np.arange(n) / sr; z = sum(np.sin(2 * np.pi * f * x) for f in fs) / len(fs) * np.exp(-x * 6 / dur) * v; k = int(t0 * sr); n = min(n, len(y) - k)
        if n > 0: y[k:k + n] += z[:n]
    FX = {'pop': [(0, [880, 1320], .18, .12)], 'tic': [(0, [1300], .06, .09)], 'ok': [(0, [784], .16, .13), (.09, [1175], .22, .13)], 'error': [(0, [196, 208], .13, .22), (.14, [196, 208], .13, .22)], 'alto': [(0, [110, 117, 165], .4, .4)], 'bajo': [(0, [90, 130], .3, .38)]}
    for t0, k in snd:
        for a, f, du, v in FX[k]: tono(t0 + a, f, du, v)
    w = wave.open(f'{d}/fx.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/v.mp4', '-i', f'{d}/fx.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out], check=True)
    shutil.rmtree(d); print('LISTO:', out, f'{os.path.getsize(out)/1e6:.1f} MB')
main()
