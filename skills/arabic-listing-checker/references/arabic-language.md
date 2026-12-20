# Arabic Language Checks

Use this reference for every language judgment in the check. The standard is fit for the buyer in the target market: can that buyer find the product, understand it, trust it, and act without confusion. Grammatically correct Arabic that no local buyer would search or say still fails this check. Fluent-sounding Arabic with wrong numbers, wrong sizes, or invented claims fails harder.

All before and after pairs in this file are labeled examples. They illustrate a failure pattern. They are not approved copy for any real product, and they must not be pasted into a seller listing without checking the actual product facts.

## 1. Literal translation from Chinese

Chinese product copy often stacks nouns, drops connectors, and puts the selling point in a slogan. Translated word for word, the Arabic reads as a parts list, not a product a buyer recognizes.

Check for:

- Noun stacks with no verb and no clear product word early in the title
- Slogan phrases translated literally, where the Chinese idiom carries the meaning and the Arabic words carry none
- Category words from Chinese e-commerce that local buyers do not use for this product
- Measure words and quantity phrasing carried over from Chinese structure

Example, illustrative only:

- Before, literal: جهاز تصفيف الشعر متعدد الوظائف ذكي للمنزل والسفر جودة عالية
- After, buyer language: استشوار شعر للبيت والسفر، خفيف وسهل الاستخدام
- Why: the after version leads with the word a Saudi buyer would type, استشوار, and says the use plainly. The before version is understandable Arabic and still hard to find and hard to trust.

Example, illustrative only:

- Before, literal: منتج ضروري للعائلة، اشتريه الآن ولا تفوت الفرصة
- After: keep the claim only if the page proves it, in words the buyer uses for the actual benefit
- Why: urgency slogans translated literally read as pressure, not information, and they crowd out size, compatibility, and warranty facts the buyer needs.

## 2. Literal translation from English

English listing copy carries its own traps: feature names, marketing verbs, and sentence order that Arabic buyers do not use.

Check for:

- English feature names transliterated instead of explained, so the buyer sees a foreign word with no benefit attached
- Marketing verbs translated literally, for example claims of revolution, perfection, or being number one, with no evidence on the page
- Adjective order and title structure copied from English, burying the product word at the end
- English abbreviations left unexplained in the Arabic version

Example, illustrative only:

- Before, literal: تقنية الأيونات السالبة المتقدمة لشعر ناعم كالحرير في دقائق
- After: name the benefit plainly and keep the technical term only if the seller can prove it and explain it in one short phrase
- Why: an unproven technical claim in polished Arabic is still an unproven claim. See section 7.

## 3. Grammar, spelling, and connected text

- Arabic letters must render connected and right to left. Broken letters, reversed word order, or numbers jumping to the wrong side of a sentence are page defects, not style choices.
- Check agreement: gender and number agreement between noun and adjective, verb forms that match the subject, and consistent use of the definite article.
- Check spelling of common words, hamza placement where it changes meaning, and one consistent spelling for the same term across title, bullets, images, and store name.
- Check punctuation in Arabic text. Arabic commas and question marks differ from English ones, and a page full of English punctuation inside Arabic sentences reads as machine output.
- Mixed direction text is a known failure point: model codes, sizes, prices, and Latin brand names inside Arabic sentences. Read each mixed line in the order a buyer sees it on a phone, and flag any line where the number or code attaches to the wrong word.

## 4. Terms that are not local

A term can be correct Modern Standard Arabic and still not be the word buyers in the target market use.

- Prefer the product word buyers in the chosen market actually type and say. Where the market file in `markets/` names local terms, use those as the check standard.
- Flag dialect words imported from the wrong market. Egyptian expressions in a Saudi page, Gulf expressions in an Egyptian page, and Levantine expressions in either can read as foreign, comic, or careless depending on the category.
- Morocco is a dialect example only, not a covered market. Moroccan Darija differs sharply from Gulf and Egyptian usage, and some everyday Moroccan words are not understood, or mean something else, in the Gulf. The lesson for this check: never assume one dialect travels. Do not score a Moroccan page with Saudi, UAE, or Egypt notes.
- Formal Arabic fits search and product pages in most covered markets. Local dialect fits ads, social content, and support where the market notes say so. A page that forces slang into specifications, or stiff formal Arabic into a support chat, is mismatched to its channel. See section 9.

