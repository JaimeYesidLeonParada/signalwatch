#!/usr/bin/env python3
"""Arma un WAV de reproduccion para una sesion de grabacion con el reloj a partir de una lista de clips.

A diferencia de make_playback.py (que usa los clips de 1 s del dataset), aqui se reproducen los audios
originales enteros (por ejemplo, los de FSD50K descargados para el experimento 5).

    python audio-lab/tools/make_playback_list.py <lista.txt> <salida sin extension> [--pasadas-db 0,-8] [--seed 5]

lista.txt: una ruta de WAV por linea (mono, 16 bits, todos a la misma frecuencia).
Cada clip se lleva a un volumen parecido (rms -20 dBFS, sin pasar de -1 dBFS de pico), se barajan y se
separan con 1 s de silencio; 5 s de silencio al inicio. --pasadas-db repite la lista entera con esa
ganancia extra en cada pasada (otro orden en cada una), para grabar el mismo material a dos niveles
sin tocar el volumen del parlante.
Salida: <salida>.wav y <salida>.txt con el segundo en que empieza cada clip. Solo usa la libreria estandar.
"""
import argparse
import array
import math
import random
import sys
import wave
from pathlib import Path

LEAD_S = 5
GAP_S = 1
TARGET_RMS_DB = -20.0
PEAK_MAX_DB = -1.0


def read(path):
    with wave.open(str(path), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            sys.exit(f"{path}: debe ser mono de 16 bits")
        rate = w.getframerate()
        data = array.array("h", w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        data.byteswap()
    return rate, data


def gain_for(data, extra_db):
    if not data:
        return 0.0
    rms = math.sqrt(sum(s * s for s in data) / len(data)) or 1.0
    peak = max(abs(s) for s in data) or 1
    g = 10 ** (TARGET_RMS_DB / 20) * 32767 / rms
    g = min(g, 10 ** (PEAK_MAX_DB / 20) * 32767 / peak)  # sin saturar
    return g * 10 ** (extra_db / 20)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lista")
    ap.add_argument("salida")
    ap.add_argument("--pasadas-db", default="0", help="ganancia extra de cada pasada, separada por comas")
    ap.add_argument("--seed", type=int, default=5)
    a = ap.parse_args()

    paths = [Path(l.strip()) for l in open(a.lista, encoding="utf-8") if l.strip()]
    clips, rate = [], None
    for p in paths:
        r, d = read(p)
        if rate is None:
            rate = r
        elif r != rate:
            sys.exit(f"{p}: {r} Hz, se esperaba {rate} Hz")
        clips.append((p, d))

    rng = random.Random(a.seed)
    out = array.array("h", [0] * (LEAD_S * rate))
    lines = []
    for n, extra in enumerate(float(x) for x in a.pasadas_db.split(",")):
        order = clips[:]
        rng.shuffle(order)
        for p, d in order:
            g = gain_for(d, extra)
            lines.append(f"{len(out) / rate:8.1f} s  pasada {n + 1} ({extra:+.0f} dB)  {p.name}  {len(d) / rate:.1f} s")
            out.extend(max(-32768, min(32767, int(round(s * g)))) for s in d)
            out.extend([0] * (GAP_S * rate))

    dst = Path(a.salida)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if sys.byteorder == "big":
        out.byteswap()
    with wave.open(str(dst.with_suffix(".wav")), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(out.tobytes())
    header = (f"{dst.name}: {len(clips)} clips, pasadas {a.pasadas_db} dB, seed {a.seed}, "
              f"{len(out) / rate / 60:.1f} min; segundo de inicio de cada clip")
    dst.with_suffix(".txt").write_text(header + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(header)


if __name__ == "__main__":
    main()
