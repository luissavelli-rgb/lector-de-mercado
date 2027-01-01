# Une los renders con el fondo y crea los archivos de la app: python3 archivos.py CARPETA_docs
import sys;from compon import *
D=sys.argv[1]+'/'
m=Image.open('par.png');a=pone(fondo(1024,1024,520,470,450),m)
for n,s in(('512',512),('192',192),('apple',180)):a.resize((s,s),Image.LANCZOS).save(f'{D}ninja-{n}.png',optimize=True)
# maskable: cabezas dentro del círculo seguro
f=fondo(1024,1024,520,500,430);p=m.resize((850,850),Image.LANCZOS);c=Image.new('RGBA',(1024,1024));c.paste(p,(100,174));c.paste(p.crop((0,0,1,850)).resize((100,850)),(0,174))
c.paste(p.crop((849,0,850,850)).resize((74,850)),(950,174));f=pone(f,c);f.resize((512,512),Image.LANCZOS).save(D+'ninja-maskable-512.png',optimize=True)
e=Image.open('esc.png');w,h=e.size;b=pone(fondo(w,h,w//2,int(h*.36),int(h*.27)),e);b.crop((int(w*.10),0,int(w*.90),h)).save(D+'ninja-escena.jpg',quality=86)
k=Image.open('ella34.png');x0,y0,x1,y1=k.getbbox();k=k.crop((x0-6,y0-6,x1+6,y0+int((y1-y0)*.86)));k.thumbnail((400,420),Image.LANCZOS);k.save(D+'ninja-espera.png',optimize=True);print(k.size)
