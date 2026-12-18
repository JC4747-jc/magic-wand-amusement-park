"""Replay local PICO samples through the deployed predictor and the PICF TCP worker."""
import argparse
import csv
import hashlib
import json
import os
import socket
import struct
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "object-detection-demo"))
os.environ.setdefault("YOLO_OFFLINE", "true")
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / ".codex-tmp"))

import cv2
import numpy as np
import torch
import ultralytics
import tcp_server as server


def sha(data):
    return hashlib.sha256(data).hexdigest()


def samples(manifest):
    frames = json.loads(manifest.read_text(encoding="utf-8-sig"))["frames"]
    for f in frames:
        # The archive and its approximate labels are both bottom-up.
        source = ROOT / f["image"]
        image = cv2.imread(str(source))
        if image is None or image.shape != (480, 640, 3):
            raise ValueError(source)
        ok, jpg = cv2.imencode(".jpg", cv2.flip(image, 0), [cv2.IMWRITE_JPEG_QUALITY, 90])
        if not ok:
            raise ValueError(source)
        jpeg = jpg.tobytes()
        image = server.decode_jpeg_frame(f["frame_id"], 0, 640, 480, jpeg).image
        x, y, r, b = f["target_xyxy"]
        yield dict(id=f["frame_id"], path=f["image"], sha256=sha(source.read_bytes()),
                   jpeg_sha256=sha(jpeg), target=[x, 480-b, r, 480-y]), jpeg, image


def iou(a, b):
    area = lambda x: (x[2]-x[0]) * (x[3]-x[1])
    intersection = max(0, min(a[2], b[2])-max(a[0], b[0])) * max(0, min(a[3], b[3])-max(a[1], b[1]))
    return intersection / (area(a) + area(b) - intersection)


def measure(name, model, device, cfg, data, repeats, rows, summary):
    server.warmup_model(model, cfg, device)
    if model.predictor.device.type != "cuda" or model.predictor.model.fp16:
        raise RuntimeError("Expected CUDA FP32")
    checked = []
    for meta, _, image in data:
        result = server.run_yolo_predict(model, image, device, cfg)[0]
        boxes = result.boxes.data.detach().cpu().tolist()
        checked.append(dict(id=meta["id"], boxes=boxes, best_target_conf=max(
            [b[4] for b in boxes if iou(b, meta["target"]) > .45], default=0)))
    summary["predictions"][name] = checked
    count = repeats * len(data)
    start = time.perf_counter_ns()
    for index in range(count):
        meta, _, image = data[index % len(data)]
        t0 = time.perf_counter_ns()
        result = server.run_yolo_predict(model, image, device, cfg)[0]
        torch.cuda.synchronize()
        t1 = time.perf_counter_ns()
        boxes = server.detections_from_result(result)
        t2 = time.perf_counter_ns()
        rows.append((name, index, meta["id"], t0-start, t1-start, t2-start, result.speed["inference"],
                     (t1-t0)/1e6, (t2-t0)/1e6, len(boxes)))
    elapsed = (time.perf_counter_ns() - start) / 1e9
    section = rows[-count:]
    summary["timings"][name] = dict(n=count, wall_s=elapsed, wall_fps=count/elapsed,
        infer=stats([r[6] for r in section]), predict=stats([r[7] for r in section]),
        with_boxes=stats([r[8] for r in section]),
        target_hits_028=sum(f["best_target_conf"] >= .28 for f in checked),
        target_hits_050=sum(f["best_target_conf"] >= .50 for f in checked))


def stats(samples_ms):
    return dict(mean_ms=float(np.mean(samples_ms)), median_ms=float(np.median(samples_ms)),
                p95_ms=float(np.percentile(samples_ms, 95)), fps_equivalent=1000/float(np.mean(samples_ms)))


