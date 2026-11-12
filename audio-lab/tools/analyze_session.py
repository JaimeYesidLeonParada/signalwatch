#!/usr/bin/env python3
"""Resume una sesion de prueba del reloj a partir de su log (el de capture_serial.py).

Sirve para comparar modelos con la misma sesion (por ejemplo, la misma hora de videos antes y
despues de reentrenar): cuantas ventanas clasifico el modelo como cada clase, cuantas llegaron a
una alerta (nivel medio o alto) y cuantas alertas hubo por minuto.

    python audio-lab/tools/analyze_session.py audio-lab/data/musica.log

Lee dos tipos de linea que escribe el firmware:
    audio_diag: ventana: pico=2855 rms=406 saturadas=0 (0%) -> noise 0.79
    alert_dispatcher:     baby-crying -> nivel post-procesado: HIGH
Solo usa la libreria estandar.
"""
import collections
import re
import sys
from pathlib import Path

WINDOW = re.compile(r"^I \((\d+)\) audio_diag: ventana: pico=(\d+) rms=(\d+) saturadas=(\d+) \((\d+)%\) -> (\S+) ([\d.]+)")
LEVEL = re.compile(r"alert_dispatcher:\s+(\S+) -> nivel post-procesado: (\w+)")
ALERT_LEVELS = ("MEDIUM", "HIGH")
# Clases que son alertas (las de alert_catalog.c). speech y noise tambien reciben un nivel en el
# log, pero no avisan al usuario, asi que no se cuentan.
ALERT_CLASSES = ("ambulance", "baby-crying", "fire")


def quantile(sorted_values, q):
    return sorted_values[int(q * (len(sorted_values) - 1))]


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    lines = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()

    times, labels = [], collections.Counter()
    conf = collections.defaultdict(list)
    peaks, clipped = [], 0
    for line in lines:
        m = WINDOW.match(line)
        if m:
            t, peak, _rms, clip, _pct, label, c = m.groups()
            times.append(int(t))
            labels[label] += 1
            conf[label].append(float(c))
            peaks.append(int(peak))
            clipped += int(clip) > 0
    if not times:
        print("No hay lineas 'audio_diag: ventana' en el log. ¿El firmware tiene audio_diag y el log es completo?")
        return 1

    levels = collections.defaultdict(collections.Counter)
    for line in lines:
        m = LEVEL.search(line)
        if m:
            levels[m.group(1)][m.group(2)] += 1

    minutes = (times[-1] - times[0]) / 60000 or 1e-9
    total = len(times)
    print(f"Ventanas: {total} en {minutes:.1f} min ({total / minutes:.1f} por minuto). "
          f"Con saturacion: {clipped}. Pico mediano: {sorted(peaks)[len(peaks) // 2]}")
    print()
    print("Clasificacion del modelo (mejor clase de cada ventana):")
    for label, n in labels.most_common():
        v = sorted(conf[label])
        print(f"  {label:<14} {n:>5} ({100 * n / total:4.1f} %)  confianza mediana {quantile(v, .5):.2f}, "
              f"p90 {quantile(v, .9):.2f}")
    print()
    print("Alertas (nivel medio o alto tras el procesado de alert_module):")
    print(f"  {'clase':<14} {'ventanas':>8} {'% ventanas':>11} {'por minuto':>11}")
    for label in ALERT_CLASSES:
        n = sum(levels[label][lv] for lv in ALERT_LEVELS)
        print(f"  {label:<14} {n:>8} {100 * n / total:>10.1f}% {n / minutes:>11.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
