// Package the actual Unity renders from RiotReview.Render as an inline animation.
const fs=require('node:fs'),assert=require('node:assert/strict'),sharp=require('sharp')
const dir='outputs/riot-remix/'
const html=fs.readFileSync(dir+'remix.html','utf8')
const frames=JSON.parse(html.match(/const frames=(\[.*?\]),cues=/)[1])
const cues=JSON.parse(html.match(/,cues=(\[.*?\]);/)[1])
assert.equal(cues.length,frames.length)
assert.equal(cues.length,253)
assert.equal(cues.filter((c,i)=>i===0 || c[4]!==cues[i-1][4]).length,8)
for(let j=0;j<8;j++) assert.equal(new Set(cues.map(c=>c[j])).size,8)
assert.equal(cues[0],cues[11])
assert.equal(cues.at(-1),cues.at(-12))
const changes=cues.slice(1).map((c,t)=>[...c].filter((v,i)=>cues[t][i]!==v).length)
console.log('Rendered frames',frames.length,'unique stacks',new Set(cues).size,'single-track cuts',changes.filter(n=>n===1).length,'max simultaneous cuts',Math.max(...changes))
assert(Math.max(...changes)<8)
async function main(){
  const w=360,h=432,stack=[],delays=[]
  for(let i=0;i<frames.length;i++){
    const source=Buffer.from(frames[i],'base64')
    const meta=await sharp(source).metadata()
    assert(meta.width===450 && meta.height===540)
    if(i%2 && i<frames.length-1)continue
    const pixels=await sharp(source).resize(w,h).removeAlpha().raw().toBuffer()
    if(stack.length && stack.at(-1).equals(pixels)){delays[delays.length-1]+=110; continue}
    stack.push(pixels)
    delays.push(i===0?340:i===frames.length-1?600:110)
  }
  assert(stack[0].equals(stack.at(-1)))
  const img=sharp(Buffer.concat(stack),{raw:{width:w,height:h*stack.length,channels:3,pageHeight:h}})
  await img.gif({loop:0,delay:delays,effort:4,dither:.25,interFrameMaxError:6}).toFile(dir+'remix.gif')
  const {pages,pageHeight}=await sharp(dir+'remix.gif',{animated:true}).metadata()
  assert.equal(pageHeight,h)
  assert(pages>90)
  console.log('GIF OK',pages)
}
main().catch(e=>{console.error(e);process.exitCode=1})

