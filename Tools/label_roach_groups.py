"""Visible extent proposals. Hold incomplete and ambiguous frames without labels."""
from io import BytesIO
from zipfile import ZipFile,ZipInfo
from roach_group_frames import frames,dest,cv2,save
from roach_group_sources import inputs,signature,sha,require,fingerprints
from check_roach_groups import verify,out
from materialize_six_candidates import CLASSES,canonical

# key => (category, visible xyxy boxes, note)
decisions={
 773136415:(0,[[285,243,350,301]],"酒店湿面若虫，保留上侧足尖，排除向左长触角。"),
 773136422:(0,[[294,247,340,291]],"同次观察，指旁单体，排除上侧触角。"),
 694201844:(0,[[165,136,400,281]],"木纹面透明容器下，区分反射和足端。"),
 694202054:(0,[[241,49,346,328]],"同次观察侧身，向下延伸触角排除。"),
 769835886:(0,[[292,177,412,237]],"饲养环境，木头上方单只，右下鼠妇不标。"),
 602386186:(0,[[299,201,364,333]],"织物上单体，排除投影和向上长触角。"),
 249439103:(0,[[37,153,395,353]],"红色个体，右上为蚂蚁。"),
 144318289:(0,[[312,135,491,392]],"标尺旁单体，保留右侧足尖。"),
 694796954:(0,[],"透过管壁，足部难辨。"),
 293449571:(0,[[268,97,381,257]],"叶片上单只若虫，排除长触角。"),
 15667287:(0,[],"树皮群聚，互相遮挡无法确认数量。"),
 682474071:(0,[],"两只明显交叠，腹部及足端归属需核对。"),
 40070042:(0,[[137,83,280,302],[257,23,477,253]],"粗糙表面，取原图下部，左下及右上各一。足端相交，右上足在裁边处截断，排除长触角。上方疑似蜕皮区域不在训练画幅内。"),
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
