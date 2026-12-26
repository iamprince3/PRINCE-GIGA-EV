from pathlib import Path
p=Path(__file__).resolve().parent / "Final_PRINCE_GIGA_EV_Brand.py"
s=p.read_text(encoding="utf-8-sig").replace("if c.type=='FONT':","if hasattr(c,'body'):")
needle="# camera view for full vehicle"
idx=s.index(needle)
s=s[:idx]+'''# Native physical-status visual effects, not simulated PLC state; nominal green and task amber, red unlit.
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
''' + s[idx:]
p.write_text(s,encoding="utf-8")

