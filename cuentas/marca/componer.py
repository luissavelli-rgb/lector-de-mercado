# Crea los archivos de imagen de la app a partir de la pareja ninja: python3 componer.py CARPETA_docs
# pareja.jpg: hecha en Google Flow (Nano Banana 3). entrada.jpg: los dos como compañeros, para la pantalla de entrada. Las poses sueltas las recorta poses.py. Ver "Marca" en cuentas/LEEME.md
import os,sys
import numpy as np
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__))+'/'
F=Image.open(AQUI+'pareja.jpg').convert('RGB')
def luz(im,g=.84,k=1.05):
    """Aclara un poco, para que los ojos y los trajes se lean en pequeño."""
    a=np.asarray(im)/255.;return Image.fromarray((np.clip(a**g*k,0,1)*255).astype('uint8'))
def cuadro(x,y,l):return luz(F.crop((x,y,x+l,y+l)))
if __name__=='__main__':
    D=sys.argv[1]+'/';a=cuadro(545,105,1090)
    for n,s in(('512',512),('192',192),('apple',180)):a.resize((s,s),Image.LANCZOS).save(f'{D}ninja-{n}.png',optimize=True)
    cuadro(385,0,1420).resize((512,512),Image.LANCZOS).save(D+'ninja-maskable-512.png',optimize=True)   # margen para el recorte redondo de Android
    Image.open(AQUI+'entrada.jpg').save(D+'ninja-escena.jpg',quality=86)
