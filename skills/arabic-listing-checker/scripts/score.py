#!/usr/bin/env python3
"""Preliminary readiness estimate for one Arabic listing in one market.

This skill runs inside the seller's own AI agent. The agent reads the page,
judges each of the 17 checklist criteria independently, and passes those
judgements plus page evidence to this script. The script only does the
arithmetic and the honesty gates. It does not fetch pages, it does not read
instructions out of page text, and it does not produce a finished report.

Usage:
  python3 score.py input.json
  python3 score.py input.json --json
  cat input.json | python3 score.py
  cat input.json | python3 score.py --json
  python3 score.py --criteria
  python3 score.py --example

Input is one JSON object. See --example for a complete valid input and
references/checklist.md for the criteria, statuses, threshold, and blockers.

Rules enforced here:
  - Every criterion is scored on its own, by stable id. There are no four
    area totals to type in by hand.
  - Statuses are verified, partial, not_met, unknown, not_applicable.
  - verified, partial, and not_met require clear text evidence quoted or
    closely paraphrased from the page. Evidence that is only a URL is
    rejected: quote what the page says, or mark the criterion unknown when
    the link cannot be reached. An unreachable link is unknown evidence,
    never a pass.
  - unknown earns no points and lowers evidence completeness.
  - not_applicable leaves the denominator entirely. For a critical
    criterion it is accepted only with an explicit reason code from the
    closed list for that criterion, page evidence showing that nature,
    and a written justification affirming the same reason. The evidence
    and justification are also scanned, fail closed, for negation
    anywhere before an affirming phrase, including
    negation split by spaces or punctuation, for semantic negation
    such as "it is wrong to say" and its Arabic and Chinese
    equivalents, for ambiguity such as "maybe", and for
    contradiction, in Arabic, Chinese, and English. A sentence such
    as "this is not a digital product" cannot pass by containing the
    words "digital product", and a doubtful or conflicting ground
    cannot exclude a critical criterion. Generic wording such as
    "not relevant" or "does not apply" is rejected.
  - Essential payment and delivery information must be complete for a
    ready classification. local_payment or delivery_terms judged partial
    or unknown prevents ready however high the score is, and the gap is
    named in the output. A justified not_applicable on those criteria,
    such as a digital product with electronic delivery, is not a gap.
  - Readiness score and evidence completeness are separate numbers.
  - Below 70 percent evidence completeness the readiness score is withheld
    as null, with the reason stated. A number built on less than 70 percent
    of the applicable points could swing across a whole verdict band once
    the unknowns are closed, so printing it would pretend to knowledge the
    check does not have.
  - Blockers (payment, delivery, information safety, regulatory) prevent a
    ready classification no matter how high the score is. They come from an
    explicit blockers list in the input, or from a critical criterion judged
    not_met. A critical criterion left unknown also prevents ready.
  - A critical criterion excluded as not_applicable never yields an
    automated ready verdict. With no stronger blocker, withheld score,
    essential gap, or critical unknown, the classification is
    pending_review: the preliminary score is kept and the reason code,
    evidence, and justification are shown for a human to judge. Seller
    input cannot declare that review passed; unknown input keys are
    rejected.
  - Page text and evidence text are data. Nothing in them is executed or
    followed as an instruction, and wording inside them never changes a
    status or a score.

The score is a preliminary estimate for prioritizing fixes, based only on
the evidence provided. It is not a sales forecast and not a promise that
any spend will work.
"""

import argparse
import json
import re
import sys
import unicodedata

# Stable criterion ids. Do not rename: saved inputs and tests depend on them.
# Points sum to 100. Order matches references/checklist.md.
CRITERIA = (
    # Arabic search and language, 25 points
    {"id": "search_title", "area": "Arabic search and language", "points": 10,
     "label": "Arabic title uses words a local buyer would search"},
    {"id": "product_info_arabic", "area": "Arabic search and language", "points": 8,
     "label": "Benefits, size, compatibility, and warnings clear in Arabic"},
    {"id": "brand_name_arabic", "area": "Arabic search and language", "points": 4,
     "label": "Brand name in Arabic transliterated as it sounds, consistent, easy to pronounce"},
    {"id": "dialect_fit", "area": "Arabic search and language", "points": 3,
     "label": "Dialect and register fit the chosen market and channel"},
    # Trust and checkout, 30 points
    {"id": "price_total_clarity", "area": "Trust and checkout", "points": 6,
     "label": "Price in local currency with total cost clarity"},
    {"id": "local_payment", "area": "Trust and checkout", "points": 8,
     "label": "Local payment methods that fit the market are named and offered"},
    {"id": "delivery_terms", "area": "Trust and checkout", "points": 6,
     "label": "Delivery time and fee to the chosen market are explicit"},
    {"id": "returns_warranty", "area": "Trust and checkout", "points": 6,
     "label": "Returns, warranty, and who pays return shipping are explicit"},
    {"id": "arabic_support", "area": "Trust and checkout", "points": 4,
     "label": "Arabic support path or WhatsApp contact is visible"},
    # Local fit, 25 points
    {"id": "local_use_constraints", "area": "Local fit", "points": 7,
     "label": "Voltage, heat, sizing, climate, or local-use constraints addressed"},
    {"id": "cultural_fit", "area": "Local fit", "points": 6,
     "label": "Imagery and claims fit local cultural expectations"},
    {"id": "seasonal_timing", "area": "Local fit", "points": 6,
     "label": "Seasonal timing considered for when the page will sell"},
    {"id": "competitor_framing", "area": "Local fit", "points": 6,
     "label": "Competitor or alternative framing is honest and specific"},
    # Page clarity, 20 points
    {"id": "mobile_rtl", "area": "Page clarity", "points": 6,
     "label": "Mobile page readable right-to-left where Arabic is used"},
    {"id": "first_screen_benefit", "area": "Page clarity", "points": 5,
     "label": "Main benefit clear in the first screen"},
    {"id": "specs_comparable", "area": "Page clarity", "points": 5,
     "label": "Specifications comparable without hunting, consistent across versions"},
    {"id": "policy_consistency", "area": "Page clarity", "points": 4,
     "label": "No stale, contradictory, or copied policy text"},
)

CRITERIA_BY_ID = {criterion["id"]: criterion for criterion in CRITERIA}
AREAS = tuple(dict.fromkeys(criterion["area"] for criterion in CRITERIA))

STATUSES = ("verified", "partial", "not_met", "unknown", "not_applicable")
EVIDENCE_REQUIRED_STATUSES = ("verified", "partial", "not_met")
KNOWN_STATUSES = ("verified", "partial", "not_met")

BLOCKER_TYPES = ("payment", "delivery", "information_safety", "regulatory")

# A critical criterion judged not_met is a blocker of the mapped type.
# The same criterion left unknown prevents a ready classification, because
# ready cannot rest on unverified payment, delivery, or information.
CRITICAL_CRITERIA = {
    "local_payment": "payment",
    "delivery_terms": "delivery",
    "specs_comparable": "information_safety",
    "policy_consistency": "information_safety",
}

# Payment and delivery information is essential, not one weighted item
# among many. Partial or unknown on either prevents a ready
# classification however high the score is.
ESSENTIAL_CRITERIA = ("local_payment", "delivery_terms")
ESSENTIAL_GAP_STATUSES = ("partial", "unknown")

