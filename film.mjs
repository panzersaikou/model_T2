import fs from 'node:fs'
import {chromium} from 'playwright'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
const file=process.argv[2],fps=24
const writer=spawn(file,['-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0','-vcodec','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-threads','3','-movflags','+faststart','GateMate-T2-35s.mp4'],{stdio:['pipe','inherit','inherit']})
try{
const p=await b.newPage({viewport:{width:1280,height:720}})
await p.context().setOffline(true)
p.on('pageerror',m=>console.log(m.message))
await p.addInitScript(()=>{
 let frame=0,start
 const canvas=document.createElement('canvas');canvas.width=1280;canvas.height=720
 const c=canvas.getContext('2d',{alpha:false})
 window.requestAnimationFrame=f=>{window.renderNext=f;return ++frame}
 window.capture=t=>{
   const cv=document.getElementById('view')
   if(!start){
    window.renderNext(performance.now());start=performance.now()
    document.getElementById('tour').click()
   }
   window.renderNext(start+t*1000)
   c.fillStyle='#050c1b';c.fillRect(0,0,1280,720)
   c.globalAlpha=Number(cv.style.opacity)
   c.drawImage(cv,0,0)
   const bg=c.createLinearGradient(0,460,0,720);bg.addColorStop(0,'#04122800');bg.addColorStop(1,'#041124d8')
   c.fillStyle=bg;c.fillRect(0,460,1280,260)
   c.fillStyle='#ffe3a1';c.font='bold 14px Arial';c.fillText('G A T E M A T E     /     C A N   T 2',60,599)
   c.fillStyle='white';c.font='600 33px PingFang SC';c.fillText(document.getElementById('chapter').textContent,60,646)
   c.fillStyle='#d6e1ec';c.font='17px PingFang SC';c.fillText('广州白云机场  ·  空间复原原型',987,648)
   c.globalAlpha=1
   return canvas.toDataURL('image/jpeg',.93).split(',')[1]
 }
})
await p.goto(new URL('GateMate-T2-Walk.html',import.meta.url).href)
await p.waitForFunction(()=>window.renderNext!==undefined,null,{polling:120})
let ms=Date.now()
for(let i=0;i<35*fps;i++){
 const buf=Buffer.from(await p.evaluate(t=>window.capture(t),i/fps),'base64')
 if(!writer.stdin.write(buf))await once(writer.stdin,'drain')
 if(i%24===0)console.log(i,'frames',Math.round((Date.now()-ms)*.001)+'s')
}
}finally{writer.stdin.end();await b.close()}
