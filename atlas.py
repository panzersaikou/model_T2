"""Generate bilingual artwork used by mesh screen UVs. PIL runs outside Blender."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,functools
D=Path(__file__).parent/'assets'
im=Image.new('RGB',(4096,4096),'#0a1220')
draw=ImageDraw.Draw(im)
@functools.lru_cache(None)
def font(s,cn):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial '+('Unicode' if cn else 'Bold')+'.ttf',max(8,int(s)))
rects={}
x=y=height=0
yellow='#ffdf31';white='#f2fbff';dark='#080d16'
def card(key,w,h,c=dark):
 global x,y,height,W,H
 x+=6
 if x+w+4>4096:y+=height+8;x=4;height=0
 height=max(height,h)
 assert y+h<=4096,(y,key)
 W,H=w,h
 rects[key]=[(x+1)/4096,1-(y+h-1)/4096,(x+w-1)/4096,1-(y+1)/4096]
 draw.rectangle((x,y,x+w,y+h),fill=c)
def finish():
 global x
 x+=W
def box(a,b,c,d,k):draw.rectangle((x+a*W,y+b*H,x+c*W,y+d*H),fill=k)
def txt(s,u,v,h,c=white,align='m',maxw=.96):
 f=font(h*H,not s.isascii())
 if f.getlength(s)>W*maxw:f=font(h*H*W*maxw/f.getlength(s),not s.isascii())
 a,b,r,d=draw.textbbox((0,0),s,font=f)
 draw.text((x+u*W-{'m':(a+r)/2,'l':a,'r':r}[align],y+v*H-(d+b)/2),s,c,font=f,stroke_width=1 if not s.isascii() and f.size>30 else 0,stroke_fill=c)
def banner(key,cc,en,icon='↑',color=yellow,bg=dark):
 card(key,640,128,bg);txt(icon,.107,.49,.78,color,maxw=.17);box(.209,.16,.211,.84,'#556270')
 txt(cc,.245,.345,.43,color,'l',.73);txt(en,.247,.777,.218,white,'l',.73);finish()
for k,c,e,i in [('dep','国内出发','Domestic Departures','↑'),('int','国际及港澳台出发','International Departures','↑'),('bag','行李提取','Baggage Claim','↑'),('out','出口 · 交通中心','Exit  /  GTC','↑'),('west','国内登机口 B 区','Boarding Gates B','←'),('east','国际登机口 A 区','Boarding Gates A','→'),('transfer','中转服务','Flight Connections','↑'),('sec','国内安全检查','Security Check','↑'),('border','国际联检','International Check','↑'),('dine','餐饮 · 休息区','Dining & Lounge','↑'),('lounge','候机区','Departure Lounge','✈'),('sky','天空舞台','Sky Stage','✧'),('toilet','洗手间','Restrooms','↗'),('info','问询服务','Information','i'),('train','地铁 · 出租车','Metro  /  Taxi','↓')]:banner(k,c,e,i)
for k,c,e,t in [('coffee','云间咖啡','COFFEE   /   TEA','#503021'),('tea','岭南茶点','CANTON  DIM  SUM','#18463f'),('shop','精选旅行好物','TRAVEL   GOODS','#243147'),('book','书与旅行','BOOKS  &  GIFTS','#472324')]:banner(k,c,e,'✦','#ffda99',t)
for i,L in enumerate('CDEFGHJKLMNPQ'):
 card('ci'+L,128,544)
 dom=i<7
 txt('国内' if dom else '国际',.5,.095,.093,maxw=.84);txt('出发',.5,.181,.073)
 txt('DOMESTIC' if dom else 'INTERNATIONAL',.5,.263,.034,maxw=.89);txt('Departures',.5,.303,.034)
 box(.09,.37,.91,.372,'#303641');txt('值机',.5,.459,.065,yellow);txt('CHECK-IN',.5,.528,.04,yellow)
 txt(L,.5,.81,.28,yellow,maxw=.82);finish()
for i in range(1,5):
 card('lift'+str(i),192,96);txt('电梯',.23,.38,.32,maxw=.41);txt('Lift',.225,.756,.21);txt(str(i)+'F',.72,.5,.64,yellow);finish()
for i in range(41,55):
 card('door'+str(i),144,72);txt(str(i),.5,.5,.86,yellow);finish()
for i in range(31,52):
 card('bag'+str(i),166,90);txt(str(i),.5,.49,.87,white);finish()
for n in json.loads((D/'reference.json').read_text())['nodes'].values():
 if n['kind']=='gate':
  card(n['label'],226,90);txt(n['label'],.5,.5,.8,yellow);finish()
for i in range(1,13):
 card('desk'+str(i),256,112,'#034892' if i%3 else '#057779')
 box(0,0,.222,1,dark);txt('柜台',.112,.2,.156);txt('%02d'%i,.11,.56,.318)
 txt('经济舱' if i%3 else '行李托运',.61,.34,.29);txt('Economy Class' if i%3 else 'Bag Drop',.61,.66,.142)
 box(.24,.86,.984,.89,'#94d9ff');finish()
card('kiosk',420,340,'#e4eff7')
box(0,0,1,.21,'#064687');txt('白云机场   |   CAN     T2',.055,.105,.091,white,'l')
txt('自助值机',.5,.375,.123,'#172d4b');txt('SELF  CHECK-IN',.5,.502,.067,'#375785')
box(.126,.65,.874,.836,'#0974bb');txt('点击开始   Start',.5,.74,.08);txt('GateMate    /    DEMO',.5,.93,.044,'#485269');finish()
card('fids',1024,576,'#040e20')
box(0,0,1,.134,'#0d3561');txt('航班出发    Departures',.03,.066,.068,white,'l');txt('CAN    T2      20:35',.967,.066,.063,yellow,'r')
for xx,cc in zip([.03,.17,.35,.67,.8],['时间  Time','航班  Flight','目的地  Destination','登机口','状态  Status']):txt(cc,xx,.184,.032,'#84c9ea','l')
for i,(cc,en,gate) in enumerate([('上海','Shanghai','B253'),('北京','Beijing','B243'),('杭州','Hangzhou','B172'),('东京','Tokyo','A145'),('成都','Chengdu','B259'),('昆明','Kunming','B267'),('海口','Haikou','B173'),('新加坡','Singapore','A136'),('西安','Xian','B241')]):
 v=.265+i*.079
 if i%2==0:box(.014,v-.036,.986,v+.036,'#0a213c')
 for xx,s in zip([.03,.17,.35,.457,.67,.8],['%02d:%02d'%(21+i//6,(i%6)*10),'GM '+str(201+i*4),cc,en,gate,'登机  Boarding' if i<2 else '值机  Check-in']):txt(s,xx,v,.038,'#69eca7' if xx==.8 and i<2 else yellow if xx==.67 else white,'l')
finish()
card('flight',480,270,'#083567');txt('登机   BOARDING',.058,.142,.123,white,'l');box(.05,.26,.95,.266,'#68c5e8')
txt('广州  →  上海',.5,.454,.174);txt('Guangzhou     Shanghai',.5,.63,.086);txt('GM 201       21:00',.5,.853,.121,yellow);finish()
card('menu',402,252,'#183330')
for i,s in enumerate(['云间  /  MENU','冰美式   Americano       26','拿铁       Latte                 32','乌龙茶   Oolong               22']):txt(s,.08,.163+.221*i,.137 if i==0 else .091,'#f6e4bd','l',.84)
finish()
card('front',840,112,'#122339');txt('广州白云国际机场    GUANGZHOU BAIYUN    T2',.5,.51,.47);finish()
print('Atlas used height',y+height)
im.save(D/'displays.png');(D/'uv.json').write_text(json.dumps(rects))