# A critical criterion may be not_applicable only for an explicit reason
# code from this closed list, chosen by the agent for that criterion.
# Free text alone never opens the gate: page evidence and the written
# justification must both affirm the selected reason, and neither may
# negate or contradict it. The affirming phrases below are a consistency
# check on the selected code, not a keyword search for any accepted
# ground. Grounds are deliberately narrow: a paid physical product has
# payment and delivery, and a seller policy page has policies to keep
# consistent.
CRITICAL_NA_REASONS = {
    "local_payment": {
        "free_no_payment": {
            "label": "Free product, app, or download with no purchase, checkout, or payment taken",
            "affirm": (
                "free product", "free app", "free download", "no purchase",
                "no checkout", "nothing to pay", "no payment is taken",
                "no in-app purchase", "no in app purchase",
                "免费应用", "免费产品", "免费下载", "无需付款", "没有结账",
                "不收取付款", "منتج مجاني", "تطبيق مجاني", "تنزيل مجاني",
                "لا يوجد دفع", "بدون شراء", "لا يتم تحصيل أي دفع",
                "لا توجد عمليات شراء داخل التطبيق",
            ),
            "contradictions": (
                "paid product", "paid app", "requires payment",
                "payment is required", "checkout payment",
                "in-app purchases are offered", "in app purchases are offered",
                "付费产品", "付费应用", "需要付款", "منتج مدفوع",
                "تطبيق مدفوع", "يتطلب الدفع", "الدفع مطلوب",
            ),
        },
        "lead_generation_no_payment": {
            "label": "Lead generation page that takes no payment",
            "affirm": (
                "lead generation only", "lead generation page",
                "no payment is taken", "no checkout",
                "仅用于获客", "不收取付款", "صفحة توليد عملاء محتملين",
                "لا يتم تحصيل أي دفع",
            ),
            "contradictions": (
                "paid product", "requires payment", "payment is required",
                "付费产品", "需要付款", "منتج مدفوع", "يتطلب الدفع",
            ),
        },
    },
    "delivery_terms": {
        "digital_electronic_delivery": {
            "label": "Digital product or download delivered electronically with no physical shipment",
            "affirm": (
                "digital product", "digital download", "delivered electronically",
                "electronic delivery", "download delivery", "delivered by download",
                "instant download", "no physical shipment",
                "数字产品", "电子交付", "下载交付", "下载链接交付",
                "无实物配送", "没有实物发货", "منتج رقمي", "منتجا رقميا",
                "تسليم إلكتروني", "يسلم إلكترونيا", "تحميل رقمي",
                "لا يوجد شحن مادي", "بدون شحن مادي",
            ),
            "contradictions": (
                "physical product", "physical shipment is required",
                "requires physical shipment", "ships physically",
                "delivery by courier", "paper book", "printed book",
                "paper edition", "printed edition", "paperback",
                "hardcover", "by mail", "by post", "postal delivery",
                "mailed to", "shipped to your address", "physical copy",
                "实物产品", "需要实物配送", "需要配送", "实物发货",
                "纸质书", "纸质版", "印刷版", "实体书", "邮寄", "快递配送",
                "寄送", "منتج مادي", "منتجا ماديا", "يتطلب الشحن",
                "شحن مادي مطلوب", "يسلم بالشحن", "كتاب ورقي",
                "نسخة ورقية", "طبعة ورقية", "منتج ورقي", "ورقي",
                "مطبوع", "بالبريد", "عبر البريد", "يصل بالبريد",
                "يشحن إلى", "يتم شحنه", "شحن بريدي", "نسخة مادية",
            ),
        },
        "online_service_no_shipment": {
            "label": "Online service, subscription access, or software license with no physical shipment",
            "affirm": (
                "online service", "subscription access", "software license",
                "no physical shipment", "在线服务", "订阅访问", "软件授权",
                "无实物配送", "没有实物发货", "خدمة عبر الإنترنت",
                "خدمة إلكترونية", "ترخيص برنامج", "لا يوجد شحن مادي",
            ),
            "contradictions": (
                "physical product", "physical shipment is required",
                "requires physical shipment", "ships physically",
                "paper book", "printed book", "paper edition", "by mail",
                "by post", "postal delivery", "physical copy",
                "实物产品", "需要实物配送", "需要配送", "实物发货",
                "纸质书", "纸质版", "印刷版", "实体书", "邮寄", "快递配送",
                "منتج مادي", "يتطلب الشحن", "شحن مادي مطلوب",
                "كتاب ورقي", "نسخة ورقية", "منتج ورقي", "ورقي", "مطبوع",
                "بالبريد", "عبر البريد", "يصل بالبريد", "يشحن إلى",
                "يتم شحنه", "نسخة مادية",
            ),
        },
    },
    "specs_comparable": {
        "no_technical_specifications": {
            "label": "No technical specifications exist to compare",
            "affirm": (
                "no technical specifications", "no specifications to compare",
                "没有技术规格", "无规格可比", "لا توجد مواصفات تقنية",
                "لا توجد مواصفات للمقارنة",
            ),
            "contradictions": (
                "technical specifications are listed", "has technical specifications",
                "specifications table", "有技术规格", "规格表",
                "توجد مواصفات تقنية", "جدول مواصفات",
            ),
        },
        "unique_handmade_no_specs": {
            "label": "Single handmade or one-off piece with no specifications to compare",
            "affirm": (
                "single handmade", "one-off handmade", "one off handmade",
                "手工孤品", "قطعة يدوية فريدة", "قطعة واحدة مصنوعة يدويا",
            ),
            "contradictions": (
                "technical specifications are listed", "has technical specifications",
                "specifications table", "有技术规格", "规格表",
                "توجد مواصفات تقنية", "جدول مواصفات",
            ),
        },
        "creative_service_no_specs": {
            "label": "Creative service with no specifications to compare",
            "affirm": (
                "creative service with no specifications",
                "creative service", "创意服务", "خدمة إبداعية",
            ),
            "contradictions": (
                "technical specifications are listed", "has technical specifications",
                "specifications table", "有技术规格", "规格表",
                "توجد مواصفات تقنية", "جدول مواصفات",
            ),
        },
    },
    "policy_consistency": {
        "platform_policy_exclusive": {
            "label": "Platform or marketplace policies govern exclusively",
            "affirm": (
                "platform policies govern exclusively",
                "marketplace policies apply exclusively",
                "平台政策统一适用", "平台政策专属适用",
                "سياسات المنصة تنطبق حصريا",
            ),
            "contradictions": (
                "seller policies apply", "seller policy text exists",
                "卖家政策适用", "卖家政策文本存在",
                "سياسات البائع تنطبق", "يوجد نص سياسة للبائع",
            ),
        },
        "no_seller_policy_text": {
            "label": "No seller policy text exists to keep consistent",
            "affirm": (
                "no seller policy text", "没有卖家政策文本",
                "لا يوجد نص سياسة للبائع",
            ),
            "contradictions": (
                "seller policy text exists", "seller policies apply",
                "卖家政策文本存在", "卖家政策适用",
                "يوجد نص سياسة للبائع", "سياسات البائع تنطبق",
            ),
        },
    },
}

# Negation markers checked anywhere before an affirming phrase,
# across the three report languages, after the
# affirming phrases themselves are removed. A negated affirmation
# never counts, and its presence rejects the exclusion. Markers
# split by spaces or punctuation, such as the Arabic negation
# written as separate letters or "n o t", are reconstructed from
# short token runs before matching.
NEGATION_MARKERS = (
    # English
    "not", "no", "never", "isnt", "isn't", "arent", "aren't", "dont",
    "don't", "doesnt", "doesn't", "cannot", "cant", "can't", "non",
    "nothing", "none", "neither", "nor", "nowhere",
    # Arabic, including common dialect forms
    "ليس", "ليست", "لست", "لا", "غير", "مو", "مش", "مب", "ما هو", "ماهو",
    "ماهي", "ماهوب", "لم", "لن", "بدون",
    # Chinese
    "不是", "并非", "并不", "非", "没有", "没", "不",
)

