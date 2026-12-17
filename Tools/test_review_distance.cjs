const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),fs=require('node:fs');
(async()=>{
 const root=path.resolve('.codex-tmp/yolo-training'),browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
 try{
 const p=await browser.newPage({viewport:{width:920,height:640}});
 const errors=[],dialogs=[];p.on('pageerror',e=>errors.push(String(e)));p.on('dialog',async d=>{dialogs.push(d.message());await d.dismiss()});
 await p.goto(pathToFileURL(path.join(root,'six-review-624.html')).href);
 const count=()=>p.locator('#jump option').count();
 assert.equal(await count(),10);
 assert.equal(await p.evaluate(async()=>{
  for(const r of data.rows){
   const im=new Image();im.src=r.url;await im.decode();
   if(im.naturalWidth!==r.size[0]||im.naturalHeight!==r.size[1])throw Error(r.key);
   im.src=''
  }
  return data.rows.length
 }),624);
 let boxes=0;
 for(let i=0;i<10;i++){
  await p.selectOption('#jump',String(i));
  await p.evaluate(async()=>{const im=new Image();im.src=list[idx].url;await im.decode()});
  assert.equal(await p.locator('#msg').innerText(),'');
  const coords=await p.evaluate(()=>Array.from(document.querySelectorAll('rect'),r=>{
    const {x,y,width,height}=r.getBBox();return [x,y,x+width,y+height]
  }));
  assert.deepEqual(coords,await p.evaluate(()=>list[idx].gt.map(v=>v[1])));
  boxes+=coords.length;
  await p.locator('#boxes button').last().click();
  assert.equal(await p.locator('rect:visible').count(),1);
  await p.locator('#boxes button').last().click();
  assert.equal(await p.locator('rect:visible').count(),coords.length);
  if(process.argv.includes('--preview'))await p.locator('#view').screenshot({path:path.join(root,'distance-'+i+'.png')})
 }
 assert.equal(boxes,28);
 const record=await p.evaluate(()=>{const r=data.rows[10];return {pin:data.previous,entries:{[r.key]:{decision:'ok',note:'旧记录',image:r.image,label:r.label}}}});
 const load=v=>p.setInputFiles('#file',{name:'test.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(v))});
 await load(record);await p.waitForFunction(()=>Object.keys(entries).length===1);
 await p.selectOption('#decision','fix');await p.fill('#note','新增');
 const [download]=await Promise.all([p.waitForEvent('download'),p.click('#save')]);
 const exp=JSON.parse(fs.readFileSync(await download.path(),'utf8'));
 assert.equal(Object.keys(exp.entries).length,2);
 await load({...exp,pin:record.pin});await p.waitForFunction(()=>!el('file').value);
 Object.values(record.entries)[0].note='冲突';await load(record);await p.waitForFunction(()=>!el('file').value);
 assert.equal(dialogs.length,2);
 await p.reload();assert.deepEqual(await p.evaluate(()=>entries),exp.entries);
 for(const [mode,n] of Object.entries({all:624,train:480,candidate:48,distance:10,occlusion:11,valid:96,errors:36,pending:622,fix:1})){
  await p.selectOption('#mode',mode);assert.equal(await count(),n)
 }
 assert.deepEqual(errors,[]);console.log('PASS 624 images, 28 boxes, previous import, conflict rejection, reload, export and filters')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

