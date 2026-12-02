"""Append shared clips to an existing SFNL GLB without changing geometry or existing clips."""
import sys,json,struct,shutil
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from motions import CLIPS,evaluate,motion
from validate import validate

def expand(src,out,replace=False):
 if src.resolve()==out.resolve():raise ValueError('Use a separate output folder; never overwrite the input.')
 out.mkdir(parents=True,exist_ok=True); pr=json.loads((src/'perfil.json').read_text());shutil.copy2(src/'perfil.json',out/'perfil.json')
 raw=(src/'personagem.glb').read_bytes();n=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+n]);b=bytearray(raw[28+n:]);del raw
 def add(a,typ,bounds=False):
  a=np.ascontiguousarray(a,dtype='<f4');b.extend(b'\0'*(-len(b)%4));v={'buffer':0,'byteOffset':len(b),'byteLength':a.nbytes};b.extend(a.tobytes());j['bufferViews'].append(v);d={'bufferView':len(j['bufferViews'])-1,'componentType':5126,'count':len(a),'type':typ};
  if bounds:d.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
  j['accessors'].append(d);return len(j['accessors'])-1
 expected=['Root','Pelvis','Spine','Chest','Head','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R','Thigh.L','Shin.L','Foot.L','Thigh.R','Shin.R','Foot.R']
 if pr['names']!=expected or j['skins'][0]['joints']!=list(range(1,18)) or [j['nodes'][i]['name'] for i in range(1,18)]!=expected or j['meshes'][0].get('extras',{}).get('targetNames')!=['Breathing','Blink','HairSway','ClothSway']:
  raise ValueError('Incompatible rig: adapt semantic names, hierarchy and morph channels first.')
 if any(name not in CLIPS for name in (a['name'] for a in j['animations'])):raise ValueError('Unknown clips: reconcile libraries before append.')
 if replace:j['animations']=[]
 existing={a['name'] for a in j['animations']}
 for name,(dur,loop) in CLIPS.items():
  if name in existing:continue
  ts=np.linspace(0,dur,round(dur*30)+1,dtype='f4');poses=[evaluate(pr,name,float(t/dur)) for t in ts];ti=add(ts,'SCALAR',True);anim={'name':name,'channels':[],'samplers':[],'extras':{'loop':loop,'duration':dur}}
  def chan(node,path,vals,typ):
   oi=add(vals,typ);si=len(anim['samplers']);anim['samplers'].append({'input':ti,'output':oi,'interpolation':'LINEAR'});anim['channels'].append({'sampler':si,'target':{'node':node,'path':path}})
  for k,nm in enumerate(pr['names']):
   q=R.from_matrix(np.stack([p[0][k,:3,:3] for p in poses])).as_quat()
   for l in range(1,len(q)):
    if q[l-1]@q[l]<0:q[l]*=-1
   chan(k+1,'rotation',q,'VEC4')
   if nm=='Pelvis':chan(k+1,'translation',np.stack([p[0][k,:3,3] for p in poses]),'VEC3')
  chan(0,'weights',np.stack([p[2] for p in poses]).ravel(),'SCALAR');j['animations'].append(anim)
 b.extend(b'\0'*(-len(b)%4));j['buffers'][0]['byteLength']=len(b);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 with open(out/'personagem.glb','wb') as f:f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(b)));f.write(struct.pack('<II',len(js),0x4e4f534a));f.write(js);f.write(struct.pack('<II',len(b),0x004e4942));f.write(b)
 del b
 (out/'validacao.json').write_text(json.dumps(validate(out/'personagem.glb',out/'perfil.json'),indent=2));print(out.name,len(j['animations']),flush=True)
if __name__=='__main__':expand(Path(sys.argv[1]),Path(sys.argv[2]),'--replace' in sys.argv[3:])
