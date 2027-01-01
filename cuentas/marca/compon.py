from PIL import Image,ImageDraw,ImageFilter
import numpy as np
def fondo(w,h,cx,cy,r,noche=True):
    y,x=np.mgrid[0:h,0:w].astype(float);d=np.hypot(x-cx,y-cy)
    a=np.array([8,17,40.]);b=np.array([38,72,150.]);t=np.exp(-(d/(r*2.1))**1.6)[...,None];im=a*(1-t)+b*t
    gl=np.exp(-np.clip(d-r,0,None)/(r*.28))[...,None];im=im*(1-gl*.55)+np.array([250,226,160.])*gl*.55
    rs=np.random.RandomState(3);tx=np.zeros((h,w))
    for s,k in((.55,1),(.28,.6),(.12,.35),(.05,.15)):
        n=max(3,int(2/s)+2);g=Image.fromarray((rs.rand(n,n)*255).astype('uint8')).resize((w,h),Image.BICUBIC);tx+=k*(np.asarray(g)/255.-.5)
    lun=np.array([250,232,178.])*(1+.13*tx[...,None])*(1-.16*np.clip(d/r,0,1)[...,None]**3)
    m=np.clip((r-d)/2+.5,0,1)[...,None];return Image.fromarray(np.clip(im*(1-m)+lun*m,0,255).astype('uint8'))
def pone(f,c): f=f.convert('RGBA');f.alpha_composite(c);return f.convert('RGB')
