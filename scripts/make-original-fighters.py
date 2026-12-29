import bpy, math, sys, os, bmesh
from mathutils import Vector
from math import sin,cos,pi
src=os.environ.get('TKD_RIG_SOURCE','/workspace/scratch/51252496142a/haneul-world/assets-source')
out=os.environ.get('TKD_MODEL_OUT','/tmp/tkd-v6');os.makedirs(out,exist_ok=True)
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
 # Discard all original meshes. Retain only the CC0 humanoid skeleton.
 for o in list(bpy.data.objects):
  if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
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
 # Original anime head, sculpted jaw and cheek contours, eyes, brows, mouth, nose and layered hair.
 skin=material('ORIGINAL_SKIN',(0.70,.41,.29) if not female else (.86,.55,.43))
 skin2=material('ORIGINAL_SKIN_LIP',(.42,.17,.15));ink=material('EYE_LINE',(.036,.024,.036));white=material('EYE_WHITE',(.94,.94,.90))
 iris=material('EYE_IRIS',(.10,.25,.33) if not female else (.24,.10,.20))
 glint=material('EYE_GLINT',(.98,.99,1))
 hairmat=material('ORIGINAL_HAIR',(.025,.037,.068) if not female else (.075,.032,.058))
 hairhi=material('ORIGINAL_HAIR_ACCENT',(.055,.08,.14) if not female else (.16,.055,.10))
 hb=head('C_Head');hz=hb.z;hy=hb.y;headw={'C_Head':1};scale=.89 if female else 1.
 def P(x,y,z):return Vector((hb.x+x*scale,hy+y*scale,hz+z*scale))
 # Smooth custom face profile with slightly angular chin and cheekbones, no primitive cuboid geometry.
 profiles=[(-.033,.010,.025,.027),(-.020,.043,.056,.022),(.012,.068,.075,.017),(.045,.086,.083,.012),(.077,.095,.085,.002),(.108,.097,.082,-.003),(.143,.094,.075,-.008),(.177,.082,.061,-.012),(.205,.056,.040,-.010),(.215,.005,.008,-.010)]
 verts=[];faces=[];weights=[];N=48
 for z,rx,ry,cy in profiles:
  for j in range(N):
   a=2*pi*j/N; x=rx*cos(a);y=cy+ry*sin(a)
   if sin(a)>.4 and .035<z<.155:y+=.008*sin(a)**3
   verts.append(P(x,y,z));weights.append(headw)
 for i in range(len(profiles)-1):
  for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 faces.append(tuple(range(N-1,-1,-1)));faces.append(tuple(range((len(profiles)-1)*N,len(profiles)*N)))
 face=make('Original sculpted face',verts,faces,weights,skin)
 def oval(name,center,rx,ry,rz,mat,w,segments=24,rings=12):
  v=[];f=[];ww=[]
  for i in range(rings+1):
   theta=pi*i/rings
   for j in range(segments):
    a=2*pi*j/segments;v.append(center+Vector((rx*sin(theta)*cos(a),ry*sin(theta)*sin(a),rz*cos(theta))));ww.append(w)
  for i in range(rings):
   for j in range(segments):f.append((i*segments+j,(i+1)*segments+j,(i+1)*segments+(j+1)%segments,i*segments+(j+1)%segments))
  return make(name,v,f,ww,mat)
 # Eye shape (dark upper/outer line + white surface + iris and glint), seated on curved face.
 for side in [-1,1]:
  sx=side
  oval('Ear '+str(sx),P(sx*.093,.001,.068),.020*scale,.026*scale,.034*scale,skin,headw)
  oval('Ear inset '+str(sx),P(sx*.102,.014,.068),.011*scale,.014*scale,.021*scale,skin2,headw)
  oval('Eye rim '+str(sx),P(sx*.045,.080,.096),.038*scale,.011*scale,(.022 if female else .017)*scale,ink,headw)
  oval('Eye whites '+str(sx),P(sx*.045,.087,.095),.032*scale,.009*scale,(.017 if female else .013)*scale,white,headw)
  oval('Iris '+str(sx),P(sx*.043,.096,.095),.014*scale,.006*scale,.015*scale,iris,headw)
  oval('Pupil '+str(sx),P(sx*.043,.101,.095),.006*scale,.0035*scale,.011*scale,ink,headw)
  oval('Eye shine '+str(sx),P(sx*.047-.004,.104,.101),.004*scale,.002*scale,.004*scale,glint,headw,12,8)
  # Brows made from a tapered stroke mesh.
  pts=[P(sx*.015,.091,.128),P(sx*.043,.091,.136),P(sx*.074,.071,.132)]
  for k in range(2):
   a,b=pts[k],pts[k+1];c=(a+b)/2;ob=oval('Brow '+str(sx)+str(k),c,(b-a).length*.57,.004,.005,ink,headw,16,8)
 # Nose ridge, soft tip, lips.
 oval('Nose bridge',P(0,.086,.064),.016*scale,.022*scale,.033*scale,skin,headw)
 oval('Nose tip',P(0,.102,.048),.019*scale,.018*scale,.014*scale,skin,headw)
 oval('Mouth',P(0,.081,.014),.024*scale,.007*scale,.0035*scale,skin2,headw,24,8)
 oval('Lower lip',P(0,.083,.009),.016*scale,.006*scale,.005*scale,skin,headw,20,8)
 # Neck connected to head and upper chest.
 tube('Original neck',[(P(0,0,-.105),.043*scale,.045*scale,{'C_Neck':1}),(P(0,0,-.035),.048*scale,.045*scale,headw)],skin,N=24)
 # Scalp cap shaped to forehead and nape, with a varying hairline.
 v=[];f=[];ww=[];NN=48;RR=14
 for i in range(RR+1):
  u=i/RR
  for j in range(NN):
   a=j*2*pi/NN;front=max(0,sin(a));limit=1.85-.62*front;th=u*limit
   v.append(P(.104*sin(th)*cos(a),-.009+.097*sin(th)*sin(a),.114+.122*cos(th)));ww.append(headw)
 for i in range(RR):
  for j in range(NN):f.append((i*NN+j,(i+1)*NN+j,(i+1)*NN+(j+1)%NN,i*NN+(j+1)%NN))
 make('Original swept scalp',v,f,ww,hairmat)
 def lock(name,points,width,depth,mat,w=headw):
  # Bezier-like tapered sculpted swept hair strand, elliptical cross section.
  vs=[];fs=[];ws=[];K=10
  for i,(pt,fac) in enumerate(points):
   c=P(*pt);t=Vector(points[min(i+1,len(points)-1)][0])-Vector(points[max(0,i-1)][0]);t.normalize()
   axis=t.cross(Vector((0,1,0))).normalized()
   if axis.length<.01:axis=Vector((1,0,0))
   other=t.cross(axis).normalized()
   for j in range(K):
    a=2*pi*j/K;vs.append(c+axis*(width*scale*fac*cos(a))+other*(depth*scale*fac*sin(a)));ws.append(w)
  for i in range(len(points)-1):
   for j in range(K):fs.append((i*K+j,(i+1)*K+j,(i+1)*K+(j+1)%K,i*K+(j+1)%K))
  # Welded-like closed ends.
  fs.append(tuple(range(K-1,-1,-1)));fs.append(tuple(range((len(points)-1)*K,len(points)*K)))
  make(name,vs,fs,ws,mat)
 # Distinct hair silhouettes: swept spiky male / swept fringe and tied female hair.
 for i in range(9):
  x=-.087+i*.021;tip=x+(.021 if not female else .012)
  lock('Sculpted fringe %02d'%i,[((x*.70,-.015,.224),.36),((x,.044,.205),1),((x*1.08,.085,.155),.92),((tip,.090,.112+abs(x)*.32),.045)],.022,.019,hairhi if i%3==0 else hairmat)
 for i in range(7):
  a=pi+i*pi/6;x=.090*cos(a);y=.080*sin(a)
  lock('Layered rear lock %02d'%i,[((x*.35,-.020,.224),.42),((x*.87,y,.188),1),((x,y-.016,.117),.86),((x*.85,y-.018,.025 if female else .060),.03)],.027,.023,hairhi if i%3==0 else hairmat)
 if female:
  oval('Tied hair knot',P(0,-.106,.136),.042*scale,.041*scale,.055*scale,hairmat,headw)
  oval('Hair band',P(0,-.138,.136),.034*scale,.016*scale,.039*scale,black,headw)
  for i in range(5):
   x=(i-2)*.012
   lock('Ponytail strand '+str(i),[((x,-.133,.125),.52),((x*1.6,-.172,.084),1),((x*1.5,-.186,-.031),.8),((x,-.177,-.139),.05)],.025,.024,hairhi if i==2 else hairmat)
 # Gloved hands and anatomical feet; custom geometry, rigged to hands and feet.
 for side in ['L','R']:
  sign=1 if side=='R' else -1
  hand=head(side+'_Hand');foot=head(side+'_Foot');toe=head(side+'_ToeBase')
  oval('Athletic fingerless glove '+side,hand+Vector((sign*.037,.0,0)),.059,.035,.033,black,{side+'_Hand':1})
  for j in range(4):
   oval('Finger '+side+str(j),hand+Vector((sign*.082,-.028+j*.017,0)),.029,.010,.013,skin,{side+'_Hand':1},16,8)
  oval('Thumb '+side,hand+Vector((sign*.028,.039,-.019)),.026,.014,.017,skin,{side+'_Hand':1},16,8)
  oval('Foot protector '+side,(foot+toe)/2+Vector((0,.007,-.040)),.047,.105,.043,black,{side+'_Foot':1})
  oval('Bare toes '+side,toe+Vector((0,.028,-.008)),.045,.044,.020,skin,{side+'_ToeBase':1},20,8)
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
 # Merge each material into one skinned draw call to keep the mobile/PC renderer fast.
 groups={}
 for ob in list(bpy.data.objects):
  if ob.type=='MESH' and ob.data.materials:groups.setdefault(ob.data.materials[0].name,[]).append(ob)
 for name,objs in groups.items():
  if len(objs)<2:continue
  bpy.ops.object.select_all(action='DESELECT')
  for ob in objs:ob.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
 # All geometry is generated above; the only reused content is the CC0 rig.

 bpy.ops.export_scene.gltf(filepath=f'{out}/{file}.glb',export_format='GLB',export_yup=True,export_animations=False,export_apply=False,export_morph=True)
for f in ['fumi','shino']:build(f)
