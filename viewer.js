import {shot,duration} from './tour.js'
import {life} from './life.js'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import data from './assets/walk.json'
import {prepare} from './optics.js'
const $=q=>document.querySelector(q),el=id=>$('#'+id),cv=el('view'),pi=Math.PI,{sin,cos,hypot}=Math
const keys=new Set(),panel=el('panel'),picker=el('picker'),cam=new T.PerspectiveCamera(68,1,.065,1000)
let actors,env,render,scene=new T.Scene(),x,y,f=0,yaw,pitch,focus,trip=0,bag=false,sit=false,near=[],light=false,stamp=0,walk=0,viewF,hide=false,signpost=null,noticeId,last=0,drink='',playing=false
const queues={},blocks={},inside={}
for(let i=1;i<=4;i++){
 queues[i]=data.spots.filter(s=>s.f===i)
 blocks[i]=data.obstacles[i].map(([a,b,w,d,r])=>[a,b,w/2+.25,d/2+.25,cos(r),sin(r)])
 inside[i]=new Path2D()
 for(let p of data.maps[i])for(let r of p){r.forEach(([a,b],j)=>j?inside[i].lineTo(a,b):inside[i].moveTo(a,b));inside[i].closePath()}
}
const can=document.createElement('canvas').getContext('2d')
function valid(a,b,k=f){
 if(!can.isPointInPath(inside[k],a,b,'evenodd'))return false
 for(let [u,v,w,h,c,s] of blocks[k]){
  let r=a-u,t=b-v
  if(Math.abs(r*c+t*s)<w&&Math.abs(t*c-r*s)<h)return false
 }
 return true
}
function safe(a,b,k){
 if(valid(a,b,k))return [a,b]
 for(let r=.42;r<=12;r+=.42)for(let v=0;v<6.25;v+=.35)if(valid(a+r*cos(v),b+r*sin(v),k))return [a+r*cos(v),b+r*sin(v)]
}
function jump(k,a,b,d=0,p=.055){
 const pt=safe(a,b,k)
 if(!pt){toast('该位置无法落脚');return false}
 if(f!==k)env.level(k)
 f=k;route=[];[x,y]=pt;el("notice").style.opacity=0;yaw=d;pitch=p;sit=false;signpost=null;keys.clear();focus=null
 panel.close();picker.close();stamp=0;return true
}
function fit(){cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();render.setPixelRatio(Math.min(1.65,devicePixelRatio,Math.sqrt(2700000/(innerWidth*innerHeight))));render.setSize(innerWidth,innerHeight,false)}
async function start(){
 render=new T.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});fit()
 const packed=Uint8Array.from(atob(el('data').textContent),s=>s.charCodeAt(0))
 el('data').remove()
 const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 let model=await new GLTFLoader().parseAsync(raw,'')
 env=prepare(model,scene);actors=life(scene);model=null
 jump(3,-49,146,.56,.18)
 wire()
 requestAnimationFrame(update)
}
let tourStart=0,before,eye=1.66
function tour(){
 if(playing){stopTour();return}
 if(document.pointerLockElement)document.exitPointerLock()
 panel.close();picker.close();keys.clear();before=sit?[f,...stand]:[f,x,y,yaw,pitch]
 playing=true;tourStart=performance.now()
 $('.hud').style.display='none';el('cinema').style.display='block'
}
function stopTour(){
 if(!playing)return
 playing=false;eye=1.66;cv.style.opacity=1;el('cinema').style.display='none'
 hide=false;$('.hud').style.display='';jump(...before)
}
function seek(t){
 const record=shot(t)
 if(!record){stopTour();return}
 const [k,name,alpha,u,v,d,p,h]=record
 if(f!==k)env.level(k)
 f=k;x=u;y=v;yaw=d;pitch=p;eye=h
 cv.style.opacity=alpha;el('chapter').textContent=name;el('chapter').style.opacity=alpha
 el('timeline').style.width=(100*t/duration)+'%'
}

