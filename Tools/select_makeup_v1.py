"""Generate deterministic negative candidates and a split audit for manual inspection."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from zipfile import ZipFile

import cv2
import numpy as np
from audit_makeup_v1 import OUT, ZIP, save


def category(row):
    """Find the source object overlapped by V9's highest scoring detection."""
    if not row["boxes"] or not row["original"]:
        return "other", 0.
    x,y,u,v = max(row["boxes"], key=lambda b:b[4])[:4]
    def iou(o):
        _,cx,cy,w,h = o
        a,b,c,d = (cx-w/2)*640,(cy-h/2)*640,(cx+w/2)*640,(cy+h/2)*640
        ov = max(0,min(c,u)-max(a,x))*max(0,min(d,v)-max(b,y))
        return ov/(w*h*640*640+(u-x)*(v-y)-ov)
    best = max(row["original"], key=iou)
    return best[0], iou(best)


def read():
    data = json.loads((OUT/"scan.json").read_bytes())["images"]
    for i,r in enumerate(data):
        assert r["id"]==i
        r["cat"],r["match"] = category(r)
    return data


def nearest_hash(rows, refs):
    h = np.array([[int(v,16) for v in r["phash"]] for r in refs],dtype=np.uint64)
    results = {}
    for r in rows:
        dist = np.bitwise_count(int(r["phash"][0],16)^h).min(axis=1)
        j = np.argmin(dist)
        results[r["id"]] = (int(dist[j]),refs[j]["id"])
    return results


def features(pair):
    idx,raw = pair
    image = cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_GRAYSCALE)
    img = cv2.resize(image,(240,240),interpolation=cv2.INTER_AREA)
    det = cv2.SIFT_create(nfeatures=140,contrastThreshold=.025)
    out = []
    for flipped in (False,True):
        k,d = det.detectAndCompute(cv2.flip(img,1) if flipped else img,None)
        if d is None:
            out.append((None,None))
        else:
            points = np.float32([p.pt for p in k])
            out.append((points,np.sqrt(d/(d.sum(axis=1,keepdims=True)+1e-6))))
    return idx,out


def overlap(args):
    """Rank likely shared views by distinctive, geometrically consistent local features."""
    idx,feats,refs = args
    matcher = cv2.BFMatcher(cv2.NORM_L2)
    results = []
    for k,(p,d) in refs.items():
        if d is None or len(d)<7:
            continue
        for points,desc in feats:
            if desc is None or len(desc)<7:
                continue
            matches = matcher.knnMatch(desc,d,k=2)
            kept = [m for m,n in matches if m.distance<.76*n.distance]
            if len({m.trainIdx for m in kept})<7:
                continue
            src = points[[m.queryIdx for m in kept]]
            dst = p[[m.trainIdx for m in kept]]
            matrix,inliers = cv2.estimateAffine2D(src,dst,ransacReprojThreshold=4.,maxIters=150)
            if matrix is None:
                continue
            mask = inliers.ravel()>0
            count = len(set(tuple(x) for x in dst[mask]))
            if count>=6:
                area = min(cv2.contourArea(cv2.convexHull(a[mask])) for a in (src,dst))/(240*240)
                results.append((int(k),count,round(area,4)))
    return idx,sorted(results,key=lambda t:-t[1])


def screen():
    cv2.setNumThreads(1)
    rows = read()
    test = [r for r in rows if r["split"]=="test"]
    valid = [r for r in rows if r["split"]=="valid" and r["original"]]
    # Set aside the source test partition before considering detector scores.
    near_test = nearest_hash(valid,test)
    valid = sorted([r for r in valid if near_test[r["id"]][0]>10],
                   key=lambda r:hashlib.sha256(r["group"].encode()).hexdigest())[:52]
    held = test+valid
    train = [r for r in rows if r["split"]=="train"]
    near_held = nearest_hash(train,held)
    exclude = {r["group"] for r in train if near_held[r["id"]][0]<=10 or not r["original"]}
    pool = {}
    for r in train:
        if r["group"] in exclude or r["score"]<.28 or r["match"]<.35:
            continue
        k = r["group"]
        if k not in pool or r["score"]>pool[k]["score"]:
            pool[k] = r
    candidates = sorted(pool.values(),key=lambda r:-r["score"])
    print("Train groups excluded",len(exclude),"pool",len(pool),Counter(r["cat"] for r in candidates))
    ids = lambda group: [r["id"] for r in group]
    data = dict(valid=ids(valid),test=ids(test),pool=ids(candidates),excluded=sorted(exclude),
                near_test=near_test,near_held=near_held)
    save("pool.json",data)
    with ThreadPoolExecutor(max_workers=8) as workers, ZipFile(ZIP) as z:
        fs = dict(workers.map(features,((r["id"],z.read(r["path"])) for r in held+candidates)))
        print("Features ready",len(fs))
        refs = {r["id"]:fs[r["id"]][0] for r in held}
        args = [(i,fs[i],{k:t for k,t in refs.items() if k<i}) for i in refs]
        args += [(r["id"],fs[r["id"]],refs) for r in candidates]
        pairs = {i:m for i,m in workers.map(overlap,args) if m}
        print("Possible overlap with holdouts",len(pairs))
        save("similar.json",pairs)


if __name__=="__main__":
    screen()
