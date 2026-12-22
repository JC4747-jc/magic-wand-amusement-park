"""Audit opt-in discovery sessions. Never assign device acceptance automatically."""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
from verify_pico_stereo_capture import verify,require,read_file,sha

PROFILES=json.loads((ROOT/'object-detection-demo/scene_profiles.json').read_bytes())
ROUTES=set(PROFILES)-{'lighter'}
GESTURES={1:'A',2:'B',4:'C',8:'D',16:'Scale'}

def check(folder,wire):
    root,wire=Path(folder).resolve(),Path(wire).resolve()
    report=verify(root,'unverified',require_picf_binding=True)
    data=read_file(wire,'wire.jsonl',1024**2)
    index={}
    for line in data.splitlines():
        r=json.loads(line)
        key=r['frame_id'],r['timestamp']
        require(all(type(n)==int and n>0 for n in key) and key not in index and len(index)<1200,'Invalid packet key')
        require((r['scene'],r['width'],r['height'])==('discovery',640,480),'Wrong packet type')
        index[key]=r['sha256']
    matched={}
    cache={}
    def packet(frame,stamp):
        if (frame,stamp) in cache:
            return cache[frame,stamp]
        digest=index.get((frame,stamp))
        require(digest,'Missing PC frame')
        base=f'{frame}-{stamp}'
        raw=read_file(wire,base+'.jpg',2*1024**2)
        require(sha(raw)==digest,'Changed JPEG')
        answer=read_file(wire,base+'.json',65536)
        f=json.loads(answer)
        require((f['frame_id'],f['timestamp'],f['scene'],f['width'],f['height'])==(frame,stamp,'discovery',640,480),'PC reply mismatch')
        cache[frame,stamp]=(f,dict(jpeg=digest,reply=sha(answer)))
        return cache[frame,stamp]

    for row in report['frames']:
        if row['reply']['scene']!='discovery':
            continue
        num=row['frame_id']
        f,hashes=packet(num,row['sent_timestamp_ms'])
        raw=read_file(root,row['reply']['path'],65536)
        require(sha(raw)==row['reply']['sha256'] and json.loads(raw)==f,'Device and PC replies differ')
        matched[num]=(row['capture_ns'],row['sent_timestamp_ms'],hashes)
    require(matched,'No matched stereo discovery frames')
    def source(ref,route,target):
        if not ref or ref.get('frame_id')==0:
            return None
        frame,stamp,ns=[ref[k] for k in ('frame_id','sent_timestamp_ms','capture_ns')]
        require(all(type(n)==int and n>0 for n in (frame,stamp,ns)),'Invalid frame reference')
        require(isinstance(target,str) and target and ref['label'] in PROFILES[route]['allowed'],'Unexpected selected label')
        f,hashes=packet(frame,stamp)
        require(f['status']=='OK','Error reply used for selection')
        det=[x for x in f['detections'] if x.get('instance_id')==target]
        require(len(det)==1,'Missing or ambiguous target')
        x=det[0]
        require(x.get('target_scene')==route and x.get('class')==ref['label'] and
                x.get('class_name',ref['label'])==ref['label'],'Target route mismatch')
        require(type(x['confidence']) in (int,float) and .5<=x['confidence']<=1,'Low confidence')
        if frame in matched:
            require(matched[frame]==(ns,stamp,hashes),'Wrong stereo reference')
        else:
            require(not any(y['frame_id']==frame or y['capture_ns']==ns for y in report['frames']),'Conflicting stereo reference')
        return dict(frame=frame,stamp=stamp,ns=ns,label=ref['label'],stereo=frame in matched,**hashes)

    hands=list(root.glob('hand-samples-*.jsonl'))
    require(len(hands)==1,'Need exactly one hand journal')
    buf=read_file(root,hands[0].name,8*1024**2)
    events=[]
    for i,line in enumerate(buf.splitlines(),1):
        h=json.loads(line)
        require(i<=6000 and h['schema']==1 and h['sequence']==i,'Hand journal gap')
        route=h['scene']
        if h['spell_accepted'] is not True or route=='lighter':
            continue
        require(route in ROUTES,'Unknown physical scene')
        require(type(h['recognized'])==int and h['recognized'] in GESTURES,'Unknown action')
        target=h['target_after']
        lock,latest=[source(h.get(k),route,target) for k in ('selection_source','latest_source')]
        if lock and latest:
            require(all(lock[k]<=latest[k] for k in ('frame','stamp','ns')) and lock['label']==latest['label'],'Source ordering or label mismatch')
        events.append(dict(line=i,scene=route,action=GESTURES[h['recognized']],selected=lock,latest=latest,
                           both_stereo=bool(lock and latest and lock['stereo'] and latest['stereo'])))
    return dict(status='Internal consistency only',device_accepted=False,hand_sha256=sha(buf),wire_sha256=sha(data),
                stereo_matches=len(matched),events=events)
if __name__=='__main__':
    print(json.dumps(check(*sys.argv[1:]),indent=2))
