"""Build a TextMeshPro-compatible SDF atlas for Arabic from a TTF, offline.

For every Arabic presentation-form codepoint (U+FB50..U+FDFF, U+FE70..U+FEFF) and every
base Arabic letter/punctuation, we ask HarfBuzz which glyph(s) the font would use in that
contextual position (isolated/final/initial/medial, lam-alef ligatures), rasterize that glyph
run, convert it to a signed distance field, and pack it into an Alpha8 atlas.

Outputs (in out_dir):
  <name>.atlas      raw Alpha8 bytes, rows bottom-to-top (Unity texture order)
  <name>.json       face info + glyph table (TMP units: pixels at sampling size)
  arabic_forms.txt  shaping table consumed by the runtime shaper

usage: build_font_atlas.py font.ttf out_dir name [wght]
"""
import json
import os
import sys
import unicodedata

import freetype
import numpy as np
import uharfbuzz as hb
from scipy.ndimage import distance_transform_edt

SAMPLING = 72          # point size the atlas is generated at (pixels per em)
SS = 8                 # supersampling factor for the distance field
PADDING = 8            # atlas padding around glyph rects (TMP m_AtlasPadding)
SPREAD = PADDING + 1   # SDF spread in atlas pixels (== material _GradientScale)
ZWJ = "‍"


def presentation_forms():
    """Return list of (codepoint, form, base_string)."""
    out = []
    for cp in list(range(0xFB50, 0xFE00)) + list(range(0xFE70, 0xFF00)):
        ch = chr(cp)
        d = unicodedata.decomposition(ch)
        if not d or not d.startswith("<"):
            continue
        tag, rest = d.split(">", 1)
        tag = tag[1:]
        if tag not in ("isolated", "final", "initial", "medial"):
            continue
        base = "".join(chr(int(h, 16)) for h in rest.split())
        # only letters (+ lam-alef ligatures); skip harakat forms and ones with marks
        if any(unicodedata.category(c) == "Mn" or c == " " for c in base):
            continue
        if not all(0x0600 <= ord(c) <= 0x06FF for c in base):
            continue
        # keep: all of Presentation Forms-B (standard Arabic + lam-alef), and single
        # extended letters from Forms-A (pe, che, ve, gaf, zhe) used in transliteration
        if not (0xFE70 <= cp <= 0xFEFF or (len(base) == 1 and base in "پچڤگژ")):
            continue
        out.append((cp, tag, base))
    return out


