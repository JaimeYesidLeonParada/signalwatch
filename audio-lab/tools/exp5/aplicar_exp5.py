import csv, hashlib, os, wave
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
N=Path('exp5-nuevo'); T=Path('dataset/train'); S=Path('dataset/test'); R=Path('dataset/reserva/train')
sal=[r['archivo'] for r in csv.DictReader(open(N/'compil-a.csv')) if r['decision']=='RESERVA']
mov=[x for a in sal for x in (a,a[:-4]+'-a20.wav') if (T/x).exists()]
fuera={'noise.fsd50k-musica-meg.0005.wav'}
add=[(p,d/p.name) for sp,d in (('train',T),('test',S)) for p in (N/sp).glob('*.wav') if p.name not in fuera]
assert not [x for x in mov if (R/x).exists()] and not [d for _,d in add if d.exists()]
print('a reserva',len(mov),'originales',len(sal),'a agregar',len(add))
log=[]
for x in mov: os.rename(T/x,R/x); log.append(('train->reserva',x,'tope compil-a'))
for p,d in add: os.link(p,d); log.append(('nuevo->'+d.parent.name,p.name,'exp5'))
with open(N/'cambios.csv','w',newline='',encoding='utf-8') as f: w=csv.writer(f); w.writerow(['cambio','archivo','motivo']); w.writerows(log)
def h(p):
    with wave.open(str(p)) as w: return p,hashlib.sha256(w.readframes(w.getnframes())).hexdigest()
H=defaultdict(list)
with ThreadPoolExecutor(16) as ex:
    for p,x in ex.map(h,list(T.glob('*.wav'))+list(S.glob('*.wav'))): H[x].append(p)
cruz=[v for v in H.values() if len({p.parent.name for p in v})>1]; dist=[v for v in H.values() if len({p.name.split('.')[0] for p in v})>1]
print('identicos entre train y test',len(cruz),'identicos con distinta clase',len(dist)); print(cruz[:2],dist[:2])
print('fuentes en ambos',{p.name.split('.')[1] for p in T.glob('*.wav')}&{p.name.split('.')[1] for p in S.glob('*.wav')})
for d in (T,S):
    c=Counter((p.name.split('.')[0],'a20' if '-a20' in p.name else 'orig','reloj' if '.reloj-' in p.name else '') for p in d.glob('*.wav')); print(d.name,sum(c.values()))
    for k in ('ambulance','baby-crying','fire','noise','speech'):
        r=c[(k,'orig','reloj')]; print('  ',k,'orig',r+c[(k,'orig','')],'reloj',r,'archivos',sum(v for q,v in c.items() if q[0]==k))
