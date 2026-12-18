import {chromium} from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
const p=await b.newPage({viewport:{width:1100,height:630}})
p.on('pageerror',m=>console.log('ERROR',m.message))
await p.context().setOffline(true)
await p.goto(new URL('GateMate-T2-Walk.html',import.meta.url).href)
await p.waitForSelector('[data-ready=yes]')
await p.locator('#tour').click({timeout:3500}).catch(()=>p.keyboard.press('t'))
let old=''
await p.waitForTimeout(320)
for(let i=0;i<98;i++){
 let [n,v,mode]=await p.evaluate(()=>[document.getElementById('chapter').textContent,Number(document.getElementById('view').style.opacity),document.getElementById('cinema').style.display])
 if(mode==='none'){console.log('returned');break}
 if(old!==n&&v>.9){
  old=n;console.log(n)
  await p.waitForTimeout(1250)
  await p.screenshot({path:'preview/tour-'+n.trim().slice(0,2).trim()+'.jpg',quality:93})
 }
 await p.waitForTimeout(370)
}
assert(old.includes('西五'))
await p.keyboard.down('w');await p.waitForTimeout(720);await p.keyboard.up('w')
await p.mouse.move(269,256);await p.mouse.down();await p.mouse.move(431,332);await p.mouse.up();await p.keyboard.press('g')
await p.waitForTimeout(700)
console.log('moved',await p.locator('#target').textContent())
await p.screenshot({path:'preview/walking.jpg'})
}finally{await b.close()}
