import bpy, math, bmesh, json
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi,sqrt,atan2
ROOT=Path(__file__).resolve().parents[1];S=bpy.context.scene
COL={c.name:c for c in bpy.data.collections};V=COL['04 EV Assembly Line'];B=COL['02 Battery Assembly'];R=COL['03 Robot Cells'];L=COL['05 Logistics and AMR'];A=COL['01 Architecture'];T=COL['09 Labels and Markings'];K=COL['08 Lighting and Camera']
M={m.name:m for m in bpy.data.materials}
def material(name,rgb,metal=0,rough=.3,em=0,coat=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;pn=m.node_tree.nodes.get('Principled BSDF')
 pn.inputs['Base Color'].default_value=(*rgb,1);pn.inputs['Metallic'].default_value=metal;pn.inputs['Roughness'].default_value=rough
 pn.inputs['Coat Weight'].default_value=coat;pn.inputs['Coat Roughness'].default_value=.16
 if em:pn.inputs['Emission Color'].default_value=(*rgb,1);pn.inputs['Emission Strength'].default_value=em
 M[name]=m;return m
material('EV Midnight Blue Metallic',(.025,.12,.28),.68,.23,0,.52)
material('EV Black Panoramic Glass',(.012,.028,.041),.40,.16,0,.6)
material('EV Polished Alloy',(.66,.70,.72),.84,.20,0,.15)
material('EV Tire Sidewall',(.025,.029,.033),.03,.72)
material('EV Tail LED',(.86,.025,.018),.12,.30,2.2)
material('EV Head LED',(.76,.91,1.0),.1,.22,3.1)
material('HV Insulation Orange',(.94,.22,.035),.035,.38)
material('Coolant Manifold Blue',(.045,.27,.56),.48,.3)
material('Prismatic Blue Wrap',(.055,.31,.49),.45,.29)
material('BMS Board Green',(.045,.27,.11),.2,.45)
material('AMR Route Blue',(.045,.37,.64),.03,.55)
material('Lane Direction White',(.92,.94,.93),.02,.6)
material('Workshop Structural White',(.67,.73,.74),.35,.35)
cache={}
def cube(n,xyz,d,m,c,bev=.018,p=None,rot=None):
 key=(tuple(round(float(q),5) for q in d),m)
 me=cache.get(key)
 if not me:
  me=bpy.data.meshes.new(n+' geometry');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:
   for i in range(3):v.co[i]*=d[i]
  bm.to_mesh(me);bm.free();me.materials.append(M[m]);cache[key]=me
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=xyz
 if p:o.parent=p
 if rot:o.rotation_euler=rot
 if bev:
  be=o.modifiers.new('Manufacturing fillet','BEVEL');be.width=bev;be.segments=3
  no=o.modifiers.new('Corner normal','WEIGHTED_NORMAL')
 return o
def cyl(n,xyz,r,d,m,c,p=None,axis=(0,0,1),verts=32,bev=.008):
 key=('cyl',round(r,5),round(d,5),m,verts)
 me=cache.get(key)
 if not me:
  me=bpy.data.meshes.new(n+' geometry');bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=verts,radius1=r,radius2=r,depth=d);bm.to_mesh(me);bm.free();me.materials.append(M[m]);cache[key]=me
  for poly in me.polygons:poly.use_smooth=True
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=xyz;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 if p:o.parent=p
 if bev:be=o.modifiers.new('Machined edge','BEVEL');be.width=bev;be.segments=2
 return o
def empty(n,xyz,c,p=None):
 o=bpy.data.objects.new(n,None);c.objects.link(o);o.location=xyz
 if p:o.parent=p
 return o
def bar(n,a,b,w,m,c,p=None,w2=None):
 a,b=Vector(a),Vector(b);d=b-a
 return cube(n,(a+b)/2,(w,w2 or w,d.length),m,c,.009,p,d.to_track_quat('Z','Y').to_euler())
def tube(n,pts,r,m,c,p=None):
 data=bpy.data.curves.new(n,'CURVE');data.dimensions='3D';data.resolution_u=12;data.bevel_depth=r;data.bevel_resolution=3
 sp=data.splines.new('POLY');sp.points.add(len(pts)-1)
 for co,v in zip(sp.points,pts):co.co=(*v,1)
 o=bpy.data.objects.new(n,data);c.objects.link(o);data.materials.append(M[m]);
 if p:o.parent=p
 return o
