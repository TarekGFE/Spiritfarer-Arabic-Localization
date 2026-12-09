using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using TMPro;
using UnityEngine;
using UnityEngine.TextCore;
using UnityEngine.TextCore.LowLevel;
#pragma warning disable CS0649

namespace SpiritfarerArabic
{
    /// <summary>Builds a static TMP_FontAsset from the offline-generated SDF atlas (tools/build_font_atlas.py).</summary>
    public static class ArabicFont
    {
        public class GlyphJson { public int index; public int unicode; public int x, y, w, h; public float bx, by, adv; }
        public class AtlasJson
        {
            public string family; public string style; public float pointSize; public int padding; public float gradientScale;
            public int atlasWidth, atlasHeight; public float ascent, descent, lineHeight; public GlyphJson[] glyphs;
        }

        private static float F(string s) => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture);

        // <name>.tsv: "#key<TAB>value" header lines, then index unicode x y w h bx by adv
        private static AtlasJson ReadTsv(string path)
        {
            var a = new AtlasJson();
            var gl = new List<GlyphJson>();
            foreach (var line in File.ReadAllLines(path))
            {
                if (line.Length == 0) continue;
                var p = line.Split('	');
                if (line[0] == '#')
                {
                    switch (p[0].Substring(1))
                    {
                        case "family": a.family = p[1]; break;
                        case "style": a.style = p[1]; break;
                        case "pointSize": a.pointSize = F(p[1]); break;
                        case "padding": a.padding = (int)F(p[1]); break;
                        case "gradientScale": a.gradientScale = F(p[1]); break;
                        case "atlasWidth": a.atlasWidth = (int)F(p[1]); break;
                        case "atlasHeight": a.atlasHeight = (int)F(p[1]); break;
                        case "ascent": a.ascent = F(p[1]); break;
                        case "descent": a.descent = F(p[1]); break;
                        case "lineHeight": a.lineHeight = F(p[1]); break;
                    }
                    continue;
                }
                gl.Add(new GlyphJson { index = int.Parse(p[0]), unicode = int.Parse(p[1]), x = int.Parse(p[2]), y = int.Parse(p[3]),
                    w = int.Parse(p[4]), h = int.Parse(p[5]), bx = F(p[6]), by = F(p[7]), adv = F(p[8]) });
            }
            a.glyphs = gl.ToArray();
            return a;
        }

        private static readonly BindingFlags NonPub = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;

        private static void SetField(object o, string name, object value)
        {
            var f = typeof(TMP_FontAsset).GetField(name, NonPub);
            if (f == null) { Plugin.Log.LogWarning("TMP field not found: " + name); return; }
            f.SetValue(o, value);
        }

        public static float BaselineShift = 0f; // fraction of point size, positive = raise
        public static TMP_FontAsset Load(string dir, string name, Material template, float scale)
        {
            string step = "start";
            try { return LoadInner(dir, name, template, scale, ref step); }
            catch (Exception e) { throw new Exception("ArabicFont.Load failed at step '" + step + "'", e); }
        }

