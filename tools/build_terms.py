"""Build glossary/terms_auto.tsv: English->Arabic for names of items, buildings, quests, places, etc.
taken from completed batches (display-name style keys)."""
import os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import sfloc
from validate_batch import parse_batch, BATCH_DIR, DONE_DIR
NAMEY = ("displayname", "_displayname", "displaynameloc", "_localizeddefaultname", "title", "name", "locname")
pairs = collections.defaultdict(collections.Counter)
for f in sorted(os.listdir(DONE_DIR)):
    if not f.endswith('.txt'): continue
    src,_ = parse_batch(os.path.join(BATCH_DIR, f)); tr,_ = parse_batch(os.path.join(DONE_DIR, f))
    for k, en in src.items():
        last = k.rsplit('.', 1)[-1].lower()
        if any(last.endswith(n) for n in NAMEY) and k in tr and '\n' not in en and len(en) <= 60 and en.strip():
            pairs[en.strip()][tr[k].strip()] += 1
out = os.path.join(sfloc.ROOT, 'glossary', 'terms_auto.tsv')
conf = 0
with open(out, 'w', encoding='utf-8') as fo:
    fo.write("# English\tArabic (auto-extracted from approved UI/item translations)\n")
    for en in sorted(pairs, key=str.lower):
        ar, _ = pairs[en].most_common(1)[0]
        if len(pairs[en]) > 1: conf += 1
        fo.write(f"{en}\t{ar}\n")
print(len(pairs), 'terms;', conf, 'with conflicting variants')
