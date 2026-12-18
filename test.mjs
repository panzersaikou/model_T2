import {chromium} from 'playwright'
import fs from 'node:fs'
const b=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
try{
const p=await b.newPage({viewport:{width:1366,height:800}})
p.on('pageerror',e=>console.log('err',e.message));p.on('console',m=>{if(m.type()!=='warning')console.log(m.type(),m.text().slice(0,1500))})
await p.context().setOffline(true)
await p.goto(new URL('GateMate-T2-Walk.html',import.meta.url).href)
await p.waitForSelector('[data-ready=yes]',{timeout:35000})
const snap=async n=>{await p.waitForTimeout(550);await p.screenshot({path:'preview/'+n+'.jpg',quality:92});console.log(n)}
await snap('welcome')
const key=t=>p.keyboard.press(t),pause=(s=380)=>p.waitForTimeout(s),click=async s=>{await p.getByText(s,{exact:true}).first().click({timeout:5000});await pause()},ui=async()=>console.log(await p.locator('#loc,#focus,#target,#notice').allTextContents())
const go=async(k,t)=>{await key('m');await p.locator('#levels button').nth(k-1).click();await p.locator('#places button').filter({hasText:t}).first().click();await pause(600);await ui()}
if(process.argv[2]){
 await key('g');await pause(500);await ui()
 await go(3,'H 岛');await snap('kiosk');await key('e');await click('确认值机');await snap('pass')
 await click('前往国内安检');await ui();await snap('security');await key('e');await click('模拟核验');await click('前往换乘 2F 电梯');await snap('lift');await key('e');await click('乘梯至 2F');await ui()
 await key('m');await snap('map');await click('B253 登机口');await ui();await snap('gate')
 await key('e');await click('扫描登机牌');await snap('success');await click('前往 35 号转盘');await ui();await snap('bag')
 await key('e');await click('确认提取');await ui()
 await go(4,'云间咖啡');await snap('food');await key('e');await click('拿铁');await ui()
 await go(3,'天空舞台');await snap('stage');await key('e');await ui()
 await go(3,'航班大屏');await snap('board');await go(3,'45 号门');await snap('door');await go(3,'人工柜台');await snap('desk')
 await go(2,'候机座椅');await key('e');await pause();await ui()
 await key('e'); await go(4,'A168')
}
}finally{await b.close()}
