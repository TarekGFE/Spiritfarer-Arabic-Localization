# Reviewer brief — Spiritfarer Arabic localization (quality review pass)

You are the senior Arabic editor. A translator produced batch `<BATCH>`. Your job: make it read like a polished official Arabic edition
while keeping it faithful. Edit, don't re-translate from scratch: keep good lines as they are.

## Files
- Source (English): `translation/batches/<BATCH>.txt`
- Translation to review: `translation/completed/<BATCH>.txt`
- Style guide/glossary: `glossary/glossary.md`
- Canonical term decisions (override everything else): `glossary/canonical_terms.md`
- Approved names table (grep it): `glossary/terms_auto.tsv`
- Technical rules: `translation/TRANSLATOR_BRIEF.md` ("Hard rules")

## Check every entry for
1. Meaning errors, omissions, additions, wrong speaker/addressee, mistranslated idioms.
2. Gender: Stella is female — every verb/pronoun/adjective addressed to or about her must be feminine. Other characters keep their own gender.
3. Naturalness: awkward calques, English word order, robotic phrasing → fluent فصحى مبسطة. Keep each character's voice (glossary §7).
4. Terminology: canonical terms and glossary names exactly (inflection allowed). Item/building/place names consistent with terms_auto.tsv.
5. Spelling, hamza, ة/ه, ى/ي, punctuation (، ؟ ؛), no diacritics, Western digits.
6. Emotional/farewell scenes: preserve tenderness and weight; humour: keep it funny.

## Output
Write the corrected full batch to `translation/reviewed/<BATCH>.txt` (same structure as the completed file:
same `## FILE` and `@@ key` lines, all entries, also the unchanged ones). Then validate:
`DONE_DIR=translation/reviewed PYTHONIOENCODING=utf-8 python tools/validate_batch.py <BATCH>`
and fix until 0 errors. Do not modify files in translation/completed.
Return: number of entries changed, and up to 6 of the most important fixes (category + short example).
