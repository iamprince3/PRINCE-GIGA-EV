import bpy, math, random, os, sys, json
from mathutils import Vector, Quaternion
from pathlib import Path
from math import pi,sin,cos
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"Renders"; OUT.mkdir(exist_ok=True)
random.seed(27)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=32
sc.cycles.use_denoising=True
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=70
sc.render.fps=24;sc.frame_start=1;sc.frame_end=720
sc.view_settings.view_transform='AgX'
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=False
world=bpy.data.worlds.new('GIGA • industrial world') if not sc.world else sc.world
sc.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.32,.43,1);world.node_tree.nodes['Background'].inputs[1].default_value=.48
def mat(n,col,metal=0,rough=.4,noise=0,em=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if em:bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=em
 if noise:
  tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=42;tex.inputs['Detail'].default_value=2
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=noise;bump.inputs['Distance'].default_value=.035;nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
M={}
for x in [
 ('Concrete',(.19,.22,.24),0,.72,.14,0),('Floor Epoxy',(.26,.31,.32),.1,.38,.035,0),('Structural Steel',(.12,.17,.21),.75,.27,.06,0),('Aluminium',(.58,.64,.67),.82,.24,.035,0),('Stainless',(.35,.43,.46),.85,.21,.025,0),('Wall Ivory',(.73,.77,.74),.13,.6,0,0),('Safety Yellow',(.95,.54,.035),.3,.35,0,0),('Robot Copper',(.93,.25,.035),.6,.27,.035,0),('Rubber',(.022,.027,.032),.03,.82,.045,0),('Graphite',(.045,.07,.09),.55,.38,0,0),('Teal',(.045,.36,.38),.5,.32,0,0),('Glass',(.19,.33,.39),.6,.18,0,0),('Red',(.79,.03,.025),.2,.32,0,0),('Green',(.035,.66,.18),.2,.32,0,1.4),('White LED',(.72,.87,1),0,.18,0,4),('Cyan LED',(.03,.65,1),0,.22,0,2),('Warm LED',(1,.56,.19),0,.25,0,2),('PV Blue',(.025,.09,.23),.5,.26,0,0),('Cardboard',(.46,.26,.12),0,.9,.03,0),('Asphalt',(.065,.073,.079),0,.83,.15,0),('Grass',(.09,.19,.12),0,.85,.16,0),('Battery Blue',(.08,.27,.47),.63,.34,0,0),('Copper',(.65,.24,.06),.88,.22,0,0),('Lane White',(.85,.83,.68),0,.6,0,0)
]:M[x[0]]=mat(*x)
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
C={n:col(n) for n in ['01 Architecture','02 Battery Assembly','03 Robot Cells','04 EV Assembly Line','05 Logistics and AMR','06 Utility and Energy','07 Exterior','08 Lighting and Camera','09 Labels and Markings']}
def link(o,group):
 for c in list(o.users_collection):c.objects.unlink(o)
 C[group].objects.link(o)
def finish(o,n,m,group):
 o.name=n;link(o,group)
 if m:o.data.materials.append(M[m])
 return o
import bmesh
MESH_CACHE={}
def cube(n,xyz,dims,m,g,bev=.025,rot=None):
 key=("cube",tuple(round(float(q),5) for q in dims),m)
 me=MESH_CACHE.get(key)
 if me is None:
  me=bpy.data.meshes.new(n+" mesh"); bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:
   for i in range(3):v.co[i]*=dims[i]
  bm.to_mesh(me);bm.free();me.materials.append(M[m]);MESH_CACHE[key]=me
 o=bpy.data.objects.new(n,me);C[g].objects.link(o);o.location=xyz
 if rot:o.rotation_euler=rot
 if bev:
  mod=o.modifiers.new('Manufactured edge','BEVEL');mod.width=bev;mod.segments=2
  mod=o.modifiers.new('Weighted normal','WEIGHTED_NORMAL')
 return o
def cyl(n,xyz,r,depth,m,g,axis=None,verts=20,bev=.014):
 key=("cyl",round(r,5),round(depth,5),m,verts)
 me=MESH_CACHE.get(key)
 if me is None:
  me=bpy.data.meshes.new(n+" mesh");bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=verts,radius1=r,radius2=r,depth=depth)
  bm.to_mesh(me);bm.free();me.materials.append(M[m]);MESH_CACHE[key]=me
  for p in me.polygons:p.use_smooth=True
 o=bpy.data.objects.new(n,me);C[g].objects.link(o);o.location=xyz
 if axis is not None:o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 if bev:mod=o.modifiers.new('Edge chamfer','BEVEL');mod.width=bev;mod.segments=2
 return o
def bar(n,a,b,w,m,g,rect=None):
 a,b=Vector(a),Vector(b);d=b-a
 return cube(n,(a+b)/2,(w,rect or w,d.length),m,g,.015,d.to_track_quat('Z','Y').to_euler())
