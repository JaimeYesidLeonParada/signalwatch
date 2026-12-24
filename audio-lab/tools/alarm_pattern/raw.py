import sys; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from eval2 import *
o=sys.argv[1]+'/raw/'
for p in ['continuo-alarmas-01.wav','referencia/referencia.wav','reproduccion/voz-t01.wav','reproduccion/exp5/musica-r04.wav','reproduccion/exp5/musica-r05.wav','reproduccion/exp5/musica-t02.wav','reproduccion/bebe-r01.wav','reproduccion/exp5/amb-t02.wav']:
    x=load16(p); y=(np.clip(x,-1,.99996)*32768).astype('<i2')
    if p.endswith('referencia.wav'): y[int(37.6*60*R):].tofile(o+'ref-alarmas.raw'); y=y[:int(37.6*60*R)]
    y.tofile(o+p.split('/')[-1][:-4]+'.raw')
