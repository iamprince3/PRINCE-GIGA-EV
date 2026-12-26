import bpy,math,bmesh,json
from mathutils import Vector,Quaternion
from pathlib import Path
from math import pi,sin,cos
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
C={c.name:c for c in bpy.data.collections};A=C['01 Architecture'];B=C['02 Battery Assembly'];R=C['03 Robot Cells'];V=C['04 EV Assembly Line'];L=C['05 Logistics and AMR'];U=C['06 Utility and Energy'];E=C['07 Exterior'];K=C['08 Lighting and Camera'];T=C['09 Labels and Markings'];shell=C['10 Optional Full Shell — toggle visibility'];M={m.name:m for m in bpy.data.materials}
def mat(n,c,metal=0,rough=.4,trans=0,em=0,coat=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;bs.inputs['Transmission Weight'].default_value=trans;bs.inputs['Coat Weight'].default_value=coat
 if em:bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=em
 M[n]=m;return m
mat('V5 Arctic body paint',(.66,.72,.75),.37,.26,0,0,.48)
mat('V5 Body in white',(.45,.49,.50),.80,.30)
mat('V5 Vehicle roof paint',(.016,.055,.13),.57,.23,0,0,.45)
mat('V5 Window glass',(.017,.037,.05),.13,.18,.12,0,.3)
mat('V5 Architectural glazing',(.20,.40,.46),.1,.18,.26,0,.35)
mat('V5 Skylight translucent',(.44,.64,.75),.17,.20,.27,0,.1)
mat('V5 Panel white',(.76,.80,.80),.10,.48)
mat('V5 Utility grey',(.18,.22,.25),.38,.37)
mat('V5 Route blue',(.018,.26,.51),.08,.52)
mat('V5 Insulated orange',(.80,.15,.022),.03,.39)
mat('V5 Cutaway cooling plate',(.41,.59,.67),.65,.26)
mat('V5 Belt tread',(.07,.095,.11),.08,.61)
mat('V5 Industrial white LED',(.85,.91,1.0),0,.22,0,3.0)
mat('V5 floor decal',(.12,.19,.24),.0,.68)
cache={}
def cube(n,xyz,d,m,c,bev=.018,p=None,rot=None):
 key=(tuple(round(float(q),5) for q in d),m);me=cache.get(key)
 if me is None:
  me=bpy.data.meshes.new(n+' geometry');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:
   for i in range(3):v.co[i]*=d[i]
  bm.to_mesh(me);bm.free();me.materials.append(M[m]);cache[key]=me
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=xyz
 if p:o.parent=p
 if rot:o.rotation_euler=rot
 if bev:be=o.modifiers.new('Manufactured chamfer','BEVEL');be.width=bev;be.segments=3
 return o
def cyl(n,xyz,r,d,m,c,p=None,axis=(0,0,1),verts=24,bev=.009):
 key=('cyl',round(r,4),round(d,4),m,verts);me=cache.get(key)
 if not me:
  me=bpy.data.meshes.new(n+' geometry');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=verts,radius1=r,radius2=r,depth=d);bm.to_mesh(me);bm.free();me.materials.append(M[m]);cache[key]=me
  for poly in me.polygons:poly.use_smooth=True
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=xyz;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 if p:o.parent=p
 if bev:be=o.modifiers.new('Turned edge','BEVEL');be.width=bev;be.segments=2
 return o
def empty(n,xyz,c,p=None):
 o=bpy.data.objects.new(n,None);c.objects.link(o);o.location=xyz
 if p:o.parent=p
 return o
def bar(n,a,b,w,m,c,p=None,w2=None):
 a,b=Vector(a),Vector(b);d=b-a;return cube(n,(a+b)/2,(w,w2 or w,d.length),m,c,.01,p,d.to_track_quat('Z','Y').to_euler())
def tube(n,pts,rad,m,c,p=None):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=rad;d.bevel_resolution=3;sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for x,q in zip(sp.points,pts):x.co=(*q,1)
 o=bpy.data.objects.new(n,d);c.objects.link(o);d.materials.append(M[m])
 if p:o.parent=p
 return o
