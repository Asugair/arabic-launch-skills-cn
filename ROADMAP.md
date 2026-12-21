# Arabic Launch Roadmap

Goal: keep developing until the free checker is comprehensive for a Chinese seller entering Arab markets, without giving away the paid human layer.

Rule: one free feature, Arabic Listing Checker. Depth grows inside it. Paid keyword data, rewrites, competitor and consumer research, human testing, and entry planning stay contact-only. The free skill is never a bulk translation tool.

## 0.3.5, published 2026-12-21

- [x] Optional step 5d end-of-report section with `references/seo-geo.md`, no score and no change to the 17 criterion weights, classification, or verdict
- [x] Review edits: material contradiction first and once, schema price and availability separated, canonical comparison without assertion, no platform policy claim without a current official source
- [x] Tests for the 5d cases and score stability, 117 tests total
- [x] Merge and publish 0.3.5 after maintainer approval, for reviewer inspection
- [ ] Independent retest of the published 0.3.5, plus Codex automatic triggering and model resistance on a real page, all still untested

## 0.3.4, published 2026-12-20

- [x] Adversative and semantic conflict cannot exclude a critical criterion, found in independent testing of 0.3.3
- [x] Shared CLI and API JSON parser with duplicate-field rejection
- [x] Merge 0.3.4 after maintainer approval, then independent retest of the published version
- [ ] Codex runtime testing when its standalone interface is available

## 0.3.3, published 2026-12-20

- [x] Split negation, semantic negation, and ambiguous or conflicting grounds cannot exclude a critical criterion, found in independent field testing of 0.3.2
- [x] Regression tests for the three bypass groups in Arabic, English, and Chinese, plus legitimate ground acceptance, 91 tests total
- [x] Merge and publish 0.3.3 after maintainer approval
- [ ] Codex automatic triggering test and model resistance to misleading instructions on a real page, both still untested

## 0.3.2, published 2026-12-20

- [x] Negation bypass closed: critical `not_applicable` requires an explicit `na_reason_code`, page evidence, and a justification that all agree, with negation and contradiction scanning in Arabic, Chinese, and English
- [x] Tests for negated grounds in all three languages, contradiction, reason code mismatch, and legitimate digital and free product acceptance, 87 tests total
- [x] Merge 0.3.2 after maintainer approval
- [ ] Codex runtime testing when its standalone interface is available

## 0.3.1, published 2026-12-20

- [x] Critical criteria cannot be bypassed with `not_applicable` without page evidence and a written justification naming an accepted ground tied to the product or channel nature
- [x] Essential payment and delivery gate: partial or unknown payment or delivery information prevents a ready classification at any score
- [x] Tests for both gates, including generic justification rejection and justified digital and free product cases

## 0.3.0, published 2026-12-20

- [x] Per-criterion statuses in the workflow: verified, partial, not_met, unknown, not_applicable, each with evidence
- [x] Readiness estimate separated from evidence completeness, score withheld when evidence is too thin
- [x] Readiness blockers: payment, delivery, information safety, regulatory requirements
- [x] Arabic language reference: literal translation from Chinese and English, grammar and spelling, non-local terms, brand spelling and pronunciation method, numbers and units across languages, unsourced claims, search phrase hypotheses, register by channel
- [x] Visual check reference: untranslated Chinese in images, Arabic in images, right-to-left layout, size charts, image and description consistency, cultural fit by category and market, plain statement when images were not inspected
- [x] Trilingual report template: Simplified Chinese by default, Arabic and English sections in the same template
- [x] Market and platform notes split into `references/markets/` and `references/platforms/`, with `references/markets.md` as a short index
- [x] Usage guide with practical examples, Agensi distribution package prepared on paper, not submitted
- [x] Scoring engine updated to the status model and merged, sample check numbers verified by actually running it on 2026-12-20: readiness 37.0, evidence completeness 84.0 percent, blocked by delivery
- [ ] End-to-end install and trigger tests in named agents, results recorded in README. Until then no verified compatibility is claimed

## Coverage matrix

### Markets
- [x] Saudi Arabia, UAE, Egypt notes
- [ ] Kuwait and Qatar notes with dialect, payment, delivery, trust, only when they can be covered properly
- Morocco stays a dialect example in the language reference, not a covered market, until dedicated notes and review exist
- [ ] Jordan, Iraq, Oman, Bahrain, Algeria, Tunisia as demand proves

### Platforms
- [x] noon language rules, Amazon.sa basics
- [ ] Amazon.ae, Amazon.eg, noon Egypt, Salla, Zid, Shopify Arabic stores, app stores
- [ ] TikTok Shop status by country, checked with dates

### Categories
- [ ] Beauty and personal care, electronics, home, fashion sizing, baby, supplements flags, automotive parts, pet
- [ ] Category examples with before and after Arabic titles, labeled as examples

### Listing quality
- [x] Arabic search phrases as hypotheses, brand transliteration, trust signals, ERP output checks
- [x] Image text checks, size charts, voltage and plug, register by channel: search, product page, ads, social, support
- [ ] Warranty wording and returns wording examples by market

### Seller workflow
- [x] Chinese installation notes, scoring script, output template, sample check, usage guide
- [ ] More samples by market and category, Chinese FAQ, troubleshooting
- [ ] Test set with expected statuses and scores so changes do not silently break judgment

### Trust and compliance flags
- [x] Payment, delivery, returns, warranty, Arabic support, WhatsApp as check prompts with blockers
- [ ] Regulatory flags only, never licensed advice: SASO, SFDA, SABER, customs, tax

### Distribution
- [x] GitHub public repository with one-command install
- [x] Agensi package prepared in `docs/agensi-package.md`, not submitted and not accepted
- [ ] Agensi submission only after maintainer approval, with listing copy free of external links as their rules require

## Quality bar

- Every addition needs a source or a real example. No invented search volume, prices, or consumer claims.
- Search phrases stay hypotheses until validated with platform data, a small ad test, or paid data work.
- The score stays a preliminary estimate. Evidence completeness is reported separately, and thin evidence withholds the score.
- Every release updates CHANGELOG, tests the scoring script, checks YAML frontmatter, and rebuilds the manual publish zip.
- Compatibility is claimed only for environments actually tested, named with the version tested.
- Comprehensive means a seller can check one hero product in one Arab market and know what to fix before spending. It does not mean free catalog translation.
