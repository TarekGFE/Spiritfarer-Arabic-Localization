# Project status — Spiritfarer Arabic (updated 2026-12-10)

## State: v1.0 published
Repo: https://github.com/TarekGFE/Spiritfarer-Arabic-Localization (release v1.0 has the zip).
- Translation: 7,149 of 7,149 translatable entries (100%). All are validated and have been through the editorial review pass. The other 112 keys are empty in English and stay empty.
- Rendering: BepInEx plugin, with shaping, RTL and the Noto Naskh Arabic SDF fallback font. Verified in-game.
- Native language option: `StreamingAssets/locale/ar` shows as العربية in Options → Language.
- Installed on this PC through the release installer. The log is at `<game>\SpiritfarerArabic_install.log`.
- Release: `release/Spiritfarer-Arabic-Farewell-Edition-v1.0.zip`.
- Reports: `reports/coverage_report.md`, `reports/validation_report.md`, `reports/qa_report.md`. Screenshots are in `screenshots/`.

## Open items / next steps
1. Visual QA of late-game screens, which needs gameplay progression: inventory, map, cooking, shops, farewells, credits, and the Farewell Edition content. Use save slot 1 (the test save) only.
2. Native-speaker proofreading. Edit `translation/reviewed/bXXX.txt`, then rebuild (below).
3. Fixes from either pass, for example text overflow in fixed boxes. Edit the translation or tune the plugin config.

## Rebuild after editing translations
```
PYTHONIOENCODING=utf-8 DONE_DIR=translation/reviewed python tools/validate_batch.py all
PYTHONIOENCODING=utf-8 python tools/merge.py
PYTHONIOENCODING=utf-8 python tools/make_reports.py
bash tools/stage_payload.sh
python tools/make_release.py
```
Then close the game and run `release_src\Install-SpiritfarerArabic.ps1` from a copy of the zip contents, or copy `build/payload` into the game folder.

## Rebuild the plugin
`cd src/SpiritfarerArabic && dotnet build -c Release`. The output goes to `bin/Release/SpiritfarerArabic.dll`; then stage it as above.
Developer QA overlay: set `QAOverlay = true` in the plugin config, copy `build/qa_samples.txt` (`python tools/make_qa_samples.py`) into the plugin folder, then press F8 in-game to show the next sample and F7 to hide it.

## Things to know
- The Steam folder is named `Kami`.
- The game keeps playing while unfocused. Click the taskbar button to give it keyboard focus. Arrows move, Enter selects, `r` applies settings, `e` advances dialogue, Esc goes back. The language selector drops key presses sent too quickly, so press one key at a time.
- Never commit game files, decompiled code, the English source text or saves (see `.gitignore`).
- To rebuild from a fresh clone: copy your game's `Spiritfarer_Data/StreamingAssets/locale` to `original/locale` (and `python tools/make_batches.py` if you need the English batches), extract BepInEx 5.4.23.6 into `downloads/bepinex/extracted`, and `pip install fonttools uharfbuzz freetype-py numpy scipy pillow` into `tools/.venv` for the font tools.
