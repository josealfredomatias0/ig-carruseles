import json, re, sys
G = json.load(open(sys.argv[1])); PPS = G.get("palabras_por_segundo", 2.6)
t, B = 0.0, []
for b in G["bloques"]:
    d = b.get("seg") or max(1.0, len(b["voz"].split()) / PPS)
    B.append({**b, "ini": t, "fin": t + d}); t += d
T = t; F = []
def ok(c, m): F.append(bool(c)); print(("OK    " if c else "FALLA ") + m)
for b in B: print(f'{b["ini"]:5.1f}-{b["fin"]:5.1f}s [{b["rol"]}] {b["voz"]}')
print(f"Total {T:.1f}s\n")
g = B[0]; r = next((b for b in B if b["rol"] == "respuesta"), None)
ok(g["rol"] == "gancho" and g["fin"] <= 3.5, f'Gancho corto: {g["fin"]:.1f}s (máx 3.5)')
ok(not re.search(r"\b(hola|bienvenid|hoy te|en este video|sab[ií]as que)", g["voz"].lower()), "Gancho sin saludo ni fórmula gastada")
ok(r and r["ini"] / T >= .7, f'Respuesta al {100*r["ini"]/T:.0f}% (mín 70%)' if r else "Hay un bloque 'respuesta'")
if r:
    antes = " ".join(b["voz"] + " " + b.get("pantalla", "") for b in B if b["ini"] < r["ini"]).lower()
    sp = [k for k in G["spoilers"] if k.lower() in antes]
    ok(not sp, "Nada adelanta la respuesta" + (f": {sp}" if sp else ""))
    ok(T - r["fin"] <= 5, f'Cierre de {T-r["fin"]:.1f}s tras la respuesta (máx 5)')
    M = 8 if T <= 45 else 12
    e = [0] + [b["ini"] for b in B if b["rol"] in ("giro", "respuesta")]
    h = max(y - x for x, y in zip(e, e[1:]))
    ok(h <= M, f"Tramo más largo sin novedad: {h:.1f}s (máx {M})")
ok(all(b.get("pantalla") for b in B), "Cada bloque dice qué se ve")
print("\nLISTO" if all(F) else "\nCORREGIR"); sys.exit(not all(F))
