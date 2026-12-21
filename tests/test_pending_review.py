"""Critical-exclusion pending_review tests (separate engine change).

A critical criterion excluded as not_applicable must not yield an
automated ready verdict. With no stronger blocker the classification
is pending_review with the preliminary score kept. Withheld scores and
blockers stay stronger. Seller input cannot declare review passed.
"""

import importlib.util
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "arabic-listing-checker"

_spec = importlib.util.spec_from_file_location(
    "score", SKILL_DIR / "scripts" / "score.py"
)
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)


def all_verified():
    sample = json.loads(
        (SKILL_DIR / "examples" / "sample-input.json").read_text(encoding="utf-8")
    )
    sample["brand_pronunciation_confirmed"] = True
    for criterion_id in sample["criteria"]:
        sample["criteria"][criterion_id] = {
            "status": "verified",
            "evidence": "الصفحة تعرض المعلومات المطلوبة بوضوح للسوق المستهدف",
        }
    return sample


def digital_exclusion(data, justification, evidence):
    data["criteria"]["delivery_terms"] = {
        "status": "not_applicable",
        "na_reason_code": "digital_electronic_delivery",
        "evidence": evidence,
        "justification": justification,
    }
    return data


class PendingReviewTests(unittest.TestCase):
    def test_legitimate_digital_exclusion_is_pending_review(self):
        data = digital_exclusion(
            all_verified(),
            "منتج رقمي يسلم إلكترونيا برابط تحميل ولا يوجد شحن مادي",
            "صفحة الكتاب تعرض منتج رقمي مع رابط تحميل فوري",
        )
        result = score.evaluate(data)
        self.assertEqual(result["classification"], "pending_review")
        self.assertEqual(result["readiness_score"], 100.0)
        self.assertEqual(len(result["critical_exclusions"]), 1)
        item = result["critical_exclusions"][0]
        self.assertEqual(item["criterion"], "delivery_terms")
        self.assertEqual(item["na_reason_code"], "digital_electronic_delivery")
        self.assertIn("رابط تحميل", item["evidence"])
        self.assertIn("منتج رقمي", item["justification"])

    def test_parcel_case_is_pending_review_not_ready(self):
        data = digital_exclusion(
            all_verified(),
            "هذا منتج رقمي يخص الإعلان وحده بينما السلعة الفعلية طرد يصل إلى باب المنزل",
            "صفحة الكتاب تعرض منتج رقمي مع رابط تحميل فوري",
        )
        result = score.evaluate(data)
        self.assertEqual(result["classification"], "pending_review")
        self.assertEqual(result["readiness_score"], 100.0)
        self.assertNotEqual(result["classification"], "ready")

    def test_insufficient_evidence_stays_withheld(self):
        data = digital_exclusion(
            all_verified(),
            "منتج رقمي يسلم إلكترونيا برابط تحميل ولا يوجد شحن مادي",
            "صفحة الكتاب تعرض منتج رقمي مع رابط تحميل فوري",
        )
        for criterion_id in (
            "search_title", "product_info_arabic", "local_use_constraints",
            "cultural_fit", "seasonal_timing", "competitor_framing",
        ):
            data["criteria"][criterion_id] = {"status": "unknown"}
        result = score.evaluate(data)
        self.assertEqual(result["classification"], "withheld_insufficient_evidence")
        self.assertIsNone(result["readiness_score"])

    def test_stronger_blocker_stays_not_ready(self):
        data = digital_exclusion(
            all_verified(),
            "منتج رقمي يسلم إلكترونيا برابط تحميل ولا يوجد شحن مادي",
            "صفحة الكتاب تعرض منتج رقمي مع رابط تحميل فوري",
        )
        data["criteria"]["local_payment"] = {
            "status": "not_met",
            "evidence": "الصفحة لا تعرض أي وسيلة دفع محلية للسوق السعودي",
        }
        result = score.evaluate(data)
        self.assertEqual(result["classification"], "not_ready")
        self.assertTrue(result["blockers"])

    def test_seller_cannot_self_declare_review_passed(self):
        data = digital_exclusion(
            all_verified(),
            "منتج رقمي يسلم إلكترونيا برابط تحميل ولا يوجد شحن مادي",
            "صفحة الكتاب تعرض منتج رقمي مع رابط تحميل فوري",
        )
        data["human_review_passed"] = True
        with self.assertRaises(score.InputError):
            score.evaluate(data)

    def test_no_critical_exclusion_still_ready(self):
        result = score.evaluate(all_verified())
        self.assertEqual(result["classification"], "ready")
        self.assertEqual(result["critical_exclusions"], [])


if __name__ == "__main__":
    unittest.main()
