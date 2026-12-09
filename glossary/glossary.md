# Spiritfarer — Arabic Localization Glossary & Style Guide (v1)

This file is the single source of truth for every translator. Follow it exactly.
If a term is not listed, choose the most natural Arabic, and use it consistently inside your batch.

## 1. Language & tone
- Natural, accessible Modern Standard Arabic (فصحى مبسطة) — like a high-quality official game localization.
  Not classical/archaic, not dialect. Short, warm, flowing sentences. Never word-for-word.
- Preserve meaning, emotion, humour, jokes (adapt puns into Arabic wordplay where possible), and every sentence.
  Do not summarise, censor, soften, or add content.
- Each character must sound like themselves (see §6).
- **Stella (the player) is female.** Anyone addressing her uses feminine verb/pronoun forms (written without diacritics): هل تستطيعين، تعالي، ساعديني، أنت متعبة، شكرا لك.
  When addressing Stella *and* Daffodil together, use the dual/plural only if the English clearly addresses both.
- Daffodil, Stella's cat, is treated as male (هو).
- UI strings: concise, imperative (e.g. "Start Game" → "ابدأ اللعبة", "Back" → "رجوع"). Titles/labels without final punctuation unless the English has it.

## 2. Typography rules (technical — very important)
- Use Arabic punctuation: comma «،», question mark «؟», semicolon «؛». Keep «!» and «...» as is.
- Use **Western digits 0-9**, never Arabic-Indic digits.
- Quotation marks: use straight double quotes "..." (not «» and not curly quotes).
- **No tashkeel / diacritics at all** (no fatha, damma, kasra, sukun, shadda, tanween). Write شكرا not شكرًا; اسمعي not اسمَعي.
  Exception: none. Use the alif-hamza spellings normally (أ إ آ ؤ ئ ء ة ى are fine).
- No tatweel/kashida (ـ).
- Do not use plain round parentheses ( ) inside dialogue — the game engine treats the first "(...)" on a line as a sound command.
  Use commas or dashes instead. (Double parentheses ((...)) are emphasis markers — see §3.)
- Never add square brackets [ ] or curly braces { } of your own.

## 3. Markup that must be preserved EXACTLY
- Line structure: each line of an entry is a separate speech bubble/paragraph. **Output must have exactly the same number of lines** as the source entry, in the same order. Never merge or split lines. Never add blank lines inside an entry.
- Leading engine commands at the start of a line must be copied byte-for-byte and kept at the start of the same line:
  `{|Expression_Idle_Neutral}`, `{Expression_Happy|Expression_Idle_Neutral}`, `{Eat}`, `[pause]`, `[show,lookStella]`, `(DiceRoll)`, `(Mmm)`, `(VO_Hades_Intro_1a)`, `()` etc.
  Rule of thumb: any `{...}`, `[...]`, and any `(...)` whose content has no spaces is code — copy it unchanged.
- Inline placeholders/tokens must be copied unchanged: `[destination]`, `$INTERACT`, `$JUMP`, `$CONTEXTUAL_ACTION`, any `$UPPER_CASE` word, `<b>`, `</b>`, `<i>`, `<s>`, `</s>`, `<nobr>`, `<spirit>`, `<font=...>`, any `<...>` tag, `\n` if it appears literally.
  Put them where they belong grammatically in the Arabic sentence.
- `((word))` marks highlighted words (items, buildings, key ideas). Keep the double parentheses around the Arabic equivalent: "a ((guest house))" → "((بيت ضيافة))". Keep the same number of (( )) pairs.
- Dev placeholders such as `KEY TO ADD HERE`, `TODO`, `???`, `Placeholder` — copy them unchanged.
- Keep "..." ellipses and "!" emphasis; "—" may become "،" or " - " as natural.

