import sys,json,struct,io,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as R
from motions import CLIPS,evaluate
NAMES=['Root','Pelvis','Spine','Chest','Head','UpperArm.L','Forearm.L','Hand.L','UpperArm.R','Forearm.R','Hand.R','Thigh.L','Shin.L','Foot.L','Thigh.R','Shin.R','Foot.R']
PARENTS=[-1,0,1,2,3,3,5,6,3,8,9,1,11,12,1,14,15]
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def profile(n):
 # measured against frontal and side orthographic renders; normalized height=1
 if n=='alquimista': pelvis=(0,.43,.018); spine=(0,.52,.018); chest=(0,.62,.018); head=(0,.70,.015); arm=[(.075,.645,.015),(.117,.54,.014),(.151,.437,.038)]; leg=[(.063,.43,.015),(.067,.24,.016),(.073,.075,.014)];eye=(.052,.777,.10); skirt=.34
 else: pelvis=(0,.445,-.005);spine=(0,.535,-.008);chest=(0,.637,-.012);head=(0,.723,-.015);arm=[(.077,.66,-.008),(.114,.535,-.006),(.139,.434,.027)];leg=[(.061,.445,-.018),(.066,.235,-.01),(.077,.072,-.015)];eye=(.045,.795,.065);skirt=.33
 j=[(0,0,0),pelvis,spine,chest,head]+arm+[(-x,y,z) for x,y,z in arm]+leg+[(-x,y,z) for x,y,z in leg]
 return {'character':n,'names':NAMES,'parents':PARENTS,'joints':j,'eye':eye,'skirt':skirt,'notes':'Landmarks manually estimated from orthographic renders. +X anatomical left; +Z forward; height 1.'}
def weights(p,pr,uv=None,tex=None):
 x,y,z=p.T; a=abs(x); j=np.asarray(pr['joints']); w=np.zeros((len(p),17),np.float32)
 # torso and leg blending: upper garment remains with pelvis, hem follows legs partially.
 leg=1-smooth(y,j[1,1]-.12,j[1,1]+.025); head=smooth(y,j[4,1]-.035,j[4,1]+.028)
 chest=smooth(y,j[2,1]-.01,j[3,1]-.015); spine=smooth(y,j[1,1]-.02,j[2,1]+.025)*(1-chest)
 torso=(1-leg)*(1-head);w[:,1]=torso*(1-chest-spine);w[:,2]=torso*spine;w[:,3]=torso*chest;w[:,4]=head
 # smooth anatomical arm mask; taper at shoulder and avoid skirt below hand.
 # Separate lower arm from torso along gaps observed in horizontal slices.
 if pr['character']=='alquimista':
  armx=np.interp(y,[.30,.325,.34,.36,.38,.40,.42,.44,.50,.54,.56,.65,.72],[.20,.145,.137,.13,.116,.115,.108,.104,.076,.065,.055,.055,.09]); low=.323
 else:
  armx=np.interp(y,[.30,.34,.35,.36,.38,.40,.42,.44,.50,.54,.56,.65,.72],[.20,.145,.122,.118,.111,.108,.105,.101,.077,.067,.064,.06,.09]);low=.34
 width=np.interp(y,[.30,.51,.58,.65],[.006,.008,.025,.04]);arm=smooth(a,armx,armx+width)*smooth(y,low,low+.007)*(1-smooth(y,.65,.705))
 if pr['character']=='escudeiro':arm*=1-smooth(y,.52,.60)*(1-smooth(z,-.12,-.065))
 arm=np.where(y<.51,(arm>.5).astype(float),arm);arm*=1-head;w*=1-arm[:,None]
 l=smooth(x,-.012,.012)
 for sign,side,bones in [(1,l,[5,6,7,11,12,13]),(-1,1-l,[8,9,10,14,15,16])]:
  up,fore,hand,thigh,shin,foot=bones
  handw=1-smooth(y,j[hand,1]-.005,j[hand,1]+.025);upw=smooth(y,j[fore,1]-.035,j[fore,1]+.038);upw*=1-handw
  w[:,up]+=arm*side*upw;w[:,fore]+=arm*side*(1-handw-upw);w[:,hand]+=arm*side*handw
  # central skirt can share influence; avoid hard split above knees
  footw=1-smooth(y,j[foot,1]-.015,j[foot,1]+.032);thighw=smooth(y,j[shin,1]-.035,j[shin,1]+.045)*(1-footw)
  w[:,thigh]+=leg*side*(1-arm)*thighw;w[:,shin]+=leg*side*(1-arm)*(1-footw-thighw);w[:,foot]+=leg*side*(1-arm)*footw
 idx=np.argsort(w,axis=1)[:,-4:][:,::-1].astype(np.uint16); vals=np.take_along_axis(w,idx,axis=1);vals/=np.maximum(vals.sum(1,keepdims=True),1e-8);return idx,vals.astype('f4')