def pipe(n,a,b,r,m,g):
 a,b=Vector(a),Vector(b);return cyl(n,(a+b)/2,r,(b-a).length,m,g,b-a,16,.005)
def text(n,t,xyz,size,m='Lane White',rot=(0,0,0),align='CENTER',g='09 Labels and Markings'):
 cu=bpy.data.curves.new(n,'FONT');cu.body=t;cu.align_x=align;cu.align_y='CENTER';cu.size=size;cu.extrude=.001;cu.bevel_depth=.0015
 o=bpy.data.objects.new(n,cu);C[g].objects.link(o);o.location=xyz;o.rotation_euler=rot;cu.materials.append(M[m]);return o
def empty(n,xyz,g,parent=None):
 o=bpy.data.objects.new(n,None);C[g].objects.link(o);o.location=xyz
 if parent:o.parent=parent
 return o
def attach(o,p): # world-space preserve
 mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw;return o
def local(o,p):o.parent=p;return o
def mesh(n,verts,faces,m,g):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);C[g].objects.link(o);o.data.materials.append(M[m]);return o
def plate(n,coords,z,thick,m,g):
 v=[(x,y,z) for x,y in coords]+[(x,y,z+thick) for x,y in coords];k=len(coords)
 faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 o=mesh(n,v,faces,m,g);be=o.modifiers.new('Rounded sheet','BEVEL');be.width=.024;be.segments=3;return o
def sign(t,loc,width,g='09 Labels and Markings'):
 x,y,z=loc;cube(t+' • sign housing',(x,y,z),(width,.14,.9),'Graphite',g,.05)
 text(t+' • signage',t,(x,y-.081,z),.44,'White LED',(pi/2,0,0),g=g)
A='01 Architecture';B='02 Battery Assembly';R='03 Robot Cells';V='04 EV Assembly Line';L='05 Logistics and AMR';U='06 Utility and Energy';E='07 Exterior';K='08 Lighting and Camera';T='09 Labels and Markings'
# master site, 64 x 34 m hall, genuine metric scene
sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
cube('Site foundation',(0,0,-.52),(95,66,1),'Concrete',E,.12)
cube('Perimeter asphalt',(0,0,.005),(90,62,.08),'Asphalt',E,.06)
cube('Factory slab',(0,0,.12),(64,34,.24),'Floor Epoxy',A,.06)
for x in range(-30,31,5):
 cube('Concrete expansion seam',(x,0,.248),(.025,33.6,.005),'Graphite',A,0)
for y in [-15,-10,-5,0,5,10,15]:cube('Concrete expansion seam',(0,y,.248),(63.6,.025,.005),'Graphite',A,0)
# walls and repeated columns
for x in range(-30,31,6):
 for y in [-16,16]:
  cube('Steel I-column web',(x,y,5.3),(.28,.38,10.4),'Structural Steel',A,.015)
  for dx in [-.25,.25]:cube('Steel I-column flange',(x+dx,y,5.3),(.16,.62,10.4),'Structural Steel',A,.012)
  cube('Column anchored footing',(x,y,.38),(.86,.86,.26),'Stainless',A,.028)
for x in range(-27,30,6):
 cube('Upper rear translucent glazing',(x,16,7.4),(5.75,.19,1.8),'Glass',A,.016)
 cube('Rear insulated cladding',(x,16,4.2),(5.7,.23,4.4),'Wall Ivory',A,.015)
 for i in range(5):cube('Cladding rib',(x-2.4+i*1.2,15.86,4.2),(.035,.04,4.4),'Stainless',A,0)
 cube('Rear top parapet',(x,16,9.7),(5.7,.24,.8),'Wall Ivory',A,.02)
# short cutaway end, rear/left only
for y in range(-12,13,6):
 cube('West cladding',(-31.75,y,4.25),(.22,5.75,6.95),'Wall Ivory',A,.022)
 cube('West glazing',(-31.8,y,8.25),(.21,5.75,1.45),'Glass',A,.01)
for x in [-30,-18,-6,6,18,30]:
 # gabled truss cross section from y -16 to +16
 bar('Lower truss chord',(x,-16,9.6),(x,16,9.6),.24,'Structural Steel',A)
 bar('North sloped roof chord',(x,0,12.2),(x,16,9.6),.26,'Structural Steel',A)
 bar('South sloped roof chord',(x,-16,9.6),(x,0,12.2),.26,'Structural Steel',A)
 for y in range(-16,16,4):
  za=12.2-2.6*abs(y)/16;zb=12.2-2.6*abs(y+4)/16
  bar('Triangulated diagonal',(x,y,9.6),(x,y+4,zb),.15,'Structural Steel',A)
  bar('Truss vertical',(x,y,9.6),(x,y,za),.12,'Structural Steel',A)
for y in [-16,-8,0,8,16]:
 bar('Longitudinal roof purlin',(-31,y,12.2-2.6*abs(y)/16),(31,y,12.2-2.6*abs(y)/16),.15,'Structural Steel',A)
