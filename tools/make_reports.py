"""Generate reports/coverage_report.md and reports/validation_report.md.

Checks the final merged locale (build/locale/ar) against the original English locale, file by file:
same files, same keys in the same order, same ids/versions/status, every translatable entry Arabic,
and re-runs the per-entry token checks (validate_batch.check_entry) on the merged text.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfloc  # noqa: E402
import validate_batch as vb  # noqa: E402

ROOT = sfloc.ROOT
AR_DIR = os.path.join(ROOT, "build", "locale", "ar")
REP = os.path.join(ROOT, "reports")


def main():
    man = json.load(open(os.path.join(ROOT, "translation", "manifest.json"), encoding="utf-8"))
    c = man["counts"]
    per_file = collections.OrderedDict()
    for e in man["entries"]:
        f = per_file.setdefault(e["file"], collections.Counter())
        f["total"] += 1
        if not e["en"].strip():
            f["empty"] += 1
            continue
        f["translatable"] += 1
        if e.get("ar"):
            f["translated"] += 1
        if e.get("review") == "reviewed":
            f["reviewed"] += 1
        if e.get("validation") == "passed":
            f["validated"] += 1

    # --- locale-level structural + token checks on the merged output
    issues = []
    files_checked = entries_checked = placeholders = 0
    en_paths = dict(sfloc.iter_locale(sfloc.EN_DIR))
    ar_paths = dict(sfloc.iter_locale(AR_DIR))
    en_files, ar_files = sorted(en_paths), sorted(ar_paths)
    if en_files != ar_files:
        issues.append(("-", "-", f"file set differs: missing {sorted(set(en_files)-set(ar_files))}, extra {sorted(set(ar_files)-set(en_files))}"))
    for fn in en_files:
        if fn not in ar_files:
            continue
        files_checked += 1
        en = sfloc.parse_file(en_paths[fn])
        ar = sfloc.parse_file(ar_paths[fn])
        if [x["key"] for x in en] != [x["key"] for x in ar]:
            issues.append((fn, "-", "key list/order differs"))
            continue
        for a, b in zip(en, ar):
            entries_checked += 1
            for fld in ("id", "version", "status"):
                if a[fld] != b[fld]:
                    issues.append((fn, a["key"], f"header {fld} differs"))
            src, tr = a["text"], b["text"]
            if not src.strip():
                continue
            if not sfloc.ARABIC_RE.search(tr) and sfloc.ARABIC_RE.search(tr) is None:
                # allowed only when the source itself has no words to translate (pure tokens/numbers)
                if vb.DEV_PLACEHOLDER.search(src):
                    placeholders += 1
                elif any(ch.isalpha() for ch in sfloc.strip_markup(src)):
                    issues.append((fn, a["key"], "not Arabic (English fallback)"))
                continue
            # compare only the non-blank core (merge keeps the source's blank padding lines)
            for err in vb.check_entry(a["key"], src.strip("\n"), tr.strip("\n")):
                if not err.startswith("numbers differ"):
                    issues.append((fn, a["key"], err))

    os.makedirs(REP, exist_ok=True)
    with open(os.path.join(REP, "coverage_report.md"), "w", encoding="utf-8") as o:
        o.write("# Coverage report — Spiritfarer Arabic (locale `ar`)\n\n")
        o.write("| Metric | Count |\n|---|---|\n")
        for k in ("total", "empty_source", "translatable", "translated", "validated", "reviewed", "failed", "remaining"):
            o.write(f"| {k} | {c[k]} |\n")
        o.write(f"| completion | {c['completion_pct']}% |\n\n")
        o.write("`total` = every key in the 160 English locale files; `empty_source` = keys whose English text is empty "
                "(kept empty); `reviewed` = entries that went through the second-pass editorial review.\n\n")
        o.write("## Per file\n\n| File | Keys | Translatable | Translated | Validated | Reviewed |\n|---|---|---|---|---|---|\n")
        for fn, f in per_file.items():
            o.write(f"| {fn} | {f['total']} | {f['translatable']} | {f['translated']} | {f['validated']} | {f['reviewed']} |\n")

    with open(os.path.join(REP, "validation_report.md"), "w", encoding="utf-8") as o:
        o.write("# Validation report — Spiritfarer Arabic\n\n")
        o.write("Automated checks run by `tools/make_reports.py` on the final merged locale `build/locale/ar` "
                "against the original `en-us` locale:\n\n")
        o.write("- identical file set (160 files), identical key order, identical id / version / status headers\n"
                "- every non-empty English entry has Arabic text\n"
                "- same number of lines (one speech bubble per line)\n"
                "- leading engine commands per line (`[effect]`, `{anim}`, `(sound)`) preserved exactly\n"
                "- inline tokens preserved: `$INPUT` glyph tokens, `<rich text>` tags, `[placeholders]`, `\\n`\n"
                "- emphasis `((..))` and effect markers `+=..=+`, `-=..=-` balanced like the source\n"
                "- no added parentheses, no diacritics/tatweel, Western digits only, no stray English words\n\n")
        o.write(f"Files checked: {files_checked}  \nEntries checked: {entries_checked}  \n**Errors: {len(issues)}**\n\n")
        o.write("Number mismatches (e.g. `two` written as a digit or a number spelled out) are reported as warnings "
                "by `tools/validate_batch.py` and are not errors.\n\n")
        if issues:
            o.write("## Errors\n\n")
            for fn, k, e in issues:
                o.write(f"- `{fn}` `{k}`: {e}\n")
    print(f"files {files_checked}, entries {entries_checked}, errors {len(issues)}")
    for i in issues[:20]:
        print(*i)


if __name__ == "__main__":
    main()