def line(n,pts,r,m,c,p=None):
 return tube(n,pts,r,m,c,p)
def text(n,body,xyz,size,m,c,p=None,rot=(0,0,0),align='CENTER'):
 cu=bpy.data.curves.new(n,'FONT');cu.body=body;cu.size=size;cu.align_x=align;cu.align_y='CENTER';cu.extrude=.001
 ob=bpy.data.objects.new(n,cu);c.objects.link(ob);ob.location=xyz;ob.rotation_euler=rot;cu.materials.append(M[m])
 if p:ob.parent=p
 return ob
def mesh(n,verts,faces,m,c,p=None,sub=0,solid=None):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();me.materials.append(M[m]);o=bpy.data.objects.new(n,me);c.objects.link(o)
 for pp in me.polygons:pp.use_smooth=True
 if p:o.parent=p
 if sub:
  md=o.modifiers.new('Smooth formed surface','SUBSURF');md.levels=sub;md.render_levels=sub
 if solid:
  md=o.modifiers.new('Sheet metal thickness','SOLIDIFY');md.thickness=solid
 return o
def remove_if(pred):
 for o in list(bpy.data.objects):
  if pred(o):bpy.data.objects.remove(o,do_unlink=True)
# Independent V4: remove only V3 illustrative finished EV shell/wheels in the in-memory copy.
oldEV=['Original EV body shell','Panoramic cabin glass','EV running lamp','EV rear light','EV tire','EV alloy wheel']
remove_if(lambda o:any(o.name.startswith(n) for n in oldEV))
# clear station floating signs; mount on actual cabinet plates instead
remove_if(lambda o:o.name.startswith('Station board') or o.name.startswith('Station code'))
station_labels=['01 MODULE HANDLING','02 CELL CONNECTOR','03 MODULE INSPECTION','04 PACK TRANSFER','05 HV CONNECTOR','06 UNDERBODY FIT','07 FINAL INSPECTION','08 EOL CHECK']
for i,lab in enumerate(station_labels,1):
 n=f'Robot station {i:02d}';ob=next((o for o in bpy.data.objects if o.name.startswith(n+' enclosure')),None)
 if ob:
  x,y,z=ob.location
  cube('Mounted station nameplate',(x,y-.369,1.94),(.68,.033,.17),'Graphite',R,.015)
  text('Mounted station ID '+str(i),lab,(x,y-.388,1.94),.078,'Lane Direction White',R,rot=(pi/2,0,0))
# Detailed hero EV: original, sculpted parametric cross-section body and separate glass/cabin. Dimensions conceptual 4.72 × 1.92 × 1.48 m.
hero=empty('EV V4 • FINISHED VEHICLE ON SKID',(25.05,5,1.25),V)
# wheel centers at +/-1.49, r .37; crossing line safely between chassis and inspection gantry.
wheelcenters=(-1.46,1.46);wheel_r=.375
# smooth longitudinal width/beltline shape via cubic Hermite interpolation between key stations
profiles=[(-2.36,.61,.57),(-2.19,.81,.70),(-1.84,.93,.80),(-1.44,.96,.85),(-.93,.94,.87),(-.25,.935,.92),(.38,.94,.92),(.95,.95,.89),(1.45,.95,.86),(1.90,.92,.79),(2.19,.80,.72),(2.36,.61,.62)]
def sample(x,j):
 for k in range(len(profiles)-1):
  a,b=profiles[k],profiles[k+1]
  if a[0]<=x<=b[0]:
   u=(x-a[0])/(b[0]-a[0]);p0=a[j];p1=b[j]
   q0=(b[j]-profiles[max(0,k-1)][j])/(b[0]-profiles[max(0,k-1)][0])
   q1=(profiles[min(len(profiles)-1,k+2)][j]-a[j])/(profiles[min(len(profiles)-1,k+2)][0]-a[0])
   h=b[0]-a[0]
   return (2*u**3-3*u**2+1)*p0+(u**3-2*u**2+u)*h*q0+(-2*u**3+3*u**2)*p1+(u**3-u**2)*h*q1
 return profiles[0 if x<profiles[0][0] else -1][j]
