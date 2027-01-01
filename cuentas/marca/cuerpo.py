import numpy as np
from sdf import *
V=lambda *a:np.array(a,float)
def cuerpo(ella,h=.04):
    lo,hi=(-3.0,-2.3,-12.6),(3.0,1.7,-1.3)
    X,Y,Z=rejilla(lo,hi,h);m={}
    if ella:
        hom=[V(-1.02,.12,-2.2),V(1.02,.12,-2.2)];cod=[V(-1.42,-.25,-3.85),V(1.42,-.25,-3.85)];mun=[V(-.42,-1.22,-4.78),V(.42,-1.20,-4.70)]
        cad=[V(-.40,.1,-5.9),V(.40,.1,-5.9)];rod=[V(-.33,-.10,-8.7),V(.36,-.22,-8.65)];tob=[V(-.26,.15,-11.6),V(.30,-.12,-11.6)]
        rb=(.40,.31,.19);rl=(.56,.37,.24);pecho=(.95,.66,.98);cin=(.66,.50);cade=(.92,.66,.95);dp=[V(-.20,-.95,0),V(.24,-.95,0)]
    else:
        hom=[V(-1.46,.12,-2.25),V(1.46,.12,-2.25)];cod=[V(-2.0,.25,-4.05),V(2.0,.35,-4.0)];mun=[V(-1.95,-.35,-5.6),V(1.24,-1.02,-4.62)]
        cad=[V(-.52,.1,-5.9),V(.52,.1,-5.9)];rod=[V(-.80,-.15,-8.7),V(.78,-.10,-8.7)];tob=[V(-.95,.15,-11.6),V(.92,.10,-11.6)]
        rb=(.54,.42,.25);rl=(.68,.47,.32);pecho=(1.32,.82,1.12);cin=(.92,.66);cade=(1.0,.74,.95);dp=[V(-.45,-.95,0),V(.45,-.95,0)]
    n1=ruido(X,Y,Z*.9,2.6,41);n2=ruido(X,Y,Z,5.5,42);arr=.085*np.abs(n1)+.018*n2
    t=elip(X,Y,Z,(0,.1,-2.95),pecho)
    if ella: t=smin(t,elip(np.abs(X),Y,Z,(.36,-.30,-3.0),(.44,.42,.46)),.35)
    t=smin(t,cono(X,Y,Z,(0,.1,-1.9),(0,.1,-2.3),.55,.8),.4)
    t=smin(t,elip(X,Y,Z,(0,.1,-4.5),(cin[0],cin[1],1.3)),.45)
    ang=np.arctan2(X,-(Y-.1))
    # falda corta de la chaqueta
    baj=np.clip((-4.7-Z)/2.3,0,1)
    fx=cin[0]+.12+(cade[0]+.30-cin[0])*baj**.7;fy=cin[1]+.10+(cade[1]+.30-cin[1])*baj**.7
    fal=(np.sqrt((X/fx)**2+((Y-.1)/fy)**2)-1)*fy-.060*np.sin(ang*9+1.2*n1)*baj
    fal=smax(fal,np.maximum(-7.05-.22*np.cos(ang*2)-Z,Z+4.85),.05)
    t=smin(t,fal,.25)
    ax=np.abs(X);t=smin(t,cono(ax,Y,Z,(.15,.18,-1.72),hom[1]+V(-.12,.03,-.02),.46,rb[0]*.94),.3)
    br=1e3
    for k in(0,1):
        b=smin(cono(X,Y,Z,hom[k],cod[k],rb[0],rb[1]*1.12),cono(X,Y,Z,cod[k],cod[k]+.45*(mun[k]-cod[k]),rb[1]*1.15,rb[1]*.95),.12)
        br=np.minimum(br,b)
    t=smin(t,br,.22)
    m['traje']=t-arr
    # cinturón ancho
    R=elip(X,Y,Z,(0,.1,-4.62),(cin[0]+.25,cin[1]+.25,2.6))
    fa=np.maximum(R-.028*np.sin(Z*19+1.5*np.sin(ang+1)),np.abs(Z+4.72)-.40);m['faja']=smax(fa,-(R+.2),.03)
    cy=np.maximum(R-.045,np.abs(Z+4.72-.05*np.sin(ang))-.075);m['cordon']=cy
    # solapas
    vv=(np.abs(X+.0)-(Z+4.5)*.27)
    fr=np.maximum(np.maximum(Y+.05,-4.5-Z),Z+1.75)
    T0=t-arr
    m['solapa']=np.maximum(np.maximum(T0-.045,np.abs(vv)-.12),fr)
    m['filo']=np.maximum(np.sqrt((T0-.045)**2+(vv+.12)**2)-.030,fr)
    # pantalón, recogido bajo la rodilla
    p=1e3
    for k in(0,1):
        q=cono(X,Y,Z,cad[k],rod[k],rl[0]*1.08,rl[1]*1.15);q=smin(q,cono(X,Y,Z,rod[k],rod[k]+.28*(tob[k]-rod[k]),rl[1]*1.22,rl[1]*1.05),.15);p=np.minimum(p,q)
    m['pantalon']=p-.10*np.abs(ruido(X,Y,Z*.55,3.4,51))-.014*n2
    # vendas de antebrazos y pantorrillas: anillos a lo largo del hueso
    v=1e3
    def eje(a,b):
        d=b-a;L=np.linalg.norm(d);return ((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/L
    for k in(0,1):
        a=cod[k]+.25*(mun[k]-cod[k]);e=eje(a,mun[k]);v=np.minimum(v,cono(X,Y,Z,a,mun[k],rb[1]*.92,rb[2])-.020*np.abs(np.sin(e*11+X*1.5)))
        a=rod[k]+.20*(tob[k]-rod[k]);e=eje(a,tob[k]);v=np.minimum(v,cono(X,Y,Z,a,tob[k],rl[1]*1.02,rl[2])-.024*np.abs(np.sin(e*8.5+X*1.5)))
    m['vendas']=v
    # botas
    bo=1e3
    for k in(0,1):
        a=tob[k];f=V(a[0],a[1]-.05,-12.12);pt=f+dp[k]
        q=cono(X,Y,Z,a+V(0,0,.15),f+V(0,.02,.1),rl[2]*1.02,rl[2]*1.0);q=smin(q,cono(X,Y,Z,f,pt+V(0,0,-.03),rl[2]*.98,rl[2]*.72),.18);bo=np.minimum(bo,q)
    m['botas']=smax(bo,-12.36-Z,.05)
    # manos enguantadas
    def mano(c,ade,lado,abajo,cierre,e):
        # ade: hacia los dedos; lado: hacia el pulgar; abajo: palma
        ade,lado,abajo=[u/np.linalg.norm(u) for u in(ade,lado,abajo)]
        P=lambda i,j,k:c+e*(i*ade+j*lado+k*abajo)
        q=cono(X,Y,Z,P(0,.10,0),P(.34,.16,0),.17*e,.13*e);q=smin(q,cono(X,Y,Z,P(0,-.10,0),P(.34,-.16,0),.17*e,.12*e),.06)
        q=smin(q,cono(X,Y,Z,P(.1,0,0),P(.34,0,0),.15*e,.13*e),.08)
        for i,o in enumerate((.21,.07,-.07,-.20)):
            l=(.95,1.05,1.,.82)[i]
            a=P(.40,o,0);b=P(.40+.26*l*np.cos(cierre*.7),o,.26*l*np.sin(cierre*.7));cc=b+e*.25*l*(np.cos(cierre*1.7)*ade+np.sin(cierre*1.7)*abajo)
            q=smin(q,np.minimum(cono(X,Y,Z,a,b,.085*e,.075*e),cono(X,Y,Z,b,cc,.075*e,.058*e)),.03)
        a=P(.06,.20,.03);b=P(.26,.33,.14);cc=P(.44,.27,.24);q=smin(q,np.minimum(cono(X,Y,Z,a,b,.10*e,.08*e),cono(X,Y,Z,b,cc,.08*e,.06*e)),.05)
        return q
    if ella:
        ma=np.minimum(mano(V(-.36,-1.28,-4.80),V(1,-.10,-.05),V(0,-1,.1),V(0,0,-1),.75,.86),mano(V(.36,-1.28,-4.66),V(-1,-.10,-.08),V(0,-1,.1),V(0,0,-1),.75,.86))
    else:
        ma=np.minimum(mano(mun[0]+V(.02,-.05,-.10),V(.02,-.15,-1),V(.25,-1,0),V(1,.2,0),1.35,1.12),mano(mun[1]+V(-.05,-.03,-.02),V(-1,-.25,-.05),V(-.1,-.75,.45),V(.2,-.3,-1),1.2,1.12))
    m['manos']=ma
    return {k:malla(f,lo,h) for k,f in m.items()}
