"""WP8a restart, integrity and resource limits with isolated mock inputs."""
from tests.unit.research._manifest_fixture import fixture_pin
import hashlib
import json
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from katarina.research.dev_dataset import export_dev_bars, load_dev_dataset
from katarina.research.tick_replay.dataset import load_ticks
from katarina.research.validation import ValidationError, canonical, sha256_text
from tests.unit.research import _tick_replay_fixtures as ticks
from tests.unit.research.test_dev_dataset_wp8a import FakeBroker, bar


class InterruptedBroker(FakeBroker):
    server = "mock-server"
    interrupt = True

    def account_info(self):
        return SimpleNamespace(server=self.server)

    def copy_rates_range(self, symbol, timeframe, start, end):
        self.calls.append((symbol, timeframe, start, end))
        if self.interrupt and len(self.calls) == 2:
            raise RuntimeError("fixture interruption")
        return [bar(start)]


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.broker = InterruptedBroker()
        self.start = datetime(2025, 3, 1, tzinfo=timezone.utc)

    def export(self, out="run"):
        return export_dev_bars(self.broker, ["EURUSD.vx"], start=self.start,
                               end=self.start + timedelta(days=2), chunk_days=1,
                               out=self.root / out, resume=True)

    def interrupt(self):
        with self.assertRaisesRegex(RuntimeError, "fixture interruption"):
            self.export()
        self.assertFalse((self.root / "run/manifest.json").exists())
        self.broker.interrupt = False

    def test_restart_equals_clean_export(self):
        self.interrupt()
        first = self.broker.calls[0]
        resumed = self.export()
        self.assertEqual(self.broker.calls.count(first), 1)
        self.assertEqual(resumed, self.export("clean"))
        self.assertEqual(len(load_dev_dataset(self.root / "run", manifest_pin=fixture_pin(self.root / "run"))["EURUSD.vx"]["M5"]), 2)

    def test_resume_rejects_substituted_input_or_cache(self):
        self.interrupt()
        self.broker.server = "different"
        with self.assertRaisesRegex(ValidationError, "plan_changed"):
            self.export()
        self.broker.server = "mock-server"
        db = sqlite3.connect(self.root / "run/.acquisition.sqlite")
        with db:
            db.execute("update chunks set data=x'00'")
        db.close()
        with self.assertRaisesRegex(ValidationError, "hash_mismatch"):
            self.export()
        self.assertFalse((self.root / "run/manifest.json").exists())

    def test_server_switch_and_concurrent_writer_fail_before_checkpoint_commit(self):
        def switch(*args):
            with self.assertRaisesRegex(ValidationError, "development_export_busy"):
                self.export()
            self.broker.server = "switched"
            return []
        self.broker.copy_rates_range = switch
        with self.assertRaisesRegex(ValidationError, "server_changed"):
            self.export()
        db = sqlite3.connect(self.root / "run/.acquisition.sqlite")
        try:
            self.assertEqual(db.execute("select count(*) from chunks").fetchone(), (0,))
        finally:
            db.close()

    def test_low_disk_stops_before_query(self):
        with patch("katarina.research.dev_checkpoint.shutil.disk_usage", return_value=SimpleNamespace(free=1)):
            with self.assertRaisesRegex(ValidationError, "disk_budget"):
                self.export()
        self.assertFalse(self.broker.calls)

    def test_rehashed_manifest_gap_clock_and_metadata(self):
        self.broker.interrupt = False
        self.export()
        path = self.root / "run/manifest.json"
        source = path.read_bytes()
        for key, value, reason in [("gaps", [], "gap_partition"), ("trade_contract_size", 0, "metadata"),
                                   ("clock_evidence", [], "CLOCK_NOT_VERIFIED")]:
            data = json.loads(source)
            data["files"]["EURUSD.vx/M5.csv.gz"][key] = value
            data.pop("manifest_sha256")
            data["manifest_sha256"] = sha256_text(canonical(data))
            path.write_text(canonical(data))
            with self.subTest(key=key), self.assertRaisesRegex(ValidationError, reason):
                load_dev_dataset(path.parent, manifest_pin=fixture_pin(path.parent))

    def test_bounded_tick_loader(self):
        path = self.root / "ticks.csv"
        path.write_bytes(b"time_msc,bid,ask\n1,100,101\n2,101,102\n")
        evidence = replace(ticks.dataset(), tick_file_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(len(load_ticks(path, ticks.CONTRACT, evidence, max_ticks=2)), 2)
        with self.assertRaisesRegex(ValueError, "TICK_MEMORY_BUDGET_EXCEEDED"):
            load_ticks(path, ticks.CONTRACT, evidence, max_ticks=1)
        with self.assertRaisesRegex(ValueError, "SYMBOL_MISMATCH"):
            load_ticks(path, ticks.CONTRACT, replace(evidence, symbol="wrong"))
