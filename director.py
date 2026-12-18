"""Blender-specific authoring details. Run after the static glTF export."""
# Procedural floor finish preserves the same units and joint spacing as the realtime surface.
m=mats['stone'];nt=m.node_tree
shader=nt.nodes.get('Principled BSDF')
def new(kind,x,y):
 o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
def link(a,out,b,inp):nt.links.new(a.outputs[out],b.inputs[inp])
uvs=new('TexCoord',-1150,190)
brick=new('TexBrick',-840,190);brick.offset=0
for label,value in [('Color1',col('928e88')),('Color2',col('aca59d')),('Mortar',col('4e5059')),('Scale',1.),('Mortar Size',.0045),('Mortar Smooth',.001),('Brick Width',1.2),('Row Height',1.2)]:brick.inputs[label].default_value=value
link(uvs,'Object',brick,'Vector')
grain=new('TexNoise',-800,-230);grain.inputs['Scale'].default_value=157.;grain.inputs['Detail'].default_value=3.
link(uvs,'Object',grain,'Vector')
mix=new('MixRGB',-365,190);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.31
link(brick,'Color',mix,1);link(grain,'Fac',mix,2);link(mix,'Color',shader,'Base Color')
shader.inputs['Roughness'].default_value=.158;shader.inputs['Metallic'].default_value=.14
shader.inputs['Coat Weight'].default_value=.43;shader.inputs['Coat Roughness'].default_value=.108
bump=new('Bump',-370,-150);bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.0019;bump.invert=True;link(brick,'Fac',bump,'Height');link(bump,'Normal',shader,'Normal')
# Floor-specific light rig, with no dependencies on the browser runtime.
for f in C:
 for o in C[f].objects:
  if o.type=='LIGHT':
   o.data.energy*=.62;o.data.color=(1,.91,.82) if o.location.x<0 else (.84,.94,1)
for s in bpy.data.scenes:
 if s.camera:s.camera.data.lens=20
 s.view_settings.look='AgX - Medium High Contrast'
# Modelled orange case. Its short animation mirrors the realtime luggage prop.
F=1
case_group='35 • tagged case'
block(case_group,0,0,.42,.28,.082,.61,'case')
for j in [-1,1]:
 for i in range(-2,3):block(case_group,i*.069,j*.14,.026,.024,.13,.49,'case')
 for i in [-1,1]:pole(case_group,i*.146,j*.087,.046,.005,.083,'rubber',8)
 block(case_group,.073,j*.157,.068,.016,.528,.109,'milk')
block(case_group,0,0,.19,.04,.68,.05,'black')
verts,faces,colors=G[1,case_group]
me=bpy.data.meshes.new(case_group);me.from_pydata(verts,[],faces);keys=list(dict.fromkeys(colors))
for k in keys:me.materials.append(mats[k])
me.polygons.foreach_set('material_index',[keys.index(k) for k in colors]);me.update()
case=bpy.data.objects.new(case_group,me);C[1].objects.link(case);case.parent=R[1]
bev=case.modifiers.new('Shell bevel','BEVEL');bev.width=.015;bev.segments=2
for frame in range(1,846,8):
 a=.87*sin(frame/24*.49);case.location=(-125+3.77*sin(a),-40-3.77*cos(a),.59);case.rotation_euler.z=a
 case.keyframe_insert(data_path='location',frame=frame);case.keyframe_insert(data_path='rotation_euler',frame=frame)
# Harmonic wave. Two spatial basis shapes keep each sphere rigid.
for label in ['Sky Stage • 808','Suspension wires']:
 ob=next(o for o in C[3].objects if o.get('part')==label)
 base=ob.shape_key_add(name='Basis')
 for axis,fn in enumerate([sin,cos]):
  key=ob.shape_key_add(name='Wave '+str(axis+1));key.slider_min=-1;key.slider_max=1
  for v in key.data:
   x,y,z=v.co
   if label=='Suspension wires' and z>19:continue
   x=round(x/2.37+15.5)*2.37-15.5*2.37
   y=round((-y-36)/1.13+12.5)*1.13-12.5*1.13+36
   v.co.z+=.88*fn(x*.21+y*.18)
  for frame in range(1,853,12):
   key.value=(cos if axis==0 else sin)(.9*(frame-1)/24);key.keyframe_insert(data_path='value',frame=frame)
# Place collection instances apart so only the required room is within camera clip range.
movie=bpy.data.scenes.new('05  |  35s • Camera tour');movie.world=S.world
movie.render.engine='CYCLES';movie.cycles.samples=12;movie.cycles.use_denoising=True;movie.render.fps=24
movie.render.resolution_x=1280;movie.render.resolution_y=720;movie.render.resolution_percentage=100
movie.view_settings.look='AgX - Medium High Contrast';movie.frame_start=1;movie.frame_end=840
for f in C:
 ob=bpy.data.objects.new('Set • '+str(f)+'F',None);movie.collection.objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=C[f];ob.location.x=2100*(f-1)
for line in (D/'tour.js').read_text().splitlines():
 if line.startswith('export const shots='):start=1
 if not line.startswith(' ['):continue
 import ast
 duration,f,label,a,b=ast.literal_eval(line.strip().rstrip(','))
 camdata=bpy.data.cameras.new('Lens • '+label)
 camdata.lens=36/(2*math.tan(math.radians(34))*1280/720);camdata.clip_end=710;camdata.clip_start=.06
 shot=bpy.data.objects.new(label,camdata);movie.collection.objects.link(shot)
 if start==1:movie.camera=shot
 marker=movie.timeline_markers.new(label,frame=start);marker.camera=shot
 for i in range(duration*24):
  t=i/(24*duration);k=.35*t+.65*t*t*(3-2*t)
  x,y,yaw,pitch,h=[u+k*(v-u) for u,v in zip(a,b)]
  shot.location=(x+2100*(f-1),-y,10*(f-1)+h);shot.rotation_euler=(pi/2+pitch,0,-yaw)
  shot.keyframe_insert(data_path='location',frame=start+i);shot.keyframe_insert(data_path='rotation_euler',frame=start+i)
 start+=duration*24
movie.frame_set(1)
