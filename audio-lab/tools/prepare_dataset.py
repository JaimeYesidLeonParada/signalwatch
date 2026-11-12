#!/usr/bin/env python3
"""Prepara audio para Edge Impulse siguiendo audio-lab/docs/etiquetado-de-audio.md.

Toma una grabacion (un WAV) o una carpeta de WAV y la corta en clips de 1 s, mono, 16 kHz,
16 bits, sin solaparse, con el nombre que Edge Impulse espera: <clase>.<fuente>.<numero>.wav

    python audio-lab/tools/prepare_dataset.py ORIGEN --label CLASE --source FUENTE [opciones]

Ejemplos:
    # una grabacion de internet, para entrenar, con copias atenuadas 20 dB (el reloj oye mas bajo)
    python audio-lab/tools/prepare_dataset.py fire-1.wav --label fire --source p2r-internet-01 --attenuate-db 20

    # una sesion pura de videos grabada con el reloj (carpeta de WAV), reservada para la prueba
    python audio-lab/tools/prepare_dataset.py salida-videos --label speech --source reloj-videos-01 --split test

Clases: ambulance, baby-crying, fire, speech, noise (y "dudosos", que se guarda aparte y no se sube).

La FUENTE identifica la grabacion continua de la que salen los clips (un video, una sesion, un
archivo original). Todos los clips de una fuente van al mismo grupo (--split train o test), para
que nunca haya trozos de la misma grabacion en entrenamiento y en prueba.

Resultado (por defecto en audio-lab/data/dataset, que no se sube a git):
    train/<clase>.<fuente>.0001.wav      (o test/...)
    train/<clase>.<fuente>.0001-a20.wav  (copia atenuada, si se pidio)
    dudosos/...                          (clase "dudosos")

Solo usa la libreria estandar. Lee WAV de 16 bits (si el original es mp3, m4a u otro formato,
convierte antes a WAV de 16 bits). Cualquier frecuencia de muestreo y 1 o mas canales.
"""
import argparse
import array
import re
import sys
import wave
from pathlib import Path

CLASSES = ("ambulance", "baby-crying", "fire", "speech", "noise")
UNSURE = "dudosos"
TARGET_RATE = 16000
CLIP_SECONDS = 1
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "data" / "dataset"
SOURCE_RE = re.compile(r"^[a-z0-9-]+$")   # sin puntos: Edge Impulse toma la etiqueta antes del primero


def read_wav(path):
    """Devuelve (muestras int16 de todos los canales entrelazadas, canales, frecuencia)."""
    try:
        w = wave.open(str(path), "rb")
    except wave.Error as e:
        raise SystemExit(f"{path}: no se puede leer como WAV PCM ({e}). Convierte a WAV de 16 bits.")
    with w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: es de {8 * w.getsampwidth()} bits; hace falta WAV de 16 bits.")
        channels, rate = w.getnchannels(), w.getframerate()
        data = array.array("h")
        data.frombytes(w.readframes(w.getnframes()))
    if sys.byteorder == "big":
        data.byteswap()
    return data, channels, rate


def clip_to_target(samples, channels, rate, k):
    """Clip numero k (1 s del original) como lista de enteros mono a 16 kHz.

    Mezcla los canales y baja la frecuencia promediando el area de cada muestra nueva sobre las
    originales que cubre, lo que ademas filtra lo que quedaria por encima de 8 kHz.
    """
    start = k * rate * channels
    seg = samples[start:start + rate * channels]
    if channels == 1:
        mono = list(seg)
    else:
        mono = [sum(seg[i:i + channels]) / channels for i in range(0, len(seg), channels)]
    if rate == TARGET_RATE:
        return [int(round(v)) for v in mono]

    cum = [0.0]
    total = 0.0
    for v in mono:
        total += v
        cum.append(total)
    n = len(mono)

    def area_until(x):   # integral de la senal desde 0 hasta x (x en muestras originales)
        i = int(x)
        if i >= n:
            return cum[n]
        return cum[i] + (x - i) * mono[i]

    ratio = rate / TARGET_RATE
    out = []
    for j in range(TARGET_RATE):
        a, b = j * ratio, (j + 1) * ratio
        out.append(int(round((area_until(b) - area_until(a)) / (b - a))))
    return out


