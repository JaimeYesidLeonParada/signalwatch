"""Revision completa, clip por clip:
  - cada clip de train y reserva se busca en todo el test y en todo el audio de la referencia;
  - cada clip de test se busca en el audio de la referencia.
Candidatos por espectrograma (32 bandas, 20 ms) y confirmacion por correlacion de la onda (+-100 ms)."""
import csv, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
exec(open(Path(__file__).resolve().parent / "comun_audio.py", encoding="utf-8").read())

data = Path(sys.argv[1]).resolve()
SEG = 50                      # 1 s
CAND, CONFIRM, TOPK, CHUNK = 0.80, 0.75, 6, 4000
NAME = re.compile(r"([a-z-]+)\.([a-z0-9-]+)\.(\d+)\.wav$")


def originals(folder):
    out = []
    for p in sorted((data / folder).glob("*.wav")):
        m = NAME.match(p.name)          # las copias -a20 no casan con el patron
        if m:
            out.append((p, m[1], m[2], int(m[3])))
    return out


# --- flujos protegidos: test (continuo por fuente, rellenando huecos con dudosos) y referencia ---
test = originals("dataset/test")
test_sources = {(c, s) for _, c, s, _ in test}
test_nums = {(c, s, n) for _, c, s, n in test}
parts = defaultdict(dict)
for p, c, s, n in test + originals("dataset/dudosos"):
    if (c, s) in test_sources:
        parts[(c, s)][n] = p
streams = []
for (c, s), d in sorted(parts.items()):
    if s.startswith("reloj-"):
        continue
    nums = sorted(d)
    streams.append({"set": "test", "name": f"{c}.{s}", "audio": np.concatenate([load(d[n]) for n in nums]), "nums": nums})
for sub in ("alarmas", "musica", "ruidos", "voces"):
    for p in sorted((data / "referencia" / sub).glob("*.wav")):
        streams.append({"set": "referencia", "name": f"{sub}/{p.stem}", "audio": load(p), "nums": None})
for s in streams:
    s["feat"] = features(s["audio"])
print(f"flujos: test {sum(1 for s in streams if s['set'] == 'test')}, referencia "
      f"{sum(1 for s in streams if s['set'] == 'referencia')}", flush=True)

# --- consultas: clips a revisar (los del reloj se revisan aparte, por lo que se reprodujo) ---
queries = []
for folder in ("dataset/train", "dataset/reserva/train", "dataset/test"):
    for p, c, s, n in originals(folder):
        if s.startswith("reloj-"):
            continue
        queries.append({"path": p, "folder": folder, "cls": c, "source": s, "num": n, "audio": load(p)})
Q = np.zeros((len(queries), SEG * BANDS), dtype="float32")
usable = np.zeros(len(queries), dtype=bool)
for i, q in enumerate(queries):
    f = features(np.pad(q["audio"], (0, FRAME)))[:SEG]
    if len(f) == SEG:
        v = f.ravel() - f.mean()
        norm = np.linalg.norm(v)
        if norm > 1e-6:
            Q[i] = v / norm
            usable[i] = True
print(f"clips a revisar: {len(queries)}", flush=True)


def search(which, mask):
    idx = np.flatnonzero(mask & usable)
    qm = Q[idx].T
    top_s = np.full((len(idx), TOPK), -1.0, dtype="float32")
    top_p = np.zeros((len(idx), TOPK, 2), dtype="int64")
    D = SEG * BANDS
    for si, s in enumerate(streams):
        if s["set"] != which:
            continue
        f = s["feat"]
        n = len(f) - SEG + 1
        for a in range(0, max(n, 0), CHUNK):
            b = min(n, a + CHUNK)
            block = f[a:b + SEG - 1]
            W = np.lib.stride_tricks.sliding_window_view(block, SEG, axis=0).transpose(0, 2, 1).reshape(b - a, D)
            W = W - W.mean(axis=1, keepdims=True)
            W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9
            S = W @ qm
            arg = S.argmax(axis=0)
            score = S[arg, np.arange(len(idx))]
            worst = top_s.argmin(axis=1)
            better = score > top_s[np.arange(len(idx)), worst]
            rows = np.flatnonzero(better)
            top_s[rows, worst[rows]] = score[rows]
            top_p[rows, worst[rows], 0] = si
            top_p[rows, worst[rows], 1] = a + arg[rows]
    found = {}
    for k, i in enumerate(idx):
        q = queries[i]["audio"]
        best = None
        for score, (si, frame) in zip(top_s[k], top_p[k]):
            if score < CAND:
                continue
            hay = streams[si]["audio"]
            lo = max(0, int(frame) * HOP - 1600)
            ncc = wave_ncc(q, hay[lo:int(frame) * HOP + len(q) + 1600])
            if best is None or ncc > best[0]:
                best = (ncc, float(score), int(si), int(frame))
        if best and best[0] >= CONFIRM:
            found[int(i)] = best
    return found


train_mask = np.array([q["folder"] != "dataset/test" for q in queries])
rows = []
for label, mask, which in (("train-en-test", train_mask, "test"), ("train-en-referencia", train_mask, "referencia"),
                           ("test-en-referencia", ~train_mask, "referencia")):
    found = search(which, mask)
    print(f"{label}: {len(found)} clips confirmados (onda >= {CONFIRM})", flush=True)
    for i, (ncc, score, si, frame) in found.items():
        q, s = queries[i], streams[si]
        sample = frame * HOP
        other_num = s["nums"][min(len(s["nums"]) - 1, sample // RATE)] if s["nums"] else ""
        rows.append({"tipo": label, "clip": q["path"].name, "carpeta": q["folder"], "clase": q["cls"], "fuente": q["source"],
                     "numero": q["num"], "onda": round(ncc, 3), "espectro": round(score, 3), "coincide_con": s["name"],
                     "segundo": round(sample / RATE, 2), "clip_otro": other_num})
rows.sort(key=lambda r: (r["tipo"], r["fuente"], r["numero"]))
with (data / "repetidos-clips.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
summary = defaultdict(list)
for r in rows:
    other = r["coincide_con"]
    summary[(r["tipo"], r["fuente"], r["carpeta"].replace("dataset/", ""), other)].append(r["onda"])
for k, v in sorted(summary.items()):
    print(f"{k[0]:20s} {k[1]:24s} [{k[2]:13s}] ~ {k[3][:55]:55s} clips {len(v):4d}  onda>=0.9: {sum(1 for x in v if x >= 0.9):4d}")
EOF_MARK = None
