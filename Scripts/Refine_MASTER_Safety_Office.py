import bpy,math,bmesh,json,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion
from math import pi,sin,cos
ROOT=Path(__file__).resolve().parents[1];s=bpy.context.scene
C={c.name:c for c in bpy.data.collections};A=C['01 Architecture'];B=C['02 Battery Assembly'];R=C['03 Robot Cells'];V=C['04 EV Assembly Line'];L=C['05 Logistics and AMR'];U=C['06 Utility and Energy'];E=C['07 Exterior'];K=C['08 Lighting and Camera'];T=C['09 Labels and Markings'];shell=C['10 Optional Full Shell — toggle visibility'];M={m.name:m for m in bpy.data.materials}
def collection(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
O=collection('11 Administration and control office');W=collection('12 Safety and personnel')
# Reuse existing native mesh helpers without executing prior revision script.
src=(ROOT/'Scripts'/'Build_PRINCE_GIGA_EV_V5.py').read_text(encoding='utf-8-sig')
exec(src[src.index('cache={}'):src.index('# Refined architectural building')])
def material(n,col,metal=0,rough=.4,trans=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Transmission Weight'].default_value=trans;M[n]=m
material('Office glazing',(.32,.61,.69),.15,.16,.12)
material('Safety green walkway',(.06,.40,.26),.02,.55)
material('Transformer grey paint',(.24,.29,.32),.25,.46)
material('PPE navy coverall',(.028,.075,.14),0,.63)
material('PPE skin neutral',(.46,.28,.17),0,.62)
def sign(n,body,pos,d,c,size=.17,rot=(pi/2,0,0)):
 cube(n+' plate',pos,d,'Graphite',c,.015)
 p=Vector(pos);p.y-=d[1]/2+.008;text(n+' legend',body,p,size,'Lane Direction White',c,rot)
def sphere(n,pos,sc,m,c,p=None):
 me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1)
 for v in bm.verts:
  for i in range(3):v.co[i]*=sc[i]
 bm.to_mesh(me);bm.free();me.materials.append(M[m]);o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=pos;o.parent=p
 for f in me.polygons:f.use_smooth=True
 return o
# West side adjacent building, independent side site extension rather than intersecting factory.
cube('Administration site west extension',(-44,1,-.45),(23,31,.95),'Concrete',O,.035)
cube('Administration foundation',(-43,2,.14),(15.6,13.2,.28),'Concrete',O,.035)
cube('Office entry apron',(-43,-7,.09),(15.7,5.0,.15),'Concrete',O,.015)
for xx in [-49.5,-46.5,-43.5,-40.5,-37.5]:
 for dx in [-1.28,1.28]:cube('Office parking bay paint',(xx+dx,-8.6,.177),(.07,3.75,.012),'Lane Direction White',O,0)
# Main one-storey office plus raised mechanical roof; full facade frame and roof optional for cutaway.
OS=collection('13 Optional administration roof and facade')
for x in [-50.5,-47.5,-44.5,-41.5,-38.5,-35.5]:
 for y in [-4.45,8.45]:cube('Office steel facade column',(x,y,2.0),(.18,.24,3.42),'Structural Steel',O,.015)
for x in [-49,-46,-43,-40,-37]:
 cube('Office rear vision glass',(x,8.45,2.04),(2.80,.12,2.80),'Office glazing',OS,.015)
 if x!=-43:cube('Office front vision glass',(x,-4.45,2.08),(2.80,.12,2.78),'Office glazing',OS,.015)
 else:
  for dx in [-.70,.70]:
   cube('Office entry glass door',(x+dx,-4.45,1.65),(1.35,.11,2.55),'Office glazing',OS,.015);cube('Door push handle',(x+dx,-4.54,1.33),(.38,.05,.075),'Stainless',OS,.012)
  cube('Door transom glazing',(x,-4.45,3.10),(2.80,.12,.50),'Office glazing',OS,.015)
for y in [-3,-.5,2,4.5,7]:
 for x in [-50.5,-35.5]:cube('Office side vision glass',(x,y,2.0),(.13,2.43,2.82),'Office glazing',OS,.012)
for y in [-4.45,8.45]:
 cube('Office fascia panel',(-43,y,3.68),(15.3,.23,.58),'Wall Ivory',O,.025)
 cube('Office sill',(-43,y,.42),(15.3,.20,.24),'Wall Ivory',O,.012)
cube('Administration roof deck',(-43,2,4.05),(15.9,13.6,.32),'Wall Ivory',OS,.035)
# Internal room zoning, workstations, accessible lobby and control room.
for x,y,w in [(-46.9,3.4,7.2),(-39.1,3.4,6.8)]:
 cube('Office internal partition',(x,y,1.85),(w,.14,3.0),'Wall Ivory',O,.012)
for y in [4.7,6.7]:cube('Control room glass divider',(-43,y,1.88),(.12,1.8,2.85),'Office glazing',O,.01)
for x,y in [(-48.8,6.8),(-46.5,6.8),(-39.7,6.8),(-37.2,6.8),(-48.4,1.5),(-45.7,1.5),(-39.0,1.5),(-36.8,1.5)]:
 cube('Office desk top',(x,y,1.0),(1.65,.75,.09),'Wall Ivory',O,.02)
 for dx in [-.69,.69]:cube('Desk pedestal',(x+dx,y,.63),(.15,.57,.67),'Structural Steel',O,.02)
 cube('Monitor stand',(x,y,1.16),(.20,.18,.25),'Graphite',O,.012);cube('Office monitor',(x,y,1.44),(.64,.08,.38),'Graphite',O,.025);cube('Monitor display',(x,y-.047,1.44),(.56,.013,.30),'PV Blue',O,.005)
 cube('Chair seat',(x,y-.85,.73),(.57,.56,.12),'Graphite',O,.055);cube('Chair back',(x,y-1.07,1.04),(.54,.10,.54),'Teal',O,.055);cyl('Chair pedestal',(x,y-.85,.43),.07,.48,'Stainless',O)
cube('Reception counter',(-43,-1.0,.78),(3.0,.70,1.09),'Teal',O,.035);cube('Reception worktop',(-43,-1,1.36),(3.15,.82,.10),'Wall Ivory',O,.02)
sign('Office entry', 'ADMINISTRATION / CONTROL CENTRE',(-43,-4.58,3.69),(6.9,.12,.37),O,.25)
for x,y,body in [(-47,3.27,'ENGINEERING'),(-39,3.27,'CONTROL ROOM'),(-43,-1.38,'RECEPTION')]:
 sign(body,body,(x,y,1.5),(2.2,.10,.26),O,.14)
for x in [-48,-43,-38]:
 cube('Office suspended LED',(x,2,3.32),(2.45,.19,.08),'Industrial white LED',O,.015)
# Outside access; deliberate pedestrian area independent from AMR loop.
cube('Office factory pedestrian connection',(-34.0,-4.8,.15),(3.1,2.3,.12),'Safety green walkway',W,.015)
for x in [-34.9,-33.2]:cube('Walk connection white border',(x,-4.8,.217),(.06,2.2,.012),'Lane Direction White',W,0)
# Warehouse rack brace, base plates, pallet fork openings, load plates, organized walking strip.
for x in [-25,-19,-13,-7]:
 for dx in [-2.2,0,2.2]:
  for sy in [-1,1]:cube('Rack anchored foot',(x+dx,-9+sy*1.05,.28),(.25,.24,.07),'Stainless',L,.012)
  for z in [.65,2.15,3.65]:
   bar('Rack transverse diagonal brace',(x+dx,-10.05,z),(x+dx,-7.95,z+1.15),.055,'Structural Steel',L)
 for z in [.61,2.09,3.57]:
  for dx in [-1.1,1.1]:
   for yy in [-.47,0,.47]:cube('Pallet lower longitudinal runner',(x+dx,-9+yy,z-.09),(1.53,.10,.10),'Cardboard',L,.012)
 sign('Rack bay identification',f'RACK {[-25,-19,-13,-7].index(x)+1:02d} / MODEL ONLY',(x,-10.15,4.90),(1.9,.08,.26),L,.13)
# Dedicated pedestrian aisle along front wall, outside the AMR corridor. No continuous overlap.
cube('Marked pedestrian walkway',(0,-14.55,.252),(58,1.20,.015),'Safety green walkway',W,0)
for y in [-15.18,-13.92]:cube('Pedestrian aisle edge',(0,y,.264),(58,.07,.011),'Lane Direction White',W,0)
for x in [-24,-12,0,12,24]:
 text('Floor pedestrian designation','PEDESTRIAN ONLY',(x,-14.55,.271),.24,'Lane Direction White',W)
# Guard rails separate walkway from AMR lane, except designated controlled crossing at x=0.
for i,x in enumerate(range(-27,29,2)):
 if abs(x)<2:continue
 cube('Walkway guard post',(x,-13.65,.77),(.11,.11,1.0),'Safety Yellow',W,.018)
 if x<27 and not (-3<=x<=1):
  for z in [.65,1.05]:cube('Walkway barrier rail',(x+1,-13.65,z),(1.90,.075,.075),'Safety Yellow',W,.012)
# Remove obsolete misleading crossing paint, create crossing at lane end as marked non-active access (not simulated).
for ob in list(L.objects):
 if ob.name.startswith('Pedestrian zebra crossing'):bpy.data.objects.remove(ob,do_unlink=True)
for j in range(7):cube('Controlled crossing stripe',(j*.21-.63,-13.05,.267),(.12,.95,.012),'Lane Direction White',W,0)
text('Controlled crossing message','STOP / AUTHORISED CROSSING',(2.3,-13.24,.276),.18,'Lane Direction White',W)
# Repaint continuous AMR loop using one explicit analytic rounded rectangle; own path, orientation, rolling wheels.
xmin,xmax,ymin,ymax,rad=-.75,25.4,-12.25,-7.70,1.0
segments=[]
def line(a,b):
 d=math.dist(a,b);segments.append((d,lambda u:(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0]))))
