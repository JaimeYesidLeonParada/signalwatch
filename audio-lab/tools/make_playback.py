#!/usr/bin/env python3
"""Arma los WAV de reproduccion para las sesiones de grabacion con el reloj (ver data/PLAN-GRABACION.md).

Usa los clips de 1 s ya preparados en data/dataset (sin copias atenuadas) para que cada sesion de TRAIN
solo reproduzca fuentes de train (incluida la reserva del tope) y cada sesion de TEST solo fuentes de test.
Une tandas de TANDA clips consecutivos de la misma fuente (suena continuo) y las baraja.
Una tanda no se repite en ninguna sesion de la misma clase.

    python audio-lab/tools/make_playback.py [--out audio-lab/data/reproduccion] [--seed 3]

Salida por sesion: <sesion>.wav (16 kHz mono 16 bit, 5 s de silencio al inicio) y <sesion>.txt con la
lista de fuentes y el segundo en que empieza cada tanda.
"""
import argparse
import array
import random
import re
import sys
import wave
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
RATE = 16000
TANDA = 8
LEAD_S = 5

# nombre: (clase, grupo, minutos, [prefijos de fuente], solo_si_no_hay_mas)
# Prefijo "X*" = cualquier fuente que empiece por X. Las sesiones "r03" y "mezcla" usan lo que sobra.
SESSIONS = [
    ("bebe-r01", "baby-crying", "train", 14, ["tesis-bebes-1-hora", "tesis-baby-cry", "fsd50k-"]),
    ("bebe-r02", "baby-crying", "train", 14, ["tesis-bebes-1", "tesis-bebes-25-09", "tesis-bebes-1-hora"]),
    ("bebe-r03", "baby-crying", "train", 14, ["*"]),
    ("bebe-t01", "baby-crying", "test", 10, ["*"]),
    ("amb-r01", "ambulance", "train", 20, ["tesis-sirenas-compil-a", "fsd50k-"]),
    ("amb-r02", "ambulance", "train", 20, ["tesis-sirenas-compil-a", "fsd50k-"]),
    ("amb-r03", "ambulance", "train", 20, ["*"]),
    ("amb-t01", "ambulance", "test", 10, ["*"]),
    ("fuego-r01", "fire", "train", 20, ["tesis-fuego-", "tesis-alarmas-a"]),
    ("fuego-r02", "fire", "train", 20, ["tesis-fuego-", "tesis-alarmas-a"]),
    ("fuego-r03", "fire", "train", 20, ["*"]),
    ("fuego-t01", "fire", "test", 10, ["*"]),
    ("voz-t01", "speech", "test", 10, ["*"]),
]


def read_clip(path):
    with wave.open(str(path), "rb") as w:
        data = array.array("h")
        data.frombytes(w.readframes(w.getnframes()))
    return data


def collect(cls, group):
    """{fuente: [rutas ordenadas]} de la clase y el grupo (train incluye la reserva del tope)."""
    folders = [DATA / "dataset" / group]
    if group == "train":
        folders.append(DATA / "dataset" / "reserva" / "train")
    srcs = defaultdict(list)
    for folder in folders:
        for f in sorted(folder.glob(f"{cls}.*.wav")):
            if f.name.endswith("-a20.wav"):
                continue
            m = re.match(rf"{re.escape(cls)}\.([a-z0-9-]+)\.(\d+)\.wav$", f.name)
            if m:
                srcs[m.group(1)].append((int(m.group(2)), f))
    return {s: [p for _, p in sorted(v)] for s, v in srcs.items()}


def tandas(files):
    return [files[i:i + TANDA] for i in range(0, len(files), TANDA) if len(files[i:i + TANDA]) == TANDA]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DATA / "reproduccion")
    ap.add_argument("--seed", type=int, default=3)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(args.seed)

    pools = {}   # (clase, grupo) -> {fuente: [tandas disponibles]}
    for name, cls, group, minutes, prefixes in SESSIONS:
        key = (cls, group)
        if key not in pools:
            pools[key] = {s: rnd.sample(t, len(t)) for s, f in collect(cls, group).items() if (t := tandas(f))}
        pool = pools[key]
        want = minutes * 60 // TANDA
        chosen = []
        if prefixes == ["*"]:
            order = sorted(pool)
        else:
            order = [s for s in sorted(pool) if any(s.startswith(p) if p.endswith("-") else s == p for p in prefixes)]
        while len(chosen) < want and any(pool[s] for s in order):
            for s in order:       # reparte por turnos entre las fuentes para que haya variedad
                if pool[s] and len(chosen) < want:
                    chosen.append((s, pool[s].pop()))
        if len(chosen) < want:
            print(f"AVISO {name}: solo hay {len(chosen) * TANDA} s de {minutes * 60} s pedidos")
        rnd.shuffle(chosen)
        samples = array.array("h", [0] * (LEAD_S * RATE))
        lines = [f"{name}: clase {cls}, grupo {group}, fuentes y segundo de inicio de cada tanda de {TANDA} s"]
        for s, files in chosen:
            lines.append(f"{len(samples) / RATE:7.0f} s  {s}  {files[0].name} .. {files[-1].name}")
            for f in files:
                samples.extend(read_clip(f))
        with wave.open(str(args.out / f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(samples.tobytes())
        (args.out / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        used = defaultdict(int)
        for s, _ in chosen:
            used[s] += TANDA
        print(f"{name}: {len(samples) / RATE / 60:.1f} min, fuentes (s): {dict(sorted(used.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
