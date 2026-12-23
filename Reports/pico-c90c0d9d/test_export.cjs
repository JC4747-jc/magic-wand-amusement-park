const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm')
const src=fs.readFileSync(__dirname+'/PICO-c90c0d9d.html','utf8')
const proof=JSON.parse(fs.readFileSync(__dirname+'/evidence.json'))
assert(!/660705fa|1f890086|aeca5bdb|cd816d2c|b4d633d6|2b9216bb|70226728|7773b5fa|5c6afcdb|37a550a8|831e1831|6b07159f|25b607c5|c6bfb29c|ab264215|db9dde8c|7377ddd5|d21214ff|https?:\/\//.test(src))
function fields(tags) {
 return Array.from(src.matchAll(tags), ([tag])=>{
 const dataset=Object.fromEntries([...tag.matchAll(/data-(\w+)="([^"]+)"/g)].map(m=>m.slice(1)))
 const select={value:'未测'},input={value:''}
 return {dataset,select,input,querySelector:k=>({select,input})[k]}
 })
}
const main=fields(/<article data-id=[^>]+>/g),extra=fields(/<div data-check=[^>]+>/g)
assert.equal(new Set(main.map(r=>r.dataset.id)).size,28)
assert.deepEqual(extra.map(r=>r.dataset.check),['Statue-preview','Statue-fit','BronzeBeast-preview','BronzeBeast-fit'])
assert.equal((src.match(/<select /g)||[]).length,32)
let saved,refresh,file
const ui={device:{value:'simulation'},comments:{value:'test'},save:{},count:{}}
const document={querySelectorAll:k=>({'article':main,'[data-check]':extra})[k],getElementById:k=>ui[k],
 addEventListener:(k,f)=>{if(k==='change')refresh=f},createElement:()=>({click(){file=this.download}})}
vm.runInNewContext(src.split('<script>')[1].split('</script>')[0],{document,Blob,URL:{createObjectURL:b=>{saved=b;return 'blob:test'}},setTimeout:()=>{}},{timeout:1000})
async function test(){
 ui.save.onclick()
 const empty=JSON.parse(await saved.text())
 assert([...empty.observations,...empty.gardenChecks].every(x=>x.result==='未测'))
 main.find(x=>x.dataset.id==='Statue-D').select.value='画面异常'
 extra[3].select.value='位置偏移';extra[3].input.value='右侧 00:18'
 refresh()
 assert.equal(ui.count.textContent,'已记录 1 / 28　花园 1 / 4')
 ui.save.onclick()
 const r=JSON.parse(await saved.text())
 assert.match(file,/^PICO-c90c0d9d-\d+\.json$/)
 assert.equal(r.apkSha256,proof.apk);assert.equal(r.commit,proof.source)
 assert.equal(r.observations.find(x=>x.id==='Statue-D').result,'画面异常')
 assert.equal(r.gardenChecks[3].note,'右侧 00:18')
 assert.equal(r.gardenChecks[3].result,'位置偏移')
 const {spawnSync}=require('node:child_process')
 function check(data,ok){
  const p=spawnSync(process.argv[2]||'python',['-B','-X','utf8','-c','import sys,json;from validate_return import validate;print(json.dumps(validate(json.load(sys.stdin))))'],{cwd:__dirname,input:JSON.stringify(data),encoding:'utf8'})
  assert.equal(p.status,ok?0:1,p.stderr)
  if(ok)return JSON.parse(p.stdout)
 }
 assert.equal(check(empty,true).observations.recorded,0)
 for(const row of [...main,...extra])row.select.value='未测'
 for(const row of main)if(/^(Room|Pet)-/.test(row.dataset.id))row.select.value=row.dataset.id==='Room-C'?'未触发':'符合预期'
 refresh()
 ui.save.onclick()
 const partial=check(JSON.parse(await saved.text()),true)
 assert.equal(partial.observations.recorded,8)
 assert.deepEqual(partial.observations.issues,['Room-C'])
 assert.equal(partial.gardenChecks.recorded,0)
 const checked=check(r,true)
 assert.deepEqual(checked.gardenChecks.issues,['BronzeBeast-fit'])
 assert.deepEqual(checked.observations.issues,['Statue-D'])
 const prior=JSON.parse(fs.readFileSync(__dirname+'/../android-release-1f890086/evidence.json'))
 check({...r,apkSha256:prior.apk,commit:prior.source},false)
 check({...r,commit:prior.source},false)
 check({...r,apkSha256:prior.apk},false)
 check({...r,scope:'physical'},false)
 check({...r,observations:r.observations.map(x=>({...x,effect:'other'}))},false)
 check({...r,observations:r.observations.map(x=>({...x,case:'other'}))},false)
 check({...r,gardenChecks:[]},false)
 check({...r,observations:[r.observations[0],...r.observations.slice(0,-1)]},false)
 check({...r,gardenChecks:r.gardenChecks.map(x=>({...x,result:'unknown'}))},false)
 console.log('PASS simulated export 28+4')
}
test().catch(e=>{console.error(e);process.exitCode=1})
