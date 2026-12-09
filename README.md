# Spiritfarer Arabic Localization — تعريب لعبة Spiritfarer

An unofficial, fan-made Arabic translation of **Spiritfarer: Farewell Edition** for PC (Steam).
It adds **العربية** to the game's own language menu, with properly connected right-to-left Arabic text.

تعريب غير رسمي من المعجبين للعبة **Spiritfarer: Farewell Edition** على الحاسوب، يضيف **العربية** إلى قائمة اللغات داخل اللعبة.

<p align="center">
  <img src="screenshots/04_charon_multiline_bubble.jpg" width="49%">
  <img src="screenshots/05_pause_menu_controls.jpg" width="49%">
</p>

## ⬇️ Download / التحميل

**[Download the latest release](../../releases/latest)**: get the file `Spiritfarer-Arabic-Farewell-Edition-v1.0.zip`.

**[حمّل آخر إصدار من هنا](../../releases/latest)**: نزّل الملف `Spiritfarer-Arabic-Farewell-Edition-v1.0.zip`.

## Install in 3 steps

1. Close the game. Extract the zip anywhere.
2. Double-click **`Install (double-click).bat`**. It finds the game automatically.
3. Start the game: **Options → Language → العربية**.

To go back to English, pick English in the same menu. To remove the mod, double-click **`Uninstall (double-click).bat`**. Your saves are never touched.

## التثبيت في 3 خطوات

1. أغلق اللعبة، ثم فك ضغط الملف في أي مكان.
2. انقر نقرا مزدوجا على **`Install (double-click).bat`**، وسيعثر على اللعبة تلقائيا.
3. شغّل اللعبة ثم اختر: **الخيارات ← اللغة ← العربية**.

للعودة إلى الإنجليزية اخترها من القائمة نفسها. ولإزالة التعريب انقر نقرا مزدوجا على **`Uninstall (double-click).bat`**. لا يمس التعريب ملفات الحفظ أبدا.

> If Windows shows "Windows protected your PC", click **More info → Run anyway**. The scripts are plain text, so you can read them first.
> إذا ظهرت رسالة «Windows protected your PC» فاضغط **More info** ثم **Run anyway**.

## What's included
- The whole game text: 7,149 lines (100%) translated into Modern Standard Arabic, then reviewed. That covers dialogue, quests, items, menus and letters.
- Arabic shaping and right-to-left layout for the game's TextMeshPro text, with the Noto Naskh Arabic font.
- A safe installer and uninstaller. They add files only, back up anything they would replace, and keep a log.

Known limitations, such as screens that aren't mirrored and the parts not yet checked in-game, are listed in [release_src/docs/KNOWN_LIMITATIONS.md](release_src/docs/KNOWN_LIMITATIONS.md). Corrections are welcome: open an issue with a screenshot and the correct text.

## Compatibility
Tested on Windows with the Steam version, build 9986620 (Farewell Edition). Other stores (GOG, Game Pass), Mac and Steam Deck are untested.

## For contributors
| Path | What |
|---|---|
| `translation/reviewed/` | the Arabic text, by batch (`@@ key` followed by the Arabic). Edit here. |
| `glossary/` | style guide, names and canonical terms |
| `build/locale/ar/` | the merged game-ready locale |
| `src/SpiritfarerArabic/` | BepInEx 5 plugin: Arabic shaping, RTL layout, fallback font |
| `tools/` | Python pipeline: validate, merge, reports, font atlas, packaging |
| `release_src/` | installer scripts and docs shipped in the zip |
| `reports/` | coverage, validation and QA reports |

The English source text is not in this repository, because it belongs to the game. To rebuild:
1. Copy your own game's `Spiritfarer_Data/StreamingAssets/locale` into `original/locale`.
2. Extract BepInEx 5.4.23.6 into `downloads/bepinex/extracted`.
3. Run the commands in [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Credits & legal
Fan project, not affiliated with or endorsed by Thunder Lotus Games. Spiritfarer and its content are © Thunder Lotus Games, and you need your own copy of the game. The release contains no game files, only the Arabic translation, the plugin, the font and BepInEx.

Third-party licenses:
- Noto Naskh Arabic: SIL OFL 1.1
- BepInEx: LGPL-2.1
- HarmonyX and MonoMod: MIT

See [release_src/THIRD_PARTY_NOTICES.md](release_src/THIRD_PARTY_NOTICES.md). The code in this repository is MIT licensed ([LICENSE](LICENSE)).