def arc(cx,cy,a,b):
 segments.append((rad*(b-a),lambda u:(cx+rad*cos(a+(b-a)*u),cy+rad*sin(a+(b-a)*u),a+(b-a)*u+pi/2)))
line((xmin+rad,ymin),(xmax-rad,ymin));arc(xmax-rad,ymin+rad,-pi/2,0);line((xmax,ymin+rad),(xmax,ymax-rad));arc(xmax-rad,ymax-rad,0,pi/2);line((xmax-rad,ymax),(xmin+rad,ymax));arc(xmin+rad,ymax-rad,pi/2,pi);line((xmin,ymax-rad),(xmin,ymin+rad));arc(xmin+rad,ymin+rad,pi,1.5*pi)
length=sum(a for a,b in segments)
def sample(d):
 d=d%length
 for n,fn in segments:
  if d<n:return fn(d/n)
  d-=n
 return segments[0][1](0)
for ob in list(L.objects):
 if any(ob.name.startswith(k) for k in ['AMR reserved lane painted edge','AMR one-way arrow','marked AMR turning envelope']):bpy.data.objects.remove(ob,do_unlink=True)
for offset in [-.91,.91]:
 pts=[]
 for j in range(481):
  x,y,h=sample(length*j/480);pts.append((x-offset*sin(h),y+offset*cos(h),.265))
 tube('Continuous one-way AMR painted boundary',pts,.037,'AMR Route Blue',L)
