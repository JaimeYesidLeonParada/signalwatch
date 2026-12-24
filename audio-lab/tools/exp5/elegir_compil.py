"""Elige 1500 clips de compil-a conservando al menos uno por grupo de sonido parecido. Solo escribe la lista."""
import wave, array, math, cmath, csv
from pathlib import Path
from multiprocessing import Pool
N=512; W=[0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]; T=[cmath.exp(-2j*math.pi*k/N) for k in range(N)]
E=sorted({int(6*(250/6)**(i/32)) for i in range(33)})
def fft(x,s=1):
    n=len(x)
    if n==1: return x
    e=fft(x[0::2],s*2); o=fft(x[1::2],s*2); h=n//2; t=[T[k*s]*o[k] for k in range(h)]
    return [e[k]+t[k] for k in range(h)]+[e[k]-t[k] for k in range(h)]
def feat(p):
    with wave.open(p) as w: a=array.array('h',w.readframes(w.getnframes()))
    m=[0.0]*256
    for f in range(0,len(a)-N+1,2000):
        X=fft([a[f+i]*W[i] for i in range(N)])
        for k in range(256): m[k]+=abs(X[k])**2
    v=[10*math.log10(sum(m[b:c])/(c-b)+1) for b,c in zip(E,E[1:])]; mu=sum(v)/len(v); v=[x-mu for x in v]; n=math.sqrt(sum(x*x for x in v)) or 1
    return [x/n for x in v]
if __name__=='__main__':
    fs=sorted(p for p in Path('dataset/train').glob('ambulance.tesis-sirenas-compil-a.*.wav') if '-a20' not in p.name)
    with Pool(12) as po: F=po.map(feat,[str(p) for p in fs],chunksize=50)
    left=list(range(len(F))); G=[]
    while left:
        r=F[left[0]]; g=[j for j in left if math.sumprod(r,F[j])>=0.95]; g=g or [left[0]]; s=set(g); left=[j for j in left if j not in s]; G.append(g)
    take=[1]*len(G); falta=1500-len(G); assert falta>=0
    while falta:                      # reparte el resto por igual entre los grupos que aun tienen clips
        for i in sorted(range(len(G)),key=lambda i:take[i]):
            if falta and take[i]<len(G[i]): take[i]+=1; falta-=1
    keep=set()
    for g,t in zip(G,take): keep|={g[int((j+0.5)*len(g)/t)] for j in range(t)}
    print('clips',len(fs),'grupos',len(G),'elegidos',len(keep),'maximo por grupo',max(take))
    w=csv.writer(open('exp5-nuevo/compil-a.csv','w',newline='')); w.writerow(['archivo','grupo','decision'])
    for gi,g in enumerate(G):
        for j in g: w.writerow([fs[j].name,gi,'TRAIN' if j in keep else 'RESERVA'])
