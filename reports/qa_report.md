# QA report — Spiritfarer Arabic v1.0 (2026-12-10)

Tested on Spiritfarer: Farewell Edition, Steam build 9986620 (`35357_farewell`), Unity 2020.3.33f1, Windows 11, 1920x1080.
Testing used a fresh test game in save slot 1. All three save slots were empty before testing, so no personal save was used or changed.

## 1. Automated checks (whole game text)
| Check | Scope | Result |
|---|---|---|
| Per-batch validator (`tools/validate_batch.py`): line counts, engine commands, `$INPUT` tokens, rich-text tags, placeholders, `((emphasis))`, `+=…=+` and `-=…=-` markers, digits, diacritics, leftover English | 42 batches / 7,149 entries, run on both the first-pass and the reviewed translations | 0 errors. Number "warnings" are numbers spelled out as words, checked and fine. |
| Final locale vs original (`tools/make_reports.py`): file set, key order, id/version/status headers, Arabic present, token checks | 159 files / 7,261 keys | 0 errors |
| Shaper unit tests (`tests/ShaperTest`): letter forms, lam-alef, non-joiners, RTL runs, numbers, tags, idempotence | 17 cases | all pass |
| Install / upgrade / uninstall scripts | sandbox folders: clean install, reinstall over an older version, install over an existing BepInEx | all pass; uninstall leaves a clean folder or restores the pre-existing BepInEx and `winhttp.dll` |
| Install on the real game folder (upgrade from the dev deploy) | real Steam install | pass; game launches, plugin and both fonts load, no errors in `BepInEx/LogOutput.log` |

## 2. Linguistic review
Every batch got a second editorial pass against the English source, the glossary and the canonical-term decisions.
The pass changed 699 entries. Its focus areas:
- meaning errors
- feminine address to Stella
- canonical terminology
- naturalness and calques
- spelling and hamza
- character voice

Cross-batch term clashes the reviewers found were resolved project-wide (`glossary/canonical_terms.md`). Per-batch notes are in `reports/review_results.json` (in the workspace).
This is a review by AI editors; no native-speaker human proofreading has been done yet (see Known limitations).

## 3. Manual in-game visual testing (screenshots in `screenshots/`)
These screens were actually seen in the running game:

| # | Screen | Checked | Result |
|---|---|---|---|
| 01 | Options → Language | العربية listed natively, selectable, applied | OK |
| 02 | Game settings | menu labels, alignment | OK |
| 03 | Main menu | shaping, mixed Arabic + "Thunder Lotus!" bidi | OK |
| 04 | Charon intro, dialogue bubbles | multi-line wrap order, feminine address, typewriter reveal | OK |
| 05 | Pause menu + controls overlay | key-glyph prompts beside Arabic labels, many labels | OK |
| 06 | Captain's log tabs | tab labels, bold title font | OK (layout keeps the game's left-to-right tab order) |
| 11 | Save-slot screen | bold title, labels, time values | OK; labels sit close to their values |
| 12 | Switch to English and back | English renders untouched; switching back to Arabic works live, without a restart | OK |

QA overlay (07–10): a developer overlay in the plugin (`QAOverlay`, off by default) renders real locale entries with the game's own font and text engine. Through it these were checked:
- the longest paragraphs and wrapping
- a multi-paragraph letter
- numbers and percentages inside Arabic sentences
- italic `<i>` rich text
- placeholders such as `[destination]`

All rendered correctly. These samples were rendered in a test box, not in their native screens.

## 4. Not visually verified
Seen only through the automated checks, not on screen in their real context:
- inventory and item descriptions panel
- the map and its tooltips
- quest log with active quests
- cooking and crafting menus
- shop UI
- letters opened from the mailbox
- spirit farewell scenes and the Everdoor sequences
- end credits
- the Farewell Edition additions (Jackie, Beverly, Lily and their content)
- local co-op UI
- mobile-only strings, which never show on PC

Reaching these needs hours of gameplay progression in a test save. They use the same TextMeshPro path that was verified, so they are expected to work. Overflow in fixed-size boxes is the main residual risk.
