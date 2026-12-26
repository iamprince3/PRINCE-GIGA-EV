import bpy,math,json
from mathutils import Vector
from pathlib import Path
from math import pi,sin,cos,sqrt,atan2,acos
import bmesh
R=Path(__file__).resolve().parents[1];sc=bpy.context.scene
M={m.name:m for m in bpy.data.materials};C={c.name:c for c in bpy.data.collections}
A=C['01 Architecture'];ROB=C['03 Robot Cells'];BAT=C['02 Battery Assembly'];V=C['04 EV Assembly Line'];T=C['09 Labels and Markings'];L=C['05 Logistics and AMR'];K=C['08 Lighting and Camera']
def material_adjust(n,rgb,metal=None,rough=None):
 m=M[n];m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1)
 if metal is not None:p.inputs['Metallic'].default_value=metal
 if rough is not None:p.inputs['Roughness'].default_value=rough
material_adjust('Floor Epoxy',(.42,.46,.47),.10,.34);material_adjust('Concrete',(.36,.39,.41),0,.66)
material_adjust('Structural Steel',(.23,.27,.29),.55,.31);material_adjust('Wall Ivory',(.83,.85,.84),.1,.47)
material_adjust('Aluminium',(.70,.74,.76),.72,.25);material_adjust('Stainless',(.55,.61,.64),.8,.26)
material_adjust('Safety Yellow',(.95,.66,.045),.23,.37);material_adjust('Robot Copper',(.94,.32,.065),.48,.30)
material_adjust('Teal',(.075,.33,.42),.4,.34);material_adjust('Battery Blue',(.12,.22,.35),.46,.40)
material_adjust('Glass',(.12,.24,.30),.45,.20);material_adjust('Asphalt',(.115,.13,.145),.02,.8)
material_adjust('Graphite',(.067,.08,.095),.36,.4)
cache={}
def cube(n,xyz,d,m,c,bev=.02,parent=None,rot=None):
 key=(tuple(round(q,5) for q in d),m)
 me=cache.get(key)
 if me is None:
  me=bpy.data.meshes.new(n+' geometry');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:
   for i in range(3):v.co[i]*=d[i]
  bm.to_mesh(me);bm.free();me.materials.append(M[m]);cache[key]=me
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=xyz
 if parent:o.parent=parent
 if rot:o.rotation_euler=rot
 if bev:
  be=o.modifiers.new('Machined edge','BEVEL');be.width=bev;be.segments=2
 return o
def bar(n,a,b,w,m,c):
 a,b=Vector(a),Vector(b);d=b-a;return cube(n,(a+b)/2,(w,w,d.length),m,c,.01,rot=d.to_track_quat('Z','Y').to_euler())
