# python gen.py salida ancho alto pasos semilla prompt.txt [imagen fuerza]
import sys,time,torch
from diffusers import StableDiffusionXLPipeline,StableDiffusionXLImg2ImgPipeline,DPMSolverMultistepScheduler
from PIL import Image
out,W,H,S,seed,pf=sys.argv[1],*map(int,(sys.argv[2],sys.argv[3],sys.argv[4],0)),sys.argv[6]
P=open(pf).read().split('---');t=time.time()
p=StableDiffusionXLPipeline.from_pretrained('/tmp/sd/m',dtype=torch.bfloat16,low_cpu_mem_usage=True)
if len(sys.argv)>7:p=StableDiffusionXLImg2ImgPipeline(**p.components)
p.scheduler=DPMSolverMultistepScheduler.from_config(p.scheduler.config,use_karras_sigmas=True,algorithm_type='dpmsolver++')
p.unet.to(memory_format=torch.channels_last);p.vae.to(torch.float32);p.vae.enable_tiling()
print('carga',time.time()-t,flush=True)
k=dict(width=W,height=H)
if len(sys.argv)>7:
    p.vae.config.force_upcast=False;x=p.image_processor.preprocess(Image.open(sys.argv[7]).convert('RGB').resize((W,H)))
    with torch.inference_mode():z=p.vae.encode(x).latent_dist.mean*p.vae.config.scaling_factor
    k=dict(image=z.to(torch.bfloat16),strength=float(sys.argv[8]))
with torch.inference_mode():
  for sd in sys.argv[5].split(','):
    t=time.time();g=torch.Generator().manual_seed(int(sd))
    l=p(prompt=P[0].strip(),prompt_2=(P[2].strip() if len(P)>2 else None),negative_prompt=P[1].strip(),num_inference_steps=S,guidance_scale=6.0,generator=g,output_type='latent',**k).images
    l=l.float()/p.vae.config.scaling_factor;im=p.vae.decode(l).sample
    p.image_processor.postprocess(im)[0].save(f'{out}-{sd}.png');print('fin',sd,time.time()-t,flush=True)
