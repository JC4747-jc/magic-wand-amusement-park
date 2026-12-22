"""Session-local v2 routing. Keep the main model plus at most one auxiliary model."""
from collections import OrderedDict
from dataclasses import replace
import gc
import json
from pathlib import Path
import time

from discovery import DiscoveryPool, detection_limit, inference_limit, filter_candidates
from model_artifact import verify_artifact
from scene_protocol import InstanceTracker, iou, load_profile, native_class_filter, suppress_overlaps


# Park actors stop tracking after 0.65 s. Keep an overlapping detector ID
# long enough for a brief dropout and the next fresh observation.
PARK_TRACK_REACQUIRE_SECONDS = 1.5


def reject_ambiguous_bugs(detections):
    """Abstain when different insect labels describe the same central region."""
    rejected = set()
    by_label = {'Cockroach': [], 'Spider': []}
    for i, a in enumerate(detections):
        label = a['class']
        if label not in by_label:
            continue
        by_label[label].append(i)
        for j in by_label['Spider' if label == 'Cockroach' else 'Cockroach']:
            b = detections[j]
            x, y, r, s = a['bbox']
            u, v, w, h = b['bbox']
            overlap = max(0, min(r, w) - max(x, u)) * max(0, min(s, h) - max(y, v))
            smaller = min((r-x)*(s-y), (w-u)*(h-v))
            if (smaller > 0 and overlap >= .85 * smaller
                    and x <= (u+w)/2 <= r and y <= (v+h)/2 <= s
                    and u <= (x+r)/2 <= w and v <= (y+s)/2 <= h):
                rejected.update((i, j))
    return [d for i, d in enumerate(detections) if i not in rejected]


def suppress_merged_plant(detections):
    """Discard a weaker union box before it can compete with both tracks."""
    plants = [d for d in detections if d['class'] == 'PottedPlant']
    if len(plants) != 3:
        return detections
    a, b, merged = sorted(plants, key=lambda d: -d['confidence'])
    if b['confidence'] - merged['confidence'] < .05 or iou(a, b) > .15:
        return detections
    # Each individual box must explain roughly half of the same envelope.
    if not all(.4 <= iou(d, merged) <= .65 for d in (a, b)):
        return detections
    envelope = dict(x1=min(a['x1'], b['x1']), y1=min(a['y1'], b['y1']),
                    x2=max(a['x2'], b['x2']), y2=max(a['y2'], b['y2']))
    if iou(envelope, merged) < .9:
        return detections
    return [d for d in detections if d is not merged]


def suppress_partial_dogs(detections):
    """Drop a weaker partial dog only when its three other edges match a larger box."""
    kept = []
    drop = set()
    for index, box in sorted(enumerate(detections), key=lambda pair: -pair[1]['confidence']):
        if box['class'] != 'Dog':
            continue
        x, y, r, b = box['bbox']
        for full in kept:
            if full['confidence'] <= box['confidence']:
                continue
            l, t, right, bottom = full['bbox']
            w, h = right-l, bottom-t
            if min(w, h, r-x, b-y) <= 0:
                continue
            area = (r-x)*(b-y)
            overlap = max(0, min(r, right)-max(x, l))*max(0, min(b, bottom)-max(y, t))
            if not (.60*w*h <= area < w*h and overlap >= .97*area):
                continue
            edges = (abs(x-l)/w, abs(y-t)/h, abs(r-right)/w, abs(b-bottom)/h)
            if sum(distance <= .04 for distance in edges) >= 3:
                drop.add(index)
                break
        else:
            kept.append(box)
    return [box for i, box in enumerate(detections) if i not in drop]


