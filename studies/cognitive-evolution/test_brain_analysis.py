"""Tests for data provenance and scientific calculation failure modes."""
import csv
import unittest
import xml.etree.ElementTree as ET

from brain_analysis import ROOT, FIELDS, analyse, log_fit, number


class BrainTests(unittest.TestCase):
    def test_xml_scientific_notation(self):
        self.assertEqual(number(ET.fromstring('<td>70.89×10<sup>6</sup></td>')), 70_890_000)
        self.assertAlmostEqual(number(ET.fromstring('<td>5.20×10<sup>−9</sup></td>')), 5.2e-9, places=16)

    def test_known_power_law(self):
        fit = log_fit([1, 10, 100, 1000, 10000], [3, 300, 30000, 3000000, 300000000])
        self.assertAlmostEqual(fit['slope'], 2)
        self.assertLess(fit['loocv_log10_rmse'], 1e-12)

    def test_invalid_log_data(self):
        with self.assertRaises(ValueError):
            log_fit([0, 1, 2, 3], [1, 2, 3, 4])

    def test_published_table_and_reported_slope(self):
        with (ROOT / 'data/processed/brain_metabolism_table1.csv').open(newline='', encoding='utf-8') as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for key in FIELDS[2:7]:
                r[key] = float(r[key])
        result = analyse(rows)
        self.assertEqual(result['extracted_rows'], 16)
        self.assertEqual(result['models']['neurons']['n_species'], 6)
        self.assertLess(result['absolute_slope_difference_from_published']['mass'], .002)
        self.assertLess(result['absolute_slope_difference_from_published']['neurons'], .002)
        # Independent published anchor; catches shifts among columns or powers of ten.
        human = next(r for r in rows if r['species'] == 'human' and r['structure'] == 'whole_brain')
        self.assertEqual(human['neurons'], 86_060_000_000)
        self.assertAlmostEqual(human['total_glucose_umol_min'], 467.762)


if __name__ == '__main__':
    unittest.main()
