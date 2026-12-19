"""Read the two explicit bug lists through Ultralytics under the existing Windows job."""
import argparse
import json
import os
import socket
from collections import Counter
from pathlib import Path
from windows_statue_training_policy import ROOT, RUNS, TrainingGuard, digest, host_memory, load_admission

pin = "43b3a5cc85506949e3e6217f1ff3c1f3725f7c1a809e5286e30ca1bda96e9367"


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
    assert a.run_id.startswith("six-win-val-bugs261-") and host_memory() >= 6*1024**3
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
    from bugs261_candidate import build, target, canonical, sha
    record = build()
    assert sha(canonical(record)) == pin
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
    config = utils.check_det_dataset(str(folder/"bugs.yaml"), autodownload=False)
    assert config["names"] == {0: "Cockroach", 1: "Spider"}
    results = {}
    for side, field in [("train", "train"), ("valid", "val")]:
        listed = folder/(side+".txt")
        assert Path(config[field]) == listed
        paths = listed.read_text(encoding="utf8").splitlines()
        expected = {k: (img, lbl) for k, s, img, lbl in record["records"] if s == side}
        assert len(expected) == len(paths) == record["count"][side]
        ds = dataset.YOLODataset(img_path=config[field], data=config, augment=False,
                                 cache=False, imgsz=640, batch_size=1, task="detect")
        assert len(ds) == len(paths) and sorted(ds.im_files) == sorted(paths)
        counts = Counter()
        empty = 0
        verified = []
        padded_count = 0
        for i, path in enumerate(ds.im_files):
            guard.check()
            key = "bugs/"+Path(path).stem
            image, label = expected.pop(key)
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
            if Path(path).is_relative_to(folder):
                assert side == "train" and tuple(b["ori_shape"]) == (480,640)
                # No rescale for 640 x 480. Padding adds 80 px above and below.
                padded = truth[:,1:].clone()
                padded[:,1] = padded[:,1]*0.75+0.125
                padded[:,3] *= 0.75
                assert torch.allclose(b["bboxes"],padded,atol=1e-6,rtol=0),key
                padded_count += 1
            counts.update(config["names"][int(row[0])] for row in rows)
            empty += int(not rows)
            verified.append([key, side, image, label])
        assert padded_count == (34 if side == "train" else 0)
        assert not expected and counts == record["boxes"][side]
        results[side] = dict(images=len(ds), padded_count=padded_count, classes=dict(counts), empty=empty,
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
