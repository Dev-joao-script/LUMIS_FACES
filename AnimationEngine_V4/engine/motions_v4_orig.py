"""Shared motion curves. X lateral, Y up, Z front, rotations in degrees.
Both characters use this exact file. Individual bind positions are in profiles.
"""
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from math import sin,cos,pi
CLIPS={'CombatIdle':(5.,True),'Attack':(.85,False),'Run':(.8,True),'Casting':(3.,True),'Idle':(5.,True),'Walk':(1.15,True),'Block':(.65,False),'HitLight':(.55,False),'CriticalIdle':(3.,True),'Jump':(.9,False),'Death':(1.35,False),'Dead':(1.,True),'Dodge':(.65,False)}
def mix(a,b,t):
 t=np.clip(t,0,1);t=t*t*(3-2*t); return {k:(1-t)*np.asarray(a.get(k,(0,0,0)))+t*np.asarray(b.get(k,(0,0,0))) for k in a.keys()|b.keys()}
def keys(k,u):
 for (t,a),(q,b) in zip(k,k[1:]):
  if u<=q+1e-8:return mix(a,b,(u-t)/(q-t))
 return k[-1][1]
# Symmetric guard. Fists of the original meshes are kept intact.
GUARD={'Spine':(4,0,0),'Chest':(3,0,0),'Head':(-7,0,0),'UpperArm.L':(-24,0,10),'UpperArm.R':(-24,0,-10),'Forearm.L':(-76,0,-9),'Forearm.R':(-76,0,9),'Hand.L':(5,0,0),'Hand.R':(5,0,0)}
ATTACK=[(0,GUARD),(.22,{**GUARD,'Spine':(-5,-9,0),'Chest':(-5,-12,0),'Head':(9,15,0),'UpperArm.R':(-126,-12,8),'Forearm.R':(-35,0,0),'Hand.R':(-8,0,0)}),(.44,{**GUARD,'Spine':(14,12,0),'Chest':(10,12,0),'Head':(-15,-15,0),'UpperArm.R':(-34,0,-12),'Forearm.R':(-15,0,8),'Hand.R':(9,0,0)}),(.57,{**GUARD,'Spine':(12,10,0),'Chest':(8,9,0),'Head':(-14,-10,0),'UpperArm.R':(-20,0,-7),'Forearm.R':(-12,0,0)}),(1,GUARD)]
def _motion_v3(name,u):
 u=float(u); w=2*pi*u; rot={**GUARD}; pelvis=np.array([0.,-.019,0.]); breath=0.; blink=0.; hair=0.; cloth=0.
 if name=='CombatIdle':
  # endpoints periodic, breathing locally at ~2.5 s and one blink
  breath=.5+.5*sin(2*w); blink=max(0.,1-abs(u-.6)/.022); hair=.45*sin(w); cloth=.35*sin(w-.5); pelvis[0]=.003*sin(w); rot['Chest']=(3+1.1*sin(2*w),0,.5*sin(w));rot['Head']=(-7+.7*sin(w),1.5*sin(w),0)
 elif name=='Attack':
  rot=keys(ATTACK,u); pelvis[2]=.018*sin(pi*u); hair=.6*sin(w);cloth=.7*sin(w);breath=.5*sin(pi*u)
 elif name in ('Run','Walk'):
  s=sin(w); c=cos(w); rot={'Spine':(8,4*s,0),'Chest':(5,-5*s,2*c),'Head':(-9,2*s,0),'UpperArm.L':(-8+37*s,0,3),'UpperArm.R':(-8-37*s,0,-3),'Forearm.L':(-65-10*s,0,0),'Forearm.R':(-65+10*s,0,0),'Hand.L':(0,0,0),'Hand.R':(0,0,0)};pelvis[1]=-.012+.007*cos(2*w);hair=.7*sin(w-.4);cloth=.8*sin(w-.7);breath=.4+.35*cos(2*w)
  if name=='Walk':
   rot={'Spine':(2,2*s,0),'Chest':(1,-3*s,1*c),'Head':(-3,1*s,0),'UpperArm.L':(18*s,0,2),'UpperArm.R':(-18*s,0,-2),'Forearm.L':(-20-6*s,0,0),'Forearm.R':(-20+6*s,0,0)};pelvis[1]=-.009+.004*cos(2*w);hair*=.45;cloth*=.5
 elif name=='Casting':
  # cyclic guard -> broad outward circles -> guard, one full loop
  amp=sin(pi*u)**2; theta=2*w
  rot={**GUARD,'Spine':(3,3*sin(w)*amp,0),'Chest':(2,5*sin(w)*amp,0),'Head':(-3,3*sin(w)*amp,0)}
  for side,sign in [('L',1),('R',-1)]:
   rot['UpperArm.'+side]=(-24+amp*(-36-21*sin(theta+sign*.55)),0,sign*(10-amp*(21+19*cos(theta+sign*.55))))
   rot['Forearm.'+side]=(-76+amp*(26+25*cos(theta+sign*.55)),0,-sign*9);rot['Hand.'+side]=(amp*12*sin(theta),0,sign*amp*12*cos(theta))
  blink=max(0.,1-abs(u-.60)/.035);hair=.5*sin(w);cloth=.45*sin(w);breath=.5+.4*sin(w)
 elif name=='Idle':
  rot={'Spine':(0,0,0),'Chest':(1*sin(2*w),0,.4*sin(w)),'Head':(0,1*sin(w),0),'UpperArm.L':(0,0,3),'UpperArm.R':(0,0,-3),'Forearm.L':(-8,0,0),'Forearm.R':(-8,0,0)};pelvis[1]=-.003;breath=.5+.5*sin(2*w);blink=max(0,1-abs(u-.6)/.023);hair=.35*sin(w);cloth=.25*sin(w)
 elif name=='Block':
  pose={**GUARD,'Spine':(10,0,0),'Chest':(5,0,0),'Head':(-11,0,0),'UpperArm.L':(-52,0,5),'UpperArm.R':(-52,0,-5),'Forearm.L':(-92,0,-18),'Forearm.R':(-92,0,18)};rot=keys([(0,GUARD),(.25,pose),(.64,pose),(1,GUARD)],u);pelvis[1]-=.013*sin(pi*u);cloth=.35*sin(w)
 elif name=='HitLight':
  pose={**GUARD,'Spine':(-12,8,0),'Chest':(-9,4,0),'Head':(-5,-5,0),'UpperArm.L':(-10,0,-10),'UpperArm.R':(-10,0,10),'Forearm.L':(-40,0,0),'Forearm.R':(-40,0,0)};rot=keys([(0,GUARD),(.2,pose),(.42,pose),(1,GUARD)],u);pelvis[2]=-.025*sin(pi*u);blink=max(0,1-abs(u-.22)/.18);hair=.7*sin(w);cloth=.5*sin(w)
 elif name=='CriticalIdle':
  rot={**GUARD,'Spine':(17+1.5*sin(w),0,3),'Chest':(9,0,0),'Head':(-8,0,-3),'UpperArm.L':(-12,0,4),'Forearm.L':(-30,0,0),'UpperArm.R':(-27,0,-15),'Forearm.R':(-105,0,28)};pelvis[1]=-.055+.003*sin(w);breath=.5+.5*sin(2*w);blink=max(0,1-abs(u-.6)/.04);hair=.25*sin(w);cloth=.25*sin(w)
 elif name=='Jump':
  crouch={**GUARD,'Spine':(14,0,0),'Chest':(8,0,0),'Head':(-14,0,0),'UpperArm.L':(20,0,0),'UpperArm.R':(20,0,0),'Forearm.L':(-25,0,0),'Forearm.R':(-25,0,0)};air={**GUARD,'Spine':(3,0,0),'Chest':(0,0,0),'Head':(0,0,0),'UpperArm.L':(-48,0,10),'UpperArm.R':(-48,0,-10),'Forearm.L':(-40,0,0),'Forearm.R':(-40,0,0)};rot=keys([(0,GUARD),(.18,crouch),(.35,air),(.65,air),(.82,crouch),(1,GUARD)],u);pelvis[1]=-.019-.055*max(0,1-abs(u-.18)/.18)-.045*max(0,1-abs(u-.82)/.18);hair=.6*sin(w);cloth=.6*sin(w)
  if .22<u<.78:pelvis[1]+=.18*sin(pi*(u-.22)/.56)
 elif name=='Dodge':
  # SFNL 032: a short, planted lateral evasion. Shared by all V1 profiles.
  # This is an additive example: no changes to the geometry, rig or old clips.
  evade={**GUARD,'Spine':(12,0,-17),'Chest':(5,6,-12),'Head':(-11,-6,13),
         'UpperArm.L':(-31,0,3),'UpperArm.R':(-12,0,-18),
         'Forearm.L':(-85,0,-8),'Forearm.R':(-58,0,10)}
  rot=keys([(0,GUARD),(.22,evade),(.46,evade),(1,GUARD)],u)
  a=keys([(0,{'a':(0,0,0)}),(.22,{'a':(1,1,1)}),(.46,{'a':(1,1,1)}),(1,{'a':(0,0,0)})],u)['a'][0]
  pelvis+=np.array([.025*a,-.024*a,-.015*a]);hair=.4*sin(w);cloth=.45*sin(w);breath=.35*a
 elif name in ('Death','Dead'):
  t=1. if name=='Dead' else u
  stumble={**GUARD,'Spine':(-9,0,-5),'Chest':(-5,0,0),'Head':(5,0,0),'UpperArm.L':(-5,0,-15),'UpperArm.R':(-5,0,15),'Forearm.L':(-20,0,0),'Forearm.R':(-20,0,0)}
  fallen={'Pelvis':(-90,0,0),'Spine':(0,0,0),'Chest':(0,0,0),'Head':(5,0,-7),'UpperArm.L':(-8,0,-20),'UpperArm.R':(-8,0,20),'Forearm.L':(-15,0,0),'Forearm.R':(-15,0,0),'Thigh.L':(5,0,0),'Thigh.R':(7,0,0),'Shin.L':(-10,0,0),'Shin.R':(-10,0,0)}
  rot=keys([(0,GUARD),(.25,stumble),(.85,fallen),(1,fallen)],t);q=np.clip((t-.25)/.6,0,1);q=q*q*(3-2*q);pelvis[1]=-.019-.055*sin(pi*min(t/.25,1))-.255*q;pelvis[2]=-.09*q;blink=min(1.,max(0.,(t-.30)/.25));hair=.4*sin(pi*t);cloth=.3*sin(pi*t)
 else:raise ValueError(name)
 # Same foot trajectories on both models; absolute contact points adapted from bind profile.
 return rot,pelvis,np.array([breath,blink,hair,cloth],np.float32)

