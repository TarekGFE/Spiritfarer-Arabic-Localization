# Spiritfarer Arabic localization — working notes

Workspace for an Arabic (`ar`) localization mod of Spiritfarer: Farewell Edition. The game is in `C:\Program Files (x86)\Steam\steamapps\common\Kami`; Steam names the folder Kami.
Read `PROJECT_STATUS.md` first for current state and resume steps.

## Layout
- `original/`: pristine backups of the game's `locale/` and the DLLs that were inspected. Never edit these.
- `backups/`: save-game backup.
- `extracted/source.json`: every English entry. `extracted/decomp*` holds the decompiled game code (reference only).
- `glossary/`: style guide, canonical terms and the auto-extracted names table.
- `translation/`:
  - `batches/`: English source batches
  - `completed/`: first-pass translations
  - `reviewed/`: editorial pass, which wins in the merge
  - `manifest.json`: per-entry status
  - `TRANSLATOR_BRIEF.md` / `REVIEWER_BRIEF.md`: agent instructions
- `tools/`:
  - `sfloc.py`: locale file parser
  - `make_batches.py`
  - `validate_batch.py`
  - `merge.py`: builds `build/locale/ar` and the manifest
  - `make_reports.py`
  - `build_font_atlas.py` / `atlas_json_to_tsv.py`: SDF atlas
  - `stage_payload.sh`: builds `build/payload`
  - `make_release.py`: builds the zip
- `src/SpiritfarerArabic/`: BepInEx 5 plugin (net46), which does Arabic shaping, RTL and the fallback font.
- `tests/ShaperTest/`: shaper unit tests. Run with `dotnet run -- <path to arabic_forms.txt>`.
- `release_src/`: install scripts and docs that go into the zip. `release/` holds the zip.

## Rules
- Locale format: `key: <name> <id> v<version> <Status>`, then the text, then a blank line. Keep headers identical to en-us.
- Dialogue: each line is one bubble. The leading `[..]{..}(..)` on a line are engine commands. Preserve `$TOKENS`, `<tags>`, `((emphasis))`, `+=..=+` and `-=..=-`.
- Arabic style: MSA, feminine address for Stella, no diacritics, Western digits. See `glossary/`.
- Python: run with `PYTHONIOENCODING=utf-8`. The tools venv is `tools/.venv`.
- Do not touch the user's personal saves. Test in a separate slot only.
- Public repo: never commit game files, decompiled code, English source text or saves (see .gitignore).
