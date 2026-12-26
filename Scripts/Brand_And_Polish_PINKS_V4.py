import bpy,math,bmesh
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
TA=bpy.data.collections['09 Labels and Markings'];ARC=bpy.data.collections['01 Architecture'];VEH=bpy.data.collections['04 EV Assembly Line']
M=bpy.data.materials
def cube(n,loc,d,m,c,p=None):
 me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:
  for i in range(3):v.co[i]*=d[i]
 bm.to_mesh(me);bm.free();me.materials.append(M[m]);o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=loc
 if p:o.parent=p
 be=o.modifiers.new('Edge detail','BEVEL');be.width=.022;be.segments=3;return o
def text(n,body,loc,size,m,c,rot=(math.pi/2,0,0)):
 cu=bpy.data.curves.new(n,'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.002;cu.materials.append(M[m])
 o=bpy.data.objects.new(n,cu);c.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
brand=M.new('Pinks rose accent');brand.diffuse_color=(.68,.08,.26,1);brand.use_nodes=True;p=brand.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.68,.08,.26,1);p.inputs['Metallic'].default_value=.35;p.inputs['Roughness'].default_value=.34
for o in list(bpy.data.objects):
 if o.name.startswith('EV GIGAFACTORY') or o.name=='Entry floor sign':bpy.data.objects.remove(o,do_unlink=True)
# Branded main entry sign mounted on freestanding architectural supports between front columns, not floating.
for x in [-5.2,5.2]:cube('Pinks facade sign support',(x,-16,7.75),(.26,.34,1.94),'Structural Steel',ARC)
cube('Pinks corporate sign backing',(0,-16.05,7.82),(11.0,.30,1.42),'Graphite',TA)
cube('Pinks corporate rose accent',(-5.23,-16.21,7.82),(.22,.035,1.18),'Pinks rose accent',TA)
text('PINKS EV GIGA / corporate identity','PINKS EV GIGA',(0,-16.22,8.08),.64,'Lane Direction White',TA)
text('Campus strapline','INTELLIGENT ELECTRIC VEHICLE MANUFACTURING CAMPUS',(0,-16.22,7.52),.22,'Lane Direction White',TA)
# wall mounted brand name above existing production zone board
cube('Pinks corporate wall plate',(0,15.79,9.55),(10.2,.20,.82),'Graphite',TA)
text('Pinks interior brand','PINKS EV GIGA',(0,15.66,9.54),.45,'Lane Direction White',TA)
# PINKS floor logo, minimal single entry mark.
text('Entry floor brand','PINKS EV GIGA',(0,-16.83,.28),.76,'Lane Direction White',TA,rot=(0,0,0))
# EV body lights more visible, eliminate protruding cabin roof bars, adjust target car hero camera.
hero=bpy.data.objects['EV V4 • FINISHED VEHICLE ON SKID']
for o in list(hero.children):
 if o.name.startswith('V4 painted roof rails'):
  o.data.bevel_depth=.014
  for sp in o.data.splines:
   for p in sp.points:p.co.z-=.018
 if o.name.startswith('V4 A/B/C pillar'):
  o.data.bevel_depth=.018
 if o.name.startswith('V4 swept LED'):
  # replace with externally mounted production-like wrap-around lights
  bpy.data.objects.remove(o,do_unlink=True)
def tube(n,pts,r,m,parent):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=4;sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,v in zip(sp.points,pts):p.co=(*v,1)
 d.materials.append(M[m]);o=bpy.data.objects.new(n,d);VEH.objects.link(o);o.parent=parent;return o
for sy in [-1,1]:
 tube('V4 external LED headlight',[(-2.365,sy*.23,.625),(-2.37,sy*.45,.625),(-2.30,sy*.63,.65),(-2.18,sy*.78,.71)],.034,'EV Head LED',hero)
 tube('V4 external taillight',[(2.366,sy*.13,.66),(2.369,sy*.40,.66),(2.30,sy*.63,.68),(2.17,sy*.76,.72)],.026,'EV Tail LED',hero)
cube('V4 front fascia detailing',(-2.358,0,.40),(.06,1.10,.13),'Graphite',VEH,hero)
cube('V4 rear lower bumper detailing',(2.36,0,.39),(.07,1.14,.12),'Graphite',VEH,hero)
# very thin roof painted central cap for more coherent silhouette
# improved hero camera: no foreground scanner column, high elevated three-quarter, clear full silhouette.
cams={'V4_CAR_HERO':((24.4,-1.6,5.9),(25.1,5,1.95),38,525),
'V4_PACK_CUTAWAY':((6.9,.85,5.2),(3,5,1.55),38,240),
'V4_ROBOT_ASSEMBLY':((-22.4,.15,4.25),(-20.1,6.1,1.55),31,235),
'V4_AMR_ROUTE':((25.7,-10.3,8.6),(10,-9.6,.55),30,360),
'V4_FACTORY_OVERVIEW':((65,-72,52),(0,0,2.1),40,50)}
for name,(p,t,l,f) in cams.items():
 o=bpy.data.objects[name];o.location=p;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=l
# lighten practical industrial rendering and prevent shadow-pool overflow by reserving shadows for main key/sun, not each fill practical.
for d in bpy.data.lights:
 if d.type=='AREA' and ('Interior production' in d.name or 'High bay' in d.name or 'North rim' in d.name):
  if hasattr(d,'use_shadow'):d.use_shadow=False
s['Project']='PINKS EV GIGA — Intelligent Electric Vehicle Manufacturing Campus'
s['Revision']='V4 branded design review • no video until explicit approval'
s.frame_set(525);s.camera=bpy.data.objects['V4_CAR_HERO'];s.render.engine='BLENDER_EEVEE';s.render.resolution_percentage=70
bpy.ops.wm.save_as_mainfile(filepath=str(R/'PINKS_EV_GIGA_Industrial_V4.blend'))
print('PINKS_V4_SAVED',len(s.objects),flush=True)
for name in ['V4_CAR_HERO','V4_AMR_ROUTE','V4_FACTORY_OVERVIEW']:
 p,t,l,f=cams[name];s.frame_set(f);s.camera=bpy.data.objects[name];s.render.filepath=str(R/'Renders'/('PINKS_'+name+'.png'));bpy.ops.render.render(write_still=True);print('PINKS_STILL',name,flush=True)