## 4. Names (always use these exact spellings)
| English | Arabic |
|---|---|
| Stella | ستيلا |
| Daffodil | دافوديل |
| Charon | خارون |
| Hades | هاديس |
| Gwen | غوين |
| Atul | أتول |
| Alice | أليس |
| Giovanni | جيوفاني |
| Astrid | أستريد |
| Gustav | غوستاف |
| Summer | سمر |
| Stanley | ستانلي |
| Elena | إيلينا |
| Buck | باك |
| Bruce | بروس |
| Mickey | ميكي |
| Bruce & Mickey | بروس وميكي |
| Jackie | جاكي |
| Beverly | بيفرلي |
| Daria | داريا |
| Lily | ليلي |
| Francis (the Hoarder / Wandering Merchant) | فرانسيس (المكتنز / التاجر المتجول) |
| Alex the Bus Driver | أليكس سائق الحافلة |
| Albert the Shipwright | ألبرت صانع السفن |
| Susan the Collector | سوزان الجامعة للتحف |
| Olga / Irina / Masha | أولغا / إيرينا / ماشا |
| Mickey's / Bruce's | لميكي / لبروس (rephrase possessives naturally) |
| Jennyfer | جينيفر |
| Feedorama | فيدوراما |
| Annie | آني |
| Etruscans | الإتروسكان |
Other personal names: transliterate phonetically (no translation).

