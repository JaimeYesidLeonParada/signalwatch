#!/usr/bin/env python3
"""Arma la sesion de referencia: UN solo WAV con el audio de prueba, siempre identico.

La idea es medir cada modelo con exactamente los mismos sonidos: se reproduce este WAV por el
parlante del PC (mismo volumen, misma distancia al reloj) mientras capture_serial.py guarda el log,
y despues analyze_session.py cuenta las alertas. Los audios de la referencia NO se usan para entrenar.

    python audio-lab/tools/make_reference.py audio-lab/data/referencia/referencia.txt

El archivo de lista (texto) tiene una linea por trozo, con columnas separadas por "|":

    bloque | archivo | inicio_s | duracion_s | ganancia_db

    voces    | videos/entrevista-1.mp4 | 60 | 300 |
    musica   | musica/salsa-1.mp3      |    | 180 |
    ambulancia-bajo | sirenas/amb-7.wav | 0 | 30 | -20

- bloque: nombre libre para agrupar (voces, musica, ruidos, ambulancia-bajo...). Sin "|" ni comas.
- archivo: ruta relativa a la carpeta de la lista (o absoluta). Cualquier formato que lea ffmpeg.
- inicio_s y duracion_s son opcionales (vacios = desde el principio / hasta el final).
- ganancia_db es opcional (por ejemplo -20 para una version baja de una alarma).
- Las lineas vacias y las que empiezan con # se ignoran.

Entre trozos se deja 1 s de silencio. Salida (junto a la lista): referencia.wav (16 kHz, mono,
16 bits) y referencia-tabla.csv con el minuto en que empieza cada trozo y la huella sha256 del WAV.
Si referencia.wav ya existe NO se sobrescribe (una referencia no debe cambiar), salvo con --force.

Necesita ffmpeg en el PATH (o --ffmpeg RUTA). Aparte de eso solo usa la libreria estandar.
"""
import argparse
import array
import hashlib
import subprocess
import sys
import wave
from pathlib import Path

RATE = 16000
GAP_SECONDS = 1.0


def parse_list(path):
    items = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cols = [c.strip() for c in line.split("|")]
        cols += [""] * (5 - len(cols))
        block, file, start, dur, gain = cols[:5]
        if not block or not file:
            raise SystemExit(f"{path.name}, linea {number}: faltan el bloque o el archivo.")
        try:
            items.append({
                "block": block,
                "file": Path(file) if Path(file).is_absolute() else path.parent / file,
                "start": float(start) if start else 0.0,
                "dur": float(dur) if dur else None,
                "gain": float(gain) if gain else 0.0,
            })
        except ValueError:
            raise SystemExit(f"{path.name}, linea {number}: inicio, duracion y ganancia deben ser numeros.")
    if not items:
        raise SystemExit(f"{path.name} no tiene ningun trozo.")
    return items


def decode(item, ffmpeg):
    """Audio del trozo como array de int16 mono a 16 kHz, ya con la ganancia aplicada."""
    if not item["file"].is_file():
        raise SystemExit(f"No existe: {item['file']}")
    cmd = [ffmpeg, "-v", "error", "-nostdin"]
    if item["start"]:
        cmd += ["-ss", str(item["start"])]
    cmd += ["-i", str(item["file"])]
    if item["dur"]:
        cmd += ["-t", str(item["dur"])]
    cmd += ["-vn", "-ac", "1", "-ar", str(RATE)]
    if item["gain"]:
        cmd += ["-af", f"volume={item['gain']}dB"]
    cmd += ["-f", "s16le", "-"]
    try:
        res = subprocess.run(cmd, capture_output=True)
    except FileNotFoundError:
        raise SystemExit("No encuentro ffmpeg. Ponlo en el PATH o usa --ffmpeg RUTA.")
    if res.returncode != 0:
        raise SystemExit(f"ffmpeg fallo con {item['file'].name}: {res.stderr.decode(errors='replace')}")
    data = array.array("h")
    data.frombytes(res.stdout[: len(res.stdout) // 2 * 2])
    if sys.byteorder == "big":
        data.byteswap()
    if not data:
        raise SystemExit(f"{item['file'].name}: no salio audio (revisa inicio_s y duracion_s).")
    return data


def main():
    p = argparse.ArgumentParser(description="Une los trozos de la lista en un solo WAV de referencia.")
    p.add_argument("lista", type=Path, help="archivo de texto con los trozos")
    p.add_argument("--out", type=Path, help="WAV de salida (por defecto referencia.wav junto a la lista)")
    p.add_argument("--ffmpeg", default="ffmpeg", help="ruta de ffmpeg (por defecto el del PATH)")
    p.add_argument("--force", action="store_true", help="sobrescribir una referencia que ya existe")
    args = p.parse_args()

    out_wav = args.out or args.lista.parent / "referencia.wav"
    out_csv = out_wav.with_name(out_wav.stem + "-tabla.csv")
    if out_wav.exists() and not args.force:
        raise SystemExit(f"{out_wav} ya existe. Una referencia no debe cambiar: usa --force solo si "
                         "de verdad quieres rehacerla (y entonces hay que volver a medir la linea base).")

    items = parse_list(args.lista)
    gap = array.array("h", [0] * int(RATE * GAP_SECONDS))
    audio = array.array("h")
    rows = []
    print(f"{'inicio':>8} {'fin':>8}  {'rms':>5} {'pico':>6}  bloque / archivo")
    for item in items:
        data = decode(item, args.ffmpeg)
        start_s = len(audio) / RATE
        audio.extend(data)
        end_s = len(audio) / RATE
        rms = (sum(v * v for v in data) / len(data)) ** 0.5
        peak = max(max(data), -min(data))
        rows.append((item, start_s, end_s, rms, peak))
        warn = "  <-- satura" if peak >= 32767 else ""
        print(f"{start_s / 60:7.1f}m {end_s / 60:7.1f}m  {rms:5.0f} {peak:6d}  "
              f"{item['block']} / {item['file'].name}{warn}")
        audio.extend(gap)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array("h", audio)
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    sha = hashlib.sha256(out_wav.read_bytes()).hexdigest()

    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        f.write(f"# sha256 {sha}\n")
        f.write("bloque,archivo,inicio_s,fin_s,gain_db,rms,pico\n")
        for item, s, e, rms, peak in rows:
            f.write(f"{item['block']},{item['file'].name},{s:.1f},{e:.1f},{item['gain']:g},{rms:.0f},{peak}\n")

    print()
    print(f"{out_wav}  ({len(audio) / RATE / 60:.1f} min, sha256 {sha[:12]}...)")
    print(f"{out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
