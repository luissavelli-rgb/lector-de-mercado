import numpy as np
from skimage.measure import marching_cubes
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def elip(x,y,z,c,r):
    a=(x-c[0])/r[0];b=(y-c[1])/r[1];d=(z-c[2])/r[2]
    k0=np.sqrt(a*a+b*b+d*d)+1e-9;k1=np.sqrt((a/r[0])**2+(b/r[1])**2+(d/r[2])**2)+1e-9
    return k0*(k0-1)/k1
def cono(x,y,z,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=d@d
    t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/L,0,1)
    return np.sqrt((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2+(z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def ruido(x,y,z,s=1.,semilla=0):
    r=np.random.RandomState(semilla);o=0
    for _ in range(5):
        f=r.normal(size=3);f/=np.linalg.norm(f);w=r.normal(size=3);p=r.rand(2)*6.28
        o=o+np.sin(s*(f[0]*x+f[1]*y+f[2]*z)*2.2+1.3*np.sin(s*(w[0]*x+w[1]*y+w[2]*z)+p[1])+p[0])
    return o/5
def rejilla(lo,hi,h):
    ax=[np.arange(l,u,h,dtype=np.float32) for l,u in zip(lo,hi)];return np.meshgrid(*ax,indexing='ij')
def malla(f,lo,h):
    v,c,_,_=marching_cubes(np.asarray(f,np.float32),0,spacing=(h,)*3);return v+np.array(lo),c[:,::-1]
