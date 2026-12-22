"""Tabla de la sesion de referencia a partir de la salida de sim_alerts.

Uso: python reference_report.py <sim.csv> --tabla referencia-tabla.csv

Igual que la linea base del LEEME de la referencia: alerta = ventana con nivel MEDIUM o HIGH en
una clase del catalogo. Cada ventana se asigna al tramo donde empieza (inicio_s <= t < fin_s del
CSV de la referencia; los silencios entre clips no cuentan).
- Bloques sin alarma (voces, musica, ruidos): alertas por minuto de cada clase (todas falsas).
- Tramos de alarma: ventanas, alertas de la clase correcta, segundos desde el inicio del tramo
  hasta el final de la primera ventana con alerta, y alertas de otras clases.
--nivel-min 3 cuenta solo HIGH (equivale a subir el umbral de vibrar de 0.6 a 0.7).
Solo usa la libreria estandar.
"""
import argparse
import csv
from collections import Counter, defaultdict

ALERT_CLASSES = ("ambulance", "baby-crying", "fire")
ALERT_MIN_LEVEL = 2  # MEDIUM
# Prefijo del tramo de alarma -> clase que deberia avisar.
ALARM_CLASS = {"bebe": "baby-crying", "ambulancia": "ambulance", "humo": "fire"}


def load_segments(path):
    segs = []
    with open(path, encoding="utf-8") as f:
        rows = [l for l in f if not l.startswith("#")]
    for r in csv.DictReader(rows):
        segs.append((float(r["inicio_s"]), float(r["fin_s"]), r["bloque"]))
    return segs


def expected_class(block):
    for prefix, cls in ALARM_CLASS.items():
        if block.startswith(prefix):
            return cls
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sim")
    ap.add_argument("--tabla", required=True)
    ap.add_argument("--nivel-min", type=int, default=ALERT_MIN_LEVEL,
                    help="nivel que hace vibrar: 2 MEDIUM (como el firmware), 3 HIGH")
    a = ap.parse_args()

    segs = load_segments(a.tabla)
    order, span, first_start = [], {}, {}
    for s, e, b in segs:
        if b not in span:
            order.append(b)
            span[b] = 0.0
            first_start[b] = s
        span[b] += e - s

    windows = Counter()
    alerts = defaultdict(Counter)
    first_alert = {}  # (tramo, clase) -> segundo en que termina la primera ventana con alerta
    with open(a.sim, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = int(r["inicio_ms"]) / 1000
            block = next((b for s, e, b in segs if s <= t < e), None)
            if block is None:
                continue
            windows[block] += 1
            for c in ALERT_CLASSES:
                if c in r and int(r[c]) >= a.nivel_min:
                    alerts[block][c] += 1
                    first_alert.setdefault((block, c), t + 1)

    print("Bloques sin alarma (alertas por minuto; todas son falsas):")
    print("| bloque | min | ventanas | ambulance/min | baby/min | fire/min |")
    print("|---|---|---|---|---|---|")
    tot_min, tot = 0.0, Counter()
    for b in order:
        if expected_class(b):
            continue
        m = span[b] / 60
        tot_min += m
        tot.update(alerts[b])
        print(f"| {b} | {m:.1f} | {windows[b]} | " +
              " | ".join(f"{alerts[b][c] / m:.2f}" for c in ALERT_CLASSES) + " |")
    print(f"Total sin alarmas ({tot_min:.1f} min): " +
          ", ".join(f"{c} {tot[c]} ({tot[c] / tot_min:.2f}/min)" for c in ALERT_CLASSES))

    print("\nTramos de alarma:")
    print("| tramo | ventanas | alertas correctas | primera alerta (s) | otras alertas |")
    print("|---|---|---|---|---|")
    for b in order:
        cls = expected_class(b)
        if not cls:
            continue
        others = ", ".join(f"{c} {n}" for c, n in alerts[b].items() if c != cls and n) or "-"
        first = first_alert.get((b, cls))
        delay = f"{first - first_start[b]:.0f}" if first is not None else "no avisa"
        print(f"| {b} | {windows[b]} | {alerts[b][cls]} | {delay} | {others} |")


if __name__ == "__main__":
    main()
