"""Deja en data/exp5-nuevo/{train,test} los clips nuevos del experimento 5, con su nombre final. No toca dataset/."""
import csv, re, shutil, sys, wave
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path('../tools').resolve()))
from prepare_dataset import read_wav, clip_to_target, rms, write_clip

def rng(s):
    return {int(x) for x in s.replace(',', ' ').split()}
SIN = {'train': rng('001 008 009 016 017 018 019 020 021 022 023 024 025 026 027 049 050 051 052 053 069 071 078 079 080 081 082 102 103 124 126 129 130 131'),
       'test': rng('023 024 025 026 027 028 029 030 048 049 050 051 052 053 054 055 056 086 087 088 093 094')}
slug = lambda a: re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', a.lower())).strip('-')
out = Path('exp5-nuevo')
assert not out.exists(), 'exp5-nuevo ya existe'
for sp in ('train', 'test'): (out/sp).mkdir(parents=True)
count = Counter(); origen = []

# 1) sirenas limpias
rev = list(csv.DictReader(open('candidatos-exp5/sirenas-1s-revision.csv', encoding='utf-8')))
for r in rev:
    if r['archivo_escucha']:
        r['revision'] = 'SIN SIRENA' if int(r['archivo_escucha'][:3]) in SIN[r['split']] else 'con sirena'
print('revision', Counter((r['split'], r['revision']) for r in rev))
with open('candidatos-exp5/sirenas-1s-revision.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rev[0])); w.writeheader(); w.writerows(rev)
autor = {r['id']: r['autor'] for r in csv.DictReader(open('candidatos-exp5/sirenas.csv', encoding='utf-8'))}
def siguiente(sp, pref):
    if (sp, pref) not in count:
        ns = [int(p.name.split('.')[2][:4]) for p in Path('dataset', sp).glob(pref + '*.wav')]
        count[(sp, pref)] = max(ns, default=0)
        if ns: print('continua fuente existente', sp, pref, max(ns))
        otro = 'test' if sp == 'train' else 'train'
        if any(Path('dataset', otro).glob(pref + '*')): print('!! fuente en el otro grupo', pref, otro)
    count[(sp, pref)] += 1
    return count[(sp, pref)]
for r in sorted(rev, key=lambda r: (r['split'], r['clip'].split('.')[1], int(r['clip'].split('.')[2]))):
    if r['revision'] == 'SIN SIRENA': continue
    i = r['clip'].split('.')[1].split('-')[1]; pref = f"ambulance.fsd50k-{slug(autor[i])}."
    n = siguiente(r['split'], pref); dst = out/r['split']/f'{pref}{n:04d}.wav'
    s, ch, rate = read_wav(Path('candidatos-exp5/sirenas-1s')/r['split']/r['clip'])
    write_clip(dst, list(s)); write_clip(dst.with_name(dst.stem + '-a20.wav'), [int(round(v*0.1)) for v in s])
    origen.append((r['split'], dst.name, i, r['clip'].split('.')[2]))

# 2) grabaciones del reloj
for ses, lab, sp in (('amb-r04','ambulance','train'),('amb-r05','ambulance','train'),('amb-r06','ambulance','train'),('amb-t02','ambulance','test'),
                     ('musica-r04','noise','train'),('musica-r05','noise','train'),('musica-t02','noise','test'),('hogar-r01','noise','train'),('hogar-r02','noise','train')):
    fs = sorted(Path(f'sesion-{ses}-wav').glob('audiodump-*.wav'), key=lambda p: int(p.name.split('-')[1]))
    pref = f'{lab}.reloj-{ses}.'
    assert not any(Path('dataset').rglob(pref + '*')), pref
    for k, p in enumerate(fs, 1):
        with wave.open(str(p)) as w: assert (w.getnframes(), w.getframerate(), w.getnchannels()) == (16000, 16000, 1), p
        shutil.copyfile(p, out/sp/f'{pref}{k:04d}.wav'); origen.append((sp, f'{pref}{k:04d}.wav', ses, p.name))
    print(ses, len(fs))

# 3) musica limpia: hasta 3 segundos repartidos por pista
for sp, lista, carpeta in (('train','musica-train.csv','fsd50k-dev/musica-exp5'),('test','musica-test.csv','fsd50k-eval/musica-exp5')):
    rows = [r for r in csv.DictReader(open('candidatos-exp5/'+lista, encoding='utf-8')) if r.get('decision') != 'EXCLUIR']
    cortas = 0
    for r in rows:
        s, ch, rate = read_wav(Path(carpeta)/f"{r['id']}.wav"); n = len(s)//ch//rate
        clips = [(k, clip_to_target(s, ch, rate, k)) for k in range(n)]
        clips = [(k, v) for k, v in clips if rms(v) >= 40]
        if not clips: cortas += 1; continue
        m = min(3, len(clips)); pick = [clips[int((j+0.5)*len(clips)/m)] for j in range(m)]
        pref = f"noise.fsd50k-musica-{slug(r['autor'])}."
        for k, v in pick:
            q = siguiente(sp, pref); write_clip(out/sp/f'{pref}{q:04d}.wav', v); origen.append((sp, f'{pref}{q:04d}.wav', r['id'], k))
    print('musica', sp, 'pistas', len(rows), 'sin clip util', cortas)
with open(out/'origen.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['split','archivo','origen','clip']); w.writerows(origen)
for sp in ('train','test'):
    print(sp, Counter((p.name.split('.')[0], 'reloj' if '.reloj-' in p.name else 'limpio', 'a20' if '-a20' in p.name else 'orig') for p in (out/sp).glob('*.wav')))
a = {p.name.split('.')[1] for p in (out/'train').glob('*.wav')}; b = {p.name.split('.')[1] for p in (out/'test').glob('*.wav')}
print('fuentes en ambos', a & b)
