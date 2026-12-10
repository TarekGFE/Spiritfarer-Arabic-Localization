using System.Collections.Generic;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SpiritfarerArabic
{
    /// <summary>
    /// Button prompts (InputPromptUI: an icon Image + a TMP label in a horizontal layout row).
    ///  * When the label is Arabic, the row is reversed so the button icon sits to the right of the word (RTL reading order).
    ///  * When the game finds no glyph for a button (Image.sprite == null), Unity draws a plain white square;
    ///    the empty icon is hidden instead.
    /// </summary>
    internal static class PromptPatches
    {
        private static readonly HashSet<int> _hiddenIcons = new HashSet<int>();
        private static readonly Dictionary<int, InputPromptUI> _promptOf = new Dictionary<int, InputPromptUI>();

        [HarmonyPatch(typeof(InputPromptUI), "UpdateText")]
        [HarmonyPostfix]
        private static void AfterUpdateText(InputPromptUI __instance) => Fix(__instance);

        [HarmonyPatch(typeof(InputPromptUI), "ControllerFocusedCallback")]
        [HarmonyPostfix]
        private static void AfterFocused(InputPromptUI __instance) => Fix(__instance);

        [HarmonyPatch(typeof(InputPromptUI), "PromptSettingsChangedCallback")]
        [HarmonyPostfix]
        private static void AfterSettings(InputPromptUI __instance) => Fix(__instance);

        [HarmonyPatch(typeof(InputPromptUI), nameof(InputPromptUI.SetPrompt), new[] { typeof(PlayerController), typeof(InputType), typeof(string) })]
        [HarmonyPostfix]
        private static void AfterSetPrompt(InputPromptUI __instance) => Fix(__instance);

        /// <summary>Called by the text patch whenever a label's text changes, so labels localized later are handled too.</summary>
        internal static void OnTextChanged(TMP_Text t, string newText)
        {
            if (!(t is TextMeshProUGUI)) return;
            int id = t.GetInstanceID();
            if (!_promptOf.TryGetValue(id, out var prompt))
            {
                prompt = t.GetComponentInParent<InputPromptUI>();
                _promptOf[id] = prompt;
            }
            if (prompt != null && prompt.text == t) Fix(prompt, newText);
        }

        internal static void Fix(InputPromptUI p, string labelText = null)
        {
            if (p == null) return;
            try
            {
                var icon = p.buttonIcon;
                if (icon != null)
                {
                    int id = icon.GetInstanceID();
                    if (icon.sprite == null)
                    {
                        if (icon.enabled) { icon.enabled = false; _hiddenIcons.Add(id); }
                    }
                    else if (_hiddenIcons.Remove(id))
                    {
                        icon.enabled = true;
                    }
                }
                if (icon == null || p.text == null) return;
                bool arabic = ArabicText.ContainsShapedArabic(labelText ?? p.text.text ?? "");
                // the layout row that holds both the icon and the label
                for (var tr = icon.transform.parent; tr != null; tr = tr.parent)
                {
                    var row = tr.GetComponent<HorizontalLayoutGroup>();
                    if (row == null) continue;
                    if (!p.text.transform.IsChildOf(tr)) continue;
                    if (row.reverseArrangement != arabic)
                    {
                        row.reverseArrangement = arabic;
                        LayoutRebuilder.MarkLayoutForRebuild(tr as RectTransform);
                    }
                    break;
                }
            }
            catch (System.Exception e)
            {
                if (Plugin.DebugLog.Value) Plugin.Log.LogWarning("prompt fix: " + e.Message);
            }
        }
    }
}
