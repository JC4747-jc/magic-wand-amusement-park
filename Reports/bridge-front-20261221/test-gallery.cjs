// Exercise the generated navigation without starting a browser or an editor.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
process.chdir(__dirname)
const ev=JSON.parse(fs.readFileSync('evidence.json','utf8'))
const html=fs.readFileSync('index.html','utf8')
const script=html.split('<script>')[1].split('</script>')[0]
const el=()=>({children:[],add(item){this.children.push(item)},append(item){this.add(item)},replaceChildren(){this.children=[]},setAttribute(k,v){this[k]=v}})
const scene=el(),tabs=el(),main=el(),title=el()
const elements={'#scene':scene,'#tabs':tabs,'main':main,'#title':title}
const document={querySelector:k=>elements[k],createElement:el}
vm.runInNewContext(script,{document,Option:function(text,value){this.text=text;this.value=value}})
assert.equal(scene.children.length,7)
const files=new Set()
for (const option of scene.children) {
 scene.value=option.value
 scene.onchange()
 for(let i=0;i<4;i++){
  const r=ev.details[option.value+i]
  tabs.children[i].onclick()
  assert.equal(tabs.children[i]['aria-pressed'],true)
  assert.ok(title.textContent.includes(r.effect))
  const names=Array.from(main.innerHTML.matchAll(/<img src="([^"]+)"/g),x=>x[1])
  assert.deepEqual(names,r.samples.map(x=>x.file))
  for(const name of names){assert.ok(fs.existsSync(name));files.add(name)}
 }
}
assert.equal(files.size,112)
console.log('7 scenes / 28 tabs / 112 local image paths verified')