# V4 full-body choreography; distances in normalized body heights.
def smooth(x):
 x=float(np.clip(x,0,1));return x*x*(3-2*x)
def envelope(u,points):
 return float(keys([(t,{'v':(v,0,0)}) for t,v in points],u)['v'][0])
def motion(name,u):
 u=float(u);w=2*pi*u;s=sin(w);c=cos(w)
 rot,d,m=_motion_v3(name,u);rot=dict(rot);d=d.copy();m=m.copy()
 if name in ('Run','Walk'):
  run=name=='Run'
  # Left foot leads at phase zero; right arm counter-swings forward.
  rot.update({'Pelvis':(3 if run else 0,(-5 if run else -3)*c,(2.5 if run else 1.8)*s),'Spine':(18 if run else 5,(7 if run else 4)*c,-2*s),'Chest':(5 if run else 2,(5 if run else 3)*c,1.6*s),'Head':(-20 if run else -6,-5*c,-1.2*s),'UpperArm.L':(-9+(38 if run else 22)*c,0,9 if run else 5),'UpperArm.R':(-9-(38 if run else 22)*c,0,-9 if run else -5),'Forearm.L':((-66 if run else -23)+11*c,0,-3),'Forearm.R':((-66 if run else -23)-11*c,0,3),'Hand.L':(4+5*c,0,0),'Hand.R':(4-5*c,0,0)})
  d[:]=[(.009 if run else .008)*s,(-.027 if run else -.016)+(.010 if run else .005)*cos(2*w),.006 if run else 0]
  m[:]=[.48+.22*cos(2*w),0,.62*sin(w-.55) if run else .30*sin(w-.55),.72*sin(w-.85) if run else .32*sin(w-.85)]
 elif name=='Attack':
  poses=[(0,GUARD),(.19,{**GUARD,'Pelvis':(-2,-10,2),'Spine':(-3,-10,0),'Chest':(-4,-8,0),'Head':(7,19,0),'UpperArm.R':(-112,-10,-5),'Forearm.R':(-52,0,0),'UpperArm.L':(-34,0,13),'Forearm.L':(-83,0,-9)}),(.46,{**GUARD,'Pelvis':(7,12,-3),'Spine':(15,10,0),'Chest':(9,9,0),'Head':(-23,-23,0),'UpperArm.R':(-22,0,-11),'Forearm.R':(-22,0,4),'Hand.R':(10,0,0),'UpperArm.L':(-35,0,12),'Forearm.L':(-90,0,-10)}),(.59,{**GUARD,'Pelvis':(5,9,-2),'Spine':(12,7,0),'Chest':(7,6,0),'Head':(-18,-15,0),'UpperArm.R':(-18,0,-9),'Forearm.R':(-28,0,0)}),(1,GUARD)]
  rot=keys(poses,u);d[:]=[.010*envelope(u,[(0,0),(.19,-1),(.46,1),(.64,1),(1,0)]),-.023-.023*envelope(u,[(0,0),(.19,.55),(.46,1),(.65,.65),(1,0)]),envelope(u,[(0,0),(.19,-.018),(.46,.047),(.62,.041),(1,0)])]
  m[:]=[.5+.25*sin(pi*u),0,.65*sin(w-.3)*sin(pi*u),.75*sin(w-.6)*sin(pi*u)]
 elif name=='CombatIdle':
  rot.update({'Pelvis':(0,2*s,1.4*s),'Spine':(4+1.3*sin(2*w),-1*s,-1*s),'Chest':(3+1.6*sin(2*w),-1*s,.5*s),'Head':(-7-1.0*sin(2*w),1.5*s,0),'UpperArm.L':(-24+2*s,0,10),'UpperArm.R':(-24-2*s,0,-10),'Forearm.L':(-76+2*sin(2*w),0,-9),'Forearm.R':(-76-2*sin(2*w),0,9)})
  d[:]=[.006*s,-.023+.003*sin(2*w),.004*sin(w)]
 elif name=='Casting':
  a=sin(pi*u)**2;rot['Pelvis']=(2*a,-4*s*a,2*cos(w)*a);rot['Spine']=(4+5*sin(2*w)*a,5*s*a,-2*cos(w)*a);rot['Chest']=(3+4*cos(2*w)*a,7*s*a,2*s*a);rot['Head']=(-7+8*a-4*sin(2*w)*a,-5*s*a,-2*s*a)
  d[:]=[.011*s*a,-.023-.015*a*(.55+.45*cos(2*w)),.012*a*sin(w)];m[0]=.5+.35*sin(w)
 elif name=='Idle':
  rot.update({'Pelvis':(0,1.2*s,.9*s),'Spine':(1.3*sin(2*w),-1.1*s,-.8*s),'Head':(-.8*sin(2*w),1.5*s,0),'UpperArm.L':(1.8*s,0,3),'UpperArm.R':(-1.8*s,0,-3),'Forearm.L':(-8-2*s,0,0),'Forearm.R':(-8+2*s,0,0)})
  d[:]=[.004*s,-.008+.002*sin(2*w),0]
 elif name in ('Block','HitLight','Dodge','Jump'):
  a=envelope(u,[(0,0),(.23,1),(.46,1),(1,0)])
  if name=='Block':
   rot['Pelvis']=(4*a,-3*a,1*a);d[2]=-.014*a;d[1]=-.023-.028*a;rot['Head']=(-7-6*a,0,0);m[0]=.5+.2*a
  elif name=='HitLight':
   rot['Pelvis']=(-7*a,6*a,-4*a);d[:]=[-.009*a,-.023-.018*a,-.037*a];rot['Head']=(-7+11*a,-7*a,5*a);m[0]=.5-.3*a
  elif name=='Dodge':
   rot['Pelvis']=(4*a,-7*a,-7*a);d[:]=[.038*a,-.023-.028*a,-.016*a];m[0]=.5+.2*a
  else:
   cr=envelope(u,[(0,0),(.18,1),(.33,0),(.67,0),(.82,1),(1,0)]);air=sin(pi*np.clip((u-.22)/.56,0,1));rot['Pelvis']=(5*cr-3*air,0,0);d[1]+=-.004*cr-.004*(1-a);rot['Head']=(-7-4*cr+6*air,0,0);m[0]=.5+.25*air
 elif name=='CriticalIdle':
  rot['Pelvis']=(6+1.5*s,3,3);rot['Spine']=(17+2.5*sin(2*w),0,3);rot['Chest']=(10+2*sin(2*w),-4,0);rot['Head']=(-8+3*s,2*s,-3);rot['UpperArm.L']=(-12+4*s,0,6);rot['Forearm.R']=(-105+4*sin(2*w),0,28);d[:]=[.006*s-.008,-.059+.004*sin(2*w),.012+.004*s]
 elif name=='Death':
  a=envelope(u,[(0,0),(.14,1),(.25,0),(1,0)]);rot['Pelvis']=(-4*a,7*a,-7*a) if u<=.25 else rot.get('Pelvis',(0,0,0));d[0]=-.012*a;d[1]-=.004*(1-smooth(u/.25))
 return rot,d,m

