using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SpiritfarerArabic
{
    /// <summary>
    /// Runtime Arabic support for Spiritfarer:
    ///  * shapes Arabic text and lays it out right-to-left in TextMeshPro (TMP has no Arabic shaping of its own),
    ///  * adds an Arabic SDF font (Noto Naskh Arabic) as a fallback to every game font.
    /// All translated text itself lives in the game's own locale folder (StreamingAssets/locale/ar).
    /// The plugin only touches strings that contain Arabic letters, so other languages are unaffected.
    /// </summary>
    [BepInPlugin(Guid, "Spiritfarer Arabic", Version)]
    public class Plugin : BaseUnityPlugin
    {
        public const string Guid = "local.spiritfarer.arabic";
        public const string Version = "1.0.1";

        internal static ManualLogSource Log;
        internal static ConfigEntry<bool> FlipAlignment;
        internal static ConfigEntry<float> FontScale;
        internal static ConfigEntry<bool> DebugLog;

        private static TMP_FontAsset _regular, _bold;
        private static int _fontErrors;
        private static readonly HashSet<int> _patchedFonts = new HashSet<int>();

        private void Awake()
        {
            Log = Logger;
            FlipAlignment = Config.Bind("Layout", "FlipLeftAlignmentForArabic", true,
                "Right-align Arabic text in text boxes that the game aligns to the left.");
            FontScale = Config.Bind("Font", "ArabicGlyphScale", 1.2f,
                "Relative size of Arabic glyphs compared to the game's Latin font (1.0 = same em size).");
            ArabicFont.BaselineShift = Config.Bind("Font", "ArabicBaselineShift", 0.06f,
                "Raise (+) or lower (-) Arabic glyphs, as a fraction of the font size, to line up with the game's Latin font.").Value;
            DebugLog = Config.Bind("Debug", "LogProcessedStrings", false, "Log every string converted for RTL display.");
            var qa = Config.Bind("Debug", "QAOverlay", false, "Developer QA: F8 shows samples from qa_samples.txt in an overlay, F7 hides it.");

            var dir = Path.GetDirectoryName(Info.Location);
            if (qa.Value) gameObject.AddComponent<QaOverlay>().Load(Path.Combine(dir, "qa_samples.txt"));
            var forms = Path.Combine(dir, "arabic_forms.txt");
            if (!File.Exists(forms)) { Log.LogError("arabic_forms.txt missing next to plugin; Arabic shaping disabled."); return; }
            ArabicText.LoadForms(forms);

            var harmony = new Harmony(Guid);
            harmony.PatchAll(typeof(TextPatches));
            try { harmony.PatchAll(typeof(PromptPatches)); }
            catch (Exception e) { Log.LogWarning("Button prompt patches not applied: " + e.Message); }
            StartCoroutine(FontLoop(dir));
            Log.LogInfo("Spiritfarer Arabic " + Version + " loaded.");
        }

        // Attach the Arabic font as a fallback to every TMP font asset the game loads (fonts can arrive with new scenes).
        private IEnumerator FontLoop(string dir)
        {
            var wait = new WaitForSecondsRealtime(1.5f);
            while (true)
            {
                try { EnsureFonts(dir); }
                catch (Exception e) { Log.LogError("Font setup failed: " + e); if (++_fontErrors > 3) yield break; }
                yield return wait;
            }
        }

        private static void EnsureFonts(string dir)
        {
            var all = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
            if (_regular == null)
            {
                Material template = null;
                foreach (var f in all)
                    if (f != null && f.material != null && f.material.HasProperty(ShaderUtilities.ID_GradientScale)) { template = f.material; break; }
                if (template == null) return; // game fonts not loaded yet
                _regular = ArabicFont.Load(dir, "NotoNaskhArabic-Regular", template, FontScale.Value);
                _bold = ArabicFont.Load(dir, "NotoNaskhArabic-Bold", template, FontScale.Value);
                if (TMP_Settings.fallbackFontAssets != null && !TMP_Settings.fallbackFontAssets.Contains(_regular))
                    TMP_Settings.fallbackFontAssets.Add(_regular);
            }
            foreach (var f in all)
            {
                if (f == null || f == _regular || f == _bold) continue;
                int id = f.GetInstanceID();
                if (_patchedFonts.Contains(id)) continue;
                if (f.fallbackFontAssetTable == null) f.fallbackFontAssetTable = new List<TMP_FontAsset>();
                var ours = IsTitleFont(f) ? _bold : _regular;
                if (!f.fallbackFontAssetTable.Contains(ours)) f.fallbackFontAssetTable.Insert(0, ours);
                _patchedFonts.Add(id);
                if (DebugLog.Value) Log.LogInfo($"Arabic fallback added to font '{f.name}' ({ours.name})");
            }
        }

        private static bool IsTitleFont(TMP_FontAsset f)
        {
            var n = f.name.ToLowerInvariant();
            return n.Contains("title") || n.Contains("bold") || n.Contains("header");
        }
    }

    [HarmonyPatch]
    internal static class TextPatches
    {
        // instances whose RTL/alignment we changed, with their original alignment
        private static readonly Dictionary<int, TextAlignmentOptions> _rtl = new Dictionary<int, TextAlignmentOptions>();

        internal static string Convert(TMP_Text t, string value)
        {
            if (t == null || value == null) return value;
            try
            {
                bool baseArabic = ArabicText.ContainsBaseArabic(value);
                bool shaped = !baseArabic && ArabicText.ContainsShapedArabic(value);
                int id = t.GetInstanceID();
                if (baseArabic || shaped)
                {
                    if (baseArabic)
                    {
                        var before = value;
                        value = ArabicText.Process(value, t.richText);
                        if (Plugin.DebugLog.Value) Plugin.Log.LogInfo($"RTL [{t.name}] {before.Replace('\n', '|')}");
                    }
                    if (!_rtl.ContainsKey(id)) _rtl[id] = t.alignment;
                    if (!t.isRightToLeftText) t.isRightToLeftText = true;
                    if (Plugin.FlipAlignment.Value)
                    {
                        var flipped = FlipLeft(_rtl[id]);
                        if (t.alignment != flipped) t.alignment = flipped;
                    }
                }
                else if (_rtl.TryGetValue(id, out var original))
                {
                    t.isRightToLeftText = false;
                    t.alignment = original;
                    _rtl.Remove(id);
                }
            }
            catch (Exception e) { Plugin.Log.LogError("Arabic conversion failed: " + e); }
            PromptPatches.OnTextChanged(t, value);
            return value;
        }

        private static TextAlignmentOptions FlipLeft(TextAlignmentOptions a)
        {
            switch (a)
            {
                case TextAlignmentOptions.TopLeft: return TextAlignmentOptions.TopRight;
                case TextAlignmentOptions.Left: return TextAlignmentOptions.Right;
                case TextAlignmentOptions.BottomLeft: return TextAlignmentOptions.BottomRight;
                case TextAlignmentOptions.BaselineLeft: return TextAlignmentOptions.BaselineRight;
                case TextAlignmentOptions.MidlineLeft: return TextAlignmentOptions.MidlineRight;
                case TextAlignmentOptions.CaplineLeft: return TextAlignmentOptions.CaplineRight;
                default: return a;
            }
        }

        [HarmonyPatch(typeof(TMP_Text), nameof(TMP_Text.text), MethodType.Setter)]
        [HarmonyPrefix]
        private static void TextSetter(TMP_Text __instance, ref string value) => value = Convert(__instance, value);

        [HarmonyPatch(typeof(TMP_Text), nameof(TMP_Text.SetText), new[] { typeof(string), typeof(bool) })]
        [HarmonyPrefix]
        private static void SetText2(TMP_Text __instance, ref string sourceText) => sourceText = Convert(__instance, sourceText);

        // text assigned in prefabs/scenes (never goes through the setter) is converted when the component wakes up
        [HarmonyPatch(typeof(TextMeshProUGUI), "Awake")]
        [HarmonyPostfix]
        private static void UguiAwake(TextMeshProUGUI __instance) => FixSerialized(__instance);

        [HarmonyPatch(typeof(TextMeshPro), "Awake")]
        [HarmonyPostfix]
        private static void WorldAwake(TextMeshPro __instance) => FixSerialized(__instance);

        private static void FixSerialized(TMP_Text t)
        {
            var s = t.text;
            if (ArabicText.ContainsBaseArabic(s)) t.text = s; // goes through the setter patch
        }
    }
}
