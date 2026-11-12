#!/usr/bin/env python3
"""Baja unas filas de un dataset de voz de Hugging Face (por streaming) y las guarda como WAV.

    audio-lab/data/.venv/Scripts/python.exe audio-lab/tools/fetch_hf_speech.py \
        --dataset MLCommons/peoples_speech --config microset --split train --max-clips 50

Guarda en audio-lab/data/hf/<dataset>-<config>/ :
    <id>.wav          mono, 16 bits, a la frecuencia original del dataset (16 kHz en People's Speech)
    indice.csv        id, duracion_s, licencia (si el dataset la da) y texto
No baja el dataset completo: lee solo las filas necesarias. Los datos no van a git.
Necesita las librerias datasets y soundfile (se instalan en audio-lab/data/.venv).
"""
import argparse
import csv
import io
import re
import sys
from pathlib import Path

import soundfile as sf
from datasets import Audio, load_dataset

MIN_PEAK = 300   # de 32768: menos que esto es un clip mudo o danado
OUT_ROOT = Path(__file__).resolve().parent.parent / "data" / "hf"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--split", default="train")
    p.add_argument("--max-clips", type=int, default=50, help="maximo de clips a guardar")
    p.add_argument("--max-per-recording", type=int, default=0,
                   help="maximo de clips por grabacion original (0 = sin limite)")
    p.add_argument("--scan", type=int, default=0, help="maximo de filas a leer (por defecto 20 x max-clips)")
    p.add_argument("--shuffle", action="store_true", help="mezclar el orden para tomar grabaciones distintas")
    args = p.parse_args()

    out = OUT_ROOT / f"{args.dataset.replace('/', '_')}-{args.config}"
    out.mkdir(parents=True, exist_ok=True)

    ds = load_dataset(args.dataset, args.config, split=args.split, streaming=True)
    ds = ds.cast_column("audio", Audio(decode=False))   # bytes crudos; los leemos con soundfile

    if args.shuffle:
        ds = ds.shuffle(seed=0, buffer_size=2000)
    scan = args.scan or 20 * args.max_clips
    per_rec = {}
    rows, total_s, total_bytes = [], 0.0, 0
    for i, ex in enumerate(ds):
        if i >= scan or len(rows) >= args.max_clips:
            break
        # id = "<grabacion>_mp3_00012_flac": la grabacion es lo que va antes del numero de trozo
        rec = re.sub(r"_\d+_flac$", "", str(ex.get("id", "")))
        if args.max_per_recording and per_rec.get(rec, 0) >= args.max_per_recording:
            continue
        per_rec[rec] = per_rec.get(rec, 0) + 1
        raw = ex["audio"]["bytes"]
        # Se lee siempre como decimal (-1..1), sea el original entero o decimal (FLEURS es decimal),
        # y se pasa a enteros de 16 bits. Leer directo como int16 deja en cero los originales decimales.
        data, rate = sf.read(io.BytesIO(raw), dtype="float32")
        if data.ndim > 1:
            data = data[:, 0]
        # Algunos originales de FLEURS guardan valores de -32768..32767 dentro de un archivo decimal:
        # si el maximo pasa de 1.5 ya estan en escala de 16 bits y no se multiplican.
        scale = 1.0 if float(abs(data).max()) > 1.5 else 32767.0
        data = (data * scale).clip(-32768, 32767).astype("int16")
        # FLEURS trae algunos clips casi mudos (defecto del dataset, ~1 LSB): se omiten
        if int(abs(data).max()) < MIN_PEAK:
            continue
        name = re.sub(r"[^a-zA-Z0-9_-]", "_", str(ex.get("id", f"clip{i}")))[:80]
        if (out / f"{name}.wav").exists():   # ids repetidos en el dataset
            name += f"_{i}"
        sf.write(out / f"{name}.wav", data, rate, subtype="PCM_16")
        dur = len(data) / rate
        total_s += dur
        total_bytes += len(raw)
        rows.append((name, f"{dur:.2f}", rate, str(ex.get("text", "")).replace("\n", " ")))

    with open(out / "indice.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "duracion_s", "frecuencia", "texto"])
        w.writerows(rows)

    print(f"{len(per_rec)} grabaciones distintas.")
    print(f"{len(rows)} clip(s), {total_s / 60:.1f} min, {total_bytes / 1e6:.1f} MB descargados -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
