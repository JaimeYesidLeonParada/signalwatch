import sys, csv
sys.path[:0]=[sys.argv[1],'../tools/eval_model']
from umbrales import W,K,E
import reference_report as R
seg=R.load_segments('referencia/referencia-tabla.csv'); print('segmento ej',seg[0])
for e in E:   # control contra sim_alerts (codigo del firmware)
    sim=list(csv.DictReader(open(f'eval/referencia/sim-{e}.csv',encoding='utf-8'))); t,L=W[(e,'ref')]
    print(e,'distintos frente a sim_alerts',sum((int(r[q])>=2)!=(L[q][i]>=.6) for i,r in enumerate(sim) for q in K),'de',len(sim)*3)
