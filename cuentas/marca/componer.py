# Crea los íconos y la imagen de entrada de la app: python3 cuentas/marca/componer.py docs
# entrada.jpg: los dos ninjas como compañeros, con los brazos cruzados (Google Flow). Ver "Marca" en cuentas/LEEME.md
import os,sys
import numpy as np
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__))+'/'
F=Image.open(AQUI+'entrada.jpg').convert('RGB')
def cuadro(x,y,l):
    """Recorte cuadrado, un poco más claro para que los ojos se lean en pequeño."""
    a=np.asarray(F.crop((x,y,x+l,y+l)))/255.;return Image.fromarray((np.clip(a**.84*1.05,0,1)*255).astype('uint8'))
if __name__=='__main__':
    D=sys.argv[1]+'/';a=cuadro(200,35,565)
    # ninja-192.png es el nombre anterior: lo siguen pidiendo los avisos de un bot que no se haya reiniciado
    for n,s in(('equipo-512',512),('equipo-192',192),('ninja-192',192),('equipo-apple',180)):a.resize((s,s),Image.LANCZOS).save(f'{D}{n}.png',optimize=True)
    cuadro(110,0,760).resize((512,512),Image.LANCZOS).save(D+'equipo-maskable-512.png',optimize=True)   # margen para el recorte redondo de Android
    F.save(D+'ninja-escena.jpg',quality=86)