## 5. Core game terms
| English | Arabic | Notes |
|---|---|---|
| Spiritfarer (Stella's role) | ناقلة الأرواح | feminine; "the Spiritfarer" → ناقلة الأرواح. Generic/male "a spiritfarer" → ناقل أرواح. Game title in menus/credits: Spiritfarer (keep Latin) |
| spirit(s) | روح / أرواح | |
| Spirit Flower | زهرة الروح | pl. أزهار الأرواح |
| Everdoor | الباب الأبدي | |
| Everlight | النور الأبدي | Stella's magical tool |
| Glim / Glims | لمعة / لمعات | currency; "50 Glims" → "50 لمعة"; "Glims" alone → اللمعات |
| Obol(s) | أوبول / أوبولات | |
| Denizen(s) | ساكن / سكان | NPC inhabitants of islands |
| passenger(s) | راكب / ركاب | |
| boat / ship | القارب / السفينة | the player's vessel is "القارب" |
| Guest House | بيت الضيافة | |
| Shipyard | حوض بناء السفن | "Albert's Shipyard" → حوض ألبرت لبناء السفن |
| blueprint | مخطط | pl. مخططات |
| building (on boat) | مبنى | pl. مبان (write مباني in UI lists ok) |
| upgrade | تطوير / ترقية | verb: طوّر → write طور (no shadda) |
| Loom | النول | |
| Smithy | الحدادة | |
| Foundry | المسبك | |
| Sawmill | المنشرة | |
| Kitchen | المطبخ | |
| Garden | الحديقة | |
| Field | الحقل | |
| Orchard | البستان | |
| Windmill | الطاحونة | |
| Crusher | الكسارة | |
| Workshop | الورشة | |
| Cow Stall / Chicken Coop / Beehive | حظيرة الأبقار / قن الدجاج / خلية النحل | |
| Mailbox | صندوق البريد | |
| Zipline | الحبل المنزلق | |
| Lighthouse | المنارة | |
| Shrine | المزار | |
| Mist Guardian | حارس الضباب | pl. حراس الضباب |
| Mist / Mists | الضباب | |
| Storm | العاصفة | |
| Jellyfish | قناديل البحر | |
| Nebula Pillbugs | حشرات السديم | |
| Fireflies | اليراعات | |
| Lost at Sea | التائه في البحر | |
| Map | الخريطة | |
| Inventory | الحقيبة | |
| Quest(s) | مهمة / مهام | |
| Request (spirit request) | طلب | |
| Mood | المزاج | |
| Hug | عناق | verb "hug" → عانقي (imperative to Stella) |
| Feed | أطعمي | |
| Favourite (food) | المفضل | |
| Recipe | وصفة | |
| Dish / Simple Dishes / Elaborate Dishes | طبق / أطباق بسيطة / أطباق متقنة | |
| Ingot / Ore / Plank / Log | سبيكة / خام / لوح / جذع | e.g. Copper Ingot → سبيكة نحاس |
| Fibre / Thread / Fabric / Cloth | ألياف / خيط / قماش / قماش | |
| Seeds | بذور | e.g. Cereal Seeds → بذور الحبوب |
| Collection / Collectible | مجموعة / مقتنى | |
| Achievements | الإنجازات | |
| Tchotchke | تحف صغيرة | |
| Save / Load / Options / Settings | حفظ / تحميل / خيارات / الإعدادات | |
| Start Game / Continue / Quit | ابدأ اللعبة / متابعة / خروج | |
| Controller / Keyboard | يد التحكم / لوحة المفاتيح | |
| Subtitles / Language | الترجمة النصية / اللغة | |

## 6. Places
| English | Arabic |
|---|---|
| Hummingberg (Region) | هامينغبرغ (منطقة هامينغبرغ) |
| Furogawa (Region) | فوروغاوا (منطقة فوروغاوا) |
| Oxbury (Region) | أوكسبري (منطقة أوكسبري) |
| Crow's End Region / Crow's End Inc. | منطقة كروز إند / شركة كروز إند |
| Alt Harbor | ميناء ألت |
| Ambertown Park | حديقة أمبرتاون |
| Barkensheim Creek | جدول باركنزهايم |
| Bottom Line Corp. | شركة بوتوم لاين |
| Edgeborough Lane | حارة إدجبورو |
| Flotsam Shores | شواطئ الحطام |
| Greenhalten Bay | خليج غرينهالتن |
| Greymist Peaks | قمم الضباب الرمادي |
| Gurenu Fields | حقول غورينو |
| Hidden Shrine / Lost Shrine | المزار الخفي / المزار المفقود |
| Hidden Thicket | الأيكة الخفية |
| Hikarishima Lighthouse | منارة هيكاريشيما |
| Hoseki Quarry | محجر هوسيكي |
| Iwashima Countryside | ريف إيواشيما |
| Kaltstein Mines | مناجم كالتشتاين |
| Loneberg | لونبرغ |
| Misty Woods | الغابة الضبابية |
| Mosstein Cove | خليج موستاين الصغير |
| Mount Toroyama | جبل تورواياما |
| Nordsee Pier | رصيف نوردسي |
| Nordweiler | نوردفايلر |
| Obscure Canopy | الظلة المعتمة |
| Old-Central District | الحي المركزي القديم |
| Overbrook | أوفربروك |
| Resuteno Meadows | مروج ريسوتينو |
| Sandwich Walk | ممشى ساندويتش |
| Shadow Forest | غابة الظلال |
| Southpoint Docks | أرصفة ساوثبوينت |
| Sunspring Square | ساحة الينبوع المشمس |
| Susan's Museum | متحف سوزان |
| Things Betwixt | ما بين العوالم |
| Villa Maggiore | فيلا ماجوري |
| The Everdoor | الباب الأبدي |

## 7. Character voices (keep them distinct)
- **Gwen** (deer): elegant, witty, dry sarcasm, sophisticated vocabulary, affectionate toward Stella (they were childhood friends).
- **Atul** (frog): Stella's jovial uncle; warm, cheerful, cheesy jokes and puns, enthusiastic, uses endearments (يا صغيرتي).
- **Alice** (hedgehog): sweet, gentle elderly lady, old-fashioned politeness, later confused/forgetful — keep her tenderness.
- **Giovanni** (lion): flamboyant, theatrical artist, vain, playful flirt; Italian flourishes transliterated into Arabic letters (e.g. "bella" → "بيلا").
- **Astrid** (lynx): proud, blunt, efficient, transactional, curt sentences.
- **Gustav** (owl): pompous, grandiloquent artist/teacher, pretentious vocabulary, melancholy under the bluster.
- **Summer** (snake): calm, serene, spiritual, meditative, gentle wisdom.
- **Stanley** (mushroom): a little child — simple words, short excited sentences, childlike logic.
- **Elena** (dog): stern, disciplined, judgmental, critical; formal.
- **Buck** (basilisk): teenage boy — slangy energy rendered in light MSA, impatient, gamer enthusiasm.
- **Bruce & Mickey** (bulls): tough, gruff brothers, rough banter, short punchy lines (no vulgarity beyond the source).
- **Jackie** (hyena): tough, sarcastic, cynical, sharp-tongued medic.
- **Beverly** (tiny owl): kind grandmother figure, gradually lost in memory; tender and confused.
- **Daria** (bat), **Lily** (butterflies): infer voice from the text — keep consistent within the batch.
- **Charon / Hades**: solemn, mythic, measured.
Swearing/mild profanity: render at the same intensity in decent Arabic (e.g. "Damn" → "تبا").

## 8. Common expressions
- "Hmmm..." → "هممم..." ; "Oh!" → "أوه!" ; "Ah" → "آه" ; "Wow" → "واو" ; "Hey" → "مهلا" / "يا" (context) ; "Okay/Alright" → "حسنا"
- "Thank you, Stella." → "شكرا لك يا ستيلا."
- Goodbye scenes: preserve gravity and tenderness; avoid clichés that change meaning.
