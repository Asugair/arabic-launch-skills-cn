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
    criterion it is accepted only with a specific written justification
    tied to the nature of the product or channel, naming an accepted
    ground for that criterion. Generic wording such as "not relevant" or
    "does not apply" is rejected, so a critical criterion cannot be
    bypassed by relabeling missing information.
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

# A critical criterion may be not_applicable only on an accepted ground
# tied to what the product or channel actually is. The justification must
# name one of these grounds in English, Chinese, or Arabic. Grounds are
# deliberately narrow: a paid physical product has payment and delivery,
# and a seller policy page has policies to keep consistent.
CRITICAL_NA_GROUNDS = {
    "local_payment": (
        "free product", "free app", "free download", "no purchase",
        "no checkout", "nothing to pay", "no payment is taken",
        "lead generation only", "no in-app purchase",
        "免费应用", "免费产品", "免费下载", "无需付款", "没有结账",
        "不收取付款", "منتج مجاني", "تطبيق مجاني", "لا يوجد دفع",
        "بدون شراء", "لا يتم تحصيل أي دفع",
    ),
    "delivery_terms": (
        "digital product", "digital download", "delivered electronically",
        "electronic delivery", "online service", "subscription access",
        "software license", "no physical shipment",
        "数字产品", "电子交付", "在线服务", "下载交付", "无实物配送",
        "منتج رقمي", "تسليم إلكتروني", "خدمة عبر الإنترنت",
        "تحميل رقمي", "لا يوجد شحن مادي",
    ),
    "specs_comparable": (
        "no technical specifications", "no specifications to compare",
        "single handmade", "one-off handmade",
        "creative service with no specifications",
        "没有技术规格", "无规格可比", "手工孤品",
        "لا توجد مواصفات تقنية", "قطعة يدوية فريدة",
    ),
    "policy_consistency": (
        "platform policies govern exclusively", "no seller policy text",
        "marketplace policies apply exclusively",
        "平台政策统一适用", "没有卖家政策文本",
        "سياسات المنصة تنطبق حصريا", "لا يوجد نص سياسة للبائع",
    ),
}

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
CRITERION_KEYS = {"id", "status", "evidence", "justification"}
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


def _check_critical_na_justification(criterion_id, justification):
    """Accept not_applicable on a critical criterion only on a real ground.

    The justification must be a specific written statement tied to the
    nature of the product or channel and must name an accepted ground for
    this criterion. Missing, short, or generic wording is rejected, so
    missing payment, delivery, specification, or policy information
    cannot be relabeled out of the denominator.
    """
    grounds = CRITICAL_NA_GROUNDS[criterion_id]
    examples = ", ".join(grounds[:4])
    if not justification:
        raise InputError(
            f"criteria.{criterion_id}: {criterion_id} is a critical "
            "criterion, so not_applicable requires a justification field "
            "naming a ground tied to the nature of the product or "
            f"channel, for example: {examples}. Missing information is "
            "unknown or not_met, never not_applicable."
        )
    text = justification.strip()
    lowered = text.lower()
    # Chinese carries more meaning per character, so count CJK
    # characters double toward the minimum length.
    weighted_length = sum(2 if ord(char) > 0x2E7F else 1 for char in text)
    if weighted_length < MIN_JUSTIFICATION_LENGTH or not any(
        ground in lowered for ground in grounds
    ):
        raise InputError(
            f"criteria.{criterion_id}: justification {justification!r} "
            "does not name an accepted ground for skipping this critical "
            "criterion. Generic wording such as 'not relevant' or 'does "
            "not apply' is rejected. State the product or channel nature "
            f"specifically, for example: {examples}. If no accepted "
            "ground fits, judge the criterion or mark it unknown."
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
        if criterion_id not in CRITERIA_BY_ID:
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
        if status == "not_applicable" and criterion_id in CRITICAL_CRITERIA:
            # Evidence must show the product or channel nature on the page,
            # and the justification must name an accepted ground. A bare
            # claim in the justification alone is not enough.
            evidence = _check_evidence(evidence, f"criteria.{criterion_id}")
            justification = _check_critical_na_justification(
                criterion_id, justification
            )
        entries[criterion_id] = {
            "status": status, "evidence": evidence,
            "justification": justification,
        }

    # A criterion the agent did not judge is unknown, not average and not a
    # pass. It earns nothing and lowers evidence completeness.
    for criterion_id in CRITERIA_BY_ID:
        entries.setdefault(
            criterion_id,
            {"status": "unknown", "evidence": None, "justification": None},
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
        "not_applicable_justifications": {
            d["id"]: d["justification"]
            for d in details
            if d["status"] == "not_applicable" and d["justification"]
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
            lines.append(f"  Justification {criterion_id}: {justification}")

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
                    "not_applicable_grounds": list(
                        CRITICAL_NA_GROUNDS.get(criterion["id"], ())
                    ),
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
            suffix += " [not_applicable needs a justification naming an accepted ground]"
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


def main(argv=None):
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
            with open(args.input, "r", encoding="utf-8") as handle:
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
            raw = sys.stdin.read()
    except OSError as error:
        print(f"Error: cannot read input: {error}", file=sys.stderr)
        return 2

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        print(f"Error: input is not valid JSON: {error}", file=sys.stderr)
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
