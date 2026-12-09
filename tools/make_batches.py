"""Extract every en-us entry into extracted/source.json and split the translatable
ones into context-preserving batches under translation/batches/.

Batch file format (UTF-8 text):
    @@ <key>
    <english text, may span lines>
    (blank line)
Translators return the same structure with Arabic text in translation/completed/<batch>.txt
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import sfloc  # noqa: E402

TARGET_WORDS = int(os.environ.get("BATCH_WORDS", "4500"))

# speaker hint per top-level folder
SPEAKER = {
    "basilisk": "Buck (basilisk spirit)", "bat": "Daria (bat spirit)", "bull": "Bruce & Mickey (bull spirits)",
    "butterflies": "Lily (butterflies spirit)", "deer": "Gwen (deer spirit)", "dog": "Elena (dog spirit)",
    "frog": "Atul (frog spirit)", "hedgehog": "Alice (hedgehog spirit)", "hyena": "Jackie (hyena spirit)",
    "lion": "Giovanni (lion spirit)", "lynx": "Astrid (lynx spirit)", "mushroom": "Stanley (mushroom spirit)",
    "onionmonkey": "Francis the Hoarder", "owl": "Gustav (owl spirit)", "seal": "Alex the Bus Driver",
    "shark": "Albert the Shipwright", "snake": "Summer (snake spirit)", "tinyowl": "Beverly (tiny owl spirit)",
    "turtle": "Olga / Irina / Masha (turtle sisters)", "walrus": "Susan the Collector",
    "hedgehog_mood": "Alice (hedgehog spirit) mood lines", "mistguardian": "Mist Guardians (Lily update)",
}


def group_of(key):
    # conversation group = key without trailing field and dash-suffixed answer variants
    k = key.rsplit(".", 1)[0]
    return k.split("-")[0]


def main():
    source = []
    for rel, p in sfloc.iter_locale(sfloc.EN_DIR):
        for e in sfloc.parse_file(p):
            e["file"] = rel
            source.append(e)
    os.makedirs(os.path.join(sfloc.ROOT, "extracted"), exist_ok=True)
    with open(os.path.join(sfloc.ROOT, "extracted", "source.json"), "w", encoding="utf-8") as f:
        json.dump(source, f, ensure_ascii=False, indent=0)

    translatable = [e for e in source if e["text"].strip()]
    # group by file, keep file order and conversation groups together
    by_file = {}
    for e in translatable:
        by_file.setdefault(e["file"], []).append(e)

    batches = []
    for rel in sorted(by_file):
        top = rel.split("/")[0].replace(".txt", "")
        entries = by_file[rel]
        groups = []
        for e in entries:
            g = group_of(e["key"])
            if groups and groups[-1][0] == g:
                groups[-1][1].append(e)
            else:
                groups.append((g, [e]))
        cur, words = [], 0
        part = 1
        for g, es in groups:
            w = sum(len(sfloc.strip_markup(x["text"]).split()) for x in es)
            if cur and words + w > TARGET_WORDS:
                batches.append((rel, part, cur, words)); part += 1; cur, words = [], 0
            cur += es; words += w
        if cur:
            batches.append((rel, part, cur, words))

    # merge tiny batches from different small files into shared "misc" batches
    final, pool, pool_w = [], [], 0
    for rel, part, es, w in batches:
        if w < 600:
            pool.append((rel, es)); pool_w += w
            if pool_w > TARGET_WORDS:
                final.append(("small", pool)); pool, pool_w = [], 0
        else:
            final.append((f"{rel}#{part}", [(rel, es)]))
    if pool:
        final.append(("small", pool))

    bdir = os.path.join(sfloc.ROOT, "translation", "batches")
    os.makedirs(bdir, exist_ok=True)
    index = []
    for i, (name, parts) in enumerate(final, 1):
        bid = f"b{i:03d}"
        lines = []
        words = 0
        keys = []
        files = []
        for rel, es in parts:
            files.append(rel)
            top = rel.split("/")[0].replace(".txt", "")
            lines.append(f"## FILE {rel}" + (f"  — speaker: {SPEAKER[top]}" if top in SPEAKER else ""))
            lines.append("")
            for e in es:
                lines.append(f"@@ {e['key']}")
                lines.append(e["text"])
                lines.append("")
                keys.append(e["key"])
                words += len(sfloc.strip_markup(e["text"]).split())
        with open(os.path.join(bdir, bid + ".txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines))
        index.append({"batch": bid, "files": files, "entries": len(keys), "words": words, "keys": keys})
    with open(os.path.join(sfloc.ROOT, "translation", "batch_index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print(f"source entries: {len(source)}  translatable: {len(translatable)}  batches: {len(index)}")
    for b in index:
        print(b["batch"], b["entries"], b["words"], ",".join(b["files"])[:90])


if __name__ == "__main__":
    main()
