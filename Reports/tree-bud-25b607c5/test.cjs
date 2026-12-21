const assert=require('node:assert/strict'), fs=require('fs'), vm=require('vm')
const page=fs.readFileSync(__dirname+'/motion.html','utf8')
const hashes=require('./evidence.json').motion.frames
const ui={clip:{selectedIndex:0},seek:{},play:{},zoom:{},time:{},frame:{classList:{toggle:()=>false}}}
let tick
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0],{
 document:{getElementById:k=>ui[k]},setTimeout:f=>(tick=f),clearTimeout:()=>tick=null})
let count=0
for(let j=0;j<9;j++){
 ui.clip.selectedIndex=j
 ui.clip.onchange()
 ui.seek.value=3
 ui.seek.oninput()
 assert(ui.time.textContent.includes('4 /'))
 ui.clip.onchange()
 ui.play.onclick()
 for(let k=0;k<=ui.seek.max;k++){
  if(k)tick()
  const id='motion-'+String(++count).padStart(3,'0')+'.png'
  assert.equal(require('crypto').createHash('sha256').update(Buffer.from(ui.frame.src.split(',')[1],'base64')).digest('hex'),hashes[id])
 }
 assert.equal(tick,null)
}
assert.equal(count,Object.keys(hashes).length)
ui.zoom.onclick()
console.log('Verified all hashes in playback order, selection and seek with mock DOM')
