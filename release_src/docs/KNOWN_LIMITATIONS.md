# Known limitations — v1.0

## Verification
- The game text is 100% translated and passes every automated check. Only part of the game was viewed in-game: the menus, settings, language switch, the intro dialogue, the pause and controls screen, and the captain's log. The rest of the screens were not.
  - Inventory, map, cooking and crafting, shops, late-game dialogue, the farewell scenes, the end credits and the Farewell Edition content were checked by automated validation only.
  - See `reports/qa_report.md` for details.
- The translation was produced and reviewed by AI translators and editors, guided by a shared glossary and style guide. A native Arabic proofreading pass by a human has not been done yet. Expect occasional awkward phrasing.

## Layout
- Screen layouts are not mirrored. Menus, tabs and panels keep the game's left-to-right arrangement. Only the text itself runs right to left. Text the game aligns left is right-aligned instead (config `FlipLeftAlignmentForArabic`).
- Arabic is often longer than English. Some fixed-size boxes may wrap to an extra line, or the game's auto-size may shrink the text.
- In some two-column rows, such as the save-slot headers, right-aligned Arabic labels sit close to their values.
- Arabic letters use the Noto Naskh Arabic font, mixed into the game's Latin font. Size and baseline are tuned (`ArabicGlyphScale`, `ArabicBaselineShift`) but do not match the hand-drawn Latin font exactly.

## Text
- No diacritics (tashkeel) are used, by design, for readability at game font sizes.
- Some proper names and brands are kept in Latin script where that reads better, for example Thunder Lotus.
- Controller and keyboard glyph icons come from the game and sit inside the Arabic sentence. Their position follows the Arabic word order.
- Pager and text-message conversations imitate the source's text-speak with deliberate misspellings.

## Technical
- Requires BepInEx 5 (included). Antivirus software may flag `winhttp.dll`, the standard BepInEx loader, as unknown.
- Tested only on the Windows Steam build 9986620 (`35357_farewell`). A game update that adds or changes text shows those lines in English until the mod is updated. Other storefronts (GOG, Microsoft Store/Game Pass) are untested.
- Mac, Linux/Steam Deck (Proton) and consoles are untested or unsupported.
- The language menu shows العربية once the mod is installed. Removing the mod while Arabic is selected makes the game fall back to English.
