const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training')
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1120,height:800}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.setDefaultTimeout(4000)
  const go=name=>p.goto(pathToFileURL(path.join(root,name+'.html')).href)
  await go('six-review-replay-700')
  const old=await p.evaluate(()=>data)
  await go('six-review-extremities-701')
  assert.deepEqual(await p.evaluate(()=>data.rows.slice(0,700)),old.rows)
  assert.deepEqual(await p.evaluate(pin=>data.membership[pin],old.pin),old.rows.map(r=>r.key).sort())
  assert.equal(await p.inputValue('#mode'),'fabric')
  assert.equal(await p.locator('#key').textContent(),'bugs/inat-photo-728420970')
  await p.evaluate(async()=>{for(const src of [list[idx].url,list[idx].original]){
   const im=new Image();im.src=src;await im.decode()
  }})
  assert.deepEqual(await p.locator('#view rect').evaluate(r=>['x','y','width','height'].map(k=>Number(r.getAttribute(k)))),[209,35,264,288])
  assert.ok(await p.isHidden('#layers'))
  await p.screenshot({path:path.join(root,'extremities-701.png')})
  for(const [mode,n] of Object.entries({newbugs:15,longlegs:9,confuser:6,change:38,all:701,focus:5,fabric:1})){
   await p.selectOption('#mode',mode)
   assert.equal(await p.locator('#jump option').count(),n)
  }
  await p.selectOption('#decision','unsure')
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
  assert.equal(download.suggestedFilename(),'six-review-extremities-701.json')
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()