# retained rear roof strips and gutters, open south for viewing
for x in [-27,-15,-3,9,21,29]:
 cube('Rear roof standing seam',(x,12,10.42),(11.8,8,.12),'Wall Ivory',A,.018,(math.atan(-2.6/16),0,0))
for x in range(-30,30,3):
 cube('Roof ridged seam',(x,12,10.49),(.075,8,.09),'Stainless',A,.006,(math.atan(-2.6/16),0,0))
# utility lines, overhead lights, ventilation
for y,z,ma in [(12,8.7,'Teal'),(11.2,8.1,'Safety Yellow'),(10.6,8.35,'Red')]:
 pipe('Overhead process main',(-29,y,z),(29,y,z),.15,ma,A)
 for x in range(-28,30,7):
  cyl('Pipe coupling',(x,y,z),.204,.19,'Stainless',A,(1,0,0));bar('Pipe suspension',(x,y,z+.15),(x,y,9.7),.065,'Stainless',A)
for x in range(-24,27,8):
 cube('HVAC rectangular trunk',(x,13.5,8.8),(7.9,.8,.55),'Aluminium',A,.06)
 for y in [-9,0,9]:
  cube('Suspended LED housing',(x,y,9.2),(2.4,.35,.12),'Graphite',A,.025)
  cube('LED linear diffuser',(x,y,9.125),(2.35,.265,.04),'White LED',A,.009)
  for dx in [-.9,.9]:bar('Light suspension',(x+dx,y,9.28),(x+dx,y,10.4),.035,'Graphite',A)
# site/factory zoning
def stripe(x,y,length,width,rot=0,m='Safety Yellow'):
 return cube('Safety floor stripe',(x,y,.251),(length,width,.012),m,T,0,(0,0,rot))
def zone(cx,cy,l,w,label):
 for yy in [cy-w/2,cy+w/2]:stripe(cx,yy,l,.11)
 for xx in [cx-l/2,cx+l/2]:stripe(xx,cy,w,.11,pi/2)
 text(label,label,(cx,cy-w/2+.55,.267),.57,'Lane White')
zone(-18,5,20,14,'01  BATTERY MODULE ASSEMBLY')
zone(5,5,24,14,'02  PACK & BODY INTEGRATION')
zone(23,5,11,14,'03  END OF LINE TEST')
zone(-14,-9,22,5.3,'04  MATERIAL LOGISTICS')
zone(16,-9,23,5.3,'05  AMR DELIVERY LOOP')
for y in [-14,-5.8]:
 stripe(0,y,61,.1,0,'Lane White')
for x in range(-28,30,4):
 stripe(x,-13.35,2,.08,0,'Lane White')
# industrial roller conveyors
def roller_line(n,x1,x2,y,z,w,g,spacing=.38):
 ln=x2-x1;cx=(x1+x2)/2
 cube(n+' underframe',(cx,y,z-.28),(ln,w,.18),'Graphite',g,.04)
 for side in [-1,1]:
  cube(n+' edge side rail',(cx,y+side*w/2,z),(ln,.14,.26),'Aluminium',g,.018)
  for x in range(math.ceil(x1+.25),math.floor(x2),2):
   bar(n+' frame leg',(x,y+side*(w/2-.1),.25),(x,y+side*(w/2-.1),z-.09),.13,'Structural Steel',g)
   cube(n+' foot plate',(x,y+side*(w/2-.1),.28),(.30,.28,.07),'Stainless',g,.01)
 for i in range(round(ln/spacing)):
  x=x1+spacing*(i+.5);cyl(n+' steel roller',(x,y,z+.13),.105,w-.14,'Stainless',g,(0,1,0),16,.007)
  for s in [-1,1]:cyl(n+' roller bearing',(x,y+s*(w/2-.12),z+.13),.13,.10,'Graphite',g,(0,1,0),12)
roller_line('Module infeed',-28,-9,5,1.03,1.95,B)
roller_line('Pack integration',-7,14,5,1.08,3.5,V,.47)
roller_line('Vehicle final test',16,28,5,1.08,3.5,V,.47)
# battery modules and packs
def module(x,y,z,small=False):
 w,l,h=(.92,1.12,.42)
 cube('Cell module casing',(x,y,z+h/2),(l,w,h),'Aluminium',B,.06)
 for s in [-1,1]:cube('Battery end protection',(x+s*.53,y,z+.25),(.09,w,.36),'Battery Blue',B,.018)
 for i in range(6):
  for j in range(4):
   X=x-.42+i*.168;Y=y-.30+j*.20
   cyl('2170 cell can',(X,Y,z+h+.034),.071,.068,'Graphite',B,verts=12,bev=.003)
   cyl('Cell positive terminal',(X,Y,z+h+.074),.028,.014,'Copper',B,verts=12,bev=.002)
 for s in [-1,1]:cube('Copper busbar',(x,y+s*.28,z+h+.10),(.86,.065,.022),'Copper',B,.006)
 cube('Module cover edge',(x,y-.47,z+.24),(1.0,.04,.37),'Battery Blue',B,.005)
 text('Module code','HV MODULE',(x,y,z+h+.114),.105,'Lane White')
