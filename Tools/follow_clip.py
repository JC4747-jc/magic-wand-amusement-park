"""One-shot PICO follow capture, local timeline export and Unity replay. No preview or upload."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / ".codex-tmp" / "follow-captures"
FILES = "/sdcard/Android/data/com.yn.picmagicmr.stereo.test20261112/files"
EDITOR = Path(os.getenv("UNITY_EXE", r"D:\Unity\Editor\Unity.exe"))
ADB = os.getenv("ADB") or shutil.which("adb") or str(
    EDITOR.parent / "Data/PlaybackEngines/AndroidPlayer/SDK/platform-tools/adb.exe")
NAME = re.compile(r"\d{8}-\d{6}-\d{3}-[a-f0-9]{8}")


def pull():
    remote = FILES + "/follow-captures"
    folders = subprocess.check_output([ADB, "shell", "ls", "-1", remote], text=True)
    names = sorted(n.strip() for n in folders.splitlines() if NAME.fullmatch(n.strip()))
    if not names:
        raise ValueError("No capture found. Wait for the Saved message on PICO.")
    src, local = remote + "/" + names[-1], BASE / names[-1]
    subprocess.run([ADB, "shell", "test", "-f", src + "/done.json"], check=True)
    if not local.exists():
        BASE.mkdir(parents=True, exist_ok=True)
        dest = BASE / (names[-1] + ".partial")
        dest.mkdir(exist_ok=True)
        for file in ("done.json", "trace.jsonl", "pairs.gray"):
            subprocess.run([ADB, "pull", src + "/" + file, str(dest / file)], check=True)
        validate(dest)
        dest.rename(local)
    return local


def validate(folder):
    info = json.loads((folder / "done.json").read_text(encoding="utf-8-sig"))
    if (info["format"] != 1 or not 0 <= info["pairs"] <= 300 or
            (folder / "pairs.gray").stat().st_size != 640 * 480 * 2 * info["pairs"]):
        raise ValueError("Invalid stereo clip size or format")
    return info


def timeline(folder):
    info = validate(folder)
    rows, ids = {}, {}
    displays, skipped, applied, extra, searches = 0, 0, 0, 0, 0
    with (folder / "trace.jsonl").open(encoding="utf-8-sig") as f:
        for line in f:
            e = json.loads(line)
            k, stamp, frame = e["kind"], e["stamp"], e["id"]
            if k == "pair":
                if stamp in rows or e["index"] != len(rows) or stamp <= 0:
                    raise ValueError("Invalid pair index or duplicate timestamp")
                row = {x: e[x] for x in ("index", "id", "stamp", "capturedAt", "pairGapMs")}
                rows[stamp] = row
                if frame > 0:
                    ids[frame] = row
                    row["queueMs"] = round(1000 * (e["queuedAt"] - e["capturedAt"]), 3)
                continue
            if k == "display":
                displays += 1
            row = ids.get(frame) if k == "write" else rows.get(stamp)
            if row is None or row["id"] != frame:
                skipped += 1
                continue
            age = round(1000 * (e["at"] - row["capturedAt"]), 3)
            if k == "write":
                row.update({x: e[x] for x in ("success", "encodeMs", "writeMs")})
            elif k == "reply":
                row.update(replyMs=age, boxes=len(e["boxes"]),
                           lighters=sum(b["label"].lower() == "lighter" for b in e["boxes"]))
            elif k == "search":
                row.update(attempt=e["attempt"], matched=e["matched"], distant=e["distant"],
                           seedAgeMs=round(1000 * (row["capturedAt"] - e["seedAt"]), 3))
                searches += int(e["attempt"] > 8)
            elif k == "depth":
                m = e["measurement"]
                z = m["depth"]
                if e["source"] == "preview":
                    row["previewDepthValid"] = z["valid"]
                elif e["source"] != "candidate":
                    row.update(source=e["source"], u=m["u"], v=m["v"], depthMs=age,
                               valid=z["valid"], inliers=z["acceptedSamples"], disparity=z["disparityPixels"],
                               depthM=z["depthMeters"], reason="small" if m["tooSmall"] else z["reason"])
            elif k == "filter":
                row.update(filterMs=age, applied=e["applied"])
                for field in ("raw", "filtered"):
                    for axis in "xyz":
                        row[field + "_" + axis] = e[field][axis]
                if e["applied"]:
                    applied += 1
                    extra += int(e["local"] and row.get("attempt", 0) > 8)
            elif k == "display":
                row.setdefault("firstPreviewMs" if e["preview"] else "firstAnchorMs", age)
    if len(rows) != info["pairs"]:
        raise ValueError("Pair metadata missing")
    columns = ("index id stamp capturedAt pairGapMs queueMs success encodeMs writeMs replyMs boxes lighters "
               "attempt matched distant seedAgeMs previewDepthValid source u v depthMs valid inliers disparity "
               "depthM reason filterMs applied raw_x raw_y raw_z filtered_x filtered_y filtered_z "
               "firstPreviewMs firstAnchorMs").split()
    with (folder / "timeline.csv").open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows.values())
    print(folder)
    print(f"pairs={len(rows)} droppedPairs={info['droppedPairs']} droppedEvents={info['droppedEvents']} "
          f"unlinkedEvents={skipped} displays={displays} applied={applied} "
          f"adaptiveSearch={searches} adaptiveApplied={extra}")
    if info["droppedPairs"] or info["droppedEvents"] or skipped:
        print("Partial coverage. Do not infer a tracking failure from a missing row or event.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("arm", help="record one clip at the next summon within 60 seconds")
    commands.add_parser("pull", help="copy latest saved clip from PICO and create timeline.csv")
    for kind in ("inspect", "replay"):
        sub = commands.add_parser(kind, help="create timeline.csv" + (" and run Unity replay" if kind == "replay" else ""))
        sub.add_argument("folder", nargs="?", type=Path, help="clip directory (default latest pulled)")
    args = parser.parse_args()
    if args.command == "arm":
        subprocess.run([ADB, "shell", "touch", FILES + "/follow-clip.request"], check=True)
        print("Armed for next summon within 60 seconds. Check for REC on the headset.")
        return
    if args.command == "pull":
        folder = pull()
    elif args.folder:
        folder = args.folder.resolve()
    else:
        folder = max((p for p in BASE.glob("*") if NAME.fullmatch(p.name) and p.is_dir()), default=None)
        if not folder:
            raise ValueError("Pull a clip first or provide its directory")
    timeline(folder)
    if args.command == "replay":
        log = folder / "unity-replay.log"
        result = subprocess.run([str(EDITOR), "-batchmode", "-nographics", "-buildTarget", "Android",
                                 "-projectPath", str(ROOT), "-executeMethod", "FollowClipReplay.Run",
                                 "-followClip", str(folder), "-quit", "-logFile", str(log)])
        lines = log.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        summary = next((s for s in lines if s.startswith("FOLLOW_CLIP_REPLAY ")), None)
        if summary:
            print(summary)
        if result.returncode or not summary:
            raise ValueError(f"Replay failed. See {log}")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(f"follow_clip: {err}")
