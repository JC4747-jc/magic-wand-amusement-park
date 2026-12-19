const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url')
;(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training')
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1120,height:800}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.setDefaultTimeout(4000)
  await p.goto(pathToFileURL(path.join(root,'indoor-hard-review.html')).href)
  assert.equal(await p.locator('#jump option').count(),9)
  let count=0
  for(let i=0;i<9;i++){
    await p.selectOption('#jump',String(i))
    const n=await p.evaluate(async()=>{
      const im=new Image();im.src=document.querySelector('#view image').getAttribute('href');await im.decode()
      if(im.naturalWidth!==list[idx].size[0]||im.naturalHeight!==list[idx].size[1])throw Error('size')
      return list[idx].gt.length
    })
    assert.equal(await p.locator('#view rect').count(),n)
    count+=n
  }
  assert.equal(count,49)
  await p.selectOption('#profile','plant')
  assert.equal(await p.locator('#jump option').count(),2)
  await p.click('#hint summary')
  await p.screenshot({path:path.join(root,'indoor-review.png')})
  await p.selectOption('#decision','unsure')
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
  const file=await download.path()
  assert.equal(Object.keys(JSON.parse(fs.readFileSync(file)).entries).length,1)
  await p.evaluate(()=>localStorage.clear())
  await p.reload()
  await p.setInputFiles('#file',file)
  await p.waitForFunction(()=>Object.values(entries)[0]?.decision==='unsure')
  assert.deepEqual(errors,[])
  console.log('PASS 9 rows / 49 boxes / synthetic receipt in temporary browser')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
