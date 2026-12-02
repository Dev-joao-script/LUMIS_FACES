"""Render real sampled poses of new animations. GIF is a preview on a neutral background."""
from pathlib import Path
import numpy as np, json,sys
from PIL import Image
from motions import CLIPS
from preview import deform
from render import setup,render
src=Path(sys.argv[1]);pr=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
mesh=np.load(src/'mesh.npz');rg=np.load(src/'rig.npz');p,uv=[mesh[k] for k in ('p','uv')];f=np.load(src/'preview_faces.npy');ids,w,morph=[rg[k] for k in ('ids','w','morph')];setup(uv,(src/'diffuse.jpg').read_bytes());
for name,(dur,loop) in CLIPS.items():
 if name in ('CombatIdle','Attack','Run','Casting'):continue
 N=6 if name!='Dead' else 1; frames=[];raw=[]
 phases=np.linspace(0,1,N,endpoint=not loop) if name!='Dead' else [0.]
 if name=='Idle':phases=[0,.2,.4,.6,.7,.85]
 for u in phases:
  pp=deform(p,ids,w,morph,pr,name,u);im=render(pp,f,35,12).resize((320,320),Image.Resampling.LANCZOS);raw.append(im);bg=Image.new('RGB',im.size,(43,46,52));bg.paste(im,mask=im.getchannel('A'));frames.append(bg)
 delay=round(dur*1000/N);times=[delay]*N
 if not loop:times[-1]=max(350,delay)
 frames[0].save(out/f'{name}.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2)
 raw[0].save(out/f'{name}.webp',save_all=True,append_images=raw[1:],duration=times,loop=0,lossless=True)
 print(pr['character'],name,flush=True)
