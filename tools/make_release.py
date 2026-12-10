"""Build release/Spiritfarer-Arabic-Farewell-Edition-v1.0.zip from release_src/, build/payload, reports/ and screenshots/."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "Spiritfarer-Arabic-Farewell-Edition-v1.0.1"
OUT = os.path.join(ROOT, "release", NAME + ".zip")

SOURCES = [
    ("release_src", ""),
    ("build/payload", "files"),
    ("screenshots", "screenshots"),
]
REPORTS = ["coverage_report.md", "validation_report.md", "qa_report.md"]


def add_tree(z, src, dst):
    base = os.path.join(ROOT, src)
    n = 0
    for dp, _, fs in os.walk(base):
        for fn in sorted(fs):
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, base).replace("\\", "/")
            z.write(p, "/".join(x for x in (NAME, dst, rel) if x))
            n += 1
    return n


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        counts = {s: add_tree(z, s, d) for s, d in SOURCES}
        for r in REPORTS:
            p = os.path.join(ROOT, "reports", r)
            if os.path.exists(p):
                z.write(p, f"{NAME}/reports/{r}")
                counts[r] = 1
    print(OUT, os.path.getsize(OUT), "bytes", counts)


if __name__ == "__main__":
    main()
