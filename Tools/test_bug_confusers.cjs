const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1024,height:720}})
  p.setDefaultTimeout(4000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  const root=path.resolve('.codex-tmp/yolo-training')
  await p.goto(pathToFileURL(path.join(root,'six-review-confusers-700.html')).href)
  for(const [mode,n] of Object.entries({newbugs:14,longlegs:8,confuser:6,change:37,all:700})){
   await p.selectOption('#mode',mode)
   assert.equal(await p.locator('#jump option').count(),n,mode)
   if(mode!=='newbugs')continue
   for(let i=0;i<n;i++){
    await p.selectOption('#jump',{index:i})
    await p.evaluate(async()=>{const im=new Image();im.src=list[idx].url;await im.decode()})
    assert.equal(await p.locator('#reason').textContent(),await p.evaluate(()=>list[idx].prompt))
    assert.equal(await p.locator('#view rect').count(),+(i<8))
    if(i<8)assert.ok(await p.evaluate(()=>{
     const [x,y,X,Y]=list[idx].gt[0][1],rect=document.querySelector('#view rect')
     return [x,y,X-x,Y-y].every((v,j)=>Math.abs(v-Number(rect.getAttribute(['x','y','width','height'][j])))<.001)
    }))
    if(i<=8)await (i===8?p:p.locator('#view')).screenshot({path:path.join(root,'confuser-qa-'+i+'.png')})
   }
  }
  assert.deepEqual(errors,[])
  console.log('PASS')
 }finally{await browser.close()}
})()
