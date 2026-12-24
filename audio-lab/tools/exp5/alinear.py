import re,csv,sys,statistics as st
from collections import defaultdict,Counter
sys.path.insert(0,'../tools/eval_model')
import reference_report as R
seg=R.load_segments('referencia/referencia-tabla.csv')
tab=[r for r in csv.DictReader(l for l in open('referencia/referencia-tabla.csv',encoding='utf-8') if not l.startswith('#'))]
def load(p):
    W=[];w=None;disp=[]
    for l in open(p,encoding='utf-8',errors='replace'):
        m=re.search(r'I \((\d+)\) ai_module: Disparo \(nivel (\d+)\)',l)
        if m: disp.append((int(m[1]),int(m[2])))
        m=re.search(r'I \((\d+)\) edge_ai: Predicciones',l)
        if m: w={'t':int(m[1])/1000,'s':{},'n':{},'pico':None}; W.append(w); continue
        if w is None: continue
        m=re.search(r'edge_ai:\s+([\w-]+): ([\d.]+)',l)
        if m: w['s'][m[1]]=float(m[2])
        m=re.search(r'alert_dispatcher:\s+([\w-]+) -> nivel post-procesado: (\w+)',l)
        if m: w['n'][m[1]]=m[2]
        m=re.search(r'pico[ =:]*(\d+)',l,re.I)
        if m: w['pico']=int(m[1])
    return W
def ref(p):
    d={}
    for r in csv.DictReader(open(p,encoding='utf-8')): d[int(r['inicio_ms'])//500]={k:float(r[k]) for k in r if k not in('archivo','inicio_ms')}
    return d
def align(W,sim,dur=2512):
    best=[]
    for k in range(-60*4,300*4):
        off=k/4   # t_audio = t - off (inicio de la ventana)
        e=n=0
        for w in W:
            a=w['t']-off
            q=sim.get(int(round(a*2)))
            if q: e+=sum(w['s'].get(c,0)*q[c] for c in q); n+=1
        if n>.8*len(W): best.append((e/len(W),off,n))
    best.sort(reverse=True); return best
import glob,os
if __name__=='__main__':
    for p,s in (('referencia-base-02.log','ref-firmware-v7.csv'),('referencia-exp5-01.log','ref-exp5.csv')):
        W=load(p); print(p,len(W),'t',W[0]['t'],W[-1]['t'],'picos',sum(w['pico'] is not None for w in W))
        f='eval/referencia/'+s
        if not os.path.exists(f): f=[x for x in glob.glob('eval/referencia/ref-*.csv') if 'v7' in x][0]
        b=align(W,ref(f)); print(f,[(round(a,3),o,n) for a,o,n in b[:6]])
