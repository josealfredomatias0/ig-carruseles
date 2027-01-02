# Tiempos por palabra: tramos de voz (silencios) = frases del guion; dentro, por sílabas.
import json, re, subprocess, sys
voz, frases_f, out = sys.argv[1:4]
frases = [l.strip() for l in open(frases_f, encoding='utf-8') if l.strip()]
o = subprocess.run(['ffmpeg','-hide_banner','-i',voz,'-af','silencedetect=n=-35dB:d=0.35','-f','null','-'],capture_output=True,text=True).stderr
dur = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',voz],capture_output=True,text=True).stdout)
ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
spans=[]; cur=0.0
for a,b in zip(ss,se):
    if a-cur>0.05: spans.append((cur,a))
    cur=b
if dur-cur>0.05: spans.append((cur,dur))
assert len(spans)==len(frases), (len(spans), len(frases))
def syl(w): return max(1,len(re.findall(r'[aeiouyáéíóúü]+',w.lower())))
W=[]
for (a,b),f in zip(spans,frases):
    ws=f.split(); wt=[syl(w)+0.6+(0.5 if w.endswith(',') else 0) for w in ws]; T=sum(wt); t=a
    for w,x in zip(ws,wt):
        d=(b-a)*x/T; W.append({"text":w,"type":"word","start":round(t,3),"end":round(t+d*0.92,3)}); t+=d
json.dump(W,open(out,'w'),ensure_ascii=False,indent=1); print(len(spans),'tramos',len(W),'palabras',round(dur,2),'s')
