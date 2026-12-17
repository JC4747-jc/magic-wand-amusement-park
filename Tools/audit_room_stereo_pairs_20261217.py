"""Reproduce paired visible-surface references from local Middlebury 2014 files."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / '.codex-tmp/room-furniture-holdout-20261122'
cv2.setNumThreads(1)

# Manual, independent left and right visible extents and surface clicks.
# Coordinates on 40% previews, before replay padding. Chair references are partial.
BOXES = {
    'Couch': {'couch': [[0,54,920,789],[0,54,920,629]]},
    'Classroom1': {
        'middle-chair': [[510,583,671,733],[480,583,631,733]],
        'right-chair': [[916,606,1138,768],[868,606,1072,768]]}}
# left x, y, approximate right x, role. Occluders are never target depth.
PROBES = {
    'Couch': [(330,150,252,'couch'),(557,423,455,'couch'),(698,430,607,'couch'),
              (378,465,262,'couch'),(438,165,201,'pole'),(639,179,563,'carton'),
              (860,430,711,'cart-leg')],
    'Classroom1': [(650,623,607,'middle-chair'),(542,654,499,'middle-chair'),
                   (1089,651,1031,'right-chair'),(960,679,902,'right-chair'),
                   (740,616,661,'rail')]}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, expected):
    raw = path.read_bytes()
    if path.suffix == '.json' and hashlib.sha256(raw).hexdigest() != expected:
        lf = raw.replace(b'\r\n', b'\n')
        raw = lf if hashlib.sha256(lf).hexdigest() == expected else lf.replace(b'\n', b'\r\n')
    require(hashlib.sha256(raw).hexdigest() == expected, str(path))
    return raw


def sample_grid(ref, box):
    # CalibratedParkReplayChecks.cs and StereoPatchMatcher.cs at 00ce25a9.
    l,t,r,b=box
    u,v=round((l+r)/2),round((t+b)/2)
    sx,sy=min(24,int((r-l)*.3)-5),min(16,int((b-t)*.3)-4)
    require(min(sx,sy)>0,box)
    return [[x,y,round(float(ref[y,x]),5)] for y in (v-sy,v,v+sy) for x in (u-sx,u,u+sx)]


def run(root, preview=None, native_only=False):
    receipt = 'a3708afd79e11808c2e3825fb4c4c1a677a0753e17a2d8c35564445c39053328'
    replay = '908cfcc88b2209374b48a014e90031d68cfe0fc6a3bc538be9d1a28c207ef396'
    meta=ROOT/'Reports/room-stereo-labels-20261217'
    selected = json.loads(checked(meta/'acquisition.json', receipt))['selected']
    cases = json.loads(checked(meta/'calibrated-input.json', replay))['cases']
    old=json.loads(checked(meta/'holdout.json','39d80784f2784a7eaf9bf7bbb3d2a9688e871be954ddde98e434e04e1b52ce51'))
    require([c['dataset'] for c in cases] == ['Couch-detail','Couch-depth','Classroom1'], 'cases')
    result = dict(parent='00ce25a90bd40d23114ccc2fa8b1339614983e71',
                  scope='Partial public stereo references only. No PICO pose, timing or training approval.',
                  training_approved=False, coordinate_system='Native top-left pixels, half-open xyxy. Right points projected from left GT.',
                  acquisition_sha256=receipt, calibrated_sha256=replay, sources={})
    if preview:
        preview.mkdir(parents=True, exist_ok=True)
    for name, boxes in BOXES.items():
        src = root/name
        inputs = {}
        for row in selected:
            if row['scene'] != name:
                continue
            file = row['name']
            require(file in ('im0.png','im1.png','disp0.pfm','disp0-n.pgm','calib.txt'),file)
            checked(src/file,row['sha256'])
            inputs[file] = dict(url=row['url'],sha256=row['sha256'])
        require(len(inputs)==5,name)
        cal = dict(line.split('=',1) for line in (src/'calib.txt').read_text().splitlines())
        w,h = int(cal['width']),int(cal['height'])
        cams = [np.array(list(map(float,re.findall(r'[-.\d]+',cal[k])))).reshape(3,3)
                for k in ('cam0','cam1')]
        f,offset,baseline = cams[0][0,0],float(cal['doffs']),float(cal['baseline'])/1000
        require(abs(cams[1][0,2]-cams[0][0,2]-offset)<1e-5 and baseline>0,name)
        with (src/'disp0.pfm').open('rb') as fp:
            require(fp.readline().strip()==b'Pf' and list(map(int,fp.readline().split()))==[w,h],name)
            # PFM magnitude is not a divisor for Middlebury disparity pixels.
            require(float(fp.readline()) < 0,'expected little endian')
            disp=np.frombuffer(fp.read(),'<f4').reshape(h,w)[::-1]
        mask=cv2.imread(str(src/'disp0-n.pgm'),-1)
        require(mask.shape==(h,w),name)
        native = {key:[[round(x*2.5) for x in box] for box in pair] for key,pair in boxes.items()}
        for pair in native.values():
            for l,t,r,b in pair:
                require(0<=l<r<=w and 0<=t<b<=h,pair)
        probes=[]
        for a,b,c,key in PROBES[name]:
            x,y=round(a*2.5),round(b*2.5)
            area=np.s_[y-6:y+7,x-6:x+7]
            good=disp[area][(mask[area]>0)&np.isfinite(disp[area])&(disp[area]>0)]
            require(len(good)>=152 and np.ptp(np.percentile(good,[10,90]))<3,key)
            d=float(np.median(good))
            u=x-d
            require(0<=u<w and abs(u-c*2.5)<4,key)
            if key in native:
                for xx,(l,t,r,bot) in zip((x,u),native[key]):
                    require(l<=xx<r and t<=y<bot,key)
            probes.append(dict(role=key,target=key in native,left=[x,y],right=[round(u,3),y],
                               support=len(good),disparity_px=round(d,4),z_m=round(float(f*baseline/(d+offset)),5)))
        outputs={}
        for case in ([] if native_only else cases):
            if case['sourceDataset']!=name:
                continue
            folder=root/'calibrated'/case['dataset']
            require(case['sourceReceiptSha256']==receipt and case['baselineMetres']==baseline,name)
            for file,sha in case['files'].items():
                checked(folder/file,sha)
            ref=np.fromfile(folder/'reference-depth.f32','<f4').reshape(480,640)
            fx,fy,cx,cy=case['intrinsics']
            points=[]
            for point in probes:
                pair=[]
                for eye,cam in zip(('left','right'),cams):
                    x,y=point[eye]
                    pair.append([round((x-cam[0,2])*fx/f+cx),round((y-cam[1,2])*fy/f+cy)])
                require(all(0<=x<640 and 0<=y<480 for x,y in pair),pair)
                x,y=pair[0]
                z=float(ref[y,x])
                require(abs(z-point['z_m'])<.05,(name,point,z))
                points.append(dict(role=point['role'],left=pair[0],right=pair[1],reference_m=round(z,5)))
            grid={t['id']:sample_grid(ref,t['bbox']) for t in old['cases'][case['dataset']]['targets']}
            if preview:
                overlay=cv2.imread(str(folder/'left.png'))
                for points_in_box in grid.values():
                    for x,y,z in points_in_box:
                        color=(255,0,255) if z==0 else (0,255,0) if .2<=z<=3 else (255,255,0)
                        cv2.circle(overlay,(x,y),3,color,1)
                require(cv2.imwrite(str(preview/(case['dataset']+'-grid.png')),overlay),name)
            outputs[case['dataset']]=dict(files=case['files'],points=points,legacy_box_grid_xy_z_m=grid)
        result['sources'][name]=dict(inputs=inputs,dimensions=[w,h],boxes_left_right=native,
                                     probes=probes,replays=outputs)
        if preview:
            views=[]
            for i,eye in enumerate(('left','right')):
                im=cv2.imread(str(src/f'im{i}.png'))
                require(im.shape==(h,w,3),eye)
                for pair in native.values():
                    l,t,r,b=pair[i]
                    cv2.rectangle(im,(l,t),(r-1,b-1),(255,220,20),6)
                for j,point in enumerate(probes,1):
                    x,y=map(round,point[eye])
                    color=(90,255,90) if point['target'] else (20,140,255)
                    cv2.circle(im,(x,y),15,color,5)
                    cv2.putText(im,str(j),(x+17,y),0,1.4,color,4)
                if name=='Classroom1':
                    im=im[1300:,950:]
                views.append(cv2.resize(im,None,fx=.31,fy=.31,interpolation=cv2.INTER_AREA))
            require(cv2.imwrite(str(preview/(name+'.jpg')),np.hstack(views)),name)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=DEFAULT)
    parser.add_argument('--preview',type=Path)
    parser.add_argument('--native-only',action='store_true',help='Use only the ten original files, without local replay bins.')
    args=parser.parse_args()
    print(json.dumps(run(args.root,args.preview,args.native_only),indent=2))

