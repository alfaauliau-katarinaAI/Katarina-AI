import hashlib
import json
import math
import random
import tempfile
import unittest
from dataclasses import asdict, replace
from pathlib import Path

from katarina.research.historical_clock_v2 import Feed, Plan, diagnose, digest, verify


class ClockTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raw, self.ref = (Path(temp.name) / name for name in ("raw", "ref"))
        rng = random.Random(42)
        self.start = 1742256000  # EU standard, US daylight time
        self.rows = []
        price = 100.0
        for i in range(288):
            price *= math.exp(rng.uniform(-.001, .001))
            self.rows.append([self.start + i * 300, price, price, price, price])

    def inputs(self, raw_rows=None, ref_rows=None, minutes=5, offset=2):
        def write(path, source, symbol, clock, rows, start, step):
            meta = dict(source=source, symbol=symbol, clock=clock, minutes=step)
            data = json.dumps(dict(metadata=meta, bars=rows)).encode()
            path.write_bytes(data)
            return Feed(**meta, start=start, end=start + 86400,
                        sha256=hashlib.sha256(data).hexdigest())
        raw = write(self.raw, "ValetaxIntl-Live2", "EURUSD.vx", "raw",
                    [[t + offset * 3600, *p] for t, *p in self.rows] if raw_rows is None else raw_rows,
                    self.start + offset * 3600, 5)
        ref = write(self.ref, "synthetic", "EURUSD", "UTC",
                    self.rows if ref_rows is None else ref_rows, self.start, minutes)
        plan = Plan(raw, ref, 50000, "unit-fixture", "pending")
        return plan, digest(asdict(plan)), self.raw, self.ref

    def test_replay_and_tamper(self):
        args = self.inputs()
        report = diagnose(*args)
        self.assertEqual(report, diagnose(*args))
        self.assertEqual(len(report["body"]["candidates"]), 27)
        verified = report["body"]["observed"]
        self.assertEqual(len(verified), 287)
        self.assertTrue(all(v["offset"] == 2 and v["us_dst"] and not v["eu_dst"] for v in verified))
        verify(report, *args)
        verified.pop()
        report["sha256"] = digest(report["body"])
        with self.assertRaisesRegex(ValueError, "REPORT_MISMATCH"):
            verify(report, *args)
        self.ref.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "SOURCE_HASH"):
            verify(report, *args)

    def test_incomplete_m1_bucket_breaks_two_returns(self):
        minutes = [[t + i * 60, *p] for t, *p in self.rows for i in range(5)]
        minutes.pop(301)
        report = diagnose(*self.inputs(ref_rows=minutes, minutes=1))
        self.assertEqual(len(report["body"]["observed"]), 285)

    def test_bad_bars(self):
        for rows, reason in [
            ([[self.start + 400 * 86400, 1, 1, 1, 1]], "OUT_OF_RANGE"),
            ([self.rows[0]] * 2, "DUPLICATE_BAR"),
            ([[self.start + 1, 1, 1, 1, 1]], "ALIGNMENT"),
            ([[self.start, 1, 1, 1, float("nan")]], "OHLC"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                diagnose(*self.inputs(ref_rows=rows))

    def test_diagnostic_rejections(self):
        for rows, reason in [
            ([[t, *[p * 100 for p in prices]] for t, *prices in self.rows], "SCALE_ANOMALY"),
            (self.rows[:99], "INSUFFICIENT_CANDIDATES"),
            ([[t, 1, 1, 1, 1] for t, *_ in self.rows], "INSUFFICIENT_CANDIDATES"),
        ]:
            with self.subTest(reason=reason):
                self.assertEqual(diagnose(*self.inputs(ref_rows=rows))["body"]["diagnostic"], reason)
        self.rows = [[t, *self.rows[i % 12][1:]] for i, (t, *_) in enumerate(self.rows)]
        self.assertEqual(diagnose(*self.inputs())["body"]["diagnostic"], "AMBIGUOUS_OFFSET")

    def test_plan_checked_before_files(self):
        plan, pin, raw, ref = self.inputs()
        raw.unlink()
        for broker, reason in [(replace(plan.broker, end=1791849600), "CUTOFF"),
                               (replace(plan.broker, source="other"), "BROKER_SCOPE")]:
            changed = replace(plan, broker=broker)
            with self.assertRaisesRegex(ValueError, "PLAN_HASH"):
                diagnose(changed, pin, raw, ref)
            with self.assertRaisesRegex(ValueError, reason):
                diagnose(changed, digest(asdict(changed)), raw, ref)

    def test_lineage_and_exact_scope(self):
        plan, _, raw, ref = self.inputs()
        for changed, reason in [
            (replace(plan, reference_blob_oid="a" * 40), "REFERENCE_BLOB"),
            (replace(plan, replaces_plan_sha256="a" * 64), "REPLACEMENT_LINEAGE"),
            (replace(plan, reference=replace(plan.reference, symbol="XAUUSD")), "REFERENCE_LINEAGE"),
            (replace(plan, reference=replace(plan.reference, source="different")), "SOURCE_SCOPE"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                diagnose(changed, digest(asdict(changed)), raw, ref)
