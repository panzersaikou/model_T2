# Exterior sightlines visible from public rooms. All apron props illustrative.
def tube(n,sections,k,N=24):
 vs=[(x,-y+r*cos(2*pi*j/N),z+r*sin(2*pi*j/N)) for x,y,z,r in sections for j in range(N)]
 m=(len(sections)-1)*N
 fs=[(j,j//N*N+(j+1)%N,j//N*N+(j+1)%N+N,j+N) for j in range(m)]+[tuple(reversed(range(N))),tuple(range(m,m+N))]
 add(n,vs,fs,k)
def plane(x,y,dir):
 n='Apron passenger jet'
 # longitudinal section, tail to nose
 pts=[(-20,.99,.17),(-18,.77,.56),(-15,.38,1.05),(-11,.09,1.74),(-8,0,1.98),(9,0,1.98),(12,.02,1.92),(14,-.08,1.76),(15.6,-.29,1.45),(16.9,-.52,1.03),(17.8,-.62,.55),(18.2,-.69,.15)]
 tube(n,[(x+b,y,z-.12,r) for b,z,r in pts],'porcelain')
 prism(n,[(x-19,1.21),(x-10,1.6),(x-15.35,7.2),(x-18.43,7.2)],y-.234,y+.234,'blue')
 prism(n,[(x-18.35,3.2),(x-12.25,3.95),(x-13.5,5.31),(x-18.27,4.3)],y-.265,y+.265,'cyan')
 block(n,x-16.4,y,2.3,.43,7.2,.052,'light')
 for s in [-1,1]:
  for u in range(33):
   t=-9.5+u*.651
   if u in [16,17]:continue
   block(n,x+t,y+s*1.963,.3,.06,.17,.32,'gold' if u%4 else 'frame')
  for v in [-10.25,12.03]:
   block(n,x+v,y+s*1.94,.81,.066,-1.14,2,'alum')
  block(n,x+14.61,y+s*1.42,1.27,.11,.37,.57,'royal',-s*.26)
  block(n,x+15.96,y+s*.703,1.73,.12,.35,.51,'royal',-s*.62)
  for dx,dy,dz in [(0,0,0),(-15,0,1.38)]:
   w=1 if dx==0 else .43
   add(n,[(x+dx+u*w,-y-s*r*w,z*w+dz) for u,r,z in [(3,1.31,-.69),(-6.5,1.31,-.72),(-11,17.8,.45),(-9.6,17.8,.51),(-10,17.84,1.92),(-10.92,17.84,1.95)]],[(0,1,2,3),(2,3,4,5)],'alum')
  Y=y+s*5.85
  tube(n,[(x+u,Y,-1.73,v) for u,v in [(-2,.75),(-.34,1.1),(1.28,1.24),(2.75,1.24)]],'blue')
  rod(n,(x+2.75,Y,-1.73),(x+2.87,Y,-1.73),1.23,'chrome',20)
  rod(n,(x+2.875,Y,-1.73),(x+2.902,Y,-1.73),1.069,'rubber',20)
  rod(n,(x+2.905,Y,-1.73),(x+3.012,Y,-1.73),.23,'alum',12)
  for u in [-2,13]:
   pole(n,x+u,y+s*(1.6 if u==-2 else .12),.12,-4.18,2.7,'steel')
   rod(n,(x+u,y+s*(1.6 if u==-2 else .12),-4.26),(x+u,y+s*(1.95 if u==-2 else .37),-4.26),.46,'black',12)
 block(n,x,y,48,54,-4.96,.19,'granite')
 for u in [-20,20]:
  block(n,x+u,y,.14,54,-4.756,.02,'gold')
  pole(n,x+u,y+dir*8,.10,-4.8,12.35,'steel')
  block(n,x+u,y+dir*8,1.32,.7,7.43,.19,'lamp')
 for i in range(-10,11):block(n,x+2*i,y+dir*13,.97,.22,-4.761,.02,'milk')
 # Boarding bridge
 for t in [-1,1]:
  block(n,x+11+t*1.42,y-dir*10.5,.12,17,-.79,3.11,'alum')
 block(n,x+11,y-dir*10.5,3.15,17,2.31,.17,'milk')
for F in [2,3]:
 a=-1 if F==2 else 1
 for y in [159,505,-303]:
  for j in range(3):
   for s in [-1,1]:plane(a*(398+j*59),y+s*(48 if y!=-303 else 50),s)
F=3
n='Departure curb'
block(n,0,185,481,36,-1.2,1.16,'granite')
block(n,0,172,481,10,-.06,.058,'alum')
for v in [181,186,191,196]:
 for x in range(-230,230,8):block(n,x,v,4,.16,-.04,.02,'milk')
for x in range(-228,235,19):
 pole(n,x,198,.15,0,8,'steel',10);block(n,x,198,2.61,.6,7.72,.23,'lamp')
 column_y=174
 pole(n,x,column_y,.29,0,10,'alum',12);rod(n,(x,174,6.5),(x,181,9.88),.176,'milk')
 block(n,x,177,17,.11,9.74,.09,'lamp')
block(n,0,174,478,20,9.94,.3,'alum')
for x in range(-219,231,17):
 y=179+random.choice([0,4,9])
 block(n,x,y,4.8,1.92,.27,.62,'royal' if x%2 else 'porcelain')
 prism(n,[(x-1.92,.88),(x+1.41,.88),(x+.71,1.52),(x-1.34,1.52)],y-.91,y+.91,'rubber')
 block(n,x-.33,y,2.09,1.83,1.51,.046,'alum')
 for s in [-1,1]:
  block(n,x+s*2.33,y, .16,1.5,.65,.18,'lamp' if s>0 else 'rose')
  rod(n,(x+s*1.44,y-1,.34),(x+s*1.44,y+1,.34),.33,'black',12)
# Vertical storey separation is illustrative. Visible glass galleries look out onto the hall.
for x in range(-225,230,15):
 block('Mezzanine gallery',x,16.49,14.72,.8,10.69,6.51,'frame')
 block('Mezzanine gallery',x,16.98,14.06,.57,11.1,5.67,'royal')
 for z in [11.49,15.97]:block('Mezzanine gallery',x,17.33,13.89,.23,z,.092,'lamp')
 for t in range(-6,7,3):block('Mezzanine gallery',x+t,17.46,.09,.24,10.93,6.34,'alum')
 for t in range(-6,7,2):
  block('Mezzanine gallery',x+t,17.41,1.47,.16,11.71,1.87,random.choice(['walnut','oak','wood','alum']))
block('Mezzanine gallery',0,17.44,474,3.1,9.85,.77,'porcelain')
block('Mezzanine gallery',0,18.98,474,.15,9.69,.129,'lamp')