def arch(x):
 v=.29
 for c in wheelcenters:
  dx=abs(x-c);r=.446
  if dx<r:v=max(v,.39+sqrt(max(0,r*r-dx*dx)))
 return v
# 65 longitudinal samples; 9 tread/shoulder profile vertices per side, open wheel arches at outer surfaces.
xs=[-2.36+4.72*i/64 for i in range(65)]
# ensure explicit arch boundaries and centers
xs=sorted(set(xs+list(wheelcenters)+[c+d for c in wheelcenters for d in (-.446,-.43,.43,.446)]))
verts=[];N=13
for x in xs:
 w=sample(x,1);z=sample(x,2);a=arch(x);a=min(a,z-.018)
 pts=[(-w*.72,.23),(-w*.90,max(.25,a-.065)),(-w*.995,a),(-w,z-.16),(-w*.94,z-.045),(-w*.72,z), (0,z+.035),(w*.72,z),(w*.94,z-.045),(w,z-.16),(w*.995,a),(w*.90,max(.25,a-.065)),(w*.72,.23)]
 # clamp side shoulder to arch at wheel top, preserve physical opening
 for k,(y,zz) in enumerate(pts):
  if k in (3,4,8,9):zz=max(zz,a+.008 if k in (3,9) else a+.015)
  verts.append((x,y,zz))
faces=[]
for i in range(len(xs)-1):
 for j in range(N-1):faces.append((i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j))
faces.append(tuple(range(N-1,-1,-1)));faces.append(tuple(range((len(xs)-1)*N,len(xs)*N)))
body=mesh('V4 formed body shell • actual wheel cutouts',verts,faces,'EV Midnight Blue Metallic',V,hero,1,.02)
# black lower rocker strips between arches + wheel cutout liners
for sy in [-1,1]:
 cube('V4 side sill rocker',(0,sy*.87,.255),(1.90,.11,.105),'Graphite',V,.045,hero)
 for c in wheelcenters:
  pts=[(c+.445*cos(a),sy*.963,.39+.445*sin(a)) for a in [i*pi/28 for i in range(29)]]
  tube('V4 molded wheel arch trim',pts,.019,'Rubber',V,hero)
# cabin greenhouse via loft. Two distinct window sides and upper roof surface; panoramic glass and painted structural pillars.
cabin=[(-1.23,.70,.845,.845),(-1.03,.72,.865,1.065),(-.74,.72,.895,1.36),(-.43,.70,.91,1.475),(.05,.70,.92,1.51),(.53,.69,.90,1.49),(.92,.69,.89,1.37),(1.23,.68,.86,1.13),(1.49,.64,.84,.84)]
cv=[]
for x,w,base,top in cabin:
 cv.extend([(x,-w,base),(x,-w*.93,base+(top-base)*.53),(x,-w*.77,top-.033),(x,0,top),(x,w*.77,top-.033),(x,w*.93,base+(top-base)*.53),(x,w,base)])
f=[]
for j in range(len(cabin)-1):
 for k in range(6):f.append((j*7+k,j*7+k+1,(j+1)*7+k+1,(j+1)*7+k))
mesh('V4 panoramic cabin glass and sloping windscreen',cv,f,'EV Black Panoramic Glass',V,hero,2,.009)
# structural roof rails and pillars applied as trim. Distinct A,B,C sections and black beltline.
for sy in [-1,1]:
 rails=[(x,sy*w*.77,top-.015) for x,w,ba,top in cabin]
 tube('V4 painted roof rails',rails,.027,'EV Midnight Blue Metallic',V,hero)
 tube('V4 beltline brightwork',[(x,sy*w,ba+.012) for x,w,ba,top in cabin],.013,'EV Polished Alloy',V,hero)
 for j in [1,4,7]:
  x,w,ba,to=cabin[j]
  tube('V4 A/B/C pillar',[(x,sy*w,ba),(x+.04,sy*w*.9,ba+(to-ba)*.55),(x+.04,sy*w*.77,to-.018)],.028,'EV Midnight Blue Metallic',V,hero)
 # two lower door seams, not imaginary text. Use surface cross-section shape.
 for xx in [-.85,.12,.91]:
  w=sample(xx,1);h=sample(xx,2);tube('V4 door shutline',[(xx,sy*(w+.002),h-.08),(xx,sy*(w+.012),.43),(xx+.06,sy*(w-.045),.30)],.007,'Graphite',V,hero)
 for xx in [-.28,.56]:
  cube('V4 flush door handle',(xx,sy*(sample(xx,1)+.01),.78),(.18,.026,.035),'EV Polished Alloy',V,.016,hero)
 # aerodynamic mirror pods
 bar('V4 mirror stalk',(-.93,sy*.68,1.02),(-.81,sy*.99,1.01),.06,'Graphite',V,hero)
 cube('V4 aerodynamic side mirror',(-.83,sy*1.03,1.04),(.25,.17,.13),'EV Midnight Blue Metallic',V,.055,hero)