## 5. Brand name: spelling and pronunciation

Method, in order:

1. Ask whether the seller already has an approved official Arabic brand name, for example a registered or consistently used Arabic form. If yes, respect it. Check consistency against that form everywhere and do not propose a replacement spelling.
2. If there is no official Arabic name, ask the seller for the intended pronunciation before judging any spelling: a phonetic spelling, a short voice recording, or a clarified Latin spelling showing which syllables are stressed.
3. Compare the proposed Arabic spelling against that pronunciation sound by sound. The Arabic form is a transliteration, written as it sounds. It is never a translation of the brand meaning.
4. Check for unwanted or embarrassing meanings of the Arabic spelling in the chosen market, and for readings a local buyer would naturally give it that the brand never intended.
5. Check one consistent spelling across title, images, packaging text on the page, and store name. Multiple spellings split search and word of mouth.
6. If the intended pronunciation was not provided, mark pronunciation unverified in the report. Any suggested spelling is then a guess and must be labeled as a guess. Never present it as confirmed, and never invent a pronunciation to fill the gap.

## 6. Numbers, sizes, units, and specifications across languages

Compare every number in the Arabic version against the Chinese or English source and against the images. This is an information safety check, not a translation nicety.

- Quantity, capacity, weight, dimensions, power, voltage, frequency, battery, and count of pieces must match across versions. A mismatch is a finding with both values quoted as evidence.
- Units must be the units local buyers use, converted correctly, not copied. Watch inches against centimeters, pounds against kilograms, fluid ounces against milliliters, and shoe and clothing size systems.
- Size charts must map to the sizing local buyers know, and the chart in the images must match the chart in the text.
- Dates, warranty periods, delivery days, and return windows must say the same thing in every language on the page.
- Digits: check whether the page uses Western digits or Arabic-Indic digits consistently, and whether prices and model codes stay readable and attached to the right item in right-to-left layout.
- Voltage and plug type deserve explicit attention for electronics in each covered market. Buried or contradictory voltage guidance is a blocker candidate under information safety in `SKILL.md`.

## 7. Claims added without a source

Bulk translation and AI rewriting often add claims the source never made: stronger materials, medical or cosmetic effects, certifications, rankings, sales figures, or compatibility that was never stated.

- For each strong claim in the Arabic version, ask: does the source text or the seller's evidence support it? If not, flag it as an added claim and quote it.
- Superlatives and rankings need a source the seller can show. Without one, the fix is removal or softening, not better wording.
- Health, beauty, baby, and supplement claims get extra caution. Flag them for qualified local review. This skill does not give regulatory advice.
- A claim that is true in China is not automatically allowed, or believed, in the target market. Treat market-specific approval as unknown until the seller provides evidence.

## 8. Search phrases: hypotheses, never demand data

- Suggest phrases a buyer in the chosen market might type, built from local product words, local use words, and the register buyers use when searching, which is often shorter and more formal than ad language.
- Every suggested phrase is a linguistic hypothesis. This skill has no search volume, demand, or ranking data, and the report must say so next to the phrases, not in a footnote the seller will miss.
- Give a short Chinese explanation for each phrase so the seller understands what buyer intent it assumes.
- Name validation paths: platform backend search data, a small ad test, or the paid data service. Do not rank phrases by invented popularity.
- A full keyword base with validation is paid work. The free check suggests a small set of hypotheses for one page.

## 9. Register by channel: product page, ads, support

The same brand speaks differently in different places. Judge each text against its own channel:

- Product page and search: clear formal Arabic with local product words, complete specifications, plain policy text. The buyer is comparing and checking facts.
- Ads and social content: local dialect and local humor can fit, where the market notes support it, as long as claims stay provable and the landing page matches the ad promise.
- Customer support: the register buyers use when they have a problem, usually local and direct, with a visible Arabic path. English-only support on an Arabic page is a trust gap.
- A mismatch is a finding: slang in specifications, formal stiffness in support, or an ad in one dialect landing on a page in another.

## How to record language findings

For each language criterion in `references/checklist.md`, record the status and the evidence: the exact phrase from the page, what a buyer in the target market would make of it, and the first fix. Suggested replacement wording in the free check stays at the level of first fixes and examples. Full rewriting of the listing is paid work.
