"""Numeric regression test: each baked channel versus the shared evaluator.
Optional --previous compares the 12 old clips and all pre-existing BIN bytes.
Not a visual or full glTF conformance test.
"""
import argparse,json,struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from motions import CLIPS,evaluate
from validate import validate

def read_glb(p):
 raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+n]),memoryview(raw)[28+n:]

def check(folder,previous=None):
 base=validate(folder/'personagem.glb',folder/'perfil.json');j,b=read_glb(folder/'personagem.glb');pr=json.loads((folder/'perfil.json').read_text())
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dim={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];assert a['componentType']==5126 and 'byteStride' not in v
  return np.frombuffer(b,'<f4',a['count']*dim,v['byteOffset']+a.get('byteOffset',0)).reshape(-1,dim)
 errors={}
 for anim in j['animations']:
  name=anim['name'];dur,loop=CLIPS[name];ts=acc(anim['samplers'][0]['input']).ravel();assert np.isclose(ts[0],0) and np.isclose(ts[-1],dur)
  poses=[evaluate(pr,name,float(t/dur)) for t in ts];err=0.
  for ch in anim['channels']:
   s=anim['samplers'][ch['sampler']];v=acc(s['output']);node=ch['target']['node'];path=ch['target']['path'];assert np.array_equal(ts,acc(s['input']).ravel())
   if path=='rotation':
    q=R.from_matrix(np.stack([x[0][node-1,:3,:3] for x in poses])).as_quat();e=np.max(np.minimum(np.linalg.norm(q-v,axis=1),np.linalg.norm(q+v,axis=1)))
   elif path=='translation':e=np.max(abs(v-np.stack([x[0][node-1,:3,3] for x in poses])))
   elif path=='weights':e=np.max(abs(v.ravel()-np.stack([x[2] for x in poses]).ravel()))
   else:raise AssertionError(path)
   err=max(err,float(e))
  assert err<1e-5,(name,err);errors[name]=err
  if loop:
   first,last=poses[0],poses[-1];assert np.allclose(first[0],last[0],atol=1e-5) and np.allclose(first[2],last[2],atol=1e-5),name
 first=evaluate(pr,'Death',1.);last=evaluate(pr,'Dead',0.);assert np.allclose(first[0],last[0],atol=1e-5) and np.allclose(first[2],last[2],atol=1e-5)
 base['all_baked_channels_max_absolute_error']=errors;base['loop_endpoints']='PASS';base['Death_to_Dead']='PASS'
 if previous:
  old,ob=read_glb(previous/'personagem.glb');assert b[:len(ob)]==ob
  assert all(j[k]==old[k] for k in ('meshes','skins','nodes','materials','images','textures'))
  base['preserved_previous_binary_geometry_weights_materials']='PASS'
 return base
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('--previous',type=Path);a=ap.parse_args();results={}
 for d in sorted((a.root/'characters').iterdir()):
  if not d.is_dir():continue
  results[d.name]=check(d,a.previous/'characters'/d.name if a.previous else None);(d/'validacao.json').write_text(json.dumps(results[d.name],indent=2))
  print(d.name,'PASS',len(results[d.name]['clips']),'clips')
 (a.root/'validacao_pacote.json').write_text(json.dumps(results,indent=2))
