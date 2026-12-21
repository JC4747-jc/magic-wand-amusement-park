"""Check raw stereo bundles written by PicoStereoCapture, before annotation."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np


WIDTH = 640
HEIGHT = 480
MAX_PAIRS = 60
PAIR_GAP_LIMIT_NS = 5_000_000
REPLY_PAYLOAD_LIMIT = 64 * 1024
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'Assets/Scripts/Perception/Stereo/PicoStereoCapture.cs'
sys.path.insert(0, str(ROOT / 'object-detection-demo'))
from scene_protocol import SCENES


def require(accepted, description):
    if not accepted:
        raise ValueError(description)


def read_file(root, name, maximum_size):
    path = root / name
    require(path.parent == root and path.resolve() == path, f'Unexpected path for {name}')
    with path.open('rb') as stream:
        data = stream.read(maximum_size + 1)
    require(0 < len(data) <= maximum_size, f'{name} is empty or exceeds {maximum_size} bytes')
    return data


def sha(data):
    return hashlib.sha256(data).hexdigest()


def numeric_fields(row, fields, label):
    values = tuple(row[key] for key in fields)
    require(all(type(value) in (float, int) and math.isfinite(value) for value in values),
            f'{label} has a non-finite or non-numeric component')
    return values


def positive_int(value, label):
    require(type(value) is int and value > 0, f'{label} must be a positive integer')
    return value


def pose(value, label):
    position = numeric_fields(value['position'], 'xyz', label)
    rotation = numeric_fields(value['rotation'], 'xyzw', label)
    require(math.isclose(math.hypot(*rotation), 1.0, abs_tol=0.002),
            f'{label} rotation is not a unit quaternion')
    return position


def intrinsics(value, label):
    result = numeric_fields(value, 'xyzw', label)
    fx, fy, cx, cy = result
    require(fx > 0 and fy > 0 and 0 <= cx < WIDTH and 0 <= cy < HEIGHT, f'Invalid {label}')
    return result


def dimensions(value, label):
    require((value['width'], value['height']) == (WIDTH, HEIGHT), f'{label} is not {WIDTH}x{HEIGHT}')


def check_calibration(calibration):
    dimensions(calibration, 'Calibration')
    for side in ('left', 'right'):
        intrinsics(calibration[f'{side}_intrinsics'], f'{side} calibration intrinsics')
    positions = [pose(calibration[f'{side}_camera_to_headset'], f'{side} calibration pose')
                 for side in ('left', 'right')]
    baseline, = numeric_fields(calibration, ('baseline_m',), 'calibration baseline')
    require(baseline >= 0.01 and math.isclose(math.dist(*positions), baseline, abs_tol=0.0001),
            'Calibration baseline differs from distance between camera centers')
    return baseline


def read_journal(root, filename):
    data = read_file(root, filename, 256 * 1024)
    require(data.endswith(b'\n'), f'{filename} has a partial final line')
    rows = [json.loads(line) for line in data.decode('utf-8-sig').splitlines()]
    require(0 < len(rows) <= MAX_PAIRS, f'{filename} has an invalid row count')
    return rows, sha(data)


def read_pixels(root, pair, timestamp):
    inputs = {}
    for field, suffix, channels in (('left', '-left.gray', 1), ('right', '-right.gray', 1),
                                    ('left_rgba', '-left.rgba', 4)):
        name = f'{timestamp}{suffix}'
        require(pair[field] == name, f'{field} does not match capture {timestamp}')
        length = WIDTH * HEIGHT * channels
        data = read_file(root, name, length)
        require(len(data) == length, f'{name} has truncated pixel data')
        inputs[field] = data

    color = np.frombuffer(inputs['left_rgba'], dtype=np.uint8).reshape(-1, 4)
    red = color[:, 0].astype(np.uint16)
    predicted = ((77 * red + 150 * color[:, 1].astype(np.uint16)
                  + 29 * color[:, 2].astype(np.uint16)) >> 8).astype(np.uint8)
    require(predicted.tobytes() == inputs['left'], f'Left grayscale and RGBA disagree for {timestamp}')
    return {pair[key]: sha(data) for key, data in inputs.items()}


def read_reply(root, name, record):
    raw = read_file(root, name, REPLY_PAYLOAD_LIMIT)
    reply = json.loads(raw)
    require(isinstance(reply, dict), f'{name} is not a detection reply')
    frame_id = record['frame_id']
    require(type(reply.get('frame_id')) is int and reply['frame_id'] == frame_id,
            f'{name} does not match sent frame {frame_id}')
    require((reply.get('width'), reply.get('height')) == (WIDTH, HEIGHT),
            f'{name} has different image dimensions')
    require(isinstance(reply.get('status'), str) and isinstance(reply.get('scene'), str),
            f'{name} lacks inference status or scene')
    detections = reply.get('detections')
    require(isinstance(detections, list) and all(isinstance(item, dict) for item in detections),
            f'{name} has an invalid detection list')
    result = {'path': name, 'sha256': sha(raw), 'status': reply['status'], 'scene': reply['scene'],
              'detections': len(detections)}
    if 'sent_timestamp_ms' in record:
        timestamp = reply.get('timestamp')
        require(type(timestamp) is int and timestamp == record['sent_timestamp_ms'],
                f'{name} has a different PICF sent timestamp')
        require(reply['scene'] == SCENES[record['scene_id']], f'{name} has a different PICF scene')
        result['timestamp_ms'] = timestamp
        result['picf_header_matched'] = True
    return result


def verify(folder, declared_source, require_all_replies=False, *, require_picf_binding=False):
    root = Path(folder).resolve(strict=True)
    calibration_file = 'device-calibration.json'
    raw_calibration = read_file(root, calibration_file, 32 * 1024)
    calibration = json.loads(raw_calibration.decode('utf-8-sig'))
    baseline = check_calibration(calibration)
    left_calibration = intrinsics(calibration['left_intrinsics'], 'left calibration intrinsics')
    pairs, pairs_sha = read_journal(root, 'pairs.jsonl')
    poses, poses_sha = read_journal(root, 'poses.jsonl')
    require(len(pairs) == len(poses), 'Stereo and pose journals have different row counts')
    previous_frame = previous_left = previous_right = -1
    records = []
    for pair, accepted_pose in zip(pairs, poses, strict=True):
        dimensions(pair, 'Replay pair')
        left_ns = positive_int(pair['left_ns'], 'Left camera timestamp')
        right_ns = positive_int(pair['right_ns'], 'Right camera timestamp')
        frame_id = positive_int(accepted_pose['frame_id'], 'Sent frame ID')
        pose_ns = positive_int(accepted_pose['capture_ns'], 'Recorded pose timestamp')
        require(left_ns == pose_ns, f'Pose does not correspond to frame {frame_id}')
        require(left_ns > previous_left and right_ns > previous_right and frame_id > previous_frame,
                f'Timestamps or sent frame IDs repeat or regress at frame {frame_id}')
        gap = abs(left_ns - right_ns)
        require(gap <= PAIR_GAP_LIMIT_NS, f'Frame {frame_id} exceeds the 5 ms pairing limit')
        pair_intrinsics = intrinsics(pair['intrinsics'], 'pair intrinsics')
        require(all(math.isclose(a, b, abs_tol=0.0001) for a, b in zip(pair_intrinsics, left_calibration)),
                f'Frame {frame_id} intrinsics differ from session calibration')
        pair_baseline, = numeric_fields(pair, ('baseline',), 'pair baseline')
        require(math.isclose(pair_baseline, baseline, abs_tol=0.0001),
                f'Frame {frame_id} baseline differs from session calibration')
        pose(pair['cameraPose'], 'SDK capture camera pose')
        pose(accepted_pose['head'], 'sent headset pose')
        pose(accepted_pose['camera'], 'sent world camera pose')
        hashes = read_pixels(root, pair, left_ns)
        record = {'frame_id': frame_id, 'capture_ns': left_ns, 'right_ns': right_ns,
                  'pair_gap_ms': gap / 1_000_000, 'image_sha256': hashes}
        binding_fields = {'sent_timestamp_ms','scene_id'} & accepted_pose.keys()
        require(len(binding_fields) == 2 or (not binding_fields and not require_picf_binding),
                f'Frame {frame_id} is missing the PICF timestamp or scene in the pose journal')
        if binding_fields:
            timestamp = positive_int(accepted_pose['sent_timestamp_ms'], 'PICF sent timestamp')
            scene_id = accepted_pose['scene_id']
            require(type(scene_id) is int and 0 <= scene_id < len(SCENES), f'Frame {frame_id} has an unknown PICF scene ID')
            record.update(sent_timestamp_ms=timestamp, scene_id=scene_id)
        records.append(record)
        previous_frame, previous_left, previous_right = frame_id, left_ns, right_ns

    known_images = {name for record in records for name in record['image_sha256']}
    actual_images = {path.name for path in root.iterdir() if path.suffix in ('.gray', '.rgba')}
    require(known_images == actual_images, 'Capture contains unjournaled raw image files')
    known_replies = {f'{record["capture_ns"]}-reply.json': record for record in records}
    actual_replies = {path.name for path in root.glob('*-reply.json')}
    require(actual_replies <= known_replies.keys(), 'Capture contains an unjournaled detection reply')
    require(not (require_all_replies or require_picf_binding) or actual_replies == known_replies.keys(),
            'Capture is missing one or more frame replies')
    for name, record in known_replies.items():
        record['reply'] = read_reply(root, name, record) if name in actual_replies else None
    return {
        'scope': 'Recorder bundle integrity and internal calibration consistency',
        'declared_source': declared_source,
        'verified_device_origin': False,
        'rectification_measured': False,
        'independent_project_test_eligible': False,
        'real_yolo_executed': False,
        'pair_count': len(records),
        'matched_reply_count': len(actual_replies),
        'picf_bound_reply_count': sum(bool((r['reply'] or {}).get('picf_header_matched')) for r in records),
        'maximum_pair_gap_ms': max(record['pair_gap_ms'] for record in records),
        'baseline_m': baseline,
        'metadata_sha256': {calibration_file: sha(raw_calibration), 'pairs.jsonl': pairs_sha, 'poses.jsonl': poses_sha},
        'verifier_sha256': sha(Path(__file__).read_bytes()),
        'workspace_recorder_source_sha256': sha(SOURCE.read_bytes()),
        'frames': records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture_directory', type=Path)
    parser.add_argument('--declared-source', required=True, choices=('pico-device-pull', 'synthetic-fixture'))
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--require-all-replies', action='store_true')
    parser.add_argument('--require-picf-binding', action='store_true',
                        help='Require every recorded pair to have a reply matching the PICF frame ID, sent timestamp and scene.')
    args = parser.parse_args()
    try:
        report = verify(args.capture_directory, args.declared_source, args.require_all_replies,
                        require_picf_binding=args.require_picf_binding)
        with args.output.open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f'Stereo capture rejected: {error}\n')
    print(f'Checked {report["pair_count"]} stereo pairs for recorder integrity')


if __name__ == '__main__':
    main()