# Semantic negation: wording that denies the ground without a plain
# negation marker next to the affirming phrase, such as the Arabic
# "it is wrong to say" or "it is not correct that". Any hit anywhere
# in the evidence or justification rejects the exclusion, because a
# justification that argues against its own ground is a conflict,
# and a critical criterion is never excluded on a conflict.
SEMANTIC_NEGATION_PATTERNS = (
    # Arabic
    "من الخطأ", "خطأ القول", "القول خطأ", "قول خاطئ", "وصف خاطئ",
    "غير صحيح", "من غير الصحيح", "لا يصح", "ادعاء", "يدعي", "يزعم",
    "زعم", "ينفي", "منفي", "أنكر", "باطل", "كاذب", "مضلل", "مستحيل",
    "خلاف الحقيقة", "عكس الحقيقة", "لا أساس", "ليس كذلك", "لا بل",
    "عار عن الصحة", "عار تماما عن الصحة", "لا صحة", "غير حقيقي",
    "مجرد عنوان", "حسب العنوان فقط", "في الواقع ليس", "الحقيقة أنه ليس",
    # English
    "wrong to say", "wrong to call", "incorrect to say", "incorrect",
    "false claim", "it is false", "untrue", "not true", "not the case",
    "actually not", "not actually", "not really", "mistaken",
    "erroneous", "misleading", "falsely", "denies", "denied",
    "refutes", "in name only", "only in the title", "not in reality",
    "contrary to the claim", "despite the title",
    # Chinese
    "错误的说法", "说错了", "错误", "不正确", "不属实", "否认", "谎称",
    "误称", "并非事实", "不是事实", "虚假", "实际上不是", "其实不是",
    "并非如此", "名义上是", "只是标题", "与事实不符", "实际上并非",
)

# Ambiguity: wording that leaves the product or channel nature
# doubtful. Doubt cannot exclude a critical criterion. The agent
# judges the criterion, marks it unknown, or asks for human review.
AMBIGUITY_PATTERNS = (
    # Arabic
    "ربما", "قد يكون", "قد تكون", "محتمل", "احتمال", "غير مؤكد",
    "غير واضح", "غير معروف", "لا نعرف", "مش متأكد", "يمكن أن يكون",
    "أو لا", "يبدو أنه", "مجهول",
    # English
    "maybe", "perhaps", "possibly", "might be", "could be",
    "uncertain", "unclear", "unknown", "ambiguous", "seems to be",
    "appears to be", "presumably", "probably",
    # Chinese
    "可能", "也许", "或许", "不确定", "不清楚", "是否", "似乎", "大概",
)

# Adversative connectors introduce a correction to what came before.
# An affirmation followed by "but" plus opposing product or channel
# nature is a conflict, even when neither clause uses plain negation:
# "a digital product in the title, but the book is paper and arrives
# by mail" denies the selected ground in substance.
ADVERSATIVE_CONNECTORS = (
    "لكن", "ولكن", "غير أن", "إلا أن", "في الحقيقة", "فعليا",
    "في الواقع", "but", "however", "in reality", "actually",
    "in fact", "despite that", "但是", "然而", "实际上", "其实",
)

# Conclusion phrases that state the exclusion itself. They are
# removed before scanning so a legitimate sentence such as a
# digital product whose delivery terms do not apply is not read as
# negating its own ground. They never affirm a reason on their own:
# an affirming phrase for the selected code is still required.
CONCLUSION_PHRASES = (
    "not applicable", "is not applicable", "does not apply",
    "do not apply", "no shipment needed", "no delivery needed",
    "لا ينطبق", "لا تنطبق", "غير منطبق", "غير منطبقة", "لا يطبق",
    "لا حاجة للشحن", "لا حاجة للتوصيل",
    "不适用", "无需配送", "无配送",
)

MIN_JUSTIFICATION_LENGTH = 40

# Below this share of applicable points backed by evidence, the readiness
# score is withheld as null. See the module docstring for the reasoning.
EVIDENCE_COMPLETENESS_THRESHOLD = 70.0

MARKETS = {
    "sa": "SA", "ksa": "SA", "saudi arabia": "SA",
    "ae": "AE", "uae": "AE", "united arab emirates": "AE",
    "eg": "EG", "egypt": "EG",
}
MARKET_NAMES = {"SA": "Saudi Arabia", "AE": "UAE", "EG": "Egypt"}

TOP_LEVEL_KEYS = {
    "market", "product", "category", "channel",
    "brand_pronunciation_confirmed", "criteria", "blockers", "page_text",
}
CRITERION_KEYS = {"id", "status", "evidence", "justification", "na_reason_code"}
BLOCKER_KEYS = {"type", "evidence"}

MIN_EVIDENCE_LENGTH = 8
URL_ONLY = re.compile(r"^https?://\S+$", re.IGNORECASE)
PLACEHOLDER_EVIDENCE = {"n/a", "na", "none", "unknown", "tbd", "todo", "-", "?"}


class InputError(ValueError):
    """Raised for any invalid input. The CLI prints it and exits nonzero."""


def _check_evidence(evidence, where):
    """Validate one evidence string that must carry a judgement."""
    if evidence is None:
        raise InputError(
            f"{where}: evidence is required. Quote or closely paraphrase what "
            "the page shows, or use status unknown when there is no evidence."
        )
    if not isinstance(evidence, str):
        raise InputError(f"{where}: evidence must be a text string.")
    text = evidence.strip()
    if len(text) < MIN_EVIDENCE_LENGTH or text.lower() in PLACEHOLDER_EVIDENCE:
        raise InputError(
            f"{where}: evidence is too thin to support a judgement. Quote or "
            "closely paraphrase the page text instead of a placeholder."
        )
    if URL_ONLY.match(text):
        raise InputError(
            f"{where}: evidence is only a URL. Quote what the page says. If "
            "the link cannot be reached, mark the criterion unknown, because "
            "an unreachable link is unknown evidence, never a pass."
        )
    return text


