import json, sys
L = sys.argv[1]; W = json.load(open(f'{L}/words.json'))
def at(tok, after=0.0):
    for w in W:
        if w['text'].strip('¿?,.:…') == tok and w['start'] >= after: return w['start']
    raise KeyError(tok)
# subtítulos: trozos de hasta 4 palabras, cortando en puntuación
ch, cur = [], []
for w in W:
    cur.append(w['text'])
    if w['text'][-1] in '.?:,' and len(cur) >= 2 or len(cur) >= 4 or w['text'][-1] in '.?': ch.append(cur); cur = []
if cur: ch.append(cur)
K = {'es': {'madre','bombas','Irán?','cadena:','nuclear','grande.','asusta:','diez','toneladas,','Afganistán,','diecisiete.','nuclear,','búnkeres:','suelo.','daño','muertos.','verdad','cadena','más?','verdad:','Comando','Central','confirmó.','isla','Guardia','Revolucionaria.','Teherán.'},
     'en': {'mother','bombs','Iran?','says:','biggest','non-nuclear','scary:','ten','tons,','Afghanistan,','seventeen.','nuclear,','bunkers:','ground.','damage','died.','really','chain','true:','Central','Command','confirmed','island','Revolutionary','Guard.','Tehran.'}}[L]
subs = [{"texto": " ".join(c), "claves": [x for x in c if x in K]} for c in ch]
if L == 'es':
    T = "¿LA MADRE DE TODAS LAS BOMBAS?"
    cif = [("GBU-43", "pill", "bomba", 4.0, None), ("9.8 T", "toy", "toneladas", 0, "Afganistán"), ("2017", "toy", "diecisiete", 0, None), ("NO NUCLEAR", "red", "nuclear", 15.0, None),
           ("¿DAÑOS?", "toy", "daño", 0, None), ("VERDADERO", "red", "verdad", 28.0, None), ("CENTCOM", "pill", "Comando", 0, None), ("NO EN TEHERÁN", "pill", "Teherán", 0, None)]
    cuts = [at('Te'), at('Y'), at('Pero'), at('Y', 19), at('Así'), at('Es', 27), at('Cayó')]
    first_giro = at('Y')
else:
    T = "THE MOTHER OF ALL BOMBS?"
    cif = [("GBU-43", "pill", "bomb", 4.0, None), ("9.8 TONS", "toy", "tons", 0, "Afghanistan"), ("2017", "toy", "seventeen", 0, None), ("NOT NUCLEAR", "red", "nuclear", 15.0, None),
           ("DAMAGE?", "toy", "damage", 0, None), ("TRUE", "red", "true", 0, None), ("CENTCOM", "pill", "Central", 0, None), ("NOT TEHRAN", "pill", "Tehran", 0, None)]
    cuts = [at('The'), at('And'), at('But'), at('And', 20), at('So'), at("It's", 29), at('It', 33)]
    first_giro = at('And')
cifras = [{"texto": T, "tipo": "titulo", "palabra": None, "hasta": round(first_giro, 2), "y": 105}]
for txt, tipo, pal, desp, hasta in cif:
    c = {"texto": txt, "tipo": tipo, "palabra": pal, "y": 580 if txt == "CENTCOM" else (345 if tipo == "toy" else 380)}
    if desp: c["despues"] = desp
    if hasta: c["hasta"] = round(at(hasta), 2)
    cifras.append(c)
escenas_txt = [{"img": "a"}] + [{"img": chr(98 + i), "palabra": W[[w['start'] for w in W].index(t)]['text'].strip('¿?,.:…'), "despues": round(t - 0.01, 2)} for i, t in enumerate(cuts)]
S = {"karaoke": False, "cap_y": 1130, "degradado": False, "subtitulos": subs, "cifras": cifras, "escenas": escenas_txt,
     "portada": {"etiqueta": "TE LLEGÓ ESTA CADENA" if L == 'es' else "YOU GOT THIS MESSAGE", "lineas": (["¿LA MADRE", "DE TODAS LAS", "BOMBAS?"] if L == 'es' else ["THE MOTHER", "OF ALL", "BOMBS?"]), "resaltada": 2}}
json.dump(S, open(f'{L}/reel3d.json', 'w'), ensure_ascii=False, indent=1)
dur = round(W[-1]['end'] + 0.35, 2); ts = [0] + cuts + [dur]
golfo = [51.0, 26.1]
tipos = [("bomba", {}), ("celular", {}), ("peso", {}), ("onda", {}), ("isla", {}), ("pregunta", {}), ("mapa", {"mar": True, "pin": golfo}), ("mapa", {"mar": True, "pin": golfo, "tachar": True})]
json.dump({"dur": dur, "escenas": [{"tipo": t, "t0": a, "t1": b, "opc": o} for (t, o), a, b in zip(tipos, ts, ts[1:])]}, open(f'{L}/escenas.json', 'w'), ensure_ascii=False, indent=1)
print(L, [round(x, 2) for x in ts])
