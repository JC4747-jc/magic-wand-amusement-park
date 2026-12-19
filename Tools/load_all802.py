"""Read the two extended development profiles through Ultralytics under the existing Windows job."""
import argparse
import json
import math
import os
import socket
from collections import Counter
from pathlib import Path
from windows_statue_training_policy import ROOT, RUNS, TrainingGuard, digest, host_memory, load_admission

pin = "7f41556a89b323eedeb0da4606689d82d4a8540a8ac1804d99359d596d92b588"


def main():
    parser = argparse.ArgumentParser()
    for arg in ("run-id", "admission", "nonce", "experiment", "epochs"):
        parser.add_argument("--"+arg, required=True)
    a = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Assertions required")
    receipt = load_admission(a.admission, a.run_id, a.nonce, os.getpid(), digest(__file__))
    assert a.experiment == receipt["experiment"] == "six-data"
    assert a.epochs == "0" and receipt["requested_epochs"] == 0
    assert a.run_id.startswith("six-win-val-all802-") and host_memory() >= 6*1024**3
    run = RUNS/a.run_id
    work = ROOT/".codex-tmp/yolo-training/artifacts"/a.run_id
    run.mkdir()
    work.mkdir(parents=True)
    os.environ.update(YOLO_OFFLINE="true", YOLO_CONFIG_DIR=str(run/"config"),
                      TORCH_HOME=str(run/"torch-home"), OMP_NUM_THREADS="1",
                      MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", YOLO_VERBOSE="false")

    def offline(*args, **kwargs):
        raise RuntimeError("Offline dataset audit")
    socket.create_connection = socket.socket.connect = socket.socket.connect_ex = offline
    from six802 import build as rebuild, target, canonical, sha, out, pinned
    def build():
        doc = json.loads(pinned(out/"manifest.json",pin))
        current, lists = rebuild(target.parent)
        assert current == {k:doc[k] for k in current}
        folder = target.parent/doc["folder"]
        for name, expected in doc["hashes"].items():
            data = pinned(folder/name,expected)
            if name in lists:
                assert data.decode().splitlines() == lists[name]
        return doc
    record = build()
    folder = target.parent/record["folder"]
    import cv2, torch, psutil, ultralytics
    from ultralytics.data import dataset, utils
    from ultralytics.utils import events
    events.events.enabled = False
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    assert ultralytics.__version__ == "8.4.212" and torch.__version__ == "2.14.1+cu126"
    guard = TrainingGuard(run, work, torch, psutil)
    guard.check(force=True)
    utils.check_font = lambda *args, **kw: None
    dataset.NUM_THREADS = 1
    dataset.save_dataset_cache_file = lambda prefix, path, cache, version: cache.update(version=version)

    def no_cache(*args, **kwargs):
        raise FileNotFoundError("Require fresh scan")
    dataset.load_dataset_cache_file = no_cache
    from materialize_six_candidates import CLASSES
    results = {}
    for profile in ("statue", "room"):
        config = utils.check_det_dataset(str(folder/profile/"data.yaml"), autodownload=False)
        assert config["names"] == dict(enumerate(CLASSES[profile]))
        results[profile] = {}
        for side, field in [("train", "train"), ("valid", "val")]:
            listed = folder/profile/(side+".txt")
            assert Path(config[field]) == listed
            paths = listed.read_text(encoding="utf8").splitlines()
            expected = {str(target.parent/r["path"]): (r["key"],r["image"],r["label"])
                        for r in record["records"] if r["side"] == side and r["key"].startswith(profile+"/")}
            assert len(expected) == len(paths) == record["profiles"][profile][side]["images"]
            ds = dataset.YOLODataset(img_path=config[field], data=config, augment=False,
                                     cache=False, imgsz=640, batch_size=1, task="detect")
            assert len(ds) == len(paths) and sorted(ds.im_files) == sorted(paths)
            counts = Counter()
            empty = 0
            verified = []
            padded_count = 0
            for i, path in enumerate(ds.im_files):
                guard.check()
                key, image, label = expected.pop(path)
                txt = Path(path).parent.parent/"labels"/(Path(path).stem+".txt")
                assert Path(ds.label_files[i]) == txt and digest(txt) == label and digest(Path(path)) == image
                rows = [[float(x) for x in line.split()] for line in txt.read_text().splitlines()]
                raw = ds.labels[i]
                assert raw["bbox_format"] == "xywh" and raw["normalized"]
                actual = torch.cat([torch.as_tensor(raw["cls"]), torch.as_tensor(raw["bboxes"])], 1)
                truth = torch.tensor(rows, dtype=torch.float32).reshape(-1, 5)
                assert torch.equal(actual, truth), key
                b = ds[i]
                assert b["im_file"] == path and tuple(b["img"].shape) == (3, 640, 640)
                assert b["img"].dtype == torch.uint8 and b["bboxes"].shape == (len(rows), 4)
                assert torch.equal(b["cls"].flatten(), truth[:, 0])
                assert torch.isfinite(b["bboxes"]).all() and (b["bboxes"][:, 2:] > 0).all()
                height,width = b["ori_shape"]
                ratio = 640/max(height,width)
                w,h = [min(640,math.ceil(v*ratio)) for v in (width,height)]
                padded = truth[:,1:].clone()
                padded *= torch.tensor([w,h,w,h])
                padded[:,:2] += torch.tensor([(640-w)//2,(640-h)//2])
                assert torch.allclose(b["bboxes"],padded/640,atol=1e-6,rtol=0),key
                padded_count += len(rows)
                counts.update(config["names"][int(row[0])] for row in rows)
                empty += int(not rows)
                verified.append([key, side, image, label])
            assert empty == record["profiles"][profile][side]["empty"]
            assert not expected and counts == record["profiles"][profile][side]["classes"]
            results[profile][side] = dict(images=len(ds), boxes_checked=padded_count, classes=dict(counts), empty=empty,
                                 membership=sha(canonical(sorted(verified))))
            del ds
            guard.check(force=True)
    assert build() == record
    result = dict(status="DATASET_READ_ONLY_CHECKED", run=a.run_id, candidate=pin,
                  runner=digest(__file__), torch=torch.__version__, ultralytics=ultralytics.__version__,
                  results=results, samples=list(guard.samples), accepted_for_deployment=False,
                  training_started=False, independent_review_verified=False)
    (work/"report.json").write_bytes(canonical(result))


if __name__ == "__main__":
    main()
