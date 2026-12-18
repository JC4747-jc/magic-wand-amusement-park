"""Paired FP32 eager / CUDA Graph measurement with identical weights, inputs and PICF server."""
import argparse
import csv
import json
from pathlib import Path

import cv2
from benchmark_pico_yolo import ROOT, samples, measure, loopback, server, sha


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    data = list(samples(ROOT/"outputs/pico-yolo-v9-plan-20261214/historical-replay.json"))
    cfg = server.InferenceConfig("0", False, 640, .28, .7, 5)
    model, device = server.load_model(cfg)
    server.warmup_model(model, cfg, device)
    inputs = [img for _, _, img in data]
    files = sorted((ROOT/"Find lighter/detect_merged_v8_khnh/test/images").glob("*.*"))
    for file in files:
        inputs.append(cv2.resize(cv2.imread(str(file)), (640, 480)))
    def outputs():
        return [server.detections_from_result(server.run_yolo_predict(model, image, device, cfg)[0])
                for image in inputs]
    info = dict(weights=server.WEIGHTS_PATH.name, weights_sha256=sha(server.WEIGHTS_PATH.read_bytes()),
                server_sha256=sha(Path(server.__file__).read_bytes()),
                graph_sha256=sha((ROOT/"object-detection-demo/cuda_graph.py").read_bytes()),
                gpu=server.torch.cuda.get_device_name(0), config=vars(cfg))
    baseline = outputs()
    for mode in ["eager", "graph"]:
        if mode == "graph":
            if not server.enable_cuda_graph(model, device):
                raise RuntimeError("CUDA graph capture failed")
            replay = outputs()
            info["equality"] = dict(replay=len(data), resized_test=len(files),
                exact_matches=sum(x == y for x, y in zip(baseline, replay)),
                differences=[dict(index=i, eager=x, graph=y)
                             for i, (x, y) in enumerate(zip(baseline, replay)) if x != y])
        direct, tcp = [], []
        result = info[mode] = dict(timings={}, predictions={})
        measure("direct_640", model, device, cfg, data, 10, direct, result)
        loopback(model, device, cfg, data, 10, tcp, result)
        for name, header, rows in [
            ("direct", "test,index,sample,start_ns,predict_end_ns,boxes_end_ns,infer_ms,predict_ms,boxes_included_ms,count", direct),
            ("tcp", "test,sequence,sample,send_ns,reply_ns,rtt_ms,count", tcp),
        ]:
            with (args.out/f"{mode}_{name}.csv").open("w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(header.split(","))
                writer.writerows(rows)
        print(mode, json.dumps(result["timings"], indent=2))
    info["replays"] = model.predictor.inference.replays
    (args.out/"graph.json").write_text(json.dumps(info, indent=2))
    print("Exact matches", info["equality"]["exact_matches"], "of", len(inputs), "graph calls", info["replays"])
    if (info["equality"]["differences"] or info["replays"] < len(inputs)+len(direct)+len(tcp)
            or info["eager"]["predictions"] != info["graph"]["predictions"]):
        raise RuntimeError("Replay equivalence or graph coverage failed")


if __name__ == "__main__":
    main()