for j in range(16):
 x,y,h=sample(length*(j+.5)/16)
 def tr(dx,dy):return (x+dx*cos(h)-dy*sin(h),y+dx*sin(h)+dy*cos(h),.270)
 for a,b in [((-.34,0),(.28,0)),((.05,.24),(.28,0)),((.05,-.24),(.28,0))]:bar('One-way AMR direction arrow',tr(*a),tr(*b),.045,'Lane Direction White',L)
for xx,lab in [(3.5,'MATERIAL IN'),(12,'PACK BUFFER'),(21.3,'DISPATCH')]:
 text('AMR route station identifier',lab,(xx,-9.85,.278),.25,'Lane Direction White',L)
# Root travel at 0.85 m/s represented by 720-frame sequence ~25.4m; enough motion without fast implausible sweep.
speed=.85;fps=s.render.fps
for i in range(4):
 p=bpy.data.objects[f'AMR-{i+1:02d}'];p.animation_data_clear();prev=None
 for f in range(1,721):
  d=(f-1)/fps*speed+i*length/4;x,y,h=sample(d)
  if prev is not None:
   while h-prev>pi:h-=2*pi
   while h-prev< -pi:h+=2*pi
  prev=h;p.location=(x,y,.25);p.rotation_euler.z=h;p.keyframe_insert(data_path='location',frame=f);p.keyframe_insert(data_path='rotation_euler',frame=f)
 # Wheel pivots are original cylinder axes; linear quaternion keyframes at every 2 frames.
 for o in p.children:
  if 'wheel' not in o.name.lower():continue
  o.animation_data_clear();o.rotation_mode='QUATERNION';q=Vector((0,1,0)).to_track_quat('Z','Y')
  for f in range(1,721,2):
   d=(f-1)/fps*speed;o.rotation_quaternion=q@Quaternion((0,0,1),-d/.17);o.keyframe_insert(data_path='rotation_quaternion',frame=f)
