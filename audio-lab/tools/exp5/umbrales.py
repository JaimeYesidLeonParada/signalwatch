import csv, re
from collections import defaultdict
K=('ambulance','baby-crying','fire')
def niveles(seq):               # seq: [(ms, puntuacion)] -> promedio de las 2 mejores de las ultimas 4 con edad <= 10 s
    out=[]
    for i,(t,_) in enumerate(seq):
        v=sorted((x for u,x in seq[max(0,i-3):i+1] if t-u<=10000),reverse=True)[:2]; out.append(sum(v)/2)
    return out
E=('exp2','exp4','exp5'); W={}
tab=[r for r in csv.DictReader(open('referencia/referencia-tabla.csv',encoding='utf-8'))]
for e in E:
    s=defaultdict(list)
    for r in csv.DictReader(open(f'eval/test-v2-{e}.csv',encoding='utf-8')):
        n=r['archivo'].replace('\\','/').rsplit('/',1)[-1]; c,f,k=n.split('.')[:3]
        if f.startswith('reloj-'): s[(c,f)].append((int(k),{q:float(r[q]) for q in K}))
    for key,v in s.items():
        v.sort(); W[(e,key)]={q:niveles([(i*2050,x[q]) for i,(_,x) in enumerate(v)]) for q in K}
    rows=[r for r in csv.DictReader(open(f'eval/referencia/ref-{e}.csv',encoding='utf-8'))]; u=[];nx=0
    for r in rows:
        t=int(r['inicio_ms'])
        if t>=nx: u.append((t,{q:float(r[q]) for q in K})); nx+=2000
    W[(e,'ref')]=([t for t,_ in u],{q:niveles([(t,x[q]) for t,x in u]) for q in K})
if __name__=='__main__':
    print(tab[0]); print({k[1]:len(v['fire']) for k,v in W.items() if k[0]=='exp5' and k[1]!='ref'})
    for e in E: print(e,'ventanas ref >= 0.6',{q:sum(x>=.6 for x in W[(e,'ref')][1][q]) for q in K})