class SceneRouter:
    def __init__(self, main_model, main_path, config_path, predict, decode, config, device, loader=None):
        self.main_model, self.main_path = main_model, Path(main_path).resolve()
        self.config_path = Path(config_path)
        self.base = self.config_path.parent
        self.predict, self.decode, self.config, self.device = predict, decode, config, device
        self.loader = loader or self._load
        self.models = OrderedDict()
        self.trackers = {}
        self.pool = None

    @staticmethod
    def _load(path):
        from ultralytics import YOLO
        return YOLO(str(path))

    @staticmethod
    def _signature(path):
        stat = path.stat()
        metadata = path.parent / 'model.json'
        sidecar = metadata.stat() if metadata.is_file() else None
        return stat.st_size, stat.st_mtime_ns, (sidecar.st_size, sidecar.st_mtime_ns) if sidecar else None

    def _model(self, path, profile):
        path = Path(path).resolve()
        if not path.is_file():
            raise ValueError('SCENE_NOT_CONFIGURED: missing weights ' + str(path))
        signature = self._signature(path)
        key = json.dumps(profile, sort_keys=True)
        if path in self.models:
            entry = self.models[path]
            if signature != entry['signature']:
                raise ValueError('MODEL_CHANGED_RESTART_REQUIRED: ' + str(path))
        else:
            # Evict before loading, keeping only the externally owned main model
            # and one additional predictor resident. No automatic weight downloads.
            for previous in list(self.models) if path != self.main_path else ():
                if previous != self.main_path:
                    del self.models[previous]
                    gc.collect()
                    if str(self.device) != 'cpu':
                        import torch
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()
            checked, digest = verify_artifact(path, profile)
            model = self.main_model if path == self.main_path else self.loader(path)
            if path != self.main_path:
                print(f"[SceneRouter] Loaded auxiliary {path.name} sha256={digest}")
            entry = dict(model=model, digest=digest, signature=signature, policies={key: checked})
            self.models[path] = entry
        if key not in entry['policies']:
            checked, _ = verify_artifact(path, profile, loaded_hash=entry['digest'])
            entry['policies'][key] = checked
        self.models.move_to_end(path)
        return entry['model'], entry['policies'][key], entry['digest']

    def _scene_model(self, scene):
        profile = load_profile(scene, self.config_path)
        path = (self.base / profile['weights']).resolve()
        model, profile, digest = self._model(path, profile)
        config = replace(self.config, conf=profile.get('confidence', self.config.conf),
                         max_det=detection_limit(profile.get('max_det', 8)))
        if 'inference_size' in profile:
            config = replace(config, imgsz=profile['inference_size'])
        return path, model, profile, digest, config

    def prewarm(self, scene, image):
        """Run the real scene predictor without publishing a frame or tracking detections."""
        _, model, profile, digest, config = self._scene_model(scene)
        self.predict(model, image, self.device, config, native_class_filter(model.names, profile))[0]
        return digest

    def end_session(self):
        # Called only after both TCP threads have joined. Retain the bounded
        # predictor cache but never a previous client's IDs or discovery cursor.
        self.trackers.clear()
        self.pool = None

    def infer(self, frame):
        scene = frame.scene
        try:
            if scene == 'discovery':
                if self.pool is None:
                    self.pool = DiscoveryPool(self.config_path, self.base)
                source = self.pool.next_source()
                provisional = dict(allowed=list(source['allowed']), aliases=source['aliases'], validation='DISCOVERY')
                model, _, digest = self._model(source['path'], provisional)
                profile = self.pool.profile(source, model.names)
                dedup = {label for label, route in profile['routes'].items()
                         if route in source.get('deduplicate_scenes', ())}
                thresholds = {label: value if value is not None else self.config.conf for label, value in profile['class_confidence'].items()}
                limit = detection_limit(profile['max_det'])
                config = replace(self.config, conf=min(thresholds.values()), max_det=inference_limit(thresholds, limit))
                if source.get('inference_size') is not None:
                    config = replace(config, imgsz=source['inference_size'])
                validation = '; '.join(f'{s}:{v}' for s, v in sorted(source['validation'].items()))
                tracker = source['tracker']
                path = source['path']
            else:
                path, model, profile, digest, config = self._scene_model(scene)
                dedup = set(profile['allowed']) if profile.get('deduplicate_overlaps') else set()
                validation = profile['validation']
                tracker = self.trackers.get(scene)
                if tracker is None:
                    tracker = self.trackers[scene] = InstanceTracker(ttl=PARK_TRACK_REACQUIRE_SECONDS)
            classes = native_class_filter(model.names, profile)
            result = self.predict(model, frame.image, self.device, config, classes)[0]
            detections = []
            for detection in self.decode(result):
                label = profile.get('aliases', {}).get(detection['class'].lower(), detection['class'])
                if label not in profile['allowed']:
                    continue
                detection.update({'class': label, 'class_name': label, 'bbox': [detection[k] for k in ('x1', 'y1', 'x2', 'y2')]})
                detections.append(detection)
            if scene == 'discovery' and 'bugs' in profile['routes'].values():
                # Mixed models infer at the lowest class threshold. A subthreshold
                # insect must not veto a valid one. Apply the output cap only after
                # abstention so a conflict cannot consume a neighbor's slot.
                detections = [d for d in detections if d['confidence'] >= thresholds[d['class']]]
                detections = reject_ambiguous_bugs(detections)
            elif scene == 'bugs':
                detections = reject_ambiguous_bugs(detections)
            if scene == 'pet' or (scene == 'discovery' and profile['routes'].get('Dog') == 'pet'):
                detections = suppress_partial_dogs(detections)
            detections = suppress_overlaps(detections, dedup)
            if scene == 'discovery':
                detections = filter_candidates(detections, thresholds, limit)
            if scene == 'plant' or (scene == 'discovery' and profile['routes'].get('PottedPlant') == 'plant'):
                detections = suppress_merged_plant(detections)
            detections = tracker.assign(detections, frame.frame_id, time.monotonic())
            for detection in detections:
                detection['target_scene'] = profile['routes'][detection['class']] if scene == 'discovery' else scene
            return dict(scene=scene, status='OK', detections=detections, weights=str(path), weights_sha256=digest,
                        model_validation=validation, discovery_model_budget=1, resident_model_limit=2,
                        pose_available=False, pose_model_ready=False), result
        except (ValueError, OSError) as error:
            return dict(scene=scene, status=str(error), detections=[], pose_available=False, pose_model_ready=False), None