def foot_target(name,u,side,p):
 sign=1 if side=='L' else -1;target=p.copy()
 if name in ('Run','Walk'):
  ph=(u+(0 if side=='L' else .5))%1.;run=name=='Run';stride=.115 if run else .078
  if ph<.5:target[2]+=stride*(1-4*ph)
  else:
   t=(ph-.5)*2;target[2]+=stride*(-1+2*smooth(t));target[1]+=(.090 if run else .038)*sin(pi*t)
  target[0]+=sign*(.005 if run else .003)
 elif name!='Idle':
  target[0]+=sign*.018;target[2]+=(.012 if side=='L' else -.012)
  if name=='Attack' and side=='L':
   target[2]+=.083*envelope(u,[(0,0),(.12,0),(.38,1),(.65,1),(.92,0),(1,0)])
   target[1]+=.026*envelope(u,[(0,0),(.12,0),(.23,1),(.38,0),(.65,0),(.77,1),(.92,0),(1,0)])
  elif name=='Dodge' and side=='L':
   target[0]+=.057*envelope(u,[(0,0),(.25,1),(.52,1),(1,0)])
   target[1]+=.018*envelope(u,[(0,0),(.13,1),(.25,0),(.52,0),(.76,1),(1,0)])
  elif name=='HitLight' and side=='R':
   target[2]-=.035*envelope(u,[(0,0),(.18,1),(.46,1),(1,0)])
   target[1]+=.012*envelope(u,[(0,0),(.10,1),(.23,0),(.52,0),(.74,1),(1,0)])
  elif name=='Jump' and .22<u<.78:
   a=sin(pi*(u-.22)/.56);target[1]+=.215*a;target[2]+=(.025 if side=='L' else -.025)*a
 return target

