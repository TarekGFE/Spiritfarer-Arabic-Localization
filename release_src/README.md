# Spiritfarer: Farewell Edition — Arabic (العربية) v1.0

An unofficial, fan-made Arabic localization mod for **Spiritfarer: Farewell Edition** (PC, Steam).
It adds a native **العربية** entry to the game's own language menu. English and every original language stay available.

> Not affiliated with or endorsed by Thunder Lotus Games. You need your own legal copy of the game.

## What you get
- The full game text in Modern Standard Arabic: 7,149 translatable lines (100%), covering dialogue, quests, items, menus, letters and credits text.
- Correct Arabic rendering in the game's TextMeshPro text: connected letter forms, lam-alef ligatures, right-to-left lines and wrapping, and mixed Arabic/English with numbers.
- The Noto Naskh Arabic font, regular and bold, shipped as pre-rendered SDF atlases.
- Install and uninstall scripts that never overwrite a game file without backing it up first.

## Requirements
- Spiritfarer: Farewell Edition on Windows (Steam). Tested on build 9986620 (`35357_farewell`), Unity 2020.3.33f1.
- Windows PowerShell 5.1 (built into Windows 10/11).

## Install
1. Close the game.
2. Extract this zip anywhere.
3. Double-click **`Install (double-click).bat`**.
   It finds the game through Steam, including other Steam libraries. If it can't, it asks you to paste the folder that contains `Spiritfarer.exe`. Steam names that folder `Kami`, for example `D:\SteamLibrary\steamapps\common\Kami`.
   If Windows shows "Windows protected your PC", click **More info → Run anyway**.
4. Start the game. On the first launch with the mod, BepInEx takes a few extra seconds to set up.
5. Open **Options → Language**, choose **العربية** and apply.

## Switch between Arabic and English
Use the game's own language menu: **Options → Language**. Pick **English**, or any other language, to switch back, and **العربية** to return to Arabic. Saves are not affected.

## Uninstall
Close the game, then double-click **`Uninstall (double-click).bat`**. It:
- removes exactly the files listed in `SpiritfarerArabic_install.log`
- restores any file the installer backed up
- keeps BepInEx if you had it before installing this mod

If Arabic was selected, the game falls back to English on the next launch. Steam's **Verify integrity of game files** also restores a clean game. Your saves are never touched.

## Configuration (optional)
After the first launch, `BepInEx\config\local.spiritfarer.arabic.cfg` holds these settings:

| Setting | Default | Meaning |
|---|---|---|
| `ArabicGlyphScale` | 1.2 | Arabic letter size relative to the game's Latin font |
| `ArabicBaselineShift` | 0.06 | Raise (+) or lower (−) Arabic glyphs to line up with Latin text |
| `FlipLeftAlignmentForArabic` | true | Right-align Arabic in boxes the game aligns left |
| `LogProcessedStrings` | false | Debug logging |

## More information
- `docs/KNOWN_LIMITATIONS.md`: what is and isn't verified, and known issues.
- `docs/TROUBLESHOOTING.md`
- `reports/`: coverage and validation reports.
- `screenshots/`: in-game screenshots.
- `THIRD_PARTY_NOTICES.md` and `licenses/`: font and BepInEx licenses.

---

## بالعربية

تعريب غير رسمي من صنع المعجبين للعبة **Spiritfarer: Farewell Edition** على الحاسوب (Steam). يضيف خيار **العربية** إلى قائمة اللغات في اللعبة نفسها، مع بقاء الإنجليزية وسائر اللغات الأصلية متاحة.

**التثبيت:** أغلق اللعبة، ثم فك الضغط عن الملف، ثم انقر نقرا مزدوجا على `Install (double-click).bat`. بعد ذلك شغّل اللعبة وافتح: الخيارات ← اللغة، واختر **العربية**.

**التبديل بين العربية والإنجليزية:** من قائمة اللغة في خيارات اللعبة، في أي وقت. ولا يؤثر ذلك في ملفات الحفظ.

**إلغاء التثبيت:** انقر نقرا مزدوجا على `Uninstall (double-click).bat`. يحذف هذا الملف ملفات التعريب وحدها، ويعيد أي ملف أصلي احتفظ المثبّت بنسخة منه.
