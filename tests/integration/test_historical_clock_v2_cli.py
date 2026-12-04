import json
import subprocess
import sys
import unittest
from dataclasses import asdict, replace
from pathlib import Path

from tests.unit.research import test_historical_clock_v2 as fixtures
from katarina.research.historical_clock_v2 import matching_clock_rules


class OfflineClockIntegration(unittest.TestCase):
    def test_pinned_file_replay(self):
        fixture = fixtures.ClockTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        plan, pin, raw, ref = fixture.inputs()
        plan_file = raw.with_name("plan")
        plan_file.write_text(json.dumps(asdict(plan)))
        cli = Path(__file__).resolve().parents[2] / "scripts/research/historical_clock_v2.py"
        command = [sys.executable, str(cli), str(plan_file), pin, str(raw), str(ref)]
        first = subprocess.check_output(command)
        report = raw.with_name("report")
        report.write_bytes(first)
        subprocess.run(command + ["--verify", str(report)], check=True)
        single = matching_clock_rules([(plan, pin, raw, ref)])
        self.assertEqual((single["status"], single["rules"]), ("AMBIGUOUS", {"fixed": 2, "EU": 2, "US": 1}))
        self.assertEqual(single["coverage"]["valid_for"], "OBSERVED_RAW_TIMESTAMPS_ONLY")
        with self.assertRaisesRegex(ValueError, "DUPLICATE_SAMPLE"):
            matching_clock_rules([(plan, pin, raw, ref)] * 2)
        pending = subprocess.run(command + ["--verify", str(report), "--require-reviewer"], capture_output=True)
        self.assertNotEqual(pending.returncode, 0)
        self.assertIn(b"REVIEW_PENDING", pending.stderr)
        ref.write_bytes(b"changed")
        failed = subprocess.run(command + ["--verify", str(report)], capture_output=True)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn(b"SOURCE_HASH", failed.stderr)

    def test_three_dates_distinguish_eu_from_us_and_fixed(self):
        from datetime import datetime, timezone

        samples = []
        for day, offset in [("2025-03-03", 2), ("2025-03-17", 2), ("2025-04-01", 3)]:
            fixture = fixtures.ClockTests()
            fixture.setUp()
            self.addCleanup(fixture.doCleanups)
            start = int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())
            shift = start - fixture.start
            fixture.context = [[t + shift, *row] for t, *row in fixture.context]
            fixture.rows = [[t + shift, *row] for t, *row in fixture.rows]
            fixture.start = start
            samples.append(fixture.inputs(offset=offset))
        result = matching_clock_rules(samples)
        self.assertEqual((result["status"], result["rules"]), ("UNIQUE", {"EU": 2}))
        coverage = result["coverage"]
        self.assertEqual((coverage["samples"], coverage["symbol"], coverage["eu_dst_states"],
                          coverage["us_dst_states"]), (3, "EURUSD.vx", [False, True], [False, True]))
        with self.assertRaisesRegex(ValueError, "OFFSET_CONFLICT|DIAGNOSTIC_REJECTED|SCOPE_CONFLICT"):
            other = fixtures.ClockTests()
            other.setUp()
            self.addCleanup(other.doCleanups)
            plan, pin, raw, ref = other.inputs()
            changed = replace(plan, broker=replace(plan.broker, symbol="XAUUSD.vx"))
            matching_clock_rules(samples + [(changed, pin, raw, ref)])
