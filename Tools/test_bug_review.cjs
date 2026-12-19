const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1250,height:820}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  const root=path.resolve('.codex-tmp/yolo-training/bugs-review-20261219')
  await p.goto(pathToFileURL(path.join(root,'review.html')).href)
  const results=await p.evaluate(async()=>{
   let counts=[],total=0
   for(const f of el('filter').options){
    el('filter').value=f.value;el('filter').dispatchEvent(new Event('change'))
    counts.push(el('list').length)
    for(const opt of el('list').options){
     el('list').value=opt.value;el('list').dispatchEvent(new Event('change'))
     if(row.prior&&(!el('revise').disabled||!el('negative').disabled||!el('keep').disabled))throw Error(row.key)
     if(f.value!=='all')continue
     for(const url of [el('photo').getAttribute('href'),el('original').href]){
      const im=new Image();im.src=url;await im.decode()
      const size=url.includes('/frames/')?[640,480]:row.size
      if(im.naturalWidth!==size[0]||im.naturalHeight!==size[1])throw Error(url)
     }
     const rects=[...document.querySelectorAll('#marks rect')]
     if(rects.length!==(row.gt||[]).length)throw Error(row.key)
     rects.forEach((rect,i)=>{
      const [x,y,X,Y]=row.gt[i][1]
      if(['x','y','width','height'].some((k,j)=>+rect.getAttribute(k)!==[x,y,X-x,Y-y][j]))throw Error('coordinates')
     })
     total+=rects.length
    }
   }
   return {total,counts}
  })
  assert.deepEqual(results,{total:33,counts:[50,6,19,2,23,3]})
  await p.selectOption('#filter','multi')
  await p.selectOption('#list',{label:await p.evaluate(()=>[...el('list').options].find(o=>o.text.includes('281400452')).label)})
  await p.waitForTimeout(150)
  await p.screenshot({path:path.join(root,'preview.png')})
  await p.click('#boxes button');await p.click('#remove')
  const xy=await p.evaluate(()=>[[289,24],[416,232]].map(([x,y])=>{
   const q=new DOMPoint(x,y).matrixTransform(v.getScreenCTM());return [q.x,q.y]
  }))
  await p.mouse.move(...xy[0]);await p.mouse.down();await p.mouse.move(...xy[1]);await p.mouse.up()
  assert.deepEqual(await p.evaluate(()=>boxes[1]),['Spider',[289,24,416,232]])
  await p.click('#revise');assert.match(await p.innerText('#status'),/理由/)
  await p.fill('#reason','自动化测试，不参与复核');await p.click('#revise')
  await p.selectOption('#filter','negative');await p.click('#keep')
  await p.selectOption('#filter','prior');await p.fill('#reason','自动化测试');await p.click('#hold')
  const event=p.waitForEvent('download');await p.click('#download')
  const dl=await event, file=path.join(root,'test-only.json')
  await dl.saveAs(file)
  await p.reload();await p.setInputFiles('#file',file)
  await p.waitForFunction(()=>Object.keys(edits).length===3)
  const bad=JSON.parse(fs.readFileSync(file,'utf8'))
  bad.edits['inat-photo-281400452'].boxes[0][1][0]=-1
  await p.setInputFiles('#file',{name:'bad.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(bad))})
  await p.waitForFunction(()=>el('status').textContent.includes('无效'))
  assert.equal(await p.evaluate(()=>edits['inat-photo-281400452'].boxes[0][1][0]),228)
  await p.setViewportSize({width:390,height:820})
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  assert.deepEqual(errors,[])
  console.log(results)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