# Blender 5 actions layer API linear interpolation including all root and wheels.
def linear(o):
 ad=o.animation_data
 if not ad or not ad.action:return
 for layer in ad.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
for i in range(4):
 p=bpy.data.objects[f'AMR-{i+1:02d}'];linear(p)
 for o in p.children:
  if 'wheel' in o.name.lower():linear(o)
# Transformer industrial tank + conserved oil style silhouette (not energized design) additional detail.
for i,x in enumerate([34.9,40.5],1):
 for ob in list(U.objects):
  if (ob.name.startswith('Transformer oil tank') and abs(ob.location.x-x)<.1):
   ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(M['Transformer grey paint'])
 cube('Transformer sealed cover flange',(x,7,2.99),(3.56,2.46,.115),'Transformer grey paint',U,.025)
 for dx in [-1.56,-.78,0,.78,1.56]:
  for dy in [-1.12,1.12]:cyl('Transformer cover bolt',(x+dx,7+dy,3.065),.044,.04,'Stainless',U,verts=12)
 for sy in [-1,1]:
  for z in [.63,2.57]:cyl('Radiator bank header',(x,7+sy*1.52,z),.13,3.06,'Transformer grey paint',U,axis=(1,0,0))
  for dx in [-1.03,1.03]:tube('Radiator tank connection',[(x+dx,7+sy*1.52,.72),(x+dx,7+sy*1.28,.72),(x+dx,7+sy*1.04,.92)],.07,'Transformer grey paint',U)
 # conservator offset behind existing HV bushings, oil pipe and supports.
 cyl('Transformer oil conservator',(x,8.15,4.18),.37,2.40,'Transformer grey paint',U,axis=(1,0,0),verts=40)
 for dx in [-.90,.90]:bar('Conservator support',(x+dx,8.05,3.01),(x+dx,8.15,3.83),.10,'Structural Steel',U)
 tube('Oil expansion pipe',[(x+1.03,8.15,4.05),(x+1.19,8.15,3.73),(x+1.19,7.88,3.11)],.057,'Transformer grey paint',U)
 for j in range(3):
  xx=x-0.78+j*.78
  cyl('LV insulated bushing base',(xx,6.2,3.10),.15,.10,'Structural Steel',U)
  for k in range(4):cyl('LV porcelain skirt',(xx,6.2,3.15+k*.075),.17,.048,'Wall Ivory',U)
  cyl('LV terminal cap',(xx,6.2,3.48),.074,.12,'Copper',U)
 cube('Transformer protective control marshalling box',(x+1.68,7,.99),(.27,.53,.68),'Wall Ivory',U,.03)
 sign('Transformer name plate',f'TX-{i:02d} / CONCEPT',(x,5.81,1.93),(1.46,.06,.33),U,.15)
 # conceptual earthing strap no actual electrical connection.
 bar('Concept tank bonding strap',(x-1.48,5.85,.64),(x-1.55,5.73,.36),.045,'Copper',U)
for x in [32.3,38,43.75]:
 for y in [4.65,9.3]:cube('Transformer fence anchored post',(x,y,1.19),(.11,.11,1.85),'Structural Steel',U,.018)
for y in [4.65,9.3]:
 for x in [35.15,40.87]:
  for z in [.63,1.86]:cube('Transformer fenced rail',(x,y,z),(5.45,.075,.085),'Safety Yellow',U,.012)
  for j in range(22):cube('Transformer fenced vertical infill',(x-2.58+j*.245,y,1.24),(.023,.032,1.22),'Structural Steel',U,0)
