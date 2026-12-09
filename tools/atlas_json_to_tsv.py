"""Convert <name>.json atlas metadata into <name>.tsv (parsed by the plugin without JsonUtility)."""
import json, sys, os
for p in sys.argv[1:]:
    j = json.load(open(p, encoding='utf-8'))
    out = p[:-5] + '.tsv'
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        for k in ('family','style','pointSize','padding','gradientScale','atlasWidth','atlasHeight','ascent','descent','lineHeight'):
            f.write(f"#{k}\t{j[k]}\n")
        for g in j['glyphs']:
            f.write("\t".join(str(g[k]) for k in ('index','unicode','x','y','w','h','bx','by','adv')) + "\n")
    print(out, len(j['glyphs']))
