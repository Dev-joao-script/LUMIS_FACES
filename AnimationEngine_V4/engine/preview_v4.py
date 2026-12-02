"""Reference render of the V4 curves, Linux EGL. Prepared NPZ inputs from build.py."""
import os
os.environ.setdefault('SFNL_RENDER_SIZE','448')
from pathlib import Path
import numpy as np,json,sys
from PIL import Image,ImageDraw
from preview import deform
from motions import CLIPS
from render import setup,render
src=Path(sys.argv[1]);pr=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
mesh=np.load(src/'mesh.npz');rg=np.load(src/'rig.npz');p,uv=[mesh[k] for k in ('p','uv')];f=np.load(src/'preview_faces.npy');ids,w,morph=[rg[k] for k in ('ids','w','morph')];setup(uv,(src/'diffuse.jpg').read_bytes())
# Chronological samples, including blink and impact key phases. GIF neutral BG; WebP alpha.
sheet=Image.new('RGB',(5*220,len(CLIPS)*245),(43,46,52));draw=ImageDraw.Draw(sheet)
for i,(name,(dur,loop)) in enumerate(CLIPS.items()):
 if name=='Dead':phases=np.array([0.])
 elif name in ('CombatIdle','Idle','CriticalIdle'):phases=np.unique(np.r_[np.arange(12)/12,.58,.60,.62])
 else:phases=np.linspace(0,1,12,endpoint=not loop)
 raw=[];frames=[]
 for u in phases:
  im=render(deform(p,ids,w,morph,pr,name,float(u)),f,35,12);raw.append(im);bg=Image.new('RGB',im.size,(43,46,52));bg.paste(im,mask=im.getchannel('A'));frames.append(bg)
 times=np.maximum(20,np.rint(np.diff(np.r_[phases,1.])*dur*1000)).astype(int).tolist()
 if not loop:times[-1]=350
 frames[0].save(out/f'{name}.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2)
 raw[0].save(out/f'{name}.webp',save_all=True,append_images=raw[1:],duration=times,loop=0,lossless=True)
 for k,j in enumerate(np.linspace(0,len(frames)-1,5,dtype=int)):
  im=frames[j].resize((220,220),Image.Resampling.LANCZOS);sheet.paste(im,(k*220,i*245+22));draw.text((k*220+5,i*245+4),f'{name} {phases[j]:.2f}',fill='white')
 sheet.save(out/'comparacao.jpg',quality=92)
 print(pr['character'],name,'rendered',flush=True)
