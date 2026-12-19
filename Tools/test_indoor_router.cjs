const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training')
 const b=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await b.newPage({viewport:{width:1160,height:810}})
  const errors=[],dialogs=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('dialog',async d=>{dialogs.push(d.message());await d.dismiss()})
  p.setDefaultTimeout(4000)
  const go=v=>p.goto(pathToFileURL(path.join(root,'indoor-'+v+'-review.html')).href)
  await go('hard')
  const previous=await p.evaluate(()=>data.pin)
  await go('revised')
  const audit=JSON.parse(fs.readFileSync('Reports/indoor-router-20261219/replies.json'))
  const rows=await p.evaluate(()=>data.rows)
  assert.equal(rows.length,9)
  let boxes=0,layers=0
  for(const [i,r] of rows.entries()){
    await p.selectOption('#jump',String(i))
    const [profile,key]=r.key.split('/')
    await p.evaluate(async()=>{let im=new Image();im.src=document.querySelector('#view image').getAttribute('href');await im.decode()})
    assert.equal(await p.isDisabled('#layer'),true)
    boxes+=await p.locator('#view rect').count()
    if(r.key==='room/commons-41713321'||r.key==='plant/commons-104812612'){
      await p.screenshot({path:path.join(root,'revised-'+profile+'.png')})
    }
    await p.selectOption('#decision','unsure')
    assert.equal(await p.locator('#layer option').nth(3).isDisabled(),profile==='plant')
    for(const tag of profile==='room'?['configured','candidate','candidate-32']:['configured','candidate']){
      await p.selectOption('#layer',tag)
      const pred=audit.profiles[profile][tag].frames[key].pred
      assert.equal(await p.locator('#boxes .pred').count(),pred.length)
      assert.equal(await p.isDisabled('#decision'),true)
      layers++
      if(tag==='candidate-32'&&key==='commons-81976269')await p.screenshot({path:path.join(root,'revised-cap.png')})
    }
  }
  assert.equal(boxes,50)
  assert.equal(layers,25)
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
  const file=await download.path()
  assert.equal(download.suggestedFilename(),'indoor-revised-review.json')
  await p.evaluate(()=>localStorage.clear())
  await p.reload()
  await p.setInputFiles('#file',{name:'old.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify({pin:previous,entries:{}}))})
  await p.waitForFunction(()=>document.querySelector('#file').value==='')
  assert.equal(dialogs.length,1)
  await p.setInputFiles('#file',file)
  await p.waitForFunction(()=>Object.values(entries).length===9)
  assert.deepEqual(errors,[])
  console.log('PASS 9 rows / 50 boxes / 25 overlays / rejected old version / disposable synthetic receipt')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