def mesh(n,verts,faces,m,c,p=None,sub=0):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();me.materials.append(M[m]);o=bpy.data.objects.new(n,me);c.objects.link(o)
 for q in me.polygons:q.use_smooth=True
 if p:o.parent=p
 if sub:md=o.modifiers.new('Class-A curvature','SUBSURF');md.levels=sub;md.render_levels=sub
 return o
def text(n,body,xyz,size,m,c,rot=(0,0,0),p=None):
 d=bpy.data.curves.new(n,'FONT');d.body=body;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.001;d.materials.append(M[m]);o=bpy.data.objects.new(n,d);c.objects.link(o);o.location=xyz;o.rotation_euler=rot
 if p:o.parent=p
 return o
# Refined architectural building: rear ribbon windows and glazed bays in closed facade.
for o in list(bpy.data.objects):
 if o.name.startswith('Upper rear translucent glazing') or o.name.startswith('West glazing') or o.name.startswith('Front ribbon glazing'):
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(M['V5 Architectural glazing'])
# Replace opaque full façade segment geometry with white lower wall and continuous glazing above. Original V4 untouched.
for o in list(shell.objects):
 if o.name.startswith('South insulated facade'):
  o.location.z=2.45;o.scale.z=.62
for x in range(-27,30,6):
 cube('V5 front vision glazing',(x,-16,5.75),(5.70,.20,2.1),'V5 Architectural glazing',shell,.018)
 for dx in [-2.78,0,2.78]:
  cube('V5 window mullion',(x+dx,-16.14,5.75),(.10,.16,2.14),'Structural Steel',shell,.012)
 cube('V5 lower sill',(x,-16.15,4.68),(5.72,.16,.13),'Structural Steel',shell,.012)
 cube('V5 upper head',(x,-16.15,6.82),(5.72,.16,.13),'Structural Steel',shell,.012)
# Rooftop skylights with realistic standing-seam profile; separate sectional roof / full shell.
for x in [-24,-12,0,12,24]:
 for y in [12,-8]:
  co=A if y>0 else shell;z=12.2-2.6*abs(y)/16+.17;angle=(-1 if y>0 else 1)*math.atan(2.6/16)
  cube('V5 raised skylight frame',(x,y,z),(4.50,2.32,.20),'Structural Steel',co,.025,rot=(angle,0,0))
  cube('V5 industrial skylight glazing',(x,y,z+.15),(4.30,2.14,.09),'V5 Skylight translucent',co,.018,rot=(angle,0,0))
  for dx in [-1.40,0,1.40]:cube('V5 skylight dividing bars',(x+dx,y,z+.21),(.065,2.18,.06),'Aluminium',co,.008,rot=(angle,0,0))
# Longitudinal ventilation duct drops and grilles at non-obstructing height, visible practical lighting.
for x in range(-24,26,8):
 cube('V5 air supply drop',(x,13.1,7.95),(.60,.67,1.25),'Aluminium',A,.055)
 cube('V5 diffuser housing',(x,13.1,7.30),(.89,.89,.13),'V5 Utility grey',A,.035)
 for k in range(8):cube('V5 diffuser louvre',(x-.33+k*.095,13.1,7.22),(.038,.73,.028),'Aluminium',A,.004)
 # high bay panel directly attached to truss via existing fixture
 cube('V5 high bay luminaire',(x,-2.7,8.95),(1.90,.28,.085),'V5 Industrial white LED',A,.012)
# Realistic finished EV greenhouse roof: conformal roof and B-pillar panels built from evaluated mesh ray cast.
hero=bpy.data.objects['EV V4 • FINISHED VEHICLE ON SKID'];glass=next(o for o in hero.children if o.name.startswith('V4 panoramic cabin glass'))
glass.data=glass.data.copy();glass.data.materials.clear();glass.data.materials.append(M['V5 Window glass'])
dg=bpy.context.evaluated_depsgraph_get();ev=glass.evaluated_get(dg)
def ray(o,d):
 hit,p,n,_=ev.ray_cast(Vector(o),Vector(d))
 return p,n if hit else None
# roof: true surface attached via ray evaluation, offset outward by 6mm. 
verts=[];rows=9;cols=9
for i in range(rows):
 x=-.44+1.02*i/(rows-1)
 for j in range(cols):
  y=-.47+.94*j/(cols-1)
  hit,p,n,_=ev.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
  if not hit:raise RuntimeError('Roof ray missed glazed greenhouse')
  verts.append(tuple(p+n*.007))
