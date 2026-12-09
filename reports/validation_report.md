# Validation report — Spiritfarer Arabic

Automated checks run by `tools/make_reports.py` on the final merged locale `build/locale/ar` against the original `en-us` locale:

- identical file set (160 files), identical key order, identical id / version / status headers
- every non-empty English entry has Arabic text
- same number of lines (one speech bubble per line)
- leading engine commands per line (`[effect]`, `{anim}`, `(sound)`) preserved exactly
- inline tokens preserved: `$INPUT` glyph tokens, `<rich text>` tags, `[placeholders]`, `\n`
- emphasis `((..))` and effect markers `+=..=+`, `-=..=-` balanced like the source
- no added parentheses, no diacritics/tatweel, Western digits only, no stray English words

Files checked: 159  
Entries checked: 7261  
**Errors: 0**

Number mismatches (e.g. `two` written as a digit or a number spelled out) are reported as warnings by `tools/validate_batch.py` and are not errors.

