"""Tests for estimand direction, missingness, multiplicity, and source integrity."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

import stress_analysis as sa


class StressAnalysisTests(unittest.TestCase):
    def test_hand_calculated_contrast_and_missingness(self):
        # Means 4 and 2; variances 1; SE=sqrt(2/3); equal-variance df=4.
        result = sa.contrast([3, 4, 5, np.nan], [1, 2, 3])
        self.assertEqual(result["n_stress_observed"], 3)
        self.assertEqual(result["n_control_observed"], 3)
        self.assertAlmostEqual(result["mean_difference"], 2)
        self.assertAlmostEqual(result["t"], np.sqrt(6))
        self.assertAlmostEqual(result["df"], 4)
        reverse = sa.contrast([1, 2, 3], [3, 4, 5])
        self.assertAlmostEqual(reverse["mean_difference"], -2)
        self.assertAlmostEqual(reverse["p_two_sided"], result["p_two_sided"])
        self.assertAlmostEqual(reverse["ci95_low"], -result["ci95_high"])

    def test_trim_changes_estimand_without_renaming_it_mean(self):
        a = [0, 1, 2, 3, 4, 5, 6, 7, 8, 1000]
        b = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        raw, trimmed = sa.contrast(a, b), sa.contrast(a, b, trim=0.2)
        self.assertAlmostEqual(raw["mean_difference"], 99.1)
        self.assertEqual(trimmed["n_stress_after_trimming"], 6)
        self.assertAlmostEqual(trimmed["mean_difference"], 0)
        self.assertIn("trimmed", trimmed["estimand"])

    def test_holm_keeps_original_order_and_monotonicity(self):
        actual = sa.holm_adjust([0.04, 0.001, 0.03, 0.2])
        np.testing.assert_allclose(actual, [0.09, 0.004, 0.09, 0.2])

    def test_bad_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "modified.csv"
            path.write_text("changed data\n")
            with self.assertRaises(ValueError):
                sa.verify_file(path, sa.SOURCES[0])

    @unittest.skipUnless((sa.ROOT / "data/raw/stressAffectAndECData.csv").exists(), "fetch the verified source to run the data-accounting test")
    def test_real_data_endpoint_accounting(self):
        results = sa.analyze(sa.read_source(sa.ROOT / "data/raw/stressAffectAndECData.csv"))
        self.assertEqual(results["group_counts"], {"Stress": 76, "Control": 79})
        outcomes = {r["variable"]: r for r in results["primary_contrasts"]}
        self.assertEqual((outcomes["postErrorSlowing"]["n_stress_observed"], outcomes["postErrorSlowing"]["n_control_observed"]), (60, 59))
        self.assertEqual((outcomes["stroopEffect"]["n_stress_observed"], outcomes["stroopEffect"]["n_control_observed"]), (76, 79))
        self.assertEqual(outcomes["errorDeltaAffect"]["missing_stress"], 2)
        self.assertAlmostEqual(outcomes["postErrorSlowing"]["mean_difference"], 100.2747682414489, places=8)
        self.assertGreater(outcomes["conflictDeltaAffect"]["p_two_sided"], 0.05)
        self.assertEqual(results["original_analysis_reproduction"]["status"], "not_run")


if __name__ == "__main__":
    unittest.main()
