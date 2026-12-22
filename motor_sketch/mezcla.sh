set -euo pipefail
export STARTS_TXT="$(cat "$STARTS" 2>/dev/null || echo "$STARTS")"
export R=1.12  # <- pon aqui la "velocidad" de reel_mudo_timing.json
export VIDEO; for v in $(compgen -v | grep -E '^A[0-9]+$'); do export "$v"; done
cat > "${TMPDIR:-/tmp}/mix.py" <<'PY'
import os,subprocess,sys,numpy as np,pyloudnorm as pl,soundfile as sf
sr=44100;R=os.environ["R"];S=[int(x) for x in os.environ["STARTS_TXT"].split()]
def L(p,af=None):
    r=subprocess.run(["ffmpeg","-v","error","-i",p]+(["-af",af] if af else [])+["-f","f32le","-ac","1","-ar",str(sr),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).astype(float)
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12)
def activo(x):
    n=sr//20;e=np.array([rms(x[i:i+n]) for i in range(0,len(x)-n,n)]);return e[e>max(e)*.1]
fx=L(os.environ["VIDEO"]);mix=fx.copy();voz=[]
for k,s in enumerate(S):
    x=L(os.environ[f"A{k}"],f"atempo={R}");x=x*(.11/np.sqrt(np.mean(activo(x)**2)));f=int(.004*sr);x[:f]*=np.linspace(0,1,f)
    a=int(s*sr/1000);x=x[:len(mix)-a];mix[a:a+len(x)]+=x;voz.append((a,x))
g=10**((-14-pl.Meter(sr).integrated_loudness(np.stack([mix,mix],1)))/20);mix*=g
t=.6;b=np.abs(mix)>t;mix[b]=np.sign(mix[b])*(t+(.84-t)*np.tanh((np.abs(mix[b])-t)/(.84-t)))
for k,(a,x) in enumerate(voz):
    n=sr//20;h=[i for i in range(0,len(x)-n,n) if rms(x[i:i+n])>.02];m=sum(rms(mix[a+i:a+i+n])<.01 for i in h)
    print(f"voz {k}: {len(h)} tramos, {m} mudos",file=sys.stderr)
    if m or not h: sys.exit(f"ERROR: la voz {k} sale cortada")
sf.write(os.environ.get("TMPDIR","/tmp")+"/mix.wav",np.stack([mix,mix],1),sr)
PY
python3 "${TMPDIR:-/tmp}/mix.py"
ffmpeg -y -loglevel error -i "$VIDEO" -i "${TMPDIR:-/tmp}/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/reel.mp4"
