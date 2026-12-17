const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training'),browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
 try{
 const page=await browser.newPage({viewport:{width:970,height:650}});
 const errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto(pathToFileURL(path.join(root,'six-review.html')).href);
 const count=()=>page.locator('#jump option').count(),mode=m=>page.selectOption('#mode',m);
 assert.equal(await count(),36);
 const result=await page.evaluate(async()=>{
  let n=0;
  for(const r of data.rows){
   const image=new Image();image.src=r.url;await image.decode();
   if(image.naturalWidth!==r.size[0]||image.naturalHeight!==r.size[1])throw Error(r.key);
   image.src='';n++;
  }
  return n
 });
 assert.equal(result,603);
 for(let i=0;i<36;i++){
  await page.selectOption('#jump',String(i));
  await page.evaluate(async()=>{const img=new Image();img.src=list[idx].url;await img.decode()});
  assert.equal(await page.locator('#msg').innerText(),'');
  assert.equal(await page.locator('rect').count(),await page.evaluate(()=>list[idx].gt.length+list[idx].pred.length));
  if(process.argv.includes('--preview'))await page.locator('#view').screenshot({path:path.join(root,'check-'+i+'.png')});
 }
 await page.uncheck('#pred');assert.equal(await page.locator('rect').count(),0);
 await page.check('#pred');await page.click('#prev');await page.keyboard.press('ArrowRight');
 assert.equal(await page.inputValue('#jump'),'35');
 await page.selectOption('#decision','fix');await page.fill('#note','仅测试');
 const [download]=await Promise.all([page.waitForEvent('download'),page.click('#save')]);
 const text=fs.readFileSync(await download.path(),'utf8');assert.equal(Object.keys(JSON.parse(text).entries).length,1);
 await page.evaluate(()=>localStorage.clear());await page.reload();
 await page.setInputFiles('#file',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(text)});
 await page.waitForFunction(()=>Object.keys(entries).length===1);
 await mode('fix');assert.equal(await count(),1);assert.equal(await page.inputValue('#note'),'仅测试');
 await page.selectOption('#profile','room');assert.equal(await count(),0);
 await page.selectOption('#profile','');for(const [m,n] of Object.entries({all:603,candidate:27,train:480,valid:96,pending:602})){await mode(m);assert.equal(await count(),n)}
 await mode('check');assert.equal(await count(),4);await page.click('summary');assert.ok(await page.isVisible('#opinion'));
 assert.deepEqual(errors,[]);console.log('PASS 603 images, 36 flagged overlays, 4 review notes, filters, navigation, local export and import')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
