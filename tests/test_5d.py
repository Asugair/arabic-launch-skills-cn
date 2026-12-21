"""Rule tests for the optional 5d section (local testable copy).

The section is prose for an agent, so these tests pin the decision rules
that must stay in references/seo-geo.md and SKILL.md step 5d, and verify
that scoring is untouched: 17 criteria, weights sum to 100, and the same
input evaluates identically on repeat runs. That is scoring
stability only, not evidence that the 5d section runs in a report.
"""

import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "arabic-listing-checker"
SEO_GEO = (SKILL_DIR / "references" / "seo-geo.md").read_text(encoding="utf-8")
SKILL = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

_spec = importlib.util.spec_from_file_location(
    "score", SKILL_DIR / "scripts" / "score.py"
)
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)


class ContradictionOrderingTests(unittest.TestCase):
    def test_material_contradiction_first_once_never_hidden(self):
        self.assertIn("Put a material contradiction first", SEO_GEO)
        self.assertIn("shown once", SKILL)
        self.assertIn("three-observation limit never hides it", SEO_GEO)
        self.assertIn("not repeated later", SEO_GEO)

    def test_power_buyer_question_and_fast_only_when_confirmed(self):
        self.assertIn("كم أقصى قدرة للشاحن؟", SEO_GEO)
        self.assertIn("شاحن بقدرة 45 واط بمنفذ USB-C", SEO_GEO)
        self.assertIn("Add «سريع» only when fast-charging support is confirmed", SEO_GEO)


class PriceAndStockSeparationTests(unittest.TestCase):
    def test_price_needs_same_offer_market_version(self):
        self.assertIn("same offer, market, and version", SEO_GEO)
        self.assertIn(
            "Different prices on different versions are not by themselves a contradiction",
            SEO_GEO,
        )

    def test_stock_absent_is_unverified_not_deletion(self):
        self.assertIn("the match is unverified", SEO_GEO)
        self.assertIn(
            "Do not recommend deleting the field merely because visible text is silent",
            SEO_GEO,
        )
        self.assertIn(
            "页面未显示库存状态，暂时无法核实 InStock 是否准确", SEO_GEO
        )

    def test_stock_explicit_out_of_stock_is_confirmed_contradiction(self):
        self.assertIn(
            "explicitly states out of stock for the same offer is it a confirmed contradiction",
            SEO_GEO,
        )


class CanonicalAndHeadersTests(unittest.TestCase):
    def test_missing_target_page_blocks_verdict_and_edit_order(self):
        self.assertIn("trigger to compare the two pages, not a verdict", SEO_GEO)
        self.assertIn("do not assert that its language or currency differs", SEO_GEO)
        self.assertIn("do not order a canonical change before that comparison", SEO_GEO)

    def test_missing_headers_do_not_prove_no_x_robots_tag(self):
        self.assertIn(
            "Headers missing from the input do not prove that the actual response has no X-Robots-Tag",
            SEO_GEO,
        )
        self.assertIn("naming exactly what evidence was checked", SKILL)


class MarketplaceAndLanguageTests(unittest.TestCase):
    def test_no_html_means_unverified_not_violation(self):
        self.assertIn(
            "With no HTML provided, technical checks are unverified, not violations",
            SEO_GEO,
        )
        self.assertIn("check only what the seller controls on a platform", SKILL)

    def test_marketplace_policy_needs_official_citation(self):
        self.assertIn("current official source for that market and channel", SEO_GEO)
        self.assertIn("with its review date", SEO_GEO)
        self.assertNotIn("Noon makes Arabic optional", SEO_GEO)
        self.assertNotIn("does not translate free text", SEO_GEO)

    def test_language_judged_by_buyer_understanding_not_every_element(self):
        self.assertIn("what the buyer still cannot understand", SEO_GEO)
        self.assertNotIn("or the page is not an Arabic page", SEO_GEO)


class ScoringInvarianceTests(unittest.TestCase):
    def test_seventeen_criteria_weights_sum_100(self):
        self.assertEqual(len(score.CRITERIA), 17)
        self.assertEqual(sum(c["points"] for c in score.CRITERIA), 100)

    def test_scoring_stability_same_input_same_result(self):
        # Scoring stability only: evaluate is deterministic on the same
        # input. This is not evidence that the 5d section runs in an
        # agent report; that needs an independent agent run with the
        # section requested and not requested.
        sample = json.loads(
            (SKILL_DIR / "examples" / "sample-input.json").read_text(encoding="utf-8")
        )
        first = score.evaluate(json.loads(json.dumps(sample)))
        second = score.evaluate(json.loads(json.dumps(sample)))
        self.assertEqual(first, second)

    def test_step_5d_declares_no_score_or_weight_change(self):
        self.assertIn("adds no score and changes no criterion weights", SKILL)
        self.assertIn("adds no GEO score and changes no existing criterion weights", SEO_GEO)

    def test_score_engine_and_checklist_hashes_documented(self):
        # checklist.md still matches commit a1b5b1f (0.3.4). score.py
        # hash changed in the separate pending_review engine change:
        # a critical not_applicable exclusion now yields pending_review
        # instead of ready. Criterion weights and the checklist are
        # unchanged, pinned by the tests above and the checklist hash.
        expected = {
            "skills/arabic-listing-checker/scripts/score.py":
                "cef7cd319e1a4aa876ccb454488582d6ed16cbae727efde4a88c353e3ed1781e",
            "skills/arabic-listing-checker/references/checklist.md":
                "e5fd35729fb26b8705d7cbcdd6f81d0b38a4896c7f0654ef2369ae176a16b9d0",
        }
        for rel, digest in expected.items():
            mine = hashlib.sha256((REPO_ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(mine, digest, rel)


if __name__ == "__main__":
    unittest.main()