def txt(n,body,xyz,size,mat,c,rot=(0,0,0)):
 cu=bpy.data.curves.new(n,'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.001
 o=bpy.data.objects.new(n,cu);c.objects.link(o);o.location=xyz;o.rotation_euler=rot;cu.materials.append(M[mat]);return o
def empty(n,xyz,c,p=None):
 o=bpy.data.objects.new(n,None);c.objects.link(o);o.location=xyz
 if p:o.parent=p
 return o
# Removable front and full roof, as a separate shell; cutaway default retains existing trusses.
S=bpy.data.collections.new('10 Optional Full Shell — toggle visibility');sc.collection.children.link(S);S.hide_render=True;S.hide_viewport=True
for x in range(-27,30,6):
 cube('South insulated facade',(x,-16,3.8),(5.75,.23,7.0),'Wall Ivory',S,.025)
 cube('Front ribbon glazing',(x,-16,8.25),(5.75,.21,1.8),'Glass',S,.025)
 for xx in range(5):cube('Facade vertical seam',(x-2.4+xx*1.2,-16.15,3.8),(.035,.04,7),'Stainless',S,0)
for x in [-25,-15,-5,5,15,25]:
 cube('South roof sheet',(x,-8,10.91),(9.96,16.18,.12),'Wall Ivory',S,.014,rot=(math.atan(2.6/16),0,0))
for y in range(-12,13,6):cube('East facility envelope',(31.75,y,4.25),(.21,5.78,7.0),'Wall Ivory',S,.02)
# Overhead bridge crane, visible in cutaway; smaller clear structure well above arms.
for y in [-2.5,12.8]:
 cube('Overhead crane runway',(0,y,7.8),(58,.28,.38),'Safety Yellow',A,.035)
 for x in range(-27,28,9):bar('Crane runway standoff',(x,y,7.8),(x,y,9.4),.12,'Structural Steel',A)
for x in [-14,13]:
 cube('Bridge crane girder',(x,5.15,7.55),(.62,15.2,.44),'Safety Yellow',A,.055)
 cube('Hoist trolley',(x,4.1,7.10),(1.06,.93,.50),'Graphite',A,.07)
 bar('Hoist cable',(x,4.1,6.84),(x,4.1,5.85),.023,'Graphite',A)
 cube('Hook block',(x,4.1,5.72),(.24,.32,.22),'Safety Yellow',A,.04)
# Larger floor signage, station IDs and manufacturing benches
for i,(x,y,sign) in enumerate([(-24,8,'CELL 01 / MODULE TRANSFER'),(-18,8,'CELL 02 / BUSBAR'),(-12,8,'CELL 03 / MODULE TEST'),(-2,9,'CELL 04 / PACK TRANSFER'),(5,9,'CELL 05 / PACK ASSEMBLY'),(11,9,'CELL 06 / CHASSIS'),(20,9,'CELL 07 / EOL'),(24,1,'CELL 08 / INSPECTION')]):
 # visible low cabinet and station tag toward aisle
 cube('Station board %02d'%i,(x,y-1.4,3.18),(2.2,.12,.53),'Graphite',ROB,.042)
 txt('Station code %02d'%i,sign,(x,y-1.47,3.18),.23,'White LED',ROB,(pi/2,0,0))
# 6-axis geometry-aware motion. Analytic 2-link positioning, tool-down with explicit local multi-axis orientation.
# Original arms: shoulder base 0.76m, L1=1.44m, forearm + first wrist =1.08+0.18m, tool tip 0.80m beyond q5.
# Gripper TCP placed at j6 local +0.51; terminal tiny tool marker at midpoint.
records=[];rigs=[]
for i in range(1,9):
 name=f'R{i:02d}'
 joints=[bpy.data.objects[f'{name} / axis {j}'] for j in range(1,7)]
 for o in joints:o.animation_data_clear()
 base,j2,j3,j4,j5,j6=joints
 # move bases closer to line for valid reach and correct envelope; last robot south of final conveyor.
 x=base.location.x;y=7.45 if i<=7 else 2.70
 base.location.y=y;sign=1 if i<=7 else -1
 # Explicit source tray near robot, target conveyor edge. Part geometry carried in scripted motion only.
 source=(x-.73,y-sign*.92,1.58);target=(x+.62,5.70 if i<=7 else 4.30,1.61)
 for p,n in [(source,'Source'),(target,'Destination')]:
  px,py,pz=p
  # Source is a real load fixture; target is a receiver pallet on conveyor.
  if n=='Source':
   cube(name+' source worktop',(px,py,pz-.30),(1.03,.72,.12),'Aluminium',ROB,.035)
   for dx in [-.38,.38]:
    for dy in [-.25,.25]:bar(name+' worktop leg',(px+dx,py+dy,.25),(px+dx,py+dy,pz-.36),.10,'Structural Steel',ROB)
  else:cube(name+' receiver fixture',(px,py,pz-.25),(.95,.68,.12),'Stainless',ROB,.025)
  cube(name+' location nest',(px,py,pz-.20),(.72,.50,.07),'Graphite',ROB,.025)
 payload=empty(name+' module handling part',source,ROB)
 cube(name+' transfer material',(0,0,-.072),(.36,.33,.145),'Battery Blue',ROB,.023,parent=payload)
 for s in [-1,1]:cube(name+' module contact rail',(s*.147,0,.01),(.055,.29,.025),'Copper',ROB,.007,parent=payload)
 # tool grip pad finger spacing keyframe. Original finger y +- .28; adjust local y based on open/closed.
 fingers=[o for o in j6.children if ('gripper finger' in o.name or 'gripper pad' in o.name)]
 origins={o:o.location.copy() for o in fingers}
 # 6.0s cycle, source approach, grasp, lift, translate, lower, release, small retreat. Smoothstep within segments.
 route=[(0,source[0],source[1],source[2]+.42,0),(24,*source,0),(36,*source,1),(58,source[0],source[1],source[2]+.42,1),(90,target[0],target[1],target[2]+.42,1),(112,*target,1),(124,*target,0),(144,target[0],target[1],target[2]+.42,0),(168,source[0],source[1],source[2]+.42,0)]
 def interp(t,route=tuple(route)):
  for a,b in zip(route,route[1:]):
   if t<=b[0]:
    u=(t-a[0])/(b[0]-a[0]);u=max(0,min(1,u));s=u*u*(3-2*u)
    return tuple(a[k]+s*(b[k]-a[k]) for k in range(1,5))
  return route[-1][1:]
 # inverse analytically solve wrist point. x+y wrist target, z tip+tool length.
 def solve(p):
  dx,dy=p[0]-x,p[1]-y;r=sqrt(dx*dx+dy*dy);z=p[2]+.80-(base.location.z+j2.location.z)
  l1,l2=1.44,1.26
  c=(r*r+z*z-l1*l1-l2*l2)/(2*l1*l2)
  if abs(c)>1+1e-8:raise ValueError(f'{name} unreachable {p} c={c}')
  # angle from horizontal, conventional elbow-down branch. q2 from vertical.
  beta=-acos(max(-1,min(1,c)));alpha=atan2(z,r)-atan2(l2*sin(beta),l1+l2*cos(beta))
  q2=pi/2-alpha;q3=pi/2-(alpha+beta)-q2-pi/2 # forearm nominal +x relative upper local
  # total forearm world rotation about y = q2+q3; world x direction angle -(q2+q3)
  # -alpha-beta => q2+q3=-(alpha+beta)
  q3=-(alpha+beta)-q2
  q5=pi/2-(q2+q3)
  return atan2(dy,dx),q2,q3,0,q5,0
 for f in sorted(set(range(1,721,4))|{720}):
  t=(f-1+(i-1)*13)%168;p=interp(t);q=solve(p[:3]);base.rotation_euler=(0,0,q[0]);j2.rotation_euler=(0,q[1],0);j3.rotation_euler=(0,q[2],0);j4.rotation_euler=(q[3],0,0);j5.rotation_euler=(0,q[4],0);j6.rotation_euler=(q[5],0,0)
  for o in joints:o.keyframe_insert(data_path='rotation_euler',frame=f)
  for o,v in origins.items():
   o.location=v.copy();o.location.y=v.y*(1-.41*p[3]);o.keyframe_insert(data_path='location',frame=f)
  # material follows command geometry during grasp, otherwise rests on fixture. Multiple cycles abstract exchange.
  payload.location=p[:3] if 36<=t<=112 else (target if 112<t<168 else source)
  payload.keyframe_insert(data_path='location',frame=f)
  # avoid visible magical teleport on the reset: material replacement occurs out-of-view with hidden buffer.
  # all motion is choreography, not dynamic simulation
  payload.hide_render=(t>=144 or t<12);payload.hide_viewport=False;payload.keyframe_insert(data_path='hide_render',frame=f)
 rigs.append((name,joints,source,target,interp,solve,payload))
# resample kinematic alignment from actual world transform; record only geometric consistency for intended contacts and intermediate actual transforms
for f in range(1,721,4):
 sc.frame_set(f);bpy.context.view_layer.update()
 for i,(name,joints,source,target,interp,solve,payload) in enumerate(rigs):
  t=(f-1+i*13)%168;pt=interp(t);tcp=joints[-1].matrix_world@Vector((.51,0,0));err=(tcp-Vector(pt[:3])).length
  records.append({'robot':name,'frame':f,'position_error_m':round(err,7),'gripped':36<=t<=112,'tcp':list(tcp),'target':pt[:3]})
mx=max(r['position_error_m'] for r in records)
print('KINEMATIC_TARGET_SAMPLES',len(records),'MAX_TCP_ERROR_M',mx)
(R/'Checkpoints'/'V2_Robot_Geometry_Validation.json').write_text(json.dumps({'samples':len(records),'max_tcp_error_m':mx,'records':records,'disclaimer':'Geometric target matching in Blender only; no swept-volume collision or physical robot calibration'},indent=2))
# AMR motion: linear position interpolation; avoid crossing through racking, abrupt yaw under-rotations.
# Replace with one-way lane loop around lower clear aisle. Vehicle position in 4 lanes staggered, slow corner arcs.
for i in range(1,5):
 root=bpy.data.objects[f'AMR-{i:02d}'];root.animation_data_clear()
 route=[(-1,-8.1),(22.7,-8.1),(24.0,-9.4),(22.7,-11.2),(-1,-11.2),(-2.2,-9.8),(-1,-8.1)]
 lengths=[math.dist(a,b) for a,b in zip(route,route[1:])];cum=[0]
 for l in lengths:cum.append(cum[-1]+l)
 prev=None
 for f in range(1,721,4):
  s=((f-1)/720+(i-1)/4)%1*cum[-1];seg=next((k for k in range(len(lengths)) if cum[k]<=s<cum[k+1]),len(lengths)-1);u=(s-cum[seg])/lengths[seg];a,b=route[seg],route[seg+1]
  q=atan2(b[1]-a[1],b[0]-a[0])
  if prev is not None:
   while q-prev>pi:q-=2*pi
   while q-prev< -pi:q+=2*pi
  prev=q;root.location=(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),.25);root.rotation_euler.z=q
  root.keyframe_insert(data_path='location',frame=f);root.keyframe_insert(data_path='rotation_euler',frame=f)
 # no collision claim; conceptual route separation.
