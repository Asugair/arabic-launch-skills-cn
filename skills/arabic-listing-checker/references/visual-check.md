# Visual Check: Product Images

Use this reference when the seller provides product images, image links the agent can actually open, or screenshots of the page.

## First rule: only claim what was seen

- If the agent viewed the images, the report says images were inspected and names what was checked.
- If the agent cannot view images, or the seller provided none, the report states plainly that images were not inspected. It does not claim an image check, does not guess image content from file names or alt text alone, and records every image criterion in `references/checklist.md` as `unknown`.
- Alt text, image file names, and the seller's description of an image are not the image. They can be checked as text, labeled as text, never as a visual finding.

## What to check in the images

### Untranslated Chinese text

- Chinese characters left in main images, detail images, size charts, packaging shots, or comparison tables. Name the image position, for example main image or third detail image, as evidence.
- Chinese text inside screenshots of an app, a certificate, or a test report shown as proof. A buyer who cannot read the proof does not receive the proof.
- Watermarks, shop names, or platform badges from a Chinese marketplace left visible in images reused for an Arab market page.

### Arabic inside images

- Arabic text in images must be connected, right to left, and readable at phone size. Broken letters, reversed lines, or tiny text are defects.
- Arabic in images must match the Arabic in the title and description: same product words, same brand spelling, same numbers.
- Check that image Arabic is real text the seller controls, not a machine overlay with spelling errors baked into the picture.

### Right-to-left layout

- Reading order in infographics: the first element a buyer sees should be the start of the message in right-to-left reading, not the end of a left-to-right layout flipped without thought.
- Arrows, progress steps, before and after pairs, and numbered steps must run in the direction an Arabic reader follows. A before and after pair in the wrong order makes the opposite claim.
- Tables inside images: column order, header placement, and number alignment must read correctly right to left.

### Size charts and specification graphics

- Size chart units and size systems must match what buyers in the target market use, and must match the text description exactly.
- Specification graphics must agree with the written specifications: capacity, dimensions, voltage, quantity, model code. Quote both values when they disagree.
- Compatibility graphics, for example which models or sizes fit, must not promise fits the text does not support.

### Consistency between images and description

- The product shown is the product described: color, count of pieces, included accessories, and variant. An image showing accessories that are not included, without a clear note, is a misleading-information finding.
- Claims printed on images, such as waterproof, medical, or ranking claims, need the same source support as claims in text. See `arabic-language.md` section 7.
- Price, discount, or delivery promises printed on images must match the current page offer. Stale promotional images are a trust defect.

### Cultural fit by category and market

Judge imagery against the chosen market and the category, using the market file in `markets/` as the standard. Do not apply one market's expectations to another.

- People, clothing, gestures, food, drink, and settings in images: flag anything that would read wrong, offensive, or simply foreign in a way that breaks trust for this category in this market.
- Seasonal imagery: Ramadan, Eid, national days, summer heat, and school season framing must match the season the page will actually sell in.
- Family and modesty expectations vary by category and market. Flag the specific image and the specific concern. Do not issue blanket rules about a whole market.
- When cultural fit is genuinely uncertain, record it as needing human local verification instead of guessing. Cultural judgment by a local reviewer is part of the paid human layer.

## How to record visual findings

For each image criterion, record the status from `SKILL.md` and the evidence: which image, what it shows, and why it matters to a buyer in the target market. When images were not inspected, every image criterion is `unknown`, evidence completeness reflects that, and the report says what the seller should provide for a visual check: the main image, detail images, and any size chart or specification graphic, as files or viewable links.
