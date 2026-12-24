import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import dealcheck


class TestDealCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.claims = dealcheck.load_claims()

    def test_dataset_nonempty_and_valid(self):
        self.assertGreaterEqual(len(self.claims), 6)
        for rec in self.claims:
            self.assertIn(rec["verdict"], dealcheck.VERDICTS)
            self.assertTrue(rec["evidence"])
            self.assertTrue(rec["tested_on"])

    def test_card_wall_match(self):
        r = dealcheck.check("Fly.io free tier, no card needed!", self.claims)
        self.assertEqual(r["verdict"], "CARD_WALL")
        self.assertTrue(r["card_required"])

    def test_true_free_match(self):
        r = dealcheck.check("Browserless 1000 free units per month", self.claims)
        self.assertEqual(r["verdict"], "TRUE_FREE")
        self.assertFalse(r["card_required"])

    def test_misleading_match(self):
        r = dealcheck.check("Visually gives 1,000 free credits", self.claims)
        self.assertEqual(r["verdict"], "CLAIM_MISLEADING")

    def test_alias_match(self):
        r = dealcheck.check("is render.com actually free?", self.claims)
        self.assertEqual(r["tool"], "Render")

    def test_unknown_is_unverified_with_red_flags(self):
        r = dealcheck.check("SuperAI $500 free credits, no card, lifetime free", self.claims)
        self.assertEqual(r["verdict"], "UNVERIFIED")
        self.assertTrue(r["red_flags"])

    def test_unknown_plain_has_no_false_verdict(self):
        r = dealcheck.check("SomeNewTool free plan", self.claims)
        self.assertEqual(r["verdict"], "UNVERIFIED")
        self.assertIsNone(r["tool"])


if __name__ == "__main__":
    unittest.main()
