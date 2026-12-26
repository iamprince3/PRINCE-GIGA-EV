import bpy,math,json
from mathutils import Vector
from pathlib import Path
from math import sqrt,atan2,acos,pi,cos,sin
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
ROB=bpy.data.collections['03 Robot Cells'];VEH=bpy.data.collections['04 EV Assembly Line'];M=bpy.data.materials
# Remove protruding roof rails; cabin remains a continuous glazed surface.
for o in list(bpy.data.objects):
 if o.name.startswith('V4 painted roof rails'):bpy.data.objects.remove(o,do_unlink=True)
# Actual end-of-line station R08 uses non-contact inspection head, not a nonexistent handling fixture overlapping vehicle.
for o in list(bpy.data.objects):
 if o.name.startswith('R08 source worktop') or o.name.startswith('R08 worktop leg') or o.name.startswith('R08 receiver fixture') or o.name.startswith('R08 location nest') or o.name.startswith('R08 module handling part') or o.name.startswith('R08 transfer material') or o.name.startswith('R08 module contact rail') or o.name.startswith('R08 gripper finger') or o.name.startswith('R08 gripper pad') or o.name.startswith('R08 EOAT plate'):
  bpy.data.objects.remove(o,do_unlink=True)
# Replace end effector with a compact scanner box and lenses.
def box(name,loc,d,m,p):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 ROB.objects.link(o);o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.parent=p;o.location=loc;o.data.materials.append(M[m]);be=o.modifiers.new('Housing edge','BEVEL');be.width=.04;be.segments=3;return o
def cyl(name,loc,r,h,m,p):
 bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=r,depth=h);o=bpy.context.object;o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 ROB.objects.link(o);o.parent=p;o.location=loc;o.rotation_euler=Vector((1,0,0)).to_track_quat('Z','Y').to_euler();o.data.materials.append(M[m]);return o
joints=[bpy.data.objects[f'R08 / axis {i}'] for i in range(1,7)];base,j2,j3,j4,j5,j6=joints
box('R08 optical inspection head',(.29,0,0),(.26,.28,.28),'Graphite',j6)
cyl('R08 optical lens',(.438,0,0),.098,.065,'Cyan LED',j6)
# R08 side inspection stays clear of the vehicle body y~4.0–5.96. Scan points over adjacent fixture-free side corridor y=3.45.
# Keep wrist downward; sensor points downward at industrial side-check corridor, not physical inspection.
x,y=base.location.x,base.location.y
def ik(p,tool=.77):
 dx,dy=p[0]-x,p[1]-y;rr=sqrt(dx*dx+dy*dy);zz=p[2]+tool-(base.location.z+j2.location.z);l1,l2=1.44,1.26;c=(rr*rr+zz*zz-l1*l1-l2*l2)/(2*l1*l2)
 if abs(c)>1+1e-7:raise ValueError('R08 unreachable optical target')
 b=-acos(max(-1,min(1,c)));a=atan2(zz,rr)-atan2(l2*sin(b),l1+l2*cos(b));q2=pi/2-a;q3=-(a+b)-q2;q5=pi/2-(q2+q3)
 return atan2(dy,dx),q2,q3,0,q5,0
# scan along x side, never cross y3.65 with sensor housing; idle lift then descend. No validated real sensor coverage.
for o in joints:o.animation_data_clear()
targets=[]
for f in range(1,721,4):
 t=(f-1)/720;xx=x-.65+1.3*(.5-.5*cos(2*pi*t));yy=3.49+.08*sin(2*pi*t);zz=2.04+.22*(.5+.5*cos(2*pi*t))
 q=ik((xx,yy,zz),.77)
 base.rotation_euler=(0,0,q[0]);j2.rotation_euler=(0,q[1],0);j3.rotation_euler=(0,q[2],0);j4.rotation_euler=(q[3],0,0);j5.rotation_euler=(0,q[4],0);j6.rotation_euler=(q[5],0,0)
 for o in joints:o.keyframe_insert(data_path='rotation_euler',frame=f)
 targets.append((f,xx,yy,zz))
# Shift pack-line working targets to side fixtures, outside 1.79m pack envelope and clear of wheels.
# preserve exact source and geometry; use revised target y6.38, slight x shifts if needed.
def solve(p,base,j2):
 x,y=base.location.x,base.location.y;dx,dy=p[0]-x,p[1]-y;rr=sqrt(dx*dx+dy*dy);zz=p[2]+.80-(base.location.z+j2.location.z);l1,l2=1.44,1.26;c=(rr*rr+zz*zz-l1*l1-l2*l2)/(2*l1*l2)
 if abs(c)>1+1e-8:raise ValueError('unreachable target')
 b=-acos(max(-1,min(1,c)));a=atan2(zz,rr)-atan2(l2*sin(b),l1+l2*cos(b));q2=pi/2-a;q3=-(a+b)-q2;return atan2(dy,dx),q2,q3,0,pi/2-(q2+q3),0
