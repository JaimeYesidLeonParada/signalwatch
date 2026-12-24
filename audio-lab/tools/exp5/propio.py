import sys,csv; sys.path.insert(0,sys.argv[1])
import alinear as A
K=('ambulance','baby-crying','fire')
def vib(seq,thr,g=.2):
    o=[]
    for i,(t,_) in enumerate(seq):
        v=sorted((x for u,x in seq[max(0,i-3):i+1] if t-u<=10),reverse=True)[:2]+[0,0]; o.append((v[0]+v[1])/2>=thr and v[1]>=g)
    return o
def tl(p,off):   # tiempo de audio de la referencia completa
    W=A.load(p); t0=W[0]['t']; return [(w['t']-t0-off+.5,w['s'],w['n']) for w in W]
v7=tl('referencia-base-02.log',3.0); e5=tl('referencia-exp5-01.log',22.75); al=tl('referencia-alarmas-exp5-01.log',1.25)
al=[(t+2257.6,s,n) for t,s,n in al]
# control: la replica con los umbrales del firmware debe dar lo mismo que el reloj
for n,L,T in(('v7',v7,(.6,.6,.6)),('exp5 larga',e5,(.4,.7,.4)),('exp5 alarmas',al,(.4,.7,.4))):
    d=sum(a!=(x[2].get(k) in('MEDIUM','HIGH')) for k,t in zip(K,T) for a,x in zip(vib([(q[0],q[1].get(k,0)) for q in L],t),L)); print('control',n,'diferencias',d,'de',3*len(L))
tab=[r for r in A.tab if A.R.expected_class(r['bloque'])]
print('\navisos propios del tramo (sin memoria del anterior): avisos/lecturas, s hasta el primero')
for r in tab:
    k=A.R.expected_class(r['bloque']); s,f=float(r['inicio_s']),float(r['fin_s']); o=[]
    for n,L,t in(('v7',v7,.6),('exp5',al,{'ambulance':.4,'baby-crying':.7,'fire':.4}[k])):
        w=[(q[0],q[1][k]) for q in L if s<=q[0]<=f+1]; v=vib(w,t); first=next((round(a[0]-s) for a,b in zip(w,v) if b),None)
        o.append(f"{n} {sum(v)}/{len(w)} ({first})")
    print(f"{r['bloque']:22}",' | '.join(o))
print('\numbral de bebe con puntuaciones reales del reloj')
fa=[q for q in e5 if 0<=q[0]<2256.6]
for t in(.45,.5,.55,.6,.65,.7):
    f_=sum(vib([(q[0],q[1]['baby-crying']) for q in fa],t)); o=[]
    for r in tab:
        if A.R.expected_class(r['bloque'])=='baby-crying':
            s,f=float(r['inicio_s']),float(r['fin_s']); w=[(q[0],q[1]['baby-crying']) for q in al if s<=q[0]<=f+1]; o.append(f"{r['bloque']} {sum(vib(w,t))}/{len(w)}")
    print(t,'falsas',f_,round(f_/37.6,2),'/min |',' '.join(o))
