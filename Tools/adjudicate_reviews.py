"""Local, one validated batch at a time. No dataset writes or release decision."""
import argparse
import json
from pathlib import Path

from check_review_inbox import metadata, read, sha, unique, validate
from field_coverage import canonical, compare, inventory, root


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def prepare(raw, queue, names, references):
    validate(raw, queue, names)
    doc = json.loads(raw.decode("utf-8-sig"))
    differences = {}
    held, same = [], []
    originals = {}
    for item in queue["mapping"]:
        key, photo = item["key"], item["hash"]
        originals[photo] = references[key]
        result = compare(originals[photo], doc["answers"][photo])
        if result["status"] == "hold":
            held.append(photo)
        elif result["status"] == "same_coordinates":
            same.append(photo)
        else:
            differences[photo] = dict(key=key, size=item["size"], **result)
    binding = dict(receipt=sha(raw), queue=sha(canonical(queue)), version=queue["version"],
                   references=sha(canonical(originals)), classes=sha(canonical(names)))
    template = dict(binding=binding, adjudicator="", decisions={
        h: dict(choice="", reason="", boxes=[]) for h in differences})
    return dict(template=template, reviewer=doc["reviewer"], differences=differences,
                held=held, same=same, approved=False)


def resolve(packet, raw, names):
    doc = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    template = packet["template"]
    ensure(type(doc) is dict and doc.keys() == template.keys()
           and canonical(doc["binding"]) == canonical(template["binding"]), "wrong batch or changed inputs")
    who = doc["adjudicator"]
    ensure(type(who) is str and who.strip()
           and who.strip().casefold() != packet["reviewer"].strip().casefold(), "adjudicator")
    choices = doc["decisions"]
    ensure(type(choices) is dict and choices.keys() == packet["differences"].keys(), "coverage")
    held = list(packet["held"])
    records = {}
    for photo, row in choices.items():
        diff = packet["differences"][photo]
        ensure(type(row) is dict and row.keys() == template["decisions"][photo].keys(), "fields")
        choice, reason, boxes = row["choice"], row["reason"], row["boxes"]
        ensure(type(reason) is str and reason.strip(), "reason")
        ensure(choice in ("original", "review", "corrected", "hold"), "choice")
        if choice == "corrected":
            # Reuse the receipt's pixel bounds, label, integer and duplicate checks.
            queue = dict(version=template["binding"]["version"],
                         mapping=[dict(key=diff["key"], size=diff["size"], hash=photo)])
            answer = dict(status="positive" if boxes else "negative", boxes=boxes)
            validate(canonical(dict(version=queue["version"], reviewer=who,
                                    answers={photo: answer})), queue, names)
        else:
            ensure(boxes == [], "unexpected override")
            if choice == "hold":
                held.append(photo)
                continue
            field = "original" if choice == "original" else "submitted"
            ensure(field in diff, "no original annotation")
            boxes = diff[field]
        records[photo] = dict(key=diff["key"], boxes=boxes)
    return dict(input=doc, decision_sha256=sha(raw), records=records, held=held,
                same=packet["same"], approved=False, independent_review_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--decisions", type=Path)
    args = parser.parse_args()
    names, queues = metadata()
    queue = queues[args.receipt.name]
    raw = read(args.receipt, 2000000)
    validate(raw, queue, names)
    packet = prepare(raw, queue, names, inventory()[1])
    result = resolve(packet, read(args.decisions, 2000000), names) if args.decisions else packet
    data = canonical(result)
    path = root / ("local-review-" + sha(data)[:24] + ".json")
    if path.exists():
        ensure(path.read_bytes() == data, "existing file mismatch")
    else:
        with path.open("xb") as stream:
            stream.write(data)
    if not args.decisions and packet["differences"]:
        form = path.with_suffix(".form.json")
        if not form.exists():
            with form.open("x", encoding="utf-8") as stream:
                json.dump(packet["template"], stream, ensure_ascii=False, indent=2)
        print(form)
    print(path, "held", len(result["held"]), "same", len(result["same"]),
          "differences", len(packet["differences"]), "approved=False")


if __name__ == "__main__":
    main()
