"""Build a local path-only development candidate without editing or copying data."""
from collections import Counter
from materialize_six_candidates import target
from source_boundary794 import audit, reports, pinned, require, sha, canonical, json, Path


def build():
    report = audit()
    require(not report["blind_hits"] and report["candidate_exclude_train"] ==
            ["bugs/oi-41eec28d727a251d"], "reassess source boundaries")
    path = reports / "six-ready-20261219/manifest.json"
    base = json.loads(pinned(path, report["inputs"][path.as_posix()]))
    lists = {"train": [], "valid": []}
    boxes = {k: Counter() for k in lists}
    names = base["classes"]["bugs"]
    records = []
    for row in base["records"]:
        key = row["key"]
        if not key.startswith("bugs/") or key in report["candidate_exclude_train"]:
            continue
        side = row["side"]
        image = Path(row["path"])
        require(image.parent == Path("bugs", side, "images") and image.stem == key.split("/")[1], key)
        label = Path("bugs", side, "labels", image.stem+".txt")
        for item in (image, label):
            require((target/item).resolve() == target/item, key)
            payload = pinned(target/item, base["files"][item.as_posix()])
        lines = payload.decode().splitlines()
        require(len(lines) == row["boxes"], key)
        for line in lines:
            boxes[side][names[int(line.split()[0])]] += 1
        lists[side].append(str(target/image))
        records.append([key, side, base["files"][image.as_posix()], sha(payload)])
    require(len(set(lists["train"]+lists["valid"])) == len(records), "duplicate paths")
    require(all(set(c) == set(names) for c in boxes.values()), "class coverage")
    folder = target.parent / ("bugs-source-"+sha(canonical(records))[:12])
    require(folder.resolve() == folder, "destination")
    folder.mkdir(exist_ok=True)
    config = dict(names=names, path=folder.as_posix(), train="train.txt", val="valid.txt")
    files = {k+".txt": ("\n".join(v)+"\n").encode() for k, v in lists.items()}
    files["bugs.yaml"] = canonical(config)
    for name, data in files.items():
        dst = folder/name
        require(dst.resolve() == dst, name)
        if not dst.exists():
            with dst.open("xb") as stream:
                stream.write(data)
        require(dst.read_bytes() == data, name)
    return dict(folder=folder.name, records=records, boxes=boxes, count={s: len(v) for s,v in lists.items()},
                hashes={k:sha(v) for k,v in files.items()}, training_approved=False, loader_verified=False)


if __name__ == "__main__":
    print(json.dumps(build(), sort_keys=True, indent=2))
