# Une los renders con el fondo y crea los archivos de la app: python3 archivos.py CARPETA_docs
import sys;from compon import *
D=sys.argv[1]+'/'
m=Image.open('par.png');a=icono()
for n,s in(('512',512),('192',192),('apple',180)):a.resize((s,s),Image.LANCZOS).save(f'{D}ninja-{n}.png',optimize=True)
# maskable: cabezas dentro del círculo seguro
f=aro(fondo(1024,1024,480,500,370),480,500,370);f=f.convert('RGBA');f.alpha_composite(m.resize((900,900),Image.LANCZOS),(0,124));f=f.convert('RGB');f.resize((512,512),Image.LANCZOS).save(D+'ninja-maskable-512.png',optimize=True)
b=escena();w,h=b.size;b.crop((int(w*.10),0,int(w*.90),h)).save(D+'ninja-escena.jpg',quality=86)
k=Image.open('ella34.png');x0,y0,x1,y1=k.getbbox();k=k.crop((x0-6,y0-6,x1+6,y0+int((y1-y0)*.86)));k.thumbnail((400,420),Image.LANCZOS);k.save(D+'ninja-espera.png',optimize=True);print(k.size)