faces=[(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j) for i in range(rows-1) for j in range(cols-1)]
mesh('V5 conformal painted roof panel',verts,faces,'V5 Vehicle roof paint',V,hero)
# B-pillar actual contact side surface, leave windshield and side optical tint.
for side in [-1,1]:
 v=[]
 for z in [1.02,1.11,1.20,1.29,1.38,1.43]:
  for x in [-.025,.045]:
   hit,p,n,_=ev.ray_cast(Vector((x,side*2,z)),Vector((0,-side,0)))
   if hit:v.append(tuple(p+n*.008))
 if len(v)==12:mesh('V5 conformal side B-pillar',v,[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(5)],'V5 Vehicle roof paint',V,hero)
# More legible real fascia, actual hood panel line, rocker trim, charge port.
for o in hero.children:
 if 'door shutline' in o.name or 'hood or tail shutline' in o.name:
  o.data.bevel_depth=.005
# compact charging flap on rear quarter, mounted outside body surface
for sy in [-1,1]:
 cube('V5 flush charging-port panel',(1.11,sy*.943,.68),(.22,.018,.17),'V5 Vehicle roof paint',V,.035,hero)
# Strong body marriage cell. Clone ORIGINAL finished body surfaces only, no wheels; chassis already present underneath.
bodyroot=empty('V5 BODY MARRIAGE / movable body-in-white',(10,5,2.40),V)
shell_parts=[o for o in hero.children if any(k in o.name for k in ['formed body shell','panoramic cabin','conformal painted','conformal side','door shutline','side sill rocker','hood or tail','wheel arch trim','flush door handle'])]
for ob in shell_parts:
 copy=ob.copy();copy.data=ob.data.copy();V.objects.link(copy);copy.parent=bodyroot;copy.name='Body marriage / '+ob.name;copy.animation_data_clear()
 if 'formed body shell' in ob.name or 'conformal painted' in ob.name:
  copy.data.materials.clear();copy.data.materials.append(M['V5 Body in white'])
# Substantial concrete anchor gantry structure, columns outside conveyor width. 
for x in [7.7,12.3]:
 for y in [2.57,7.43]:
  cube('V5 body marriage lift column',(x,y,3.15),(.24,.30,5.75),'V5 Utility grey',V,.035)
  cube('V5 anchor foot',(x,y,.39),(.55,.60,.26),'Stainless',V,.025)
  cube('V5 vertical guide track',(x,y+(0.16 if y<5 else -.16),3.0),(.14,.10,4.9),'Stainless',V,.015)
 cube('V5 lift upper crossbeam',(x,5,6.05),(.28,5.05,.36),'Teal',V,.035)
for y in [2.57,7.43]:cube('V5 longitudinal gantry bridge',(10,y,6.05),(4.85,.27,.36),'Teal',V,.035)
for x in [8.3,11.7]:
 cube('V5 powered lift trolley',(x,5,5.85),(.55,.70,.45),'V5 Utility grey',V,.055)
# lifting bridge fixture moves with body; clamps are lightly separated and remain attached to moving body pose
for sy in [-1,1]:
 cube('V5 body support fixture rail',(0,sy*1.06,1.66),(3.70,.14,.14),'Safety Yellow',V,.025,bodyroot)
 for xx in [-1.54,1.54]:
  bar('V5 body lifting suspension',(xx,sy*1.06,1.66),(xx,sy*1.02,.82),.07,'Stainless',V,bodyroot)
  cube('V5 support clamp',(xx,sy*.97,.82),(.22,.18,.16),'Graphite',V,.02,bodyroot)
for xx in [-1.7,1.7]:cube('V5 body fixture transverse beam',(xx,0,1.66),(.14,2.16,.14),'Safety Yellow',V,.02,bodyroot)
# Keyframed body elevation with explicit slow lowering/hold/retract. Mechanically illustrative, no physical simulation.
for f,z in [(1,2.65),(300,2.65),(395,2.35),(470,1.61),(525,1.61),(610,2.35),(720,2.65)]:
 bodyroot.location.z=z;bodyroot.keyframe_insert(data_path='location',frame=f)
