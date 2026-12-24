import sys,re,csv; sys.path.insert(0,sys.argv[1])
import alinear as A, statistics as st
from collections import Counter
p='referencia-alarmas-exp5-01.log'; K=('ambulance','baby-crying','fire')
W=A.load(p)
r=[(int(m[1]),int(m[2])) for l in open(p,encoding='utf-8',errors='replace') for m in [re.search(r'audio_diag: ventana: pico=(\d+) rms=(\d+)',l)] if m]
for w,(k,x) in zip(W,r): w['rms']=x
t0=W[0]['t']
for w in W: w['t']-=t0
tab=[x for x in csv.DictReader(l for l in open('referencia/referencia-alarmas-tabla.csv',encoding='utf-8') if not l.startswith('#'))]
sim=A.ref('eval/referencia/ref-exp5.csv'); base=2257.6
best=[]
for k in range(-60*4,60*4):
    off=k/4; e=n=0
    for w in W:
        a=w['t']+off
        q=sim.get(int(round((a+base)*2))) if 0<=a<=255 else None
        if q: e+=sum(w['s'].get(c,0)*q[c] for c in q); n+=1
    best.append((e,off,n))
best.sort(reverse=True); print(len(W),'ventanas; alineacion',[(round(a,1),o,n) for a,o,n in best[:5]])
off=best[0][1]
for x in tab:
    s,f=float(x['inicio_s']),float(x['fin_s']); w=[z for z in W if s<=z['t']+off+.5<=f+1]
    c=Counter(k for z in w for k in K if z['n'].get(k) in('MEDIUM','HIGH')); lo=Counter(k for z in w for k in K if z['n'].get(k)=='LOW')
    print(f"\n{x['bloque']:22} n={len(w)} rms={st.median(z['rms'] for z in w) if w else '-'} alertas {dict(c)} LOW {dict(lo)}")
    for z in w: print('   ',round(z['t']+off+.5-s,1),z['rms'],' '.join(f"{k[:4]}={v:.2f}" for k,v in z['s'].items()),{k[:4]:z['n'][k] for k in K if z['n'].get(k)!='NONE'})
