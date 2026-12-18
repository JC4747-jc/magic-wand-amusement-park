"""Recalculate the recorded aggregates using only the Python standard library."""
import csv
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent


def read(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(name):
    return json.loads((root/name).read_text(encoding="utf-8-sig"))


def close(x, y):
    if not isclose(x, y, rel_tol=1e-8, abs_tol=1e-7):
        raise ValueError((x, y))


def check(timings, direct, tcp):
    for label, section in timings.items():
        predictor = label.startswith("direct")
        rows = [r for r in (direct if predictor else tcp) if r["test"] == label]
        close(len(rows), section["n"])
        close(len(rows)/section["wall_s"], section["wall_fps"])
        finish = "boxes_end_ns" if predictor else "reply_ns"
        if int(rows[-1][finish]) > section["wall_s"]*1e9 + 1:
            raise ValueError("Timing exceeds wall clock")
        for r in rows:
            if predictor:
                close((int(r["predict_end_ns"])-int(r["start_ns"]))/1e6, float(r["predict_ms"]))
                close((int(r["boxes_end_ns"])-int(r["start_ns"]))/1e6, float(r["boxes_included_ms"]))
            else:
                close((int(r["reply_ns"])-int(r["send_ns"]))/1e6, float(r["rtt_ms"]))
        pairs = [("predict_ms", "predict"), ("infer_ms", "infer"),
                 ("boxes_included_ms", "with_boxes")] if predictor else [("rtt_ms", "rtt")]
        for field, name in pairs:
            series = sorted(float(r[field]) for r in rows)
            avg = mean(series)
            q = .95*(len(series)-1)
            low = int(q)
            high = min(len(series)-1, low+1)
            close(avg, section[name]["mean_ms"])
            close(series[low]+(q-low)*(series[high]-series[low]), section[name]["p95_ms"])
            close(1000/avg, section[name]["fps_equivalent"])
        print(label, len(rows), round(section["wall_fps"], 3), "wall FPS")


check(load("summary.json")["timings"], read("direct.csv"), read("loopback.csv"))
graph = load("graph/graph.json")
for mode in ("eager", "graph"):
    print(mode)
    check(graph[mode]["timings"], read(f"graph/{mode}_direct.csv"), read(f"graph/{mode}_tcp.csv"))
if graph["eager"]["predictions"] != graph["graph"]["predictions"]:
    raise ValueError("Different sample detections")
pipeline = read("pipeline/pipeline.csv")
for test, section in load("pipeline/pipeline.json")["tests"].items():
    data = [r for r in pipeline if f"{r['limit_hz']}Hz_window{r['window']}_added{r['added_ms']}ms" == test]
    close(len(data), section["replies"])
    close(mean(float(r["tcp_ms"]) for r in data), section["tcp"]["mean_ms"])
    close(len(data)*30/section["input_ticks"], section["replies_per_source_second"])
    if any(int(r["outstanding"]) > int(r["window"]) for r in data):
        raise ValueError("Exceeded window")
    print(test, len(data), "replies")
apk = root.parent.parent/"Builds/Android/MagicMR-Pipeline-20261214.apk"
if apk.exists():
    expected = (root/"apk.txt").read_text(encoding="utf-8-sig").splitlines()[0].lower()
    if hashlib.sha256(apk.read_bytes()).hexdigest() != expected:
        raise ValueError("APK hash mismatch")
    print("APK SHA-256 OK")
print("TIMING_CHECKS_PASS")