# body marriage panel on gantry (actual mounted).
cube('V5 body-marriage station identification',(10,2.38,5.2),(3.55,.13,.41),'Graphite',V,.035)
text('V5 marriage cell name','BODY MARRIAGE / UNDERBODY FIT',(10,2.31,5.20),.20,'Lane Direction White',V,rot=(pi/2,0,0))
# Additional battery pack engineering details: visible cooling plate interface and side HV cable gland, no claimed circuit ratings.
for name in ['V4 • open battery pack','V4 • vehicle battery underfloor','V4 • EOL underfloor pack']:
 p=bpy.data.objects.get(name)
 if not p:continue
 for sy in [-1,1]:
  cube('V5 thermal interface rail',(0,sy*.765,.122),(3.30,.075,.038),'V5 Cutaway cooling plate',V,.009,p)
  for x in [-1.4,-.8,-.2,.4,1.0]:
   cube('V5 cooling plate channel rib',(x,sy*.78,.135),(.16,.075,.035),'Aluminium',V,.006,p)
 tube('V5 HV service disconnect harness',[(1.58,.62,.34),(1.69,.48,.44),(1.73,.22,.44),(1.73,.10,.36)],.028,'V5 Insulated orange',V,p)
 for y in [-.58,.58]:cyl('V5 cooling quick release',(1.73,y,.20),.055,.13,'Coolant Manifold Blue',V,p,(1,0,0),24)
# Conveyor mechanical transfer details: side drive guards, cable duct, continuity across stage gap.
for x in [-8,15]:
 # small transfer-table bridge only, keeps separate assembly conveyors and clear aisle.
 for y in [3.98,6.02]:cube('V5 transfer station longitudinal support',(x,y,.94),(1.45,.14,.18),'Graphite',V,.025)
 for k in range(5):cyl('V5 bridge conveyor transverse roller',(x-.64+k*.32,5,1.20),.105,1.87,'Stainless',V,axis=(0,1,0),verts=24,bev=.007)
 for y in [4.02,5.98]:cube('V5 transfer side guide',(x,y,1.22),(1.42,.10,.16),'Aluminium',V,.018)
 for y in [4.16,5.84]:bar('V5 transfer table leg',(x,y,.27),(x,y,1.06),.12,'Structural Steel',V)
 # actual rod and reduction unit
 cube('V5 transfer drive chain cover',(x,3.94,.83),(1.22,.22,.22),'Graphite',V,.045)
# painted logistics turning zones and docking terminals, no traffic-sign overclutter.
for side,x in enumerate([.25,24.4]):
 for y in [-11.25,-8.7]:
  ring=[(x+.82*cos(j*2*pi/48),y+.82*sin(j*2*pi/48),.267) for j in range(49)]
  tube('V5 marked AMR turning envelope',ring,.023,'V5 Route blue',L)
for x in [3.5,12,21.3]:
 cube('V5 AMR charging dock body',(x,-5.88,.56),(1.18,.36,.66),'V5 Utility grey',L,.09)
 cube('V5 dock power panel',(x,-6.08,.57),(.53,.06,.22),'Teal',L,.03)
 cube('V5 dock status LED',(x,-6.12,.59),(.20,.02,.05),'Green',L,.009)
 for j in range(3):cube('V5 charging contact recess',(x-.14+j*.14,-6.10,.41),(.07,.035,.065),'Copper',L,.009)
# energy-yard credible barrier/fencing (not implying certified clearances), equipment mounted nameplates.
for y in [-8.4,11.4]:
 for x in [33,36.5,40,43.5]:
  cube('V5 utility boundary bollard',(x,y,.78),(.12,.12,1.30),'Safety Yellow',U,.026)
 for x in [34.75,38.25,41.75]:cube('V5 utility barrier rail',(x,y,.92),(3.20,.075,.105),'Structural Steel',U,.015)
for x in [34.9,40.5]:
 # three upper terminals are purely depicted; visible insulated cable conduits to equipment
 tube('V5 transformer conduit',[(x-1.2,5.85,1.0),(x-1.45,5.1,.50),(x-1.45,3.9,.42)],.065,'V5 Insulated orange',U)
 cube('V5 electrical equipment hazard plaque',(x,5.85,2.15),(.3,.035,.26),'Safety Yellow',U,.012)
 text('V5 HV cabinet sign','HV',(x,5.825,2.15),.13,'Graphite',U,rot=(pi/2,0,0))
