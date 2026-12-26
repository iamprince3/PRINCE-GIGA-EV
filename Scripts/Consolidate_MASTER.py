import bpy, math, json, hashlib, re
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s['Project'].startswith('PRINCE GIGA EV')
# Fingerprint original object geometry and animation without relying on version-specific names.
def snapshot():
 out={}
 for o in bpy.data.objects:
  mat=tuple(round(v,7) for row in o.matrix_world for v in row)
  data=o.data
  out[o.as_pointer()]={'type':o.type,'vertices':len(data.vertices) if o.type=='MESH' else 0,'polygons':len(data.polygons) if o.type=='MESH' else 0,'matrix':mat,'parent':o.parent.as_pointer() if o.parent else 0,'collection_count':len(o.users_collection),'animation':bool(o.animation_data and o.animation_data.action),'hide_render':o.hide_render,'hide_viewport':o.hide_viewport}
 return out
s.frame_set(1);bpy.context.view_layer.update();before=snapshot()
counts={c.name:len(c.objects) for c in s.collection.children}
# Actual named proof; no new artwork or changes to transforms.
hero=bpy.data.objects['EV V4 • FINISHED VEHICLE ON SKID']
marriage=bpy.data.objects['V5 BODY MARRIAGE / movable body-in-white']
amrs=[bpy.data.objects[f'AMR-{i:02d}'] for i in range(1,5)]
robots=[bpy.data.objects[f'R{i:02d} / axis {j}'] for i in range(1,9) for j in range(1,7)]
for i in range(8):assert all(robots[i*6+j].parent==robots[i*6+j-1] for j in range(1,6))
assert all(o.animation_data and o.animation_data.action for o in robots+amrs+[hero,marriage])
assert len([o for o in hero.children if o.name.startswith('V4 wheel axis')])==4
checks={
 'cutaway_architecture':len(bpy.data.collections['01 Architecture'].objects)>400,
 'optional_enclosed_shell':len(bpy.data.collections['10 Optional Full Shell — toggle visibility'].objects)>160,
 'battery_module_line':len(bpy.data.collections['02 Battery Assembly'].objects)>150,
 'EV_pack_line':len(bpy.data.collections['04 EV Assembly Line'].objects)>300,
 'body_marriage_gantry':any('body marriage lift column' in o.name for o in s.objects),
 'EV_hero_four_wheels':len([o for o in hero.children if o.name.startswith('V4 wheel axis')])==4,
 '8_robots_48_joints':len(robots)==48,
 'four_AMRs':len(amrs)==4,
 'AMR_route_and_docks':any('AMR reserved lane' in o.name for o in s.objects) and any('AMR charging dock' in o.name for o in s.objects),
 'conveyor_rollers_and_drives':any('steel roller' in o.name for o in s.objects) and any('geared conveyor motor' in o.name for o in s.objects),
 'pack_BMS_and_cooling':any('BMS electronics board' in o.name for o in s.objects) and any('cooling manifold branches' in o.name for o in s.objects),
 'material_racks':any('Rack upright' in o.name for o in s.objects),
 'solar_BESS_transformers':all(any(k in o.name for o in s.objects) for k in ['PV active glass','BESS container','Transformer oil tank']),
 'physical_brand_signage':any(o.type=='FONT' and 'PRINCE GIGA EV' in o.data.body for o in s.objects),
 'actual_lighting_and_status_animation':len(bpy.data.lights)>10 and any(m.animation_data and m.animation_data.action for m in bpy.data.materials if m.use_nodes),
 '7_camera_markers':len([m for m in s.timeline_markers if m.camera])==7,
 'no_external_image_libraries':not bpy.data.libraries and not any(im.source=='FILE' and im.filepath for im in bpy.data.images)
}
# Node tree emission animations may be stored on shader node trees instead of material itself.
checks['actual_lighting_and_status_animation']=len(bpy.data.lights)>10 and any(m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action for m in bpy.data.materials if m.use_nodes)
assert all(checks.values()),[k for k,v in checks.items() if not v]
# User-facing object/material labels are normalized without touching asset data or native behavior.
def clean(n):
 n=re.sub(r'(?<![A-Za-z0-9])V[1-5](?=[ _•/])','',n)
 n=re.sub(r'\s{2,}',' ',n).strip(' _')
 return n or 'Master asset'
for o in list(bpy.data.objects):
 if o.type=='CAMERA' and re.match(r'V5_\d\d_',o.name):
  o.name='MASTER / '+re.sub(r'^V5_\d\d_','',o.name).replace('_',' ')
 elif re.search(r'(?<![A-Za-z0-9])V[1-5](?=[ _•/])',o.name):o.name=clean(o.name)
for m in list(bpy.data.materials):
 if re.search(r'(?<![A-Za-z0-9])V[1-5](?=[ _•/])',m.name):m.name=clean(m.name)
for m in s.timeline_markers:
 if m.camera:m.name=m.camera.name
s['Project']='PRINCE GIGA EV — MASTER'
s['Project subtitle']='Intelligent Electric Vehicle Manufacturing Campus'
s['Revision']='Single consolidated editable master project; all verified factory subsystems retained'
s['Scope']='Original academic concept visualization; native choreography, not real production control or physical manufacturing validation.'
# Keep active camera/timeline and all geometry exact.
s.frame_set(1);bpy.context.view_layer.update();after=snapshot()
assert before==after,'geometry/parenting/animations changed'
assert len(bpy.data.objects)==6735
assert len(bpy.data.actions)==134
# Compare actual world sample trajectories from original evidence, not static model alone.
data=[]
for f in [1,100,200,300,355,395,470,525,610,720]:
 s.frame_set(f);bpy.context.view_layer.update();data.append({'frame':f,'body_lift_z_m':marriage.location.z,'finished_EV_skid_x_m':hero.location.x})
prior=json.loads((ROOT/'Checkpoints'/'V5_Final_Native_Verification.json').read_text())
expected=prior['body_lift_and_skid_samples']
assert len(data)==len(expected) and all(abs(a['body_lift_z_m']-b['body_lift_z_m'])<1e-7 and abs(a['finished_EV_skid_x_m']-b['finished_EV_skid_x_m'])<1e-7 for a,b in zip(data,expected))
s.frame_set(1);bpy.context.view_layer.update()
out=ROOT/'PRINCE_GIGA_EV_MASTER.blend'
assert not out.exists(),'Master filename already exists'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
report={'project':'PRINCE GIGA EV — MASTER','blender_version':bpy.app.version_string,'major_feature_checks':checks,'geometry_transform_parenting_animation_fingerprint_match':True,'original_motion_samples_match':True,'object_count':len(s.objects),'native_animation_actions':len(bpy.data.actions),'materials':len(bpy.data.materials),'collections':counts,'camera_markers':[(m.frame,m.camera.name) for m in s.timeline_markers if m.camera],'body_lift_and_skid_samples':data,'master_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'All prior verified geometry retained. No new video or external publication.'}
(ROOT/'Checkpoints'/'MASTER_Native_Verification.json').write_text(json.dumps(report,indent=2))
print('MASTER_SAVE_PASS',len(checks),len(s.objects),len(bpy.data.actions),report['master_sha256'],flush=True)
