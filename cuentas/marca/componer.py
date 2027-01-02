# Une los recortes de la pareja con el fondo y crea los archivos de la app: python3 componer.py CARPETA_docs
# Recortes hechos con gen.py (Stable Diffusion XL), ojos.py y corte.py; ver "Marca" en cuentas/LEEME.md
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
AQUI=os.path.dirname(os.path.abspath(__file__))+'/'
def polvo(im,n=90,sem=5,zona=(0,1,0,1)):
    w,h=im.size;r=np.random.RandomState(sem);c=Image.new('RGB',(w,h));d=ImageDraw.Draw(c)
    for _ in range(n):
        x=(zona[0]+r.rand()*(zona[1]-zona[0]))*w;y=(zona[2]+r.rand()*(zona[3]-zona[2]))*h;s=w*(.0008+.0022*r.rand()**3);k=.35+.65*r.rand();d.ellipse((x-s,y-s,x+s,y+s),fill=tuple(int(v*k) for v in(255,205,110)))
    g=c.filter(ImageFilter.GaussianBlur(w*.004));a=np.asarray(im).astype(float)+np.asarray(c)*.8+np.asarray(g)*2.2;return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def pone(f,c): f=f.convert('RGBA');f.alpha_composite(c);return f.convert('RGB')
def sombra(c,dx,dy,r,f):
    a=c.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(v*f));s=Image.new('RGBA',c.size,(3,5,12,0));s.putalpha(a);o=Image.new('RGBA',c.size);o.paste(s,(dx,dy));return o
def borde(c,lado,col,k=1.):
    """Luz de la luna en el contorno del lado indicado."""
    a=np.asarray(c).astype(float);al=a[...,3]/255;sh=np.roll(al,-lado*14,1);r=np.clip(al-sh,0,1);r=np.asarray(Image.fromarray((r*255).astype('uint8')).filter(ImageFilter.GaussianBlur(5)))/255.*al
    lum=.35+a[...,:3].mean(-1)/255*2.2;a[...,:3]+=np.array(col)*(r*lum*k)[...,None];return Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGBA')
def gente(W,H,el,ella,kat=None):
    """el / ella = (escala, x centro, y arriba) en proporción del lienzo"""
    L=Image.new('RGBA',(W,H))
    for f,(e,cx,y),lado,rx in(('c_el',el,1,.54),('c_ella',ella,-1,.45)):
        c=Image.open(AQUI+f+'.png');c=ImageEnhance.Brightness(c).enhance(1.16);c=borde(c,lado,(255,196,96),.9);h=int(H*e);w=int(h*c.width/c.height);c=c.resize((w,h),Image.LANCZOS)
        p=Image.new('RGBA',(W,H));p.paste(c,(int(cx*W-rx*w),int(y*H)))
        if kat and (k:=kat.get(f)):
            s,ang,kx,ky=k;q=Image.open(AQUI+'c_kat.png');q=q.crop(q.getbbox());kh=int(H*s);q=q.resize((int(kh*q.width/q.height),kh),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC);g=Image.new('RGBA',(W,H));g.paste(q,(int(kx*W-q.width/2),int(ky*H)));L.alpha_composite(g)
        L.alpha_composite(sombra(p,0,int(H*.01),int(H*.02),.75));L.alpha_composite(p)
    return L
def noche(W,H,cx,cy,r,n=70,zoom=1.25,ox=.5,oy=.25,blur=.0025):
    """Fondo realista: montañas con niebla y una luna dorada grande detrás de la pareja."""
    f=Image.open(AQUI+'fondo.png').convert('RGB');A=np.asarray(f).astype(float)
    # quita la luna pequeña: la tapa con cielo vecino difuminado
    m=Image.new('L',f.size);ImageDraw.Draw(m).ellipse((334-185,254-185,334+185,254+150),fill=255);m=np.asarray(m.filter(ImageFilter.GaussianBlur(22)))/255.
    cielo=np.roll(A,-250,1);cielo=np.asarray(Image.fromarray(cielo.astype('uint8')).filter(ImageFilter.GaussianBlur(30))).astype(float);cielo[:,:]=cielo[:,300:301]
    B=Image.fromarray((A*(1-m[...,None])+cielo*m[...,None]).astype('uint8'))
    e=max(W,H)/1024*zoom;B=B.resize((int(1024*e),)*2,Image.LANCZOS);x=int((B.width-W)*ox);y=int((B.height-H)*oy);B=B.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(H*blur))
    im=np.asarray(B).astype(float)*np.array([.60,.72,1.0])+np.array([1,4,13.])
    X,Y,R=W*cx,H*cy,H*r;yy,xx=np.mgrid[0:H,0:W].astype(float);d=np.hypot(xx-X,yy-Y)
    gl=np.exp(-np.clip(d-R,0,None)/(R*.33))[...,None];im=im+np.array([165,118,52.])*gl*.85
    l=f.crop((222,142,446,366)).resize((int(2*R),)*2,Image.LANCZOS).filter(ImageFilter.GaussianBlur(R*.006));L=Image.new('RGB',(W,H));L.paste(l,(int(X-R),int(Y-R)));L=np.asarray(L).astype(float)
    g=L.mean(-1,keepdims=True)/255.;L=(95+175*g**.9)*np.array([1.,.80,.47])
    mm=np.clip((R*.985-d)/(R*.02)+.5,0,1)[...,None];im=im*(1-mm)+L*mm
    return polvo(Image.fromarray(np.clip(im,0,255).astype('uint8')),n,7)
K={'c_el':(.62,24,.085,-.02),'c_ella':(.55,-26,.935,.07)}
def cuadro(S=1024,kat=K):return pone(noche(S,S,.5,.36,.33),gente(S,S,(1.06,.31,.06),(1.0,.70,.17),kat))
KW={'c_el':(.60,24,.205,.01),'c_ella':(.55,-26,.795,.08)}
def escena(W=1400,H=1138):return pone(noche(W,H,.5,.33,.30,90,1.0,.5,.35),gente(W,H,(.98,.36,.09),(.92,.655,.18),KW))
def icono():
    """Más cerca y con los ojos más claros, para que se lea en pequeño."""
    L=gente(1024,1024,(1.16,.285,-.005),(1.10,.715,.115));a=np.asarray(pone(noche(1024,1024,.5,.33,.33,40),L))/255.
    return Image.fromarray((np.clip(a**.84*1.05,0,1)*255).astype('uint8'))
def mascara():
    a=np.asarray(pone(noche(1024,1024,.5,.40,.31,40),gente(1024,1024,(.86,.35,.17),(.82,.655,.255))))/255.;return Image.fromarray((np.clip(a**.84*1.05,0,1)*255).astype('uint8'))
if __name__=='__main__':
    D=sys.argv[1]+'/';a=icono()
    for n,s in(('512',512),('192',192),('apple',180)):a.resize((s,s),Image.LANCZOS).save(f'{D}ninja-{n}.png',optimize=True)
    mascara().resize((512,512),Image.LANCZOS).save(D+'ninja-maskable-512.png',optimize=True)
    escena().resize((1120,910),Image.LANCZOS).save(D+'ninja-escena.jpg',quality=86)
    k=Image.open(AQUI+'c_ella.png');k=ImageEnhance.Brightness(k).enhance(1.25);k=borde(k,1,(255,196,96),.8);k.crop(k.getbbox()).resize((354,438),Image.LANCZOS).save(D+'ninja-espera.png',optimize=True)
