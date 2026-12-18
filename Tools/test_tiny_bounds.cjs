const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1024,height:720}})
  p.setDefaultTimeout(4000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  const root=path.resolve('.codex-tmp/yolo-training')
  await p.goto(pathToFileURL(path.join(root,'six-review-tiny.html')).href)
  assert.equal(await p.locator('#jump option').count(),3)
  for(let i=0;i<3;i++){
   await p.selectOption('#jump',{index:i})
   await p.click('#zoom')
   await p.evaluate(async()=>{const im=new Image();im.src=list[idx].url;await im.decode()})
   assert.equal(await p.locator('#reason').textContent(),await p.evaluate(()=>list[idx].prompt))
   for(const mode of ['gt','before']){
    if(mode==='before')await p.click('#compare')
    assert.equal(await p.isDisabled('#decision'),mode==='before')
    assert.equal(await p.evaluate(mode=>{
     const [x,y,X,Y]=list[idx][mode][0][1]
     const rect=document.querySelector('#view rect')
     return [x,y,X-x,Y-y].every((v,i)=>Math.abs(v-Number(rect.getAttribute(['x','y','width','height'][i])))<.001)
    },mode),true)
    await p.locator('#view').screenshot({path:path.join(root,'tiny-'+i+'-'+mode+'.png')})
   }
   await p.click('#compare')
  }
  for(const [mode,count] of Object.entries({spiders:2,tiny:10,change:23,all:686})){
   await p.selectOption('#mode',mode)
   assert.equal(await p.locator('#jump option').count(),count)
  }
  assert.deepEqual(errors,[])
  console.log('PASS 6 box views, mode isolation, counts')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