def morphs(p,pr):
 x,y,z=p.T; a=abs(x); m=np.zeros((4,len(p),3),np.float32)
 t=np.exp(-((y-.60)/.09)**2)*np.exp(-(x/.10)**4);m[0,:,2]=.004*t*smooth(z,.0,.07);m[0,:,1]=.0018*t
 ex,ey,ez=pr['eye']; eye=np.exp(-((a-ex)/.028)**4-((y-ey)/.016)**4)*smooth(z,ez-.025,ez+.005);m[1,:,1]=-(y-ey)*.86*eye
 # very small secondary offsets, restricted to hair silhouette/back; root fixed
 hair=smooth(y,.70,.77)*(1-smooth(y,.88,.98))*np.maximum(smooth(a,.08,.13),1-smooth(z,-.05,.015));m[2,:,0]=.0035*hair;m[2,:,2]=.0015*hair
 skirt=(1-smooth(y,.22,.43))*smooth(y,.10,.17)*smooth(a,.075,.13);m[3,:,2]=.006*skirt;m[3,:,0]=.002*np.sign(x)*skirt
 return m
class GLB:
 def __init__(self): self.j={'asset':{'version':'2.0','generator':'SFNL shared rig prototype'},'buffers':[{'byteLength':0}],'bufferViews':[],'accessors':[]};self.b=bytearray()
 def view(self,data,target=None):
  self.b.extend(b'\0'*(-len(self.b)%4));d={'buffer':0,'byteOffset':len(self.b),'byteLength':len(data)}
  if target:d['target']=target
  self.b.extend(data);self.j['bufferViews'].append(d);return len(self.j['bufferViews'])-1
 def add(self,a,typ,ct=5126,target=None,bounds=False):
  a=np.ascontiguousarray(a,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[ct]);v=self.view(a.tobytes(),target);d={'bufferView':v,'componentType':ct,'count':len(a),'type':typ}
  if bounds:d.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
  self.j['accessors'].append(d);return len(self.j['accessors'])-1
 def save(self,path):
  self.b.extend(b'\0'*(-len(self.b)%4));self.j['buffers'][0]['byteLength']=len(self.b);js=json.dumps(self.j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
  with open(path,'wb') as f:f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(self.b)));f.write(struct.pack('<II',len(js),0x4e4f534a));f.write(js);f.write(struct.pack('<II',len(self.b),0x004e4942));f.write(self.b)
