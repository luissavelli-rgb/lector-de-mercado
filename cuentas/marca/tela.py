# Dibujo de brocado: olas japonesas (seigaiha), repetible
import os
import numpy as np
from PIL import Image
def olas(f,n=512):
    y,x=np.mgrid[0:n*2,0:n*2]/(n*2.);im=np.zeros((n*2,n*2));R=.25
    for fila in range(-1,10):
        cy=fila*.125
        for c in range(-1,4):
            cx=c*.5+(fila%2)*.25;d=np.hypot(x-cx,y-cy);m=d<R
            a=np.zeros_like(d)
            for k in(.97,.70,.43):a=np.maximum(a,np.clip(1-np.abs(d/R-k)/.055,0,1)**.6)
            a=np.maximum(a,(d/R<.14)*1.);im=np.where(m,a,im)
    Image.fromarray((im*255).astype('uint8')).resize((n,n),Image.LANCZOS).save(f)
olas(os.path.join(os.path.dirname(os.path.abspath(__file__)),'olas.png'))
