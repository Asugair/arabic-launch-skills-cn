# App stores platform reference

Last verified: 2026-12-20. Scope: Apple App Store and Google Play store listing pages for an app aimed at Arabic speaking users. This file is not legal, privacy, payment, or app review advice. Search terms are hypotheses with no volume claim. No download or sales outcome is promised. Do not apply marketplace or storefront rules to app stores. The two stores are separated below because their localisation mechanics differ.

## Apple App Store

### Official language and listing requirements found

- Apple Developer Documentation states the App Store is available in 175 regions and 50 languages, and lists Arabic with locale shortcode ar-SA for App Store Connect API metadata. Source: Apple Developer Documentation, Managing metadata in your app by using locale shortcodes, last verified 2026-12-20: https://developer.apple.com/documentation/appstoreconnectapi/managing-metadata-in-your-app-by-using-locale-shortcodes
- Unverified in this check: which storefronts default to English (U.K.) with Arabic as an additional language, field character or byte limits, keyword rules, screenshot counts, and review guideline wording. Secondary sources agreed on several limits in December 2026, but this file did not open the governing App Store Connect Help pages. Human verification needed: read App Store Connect Help and App Review Guidelines inside the developer account before scoring a field length or keyword format as a failure.
- One Arabic localisation serving Saudi Arabia, UAE, and Egypt at once is a planning assumption to verify, not a fact scored here. Dialect words that fit one country may not fit another, so the Arabic name, subtitle, and screenshots need a named target country.
- Check on the page: does an Arabic localisation exist at all, is it written for a named Arabic speaking country, and are limits or rules being scored only where Apple documentation was actually opened?

### Platform features versus developer responsibilities

- Platform feature: Arabic metadata localisation support with ar-SA locale, and storefront language selection by Apple systems.
- Developer responsibility: Arabic app name, subtitle, keywords, description, promotional text, screenshots, preview text, support URL content, privacy policy language, and whether the app itself supports Arabic RTL interface. A translated store page over an English only app is a mismatch defect to flag.
- Platform feature: fallback to another localisation or primary language where Arabic is absent. Exact fallback order is unverified in this file.
- Developer responsibility: not assuming fallback equals Arabic presence. If Arabic users see English, the Arabic check fails on presence, whatever the fallback rule is.
- Check on the page: which text did the developer localise, which text fell back to English, and does the app interface shown in screenshots match the Arabic promise?

### Platform specific checks

- Name and subtitle: Arabic or consistent Latin brand plus Arabic descriptor, readable right to left, no reversed brand and descriptor order, candidate search words marked as hypotheses.
- Keywords field: not visible on the public page. Mark as unverified from a page check and ask the developer to confirm Arabic terms, brand spellings, and byte count in App Store Connect.
- Screenshots and previews: Arabic captions, Arabic app interface where claimed, right aligned text, numbers and prices in target currency, no English screenshot set reused under Arabic metadata.
- Description: clear standard Arabic, feature claims matching the app, subscription or in app purchase terms readable before download where shown.
- Support and privacy links: reachable, and language of the linked pages stated honestly.
- Check on the page: would an Arabic speaking user in the target country understand what the app does, what it costs, and whether the app itself works in Arabic, from the Arabic page alone?

## Google Play

### Official language and listing requirements found

- Google Play Console Help states developers can add translations for store listing page, app strings, or in app products, add them themselves, purchase and apply translations through Play Console, or opt in to automatic translation of app strings using Gemini. If a user language preference matches added translation languages, they see the translated version. Arabic is listed as ar among languages for adding own translations. Source: Google Play Console Help, Translate and localise your app, last verified 2026-12-20: https://support.google.com/googleplay/android-developer/answer/9844778?hl=en-GB&ref_topic=7071529
- Google states free machine translation is available for store listing and in app products in listed languages including Arabic, and warns these machine translations are not reviewed or approved by humans. Same source, last verified 2026-12-20.
- Google states if no translations are added or purchased, automated translations of the store listing will be available to users, with a notification and an option to view the default language. Same source, last verified 2026-12-20.
- Google states text translations without localised graphic assets leave graphic assets showing from the default language, and recommends custom store listings to differentiate by country or region rather than language. Same source, last verified 2026-12-20.
- Google states app strings translation using Gemini can override existing translations for selected languages, and RTL languages require the app to be RTL ready with layout adjustments and thorough testing. Same source, last verified 2026-12-20.
- Unverified: field character limits, custom store listing counts, paid translation pricing as a current quote, and search ranking weight of translated text. The help page opened states a paid translation starting price and timing, but this file does not rely on it for a budget. Human verification needed: read Play Console in the developer account before scoring limits or costs.
- Check on the page: is Arabic a developer added translation, a free machine translation, or only automated translation shown to users, and are screenshots localised or left in the default language?

### Platform features versus developer responsibilities

- Platform feature: translation management, free machine translation including Arabic, paid human translation ordering, automated listing translation for users, Gemini app strings translation, and custom store listings by country.
- Developer responsibility: Arabic title, short and full description, screenshots and graphic assets, in app product text, support and privacy pages, and RTL readiness of the app itself. Google machine output that the developer publishes is scored as developer copy, because Google warns it is not human reviewed.
- Platform feature: automated translation notice for untranslated listings.
- Developer responsibility: not presenting automated translation as an Arabic launch. Presence of a notice means Arabic localisation work is still missing.
- Check on the page: which Arabic text did the developer own and review, which text is machine or automated, and do graphics and app interface match the Arabic listing?

### Platform specific checks

- Title and short description: Arabic product noun or app purpose first, brand transliteration consistent, candidate search words marked as hypotheses. There is no separate public keyword field to inspect, so search words must sit naturally in visible text. Ranking effect is unverified.
- Full description: clear standard Arabic with country specific terms where needed, feature and subscription claims matching the app, no leftover English sections.
- Screenshots and feature graphic: Arabic captions and Arabic interface, right aligned text, target currency prices, no default language graphics under Arabic text.
- Custom store listing question: if Saudi Arabia, UAE, and Egypt need different dialect, currency, or offers, flag whether one Arabic translation is enough or country listings need human planning.
- Reviews: read Arabic reviews for RTL, payment, support language, and crash complaints. Do not treat rating as proof of localisation quality.
- Check on the page: would an Arabic speaking user in the target country understand purpose, cost, and Arabic support from the Arabic listing and screenshots alone, without relying on automated translation?

## Unverified items

- Apple field limits, keyword byte rule, storefront default languages, fallback order, and review outcomes: unverified. App Store Connect Help is the source to open.
- Google field limits, custom listing limits, translation prices, and ranking effects: unverified. Play Console is the source to open.
- Whether one Arabic localisation fits Saudi Arabia, UAE, and Egypt for this app category: needs native reviewer judgement per country.
- App review, privacy, payment, and regulated category rules: outside this listing check.

## Sources

- Apple Developer Documentation, Managing metadata in your app by using locale shortcodes, last verified 2026-12-20: https://developer.apple.com/documentation/appstoreconnectapi/managing-metadata-in-your-app-by-using-locale-shortcodes
- Google Play Console Help, Translate and localise your app, last verified 2026-12-20: https://support.google.com/googleplay/android-developer/answer/9844778?hl=en-GB&ref_topic=7071529