# Hood/shutline and tail. Lights conform to rounded fascia; no OEM marks.
for x in [-1.92,1.92]:
 tube('V4 hood or tail shutline',[(x,-.72,.72),(x-.05,-.42,.83),(x-.05,0,.86),(x-.05,.42,.83),(x,.72,.72)],.008,'Graphite',V,hero)
for sy in [-1,1]:
 tube('V4 swept LED headlight', [(-2.30,sy*.28,.60),(-2.29,sy*.57,.62),(-2.14,sy*.76,.69),(-1.99,sy*.85,.75)],.034,'EV Head LED',V,hero)
 tube('V4 swept LED tail',[(2.30,sy*.18,.63),(2.24,sy*.56,.66),(2.08,sy*.77,.72)],.028,'EV Tail LED',V,hero)
cube('V4 lower front air dam',(-2.22,0,.34),(.14,1.35,.18),'Graphite',V,.045,hero)
cube('V4 rear aerodynamic diffuser',(2.22,0,.33),(.16,1.32,.14),'Graphite',V,.03,hero)
cube('V4 battery-protecting undertray',(0,0,.235),(3.65,1.56,.13),'Graphite',V,.055,hero)
# Genuine cylindrical tires with separate rim, machined brake disc/caliper, hub and 10 spokes. Tire visible wheel cutout.
for xc in wheelcenters:
 for sy in [-1,1]:
  wroot=empty('V4 wheel axis', (xc,sy*.82,.39),V,hero)
  cyl('V4 rubber tire',(0,0,0),.375,.265,'EV Tire Sidewall',V,wroot,(0,1,0),64,.048)
  cyl('V4 alloy rim',(0,sy*.132,0),.282,.044,'EV Polished Alloy',V,wroot,(0,1,0),48,.012)
  cyl('V4 brake rotor',(0,sy*.156,0),.220,.018,'Stainless',V,wroot,(0,1,0),48,.006)
  cyl('V4 hub',(0,sy*.177,0),.080,.04,'Graphite',V,wroot,(0,1,0),32,.006)
  for k in range(10):
   a=k*2*pi/10;bar('V4 sculpted spoke',(cos(a)*.07,sy*.175,sin(a)*.07),(cos(a+.18)*.26,sy*.175,sin(a+.18)*.26),.041,'EV Polished Alloy',V,wroot,w2=.06)
   cyl('V4 brake bolt',(cos(a)*.204,sy*.168,sin(a)*.204),.012,.008,'Graphite',V,wroot,(0,1,0),8,.002)
  cube('V4 brake caliper',(0,sy*.165,.18),(.11,.04,.12),'Robot Copper',V,.028,wroot)
  for k in range(28):
   a=k*2*pi/28; xx=.365*cos(a);zz=.365*sin(a)
   cube('V4 shallow tread block',(xx,0,zz),(.027,.19,.016),'Graphite',V,.005,wroot,rot=(0,pi/2-a,0))
# roller pallet underbody skid: real vehicle does not drive freely on rollers.
for yy in [-1.02,1.02]:
 cube('V4 assembly skid longitudinal rail',(0,yy,-.045),(4.72,.15,.11),'Stainless',V,.022,hero)
 for xx in wheelcenters:
  cube('V4 wheel locater cradle',(xx,yy,.02),(.72,.34,.085),'Graphite',V,.032,hero)
  for dx in [-.31,.31]:cube('V4 skid wheel chock',(xx+dx,yy,.10),(.12,.34,.13),'Safety Yellow',V,.03,hero)