def rms(values):
    return (sum(v * v for v in values) / len(values)) ** 0.5 if values else 0.0


def write_clip(path, values):
    clipped = [max(-32768, min(32767, v)) for v in values]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TARGET_RATE)
        data = array.array("h", clipped)
        if sys.byteorder == "big":
            data.byteswap()
        w.writeframes(data.tobytes())


def main():
    p = argparse.ArgumentParser(description="Corta audio en clips de 1 s para Edge Impulse.")
    p.add_argument("origen", type=Path, help="un WAV o una carpeta con WAV (una sola fuente)")
    p.add_argument("--label", required=True, choices=CLASSES + (UNSURE,), help="clase del audio")
    p.add_argument("--source", required=True, help="nombre de la grabacion o sesion (a-z, 0-9, guiones)")
    p.add_argument("--split", choices=("train", "test"), default="train", help="grupo (por defecto train)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT,
                   help="carpeta de salida (por defecto audio-lab/data/dataset)")
    p.add_argument("--attenuate-db", type=float, default=0.0,
                   help="ademas guarda copias atenuadas estos dB (por ejemplo 20)")
    p.add_argument("--min-rms", type=float, default=40.0,
                   help="clips con menos nivel eficaz se descartan por silenciosos (por defecto 40)")
    p.add_argument("--keep-silence", action="store_true",
                   help="no descartar clips silenciosos (para la clase noise: silencio y ruido de cuarto)")
    args = p.parse_args()

    if not SOURCE_RE.match(args.source):
        raise SystemExit("--source solo admite minusculas, numeros y guiones (sin puntos ni espacios).")
    if args.origen.is_dir():
        files = sorted(f for f in args.origen.iterdir() if f.suffix.lower() == ".wav" and f.is_file())
    elif args.origen.is_file():
        files = [args.origen]
    else:
        raise SystemExit(f"No existe: {args.origen}")
    if not files:
        raise SystemExit(f"No hay archivos WAV en {args.origen}")

    folder = args.out / (UNSURE if args.label == UNSURE else args.split)
    folder.mkdir(parents=True, exist_ok=True)
    prefix = f"{args.label}.{args.source}."
    if any(folder.glob(prefix + "*")):
        raise SystemExit(f"Ya hay archivos {prefix}* en {folder}. Usa otro --source o borra los anteriores.")

    gain = 10 ** (-args.attenuate_db / 20) if args.attenuate_db > 0 else None
    suffix = f"-a{args.attenuate_db:g}"
    leftover_s = 0.0
    number = written = silent = 0
    for f in files:
        samples, channels, rate = read_wav(f)
        clips = len(samples) // channels // rate // CLIP_SECONDS
        leftover_s += (len(samples) // channels - clips * rate) / rate
        for k in range(clips):
            values = clip_to_target(samples, channels, rate, k)
            if not args.keep_silence and rms(values) < args.min_rms:
                silent += 1
                continue
            number += 1
            write_clip(folder / f"{prefix}{number:04d}.wav", values)
            written += 1
            if gain is not None:
                write_clip(folder / f"{prefix}{number:04d}{suffix}.wav", [int(round(v * gain)) for v in values])
                written += 1
        if len(files) <= 5:   # con muchas carpetas/archivos solo se muestra el resumen final
            print(f"{f.name}: {clips} clip(s) de 1 s ({rate} Hz, {channels} canal(es))")

    print()
    print(f"{number} clip(s) guardados en {folder} ({written} archivos"
          + (f", con copias atenuadas {args.attenuate_db:g} dB" if gain is not None else "") + ").")
    if silent:
        print(f"{silent} clip(s) descartados por silenciosos (nivel eficaz < {args.min_rms:g}).")
    if leftover_s:
        print(f"{leftover_s:.1f} s sobrantes al final de los originales (menos de 1 s por archivo), descartados.")
    if args.label == UNSURE:
        print("Son 'dudosos': no se suben a Edge Impulse hasta decidir su clase.")
    else:
        print(f"Sube la carpeta {folder} a Edge Impulse como {'Training' if args.split == 'train' else 'Testing'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