for x in [-25,-20,-15,-10.5]:module(x,5,1.18)
def pack(x,y,z):
 # EV underbody tray with realistic ribs and cell segments
 cube('Battery pack extruded perimeter',(x,y,z+.10),(3.65,2.0,.20),'Aluminium',V,.065)
 cube('Pack gasket',(x,y,z+.212),(3.43,1.78,.034),'Graphite',V,.03)
 for i in range(4):
  for j in range(3):
   X=x-1.23+i*.81;Y=y-.54+j*.54
   cube('Pack prismatic module',(X,Y,z+.33),(.73,.45,.22),'Battery Blue',V,.022)
   for a in range(4):cube('Module top cooling rib',(X-.24+a*.16,Y,z+.447),(.05,.40,.032),'Stainless',V,.004)
   cube('Terminal strip',(X,Y+.17,z+.46),(.60,.07,.03),'Copper',V,.005)
 for s in [-1,1]:
  cube('Pack side channel',(x,y+s*.94,z+.33),(3.61,.095,.28),'Stainless',V,.014)
  for i in range(8):cyl('Pack mounting bolt',(x-1.55+i*.44,y+s*.94,z+.488),.043,.04,'Graphite',V,verts=8)
 cube('HV disconnect',(x+1.65,y,z+.35),(.26,.4,.23),'Robot Copper',V,.036)
for x in [-4,3]:pack(x,5,1.23)
# equipment and fencing
def cabinet(n,x,y,g):
 cube(n+' enclosure',(x,y,1.28),(.82,.65,2.02),'Graphite',g,.04)
 cube(n+' front panel',(x,y-.337,1.25),(.72,.035,1.81),'Aluminium',g,.025)
 for i in range(7):cube(n+' cooling louvre',(x,y-.363,.54+i*.065),(.55,.024,.02),'Graphite',g,.004)
 cube(n+' HMI display',(x,y-.369,1.74),(.42,.042,.32),'Glass',g,.025)
 cube(n+' screen active area',(x,y-.396,1.74),(.33,.013,.22),'Cyan LED',g,.014)
 for i,ma in enumerate(['Green','Safety Yellow','Red']):cyl(n+' control',(x-.18+i*.18,y-.397,1.45),.057,.045,ma,g,(0,1,0),16)
 cube(n+' signal tower',(x,y,2.42),(.09,.09,.32),'Graphite',g,.009)
 for i,ma in enumerate(['Green','Warm LED','Red']):cyl(n+' stacklight',(x,y,2.34+i*.10),.07,.085,ma,g,verts=12)
def fence(x1,x2,y1,y2):
 for x in [x1,x2]:
  for y in [y1,y2]:cube('Interlocked cage upright',(x,y,1.35),(.1,.1,2.2),'Safety Yellow',R,.015)
 for x in [x1,x2]:
  for z in [.4,2.36]:bar('Cage side rail',(x,y1,z),(x,y2,z),.075,'Safety Yellow',R)
  for k in range(1,round((y2-y1)/.25)):
   y=y1+k*.25;bar('Mesh vertical',(x,y,.4),(x,y,2.36),.023,'Structural Steel',R)
  for z in [.75,1.12,1.5,1.88,2.22]:bar('Mesh horizontal',(x,y1,z),(x,y2,z),.023,'Structural Steel',R)
 for z in [.4,2.36]:bar('Cage back rail',(x1,y2,z),(x2,y2,z),.075,'Safety Yellow',R)
 for k in range(1,round((x2-x1)/.25)):
  x=x1+k*.25;bar('Mesh vertical',(x,y2,.4),(x,y2,2.36),.023,'Structural Steel',R)
 for z in [.75,1.12,1.5,1.88,2.22]:bar('Mesh horizontal',(x1,y2,z),(x2,y2,z),.023,'Structural Steel',R)
