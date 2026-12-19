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
  await go('six-review-context-728')
  const old=await p.evaluate(()=>data)
  await p.selectOption('#decision','unsure')
  const download=async()=>{
   const [d]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
   return await d.path()
  }
  const prior=await download()
  await go('six-review-legs-737')
  assert.deepEqual(await p.evaluate(()=>data.rows.slice(0,728)),old.rows)
  await p.setInputFiles('#file',prior)
  await p.waitForFunction(()=>Object.keys(entries).length===1)
  assert.equal(await p.inputValue('#mode'),'legs')
  for(const [mode,count] of [['legs',9],['crop9',9]]){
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
   if(mode==='legs')assert.equal(await p.textContent('#reason'),row.prompt)
   else assert.equal(row.profile,'plant')
   if((mode==='legs'&&i===5)||(mode==='crop9'&&i===7))
    await p.screenshot({path:path.join(root,'legs-review-'+mode+'.png')})
  }
  }
  await p.selectOption('#mode','legs')
  await p.selectOption('#decision','unsure')
  const updated=await download()
  await p.evaluate(()=>localStorage.clear())
  await p.reload()
  assert.equal(await p.evaluate(()=>Object.keys(entries).length),0)
  await p.setInputFiles('#file',updated)
  await p.waitForFunction(()=>Object.keys(entries).length===2)
  assert.equal(await p.inputValue('#decision'),'unsure')
  for(const [mode,n] of Object.entries({all:737,change:74,focus:5,linked:36,seat:8,paired:6})){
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
  assert.equal(Object.keys(doc.entries).length,4)
  await p.reload()
  await p.selectOption('#mode','paired')
  await p.selectOption('#jump',{index:4})
  assert.equal(await p.inputValue('#decision'),'unsure')
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()






