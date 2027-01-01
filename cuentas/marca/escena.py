import os
import bpy,sys,math,numpy as np,pickle
from mathutils import Vector
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,col,rug=.6,metal=0,sheen=0,tela=0,coat=0,sss=0,escala=60):
    M=bpy.data.materials.new(n);M.use_nodes=True;nt=M.node_tree;b=nt.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rug;I['Metallic'].default_value=metal
    I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.45;I['Sheen Tint'].default_value=(.55,.65,1,1);I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.10,.035,.018);I['Subsurface Scale'].default_value=.6
    if tela:
        co=nt.nodes.new('ShaderNodeTexCoord');w1=nt.nodes.new('ShaderNodeTexWave');w2=nt.nodes.new('ShaderNodeTexWave');a=nt.nodes.new('ShaderNodeMath');bu=nt.nodes.new('ShaderNodeBump')
        w1.bands_direction='X';w2.bands_direction='Z'
        for w in(w1,w2):w.inputs['Scale'].default_value=escala;w.inputs['Distortion'].default_value=.6;nt.links.new(co.outputs['Object'],w.inputs['Vector']);
        a.operation='MAXIMUM';nt.links.new(w1.outputs['Fac'],a.inputs[0]);nt.links.new(w2.outputs['Fac'],a.inputs[1])
        bu.inputs['Strength'].default_value=tela;bu.inputs['Distance'].default_value=.006;nt.links.new(a.outputs[0],bu.inputs['Height']);nt.links.new(bu.outputs[0],I['Normal'])
    return M
