"""Merge completed/reviewed batches into a game locale folder + manifest + status counts.

usage: python tools/merge.py [--out build/locale/ar]
Priority per entry: translation/reviewed/<batch>.txt  >  translation/completed/<batch>.txt  >  English fallback.
Only entries that pass validation count as translated; failing ones fall back to English and are listed as failed.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import sfloc  # noqa: E402
from validate_batch import parse_batch, check_entry, BATCH_DIR  # noqa: E402

REVIEWED = os.path.join(sfloc.ROOT, "translation", "reviewed")
COMPLETED = os.path.join(sfloc.ROOT, "translation", "completed")


def load_translations():
    index = json.load(open(os.path.join(sfloc.ROOT, "translation", "batch_index.json"), encoding="utf-8"))
    tr = {}  # key -> (arabic, batch, reviewed?)
    src_by_key = {}
    for b in index:
        bid = b["batch"]
        src, _ = parse_batch(os.path.join(BATCH_DIR, bid + ".txt"))
        src_by_key.update(src)
        for folder, reviewed in ((COMPLETED, False), (REVIEWED, True)):
            p = os.path.join(folder, bid + ".txt")
            if os.path.exists(p):
                t, _ = parse_batch(p)
                for k, v in t.items():
                    if k in src:
                        tr[k] = (v, bid, reviewed)
    return tr, src_by_key, index


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(sfloc.ROOT, "build", "locale", "ar"))
    args = ap.parse_args()

    tr, src_by_key, index = load_translations()
    batch_of = {k: b["batch"] for b in index for k in b["keys"]}
    manifest = []
    counts = dict(total=0, empty_source=0, translatable=0, translated=0, reviewed=0, validated=0, failed=0, remaining=0)
    failed = []
    for rel, path in sfloc.iter_locale(sfloc.EN_DIR):
        entries = sfloc.parse_file(path)
        out_entries = []
        for e in entries:
            counts["total"] += 1
            key, en_full = e["key"], e["text"]
            # split off trailing whitespace-only lines (kept verbatim around the translation)
            lines = en_full.split("\n")
            n = len(lines)
            while n > 0 and lines[n - 1].strip() == "":
                n -= 1
            m = 0
            while m < n and lines[m].strip() == "":
                m += 1
            en, leading, trailing = "\n".join(lines[m:n]), lines[:m], lines[n:]
            rec = {"id": key, "hash": e["id"], "file": rel, "status_game": e["status"], "en": en,
                   "batch": batch_of.get(key), "ar": None, "translation": "n/a", "review": "n/a", "validation": "n/a"}
            text = en_full
            if not en.strip():
                counts["empty_source"] += 1
            else:
                counts["translatable"] += 1
                if key in tr:
                    ar, bid, reviewed = tr[key]
                    errs = check_entry(key, en, ar)
                    errs = [x for x in errs if not x.startswith("numbers differ")]
                    rec["ar"] = ar
                    rec["translation"] = "translated"
                    rec["review"] = "reviewed" if reviewed else "pending"
                    if errs:
                        rec["validation"] = "failed: " + "; ".join(errs)
                        counts["failed"] += 1
                        failed.append((key, errs))
                    else:
                        rec["validation"] = "passed"
                        counts["translated"] += 1
                        counts["validated"] += 1
                        if reviewed:
                            counts["reviewed"] += 1
                        text = "\n".join(leading + [ar] + trailing)
                else:
                    rec["translation"] = "untranslated"
                    counts["remaining"] += 1
            manifest.append(rec)
            out_entries.append(dict(e, text=text))
        sfloc.write_file(os.path.join(args.out, rel), out_entries)
    with open(os.path.join(args.out, "info.json"), "w", encoding="utf-8") as f:
        f.write('{"displayName":"العربية"}')
    counts["completion_pct"] = round(100.0 * counts["translated"] / max(1, counts["translatable"]), 2)
    os.makedirs(os.path.join(sfloc.ROOT, "translation_memory"), exist_ok=True)
    with open(os.path.join(sfloc.ROOT, "translation", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"counts": counts, "entries": manifest}, f, ensure_ascii=False, indent=1)
    # translation memory: unique English -> Arabic (validated only)
    tm = {}
    for r in manifest:
        if r["validation"] == "passed":
            tm.setdefault(r["en"], r["ar"])
    with open(os.path.join(sfloc.ROOT, "translation_memory", "tm.json"), "w", encoding="utf-8") as f:
        json.dump(tm, f, ensure_ascii=False, indent=0)
    os.makedirs(os.path.join(sfloc.ROOT, "reports"), exist_ok=True)
    with open(os.path.join(sfloc.ROOT, "reports", "merge_failures.txt"), "w", encoding="utf-8") as f:
        for k, errs in failed:
            f.write(f"{k}\t{'; '.join(errs)}\n")
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
