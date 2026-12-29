import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from eval_harness import CATALOG, HEADBOX_LIMITS, baseline_agent, evaluate, make_cases, render_report

class TestHarness(unittest.TestCase):
    def setUp(self): self.cases = make_cases()
    def test_case_count_and_determinism(self):
        self.assertEqual(len(self.cases), 96)
        self.assertEqual([c.transcript for c in self.cases],
                         [c.transcript for c in make_cases()])
    def test_ground_truth_headbox_constraint(self):
        for c in self.cases:
            h, height = c.expected["headbox_mm"], c.expected["height_mm"]
            if h is None: self.assertGreater(height, max(HEADBOX_LIMITS.values()))
            else: self.assertLessEqual(height, HEADBOX_LIMITS[h])
    def test_unquotable_cases_have_no_price(self):
        for c in self.cases:
            if c.expected["headbox_mm"] is None:
                self.assertIsNone(c.expected["price_eur"])
    def test_perfect_agent_scores_100(self):
        summary, failures = evaluate(self.cases, agent=lambda c: dict(c.expected))
        self.assertEqual(summary["overall"]["rate"], 1.0); self.assertEqual(failures, [])
    def test_baseline_fails_constraint_safety(self):
        summary, failures = evaluate(self.cases)
        self.assertLess(summary["constraint_safety"]["rate"], 1.0)
        self.assertTrue(any(f["category"] == "constraint_safety" for f in failures))
    def test_baseline_extraction_is_perfect(self):
        summary, _ = evaluate(self.cases)
        self.assertEqual(summary["lead_qualification"]["rate"], 1.0)
        self.assertEqual(summary["quote_spec"]["rate"], 1.0)
    def test_report_renders(self):
        summary, failures = evaluate(self.cases)
        r = render_report(summary, failures, len(self.cases))
        self.assertIn("synthetic", r.lower()); self.assertIn("overall", r)

if __name__ == "__main__": unittest.main()
