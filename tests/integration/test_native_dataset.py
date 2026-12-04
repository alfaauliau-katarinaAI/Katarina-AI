"""R3 and N1 offline contract, including both formal research commands."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.research import replay_technical_signals, simulate_setups
from katarina.research.dev_dataset import _bar_stream, export_dev_bars, load_dev_dataset
from katarina.research.validation import ValidationError, canonical, sha256_text
from tests.unit.research._manifest_fixture import fixture_pin
from tests.unit.research.test_dev_dataset_wp8a import FRAMES, FakeBroker, bar

UTC = timezone.utc
START = datetime(2025, 9, 1, 0, 7, tzinfo=UTC)


class NativeBroker(FakeBroker):
    def __init__(self, shift, change=None, after=None):
        super().__init__()
        self.shift, self.change, self.after = shift, change, after

    def account_info(self):
        return SimpleNamespace(server="fixture-native")

    def historical_bar_segment_end(self, symbol, timeframe, start, end):
        return self.change if self.change and start < self.change < end else end

    def verified_historical_bar_shift(self, symbol, timeframe, start, end):
        assert not self.change or not start < self.change < end
        shift = self.after if self.change and start >= self.change else self.shift
        excluded = []
        if self.change and self.after < self.shift:
            boundary = int(self.change.timestamp())
            excluded = [[boundary + self.after*3600, boundary + self.shift*3600]]
        return dict(symbol=symbol, timeframe=timeframe, raw_exclusions=excluded, time_basis="INDEPENDENT_UTC",
                    shift_hours=shift, verified=True, source_sha256="f" * 64)

    def copy_rates_range(self, symbol, timeframe, start, end):
        step = FRAMES[timeframe]
        assert int(start.timestamp()) % step == 0
        return [bar(datetime.fromtimestamp(t, UTC)) for t in range(int(start.timestamp()),
                                                                    int(end.timestamp()) + 1, step)]


class NativeTests(unittest.TestCase):
    def test_native_round_trip(self):
        for shift in (2, 3, 0, -5):
            with self.subTest(shift=shift), tempfile.TemporaryDirectory() as tmp:
                end = START + timedelta(days=3, minutes=10)
                export_dev_bars(NativeBroker(shift), ["EURUSD"], start=START, end=end, out=tmp, chunk_days=1)
                data = load_dev_dataset(tmp, manifest_pin=fixture_pin(tmp))["EURUSD"]
                for tf, rows in data.items():
                    step = FRAMES[tf]
                    expected = range(int(START.timestamp()) + shift*3600, int(end.timestamp()) + shift*3600)
                    first = expected.start + (-expected.start) % step
                    self.assertEqual([int(r["server_open_epoch"]) for r in rows],
                                     list(range(first, expected.stop-step+1, step)))
                    for r in rows:
                        opened = datetime.fromisoformat(r["time_utc"])
                        self.assertEqual(int(r["server_open_epoch"]), int(opened.timestamp()) + shift*3600)
                        self.assertEqual(opened + timedelta(seconds=step), datetime.fromisoformat(r["closed_at_utc"]))
                        self.assertEqual((r["open"],r["high"],r["low"],r["close"]), (1.1,1.2,1.0,1.15))

    def test_transition_partition(self):
        for before, after in ((2,3),(3,2)):
            change = datetime(2025, 3, 30, 1, tzinfo=UTC) if before < after else datetime(2025, 10, 26, 1, tzinfo=UTC)
            start = change - timedelta(days=1) + timedelta(minutes=7)
            end = change + timedelta(days=1)
            for tf in ("M5","H4"):
                events = _bar_stream(NativeBroker(before, change, after), "EURUSD", tf, start, end, 7, [])
                cursor, seen, gap_seconds = start, set(), 0
                for row, gap in events:
                    low, high = map(datetime.fromisoformat, (row[0],row[-1]) if row else gap[:2])
                    self.assertEqual(low, cursor)
                    if row:
                        self.assertFalse(low < change < high)
                        self.assertNotIn(row[-2], seen)
                        seen.add(row[-2])
                    else:
                        gap_seconds += (high-low).total_seconds()
                    cursor = high
                self.assertEqual(cursor,end)
                self.assertTrue(seen)
                if before > after:
                    self.assertGreaterEqual(gap_seconds,7200)

    def test_fall_alias_even_when_other_side_outside_request(self):
        change = datetime(2025, 10, 26, 1, tzinfo=UTC)
        events = list(_bar_stream(NativeBroker(3, change, 2), "EURUSD", "M5", change,
                                  change+timedelta(hours=2), 1, []))
        self.assertEqual(sum(row is not None for row, _ in events), 12)
        self.assertEqual(sum(gap is not None and gap[2] == "BROKER_CLOCK_FOLD" for _, gap in events), 12)

    def test_native_h4_asof_and_cutoff(self):
        from katarina.research.dev_dataset import DEV_CUTOFF_UTC
        from tests.unit.research.test_wp4_replay import Spy

        start = DEV_CUTOFF_UTC - timedelta(days=11)
        with tempfile.TemporaryDirectory() as tmp:
            export_dev_bars(NativeBroker(3), ["EURUSD"], start=start, end=DEV_CUTOFF_UTC, out=tmp)
            bars = load_dev_dataset(tmp, manifest_pin=fixture_pin(tmp))["EURUSD"]
            last = datetime.fromisoformat(bars["H4"][-1]["closed_at_utc"])
            self.assertEqual(last, DEV_CUTOFF_UTC - timedelta(hours=3))
            spy = Spy()
            replay_technical_signals.replay_symbol(bars, "EURUSD", point=.01, pipeline=spy, max_cycles=4000)
            self.assertTrue(spy.calls)
            for call in spy.calls:
                asof = int(call["as_of_utc"].timestamp())
                expected = ((asof + 10800) // 14400) * 14400 - 10800
                self.assertEqual(int(call["candles"]["H4"][-1].closed_at_utc.timestamp()), expected)

    def test_checkpoint_native_restart_and_freeze(self):
        change = datetime(2025, 9, 2, 1, tzinfo=UTC)
        end = change + timedelta(days=1)
        class Interrupted(NativeBroker):
            failed = False
            queries = 0
            def copy_rates_range(self, symbol, timeframe, start, end):
                if timeframe == "H4":
                    self.queries += 1
                    if self.queries == 2 and not self.failed:
                        self.failed = True
                        raise RuntimeError("fixture interrupt")
                return super().copy_rates_range(symbol, timeframe, start, end)
        with tempfile.TemporaryDirectory() as tmp:
            broker = Interrupted(3, change, 2)
            out = Path(tmp) / "resumed"
            args = dict(start=START, end=end, chunk_days=1, resume=True)
            with self.assertRaisesRegex(RuntimeError, "fixture interrupt"):
                export_dev_bars(broker, ["EURUSD"], out=out, **args)
            export_dev_bars(broker, ["EURUSD"], out=out, **args)
            clean = Path(tmp) / "clean"
            export_dev_bars(NativeBroker(3, change, 2), ["EURUSD"], out=clean, **args)
            self.assertEqual(fixture_pin(out), fixture_pin(clean))
            self.assertEqual(load_dev_dataset(out, manifest_pin=fixture_pin(clean)),
                             load_dev_dataset(clean, manifest_pin=fixture_pin(clean)))

    def test_independent_pin_precedes_parse_and_rejects_rehashed_substitution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = export_dev_bars(NativeBroker(2), ["EURUSD"], start=START,
                                   end=START+timedelta(days=2), out=root)
            pin = fixture_pin(root)
            path = root / "manifest.json"
            data["files"]["EURUSD/H4.csv.gz"]["point"] *= 10
            data.pop("manifest_sha256")
            data["manifest_sha256"] = sha256_text(canonical(data))
            path.write_text(canonical(data))
            with patch("katarina.research.dev_dataset.json.loads", side_effect=AssertionError("parsed")):
                for supplied in (None, "", pin):
                    with self.assertRaisesRegex(ValidationError, "external_manifest_pin"):
                        load_dev_dataset(root, manifest_pin=supplied)
            with self.assertRaisesRegex(ValidationError, "external_manifest_pin"):
                replay_technical_signals.main(["--bars-dir",tmp,"--manifest-sha256",pin,"--out",tmp+".out"])
            # simulate_setups also requires a registered hypothesis before consuming bars.
            with patch.object(simulate_setups, "validate_registration", return_value={"spec":{"symbol":"EURUSD"}}):
                with self.assertRaisesRegex(ValidationError,"external_manifest_pin"):
                    simulate_setups.main(["--dataset",tmp,"--manifest-sha256",pin,"--workspace",tmp,
                                          "--hypothesis","fixture","--out",tmp+".out"])
