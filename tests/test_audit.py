"""Checks on metrics, trace reconstruction and the printed fuzzy rule transcriptions."""
import csv
import unittest
import numpy as np
from scripts.audit_figures import interpolate, metrics
from src.plant import ROOT


class TestAudit(unittest.TestCase):
    def test_signed_progress(self):
        t = np.arange(6.)
        for sign in (-1., 1.):
            y = 80 + sign * np.array([0., 2., 18., 22., 20., 20.])
            m = metrics(t, y, 80., 80.+20*sign)
            self.assertAlmostEqual(m["t10_s"], 1.)
            self.assertAlmostEqual(m["t90_s"], 2.)
            self.assertAlmostEqual(m["rise_s"], 1.)
            self.assertAlmostEqual(m["overshoot_pct"], 10.)
            self.assertAlmostEqual(m["settling_s"], 4.)
            self.assertAlmostEqual(m["IAE_div_abs_delta_s"], 1.6)

    def test_unreached(self):
        m = metrics(np.arange(3.), np.array([0.,1.,2.]), 0., 3.)
        self.assertTrue(np.isnan(m["rise_s"]) and np.isnan(m["settling_s"]))

    def test_gaps(self):
        a = np.array([[0,np.nan],[1,2],[2,np.nan],[3,6],[4,np.nan]])
        np.testing.assert_array_equal(interpolate(a,np.arange(5)), [2,2,4,6,6])

    def test_rule_transcription_and_center(self):
        with (ROOT/"configs/paper_rules.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        levels = ["PVS","PS","PMS","PM","PML","PL","PVL"]
        self.assertEqual(len(rows),15)
        self.assertEqual(len({(r["gain"],r["CE"]) for r in rows}),15)
        for r in rows:
            for column in ("E_NL","E_NS","E_ZE","E_PS","E_PL"):
                self.assertIn(r[column], levels)
        # Eq. 3 in the draft only. No claim about the unpublished gains.
        ratios = {r["gain"]: .1 + .9*levels.index(r["E_ZE"])/6
                  for r in rows if r["CE"] == "ZE"}
        self.assertEqual(ratios, {"Kp":.25, "Ki":.25, "Kd":.1})
