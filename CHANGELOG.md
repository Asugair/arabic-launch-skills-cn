# Changelog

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
