"""Basic GLB integrity and animation/weight validation, not full Khronos validation."""
import json,struct,sys
import numpy as np
from pathlib import Path
from motions import CLIPS,evaluate

def validate(path,profile):
 raw=path.read_bytes();magic,version,size=struct.unpack_from('<4sII',raw);assert magic==b'glTF' and version==2 and size==len(raw);length,typ=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+length]);bl,bt=struct.unpack_from('<II',raw,20+length);b=memoryview(raw)[28+length:];assert len(b)==bl==j['buffers'][0]['byteLength'];
 def a(i):
  ac=j['accessors'][i];v=j['bufferViews'][ac['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']];dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[ac['type']];return np.frombuffer(b,dt,ac['count']*dim,v['byteOffset']+ac.get('byteOffset',0)).reshape(-1,dim)
 for v in j['bufferViews']:assert v['byteOffset']+v['byteLength']<=len(b) and v['byteOffset']%4==0
 for i in range(len(j['accessors'])):assert np.isfinite(a(i)).all()
 p=j['meshes'][0]['primitives'][0];w=a(p['attributes']['WEIGHTS_0']);ids=a(p['attributes']['JOINTS_0']);pos=a(p['attributes']['POSITION']);idx=a(p['indices']);assert ids.max()<17 and w.min()>=0 and np.max(abs(w.sum(1)-1))<1e-5 and idx.max()<len(pos)
 assert [x['name'] for x in j['animations']]==list(CLIPS)
 for anim in j['animations']:
  for ch in anim['channels']:
   s=anim['samplers'][ch['sampler']];t=a(s['input']);o=a(s['output']);assert (np.diff(t[:,0])>0).all();assert len(o)==len(t)*(4 if ch['target']['path']=='weights' else 1)
   if ch['target']['path']=='rotation':assert np.max(abs(np.linalg.norm(o,axis=1)-1))<1e-5
  # Check baked pelvis matches shared evaluator at key time.
  ch=next(c for c in anim['channels'] if c['target']['path']=='translation');s=anim['samplers'][ch['sampler']];t=a(s['input'])[:,0];o=a(s['output']);pr=json.loads(profile.read_text());dur=CLIPS[anim['name']][0];k=len(t)//2;assert np.allclose(o[k],evaluate(pr,anim['name'],float(t[k]/dur))[0][1,:3,3],atol=1e-5)
 return {'vertices':len(pos),'faces':len(idx)//3,'bones':len(j['skins'][0]['joints']),'clips':[{'name':x['name'],'samples':len(a(x['samplers'][0]['input'])),'duration':CLIPS[x['name']][0]} for x in j['animations']],'max_weight_error':float(np.max(abs(w.sum(1)-1))),'checks':'PASS: GLB binary ranges, finite accessors, indices, joint weights, clip samples, quaternion normalization and shared pelvis curves.'}
if __name__=='__main__':
 d=Path(sys.argv[1]);print(json.dumps(validate(d/'personagem.glb',d/'perfil.json'),indent=2))
