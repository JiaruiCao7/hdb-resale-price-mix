"""Run with python -m unittest discover -s tests. No HDB download required."""

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analyze_geylang import annual_summary, check_baseline, compare, group_table, read_sales
from day1_check import ANALYSIS_MONTHS


class GeylangTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "sales.csv"
        self.rows = pd.DataFrame({
            "month": sorted(ANALYSIS_MONTHS), "town": " Geylang ", "flat_type": "4-room",
            "resale_price": ["100", "900"] * 12, "floor_area_sqm": ["10", "30"] * 12,
            "street_name": "A", "remaining_lease": ["60 years", "59 years 01 month"] * 12,
        })

    def read(self, rows):
        rows.to_csv(self.source, index=False)
        return read_sales(self.source)

    def test_price_per_sqm_has_one_vote_per_sale(self):
        extra = self.rows.iloc[:3].copy()
        extra.loc[0, "town"] = "BEDOK"
        extra.loc[1, "flat_type"] = "5 ROOM"
        extra.loc[2, "month"] = "2026-01"
        extra["floor_area_sqm"] = "0"
        sales = self.read(pd.concat([self.rows, extra]))
        summary = annual_summary(sales)
        self.assertEqual(summary.sales.tolist(), [12, 12])
        self.assertEqual(summary.mean_sgd_sqm.tolist(), [20, 20])  # 25 if weighted by area
        self.assertEqual(summary.median_lease_months.tolist(), [714.5, 714.5])
        self.assertEqual(sales.lease_months.iloc[:2].tolist(), [720, 709])

    def test_identical_registrations_are_preserved(self):
        sales = self.read(pd.concat([self.rows, self.rows.iloc[:1]]))
        self.assertEqual(len(sales), 25)

    def test_invalid_data_stops_the_analysis(self):
        for field, bad in [("floor_area_sqm", "0"), ("floor_area_sqm", ""),
                           ("resale_price", "-1"), ("resale_price", "inf"),
                           ("remaining_lease", "59 years 12 months"), ("street_name", "")]:
            with self.subTest(field=field, bad=bad):
                rows = self.rows.copy()
                rows.loc[0, field] = bad
                with self.assertRaises(ValueError):
                    self.read(rows)
        with self.assertRaisesRegex(ValueError, "24 months"):
            self.read(self.rows.iloc[1:])

    def test_baseline_checks_both_counts_and_prices(self):
        annual = annual_summary(self.read(self.rows))
        reference = annual.reset_index().assign(town="GEYLANG", flat_type="4 ROOM")
        reference.to_csv(self.source, index=False)
        check_baseline(annual, self.source)
        for field in ("sales", "mean_price_sgd"):
            with self.subTest(field=field):
                changed = annual.copy()
                changed.loc[2025, field] += 1
                with self.assertRaisesRegex(ValueError, "2025"):
                    check_baseline(changed, self.source)

    def test_common_groups_are_reweighted_after_filtering(self):
        sales = pd.DataFrame({
            "year": [2024] * 4 + [2025] * 3,
            "street": list("AABXABB"),
            "sgd_sqm": [100, 100, 40, 900, 110, 50, 50],
        })
        groups = group_table(sales, sales.street)
        self.assertEqual(groups.loc["X", "sales_2025"], 0)
        result = compare(groups)
        self.assertEqual(result["groups"], 2)
        self.assertAlmostEqual(result["mean_2024_sgd_sqm"], 80)
        self.assertAlmostEqual(result["mean_2025_sgd_sqm"], 70)
        self.assertAlmostEqual(result["fixed_2025_sgd_sqm"], 90)
        self.assertAlmostEqual(result["within_sgd_sqm"], 10)
        self.assertAlmostEqual(result["mix_sgd_sqm"], -20)
        with self.assertRaisesRegex(ValueError, "No groups"):
            compare(groups, minimum=2)
