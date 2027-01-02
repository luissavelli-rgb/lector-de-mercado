import sys,numpy as np,onnxruntime as ort
from PIL import Image
m,f,o=sys.argv[1:4];im=Image.open(f).convert('RGB');s=ort.InferenceSession(m+'.onnx',providers=['CPUExecutionProvider'])
x=np.asarray(im.resize((1024,1024),Image.LANCZOS)).astype('float32')/255
x=(x-np.array([.485,.456,.406]))/np.array([.229,.224,.225]) if 'biref' in m else x-.5
r=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('float32')})
r=(r[-1] if 'biref' in m else r[0]).squeeze()
if 'biref' in m:r=1/(1+np.exp(-r))
r=(r-r.min())/(r.max()-r.min());a=Image.fromarray((r*255).astype('uint8')).resize(im.size,Image.LANCZOS);im.putalpha(a);im.save(o)
