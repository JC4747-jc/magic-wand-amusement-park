const {chromium}=require('playwright'),assert=require('assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1140,height:790}})
  p.setDefaultTimeout(5000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  const root=path.resolve('.codex-tmp/yolo-training')
  await p.goto(pathToFileURL(path.join(root,'six-review-spiders.html')).href)
  const n=()=>p.locator('#jump option').count()
  assert.equal(await n(),2)
  const zoom=async()=>{
   const view=await p.locator('#view').getAttribute('viewBox')
   assert.equal(view,'0 0 640 480')
   await p.click('#zoom')
   assert.equal(await p.locator('#view').getAttribute('viewBox'),await p.evaluate(()=>list[idx].zoom.join(' ')))
   assert.equal(await p.locator('#view rect').count(),await p.evaluate(()=>list[idx].gt.length))
   await p.evaluate(async()=>{const im=new Image();im.src=list[idx].url;await im.decode()})
  }
  for(let j=0;j<2;j++){
   await p.selectOption('#jump',{index:j})
   await zoom()
   assert.equal(await p.isVisible('#original'),j===0)
   await p.screenshot({path:path.join(root,'spider-review-'+j+'.png')})
  }
  for(const [mode,count] of Object.entries({tiny:10,change:20,plants:9,dining:3,all:686})){
   await p.selectOption('#mode',mode)
   assert.equal(await n(),count)
   if(mode==='tiny')for(let j=0;j<10;j++){
    await p.selectOption('#jump',{index:j})
    await zoom()
    await p.click('#zoom')
   }
   if(mode==='dining')assert.equal(await p.isVisible('#zoom'),false)
  }
  assert.deepEqual(errors,[])
  console.log('PASS Edge filters, 12 zoom checks, original link visibility')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
