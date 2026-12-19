const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url'),fs=require('fs')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training')
 const url=pathToFileURL(path.join(root,'six-review-replay-700.html')).href
 const src=path.resolve('Reports/six-win-compare-confusers-20261219-1')
 const rows=JSON.parse(fs.readFileSync(path.join(src,'comparison.json'))).rows
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 const errors=[]
 async function open(){
  const p=await browser.newPage({viewport:{width:1120,height:800}})
  p.setDefaultTimeout(4000)
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('dialog',async d=>{errors.push(d.message());await d.dismiss()})
  await p.goto(url)
  return p
 }
 try{
  const p=await open()
  await p.selectOption('#mode','focus')
  assert.deepEqual(await p.evaluate(()=>list.map(r=>r.key)),[4,7,8,10,12].map(i=>'bugs/'+rows[i].key))
  await p.selectOption('#mode','newbugs')
  for(const [i,r] of rows.entries()){
   await p.selectOption('#jump',{index:i})
   assert.ok(await p.isDisabled('#layer'))
   assert.equal(await p.locator('#view rect').count(),r.gt.length)
   await p.fill('#note','测试记录')
   assert.ok(await p.isDisabled('#layer'))
   await p.selectOption('#decision','unsure')
   assert.equal(await p.isVisible('#peer'),i===8)
   if(i===8){
    await p.click('#peer')
    await p.evaluate(()=>Promise.all(['left','right'].map(id=>el(id).decode())))
    await p.keyboard.press('ArrowLeft')
    assert.equal(await p.evaluate(()=>idx),8)
    await p.screenshot({path:path.join(root,'replay-pair.png')})
    await p.click('#pair button')
   }
   for(const mode of ['low','raw']){
    await p.selectOption('#layer',mode)
    assert.ok(await p.isDisabled('#note')&&await p.isDisabled('#decision'))
    const boxes=await p.locator('#view rect[stroke="#ffb559"]').evaluateAll(nodes=>nodes.map(n=>['x','y','width','height'].map(k=>Number(n.getAttribute(k)))))
    assert.equal(boxes.length,r[mode].length)
    r[mode].forEach(([name,score,[x,y,X,Y]],j)=>assert.ok(boxes[j].every((v,k)=>Math.abs(v-[x,y,X-x,Y-y][k])<.001)))
    if((i===10&&mode==='raw')||(i===4&&mode==='low')){
     await p.evaluate(async()=>{const im=new Image();im.src=list[idx].url;await im.decode()})
     await p.screenshot({path:path.join(root,'replay-'+i+'.png')})
    }
   }
   await p.selectOption('#layer','')
   await p.selectOption('#decision','')
   assert.ok(await p.isDisabled('#layer'))
   await p.selectOption('#decision','unsure')
   await p.selectOption('#layer','low')
  }
  await p.selectOption('#mode','all')
  assert.equal(await p.locator('#jump option').count(),700)
  assert.ok(await p.isHidden('#layers'))
  assert.equal(await p.locator('#view rect[stroke="#ffb559"]').count(),0)
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
  const file=await download.path()
  const data=JSON.parse(fs.readFileSync(file))
  assert.equal(Object.keys(data.entries).length,14)
  for(const entry of Object.values(data.entries))assert.deepEqual(Object.keys(entry).sort(),['decision','image','label','note'])
  const q=await open()
  await q.setInputFiles('#file',file)
  await q.waitForFunction(()=>Object.keys(entries).length===14)
  await q.selectOption('#mode','focus')
  assert.equal(await q.inputValue('#layer'),'')
  assert.equal(await q.inputValue('#decision'),'unsure')
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()
