"""GateMate T2 • interior walk-through. Run using Blender --background --factory-startup --python build.py."""
import bpy, os, sys, json, math
from collections import defaultdict
from pathlib import Path
from math import pi,cos,sin,atan2,hypot
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,os.getenv("T2_LIB",str(D.parents[2]/'tmp/t2build/lib')))
import shapely as sh
from shapely import LineString,Point,Polygon,box,union_all
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name="01 | T2 - Assembly"
S.unit_settings.system='METRIC'
import random
random.seed(23)
A=D/'assets'
nodes=json.loads((A/'reference.json').read_text())['nodes']
uv=json.loads((A/'uv.json').read_text())
palette=dict(stone='bdb5a7',granite='505865',milk='e7e6e2',porcelain='fbf9f3',roof='babec4',alum='b1b9c6',steel='788395',chrome='bccbda',rubber='202736',frame='454f5b',black='101320',wood='ac7c50',oak='c8956c',walnut='573634',screen='ffffff',glass='6193b8',cyan='26bffc',aqua='56ebe1',blue='125398',royal='183660',gold='f6b545',rose='ff806c',violet='998bff',lamp='fff3d7',light='def5ff',maroon='922535',green='3d7842',pine='194634',sage='689c56',case='c88b38',suede='464952')
glow=['lamp','light','cyan','aqua','rose','violet','gold']
def col(h):return tuple(((int(h[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4))+(1,)
mats={}
for key,h in palette.items():
 m=bpy.data.materials.new(key);m.diffuse_color=col(h);m.roughness=.68;m.use_nodes=True
 shader=m.node_tree.nodes.get('Principled BSDF')
 shader.inputs['Base Color'].default_value=col(h);shader.inputs['Roughness'].default_value=.68
 if key in ('steel','chrome','alum','frame'):
  shader.inputs['Metallic'].default_value=.68;shader.inputs['Roughness'].default_value=.28
 if key=='stone':shader.inputs['Roughness'].default_value=.19
 if key in glow:
  shader.inputs['Emission Color'].default_value=col(h);shader.inputs['Emission Strength'].default_value=4
 if key=='glass':
  shader.inputs['Alpha'].default_value=.28;m.diffuse_color=col(h)[:3]+(.28,);m.surface_render_method='DITHERED'
 if key=='screen':
  tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(A/'displays.png'));tex.image.pack()
  for inp in ('Base Color','Emission Color'):m.node_tree.links.new(tex.outputs['Color'],shader.inputs[inp])
  shader.inputs['Emission Strength'].default_value=1.15
 mats[key]=m
# x east, y south. All geometry in local floor coordinates.
STEP=10
C={};R={};G=defaultdict(lambda:[[],[],[]])
for f in range(1,5):
 c=C[f]=bpy.data.collections.new(f'F{f} | '+['Arrivals','Connections','Departures','Mezzanine'][f-1]);S.collection.children.link(c)
 r=R[f]=bpy.data.objects.new(f'F{f}',None);c.objects.link(r);r.location.z=(f-1)*STEP;r['floor']=f;r['map_version']='t2-walk-study-2'
def add(n,vs,fs,k):
 v,t,a=G[F,n];i=len(v);v.extend(vs);t.extend(tuple(j+i for j in face) for face in fs);a.extend([k]*len(fs))
def block(n,x,y,w,d,z,h,k,ang=0):
 co,si=cos(ang),sin(ang)
 xy=[(x+u*co-b*si,-y-u*si-b*co) for u,b in [(-w/2,-d/2),(-w/2,d/2),(w/2,d/2),(w/2,-d/2)]]
 add(n,[(p,q,Z) for Z in (z,z+h) for p,q in xy],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def bar(n,a,b,d,z,h,k):
 x,y=a;u,v=b;block(n,(x+u)/2,(y+v)/2,hypot(u-x,v-y),d,z,h,k,atan2(v-y,u-x))
def pole(n,x,y,r,z,h,k,N=10):
 vs=[(x+r*cos(i*2*pi/N),-y+r*sin(i*2*pi/N),j) for j in (z,z+h) for i in range(N)]
 add(n,vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],k)
def solid(n,p,z,h,k):
 if p.is_empty:return
 if p.geom_type!='Polygon':
  for s in p.geoms:solid(n,s,z,h,k)
  return
 p=sh.orient_polygons(p,exterior_cw=True);vs=[];fs=[];lookup={}
 def idx(pt,Z):
  key=(pt[0],-pt[1],Z)
  if key not in lookup:lookup[key]=len(vs);vs.append(key)
  return lookup[key]
 for tri in sh.constrained_delaunay_triangles(p).geoms:
  pts=list(sh.orient_polygons(tri,exterior_cw=True).exterior.coords)[:3]
  fs.extend([tuple(idx(pt,z+h) for pt in pts),tuple(idx(pt,z) for pt in reversed(pts))])
 for ring in [p.exterior,*p.interiors]:
  for a,b in zip(ring.coords,ring.coords[1:]):fs.append((idx(a,z),idx(b,z),idx(b,z+h),idx(a,z+h)))
 add(n,vs,fs,k)
def hall(x1,y1,x2,y2):return box(x1,y1,x2,y2)
def path(points,w):return LineString(points).buffer(w/2,cap_style=2,join_style=2)
def side(a):
 return box(a*300-16,-140,a*300+16,566)
def arm(a,i):
 y={4:505,5:159}[i]
 return union_all([path([(a*300,y),(a*536,y)],54),Polygon([(a*300,y-68),(a*360,y-27),(a*360,y+27),(a*300,y+68)])])
def upper(a):return path([(a*294,-127),(a*397,-303),(a*531,-303)],59)
def west(a):return box(a*270-46,-153,a*270+46,76)
def north():return box(-306,-157,306,-119)
def end(a):return box(min(305*a,536*a),-330,max(305*a,536*a),-275).intersection(upper(a).buffer(0))
shapes={
1:[box(-248,-18,248,126),box(-226,120,226,164),box(-81,160,81,182)],
2:[north(),box(-14,-140,14,64),box(-285,-28,285,-7),box(-98,56,98,83),box(-25,-7,25,64)],
3:[box(-316,-155,316,71),box(-238,68,238,167),side(1),arm(1,4),arm(1,5),upper(1),box(-316,48,-279,171)],
4:[north(),box(-310,-140,-275,13),box(250,-141,310,60),box(-288,-32,284,18),path([(291,-125),(342,-212)],47)]}
for a in [-1,1]:
 shapes[2].extend([west(a),side(a),arm(a,4),arm(a,5),upper(a)])
 shapes[1].extend([upper(a),arm(a,4),arm(a,5),box(min(299*a,316*a),-145,max(299*a,316*a),565)])
for x in [-58,58]:shapes[2].append(box(x-6,80,x+6,145))
shapes[2].append(box(-105,145,105,164))
floors={i:union_all(polys).buffer(2,quad_segs=2).buffer(-2,quad_segs=2).simplify(.08) for i,polys in shapes.items()}
# Each floor has its own local origin and editable components.
bounds=defaultdict(list);spots=[];maps={};panels=defaultdict(list);disks=[]
def hit(x,y,w,d,a=0):
 bounds[F].append([round(v,3) for v in (x,y,w,d,a)])
def poi(t,name,x,y,face=0,**args):
 spots.append(dict(f=F,t=t,n=name,x=round(x,3),y=round(y,3),a=round(face,4),**args))
def pos(x,y,a,u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
def plate(n,key,x,y,z,w,h,a=0,tilt=0):
 # Front along local south, graphic bottom left to top right
 pts=[]
 for u,t in [(-1,-1),(1,-1),(1,1),(-1,1)]:
  X,Y=pos(x,y,a,u*w/2,-t*h/2*sin(tilt));pts.append((X,-Y,z+t*h/2*cos(tilt)))
 add('Illuminated signs',pts,[(0,1,2,3)],'screen');panels[F].append(key)
def sign(k,x,y,z,w,h,a=0,back=False,hang=0):
 n='Suspended signage'
 block(n,x,y,w+.09,.18,z-h/2-.045,h+.09,'black',a)
 plate(n,k,*pos(x,y,a,0,.093),z,w,h,a)
 if back:plate(n,k,*pos(x,y,a,0,-.093),z,w,h,a+pi)
 if hang>z+h/2:
  for j in [-1,1]:pole(n,*pos(x,y,a,j*w*.36,0),.026,z+h/2,hang-z-h/2,'frame',6)
def rod(n,a,b,r,k,N=8):
 p,q=(Vector((u,-v,z)) for u,v,z in [a,b]);axis=(q-p).normalized()
 e=axis.orthogonal().normalized()*r;d=axis.cross(e)
 vs=[tuple(t+e*cos(2*pi*i/N)+d*sin(2*pi*i/N)) for t in (p,q) for i in range(N)]
 add(n,vs,[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,N*2))],k)
def prism(n,pts,y0,y1,k):
 m=len(pts)
 add(n,[(x,-y,z) for y in [y0,y1] for x,z in pts],[tuple(reversed(range(m))),tuple(range(m,2*m))]+[(j,(j+1)%m,(j+1)%m+m,j+m) for j in range(m)],k)
def orb(n,x,y,z,r,k):
 vs=[(x+r*cos(v)*cos(i*pi/4),-y+r*cos(v)*sin(i*pi/4),z+r*sin(v)) for v in [-1.12,-.47,.47,1.12] for i in range(8)]
 add(n,vs,[(j,j//8*8+(j+1)%8,j//8*8+(j+1)%8+8,j+8) for j in range(24)]+[tuple(reversed(range(8))),tuple(range(24,32))],k)
def plant(x,y,r=.57):
 n='Indoor gardens';hit(x,y,r*1.9,r*1.9)
 pole(n,x,y,r,0,.56,'milk',16);pole(n,x,y,r+.026,.54,.055,'chrome',16);pole(n,x,y,r-.04,.59,.03,'walnut',16)
 for i in range(22):
  a=i*2.4;h=random.uniform(.35,1.15);b=random.uniform(.17,.77);w=random.uniform(.045,.155)
  pts=[(0,0,.6),(b*.43,w,.65+h*.67),(b*.57,0,.7+h*.68),(b*.43,-w,.65+h*.67),(b,0,.55+h)]
  add(n,[(X,-Y,z) for u,v,z in pts for X,Y in [pos(x,y,a,u,v)]],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],random.choice(['green','pine','sage']))
def column(x,y,h,r=.62):
 n='Structural columns';hit(x,y,r*1.94,r*1.94)
 pole(n,x,y,r,0,h,'milk',24);pole(n,x,y,r+.03,0,.61,'steel',20);pole(n,x,y,r+.042,.6,.031,'chrome',20)
 for z in range(4,int(h),4):pole(n,x,y,r+.006,z,.024,'alum',20)
def seat(x,y,a=0,count=5):
 n='Waiting seats';w=count*.63;hit(x,y,w,.73,a)
 def b(u,v,w,d,z,h,k):block(n,*pos(x,y,a,u,v),w,d,z,h,k,a)
 for j in [-1,1]:
  b(j*(w/2-.31),0,.12,.62,.02,.05,'chrome');b(j*(w/2-.31),0,.09,.09,0,.41,'steel')
 b(0,0,w,.12,.295,.078,'steel')
 for i in range(count):
  u=(i-(count-1)/2)*.63;k='suede' if i%5 else 'maroon'
  b(u,.04,.59,.5,.37,.095,k);b(u,-.245,.59,.074,.438,.51,k)
  b(u-.308,0,.033,.051,.38,.23,'chrome');b(u-.308,.02,.037,.445,.606,.035,'chrome')
 poi('seat','候机座椅',x,y,a)
def board(x,y,a=0):
 n='Flight information';hit(x,y,5,.61,a)
 block(n,x,y,5,.46,0,3.61,'frame',a)
 block(n,x,y,5.15,.62,0,.16,'steel',a)
 for t in [a,a+pi]:
  plate(n,'fids',*pos(x,y,t,0,.235),2.08,4.83,2.72,t)
  poi('board','航班显示屏',*pos(x,y,t,0,.25),t)
def lift(x,y,name,to):
 n='Passenger lift';hit(x,y,5,3)
 block(n,x,y,5,3,0,5,'granite');block(n,x,y+1.52,3.1,.15,0,3.4,'black')
 for i in [-1,1]:
  block(n,x+i*.704,y+1.626,1.39,.08,0,2.99,'alum')
  block(n,x+i*1.55,y+1.64,.04,.08,.08,3.35,'lamp')
 sign('lift'+str(F),x,y+1.69,3.97,1.65,.825)
 block(n,x+1.89,y+1.56,.21,.08,1,.68,'steel');pole(n,x+1.9,y+1.62,.048,1.25,.11,'cyan')
 poi('lift',name,x,y+1.69,to=to)
def shop(x,y,k='coffee',a=0):
 n='Retail galleries';hit(x,y,15,7,a)
 def b(u,v,w,d,z,h,c):block(n,*pos(x,y,a,u,v),w,d,z,h,c,a)
 b(0,-3,15,1,0,5.5,'walnut')
 b(0,0,15,7,4.35,1.16,'walnut');b(0,0,15.2,7.2,4.31,.05,'oak');b(0,3.57,15,.11,4.29,.06,'lamp')
 for j in [-1,1]:
  b(7.26*j,0,.5,7,0,4.35,'wood');b(j*6,3.45,2.22,.08,0,4.3,'glass')
  for i in range(6):b(j*(5.29+i*.31),3.55,.11,.15,.01,4.3,'wood')
  for i in range(5):b(j*3.5,-2.34,6.5,.7,.46+i*.62,.066,'oak')
  for i in range(4):b(j*3.5,-2.07,6.45,.061,.983+i*.62,.027,'gold')
  for i in range(12):
   b(j*(.93+i*.45),-2.03,.24,.15,1.16,.28+random.random()*.2,random.choice(['oak','milk','case','blue']))
 b(0,2.87,9.7,.91,.06,1.02,'oak');b(0,2.87,9.87,1.02,1.08,.085,'milk');b(0,3.335,9.5,.02,.11,.026,'lamp')
 for j in range(-2,3):
  b(j*1.64,2.86,.65,.51,1.165,.49,'steel')
  rod(n,(*pos(x,y,a,j*1.64,1),2.93),(*pos(x,y,a,j*1.64,1),4.35),.021,'frame')
  orb(n,*pos(x,y,a,j*1.64,1),2.92,.18,'lamp')
 plate(n,k,*pos(x,y,a,0,3.51),4.93,5.1,1.02,a)
 if k in ('coffee','tea'):plate(n,'menu',*pos(x,y,a,0,-1.86),3.01,2.74,1.71,a)
 poi('shop',{'coffee':'云间咖啡','tea':'岭南茶点','shop':'旅行用品','book':'书与旅行'}[k],*pos(x,y,a,0,3.44),a,store=k)
# Roof, curtain walls, passenger pier modules
def arch(y):return 21.35+5.9*cos((y-88)*pi/155)
for F,p in floors.items():
 maps[F]=[[[[round(u,2),round(v,2)] for u,v in line.coords] for line in [poly.exterior,*poly.interiors]] for poly in sh.get_parts(p)]
 solid('Polished terrazzo',p,-.44,.44,'stone')
 main=box(-238,16,238,167) if F==3 else Polygon()
 other=p.difference(main)
 solid('Acoustic ceiling',other,7.91,.34,'roof')
 for poly in sh.get_parts(p):
  for line in [poly.exterior,*poly.interiors]:
   for a,b in zip(line.coords,line.coords[1:]):
    L=math.dist(a,b);m=max(1,round(L/4.25))
    h=21.5 if F==3 and min(a[1],b[1])>166.95 and abs(a[0])<=239 and abs(b[0])<=239 else 8
    bar('Window glass',a,b,.06,0,h,'glass')
    for z in [0,.45,3.83,7.8]+([11.7,15.7,19.5] if h>9 else []):bar('Facade rails',a,b,.23,z,.46 if z==0 else .12,'alum')
    for j in range(m):
     u,v=(a[t]+(b[t]-a[t])*j/m for t in range(2))
     block('Curtain wall posts',u,v,.162,.19,0,h,'steel')
 # linear coves
 for y in range(-328,566,6):
  for l in sh.get_parts(other.intersection(LineString([(-565,y),(565,y)]))):
   if l.length<2:continue
   a,b=l.coords[0],l.coords[-1]
   bar('Lighting coffers',a,b,.63,7.84,.07,'frame')
   for i in [-.216,.216]:bar('Lighting coffers',(a[0],y+i),(b[0],y+i),.091,7.806,.04,'light' if y%18 else 'lamp')
 for x in range(-520,540,32):
  for y in range(-320,560,32):
   if not other.contains(Point(x,y)):continue
   if other.boundary.distance(Point(x,y))<1.3:continue
   if abs(x)<250 and -110<y<175:continue
   if any(n['floor']==F and math.hypot(x-n['x'],y-n['y'])<10 for n in nodes.values()):continue
   column(x,y,8,.45)
 if F in [2,3]:
  for a in ([-1,1] if F==2 else [1]):
   for y in [218,310,402]:
    for d in [-1,1]:
     x=a*300+3*d
     hit(x,y,3,70)
     block('Travelators',x,y,3,70,.005,.14,'rubber')
     for t in [-1,1]:
      block('Travelators',x+t*1.43,y,.095,70,.14,.84,'glass');block('Travelators',x+t*1.43,y,.14,70,.95,.11,'rubber')
      block('Travelators',x+t*1.38,y,.06,70,.21,.05,'aqua')
     for t in [-1,1]:poi('walkway','自动步道',x,y+t*35,0 if t>0 else pi,end=y-t*37)
   for y in [114,181,267,354,454,509]:
    sign('lounge',a*300,y,4.5,6,1.2,0,True,8)
 # shared lift doors align across levels
 for x,y,group,name in [(0,5,[3,4],'餐饮平台'),(-270,-102,[2,3],'国内候机区'),(267,-102,[3,4],'北指廊'),(328,-185,[3,4],'东六指廊'),(-35,68,[1,2],'国内行李提取'),(35,68,[1,2],'国际行李提取'),(-422,159,[1,2],'西五指廊'),(422,159,[1,3],'东五指廊')]:
  if F in group:lift(x,y,name+'电梯',next(t for t in group if t!=F))
 for key,q in nodes.items():
  if q['floor']!=F or q['kind']!='gate':continue
  x,y=q['x'],q['y']
  # desk faces the interior
  angles=[0,pi/2,pi,-pi/2]
  a=max(angles,key=lambda a: p.boundary.distance(Point(*pos(x,y,a,0,4))) if p.contains(Point(*pos(x,y,a,0,4))) else -1)
  n='Boarding desks';hit(x,y,5,1.2,a)
  def b(u,v,w,d,z,h,c):block(n,*pos(x,y,a,u,v),w,d,z,h,c,a)
  b(0,0,5,1.14,0,1.08,'wood');b(0,0,5.12,1.22,1.08,.08,'milk');b(0,.58,4.92,.04,.22,.046,'lamp')
  for i in [-1,1]:
   b(i*2.25,-.44,.12,.12,1.12,3.11,'chrome')
   b(i*1.25,.1,.07,.09,1.15,.35,'frame');b(i*1.25,.1,.51,.06,1.38,.32,'black')
  sign(q['label'],x,y,3.48,4.76,1.9,a,True)
  if key=='B253' or q['label']=='B253':
   sign('flight',*pos(x,y,a,3.79,0),3.4,2.45,1.38,a,True)
  for i in [-1,1]:
   X,Y=pos(x,y,a,i*3.3,0)
   if p.contains(Point(X,Y)):b(i*3.3,0,.33,1.4,0,1.02,'alum');b(i*3.3,0,.335,.5,1.02,.05,'aqua');hit(X,Y,.33,1.4,a)
  poi('gate',q['label'],*pos(x,y,a,0,.61),a)
  for i in [-1,1]:
   for j in [5.6,8.8]:
    X,Y=pos(x,y,a,i*5.8,j)
    if p.contains(Point(X,Y)) and p.boundary.distance(Point(X,Y))>3 and not any(t['floor']==F and math.hypot(t['x']-X,t['y']-Y)<5 for t in nodes.values()):
     seat(X,Y,a+pi,6)
# Roof wave runs along the departure curb. Subdivision lines follow the arch.
F=3
for i in range(76):
 y=16+i*151/76;v=16+(i+1)*151/76;z,Z=arch(y),arch(v)
 add('Wave vault',[(-238,-y,z),(238,-y,z),(238,-v,Z),(-238,-v,Z)],[(0,1,2,3)],'roof')
 block('Acoustic fins',0,y,476,.061,z-.13,.14,'alum')
 if i%4==2:
  for j in [-.71,.71]:
   t=y+j;block('Vault tracks',0,t,476,.35,arch(t)-.22,.16,'frame')
   for x in range(-237,238,3):block('Vault downlights',x,t,.28,.24,arch(t)-.265,.052,'lamp')
for x in [-238,-175,-105,-35,35,105,175,238]:
 for i in range(36):
  y=16+i*151/36;v=y+151/36
  rod('Transverse arches',(x,y,arch(y)-.34),(x,v,arch(v)-.34),.32,'milk',8)
for a in [-1,1]:
 for i in range(36):
  y=16+i*151/36;v=y+151/36
  add('Window glass',[(a*238,-t,h) for t,h in [(y,7.94),(v,7.94),(v,arch(v)),(y,arch(y))]],[(0,1,2,3)],'glass')
  block('Curtain wall posts',a*238,y,.25,.24,7.94,arch(y)-7.94,'alum')
 for y in [16,167]:
  if y==16:block('Mezzanine clerestory',0,y,476,.2,8,arch(y)-8,'alum')
  for x in range(0,236,34):rod('Diagonal braces',(a*x,y,9),(a*(x+17),y,21.16),.19,'milk')
for x in range(-210,211,35):
 for y in [69,122]:
  column(x,y,arch(y),.985)
  for t in [-1,1]:rod('Y struts',(x,y,arch(y)-7),(x+t*6,y,arch(y)-.04),.41,'milk',12)
for x in [-228,-180,-138,-89,-37,37,89,138,180,228]:
 for y in [-83,-24,11,148]:
  if y==148:column(x,y,arch(y),.84)
  else:column(x,y,7.97,.56)
def kiosk(x,y):
 n='Self-service check-in';hit(x,y,.78,.85)
 block(n,x,y,.79,.84,.01,.081,'steel');block(n,x,y,.672,.675,.09,.78,'royal')
 block(n,x,y,.736,.76,.81,.35,'porcelain');block(n,x,y+.388,.41,.026,.94,.092,'black')
 block(n,x,y+.404,.35,.024,1.013,.017,'aqua')
 prism(n,[(x-.341,1.12),(x+.341,1.12),(x+.3,1.74),(x-.3,1.74)],y-.235,y+.06,'milk')
 # angled screen
 plate(n,'kiosk',x,y+.218,1.43,.588,.516,0,.43)
 block(n,x+.247,y+.215,.13,.21,1.163,.025,'frame')
 poi('check','自助值机',x,y+.37)
def queue(x,y,d=8):
 n='Queue belts'
 hit(x,y,.14,d)
 for t in range(5):
  Y=y+(t/4-.5)*d;pole(n,x,Y,.17,.015,.04,'rubber',8);pole(n,x,Y,.029,.05,.93,'steel',8);pole(n,x,Y,.048,.871,.145,'black',8)
 block(n,x,y,.031,d,.89,.083,'royal')
for idx,L in enumerate('CDEFGHJKLMNPQ'):
 x=-210+35*idx;n='Island '+L
 hit(x,94.5,10.4,65.6)
 block(n,x,94.5,6.9,61,.01,.39,'steel')
 block(n,x,94.5,5,61,.4,1.1,'rubber')
 block(n,x,94.5,9.8,62.4,4.54,.5,'milk')
 block(n,x,94.5,11.9,62.8,5.03,.23,'porcelain')
 for e in [-1,1]:
  # raked headwall and continuous endcap
  tip=94.5+e*31
  for j in range(8):
   block(n,x,tip+e*(j*.205),9.7+j*.29,.45,j*.62,.62,'milk' if j>1 else 'alum')
  for s in [-1,1]:
   block(n,x+s*4.73,tip-e*1.64,.18,3.89,1.19,2.7,'oak')
 for a in [-pi/2,pi/2]:
  s=-sin(a)
  block(n,x+s*5,94.5,.16,60,4.25,.27,'lamp')
  block(n,x+s*4.89,94.5,.13,60,3.26,1.03,'alum')
  for j in range(12):
   y=69.2+j*4.6
   X=x+s*4.5
   block(n,X,y,1.29,3.1,.02,1.05,'oak');block(n,X,y,1.42,3.24,1.07,.079,'milk')
   block(n,X+s*.65,y,.065,3.1,.13,.15,'steel')
   block(n,X-.12*s,y,.065,.69,1.38,.42,'black');plate(n,'desk'+str(j+1),X-.08*s,y,1.59,.63,.36,a)
   block(n,X-.12*s,y,.06,.073,1.15,.29,'steel')
   block(n,X,y+2.29,1.45,1.2,.04,.39,'rubber')
   for q in [-1,1]:block(n,X,y+2.29+q*.593,1.48,.043,.37,.1,'chrome')
   block(n,X+s*.645,y,.19,2.32,3.14,1.14,'black')
   plate(n,'desk'+str(j+1),X+s*.75,y,3.71,2.25,.991,a)
   poi('check',L+' 岛 '+str(j+1).zfill(2)+' 号柜台',X+s*.72,y,a)
   if j%3==0:block(n,x+s*3.35,y,.35,.35,0,4.73,'milk')
  for d in [7.1,9.1,11.1]:queue(x+d*s,112,14)
  for d in [7.6,10.3]:queue(x+d*s,81,13)
 for t in [-1.95,-.65,.65,1.95]:kiosk(x+t,129.5)
 block('Island lantern',x,134,2.05,2.05,6.37,8.72,'black')
 for a in [0,pi/2,pi,-pi/2]:
  plate(n,'ci'+L,*pos(x,134,a,0,1.031),10.72,2.02,8.63,a)
 for d in [-.71,.71]:pole(n,x+d,134,.035,15,arch(134)-15,'steel',6)
 block(n,x,126.7,10.28,.75,.91,4.06,'milk');sign('front',x,127.23,3.51,8.3,1.103)
 for u in [-3.1,-1.1,1.1,3.1]:
  for v in range(5):block(n,x+u,127.05,1.87,.36,4.32+v*.082,.039,'frame')
 for t in [-1,1]:block(n,x+t*4.62,126,.073,2.17,.62,3.62,'alum')

 for s in [-1,1]:plant(x+s*4.9,129.45,.62)
 if idx%2==0:board(x,60)
for i,x in enumerate([-224,-153,-118,-49,-14,58,93,198]):
 sign('door'+str(41+i),x,165.5,5.6,4,2,pi,True);sign('front',x,165.38,3.77,6.91,.92,pi,True)
 block('Entrance portals',x,166,11,.96,4,.59,'frame');hit(x,166,10,.32)
 for d in [-5,-2.5,0,2.5,5]:block('Entrance portals',x+d,166,.15,.3,0,4.2,'chrome')
 for z in [1.25,1.44]:block('Entrance portals',x,166,10,.22,z,.096,'milk')
 poi('door',str(41+i)+' 号门',x,165.4,pi)
for x in [-193,-121,-37,37,121,193]:
 sign('dep' if x<0 else 'int',x,145,5.4,8,1.6,0,True,arch(145))
 board(x+7.5,154)
for x in [-210,-175,-140,-70,70,105,175,210]:
 shop(x,21,random.choice(['coffee','book','tea','shop']))
for x in [-170,-95,98,184]:
 sign('sec' if x<0 else 'border',x,40,5.06,7.2,1.44,0,True,arch(40))
# Sky stage, 808 individually placed lamps. Public viewing only.
for i in range(32):
 for j in range(26):
  if (i in [0,1,30,31] and j in [0,1,2,23,24,25]):continue
  x=(i-15.5)*2.37;y=36+(j-12.5)*1.13
  z=14.21+2.1*sin(.21*i+.2*j)+1.45*cos(j*.39)
  k=['cyan','aqua','light','gold','rose','violet'][int((i*.12+j*.11))%6]
  orb('Sky Stage • 808',x,y,z,.308,k);block('Suspension wires',x,y,.014,.014,z,arch(y)-z,'alum')
for s in [-1,1]:
 for x in [11,23,35]:seat(x*s,25,0,8);plant(x*s+3.4,25)
sign('sky',0,19,5.5,6,1.2,0,True,20)
poi('sky','天空舞台',0,39)
# Checkpoint hall. Functional props are purely illustrative.
for x,nm in [(-111,'sec'),(139,'border')]:
 sign(nm,x,-32,4.49,9,1.8,0,True,8)
 for j in range(-5,6):
  X=x+j*4.5;y=-45;n='Passenger screening'
  for s in [-1,1]:
   block(n,X+.88*s,y,.23,.91,0,2.41,'granite')
   block(n,X+.88*s,y+.465,.071,.041,.06,2.23,'aqua')
   hit(X+.88*s,y,.23,.91)
  block(n,X,y,1.99,.93,2.41,.33,'milk')
  block(n,X+2.09,y,1.601,6,.12,.69,'steel')
  hit(X+2.09,y,1.601,6)
  block(n,X+2.09,y,1.58,5.9,.81,.1,'rubber')
  block(n,X+2.09,y-.21,1.68,2,.89,1.39,'milk')
  block(n,X+2.09,y+.8,1.22,.081,.91,1.12,'rubber')
  for i in range(10):block(n,X+2.09,y+1.12+.18*i,1.47,.14,.91,.05,'alum')
  queue(X+1.55,y+9,9)
  poi('sec','国内安检' if nm=='sec' else '国际联检',X,y+.41)
for l,r in [(-315,-137),(-85,113),(165,315)]:
 x=(l+r)/2;block('Passenger zoning',x,-45,r-l,.35,.01,7.9,'glass');hit(x,-45,r-l,.35)
 for z in [.6,3.5,6.6]:block('Passenger zoning',x,-45,r-l,.38,z,.12,'steel')
 for X in range(l,r,4):block('Passenger zoning',X,-45,.19,.42,0,7.9,'alum')
for x in [-250,-190,-50,0,50,230,267]:
 shop(x,-78,random.choice(['coffee','tea','shop','book']))
for x in [-270,-137,-39,58,130,270]:
 sign('west' if x<0 else 'east',x,-91,4.32,6.5,1.3,0,True,8)
for f in (2,3,4):
 F=f
 for x in [-243,-161,-96,-25,29,95,165,237]:
  if F==3 or F==4 or x<0:shop(x,-124,random.choice(['coffee','shop','book','tea']),pi)
  sign('lounge',x,-138,4.41,6,1.2,pi/2,True,8)
 for a in [-1,1]:
  if f==4 or f==3 and a==-1:continue
  for y in [159,505,-303]:
   for X in [393,465,505]:
    x=X*a
    if f==2 and a==1:continue
    sign('lounge',x,y,4.82,5,1,pi/2,True,8)
    if X==465:board(x,y)
    else:plant(x,y)
   shop(a*350,y if y!=-303 else -235,'coffee',a*pi/2)
F=2
for x in [-219,-110,0,110,219]:
 sign('transfer',x,-18,4.95,7,1.4,pi/2,True,8)
for x in [-68,71]:shop(x,60,'tea')
for y in [-91,-52,4,40]:
 sign('bag',0,y,4.5,6.5,1.3,pi,True,8)
for y in [-78,-40,0,38]:
 for t in [-1,1]:column(t*9,y,8,.48)
F=1
for i in range(21):
 x=(i-10)*20+(-5 if i<11 else 5);n='Baggage reclaim'
 p=LineString([(x,6),(x,40)])
 for r,z,h,k in [(4.52,0,.42,'steel'),(4.57,.41,.12,'chrome'),(4.43,.53,.054,'rubber'),(3.05,.584,.19,'alum'),(2.97,.774,.08,'granite')]:
  solid(n,p.buffer(r,quad_segs=8),z,h,k)
 hit(x,23,9.08,43.13)
 for y in range(7,40):
  for s in [-1,1]:block(n,x+3.74*s,y,1.37,.032,.584,.01,'frame')
 for s in [-1,1]:pole(n,x+s*1.2,42,.064,.8,3.25,'chrome')
 sign('bag'+str(31+i),x,42,3.57,3.7,2,0,True,8)
 for u,v,a in [(0,44.5,0),(0,1.5,pi),(-4.55,22,pi/2),(4.55,22,-pi/2)]:
  poi('bag',str(i+31)+' 号转盘',x+u,v,a,belt=i+31)
 for u in [-1,1]:
  for j in range(4):
   y=9+j*9+random.random()*3;X=x+3.8*u;k=random.choice(['maroon','royal','case','alum'])
   block(n,X,y,.52,.85,.59,.34,k);block(n,X,y,.535,.87,.76,.024,'black')
   block(n,X,y+.44,.31,.06,.715,.07,'black')
 for y in [-6,56,95,128]:
  if abs(x)<18:continue
  column(x,y,8,.47)
 if i%3==0:seat(x,79,0,6);plant(x-3,79);shop(x,119,'shop',pi)
 if i%4==0:sign('out',x,101,4.42,7,1.4,pi,True,8)
for x in [-115,115,0]:sign('train',x,139,4.49,7,1.4,pi,True,8)
for i,x in enumerate([-200,-123,-57,57,123,200]):
 sign('door'+str(i+49),x,157,5.2,4,2,pi,True,8);poi('door',str(49+i)+' 号门',x,157,pi)
F=4
for i in range(-11,12):
 x=i*21
 shop(x,-26,['coffee','tea','book','shop'][i%4])
 if i==0:continue
 column(x,-12,8,.51)
 for j in [-6,0,6]:
  for y in [-6,4,12]:
   n='Dining furniture';X=x+j
   pole(n,X,y,.44,.025,.04,'steel');pole(n,X,y,.1,.045,.71,'chrome');pole(n,X,y,.82,.751,.095,'oak',16);hit(X,y,1.6,1.6)
   for t in [-1,1]:
    pole(n,X+t*1.21,y,.31,.08,.39,'walnut',8)
    block(n,X+t*1.48,y,.102,.54,.4,.49,'oak')
    hit(X+t*1.22,y,.65,.65)
   pole(n,X+.24,y,.053,.85,.156,'porcelain',8)
   pole(n,X+.24,y,.054,1.006,.01,'walnut',8)
   if j==0:poi('seat','餐厅座位',X+1.21,y,pi/2)
 if i%3==0:plant(x+8,7);sign('dine',x,-1,4.3,6,1.2,pi/2,True,8)
for x in [-147,-68,78,147]:board(x,16,pi)
exec((D/'exterior.py').read_text())
print('building mesh',len(spots),len(G),flush=True)
for (f,n),(verts,faces,colors) in G.items():
 name=f'{f}F | {n}'
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 keys=list(dict.fromkeys(colors))
 for k in keys:me.materials.append(mats[k])
 me.polygons.foreach_set('material_index',[keys.index(k) for k in colors])
 if n=='Illuminated signs':
  lay=me.uv_layers.new(name='Display')
  for face,key in zip(me.polygons,panels[f]):
   x,y,u,v=uv[key]
   for idx,co in zip(face.loop_indices,[(x,y),(u,y),(u,v),(x,v)]):lay.data[idx].uv=co
 if n in ('Structural columns','Sky Stage • 808','Transverse arches','Y struts'):
  for poly in me.polygons:poly.use_smooth=len(poly.vertices)==4
 me.update()
 ob=bpy.data.objects.new(name,me);C[f].objects.link(ob);ob.parent=R[f];ob['floor']=f;ob['part']=n
G.clear()
meta=dict(version='T2Walk-2',surveyed=False,axis='x east, y south; floor local z zero',maps=maps,obstacles=bounds,spots=spots,lights=glow)
(A/'walk.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')))
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(A/'T2-interior.glb'),export_format='GLB',export_extras=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False)
S.name='00  |  T2 Assembly'
S.world=bpy.data.worlds.new('Airport • blue hour');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.19,.27,.41,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.47
def cam(sc,f,x,y,yaw,pt):
 sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True
 sc.render.resolution_percentage=100;sc.render.resolution_x=1440;sc.render.resolution_y=900
 sc.world=S.world
 c=bpy.data.cameras.new('Human eye');c.lens=24;c.clip_end=1600;c.clip_start=.04
 ob=bpy.data.objects.new('View • '+sc.name,c);sc.collection.objects.link(ob);ob.location=(x,-y,(f-1)*10+1.66);ob.rotation_euler=(pi/2+pt,0,-yaw);sc.camera=ob
 sc.display.shading.color_type='MATERIAL'
