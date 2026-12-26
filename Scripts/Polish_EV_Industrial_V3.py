import bpy,math,bmesh
from mathutils import Vector
from pathlib import Path
from math import pi,sin,cos
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
ROB=bpy.data.collections['03 Robot Cells'];A=bpy.data.collections['01 Architecture'];M=bpy.data.materials
# Reduce scene brightness to reveal specular metal highlights, dark rubber and safety color; keep practical fixtures lit.
s.view_settings.exposure=-1.25;s.view_settings.look='AgX - Medium High Contrast'
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.42,.55,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.32
for n in bpy.data.lights:
 if n.type=='SUN':n.energy=1.75;n.angle=.09
 elif 'High bay' in n.name:n.energy=1400
 elif 'Interior production' in n.name:n.energy=700
 elif 'Large key' in n.name:n.energy=31000
 elif 'North rim' in n.name:n.energy=19000
# Labels: mount properly on fence and scale lettering to fit boards.
for o in list(ROB.objects):
 if o.name.startswith('Station code'):
  o.data.size=.17;o.data.materials.clear();o.data.materials.append(M['Lane White'])
 if o.name.startswith('Station board'):
  o.location.z=2.67
  code=o.name.split()[-1];t=bpy.data.objects.get('Station code '+code)
  if t:t.location.z=2.67
# Original custom lofted covers replace rectangular arm segments; 6R pivots preserved.
def loft(n,levels,axis,mat):
 # levels: along main axis, orthogonal cross section widths; rounded-octagonal industrial cast profile
 vs=[];N=8
 for a,w,h in levels:
  pts=[(-w*.5,-h*.32),(-w*.32,-h*.5),(w*.32,-h*.5),(w*.5,-h*.32),(w*.5,h*.32),(w*.32,h*.5),(-w*.32,h*.5),(-w*.5,h*.32)]
  vs.extend([(p,q,a) if axis=='Z' else (a,p,q) for p,q in pts])
 faces=[tuple(range(N-1,-1,-1))]
 for j in range(len(levels)-1):
  for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 faces.append(tuple(range((len(levels)-1)*N,len(levels)*N)))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],faces);me.update();me.materials.append(M[mat])
 for p in me.polygons:p.use_smooth=True
 return me
up=loft('Original forged upper arm profile',[(-.69,.46,.42),(-.46,.40,.36),(.02,.30,.30),(.49,.34,.35),(.69,.42,.40)],'Z','Robot Copper')
fore=loft('Original tapered wrist beam',[(-.53,.39,.43),(-.34,.36,.37),(.11,.28,.28),(.42,.25,.26),(.53,.31,.31)],'X','Robot Copper')
def cylmesh(n,r,d):
 me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=12,radius1=r,radius2=r,depth=d);bm.to_mesh(me);bm.free();me.materials.append(M['Stainless']);return me
bolt=cylmesh('Shared machined bolt',.043,.027);cap=cylmesh('Shared joint cap',.15,.064)
def obj(n,me,p,loc,axis=None):
 o=bpy.data.objects.new(n,me);ROB.objects.link(o);o.parent=p;o.location=loc
 if axis:o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 return o
for i in range(1,9):
 name=f'R{i:02d}';u=bpy.data.objects.get(name+' upper arm');f=bpy.data.objects.get(name+' forearm')
 if u:u.data=up
 if f:f.data=fore
 for j,rad,side in [(2,.24,.35),(3,.18,.25)]:
  p=bpy.data.objects[f'{name} / axis {j}']
  for sy in [-1,1]:
   obj(name+' sealed joint centre',cap,p,(0,sy*side,0),(0,1,0))
   for k in range(8):
    a=k*pi/4;obj(name+' service cover bolt',bolt,p,(rad*cos(a),sy*(side+.025),rad*sin(a)),(0,1,0))
 # end effector gripping plates have distinct metal faces, not monochrome
 for o in bpy.data.objects:
  if o.name.startswith(name+' gripper pad') and o.type=='MESH':o.data.materials.clear();o.data.materials.append(M['Rubber'])
# Improve framing; visible aisle, entire station and EV chassis without clipping, no overhead truss through energy hero.
poses=[
 [(1,(73,-85,59),(0,0,2.6)),(168,(57,-65,45),(1,0,2.6))],
 [(169,(-31,-4.2,5.3),(-20,6.2,1.7)),(336,(-13,-3.5,5.2),(-18,6.0,1.8))],
 [(337,(-1,-4.2,5.4),(7,5.6,1.5)),(504,(22,-4.0,5.7),(20,5.5,1.75))],
 [(505,(53,-17,13.5),(38,3.5,1.8)),(720,(58,-51,37),(11,-4,2.7))]
]
for i,po in enumerate(poses):
 c=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(f'CAM{i+1:02d}'))
 c.animation_data_clear();c.data.lens=[40,29,31,37][i]
 for f,p,t in po:
  c.location=p;c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler();c.keyframe_insert(data_path='location',frame=f);c.keyframe_insert(data_path='rotation_euler',frame=f)
# Add a separate freely navigable human-height review camera, not in cinematic cuts.
d=bpy.data.cameras.new('Walkthrough / human-height');d.lens=24;c=bpy.data.objects.new('Walkthrough / human-height',d);bpy.data.collections['08 Lighting and Camera'].objects.link(c);c.location=(-29,-4.6,1.9);c.rotation_euler=(Vector((10,5,1.7))-c.location).to_track_quat('-Z','Y').to_euler()
s.frame_set(235);s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM02'))
# Optimized neutral viewport: material colors, studio light and cavity, easy timeline edits.
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_shadows=True;sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
s['Revision']='V3 cinematic: cast-arm profiles, service bolts, controlled contrast, corrected shot framing, optional full shell, meaningful geometric handling animation'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'EV_Gigafactory_Industrial_V3.blend'))
print('V3_SAVE',len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.actions))
s.render.engine='BLENDER_EEVEE';s.render.resolution_percentage=65
for f in [50,235,420,610]:
 s.frame_set(f);s.render.filepath=str(R/'Renders'/f'V3_Cinematic_{f:03d}.png');bpy.ops.render.render(write_still=True)
print('V3_LIT_FRAMES_DONE')
