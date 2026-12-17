// Runs only on the synthetic loopback page. Uses a fresh browser context.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
 try{
 const p=await browser.newPage({viewport:{width:920,height:640}});
 const errors=[];p.on('pageerror',e=>errors.push(String(e)))
 await p.goto(pathToFileURL(path.resolve(process.argv[2])).href)
 await p.waitForFunction(()=>ready)
 assert.equal(await p.evaluate(()=>d.source),'editor_synthetic')
 const b=await p.locator('canvas').boundingBox()
 const draw=async()=>{
 await p.mouse.move(b.x+b.width*.75,b.y+b.height*.75)
 await p.mouse.down()
 await p.mouse.move(b.x+b.width*.25,b.y+b.height*.25,{steps:5})
 await p.mouse.up()
 }
 await draw()
 assert.equal(await p.isDisabled('#negative'),true)
 await p.click('#undo')
 await draw()
 await p.click('#next')
 await p.waitForFunction(()=>ready&&i===1)
 await p.click('#hold')
 await p.reload()
 await p.waitForFunction(()=>ready)
 const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
 const raw=fs.readFileSync(await dl.path()),doc=JSON.parse(raw)
 assert.deepEqual(doc.rows[0].boxes,[[0,16,12,48,36]])
 assert.equal(doc.rows[1].state,'hold')
 assert.deepEqual(errors,[])
 fs.writeFileSync(process.argv[3],raw,{flag:'wx'})
 console.log('PASS reverse drag, undo, hold, persistence, export')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

