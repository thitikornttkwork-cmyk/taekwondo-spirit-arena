# Original cinematic martial-arts equipment on licensed CC0 VRoid face and humanoid rig.
import bpy, math, os, bmesh, array
from mathutils import Vector
from math import sin, cos, pi
src=os.environ.get('TKD_RIG_SOURCE','/workspace/scratch/51252496142a/haneul-world/assets-source')
out=os.environ.get('TKD_MODEL_OUT','/tmp/tkd-cinematic');os.makedirs(out,exist_ok=True)
def material(name,col,rough=.65,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def build(file):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{src}/{file}.glb')
 arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.name='EliteAthleteRig'
 female=file=='shino';bones=arm.data.bones
 def H(name):return arm.matrix_world@bones['J_Bip_'+name].head_local
 hip=H('C_Hips');head=H('C_Head');neck=H('C_Neck');sh=H('R_UpperArm');wr=H('R_Hand'); mid=H('C_Chest').z
 # Preserve detailed original face and skin at wrists/neck only. Hair replaced by fitted helmet + sculpted swept fringe.
 body=next(o for o in bpy.data.objects if o.name=='Body')
 bm=bmesh.new();bm.from_mesh(body.data);kill=[]
 for f in bm.faces:
  mat=body.data.materials[f.material_index].name;c=sum((body.matrix_world@v.co for v in f.verts),Vector())/len(f.verts)
  if 'SKIN' not in mat or not (abs(c.x)>abs(wr.x)-.018 or c.z>neck.z-.025):kill.append(f)
 bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(body.data);bm.free();body.data.update()
 for o in list(bpy.data.objects):
  if o.type=='MESH' and (o.name.startswith('Hair') or o.name.startswith('Icosphere')):bpy.data.objects.remove(o,do_unlink=True)
 # Retain face color textures; cap resolution and discard expression targets except blinking.
 for ob in [o for o in bpy.data.objects if o.type=='MESH']:
  if ob.data.shape_keys:
   for k in list(ob.data.shape_keys.key_blocks)[1:][::-1]:
    if 'blink' not in k.name.lower():ob.shape_key_remove(k)
 for image in bpy.data.images:
  if image.size[0]>768 or image.size[1]>768:
   factor=768/max(image.size);image.scale(max(1,round(image.size[0]*factor)),max(1,round(image.size[1]*factor)))
   try:image.pack()
   except:pass
 cloth=material('DOBOK_FABRIC',(.78,.81,.85),.86);seam=material('DOBOK_SEAM',(.16,.20,.28));black=material('BLACK_BELT',(.015,.021,.033))
 guard=material('HOGU_COLOR',(.025,.19,.58),.35,.08);dark=material('HOGU_SHELL',(.035,.052,.079),.43,.13)
 rim=material('HOGU_RIM',(.19,.26,.34),.42,.12);bright=material('HOGU_EDGE',(.60,.69,.81),.34,.15)
 gold=material('DAN_STITCH',(.67,.37,.095),.38,.08);hair=material('ELITE_HAIR',(.020,.023,.036) if not female else (.064,.028,.040))
 judo=material('JUDO_LAPEL',(.68,.72,.79),.80); ninja=material('NINJA_WRAP',(.09,.12,.17),.78);bare=material('JUDO_FOOT',(.64,.39,.27) if not female else (.82,.52,.39),.8);spirit=material('SPIRIT_STRIP',(.20,.52,.80),.44,.12)
 skin=material('ELITE_SKIN',(.64,.39,.27) if not female else (.82,.52,.39))
 def textile(mat, size=128):
  image=bpy.data.images.new(mat.name+'_weave',width=size,height=size,alpha=False)
  pixels=array.array('f')
  for y in range(size):
   for x in range(size):
    thread=.93+.027*cos(x*pi/2)+.027*cos(y*pi/2)+.013*sin((x+y)*pi/4)
    pixels.extend((thread,thread,thread*.997,1.0))
  image.pixels.foreach_set(pixels);image.pack()
  nodes=mat.node_tree.nodes;links=mat.node_tree.links
  p=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexImage');tex.image=image;links.new(tex.outputs['Color'],p.inputs['Base Color'])
 for mat in [cloth,judo,ninja]:textile(mat)
 def W(k):return {k:1}
 def blend(a,b,t):return {a:1-t,b:t}
 def make(name,v,f,w,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
  if mat in (cloth,judo,ninja):
   uv=me.uv_layers.new(name='Fabric UV')
   for poly in me.polygons:
    for li in poly.loop_indices:
     co=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((co.x+co.y*.7)*8,co.z*8+co.y*.4)
  groups={}
  for i,d in enumerate(w):
   for k,n in d.items():
    if n<.001:continue
    if k not in groups:groups[k]=o.vertex_groups.new(name='J_Bip_'+k)
    groups[k].add([i],n,'REPLACE')
  mod=o.modifiers.new('Skin','ARMATURE');mod.object=arm;o.parent=arm
  for p in me.polygons:p.use_smooth=True
  return o
 def tube(name,rings,mat,axes='z',N=28,fold=.0):
  vs=[];fs=[];ws=[]
  for i,(c,rx,ry,w) in enumerate(rings):
   for j in range(N):
    a=j*2*pi/N
    r=1+fold*(sin(3*a+i*.73)+.50*sin(7*a-i*.8)+.25*cos(11*a+i))
    v=Vector((rx*cos(a),ry*sin(a),0)) if axes=='z' else Vector((0,rx*cos(a),ry*sin(a)))
    vs.append(c+v*r);ws.append(w)
  for i in range(len(rings)-1):
   for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
  fs.extend([tuple(range(N-1,-1,-1)),tuple((len(rings)-1)*N+j for j in range(N))])
  if axes=='x' and rings[-1][0].x<rings[0][0].x or axes=='z' and rings[-1][0].z<rings[0][0].z:fs=[tuple(reversed(f)) for f in fs]
  return make(name,vs,fs,ws,mat)
 def ell(name,c,rx,ry,rz,mat,w,N=20,M=12):
  v=[];f=[];ws=[]
  for i in range(M+1):
   t=pi*i/M
   for j in range(N):
    a=2*pi*j/N;v.append(c+Vector((rx*sin(t)*cos(a),ry*sin(t)*sin(a),rz*cos(t))));ws.append(w)
  for i in range(M):
   for j in range(N):f.append((i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N))
  return make(name,v,f,ws,mat)
 def ribbon(name,points,width,mat,w):
  vs=[];fs=[];ws=[]
  for i,p in enumerate(points):
   d=points[min(i+1,len(points)-1)]-points[max(0,i-1)];d.normalize();off=Vector((d.z,0,-d.x))*width
   vs.extend([p+off,p-off]);ws.extend([w,w])
   if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
  o=make(name,vs,fs,ws,mat)
  return o
 # Fitted, tapered dobok with athletic shoulder and waist shapes.
 z=hip.z;S=sh.z;Z=neck.z;waist=z+.055;width=abs(sh.x)+(.041 if female else .051);depth=.090 if female else .105
 def ring(h,x,y,w):return(Vector((0,.012,h)),x,y,w)
 tube('Fitted dobok jacket',[ring(z-.10,width*.77,depth*1.05,W('C_Hips')),ring(z-.045,width*.74,depth*1.02,W('C_Hips')),ring(waist,width*.68,depth,blend('C_Hips','C_Spine',.5)),ring(mid-.035,width*.82,depth*1.03,W('C_Spine')),ring(mid+.025,width*.99,depth*1.12,W('C_Chest')),ring(S-.015,width*1.05,depth*1.02,W('C_UpperChest')),ring(S+.018,width*.87,depth*.92,W('C_UpperChest')),ring(Z+.001,.053,.060,W('C_UpperChest'))],cloth,fold=.046)
 tube('Waist and hips',[ring(z-.16,width*.76,depth*1.0,W('C_Hips')),ring(z-.065,width*.86,depth*1.05,W('C_Hips')),ring(z+.02,width*.72,depth*.96,W('C_Hips'))],cloth,fold=.038)
 for side in ['L','R']:
  sig=1 if side=='R' else -1
  a,b,c=H(side+'_UpperLeg'),H(side+'_LowerLeg'),H(side+'_Foot')
  u=side+'_UpperLeg';l=side+'_LowerLeg'
  rings=[]
  for t,fac in [(0,1.08),(.12,1.10),(.28,1.04),(.49,.93),(.68,.81),(.88,.78),(1,.77),(1.11,.74),(1.26,.86),(1.45,.84),(1.66,.69),(1.84,.61),(1.985,.58)]:
   p=a.lerp(b,min(t,1)) if t<=1 else b.lerp(c,t-1)
   r=(.084 if female else .093)*fac;w=blend(u,l,max(0,min(1,(t-.8)/.36)))
   if t<.2:w=blend('C_Hips',u,.55+t*2)
   rings.append((p+Vector((0,.008,0)),r,r*.99,w))
  tube('Tailored dobok trouser '+side,rings,cloth,fold=.066)
  # shin shell, thin fitted padding with colored trim.
  p0=b.lerp(c,.22);p1=b.lerp(c,.78);p2=b.lerp(c,.83)
  r=.065 if female else .076
  tube('Shin protector '+side,[(p0,r*.92,r*.90,W(l)),(b.lerp(c,.36),r*1.06,r,W(l)),(p1,r*.80,r*.78,W(l)),(p2,r*.78,r*.76,W(l))],dark,N=24)
  for t in [.23,.75]:
   p=b.lerp(c,t);tube('Shin binding '+side+str(t),[(p+Vector((0,0,.008)),r*1.01,r*.98,W(l)),(p-Vector((0,0,.008)),r*1.01,r*.98,W(l))],guard,N=20)
  # feet use a sculpted low-profile instep/sole, not balls.
  foot=H(side+'_Foot');toe=H(side+'_ToeBase');center=(foot+toe)/2+Vector((0,.012,-.040))
  ell('Instep guard '+side,center,.052 if female else .060,.111,.039,dark,W(side+'_Foot'),24,10)
  ell('Toe grip '+side,toe+Vector((0,.029,-.007)),.044,.043,.021,skin,W(side+'_ToeBase'),20,8)
  # Anatomical joined ankle collar, heel, instep and toe box, with smooth skinned topology.
  for skinmat,tag in [(bare,'Judo'),(dark,'Sport')]:
   ar=.040 if female else .046
   tube(tag+' ankle '+side,[(foot+Vector((0,0,.044)),ar*.97,ar*.93,blend(l,side+'_Foot',.28)),(foot+Vector((0,0,.011)),ar*.96,ar*.94,blend(l,side+'_Foot',.65)),(foot+Vector((0,0,-.034)),ar,ar*1.03,W(side+'_Foot'))],skinmat,N=24)
  forward=toe-foot;forward.z=0;forward.normalize();lateral=Vector((-forward.y,forward.x,0))
  vs=[];ws=[];faces=[];N=24
  # Rounded heel, broad ball, taper at toe. Sole stays low with a sculpted rising instep.
  for ti,(along,wid,height) in enumerate([(-.052,.022,.025),(-.037,.042,.045),(-.006,.048,.055),(.035,.050,.047),(.075,.056,.031),(.110,.051,.024),(.132,.031,.019),(.142,.012,.012)]):
   for j in range(N):
    ang=2*pi*j/N;v=foot+forward*along+lateral*(cos(ang)*wid*(.91 if female else 1))
    v.z=foot.z-.057+max(-.014,sin(ang)*height)
    vs.append(v);ws.append(blend(side+'_Foot',side+'_ToeBase',max(0,min(1,(along-.065)/.075))))
  for i in range(7):
   for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
  faces.extend([tuple(range(N-1,-1,-1)),tuple(7*N+j for j in range(N))])
  make('Judo shaped foot '+side,vs,faces,ws,bare)
  ell('Instep color crest '+side,center+Vector((0,.015,.028)),.040,.066,.014,guard,W(side+'_Foot'),18,8)
  a,b,c=H(side+'_UpperArm'),H(side+'_LowerArm'),H(side+'_Hand');u=side+'_UpperArm';l=side+'_LowerArm'
  rings=[]
  for t,fac in [(0,1.12),(.12,1.05),(.35,.98),(.62,.89),(.84,.79),(1,.76),(1.20,.76),(1.40,.70),(1.58,.62),(1.72,.59),(1.84,.57)]:
   p=a.lerp(b,min(t,1)) if t<=1 else b.lerp(c,t-1)
   r=(.060 if female else .069)*fac;w=blend(u,l,max(0,min(1,(t-.78)/.38)))
   if t<.14:w=blend('C_UpperChest',u,.66+t*2)
   rings.append((p,r,r*.98,w))
  tube('Fitted sleeve '+side,rings,cloth,'x',fold=.052)
  r=.049 if female else .058
  tube('Forearm pad '+side,[(b.lerp(c,.28),r*1.12,r*1.10,W(l)),(b.lerp(c,.43),r*1.2,r*1.1,W(l)),(b.lerp(c,.82),r*.91,r*.87,W(l)),(b.lerp(c,.89),r*.87,r*.86,W(l))],dark,'x',24)
  tube('Forearm trim '+side,[(b.lerp(c,.81),r*1.02,r*.99,W(l)),(b.lerp(c,.87),r*1.02,r*.99,W(l))],guard,'x',22)
  hand=H(side+'_Hand')
  ell('Fingerless knuckle glove '+side,hand+Vector((sig*.038,-.005,.006)),.057,.038,.025,dark,W(side+'_Hand'),20,10)
  ell('Knuckle shield '+side,hand+Vector((sig*.053,-.014,.018)),.039,.028,.014,guard,W(side+'_Hand'),20,8)
 # Hogu: contoured shell, contrasting segmented plates, pronounced reinforced edges.
 lower=waist+.049;upper=S-.048
 chestw=width*.94;chestd=depth*1.18
 tube('Hogu dark core',[ring(lower,chestw*.79,chestd*.95,W('C_Spine')),ring(lower+.025,chestw*.88,chestd,W('C_Spine')),ring(mid-.025,chestw*1.01,chestd*1.13,W('C_Chest')),ring(mid+.035,chestw*1.04,chestd*1.14,W('C_Chest')),ring(upper,chestw*.94,chestd*1.04,W('C_UpperChest'))],dark,N=44)
 # Curved plates wrap front and back, fitted to core with separated segments.
 def plate(name,z0,z1,x0,x1,front,mat,weight,depth_offset=0):
  v=[];f=[];w=[];N=22;M=4
  for i in range(M+1):
   t=i/M;zz=z0+(z1-z0)*t
   for j in range(N+1):
    u=j/N;xx=x0+(x1-x0)*u;norm=xx/chestw
    yy=(chestd*1.15*math.sqrt(max(.10,1-norm*norm)) + .012+depth_offset)*(1 if front else -1)+.012
    # subtle cushion bulge
    yy+=(1 if front else -1)*.010*sin(pi*u)*sin(pi*t)
    v.append(Vector((xx,yy,zz)));w.append(weight)
  for i in range(M):
   for j in range(N):
    k=i*(N+1)+j;f.append((k,k+N+1,k+N+2,k+1) if front else (k,k+1,k+N+2,k+N+1))
  ob=make(name,v,f,w,mat);return ob
 # Smooth sculpted chest shield rather than horizontal ribbing.
 for front in [True,False]:
  length=upper-lower
  wid=chestw*.88
  plate('Upper contoured shield '+str(front),lower+length*.36,upper-.004,-wid,wid,front,guard,W('C_Chest'),.002)
  plate('Lower contoured shield '+str(front),lower+.005,lower+length*.355,-wid*.90,wid*.90,front,guard,W('C_Spine'),.002)
  # Thin diagonal inlays trace the body rather than stacking bright bands.
  sign=1 if front else -1
  for sig in [-1,1]:
   points=[]
   for i in range(9):
    t=i/8;xx=sig*(.04+wid*.70*t);zz=lower+length*(.47+.32*t)
    yy=sign*(chestd*1.15*math.sqrt(max(.1,1-(xx/chestw)**2))+.028)+.012
    points.append(Vector((xx,yy,zz)))
   ribbon('Diagonal shield piping '+str(front)+str(sig),points,.005,rim,W('C_Chest'))
   x=sig*chestw*.94
   ribbon('Shoulder harness '+str(front)+str(sig),[Vector((x, (.09 if front else -.09),upper-.007)),Vector((x*.75,(.055 if front else -.055),S+.018)),Vector((x*.64,(.035 if front else -.035),S+.024))],.018,dark,W('C_UpperChest'))
 for side in ['L','R']:
  a=H(side+'_UpperArm');b=H(side+'_LowerArm');sig=1 if side=='R' else -1
  # Minimal, localized spirit chip attached to the shoulder, blended with sleeve.
  point=a.lerp(b,.13)
  ell('Shoulder fabric badge '+side,point+Vector((0,.035,.041)),.034,.020,.009,dark,W(side+'_UpperArm'),20,8)
  ell('Shoulder spirit inlay '+side,point+Vector((0,.041,.048)),.022,.011,.006,spirit,W(side+'_UpperArm'),20,8)
 # Discipline-specific visual pieces, hidden when an unrelated style is selected.
 for sig in [-1,1]:
  ribbon('Judo overlapping lapel '+str(sig),[Vector((sig*.049,depth*.9,Z-.004)),Vector((sig*.077,depth*1.17,S-.060)),Vector((-.026*sig,depth*1.19,mid-.035)),Vector((-.062*sig,depth*1.08,waist+.017))],.025,judo,W('C_Chest'))
  # Forearm wrap is geometry, not a flat overlay.
  a,b,c=H(('R' if sig==1 else 'L')+'_UpperArm'),H(('R' if sig==1 else 'L')+'_LowerArm'),H(('R' if sig==1 else 'L')+'_Hand')
  l=('R' if sig==1 else 'L')+'_LowerArm';rad=.045 if female else .052
  for tt in [.46,.54,.62,.70,.78]:
   pp=b.lerp(c,tt);tube('Ninja wrist wrap '+str(sig)+str(tt),[(pp-Vector((sig*.010,0,0)),rad,rad,W(l)),(pp+Vector((sig*.010,0,0)),rad*.97,rad*.97,W(l))],ninja,'x',N=20)
 ribbon('Ninja diagonal sash',[Vector((-.13,depth*1.13,S-.045)),Vector((-.045,depth*1.22,mid+.025)),Vector((.075,depth*1.09,waist+.018))],.021,ninja,W('C_Chest'))
 # V collar and black belt, raised gold dan stripes.
 for sig in [-1,1]:
  ribbon('V collar '+str(sig),[Vector((sig*.046,.066,Z+.001)),Vector((sig*.078,depth*.90,S+.004)),Vector((0,depth*1.14,mid+.056))],.018,black,W('C_UpperChest'))
 beltz=waist-.006
 tube('Black belt',[ring(beltz-.022,width*.76,depth*1.15,W('C_Hips')),ring(beltz+.027,width*.76,depth*1.15,W('C_Hips'))],black,N=32)
 ell('Belt knot',Vector((0,depth*1.20,beltz)),.052,.027,.035,black,W('C_Hips'),20,10)
 for sig in [-1,1]:
  path=[Vector((sig*.02,depth*1.18,beltz)),Vector((sig*.047,depth*1.22,beltz-.09)),Vector((sig*.068,depth*1.13,beltz-.19))]
  ribbon('Belt tail '+str(sig),path,.019,black,W('C_Hips'))
  for i in range(2):
   y=path[-1].y+.002;zz=path[-1].z+.018+i*.013
   ribbon('Dan stitch '+str(sig)+str(i),[Vector((sig*.05,y,zz)),Vector((sig*.085,y,zz))],.003,gold,W('C_Hips'))
 # Helmet crown: sculpted open face with peak, contoured ear pads and vents.
 # Head bone is below forehead; measured raw face has 0.235m height.
 hx,hy,hz=head;hr=.106;hd=.108;center=Vector((hx,hy-.008,hz+.103))
 v=[];f=[];w=[];N=64;M=22
 for i in range(M+1):
  u=i/M
  for j in range(N):
   angle=2*pi*j/N;fr=max(0,sin(angle));limit=(2.15 if female else 1.94)-1.08*fr**1.7
   t=.018+(limit-.018)*u
   shape=1+.035*cos(angle*7)+.025*sin(angle*13)
   v.append(center+Vector((hr*sin(t)*cos(angle)*shape,hd*sin(t)*sin(angle)*shape,.137*cos(t))));w.append(W('C_Head'))
 for i in range(M):
  for j in range(N):f.append((i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N))
 make('Sculpted anime hair cap',v,f,w,hair)
 hairaccent=material('ELITE_HAIR_HIGHLIGHT',(.046,.058,.088) if not female else (.11,.040,.057),.66)
 # Swept, asymmetric layered locks shaped as tapered elliptical sections.
 def lock(name,pts,widths,mat):
  vv=[];ff=[];ww=[];K=16
  for k,(px,py,pz) in enumerate(pts):
   w0,d0=widths[k]
   for j in range(K):
    angle=2*pi*j/K;vv.append(Vector((hx+px+w0*cos(angle),hy+py+d0*sin(angle),hz+pz)));ww.append(W('C_Head'))
  for k in range(len(pts)-1):
   for j in range(K):ff.append((k*K+j,(k+1)*K+j,(k+1)*K+(j+1)%K,k*K+(j+1)%K))
  make(name,vv,ff,ww,mat)
 for i in range(11):
  x=-.094+i*.0188
  lift=.007*sin(i*.85);sweep=.035 if not female else -.036
  lock('Layered swept fringe '+str(i),[(x*.56,-.018,.229+lift),(x*.93+sweep*.18,.065,.205+lift),(x+sweep*.55,.104,.161+lift),(x+sweep,.108,.117+abs(x)*.22+lift)],[(.013,.010),(.020,.023),(.014,.014),(.001,.001)],hairaccent if i in [1,5] else hair)
 for i in range(11):
  angle=i*2*pi/11
  x=.055*cos(angle);y=.054*sin(angle)
  lock('Crown swept lock '+str(i),[(x,y,.23), (x*.87+.012,y*.9,.246+.008*sin(i)),(x*.30+.034,y*.25-.023,.252+.008*sin(i)),(.048+x*.12,-.056+y*.15,.225)],[(.021,.025),(.023,.021),(.015,.015),(.001,.001)],hairaccent if i in [2,7] else hair)
 for sig in [-1,1]:
  for i in range(3):
   lock('Sideburn '+str(sig)+str(i),[(sig*(.079+i*.005),-.010,.191),(sig*.105,.019-i*.018,.119),(sig*.100,.034-i*.018,.035+(i*.016))],[(.017,.025),(.014,.017),(.001,.001)],hair)
 if female:
  # Long tapered tied locks, coherent shape with distinct silhouette.
  ell('Hair tie',Vector((hx,hy-.115,hz+.112)),.037,.031,.023,black,W('C_Head'),20,10)
  for i in range(5):
   x=(i-2)*.012
   lock('Flowing ponytail '+str(i),[(x,-.116,.13),(x*1.3,-.157,.085),(x*1.5,-.166,.015),(x*1.1,-.145,-.078),(x*.4,-.112,-.15)],[(.020,.018),(.025,.024),(.028,.025),(.018,.018),(.001,.001)],hairaccent if i==1 else hair)
 # merge generated meshes by mat to keep draw calls low, recalc winding and normals.
 groups={}
 for ob in list(bpy.data.objects):
  if ob.type=='MESH' and ob.data.materials and (ob.name not in ('Body','Face')):groups.setdefault(ob.data.materials[0].name,[]).append(ob)
 for name,objs in groups.items():
  bpy.ops.object.select_all(action='DESELECT')
  for ob in objs:ob.select_set(True)
  bpy.context.view_layer.objects.active=objs[0]
  if len(objs)>1:bpy.ops.object.join()
  o=bpy.context.object;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.update()
  if len(o.data.polygons)>900 and name not in ('HOGU_COLOR','HOGU_SHELL','HOGU_EDGE'):
   bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
   d=o.modifiers.new('Mobile topology reduction','DECIMATE');d.ratio=.78 if name in ('DOBOK_FABRIC','ELITE_HAIR','ELITE_HAIR_HIGHLIGHT') else .60
   bpy.ops.object.modifier_move_up(modifier=d.name)
   bpy.ops.object.modifier_apply(modifier=d.name)
 # Delete unused texture data to avoid exporting original clothing.
 bpy.ops.export_scene.gltf(filepath=f'{out}/{file}.glb',export_format='GLB',export_yup=True,export_animations=False,export_morph=True,export_image_quality=76)
for file in ['fumi','shino']:build(file)
