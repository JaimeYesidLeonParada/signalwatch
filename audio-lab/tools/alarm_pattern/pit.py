import numpy as np, soundfile as sf, sys
N,H,R=512,512,16000; W=np.hanning(N); F=np.fft.rfftfreq(N,1/R)
LO,HI=16,160                                   # 500-5000 Hz
def frames(x):
    n=len(x)//H; P=np.zeros((n,257),'float32')
    for i in range(0,n,4000):
        b=x[i*H:min(n,i+4000)*H].reshape(-1,H)[:, :N]*W; P[i:i+len(b)]=np.abs(np.fft.rfft(b))**2
    return P
def tones(P,prom=12,lev=-20):
    """por tramo: bin del pico si destaca `prom` dB sobre la mediana de 500-5000 Hz"""
    B=P[:,LO:HI]; k=B.argmax(1); pk=B[np.arange(len(B)),k]; med=np.median(B,1)+1e-9
    ok=(10*np.log10(pk/med+1e-9)>=prom)&(10*np.log10(pk+1e-9)>=lev)
    return np.where(ok,k+LO,-1)
def beeps(t,tol=2,gap=1,mn=3,mx=60):
    """tramos seguidos del mismo tono -> (inicio,duracion,bin)"""
    out=[];s=None
    for i,k in enumerate(t):
        if s is not None:
            if k>=0 and abs(k-f)<=tol: last=i; continue
            if i-last<=gap: continue
            d=last-s+1
            if mn<=d<=mx: out.append((s,d,f))
            s=None
        if k>=0: s=last=i; f=k
    return out
def alarms(b,need=4,tol=2,dtol=.35,ptol=.2,span=310,pmin=6,pmax=80):
    """alerta cuando `need` pitidos del mismo tono y duracion parecida tienen un paso comun (admite pausas)"""
    hits=[]
    for j in range(len(b)):
        s,d,f=b[j]
        c=[q for q in b[max(0,j-40):j+1] if s-q[0]<=span and abs(q[2]-f)<=tol and abs(q[1]-d)<=max(1.5,dtol*d)]
        if len(c)<need: continue
        c=c[-need:]; iv=np.diff([q[0] for q in c]); p=iv.min()
        if not pmin<=p<=pmax: continue
        m=np.round(iv/p); ok=(np.abs(iv-m*p)<=max(1.5,ptol*p)).all() and m.max()<=3 and (m==1).sum()>=(need-1+1)//2
        if ok: hits.append((s+d,f))
    return hits
def load(p):
    x,r=sf.read(p,dtype='float32'); assert r==R,(p,r); return x if x.ndim==1 else x.mean(1)
def episodes(h,sep=310):
    e=[]
    for t,f in h:
        if e and t-e[-1][1]<=sep: e[-1][1]=t; e[-1][3]+=1
        else: e.append([t,t,f,1])
    return e
if __name__=='__main__':
    x=load(sys.argv[1]); P=frames(x); b=beeps(tones(P)); T=H/R
    print(len(b),'pitidos'); 
    for s,d,f in b: print(f"{s*T:.1f}:{d*T:.2f}@{F[f]:.0f}",end=' ')
    print()
    for n in(3,4,5,6): print(n,[(round(a*T,1),round(z*T,1),int(F[f]),c) for a,z,f,c in episodes(alarms(b,n))])
