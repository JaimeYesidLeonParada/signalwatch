"""Busca grabaciones repetidas entre la tesis y FSD50K / alarmas de la referencia.

1) candidatos: correlacion de espectrogramas (32 bandas, 20 ms) en tramos de 2 s;
2) confirmacion: correlacion de la onda (con desfase libre de +-100 ms) en el mismo tramo."""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

data = Path(sys.argv[1]).resolve()
report = Path(sys.argv[2]).resolve()
RATE, FRAME, HOP, BANDS = 16000, 640, 320, 32
SEG, STEP = 100, 50          # tramos de 2 s cada 1 s
CAND, CHUNK = 0.85, 20000


def load(path):
    x, rate = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if rate != RATE:                      # promedio por area, como prepare_dataset.py
        cum = np.concatenate([[0.0], np.cumsum(x, dtype="float64")])
        edges = np.arange(int(len(x) * RATE / rate) + 1) * (rate / RATE)
        vals = np.interp(edges, np.arange(len(cum)), cum)
        x = (np.diff(vals) / (rate / RATE)).astype("float32")
    return x


def mel_bank():
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(100), mel(7800), BANDS + 2))
    freqs = np.fft.rfftfreq(1024, 1 / RATE)
    bank = np.zeros((BANDS, len(freqs)), dtype="float32")
    for i in range(BANDS):
        lo, c, hi = pts[i:i + 3]
        bank[i] = np.clip(np.minimum((freqs - lo) / (c - lo), (hi - freqs) / (hi - c)), 0, None)
    return bank


BANK, WINDOW = mel_bank(), np.hanning(FRAME).astype("float32")


def features(x):
    if len(x) < FRAME:
        return np.zeros((0, BANDS), dtype="float32")
    frames = np.lib.stride_tricks.sliding_window_view(x, FRAME)[::HOP]
    out = []
    for i in range(0, len(frames), 5000):
        p = np.abs(np.fft.rfft(frames[i:i + 5000] * WINDOW, 1024)) ** 2
        out.append(np.log(p.astype("float32") @ BANK.T + 1e-6))
    return np.concatenate(out)


# --- audio de la tesis, reconstruido por fuente a partir de los clips de 1 s ---
clips = defaultdict(dict)
split_of = {}
for folder, split in (("dataset/train", "train"), ("dataset/reserva/train", "train"), ("dataset/test", "test"),
                      ("dataset/dudosos", None)):
    for p in (data / folder).glob("*.wav"):
        m = re.match(r"([a-z-]+)\.(tesis-[a-z0-9-]+)\.(\d+)\.wav$", p.name)
        if not m:
            continue
        key = (m[1], m[2])
        clips[key][int(m[3])] = (p, folder)
        if split:
            split_of[key] = split
streams = []
for key in sorted(clips):
    if key not in split_of:
        continue
    nums = sorted(clips[key])
    audio = np.concatenate([load(clips[key][n][0]) for n in nums])
    streams.append({"cls": key[0], "source": key[1], "split": split_of[key], "audio": audio, "nums": nums,
                    "where": [clips[key][n][1] for n in nums], "feat": features(audio)})
print(f"tesis: {len(streams)} fuentes, {sum(len(s['audio']) for s in streams) / RATE:.0f} s", flush=True)

# --- consultas ---
queries = []   # (grupo, nombre, clase, audio)
ds_slugs = {}
for g in ("train", "test"):
    for folder in (data / "dataset" / g, data / "excluido-fuga" / g):
        if folder.is_dir():
            for p in folder.glob("*.fsd50k-*.wav"):
                cls, src = p.name.split(".")[:2]
                ds_slugs[(cls, src[len("fsd50k-"):])] = g
unmapped = []
for rev, base in (("fsd50k-dev/revision.csv", "fsd50k-dev"), ("fsd50k-eval/revision.csv", "fsd50k-eval")):
    for r in csv.DictReader((data / rev).open(encoding="utf-8")):
        if r["decision"] != "MANTENER":
            continue
        cls = r["clase_propuesta"]
        slug = re.sub(r"[^a-z0-9]+", "-", r["autor"].lower().split("@")[0]).strip("-")
        group = ds_slugs.get((cls, slug))
        files = list((data / base / cls).glob(f"{r['id']}*.wav"))
        if group is None or not files:
            unmapped.append((cls, r["id"], r["autor"]))
            continue
        queries.append((f"fsd-{group}", f"{r['id']} ({slug})", cls, load(files[0])))
for p in sorted((data / "referencia" / "alarmas").glob("*.wav")):
    queries.append(("referencia", p.stem, "", load(p)))
print("consultas por grupo:", {g: sum(1 for q in queries if q[0] == g) for g in ("fsd-train", "fsd-test", "referencia")},
      "| sin ubicar:", unmapped, flush=True)

segs, meta = [], []
for qi, (group, name, cls, x) in enumerate(queries):
    f = features(x)
    if len(f) < 50:
        continue
    length = min(SEG, len(f))
    starts = sorted(set(list(range(0, len(f) - length + 1, STEP)) + [len(f) - length]))
    loud = [float(np.sqrt(np.mean(x[s * HOP:(s + length) * HOP] ** 2))) for s in starts]
    for s, level in zip(starts, loud):
        if length < SEG or level < 0.15 * max(loud) or level < 1e-4:
            continue
        v = f[s:s + length].ravel()
        v = v - v.mean()
        segs.append(v / (np.linalg.norm(v) + 1e-9))
        meta.append((qi, s))
