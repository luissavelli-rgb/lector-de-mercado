from PIL import Image,ImageDraw,ImageFilter
import numpy as np
S=2
def up(f):return Image.open(f).convert('RGB').resize((1664,2048),Image.LANCZOS)
t=Image.open('c_tig.png');t=t.crop(t.getbbox());g=np.asarray(t).astype(float);l=g[...,:3].mean(-1,keepdims=True)/255
g[...,:3]=np.clip(l**1.15*np.array([262,196,92.])+l**5*np.array([0,40,90]),0,255);t=Image.fromarray(g.astype('uint8'),'RGBA')
def medalla(im,cx,cy,w,sx,ang):
    h=int(w*t.height/t.width);q=t.resize((int(w*sx),h),Image.LANCZOS).rotate(ang,expand=True,resample=Image.BICUBIC);x,y=int(cx-q.width/2),int(cy-q.height/2)
    s=Image.new('L',im.size);s.paste(q.getchannel('A'),(x+5,y+10));s=s.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.8));im.paste((4,4,6),(0,0),s);im.paste(q,(x,y),q)
def lija(im,poli,br):
    """cuero liso bajo la medalla"""
    m=Image.new('L',im.size);ImageDraw.Draw(m).polygon([(a*S,b*S) for a,b in poli],fill=255);m=m.filter(ImageFilter.GaussianBlur(12));W,H=im.size;yy,xx=np.mgrid[0:H,0:W];cx=np.mean([p[0] for p in poli])*S;cy=min(p[1] for p in poli)*S+150
    s=18+br*np.exp(-((xx-cx)/150.)**2-((yy-cy)/200.)**2);r=np.random.RandomState(1).normal(0,1,(H,W));s=s+np.asarray(Image.fromarray(np.clip(128+r*40,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5))).astype(float)*.16-20
    im.paste(Image.fromarray(np.clip(np.stack([s,s*.97,s*1.04],-1),0,255).astype('uint8')),(0,0),m)
# ella
a=up('t-ella4-base.png');c=up('tellc-2.png');z=Image.new('L',a.size);d=ImageDraw.Draw(z)
for p in([(262,385),(345,395),(335,620),(300,780),(290,985),(205,965),(205,780),(225,600)],[(500,380),(575,395),(575,620),(595,800),(592,985),(530,985),(495,800),(468,640)]):d.polygon([(x*S,y*S) for x,y in p],fill=255)
z=z.filter(ImageFilter.GaussianBlur(9));lija(a,[(318,742),(478,700),(500,800),(528,1024),(290,1024),(300,800)],24);medalla(a,405*S,868*S,148*S,.95,2)
h=Image.blend(up('t-ella4-base.png'),c,.65);a.paste(h,(0,0),z);a.save('v_ella.png')
# él
b=up('tel-1.png');o=b.copy();lija(b,[(405,775),(470,785),(510,790),(560,772),(640,765),(650,860),(625,960),(520,1010),(440,985),(412,900)],26);medalla(b,524*S,893*S,186*S,.92,-3)
# conserva la cadena
k=Image.new('L',b.size);ImageDraw.Draw(k).line([(x*S,y*S) for x,y in((413,632),(432,700),(465,755),(500,775),(535,762),(565,700),(580,640),(575,595))],fill=255,width=44);k=k.filter(ImageFilter.GaussianBlur(5));b.paste(o,(0,0),k);b.save('v_el.png')
o=Image.new('RGB',(1480,900));o.paste(b.resize((731,900)),(0,0));o.paste(a.resize((731,900)),(740,0));o.save('q.png')
