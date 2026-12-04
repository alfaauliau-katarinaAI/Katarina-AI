"""Regression tests for the V2.3 final audit (Claude, 4 Dec 2026): G1 reason labels,
evidence scope of observed timestamps, and dependency provenance."""
import hashlib
import importlib
import json
import math
import random
import unittest
from pathlib import Path

from katarina.research.historical_clock_v2 import Feed, _robust_duel, diagnose, digest, verify
from tests.unit.research import test_historical_clock_v2 as fixtures


class TrimmedSupportLabelTests(unittest.TestCase):
    def test_duel_below_minimum_after_trim_is_support_not_outlier(self):
        # 105 informative rows: Pearson is excellent before and after trimming, but the joint trim
        # leaves fewer than 100 rows. V2.3 reported OUTLIER_SENSITIVE; the cause is missing support.
        rng = random.Random(5)
        x = [rng.uniform(-1, 1) or .5 for _ in range(105)]
        z = [rng.uniform(-1, 1) or .5 for _ in x]
        times = [i * 600 for i in range(105)]
        window = Feed("ValetaxIntl-Live2", "EURUSD.vx", "raw", 5, 0, 86400, "")
        reason, evidence = _robust_duel(window, times, x, list(x), z)
        self.assertEqual(reason, "INSUFFICIENT_TRIMMED_SUPPORT")
        self.assertLess(evidence["trimmed_common"], 100)
        self.assertGreaterEqual(float(evidence["r_common"]), .95)

    def test_real_outlier_still_reported_as_outlier(self):
        rng = random.Random(6)
        x = [rng.uniform(-1, 1) or .5 for _ in range(288)]
        y = [v * 50 if i < 5 else rng.uniform(-1, 1) or .5 for i, v in enumerate(x)]
        x = [v * 50 if i < 5 else v for i, v in enumerate(x)]
        z = [rng.uniform(-1, 1) or .5 for _ in x]
        window = Feed("ValetaxIntl-Live2", "EURUSD.vx", "raw", 5, 0, 86400, "")
        self.assertEqual(_robust_duel(window, list(range(0, 86400, 300)), x, y, z)[0],
                         "OUTLIER_SENSITIVE")

    def test_reference_gaps_never_labelled_outlier_when_support_is_short(self):
        for seed in range(1, 13):
            with self.subTest(seed=seed):
                fixture = fixtures.ClockTests()
                fixture.setUp()
                self.addCleanup(fixture.doCleanups)
                rng = random.Random(seed)
                ref = [r for r in fixture.reference() if rng.random() > .2]
                body = diagnose(*fixture.inputs(ref_rows=ref))["body"]
                self.assertFalse(body["diagnostic"] == "PASS" and body["winner_offset"] != 2)
                for row in body["comparisons"]:
                    duel = row.get("robust", {})
                    if duel.get("trimmed_common", 100) < 100:
                        self.assertEqual(body["diagnostic"], "INSUFFICIENT_TRIMMED_SUPPORT")


class EvidenceScopeAndProvenanceTests(fixtures.ClockTests):
    def test_observed_rows_are_sample_level_coverage(self):
        rows = [list(r) for r in self.reference()]
        flat = self.rows[100][0]  # one reference bar repeats its predecessor: zero return
        index = next(i for i, r in enumerate(rows) if r[0] == flat)
        rows[index] = [flat, *rows[index - 1][1:]]
        body = diagnose(*self.inputs(ref_rows=rows))["body"]
        self.assertEqual(body["diagnostic"], "PASS")
        scope = body["evidence_scope"]
        self.assertEqual((scope["level"], scope["per_timestamp_proof"]), ("SAMPLE", False))
        self.assertEqual(scope["observed"], len(body["observed"]))
        self.assertEqual(scope["informative"], sum(r["informative"] for r in body["observed"]))
        self.assertLess(scope["informative"], scope["observed"])
        self.assertLessEqual(scope["min_duel_trimmed"], scope["min_duel_common"])
        self.assertLessEqual(scope["min_duel_common"], scope["informative"])

    def test_report_binds_dependency_hashes(self):
        args = self.inputs()
        report = diagnose(*args)
        code = report["body"]["code"]
        for name, value in code["dependencies"].items():
            source = Path(importlib.import_module(name).__file__).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(value, hashlib.sha256(source).hexdigest(), name)
        self.assertIn("katarina.engines.exposure", code["dependencies"])
        forged = json.loads(json.dumps(report))
        forged["body"]["code"]["dependencies"]["katarina.engines.exposure"] = "0" * 64
        forged["sha256"] = digest(forged["body"])
        with self.assertRaisesRegex(ValueError, "REPORT_MISMATCH"):
            verify(forged, *args)


if __name__ == "__main__":
    unittest.main()
