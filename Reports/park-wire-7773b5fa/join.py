"""Join one Park profile to stereo rows and report hand context separately."""
import io
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from wire import LABELS, MAX_FRAME
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from verify_pico_stereo_capture import verify, require, read_file, sha


def check(folder, wire, scene):
    require(scene in LABELS, 'Unsupported scene')
    root, wire = Path(folder).resolve(), Path(wire).resolve()
    result = verify(root, 'unverified', require_picf_binding=True)
    data = read_file(wire, 'wire.jsonl', 1024**2)
    index = {}
    for line in data.splitlines():
        item = json.loads(line)
        key = item['frame_id'], item['timestamp']
        require(all(type(x) is int and x > 0 for x in key) and key not in index and len(index)<1200,
                'Invalid or repeated PICF identity')
        require((item['scene'], item['width'], item['height']) == (scene, 640, 480), 'Unexpected header')
        index[key] = item['sha256']
    result.update(wire_sha256=sha(data), profile=scene, hand_context=[], scene_frames=0, causal_selection_verified=False)
    seen = {}
    for row in result['frames']:
        if row['reply']['scene'] != scene:
            continue
        result['scene_frames'] += 1
        frame, ns = row['frame_id'], row['capture_ns']
        stamp = row['sent_timestamp_ms']
        raw = read_file(wire, f'{frame}-{stamp}.jpg', MAX_FRAME)
        require(index.get((frame, stamp)) == sha(raw), 'JPEG hash or timestamp mismatch')
        with Image.open(io.BytesIO(raw)) as im:
            require(im.format=='JPEG' and im.size==(640,480), 'Unexpected JPEG')
            rgb = np.asarray(im.convert('RGB'), dtype=np.int16)
        name = f'{ns}-left.rgba'
        left = read_file(root, name, 640*480*4)
        require(sha(left)==row['image_sha256'][name], 'Left image changed')
        original = np.frombuffer(left, np.uint8).reshape(480,640,4)[:,:,:3]
        errors = [float(np.abs(rgb-view).mean()) for view in (original, original[::-1])]
        row.update(jpeg_sha256=sha(raw), rgb_mae=errors[0], flipped_mae=errors[1])
        reply = read_file(root, row['reply']['path'], 65536)
        require(sha(reply)==row['reply']['sha256'], 'Reply changed')
        seen[frame, ns] = [] if row['reply']['status'] != 'OK' else [(x.get('instance_id'), x.get('class_name') or x.get('class')) for x in json.loads(reply)['detections']]
    require(seen, 'No recorded replies for requested scene')
    def source_ref(source, target):
        if source is None:
            return None
        require(isinstance(source,dict) and type(source.get('frame_id')) is int, 'Malformed source')
        if source['frame_id'] == 0:
            return None
        frame, stamp, ns = (source[k] for k in ('frame_id', 'sent_timestamp_ms', 'capture_ns'))
        require(all(type(x) is int and x > 0 for x in (frame, stamp, ns)), 'Invalid source timing')
        label = source['label']
        require(label in LABELS[scene] and isinstance(target,str) and target, 'Invalid physical source')
        digest = index.get((frame, stamp))
        if digest:
            name = f'{frame}-{stamp}.jpg'
            require(sha(read_file(wire, name, MAX_FRAME)) == digest, 'Source JPEG mismatch')
        recorded = next((x for x in result['frames'] if x['frame_id']==frame or x['capture_ns']==ns), None)
        if recorded:
            require((frame, stamp, ns)==(recorded['frame_id'],recorded['sent_timestamp_ms'],recorded['capture_ns']),
                    'Source conflicts with recorded pose')
            identities = seen.get((frame,ns),[])
            require([cls for identity,cls in identities if identity == target] == [label], 'Selected target or label missing from source reply')
        return dict(**source, jpeg_sha256=digest, matched_stereo_reply=recorded is not None)

    hands = list(root.glob('hand-samples-*.jsonl'))
    require(len(hands)<=1, 'Ambiguous hand journals')
    if hands:
        buf = read_file(root, hands[0].name, 8*1024**2)
        result['hand_sha256'] = sha(buf)
        for i, line in enumerate(buf.splitlines(), 1):
            require(i<=6000, 'Excess hand samples')
            h = json.loads(line)
            if h['scene']!=scene or h['spell_accepted'] is not True:
                continue
            key = h['last_recorded_reply_frame_id'], h['last_recorded_reply_capture_ns']
            require(all(type(v) is int for v in key), 'Invalid reference')
            target = h.get('target_after')
            dim = h.get('recognized')
            require(type(dim) is int and dim in (1,2,4,8), 'Unknown action')
            action = {1:'A',2:'B',4:'C',8:'D'}[dim]
            age = h['last_recorded_reply_age_seconds']
            require(type(age) in (int,float) and math.isfinite(age), 'Invalid age')
            matches = [cls for identity,cls in seen.get(key,[]) if target and identity==target]
            lock = source_ref(h.get('selection_source'), target)
            latest = source_ref(h.get('latest_source'), target)
            if lock and latest:
                require(lock['label']==latest['label'], 'Target category changed')
                require(all(lock[k]<=latest[k] for k in ('capture_ns','frame_id')), 'Selection after latest observation')
            result['hand_context'].append(dict(line=i, action=action, target=target,
                both_replies_matched=bool(lock and latest and lock['matched_stereo_reply'] and latest['matched_stereo_reply']), reference=key, age_seconds=age,
                selection_source=lock, latest_source=latest,
                linked=key in seen and age>=0, classes_in_referenced_reply=matches if age>=0 else []))
    result['matched_action_counts'] = {
        action: sum(x['action']==action and x['both_replies_matched'] for x in result['hand_context'])
        for action in 'ABCD'}
    return result


if __name__=='__main__':
    if len(sys.argv)!=4:
        raise SystemExit('Use join.py HEADSET_FOLDER WIRE_FOLDER SCENE')
    print(json.dumps(check(*sys.argv[1:]), indent=2))
