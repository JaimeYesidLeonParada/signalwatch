"""SOLO CALCULA (no mueve nada) que habria que apartar con la regla propuesta.
Coincidencia fuerte: onda >= 0.9, o clip dentro de un tramo continuo (>= 3 clips con el mismo desfase).
Si una fuente de train tiene >= 30 % de sus clips con coincidencia fuerte, se aparta entera."""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

data = Path(sys.argv[1]).resolve()
NAME = re.compile(r"([a-z-]+)\.([a-z0-9-]+)\.(\d+)\.wav$")
SHARE = 0.30
rows = list(csv.DictReader((data / "repetidos-clips.csv").open(encoding="utf-8")))

strong = {r["clip"] for r in rows if float(r["onda"]) >= 0.9}
groups = defaultdict(list)
for r in rows:
    groups[(r["tipo"], r["fuente"], r["coincide_con"])].append((int(r["numero"]), float(r["segundo"]), r["clip"]))
for v in groups.values():
    v.sort()
    run = [v[0]]
    for prev, cur in zip(v, v[1:] + [(10**9, 0.0, "")]):
        dn, ds = cur[0] - prev[0], cur[1] - prev[1]
        if 1 <= dn <= 2 and abs(ds - dn) <= 0.04:
            run.append(cur)
        else:
            if len(run) >= 3:
                strong |= {c for *_, c in run}
            run = [cur]
kind = defaultdict(set)
for r in rows:
    kind[r["tipo"]].add(r["clip"])
train_hit = (kind["train-en-test"] | kind["train-en-referencia"]) & strong
test_hit = kind["test-en-referencia"] & strong
weak = {r["clip"] for r in rows} - strong

pool = defaultdict(dict)     # (clase, fuente) de train -> clip -> carpeta
for folder in ("dataset/train", "dataset/reserva/train"):
    for p in (data / folder).glob("*.wav"):
        m = NAME.match(p.name)
        if m and not m[2].startswith("reloj-"):
            pool[(m[1], m[2])][p.name] = folder
whole, move = [], {}
for key, files in sorted(pool.items()):
    hits = [n for n in files if n in train_hit]
    if not hits:
        continue
    if len(hits) / len(files) >= SHARE:
        whole.append((key, len(hits), len(files)))
        move.update(files)
    else:
        move.update({n: files[n] for n in hits})
print("fuentes de train que saldrian ENTERAS:")
for (c, s), h, t in whole:
    print(f"  {c:12s} {s:26s} {h:4d} de {t:4d} con coincidencia fuerte ({100*h/t:.0f} %)")
tot, out, res = defaultdict(int), defaultdict(int), defaultdict(int)
for p in (data / "dataset/train").glob("*.wav"):
    m = NAME.match(p.name)
    if m:
        tot[m[1]] += 1
        out[m[1]] += move.get(p.name) == "dataset/train"
for n, f in move.items():
    if f == "dataset/reserva/train":
        res[n.split(".")[0]] += 1

# reloj: ventanas que oyeron clips que saldrian (solo sesiones con ubicacion fiable)
RELIABLE = {"bebe-r01", "bebe-r02", "bebe-r03", "bebe-t01", "fuego-r01", "fuego-t01"}
watch = list(csv.DictReader((data / "repetidos-reloj.csv").open(encoding="utf-8")))
wcount = defaultdict(int)
for r in watch:
    names = set(r["clips_afectados"].split())
    if r["sesion"] in RELIABLE and names & (strong):
        wcount[r["sesion"]] += 1
print("\nclase          train hoy | salen | quedan (originales; sin descontar reloj) | de la reserva")
for c in sorted(tot):
    print(f"{c:14s} {tot[c]:9d} | {out[c]:5d} | {tot[c]-out[c]:6d} | {res[c]}")
tc = defaultdict(int)
for n in test_hit:
    tc[n.split(".")[0]] += 1
print("test que coincide con la referencia (fuerte):", dict(tc))
print("coincidencias debiles sueltas (no saldrian):", len(weak))
print("ventanas del reloj fiables con clip afectado fuerte (sin contar fuentes enteras nuevas):", dict(wcount))
(data / "repetidos-plan.json").write_text(json.dumps({"train": sorted(move.items()), "test": sorted(test_hit)}), encoding="utf-8")
