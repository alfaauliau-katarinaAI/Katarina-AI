import json
import subprocess
import sys
import unittest
from dataclasses import asdict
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
        self.assertEqual(matching_clock_rules([(plan, pin, raw, ref)]),
                         {"fixed": 2, "EU": 2, "US": 1})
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
            fixture.rows = [[start + i * 300, *row[1:]] for i, row in enumerate(fixture.rows)]
            fixture.start = start
            samples.append(fixture.inputs(offset=offset))
        self.assertEqual(matching_clock_rules(samples), {"EU": 2})
