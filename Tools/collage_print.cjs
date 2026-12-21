// Print plate for the Unity material. Run with node + sharp. No camera imagery is baked in.
// The lighter goes from (300,150) to (500,850). The space outside is transparent.
const sharp = require('sharp');
let seed = 42013;
function random() { seed = Math.imul(1664525,seed)+1013904223 >>> 0; return seed/4294967296 }
const K='#100e19',P='#fcf3d8',Y='#fff237',B='#05eafa',M='#ff1772';
function path(d,c=K,stroke='none',width=0) {
  return '<path d="'+d+'" fill="'+c+'" stroke="'+stroke+'" stroke-width="'+width+'" stroke-linejoin="round"/>';
}
function tear(points,c,noise=5) {
  let d='M'+points[0];
  for(let i=0;i<points.length;i++){
    const [x,y]=points[i],[u,v]=points[(i+1)%points.length],n=Math.ceil(Math.hypot(x-u,y-v)/7);
    for(let j=1;j<=n;j++){
      const f=j/n;
      d+='L'+Math.round(x+(u-x)*f+noise*(random()-.5)*2)+' '+Math.round(y+(v-y)*f+noise*(random()-.5)*2)
    }
  }
  return path(d+'Z',c)
}
function group(s,art){return '<g transform="'+s+'">'+art+'</g>'}
function star(x,y,size,ink) {
  return group('translate('+x+' '+y+') scale('+size/100+')',path('M0 -100L13 -17L68 0L14 12L0 100L-14 12L-68 0L-13 -17Z',ink))
}
const clip='M297 146 L503 146 504 847 298 852Z';
const bolt='M478 311 L343 371 295 537 372 504 321 678 515 425 416 459Z';
const crown='M293 120 L239 27 336 80 372 7 419 81 520 37 470 121 403 107 343 115Z';
const mark=
 path('M0 0H74L67 28 24 72H64L59 95H-13L-6 68 40 24H-4Z',P)+
 path('M66 95L104 0H140L143 95H117V74H99L91 95ZM106 54H117V23Z',Y)+
 path('M147 95L164 0H208L226 12 217 48 203 59H179L172 95ZM183 36H196L199 20H186Z',P)+
 path('M223 65L234 -5H263L244 65ZM217 97L221 73H245L241 97Z',M);
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1000" viewBox="0 0 800 1000">'+
  '<defs><clipPath id="body"><path d="'+clip+'"/></clipPath>'+
  '<pattern id="ink" width="27" height="27" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="11" cy="11" r="7" fill="'+K+'"/></pattern>'+
  '<pattern id="check" width="52" height="52" patternUnits="userSpaceOnUse"><rect width="52" height="52" fill="'+P+'"/>'+path('M0 0H26V26H0ZM26 26H52V52H26Z')+'</pattern></defs>';
// Ragged registration layers, with a strip of photocopied newsprint.
svg+=tear([[266,160],[505,128],[517,522],[526,862],[294,872]],B)
    +tear([[288,136],[528,162],[492,861],[272,836]],M)
    +tear([[282,141],[512,139],[511,290],[523,521],[508,648],[520,855],[285,865],[292,629],[274,422]],P,7)
    +tear([[294,150],[502,147],[511,641],[500,846],[298,856]],K,2);
svg+=group('rotate(-10 290 448)',tear([[252,276],[404,266],[374,525],[241,546]],P)+
  Array.from({length:31},(_,i)=>path('M251 '+(289+i*8)+'h'+(65+random()*52),K,K,2+random()*4)).join(''));
svg+='<g clip-path="url(#body)">'+path(clip,M)
    +path('M303 250H514V844H300Z','url(#ink)')
    +tear([[286,290],[537,245],[514,373],[276,558]],B)
    +tear([[274,451],[530,362],[520,597],[279,674]],K)
    +tear([[282,548],[558,467],[533,717],[299,751]],M)
    +path('M276 604L535 464V775L260 792Z','url(#ink)')
    +group('rotate(-16 400 714)',tear([[256,678],[534,677],[559,850],[270,827]],B)
    +path('M240 694H548V772H240Z','url(#check)'))
    +path('M290 118H515L510 259L295 289Z',K)
    +path('M300 167L480 152 400 173 348 177 312 229Z',P)
    +path('M449 174L503 172 489 245 475 245 488 192Z',B)
    +path('M313 245L313 266 466 245 434 236Z',P)
    +'</g>';
// Two ink strikes, yellow paper, and a white dry edge.
svg+=group('translate(21 9)',path(bolt,M,K,23))+path(bolt,K,P,26)+path(bolt,Y,K,10)
    +path('M354 380L452 332 374 381 319 501Z',P);
svg+=group('rotate(-11 538 638)',tear([[399,598],[618,578],[646,645],[411,664]],P)+path('M409 606H627V641H409Z','url(#check)'));
svg+=group('rotate(-9 371 99) scale(.87 .95) translate(48 14)',group('translate(12 6)',path(crown,M,K,14))+path(crown,Y,K,11)+path('M293 73L329 91 312 98Z',P));
svg+=group('translate(459 289) rotate(-14) scale(.97 1.04) skewX(-6)',
    tear([[-25,-18],[67,-14],[87,-22],[159,-10],[271,-19],[265,24],[257,110],[110,119],[1,104],[-40,114]],P,6)
    +tear([[-16,-12],[274,-8],[250,110],[-32,100]],K,4)+mark);
// Screen-printed motion marks. They stop above the gripping hand.
svg+=path('M244 246L97 155 185 241 122 227 248 313 188 245Z',Y,K,9)
   +path('M216 347L64 311 219 376Z',M,P,5)
   +path('M217 404L139 410 218 422Z',B,K,4)
   +path('M559 462L749 362 709 421 755 412 564 510 679 427Z',B,K,8)
   +path('M561 530L710 487 625 527Z',M)
   +star(567,140,54,K)+star(566,138,40,P)+star(197,489,48,Y)+star(624,91,22,M)
   +group('translate(175 82) rotate(-13)',path('M-20 -25L20 25M20 -25L-20 25','none',K,21)+path('M-20 -25L20 25M20 -25L-20 25','none',M,12));
svg+='</svg>';
// Tiny ink voids belong to the printed layer, never the photographed background.
sharp(Buffer.from(svg)).ensureAlpha().raw().toBuffer().then(data=>{
 for(let i=0;i<data.length;i+=4){
   if(data[i+3]===0)continue;
   const grain=(random()-.54)*46;
   const speck=random()<.024;
   for(let k=0;k<3;k++)data[i+k]=Math.max(0,Math.min(255,speck?210:data[i+k]+grain));
 }
 return sharp(data,{raw:{width:800,height:1000,channels:4}}).png().toFile('Assets/MagicMR/Materials/RiotPrint.png');
}).catch(e=>{console.error(e);process.exitCode=1});
