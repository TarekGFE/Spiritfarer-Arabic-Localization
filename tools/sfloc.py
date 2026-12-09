"""Shared helpers for reading/writing Spiritfarer locale files.

Locale file format (UTF-8):
    key: <keyname> <id> v<version> <Status>
    <text line 1>
    <text line 2>
    <blank line separator>
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_DIR = os.path.join(ROOT, "original", "locale", "en-us")
HDR = re.compile(r"^key: (\S+) (-?\d+) v(\d+) (\w+)\s*$")


def parse_file(path):
    """Return list of dicts with header fields and text, preserving order."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        raw = f.read()
    lines = raw.replace("\r\n", "\n").split("\n")
    entries = []
    cur = None
    buf = []

    def flush():
        if cur is not None:
            # entries are separated by a blank line; text itself may not end with blank lines
            body = buf[:]
            while body and body[-1] == "":
                body.pop()
            cur["text"] = "\n".join(body)
            entries.append(cur)

    for line in lines:
        m = HDR.match(line)
        if m:
            flush()
            cur = {"key": m.group(1), "id": m.group(2), "version": int(m.group(3)), "status": m.group(4)}
            buf = []
        else:
            buf.append(line)
    flush()
    return entries


def write_file(path, entries):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = []
    for e in entries:
        out.append(f"key: {e['key']} {e['id']} v{e['version']} {e['status']}")
        if e["text"] != "":
            out.append(e["text"])
        out.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def iter_locale(locale_dir):
    for dp, _, fs in os.walk(locale_dir):
        for fn in sorted(fs):
            if fn.endswith(".txt"):
                p = os.path.join(dp, fn)
                yield os.path.relpath(p, locale_dir).replace("\\", "/"), p


# ---- markup tokens that must survive translation -------------------------
# Order matters: leading engine commands per dialogue line, inline tokens.
TOKEN_RES = [
    re.compile(r"\{[^{}\n]*\}"),          # {Expression_X|Y} animation commands
    re.compile(r"\[[^\[\]\n ]*\]"),       # [pause] [destination] commands / placeholders
    re.compile(r"<[^<>\n]+>"),            # rich text tags <b>, <spirit>, <font=...>
    re.compile(r"\$[A-Z_]+"),             # $INTERACT controller glyphs
    re.compile(r"(?<!\()\((?!\()[^()\n]*\)(?!\))"),  # (sound|cue) single-paren commands
]
EMPH_OPEN, EMPH_CLOSE = "((", "))"


def tokens(text):
    out = []
    for r in TOKEN_RES:
        out += r.findall(text)
    return sorted(out)


ARABIC_RE = re.compile(r"[؀-ۿ]")
LATIN_WORD_RE = re.compile(r"[A-Za-z]{3,}")


def strip_markup(text):
    t = text
    for r in TOKEN_RES:
        t = r.sub(" ", t)
    return t.replace("((", "").replace("))", "")
