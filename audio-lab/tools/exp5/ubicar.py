"""Ubica cada ventana grabada dentro del WAV reproducido: un unico desfase para toda la sesion,
el que mas correlaciona las envolventes (RMS cada 50 ms) de todas las ventanas a la vez."""
import array, math, re, sys, wave
from pathlib import Path

data, session, wanted = Path(sys.argv[1]), sys.argv[2], [int(x) for x in sys.argv[3:]]
HOP = 800  # 50 ms


def samples(p):
    with wave.open(str(p), "rb") as w:
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
    return a


def env(a):
    return [math.log(30 + math.sqrt(sum(v * v for v in a[i:i + HOP]) / HOP)) for i in range(0, len(a) - HOP + 1, HOP)]


def unit(v):
    m = sum(v) / len(v)
    d = [x - m for x in v]
    n = math.sqrt(sum(x * x for x in d)) or 1.0
    return [x / n for x in d]


stamps, ts = {}, None
for line in (data / f"sesion-{session}.log").read_text(errors="replace").splitlines():
    m = re.search(r"\((\d+)\) audio_diag: ventana", line)
    if m:
        ts = int(m[1]) / 1000
    m = re.search(r"AD:BEGIN (\d+)", line)
    if m and ts is not None:
        stamps[int(m[1])] = ts
        ts = None

play = env(samples(data / "reproduccion" / f"{session}.wav"))
wins = []
for p in (data / f"sesion-{session}-wav").glob("*.wav"):
    wid = int(p.name.split("-")[1])
    if wid in stamps:
        wins.append((wid, stamps[wid], unit(env(samples(p)))))
wins.sort()
cache = {}


def seg(i):
    if i not in cache:
        cache[i] = unit(play[i:i + 20])
    return cache[i]


def corr(e, i):
    if i < 0 or i + 20 > len(play):
        return 0.0
    return sum(x * y for x, y in zip(e, seg(i)))


t0 = wins[0][1]
best = None
for k in range(int(-len(play) * 0.05), 4801):  # desfase: posicion = (ts - t0) + k * 0.05
    k_s = k * 0.05
    if not -400 <= k_s <= 240:
        continue
    score = sum(corr(e, round((t - t0 + k_s) * 20)) for _, t, e in wins) / len(wins)
    if best is None or score > best[0]:
        second = best
        best = (score, k_s)
score, off = best
print(f"{session}: desfase {off:.2f} s, correlacion media {score:.2f}")

tandas = []
for line in (data / "reproduccion" / f"{session}.txt").read_text(encoding="utf-8").splitlines()[1:]:
    parts = line.split()
    tandas.append((float(parts[0]), parts[2], parts[3], parts[5]))
for wid, t, e in wins:
    if wid in wanted:
        start = round((t - t0 + off) * 20)
        score_i, i = max((corr(e, j), j) for j in range(start - 6, start + 7))
        sec = i / 20
        tanda = [x for x in tandas if x[0] <= sec + 0.5]
        if tanda:
            tsec, src, first, last = tanda[-1]
            n = int(re.search(r"\.(\d+)\.wav", first)[1]) + int(sec - tsec)
            print(f"ventana {wid}: segundo {sec:.2f} (corr {score_i:.2f}) -> {src} aprox clip {n:04d} (tanda {first} .. {last})")
        else:
            print(f"ventana {wid}: segundo {sec:.2f} antes de la primera tanda")
