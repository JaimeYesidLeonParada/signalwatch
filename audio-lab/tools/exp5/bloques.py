import sys; sys.path.insert(0,sys.argv[1])
import alinear as A, statistics as st, re, csv
from collections import Counter,defaultdict
K=('ambulance','baby-crying','fire')
rms={}
for p in ('referencia-base-02.log','referencia-exp5-01.log'):
    rms[p]=[int(m[1]) for l in open(p,encoding='utf-8',errors='replace') for m in [re.search(r'audio_diag: ventana: pico=\d+ rms=(\d+)',l)] if m]
al={}
for p,s in (('referencia-base-02.log','ref-firmware-v7.csv'),('referencia-exp5-01.log','ref-exp5.csv')):
    W=A.load(p)
    for w,r in zip(W,rms[p]): w['rms']=r
    t0=W[0]['t']
    for w in W: w['t']-=t0
    b=A.align(W,A.ref('eval/referencia/'+s)); 
    off=b[0][1]; print(p,'offset',[(round(x,3),o) for x,o,n in b[:4]])
    for w in W: w['a']=w['t']-off+0.5
    al[p]=W
order=[];span={}
for r in A.tab:
    b=r['bloque']
    if b not in span: order.append(b); span[b]=[float(r['inicio_s']),float(r['fin_s'])]
    span[b][1]=max(span[b][1],float(r['fin_s']))
for p,W in al.items():
    print('\n'+p); tot=Counter(); mins=0
    for b in order:
        s,f=span[b]; w=[x for x in W if s<=x['a']<=f+1]; m=(f-s)/60
        if not w: print(b,'0 ventanas'); continue
        c=Counter(k for x in w for k in K if x['n'].get(k) in('MEDIUM','HIGH')); lo=Counter(k for x in w for k in K if x['n'].get(k)=='LOW')
        top=Counter(max(x['s'],key=x['s'].get) for x in w)
        exp=A.R.expected_class(b)
        if not exp: tot+=c; mins+=m
        print(f"{b:22} {m:4.1f} min n={len(w):3} rms={st.median(x['rms'] for x in w):5.0f} pico={st.median(x['pico'] for x in w):6.0f} | alertas",dict(c),'LOW',dict(lo),'| top',dict(top), '' if exp else '| /min '+' '.join(f"{k[:4]} {c[k]/m:.2f}" for k in K))
    print('sin alarmas',round(mins,1),'min',{k:(tot[k],round(tot[k]/mins,2)) for k in K},'total/min',round(sum(tot.values())/mins,2))
    # episodios: vibraciones seguidas (<=10 s) cuentan como un aviso
    ep=Counter();last={}
    lim=span['bebe-alto'][0]
    for x in W:
        if 0<=x['a']<lim:
            for k in K:
                if x['n'].get(k) in('MEDIUM','HIGH'):
                    if x['a']-last.get(k,-99)>10: ep[k]+=1
                    last[k]=x['a']
    print('episodios sin alarma',dict(ep))
W=al['referencia-exp5-01.log']
print('\nhumo, ventana a ventana')
for x in W:
    if 2440<=x['a']<=2515: print(round(x['a'],1),x['rms'],{k:round(v,2) for k,v in x['s'].items()},x['n'].get('fire'))
