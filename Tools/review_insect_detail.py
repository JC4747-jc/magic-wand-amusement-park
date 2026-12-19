"""Bind reviewed visible extents to the exact letterboxed frame, never the original."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo
from bug_source_intake import (folder,report,cache,root,options,tokens,screen,boundaries,
    fingerprints,sha,json,require,signature)
from prepare_insect_detail import frames,save,cv2
from materialize_six_candidates import CLASSES,canonical

proposals={
 0:[[158,171,316,282]],
 2:[[153,51,473,399]],
 4:[],6:[],
 12:[[181,47,342,201],[180,112,599,379]],
 14:[[205,146,287,293],[324,122,452,330],[294,123,330,171],[382,94,425,146]]
}
notes=[
 "浅色墙角，按左上和下方足尖圈定，排除右侧阴影。",
 "蛛网、木缝和足部重叠，边界待核。",
 "石面单蛛，排除右下方细丝。",
 "前足出画且部分失焦。",
 "衣鱼，仅作两类模型的非目标。",
 "与旧批次同观察者。",
 "木纹背景衣鱼，仅作两类模型的非目标。",
 "历史重复。","历史重复。",
 "苔藓间小目标，第二个体无法确认。",
 "个体重叠严重，足尖归属不清。",
 "仙人掌遮挡，无法确认数量。",
 "花上两只蟹蛛，分别标可见轮廓。浅色大蛛背部被小蛛遮挡。",
 "两只身体及长足重叠，无法可靠区分。",
 "原图见两大两小，左后方失焦，上方两只小蛛的足端需二次核查。",
 "叶卷内部个体可见性待核。",
 "深色影子和足尖交错，疑似个体数待核。"
]


def build():
    require(CLASSES["bugs"]==["Cockroach","Spider"],"class order")
    seen,ids,known=boundaries()
    history=[p.read_bytes() for p in root.glob("*/acquisition.json")]
    refs={}
    for i,taxon in enumerate(["Pholcus phalangioides","Eratigena atrica","Tegenaria domestica",None,"Lepisma saccharinum"]):
        if taxon:
            for r in options(cache/f"query-{i}.json",taxon):
                refs[(r["query"],r["key"])]=r
    for name,indices in [("mates",[1,3,4,5,7,11]),("twospiders",[2,3,5,6])]:
        for r in options(folder/(name+".json"),None,indices):
            refs[(r["query"],r["key"])]=r
    records=[]
    buf=BytesIO()
    with ZipFile(buf,"w") as z:
        for r in frames():
            i=r["index"]
            key=r["key"]
            ref=refs[(r["query"],key)]
            require(all(r[k]==v for k,v in ref.items()),key)
            r.update(note=notes[i],status="hold")
            records.append(r)
            if i not in proposals:
                continue
            require(screen(r,seen,ids) and not any(key.encode() in b or r["group"].encode() in b for b in history),key)
            require(not fingerprints({"sha:"+r["sha256"],"sha:"+r["frame"]})&seen,key)
            seen.update(tokens(r))
            image=folder/"frames"/(key+".jpg")
            sig=signature(image.read_bytes())
            dist=min((a^b).bit_count() for old in known for a in old for b in sig)
            require(dist>7,key)
            known.append(sig)
            boxes=proposals[i]
            require(bool(boxes)==(r["taxon"]!="Lepisma saccharinum"),key)
            canvas=cv2.imread(str(image))
            lines=[]
            left,top,right,bottom=r["content"]
            for x,y,X,Y in boxes:
                require(left<=x<X<=right and top<=y<Y<=bottom,key)
                lines.append("1 "+" ".join(f"{v:.9f}" for v in ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+"\n")
                cv2.rectangle(canvas,(x,y),(X-1,Y-1),(85,255,60),1)
            raw="".join(lines).encode()
            r.update(status="pending-review",gt=[["Spider",b] for b in boxes],
                     frame_distance=dist,label=sha(raw))
            z.writestr(ZipInfo("bugs/labels/"+key+".txt"),raw)
            ok,b=cv2.imencode(".png",canvas)
            require(ok,key)
            save(folder/"overlay"/(key+".png"),b.tobytes())
    require(len(records)==17 and len(proposals)==6,"coverage")
    data=buf.getvalue()
    save(report/"labels.zip",data)
    save(report/"binding.json",canonical(dict(records=records,classes=CLASSES["bugs"],
        labels=sha(data),split=None,training_approved=False,independent_review_verified=False)))
    print(sha(data),len(records))


if __name__=="__main__":
    build()
