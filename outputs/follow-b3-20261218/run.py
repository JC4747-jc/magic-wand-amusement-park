"""B3: paired PICO depth replay plus known-depth foreground and occluder tests."""
import csv,json,math,sys,tempfile
from pathlib import Path
import cv2
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'follow-p1-20261216'))
import bench
from bench import root,src,read,table
tmp=bench.scratch=root/'.codex-tmp'/here.name
tmp.mkdir(parents=True,exist_ok=True)
holdout='--verify' in sys.argv
prefix='verify-' if holdout else ''

def other_crops():
    crops, manifest=[],[]
    used={(r['recording'],int(r['frame'])) for r in read(here.parent/'follow-b1-20261218/textures.csv')}
    for vid,folder in [('110','ab110-20261214-224706'),('109','ab109-20261214-222206')]:
        files=sorted((root/'.codex-tmp'/folder).glob('*.jpg'))
        pool={}
        for r in read(here.parent/'follow-112-20261216'/('boxes'+vid+'.csv')):
            frame=int(r['frame'])
            if r['model']!='v9' or r['index']=='-1' or (vid,frame) in used:continue
            x,y,X,Y=[round(float(r[k])) for k in ('x1','y1','x2','y2')]
            if min(x,y,640-X,480-Y)>4 and X-x>=24 and Y-y>=30 and float(r['blue'])>=.35 and float(r['confidence'])>=.5:
                pool.setdefault(frame,(x,y,X,Y))
        for j in range(6):
            frame=list(pool)[int((j+.5)*len(pool)/6)]
            x,y,X,Y=pool[frame]
            patch=cv2.imread(str(files[frame-1]),0)[y:Y,x:X]
            manifest.append(dict(recording=vid,frame=frame,texture=len(crops)))
            crops.append(cv2.resize(patch,(32,80)))
    table(here/'verify-textures.csv',manifest)
    return crops

def gray(im):
    b,g,r=cv2.split(im.astype(np.uint16))
    return ((77*r+150*g+29*b)>>8).astype(np.uint8)

def prepare(out):
    records=[]
    def sample(scene,frame,u,v,w,h,fx,baseline,z,tex,left,right):
        sx=max(2,min(24,math.floor(w*.3)-5))
        sy=min(16,math.floor(h*.3)-4)
        outer=min(round(h*.35),int(h/2)-4)
        assert sx>=2 and sy>=2 and outer>sy
        records.append(dict(scene=scene,frame=frame,u=u,v=v,sx=sx,sy=sy,outer=outer,fx=fx,baseline=baseline,z=z,tex=tex,width=w))
        out.write(left.tobytes())
        out.write(right.tobytes())
    for index,r in enumerate(read(here/'detections.csv')):
        if not r['score']: continue
        x,y,X,Y=[float(r[k]) for k in ('x1','y1','x2','y2')]
        if not (x>4 and y>4 and X<636 and Y<476 and X-x>=20 and Y-y>=20): continue
        path=root/'.codex-tmp'/r['directory']
        meta=json.loads((path/'header.json').read_text())
        assert abs(meta['timestamp_ns']-meta['right_timestamp_ns'])<=5000000
        left=gray(cv2.flip(cv2.imread(str(path/'left.png')),0))
        right=cv2.flip(cv2.imread(str(path/'right.png'),0),0)
        assert left.shape==right.shape==(480,640)
        sample('real',index,round((x+X)/2),round((y+Y)/2),X-x,Y-y,
               meta['left_k'][0],math.dist(meta['right_from_left_t'],[0]*3),0,-1,left,right)
    textures=other_crops() if holdout else np.fromfile(root/'.codex-tmp/follow-b1-20261218/patches.bin',np.uint8).reshape(12,80,32)
    scenes=['clear','noise','dim','offset','top','center','rightLoss','background']
    if holdout:scenes+=['edge36','edge56','edge96']
    for d in ((24,36,44) if holdout else (20,32,48)):
        w,h=d,round(2.5*d)
        z=320*.06/d
        for tex,patch in enumerate(textures):
            fg=cv2.resize(patch,(w,h),interpolation=cv2.INTER_LINEAR)
            for scene in scenes:
                rng=np.random.default_rng(1218000+d*100+tex)
                # The ROI is copied into sensor coordinates in Compare.cs.
                # Left box centre in the strip is (152,72). Right shifts left.
                bg=rng.integers(50,151,(144,272),dtype=np.uint8)
                obstacle=rng.integers(20,220,(144,272),dtype=np.uint8)
                for frame in range(12):
                    motion=round((frame+1)*.002*320/z)
                    u=(int(scene[4:]) if scene.startswith('edge') else 320)+motion
                    offset=round(w*.32) if scene=='offset' else 0
                    pair=[]
                    for eye in (0,1):
                        start=motion+12*eye
                        a=bg[:,start:start+208].copy()
                        x=152-w//2-eye*d+offset
                        y=72-h//2
                        if scene!='background':
                            a[y:y+h,x:x+w]=fg if scene!='dim' else 115+(fg.astype(np.int16)-115)//5
                        if scene in ('center','top') and 2<=frame<10:
                            # A nearer horizontal strip covers all columns, with disparity 64.
                            band=slice(64,80) if scene=='center' else slice(0,67)
                            shift=64*eye
                            a[band,:]=obstacle[band,shift:shift+208]
                        if scene=='rightLoss' and eye and 3<=frame<8: a[:]=0
                        if scene=='noise':
                            a=np.clip(a.astype(np.int16)+rng.integers(-9,10,a.shape)+eye*8,0,255).astype(np.uint8)
                        pair.append(a)
                    sample(scene,frame,u,240,w,h,320,.06,z,tex,*pair)
    return records

matcher=src/'Stereo/StereoPatchMatcher.cs'
code=bench.replace_once(matcher.read_text(encoding='utf-8-sig'),
                      'public static class StereoPatchMatcher','public static partial class StereoPatchMatcher')
(tmp/'Matcher.cs').write_text(code,encoding='utf8')
with tempfile.TemporaryDirectory(dir=tmp) as folder:
    data=Path(folder)/'pairs.bin'
    with data.open('wb') as f: cases=prepare(f)
    table(here/(prefix+'inputs.csv'),cases)
    with (tmp/'cases.csv').open('w',newline='') as f:
        csv.writer(f).writerows(r.values() for r in cases)
    bench.compile_and_run('Compare',[tmp/'Matcher.cs',src/'Stereo/TabletopVisualFollow.cs',here/'Compare.cs'],
                          data,'cases.csv',here/(prefix+'events.csv'),*(['verify'] if holdout else []))