# articulated robot using parent-relative geometry and real native keyframes
def robot(name,x,y,yaw,phase):
 # local coordinate system; axes local; no external control, cinematic choreography only
 base=empty(name+' / axis 1',(x,y,.26),R);base.rotation_euler.z=yaw
 local(cyl(name+' foundation',(0,0,.1),.52,.2,'Graphite',R,verts=32),base)
 local(cyl(name+' rotating pedestal',(0,0,.35),.39,.37,'Robot Copper',R,verts=32),base)
 local(cube(name+' shoulder housing',(0,0,.63),(.63,.53,.53),'Robot Copper',R,.11),base)
 j2=empty(name+' / axis 2',(0,0,.76),R,base)
 local(cyl(name+' shoulder axis',(0,0,0),.31,.67,'Stainless',R,(0,1,0),32),j2)
 local(cube(name+' upper arm',(.0,0,.72),(.43,.43,1.42),'Robot Copper',R,.11),j2)
 local(cube(name+' upper arm spine',(.22,0,.72),(.09,.27,1.18),'Graphite',R,.035),j2)
 j3=empty(name+' / axis 3',(0,0,1.44),R,j2)
 local(cyl(name+' elbow joint',(0,0,0),.25,.47,'Stainless',R,(0,1,0),26),j3)
 local(cube(name+' forearm',(.52,0,0),(1.08,.35,.38),'Robot Copper',R,.09),j3)
 local(cube(name+' forearm cooling cover',(.5,-.195,0),(.67,.04,.22),'Graphite',R,.03),j3)
 j4=empty(name+' / axis 4',(1.08,0,0),R,j3)
 local(cyl(name+' wrist rotation',(0,0,0),.16,.26,'Graphite',R,(1,0,0),24),j4)
 j5=empty(name+' / axis 5',(.18,0,0),R,j4)
 local(cube(name+' wrist housing',(.1,0,0),(.31,.32,.28),'Robot Copper',R,.055),j5)
 j6=empty(name+' / axis 6',(.29,0,0),R,j5)
 local(cyl(name+' tool flange',(0,0,0),.15,.12,'Stainless',R,(1,0,0),24),j6)
 local(cube(name+' EOAT plate',(.16,0,0),(.25,.65,.12),'Graphite',R,.025),j6)
 for s in [-1,1]:
  local(bar(name+' gripper finger',(.23,s*.28,0),(.52,s*.28,0),.10,'Aluminium',R),j6)
  local(cube(name+' gripper pad',(.51,s*.28,0),(.16,.14,.12),'Rubber',R,.025),j6)
 # hose bundle follows upper arm
 local(pipe(name+' upper cable',(-.24,-.19,.12),(-.24,-.19,1.32),.065,'Graphite',R),j2)
 local(pipe(name+' forearm cable',(.12,-.21,.15),(.92,-.21,.15),.05,'Graphite',R),j3)
 for k in range(0,9):
  local(cyl(name+' cable corrugation',(-.24,-.19,.23+k*.12),.075,.036,'Graphite',R,verts=12),j2)
 # repeat keyframe pattern in 120-frame cycles, with explicit phase staggering
 for f in range(1,721,30):
  t=(f+phase)/120*2*pi
  base.rotation_euler.z=yaw+.35*sin(t);j2.rotation_euler.y=.38+.45*sin(t+.7);j3.rotation_euler.y=.18+.55*cos(t+.6)
  j4.rotation_euler.x=.20*sin(t);j5.rotation_euler.y=-.35-.34*sin(t+.8);j6.rotation_euler.x=.26*cos(t)
  for o in [base,j2,j3,j4,j5,j6]:o.keyframe_insert(data_path='rotation_euler',frame=f)
 return base
for i,(x,y,yaw) in enumerate([(-24,8,-pi/2),(-18,8,-pi/2),(-12,8,-pi/2),(-2,9,-pi/2),(5,9,-pi/2),(11,9,-pi/2),(20,9,-pi/2),(24,1,pi/2)]):
 robot('R%02d'%(i+1),x,y,yaw,i*14);cabinet('Robot station %02d'%(i+1),x+1.4,y+1.8,R)
for x in [-24,-18,-12,-2,5,11,20]:
 fence(x-2.2,x+2.2,6.65,11.5)
# chassis on assembly
def chassis(x,y,z):
 # actual shaped frame rails, axles, suspension, 4 detailed wheels
 for s in [-1,1]:
  rail=[(x-2.05,y+s*.77),(x-1.3,y+s*.9),(x+1.4,y+s*.91),(x+2.15,y+s*.62)]
  for A0,B0 in zip(rail,rail[1:]):bar('EV chassis rail',(*A0,z+.29),(*B0,z+.29),.17,'Aluminium',V,.29)
 for dx in [-1.9,-.7,.7,1.9]:cube('Crossmember',(x+dx,y,z+.29),(.15,1.58,.21),'Structural Steel',V,.035)
 pack(x,y,z+.18)
 for dx in [-1.5,1.5]:
  pipe('Axle assembly',(x+dx,y-.93,z+.46),(x+dx,y+.93,z+.46),.095,'Stainless',V)
  cube('Virtual motor housing',(x+dx,y,z+.46),(.49,.52,.38),'Graphite',V,.09)
  for side in [-1,1]:
   q=(x+dx,y+side*1.02,z+.46)
   cyl('Tyre',q,.43,.29,'Rubber',V,(0,1,0),32,.055)
   cyl('Machined wheel',(q[0],q[1]+side*.105,q[2]),.30,.10,'Aluminium',V,(0,1,0),32,.024)
   cyl('Wheel hub',(q[0],q[1]+side*.166,q[2]),.093,.04,'Graphite',V,(0,1,0),24)
   for j in range(8):
    a=j*pi/4;bar('Alloy wheel spoke',(q[0],q[1]+side*.17,q[2]),(q[0]+.26*cos(a),q[1]+side*.17,q[2]+.26*sin(a)),.043,'Stainless',V)
   # wishbones and shock support
   for dx2 in [-.30,.30]:pipe('Suspension link',(q[0]+dx2,y+side*.65,z+.33),(q[0],y+side*.91,z+.45),.044,'Stainless',V)
 for xx in [x-2.02,x+2.02]:cube('Crash beam',(xx,y,z+.33),(.20,1.47,.23),'Aluminium',V,.05)