def loopback(model, device, cfg, data, repeats, rows, summary):
    # TCP on Windows. Keep exactly one request outstanding for the serial baseline.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        client = socket.create_connection(listener.getsockname(), timeout=10)
        connection, _ = listener.accept()
    for end in (connection, client):
        end.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    worker = threading.Thread(target=server.serve_client, args=(connection, model, device, cfg, True))
    worker.start()
    seq = 0
    try:
        with client, client.makefile("rb") as reader:
            for mode, hz, cycles in [("warm", 0, 2), ("burst1", 0, repeats),
                                      ("paced", 30, 6), ("burst2", 0, repeats)]:
                name = f"tcp_{cfg.imgsz}_{mode}"
                n = len(data)*cycles
                start = time.perf_counter_ns()
                for i in range(n):
                    seq += 1
                    meta, jpeg, _ = data[i % len(data)]
                    request = struct.pack("<4sBIqIII", b"PICF", 1, seq, 0, 640, 480, len(jpeg)) + jpeg
                    if hz:
                        time.sleep(max(0, i/hz-(time.perf_counter_ns()-start)/1e9))
                    t0 = time.perf_counter_ns()
                    client.sendall(request)
                    reply = json.loads(reader.readline())
                    t1 = time.perf_counter_ns()
                    if reply["frame_id"] != seq or (reply["width"], reply["height"]) != (640, 480):
                        raise RuntimeError("Unexpected PICF response")
                    rows.append((name, seq, meta["id"], t0-start, t1-start, (t1-t0)/1e6, len(reply["detections"])))
                dt = (time.perf_counter_ns() - start) / 1e9
                summary["timings"][name] = dict(n=n, target_hz=hz, wall_s=dt, wall_fps=n/dt,
                    rtt=stats([r[5] for r in rows[-n:]]))
    finally:
        client.close()
        worker.join(10)
        if worker.is_alive():
            raise RuntimeError("Server worker failed to shut down")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path,
                    default=ROOT / "outputs/pico-yolo-v9-plan-20261214/historical-replay.json")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--repeats", type=int, default=10)
    ap.add_argument("--sizes", type=int, nargs="+", default=[640, 832])
    args = ap.parse_args()
    if args.repeats < 1 or not torch.cuda.is_available():
        raise RuntimeError("Positive repeats and CUDA required")
    args.out.mkdir(parents=True, exist_ok=False)
    data = list(samples(args.manifest))
    direct, tcp = [], []
    info = dict(started=datetime.now().astimezone().isoformat(), gpu=torch.cuda.get_device_name(0),
        python=sys.version, torch=torch.__version__, cuda=torch.version.cuda, cv2=cv2.__version__,
        ultralytics=ultralytics.__version__, weights=server.WEIGHTS_PATH.name,
        weights_sha256=sha(server.WEIGHTS_PATH.read_bytes()), host="PC only, no headset",
        script_sha256=sha(Path(__file__).read_bytes()), server_sha256=sha(Path(server.__file__).read_bytes()),
        samples=[m for m, _, _ in data], timings={}, predictions={}, config={})
    for size in args.sizes:
        cfg = server.InferenceConfig("0", False, size, server.DEFAULT_CANDIDATE_CONF,
                                     server.DEFAULT_IOU, server.DEFAULT_MAX_DETECTIONS)
        info["config"][size] = vars(cfg)
        model, device = server.load_model(cfg)
        measure(f"direct_{size}", model, device, cfg, data, args.repeats, direct, info)
        loopback(model, device, cfg, data, args.repeats, tcp, info)
        del model
    info["finished"] = datetime.now().astimezone().isoformat()
    for filename, header, rows in [
        ("direct.csv", "test,index,sample,start_ns,predict_end_ns,boxes_end_ns,infer_ms,predict_ms,boxes_included_ms,count", direct),
        ("loopback.csv", "test,sequence,sample,send_ns,reply_ns,rtt_ms,count", tcp),
    ]:
        with (args.out/filename).open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(header.split(","))
            writer.writerows(rows)
    (args.out/"summary.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info["timings"], indent=2))


if __name__ == "__main__":
    main()