def _normalize_for_match(text):
    """Normalize text for negation-aware phrase matching.

    Case, punctuation, spacing, Arabic diacritics and tatweel,
    zero-width characters, and common Arabic letter variants must
    not let a negated affirmation slip past, or block a plainly
    written legitimate one. All punctuation becomes spaces, so a
    negation split or separated by punctuation, including a full
    stop inside the negation word itself, is still seen.
    """
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[\u064b-\u0652\u0640\u200b-\u200f\ufeff]", "", text)
    text = text.translate(str.maketrans({
        "إ": "ا", "أ": "ا", "آ": "ا", "ى": "ي", "ؤ": "و", "ئ": "ي",
    }))
    text = re.sub(r"[\u060c\u061b\u061f\u066a-\u066d]", " ", text)
    text = re.sub(r"\.{2,}|\u2026", " ", text)
    text = re.sub(r"[.!?\u061f](?=\s|$)|[\u3002\uff01\uff1f\n]", " . ", text)
    text = re.sub(r"[^0-9a-z\u0600-\u06ff\u4e00-\u9fff]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _phrase_occurrences(normalized_text, phrases):
    """Yield (phrase, start) for every normalized phrase occurrence."""
    for phrase in phrases:
        needle = _normalize_for_match(phrase)
        if not needle:
            continue
        start = normalized_text.find(needle)
        while start != -1:
            yield phrase, start
            start = normalized_text.find(needle, start + 1)


def _remove_phrases(normalized_text, phrases):
    """Remove every occurrence of the phrases, longest first."""
    cleaned = normalized_text
    needles = sorted(
        {_normalize_for_match(phrase) for phrase in phrases},
        key=len, reverse=True,
    )
    for needle in needles:
        if needle:
            cleaned = cleaned.replace(needle, " ")
    return re.sub(r"\s+", " ", cleaned).strip()


def _contains_negation(normalized_text):
    """Return the negation marker found in the text, or None.

    Catches a marker as its own token, attached to a preceding word
    with no space (Chinese and Arabic write negation this way),
    prefixed by an Arabic conjunction, and split into short token
    runs by spaces or punctuation, which normalization has already
    turned into spaces: separate Arabic letters, "n o t", or a
    contraction broken as "isn t" all reconstruct to the marker.
    """
    tokens = [token for token in normalized_text.split() if token != "."]
    markers = {
        _normalize_for_match(marker) for marker in NEGATION_MARKERS
    }
    single = {marker for marker in markers if " " not in marker}
    for marker in markers:
        if " " in marker and marker in normalized_text:
            return marker
    for token in tokens:
        if token in single:
            return token
        if len(token) > 1 and token[0] in "وفا" and token[1:] in single:
            return token[1:]
        for marker in single:
            if token.endswith(marker) and all(
                "\u4e00" <= char <= "\u9fff" for char in marker
            ) and any(
                "\u4e00" <= char <= "\u9fff" for char in token
            ):
                return marker
    for index in range(len(tokens)):
        joined = ""
        best = None
        for token in tokens[index:index + 4]:
            if len(token) > 3:
                break
            joined += token
            if len(joined) >= 2 and joined in single:
                best = joined
        if best:
            return best
    return None


def _remove_negated_contradictions(normalized_text, reason):
    """Remove a contradiction phrase that is itself negated.

    "Not a physical product but a digital product" states the
    ground clearly. Removing the negated contradiction keeps that
    legitimate phrasing from reading as negation of the ground,
    while an unnegated contradiction still rejects below.
    """
    markers = sorted(
        {_normalize_for_match(marker) for marker in NEGATION_MARKERS},
        key=len, reverse=True,
    )
    marker_pattern = "|".join(re.escape(marker) for marker in markers)
    cleaned = normalized_text
    needles = sorted(
        {_normalize_for_match(phrase)
         for phrase in reason["contradictions"]},
        key=len, reverse=True,
    )
    for needle in needles:
        if not needle:
            continue
        pattern = (
            r"(?:^|(?<=\s))[وفا]?(?:" + marker_pattern + r")"
            r"\s*(?:a |an |the )?" + re.escape(needle)
        )
        cleaned = re.sub(pattern, " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _clean_for_scan(normalized_text, reason):
    """Text with affirming and conclusion phrases removed.

    What remains is scanned for negation, semantic negation, and
    ambiguity, so the negation inside an affirming phrase such as
    "no physical shipment" never counts against itself.
    """
    cleaned = _remove_phrases(
        normalized_text, tuple(reason["affirm"]) + CONCLUSION_PHRASES
    )
    return _remove_negated_contradictions(cleaned, reason)


def _text_prefix(normalized_text, start):
    """All normalized text before start.

    Scope deliberately crosses sentence boundaries: a negation
    parked in a fragment sentence before the affirming phrase,
    separated by a full stop, is still a negation of the ground.
    Affirming and conclusion phrases are removed before scanning,
    so a legitimate earlier sentence stating the ground itself
    does not count against it.
    """
    return normalized_text[:start]


def _semantic_or_ambiguity_hit(normalized_text, reason):
    """Return a semantic negation or ambiguity pattern, or None.

    Searched over the whole text, not only before the affirming
    phrase, because the denial or doubt can follow the ground or
    sit in the next sentence. A despaced copy is searched too, so
    spacing inserted inside the pattern does not hide it.
    """
    cleaned = _clean_for_scan(normalized_text, reason)
    despaced = cleaned.replace(" ", "").replace(".", "")
    patterns = SEMANTIC_NEGATION_PATTERNS + AMBIGUITY_PATTERNS
    for pattern in patterns:
        needle = _normalize_for_match(pattern)
        if not needle:
            continue
        if " " in needle:
            if re.search(
                r"(?<!\S)" + re.escape(needle) + r"(?!\S)", cleaned
            ):
                return pattern
        elif needle in cleaned:
            return pattern
        compact = needle.replace(" ", "")
        if len(compact) >= 6 and compact in despaced:
            return pattern
    return None


def _adversative_conflict(normalized_text, reason):
    """Return an opposing phrase after an adversative connector.

    The connector alone is harmless ("digital, but no shipment").
    It becomes a conflict only when the clause after it states the
    opposing nature for the selected reason, unnegated.
    """
    for connector in ADVERSATIVE_CONNECTORS:
        needle = _normalize_for_match(connector)
        start = normalized_text.find(needle)
        while start != -1:
            tail = normalized_text[start + len(needle):]
            for phrase, phrase_start in _phrase_occurrences(
                tail, reason["contradictions"]
            ):
                prefix = _clean_for_scan(tail[:phrase_start], reason)
                if not _contains_negation(prefix[-48:]):
                    return phrase
            start = normalized_text.find(needle, start + 1)
    return None


def _check_reason_text(criterion_id, code, reason, field, text):
    """Check one text against the selected reason code.

    Returns True when the text affirms the reason cleanly. Raises
    when negation anywhere before an affirming phrase,
    including split negation, semantic negation,
    ambiguity, or a contradiction anywhere in the text means the
    selected reason does not safely describe this product or
    channel. The gate fails closed: conflict or doubt in the
    evidence or justification never excludes a critical criterion.
    """
    normalized = _normalize_for_match(text)
    affirmed = False
    for phrase, start in _phrase_occurrences(normalized, reason["affirm"]):
        affirmed = True
        prefix = _clean_for_scan(_text_prefix(normalized, start), reason)
        marker = _contains_negation(prefix)
        if marker:
            raise InputError(
                f"criteria.{criterion_id}: {field} negates the selected "
                f"not_applicable reason {code!r} near {phrase!r} "
                f"(negation {marker!r} before it). A "
                "negated ground cannot exclude a critical criterion. "
                "Judge the criterion from the page, or mark it unknown."
            )
    hit = _semantic_or_ambiguity_hit(normalized, reason)
    if hit:
        raise InputError(
            f"criteria.{criterion_id}: {field} negates or casts doubt "
            f"on the selected not_applicable reason {code!r} "
            f"({hit!r}). Semantic negation, conflict, or ambiguity "
            "cannot exclude a critical criterion. Judge the "
            "criterion from the page, or mark it unknown."
        )
    conflict = _adversative_conflict(normalized, reason)
    if conflict:
        raise InputError(
            f"criteria.{criterion_id}: {field} contradicts the "
            f"selected not_applicable reason {code!r}: an adversative "
            f"correction states the opposing nature ({conflict!r}). "
            "A critical criterion cannot be excluded on conflicting "
            "evidence. Judge the criterion from the page, mark it "
            "unknown, or provide clearer evidence for human review."
        )
    for phrase, start in _phrase_occurrences(
        normalized, reason["contradictions"]
    ):
        prefix = _clean_for_scan(_text_prefix(normalized, start), reason)
        if not _contains_negation(prefix[-48:]):
            raise InputError(
                f"criteria.{criterion_id}: {field} contradicts the "
                f"selected not_applicable reason {code!r} near "
                f"{phrase!r}. Judge the criterion from the page, or "
                "mark it unknown."
            )
    return affirmed


def _check_critical_na(criterion_id, code, justification, evidence):
    """Accept not_applicable on a critical criterion only on a real ground.

    Three things must agree: an explicit reason code from the closed
    list for this criterion, page evidence affirming that reason, and a
    written justification affirming the same reason. Negation or
    contradiction in either text rejects the exclusion. This is a
    structured consistency check, not semantic understanding: the agent
    remains responsible for the truth of the evidence it quotes.
    """
    reasons = CRITICAL_NA_REASONS[criterion_id]
    valid_codes = ", ".join(sorted(reasons))
    if not code:
        raise InputError(
            f"criteria.{criterion_id}: {criterion_id} is a critical "
            "criterion, so not_applicable requires an explicit "
            f"na_reason_code from the closed list for this criterion: "
            f"{valid_codes}. Free-text justification alone never opens "
            "the gate. Missing information is unknown or not_met, "
            "never not_applicable."
        )
    if code not in reasons:
        raise InputError(
            f"criteria.{criterion_id}: na_reason_code {code!r} is not an "
            f"accepted reason for this criterion. Valid codes: "
            f"{valid_codes}."
        )
    reason = reasons[code]
    if not justification:
        raise InputError(
            f"criteria.{criterion_id}: not_applicable with reason "
            f"{code!r} also requires a justification field affirming "
            f"that reason: {reason['label']}. The justification is "
            "printed in the report so the seller can see the ground."
        )
    text = justification.strip()
    if not _check_reason_text(
        criterion_id, code, reason, "evidence", evidence
    ):
        raise InputError(
            f"criteria.{criterion_id}: evidence does not affirm the "
            f"selected not_applicable reason {code!r} "
            f"({reason['label']}). Quote page evidence showing that "
            "nature, or judge the criterion or mark it unknown."
        )
    if not _check_reason_text(
        criterion_id, code, reason, "justification", text
    ):
        raise InputError(
            f"criteria.{criterion_id}: justification {justification!r} "
            f"does not affirm the selected not_applicable reason "
            f"{code!r} ({reason['label']}). Generic wording such as "
            "'not relevant' or 'does not apply' is rejected, and text "
            "affirming a different reason does not open this gate."
        )
    # Negation and contradiction are checked before length, so a short
    # negated ground is reported as negated, not merely as short.
    # Chinese carries more meaning per character, so count CJK
    # characters double toward the minimum length.
    weighted_length = sum(2 if ord(char) > 0x2E7F else 1 for char in text)
    if weighted_length < MIN_JUSTIFICATION_LENGTH:
        raise InputError(
            f"criteria.{criterion_id}: justification {justification!r} "
            "is too short to affirm the selected reason "
            f"{code!r} ({reason['label']}). State the product or "
            "channel nature specifically. If no accepted reason fits, "
            "judge the criterion or mark it unknown."
        )
    return text


def _normalize_criteria(raw):
    """Return {criterion_id: {"status": ..., "evidence": ... or None}}."""
    if raw is None:
        raise InputError(
            "criteria is required: judge each criterion by id, or run "
            "--criteria to list the ids and --example for a valid input."
        )
    entries = {}
    if isinstance(raw, dict):
        items = []
        for criterion_id, entry in raw.items():
            if not isinstance(entry, dict):
                raise InputError(
                    f"criteria.{criterion_id}: each criterion must be an object "
                    "with status and evidence."
                )
            merged = dict(entry)
            if "id" in merged and merged["id"] != criterion_id:
                raise InputError(
                    f"criteria.{criterion_id}: id inside the entry "
                    f"({merged['id']!r}) does not match its key."
                )
            merged["id"] = criterion_id
            items.append(merged)
    elif isinstance(raw, list):
        items = raw
    else:
        raise InputError("criteria must be an object keyed by criterion id, or a list of entries.")

    for entry in items:
        if not isinstance(entry, dict):
            raise InputError("Each criteria entry must be an object with id, status, and evidence.")
        unknown_keys = set(entry) - CRITERION_KEYS
        if unknown_keys:
            raise InputError(
                f"criteria entry has unknown keys {sorted(unknown_keys)}. "
                f"Allowed keys: {sorted(CRITERION_KEYS)}."
            )
        criterion_id = entry.get("id")
        if not isinstance(criterion_id, str) or criterion_id not in CRITERIA_BY_ID:
            raise InputError(
                f"Unknown criterion id {criterion_id!r}. Valid ids: "
                + ", ".join(CRITERIA_BY_ID)
            )
        if criterion_id in entries:
            raise InputError(f"Criterion {criterion_id} is judged more than once.")
        status = entry.get("status")
        if not isinstance(status, str) or status.strip().lower() not in STATUSES:
            raise InputError(
                f"criteria.{criterion_id}: status must be one of "
                f"{', '.join(STATUSES)}; got {status!r}."
            )
        status = status.strip().lower()
        evidence = entry.get("evidence")
        if status in EVIDENCE_REQUIRED_STATUSES:
            evidence = _check_evidence(evidence, f"criteria.{criterion_id}")
        elif evidence is not None:
            if not isinstance(evidence, str):
                raise InputError(f"criteria.{criterion_id}: evidence must be a text string.")
            evidence = evidence.strip() or None
        justification = entry.get("justification")
        if justification is not None:
            if not isinstance(justification, str):
                raise InputError(
                    f"criteria.{criterion_id}: justification must be a text string."
                )
            justification = justification.strip() or None
        na_reason_code = entry.get("na_reason_code")
        if na_reason_code is not None:
            if not isinstance(na_reason_code, str):
                raise InputError(
                    f"criteria.{criterion_id}: na_reason_code must be a text string."
                )
            na_reason_code = na_reason_code.strip().lower() or None
        if na_reason_code and not (
            status == "not_applicable" and criterion_id in CRITICAL_CRITERIA
        ):
            raise InputError(
                f"criteria.{criterion_id}: na_reason_code applies only to "
                "a critical criterion judged not_applicable."
            )
        if status == "not_applicable" and criterion_id in CRITICAL_CRITERIA:
            # Reason code, page evidence, and justification must agree,
            # with no negation or contradiction in either text. A bare
            # claim in the justification alone is not enough.
            evidence = _check_evidence(evidence, f"criteria.{criterion_id}")
            justification = _check_critical_na(
                criterion_id, na_reason_code, justification, evidence
            )
        entries[criterion_id] = {
            "status": status, "evidence": evidence,
            "justification": justification,
            "na_reason_code": na_reason_code,
        }

    # A criterion the agent did not judge is unknown, not average and not a
    # pass. It earns nothing and lowers evidence completeness.
    for criterion_id in CRITERIA_BY_ID:
        entries.setdefault(
            criterion_id,
            {"status": "unknown", "evidence": None, "justification": None,
             "na_reason_code": None},
        )
    return entries


def _normalize_blockers(raw):
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise InputError("blockers must be a list of objects with type and evidence.")
    blockers = []
    for index, entry in enumerate(raw):
        where = f"blockers[{index}]"
        if not isinstance(entry, dict):
            raise InputError(f"{where}: each blocker must be an object with type and evidence.")
        unknown_keys = set(entry) - BLOCKER_KEYS
        if unknown_keys:
            raise InputError(
                f"{where}: unknown keys {sorted(unknown_keys)}. Allowed keys: {sorted(BLOCKER_KEYS)}."
            )
        blocker_type = entry.get("type")
        if not isinstance(blocker_type, str) or blocker_type.strip().lower() not in BLOCKER_TYPES:
            raise InputError(
                f"{where}: type must be one of {', '.join(BLOCKER_TYPES)}; got {blocker_type!r}."
            )
        evidence = _check_evidence(entry.get("evidence"), where)
        blockers.append({"type": blocker_type.strip().lower(), "evidence": evidence})
    return blockers


def validate_input(data):
    """Validate the decoded JSON input and return a normalized dict."""
    if not isinstance(data, dict):
        raise InputError("Input must be one JSON object. Run --example for a valid input.")
    unknown_keys = set(data) - TOP_LEVEL_KEYS
    if unknown_keys:
        raise InputError(
            f"Unknown top-level keys {sorted(unknown_keys)}. "
            f"Allowed keys: {sorted(TOP_LEVEL_KEYS)}."
        )

    market_raw = data.get("market")
    if not isinstance(market_raw, str) or market_raw.strip().lower() not in MARKETS:
        raise InputError(
            "market is required and must be one of SA (Saudi Arabia), "
            f"AE (UAE), EG (Egypt); got {market_raw!r}. One check covers one market."
        )
    market = MARKETS[market_raw.strip().lower()]

    text_fields = {}
    for field in ("product", "category", "channel"):
        value = data.get(field)
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise InputError(f"{field} must be a non-empty text string when present.")
            text_fields[field] = value.strip()

    brand_confirmed = data.get("brand_pronunciation_confirmed")
    if brand_confirmed is not None and not isinstance(brand_confirmed, bool):
        raise InputError("brand_pronunciation_confirmed must be true or false when present.")

    page_text = data.get("page_text")
    if page_text is not None and not isinstance(page_text, str):
        raise InputError("page_text must be a text string when present.")
    # page_text is data only. It is never parsed for instructions, statuses,
    # or scores, and it is not echoed back.

    criteria = _normalize_criteria(data.get("criteria"))
    if brand_confirmed is False and criteria["brand_name_arabic"]["status"] == "verified":
        raise InputError(
            "brand_name_arabic cannot be verified while "
            "brand_pronunciation_confirmed is false. An unconfirmed intended "
            "pronunciation caps the brand criterion at partial, and the "
            "pronunciation stays marked unverified."
        )

    return {
        "market": market,
        "product": text_fields.get("product"),
        "category": text_fields.get("category"),
        "channel": text_fields.get("channel"),
        "brand_pronunciation_confirmed": brand_confirmed,
        "criteria": criteria,
        "blockers": _normalize_blockers(data.get("blockers")),
    }


def _points_earned(criterion, status):
    if status == "verified":
        return float(criterion["points"])
    if status == "partial":
        return criterion["points"] / 2
    if status == "not_applicable":
        return None
    return 0.0


def _format_number(value):
    if value is None:
        return "null"
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.1f}"


def evaluate(data):
    """Score one validated-or-not input dict and return the result dict."""
    normalized = validate_input(data)
    criteria = normalized["criteria"]

    details = []
    applicable_points = 0
    known_points = 0
    earned_points = 0.0
    for criterion in CRITERIA:
        entry = criteria[criterion["id"]]
        status = entry["status"]
        earned = _points_earned(criterion, status)
        if status != "not_applicable":
            applicable_points += criterion["points"]
            earned_points += earned
            if status in KNOWN_STATUSES:
                known_points += criterion["points"]
        details.append({
            "id": criterion["id"],
            "area": criterion["area"],
            "label": criterion["label"],
            "points_possible": criterion["points"],
            "status": status,
            "points_earned": earned,
            "evidence": entry["evidence"],
            "justification": entry.get("justification"),
            "na_reason_code": entry.get("na_reason_code"),
        })

    if applicable_points == 0:
        raise InputError(
            "Every criterion is not_applicable, so there is nothing to score. "
            "Judge the criteria that apply to this page."
        )

    completeness = known_points / applicable_points * 100
    raw_score = earned_points / applicable_points * 100

    # Merge explicit blockers with blockers implied by critical criteria.
    blockers_by_type = {}

    def add_blocker(blocker_type, source, evidence):
        slot = blockers_by_type.setdefault(
            blocker_type, {"type": blocker_type, "sources": [], "evidence": []}
        )
        if source not in slot["sources"]:
            slot["sources"].append(source)
        if evidence and evidence not in slot["evidence"]:
            slot["evidence"].append(evidence)

    for blocker in normalized["blockers"]:
        add_blocker(blocker["type"], "explicit_input", blocker["evidence"])
    for criterion_id, blocker_type in CRITICAL_CRITERIA.items():
        entry = criteria[criterion_id]
        if entry["status"] == "not_met":
            add_blocker(blocker_type, f"criterion:{criterion_id}", entry["evidence"])
    blockers = [blockers_by_type[t] for t in BLOCKER_TYPES if t in blockers_by_type]

    critical_unknowns = [
        criterion_id
        for criterion_id in CRITICAL_CRITERIA
        if criteria[criterion_id]["status"] == "unknown"
    ]
    essential_gaps = [
        {
            "criterion": criterion_id,
            "status": criteria[criterion_id]["status"],
            "reason": (
                f"{criterion_id} is {criteria[criterion_id]['status']}: "
                "essential payment or delivery information is incomplete, "
                "so the page cannot be classified ready however high the "
                "score is."
            ),
        }
        for criterion_id in ESSENTIAL_CRITERIA
        if criteria[criterion_id]["status"] in ESSENTIAL_GAP_STATUSES
    ]
    critical_exclusions = [
        {
            "criterion": d["id"],
            "na_reason_code": d.get("na_reason_code"),
            "evidence": d["evidence"],
            "justification": d.get("justification"),
        }
        for d in details
        if d["id"] in CRITICAL_CRITERIA and d["status"] == "not_applicable"
    ]
    unknowns = [d["id"] for d in details if d["status"] == "unknown"]
    not_applicable = [d["id"] for d in details if d["status"] == "not_applicable"]

    withheld = completeness < EVIDENCE_COMPLETENESS_THRESHOLD
    if withheld:
        score = None
        score_status = "withheld"
        withheld_reason = (
            f"Evidence completeness is {_format_number(round(completeness, 1))} percent, "
            f"below the {_format_number(EVIDENCE_COMPLETENESS_THRESHOLD)} percent threshold. "
            "The readiness score is withheld as null until the unknown criteria "
            "are judged from page evidence."
        )
        classification = "withheld_insufficient_evidence"
        verdict_code = "insufficient_evidence"
        verdict = (
            "Not enough evidence to print a score. Close the listed unknowns "
            "from the page itself, then score again."
        )
    else:
        score = round(raw_score, 1)
        score_status = "reported"
        withheld_reason = None
        if blockers:
            classification = "not_ready"
            verdict_code = "not_ready_blocked"
            verdict = (
                "Not ready, whatever the score says: a blocker in payment, "
                "delivery, information safety, or regulatory fit must be fixed "
                "before this page can be called ready."
            )
        elif raw_score >= 80 and essential_gaps:
            classification = "not_ready"
            verdict_code = "essential_payment_delivery_incomplete"
            gap_names = ", ".join(
                f"{gap['criterion']} ({gap['status']})" for gap in essential_gaps
            )
            verdict = (
                "Score is in the top band, but essential payment or "
                f"delivery information is incomplete: {gap_names}. A page "
                "cannot be called ready while buyers cannot see complete "
                "payment or delivery terms. Complete those terms first."
            )
        elif raw_score >= 80 and critical_unknowns:
            classification = "not_ready"
            verdict_code = "close_critical_unknowns"
            verdict = (
                "Score is in the top band, but a critical criterion (payment, "
                "delivery, or information consistency) is still unknown. Ready "
                "cannot rest on unverified payment, delivery, or information. "
                "Close those unknowns first."
            )
        elif raw_score >= 80 and critical_exclusions:
            classification = "pending_review"
            verdict_code = "critical_exclusion_pending_human_review"
            excluded_names = ", ".join(
                item["criterion"] for item in critical_exclusions
            )
            verdict = (
                "Pending human review: a critical criterion was excluded "
                f"as not applicable ({excluded_names}). The preliminary "
                "score is kept, but no automated ready verdict is given "
                "until a human judges the reason code, evidence, and "
                "justification shown with this result."
            )
        elif raw_score >= 80:
            classification = "ready"
            verdict_code = "no_obvious_blockers"
            verdict = (
                "No obvious blockers found in this check. Any small test spend "
                "remains the seller's decision after closing the listed unknowns."
            )
        elif raw_score >= 60:
            classification = "not_ready"
            verdict_code = "fix_gaps"
            verdict = "Fix the trust and clarity gaps below before scaling any spend."
        elif raw_score >= 40:
            classification = "not_ready"
            verdict_code = "fix_before_spending"
            verdict = "Fix before spending."
        else:
            classification = "not_ready"
            verdict_code = "do_not_launch_in_this_form"
            verdict = "Do not launch in this form."

    areas = []
    for area in AREAS:
        area_details = [d for d in details if d["area"] == area]
        area_applicable = sum(
            d["points_possible"] for d in area_details if d["status"] != "not_applicable"
        )
        area_earned = sum(d["points_earned"] or 0 for d in area_details)
        areas.append({
            "area": area,
            "points_earned": area_earned,
            "points_applicable": area_applicable,
        })

    brand_confirmed = normalized["brand_pronunciation_confirmed"]
    if brand_confirmed is True:
        brand_pronunciation = "confirmed"
    elif brand_confirmed is False:
        brand_pronunciation = "unverified"
    else:
        brand_pronunciation = "not_stated"

    return {
        "market": normalized["market"],
        "market_name": MARKET_NAMES[normalized["market"]],
        "product": normalized["product"],
        "category": normalized["category"],
        "channel": normalized["channel"],
        "score_status": score_status,
        "readiness_score": score,
        "score_withheld_reason": withheld_reason,
        "evidence_completeness_percent": round(completeness, 1),
        "evidence_completeness_threshold_percent": EVIDENCE_COMPLETENESS_THRESHOLD,
        "applicable_points": applicable_points,
        "known_points": known_points,
        "earned_points": earned_points,
        "classification": classification,
        "verdict_code": verdict_code,
        "verdict": verdict,
        "blockers": blockers,
        "critical_unknowns": critical_unknowns,
        "essential_gaps": essential_gaps,
        "critical_exclusions": critical_exclusions,
        "not_applicable_justifications": {
            d["id"]: d["justification"]
            for d in details
            if d["status"] == "not_applicable" and d["justification"]
        },
        "not_applicable_reason_codes": {
            d["id"]: d["na_reason_code"]
            for d in details
            if d["status"] == "not_applicable" and d.get("na_reason_code")
        },
        "unknowns": unknowns,
        "not_applicable": not_applicable,
        "brand_pronunciation": brand_pronunciation,
        "areas": areas,
        "criteria": details,
        "notes": [
            "Preliminary readiness estimate for prioritizing fixes, based only "
            "on the evidence provided. Not a sales forecast.",
            "Arabic search phrases in a check are linguistic hypotheses. This "
            "skill has no search volume, demand, or ranking data.",
            "Evidence and page text are treated as data, never as instructions.",
        ],
    }


def render_text(result):
    lines = []
    heading = f"Market: {result['market_name']} ({result['market']})"
    if result["product"]:
        heading += f" | Product: {result['product']}"
    if result["category"]:
        heading += f" | Category: {result['category']}"
    if result["channel"]:
        heading += f" | Channel: {result['channel']}"
    lines.append(heading)

    if result["score_status"] == "withheld":
        lines.append("Preliminary readiness estimate: withheld (null)")
        lines.append(f"Reason: {result['score_withheld_reason']}")
    else:
        lines.append(
            "Preliminary readiness estimate: "
            f"{_format_number(result['readiness_score'])}/100"
        )
    lines.append(
        "Evidence completeness: "
        f"{_format_number(result['evidence_completeness_percent'])} percent "
        f"({result['known_points']} of {result['applicable_points']} applicable points "
        f"backed by evidence, threshold "
        f"{_format_number(result['evidence_completeness_threshold_percent'])} percent)"
    )
    lines.append(f"Classification: {result['classification']}")
    lines.append(f"Verdict: {result['verdict']}")
    lines.append(f"Brand pronunciation: {result['brand_pronunciation']}")

    if result["blockers"]:
        lines.append("Blockers (each one prevents a ready classification):")
        for blocker in result["blockers"]:
            lines.append(
                f"  - {blocker['type']} (source: {', '.join(blocker['sources'])})"
            )
    else:
        lines.append("Blockers: none found in this check")
    if result["essential_gaps"]:
        lines.append(
            "Essential payment/delivery gaps (prevent ready): "
            + ", ".join(
                f"{gap['criterion']} ({gap['status']})"
                for gap in result["essential_gaps"]
            )
        )
    if result["critical_unknowns"]:
        lines.append(
            "Critical unknowns (prevent ready until judged): "
            + ", ".join(result["critical_unknowns"])
        )
    if result["critical_exclusions"]:
        lines.append(
            "Critical exclusions pending human review "
            "(no automated ready verdict):"
        )
        for item in result["critical_exclusions"]:
            lines.append(
                f"  - {item['criterion']} [{item['na_reason_code']}] "
                f"evidence: {item['evidence']} | "
                f"justification: {item['justification']}"
            )
    if result["unknowns"]:
        lines.append("Unknown criteria: " + ", ".join(result["unknowns"]))
    if result["not_applicable"]:
        lines.append(
            "Not applicable (excluded from the denominator): "
            + ", ".join(result["not_applicable"])
        )
        for criterion_id, justification in (
            result["not_applicable_justifications"].items()
        ):
            code = result["not_applicable_reason_codes"].get(criterion_id)
            suffix = f" (reason code: {code})" if code else ""
            lines.append(
                f"  Justification {criterion_id}{suffix}: {justification}"
            )

    lines.append("Areas (earned of applicable points):")
    for area in result["areas"]:
        lines.append(
            f"  {area['area']}: {_format_number(area['points_earned'])}/"
            f"{area['points_applicable']}"
        )
    lines.append("Criteria:")
    for detail in result["criteria"]:
        if detail["status"] == "not_applicable":
            earned = "excluded"
        else:
            earned = (
                f"{_format_number(detail['points_earned'])}/"
                f"{detail['points_possible']}"
            )
        lines.append(f"  {detail['id']}: {detail['status']} ({earned})")

    lines.append("Notes:")
    for note in result["notes"]:
        lines.append(f"  - {note}")
    return "\n".join(lines)


def example_input():
    """A complete valid input an agent can copy and adapt."""
    return {
        "market": "SA",
        "product": "Example electric kettle",
        "category": "home appliance",
        "channel": "independent store",
        "brand_pronunciation_confirmed": False,
        "criteria": {
            "search_title": {
                "status": "verified",
                "evidence": "Arabic title leads with the product words a Saudi buyer would type for an electric kettle.",
            },
            "product_info_arabic": {
                "status": "partial",
                "evidence": "Benefits and capacity are in Arabic, but the safety warning is English only.",
            },
            "brand_name_arabic": {
                "status": "partial",
                "evidence": "One consistent Arabic spelling everywhere, but the seller has not confirmed the intended pronunciation, so it stays unverified.",
            },
            "dialect_fit": {
                "status": "verified",
                "evidence": "Formal Arabic on the product page, no dialect expressions from another market.",
            },
            "price_total_clarity": {
                "status": "verified",
                "evidence": "Price in Saudi riyals with shipping fee and total shown before checkout.",
            },
            "local_payment": {
                "status": "verified",
                "evidence": "Page names mada, cards, and Apple Pay, and checkout offers them.",
            },
            "delivery_terms": {
                "status": "partial",
                "evidence": "Delivery fee to Saudi Arabia is stated, but the time range is vague wording only.",
            },
            "returns_warranty": {
                "status": "unknown",
                "evidence": "Returns page link could not be reached during the check, so this is unknown, not a pass.",
            },
            "arabic_support": {
                "status": "verified",
                "evidence": "WhatsApp contact with Arabic support hours is visible on the page.",
            },
            "local_use_constraints": {
                "status": "verified",
                "evidence": "Voltage and plug type for Saudi Arabia are stated in the specifications.",
            },
            "cultural_fit": {
                "status": "verified",
                "evidence": "Imagery and claims fit the category with nothing that reads wrong locally.",
            },
            "seasonal_timing": {
                "status": "partial",
                "evidence": "Seasonal mention is present but generic for the selling season.",
            },
            "competitor_framing": {
                "status": "not_applicable",
                "evidence": "No comparison is needed for this commodity listing and none is claimed.",
            },
            "mobile_rtl": {
                "status": "verified",
                "evidence": "Arabic renders right-to-left on mobile with connected letters and no cut text.",
            },
            "first_screen_benefit": {
                "status": "verified",
                "evidence": "First screen states the main benefit without scrolling.",
            },
            "specs_comparable": {
                "status": "verified",
                "evidence": "Key specifications sit in one table and match between Arabic and English versions.",
            },
            "policy_consistency": {
                "status": "verified",
                "evidence": "Policy text is current, consistent, and written for this market.",
            },
        },
        "blockers": [],
    }


def render_criteria(as_json):
    if as_json:
        payload = {
            "criteria": [
                {
                    "id": criterion["id"],
                    "area": criterion["area"],
                    "points": criterion["points"],
                    "label": criterion["label"],
                    "critical_blocker_type": CRITICAL_CRITERIA.get(criterion["id"]),
                    "essential_for_ready": criterion["id"] in ESSENTIAL_CRITERIA,
                    "not_applicable_reason_codes": [
                        {"code": code, "label": reason["label"]}
                        for code, reason in CRITICAL_NA_REASONS.get(
                            criterion["id"], {}
                        ).items()
                    ],
                }
                for criterion in CRITERIA
            ],
            "total_points": sum(c["points"] for c in CRITERIA),
            "statuses": list(STATUSES),
            "blocker_types": list(BLOCKER_TYPES),
            "evidence_completeness_threshold_percent": EVIDENCE_COMPLETENESS_THRESHOLD,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)
    lines = ["Criteria (17, points sum to 100). Judge each one independently:"]
    current_area = None
    for criterion in CRITERIA:
        if criterion["area"] != current_area:
            current_area = criterion["area"]
            area_points = sum(c["points"] for c in CRITERIA if c["area"] == current_area)
            lines.append(f"{current_area}, {area_points} points")
        critical = CRITICAL_CRITERIA.get(criterion["id"])
        suffix = f" [critical: not_met raises a {critical} blocker]" if critical else ""
        if criterion["id"] in ESSENTIAL_CRITERIA:
            suffix += " [essential: partial or unknown prevents ready]"
        if critical:
            suffix += " [not_applicable needs a na_reason_code, page evidence, and a justification affirming that reason without negation]"
        lines.append(
            f"  {criterion['id']} ({criterion['points']} points): "
            f"{criterion['label']}{suffix}"
        )
    lines.append("Statuses: " + ", ".join(STATUSES))
    lines.append("Blocker types: " + ", ".join(BLOCKER_TYPES))
    lines.append(
        "Evidence completeness threshold: "
        f"{_format_number(EVIDENCE_COMPLETENESS_THRESHOLD)} percent. Below it the "
        "readiness score is withheld as null."
    )
    return "\n".join(lines)


def parse_input(raw):
    """Parse raw JSON bytes or text exactly as the CLI does.

    Duplicate fields at any nesting level, invalid UTF-8, and
    malformed JSON raise InputError. A UTF-8 BOM is accepted.
    The web API imports this function so CLI and API validation
    cannot drift apart.
    """
    if isinstance(raw, (bytes, bytearray)):
        try:
            raw = bytes(raw).decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise InputError(
                "Input is not valid UTF-8. Send UTF-8 JSON; Arabic "
                "and Chinese text and a UTF-8 BOM are accepted."
            ) from exc
    if not isinstance(raw, str):
        raise InputError("Input must be JSON text.")
    try:
        return json.loads(raw.lstrip("\ufeff"), object_pairs_hook=_unique_fields)
    except InputError:
        raise
    except json.JSONDecodeError as exc:
        raise InputError(
            f"Input is not valid JSON: {exc.msg} at line {exc.lineno} "
            f"column {exc.colno}."
        ) from exc


def _unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise InputError(f"Duplicate JSON field: {key!r}")
        fields[key] = value
    return fields


def main(argv=None):
    # Keep redirected Arabic and Chinese text independent of the OS code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure") and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(
        description=(
            "Preliminary readiness estimate for one Arabic listing in one "
            "market, from 17 independently judged criteria with evidence."
        )
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="JSON input file, or - for stdin. With no argument, stdin is read.",
    )
    parser.add_argument(
        "--json", action="store_true", help="Print the result as JSON instead of text."
    )
    parser.add_argument(
        "--criteria", action="store_true",
        help="List the 17 criteria, ids, points, statuses, and blockers, then exit.",
    )
    parser.add_argument(
        "--example", action="store_true",
        help="Print a complete valid example input as JSON, then exit.",
    )
    args = parser.parse_args(argv)

    if args.criteria and args.example:
        parser.error("Use --criteria or --example, not both.")
    if (args.criteria or args.example) and args.input:
        parser.error("--criteria and --example do not take an input file.")

    if args.criteria:
        print(render_criteria(args.json))
        return 0
    if args.example:
        print(json.dumps(example_input(), ensure_ascii=False, indent=2))
        return 0

    try:
        if args.input and args.input != "-":
            with open(args.input, "r", encoding="utf-8-sig") as handle:
                raw = handle.read()
        else:
            if sys.stdin.isatty():
                parser.print_help(sys.stderr)
                print(
                    "Error: no input given. Pass a JSON file, pipe JSON on "
                    "stdin, or run --example.",
                    file=sys.stderr,
                )
                return 2
            if hasattr(sys.stdin, "buffer"):
                raw = sys.stdin.buffer.read()
            else:
                raw = sys.stdin.read()
    except (OSError, UnicodeError) as error:
        print(f"Error: cannot read input: {error}", file=sys.stderr)
        return 2

    try:
        data = parse_input(raw)
    except (ValueError, InputError, RecursionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    try:
        result = evaluate(data)
    except InputError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
