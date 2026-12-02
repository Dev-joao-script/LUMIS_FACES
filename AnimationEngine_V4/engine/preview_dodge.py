"""Linux reference only: render the new example from the original prepared mesh."""
from pathlib import Path
import numpy as np,json,sys
from PIL import Image
from preview import deform
from render import setup,render
src=Path(sys.argv[1]);pr=json.loads(Path(sys.argv[2]).read_text());out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
mesh=np.load(src/'mesh.npz');rg=np.load(src/'rig.npz');p,uv=[mesh[k] for k in ('p','uv')];f=np.load(src/'preview_faces.npy');ids,w,morph=[rg[k] for k in ('ids','w','morph')];setup(uv,(src/'diffuse.jpg').read_bytes())
raw=[];frames=[]
for u in np.linspace(0,1,10):
 im=render(deform(p,ids,w,morph,pr,'Dodge',u),f,35,12).resize((400,400),Image.Resampling.LANCZOS);raw.append(im);bg=Image.new('RGB',im.size,(43,46,52));bg.paste(im,mask=im.getchannel('A'));frames.append(bg)
times=[72]*9+[350];frames[0].save(out/'Dodge.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2);raw[0].save(out/'Dodge.webp',save_all=True,append_images=raw[1:],duration=times,loop=0,lossless=True)
print(pr['character'],'Dodge rendered')
