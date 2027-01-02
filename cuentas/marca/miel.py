# iris color miel sobre el acercamiento de ella
import sys,numpy as np
from PIL import Image,ImageFilter
f,out=sys.argv[1:3];im=Image.open(f).convert('RGB');a=np.asarray(im)/255.;h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w];k=w/900
for cx,cy,r in((283,321,34),(620,323,32)):
    d=np.hypot(xx-cx*k,yy-cy*k)/(r*k);an=np.arctan2(yy-cy*k,xx-cx*k)
    fib=.90+.10*np.sin(an*37+3*np.sin(an*5));col=np.stack([.66*fib,.36*fib,.12*fib],-1)*(1.05-.55*np.clip((d-.62)/.38,0,1))[...,None]
    alto=np.clip(.62+.55*(yy-cy*k)/(r*k),.25,1.05)[...,None];col=col*alto
    m=np.clip((1-d)/.12,0,1)*np.clip((d-.36)/.14,0,1);brillo=(a.min(-1)>.45);m=m*(~brillo)
    # párpado: no pinta sobre pestañas de arriba
    m=m*np.clip((yy-(cy-.62*r)*k)/(14*k),0,1);a=a*(1-.78*m[...,None])+col*.78*m[...,None]
    g=np.exp(-(((xx-(cx+9)*k)**2+(yy-(cy-11)*k)**2)/(4.2*k)**2));a=a*(1-g[...,None])+g[...,None]
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(out)
