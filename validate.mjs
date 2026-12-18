import fs from 'node:fs'
import {chromium} from 'playwright'
import assert from 'node:assert/strict'
import {shot} from './tour.js'
const data=JSON.parse(fs.readFileSync('assets/walk.json'))
const b=await chromium.launch({channel:'chrome'})
try{
 const p=await b.newPage()
 await p.context().setOffline(true)
 const shots=Array.from({length:840},(_,i)=>shot(i/24))
 // Execute the actual location and interaction logic on an offline test page.
 let js=fs.readFileSync('viewer.js','utf8').replace(/^import .+$/gm,'').split('start().catch')[0]
 let parts=fs.readFileSync('shell.html','utf8').split('<script')[0]
 await p.setContent(parts)
 const result=await p.evaluate(({js,data,shots})=>{
   const T={Scene:class{},PerspectiveCamera:class{}}
   return eval(js+`
   env={level(){}}
   const errors=[],stats={gates:0,lifts:0,frames:0,sites:0,paths:0}
   for(let [k,name,v,a,b] of shots){
    if(!valid(a,b,k))errors.push(['camera',name,a,b]);stats.frames++
   }
   for(let s of data.spots){
    if(!['gate','lift'].includes(s.t))continue
    let u=s.x-3.74*sin(s.a),v=s.y+3.74*cos(s.a)
    if(!valid(u,v,s.f))errors.push(['blocked',s.n])
    jump(s.f,u,v,s.a,.12);hud()
    if(focus?.n!==s.n)errors.push([s.n,focus?.n])
    if(s.t==='lift'&&!data.spots.find(o=>o.f===s.to&&o.to===s.f&&o.x===s.x&&o.y===s.y))errors.push(['lift pair',s.n])
    stats[s.t+'s']++
   }
   for(let k=1;k<=4;k++)for(let pt of place[k]){
    go(pt,k);hud();stats.sites++
    if(f!==k||!valid(x,y,k)||hypot(x-pt[1],y-pt[2])>.45)errors.push(['site',pt[0],x,y])
   }
   for(let [state,k,pt] of [[0,3,0],[1,3,1],[2,3,4],[2,2,2]]){
    trip=state;go(place[k][pt],k)
    if(pt===4)y=-49
    guide()
    if(!route.length)errors.push(['missing route',state,k])
    let a=x,b=y
    for(let [u,v] of route){
     const len=Math.ceil(hypot(a-u,b-v)*6)
     for(let j=0;j<len;j++){
      if(!valid(a+(u-a)*j/len,b+(v-b)*j/len)){errors.push(['route collision',state,k,a,b,u,v]);break}
     }
     a=u;b=v
    }
    stats.paths++
   }
   ;({errors,stats})`)
 },{js,data,shots})
 console.log(JSON.stringify(result));assert.deepEqual(result.errors,[])
}finally{await b.close()}