for xx in [-2.15,2.15]:cube('V4 skid cross rail',(xx,0,-.045),(.14,2.13,.11),'Stainless',V,.02,hero)
# Actual pallet transfer choreographed with hold and final inspection, not vehicle self-propulsion.
for f,x in [(1,24.75),(170,24.75),(340,24.98),(500,25.22),(580,25.39),(720,25.39)]:
 hero.location.x=x;hero.keyframe_insert(data_path='location',frame=f)
# Delete old standalone pack near x3 and pack objects attached to old chassis x10/20. Preserve verification originals in V3.
packnames=['Battery pack extruded perimeter','Pack gasket','Pack prismatic module','Module top cooling rib','Terminal strip','Pack side channel','Pack mounting bolt','HV disconnect']
for x in [3,10,20]:
 remove_if(lambda o,x=x:any(o.name.startswith(n) for n in packnames) and abs(o.location.x-x)<1.9 and abs(o.location.y-5)<1.05)
# detailed cutaway EV pack topology: 10 original modules, each 8 prismatic cells, busbars, BMS, thermal manifold, seals.
def battery_pack(cx,cy,cz,name,cellrows=8,show_cover=False):
 root=empty(name,(cx,cy,cz),V)
 cube(name+' bottom cooling plate',(0,0,.055),(3.66,1.79,.10),'Aluminium',V,.045,root)
 for side in [-1,1]:
  cube(name+' extruded crash rail',(0,side*.91,.20),(3.76,.105,.33),'Aluminium',V,.024,root)
  cube(name+' elastomer seal',(0,side*.853,.39),(3.60,.031,.025),'Graphite',V,.007,root)
  cube(name+' thermal interface strip',(0,side*.77,.105),(3.32,.12,.03),'Coolant Manifold Blue',V,.01,root)
  for k in range(14):cyl(name+' perimeter bolt',(-1.65+k*.254,side*.91,.39),.027,.027,'Graphite',V,root,verts=8)
 for xx in [-1.82,1.82]:
  cube(name+' end frame',(xx,0,.20),(.12,1.80,.33),'Aluminium',V,.023,root)
  for k in range(6):cyl(name+' end bolts',(xx,-.73+k*.292,.39),.027,.027,'Graphite',V,root,verts=8)
 # modules are lengthwise along vehicle with eight prismatic slices, side compression plates and insulated busbars.
 for i in range(5):
  for j in range(2):
   X=-1.26+i*.63;Y=-.40+j*.80
   cube(name+' module base',(X,Y,.135),(.585,.70,.055),'Graphite',V,.012,root)
   for q in range(cellrows):
    px=X-.248+q*.0706
    cube(name+' prismatic cell can',(px,Y,.245),(.063,.62,.185),'Prismatic Blue Wrap',V,.012,root)
    for sy in [-1,1]:cube(name+' cell terminal',(px,Y+sy*.235,.353),(.039,.047,.027),'Copper' if sy==1 else 'Aluminium',V,.004,root)
   for sy in [-1,1]:
    cube(name+' module compression rail',(X,Y+sy*.333,.243),(.59,.038,.212),'Aluminium',V,.012,root)
    cube(name+' insulated busbar support',(X,Y+sy*.237,.368),(.56,.073,.018),'Graphite',V,.007,root)
    for q in range(0,cellrows-1,2):cube(name+' cell interconnect busbar',(X-.248+(q+.5)*.0706,Y+sy*.235,.387),(.105,.046,.018),'Copper',V,.006,root)
   cube(name+' module I/O harness',(X,Y,.35),(.54,.04,.024),'HV Insulation Orange',V,.006,root)
 # centre coolant and BMS/service disconnect on end
 for j in range(5):
  X=-1.36+j*.61
  tube(name+' cooling manifold branches',[(X,-.75,.12),(X,-.48,.12),(X,.48,.12),(X,.75,.12)],.028,'Coolant Manifold Blue',V,root)
 tube(name+' HV harness',[(1.56,-.72,.34),(1.51,-.32,.44),(1.51,.32,.44),(1.56,.72,.34)],.036,'HV Insulation Orange',V,root)
 cube(name+' BMS electronics board',(1.57,0,.25),(.31,.49,.10),'BMS Board Green',V,.014,root)
 for j in range(5):
  cube(name+' BMS IC',(1.53,-.20+j*.09,.312),(.09,.06,.025),'Graphite',V,.006,root)
 cube(name+' insulated HV connector',(1.58,.62,.25),(.29,.24,.19),'HV Insulation Orange',V,.02,root)
 cube(name+' coolant quick coupler',(1.62,-.61,.25),(.27,.23,.16),'Coolant Manifold Blue',V,.02,root)
 if show_cover:
  cube(name+' lifted top lid',(0,0,1.12),(3.69,1.79,.035),'Aluminium',V,.035,root,rot=(0,0,0))
  # user can hide the separate raised lid for clean cutaway; do not cover module render.
 return root
