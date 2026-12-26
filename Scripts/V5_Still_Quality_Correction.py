import bpy,math,bmesh
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
shell=bpy.data.collections['10 Optional Full Shell — toggle visibility'];M=bpy.data.materials
def cube(n,loc,d,m,rot=None):
 me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:
  for i in range(3):v.co[i]*=d[i]
 bm.to_mesh(me);bm.free();me.materials.append(M[m]);o=bpy.data.objects.new(n,me);shell.objects.link(o);o.location=loc
 if rot:o.rotation_euler=rot
 be=o.modifiers.new('Cladding edge','BEVEL');be.width=.014;be.segments=2;return o
# Close the previously missing central north roof strip, and add structural gable-end infill.
for x in [-25,-15,-5,5,15,25]:
 cube('V5 central north roof closure',(x,4,11.55),(9.98,8.12,.13),'Wall Ivory',(math.atan(-2.6/16),0,0))
 for dx in [-3.3,0,3.3]:cube('V5 roof standing seam',(x+dx,4,11.64),(.08,8.1,.07),'Stainless',(math.atan(-2.6/16),0,0))
for x in [-31.82,31.82]:
 # upper gable closure from approx 8.95 m to gabled roof, conceptual cladding.
 vv=[(x,-16,8.90),(x,16,8.90),(x,16,9.60),(x,0,12.2),(x,-16,9.60)]
 me=bpy.data.meshes.new('V5 gable end infill');me.from_pydata(vv,[],[(0,1,2,3,4)]);me.update();me.materials.append(M['Wall Ivory']);o=bpy.data.objects.new('V5 gable wall infill',me);shell.objects.link(o);sol=o.modifiers.new('Wall cladding thickness','SOLIDIFY');sol.thickness=.15
 # seal lower upper-panel gap, visually continuous with optional facade wall.
 cube('V5 end wall ribbon glazing',(x,0,8.25),(.20,31.8,1.30),'V5 Architectural glazing')
# Correct body-marriage camera so central support no longer occludes the body/chassis.
cam=bpy.data.objects['V5_05_Body_Marriage'];cam.location=(9.1,-.9,4.6);cam.rotation_euler=(Vector((10,5,3.0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=31
# Need exact stable camera assignments for stills. Native timeline retains camera markers in the saved file.
s.frame_set(1);s.camera=bpy.data.objects['V5_01_Campus_Cutaway'];shell.hide_render=True;shell.hide_viewport=True
s['Revision']='V5 final still quality correction: complete conceptual enclosed roof and clearer gantry camera; native timeline preserved'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'PRINCE_GIGA_EV_Industrial_V5_Review.blend'));print('V5_FINAL_NATIVE_SAVED',flush=True)
# Disable camera binding in memory only to prevent Blender render-time camera marker overrides.
for m in s.timeline_markers:m.camera=None
specs=[('01_Campus_Cutaway',50,False),('02_Enclosed_Exterior',50,True),('03_EV_Hero',525,False),('04_Battery_Pack',240,False),('05_Body_Marriage',355,False),('06_Robot_Conveyor',235,False),('07_AMR_Logistics',360,False),('08_Energy_Yard',610,False)]
out=R/'Renders'/'V5_Final';out.mkdir(exist_ok=True)
for name,f,closed in specs:
 s.frame_set(f);s.camera=bpy.data.objects['V5_'+name];shell.hide_viewport=not closed;shell.hide_render=not closed
 print('ACTUAL_CAMERA',name,s.camera.name,'FRAME',f,'SHELL',closed,flush=True)
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('FINAL_STILL',name,flush=True)
print('V5_FINAL_STILLS_DONE',flush=True)
