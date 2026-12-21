// Rebuild from project root with node Tools/Riot/atlas.cjs (sharp 0.35).
// One row per independently timed track. All images fit the same 800 x 1000
// design space as the first Riot print, with the casing spanning x=300..500.
const sharp = require('sharp')
const path = require('path')
const K='#110f1a', W='#fff4d8', Y='#ffed16', M='#ff1c74', C='#00e5fb',
      L='#c1fa2c', V='#a490ff', R='#ff5126'
const colors=[Y,C,M,L,W,V,R,C]
let seed=611284
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function line(d,fill=K,stroke='none',width=0){
  return `<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${width}" stroke-linejoin="round" stroke-linecap="round"/>`
}
const pen=(d,c,w)=>line(d,'none',c,w)
const g=(t,s)=>`<g transform="${t}">${s}</g>`
const rep=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
function tear(points,ink,noise=6){
  let d='M'+points[0]
  for(let i=0;i<points.length;i++){
    const [x,y]=points[i],[u,v]=points[(i+1)%points.length],n=Math.ceil(Math.hypot(x-u,y-v)/8)
    for(let j=1;j<=n;j++) {
      const f=j/n
      d+='L'+Math.round(x+(u-x)*f+noise*(rand()-.5)*2)+' '+Math.round(y+(v-y)*f+noise*(rand()-.5)*2)
    }
  }
  return line(d+'Z',ink)
}
const strip=(x,y,w,h,c)=>tear([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],c,4)
const title=(s,x,y,size,c,font='Impact')=>`<text font-family="${font}" font-weight="900" font-size="${size}" x="${x}" y="${y}" fill="${c}">${s}</text>`
const star=(x,y,a,c)=>g(`translate(${x} ${y}) scale(${a/100})`,line('M0 -100L16 -19L75 0L15 16L0 100L-16 16L-75 0L-16 -19Z',c))
const cross=(x,y,c)=>g(`translate(${x} ${y}) rotate(-9)`,pen('M-23 -22L20 23M20 -22L-24 24',K,25)+pen('M-23 -22L20 23M20 -22L-24 24',c,13))
const patterns=`<defs>
 <pattern id="dot" width="24" height="24" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><circle cx="12" cy="12" r="6.7" fill="${K}"/></pattern>
 <pattern id="slash" width="23" height="23" patternUnits="userSpaceOnUse" patternTransform="rotate(37)"><rect width="6" height="23" fill="${K}"/></pattern>
 <pattern id="check" width="54" height="54" patternUnits="userSpaceOnUse"><rect width="54" height="54" fill="${W}"/>${line('M0 0H27V27H0ZM27 27H54V54H27Z')}</pattern>
 <pattern id="news" width="125" height="86" patternUnits="userSpaceOnUse"><rect width="125" height="86" fill="${W}"/>${title('LOUD',4,25,27,K)}${rep(7,j=>pen('M5 '+(32+7*j)+'h'+(83+rand()*30),K,3.5))}</pattern>
 <pattern id="wire" width="28" height="22" patternUnits="userSpaceOnUse">${line('M0 0L28 22M0 22L28 0','none',K,4)}</pattern>
 </defs>`
