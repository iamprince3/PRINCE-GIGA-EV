import bpy,json,math,hashlib
from pathlib import Path
s=bpy.context.scene;r=Path(__file__).resolve().parents[1]
assert s['Project']=='PRINCE GIGA EV — MASTER'
print("REOPEN_COUNTS",len(s.objects),len(bpy.data.actions),flush=True);assert len(s.objects)==7414 and len(bpy.data.actions)>=150
assert not bpy.data.libraries and not any(i.source=='FILE' and i.filepath for i in bpy.data.images)
for i in range(1,9):
 for j in range(1,7):
  o=bpy.data.objects[f'R{i:02d} / axis {j}'];assert o.animation_data and o.animation_data.action
  if j>1:assert o.parent==bpy.data.objects[f'R{i:02d} / axis {j-1}']
checks={k:any(k.lower() in o.name.lower() for o in s.objects) for k in ['Oil conservator','LV porcelain skirt','office entry glass door','office monitor','pedestrian aisle edge','rack transverse diagonal brace','continuous one-way AMR painted boundary','PPE worker','body marriage lift column','BMS electronics board','cooling manifold branches','PV active glass','BESS container','geared conveyor motor']}
assert all(checks.values()),checks
w=[bpy.data.objects[f'PPE worker {i:02d}'] for i in range(1,5)]
md=100;ay=0;speed=0;prev=None
# Actual reopened native position, workers on explicit path and separated.
for f in range(1,721,6):
 s.frame_set(f)
 p=[o.location.copy() for o in w]
 md=min(md,min((a-b).length for i,a in enumerate(p) for b in p[i+1:]))
 ay=max(ay,max(abs(a.y+14.55) for a in p))
 if prev:speed=max(speed,max((a-b).length/(6/s.render.fps) for a,b in zip(prev,p)))
 prev=p
assert md>2 and ay<.00001
print('REOPEN_PASS',checks,'workers min separation',md,'max path y error',ay,'max speed',speed,flush=True)
d=json.loads((r/'Checkpoints'/'MASTER_Refinement_Geometry_QA.json').read_text());d.update({'reopen_native_pass':True,'persisted_object_count':len(s.objects),'persisted_action_count':len(bpy.data.actions),'retained_8_robot_rigs':True,'feature_checks':checks,'worker_min_sampled_center_spacing_m':md,'worker_path_deviation_m':ay,'worker_max_sampled_speed_m_s':speed,'worker_sampled_frames':120,'native_file_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()})
(r/'Checkpoints'/'MASTER_Refinement_Native_Verification.json').write_text(json.dumps(d,indent=2))

