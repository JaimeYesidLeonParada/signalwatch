import sys
sys.path[:0]=[sys.argv[1],'../tools/eval_model']
from umbrales import W,K,E
import reference_report as R
seg=R.load_segments('referencia/referencia-tabla.csv')
blk={}
def pre(e):
    t,L=W[(e,'ref')]; return [next((b for s,f,b in seg if s<=x/1000<f),None) for x in t]
mn=sum(f-s for s,f,b in seg if not R.expected_class(b))/60
B={e:pre(e) for e in E}
def rmin(e,f,q,u): v=W[(e,('noise',f))][q]; return sum(x>=u for x in v)/(len(v)*2.05/60)
def pc(e,c,f,u): v=W[(e,(c,f))][c]; return 100*sum(x>=u for x in v)/len(v)
def ref(e,q,u):
    L=W[(e,'ref')][1][q]; fa=sum(bool(x>=u and b and not R.expected_class(b)) for x,b in zip(L,B[e]))/mn
    tr={b for b in B[e] if b and R.expected_class(b)==q}; ok={b for x,b in zip(L,B[e]) if b in tr and x>=u}; return fa,len(ok),len(tr)
rec={'ambulance':('reloj-amb-t01','reloj-amb-t02'),'baby-crying':('reloj-bebe-t01',),'fire':('reloj-fuego-t01',)}
for q in K:
    print('==',q,'| umbral: falsas/min ref, tramos | falsas/min musica-01, musica-t02 | aviso % en',rec[q])
    for e in E:
        for u in (.25,.3,.35,.4,.45,.5,.6,.7,.8):
            f,o,n=ref(e,q,u); print(f"{e} {u:.2f}: {f:5.2f} {o}/{n} | {rmin(e,'reloj-musica-01',q,u):5.2f} {rmin(e,'reloj-musica-t02',q,u):5.2f} |",*(f"{pc(e,q,x,u):5.1f}" for x in rec[q]))
