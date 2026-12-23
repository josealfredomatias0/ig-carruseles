set -euo pipefail
export SEGS_TXT="$(cat "$SEGS" 2>/dev/null || echo "$SEGS")"
export VIDEO A0 A1 A2
cat > "${TMPDIR:-/tmp}/mix.py" <<'PY'
import os,subprocess,sys,numpy as np,pyloudnorm as pl,soundfile as sf
sr=48000;q=os.environ["SEGS_TXT"].split();S=[[float(z) for z in q[i:i+5]] for i in range(0,len(q),5)]
def L(p,af=None):
    r=subprocess.run(["ffmpeg","-v","error","-i",p]+(["-af",af] if af else [])+["-f","f32le","-ac","1","-ar",str(sr),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).astype(float)
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12)
def activo(x):
    n=sr//20;e=np.array([rms(x[i:i+n]) for i in range(0,len(x)-n,n)]);return e[e>max(e)*.1]
bed=L(os.environ["VIDEO"]);v=np.zeros(len(bed));voz=[]
gan={k:.12/np.sqrt(np.mean(activo(L(os.environ[f"A{k}"]))**2)) for k in range(3)}
for c,a,b,s,t in S:
    x=L(os.environ[f"A{int(c)}"],f"atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={s},highpass=f=75")*gan[int(c)]
    f=int(.008*sr);x[:f]*=np.linspace(0,1,f);x[-3*f:]*=np.linspace(1,0,3*f)
    p=int(t*sr);x=x[:len(v)-p];v[p:p+len(x)]+=x;voz.append((p,x))
e=(np.abs(v)>.01).astype(float);w=int(.18*sr);cs=np.cumsum(np.r_[np.zeros(w),e,np.zeros(w)]);e=np.clip((cs[2*w:]-cs[:-2*w])/w*2,0,1)[:len(v)]
mix=v+bed*(1-.65*e)
g=10**((-14-pl.Meter(sr).integrated_loudness(np.stack([mix,mix],1)))/20);mix*=g
t=.6;b=np.abs(mix)>t;mix[b]=np.sign(mix[b])*(t+(.84-t)*np.tanh((np.abs(mix[b])-t)/(.84-t)))
for k,(p,x) in enumerate(voz):
    r=rms(activo(x))/rms((bed*(1-.65*e))[p:p+len(x)]);print(f"voz {k}: {20*np.log10(r):.1f} dB sobre el fondo",file=sys.stderr)
    if len(x)<sr*.5: sys.exit(f"ERROR: voz {k} cortada")
sf.write(os.environ.get("TMPDIR","/tmp")+"/mix.wav",np.stack([mix,mix],1),sr)
PY
python3 "${TMPDIR:-/tmp}/mix.py"
ffmpeg -y -loglevel error -i "$VIDEO" -i "${TMPDIR:-/tmp}/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/reel.mp4"
