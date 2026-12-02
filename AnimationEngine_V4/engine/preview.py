"""Reference renderer for Linux EGL; GLB files are portable. Preview poses use shared motion evaluator."""
from pathlib import Path
import numpy as np, json, sys
from PIL import Image,ImageDraw
from motions import CLIPS,evaluate
from render import setup,render

def deform(p,ids,w,morph,pr,name,u):
 _,G,m=evaluate(pr,name,u);iv=np.repeat(np.eye(4)[None],len(G),axis=0);iv[:,:3,3]=-np.asarray(pr['joints']);mat=(G@iv).astype('f4'); pp=p.copy()
 for k in range(4):pp+=m[k]*morph[k]
 out=np.zeros_like(p)
 for k in range(4):
  for start in range(0,len(p),100000):
   sl=slice(start,start+100000);t=mat[ids[sl,k]];out[sl]+=w[sl,k,None]*(np.einsum('nij,nj->ni',t[:,:3,:3],pp[sl])+t[:,:3,3])
 return out
if __name__=='__main__':
 src=Path(sys.argv[1]);pr=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True);mesh=np.load(src/'mesh.npz');rg=np.load(src/'rig.npz');p,uv,f=[mesh[k] for k in ('p','uv','f')];f=np.load(src/'preview_faces.npy');ids,w,morph=[rg[k] for k in ('ids','w','morph')];setup(uv,(src/'diffuse.jpg').read_bytes()); sheet=Image.new('RGB',(4*300,len(CLIPS)*320),(37,40,45));d=ImageDraw.Draw(sheet)
 for i,(name,(dur,loop)) in enumerate(CLIPS.items()):
  frames=[]
  for k,u in enumerate([0,.22,.44,.72] if name=='Attack' else ([0,.25,.6,.75] if name=='CombatIdle' else [0,.25,.5,.75])):
   pp=deform(p,ids,w,morph,pr,name,u); im=render(pp,f,35,12); im=im.resize((300,300),Image.Resampling.LANCZOS);frames.append(im);sheet.paste(im,(k*300,i*320+20),im);d.text((k*300+8,i*320+3),f'{name} {u:.2f}',fill='white')
  frames[0].save(out/f'{name}_amostras.webp',save_all=True,append_images=frames[1:],duration=round(dur*1000/4),loop=0,lossless=True)
 sheet.save(out/'comparacao.jpg',quality=94)
