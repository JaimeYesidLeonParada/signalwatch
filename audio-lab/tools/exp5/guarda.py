import csv,sys
from collections import defaultdict
sys.path.insert(0,'../tools/eval_model')
import reference_report as R
T={'ambulance':.4,'baby-crying':.7,'fire':.4}
def vib(seq,thr,g):
    o=[]
    for i,(t,_) in enumerate(seq):
        v=sorted((x for u,x in seq[max(0,i-3):i+1] if t-u<=10000),reverse=True)[:2]+[0,0]; o.append((v[0]+v[1])/2>=thr and v[1]>=g)
    return o
seg=R.load_segments('referencia/referencia-tabla.csv'); mn=sum(f-s for s,f,b in seg if not R.expected_class(b))/60
for paso in (2000,2500):
    ref=[];nx=0
    for r in csv.DictReader(open('eval/referencia/ref-exp5.csv',encoding='utf-8')):
        t=int(r['inicio_ms'])
        if t>=nx: ref.append((t,r)); nx+=paso
    blk=[next((b for s,f,b in seg if s<=t/1000<f),None) for t,_ in ref]
    S=defaultdict(list)
    for r in csv.DictReader(open('eval/test-v2-exp5.csv',encoding='utf-8')):
        c,f,k=r['archivo'].replace('\\','/').rsplit('/',1)[-1].split('.')[:3]
        if f.startswith('reloj-'): S[(c,f)].append((int(k),r))
    for g in (0,.1,.2,.3):
        V={q:vib([(t,float(r[q])) for t,r in ref],T[q],g) for q in T}
        fa={q:sum(bool(x and b and not R.expected_class(b)) for x,b in zip(V[q],blk))/mn for q in T}
        ok=sum(len({b for x,b in zip(V[q],blk) if x and b and R.expected_class(b)==q}) for q in T); out=[]
        for (c,f),v in sorted(S.items()):
            v.sort(key=lambda x:x[0]); z={q:vib([(i*(paso+50),float(r[q])) for i,(_,r) in enumerate(v)],T[q],g) for q in T}
            out.append(f"{f[6:]} "+(f"{100*sum(z[c])/len(v):.0f}%" if c in T else f"{sum(map(sum,z.values()))/(len(v)*(paso+50)/60000):.2f}/min"))
        print(f'paso {paso} guarda {g}: ref falsas/min {sum(fa.values()):.2f} tramos {ok}/12 |',' '.join(out))
