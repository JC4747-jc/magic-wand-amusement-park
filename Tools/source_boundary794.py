"""Check loaded development identities against quarantined metadata. No image reads."""
from collections import Counter, defaultdict
from io import BytesIO
from zipfile import ZipFile
import json
import re
import argparse
from urllib.parse import unquote
from field_coverage import Path, pinned, require, sha, canonical, inventory
from audit_review_sources import aliases, norm

reports = Path("Reports")
out = reports / "source-boundary794-20261219"
projection = "4a5f3d0fac615c10b1702f8edddb644de6f2ac44545c91b1e05d5d4c063806af"


def identities(tokens):
    result = set(tokens)
    for token in tokens:
        if not token.startswith("group:"):
            continue
        value = unquote(token[6:]).removeprefix("page:")
        account = re.search(r"(?:flickr\.com/(?:photos|people)/|^flickr:)([^/?#]+)", value)
        if account:
            result.add("flickr-account:"+account[1])
        flickr = re.search(r"flickr\.com/photos/([^/]+)/(\d+)", value)
        if flickr:
            result.update(["flickr-id:"+flickr[2], "name:"+norm(flickr[1])])
        if "://" in value:
            continue
        author = re.sub(r"^\s*(?:\(c\)|©)\s*|, (?:some|all|no) rights reserved.*$", "", value)
        if author and author != value:
            result.update(aliases([author]))
    return result


def fingerprints(tokens):
    return {t.split(":")[0]+":"+sha(t.encode()) for t in tokens}


def extended(entry):
    profile = unquote(entry.get("author_profile") or "")
    user = re.search(r"(?:title=|wiki/)User:([^&#?]+)", profile, re.I)
    parts = ["user:"+user[1] if user else profile if "index.php" not in profile else ""]
    parts.extend(entry.get(k) for k in ("source_group", "group", "author_name", "site_group", "photo_page"))
    parts.extend(entry.get("provenance_groups", []))
    if entry.get("source_author_group"):
        parts.append("author-hash:"+entry["source_author_group"])
    return fingerprints(identities(aliases(parts)))


def development(rebuild=False):
    pins = {}

    def load(folder, digest, file="manifest.json"):
        p = reports / (folder+"-20261219") / file
        pins[p.as_posix()] = digest
        data = pinned(p, digest)
        return data if file.endswith(".zip") else json.loads(data)

    loader = load("chair-review", "c92213903fd2247511ccb5e85608d9a3b0f75b6e471ae826dc51e5c453a2e7ab", "loader.json")
    base = load("six-ready", loader["manifest"])
    credits = load("six-history", "dc27bb2691f4e226323cbd8065476dff737d608ea721a2efebbf57f3a8224a32", "credits.json")
    history = {r["key"]: r for r in credits}
    require(len(history) == len(credits) == 730, "history")
    rows = {}

    originals = {}
    cache = out / "source-tokens.json"
    projected = json.loads(pinned(cache, projection))
    pins[cache.as_posix()] = projection
    extra = {} if rebuild else projected["data"]
    if not rebuild:
        pins.update(projected["files"])

    def add(key, side, image, source, group):
        require(key not in rows and source["page"] and len(image) == 64, key)
        author = source.get("author")
        if not author or norm(author) in {"norightsreserved", "unknown", "anonymous", "ownwork"}:
            author = None
        parts = [image, source["page"], author, source.get("original"), source.get("photoPage")]
        additional = set()
        if source.get("row") is not None:
            path = source["file"]
            if rebuild:
                if path not in originals:
                    raw = Path(path).read_bytes()
                    pins[path] = sha(raw)
                    originals[path] = json.loads(raw)
                doc = originals[path]
                entry = doc.get("records", doc.get("rows"))[source["row"]]
                digest = entry.get("sha256") or entry.get("source_sha256")
                require(digest and digest in (source["original"], image), key)
                extra[key] = sorted(extended(entry))
            additional.update(extra[key])
        ids = {"id:"+k.split("/")[-1] for k in [key, group, source.get("parent")] if k}
        rows[key] = (side, image, fingerprints(identities(aliases(parts) | ids)) | additional, bool(author))

    for t in base["records"]:
        key = t["key"]
        r = history.pop(key)
        require(r["image"] == base["files"][t["path"]] and r["side"] == t["side"], key)
        add(key, t["side"], r["image"], r, t["group"])
    require(len(rows) == 716 and len(history) == 14, "base")
    for g in load("indoor-fit", loader["extraManifest"])["groups"]:
        for profile in g["profiles"]:
            add(profile+"/"+g["group"], "train", g["image"], g, g["group"])
    require(len(rows) == 725, "indoor")
    for layer, folder in [("dining-fit", "dining-perspective"), ("chair-review", "chair-back")]:
        doc = load(layer, loader["roomManifests"][layer])
        source = load(folder, doc["source"], "binding.json")
        candidates = {"commons-"+str(r["source"]["id"]): r for r in source["records"]}
        for name, digest in doc["files"].items():
            if name.startswith("images/"):
                key = Path(name).stem
                item = candidates[key]
                require(item["sha256"] == digest, key)
                add("room/"+key, "train", digest, item["source"], key)
    archive = load("edge-chair", "f6945b7c12db9d6dffc3337a4da115b0d2f8b65e0f157e5468ed1d68cee99152", "supplement63.zip")
    with ZipFile(BytesIO(archive)) as z:
        index = json.loads(z.read("index.json"))
        require(not index["training_approved"] and not index["independent_test"], "scope")
        for t in index["records"]:
            add(t["profile"]+"/"+t["key"], "supplement", t["image"], t, t["key"])
    if rebuild:
        payload = canonical(dict(data=extra, files={p: pins[p] for p in originals}))
        require(sha(payload) == projection, "source projections changed")
    return rows, pins


