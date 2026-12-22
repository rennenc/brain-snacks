import sys,numpy as np,onnxruntime as ort
from PIL import Image
two=Image.open('img/two.webp').convert('RGB')
print(two.size)
crops={'run':two.crop((185,20,790,545)),'sit':two.crop((1280,60,1790,520)),'bag':Image.open('img/bag.png').convert('RGB'),
 'peek':Image.open('img/bag.png').convert('RGB').crop((140,85,416,335))}
o=ort.SessionOptions(); o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False; o.intra_op_num_threads=4
s=ort.InferenceSession('model/BiRefNet-general-epoch_244.onnx',o)
n=s.get_inputs()[0].name
for k,im in [(q,crops[q]) for q in sys.argv[1:]]:
    x=np.asarray(im.resize((1024,1024),3),np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    y=s.run(None,{n:x})[-1][0,0]; y=1/(1+np.exp(-y)) if y.min()<0 or y.max()>1 else y
    a=Image.fromarray((y*255).astype('uint8')).resize(im.size,3)
    im.putalpha(a); im.save(f'cut/{k}.png')
    bg=Image.new('RGBA',im.size,(255,90,200,255)); bg.alpha_composite(im); bg.save(f'cut/{k}_v.png'); print(k,flush=True)