function svg(art) {
  return Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">${patterns}${art}</svg>`)
}
const base=[M,C,W,Y,V,R,L,W]
function stock(i){
  const c=base[i],o=colors[(i+3)%8]
  return tear([[268,157],[504,130],[519,855],[292,872]],o)+
    tear([[287,138],[525,159],[506,855],[275,830]],c)+
    tear([[282,142],[513,135],[510,295],[526,517],[507,680],[517,853],[285,862],[291,625],[276,424]],W,8)+
    strip(295,151,209,703,K)+strip(301,231,198,605,c)+
    line('M303 263H498V831H303Z',i===2?'url(#news)':i===7?'url(#check)':'url(#dot)')+
    line('M290 156H502L510 257 296 278Z')+
    line('M300 167L480 152 399 173 347 177 311 226Z',W)+
    line('M458 170L498 165 487 239 477 239 484 190Z',o)+
    pen('M311 253L423 243',W,7)
}
function fragments(i,lower){
  let x=lower?292:248,y=lower?512:258,w=lower?231:250,h=lower?170:172
  const color=colors[(i+Number(lower)*3)%8]
  const print=['news','slash','dot','wire','dot','news','check','slash'][i]
  const block=strip(x-3,y+4,w,h,K)+strip(x,y,w,h-7,color)+
    strip(x+2,y,w-8,h-9,'url(#'+print+')')+
    (i===4||i===7?title(i===4?'!!!':'45',x+7,y+h-25,145,W):'')
  return g('rotate('+[-9,9,6,-13,3,-4,11,-7][i]+' 400 '+(y+80)+')',block)
}
function tape(i){
  const c=colors[i]
  let detail=[
    strip(3,0,240,58,'url(#check)'),
    rep(20,j=>pen('M'+(6+11*j)+' 3v45',K,3+rand()*7)),
    title('SIDE   A',13,48,48,K),
    pen('M8 43L37 17 40 40 82 9 85 54 138 16 135 43 172 18 178 34 219 9',K,10),
    rep(3,j=>g('translate('+(j*76)+' 0)',pen('M18 12L52 29 18 48',K,14))),
    strip(3,0,240,58,'url(#slash)'),
    title('NOISE',12,50,54,K,'Arial Black'),
    rep(4,j=>star(24+j*63,29,29,K))
  ][i]
  return g('translate('+(i%2?175:368)+' '+(i%2?565:613)+') rotate('+(i%2?12:-13)+')',
    strip(-5,-5,253,71,K)+strip(0,0,244,60,c)+detail)
}
function icon(i){
  const bolt='M477 310L344 365 282 535 372 502 322 668 516 425 416 455Z'
  const heart='M400 616L248 468Q215 393 269 354Q338 317 397 389Q472 298 537 369Q592 443 400 616Z'
  if(i===0)return g('translate(22 7)',line(bolt,M,K,26))+line(bolt,K,W,29)+line(bolt,Y,K,11)+line('M346 380L447 337 368 382 316 492Z',W)
  if(i===7)return g('rotate(-10 400 470)',line(heart,K,W,37)+line(heart,M,K,17)+line(heart,'url(#dot)')+
    pen('M412 380L381 447 427 474 386 549 412 587',K,17)+pen('M279 418Q296 380 331 378',W,12))
  const hot=colors[i]
  return g('rotate('+(i%2?11:-8)+' 400 459)',tear([[225,383],[415,358],[532,309],[560,437],[508,576],[262,612]],hot,9)+
    line('M216 446L549 369 570 522 245 600Z','url(#dot)'))
}
function word(i){
  const s=['ZAP!','WILD','HEY!','RAW','POP!','LOUD','GO!','DIY'][i]
  const w=s.length*66
  const x=i%2?328-w:462
  let art=strip(-8,-8,w+21,116,W)+strip(-1,-1,w+4,99,K)
  for(let j=0;j<s.length;j++){
    const ink=(i+j)%3===1?K:W,back=ink===K?colors[(i+j)%8]:K
    art+=g(`translate(${j*66} 0) rotate(${rand()*11-5} 30 46)`,
      strip(1,0,63,96,back)+`<text font-weight="900" font-family="${j%2?'Arial Black':'Impact'}" font-size="100" x="31" y="82" text-anchor="middle" fill="${ink}" transform="translate(31 0) scale(${s[j]==='W'?.59:.77} 1) translate(-31 0)">${s[j]}</text>`)
  }
  return g('translate('+x+' '+(i%2?228:302)+') rotate('+(i%2?13:-12)+')',art)
}
function top(i){
  const strokes=[
    'M274 124L217 50 334 90 369 16 423 89 523 43 473 127 404 111 342 124Z',
    'M292 141L310 57 349 108 406 31 420 103 495 63 466 124Z',
    'M294 135L236 45 352 95 278 35 446 79 493 34 471 123Z',
    'M286 134Q243 49 311 35Q369 25 389 96Q431 18 498 42Q552 79 480 132Z',
    'M300 128L307 57L345 102L361 41L389 96L431 39L436 96L494 48L475 137Z',
    'M286 136L252 53L320 91L333 25L394 101L437 56L454 108L516 65L486 141Z',
    'M275 135L239 49L344 114L374 19L418 94L508 44L480 123Z',
    'M268 133L263 68L324 90L364 39L394 82L442 40L452 96L526 61L482 125Z'
  ]
  if(i===2)return g('rotate(-6 400 94)',pen('M263 98a138 38 0 1 0 276 0a138 38 0 1 0 -276 0',K,30)+pen('M263 98a138 38 0 1 0 276 0a138 38 0 1 0 -276 0',Y,16)+star(499,84,62,W))
  if(i===5)return g('translate(400 91)',rep(7,j=>g('rotate('+(j*19-57)+')',pen('M0 -13L0 -68',K,19)+pen('M0 -13L0 -68',j%2?M:Y,11))))
  return g('translate(15 6)',line(strokes[i],M,K,12))+line(strokes[i],colors[i],K,12)+
    (i%2?pen('M331 112L447 107',K,9):line('M312 91L340 106 311 112Z',W))
}
function marks(i){
  const c=colors[i], d=colors[(i+2)%8]
  const streak='M232 301L86 197 167 280 91 253 229 362 159 288Z'
  const left=[
    line(streak,c,K,9)+line('M207 382L41 331 214 413Z',M,W,5),
    rep(3,j=>pen('M206 '+(322+41*j)+'L'+(69+j*12)+' '+(245+j*66),K,19)+pen('M206 '+(322+41*j)+'L'+(69+j*12)+' '+(245+j*66),c,9)),
    cross(135,399,M)+star(209,446,48,W),
    pen('M192 448L82 421 169 392 51 333 205 359',K,23)+pen('M192 448L82 421 169 392 51 333 205 359',c,11)
  ][i%4]
  return g('translate(0 '+(i%2?65:0)+')',left)+
    groupRight(i,d)+star(575,142,45,K)+star(575,142,32,W)+star(617,96,25,c)+
    (i%2?star(165,113,60,d):cross(172,119,d))
}
function groupRight(i,d) {
  const art=i%3===0 ? line('M555 455L746 353 698 421 759 407 567 521 671 437Z',C,K,8)+line('M575 539L723 486 621 551Z',M):
    i%3===1 ? star(653,466,78,d)+star(575,559,37,W)+cross(719,367,Y):
    rep(3,j=>line('M562 '+(471+j*33)+'l'+(175-j*29)+' '+(-104+48*j)+'l12 25Z',j%2?d:W,K,4))
  return g('translate(0 '+(i%2?-31:0)+')',art)
}
const draw=[stock,i=>fragments(i,false),i=>fragments(i,true),tape,icon,word,top,marks]
async function render(){
 const layers=[]
 for(let row=0;row<draw.length;row++)for(let i=0;i<8;i++){
   let art=sharp(svg(draw[row](i))).ensureAlpha()
   if(row===4 && i>0 && i<7){
     const id=i-1
     // Each Xerox sticker has an original 512 x 512 cell with transparent surround.
     const size=i===1?390:334
     const insert=await sharp(path.join(__dirname,'Xerox.png')).extract({left:id%3*512,top:Math.floor(id/3)*512,width:512,height:512}).resize(size,size).png().toBuffer()
     art=art.composite([{input:insert,top:466-size/2,left:400-size/2}])
   }
   const tile=await sharp(await art.png().toBuffer()).resize(256,256,{fit:'fill'}).ensureAlpha().raw().toBuffer()
   for(let p=0;p<tile.length;p+=4){
     if(!tile[p+3]) continue
     const grain=(rand()-.5)*43,voids=rand()<.014
     for(let k=0;k<3;k++)tile[p+k]=Math.min(255,Math.max(0,voids?209:tile[p+k]+grain))
   }
   layers.push({input:tile,raw:{width:256,height:256,channels:4},top:row*256,left:i*256})
 }
 await sharp({create:{width:2048,height:2048,channels:4,background:'#00000000'}}).composite(layers).png().toFile('Assets/MagicMR/Materials/RiotAtlas.png')
}
render().catch(e=>{console.error(e);process.exitCode=1})