cam(S,3,-49,146,.56,.18)
for f in C:
 sc=bpy.data.scenes.new('0'+str(f)+'  |  '+['到达 • Arrivals','候机 • Gates','出发 • Check-in','餐饮 • Dining'][f-1]);sc.collection.children.link(C[f])
 cam(sc,f,*[( -125,51,0,.06),(-511,171,pi,.06),(-49,146,.56,.18),(21,-14,0,.09)][f-1])
 for x in range(-200,240,50):
  for y in ([-135,-74,-20,40,100,146] if f==3 else ([-6,59,118] if f==1 else [-141,-13])):
   if floors[f].contains(Point(x,y)):
    lt=bpy.data.lights.new('Diffuse pool','AREA');lt.energy=20000 if f==3 and y>25 else 4800;lt.size=38
    ob=bpy.data.objects.new('Concourse wash',lt);C[f].objects.link(ob);ob.parent=R[f];ob.location=(x,-y,17 if f==3 and y>25 else 7.53)
 if f==3:bpy.context.window.scene=sc
txt=bpy.data.texts.new('Walk.json');txt.write((A/'walk.json').read_text())
txt=bpy.data.texts.new('Read me');txt.write('T2 / CAN • Passenger-space concept. Select scene 01–04 for floor views. Shift + grave accent starts Blender Walk. Use the offline HTML for interactive objects. Public diagrams, approximate geometry. Not surveyed.')
for scr in bpy.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.clip_end=2600;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
exec((D/'director.py').read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'GateMate-T2-Walk.blend'),compress=True)
