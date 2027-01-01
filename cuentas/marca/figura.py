from escena import *
from cuerpo import cuerpo
def figura(ella,M,h,hb):
    P=bpy.data.objects.new('P',None);bpy.context.collection.objects.link(P);C=bpy.data.objects.new('C',None);bpy.context.collection.objects.link(C);C.parent=P
    C.rotation_euler=(0,0,math.radians(8 if ella else -8))
    arma_busto(ella,M,hb,C,True)
    A=dict(traje='negro',faja='faja',cordon='negro2',solapa='negro2',filo='oro',pantalon='negro',vendas='venda',botas='cuero',manos='cuero')
    M['faja']=mat('faja',(.36,.195,.028),.5,sheen=.3,tela=.3,escala=40);M['venda']=mat('venda',(.030,.033,.048),.8,sheen=.2,tela=.4)
    for k,v in cuerpo(ella,h).items():obj(k,v,M[A[k]],P)
    if ella: katana(M,P,(0,-1.42,-6.2),(0,0,0),1.28);prim('cylinder',M['cuero'],P,(0,-1.42,-9.2),esc=(1,.7,1),vertices=40,radius=.105,depth=6.0);prim('cylinder',M['oro'],P,(0,-1.42,-12.15),esc=(1,.7,1),vertices=40,radius=.115,depth=.3)
    else:
        katana(M,P,(1.32,-.52,-4.98),Vector((-.42,-.80,.36)).to_track_quat('Z','Y').to_euler(),1.45)
    
    return P
