import hashlib
import json
import math
import random
import tempfile
import unittest
from dataclasses import asdict, replace
from pathlib import Path

import katarina.research.historical_clock_v2 as clock
from katarina.research.historical_clock_v2 import Feed, Plan, diagnose, digest, verify

HOUR = 3600


class ClockTests(unittest.TestCase):
    """Synthetic offline fixtures. The reference covers every candidate shift of the broker day."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raw, self.ref = (Path(temp.name) / name for name in ("raw", "ref"))
        self.start = 1742256000  # 2025-03-18: EU standard, US daylight time
        self.context = self.walk(self.start - 16 * HOUR, 56 * 12, seed=42)
        self.rows = [row for row in self.context if self.start <= row[0] < self.start + 86400]
        self.ppm = 50000
        self.reviewer = "pending"

    @staticmethod
    def walk(start, count, seed=42, sd=.001):
        rng = random.Random(seed)
        price, rows = 100.0, []
        for i in range(count):
            price *= math.exp(rng.uniform(-sd, sd))
            rows.append([start + i * 300, price, price, price, price])
        return rows

    def window(self, offset=2):
        broker = self.start + offset * HOUR
        return broker, broker - 15 * HOUR, broker + 86400 + 13 * HOUR

    def reference(self, offset=2):
        _, first, last = self.window(offset)
        return [list(row) for row in self.context if first <= row[0] < last]

    def inputs(self, raw_rows=None, ref_rows=None, minutes=5, offset=2, ppm=None, reviewer=None):
        broker_start, ref_start, ref_end = self.window(offset)

        def write(path, source, symbol, clock_name, rows, start, end, step):
            meta = dict(source=source, symbol=symbol, clock=clock_name, minutes=step)
            data = json.dumps(dict(metadata=meta, bars=rows)).encode()
            path.write_bytes(data)
            return Feed(**meta, start=start, end=end, sha256=hashlib.sha256(data).hexdigest())

        raw = write(self.raw, "ValetaxIntl-Live2", "EURUSD.vx", "raw",
                    [[t + offset * HOUR, *p] for t, *p in self.rows] if raw_rows is None else raw_rows,
                    broker_start, broker_start + 86400, 5)
        ref = write(self.ref, "synthetic", "EURUSD", "UTC",
                    self.reference(offset) if ref_rows is None else ref_rows, ref_start, ref_end, minutes)
        plan = Plan(raw, ref, ppm or self.ppm, "unit-fixture", reviewer or self.reviewer)
        return plan, digest(asdict(plan)), self.raw, self.ref

    def test_replay_and_tamper(self):
        args = self.inputs()
        report = diagnose(*args)
        self.assertEqual(report, diagnose(*args))
        body = report["body"]
        self.assertEqual(len(body["candidates"]), 27)
        self.assertEqual((body["diagnostic"], body["winner_offset"]), ("PASS", 2))
        verified = body["observed"]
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
        minutes = [[t + i * 60, *p] for t, *p in self.reference() for i in range(5)]
        minutes.pop((13 * 12 + 60) * 5 + 1)  # one minute inside the bars the winner observes
        report = diagnose(*self.inputs(ref_rows=minutes, minutes=1))
        self.assertEqual(report["body"]["diagnostic"], "PASS")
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
            ([[t, *[p * 100 for p in prices]] for t, *prices in self.reference()], "SCALE_ANOMALY_FIT"),
            (self.reference()[:99], "INSUFFICIENT_CANDIDATES"),
            ([[t, 1, 1, 1, 1] for t, *_ in self.reference()], "INSUFFICIENT_CANDIDATES"),
        ]:
            with self.subTest(reason=reason):
                self.assertEqual(diagnose(*self.inputs(ref_rows=rows))["body"]["diagnostic"], reason)
        self.context = [[t, *self.context[i % 12][1:]] for i, (t, *_) in enumerate(self.context)]
        self.rows = [row for row in self.context if self.start <= row[0] < self.start + 86400]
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
            (replace(plan, version="historical-clock-v2.1"), "METHOD_VERSION"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                diagnose(changed, digest(asdict(changed)), raw, ref)


class AuditRegressionTests(ClockTests):
    """Regression tests for audit findings F1-F7 (review 6177209342 on 45878348)."""

    def spiked(self, wrong=7, true=2, spike=None, k_raw=200):
        """One shared one-bar spike, aligned so that it pairs only at the wrong offset."""
        spike = spike or math.exp(.45 * self.ppm / 1e6)
        raw = [[t + true * HOUR, *p] for t, *p in self.rows]
        ref = self.reference(true)
        first_ref = self.window(true)[1]
        k_ref = (raw[k_raw][0] - wrong * HOUR - first_ref) // 300
        for rows, k in ((raw, k_raw), (ref, k_ref)):
            for j, x in ((k, spike), (k + 1, 1 / spike)):
                rows[j] = [rows[j][0], *[v * x for v in rows[j][1:]]]
        return raw, ref

    def test_f1_single_spike_cannot_pass_at_wrong_offset(self):
        for ppm in (100000, 50000, 20000, 10000, 5000, 3000, 2000):
            with self.subTest(ppm=ppm):
                self.ppm = ppm
                try:
                    body = diagnose(*self.inputs(*self.spiked(), ppm=ppm))["body"]
                except ValueError as error:  # bar-level rejection is fail-closed, never PASS
                    self.assertEqual(str(error), "SCALE_ANOMALY_BAR")
                    continue
                self.assertFalse(body["diagnostic"] == "PASS" and body["winner_offset"] != 2, body["diagnostic"])
        self.ppm = 50000
        body = diagnose(*self.inputs(*self.spiked(), ppm=50000))["body"]
        self.assertEqual(body["diagnostic"], "OUTLIER_SENSITIVE")
        self.assertEqual(body["winner_offset"], 7)
        trimmed = {c["offset"]: float(c["r_trimmed"]) for c in body["candidates"]}
        self.assertEqual(max(trimmed, key=trimmed.get), 2)

    def test_f2_one_informative_return_is_insufficient(self):
        self.context = [[t, *([100.0] * 4 if t < self.start + 12 * HOUR else [100.5] * 4)]
                        for t, *_ in self.context]
        self.rows = [row for row in self.context if self.start <= row[0] < self.start + 86400]
        body = diagnose(*self.inputs())["body"]
        self.assertEqual(body["diagnostic"], "INSUFFICIENT_CANDIDATES")
        self.assertTrue(all(c["r"] is None and c["informative_pairs"] <= 1 for c in body["candidates"]))

    def test_f3_partial_reference_coverage_blocks(self):
        # Before the fix, a reference covering only part of the shifts still produced PASS
        # because the margin was measured against whichever offsets reached 100 pairs.
        ref = [row for row in self.reference() if self.start <= row[0] < self.start + 16 * HOUR]
        body = diagnose(*self.inputs(ref_rows=ref))["body"]
        self.assertEqual(body["diagnostic"], "INSUFFICIENT_CANDIDATES")

    def test_f3_rivals_compared_on_common_support(self):
        ref = [row for row in self.reference() if not self.start + 4 * HOUR <= row[0] < self.start + 5 * HOUR]
        body = diagnose(*self.inputs(ref_rows=ref))["body"]
        self.assertEqual((body["diagnostic"], body["winner_offset"]), ("PASS", 2))
        pairs = {c["offset"]: c["pairs"] for c in body["candidates"]}
        self.assertEqual(len(body["comparisons"]), 26)
        for row in body["comparisons"]:
            self.assertLessEqual(row["common_pairs"], min(pairs[2], pairs[row["rival"]]))
            self.assertGreaterEqual(float(row["r_winner"]) - float(row["r_rival"]), .10)

    def test_f4_reviewer_identity_code_hash_and_approval_split(self):
        plan, _, raw, ref = self.inputs()
        for name in ("alice", "", " pending", "github:", "github:-bad"):
            with self.subTest(reviewer=name), self.assertRaisesRegex(ValueError, "REVIEWER_IDENTITY"):
                changed = replace(plan, reviewer=name)
                diagnose(changed, digest(asdict(changed)), raw, ref)
        args = self.inputs()
        report = diagnose(*args)
        self.assertEqual(report["body"]["review"],
                         dict(reviewer="pending", status="PENDING", approval="NOT_GRANTED_BY_VALIDATOR"))
        source = Path(clock.__file__).read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(report["body"]["code"]["module_sha256"], hashlib.sha256(source).hexdigest())
        verify(report, *args)
        with self.assertRaisesRegex(ValueError, "REVIEW_PENDING"):
            verify(report, *args, require_reviewer=True)
        forged = json.loads(json.dumps(report))
        forged["body"]["code"]["module_sha256"] = "0" * 64
        forged["sha256"] = digest(forged["body"])
        with self.assertRaisesRegex(ValueError, "REPORT_MISMATCH"):
            verify(forged, *args)
        named = self.inputs(reviewer="github:yura-reviewer")
        report = diagnose(*named)
        self.assertEqual(report["body"]["review"]["status"], "CLAIMED_UNVERIFIED")
        self.assertEqual(report["body"]["formal_gate"], "BLOCKED")
        verify(report, *named, require_reviewer=True)

    def test_f6_bar_and_fit_scale_reasons_differ(self):
        ref = self.reference()
        ref[100] = [ref[100][0], *[p * 100 for p in ref[100][1:]]]
        with self.assertRaisesRegex(ValueError, "SCALE_ANOMALY_BAR$"):
            diagnose(*self.inputs(ref_rows=ref))
        scaled = [[t, *[p * 1.2 for p in prices]] for t, *prices in self.reference()]
        self.assertEqual(diagnose(*self.inputs(ref_rows=scaled))["body"]["diagnostic"], "SCALE_ANOMALY_FIT")

    def test_f7_reference_window_and_file_bounds(self):
        plan, _, raw, ref = self.inputs()
        b = plan.broker
        for start, end in [(b.start, b.end), (b.start - 400 * 86400, b.end),
                           (b.start - 14 * HOUR, b.end + 13 * HOUR), (b.start - 15 * HOUR, b.end + 11 * HOUR),
                           (b.start - 17 * HOUR, b.end + 13 * HOUR), (b.start - 15 * HOUR, b.end + 15 * HOUR)]:
            with self.subTest(start=start, end=end), self.assertRaisesRegex(ValueError, "REFERENCE_WINDOW"):
                changed = replace(plan, reference=replace(plan.reference, start=start, end=end))
                diagnose(changed, digest(asdict(changed)), raw, ref)
        big = b"x" * (clock.MAX_FEED_BYTES + 1)
        ref.write_bytes(big)
        changed = replace(plan, reference=replace(plan.reference, sha256=hashlib.sha256(big).hexdigest()))
        with self.assertRaisesRegex(ValueError, "FEED_TOO_LARGE"):
            diagnose(changed, digest(asdict(changed)), raw, ref)

    def test_frozen_parameters_are_reported(self):
        method = diagnose(*self.inputs())["body"]["method"]
        self.assertEqual(method, dict(offsets=[-12, 14], min_informative_pairs=100, min_r="0.95",
                                      min_margin="0.1", trim_extremes=5))


if __name__ == "__main__":
    unittest.main()
