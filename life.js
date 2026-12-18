// Lightweight procedural actors. Shapes are batched by primitive for mobile GPUs.
import * as T from 'three'
export function life(scene){
 const light=new T.HemisphereLight(0xfff9eb,0x919fbb,1.73)
 const fill=new T.DirectionalLight(0xfff4dc,1.78);fill.position.set(6,9,3);scene.add(light,fill)
 function batch(geo,mat=new T.MeshStandardMaterial({roughness:.71})){
  const ob=new T.InstancedMesh(geo,mat,3500);ob.frustumCulled=false;ob.count=0;ob.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(ob);return ob
 }
 const ball=batch(new T.SphereGeometry(.5,10,7)),box=batch(new T.BoxGeometry()),rod=batch(new T.CylinderGeometry(.43,.52,1,9)),shade=batch(new T.PlaneGeometry(),new T.MeshBasicMaterial({transparent:true,opacity:.43,depthWrite:false}))
 const c=document.createElement('canvas');c.width=c.height=64
 const g=c.getContext('2d'),gradient=g.createRadialGradient(32,32,1,32,32,32)
 gradient.addColorStop(0,'#010715');gradient.addColorStop(.6,'#01071577');gradient.addColorStop(1,'#01071500')
 g.fillStyle=gradient;g.fillRect(0,0,64,64);shade.material.map=new T.CanvasTexture(c)
 const o=new T.Object3D(),group=new T.Object3D(),color=new T.Color(),matrix=new T.Matrix4()
 const vector=new T.Vector3(),up=new T.Vector3(0,1,0)
 function part(m,col,a,h,b,w,H,d,r=0,rot=0){
  let n=m.count++
  o.position.set(a,h,b);o.rotation.set(r,0,rot);o.scale.set(w,H,d);o.updateMatrix()
  m.setMatrixAt(n,matrix.multiplyMatrices(group.matrix,o.matrix));m.setColorAt(n,color.set(col))
 }
 function link(col,a,h,b,u,v,w,width){
  let n=rod.count++;o.position.set((a+u)/2,(h+v)/2,(b+w)/2)
  vector.set(u-a,v-h,w-b)
  o.scale.set(width,vector.length()+width*.22,width);o.quaternion.setFromUnitVectors(up,vector.normalize())
  o.updateMatrix();rod.setMatrixAt(n,matrix.multiplyMatrices(group.matrix,o.matrix));rod.setColorAt(n,color.set(col))
 }
 function base(a,h,b,ang,size=1){group.position.set(a,h,b);group.rotation.y=ang;group.scale.setScalar(size);group.updateMatrix()}
 function suitcase(k,x,z,handle){
  part(box,k,x,.37,z,.41,.59,.264)
  for(const s of [-1,1]){
   part(box,0x222229,x,.37,z+s*.132,.377,.58,.012)
   part(box,k,x,.37,z+s*.137,.354,.552,.014)
   for(let i=-2;i<=2;i++)part(box,k,x+.068*i,.37,z+s*.144,.018,.48,.01)
   part(rod,0x191b28,x+s*.149,.041,z,.082,.083,.082)
   if(handle)part(rod,0x9097ab,x+.07*s,.763,z,.014,.216,.014)
  }
  part(box,0x21212b,x,handle?.877:.683,z,.184,.034,.036)
  part(box,0xf0e6d8,x+.08,.597,z-.15,.063,.129,.01)
 }
 const cloth=[0x24354b,0xeca078,0x232432,0xddddda,0xeee0c9,0x7a4340,0x50525c,0x476176,0xb3b0a2,0x2a2b30,0x3d584e]
 const cases=[0x803436,0x6a7280,0x243c54,0x292633,0x8d6340,0x4f6266]
 function human(i,x,z,a,t){
  const k=cloth[i%cloth.length],tr=[0x1b2029,0x3e4858,0x2c3850,0x786859][i%4],skin=[0xb88364,0xe0b394,0xdeb096][i%3],hair=i%4?0x211d1d:0x423229,sex=i%2,step=Math.sin(t),b=.034*Math.cos(t*2),waist=.904+b
  const coat=i%7===2
  base(x,0,z,a,.935+((i*17)%13)/100)
  part(shade,0x141821,0,.018,0,1.27,1.75,1,-Math.PI/2)
  part(ball,tr,0,waist,0,.347,.278,.225)
  part(rod,k,0,waist+.275,-.012,.385-sex*.044,.481,.252,.043)
  part(ball,k,0,waist+.458,-.026,.457-sex*.05,.165,.23)
  if(coat)part(rod,k,0,.89,0,.42,.426,.308)
  part(rod,skin,0,waist+.557,-.027,.111,.157,.116)
  part(ball,skin,0,waist+.71,-.05,.173,.233,.199)
  part(ball,hair,0,waist+.771,-.02,.194,.164,.216)
  part(ball,hair,0,waist+.708,.033,.178,.177,.119)
  if(sex)part(ball,hair,0,waist+.61,.075,.195,.33,.12,-.31)
  part(ball,skin,0,waist+.691,-.146,.032,.047,.026)
  for(const s of [-1,1]){
   part(ball,0x332228,.036*s,waist+.724,-.14,.024,.009,.006)
   part(ball,skin,.085*s,waist+.694,-.027,.026,.047,.03)
   let dx=s*.088,heel=s*step*.292,raise=Math.max(0,s*Math.cos(t)),knee=.49+raise*.052,kz=heel*.49-.065-raise*.111
   link(tr,dx,waist,0,dx,knee,kz,.162);link(tr,dx,knee,kz,dx,.101+.143*raise,heel,.123)
   part(ball,i%4===1?0xd8d7d2:0x161822,dx,.066+.146*raise,heel-.038,.12,.107,.271,raise*-.45)
   let arm=s<0?-.205*step:.172,el=s*.233
   link(k,s*(.178-sex*.021),waist+.442,-.027,el,waist+.168,arm*.6,.122)
   link(k,el,waist+.168,arm*.6,s*.264,waist-.051,arm-.074,.097)
   part(ball,skin,s*.264,waist-.07,arm-.074,.078,.132,.087)
  }
  if(i%3!==1){
   part(box,0x242935,0,waist+.262,.149,.308,.41,.123)
   part(ball,0x323644,0,waist+.266,.193,.311,.41,.125)
  }
  if(i%4!==0)suitcase(cases[i%6],.331,.19,true)
 }
 const paths=[]
 for(let i=0;i<12;i++){
  for(let j=0;j<3;j++)paths.push([3,-192.5+i*35+j*1.5-1.5,58,-192.5+i*35+j*1.5-1.5,145])
  paths.push([3,-210,139+i*.38,210,139+i*.38])
  paths.push([3,-206,30+i*1.6,201,30+i*1.6])
  paths.push([1,-211,60+.5*i,210,60+.5*i])
  paths.push([4,-215,-17.5+i*.31,215,-17.5+i*.31])
  for(let f of [2,3]){
   let dir=f===2?-1:1
   paths.push([f,dir*370,153.5+i*.34,dir*517,153.5+i*.34])
   paths.push([f,dir*370,501+i*.34,dir*515,501+i*.34])
   paths.push([f,dir*(291+i*.24),190,dir*(291+i*.24),457])
  }
 }
 const all=[ball,rod,box,shade]
 return function update(f,cam,t,picked){
  for(let m of all)m.count=0
  paths.forEach(([k,u,v,a,b],i)=>{
   if(f!==k)return
   let l=Math.hypot(a-u,b-v),progress=(t*(1.15+(i%6)*.051)/l+i*.618033)%2
   let v1=1-Math.abs(1-progress),X=u+(a-u)*v1,Y=v+(b-v)*v1
   if(Math.hypot(cam.x-X,cam.z-Y)>67)return
   human(i,X,Y,Math.atan2(u-a,v-b)+(progress>1?Math.PI:0),t*(4.38+.14*(i%6))+i*2)
  })
  if(f===1&&!picked){
   const a=Math.sin(t*.49)*.87
   base(-125+3.77*Math.sin(a),.59,40+3.77*Math.cos(a),a);suitcase(0xec8522,0,0,false)
  }
  for(let m of all){m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}
 }
}