battery_pack(3,5,1.25,'V4 • open battery pack',8)
battery_pack(10,5,1.35,'V4 • vehicle battery underfloor',8)
battery_pack(20,5,1.35,'V4 • EOL underfloor pack',8)
# Give pack a proper mounted explanation panel, not floating above work.
cube('Pack interpretation information stand',(3,1.30,.94),(.92,.36,1.27),'Graphite',V,.04)
cube('Pack interpretation panel',(3,1.28,1.64),(1.65,.13,.69),'Graphite',V,.035)
for k,line0 in enumerate(['BATTERY PACK / CUTAWAY','10 MODULES • 80 PRISMATIC CELLS','COPPER BUSBARS • BMS • COOLING']):
 text('Cutaway panel line '+str(k),line0,(3,1.204,1.86-k*.19),.115 if k else .15,'Lane Direction White',V,rot=(pi/2,0,0))
# Real conveyor drive and supports; visible roller shaft ends and motor/gear box along the lines, not just a row of cylinders.
for base,x1,x2,w,z in [('Module',-28,-9,1.95,1.03),('Pack',-7,14,3.5,1.08),('EOL',16,28,3.5,1.08)]:
 for x in range(round(x1)+1,round(x2),4):
  for sy in [-1,1]:
   y=5+sy*(w/2+.03)
   cube(base+' bearing rail mounting plate',(x,y,z+.02),(.38,.075,.24),'Graphite',V,.022)
   for dx in [-.11,.11]:cyl(base+' rail bolt',(x+dx,y+sy*.046,z+.045),.033,.026,'Stainless',V,axis=(0,1,0),verts=12)
  cube(base+' conveyor motor foot',(x,5-w/2-.38,z-.30),(.54,.42,.08),'Structural Steel',V,.026)
  cyl(base+' geared conveyor motor',(x,5-w/2-.38,z-.12),.16,.42,'Teal',V,axis=(1,0,0),verts=28)
  cube(base+' reduction gearbox',(x+.24,5-w/2-.38,z-.12),(.24,.31,.31),'Aluminium',V,.045)
  for j in range(6):cube(base+' motor fin',(x-.17+j*.065,5-w/2-.38,z-.12),(.028,.36,.35),'Graphite',V,.012)
  bar(base+' chain guard',(x,5-w/2-.10,z-.40),(x+.65,5-w/2-.10,z-.40),.14,'Safety Yellow',V)
# AMR loop: rounded rectangular centerline, clear floor lanes, arrows, docks, four units equal arc-length spacing.
xmin,xmax=-.75,25.4;ymin,ymax=-12.25,-7.70;rad=1.0
# clockwise polygon with smooth arcs sampled explicitly. Start lower-left, travel east.
pts=[]
def arc(cx,cy,a,b,N=15):
 for k in range(N+1):
  q=a+(b-a)*k/N;pts.append((cx+rad*cos(q),cy+rad*sin(q)))
pts += [(xmin+rad,ymin),(xmax-rad,ymin)]
arc(xmax-rad,ymin+rad,-pi/2,0);pts.append((xmax,ymax-rad))
arc(xmax-rad,ymax-rad,0,pi/2);pts.append((xmin+rad,ymax))
arc(xmin+rad,ymax-rad,pi/2,pi);pts.append((xmin,ymin+rad))
arc(xmin+rad,ymin+rad,pi,1.5*pi)
# avoid zero segments; closed
P=[pts[0]]
for p in pts[1:]:
 if math.dist(p,P[-1])>1e-5:P.append(p)
if math.dist(P[-1],P[0])>1e-5:P.append(P[0])
cum=[0]
for a,b in zip(P,P[1:]):cum.append(cum[-1]+math.dist(a,b))
def samplepath(t):
 d=t%cum[-1]
 k=next((i for i in range(len(P)-1) if cum[i]<=d<cum[i+1]),len(P)-2)
 a,b=P[k],P[k+1];u=(d-cum[k])/(cum[k+1]-cum[k]);return a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1]),atan2(b[1]-a[1],b[0]-a[0])
