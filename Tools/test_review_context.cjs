const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training')
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1120,height:800}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('dialog',async d=>{errors.push(d.message());await d.dismiss()})
  p.setDefaultTimeout(4000)
  const go=name=>p.goto(pathToFileURL(path.join(root,name+'.html')).href)
  await go('six-review-seat-721')
  const old=await p.evaluate(()=>data)
  await p.selectOption('#decision','unsure')
  const download=async()=>{
   const [d]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
   return await d.path()
  }
  const prior=await download()
  await go('six-review-context-728')
  assert.deepEqual(await p.evaluate(()=>data.rows.slice(0,721)),old.rows)
  await p.setInputFiles('#file',prior)
  await p.waitForFunction(()=>Object.keys(entries).length===1)
  assert.equal(await p.inputValue('#mode'),'context')
  for(const [mode,count] of [['context',7],['crop9',9]]){
  await p.selectOption('#mode',mode)
  assert.equal(await p.locator('#jump option').count(),count)
  for(let i=0;i<count;i++){
   await p.selectOption('#jump',{index:i})
   const row=await p.evaluate(async()=>{
    const im=new Image(),r=list[idx];im.src=r.url;await im.decode()
    if(im.width!==r.size[0]||im.height!==r.size[1])throw Error(r.key)
    return r
   })
   assert.equal(await p.isVisible('#sibling'),!!row.paired)
   const rects=await p.locator('#view rect').evaluateAll(rs=>rs.map(r=>['x','y','width','height'].map(k=>Number(r.getAttribute(k)))))
   assert.deepEqual(rects,row.gt.map(([, [x,y,X,Y]])=>[x,y,X-x,Y-y]))
   if(mode==='context')assert.equal(await p.textContent('#reason'),row.prompt)
   else assert.equal(row.profile,'plant')
   if((mode==='context'&&i===5)||(mode==='crop9'&&i===7))
    await p.screenshot({path:path.join(root,'review-'+mode+'.png')})
  }
  }
  for(const [mode,n] of Object.entries({all:728,change:65,focus:5,linked:27,seat:8,paired:6})){
   await p.selectOption('#mode',mode)
   assert.equal(await p.locator('#jump option').count(),n)
  }
  await p.selectOption('#profile','plant')
  await p.selectOption('#jump',{index:2})
  await p.fill('#note','plant test')
  await p.selectOption('#decision','fix')
  await p.click('#sibling')
  assert.equal(await p.evaluate(()=>list[idx].profile),'room')
  assert.equal(await p.inputValue('#note'),'')
  await p.selectOption('#decision','unsure')
  await p.click('#sibling')
  assert.equal(await p.inputValue('#note'),'plant test')
  assert.equal(await p.inputValue('#decision'),'fix')
  const doc=JSON.parse(fs.readFileSync(await download()))
  assert.equal(Object.keys(doc.entries).length,3)
  await p.reload()
  await p.selectOption('#mode','paired')
  await p.selectOption('#jump',{index:4})
  assert.equal(await p.inputValue('#decision'),'unsure')
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()




