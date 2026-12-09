"""Pick representative merged Arabic entries for the in-game QA overlay -> build/payload_dev/qa_samples.txt"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfloc
AR = os.path.join(sfloc.ROOT, "build", "locale", "ar")
ents = []
for rel, p in sfloc.iter_locale(AR):
    for e in sfloc.parse_file(p):
        t = e["text"].strip("\n")
        if sfloc.ARABIC_RE.search(t) and "((" not in t and "$" not in t and "+=" not in t and "-=" not in t:
            ents.append((rel + " " + e["key"], t))
pick, seen = [], set()
def take(pred, n, key=None):
    c = [x for x in ents if pred(x[1]) and x[0] not in seen]
    if key: c.sort(key=key, reverse=True)
    for x in c[:n]:
        seen.add(x[0]); pick.append(x)
take(lambda t: True, 4, key=lambda x: len(x[1]) if "\n" not in x[1] else 0)             # longest single-paragraph
take(lambda t: True, 1, key=lambda x: len(x[1]) if "documents" in x[0] else 0)           # longest letter
take(lambda t: re.search(r"\d", t) is not None, 5, key=lambda x: len(re.findall(r"\d+", x[1])))  # numbers
take(lambda t: "%" in t, 2)
take(lambda t: re.search(r"[A-Za-z]{3,}", re.sub(r"<[^>]*>", "", t)) is not None, 4)     # Latin inside Arabic
take(lambda t: re.search(r"<(b|i|color|size)", t) is not None, 3)                         # rich text
take(lambda t: re.search(r"[؟!،]\s*\S", t) is not None and len(t) < 60, 3)
out = os.path.join(sfloc.ROOT, "build", "qa_samples.txt")
with open(out, "w", encoding="utf-8") as o:
    for k, t in pick:
        o.write("@@ " + k + "\n" + t + "\n")
print(len(pick), out)
