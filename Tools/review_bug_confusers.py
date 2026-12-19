"""Add unassigned visible-leg candidates and confirmed first-pass negative examples."""
from review_tiny_bounds import (PAGE as BASE,ROOT,template,canonical,save,sha,require,intake,
    CLASSES,parse,Path,json,digest)
from prepare_confuser_frames import frames,dest
from io import BytesIO
from zipfile import ZipFile,ZipInfo
import sys
PAGE=ROOT/'six-review-confusers-700.html'
OUT=Path('Reports/bug-confusers-20261219')
boxes={1:[196,69,500,394],2:[229,50,429,431],3:[251,155,459,282],4:[222,124,433,292],
       5:[223,131,389,321],7:[185,8,425,266],9:[159,136,541,395],10:[205,158,371,388]}
notes=['木板上有多处疑似虫体及残肢，个体数量不清。','右侧足尖触及画面边缘，上伸和下伸足很淡。','检查最下方细长足及右上足端。',
       '仅框下方实体，排除上方投影。','墙角两侧的足尖，对照原图检查。','右下足与木缝交叉，排除旁边蛛网。','黑色织物上端足尖与纹理混合。',
       '左侧足触边，右下足部分被石缝遮挡。','蛛丝与木屑遮挡足部。','白底暗色蜘蛛，排除投影和碎屑。','地毯和地板交界，排除上方毛发。']
def build():
    require(digest(BASE)=='a3437eece542b8c6e55a1d0476bab6958585782fdd27ad67e92a15cb60574be9','baseline')
    h,d,t=template(BASE)
    base=d['pin']
    d['membership'][base]=sorted(r['key'] for r in d['rows'])
    records=[]
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for r in frames():
            i=r['index']
            k=r['key']
            records.append(r)
            if i in (0,6,8):
                r.update(role='hold',note=notes[i])
                continue
            if i in boxes:
                x,y,X,Y=boxes[i]
                l,u,R,B=r['content']
                require(l<=x<X<=R and u<=y<Y<=B,k)
                raw=('1 '+' '.join(f'{v:.9f}' for v in ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+'\n').encode()
                role='longlegs'
                gt=[['Spider',boxes[i]]]
                prompt=notes[i]
            else:
                require(i>=11 and r['taxon'] in ('Scutigera coleoptrata','Lepisma saccharinum'),k)
                raw=b''
                role='confuser'
                gt=[]
                prompt=('蚰蜒' if i<14 else '衣鱼')+'负例候选。请核对全图是否另有蜘蛛或蟑螂。'
            require(parse(raw,CLASSES['bugs'],[640,480])==gt,k)
            z.writestr(ZipInfo(k+'.txt'),raw)
            key='bugs/'+k
            label=sha(canonical([key,r['frame'],r['sha256'],role,gt,sha(raw),prompt]))
            r.update(role=role,gt=gt,annotation=sha(raw),binding=label,note=prompt)
            d['rows'].append(dict(key=key,profile='bugs',split='held',role=role,source=r['author'],
                gt=gt,annotation=sha(raw),label=label,image=r['frame'],change='newbugs',pred=[],fp=0,fn=0,
                size=[640,480],prompt=prompt,url=(dest/'frames'/(k+'.jpg')).resolve().as_uri(),
                original=(dest/(k+'.jpg')).resolve().as_uri()))
    require(len(d['rows'])==len({r['key'] for r in d['rows']})==len({r['image'] for r in d['rows']})==700,'coverage')
    d['pin']=sha(canonical([base,records]))
    def patch(s,a,b):
        require(s.count(a)==1,a)
        return s.replace(a,b)
    h=h.replace('686','700').replace('重点复核 · 23 张','重点复核 · 37 张')
    h=patch(h,'<option value="bounds">','<option value="newbugs">新增虫类 · 14 张</option><option value="longlegs">蜘蛛 · 8 张</option><option value="confuser">易混负例 · 6 张</option><option value="bounds">')
    t=patch(t,"(m==='change'&&r.change)","(m==='change'&&r.change)||(m==='newbugs'&&r.change==='newbugs')")
    t=patch(t,'const scope={',"const scope={longlegs:'未分组蜘蛛',confuser:'未分组负例',")
    t=patch(t,"if(r.change==='spiders'){","""if(r.change==='newbugs'){
  el('reason').textContent=r.prompt;
  el('decision').options[1].textContent=r.role==='longlegs'?'认可候选框':'确认无目标';
 }else if(r.change==='spiders'){""")
    t=patch(t,'six-review-tiny.json','six-review-confusers-700.json')
    page=(h+'const data='+json.dumps(d).replace('<',r'\u003c')+t).encode()
    return d,page,buf.getvalue(),dict(base=base,pin=d['pin'],page=sha(page),labels=sha(buf.getvalue()),
        approved=False,records=records)

if __name__=='__main__':
    d,page,archive,report=build()
    save(PAGE,page)
    save(OUT/'labels.zip',archive)
    save(OUT/'binding.json',canonical(report))
    print(report['page'],intake(d,list(map(Path,sys.argv[1:])))['counts']['bugs/longlegs'])
