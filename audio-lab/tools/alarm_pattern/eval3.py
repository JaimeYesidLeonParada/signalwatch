import sys; sys.path.insert(0,sys.argv[1]); sys.argv=[sys.argv[0],sys.argv[1]]
from eval2 import *
def cont(t,secs,lo,cover):
    mn=int(secs*R/H); h=[]; a=np.array(t)
    ks=[k for k in np.unique(a[a>=0]) if F[k]>=lo]
    for k in ks:
        m=(np.abs(a-k)<=1)&(a>=0); c=np.convolve(m,np.ones(mn),'valid')
        h+=[(int(i)+mn,int(k)) for i in np.flatnonzero(c>=cover*mn)]
    return sorted(h)
C=[(s,lo,cv) for lo in(1500,) for s in(3,5,8) for cv in(.8,.95)]
def job3(p):
    x=load16(p)
    if p.endswith('referencia.wav'): x=x[:int(37.6*60*R)]
    P=frames(x); D=10*np.log10(P+1e-9); t=tones(P); b=beeps(t,tol=1)
    return p,[(round(q[0]*H/R,1),int(F[q[2]])) for q in episodes(alarms2(b,D,4,1500,10))],[[(round(q[0]*H/R,1),int(F[q[2]])) for q in episodes(cont(t,*c))] for c in C]
if __name__=='__main__':
    ps=['referencia/referencia.wav','reproduccion/voz-t01.wav','reproduccion/exp5/musica-r04.wav','reproduccion/exp5/musica-r05.wav','reproduccion/exp5/musica-t02.wav','reproduccion/bebe-r01.wav','reproduccion/exp5/amb-t02.wav','continuo-alarmas-01.wav']
    with ProcessPoolExecutor(4) as ex:
        for p,a,c in ex.map(job3,ps):
            print('==',p,'\n  pitidos:',a)
            for g,q in zip(C,c): print('  fijo',g,len(q),q[:6])
