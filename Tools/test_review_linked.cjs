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
  await go('six-review-extremities-701')
  const old=await p.evaluate(()=>data)
  await p.selectOption('#decision','unsure')
  const download=async()=>{
   const [d]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
   return await d.path()
  }
  const prior=await download()
  await go('six-review-linked-713')
  assert.deepEqual(await p.evaluate(()=>data.rows.slice(0,701)),old.rows)
  await p.setInputFiles('#file',prior)
  await p.waitForFunction(()=>Object.keys(entries).length===1)
  assert.equal(await p.inputValue('#mode'),'linked')
  for(let i=0;i<12;i++){
   await p.selectOption('#jump',{index:i})
   const row=await p.evaluate(async()=>{
    const im=new Image(),r=list[idx];im.src=r.url;await im.decode()
    if(im.width!==r.size[0]||im.height!==r.size[1])throw Error(r.key)
    return r
   })
   assert.equal(await p.isVisible('#sibling'),row.paired)
   const rects=await p.locator('#view rect').evaluateAll(rs=>rs.map(r=>['x','y','width','height'].map(k=>Number(r.getAttribute(k)))))
   assert.deepEqual(rects,row.gt.map(([, [x,y,X,Y]])=>[x,y,X-x,Y-y]))
   if(row.paired)await p.screenshot({path:path.join(root,'linked-'+row.profile+'.png')})
  }
  for(const [mode,n] of Object.entries({all:713,change:50,focus:5,linked:12,paired:2})){
   await p.selectOption('#mode',mode)
   assert.equal(await p.locator('#jump option').count(),n)
  }
  await p.selectOption('#profile','plant')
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
  assert.equal(await p.inputValue('#decision'),'unsure')
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()
