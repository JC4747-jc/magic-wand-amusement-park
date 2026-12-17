"""Derive a separate development archive. Keep the frozen comparison and test sets untouched."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo
import json,hashlib,shutil
from verify_six_644 import inspect_archive,require,digest

base=Path('.codex-tmp/yolo-training')
src=base/'six-dev-644-20261218.zip'
dst=base/'six-dev-644-r1-20261218.zip'
out=Path('Reports/six-644-r1-20261218')
tree='tree/commons-34656434'
decisions={
    'pet/commons-52117486':'左侧长吻、下垂耳的狗，右侧三角耳、条纹脸的猫。两个框覆盖墙顶以上可见部分。',
    'room/commons-23228287':'后排金色椅背左边缘和上缘可辨，保留小框。桌下遮挡区域不外推。共四椅一桌。',
    'room/commons-458854':'左侧有截断黑椅，桌后可见第二把椅子的靠背。壁炉前是多层横板，没有明确椅座和靠背。保留两椅一桌。',
    'statue/commons-16506855':'球和权杖均由雕像手持，与人物同属可见雕塑轮廓。框底在足部，未计入石座。',
    tree:'右岸可见独立树干、树冠和落地点。按单株整树规则追加右后方一株，保留前景树框。'
}

def check_change(old,new):
    require(new.startswith(old) and len(old.splitlines())==1 and len(new.splitlines())==2,'append only')
    for row,goal in zip(new.splitlines(),[(12,44,844,1032),(802,676,957,843)]):
        c,x,y,w,h=map(float,row.split())
        xyxy=[(x-w/2)*960,(y-h/2)*1080,(x+w/2)*960,(y+h/2)*1080]
        require(c==0 and all(abs(a-b)<.001 for a,b in zip(xyxy,goal)),'tree class or bounds')

def verify(before,after,label,patch):
    require(before.namelist()==after.namelist() and len(after.namelist())==1294,'members')
    delta=[]
    for k in before.namelist():
        a,b=before.read(k),after.read(k)
        if a!=b:
            require(k==label and b==patch,k)
            check_change(a,b)
            delta.append(k)
    require(delta==[label],'unexpected difference')

def main():
    cat,summary=inspect_archive(src)
    raw=Path('Reports/six-review-20261218/visual.json').read_bytes()
    require(digest(raw)=='54eaf6c90db3fa2093b53bce948d6ae5e7463c311c9b2a938bf657b3c30351c6','review')
    flagged={k for k,v in json.loads(raw)['notes'].items() if v['check']}
    require(flagged==set(decisions)-{tree},'flagged rows changed')
    patch=Path('Reports/negatives-20261218/commons-34656434.proposed.txt').read_bytes()
    require(digest(patch)=='cfb0809b8130b6e45eb493dda1c53f926f6da4d5f73fcdd9d9171c9687365a16','patch')
    changes={}
    for key,reason in decisions.items():
        p,name=key.split('/')
        image=p+'/valid/images/'+name+'.jpg'
        item=cat['images'][image]
        changes[key]=dict(image=image,image_sha256=item['sha256'],label=item['label'],
                          before=item['label_sha256'],after=digest(patch) if key==tree else item['label_sha256'],
                          action='append' if key==tree else 'keep',reason=reason)
    label=changes[tree]['label']
    with ZipFile(src) as before:
        check_change(before.read(label),patch)
        if not dst.exists():
            require(shutil.disk_usage(base).free>20*1024**3,'disk floor')
            tmp=dst.with_suffix('.partial')
            with ZipFile(tmp,'x') as z:
                for k in before.namelist():
                    z.writestr(ZipInfo(k),patch if k==label else before.read(k))
            with ZipFile(tmp) as after:verify(before,after,label,patch)
            tmp.rename(dst)
        with ZipFile(dst) as after:verify(before,after,label,patch)
    with dst.open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
    counts=summary['counts']
    counts['boxes']+=1
    summary['profiles']['tree']['valid']['boxes']['Tree']+=1
    require(counts['boxes']==759 and sum(sum(p['valid']['boxes'].values()) for p in summary['profiles'].values())==135,'counts')
    report=dict(parent='d4bbef6867bfd182e53ca44ab7c851afe4c04715',original=cat['archive'],revision=pin,
                original_review=digest(raw),changed_members=[label],decisions=changes,counts=counts,
                profiles=summary['profiles'],review_after_predictions=True,independent_review=False,
                frozen_test_used=False,deployed=False)
    out.mkdir(exist_ok=True)
    (out/'revision.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(pin,counts)

if __name__=='__main__':main()
