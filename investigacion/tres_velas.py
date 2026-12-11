import glob, os, numpy as np, pandas as pd
from inv2 import cargar, evaluar, wlb, EQ
def senales(df, W=20, nvel=3, rango_max=6, toque=True):
    o,h,l,c=(df[x].values for x in ("open","high","low","close"))
    n=len(c); rc=pd.Series(h-l).rolling(100).mean().shift(1).values
    verde=c>o; rojo=c<o
    hi=pd.Series(h).rolling(W).max().shift(nvel).values  # techo antes de las n velas
    lo=pd.Series(l).rolling(W).min().shift(nvel).values
    neto=abs(pd.Series(c).shift(nvel).values-pd.Series(c).shift(nvel+W).values)
    lateral=((hi-lo)<=rango_max*rc)&(neto<0.4*(hi-lo))
    seguidas_v=np.ones(n,bool); seguidas_r=np.ones(n,bool)
    for j in range(nvel):
        seguidas_v&=np.roll(verde,j); seguidas_r&=np.roll(rojo,j)
    tol=0.15*rc
    if toque:
        put=lateral&seguidas_v&(h>=hi-tol)&(c<=hi)
        call=lateral&seguidas_r&(l<=lo+tol)&(c>=lo)
    else:
        put=lateral&seguidas_v; call=lateral&seguidas_r
    hora=df.index.hour.values; act=(hora>=6)&(hora<20)
    idx=np.where((put|call)&act&~np.isnan(rc))[0]; idx=idx[idx>W+nvel+100]
    d=np.where(put[idx],-1,1)
    return idx,d
def corre(carpeta, patron="velas5m_*.csv", venc=(1,2,3,5)):
    filas=[]
    for f in sorted(glob.glob(os.path.join(carpeta,patron))):
        df=cargar(f); c=df.close.values; corte=int(len(c)*2/3); mes=df.index.strftime("%Y-%m").values
        for nvel in (3,4):
            for rm in (4,6,10):
                for toque in (True,False):
                    idx,d=senales(df,nvel=nvel,rango_max=rm,toque=toque)
                    for k in venc:
                        r=evaluar(c,idx,d,k,corte,mes)
                        filas.append(dict(mercado=os.path.basename(f)[-10:-4],nvel=nvel,rango=rm,toque=toque,velas_venc=k,
                                          ge=r["ge"],nent=r["ne"],gp=r["gp"],np_=r["np"]))
    t=pd.DataFrame(filas)
    a=t.groupby(["nvel","rango","toque","velas_venc"])[["ge","nent","gp","np_"]].sum().reset_index()
    a["win_ent"]=100*a["ge"]/a["nent"]; a["win_pru"]=100*a["gp"]/a["np_"]; a["lb_pru"]=[wlb(g,n) for g,n in zip(a["gp"],a["np_"])]
    return t,a
if __name__=="__main__":
    for nombre,carp in (("REAL","."),("AZAR","azar")):
        t,a=corre(carp); print(nombre); print(a.drop(columns=["ge","gp"]).round(1).to_string())
