"""Bind reviewed visible extents to the exact letterboxed frame, never the original."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo
from bug_source_intake import (folder as previous,root,tokens,screen,boundaries,
    fingerprints,sha,json,require,signature)
from frame_multiple_bugs import frames,save,cv2
from materialize_six_candidates import CLASSES,canonical

from collect_multiple_bugs import dest as folder
from verify_multiple_bugs import out as report,verify

proposals={
 0:(0,[[168,53,535,362]]),
 1:(0,[[49,134,445,329]]),
 3:(0,[[166,133,517,340]]),
 6:(1,[[282,218,337,254],[318,230,371,277]])
}
notes=[
 "石面单体，足与草茎交叉，右下长触角排除。",
 "腹面朝上，排除弯曲触角及下方阴影。",
 "密集若虫，重叠个体数量难以确认。",
 "掌上单体，保留足端，排除左上触角。与第0帧同观察，必须同组。",
 "主体截断，近距离正面。",
 "原图有多只，草茎遮挡且左上个体不完整，需逐一核对。",
 "双蛛，左上与右下各一，按原图足端反算，交错细足归属待核。",
 "两只紧密重叠，带水印。",
 "蛛网逆光，足端截断，右上个体虚焦。"
]

def build():
    seen,ids,known=boundaries()
    prior=(report.parent/previous.name/"binding.json").read_bytes()
    require(sha(prior)=="2985cbd7f8c86441a50f090cada4057e6fca3a145fd256d891c7d19f67e67022","prior")
    for item in json.loads(prior)["records"]:
        seen.update(tokens(item))
        for path,field in [(previous,"sha256"),(previous/"frames","frame")]:
            raw=(path/(item["key"]+".jpg")).read_bytes()
            require(sha(raw)==item[field],"prior image")
            known.append(signature(raw))
    history=[p.read_bytes() for p in root.glob("*/acquisition.json")]
    groups={}
    records=[]
    buf=BytesIO()
    with ZipFile(buf,"w") as z:
        for r in frames():
            i=r["index"]
            key=r["key"]
            sig=signature((folder/(key+".jpg")).read_bytes())
            r["distance"]=min((a^b).bit_count() for old in known for a in old for b in sig)
            r.update(note=notes[i],status="hold")
            records.append(r)
            if i not in proposals:
                continue
            require(screen(r,seen,ids) and not any(key.encode() in b or r["group"].encode() in b for b in history),key)
            require(not fingerprints({"sha:"+r["sha256"],"sha:"+r["frame"]})&seen,key)
            require(r["distance"]>7 and groups.setdefault(r["group"],r["page"])==r["page"],key)
            source_sig=sig
            image=folder/"frames"/(key+".jpg")
            sig=signature(image.read_bytes())
            dist=min((a^b).bit_count() for old in known for a in old for b in sig)
            require(dist>7,key)
            known.extend([source_sig,sig])
            cls,boxes=proposals[i]
            require(bool(boxes)==(r["taxon"]!="Lepisma saccharinum"),key)
            canvas=cv2.imread(str(image))
            lines=[]
            left,top,right,bottom=r["content"]
            for x,y,X,Y in boxes:
                require(left<=x<X<=right and top<=y<Y<=bottom,key)
                lines.append(str(cls)+" "+" ".join(f"{v:.9f}" for v in ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+"\n")
                cv2.rectangle(canvas,(x,y),(X-1,Y-1),(85,255,60),1)
            raw="".join(lines).encode()
            r.update(status="pending-review",gt=[[CLASSES["bugs"][cls],b] for b in boxes],
                     frame_distance=dist,label=sha(raw))
            z.writestr(ZipInfo("bugs/labels/"+key+".txt"),raw)
            ok,b=cv2.imencode(".png",canvas)
            require(ok,key)
            save(folder/"overlay"/(key+".png"),b.tobytes())
    require(len(records)==9 and len(proposals)==4,"coverage")
    data=buf.getvalue()
    save(report/"labels.zip",data)
    save(report/"binding.json",canonical(dict(records=records,classes=CLASSES["bugs"],
        labels=sha(data),split=None,training_approved=False,independent_review_verified=False)))
    verify()


if __name__=="__main__":
    build()


