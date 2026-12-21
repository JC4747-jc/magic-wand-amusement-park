const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const html=fs.readFileSync(process.argv[2],"utf8")
const controls={old:{},fresh:{},play:{},seek:{},stamp:{}}
let tick
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],{document:{getElementById:key=>controls[key]},setInterval:(fn,ms)=>{assert.equal(ms,50);tick=fn;return 1},clearInterval:()=>{tick=null}})
const {play,seek,stamp}=controls
assert.equal(stamp.value,'0.00 s')
play.onclick()
for(let n=0;n<20;n++){
 assert.equal(stamp.value,(n*.05).toFixed(2)+' s')
 assert.notEqual(controls.old.src,controls.fresh.src)
 for (let id of ['old','fresh']){
  const buf=Buffer.from(controls[id].src.split(',')[1],'base64')
  assert.equal(buf.readUInt32BE(16),320);assert.equal(buf.readUInt32BE(20),320)
 }
 tick()
}
assert.equal(stamp.value,'0.00 s')
seek.value="9";seek.oninput()
assert.equal(tick,null);assert.equal(stamp.value,"0.45 s")
console.log("20 paired 320px frames, wrap, seek and pause passed")