# continuous blue lane boundary centerline, floor paint and painted directional arrows; not a navigation claim.
for offset in [-.78,.78]:
 q=[]
 for j in range(180):
  x,y,h=samplepath(cum[-1]*j/180);q.append((x-offset*sin(h),y+offset*cos(h),.257))
 q.append(q[0]);tube('AMR reserved lane painted edge',q,.045,'AMR Route Blue',L)
for j in range(12):
 x,y,h=samplepath(cum[-1]*(j+.5)/12)
 # arrow shaft and chevrons, attached floor level
 for a,b in [((-.34,0),(.28,0)),((.05,.23),(.28,0)),((.05,-.23),(.28,0))]:
  def tr(p):return (x+p[0]*cos(h)-p[1]*sin(h),y+p[0]*sin(h)+p[1]*cos(h),.267)
  bar('AMR one-way arrow',tr(a),tr(b),.055,'Lane Direction White',L)
for x in [3.5,12,21.3]:
 for dy in [-.60,.60]:cube('AMR dock edge',(x,-6.65+dy,.26),(1.85,.065,.012),'AMR Route Blue',L,0)
 cube('AMR dock stop line',(x+.90,-6.65,.262),(.06,1.2,.014),'Lane Direction White',L,0)
 text('AMR docking floor text','DOCK %02d'%int(x),(x,-6.65,.28),.21,'Lane Direction White',L)
# pedestrian blue crossing lane business: markings only, no physical safety guarantee
for i in range(7):cube('Pedestrian zebra crossing',(-1.7+i*.25,-10,.26),(.14,2.9,.012),'Lane Direction White',L,0)
mins=[];traj=[]
for i in range(4):
 root=bpy.data.objects[f'AMR-{i+1:02d}'];root.animation_data_clear();prev=None
 for f in range(1,721,3):
  d=((f-1)/720+i/4)*cum[-1];x,y,h=samplepath(d)
  if prev is not None:
   while h-prev>pi:h-=2*pi
   while h-prev < -pi:h+=2*pi
  prev=h;root.location=(x,y,.25);root.rotation_euler.z=h;root.keyframe_insert(data_path='location',frame=f);root.keyframe_insert(data_path='rotation_euler',frame=f)
 # actual model-mounted status text
 text('AMR ID mounted',f'AMR {i+1:02d}',(0,-.56,.26),.17,'Lane Direction White',L,root,rot=(pi/2,0,0))
 # wheel rotation is purely illustrative rolling around wheel's own cylindrical axis
 for o in root.children:
  if 'wheel' in o.name.lower():
   o.rotation_mode='QUATERNION';q=o.rotation_quaternion.copy()
   for f in range(1,721,12):
    angle=(f-1)/720*cum[-1]/.17;o.rotation_quaternion=q@Quaternion((0,0,1),-angle);o.keyframe_insert(data_path='rotation_quaternion',frame=f)
for f in range(1,721,3):
 p=[samplepath(((f-1)/720+i/4)*cum[-1])[:2] for i in range(4)]
 mins.extend(math.dist(a,b) for i,a in enumerate(p) for b in p[i+1:]);traj.append({'frame':f,'positions':p})