sign('Utility exclusion warning','RESTRICTED ELECTRICAL AREA',(38,4.56,1.65),(3.35,.08,.34),U,.17)
# workers: realistic scale, separate limbs and visible PPE, walk ONLY on designated pedestrian aisle.
workers=[]
for i,(x,dirn) in enumerate([(-24,1),(-9,1),(8,-1),(23,-1)]):
 p=empty(f'PPE worker {i+1:02d}',(x,-14.55,.25),W);workers.append(p)
 # body 1.70m incl helmet, no identifiable likeness
 sphere('Coverall torso',(0,0,1.20),(.19,.125,.30),'PPE navy coverall',W,p)
 cube('High visibility vest',(0,-.085,1.22),(.30,.10,.38),'Safety Yellow',W,.035,p)
 for z in [1.10,1.28]:cube('Vest reflective strip',(0,-.144,z),(.29,.016,.035),'Lane Direction White',W,.006,p)
 sphere('Head',(0,0,1.57),(.10,.092,.13),'PPE skin neutral',W,p)
 sphere('Hard hat crown',(0,0,1.67),(.13,.116,.08),'Safety Yellow',W,p);cyl('Hardhat brim',(0,0,1.63),.134,.027,'Safety Yellow',W,p)
 limbs=[]
 for side in [-1,1]:
  hip=empty('Hip walk pivot',(side*.09,0,.94),W,p);arm=empty('Shoulder walk pivot',(side*.21,0,1.38),W,p)
  bar('Work trouser upper leg',(0,0,0),(0,0,-.35),.115,'PPE navy coverall',W,hip);bar('Work trouser lower leg',(0,0,-.35),(0,0,-.71),.10,'PPE navy coverall',W,hip);cube('Safety boot',(0,-.065,-.77),(.14,.24,.12),'Graphite',W,.035,hip)
  bar('Sleeve upper',(0,0,0),(0,0,-.25),.088,'PPE navy coverall',W,arm);bar('Sleeve forearm',(0,0,-.25),(0,-.025,-.48),.075,'PPE navy coverall',W,arm);sphere('Gloved hand',(0,-.025,-.52),(.043,.04,.063),'Graphite',W,arm)
  limbs.append((side,hip,arm))
 p.rotation_euler.z=dirn*pi/2
 for f in range(1,721,3):
  # short safe walk at 0.50m/s but oscillation disabled at turn: each worker moves in separated lane segment.
  u=min(max((f-49)/144,0),1);p.location.x=x+dirn*(u*4.8);p.keyframe_insert(data_path='location',frame=f)
  for side,h,a in limbs:
   phase=(f-49)/fps*2*pi*1.15; active=1 if 49<f<193 else 0; h.rotation_euler.x=side*.26*sin(phase)*active;a.rotation_euler.x=-side*.23*sin(phase)*active;h.keyframe_insert(data_path='rotation_euler',frame=f);a.keyframe_insert(data_path='rotation_euler',frame=f)
 linear(p)