checks=[]
for i in range(1,8):
 n=f'R{i:02d}';js=[bpy.data.objects[f'{n} / axis {j}'] for j in range(1,7)];base,j2,j3,j4,j5,j6=js
 if i<3:continue
 old_target=(base.location.x+.62,5.70,1.61)
 new_target=(base.location.x+(.30 if i==3 else .62),5.70 if i==3 else 6.40,1.61 if i<=3 else 1.80)
 # adjust existing receiver nest by actual delta; these are side-station fixture bodies, not body-on-body collision claim.
 for o in list(ROB.objects):
  if o.name.startswith(n+' receiver fixture') or (o.name.startswith(n+' location nest') and abs(o.location.y-old_target[1])<.02):
   o.location+=Vector(new_target)-Vector(old_target)
   if i>=4:o.scale.y=.65
 source=(base.location.x-.73,base.location.y-.92,1.58)
 a=source;b=new_target
 route=[(0,a[0],a[1],a[2]+.42,0),(24,*a,0),(36,*a,1),(58,a[0],a[1],a[2]+.42,1),(90,b[0],b[1],b[2]+.42,1),(112,*b,1),(124,*b,0),(144,b[0],b[1],b[2]+.42,0),(168,a[0],a[1],a[2]+.42,0)]
 def interp(t):
  for c,d in zip(route,route[1:]):
   if t<=d[0]:
    u=max(0,min(1,(t-c[0])/(d[0]-c[0])));w=u*u*(3-2*u);return tuple(c[k]+w*(d[k]-c[k]) for k in range(1,5))
  return route[-1][1:]
 for o in js:o.animation_data_clear()
 payload=bpy.data.objects[n+' module handling part'];payload.animation_data_clear()
 for f in sorted(set(range(1,721,4))|{720}):
  t=(f-1+(i-1)*13)%168;p=interp(t);q=solve(p[:3],base,j2);base.rotation_euler=(0,0,q[0]);j2.rotation_euler=(0,q[1],0);j3.rotation_euler=(0,q[2],0);j4.rotation_euler=(q[3],0,0);j5.rotation_euler=(0,q[4],0);j6.rotation_euler=(q[5],0,0)
  for o in js:o.keyframe_insert(data_path='rotation_euler',frame=f)
  payload.location=p[:3] if 36<=t<=112 else (b if 112<t<168 else a);payload.keyframe_insert(data_path='location',frame=f);payload.hide_render=(t>=144 or t<12);payload.keyframe_insert(data_path='hide_render',frame=f)
  checks.append((n,f,p[:3],36<=t<=112))
# Actual render-only review of final snapshot: frame at 525, R08 scans adjacent corridor, visual EV is unobstructed.
s.frame_set(525)
# reposition car hero camera slightly to front quarter while staying inside architecture. Scanner column x27 now behind car edge.
o=bpy.data.objects['V4_CAR_HERO'];o.location=(22.0,-1.0,5.95);o.rotation_euler=(Vector((25.0,5,1.96))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=36;s.camera=o
# Reopen validation of end-effector intended target at sampled positions, same IK math and final native transforms.
errs=[];scanerrs=[];grips=[]
per={}
for n,f,p,g in checks:per.setdefault(f,[]).append((n,p,g))
for f,entries in per.items():
 s.frame_set(f);bpy.context.view_layer.update()
 for n,p,g in entries:
  j=bpy.data.objects[n+' / axis 6'];tcp=j.matrix_world@Vector((.51,0,0));errs.append((tcp-Vector(p)).length)
  if g:grips.append((tcp-bpy.data.objects[n+' module handling part'].matrix_world.translation).length)
for f,x,y,z in targets:
 s.frame_set(f);bpy.context.view_layer.update();j=bpy.data.objects['R08 / axis 6'];a=j.matrix_world@Vector((.48,0,0));scanerrs.append((a-Vector((x,y,z))).length)
# wrist tool length actually .29+.48=.77 yes; geometry consistency only.
out={'pack_robot_target_samples':len(errs),'max_target_alignment_error_m':max(errs),'gripped_payload_samples':len(grips),'max_gripped_error_m':max(grips),'R08_optical_scan_samples':len(scanerrs),'R08_max_alignment_error_m':max(scanerrs),'note':'All geometric animation checks only; no swept-volume collision model or optical inspection certification.'}
(ROOT/'Checkpoints'/'PINKS_V4_Robot_Revision.json').write_text(json.dumps(out,indent=2))
s.frame_set(525);s.camera=o;s['Revision']='V4.1 PINKS EV GIGA — credible EV geometry, detailed battery cutaway, robot side-tool targets, AMR route, mounted corporate and station signage. Review only, no video.'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'PINKS_EV_GIGA_Industrial_V4_Review.blend'))
print('REVIEW_SAVE',out,flush=True)
for name,f in [('V4_CAR_HERO',525),('V4_ROBOT_ASSEMBLY',235),('V4_PACK_CUTAWAY',240),('V4_AMR_ROUTE',360),('V4_FACTORY_OVERVIEW',50)]:
 s.frame_set(f);s.camera=bpy.data.objects[name];s.render.filepath=str(ROOT/'Renders'/('PINKS_REVIEW_'+name+'.png'));bpy.ops.render.render(write_still=True);print('REVIEW_STILL',name,flush=True)