def align(a,b):
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v);c=np.clip(a@b,-1,1)
 if s<1e-8:
  if c>0:return np.eye(3)
  axis=np.cross(a,[1,0,0] if abs(a[0])<.8 else [0,1,0]);return R.from_rotvec(axis/np.linalg.norm(axis)*pi).as_matrix()
 return R.from_rotvec(v/s*np.arctan2(s,c)).as_matrix()

def evaluate(profile,name,u):
 names=profile['names']; parent=profile['parents']; p=np.array(profile['joints']); rot,delta,morph=motion(name,u); locals=np.zeros((len(p),4,4)); G=np.zeros_like(locals)
 for i,n in enumerate(names):
  locals[i]=np.eye(4); locals[i,:3,3]=p[i]-(p[parent[i]] if parent[i]>=0 else 0);locals[i,:3,:3]=R.from_euler('xyz',rot.get(n,(0,0,0)),degrees=True).as_matrix()
  if n=='Pelvis':locals[i,:3,3]+=delta
  G[i]=(G[parent[i]]@locals[i]) if parent[i]>=0 else locals[i]
 if name=='Dead' or (name=='Death' and u>.25):
  if name=='Death' and u<.85:
   last=evaluate(profile,'Death',.25)[0]; blend=np.clip((u-.25)/.6,0,1);blend=blend*blend*(3-2*blend)
   for n in ('Thigh.L','Shin.L','Foot.L','Thigh.R','Shin.R','Foot.R'):
    i=names.index(n);locals[i,:3,:3]=Slerp([0,1],R.from_matrix(np.stack([last[i,:3,:3],locals[i,:3,:3]])))([blend]).as_matrix()[0];G[i]=G[parent[i]]@locals[i]
  return locals,G,morph
 # analytic 2-bone IK: knee bends toward front; planted ankle targets
 for side,sign in [('L',1),('R',-1)]:
  a,b,c=[names.index(n+'.'+side) for n in ('Thigh','Shin','Foot')]; root=G[parent[a]]; hip=G[a,:3,3]; target=p[c].copy()
  target=foot_target(name,u,side,target)
  L1=np.linalg.norm(p[b]-p[a]);L2=np.linalg.norm(p[c]-p[b]);v=target-hip;dist=np.clip(np.linalg.norm(v),abs(L1-L2)+1e-5,L1+L2-1e-5);v=v/np.linalg.norm(v); target=hip+v*dist
  pole=np.array([0.,0.,1.]);pole-=v*(pole@v);pole/=max(np.linalg.norm(pole),1e-6);along=(L1*L1+dist*dist-L2*L2)/(2*dist);knee=hip+v*along+pole*np.sqrt(max(0,L1*L1-along*along))
  A=align(p[b]-p[a],knee-hip);B=align(p[c]-p[b],target-knee)
  locals[a,:3,:3]=root[:3,:3].T@A;locals[b,:3,:3]=A.T@B;locals[c,:3,:3]=B.T
  for i in (a,b,c):G[i]=G[parent[i]]@locals[i]
 return locals,G,morph
