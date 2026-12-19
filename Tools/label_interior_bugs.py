"""Visible extent proposals. Hold incomplete and ambiguous frames without labels."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo
from interior_bug_frames import frames,dest,cv2,save
from interior_bug_sources import inputs,signature,sha,require,fingerprints
from check_interior_bugs import verify,out
from materialize_six_candidates import CLASSES,canonical

# key => (category, visible xyxy boxes, note)
decisions={
 281400452:(1,[[289,24,416,232],[228,281,351,446]],"墙面上、下各一只，分别核对细足末端。"),
 611208933:(1,[],"地下室近景，左侧足出界，上方是投影。"),
 735193927:(0,[[379,271,417,307]],"地砖小目标，保留足部，排除左上和左侧触角。"),
 465309918:(0,[[223,207,407,474]],"织物上腹面朝上，排除两条出画触角。"),
 191385842:(0,[[150,151,312,265]],"厨房白面，排除右侧长触角和黑色开口。"),
 61812931:(0,[[204,171,414,466]],"容器内，排除上方弯曲触角和右侧阴影。"),
 544275743:(1,[],"地砖上细足重叠且有投影，归属不清。"),
 120071544:(1,[],"两只贴靠，长足交叉及出画，暂不拆框。"),
 609857750:(1,[[214,49,395,321],[252,258,368,441]],"白色边框处上方长脚蛛、下方跳蛛，足端交错，分别圈定。"),
 383464644:(1,[],"橙色墙面双蛛，右侧足部被挡，个体交叠难分。"),
 5831187:(1,[[58,196,490,302]],"硬纸板下单蛛，核对左、右细足末端。"),
}

def build():
    seen,_,known=inputs()
    rows=[]
    buf=BytesIO()
    with ZipFile(buf,"w") as z:
        for r in frames():
            key=r["key"]
            cls,boxes,note=decisions[int(key.split("-")[-1])]
            sig=signature((dest/"frames"/(key+".jpg")).read_bytes())
            dist=min((a^b).bit_count() for old in known for a in old for b in sig)
            require(dist>7 and not fingerprints({"sha:"+r["frame"]})&seen,key)
            known.append(sig)
            rows.append(r)
            r.update(status="hold",note=note,frame_distance=dist)
            if not boxes:continue
            image=cv2.imread(str(dest/"frames"/(key+".jpg")))
            lines=[]
            for x,y,X,Y in boxes:
                lines.append(str(cls)+" "+" ".join(f"{v:.9f}" for v in ((x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480))+"\n")
                cv2.rectangle(image,(x,y),(X-1,Y-1),(85,255,60),1)
            raw="".join(lines).encode()
            z.writestr(ZipInfo("bugs/labels/"+key+".txt"),raw)
            ok,png=cv2.imencode(".png",image)
            require(ok,key)
            save(dest/"overlay"/(key+".png"),png.tobytes())
            r.update(status="pending-review",gt=[[CLASSES["bugs"][cls],b] for b in boxes],
                     overlay=sha(png.tobytes()),label=sha(raw))
    require(len(rows)==len(decisions),"inventory")
    data=buf.getvalue()
    save(out/"labels.zip",data)
    save(out/"binding.json",canonical(dict(records=rows,classes=CLASSES["bugs"],
        labels=sha(data),split=None,training_approved=False,independent_review_verified=False)))
    verify()

if __name__=="__main__":build()
