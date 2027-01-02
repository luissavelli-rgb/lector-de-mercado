# Recorta las poses de las láminas de Google Flow (fondo gris liso) y crea docs/ninja-pose-*.webp. T es la carpeta con las capturas de las láminas.
import glob,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
T='/tmp/claude-tool-results/87964827-d371-5372-9d13-b7dd63837541/'
# nombre: (archivo, punto dentro de la figura, x0,x1)
P={'el-guardia':('eccd2d9c',(300,420),0,600),'el-vigila':('dfb9d046',(300,420),0,560),'el-paciente':('daa83981',(210,420),0,420),'el-senala':('318fbf10',(450,420),240,780),
'ella-calma':('6e21b42b',(290,420),0,600),'ella-alto':('3f3ce8c4',(400,420),100,600),'ella-ensena':('18cefe37',(300,440),30,540),'ella-guardia':('497c4033',(320,420),100,560),
'juntos':('f0f8d048',(200,420),0,637),'saludo':('c5cd69cc',(200,420),0,764)}
for n,(f,(px,py),x0,x1) in P.items():
    im=Image.open(glob.glob(T+f'*{f}.png')[0]).convert('RGB');a=np.asarray(im).astype(float);bg=np.median(a[2:12,x0+10:x1-10].reshape(-1,3),0)
    d=np.abs(a-bg).max(-1);sat=a.max(-1)-a.min(-1);fondo=(d<22)&(sat<12)
    l,k=N.label(fondo);s=N.sum(fondo,l,range(1,k+1));fondo=np.isin(l,[i+1 for i in range(k) if s[i]>60])
    fig,k=N.label(~fondo);ids=[fig[py,px]]+([fig[420,550]] if n=='saludo' else []);m=np.isin(fig,ids);m=m&True
    bd=m&N.binary_dilation(~m,iterations=2);L=a.mean(-1);al=m.astype(float);al[bd]=np.clip((bg.mean()-L[bd])/(bg.mean()-60),0,1)
    b=a.copy();A=al[...,None];b=np.where((al>0.02)[...,None]&(al<1)[...,None],np.clip((a-bg*(1-A))/np.maximum(A,.02),0,255),a)
    b=np.clip((b/255)**.82*1.06,0,1)*255                       # más claro: el fondo de la app es azul oscuro
    r=np.clip(al-np.roll(al,10,1)*np.roll(al,3,0),0,1);r=N.gaussian_filter(r,2)*al;b=np.clip(b+r[...,None]*np.array([120,88,40]),0,255)   # luz dorada en el borde
    o=Image.fromarray(np.dstack([b,al*255]).astype('uint8'),'RGBA');o=o.crop(o.getbbox());h=440;o=o.resize((round(o.width*h/o.height),h),Image.LANCZOS);o.save(f'docs/ninja-pose-{n}.webp',quality=84,method=6)
