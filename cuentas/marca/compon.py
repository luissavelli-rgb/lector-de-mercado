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
def polvo(im,n=90,sem=5,zona=(0,1,0,1)):
    w,h=im.size;r=np.random.RandomState(sem);c=Image.new('RGB',(w,h));d=ImageDraw.Draw(c)
    for _ in range(n):
        x=(zona[0]+r.rand()*(zona[1]-zona[0]))*w;y=(zona[2]+r.rand()*(zona[3]-zona[2]))*h;s=w*(.0008+.0022*r.rand()**3);k=.35+.65*r.rand();d.ellipse((x-s,y-s,x+s,y+s),fill=tuple(int(v*k) for v in(255,205,110)))
    g=c.filter(ImageFilter.GaussianBlur(w*.004));a=np.asarray(im).astype(float)+np.asarray(c)*.8+np.asarray(g)*2.2;return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def aro(im,cx,cy,r):
    """Anillo dorado fino alrededor de la luna, como un halo."""
    w,h=im.size;c=Image.new('RGB',(w*2,h*2));d=ImageDraw.Draw(c)
    for R,an in((r*1.13,w*.0045),(r*1.19,w*.0016)):d.ellipse([2*v for v in(cx-R,cy-R,cx+R,cy+R)],outline=(235,178,80),width=max(2,int(an*2)))
    c=c.resize((w,h),Image.LANCZOS);g=c.filter(ImageFilter.GaussianBlur(w*.008));return Image.fromarray(np.clip(np.asarray(im).astype(float)+np.asarray(c)*.75+np.asarray(g)*.9,0,255).astype('uint8'))
def pone(f,c): f=f.convert('RGBA');f.alpha_composite(c);return f.convert('RGB')

def icono(t=1024):
    m=Image.open('par.png').resize((t,t),Image.LANCZOS);c=(int(t*.508),int(t*.45),int(t*.40));return pone(polvo(aro(fondo(t,t,*c),*c),60,7),m)
def escena():
    e=Image.open('esc.png');w,h=e.size;c=(w//2,int(h*.37),int(h*.30));return pone(polvo(aro(fondo(w,h,*c),*c),150,4,(0,1,.05,.95)),e)
