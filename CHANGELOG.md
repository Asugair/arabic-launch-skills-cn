# Changelog

## 0.3.6, 2026-12-21

- New classification `pending_review`: when a critical criterion is excluded as `not_applicable` and no stronger blocker, withheld score, essential gap, or critical unknown applies, the result is `pending_review` instead of an automated `ready`. The preliminary score is kept, and the excluded criterion, reason code, evidence, and justification are shown in `critical_exclusions` for a human to judge. It means the page may be fine, but a person must confirm the exclusion before any ready verdict. Seller input cannot declare that review passed; unknown input keys are rejected. A complete page with no critical exclusion can still classify `ready`, and blockers and withheld scores stay stronger
- Criterion weights and the checklist are unchanged: the 17 criteria still sum to 100. The engine hash changed for this behavior, and the hash test documents why. Tests grow from 117 to 123, covering the legitimate digital exclusion, the parcel case, insufficient evidence staying withheld, a stronger blocker staying `not_ready`, rejected self-declared review, and `ready` with no critical exclusion. Independently tested before publishing. This release is the GitHub skill only; the website still announces 0.3.4 for its engine and interface, and its status is separate. Automatic triggering inside Codex and the model's own resistance to misleading instructions while reading a real page remain untested

## 0.3.5, 2026-12-21

- Optional step 5d end-of-report section, Arabic search and product clarity, with a new reference `references/seo-geo.md`. One market and one channel, reusing title, language, price, and brand results already collected. It adds no score and changes no criterion weights, classification, or verdict: the 17 criteria and the scoring engine are unchanged from 0.3.4
- Review edits applied: a material contradiction comes first and is shown once, and the three-observation limit never hides it. Schema price and availability stay separate, so silent text with InStock is unverified, not a deletion, and different prices are a contradiction only for the same offer, market, and version. A canonical pointing to another language version calls for comparison without asserting its language or currency, and missing headers never deny X-Robots-Tag. No platform policy is asserted without a current official source, clear formal Arabic is accepted, dialect difference is a test hypothesis rather than an error, and autocomplete is never demand evidence
- Marketplace listings check only what the seller controls. Independent stores check indexability, noindex, and canonical only when HTML and headers are provided, and technical checks are marked unverified when they are not. GEO is a buyer question answered from visible text, never a score, and no ranking, citation, or search volume is promised or invented
- Tests grow from 103 to 117, covering silent stock against explicit out-of-stock, different-version prices against same-offer contradiction, a missing canonical target page, a platform page without HTML, material contradiction ordering, and score and classification stability with and without 5d. Published on GitHub on 2026-12-21 after maintainer approval, for reviewer inspection. Independent testing of the published version, automatic triggering inside Codex, and the model's own resistance to misleading instructions while reading a real page remain untested

## 0.3.4, 2026-12-20

- Adversative and semantic conflict gate: independent testing of 0.3.3 found justifications such as "a digital product in the title, but the book is paper and arrives by mail" and the Arabic denial "عار تماما عن الصحة" (completely untrue) still excluded `delivery_terms` and classified 100/100 ready. The gate now checks the clause after adversative connectors (Arabic لكن/غير أن/في الحقيقة, English but/however/in reality, Chinese 但是/然而/实际上) for opposing product or channel nature, and the contradiction ontology covers paper, printed, mailed, and physical-copy equivalents in all three languages, not only the reported sentences. Legitimate grounds still pass, including a digital product with no physical shipment and a negated paper book, and a free app with no payment
- Shared input parser: `parse_input` in the engine is now the single JSON entry point for the CLI and the web API. Duplicate fields at any nesting level, invalid UTF-8, and malformed JSON are rejected cleanly, and a UTF-8 BOM is accepted, so API validation cannot drift from CLI validation
- Tests grow from 91 to 103, adding the two reported Arabic cases, English and Chinese adversative conflicts, equivalent phrasings, legitimate digital and free-app acceptance, and shared-parser duplicate, BOM, and invalid-UTF-8 cases. Automatic triggering inside Codex remains untested, as does the model's own resistance to misleading instructions while reading a real page
- Limit stated plainly: this is structured consistency checking over known negation, adversative, ambiguity, and opposing-nature patterns in three languages, not full semantic understanding. A novel phrasing outside those patterns can still pass, so the agent remains responsible for the truth of quoted evidence and doubtful exclusions need human review

## 0.3.3, 2026-12-20