sign('Modeled staff figure count','PPE STAFF / 4 MODELLED FIGURES',(-17,-15.52,1.15),(3.1,.09,.35),W,.15)
# Native cameras for safety and administration still documentation.
def camera(n,pos,tgt,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=400;o=bpy.data.objects.new(n,d);K.objects.link(o);o.location=pos;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();return o
cams={
 '01_Campus_Cutaway':camera('MASTER / Campus and office overview',(-72,-99,68),(-6,0,2.0),38),
 '02_Administration_Exterior':camera('MASTER / Administration exterior',(-57,-15,9),(-43,2,1.8),35),
 '03_Administration_Interior':camera('MASTER / Administration interior',(-53,-9,10),(-43,2,1.3),33),
 '04_Transformer_Detail':camera('MASTER / Transformer detail',(48,1,7),(37.7,7,2.5),44),
 '05_Warehouse_Safety':camera('MASTER / Warehouse and safety',(-28,-13.1,6.8),(-16,-9,2.0),32),
 '06_AMR_Route':camera('MASTER / AMR guarded route',(26,-13.2,11.8),(12,-10.0,.45),30),
 '07_PPE_Staff':camera('MASTER / PPE walkway',(-25,-15.5,2.25),(-19.2,-14.55,1.1),40)}
# Sample exact analytical positions, body bounds and selected static obstacle envelopes.
s.frame_set(1);bpy.context.view_layer.update()
obs=[]
# Conservative model-space bounds from native object dimensions/location for representative obstacles, include posts/racks/docks.
for o in list(L.objects)+list(W.objects)+list(A.objects)+list(R.objects):
 if o.type!='MESH' or o.parent or not any(k in o.name.lower() for k in ['rack upright','rack beam','rack shelf','logistics crate','dock body','guard post','barrier rail','column','robot pedestal','safety fence','guard fence']):continue
 x,y,z=o.location;dx,dy,dz=o.dimensions
 if z-dz/2>1.40 or z+dz/2<.26:continue
 obs.append((o.name,x-dx/2,x+dx/2,y-dy/2,y+dy/2))
minsep=100;minclear=100;overlaps=[];maxheading=0;last={}
# conservative circular envelope radius sqrt(.84²+.545²) ~1.00m, plus 0.02m tolerance
for f in range(1,721):
 ps=[sample((f-1)/fps*speed+i*length/4) for i in range(4)]
 for i,(x,y,h) in enumerate(ps):
  for j in range(i):
   minsep=min(minsep,math.dist((x,y),ps[j][:2]))
  for name,x0,x1,y0,y1 in obs:
   dist=math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1));minclear=min(minclear,dist-1.02)
   if dist<1.02:overlaps.append((f,i+1,name,round(dist,3)))
  if i in last:maxheading=max(maxheading,abs(math.atan2(sin(h-last[i]),cos(h-last[i]))))
  last[i]=h
# Actual native sampled transforms must match expected route.
errors=[]
for f in [1,2,45,90,150,240,330,479,599,720]:
 s.frame_set(f);bpy.context.view_layer.update()
 for i in range(4):
  o=bpy.data.objects[f'AMR-{i+1:02d}'];xx,yy,hh=sample((f-1)/fps*speed+i*length/4);errors.append(math.dist((o.location.x,o.location.y),(xx,yy)))
assert max(errors)<.0001,(max(errors),errors)
report={'route_length_m':length,'AMR_speed_m_s':speed,'AMR_simulated_duration_s':719/fps,'sampled_positions':2880,'min_center_spacing_m':minsep,'conservative_body_radius_m':1.02,'minimum_clearance_m':minclear,'sampled_obstacles':len(obs),'overlap_count':len(overlaps),'overlap_examples':overlaps[:20],'max_heading_increment_rad':maxheading,'actual_native_position_max_error_m':max(errors),'staff_count':len(workers),'object_count':len(s.objects),'action_count':len(bpy.data.actions),'scope':'Selected static obstacle AABB and geometric route samples; not general swept volume, actual navigation or safety certification.'}
(ROOT/'Checkpoints'/'MASTER_Refinement_Geometry_QA.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('MASTER_QA',json.dumps(report),flush=True)
s['Project']='PRINCE GIGA EV — MASTER';s['Revision']='Unified industrial safety, route, electrical-yard, office, and native conceptual workforce refinement'
s['Modeled workforce']='4 generic original PPE figures; not actual staffing'
s.frame_set(1);s.camera=cams['01_Campus_Cutaway'];shell.hide_render=True;shell.hide_viewport=True;OS.hide_render=True;OS.hide_viewport=True
for m in s.timeline_markers:
 if m.frame==1:m.camera=cams['01_Campus_Cutaway'];m.name='MASTER / Campus and office overview'
out=ROOT/'Checkpoints'/'MASTER_Refinement_Approved_Candidate.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out));print('CANDIDATE_SAVED',out,flush=True)
# Actual still images only; no movie.
for m in s.timeline_markers:m.camera=None
out=ROOT/'Renders'/'MASTER_Refinement_Approved';out.mkdir(exist_ok=True)
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
for name,cam in cams.items():
 s.frame_set(140 if name=='07_PPE_Staff' else (360 if name=='06_AMR_Route' else 210));s.camera=cam
 shell.hide_render=True;shell.hide_viewport=True;OS.hide_render=name!='02_Administration_Exterior';OS.hide_viewport=OS.hide_render
 s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('STILL',name,flush=True)