def seda(n,col,rug=.38,dib=.5,esc=1.1,oro=0,col2=None,sheen=.25):
    """Seda con brocado tono sobre tono; con oro=1 el dibujo es hilo dorado."""
    M=mat(n,col,rug,sheen=sheen);nt=M.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links
    co=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(esc,esc,esc);L.new(co.outputs['Object'],mp.inputs[0])
    t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'olas.png'),check_existing=True);t.image.colorspace_settings.name='Non-Color';t.projection='BOX';t.projection_blend=.25;L.new(mp.outputs[0],t.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';L.new(t.outputs[0],mx.inputs['Factor']);mx.inputs[6].default_value=(*col,1);mx.inputs[7].default_value=(*(col2 or col),1);L.new(mx.outputs[2],b.inputs['Base Color'])
    rr=nt.nodes.new('ShaderNodeMapRange');L.new(t.outputs[0],rr.inputs[0]);rr.inputs[3].default_value=rug;rr.inputs[4].default_value=rug*(1-dib);L.new(rr.outputs[0],b.inputs['Roughness'])
    if oro:L.new(t.outputs[0],b.inputs['Metallic'])
    bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.09;bu.inputs['Distance'].default_value=.008;L.new(t.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal']);return M
def matpiel(ella):
    M=mat('piel'+str(ella),(.5,.3,.2),.40,sss=.16);nt=M.node_tree;a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='tono';nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);return M
def maquilla(o,v,E,ella):
    """Tono de piel con sombra de ojos, delineado y rubor."""
    base=np.array((.66,.375,.24) if ella else (.50,.27,.16));ax=np.abs(v[:,0]);u=ax-E['ex'];w=v[:,2]-E['ez'];c,s=math.cos(E['t']),math.sin(E['t']);U=u*c+w*s;W=-u*s+w*c
    q=np.clip(1-(U/E['a'])**2,0,1);up=E['hu']*q*(1+.25*U/E['a']);dn=-E['hl']*q*(1-.25*U/E['a']);fr=v[:,1]<-.5
    al=np.clip((U/E['a']+1.15)/2.1,0,1)
    d=W-up;som=np.exp(-np.clip(d,0,None)/(.075 if ella else .04))*(d>-.03)*np.exp(-np.clip(np.abs(U)-E['a'],0,None)**2/.004)*fr*(.35+.65*al)
    lin=np.exp(-(np.abs(d)/.014)**2)*(np.abs(U)<E['a']*1.08)*fr
    lo=np.exp(-(np.abs(W-dn)/.016)**2)*(np.abs(U)<E['a'])*fr*al
    rub=np.exp(-((ax-.52)**2/.03+(v[:,2]+.20)**2/.02))*fr
    col=np.tile(base,(len(v),1));mez=lambda col,c2,k:col*(1-k[:,None])+np.array(c2)*k[:,None]
    col=mez(col,(.20,.075,.04) if ella else (.30,.15,.09),som*(.85 if ella else .45));col=mez(col,(.62,.20,.15),rub*(.45 if ella else .12));col=mez(col,(.012,.007,.006),lin*(.25+.75*al)*(1 if ella else .55));col=mez(col,(.05,.02,.015),lo*(.75 if ella else .3))
    at=o.data.color_attributes.new('tono','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[col,np.ones(len(v))].astype(np.float32).ravel())
def matojo(ella):
    M=bpy.data.materials.new('ojo');M.use_nodes=True;nt=M.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links
    co=nt.nodes.new('ShaderNodeTexCoord');se=nt.nodes.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Object'],se.inputs[0])
    cb=nt.nodes.new('ShaderNodeCombineXYZ');L.new(se.outputs[0],cb.inputs[0]);L.new(se.outputs[2],cb.inputs[1]);ln=nt.nodes.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(cb.outputs[0],ln.inputs[0])
    at=nt.nodes.new('ShaderNodeMath');at.operation='ARCTAN2';L.new(se.outputs[0],at.inputs[0]);L.new(se.outputs[2],at.inputs[1])
    c2=nt.nodes.new('ShaderNodeCombineXYZ');L.new(at.outputs[0],c2.inputs[0]);nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;nz.inputs['Detail'].default_value=5;L.new(c2.outputs[0],nz.inputs['Vector'])
    ad=nt.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L.new(nz.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.10;sb=nt.nodes.new('ShaderNodeMath');sb.operation='SUBTRACT';L.new(ln.outputs['Value'],sb.inputs[0]);sb.inputs[1].default_value=.05;L.new(sb.outputs[0],ad.inputs[2])
    r=nt.nodes.new('ShaderNodeValToRGB');L.new(ad.outputs[0],r.inputs[0]);e=r.color_ramp;e.elements[0].position=.20;e.elements[0].color=(.002,.001,.001,1);e.elements[1].position=.235;e.elements[1].color=(.52,.23,.06,1) if ella else (.050,.020,.009,1)
    for p,c in((.38,(.30,.11,.025,1) if ella else (.030,.012,.006,1)),(.49,(.06,.02,.008,1) if ella else (.010,.005,.003,1)),(.53,(.03,.012,.01,1)),(.565,(.78,.74,.72,1)),(.95,(.70,.52,.48,1))):x=e.elements.new(p);x.color=c
    L.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.25;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02;b.inputs['Coat IOR'].default_value=1.45
    return M
def obj(n,vf,M,padre=None,suave=True):
    v,f=vf;me=bpy.data.meshes.new(n);me.from_pydata([],[],[]);me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());me.loops.add(len(f)*3);me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype=np.int32));me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(M);o.parent=padre
    if suave:
        s=o.modifiers.new('s','LAPLACIANSMOOTH') if False else o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=3
    return o
def pelos(n,cs,M,padre):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=1;cu.bevel_resolution=1
    for pts,rs in cs:
        s=cu.splines.new('POLY');s.points.add(len(pts)-1)
        for p,q,r in zip(s.points,pts,rs):p.co=(*q,1);p.radius=r
    o=bpy.data.objects.new(n,cu);cu.materials.append(M);bpy.context.collection.objects.link(o);o.parent=padre;return o
def prim(tipo,M,padre,loc,rot=(0,0,0),esc=(1,1,1),**k):
    getattr(bpy.ops.mesh,'primitive_'+tipo+'_add')(**k);o=bpy.context.object;o.location=loc;o.rotation_euler=rot;o.scale=esc;o.data.materials.append(M);o.parent=padre
    for p in o.data.polygons:p.use_smooth=True
    return o