- Critical `not_applicable` gate hardened after independent field testing of 0.3.2 found three bypasses that could exclude `delivery_terms` and classify a page 100/100 ready. Negation split by spaces or punctuation, such as Arabic negation written as separate letters, punctuation inside the negation word, or "n o t", is reconstructed and rejected. Semantic negation such as the Arabic "من الخطأ القول" (it is wrong to say) and "من غير الصحيح أن" (it is not correct that), and English and Chinese equivalents, is rejected anywhere in the evidence or justification. Ambiguity and conflict, such as "maybe" or "ربما", a negation far before the affirming phrase, or a denial in the following sentence, also reject: a critical criterion is never excluded on doubt or on a justification that argues against its own ground
- Legitimate grounds still pass, including conclusion wording after the ground, such as delivery terms that do not apply to a digital product, and a negated contradiction that states the ground clearly, such as "not a physical product but a digital product"
- Tests grow from 87 to 91, adding the three field-test bypass groups as regression tests in Arabic, English, and Chinese, plus legitimate ground acceptance. Published on GitHub on 2026-12-20 after maintainer approval. Automatic triggering inside Codex and the model's own resistance to misleading instructions while reading a real page remain untested

## 0.3.2, 2026-12-20

- Negation bypass closed, found in maintainer field testing of 0.3.1: a justification such as "هذا ليس منتجا رقميا" (this is not a digital product) previously passed because it contained the accepted words for a digital product. Critical `not_applicable` now requires an explicit `na_reason_code` from the closed list for that criterion, page evidence affirming that reason, and a justification affirming the same reason. Free text alone never opens the gate
- Evidence and justification are scanned for negation and contradiction around the affirming phrases in Arabic, Chinese, and English, with punctuation, spacing, diacritics, and letter variants normalized. Negated grounds, reason code and text mismatches, and contradictory statements such as a physical product under a digital delivery code are rejected. The check is structured consistency, not semantic understanding, and its limits are documented in `references/checklist.md`
- Input hardening ported from a maintainer supplied fixed build: duplicate JSON fields are rejected instead of silently overwriting earlier values, invalid UTF-8 and non-string criterion ids fail with a clean error instead of a traceback, UTF-8 BOM input is accepted from file and stdin, and redirected Arabic and Chinese output stays UTF-8 regardless of the OS code page
- Tests grow from 75 to 87, adding the exact Arabic negation case, negated grounds in all three languages for every critical criterion, punctuation and diacritic variants, contradiction in evidence and justification, reason code requirement and mismatch, and legitimate Arabic digital product and free app acceptance, plus input tests for duplicate fields, invalid bytes, invalid criterion id types, and bilingual UTF-8 with and without BOM. Automatic triggering inside Codex remains untested because its standalone runtime interface is currently unavailable

## 0.3.1, 2026-12-20

- Critical criteria (`local_payment`, `delivery_terms`, `specs_comparable`, `policy_consistency`) can no longer be bypassed with `not_applicable` on generic wording. The script requires page evidence showing the product or channel nature plus a written justification naming an accepted ground for that criterion, such as electronic delivery for a digital product or a free app with no purchase. Justifications are printed in the report
- Essential payment and delivery gate: `local_payment` or `delivery_terms` judged `partial` or `unknown` prevents a ready classification however high the score is, with verdict code `essential_payment_delivery_incomplete` in the top band and each gap named in `essential_gaps`. A justified `not_applicable` is not a gap
- Tests for both gates, including rejected generic justifications, accepted digital and free product grounds, a Chinese justification, and partial or unknown payment and delivery at high scores. The shipped example, whose delivery terms are partial, now classifies not ready under the essential gate

## 0.3.0, 2026-12-20