Q = np.stack(segs).astype("float32")
print(f"tramos de consulta: {len(Q)}", flush=True)


def allowed(group, split):
    if group == "fsd-test":
        return split == "train"
    if group == "fsd-train":
        return split == "test"
    return True


best = defaultdict(lambda: (-1.0, 0))      # (tramo, fuente) -> (puntaje, cuadro)
D = SEG * BANDS
for si, s in enumerate(streams):
    f = s["feat"]
    n = len(f) - SEG + 1
    if n <= 0:
        continue
    idx = np.array([i for i, (qi, _) in enumerate(meta) if allowed(queries[qi][0], s["split"])])
    if not len(idx):
        continue
    for a in range(0, n, CHUNK):
        b = min(n, a + CHUNK)
        block = f[a:b + SEG - 1]
        W = np.lib.stride_tricks.sliding_window_view(block, SEG, axis=0).transpose(0, 2, 1).reshape(b - a, D)
        W = W - W.mean(axis=1, keepdims=True)
        W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9
        S = W @ Q[idx].T
        arg = S.argmax(axis=0)
        for j, i in enumerate(idx):
            score = float(S[arg[j], j])
            if score > best[(int(i), si)][0]:
                best[(int(i), si)] = (score, a + int(arg[j]))
    print(".", end="", flush=True)
print()


def wave_ncc(q, hay):
    q = q - q.mean()
    n = len(hay) - len(q) + 1
    if n <= 0:
        return 0.0
    size = 1 << int(np.ceil(np.log2(len(hay) + len(q))))
    cc = np.fft.irfft(np.fft.rfft(hay, size) * np.conj(np.fft.rfft(q, size)), size)[:n]
    c1 = np.concatenate([[0.0], np.cumsum(hay, dtype="float64")])
    c2 = np.concatenate([[0.0], np.cumsum(hay.astype("float64") ** 2)])
    L = len(q)
    energy = np.clip((c2[L:] - c2[:-L]) - (c1[L:] - c1[:-L]) ** 2 / L, 1e-12, None)
    return float(np.max(np.abs(cc) / (np.sqrt(energy) * np.linalg.norm(q) + 1e-12)))


pairs = {}     # (consulta, fuente) -> resumen
for (i, si), (score, frame) in best.items():
    if score < CAND:
        continue
    qi, qs = meta[i]
    s = streams[si]
    q = queries[qi][3][qs * HOP:qs * HOP + SEG * HOP]
    lo = max(0, frame * HOP - 1600)
    ncc = wave_ncc(q, s["audio"][lo:frame * HOP + len(q) + 1600])
    e = pairs.setdefault((qi, si), {"feat": 0.0, "wave": 0.0, "n": 0, "strong": 0, "t_q": 0.0, "clip": 0})
    e["n"] += 1
    e["feat"] = max(e["feat"], score)
    if ncc >= 0.6:
        e["strong"] += 1
    if ncc > e["wave"]:
        k = min(len(s["nums"]) - 1, (frame * HOP) // RATE)
        e.update(wave=ncc, t_q=qs * HOP / RATE, clip=s["nums"][k], where=s["where"][k])
total = defaultdict(int)
for qi, qs in meta:
    total[qi] += 1
rows = []
for (qi, si), e in pairs.items():
    group, name, cls, _ = queries[qi]
    s = streams[si]
    rows.append({"grupo": group, "consulta": name, "clase": cls, "fuente_tesis": s["source"], "clase_tesis": s["cls"],
                 "grupo_tesis": s["split"], "onda_max": round(e["wave"], 3), "espectro_max": round(e["feat"], 3),
                 "tramos_onda_06": e["strong"], "tramos_consulta": total[qi], "segundo_consulta": round(e["t_q"], 1),
                 "clip_tesis": e["clip"], "carpeta_clip": e.get("where", "")})
rows.sort(key=lambda r: (-r["onda_max"], -r["espectro_max"]))
if rows:
    with report.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
print(f"pares candidatos (espectro >= {CAND}): {len(rows)}")
for lo, hi in ((0.9, 1.01), (0.75, 0.9), (0.6, 0.75), (0.4, 0.6), (0.0, 0.4)):
    print(f"  onda {lo:.2f}-{hi:.2f}: {sum(1 for r in rows if lo <= r['onda_max'] < hi)}")
for r in rows[:60]:
    if r["onda_max"] < 0.5:
        break
    print(f"{r['grupo']:10s} {r['consulta'][:48]:48s} ~ {r['fuente_tesis']:24s} [{r['grupo_tesis']}] onda {r['onda_max']:.3f} "
          f"espectro {r['espectro_max']:.3f} tramos {r['tramos_onda_06']}/{r['tramos_consulta']}")
print("referencia: mejor par por alarma")
for name in sorted({q[1] for q in queries if q[0] == "referencia"}):
    mine = [r for r in rows if r["grupo"] == "referencia" and r["consulta"] == name]
    if mine:
        r = max(mine, key=lambda r: (r["onda_max"], r["espectro_max"]))
        print(f"  {name[:60]:60s} onda {r['onda_max']:.3f} espectro {r['espectro_max']:.3f} ~ {r['fuente_tesis']} [{r['grupo_tesis']}]")
    else:
        print(f"  {name[:60]:60s} sin candidatos")
