import sys,itertools; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
import pit; from pit import *
from concurrent.futures import ProcessPoolExecutor
def load16(p):
    x,r=sf.read(p,dtype='float32'); x=x if x.ndim==1 else x.mean(1)
    if r==R: return x
    b=r*10; o=[]                                   # por bloques de 10 s, en frecuencia
    for i in range(0,len(x)-b+1,b):
        X=np.fft.rfft(x[i:i+b]); o.append(np.fft.irfft(X[:R*5+1],R*10)*(R/r))
    return np.concatenate(o).astype('float32')
def alarms2(b,D,need,lo,con,rat=.25):
    """need pitidos mismos tono/duracion, pasos multiplos (1..3) del menor, y banda apagada entre ellos"""
    hits=[]
    for j,(s,d,f) in enumerate(b):
        if F[f]<lo: continue
        c=[q for q in b[max(0,j-60):j+1] if s-q[0]<=375 and abs(q[2]-f)<=1 and abs(q[1]-d)<=max(1.1,rat*d)]
        if len(c)<need: continue
        c=c[-need:]; iv=np.diff([q[0] for q in c]); p=iv.min()
        if p<6: continue
        one=iv<=p+max(1.1,.12*p); p1=iv[one].mean(); big=iv[~one]
        if one.sum()<(need-1+1)//2 or (len(big) and (big.max()>4*p1 or big.max()-big.min()>max(1.1,.12*big.max()))): continue
        if con:
            E=D[:,f-1:f+2].max(1); on=[np.median(E[q[0]:q[0]+q[1]]) for q in c]
            off=[np.median(E[a[0]+a[1]+1:z[0]-1]) if z[0]-1>a[0]+a[1]+1 else E[a[0]+a[1]:z[0]].min() for a,z in zip(c,c[1:])]
            if min(on)-max(off)<con or max(on)-min(on)>10: continue
        hits.append((s+d,f))
    return hits
G=list(itertools.product((800,1500),(0,10,15),(3,4,5,6)))
def job(p):
    x=load16(p)
    if p.endswith('referencia.wav'): x=x[:int(37.6*60*R)]
    P=frames(x); D=10*np.log10(P+1e-9); b=beeps(tones(P),tol=1)
    return p,len(x)/R/60,[alarms2(b,D,n,lo,c) for lo,c,n in G]
SEG=dict(V2=(64,118),V3=(119,176),rap1=(186,201),rap2=(221,230),cel=(233,246),dos=(260,266),micro=(297,314))
if __name__=='__main__':
    ps=['referencia/referencia.wav','reproduccion/voz-t01.wav','reproduccion/exp5/musica-r04.wav','reproduccion/exp5/musica-r05.wav','reproduccion/exp5/musica-t02.wav','reproduccion/bebe-r01.wav','continuo-alarmas-01.wav']
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(job,ps))
    print('min:',[(p.split('/')[-1][:12],round(m,1)) for p,m,_ in res])
    for g,(lo,c,n) in enumerate(G):
        fa=[len(episodes(r[g])) for _,_,r in res[:-1]]; mus=sum(fa[2:5])/sum(m for _,m,_ in res[2:5])*60
        h=[t*H/R for t,_ in res[-1][2][g]]
        first={k:next((round(t-a,1) for t in h if a<=t<=z),'-') for k,(a,z) in SEG.items()}
        otros=sum(not any(a<=t<=z for a,z in SEG.values()) for t in h)
        print(f"lo {lo} contraste {c:2} n {n} | falsas {fa} musica/h {mus:4.1f} | {first} otros {otros}")
