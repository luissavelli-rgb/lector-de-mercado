import sys, glob, os, numpy as np, pandas as pd
from inv2 import cargar, evaluar, wlb, VENC, EQ
def corre(carpeta, tz):
    filas=[]
    for f in sorted(glob.glob(os.path.join(carpeta,"velas5m_*.csv"))):
        nom=os.path.basename(f)[8:-4]; df=cargar(f); c=df.close.values; corte=int(len(c)*2/3); mes=df.index.strftime("%Y-%m").values
        lt=df.index.tz_convert(tz); utc_h=df.index.hour.values
        slot=lt.hour.values*12+lt.minute.values//5
        for s in np.unique(slot):
            hh=s//12
            idx=np.where(slot==s)[0]
            for mins,k in VENC.items():
                r=evaluar(c,idx,np.ones(len(idx)),k,corte,mes)
                if r["ne"]<60 or r["np"]<30: continue
                sent=1 if r["ge"]/r["ne"]>=.5 else -1
                rr=r if sent==1 else evaluar(c,idx,-np.ones(len(idx)),k,corte,mes)
                meses={m:v[0]/v[1] for m,v in rr["meses"].items()}
                filas.append(dict(mercado=nom,slot=f"{hh:02d}:{(s%12)*5:02d}",min=mins,dir="CALL" if sent==1 else "PUT",
                    n_ent=r["ne"],win_ent=100*rr["ge"]/r["ne"],n_pru=r["np"],win_pru=100*rr["gp"]/r["np"],
                    meses_buenos=sum(v>EQ/100 for v in meses.values()),meses=len(meses)))
    return pd.DataFrame(filas)
