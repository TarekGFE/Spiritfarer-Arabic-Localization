using System.Collections.Generic;
using System.IO;
using System.Text;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SpiritfarerArabic
{
    /// <summary>
    /// Developer QA aid (off by default, [Debug] QAOverlay = true): F8 shows the next sample from qa_samples.txt
    /// in a TextMeshPro box using the game's own font and the same text pipeline as the game; F7 hides it.
    /// Lets long descriptions, letters, numbers and input tokens be checked without reaching them in play.
    /// </summary>
    internal class QaOverlay : MonoBehaviour
    {
        private readonly List<KeyValuePair<string, string>> _samples = new List<KeyValuePair<string, string>>();
        private int _index = -1;
        private GameObject _root;
        private TextMeshProUGUI _body, _label;

        internal void Load(string path)
        {
            if (!File.Exists(path)) { Plugin.Log.LogWarning("QA overlay: no " + path); return; }
            string key = null; var sb = new StringBuilder();
            foreach (var raw in File.ReadAllLines(path, Encoding.UTF8))
            {
                if (raw.StartsWith("@@ "))
                {
                    if (key != null) _samples.Add(new KeyValuePair<string, string>(key, sb.ToString().TrimEnd('\n')));
                    key = raw.Substring(3); sb.Length = 0;
                }
                else if (key != null) sb.Append(raw).Append('\n');
            }
            if (key != null) _samples.Add(new KeyValuePair<string, string>(key, sb.ToString().TrimEnd('\n')));
            Plugin.Log.LogInfo("QA overlay: " + _samples.Count + " samples (F8 next, F7 hide)");
        }

        private void Update()
        {
            if (Input.GetKeyDown(KeyCode.F7) && _root != null) _root.SetActive(false);
            if (!Input.GetKeyDown(KeyCode.F8) || _samples.Count == 0) return;
            if (_root == null) Build();
            if (_root == null) return;
            _root.SetActive(true);
            _index = (_index + 1) % _samples.Count;
            _label.text = (_index + 1) + "/" + _samples.Count + "  " + _samples[_index].Key;
            _body.text = _samples[_index].Value;
        }

        private TMP_FontAsset GameFont()
        {
            foreach (var t in Resources.FindObjectsOfTypeAll<TextMeshProUGUI>())
                if (t.font != null && t.font.name.IndexOf("Arabic") < 0 && t.font.fallbackFontAssetTable != null && t.font.fallbackFontAssetTable.Count > 0)
                    return t.font;
            return TMP_Settings.defaultFontAsset;
        }

        private void Build()
        {
            var font = GameFont();
            if (font == null) { Plugin.Log.LogWarning("QA overlay: no TMP font found yet"); return; }
            _root = new GameObject("ArabicQaOverlay");
            DontDestroyOnLoad(_root);
            var canvas = _root.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 32000;
            var scaler = _root.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1920, 1080);

            var panel = new GameObject("Panel");
            panel.transform.SetParent(_root.transform, false);
            var img = panel.AddComponent<Image>();
            img.color = new Color(0.05f, 0.08f, 0.12f, 0.88f);
            var pr = panel.GetComponent<RectTransform>();
            pr.anchorMin = pr.anchorMax = new Vector2(0.5f, 0.5f);
            pr.sizeDelta = new Vector2(1100, 760);

            _label = MakeText(panel.transform, font, 22, new Vector2(0, 350), new Vector2(1040, 40), TextAlignmentOptions.Left);
            _label.color = new Color(0.6f, 0.8f, 1f);
            _body = MakeText(panel.transform, font, 34, new Vector2(0, -20), new Vector2(1040, 680), TextAlignmentOptions.TopLeft);
            _body.color = new Color(1f, 0.96f, 0.85f);
        }

        private static TextMeshProUGUI MakeText(Transform parent, TMP_FontAsset font, float size, Vector2 pos, Vector2 box, TextAlignmentOptions align)
        {
            var go = new GameObject("Text");
            go.transform.SetParent(parent, false);
            var t = go.AddComponent<TextMeshProUGUI>();
            t.font = font;
            t.fontSize = size;
            t.enableWordWrapping = true;
            t.richText = true;
            t.alignment = align;
            var r = t.rectTransform;
            r.anchoredPosition = pos;
            r.sizeDelta = box;
            return t;
        }
    }
}
