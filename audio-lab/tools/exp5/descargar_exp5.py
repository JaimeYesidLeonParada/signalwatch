"""Descarga los candidatos aprobados (exp 5) desde Fhrozen/FSD50k y comprueba el tamano."""
import csv
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA = Path(sys.argv[1])
BASE = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split}/{id}.wav"
size = {s["rfilename"]: s["size"] for s in json.load(open(DATA / "hf/fsd50k-meta/repo.json"))["siblings"]}

jobs = []
for r in csv.DictReader(open(DATA / "candidatos-exp5/sirenas.csv", encoding="utf-8")):
    if r["origen"] == "descargar":
        jobs.append((r["split"], r["id"], DATA / "fsd50k-eval/ambulance-exp5"))
for name in ("musica-train.csv", "musica-test.csv"):
    for r in csv.DictReader(open(DATA / "candidatos-exp5" / name, encoding="utf-8")):
        jobs.append((r["split"], r["id"], DATA / f"fsd50k-{r['split']}/musica-exp5"))


def get(job):
    split, cid, out = job
    out.mkdir(parents=True, exist_ok=True)
    dst = out / f"{cid}.wav"
    want = size[f"clips/{split}/{cid}.wav"]
    if dst.exists() and dst.stat().st_size == want:
        return "ya"
    for attempt in range(4):
        try:
            req = urllib.request.Request(BASE.format(split=split, id=cid), headers={"User-Agent": "audio-lab-fetch"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            if len(data) != want:
                raise IOError(f"tamano {len(data)} != {want}")
            if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
                raise IOError("no es WAV")
            dst.write_bytes(data)
            return "ok"
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 * (attempt + 1))
    return f"ERROR {split}/{cid}: {err}"


with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(get, jobs))
errs = [r for r in res if r.startswith("ERROR")]
print(f"archivos: {len(jobs)}, nuevos {res.count('ok')}, ya estaban {res.count('ya')}, errores {len(errs)}")
for e in errs:
    print(e)