def biselar(o,w):
    b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=3
def luz(n,loc,hacia,pot,col,tam):
    l=bpy.data.lights.new(n,'AREA');l.energy=pot;l.color=col;l.size=tam;o=bpy.data.objects.new(n,l);o.location=loc;o.rotation_euler=(Vector(hacia)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def camara(loc,hacia,lente=70):
    c=bpy.data.cameras.new('c');c.lens=lente;o=bpy.data.objects.new('c',c);o.location=loc;o.rotation_euler=(Vector(hacia)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;return o
def render(salida,w,h,m=48,transp=True):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=m;s.cycles.use_denoising=True;s.cycles.device='CPU';s.render.film_transparent=transp;s.render.resolution_x=w;s.render.resolution_y=h;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.filepath=salida;s.cycles.max_bounces=6
    if not s.world:s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.16,.35,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
    bpy.ops.render.render(write_still=True)
def materiales():
    return dict(negro=seda('negro',(.0085,.009,.014),.60,.42,1.5,col2=(.016,.017,.026)),negro2=seda('negro2',(.010,.011,.018),.54,.35,2.0,col2=(.016,.017,.026)),
      brocado=seda('brocado',(.010,.010,.015),.40,.35,2.1,oro=1,col2=(.80,.52,.15)),faja=seda('faja',(.38,.20,.035),.42,.45,1.7,oro=1,col2=(.90,.62,.22)),
      oro=mat('oro',(.90,.60,.20),.20,metal=1),pelo=mat('pelo',(.012,.007,.006),.35),cuero=mat('cuero',(.012,.010,.011),.25,coat=.5),laca=mat('laca',(.008,.007,.009),.12,coat=1),blanco=mat('claro',(1.,.80,.40),.2,metal=.8),
      forro=seda('forro',(.012,.030,.115),.45,.35,.9,oro=1,col2=(.42,.27,.08)))
# ---- arma el busto completo
def arma_busto(ella,M,h,padre,cuerpo=False):
    from busto import busto
    ms,E=busto(ella,h,cuerpo)
    piel=matpiel(ella)
    asig=dict(filomas=M['oro'],piel=piel,mascara=M['negro2'],venda=M['negro2'],capucha=M['negro'],ribete=M['oro'],cuello=M['negro2'],traje=M['negro'],solapa=M['brocado'],filo=M['oro'])
    for k,vf in ms.items():
        o=obj(k,vf,asig[k],padre)
        if k=='piel':maquilla(o,vf[0],E,ella)
    oj=matojo(ella)
    R=np.random.RandomState(4)
    for s in(-1,1):
        o=prim('uv_sphere',oj,padre,(s*E['ex'],E['cy'],E['ez']),esc=(E['r'],)*3,rot=(math.radians(2),0,0),segments=64,ring_count=32)
        # línea y pestañas de arriba, cejas
        def p3(u,w,ext=0):
            c,sn=math.cos(E['t']),math.sin(E['t']);x=u*c-w*sn;z=u*sn+w*c;rr=E['r']*1.10+ext;yy=-math.sqrt(max(rr*rr-x*x-z*z,.0005));return Vector((s*(E['ex']+x),E['cy']+yy,E['ez']+z))
        up=lambda u:E['hu']*(1-(u/E['a'])**2)*(1+.25*u/E['a']);dn=lambda u:-E['hl']*(1-(u/E['a'])**2)*(1-.25*u/E['a'])
        us=np.linspace(-.97,.99,26)*E['a'];g=.0145 if ella else .0070
        cs=[([p3(u,up(u)+.004,.004) for u in us],[g*(.35+.65*(k/25)) for k in range(26)])]
        for u in np.linspace(-.75,.98,46 if ella else 24)*E['a']:
            f=(u/E['a']+1)/2;L=(.050+.085*f)*(1 if ella else .42);a=p3(u,up(u)+.004,.006);d=Vector((s*(.10+.75*f*f)*1.0,-.75,.35+.35*f)).normalized()
            cs.append(([a,a+d*L*.55,a+d*L*.85+Vector((0,0,L*.28)),a+d*L+Vector((0,0,L*.6))],[.0042,.0036,.002,.0005]))
        for u in np.linspace(-.3,.95,16)*E['a']:
            a=p3(u,dn(u)-.002,.004);d=Vector((s*.25,-.8,-.5)).normalized();L=.022;cs.append(([a,a+d*L],[.0016,.0004]))
        for _ in range(520 if ella else 620):
            f=R.rand();x=.125+f*(.43 if ella else .44);z=E['ez']+(.215 if ella else .195)+(.034+.040*math.sin(f*math.pi)-.045*f+.016 if ella else .03+.055*math.sin(min(f*1.25,1)*math.pi*.55)-.15*max(0,f-.6)**1.2);gr=(.021 if ella else .034)*(1-f*.75)*(.6+min(f*5,1)*.4);z+=R.uniform(-1,1)*gr
            cs.append(('ceja',s*x,z,f,R.uniform(.05,.075)*(1 if ella else 1.1)))
        yield_c=[c for c in cs if c[0]!='ceja'];ce=[c for c in cs if c[0]=='ceja']
        # proyecta las cejas sobre la piel
        from scipy.spatial import cKDTree
        v=ms['piel'][0];fr=v[v[:,1]<-.4];T=cKDTree(fr[:,[0,2]])
        def sup(x,z):
            _,i=T.query([x,z],k=4);return fr[i,1].min()
        for _,x,z,f,L in ce:
            an=math.radians((36-50*min(f*1.4,1) if ella else 50-55*min(f*1.5,1))+R.uniform(-5,5));p=[]
            for t in(0,.5,1):
                xx=x+s*math.cos(an)*L*t;zz=z+math.sin(an)*L*t-(.012*t*t);p.append(Vector((xx,sup(xx,zz)-.008-.004*t,zz)))
            yield_c.append((p,[.0034,.0030,.0005]))
        pelos('pelo',yield_c,M['pelo'],padre)
    # emblema: una vela en la frente
    y=-1.145;z=.93
    d=prim('cylinder',M['oro'],padre,(0,y+.19,z+.06),rot=(math.radians(62),0,0),vertices=64,radius=.15,depth=.05);biselar(d,.012)
    e=bpy.data.objects.new('emb',None);bpy.context.collection.objects.link(e);e.parent=padre;e.location=(0,y+.165,z+.073);e.rotation_euler=(math.radians(-28),0,0)
    i=prim('cylinder',M['negro2'],e,(0,0,0),rot=(math.radians(90),0,0),vertices=64,radius=.118,depth=.03)
    c=prim('cube',M['blanco'],e,(0,-.022,0),esc=(.034,.014,.046),size=2);biselar(c,.1)
    prim('cylinder',M['blanco'],e,(0,-.022,0),vertices=16,radius=.010,depth=.19)
    return E
def katana(M,padre,loc,rot,L=1.5):
    e=bpy.data.objects.new('kat',None);bpy.context.collection.objects.link(e);e.parent=padre;e.location=loc;e.rotation_euler=rot
    prim('cylinder',M['cuero'],e,(0,0,L/2),esc=(1,.75,1),vertices=40,radius=.082,depth=L)
    n=int(L/.13)
    for k in range(n):
        for s in(-1,1):prim('torus',M['negro2'],e,(0,0,.1+k*.13),rot=(s*.55,0,0),esc=(1,.8,1),major_radius=.088,minor_radius=.014,major_segments=32,minor_segments=8)
    prim('cylinder',M['oro'],e,(0,0,0),vertices=64,radius=.25,depth=.045);prim('cylinder',M['oro'],e,(0,0,L),esc=(1,.8,1),vertices=40,radius=.095,depth=.08)
    prim('cylinder',M['laca'],e,(0,0,-1.6),esc=(1,.7,1),vertices=40,radius=.1,depth=3.2)
