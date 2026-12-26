import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
for c in bpy.data.curves:
 if hasattr(c,'body'):
  c.body=c.body.replace('PINKS EV GIGA','PRINCE GIGA EV')
for o in bpy.data.objects:
 if 'Pinks' in o.name:o.name=o.name.replace('Pinks','Prince Giga EV')
 if 'PINKS EV GIGA' in o.name:o.name=o.name.replace('PINKS EV GIGA','PRINCE GIGA EV')
# Remove any thin pillar bars over the cabin silhouette. Retain structural greenhouse surfaces and door seam geometry.
hero=bpy.data.objects['EV V4 • FINISHED VEHICLE ON SKID']
for o in list(hero.children):
 if o.name.startswith('V4 A/B/C pillar'):bpy.data.objects.remove(o,do_unlink=True)
# Native physical-status visual effects, not simulated PLC state; nominal green and task amber, red unlit.
from mathutils import Vector
for o in list(bpy.data.objects):
 if o.name.startswith("Robot station ") and "stacklight" in o.name and o.type=="MESH":
  if not o.data.materials:continue
  old=o.data.materials[0]
  if old.name not in ("Green","Warm LED","Red"):continue
  o.data=o.data.copy();m=old.copy();m.name=o.name+" / conceptual status lamp";o.data.materials[0]=m
  node=m.node_tree.nodes.get("Principled BSDF");socket=node.inputs["Emission Strength"]
  station=int(o.name.split()[2])
  for f in range(1,721,18):
   phase=(f-1+(station-1)*13)%168
   strength=.75 if old.name=="Green" else (1.80 if 24<=phase<=124 else .06) if old.name=="Warm LED" else 0.0
   socket.default_value=strength;socket.keyframe_insert(data_path="default_value",frame=f)
# Distinct optical check light on end-of-line station, subtle native emission.
ob=bpy.data.objects.get("R08 optical lens")
if ob and ob.data.materials:
 ob.data=ob.data.copy();m=ob.data.materials[0].copy();m.name="EOL conceptual scanner lens";ob.data.materials[0]=m;n=m.node_tree.nodes.get("Principled BSDF")
 for f,level in [(1,.4),(120,1.1),(240,.7),(360,1.2),(480,.5),(600,1.15),(720,.4)]:
  n.inputs["Emission Strength"].default_value=level;n.inputs["Emission Strength"].keyframe_insert(data_path="default_value",frame=f)
s["Native visual effects"]="Physically placed practical lights and concept-status lamp emission keyframes; no welding sparks, because no welding process is simulated. No fictional production data."
# camera view for full vehicle and factory. Actual project title as requested.
s['Project']='PRINCE GIGA EV — Intelligent Electric Vehicle Manufacturing Campus';s['Revision']='V4.2 final review; branded native design'
s.frame_set(525);s.camera=bpy.data.objects['V4_CAR_HERO'];bpy.ops.wm.save_as_mainfile(filepath=str(R/'PRINCE_GIGA_EV_Industrial_V4.blend'));print('PRINCE_GIGA_EV_V4_SAVED',flush=True)
for n,f in [('V4_CAR_HERO',525),('V4_FACTORY_OVERVIEW',50)]:
 s.frame_set(f);s.camera=bpy.data.objects[n];s.render.filepath=str(R/'Renders'/('PRINCE_GIGA_EV_'+n+'.png'));bpy.ops.render.render(write_still=True);print('PRINCE_STILL',n,flush=True)
