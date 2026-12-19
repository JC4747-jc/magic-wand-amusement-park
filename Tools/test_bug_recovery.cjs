const {chromium}=require('playwright'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training/bugs-review-20261219')
 const file=path.resolve('Reports/bugs-recovery-20261219/proposals.json')
 const doc=JSON.parse(fs.readFileSync(file,'utf8'))
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1250,height:820}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  await p.goto(pathToFileURL(path.join(root,'recovery.html')).href)
  assert.equal(await p.locator('#list option').count(),7)
  for(let i=0;i<7;i++){
   await p.selectOption('#list',{index:i})
   const key=await p.evaluate(async()=>{
    const image=new Image()
    image.src=el('photo').getAttribute('href')
    await image.decode()
    if(image.width!==640||image.height!==480)throw Error(row.key)
    return row.key
   })
   const bounds=await p.locator('#marks rect').evaluate(m=>{
    const b=m.getBBox()
    return [b.x,b.y,b.x+b.width,b.y+b.height]
   })
   assert.deepEqual(bounds,doc.edits[key].boxes[0][1])
   await p.locator('#view').screenshot({path:path.join(root,'check-'+key+'.png')})
  }
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#download')])
  assert.deepEqual(JSON.parse(fs.readFileSync(await download.path(),'utf8')),doc)
  await p.goto(pathToFileURL(path.join(root,'review.html')).href)
  await p.setInputFiles('#file',file)
  await p.waitForFunction(()=>Object.keys(edits).length===20,null,{timeout:4000})
  assert.deepEqual(await p.evaluate(()=>JSON.parse(JSON.stringify(edits))),doc.edits)
  assert.deepEqual(errors,[])
  console.log('7 overlays, 20 decisions, exact export and reload OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
