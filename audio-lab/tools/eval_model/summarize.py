"""Resume la salida de eval_model: matriz de confusion y resultados por fuente.

Uso: python summarize.py <salida.csv> [--umbral 0.6] [--sin-duplicados] [--fuentes fuentes.csv]

La clase real sale del nombre (<clase>.<fuente>.<n>.wav). La prediccion es la clase con mayor
puntuacion si llega al umbral; si no, "uncertain" (igual que Model testing de Edge Impulse).
--sin-duplicados cuenta una sola vez los WAV con audio identico (Edge Impulse no los sube).
"""
import argparse
import csv
import hashlib
import wave
from collections import Counter, defaultdict
from pathlib import Path

UNC = "uncertain"


def pcm_hash(path):
    with wave.open(path) as w:
        return hashlib.sha256(w.readframes(w.getnframes())).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--umbral", type=float, default=0.6)
    ap.add_argument("--sin-duplicados", action="store_true")
    ap.add_argument("--fuentes", help="guarda la tabla por fuente en este CSV")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    labels = [k for k in rows[0] if k not in ("archivo", "inicio_ms")]
    seen, dropped = set(), 0
    conf = defaultdict(Counter)              # real -> prediccion -> n
    by_src = defaultdict(Counter)            # (real, fuente) -> prediccion -> n
    by_copy = defaultdict(Counter)           # (real, original|a20) -> prediccion -> n
    for r in rows:
        if a.sin_duplicados:
            h = pcm_hash(r["archivo"])
            if h in seen:
                dropped += 1
                continue
            seen.add(h)
        name = Path(r["archivo"]).name
        real, src, num = name.split(".")[:3]
        scores = {k: float(r[k]) for k in labels}
        best = max(scores, key=scores.get)
        pred = best if scores[best] >= a.umbral else UNC
        conf[real][pred] += 1
        by_src[(real, src)][pred] += 1
        by_copy[(real, "a20" if num.endswith("-a20") else "original")][pred] += 1

    cols = labels + [UNC]
    total = sum(sum(c.values()) for c in conf.values())
    ok = sum(conf[k][k] for k in conf)
    print(f"ventanas: {total} | duplicados omitidos: {dropped} | umbral {a.umbral}")
    print(f"exactitud: {100 * ok / total:.2f} %\n")
    print("| real | n | " + " | ".join(cols) + " |")
    print("|---|---|" + "---|" * len(cols))
    for real in sorted(conf):
        n = sum(conf[real].values())
        print(f"| {real} | {n} | " + " | ".join(f"{100 * conf[real][c] / n:.1f}" for c in cols) + " |")

    print("\nOriginal frente a copia -20 dB (% acierto):")
    for real in sorted(conf):
        parts = []
        for kind in ("original", "a20"):
            c = by_copy[(real, kind)]
            n = sum(c.values())
            if n:
                parts.append(f"{kind} {100 * c[real] / n:.1f} % de {n}")
        print(f"  {real}: " + ", ".join(parts))

    table = []
    for (real, src), c in by_src.items():
        n = sum(c.values())
        wrong = [(p, v) for p, v in c.items() if p not in (real, UNC)]
        top = max(wrong, key=lambda x: x[1]) if wrong else ("", 0)
        table.append({"clase": real, "fuente": src, "n": n,
                      "acierto": round(100 * c[real] / n, 1),
                      "uncertain": round(100 * c[UNC] / n, 1),
                      "error_principal": top[0], "error_pct": round(100 * top[1] / n, 1)})
    table.sort(key=lambda t: (t["clase"], -t["n"]))
    print("\nPor fuente (fuentes de 20 ventanas o mas; el resto se agrupa):")
    print("| clase | fuente | n | acierto | uncertain | error principal |")
    print("|---|---|---|---|---|---|")
    small = defaultdict(Counter)
    for t in table:
        if t["n"] >= 20:
            err = f"{t['error_principal']} {t['error_pct']}" if t["error_principal"] else "-"
            print(f"| {t['clase']} | {t['fuente']} | {t['n']} | {t['acierto']} | {t['uncertain']} | {err} |")
        else:
            small[t["clase"]].update(by_src[(t["clase"], t["fuente"])])
            small[t["clase"]]["_fuentes"] += 1
    for real, c in sorted(small.items()):
        k = c.pop("_fuentes")
        n = sum(c.values())
        print(f"| {real} | ({k} fuentes pequenas) | {n} | {100 * c[real] / n:.1f} | {100 * c[UNC] / n:.1f} | |")
    if a.fuentes:
        with open(a.fuentes, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(table[0]))
            w.writeheader()
            w.writerows(table)


if __name__ == "__main__":
    main()