# Arm design focus: more plausible pedestal covers, shoulder motor covers, dressed cable from knee to wrist, real gripper pads.
for i in range(1,9):
 n=f'R{i:02d}';j2=bpy.data.objects[n+' / axis 2'];j3=bpy.data.objects[n+' / axis 3'];j6=bpy.data.objects[n+' / axis 6'];base=bpy.data.objects[n+' / axis 1']
 # joint cast offsets and shaped covers maintain exact existing pivot hierarchy.
 for sy in [-1,1]:
  cyl(n+' cast motor drive cover',(0,sy*.37,.0),.25,.15,'Robot Copper',R,j2,(0,1,0),40,.025)
  cyl(n+' drive hub metal',(0,sy*.46,.0),.13,.055,'Stainless',R,j2,(0,1,0),28,.008)
  cyl(n+' elbow motor cover',(0,sy*.27,0),.21,.12,'Robot Copper',R,j3,(0,1,0),36,.023)
 tube(n+' structured cable dressing',[(-.23,-.20,.13),(-.32,-.22,.36),(-.33,-.21,.76),(-.27,-.20,1.24)],.048,'Rubber',R,j2)
 tube(n+' wrist harness',[(.09,-.20,.13),(.30,-.24,.17),(.65,-.23,.16),(.95,-.20,.07)],.037,'Rubber',R,j3)
 # robust 4-screw end effector flange
 for k in range(4):
  a=k*pi/2;cyl(n+' EOAT mounting screw',(.115,.10*cos(a),.10*sin(a)),.022,.022,'Stainless',R,j6,(1,0,0),10,.003)
 # lower heavy fixture feet
 for xx in [-.36,.36]:
  for yy in [-.35,.35]:cyl(n+' anchor bolt',(xx,yy,.18),.047,.035,'Stainless',R,base,verts=10)
# brighten factory, practical neutral illumination; retain color contrast.
S.view_settings.exposure=-.63;S.view_settings.look='AgX - Medium High Contrast'
S.world.node_tree.nodes['Background'].inputs[1].default_value=.44
for d in bpy.data.lights:
 if d.type=='SUN':d.energy=1.95
 elif 'Interior production' in d.name:d.energy=1150
 elif 'High bay' in d.name:d.energy=1800
 elif 'Large key' in d.name:d.energy=33000
 elif 'North rim' in d.name:d.energy=22500
# Hero camera for actual finished vehicle, battery cutaway, realistic workcell and AMR route. Not video; still camera review only.
def camera(n,pos,tgt,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=400;o=bpy.data.objects.new(n,d);K.objects.link(o);o.location=pos;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler();return o
cams=[
 ('V4_CAR_HERO',camera('V4_CAR_HERO',(30.2,-.65,4.3),(24.9,5.0,2.07),40),525),
 ('V4_PACK_CUTAWAY',camera('V4_PACK_CUTAWAY',(6.9,.85,5.2),(3,5,1.55),38),240),
 ('V4_ROBOT_ASSEMBLY',camera('V4_ROBOT_ASSEMBLY',(-22.4,.15,4.25),(-20.1,6.1,1.55),31),235),
 ('V4_AMR_ROUTE',camera('V4_AMR_ROUTE',(29,-21,13.0),(12,-9.6,.6),35),360),
 ('V4_FACTORY_OVERVIEW',camera('V4_FACTORY_OVERVIEW',(65,-72,52),(0,0,2.1),40),50)
]
# Native markers retain original cinematic animation, separate still cameras. Set default hero view as explicitly requested.
S.frame_set(525);S.camera=cams[0][1]
# Blender chooses timeline camera from marker; remove existing markers camera bindings only in V4, preserve camera keyframes and labels for manual preview.
for m in S.timeline_markers:
 if m.camera:m.camera=None
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.show_shadows=True;sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
S['Revision']='V4 detailed original EV shell and wheel arches, cabin/glass, assembly skid, exposed prismatic packs, conveyor motor drives, mounted station plates, geometric AMR lane path, brighter lighting'
S['Scope']='Design visualization only; no physical collision, vendor-specific CAD or operational certification'
S.render.engine='BLENDER_EEVEE';S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=70
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'EV_Gigafactory_Industrial_V4.blend'))
out={'min_amr_center_spacing_m':min(mins),'route_length_m':cum[-1],'amr_samples':len(traj),'AMR_route':traj,'hero_body_length_m':4.72,'hero_body_nominal_width_m':1.92,'hero_body_nominal_height_m':1.51,'pack_model_modules':10,'prismatic_cells_per_module':8,'scope':'Concept geometry and animated placement; no swept-volume collision claim'}
(ROOT/'Checkpoints'/'V4_Geometry_Checks.json').write_text(json.dumps(out,indent=2))
print('V4_SAVED',len(S.objects),len(bpy.data.meshes),'AMR_MIN_CENTER_SPACING',min(mins),flush=True)
for n,c,f in cams:
 S.frame_set(f);S.camera=c;S.render.filepath=str(ROOT/'Renders'/f'{n}.png');bpy.ops.render.render(write_still=True)
 print('STILL',n,flush=True)
print('V4_STILLS_DONE')