# Upgrade practical lighting and cleaner camera framing. Four shots; wider establishing, then true interior crane/robot and EV, ending energy.
for n in list(bpy.data.lights):
 if n.type=='AREA':
  if 'High bay' in n.name:n.energy=4000;n.size=7
  elif 'Large key' in n.name:n.energy=60000
  elif 'North rim' in n.name:n.energy=45000
 if n.type=='SUN':n.energy=2.7;n.angle=.085
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.44,.53,.65,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.65
# Additional overhead and close detail lighting; no lighting machinery obstruction
def area(n,p,t,power,size,col):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col;o=bpy.data.objects.new(n,d);K.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for x in [-26,-18,-10,-2,6,14,22]:area('Interior production bay practical',(x,3.5,8.4),(x,6,0),1900,5,(.89,.94,1))
poses=[
 [(1,(72,-84,60),(0,0,2.2)),(168,(58,-65,46),(1,0,2.1))],
 [(169,(-27,-1,4.35),(-21,6.7,1.7)),(336,(-15,-.5,4.1),(-18,6.5,1.63))],
 [(337,(1,-2.25,4.8),(7,6,1.55)),(504,(22,-1.2,4),(20,5.4,1.72))],
 [(505,(34,-18,7.0),(31,3,1.7)),(720,(53,-42,28),(12,-5,1.5))]
]
names=['CAM01','CAM02','CAM03','CAM04']
for idx,name in enumerate(names):
 cam=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(name));cam.animation_data_clear();cam.data.lens=[42,39,37,42][idx]
 for f,p,t in poses[idx]:
  cam.location=p;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
 next(m for m in sc.timeline_markers if m.camera==cam).frame=poses[idx][0][0]
sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=75
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35
sc.render.fps=24;sc.frame_set(220);sc.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM02'))
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_shadows=True;sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
sc['Revision']='V2: brighter industrial palette, optional enclosure, geometry-targeted six-joint handling choreography, route and camera revisions'
sc['Concept disclaimer']='Cinematic model; no real robot controller, collision physics, building structural/electrical certification, manufacturer CAD or performance guarantee'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'EV_Gigafactory_Industrial_V2.blend'))
print('V2_SAVED',len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.actions))

