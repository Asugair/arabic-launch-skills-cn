---
name: arabic-listing-checker
description: "Check whether one product, store, marketplace listing, or app page is ready for buyers in one Arab market (Saudi Arabia, UAE, or Egypt): Arabic search phrases, brand name in Arabic, payment, delivery, returns, and trust signals, with a 0 to 100 readiness score. Use for Chinese brands and cross-border sellers entering Arab markets. 检查沙特、阿联酋、埃及等阿拉伯市场的产品页、店铺页与应用页：阿拉伯语搜索词、品牌名阿拉伯语写法、支付配送退货与信任信号，中东跨境卖家上架前检查。"
license: MIT
metadata:
  version: "0.2.3"
  author: "Arabic Launch"
---

# Arabic Listing Checker

Use this skill when a Chinese brand, seller, app, or agent needs to check whether one product page, store page, marketplace listing, or app page is ready for buyers in one Arab market.

## Goal

Produce a short, evidence-based readiness check for one chosen market. The Arab market is not one market. Never treat Saudi Arabia, the UAE, Egypt, Kuwait, Qatar, and Morocco as interchangeable.

Do not promise sales. Do not invent search volume, prices, policies, or local rules. Separate what the page proves from what is missing or unknown.

## Inputs

Ask for or collect:

- Target market: Saudi Arabia, UAE, or Egypt in the free version. Other Arab markets require human review.
- Product or app name and category
- Page URL or pasted page text
- Target channel: Amazon, noon, independent store, app store, or other
- Price and currency shown to local buyers
- Source of the existing Arabic, if any: ERP or AI bulk translation, agency, freelancer, or none. Bulk tools already translate at scale, so this check judges whether the output is fit for local buyers, it does not compete on translation volume
- Shipping time, shipping fee, returns, warranty, and payment methods shown on the page

If a fact is not on the page, mark it as missing. Missing trust information is a finding, not a gap to fill with guesses.

## Workflow

1. Read `references/markets.md` for the chosen market.
2. Name the buyer segment before scoring: local consumer, local business, tourist, or expatriate resident. If the page seems aimed at the seller's own diaspora instead of local buyers, flag it. In Saudi Arabia the resident Chinese community is small and company based, so Arabic copy must target Saudi buyers.
3. Read the page as a local buyer on a phone.
4. Check Arabic search language. Separate Modern Standard Arabic for search and product pages from local dialect for ads and social content. List search phrases a local buyer might type, and label them as hypotheses unless measured data is provided.
5. Check the brand name in Arabic: it should be transliterated (written as it sounds), never translated by meaning. Check spelling, pronunciation, unwanted meanings, and consistency across title, images, and store name.
5b. If the Arabic came from an ERP or AI bulk tool, check its known failure points: literal word order from Chinese or English, numbers, units, sizes, and model codes that differ between the English and Arabic versions, claims the source never made, and Chinese text still visible in product images. On noon, English content is mandatory in Saudi Arabia and the UAE and Arabic is optional for approval, but an English-only SKU may be hidden from the Arabic site, and noon does not translate free text for the seller. In Egypt, either language must be approved. Treat a missing Arabic title on noon as a visibility risk, not a formatting detail.
6. Check trust signals for that market: local currency, local payment methods, cash on delivery where relevant, delivery time and fee, returns address and cost, warranty, Arabic support, and WhatsApp contact where appropriate.
7. Check cultural and seasonal fit: imagery, claims, Ramadan, Eid, national days, White Friday, heat, voltage, sizing, and family or modesty expectations where relevant.
8. Score readiness from 0 to 100 using `references/checklist.md`. A deterministic helper is available at `scripts/score.py`.
9. End with three lists: fix before spending, fix next, and unknowns that need human local verification.

## Output

Use `templates/output.md`. Keep the free check to one page and one market unless the user asks for more.

Always include:

- Market, readiness score, and one-line verdict
- Top 3 conversion risks with page evidence
- Arabic search phrases, marked as hypotheses when unmeasured
- Brand-name Arabic check
- Payment, delivery, returns, and support gaps
- Fix-before-spending list

## Boundaries

- This free skill checks one page in one market. It is not a full market-entry plan.
- Do not provide legal, tax, customs, or regulatory advice as a licensed opinion. Flag the topic for qualified review.
- Do not fabricate consumer quotes, reviews, search volume, competitor prices, or creator rates.
- Do not recommend fake reviews, fake orders, spam outreach, or hiding paid promotion.
- For full keyword data, competitor tracking, country-specific Arabic copywriting, real user testing, creator or partner outreach, or human review, direct the user to contact the maintainer through a GitHub Issue titled `[Arabic Launch]`.