        private static TMP_FontAsset LoadInner(string dir, string name, Material template, float scale, ref string step)
        {
            var jsonPath = Path.Combine(dir, name + ".tsv");
            step = "1";
            var atlasPath = Path.Combine(dir, name + ".atlas");
            step = "2";
            var info = ReadTsv(jsonPath);
            step = "3";

            var tex = new Texture2D(info.atlasWidth, info.atlasHeight, TextureFormat.Alpha8, false);
            step = "4";
            tex.name = name + " Atlas";
            step = "5";
            tex.filterMode = FilterMode.Bilinear;
            step = "6";
            tex.wrapMode = TextureWrapMode.Clamp;
            step = "7";
            tex.LoadRawTextureData(File.ReadAllBytes(atlasPath));
            step = "8";
            tex.Apply(false, true); // upload and free CPU copy
            UnityEngine.Object.DontDestroyOnLoad(tex);
            step = "9";

            var fa = ScriptableObject.CreateInstance<TMP_FontAsset>();
            step = "10";
            fa.name = name;
            step = "11";
            fa.hideFlags = HideFlags.DontUnloadUnusedAsset;
            step = "12";
            UnityEngine.Object.DontDestroyOnLoad(fa);
            step = "13";

            var fi = new FaceInfo
            {
                familyName = info.family,
                styleName = info.style,
                pointSize = (int)info.pointSize,
                scale = scale,
                lineHeight = info.lineHeight,
                ascentLine = info.ascent,
                capLine = info.ascent * 0.7f,
                meanLine = info.ascent * 0.45f,
                baseline = 0,
                descentLine = info.descent,
                underlineOffset = info.descent * 0.5f,
                underlineThickness = info.pointSize / 20f,
                strikethroughOffset = info.ascent * 0.3f,
                strikethroughThickness = info.pointSize / 20f,
                superscriptOffset = info.ascent * 0.5f,
                superscriptSize = 0.5f,
                subscriptOffset = info.descent * 0.5f,
                subscriptSize = 0.5f,
                tabWidth = info.pointSize / 3f,
            };
            step = "14";
            fa.faceInfo = fi;
            step = "15";

            SetField(fa, "m_Version", "1.1.0");
            step = "16";
            SetField(fa, "m_AtlasPopulationMode", AtlasPopulationMode.Static);
            step = "17";
            SetField(fa, "m_AtlasWidth", info.atlasWidth);
            step = "18";
            SetField(fa, "m_AtlasHeight", info.atlasHeight);
            step = "19";
            SetField(fa, "m_AtlasPadding", info.padding);
            step = "20";
            SetField(fa, "m_AtlasRenderMode", (GlyphRenderMode)4165); // SDFAA
            fa.atlasTextures = new[] { tex };
            step = "21";

            SetField(fa, "m_GlyphTable", new List<Glyph>());
            step = "22";
            SetField(fa, "m_CharacterTable", new List<TMP_Character>());
            step = "23";
            SetField(fa, "m_FontFeatureTable", new TMP_FontFeatureTable());
            step = "24";
            SetField(fa, "m_UsedGlyphRects", new List<GlyphRect>());
            step = "25";
            SetField(fa, "m_FreeGlyphRects", new List<GlyphRect>());
            step = "26";
            fa.fallbackFontAssetTable = new List<TMP_FontAsset>();
            step = "27";
            if (info.glyphs == null) throw new Exception("atlas json has no glyphs (JsonUtility)");
            foreach (var g in info.glyphs)
            {
                var glyph = new Glyph((uint)g.index,
                    new GlyphMetrics(g.w, g.h, g.bx, g.by + BaselineShift * info.pointSize, g.adv),
                    new GlyphRect(g.x, g.y, g.w, g.h), 1f, 0);
                fa.glyphTable.Add(glyph);
                fa.characterTable.Add(new TMP_Character((uint)g.unicode, fa, glyph));
            }

            var mat = new Material(template);
            step = "28";
            mat.name = name + " Material";
            step = "29";
            mat.SetTexture(ShaderUtilities.ID_MainTex, tex);
            step = "30";
            mat.SetFloat(ShaderUtilities.ID_TextureWidth, info.atlasWidth);
            step = "31";
            mat.SetFloat(ShaderUtilities.ID_TextureHeight, info.atlasHeight);
            step = "32";
            mat.SetFloat(ShaderUtilities.ID_GradientScale, info.gradientScale);
            step = "33";
            mat.SetFloat(ShaderUtilities.ID_WeightNormal, 0f);
            step = "34";
            mat.SetFloat(ShaderUtilities.ID_WeightBold, 0.75f);
            step = "35";
            UnityEngine.Object.DontDestroyOnLoad(mat);
            step = "36";
            fa.material = mat;
            step = "37";

            fa.ReadFontAssetDefinition();
            step = "38";
            Plugin.Log.LogInfo($"Arabic font '{name}' ready: {info.glyphs.Length} glyphs, atlas {info.atlasWidth}x{info.atlasHeight}");
            step = "39";
            return fa;
        }
    }
}