def build(src,out,name,original):
 out.mkdir(parents=True,exist_ok=True);m=np.load(src/'mesh.npz');p,uv,f=[m[k] for k in ('p','uv','f')];pr=profile(name);ids,w=weights(p,pr,uv,(src/'diffuse.jpg').read_bytes());mo=morphs(p,pr);joints=np.asarray(pr['joints']);
 # Release fused contact surfaces between gloves/garment. Remove only faces that
 # connect distinct hard arm/body regions below elbow; keep the unmodified input ZIP.
 ar=np.sum(w*np.isin(ids,[5,6,7,8,9,10]),axis=1)>.5
 mixed=(ar[f].any(1)&(~ar[f]).any(1)); cut=mixed & (p[f,1].max(1)<.51) & (p[f,1].min(1)>.30)
 original_faces=len(f); f=f[~cut].copy();pr['released_contact_faces']=int(cut.sum());pr['original_faces']=original_faces
 np.save(src/'preview_faces.npy',f)
 # normals; compute per triangle and accumulate
 n=np.zeros_like(p);a=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
 for k in range(3):np.add.at(n,f[:,k],a)
 length=np.linalg.norm(n,axis=1,keepdims=True);n/=np.maximum(length,1e-10);n[length[:,0]<1e-10]=[0,1,0];del a
 g=GLB();j=g.j;pos=g.add(p,'VEC3',target=34962,bounds=True);norm=g.add(n,'VEC3',target=34962);tex=g.add(uv,'VEC2',target=34962);ji=g.add(ids,'VEC4',5123,34962);we=g.add(w,'VEC4',target=34962);ind=g.add(f.ravel(),'SCALAR',5125,34963,bounds=True);targets=[{'POSITION':g.add(a,'VEC3',bounds=True)} for a in mo];iv=np.repeat(np.eye(4)[None],len(joints),axis=0);iv[:,:3,3]=-joints;ib=g.add(iv.transpose(0,2,1).reshape(-1,16),'MAT4');image=g.view((src/'diffuse.jpg').read_bytes());
 # Hi3D scalar maps packed into glTF green roughness/blue metalness, 2048 for prototype.
 with zipfile.ZipFile(original) as z:
  rr=Image.open(io.BytesIO(z.read('roughness_1.png'))).convert('L').resize((2048,2048));mm=Image.open(io.BytesIO(z.read('metallic_2.png'))).convert('L').resize((2048,2048));img=Image.merge('RGB',(Image.new('L',rr.size,255),rr,mm));buf=io.BytesIO();img.save(buf,format='PNG');mr=g.view(buf.getvalue())
 j.update(scene=0,scenes=[{'nodes':[0,1]}],nodes=[{'name':name,'mesh':0,'skin':0}],meshes=[{'name':name,'primitives':[{'attributes':{'POSITION':pos,'NORMAL':norm,'TEXCOORD_0':tex,'JOINTS_0':ji,'WEIGHTS_0':we},'indices':ind,'material':0,'targets':targets}],'weights':[0]*4,'extras':{'targetNames':['Breathing','Blink','HairSway','ClothSway']}}],skins=[{'name':'SFNL_HUMANOID_V1','joints':list(range(1,18)),'skeleton':1,'inverseBindMatrices':ib}],images=[{'bufferView':image,'mimeType':'image/jpeg'},{'bufferView':mr,'mimeType':'image/png'}],textures=[{'source':0},{'source':1}],materials=[{'name':'Hi3D PBR','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1},'metallicFactor':1,'roughnessFactor':1}}],animations=[])
 for i,nm in enumerate(NAMES):
  par=PARENTS[i];nd={'name':nm,'translation':(joints[i]-(joints[par] if par>=0 else 0)).tolist()}; ch=[k+1 for k,x in enumerate(PARENTS) if x==i];
  if ch:nd['children']=ch
  j['nodes'].append(nd)
 for name2,(dur,loop) in CLIPS.items():
  ts=np.linspace(0,dur,round(dur*30)+1,dtype='f4');poses=[evaluate(pr,name2,float(t/dur)) for t in ts]; ti=g.add(ts,'SCALAR',bounds=True);anim={'name':name2,'channels':[],'samplers':[],'extras':{'loop':loop,'duration':dur,'event':'AttackImpact@0.374s' if name2=='Attack' else None}}
  def chan(node,path,vals,typ):
   oi=g.add(vals,typ);si=len(anim['samplers']);anim['samplers'].append({'input':ti,'output':oi,'interpolation':'LINEAR'});anim['channels'].append({'sampler':si,'target':{'node':node,'path':path}})
  for k,nm in enumerate(NAMES):
   q=R.from_matrix(np.stack([p0[0][k,:3,:3] for p0 in poses])).as_quat();
   for l in range(1,len(q)):
    if q[l-1]@q[l]<0:q[l]*=-1
   chan(k+1,'rotation',q,'VEC4')
   if nm=='Pelvis':chan(k+1,'translation',np.stack([p0[0][k,:3,3] for p0 in poses]),'VEC3')
  chan(0,'weights',np.stack([p0[2] for p0 in poses]).ravel(),'SCALAR');j['animations'].append(anim)
 g.save(out/'personagem.glb'); (out/'perfil.json').write_text(json.dumps(pr,indent=2));np.savez(src/'rig.npz',ids=ids,w=w,morph=mo); print(name,len(p),len(f),'weights',float(np.max(abs(w.sum(1)-1))),flush=True)
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],sys.argv[4])
