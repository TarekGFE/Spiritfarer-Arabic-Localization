using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace SpiritfarerArabic
{
    /// <summary>
    /// Converts logical-order Arabic text into the form TextMeshPro needs when
    /// <c>isRightToLeftText</c> is enabled:
    ///  1. Arabic letters are replaced by their contextual presentation forms (shaping, lam-alef ligatures).
    ///  2. Left-to-right runs (Latin words, numbers) are reversed in place, because TMP's RTL mode
    ///     lays out every character from right to left in logical order.
    ///  3. Mirrored punctuation in right-to-left context is swapped.
    /// Rich-text tags (&lt;...&gt;) are kept untouched and in place.
    /// The output contains no base Arabic letters, so running it twice is a no-op (no double shaping).
    /// </summary>
    public static class ArabicText
    {
        private struct Forms { public char Iso, Fin, Ini, Med; }

        private static readonly Dictionary<char, Forms> _forms = new Dictionary<char, Forms>();
        private static readonly Dictionary<char, Forms> _lamAlef = new Dictionary<char, Forms>(); // key: alef variant

        public static bool Loaded => _forms.Count > 0;

        public static void LoadForms(string path)
        {
            foreach (var raw in File.ReadAllLines(path))
            {
                if (raw.Length == 0 || raw[0] == '#') continue;
                var p = raw.Split('\t');
                if (p.Length < 5) continue;
                var f = new Forms { Iso = Hex(p[1]), Fin = Hex(p[2]), Ini = Hex(p[3]), Med = Hex(p[4]) };
                var parts = p[0].Split('+');
                if (parts.Length == 1) _forms[Hex(parts[0])] = f;
                else if (parts.Length == 2 && Hex(parts[0]) == 'ل') _lamAlef[Hex(parts[1])] = f;
            }
        }

        private static char Hex(string s) => s == "-" ? '\0' : (char)Convert.ToInt32(s, 16);

        // ---------------------------------------------------------------- classification
        public static bool IsBaseArabic(char c) => c >= '؀' && c <= 'ۿ';
        public static bool IsPresentation(char c) => (c >= 'ﭐ' && c <= '﷿') || (c >= 'ﹰ' && c <= '﻿');
        private static bool IsMark(char c) => (c >= 'ً' && c <= 'ٟ') || c == 'ٰ' || c == 'ـ';
        private static bool IsRtl(char c) => IsBaseArabic(c) || IsPresentation(c) || (c >= '֐' && c <= '׿');
        private static bool IsLtrStrong(char c) => char.IsLetter(c) && !IsRtl(c);
        private static bool IsDigit(char c) => c >= '0' && c <= '9';

        public static bool ContainsBaseArabic(string s)
        {
            if (s == null) return false;
            for (int i = 0; i < s.Length; i++) if (_forms.ContainsKey(s[i])) return true; // unshaped letters only
            return false;
        }

        public static bool ContainsShapedArabic(string s)
        {
            if (s == null) return false;
            for (int i = 0; i < s.Length; i++) if (IsPresentation(s[i])) return true;
            return false;
        }

        // ---------------------------------------------------------------- tokenizing
        private struct Tok { public string Tag; public char Ch; public bool IsTag => Tag != null; }

        private static List<Tok> Tokenize(string s, bool richText)
        {
            var toks = new List<Tok>(s.Length);
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (richText && c == '<')
                {
                    int end = s.IndexOf('>', i + 1);
                    // a tag: no whitespace right after '<', closes on the same line, reasonably short
                    if (end > i + 1 && end - i < 128 && s.IndexOf('\n', i, end - i) < 0 && !char.IsWhiteSpace(s[i + 1]))
                    {
                        toks.Add(new Tok { Tag = s.Substring(i, end - i + 1) });
                        i = end;
                        continue;
                    }
                }
                toks.Add(new Tok { Ch = c });
            }
            return toks;
        }

        // ---------------------------------------------------------------- shaping
        private static bool CanJoinBack(char c) => _forms.TryGetValue(c, out var f) && f.Fin != '\0';
        private static bool CanJoinForward(char c) => _forms.TryGetValue(c, out var f) && f.Ini != '\0' && f.Med != '\0';

        private static void Shape(List<Tok> toks)
        {
            // drop diacritics / tatweel / ZWJ (TMP cannot position marks; text is written without them)
            toks.RemoveAll(t => !t.IsTag && (IsMark(t.Ch) || t.Ch == '‍'));
            int n = toks.Count;
            var result = new List<Tok>(n);
            for (int i = 0; i < n; i++)
            {
                var t = toks[i];
                if (t.IsTag || !_forms.ContainsKey(t.Ch)) { result.Add(t); continue; }
                char cur = t.Ch;
                char prev = PrevLetter(toks, i);
                int nextIdx = NextLetterIndex(toks, i);
                char next = nextIdx >= 0 ? toks[nextIdx].Ch : '\0';
                bool joinPrev = prev != '\0' && CanJoinForward(prev) && CanJoinBack(cur);

                // lam + alef ligature
                if (cur == 'ل' && nextIdx == i + 1 && _lamAlef.TryGetValue(next, out var la))
                {
                    char lig = joinPrev && la.Fin != '\0' ? la.Fin : la.Iso;
                    result.Add(new Tok { Ch = lig });
                    i = nextIdx; // consume alef
                    continue;
                }
                bool joinNext = next != '\0' && CanJoinForward(cur) && CanJoinBack(next);
                var f = _forms[cur];
                char outc;
                if (joinPrev && joinNext) outc = f.Med;
                else if (joinPrev) outc = f.Fin;
                else if (joinNext) outc = f.Ini;
                else outc = f.Iso;
                result.Add(new Tok { Ch = outc == '\0' ? cur : outc });
            }
            toks.Clear();
            toks.AddRange(result);
        }

        // neighbours skip rich-text tags; anything else (space, punctuation, ZWNJ) breaks joining
        private static char PrevLetter(List<Tok> toks, int i)
        {
            for (int j = i - 1; j >= 0; j--)
            {
                if (toks[j].IsTag) continue;
                return _forms.ContainsKey(toks[j].Ch) ? toks[j].Ch : '\0';
            }
            return '\0';
        }

        private static int NextLetterIndex(List<Tok> toks, int i)
        {
            for (int j = i + 1; j < toks.Count; j++)
            {
                if (toks[j].IsTag) continue;
                return _forms.ContainsKey(toks[j].Ch) ? j : -1;
            }
            return -1;
        }

        // ---------------------------------------------------------------- bidi (simplified UBA for RTL paragraphs)
        private static readonly Dictionary<char, char> Mirror = new Dictionary<char, char>
        {
            {'(', ')'}, {')', '('}, {'[', ']'}, {']', '['}, {'{', '}'}, {'}', '{'},
            {'<', '>'}, {'>', '<'}, {'«', '»'}, {'»', '«'},
        };

        private static bool IsNumberPart(char c) => IsDigit(c);
        private static bool IsNumberSeparator(char c) => c == '.' || c == ',' || c == ':' || c == '/' || c == '%' || c == '٪' || c == '+' || c == '-' || c == '٫' || c == '٬';

        /// <summary>Reverse LTR runs in one line (tokens between line breaks).</summary>
        private static void ReorderLine(List<Tok> toks, int start, int end, bool lineHasRtl)
        {
            if (!lineHasRtl)
            {
                ReverseChars(toks, start, end - 1);
                return;
            }
            int i = start;
            while (i < end)
            {
                var t = toks[i];
                if (t.IsTag || !(IsLtrStrong(t.Ch) || IsDigit(t.Ch))) { if (!t.IsTag && Mirror.TryGetValue(t.Ch, out var m)) toks[i] = new Tok { Ch = m }; i++; continue; }
                // start of an LTR/number run: extend while no RTL char appears; run must end on LTR/digit
                int lastStrong = i;
                bool hasLetter = IsLtrStrong(t.Ch);
                int j = i + 1;
                for (; j < end; j++)
                {
                    var u = toks[j];
                    if (u.IsTag) continue;
                    if (IsRtl(u.Ch)) break;
                    if (u.Ch == '\n') break;
                    if (IsLtrStrong(u.Ch)) { hasLetter = true; lastStrong = j; }
                    else if (IsDigit(u.Ch)) lastStrong = j;
                    else if (!hasLetter && !(IsNumberSeparator(u.Ch) || u.Ch == ' ')) break; // numbers only absorb separators/spaces
                }
                int runEnd = lastStrong;
                // a percent sign / closing unit directly after a number belongs to it
                if (runEnd + 1 < end && !toks[runEnd + 1].IsTag && (toks[runEnd + 1].Ch == '%' || toks[runEnd + 1].Ch == '٪')) runEnd++;
                ReverseChars(toks, i, runEnd);
                i = runEnd + 1;
            }
        }

        // reverse only the character tokens in [a,b], tags keep their slots
        private static void ReverseChars(List<Tok> toks, int a, int b)
        {
            while (a < b)
            {
                while (a < b && toks[a].IsTag) a++;
                while (a < b && toks[b].IsTag) b--;
                if (a >= b) break;
                var tmp = toks[a]; toks[a] = toks[b]; toks[b] = tmp;
                a++; b--;
            }
        }

        public static string Process(string input, bool richText = true)
        {
            if (string.IsNullOrEmpty(input) || !Loaded) return input;
            var toks = Tokenize(input, richText);
            Shape(toks);
            // per line
            int start = 0;
            for (int i = 0; i <= toks.Count; i++)
            {
                if (i == toks.Count || (!toks[i].IsTag && toks[i].Ch == '\n'))
                {
                    bool hasRtl = false;
                    for (int k = start; k < i; k++) if (!toks[k].IsTag && IsRtl(toks[k].Ch)) { hasRtl = true; break; }
                    ReorderLine(toks, start, i, hasRtl);
                    start = i + 1;
                }
            }
            var sb = new StringBuilder(input.Length + 8);
            foreach (var t in toks) { if (t.IsTag) sb.Append(t.Tag); else sb.Append(t.Ch); }
            return sb.ToString();
        }
    }
}
