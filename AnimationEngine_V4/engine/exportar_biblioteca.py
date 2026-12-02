"""Export shared, profile-independent reference samples; evaluate() is authoritative."""
import json,sys
from pathlib import Path
import numpy as np
from motions import CLIPS,motion,foot_target
MORPHS=['Breathing','Blink','HairSway','ClothSway']
IDS={'CombatIdle':'002','Attack':None,'Run':'020','Casting':'137','Idle':'001','Walk':'019','Block':'166','HitLight':'179','CriticalIdle':'003','Jump':'026','Death':'221','Dead':'010','Dodge':'032'}
def export(path):
 data={'version':'SFNL_HUMANOID_V1_v4','coordinate_system':'+X left, +Y up, +Z forward','description':'Curvas mestres antes da IK; evaluate(profile,name,phase) em motions.py e a fonte autoritativa. Attack: golpe descendente generico sem ID definitivo.','clips':{}}
 for name,(dur,loop) in CLIPS.items():
  samples=[]
  for u in np.linspace(0,1,round(dur*30)+1):
   r,p,m=motion(name,u); samples.append({'phase':float(u),'rotations_euler_deg':{k:np.asarray(v).tolist() for k,v in r.items()},'pelvis_offset':p.tolist(),'secondary':dict(zip(MORPHS,map(float,m))),'foot_offsets':{side:foot_target(name,float(u),side,np.zeros(3)).tolist() for side in ('L','R')}})
  data['clips'][name]={'duration':dur,'loop':loop,'id_sfnl':IDS.get(name),'samples':samples}
 Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else '../biblioteca_movimentos.json')