function update(ms){
 if(playing)seek(Math.max(0,(ms-tourStart)*.001))
 const dt=Math.min((ms-last)*.001,.12);last=ms
 let moved=false
 if(!panel.open&&!picker.open&&!sit&&!playing){
  if(keys.has('ArrowLeft'))yaw-=dt*1.4
  if(keys.has('ArrowRight'))yaw+=dt*1.4
  let u=+(keys.has('KeyD'))-keys.has('KeyA'),v=+(keys.has('KeyW')||keys.has('ArrowUp'))-(keys.has('KeyS')||keys.has('ArrowDown'))
  let amt=dt*(keys.has('ShiftLeft')||keys.has('ShiftRight')?6.8:2.35)/Math.max(1,hypot(u,v))
  if(u||v){
   const a=(u*cos(yaw)+v*sin(yaw))*amt,b=(u*sin(yaw)-v*cos(yaw))*amt
   const steps=Math.ceil(amt/.17)
   for(let i=0;i<steps;i++){
    if(valid(x+a/steps,y))x+=a/steps
    if(valid(x,y+b/steps))y+=b/steps
   }
   moved=true;walk+=amt*3
  }
 }
 cam.position.set(x,(playing?eye:sit?1.15:1.66)+(moved?.025*sin(walk):0),y)
 cam.rotation.set(pitch,-yaw,0,'YXZ')
 env.update(cam,ms*.001);actors(f,cam.position,ms*.001,bag)
 if(!playing&&(ms-stamp>110||!stamp)){hud();stamp=ms}
 render.render(scene,cam)
 if(el('loading')){el('loading').remove();cv.dataset.ready='yes'}
 requestAnimationFrame(update)
}
function toast(s){el('notice').textContent=s;el('notice').style.opacity=1;clearTimeout(noticeId);noticeId=setTimeout(()=>el('notice').style.opacity=0,3100)}
const place={
 1:[['35 号行李转盘',-125,48.3,0,.09],['国际行李提取',105,48,0,.1],['到达出口',-115,95,pi,.08],['国内电梯',-35,73,0,.14],['交通中心方向',0,134,pi,.08]],
 2:[['B253 登机口',-511,175.6,pi,.17],['候机座椅',-505.2,172.8,pi,.03],['国内出发电梯',-270,-97,0,.12],['自动步道',-297,180,pi,.01],['中转大厅',0,-17,0,.06],['下行至行李厅',-35,73,0,.16]],
 3:[['出发大厅',-49,146,.56,.18],['H 岛自助值机',-35.65,131.95,0,-.1],['人工柜台',-43.06,92,pi/2,.23],['航班大屏',-29.5,157.95,0,.085],['国内安检',-111,-40.3,0,.11],['换乘 2F 电梯',-270,-97,0,.12],['天空舞台',0,42,0,.75],['餐饮层电梯',0,10,0,.13],['45 号门',-14,161.9,pi,.13],['国际联检',139,-40.2,0,.1]],
 4:[['云间咖啡',84,-18.7,0,.24],['餐厅座位',22.95,4, -pi/2,-.25],['下行至出发厅',0,10,0,.12],['北指廊',0,-142,pi/2,.075],['A168 登机口',202,-146.5,0,.15]]
}
const labels=['','到达层','候机与中转','出发大厅','餐饮与候机']
function go(pt,k){jump(k,...pt.slice(1))}
function findSite(k,label){return place[k].find(a=>a[0].includes(label))}
function gateSpot(n){
 const s=data.spots.find(q=>q.t==='gate'&&q.n===n)
 return [s.n,s.x-3.74*sin(s.a),s.y+3.74*cos(s.a),s.a,.16]
}
let route=[],destination=null,stand=null
function next(){
 if(!trip)return [3,place[3][1]]
 if(trip===1)return [3,place[3][4]]
 if(trip===2&&f!==2)return [3,place[3][5]]
 return [2,place[2][0]]
}
function journey(){
 const [k,pt]=next()
 go(pt,k)
}
function radar(c,large,k){
 let g=c.getContext('2d'),w=c.width,h=c.height,scale=large?.661:2.5,dx=w/2-(large?0:x)*scale,dy=h/2-(large?113:y)*scale
 g.resetTransform();g.clearRect(0,0,w,h)
 g.setTransform(scale,0,0,scale,dx,dy)
 g.fillStyle='#29435d';g.fill(inside[k],'evenodd');g.lineWidth=1.5/scale;g.strokeStyle='#9abbd2';g.stroke(inside[k])
 g.fillStyle='#577189'
 for(let [u,v,w,h,a] of data.obstacles[k]){
  if(!large&&(Math.abs(u-x)>90||Math.abs(v-y)>90))continue
  if(a){g.save();g.translate(u,v);g.rotate(a);g.fillRect(-w/2,-h/2,w,h);g.restore()}else g.fillRect(u-w/2,v-h/2,w,h)
 }
 g.fillStyle='#93dae8'
 for(const s of queues[k]){
  if(s.t==='seat'||s.t==='check'&&s.n!=='自助值机')continue
  if(!large&&(Math.abs(s.x-x)>65||Math.abs(s.y-y)>65))continue
  g.beginPath();g.arc(s.x,s.y,(s.t==='lift'?4:2.1)/scale,0,2*pi);g.fill()
 }
 if(k===f){
  if(route.length){
   g.strokeStyle='#ffe088';g.lineWidth=4/scale;g.beginPath();g.moveTo(x,y);for(let p of route)g.lineTo(...p);g.stroke()
  }
  g.save();g.translate(x,y);g.rotate(yaw);g.scale(1/scale,1/scale)
  g.fillStyle='#ffe17e40';g.beginPath();g.moveTo(0,0);g.arc(0,0,large?45:107,-2.27,-.87);g.fill()
  g.fillStyle='#ffdb65';g.strokeStyle='#0a1a29';g.lineWidth=2;g.beginPath();g.moveTo(0,-17);g.lineTo(12,13);g.lineTo(0,8);g.lineTo(-12,13);g.closePath();g.fill();g.stroke();g.restore()
 }
 g.resetTransform();g.fillStyle='#fff';g.font='bold 20px sans-serif';g.textAlign='center';g.fillText('N',w/2,27)
 if(large){
  g.fillStyle='#daebf7';g.font='20px sans-serif'
  for(let [u,v,s] of [[-457,90,'西五'],[458,90,'东五'],[-457,426,'西四'],[450,426,'东四'],[-419,-235,'西六'],[439,-235,'东六'],[0,264,labels[k]],[0,-195,'北指廊']]){
   if(k===4&&v!==264&&v!==-195||k===3&&u<0||k===1&&v===-195)continue
   g.fillText(s,w/2+u*scale,h/2+(v-113)*scale)
  }
 }
}
function drawMap(k){
 viewF=k;el('levels').replaceChildren();el('places').replaceChildren()
 for(let i=1;i<=4;i++)btn(el('levels'),i+'F',()=>drawMap(i),i===k?'on':'')
 place[k].forEach(pt=>btn(el('places'),pt[0],()=>go(pt,k)))
 const gates=queues[k].filter(t=>t.t==='gate').map(t=>t.n).sort()
 el('gates').innerHTML='<div class="line"><select id="choose">'+gates.map(s=>'<option>'+s+'</option>').join('')+'</select></div>'
 if(gates.length)btn($('#gates .line'),'前往登机口',()=>go(gateSpot(el('choose').value),k))
 el('mnote').textContent=k+'F　'+labels[k]+'　·　'+gates.length+' 个登机口'
 radar(el('map'),true,k)
}
function btn(root,s,fn,cls=''){
 const b=document.createElement('button');b.className=cls;b.textContent=s;b.onclick=fn;root.append(b);return b
}
function open(d){
 keys.clear()
 if(document.pointerLockElement)document.exitPointerLock()
 if(!d.open)d.showModal()
}
function map(){if(picker.open){picker.close();return}panel.close();drawMap(f);open(picker)}
function modal(title,body,actions=[]){
 el('content').innerHTML='<h2>'+title+'</h2>'+body+'<div class="list" id="actions"></div>'
 actions.forEach(([s,fn],i)=>btn(el('actions'),s,()=>{panel.close();fn()},i===0?'primary':''))
 open(panel)
}
const ticket='<div class="ticket"><small>GATEMATE　 ·　 模拟登机牌</small><b>CAN　✈　SHA</b><br>广州白云　　　　上海虹桥<div><span>GM 201</span><span>登机口 B253</span><span>座位 12A</span></div><small>计划起飞 21:00　　　仅限场景体验</small></div>'
function itinerary(){
 const state=['先到 H 岛的自助机或任意值机柜台领取登机牌。','请前往三楼国内安检，进行模拟核验。','请通过国内候机区电梯到二楼，前往西五指廊 B253。','模拟登机成功。可前往一楼体验行李提取。'][trip]
 modal(['出发 · 广州至上海','已值机','已完成安检','已完成登机'][trip],(trip?ticket:'<p>体验航班　GM 201　·　21:00 起飞</p>')+'<p>'+state+(bag?' 已取到橙色行李箱。':'')+(drink?' 已领取'+drink+'。':'')+'</p>',trip<3?[['前往'+next()[1][0],journey],['步行指引',guide]]:[['前往 35 号转盘',()=>go(place[1][0],1)],['重置体验',()=>{trip=0;bag=false;drink='';journey()}]])
}
function interact(){
 if(sit){[x,y,yaw,pitch]=stand;sit=false;toast('已起身');return}
 const s=focus
 if(!s){toast('靠近设施并将视线转向它');return}
 let name=s.n
 const pop=(u,msg,act)=>modal(u,'<p>'+msg+'</p>',act)
 switch(s.t){
 case 'check':
  if(trip)return itinerary()
  pop(name,'广州白云 → 上海虹桥<br>GM 201　·　经济舱　·　12A 靠窗<br>21:00 起飞　　2F 西五指廊 B253',[['确认值机',()=>{trip=1;route=[];itinerary()}]]);break
 case 'sec':
  if(name.includes('国际'))pop(name,'GM 201 是国内模拟航班，请前往国内安检。',[['前往国内安检',()=>go(place[3][4],3)]])
  else if(!trip)itinerary()
  else if(trip>1)toast('登机牌已核验')
  else modal('国内安检 · 核验登机牌',ticket,[['模拟核验',()=>{trip=2;route=[];jump(3,-111,-49,0,.04);itinerary()}]])
  break
 case 'gate':
  if(name==='B253'&&trip===2)modal('B253　正在登机',ticket,[['扫描登机牌',()=>{trip=3;route=[];itinerary()}]])
  else pop(name+'　登机口',name!=='B253'?'该登机口暂无体验航班。GM 201 在 B253 登机。':trip===3?'已完成模拟登机。':'请先完成值机及安检。',[['查看行程',itinerary]])
  break
 case 'board':
  modal('出发航班　Departures','<table>'+['21:00 GM201 上海 B253 登机','21:10 GM205 北京 B243 登机','21:20 GM209 杭州 B172 值机','21:30 GM213 东京 A145 值机','21:40 GM217 成都 B259 值机','21:50 GM221 昆明 B267 值机','22:00 GM225 海口 B173 值机','22:10 GM229 新加坡 A136 值机','22:20 GM233 西安 B241 值机'].map(t=>'<tr><td>'+t.split(' ').join('</td><td>')+'</td></tr>').join('')+'</table><p>仅为模拟数据，不提供实时航班信息。</p>',[['我的行程',itinerary]]);break
 case 'seat':stand=[x,y,yaw,pitch];sit=true;x=s.x-.09*sin(s.a);y=s.y+.09*cos(s.a);yaw=s.a+pi;pitch=.02;keys.clear();toast('已坐下　·　按 E 起身');break
 case 'lift':
  pop(name,f+'F　'+labels[f]+'　→　'+s.to+'F　'+labels[s.to],[['乘梯至 '+s.to+'F',()=>{jump(s.to,s.x,s.y+3.31,pi,.025);toast('已到达 '+f+'F　'+labels[f]);if(trip===2&&f===2)guide()}]]);break
 case 'shop':
  pop(name,'选择一件体验物品。场景中不会产生实际订单或费用。',(s.store==='coffee'?['拿铁','冰美式']:s.store==='tea'?['虾饺','乌龙茶']:s.store==='book'?['旅行杂志','明信片']:['颈枕','行李牌']).map(u=>[u,()=>{drink=u;toast('已领取'+u+'　·　可在登机牌中查看')}]))
  break
 case 'sky':toast(env.stage()?'天空舞台　·　灯球表演已开启':'天空舞台　·　灯球表演已暂停');break
 case 'bag':
  if(s.belt!==35)pop(name,'您的模拟行李在 35 号转盘。',[['前往 35 号转盘',()=>go(place[1][0],1)]])
  else if(bag)toast('行李已经领取')
  else pop(name,'行李标识 GM 201　·　橙色拉杆箱',[['确认提取',()=>{bag=true;toast('行李已领取　·　祝您旅途愉快')}]]);break
 case 'door':pop(name,'当前为室内漫游范围，可用地图前往其他出入口、值机岛或登机口。',[['查看地图',map]]);break
 case 'walkway':pop(name,'可搭乘步道到达另一端。',[['前往另一端',()=>jump(f,s.x,s.end,s.a,.035)]]);break
 }
}
function hud(){
 const wing=Math.abs(x)>279?(x<0?'西':'东')+(y< -157?'六':y>421?'四':y>95&&y<215?'五':'')+'指廊':y< -116?'北指廊':f===3&&y< -46?'安检后区域':f===3&&Math.abs(x)<43&&y>19&&y<55?'天空舞台':labels[f]
 el('loc').textContent='白云机场 T2　'+f+'F · '+wing
 el('step').textContent='GM 201　 /　'+['前往值机','国内安检','B253 登机','已登机'][trip]
 let best=Infinity;focus=null
 for(let s of queues[f]){
  const u=s.x-x,v=s.y-y,d=hypot(u,v)
  if(d>({sky:12,gate:6,shop:6,board:6,seat:2.85,bag:6,sec:5,door:5}[s.t]||4.8))continue
  let dot=(u*sin(yaw)-v*cos(yaw))/(d+.001)
  if(dot<.51&&s.t!=='sky')continue
  if(s.t!=='sky'&&s.t!=='seat'&&(-u*sin(s.a)+v*cos(s.a))>.28)continue
  let w=d*(1.28-dot)
  if(w<best){best=w;focus=s}
 }
 let action=sit?'起身':focus?({check:'办理值机',gate:'查看登机口',board:'查询航班',shop:'选购',sky:'切换灯光表演',seat:'坐下',bag:'查找行李',lift:'乘梯',door:'查看入口',walkway:'乘坐',sec:'核验'}[focus.t]+'　·　'+focus.n):''
 el('focus').style.display=action?'block':'none';el('focus').innerHTML='<kbd>E</kbd>　'+action
 el('scope').style.background=action?'#ffdc78':'white'
 if(route.length){
  while(route.length&&hypot(x-route[0][0],y-route[0][1])<(route.length===1?1.72:1.04))route.shift()
  if(route.length){
   const [a,b]=route[0],ang=Math.atan2(a-x,y-b)-yaw
   el('target').innerHTML='<b style="transform:rotate('+ang+'rad)">↑</b>'+destination+'　·　沿金线前行'
  }else{el('target').innerHTML='';toast('已到达 '+destination)}
 }else el('target').innerHTML=''
 radar(el('radar'),false,f)
}
function wire(){
 addEventListener('resize',fit)
 for(let d of [panel,picker])d.querySelector('.close').onclick=()=>d.close()
 el('tour').onclick=tour;el('end').onclick=stopTour;el('open').onclick=el('radar').onclick=map;el('ticket').onclick=itinerary;el('night').onclick=()=>{light=env.light();el('night').textContent=light?'日间':'雨夜'}
 el('focus').onclick=interact
 el('help').onclick=()=>modal('漫游操作','<p>W A S D 行走，Shift 快走。拖动画面环视，单击可锁定鼠标，Esc 解除。将视线对准附近的设施，按 E 或点击提示互动。触屏可用左下角方向键。</p><p>M 打开地图，数字 1–4 切换楼层。按 H 隐藏界面，按 G 获取当前行程的步行指引。点击登机牌可直接前往下一站。</p><p>本场景根据公开导览图和照片近似搭建，仅供交互演示。请勿用于机场现场导航。</p>',[['体验值机',()=>go(place[3][1],3)],['返回漫游',()=>{}]])
 el('map').onclick=e=>{
  const b=e.currentTarget.getBoundingClientRect(),s=Math.min(b.width/760,b.height/680)
  const a=(e.clientX-b.x-b.width/2)/s/.661,t=(e.clientY-b.y-b.height/2)/s/.661+113
  if(!jump(viewF,a,t))el('mnote').textContent='请点击楼层轮廓内的其他位置'
 }
 document.addEventListener('keydown',e=>{
  if(playing){stopTour();return}
  if(e.code==='KeyT'){tour();return}
  if(e.code==='KeyM'&&!e.repeat){map();return}
  if(picker.open||panel.open)return
  keys.add(e.code)
  if(e.repeat)return
  if(e.code==='KeyE')interact()
  if(e.code==='KeyG')guide()
  if(e.code==='KeyH'){$('.hud').style.display=(hide=!hide)?'none':''}
  if(/^Digit[1-4]$/.test(e.code)){let k=+e.code.at(-1);go(place[k][0],k)}
 })
 addEventListener('blur',()=>keys.clear());addEventListener('keyup',e=>keys.delete(e.code))
 let drag,travel
 cv.onpointerdown=e=>{if(playing){stopTour();return}if(!document.pointerLockElement){drag=[e.clientX,e.clientY];travel=0;cv.setPointerCapture(e.pointerId)}}
 document.addEventListener('pointermove',e=>{
  if(!drag&&!document.pointerLockElement||picker.open||panel.open)return
  let a=drag?e.clientX-drag[0]:e.movementX,b=drag?e.clientY-drag[1]:e.movementY
  if(drag){drag=[e.clientX,e.clientY];travel+=Math.abs(a)+Math.abs(b)}
  yaw+=a*(drag?.004:.00225);pitch=T.MathUtils.clamp(pitch-b*(drag?.004:.00225),-1.43,1.48)
 })
 cv.onpointerup=e=>{const click=drag&&travel<4;drag=null;if(click&&e.pointerType==='mouse')cv.requestPointerLock?.()?.catch(()=>{})}
 cv.onpointercancel=()=>drag=null
 document.querySelectorAll('[data-k]').forEach(b=>{b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys.add(b.dataset.k)};b.onpointerup=b.onlostpointercapture=()=>keys.delete(b.dataset.k)})
}
// Raster search on walkable floor minus inflated fixture footprints, then visibility simplification.
function guide(){
 if(route.length){route=[];toast('已取消步行指引');return}
 if(trip===3){itinerary();return}
 const [k,pt]=next()
 if(k!==f){toast('当前目标位于 '+k+'F，请乘梯或用登机牌快速前往');return}
 const W=1150,H=960,X=575,Y=360
 const c=document.createElement('canvas');c.width=W;c.height=H
 const g=c.getContext('2d',{willReadFrequently:true})
 g.translate(X+.5,Y+.5);g.fillStyle='white';g.fill(inside[f],'evenodd');g.fillStyle='black'
 for(const [a,b,w,h,r] of data.obstacles[f]){
  g.save();g.translate(a,b);g.rotate(r);g.fillRect(-w/2-.38,-h/2-.38,w+.76,h+.76);g.restore()
 }
 let pix=g.getImageData(0,0,W,H).data
 const q=new Int32Array(W*H),parents=new Int32Array(W*H)
 let start=Math.round(x)+X+(Math.round(y)+Y)*W,end=Math.round(pt[1])+X+(Math.round(pt[2])+Y)*W
 q[0]=start;parents[start]=-1
 function ok(i){return pix[4*i]>152&&pix[4*i+3]>208}
 for(let t=0,tail=1;t<tail&&!parents[end];t++){
  let u=q[t];for(let step of [1,-1,W,-W]){
   let v=u+step;if(!parents[v]&&(v===end||ok(v))){parents[v]=u;q[tail++]=v}
  }
 }
 if(!parents[end]){toast('这两处在本层没有连通的步道，请用登机牌定位');return}
 let pts=[]
 for(let i=end;i!==start;i=parents[i])pts.push([i%W-X,Math.floor(i/W)-Y])
 pts.reverse()
 function clear(a,b){
  const dx=b[0]-a[0],dy=b[1]-a[1],mx=(a[0]+b[0])*.5,my=(a[1]+b[1])*.5
  for(const o of blocks[f]){
   const rx=mx-o[0],ry=my-o[1],c=o[4],s=o[5],w=o[2]+.035,h=o[3]+.035
   if(Math.abs(rx)>w+h+Math.abs(dx)*.5||Math.abs(ry)>w+h+Math.abs(dy)*.5)continue
   const u=rx*c+ry*s,v=ry*c-rx*s,du=dx*c+dy*s,dv=dy*c-dx*s
   if(Math.abs(u)>w+Math.abs(du)*.5||Math.abs(v)>h+Math.abs(dv)*.5)continue
   if(Math.abs(du*v-dv*u)<=h*Math.abs(du)+w*Math.abs(dv))return false
  }
  let len=Math.ceil(hypot(b[0]-a[0],b[1]-a[1])*2)
  for(let i=1;i<len;i++){
   let z=Math.round(a[0]+(b[0]-a[0])*i/len)+X+(Math.round(a[1]+(b[1]-a[1])*i/len)+Y)*W
   if(!ok(z))return false
  }return true
 }
 let prev=[x,y]
 for(let i=0;i<pts.length;){
  let t=i+1
  while(t<pts.length&&t-i<24&&clear(prev,pts[t]))t++
  prev=pts[t-1];route.push(prev);i=t
 }
 destination=pt[0]
 if(!route.length)toast('已到达 '+destination)
}
start().catch(e=>{console.error(e.stack);el('progress').textContent='请使用新版 Chrome 并启用硬件加速。'+e.message})