chassis(10,5,1.28);chassis(20,5,1.28)
# partially assembled exterior of final EV from original shaped mesh
def body(x,y,z):
 # modeled car body using cross-section loft; not manufacturer model
 sections=[(-2.35,.67,.39,.56),(-1.98,.91,.38,.72),(-1.1,.96,.36,.86),(.0,.95,.36,1.1),(1.05,.93,.36,.95),(1.95,.89,.4,.72),(2.35,.68,.40,.58)]
 verts=[]
 for xx,w,b,t in sections:verts.extend([(x+xx,y-w,z+b),(x+xx,y-w,z+t-.12),(x+xx,y-w*.64,z+t),(x+xx,y+w*.64,z+t),(x+xx,y+w,z+t-.12),(x+xx,y+w,z+b)])
 faces=[tuple(range(5,-1,-1))]
 for i in range(len(sections)-1):
  for k in range(6):faces.append((i*6+k,i*6+(k+1)%6,(i+1)*6+(k+1)%6,(i+1)*6+k))
 faces.append(tuple(range((len(sections)-1)*6,len(sections)*6)));o=mesh('Original EV body shell',verts,faces,'Teal',V);be=o.modifiers.new('Formed body fillets','BEVEL');be.width=.095;be.segments=3
 for p in o.data.polygons:p.use_smooth=True
 # panoramic windshield / roof
 cv=[(-1.02,-.68),(-.64,-.72),(.76,-.72),(1.04,-.66),(1.04,.66),(.76,.72),(-.64,.72),(-1.02,.68)]
 plate('Panoramic cabin glass',[(x+a,y+b) for a,b in cv],z+1.1,.045,'Glass',V)
 for s in [-1,1]:
  cube('EV running lamp',(x-2.29,y+s*.45,z+.66),(.055,.36,.08),'White LED',V,.024)
  cube('EV rear light',(x+2.25,y+s*.45,z+.62),(.045,.36,.08),'Red',V,.014)
 for dx in [-1.53,1.53]:
  for s in [-1,1]:
   q=(x+dx,y+s*.87,z+.38);cyl('EV tire',q,.44,.27,'Rubber',V,(0,1,0),32,.055);cyl('EV alloy wheel',(q[0],q[1]+s*.13,q[2]),.31,.045,'Aluminium',V,(0,1,0),24,.015)
body(26,5,1.15)
# quality scanner gantry, and production workstations
for x in [18,27]:
 for s in [-1,1]:cube('Inspection scanner upright',(x,5+s*2.3,2.3),(.28,.28,4.15),'Teal',V,.04)
 cube('Scanner bridge',(x,5,4.39),(.35,4.85,.28),'Teal',V,.035)
 for y in [-1.5,-.5,.5,1.5]:
  cube('Scanner optical head',(x,5+y,4.13),(.44,.40,.21),'Graphite',V,.035);cube('Scanner optical face',(x,5+y,4.0),(.34,.27,.04),'Cyan LED',V,.013)
for x in [-27,-21,-15,-9,-3,3,9,15,21,27]:
 cube('Workbench top',(x,13,1.08),(2.3,1.05,.14),'Aluminium',B,.035)
 for dx in [-1,1]:
  for dy in [-.38,.38]:bar('Workbench leg',(x+dx,13+dy,.22),(x+dx,13+dy,1.02),.10,'Structural Steel',B)
 cube('Bench tool drawer',(x,13, .85),(1.35,.75,.25),'Teal',B,.025)
 cube('Industrial terminal screen',(x,13.28,1.63),(.62,.11,.44),'Graphite',B,.035)
 cube('Terminal emissive display',(x,13.21,1.63),(.51,.025,.33),'Cyan LED',B,.012)
# rack warehouse: original steel frames, pallets, cartons
for x in [-25,-19,-13,-7]:
 y=-9
 for s in [-1,1]:
  for dx in [-2.2,0,2.2]:cube('Rack upright',(x+dx,y+s*1.05,2.73),(.10,.14,4.96),'Teal',L,.012)
 for z in [.45,1.93,3.41,4.91]:
  for s in [-1,1]:cube('Rack beam',(x,y+s*1.05,z),(4.5,.12,.16),'Safety Yellow',L,.018)
  cube('Rack shelf',(x,y,z+.12),(4.45,1.95,.09),'Aluminium',L,.01)
 for z in [.61,2.09,3.57]:
  for dx in [-1.1,1.1]:
   cube('Pallet deck',(x+dx,y,z), (1.65,1.25,.10),'Cardboard',L,.025)
   for j in [-1,1]:
    cube('Logistics crate',(x+dx,y+j*.32,z+.35),(1.45,.58,.61),'Graphite' if (int(x+dx)%2) else 'Battery Blue',L,.03)
    for s in [-1,1]:cube('Crate reinforcing rib',(x+dx+s*.53,y+j*.32,z+.36),(.055,.61,.59),'Aluminium',L,.008)