- Scoring model reworked around evidence: every checklist criterion gets its own status, verified, partial, not_met, unknown, or not_applicable, with page evidence recorded for each status
- Readiness estimate and evidence completeness are now reported as two separate numbers. When evidence is too thin for a responsible number, the score is withheld and the missing evidence is named. A shown score stays a preliminary estimate for prioritizing fixes, never a sales forecast
- Readiness blockers added: payment, delivery, information safety, and regulatory requirements. A blocker, or unknown evidence on a blocker, prevents a ready verdict no matter what the estimate says
- New reference `references/arabic-language.md`: literal translation from Chinese and English with labeled before and after examples, grammar and spelling, non-local terms, brand spelling and pronunciation method including respect for an approved official Arabic name, numbers, sizes, units, and specifications across languages, claims added without a source, search phrases as hypotheses, and register by channel for product page, ads, and support. The standard is fit for the buyer in the target market, not Arabic correctness alone. Morocco appears only as a dialect example, not a covered market
- New reference `references/visual-check.md`: untranslated Chinese in images, Arabic inside images, right-to-left layout, size charts, consistency between images and description, and cultural fit by category and market. When the agent cannot view images, the report says so plainly and image criteria are recorded as unknown
- Report template is now trilingual in one file: Simplified Chinese by default, with labeled Arabic and English sections. It carries blockers first, the estimate or withheld score, evidence completeness, top 3 risks with evidence, Arabic phrases with explanations marked as hypotheses, prioritized fixes, human local verification items, and an explicit image inspection statement
- Market and platform notes split into `references/markets/` and `references/platforms/`. `references/markets.md` is now a short index pointing to them
- README rewritten in Chinese and English with seller keywords, a direct install line, the free and paid boundary, and an honest compatibility statement: the skill follows the Agent Skills open format, and 0.3.0 was install-tested locally with the skills CLI on 2026-12-20, while triggering and running inside Claude Code, Codex, or Cursor remains untested. No verified runtime compatibility is claimed
- New `docs/usage-guide.md` with practical examples, and `docs/agensi-package.md` preparing an Agensi distribution package on paper. Nothing has been submitted to Agensi, and no acceptance is claimed
- Sample check rewritten in 0.3.0 form with per-criterion statuses and evidence. Its score numbers are intentionally left blank until the updated scoring engine is merged and run, so no script output is invented
- Free and paid boundary restated everywhere: free is one page checked in one market with a preliminary estimate, problem identification, first fixes, search phrase hypotheses, and cultural flags. Paid is rewriting, keyword bases, competitor and consumer research, human testing, and entry planning. The free skill is not a bulk translation tool

## 0.2.4, 2026-12-20

- Clarity fix after external review: README now states in Chinese and English that the free checker is a skill installed in the seller's own AI agent, not a done-for-you audit or a finished report from the maintainer, and that sellers without a compatible agent should use the human fix or contact us
- Search phrases are now labeled everywhere as linguistic hypotheses with no search volume, demand, or ranking data behind them, with validation paths named: platform backend data, a small ad test, or paid data service
- Brand name check now has a method: ask the seller for the intended pronunciation first (phonetic spelling, voice recording, or clarified Latin spelling), compare the Arabic spelling against it, check unwanted meanings and consistency, and mark pronunciation unverified instead of inventing one when it is not provided
- Scoring: checklist now gives full, half, and zero criteria for every item, the total is named a preliminary readiness estimate based on provided evidence, the top verdict band no longer promises readiness for paid spend, and the sample check shows its four area scores summing to 52
- Sources: market notes now link the noon language requirements and listing FAQ, Amazon's listing translation guidance, and the GLMM retabulation of GAStat Saudi census 2022 for the Chinese resident count, each checked 2026-12-20. Unverified details about Chinese residents' employment and cities were removed
- README install line updated: the repository is already public on GitHub, install directly

## 0.2.3, 2026-12-20

- Competitor check: Chinese seller ERPs (Dianxiaomi, Miaoshou, NoonMate, BetterNoon) already generate English and Arabic listing copy in bulk, some free in beta, and agencies sell full account management from about USD 200 to 1,000 a month. Arabic Launch does not compete on translation volume. README now states this positioning in Chinese
- Market notes add platform language rules checked 2026-12-20: noon English mandatory and Arabic optional for approval in Saudi Arabia and the UAE, with English-only SKUs possibly hidden from the Arabic site and no free-text translation by noon; Egypt needs either language approved; Amazon Build International Listings only attempts translation and may miss local search keywords
- Checker workflow now asks where the existing Arabic came from and, for ERP or AI output, checks literal translation, English and Arabic number and unit consistency, invented claims, and Chinese text left in images
- Brand name check now requires transliteration, never meaning translation

## 0.2.2, 2026-12-19

- SKILL.md now carries the YAML frontmatter the Agent Skills specification requires (name matching the folder, description with English and Chinese trigger keywords, license, metadata), so Claude Code, Codex, Cursor, and the skills CLI can discover and trigger it
- README adds Chinese install instructions: one-command install with the skills CLI after GitHub publication, or manual copy into the agent skills directory

## 0.2.1, 2026-12-18

- Saudi notes now name the real buyer: Saudi consumers and businesses, not the small resident Chinese community (14,619 in the 2022 census), and split discovery channels between Chinese platforms and Saudi buyer platforms
- Checker workflow now names the buyer segment before scoring and flags copy aimed at the seller's own diaspora
- Entry paid service named: human fix of one listing with an Arabic and English keyword map

## 0.2.0, 2026-12-17

- Renamed to Arabic Launch for the wider Arab market
- Free Arabic Listing Checker now takes one target market: Saudi Arabia, UAE, or Egypt
- Added market notes for dialect, payment, delivery, and trust signals
- Paid data packs and human services remain contact-only

## 0.1.0, 2026-12-17

- First free skill: Saudi Listing Checker
