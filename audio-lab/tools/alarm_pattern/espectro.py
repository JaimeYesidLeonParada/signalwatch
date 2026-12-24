import numpy as np, soundfile as sf, sys, zlib, struct
x,r=sf.read(sys.argv[1]); out=sys.argv[2]; a,b,rows=float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
N,H=512,256
W=np.hanning(N); ims=[]
P=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,N)[::H]*W))**2
D=10*np.log10(P+1e-9); fl=np.percentile(D,20,axis=0); D=D-fl
D=D[:, :161]                        # 0-5 kHz
d=(b-a)/rows; w=1500
for i in range(rows):
    i0,i1=int((a+i*d)*r/H),int((a+(i+1)*d)*r/H); seg=D[i0:i1]
    ix=np.linspace(0,max(len(seg)-1,0),w).astype(int); im=np.clip(seg[ix].T[::-1]/40,0,1)
    im=(255*(1-im)).astype('uint8'); 
    for s in range(0,int(d)+1,1):                # marcas: cada 1 s, y cada 5 s mas larga
        c=int(s/d*w)
        if c<w: im[-(10 if s%5==0 else 4):,c]=0
    ims.append(im); ims.append(np.full((6,w),128,'uint8'))
A=np.vstack(ims); raw=b''.join(b'\0'+A[i].tobytes() for i in range(len(A)))
ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(out,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,len(A),8,0,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
print(A.shape)
