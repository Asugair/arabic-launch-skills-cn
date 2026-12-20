# Agensi Distribution Package, Prepared, Not Submitted

Status: this file prepares a possible Agensi listing for the free Arabic Listing Checker. Nothing has been submitted to Agensi. No account action, draft, review, acceptance, or publication is claimed. Submission needs explicit maintainer approval first, and the package must be rebuilt from the published version, not from an unpublished development tree.

Platform requirements below were read from Agensi public docs on 2026-12-20 and must be rechecked at submission time, because marketplace rules change:

- https://www.agensi.io/learn/how-to-sell-skills-on-agensi
- https://www.agensi.io/docs/what-you-can-sell
- https://www.agensi.io/docs/submit-on-the-website
- https://www.agensi.io/docs/submit-from-your-agent

## Package contents

One skill, one ZIP, containing the skill folder only:

```text
arabic-listing-checker/
  SKILL.md
  references/
    markets.md
    arabic-language.md
    visual-check.md
    checklist.md
    markets/       one file per covered market
    platforms/     one file per platform
  templates/
    output.md
  examples/
    sample-check.md
  scripts/
    score.py
```

Before zipping: confirm every referenced file exists in the published tree, remove development notes and placeholder score numbers, and check the ZIP contains no secrets, no personal contact details, and no files outside the skill folder. The repository README, ROADMAP, CHANGELOG, and docs folder are not part of the skill ZIP unless Agensi rules at submission time say otherwise.

Known delivery caveat to verify before submitting: Agensi docs read on 2026-12-20 say skills are delivered through their agent connection and only SKILL.md and other text files reach buyers. Whether `scripts/score.py` can actually run in that environment is unverified. The skill already covers this: `SKILL.md` tells the agent to apply `references/checklist.md` manually and say so when local scripts cannot run. Confirm current behavior with Agensi docs or support at submission time, and state the result honestly in Technical details. Do not promise script execution that has not been verified.

## Listing fields, drafted

Field limits below follow the Agensi submit docs read on 2026-12-20: name up to 60 characters and unique on Agensi, summary up to 300 characters, 3 to 6 What it does items each starting with a verb, up to 3 categories, up to 10 tags. Listing text that buyers read must not link to other websites, so the copy below contains no external links. In particular, do not paste the GitHub repository link or the GitHub Issue contact route into the listing name, summary, description, FAQ, limitations, or support details.

### Name

Arabic Listing Checker for Arab Markets

Uniqueness on Agensi is unverified. Check name availability and near-duplicate listings before submitting.

### Summary

Check one product page for Saudi, UAE, or Egypt buyers: Arabic search phrases as hypotheses, brand name, payment, delivery, and trust gaps, with evidence.

### What it does

- Checks one product, store, or app page for one chosen Arab market: Saudi Arabia, the UAE, or Egypt
- Flags payment, delivery, information safety, and regulatory readiness blockers before any score
- Scores each checklist criterion from page evidence and reports evidence completeness separately from the readiness estimate
- Suggests Arabic search phrases as linguistic hypotheses, with no search volume or demand data claimed
- Checks brand name Arabic spelling and pronunciation risk, respecting an approved official Arabic name
- Lists prioritized fixes and what needs human local verification

### Who it is for

- Chinese cross-border sellers entering Saudi, UAE, or Egypt e-commerce who want a pre-launch page check inside their own agent
- Brands with ERP or AI bulk-translated Arabic who need to know whether one hero page actually fits local buyers
- Sellers on noon, Amazon, or an independent Arabic store deciding what to fix before spending on ads

### Description

Draft, no external links, ready to adapt at submission time:

The Arab market is not one market. Saudi Arabia, the UAE, and Egypt differ in dialect, payment, delivery, price sensitivity, and trust signals. Your agent can translate Arabic. It may not know what buyers in each market search, trust, or worry about before checkout.

Arabic Listing Checker runs inside your own AI agent. Give it one product, store, or app page, one target market, and the price, payment, delivery, and returns details shown to local buyers. It checks Arabic search language, brand name spelling and pronunciation, payment and delivery trust signals, consistency between language versions, and untranslated text left in product images when your agent can view them.

Every finding carries page evidence. Each checklist criterion is marked verified, partial, not met, unknown, or not applicable. The readiness estimate and evidence completeness are reported separately, and when evidence is too thin the score is withheld instead of invented. Payment, delivery, information safety, and regulatory blockers are named before the score, because a good number never overrides a blocker.

Suggested Arabic search phrases are linguistic hypotheses based on local buyer language. No search volume, demand, or ranking data sits behind them. The score is a preliminary estimate for prioritizing fixes, not a sales forecast.

Free scope: one page, one market, problem identification, first fixes, search phrase hypotheses, and cultural risk flags. This is not a bulk translation tool. Full rewrites, keyword bases, competitor and consumer research, human user testing, and market entry planning are separate human services.

### Tags, draft

arabic, localization, saudi arabia, uae, egypt, cross-border e-commerce, noon, amazon, listing check, chinese sellers

### Categories

To be chosen from the live Agensi category list at submission time, up to 3, first one decides the category page. Exact category names are not guessed here.

### Technical details

- Format: Agent Skills open format, SKILL.md with YAML frontmatter, supporting references, template, example, and a Python 3 scoring helper
- Runs in the buyer's own agent. No maintainer server, no separate sign-up, no access code
- Reads only material the buyer provides: page text or link, price, payment, delivery, returns, brand pronunciation, and images when the agent can view them
- No network access required by the skill itself. No secrets, no environment variable harvesting, no code downloaded at run time
- If the agent cannot run local scripts, the skill instructs it to apply the checklist manually and state that in the report
- Report language: Simplified Chinese by default, Arabic and English versions included in the template
- Compatibility: follows the Agent Skills format. End-to-end testing in specific agents must be listed only after it is actually done, with versions named. Do not claim tested compatibility that has not happened

### See it in action

To be filled with a real run before submitting: one real request and the full result, 700 or more characters per Agensi guidance. The repository sample check is a labeled fictional format example with score numbers intentionally blank until the scoring engine is merged and run. Do not submit it as a real result. Run the published skill on a real or clearly labeled example page, keep the numbers exactly as produced, and paste that session here.

### Logo and media

Not prepared yet. Agensi submit docs read on 2026-12-20 recommend a square logo at 512 by 512, up to 5 MB, with up to 6 screenshots and an optional video. Prepare these only after maintainer approval to submit. Screenshots must show real output, not mock numbers.

### Pricing

Free listing. No payout method is needed for a free skill per Agensi docs read on 2026-12-20. Paid human services stay outside this listing and must not be sold through listing copy that links elsewhere, per the no external links rule.

## Pre-submission checklist

- [ ] Maintainer explicitly approves Agensi submission, separately from GitHub publication
- [ ] Package rebuilt from the published skill version, all referenced files present, sample numbers verified by running the engine
- [ ] Agensi rules rechecked live: field limits, category names, name uniqueness, link rules, delivery format for scripts
- [ ] Script execution in the Agensi environment verified, or manual checklist fallback stated in Technical details
- [ ] Security self-check against the published scan points: file structure, file types, no dangerous commands, no secrets, no environment harvesting, network access declared honestly, no obfuscation, no prompt injection patterns
- [ ] Listing copy contains no external links and no unverified compatibility, sales, or demand claims
- [ ] Real example session pasted into See it in action, numbers exactly as produced
- [ ] Logo and screenshots prepared from real output
- [ ] Creator account and Creator Mode handled by the maintainer personally, including any identity or payout steps if pricing ever changes