for x in [-24,-18,-12,-6]:
 sign('RAW MATERIALS',(x,-9,5.45),4.2,L)
def amr(name,x,y,phase):
 root=empty(name,(x,y,.25),L)
 local(cube(name+' powder-coated chassis',(0,0,.22),(1.62,1.03,.35),'Teal',L,.12),root)
 local(cube(name+' bumper',(0,0,.13),(1.68,1.09,.12),'Graphite',L,.1),root)
 local(cube(name+' carrier deck',(0,0,.44),(1.45,.94,.11),'Aluminium',L,.035),root)
 for dx in [-.53,.53]:
  for dy in [-.43,.43]:local(cyl(name+' wheel',(dx,dy,.16),.17,.10,'Rubber',L,(0,1,0),24,.025),root)
 for s in [-1,1]:
  local(cube(name+' status light',(s*.81,0,.28),(.022,.62,.065),'Green',L,.016),root)
 local(cyl(name+' safety lidar',(.46,0,.48),.16,.13,'Graphite',L,verts=24),root)
 local(cyl(name+' lidar cap',(.46,0,.565),.14,.035,'Cyan LED',L,verts=24),root)
 local(cube(name+' load crate',(-.22,0,.68),(.79,.76,.37),'Battery Blue',L,.035),root)
 route=[(-2,-9),(24,-9),(24,-12),(-2,-12),(-2,-9)]
 for f in range(1,721,18):
  u=((f+phase)%360)/360*4;seg=int(u);a=route[seg];b=route[seg+1];v=u-seg
  root.location=(a[0]+v*(b[0]-a[0]),a[1]+v*(b[1]-a[1]),.25);root.rotation_euler.z=math.atan2(b[1]-a[1],b[0]-a[0]);root.keyframe_insert(data_path='location',frame=f);root.keyframe_insert(data_path='rotation_euler',frame=f)
for i in range(4):amr('AMR-%02d'%(i+1),i*5,-9,i*90)
# utility yard outdoor east: transformer and switchgear, solar carport, BESS
cube('Utility plinth',(38,3,.26),(13,17,.36),'Concrete',U,.06)
for i,x in enumerate([34.9,40.5]):
 cube('Transformer oil tank',(x,7,1.62),(3.3,2.2,2.6),'Teal',U,.12)
 for s in [-1,1]:
  for j in range(10):cube('Radiator fin',(x-1.35+j*.30,7+s*1.22,1.62),(.12,.46,2.25),'Stainless',U,.018)
 for j in range(3):
  xx=x-1+j
  cyl('Insulator base',(xx,7,3.03),.19,.28,'Structural Steel',U,verts=18)
  for k in range(7):cyl('Bushing porcelain disc',(xx,7,3.16+k*.125),.25,.075,'Wall Ivory',U,verts=18)
  cyl('HV terminal stud',(xx,7,4.08),.08,.28,'Copper',U,verts=18)
 cube('Transformer nameplate',(x,5.86,1.9),(1.0,.04,.38),'Graphite',U,.014)
 text('Transformer ID','TX-%02d'%(i+1),(x,5.83,1.9),.22,'Lane White',(pi/2,0,0))
 for j in range(4):cabinet('MV-%02d'%(i*4+j+1),x-1.3+j*.85,3.2,U)
for x in [35,38.7,42.4]:
 cube('BESS container',(x,-2.8,1.57),(3.2,5.5,2.66),'Wall Ivory',U,.08)
 for j in range(12):cube('Container rib',(x-1.64,-5.1+j*.43,1.57),(.07,.08,2.43),'Stainless',U,.009)
 for y in [-4.8,-3.2,-1.6]:
  cube('BESS ventilation door',(x+1.63,y,1.57),(.05,1.15,2.17),'Graphite',U,.014)
  for k in range(7):cube('BESS louvre',(x+1.665,y,1.02+k*.17),(.04,.9,.04),'Aluminium',U,.005)
 cube('BESS status panel',(x,-5.57,1.75),(1.40,.055,.53),'Teal',U,.03)
 text('BESS label','BESS',(x,-5.61,1.75),.36,'White LED',(pi/2,0,0))
# exterior solar canopy 20 x 8
for x in [-23,-15,-7,1,9,17,25]:
 for y in [-25,-20]:cube('PV canopy structural leg',(x,y,2.25),(.20,.22,4.35),'Structural Steel',U,.025)
 bar('PV sloping crossbeam',(x,-26,4.12),(x,-19,4.98),.22,'Structural Steel',U)
