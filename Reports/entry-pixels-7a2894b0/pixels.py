"""Check Bridge discovery image bytes in addition to the two reply journals."""
import io
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'entry-evidence-a24d14bc'))
from join import check, verify, read_file, sha, require

cv2.setNumThreads(1)

def compare(rgba, raw):
    # Reject unexpected dimensions before allocating a decoded image.
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format=='JPEG' and im.size==(640,480) and im.mode=='RGB','Unexpected JPEG format')
    decoded=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    require(decoded is not None and decoded.shape==(480,640,3),'Cannot decode JPEG')
    left=np.frombuffer(rgba,np.uint8).reshape(480,640,4)
    bgr=cv2.cvtColor(left,cv2.COLOR_RGBA2BGR)
    def measure(view):
        ok, encoded=cv2.imencode('.jpg',view,[cv2.IMWRITE_JPEG_QUALITY,90])
        require(ok,'JPEG reference generation failed')
        return encoded.tobytes()==raw, round(float(cv2.norm(decoded,view,cv2.NORM_L1)/decoded.size),4)
    normal,mae=measure(bgr)
    inverted,flip_mae=measure(cv2.flip(bgr,0))
    state=('ambiguous' if inverted else 'exact') if normal else ('flipped' if inverted else 'review')
    return dict(state=state,mae=mae,flipped_mae=flip_mae,jpeg=sha(raw),left_rgba=sha(rgba))

def audit(folder,wire):
    root,wire=Path(folder).resolve(),Path(wire).resolve()
    result=check(root,wire)
    frames=verify(root,'unverified',require_picf_binding=True)['frames']
    index=read_file(wire,'wire.jsonl',1024**2)
    require(sha(index)==result['wire_sha256'],'Wire journal changed')
    digests={(r['frame_id'],r['timestamp']):r['sha256'] for r in map(json.loads,index.splitlines())}
    observations={}
    for row in frames:
        if row['reply']['scene']!='discovery':
            continue
        n,stamp,ns=row['frame_id'],row['sent_timestamp_ms'],row['capture_ns']
        name=f'{ns}-left.rgba'
        rgba=read_file(root,name,640*480*4)
        raw=read_file(wire,f'{n}-{stamp}.jpg',2*1024**2)
        require(sha(rgba)==row['image_sha256'][name] and sha(raw)==digests.get((n,stamp)),'Image changed')
        observations[n]=dict(stamp=stamp,ns=ns,**compare(rgba,raw))
    require(len(observations)==result['stereo_matches'],'Stereo sample set changed')
    for event in result['events']:
        for ref in (event['selected'],event['latest']):
            if not ref:
                continue
            ref['pixels']='unsampled'
            if ref['stereo']:
                item=observations.get(ref['frame'])
                require(item and all(item[k]==ref[k] for k in ('ns','stamp','jpeg')),'Frame changed during check')
                ref['pixels']=item['state']
        event['both_exact']=event['both_stereo'] and all(event[k]['pixels']=='exact' for k in ('selected','latest'))
    result['frames']=observations
    result['review_frames']=[n for n,x in observations.items() if x['state']!='exact']
    result['opencv']=cv2.__version__
    return result

if __name__=='__main__':
    print(json.dumps(audit(*sys.argv[1:]),indent=2))
