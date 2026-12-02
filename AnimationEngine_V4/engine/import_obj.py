import numpy as np, zipfile, re, io, sys
from PIL import Image
from pathlib import Path

def load_obj_zip(path):
 with zipfile.ZipFile(path) as z:
  raw=z.read('model.obj'); tex=z.read('diffuse_0.jpg')
 def block(prefix, n, dtype):
  start=raw.index(b'\n'+prefix)+1
  pat=rb'(?m)^(?!'+re.escape(prefix)+rb')'; m=re.search(pat,raw[start:]); end=start+m.start() if m else len(raw)
  s=raw[start:end].replace(prefix,b'').replace(b'/',b' ')
  return np.fromstring(s,dtype=dtype,sep=' ').reshape(-1,n)
 p=block(b'v ',3,np.float32); uv=block(b'vt ',2,np.float32); f=block(b'f ',6,np.int32).reshape(-1,3,2)-1
 if not np.array_equal(f[:,:,0],f[:,:,1]):
  pairs,idx=np.unique(f.reshape(-1,2),axis=0,return_inverse=True); p=p[pairs[:,0]]; uv=uv[pairs[:,1]]; f=idx.reshape(-1,3)
 else: f=f[:,:,0].copy()
 lo=p.min(0); hi=p.max(0); p=(p-np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2],np.float32))/(hi[1]-lo[1]); uv[:,1]=1-uv[:,1]
 return p,uv,f.astype(np.uint32),tex,lo,hi
if __name__=='__main__':
 p,uv,f,tex,lo,hi=load_obj_zip(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); np.savez(out/'mesh.npz',p=p,uv=uv,f=f); (out/'diffuse.jpg').write_bytes(tex); print(out,len(p),len(f),lo,hi,flush=True)
