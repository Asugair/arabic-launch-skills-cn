import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/arabic-listing-checker/scripts"))
import score  # noqa: E402


def ready_input():
    data = score.example_input()
    data["brand_pronunciation_confirmed"] = True
    for entry in data["criteria"].values():
        entry.update(status="verified", evidence="Clear page evidence for this criterion.")
    return data


def with_delivery(justification, evidence="منتج رقمي يسلم إلكترونيا دون شحن مادي"):
    data = ready_input()
    data["criteria"]["delivery_terms"] = {
        "status": "not_applicable",
        "evidence": evidence,
        "na_reason_code": "digital_electronic_delivery",
        "justification": justification,
    }
    return data


class SemanticConflict034Tests(unittest.TestCase):
    def assert_rejected(self, data):
        with self.assertRaises(score.InputError):
            score.evaluate(data)

    def test_reported_arabic_adversative_paper_book(self):
        self.assert_rejected(with_delivery(
            "هذا منتج رقمي حسب العنوان لكن الكتاب ورقي ويصل بالبريد."
        ))

    def test_reported_arabic_semantic_denial_paper_book(self):
        self.assert_rejected(with_delivery(
            "القول بأن هذا منتج رقمي عار تماما عن الصحة فهو كتاب ورقي."
        ))

    def test_english_adversative_printed_book(self):
        self.assert_rejected(with_delivery(
            "It is called a digital product, but the printed book is sent by mail to the buyer.",
            evidence="Digital product delivered electronically with no physical shipment.",
        ))

    def test_chinese_adversative_paper_book(self):
        self.assert_rejected(with_delivery(
            "标题说是数字产品，但是买家收到的是纸质书，并通过邮寄送达。",
            evidence="数字产品，电子交付，无实物配送。",
        ))

    def test_equivalent_phrasings_not_only_reported_sentences(self):
        cases = [
            "الصفحة تسميه منتجا رقميا، غير أن النسخة المطبوعة تشحن إلى عنوان العميل.",
            "Digital download in name only; in reality a paperback is mailed to customers.",
            "页面写着下载交付，实际上寄送的是印刷版图书。",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assert_rejected(with_delivery(text))

    def test_legitimate_digital_no_shipment_still_passes(self):
        result = score.evaluate(with_delivery(
            "منتج رقمي يسلم إلكترونيا برابط تحميل، ولا يوجد شحن مادي ولا نسخة ورقية."
        ))
        self.assertEqual(result["classification"], "pending_review")
        self.assertEqual(result["readiness_score"], 100.0)

    def test_legitimate_negated_paper_still_passes(self):
        result = score.evaluate(with_delivery(
            "This is not a paper book. It is a digital product delivered electronically by download.",
            evidence="Digital product, electronic delivery, no physical shipment.",
        ))
        self.assertEqual(result["classification"], "pending_review")

    def test_legitimate_free_app_still_passes(self):
        data = ready_input()
        data["criteria"]["local_payment"] = {
            "status": "not_applicable",
            "evidence": "تطبيق مجاني بدون شراء ولا توجد عمليات شراء داخل التطبيق",
            "na_reason_code": "free_no_payment",
            "justification": "تطبيق مجاني بالكامل، لا يوجد دفع ولا يتم تحصيل أي دفع من المستخدم.",
        }
        self.assertEqual(score.evaluate(data)["classification"], "pending_review")

    def test_paid_but_claimed_free_is_rejected(self):
        data = ready_input()
        data["criteria"]["local_payment"] = {
            "status": "not_applicable",
            "evidence": "Free app with no purchase",
            "na_reason_code": "free_no_payment",
            "justification": "It is a free app, but checkout payment is required before download.",
        }
        self.assert_rejected(data)


class SharedParser034Tests(unittest.TestCase):
    def test_duplicate_top_and_nested(self):
        for raw in (b'{"market":"SA","market":"AE"}',
                    b'{"criteria":{"delivery_terms":{"status":"verified","status":"unknown"}}}'):
            with self.subTest(raw=raw):
                with self.assertRaises(score.InputError):
                    score.parse_input(raw)

    def test_bom_and_bilingual_utf8(self):
        raw = b"\xef\xbb\xbf" + json.dumps(
            {"product": "منتج رقمي 数字产品"}, ensure_ascii=False
        ).encode("utf-8")
        self.assertEqual(score.parse_input(raw)["product"], "منتج رقمي 数字产品")

    def test_invalid_utf8_clean_error(self):
        with self.assertRaises(score.InputError):
            score.parse_input(b'{"product":"\xff"}')


if __name__ == "__main__":
    unittest.main()
