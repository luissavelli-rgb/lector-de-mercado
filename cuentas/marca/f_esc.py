import sys;from figura import *
h=float(sys.argv[1]);W=int(sys.argv[2]);S=int(sys.argv[3]);limpia();M=materiales()
A=figura(True,M,h,.024);A.location=(-2.45,0,0);A.rotation_euler=(0,0,math.radians(20))
B=figura(False,M,h,.024);B.location=(2.45,.3,0);B.rotation_euler=(0,0,math.radians(-20))
ver=mat('ver',(.004,.20,.085),.12,coat=1);roj=mat('roj',(.34,.010,.022),.12,coat=1)
def vela(x,y,z,w,al,m,mecha=1.2):
    for zz in(z-.10,):o=prim('cube',M['oro'],None,(x,y,zz-.25),esc=(w/2+.035,w/2+.035,.07),size=2);biselar(o,.02)
    c=prim('cube',m,None,(x,y,z-al/2),esc=(w/2,w/2,al/2),size=2);biselar(c,.10);bpy.context.view_layer.objects.active=c
    if mecha:prim('cylinder',M['oro'],None,(x,y,z+mecha/2),vertices=24,radius=.09,depth=mecha+.4)
vela(-2.45,-.3,-12.4,4.0,9,ver,0);vela(2.45,0,-12.4,4.0,9,ver,0)
for x,y,z,m,k in((0,1.5,-13.8,roj,1.6),(-7.6,1.2,-13.2,roj,1.5),(7.6,1.4,-12.9,ver,1.7),(-10.6,2.2,-11.4,ver,1.6),(10.8,2.4,-11.6,roj,1.5),(-13.8,3,-12.6,roj,1.4),(14,3,-10.8,ver,1.4)):vela(x,y,z,2.1,9,m,k)
luz('key',(-9,-18,6),(0,0,-5),5200,(1,.93,.82),6);luz('ojos',(1,-16,0),(0,0,-1),1100,(.8,.88,1),3)
luz('r1',(12,10,5),(3,0,-5),9000,(.55,.70,1),5);luz('r2',(-12,10,5),(-3,0,-5),9000,(1,.85,.55),5);luz('luna',(0,9,2),(0,0,-5),5000,(1,.9,.65),6)
camara((0,-40,-7.6),(0,0,-5.9),60);render('esc.png',W,int(W*.65),S)
