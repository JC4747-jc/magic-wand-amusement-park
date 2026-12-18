"""PC-only PICF replay with real GPU inference and a simulated reply delay."""
import argparse
import csv
import json
import socket
import struct
import threading
import time
from collections import deque
from pathlib import Path

from benchmark_pico_yolo import ROOT, samples, server, sha, stats


def trial(data, client, reader, start_id, hz, window, extra_ms, count, source_hz=30):
    # Exposures run on a fixed clock. Delay visibility of received
    # responses without delaying TCP reads or the PC worker.
    if source_hz % hz:
        raise ValueError("Send limit must divide the source rate")
    pending, delivered, rows = {}, deque(), []
    clock = time.perf_counter
    t0 = clock()
    next_tick = sent_count = 0
    while next_tick < count or pending:
        now = clock()
        if now - t0 > count/source_hz + 3:
            raise RuntimeError(f"Timeout waiting for {list(pending)}")
        while delivered and delivered[0][0] <= now:
            _, seq, finished, boxes = delivered.popleft()
            sent, sample, tick, depth = pending.pop(seq)
            # Like StereoRequestBuffer, retire any older pair skipped by the worker.
            for old in list(pending):
                if old < seq:
                    del pending[old]
            rows.append((hz, window, extra_ms, tick, seq, sample, depth, (sent-t0)*1000,
                         (finished-sent)*1000, (now-sent)*1000, boxes))
        if next_tick < count and now >= t0 + next_tick/source_hz:
            # Never send a burst of old frames after an OS scheduling stall.
            tick = min(count - 1, max(next_tick, int((now-t0)*source_hz)))
            next_tick = tick + 1
            if tick % (source_hz//hz) == 0 and len(pending) < window:
                meta, jpeg, _ = data[tick % len(data)]
                seq = start_id + tick
                pending[seq] = (clock(), meta["id"], tick, len(pending)+1)
                client.sendall(struct.pack("<4sBIqIII", b"PICF", 1, seq, 0, 640, 480, len(jpeg))+jpeg)
                sent_count += 1
        try:
            line = client.recv(16384)
            if not line:
                raise ConnectionError("Server closed")
            reader.extend(line)
            while b"\n" in reader:
                end = reader.index(b"\n")
                reply = json.loads(reader[:end])
                del reader[:end+1]
                finished = clock()
                seq = reply["frame_id"]
                if seq not in pending or (reply["width"], reply["height"]) != (640, 480):
                    raise ValueError("Reply does not match an outstanding pair")
                delivered.append((finished + extra_ms/1000, seq, finished, len(reply["detections"])))
        except socket.timeout:
            pass
    if any(x[4] >= y[4] for x, y in zip(rows, rows[1:])):
        raise ValueError("Duplicate or out-of-order reply")
    elapsed = clock() - t0
    return rows, dict(input_ticks=count, sent=sent_count, replies=len(rows), peak_outstanding=max(r[6] for r in rows),
                      replies_per_source_second=len(rows)*source_hz/count, elapsed_s=elapsed,
                      replies_per_second=len(rows)/max(elapsed, count/source_hz),
                      tcp=stats([r[8] for r in rows]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fps60-captures", type=Path,
                        help="Replay saved PICF JPEGs at 30 and 60 Hz with the headless CUDA graph")
    args = parser.parse_args()
    if args.fps60_captures:
        source_hz, ticks = 60, 600
        limits = [(30, 2), (60, 2)]
        files = sorted(args.fps60_captures.glob("*.jpg"))[:ticks]
        data = [({"id": int(f.stem.split("_")[1])}, f.read_bytes(), None) for f in files]
        if len({m["id"] for m, _, _ in data}) != ticks:
            parser.error(f"Need {ticks} distinct numbered PICF frames")
    else:
        source_hz, ticks = 30, 120
        limits = [(15, 1), (30, 1), (30, 2)]
        data = list(samples(ROOT/"outputs/pico-yolo-v9-plan-20261214/historical-replay.json"))
    args.out.mkdir(parents=True, exist_ok=False)
    cfg = server.InferenceConfig("0", False, 640, .28, .7, 5)
    model, device = server.load_model(cfg)
    server.warmup_model(model, cfg, device)
    graph = bool(args.fps60_captures and server.enable_cuda_graph(model, device))
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        client = socket.create_connection(listener.getsockname(), timeout=5)
        conn, _ = listener.accept()
    for endpoint in (client, conn):
        endpoint.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    worker = threading.Thread(target=server.serve_client, args=(conn, model, device, cfg, True))
    client.settimeout(.001)
    worker.start()
    info = dict(note=f"PC only. {source_hz} Hz simulated exposures. 25 ms is injected after TCP. No USB or headset encoding.",
                server_sha256=sha(Path(server.__file__).read_bytes()), cuda_graph=graph, tests={})
    if args.fps60_captures:
        info.update(first_capture=files[0].name, last_capture=files[-1].name,
                    jpeg_sequence_sha256=sha(b"".join(j for _, j, _ in data)))
    reader = bytearray()
    try:
        with client, (args.out/"pipeline.csv").open("w", newline="") as output:
            writer = csv.writer(output)
            writer.writerow("limit_hz,window,added_ms,tick,frame_id,sample,outstanding,send_ms,tcp_ms,visible_ms,boxes".split(","))
            trial(data, client, reader, 1, 30, 1, 0, 30)
            start = 100
            for extra in (0, 25):
                for hz, window in limits:
                    before = model.predictor.inference.replays if graph else 0
                    rows, metrics = trial(data, client, reader, start, hz, window, extra, ticks, source_hz)
                    if graph:
                        metrics["cuda_graph_replays"] = model.predictor.inference.replays - before
                    start += ticks
                    writer.writerows(rows)
                    info["tests"][f"{hz}Hz_window{window}_added{extra}ms"] = metrics
    finally:
        client.close()
        worker.join(10)
    print(json.dumps(info, indent=2))
    (args.out/"pipeline.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
