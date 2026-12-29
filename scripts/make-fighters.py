import bpy, math, sys, os, bmesh
from mathutils import Vector
from math import sin,cos,pi
src='/workspace/scratch/51252496142a/haneul-world/assets-source'
out='/tmp/tkd-models'
def material(name, col):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.86
 return m
def build(file):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=f'{src}/{file}.glb')
 arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.name='AthleteRig'
 female=file!='fumi';bones=arm.data.bones
 def head(name):return arm.matrix_world@bones['J_Bip_'+name].head_local
 hip=head('C_Hips');chest=head('C_UpperChest');neck=head('C_Neck');sh=head('R_UpperArm');el=head('R_LowerArm');wr=head('R_Hand')
 print('SIZES',file,hip,chest,neck,sh,el,wr)
 # Preserve original textured face, hair, hands, bare feet and neck; remove casual outfit and covered skin.
 body=next(o for o in bpy.data.objects if o.name=='Body')
 bm=bmesh.new();bm.from_mesh(body.data);kill=[]
 for f in bm.faces:
  m=body.data.materials[f.material_index].name; cen=sum((body.matrix_world@v.co for v in f.verts),Vector())/len(f.verts)
  if 'CLOTH' in m:kill.append(f)
  elif 'Body' in m and 'SKIN' in m:
   if not (abs(cen.x)>abs(wr.x)-.035 or cen.z<.14 or cen.z>neck.z-.035):kill.append(f)
 bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(body.data);bm.free();body.data.update()
 for o in list(bpy.data.objects):
  if o.type=='MESH' and o.name.startswith('Icosphere'):bpy.data.objects.remove(o,do_unlink=True)
 cloth=material('DOBOK_FABRIC',(0.86,.90,.96));seam=material('DOBOK_SEAM',(.58,.65,.76));black=material('BLACK_BELT',(.014,.023,.036));guard=material('HOGU_COLOR',(.045,.18,.58));trim=material('HOGU_TRIM',(.045,.065,.10))
 def make(name,verts,faces,weights,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
  groups={}
  for i,d in enumerate(weights):
   for k,v in d.items():
    if v<.001:continue
    if k not in groups:groups[k]=o.vertex_groups.new(name='J_Bip_'+k)
    groups[k].add([i],v,'REPLACE')
  mod=o.modifiers.new('Athlete skin','ARMATURE');mod.object=arm;o.parent=arm
  for p in me.polygons:p.use_smooth=True
  return o
 def tube(name,rings,mat,axes='z',N=28):
  verts=[];weights=[];faces=[]
  for i,(c,rx,ry,w) in enumerate(rings):
   for j in range(N):
    a=j*2*pi/N;fold=1+(.018*sin(5*a+i*.7)+.013*cos(9*a-i*.5))
    pt=Vector((rx*cos(a),ry*sin(a),0)) if axes=='z' else Vector((0,rx*cos(a),ry*sin(a)))
    verts.append(c+pt*fold);weights.append(w)
  for i in range(len(rings)-1):
   for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
  faces.append(tuple(range(N-1,-1,-1)));faces.append(tuple((len(rings)-1)*N+j for j in range(N)))
  return make(name,verts,faces,weights,mat)
 def blend(a,b,t):return {a:1-t,b:t}
 H=hip.z;S=sh.z;Z=neck.z;mid=head('C_Chest').z;waist=H+.07; width=abs(sh.x)+.063;depth=.111 if female else .124
 # Dobok jacket, shaped waist, shoulders, hem, with fabric folds.
 rings=[]
 for z,r,d,w in [(H-.125,width*.84,depth*1.11,{'C_Hips':1}),(H-.07,width*.88,depth*1.12,{'C_Hips':1}),(waist,width*.71,depth,blend('C_Hips','C_Spine',.5)),(mid-.07,width*.83,depth*1.07,{'C_Spine':1}),(mid,width*.95,depth*1.13,{'C_Chest':1}),(S-.035,width*1.08,depth*1.09,{'C_UpperChest':1}),(S+.025,width*.95,depth*.94,{'C_UpperChest':1}),(Z+.004,.068,.071,{'C_UpperChest':1})]:
  rings.append((Vector((0,.015,z)),r,d,w))
 tube('Tailored dobok jacket',rings,cloth)
 # Pelvis section and loose, tapering trouser stems; seam folds integrated.
 tube('Dobok trousers waist',[(Vector((0,.012,H-.20)),width*.82,depth*1.03,{'C_Hips':1}),(Vector((0,.012,H-.1)),width*.87,depth*1.05,{'C_Hips':1}),(Vector((0,.012,H+.015)),width*.78,depth,{'C_Hips':1})],cloth)
 for side in ['L','R']:
  a=head(side+'_UpperLeg');b=head(side+'_LowerLeg');c=head(side+'_Foot')
  rings=[]
  for t in [0,.14,.33,.52,.7,.86,1,1.15,1.35,1.55,1.76,1.92]:
   pos=a.lerp(b,min(t,1)) if t<=1 else b.lerp(c,t-1)
   r=(.106 if female else .114)*(1-.27*t/2)*(1+.025*sin(t*24))
   w=blend(side+'_UpperLeg',side+'_LowerLeg',max(0,min(1,(t-.78)/.44)))
   if t<.20:w=blend('C_Hips',side+'_UpperLeg',.5+t*2)
   rings.append((pos+Vector((0,.012,0)),r,r*1.08,w))
  tube('Dobok loose trouser '+side,rings,cloth)
  a=head(side+'_UpperArm');b=head(side+'_LowerArm');c=head(side+'_Hand');rings=[]
  for t in [0,.12,.32,.55,.78,.93,1.08,1.26,1.45,1.63,1.78]:
   pos=a.lerp(b,min(t,1)) if t<=1 else b.lerp(c,t-1)
   r=(.078 if female else .086)*(1-.31*t/2)*(1+.025*sin(t*27))
   w=blend(side+'_UpperArm',side+'_LowerArm',max(0,min(1,(t-.76)/.47)))
   if t<.12:w=blend('C_UpperChest',side+'_UpperArm',.65+t*2)
   rings.append((pos,r,r*1.01,w))
  tube('Dobok sleeve '+side,rings,cloth,'x')
 # Athletic chest protector fitted over jacket, double wall outline and rim.
 rings=[]
 for z,r,d,w in [(waist+.055,width*.85,depth*1.29,{'C_Spine':1}),(mid-.05,width*1.06,depth*1.42,{'C_Chest':1}),(mid+.04,width*1.09,depth*1.43,{'C_Chest':1}),(S-.055,width*1.04,depth*1.36,{'C_UpperChest':1})]:
  rings.append((Vector((0,.015,z)),r,d,w))
 tube('Hogu sparring protector',rings,guard)
 # Flat black v-neck trim over front. Front faces positive Blender Y.
 def ribbon(name,points,wid,mat,weight):
  verts=[];faces=[];weights=[]
  for i,p in enumerate(points):
   d=points[min(i+1,len(points)-1)]-points[max(0,i-1)];d.normalize();off=Vector((d.z,0,-d.x))*wid
   verts.extend([p+off,p-off]);weights.extend([weight,weight])
   if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
  return make(name,verts,faces,weights,mat)
 for side in [-1,1]:
  ribbon('Black V collar '+str(side),[Vector((side*.065,.075,Z-.007)),Vector((side*.085,depth*.89,S+.007)),Vector((0,depth*1.15,mid+.055))],.018,black,{'C_UpperChest':1})
 beltz=waist+.005
 tube('Black dan belt',[(Vector((0,.015,beltz-.035)),width*.83,depth*1.25,blend('C_Hips','C_Spine',.5)),(Vector((0,.015,beltz+.036)),width*.83,depth*1.25,blend('C_Hips','C_Spine',.5))],black)
 for side in [-1,1]:
  ribbon('Belt tail '+str(side),[Vector((side*.008,depth*1.15,beltz)),Vector((side*.04,depth*1.2,beltz-.085)),Vector((side*.06,depth*1.16,beltz-.23))],.018,black,{'C_Hips':1})
 # Shrink texture resolution in Blender only through later gltf optimizer, preserve face blend shapes.
 bpy.ops.export_scene.gltf(filepath=f'{out}/{file}.glb',export_format='GLB',export_yup=True,export_animations=False,export_apply=False,export_morph=True)
for f in ['fumi','shino','vita']:build(f)
