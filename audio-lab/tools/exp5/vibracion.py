"""Estima, con las marcas de tiempo del log, que ventanas volcadas se grabaron con el motor vibrando."""
import json, re, sys
from collections import deque
from pathlib import Path

data, out = Path(sys.argv[1]), Path(sys.argv[2])
# Tiempo de motor por clase: desde que empieza hasta que termina el morse (A .-  B -...  F ..-.)
DUR = {"ambulance": 0.75, "baby-crying": 1.35, "fire": 1.35}
result = {}
for log in sorted(data.glob("sesion-*.log")):
    done, current, windows, motor = deque(), None, {}, []
    busy_until, pending = 0.0, None
    for line in log.read_text(errors="replace").splitlines():
        if line.startswith("AD:"):
            m = re.match(r"AD:BEGIN (\d+)", line)
            if m and pending is not None:
                windows[int(m[1])] = pending
                pending = None
            continue
        m = re.search(r"\((\d+)\) (\w+): (.*)", line)
        if not m:
            continue
        t, tag, msg = int(m[1]) / 1000, m[2], m[3]
        if tag == "ai_module" and "completo" in msg:
            done.append(t)
        elif tag == "edge_ai" and msg.startswith("Predicciones"):
            current = done.popleft() if done else None
        elif tag == "audio_diag" and msg.startswith("ventana"):
            pending = current
        elif tag == "alert_dispatcher":
            a = re.search(r"(\S+) -> nivel post-procesado: (MEDIUM|HIGH)", msg)
            if a and a[1] in DUR and t >= busy_until:
                motor.append((t, t + DUR[a[1]]))
                busy_until = t + DUR[a[1]]
    if not windows:
        continue
    hit = {}
    for wid, end in windows.items():
        if end is None:
            continue
        a = end - 1.0
        hit[wid] = round(sum(max(0.0, min(end, f) - max(a, s)) for s, f in motor), 2)
    name = log.stem.replace("sesion-", "")
    result[name] = hit
    n = sum(1 for v in hit.values() if v >= 0.1)
    heavy = sum(1 for v in hit.values() if v >= 0.4)
    print(f"{name:12s} ventanas {len(hit):4d}  arranques del motor {len(motor):4d}  con motor>=0.1s {n:4d} ({100*n//max(1,len(hit))} %)  >=0.4s {heavy}")
out.write_text(json.dumps(result))
