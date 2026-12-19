const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']})
 try{
  const p=await browser.newPage({viewport:{width:1280,height:730}})
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  const root=path.resolve('.codex-tmp/yolo-training/bugs-roach-groups-20261219')
  await p.goto(pathToFileURL(path.join(root,'replay.html')).href)
  const result=await p.evaluate(async()=>{
   let views=0,boxes=0
   function select(id,v){el(id).value=v;el(id).dispatchEvent(new Event('change'))}
   for(const key of Object.keys(data.items)){
    select('sample',key)
    if(!el('sample').selectedOptions[0].text.includes(data.items[key].gt[0][0]==='Cockroach'?'蟑螂':'蜘蛛'))throw Error('category')
    for(const url of [el('source').href,'frames/'+key+'.jpg']){
     const im=new Image();im.src=url;await im.decode()
     if(!im.naturalWidth)throw Error(key)
    }
    for(const option of el('mode').options){
     select('mode',option.value)
     let i=0
     for(const tag of Object.keys(titles)){
      const card=document.querySelectorAll('article')[i++],row=data.models[tag].rows[key]
      const rects=card.querySelectorAll('rect[stroke]')
      const expected=[...row.truth.map(t=>t[1]),...row[option.value].map(t=>t[2])]
      if(rects.length!==expected.length||card.querySelector('image').getAttribute('href')!=='frames/'+key+'.jpg')throw Error(key)
      rects.forEach((box,j)=>{
       const [x,y,X,Y]=expected[j]
       if(['x','y','width','height'].some((v,k)=>+box.getAttribute(v)!==[x,y,X-x,Y-y][k]))throw Error('coordinate')
      })
      const total=k=>Object.values(row.counts[option.value]).reduce((n,c)=>n+c[k],0)
      if(!card.textContent.endsWith('命中 '+total('tp')+'　误检 '+total('fp')+'　漏检 '+total('fn')))throw Error('counts')
      views++;boxes+=rects.length
     }
    }
   }
   return {views,boxes}
  })
  assert.equal(result.views,180)
  await p.uncheck('#truth');await p.uncheck('#predict')
  assert.equal(await p.locator('rect').count(),0)
  await p.locator('svg').first().click()
  assert.equal(await p.locator('article.full').count(),1)
  await p.locator('article.full svg').click()
  assert.equal(await p.locator('article.full').count(),0)
  await p.selectOption('#sample','commons-40070042')
  await p.selectOption('#mode','raw')
  await p.check('#truth');await p.check('#predict')
  await p.waitForTimeout(250)
  await p.screenshot({path:path.join(root,'check.png')})
  assert.deepEqual(errors,[])
  console.log(JSON.stringify(result))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})




