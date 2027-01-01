import numpy as np
from sdf import *
# Busto: x derecha, y negativo = frente, z arriba. Devuelve mallas por material.
def busto(ella,h=.016,cuerpo=False):
    lo,hi=((-1.9,-1.75,-2.0) if cuerpo else (-2.2,-1.75,-3.5)),((1.9,1.5,1.62) if cuerpo else (2.2,1.5,1.62))
    X,Y,Z=rejilla(lo,hi,h);ax=np.abs(X)
    m={}
    E=dict(ex=.335,ez=.06,r=.205,cy=-.665,a=.225,hu=.094,hl=.066,t=.20) if ella else dict(ex=.335,ez=.05,r=.19,cy=-.68,a=.205,hu=.068,hl=.054,t=.10)
    cab=elip(X,Y,Z,(0,0,.05),(.80,.95,1.12)); 
    cab=smin(cab,elip(X,Y,Z,(0,-.28,-.55),(.56 if ella else .64,.62,.62)),.25)       # mandíbula
    cab=smin(cab,cono(ax,Y,Z,(.44,-.66,-.28),(.5,-.58,-.3),.2,.2),.2)                # pómulos
    cab=smin(cab,cono(X,Y,Z,(0,-.90,.14),(0,-1.03,-.30),.05 if ella else .065,.07 if ella else .095),.16) # nariz
    cab=smin(cab,cono(ax,Y,Z,(.14,-.88,.30),(.52,-.72,.32),.06 if ella else .085,.05),.12)   # cejas
    cuenca=elip(ax,Y,Z,(E['ex'],-.98,E['ez']+.02),(.25,.18,.17))
    piel=smax(cab,-cuenca,.10)
    u=(ax-E['ex']);w=Z-E['ez'];c,s=np.cos(E['t']),np.sin(E['t']);u,w=u*c+w*s,-u*s+w*c
    q=np.clip(1-(u/E['a'])**2,-1,1); asim=1+.25*u/E['a']
    parpado=np.sqrt((ax-E['ex'])**2+(Y-E['cy'])**2+(Z-E['ez'])**2)-E['r']*1.13
    piel=smin(piel,parpado,.05)
    al=np.maximum(w-E['hu']*q*asim,-E['hl']*q*(2-asim)-w)
    piel=smax(piel,-np.maximum(al,Y+.55),.018)
    m['piel']=np.maximum(piel,np.maximum(Z-.75,-.75-Z))
    pl=.5+.5*np.tanh((-.25-Z)*4)
    pliegue=.030*np.abs(ruido(X*.9,Y*.5,(Z+.35*ax)*2.4,3.4,3))*pl+.010*ruido(X,Y,Z*1.6,6,8)*pl
    zm=-.20+.13*np.exp(-(X/.14)**2)+.10*ax**2
    tenso=smin(cab,cono(X,Y,Z,(0,-.93,-.28),(0,-.72,-.95),.10,.20),.30)
    tenso=smin(tenso,cono(ax,Y,Z,(.10,-.90,-.30),(.42,-.56,-.45),.06,.02),.20)
    mas=smax(tenso-.05-pliegue,Z-zm,.045)
    m['mascara']=np.maximum(mas,-1.35-Z)
    venda=smax(cab-.06-.008*ruido(X,Y,Z*2,4,5),(.40-.05*ax-.10*ax**2)-Z,.045)
    m['venda']=np.maximum(venda,Z-1.15)
    # capucha con abertura y caída sobre los hombros
    cap=elip(X,Y,Z,(0,.12,.12),(1.02,1.13,1.33))
    cap=smin(cap,elip(X,Y,Z,(0,.42,.85),(.55,.72,.55)),.35)
    cap=smin(cap,cono(X,Y,Z,(0,.14,-.55),(0,.14,-1.05),.88,.80),.3)
    cap=smin(cap,cono(X,Y,Z,(0,.14,-1.0),(0,.14,-1.6),.78,.80),.2)
    baja=.5+.5*np.tanh((-.55-Z)*3)
    # pliegues largos que caen y se recogen en el cuello
    ang=np.arctan2(X,-(Y-.1))
    fold=.045*np.abs(ruido(ang*2.6,Z*.35,Z*.2,2.2,11))*(.35+baja)+.035*baja*np.sin(Z*9.5+1.4*np.cos(ang*1.5+.6)+1.2*ruido(X,Y,Z,1.6,5))+.010*ruido(X,Y,Z,6,12)
    capE=cap-fold
    ab=np.sqrt((X/.70)**2+((Z-.06)/np.where(Z>.06,.74,.86))**2)-1; ab=ab*.72
    frente=Y-.15
    hueco=np.maximum(ab,frente)
    casc=smax(np.maximum(capE,-(cap+.075)),-hueco,.05)
    borde=-1.45
    m['capucha']=smax(casc,borde-Z,.05)
    m['ribete']=np.maximum(np.sqrt((capE+.012)**2+ab**2)-.019,frente)
    # cuello envuelto
    def vuelta(z0,R,rr,tx,ty,fase):
        zz=Z-z0-tx*X-ty*Y; rad=np.sqrt((X/1.06)**2+(Y-.10)**2)
        an2=np.arctan2(X,-(Y-.1)); g=rr*(1+.12*np.sin(2*an2+fase))
        d=np.sqrt((rad-R)**2+(zz*.92)**2)-g
        return d-.030*np.sin(np.arctan2(zz,rad-R)*5+2.2*an2+fase)-.022*np.abs(ruido(an2*3,zz*2,rad,2.0,int(fase*10)))
    cu=smin(vuelta(-1.16,.66,.21,.10,.16,.4),vuelta(-1.40,.76,.25,-.12,.12,2.),.035)
    cu=smin(cu,vuelta(-1.66,.80,.22,.06,.10,4.),.035)
    m['cuello']=cu
    if cuerpo: return {k:malla(f,lo,h) for k,f in m.items()},E
    an=1.10 if ella else 1.52; gr=.37 if ella else .52
    tor=cono(ax,Y,Z,(.35,.12,-1.85),(an,.16,-2.22),.5,gr); tor=smin(tor,elip(X,Y,Z,(0,.1,-2.9),(1.1 if ella else 1.35,.72 if ella else .8,1.25)),.3)
    tf=tor-.030*ruido(X*1.3,Y,Z*.8,3.5,31)-.010*ruido(X,Y,Z,7,32)
    m['traje']=tf
    vv=(np.abs(X)*.86-(Z+2.72)*.5)*.8
    m['solapa']=np.maximum(np.maximum(tf-.035,np.abs(vv)-.085),np.maximum(Y+.1,Z+1.5))
    m['filo']=np.maximum(np.sqrt((tf-.035)**2+(vv+.085)**2)-.020,np.maximum(Y+.1,Z+1.6))
    return {k:malla(f,lo,h) for k,f in m.items()},E