# refined bright architecture and hero light, restrained contrast. No random VFX.
s.view_settings.exposure=-.58;s.view_settings.look='AgX - Medium High Contrast'
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.48,.57,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.47
for d in bpy.data.lights:
 if d.type=='SUN':d.energy=1.9
 elif 'Interior production' in d.name:d.energy=1250
 elif 'High bay' in d.name:d.energy=1600
 elif 'Large key' in d.name:d.energy=33800
 elif 'North rim' in d.name:d.energy=22000
def area(n,pos,target,power,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 if hasattr(d,'use_shadow'):d.use_shadow=False
 o=bpy.data.objects.new(n,d);K.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('V5 soft vehicle line reflection',(24.4,4,6.8),(25,5,2),1100,5,(.94,.98,1))
area('V5 marriage cell practical',(10,5,7.4),(10,5,2),900,4,(.91,.96,1))
# Final views: all exact native stills, distinct composition; no video.
def camera(n,pos,tgt,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=400;o=bpy.data.objects.new(n,d);K.objects.link(o);o.location=pos;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();return o
shots=[
 ('01_Campus_Cutaway',camera('V5_01_Campus_Cutaway',(66,-74,55),(0,0,2.5),40),50,False),
 ('02_Enclosed_Exterior',camera('V5_02_Enclosed_Exterior',(44,-63,27),(0,-2,3.7),42),50,True),
 ('03_EV_Hero',camera('V5_03_EV_Hero',(23.1,11.0,5.75),(25.05,5,2.0),43),525,False),
 ('04_Battery_Pack',camera('V5_04_Battery_Pack',(6.4,.85,4.95),(3,5,1.6),41),240,False),
 ('05_Body_Marriage',camera('V5_05_Body_Marriage',(4.5,-.8,5.0),(10,5,3.1),32),355,False),
 ('06_Robot_Conveyor',camera('V5_06_Robot_Conveyor',(-22.5,.1,4.6),(-20,6.0,1.7),32),235,False),
 ('07_AMR_Logistics',camera('V5_07_AMR_Logistics',(25.7,-10.1,8.5),(9.8,-9.8,.6),29),360,False),
 ('08_Energy_Yard',camera('V5_08_Energy_Yard',(49.8,-10.8,10.5),(38,2.0,1.4),42),610,False)
]
s['Project']='PRINCE GIGA EV — Intelligent Electric Vehicle Manufacturing Campus'
s['Revision']='V5 original enhanced design: actual conformal glazing, EV body marriage fixture, architectural fenestration/skylights, pack and transfer geometry, AMR and utility context. Still review only.'
s['Scope']='Academic geometric visualization; no physical manufacturing validation or operational/safety claim'
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
# render QA; sample count property varies by Blender release, preserve validated defaults otherwise.
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=64
# Default opening on user-requested overview; camera markers enable native playback review only, no video rendered.
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for name,cam,fr,closed in shots:
 if closed:continue
 # assign clear still camera cuts along timeline in conceptual process order.
# Use 7 camera cuts only in native timeline, not rendering animation.
order=[(1,shots[0][1]),(100,shots[6][1]),(200,shots[5][1]),(300,shots[3][1]),(350,shots[4][1]),(500,shots[2][1]),(620,shots[7][1])]
for f,c in order:
 mk=s.timeline_markers.new(c.name,frame=f);mk.camera=c
s.frame_set(1);s.camera=shots[0][1];shell.hide_render=True;shell.hide_viewport=True
for scr in bpy.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'PRINCE_GIGA_EV_Industrial_V5.blend'))
print('V5_NATIVE_SAVED',len(s.objects),len(bpy.data.meshes),len(bpy.data.actions),len(shell.objects),flush=True)
# Render eight authentic still views. Optional full shell toggled only in-memory per shot; default editable file preserved cutaway.
dir=ROOT/'Renders'/'V5';dir.mkdir(exist_ok=True)
for name,cam,fr,closed in shots:
 s.frame_set(fr);s.camera=cam;shell.hide_render=not closed;shell.hide_viewport=not closed
 s.render.filepath=str(dir/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('V5_ACTUAL_STILL',name,flush=True)
print('V5_STILLS_DONE',flush=True)