def matches(left, right):
    reverse = defaultdict(set)
    for key, values in right.items():
        for token in values:
            reverse[token].add(key)
    hits = defaultdict(set)
    for key, values in left.items():
        for token in values:
            for other in reverse[token]:
                hits[key, other].add(token.split(":")[0])
    return [(a, b, sorted(v)) for (a, b), v in sorted(hits.items())]


def audit(rebuild=False):
    rows, pins = development(rebuild)
    queues, _, tokens, groups = inventory()
    blind = {k: fingerprints(identities(v)) for k, v in tokens.items()}
    sides = defaultdict(dict)
    for k, (side, image, values, _) in rows.items():
        sides[side][k] = values
    counts = {s: len(v) for s, v in sides.items()}
    require(counts == dict(train=635, valid=96, supplement=63), "membership")
    require(len(set(v[1] for v in rows.values())) == 790 and len(blind) == 110, "unique")
    # Only aggregate blind matches. Don't export label, answer or photo identifiers.
    hits = matches({k: v[2] for k, v in rows.items()}, blind)
    conflicts = matches(sides["train"], sides["valid"])
    held = {a for a, _, _ in conflicts}
    while held:
        linked = set.union(*(sides["train"][a] for a in held))
        expanded = {k for k, v in sides["train"].items() if v & linked}
        if held == expanded:
            break
        held = expanded
    exclude = sorted(held)
    candidate = {k: v for k, v in sides["train"].items() if k not in held}
    require(not matches(candidate, sides["valid"]), "residual conflict")
    return dict(inputs=pins, queues=[sha(canonical(q)) for q in queues], counts=counts,
                membership=sha(canonical(sorted((k, v[0], v[1]) for k, v in rows.items()))),
                blind_batches=Counter(groups.values()), blind_pair_count=len(hits),
                blind_hits=[(k, groups[b], types) for k, b, types in hits],
                blind_without_name_token=sum(not any(t.startswith("name:") for t in v) for v in blind.values()),
                missing_author=sorted(k for k, v in rows.items() if not v[3]),
                train_valid=conflicts, candidate_exclude_train=exclude,
                candidate_train_count=len(candidate), candidate_valid_count=len(sides["valid"]),
                supplement_dev=matches(sides["supplement"], {**sides["train"], **sides["valid"]}),
                independent_review_verified=False, training_approved=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-originals", action="store_true")
    print(json.dumps(audit(parser.parse_args().verify_originals), ensure_ascii=True, sort_keys=True, indent=2))
