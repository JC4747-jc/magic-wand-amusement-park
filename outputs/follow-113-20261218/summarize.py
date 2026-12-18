"""Summarize 1.10.13 [FollowMotion] records without averaging window rates."""
import argparse
import json
import re
from pathlib import Path


COUNTS = """visualAccepted localAccepted positionChanged deadbandHeld unchanged
smallBoxRejected depthRejected invalidBoxRejected frameRejected confidenceRejected
duplicateRejected travelRejected edgeRejected confirming localDepthRejected
localTravelRejected localFollowRejected previewEnds previewRollback""".split()
PEAKS = "maxMotionGapMs maxPositionGapMs maxPreviewRollbackMm".split()
NARROW = ("narrowTried", "narrowApplied")


def summarize(lines):
    totals = dict.fromkeys(COUNTS + PEAKS, 0)
    seconds = rollback_mm = 0.0
    windows = 0
    for number, line in enumerate(lines, 1):
        _, tag, payload = line.partition("[FollowMotion]")
        if not tag:
            continue
        row = dict(re.findall(r"(\w+)=([0-9]+(?:[.,][0-9]+)?)", payload))
        missing = set(COUNTS + PEAKS + ["seconds", "previewRollbackMm"]).difference(row)
        if missing:
            raise ValueError(f"Incomplete window on line {number}, missing {sorted(missing)}")
        if int(row["visualAccepted"]) != sum(int(row[k]) for k in ("positionChanged", "deadbandHeld", "unchanged")):
            raise ValueError(f"Unbalanced position counts on line {number}")
        if int(row["localAccepted"]) > int(row["visualAccepted"]) or int(row["previewRollback"]) > int(row["previewEnds"]):
            raise ValueError(f"Invalid subset count on line {number}")
        # Added in 1.10.15. Preserve the distinction between unrecorded and zero.
        if any(k in row for k in NARROW):
            if not all(k in row for k in NARROW) or int(row["narrowApplied"]) > min(
                    int(row["narrowTried"]), int(row["visualAccepted"]) - int(row["localAccepted"])):
                raise ValueError(f"Invalid narrow ROI counts on line {number}")
            for key in NARROW:
                totals[key] = totals.get(key, 0) + int(row[key])
        windows += 1
        seconds += float(row["seconds"].replace(",", "."))
        rollback_mm += float(row["previewRollbackMm"].replace(",", "."))
        for key in COUNTS:
            totals[key] += int(row[key])
        for key in PEAKS:
            totals[key] = max(totals[key], float(row[key].replace(",", ".")))
    if seconds <= 0:
        raise ValueError("No timed [FollowMotion] records found")
    return dict(windows=windows, seconds=round(seconds, 3),
                visualAcceptedHz=round(totals["visualAccepted"] / seconds, 2),
                positionChangedHz=round(totals["positionChanged"] / seconds, 2),
                previewRollbackMm=round(rollback_mm, 2), **totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="UTF-8 adb logcat capture for one run")
    args = parser.parse_args()
    with args.log.open(encoding="utf-8-sig", errors="replace") as stream:
        print(json.dumps(summarize(stream), indent=2))
