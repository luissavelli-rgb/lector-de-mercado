import sys;from escena import *
h=float(sys.argv[1]);W=int(sys.argv[2]);S=int(sys.argv[3]);limpia();M=materiales()
def g(ella,loc,rz,e):
    P=bpy.data.objects.new('P',None);bpy.context.collection.objects.link(P);arma_busto(ella,M,h,P);P.location=loc;P.rotation_euler=(0,0,math.radians(rz));P.scale=(e,)*3;return P
g(False,(-.92,1.35,.52),14,1.0);g(True,(.72,-.35,-.28),-12,.95)
luz('key',(-3.2,-6.5,3.4),(0,0,0),560,(1,.93,.82),2.4);luz('ojos',(1.5,-7,.3),(.3,0,0),150,(.8,.88,1),1.4)
luz('r1',(4.8,4,3),(.5,0,0),1700,(.55,.70,1),1.8);luz('r2',(-4.8,4,2.6),(-.8,0,0),1700,(1,.85,.55),1.8);luz('sep',(-.2,2.2,2.6),(.8,-.3,.3),260,(1,.85,.55),.8)
camara((0,-10.5,.15),(0,0,-.12),86);render('par.png',W,W,S)
