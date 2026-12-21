"""Manual positive labels in pixel coordinates, YOLO output and review overlays."""
from frames import frames,dest,save,sha,json,cv2
from pathlib import Path
from zipfile import ZipFile,ZipInfo
from io import BytesIO
from bug_source_intake import tokens
from silver_fit import bindings
assert __debug__
here=Path(__file__).parent
boxes={
    653812537:([238,169,399,308],"木地板黑色目标，排除向左延伸的长触角。"),
    640964060:([195,135,456,387],"透明盒内腹面，左后部被纸巾遮挡，仅框可见部分。"),
    647738957:([89,198,389,474],"左侧足触边，排除向上伸出的触角及反射。"),
    638442930:([220,171,370,337],"木屑上单只，足尖与木屑交叠，排除长触角。"),
    625863741:([140,80,473,368],"左侧足触边，保留可见范围。"),
    618595329:([307,133,424,217],"黄色背景小目标，排除左下反光。"),
    592774278:([150,143,436,422],"白色容器内，包含下方伸出的长足。"),
    554187722:([175,45,462,393],"浅色表面，排除腹部下方阴影。"),
    544267518:(None,"两个个体足部交叠且有反射，暂缓标注。"),
    735968772:([256,71,378,384],"浅色背景，上下两端细足均计入。"),
    693750209:([382,128,453,220],"小目标，左侧浅色足需复核。"),
}
rows=list(frames())
seen=set().union(*(tokens(x) for x in bindings()))
data=BytesIO()
names=["Cockroach","Spider"]
with ZipFile(data,"w") as z:
    for r in rows:
        key=r["key"]
        assert not tokens(r)&seen
        seen.update(tokens(r))
        rect,note=boxes.pop(int(key.split("-")[-1]))
        r.update(note=note,status="hold")
        if rect is None:continue
        cls=int(r["taxon"]!="Blatta orientalis")
        x,y,X,Y=rect
        a,b,c,e=r["content"]
        assert a<=x<X<=c and b<=y<Y<=e
        vals=[(x+X)/1280,(y+Y)/960,(X-x)/640,(Y-y)/480]
        raw=(str(cls)+" "+" ".join(f"{v:.9f}" for v in vals)+"\n").encode()
        path=r["side"]+"/labels/"+key+".txt"
        z.writestr(ZipInfo(path),raw)
        r.update(label=path,label_sha256=sha(raw),gt=[[names[cls],rect]],status="pending-review")
        im=cv2.imread(str(dest/"frames"/(key+".jpg")))
        cv2.rectangle(im,(x,y),(X-1,Y-1),(50,255,30),1)
        cv2.imwrite(str(dest/(key+"-check.png")),im)
assert not boxes
save(here/"labels.zip",data.getvalue())
save(here/"binding.json",json.dumps(dict(records=rows,classes=names,independent=False,
    labels_sha256=sha(data.getvalue()),training_approved=False),ensure_ascii=False,indent=2).encode())