def main():
    font_path, out_dir, name = sys.argv[1], sys.argv[2], sys.argv[3]
    wght = float(sys.argv[4]) if len(sys.argv) > 4 else None
    os.makedirs(out_dir, exist_ok=True)

    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    hfont = hb.Font(face)
    upem = face.upem
    if wght:
        hfont.set_variations({"wght": wght})

    ft = freetype.Face(font_path)
    if wght:
        try:
            ft.set_var_design_coords([wght])
        except Exception as e:  # pragma: no cover
            print("warning: variation not applied", e)
    hi = SAMPLING * SS
    ft.set_pixel_sizes(0, hi)

    def shape(text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hfont, buf, {})
        return buf.glyph_infos, buf.glyph_positions

    # which glyph ids belong to ZWJ (to drop them from runs)
    zinf, _ = shape(ZWJ)
    zwj_gids = {i.codepoint for i in zinf}

    forms = presentation_forms()
    targets = []  # (codepoint, text_to_shape)
    form_table = {}  # base -> {form: cp}
    for cp, tag, base in forms:
        ctx = {"isolated": base, "final": ZWJ + base, "initial": base + ZWJ, "medial": ZWJ + base + ZWJ}[tag]
        targets.append((cp, ctx))
        form_table.setdefault(base, {})[tag] = cp
    # base letters / punctuation rendered as-is (isolated context)
    extra = [0x060C, 0x061B, 0x061F, 0x066A, 0x066B, 0x066C, 0x06D4, 0x00AB, 0x00BB]
    extra += [c for c in range(0x0621, 0x064B)]
    for c in extra:
        targets.append((c, chr(c)))

    glyphs = []
    for cp, text in targets:
        infos, poss = shape(text)
        run = [(i.codepoint, p) for i, p in zip(infos, poss) if i.codepoint not in zwj_gids]
        if not run or all(g == 0 for g, _ in run):
            print(f"skip U+{cp:04X}: not in font")
            continue
        # HarfBuzz returns RTL runs in visual order (left to right); lay them out on a pen
        pen = 0
        pieces = []
        for gid, p in run:
            pieces.append((gid, pen + p.x_offset, p.y_offset))
            pen += p.x_advance
        advance_units = pen
        # rasterize each glyph at hi-res into a shared canvas
        bitmaps = []
        x0 = y0 = 10 ** 9
        x1 = y1 = -10 ** 9
        for gid, xo, yo in pieces:
            ft.load_glyph(gid, freetype.FT_LOAD_DEFAULT | freetype.FT_LOAD_NO_HINTING)
            ft.glyph.render(freetype.FT_RENDER_MODE_NORMAL)
            bm = ft.glyph.bitmap
            arr = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.width) if bm.width else np.zeros((0, 0), np.uint8)
            left = ft.glyph.bitmap_left + xo * hi / upem
            top = ft.glyph.bitmap_top + yo * hi / upem
            bitmaps.append((arr, left, top))
            if arr.size:
                x0 = min(x0, left); x1 = max(x1, left + arr.shape[1])
                y1 = max(y1, top); y0 = min(y0, top - arr.shape[0])
        adv = advance_units * SAMPLING / upem
        if x0 > x1:  # empty glyph (should not happen for letters)
            continue
        # align canvas to supersample grid
        x0 = int(np.floor(x0 / SS) * SS); x1 = int(np.ceil(x1 / SS) * SS)
        y0 = int(np.floor(y0 / SS) * SS); y1 = int(np.ceil(y1 / SS) * SS)
        pad_hi = SPREAD * SS
        W = x1 - x0 + 2 * pad_hi
        H = y1 - y0 + 2 * pad_hi
        canvas = np.zeros((H, W), np.float32)
        for arr, left, top in bitmaps:
            if not arr.size:
                continue
            cx = int(round(left - x0)) + pad_hi
            cy = int(round(y1 - top)) + pad_hi
            sub = canvas[cy:cy + arr.shape[0], cx:cx + arr.shape[1]]
            np.maximum(sub, arr[: sub.shape[0], : sub.shape[1]] / 255.0, out=sub)
        inside = canvas >= 0.5
        d_out = distance_transform_edt(~inside)
        d_in = distance_transform_edt(inside)
        sd = (d_in - d_out) / SS  # signed distance in atlas pixels (positive inside)
        # downsample by averaging SSxSS blocks
        h, w = H // SS, W // SS
        sd = sd[: h * SS, : w * SS].reshape(h, SS, w, SS).mean(axis=(1, 3))
        alpha = np.clip(0.5 + sd / (2 * SPREAD), 0, 1)
        gw, gh = w - 2 * SPREAD, h - 2 * SPREAD   # glyph rect excluding padding area
        glyphs.append({
            "unicode": cp,
            "img": alpha,
            "width": gw, "height": gh,
            "bearingX": x0 / SS, "bearingY": y1 / SS,
            "advance": adv,
        })

    # dedupe identical runs is unnecessary; pack with a simple shelf packer
    glyphs.sort(key=lambda g: -g["img"].shape[0])
    ATLAS_W = 2048
    x = y = shelf_h = 0
    for g in glyphs:
        h, w = g["img"].shape
        if x + w > ATLAS_W:
            x = 0; y += shelf_h; shelf_h = 0
        g["ax"], g["ay"] = x, y
        x += w; shelf_h = max(shelf_h, h)
    ATLAS_H = 1 << int(np.ceil(np.log2(y + shelf_h)))
    atlas = np.zeros((ATLAS_H, ATLAS_W), np.float32)
    for g in glyphs:
        h, w = g["img"].shape
        atlas[g["ay"]:g["ay"] + h, g["ax"]:g["ax"] + w] = g["img"]
    # rows top-to-bottom in `atlas`; Unity expects bottom-to-top
    data = (np.flipud(atlas) * 255 + 0.5).astype(np.uint8)
    with open(os.path.join(out_dir, name + ".atlas"), "wb") as f:
        f.write(data.tobytes())

    ft.set_pixel_sizes(0, SAMPLING)
    m = ft.size
    asc = ft.ascender * SAMPLING / upem
    desc = ft.descender * SAMPLING / upem
    lh = ft.height * SAMPLING / upem
    table = []
    for idx, g in enumerate(glyphs):
        h, w = g["img"].shape
        # glyph rect excludes padding; y measured from bottom of texture
        rx = g["ax"] + SPREAD
        ry_top = g["ay"] + SPREAD
        ry = ATLAS_H - (ry_top + g["height"])
        table.append({"index": idx + 1, "unicode": g["unicode"],
                      "x": int(rx), "y": int(ry), "w": int(g["width"]), "h": int(g["height"]),
                      "bx": round(g["bearingX"], 3), "by": round(g["bearingY"], 3),
                      "adv": round(g["advance"], 3)})
    info = {"family": ft.family_name.decode() if isinstance(ft.family_name, bytes) else str(ft.family_name),
            "style": "Bold" if (wght or 400) >= 600 else "Regular",
            "pointSize": SAMPLING, "padding": PADDING, "gradientScale": SPREAD,
            "atlasWidth": ATLAS_W, "atlasHeight": ATLAS_H,
            "ascent": round(asc, 3), "descent": round(desc, 3), "lineHeight": round(lh, 3),
            "glyphs": table}
    with open(os.path.join(out_dir, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(info, f)

    # shaping table for the runtime: base\tisolated\tfinal\tinitial\tmedial (hex, '-' if missing)
    with open(os.path.join(out_dir, "arabic_forms.txt"), "w", encoding="utf-8") as f:
        f.write("# base(hex, '+' joins ligature parts)\tisolated\tfinal\tinitial\tmedial\n")
        for base, fm in sorted(form_table.items()):
            row = ["+".join(f"{ord(c):04X}" for c in base)]
            for t in ("isolated", "final", "initial", "medial"):
                row.append(f"{fm[t]:04X}" if t in fm else "-")
            f.write("\t".join(row) + "\n")
    print(f"{name}: {len(glyphs)} glyphs, atlas {ATLAS_W}x{ATLAS_H}")


if __name__ == "__main__":
    main()
