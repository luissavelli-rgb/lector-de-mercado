# repinta una zona: python ojos.py base.png salida x0 y0 x1 y1 prompt.txt fuerza semillas [elipse 0-1]
import sys,torch,time
from diffusers import StableDiffusionXLImg2ImgPipeline as Q,DPMSolverMultistepScheduler as D
from PIL import Image,ImageDraw,ImageFilter
b=Image.open(sys.argv[1]).convert('RGB');out=sys.argv[2];x0,y0,x1,y1=map(int,sys.argv[3:7]);P=open(sys.argv[7]).read().split('---');F=float(sys.argv[8])
p=Q.from_pretrained('/tmp/sd/m',dtype=torch.bfloat16);p.scheduler=D.from_config(p.scheduler.config,use_karras_sigmas=True,algorithm_type='dpmsolver++');p.vae.to(torch.float32);p.vae.enable_tiling();p.vae.config.force_upcast=False
w,h=x1-x0,y1-y0;e=(880*880/(w*h))**.5;W,H=int(w*e)//64*64,int(h*e)//64*64
im=b.crop((x0,y0,x1,y1)).resize((W,H),Image.LANCZOS)
x=p.image_processor.preprocess(im)
for sd in sys.argv[9].split(','):
    g=torch.Generator().manual_seed(int(sd))
    with torch.inference_mode():
        z=p.vae.encode(x).latent_dist.mean*p.vae.config.scaling_factor
        l=p(prompt=P[0].strip(),negative_prompt=P[1].strip(),image=z.to(torch.bfloat16),strength=F,num_inference_steps=int(13/F),guidance_scale=6.,generator=g,output_type='latent').images
        o=p.image_processor.postprocess(p.vae.decode(l.float()/p.vae.config.scaling_factor).sample)[0]
    o.save(f'{out}-{sd}-zoom.png');m=Image.new('L',(w,h));k=int(min(w,h)*.10);ImageDraw.Draw(m).rounded_rectangle((k,k,w-k,h-k),k*2,fill=255);m=m.filter(ImageFilter.GaussianBlur(k*.45))
    r=b.copy();r.paste(o.resize((w,h),Image.LANCZOS),(x0,y0),m);r.save(f'{out}-{sd}.png');print('fin',sd,flush=True)