for i in range(24):
 for j in range(4):
  x=-26+i*2.23;y=-25+j*1.52;z=4.25+(y+25)*.12
  cube('PV aluminium frame',(x,y,z),(2.10,1.39,.10),'Aluminium',U,.012,(.12,0,0))
  cube('PV active glass',(x,y,z+.065),(2.01,1.30,.045),'PV Blue',U,.008,(.12,0,0))
  for q in range(1,5):cube('PV silver busline',(x-1+q*.40,y,z+.09),(.012,1.27,.005),'Aluminium',U,0,(.12,0,0))
# exterior facade sign and landscaping
for x in [-25,-17,-9,-1,7,15,23]:
 cube('Entry bollard',(x,-17.8,.58),(.15,.15,1.1),'Safety Yellow',E,.025)
for x in [-35,35]:
 for y in [-24,19,25]:cube('Planter grass island',(x,y,.09),(5,3,.16),'Grass',E,.20)
for y in [-29,28]:stripe(0,y,65,.13,0,'Lane White')
for x in range(-31,32,6):stripe(x,-28.6,2.5,.17,0,'Lane White')
sign('EV GIGAFACTORY',(0,-15.6,7.8),17)
sign('BATTERY MODULES',(-18,15.4,5.9),14)
sign('PACK INTEGRATION',(3,15.4,5.9),15)
sign('END OF LINE',(23,15.4,5.9),12)
sign('ENERGY SYSTEMS',(38,-7.8,4.45),11,U)
text('Entry floor sign','GIGAFACTORY  /  INDUSTRIAL CONCEPT',(0,-16.8,.28),.87,'Lane White')
# lights: warm/cool directional and area, no huge external dependencies
def area(n,xyz,target,power,size,color):
 data=bpy.data.lights.new(n,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
 o=bpy.data.objects.new(n,data);C[K].objects.link(o);o.location=xyz;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
for x in [-20,0,20]:
 area('High bay softbox',(x,0,11),(x,4,0),4600,9,(.84,.91,1))
area('Large key',(0,-35,27),(0,0,0),45000,26,(1,.78,.56))
area('North rim',(-15,25,24),(0,0,0),34000,21,(.52,.75,1))
sun=bpy.data.lights.new('Morning directional','SUN');sun.energy=2.0;sun.angle=.12;sun.color=(1,.86,.68);o=bpy.data.objects.new('Morning directional',sun);C[K].objects.link(o);o.rotation_euler=(.59,-.45,-.42)
# 30 sec cinematic shots; native camera markers and animation
def cam(n,poses,lens):
 data=bpy.data.cameras.new(n);data.lens=lens;data.sensor_width=36;data.clip_end=500
 o=bpy.data.objects.new(n,data);C[K].objects.link(o)
 for f,pos,tgt in poses:
  o.location=pos;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
 return o
cams=[
 cam('CAM01 • establishing',[(1,(70,-79,55),(0,0,2)),(180,(56,-63,43),(0,0,2))],46),
 cam('CAM02 • robot assembly',[(181,(-31,-2,6.2),(-17,6,1.65)),(360,(-9,-1,5.7),(-14,7,1.7))],32),
 cam('CAM03 • EV integration',[(361,(-3,-2.5,6.5),(7,6,1.8)),(540,(23,-3.0,5.4),(17,6,1.7))],34),
 cam('CAM04 • energy and logistics',[(541,(50,-27,15),(25,-1,2.5)),(720,(48,-42,24),(11,-7,1.2))],37)
]
for c,f in zip(cams,[1,181,361,541]):
 mk=sc.timeline_markers.new(c.name,frame=f);mk.camera=c
sc.camera=cams[0];sc.frame_set(1)
# default opened view = actual camera preview (solid material), editable collections
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.type='MATERIAL' if False else 'SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
# text datablock readme
txt=bpy.data.texts.new('READ_ME • EV GIGAFACTORY')
txt.write('EV GIGAFACTORY – editable original cinematic academic industrial concept. Metric scene, procedural geometry and material nodes. Animation is authored cinematic choreography, not an engineering control simulation. No PLC, hardware, vendor CAD or external assets. Camera markers split 30 seconds into 4 shots. Spacebar starts native playback; Numpad0 toggles camera. Collections are categorized for editing. Model by Prince Kumar portfolio workflow.')
sc['Project']='EV GIGAFACTORY — concept film';sc['Scope']='Original cinematic Blender model; not verified facility blueprint, functional equipment design, or physical simulation';sc['Author']='Prince Kumar / Sandip University';sc['Native animation']='720 frames at 24 fps, 4 cameras, 8 multi-axis robot rigs and 4 conceptual AGVs'
# first checkpoint
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'EV_Gigafactory_Concept.blend'))
print('GIGAFACTORY_SAVED',len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.actions))
# use workbench still as quick diagnostic; full cinematic still separate process
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.shading.show_specular_highlight=True;sc.render.resolution_percentage=50;sc.render.filepath=str(OUT/'01_Overview_Viewport.png');bpy.ops.render.render(write_still=True)
print('GIGAFACTORY_PREVIEW_DONE')
