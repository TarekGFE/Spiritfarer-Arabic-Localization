"""Validate a translated batch against its source batch.

usage: python tools/validate_batch.py b001 [b002 ...]   (or 'all')
Exit code 0 = no errors. Prints one line per problem: <batch> <key> <problem>
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import sfloc  # noqa: E402

BATCH_DIR = os.path.join(sfloc.ROOT, "translation", "batches")
DONE_DIR = os.environ.get("DONE_DIR") or os.path.join(sfloc.ROOT, "translation", "completed")

DIACRITICS = re.compile(r"[ً-ْٰـ]")
INDIC_DIGITS = re.compile(r"[٠-٩۰-۹]")
LEAD_CMD = re.compile(r"^(?:\s*(?:\{[^{}]*\}|\[[^\[\]]*\]|\((?!\()[^()\s]*\)))*")
CODE_PAREN = re.compile(r"(?<!\()\((?!\()[A-Za-z0-9_|]*\)(?!\))")
DEV_PLACEHOLDER = re.compile(r"KEY TO ADD HERE|TODO|^\?+$|Placeholder", re.I)
ALLOWED_LATIN = {"Spiritfarer", "Thunder", "Lotus", "Games", "Steam", "Xbox", "PlayStation", "Nintendo", "Switch",
                 "Netflix", "Etc", "XP", "VO", "OK", "DLC", "PC", "HDR", "FPS", "Unity", "Rewired", "Mac", "Windows"}


def parse_batch(path):
    entries = {}
    order = []
    cur = None
    buf = []
    with open(path, encoding="utf-8-sig") as f:
        lines = f.read().replace("\r\n", "\n").split("\n")

    def flush():
        if cur is not None:
            b = buf[:]
            while b and b[-1].strip() == "":
                b.pop()
            while b and b[0].strip() == "":
                b.pop(0)
            entries[cur] = "\n".join(b)

    for line in lines:
        if line.startswith("@@ "):
            flush()
            cur = line[3:].strip()
            order.append(cur)
            buf = []
        elif line.startswith("## FILE "):
            flush()
            cur = None
            buf = []
        else:
            buf.append(line)
    flush()
    return entries, order


def inline_tokens(text):
    t = []
    t += re.findall(r"\$[A-Z_]{2,}", text)
    t += re.findall(r"<[^<>\n]+>", text)
    t += re.findall(r"\[[^\[\]\n ]*\]", text)  # [code] has no spaces; [prose text] is translatable
    t += re.findall(r"\{[^{}\n]*\}", text)
    t += CODE_PAREN.findall(text)
    t += re.findall(r"\\n", text)
    return sorted(t)


def check_entry(key, en, ar):
    errs = []
    if ar is None:
        return ["missing translation"]
    if not ar.strip():
        return ["empty translation"]
    en_lines, ar_lines = en.split("\n"), ar.split("\n")
    if len(en_lines) != len(ar_lines):
        errs.append(f"line count {len(ar_lines)} != source {len(en_lines)}")
    else:
        for i, (a, b) in enumerate(zip(en_lines, ar_lines)):
            if LEAD_CMD.match(a).group(0).strip() != LEAD_CMD.match(b).group(0).strip():
                errs.append(f"line {i+1}: leading command differs: {LEAD_CMD.match(a).group(0)!r} vs {LEAD_CMD.match(b).group(0)!r}")
            if a.strip() == "" and b.strip() != "" or a.strip() != "" and b.strip() == "":
                errs.append(f"line {i+1}: blank-line mismatch")
    if inline_tokens(en) != inline_tokens(ar):
        errs.append(f"tokens differ: {inline_tokens(en)} vs {inline_tokens(ar)}")
    if en.count("((") != ar.count("((") or en.count("))") != ar.count("))"):
        errs.append(f"(( )) emphasis count differs ({en.count('((')}/{en.count('))')} vs {ar.count('((')}/{ar.count('))')})")
    # text-effect markers (+=shout=+, -=whisper=-) swapped by the game's KamiTextParser
    for mk in ("+=", "=+", "-=", "=-"):
        if en.count(mk) != ar.count(mk):
            errs.append(f"effect marker {mk!r} count differs ({en.count(mk)} vs {ar.count(mk)})")
    # stray single parentheses that would be read as sound commands in dialogue
    stripped_ar = CODE_PAREN.sub("", ar).replace("((", "").replace("))", "")
    stripped_en = CODE_PAREN.sub("", en).replace("((", "").replace("))", "")
    if stripped_ar.count("(") > stripped_en.count("(") or stripped_ar.count(")") > stripped_en.count(")"):
        errs.append("added round parentheses ( ) — not allowed")
    if DIACRITICS.search(ar):
        errs.append("contains diacritics/tatweel")
    if INDIC_DIGITS.search(ar):
        errs.append("contains Arabic-Indic digits; use 0-9")
    en_plain = sfloc.strip_markup(en)
    ar_plain = sfloc.strip_markup(ar)
    has_letters = re.search(r"[A-Za-z]{2,}", en_plain) is not None
    if has_letters and not DEV_PLACEHOLDER.search(en) and not sfloc.ARABIC_RE.search(ar_plain):
        errs.append("no Arabic text (untranslated?)")
    latin = [w for w in re.findall(r"[A-Za-z]{3,}", ar_plain) if w not in ALLOWED_LATIN]
    if latin and not DEV_PLACEHOLDER.search(en):
        errs.append(f"Latin words left in translation: {latin[:6]}")
    # sanity: numbers preserved
    if sorted(re.findall(r"\d+", en_plain)) != sorted(re.findall(r"\d+", ar_plain)):
        errs.append(f"numbers differ: {re.findall(r'[0-9]+', en_plain)} vs {re.findall(r'[0-9]+', ar_plain)}")
    return errs


def validate(bid, warn_numbers=False):
    src, order = parse_batch(os.path.join(BATCH_DIR, bid + ".txt"))
    dpath = os.path.join(DONE_DIR, bid + ".txt")
    if not os.path.exists(dpath):
        return [(bid, "-", "no completed file")], 0
    tr, _ = parse_batch(dpath)
    problems = []
    for k in order:
        for e in check_entry(k, src[k], tr.get(k)):
            if e.startswith("numbers differ") and not warn_numbers:
                e = "WARN " + e
            problems.append((bid, k, e))
    for k in tr:
        if k not in src:
            problems.append((bid, k, "unknown/extra key"))
    return problems, len(order)


def main():
    args = sys.argv[1:]
    if args == ["all"]:
        args = sorted(f[:-4] for f in os.listdir(BATCH_DIR) if f.endswith(".txt"))
    total_err = 0
    for bid in args:
        probs, n = validate(bid)
        errs = [p for p in probs if not p[2].startswith("WARN")]
        total_err += len(errs)
        for p in probs:
            print(" ".join(p))
        print(f"{bid}: {n} entries, {len(errs)} errors, {len(probs)-len(errs)} warnings")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
