"""A0-D2: MT5 answers a request before its local history window ("Max bars in chart") with the
earliest stored bar instead of nothing. The exporter must not convert that bar with another
chunk's clock shift; it reports the chunk as unavailable and keeps the holdout guard."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from katarina.research.dev_dataset import DEV_CUTOFF_UTC, export_dev_bars, load_dev_dataset
from katarina.research.validation import ValidationError
from tests.unit.research.test_dev_dataset_wp8a import FRAMES, FakeBroker, bar

UTC = timezone.utc
ORIGIN = datetime(2025, 10, 20, tzinfo=UTC)
FIRST = datetime(2025, 10, 27, tzinfo=UTC)  # first locally stored bar (UTC)
EU_STANDARD = datetime(2025, 10, 26, tzinfo=UTC)


class MaxBarsBroker(FakeBroker):
    def shift(self, utc):
        return 3 if utc < EU_STANDARD else 2

    def verified_historical_bar_shift(self, symbol, timeframe, start, end):
        return dict(verified=True, time_basis="INDEPENDENT_UTC",
                    shift_hours=self.shift(start), source_sha256="d" * 64)

    def copy_rates_range(self, symbol, timeframe, start, end):
        server = FIRST + timedelta(hours=self.shift(FIRST))
        low = max(start, server)
        if low >= end:
            return [bar(server)]
        return [bar(low), bar(low + timedelta(seconds=FRAMES[timeframe]))]


class OutOfRangeTests(unittest.TestCase):
    def test_earliest_bar_outside_request_is_reported_not_shifted(self):
        # Before the fix this raised development_bar_time_unaligned: the 27 Oct bar was
        # converted with the +3 shift of a 20-25 Oct chunk.
        with tempfile.TemporaryDirectory() as tmp:
            manifest = export_dev_bars(MaxBarsBroker(), ("EURUSD.vx",), start=ORIGIN,
                                       end=ORIGIN + timedelta(days=9), chunk_days=1, out=tmp)
            gaps = manifest["files"]["EURUSD.vx/M5.csv.gz"]["gaps"]
            unavailable = [g for g in gaps if g["reason"] == "BROKER_RETURNED_OUT_OF_RANGE"]
            self.assertEqual([g["start_utc"][:10] for g in unavailable],
                             [f"2025-10-{d}" for d in range(20, 27)])
            bars = load_dev_dataset(tmp)["EURUSD.vx"]["M5"]
            self.assertEqual([b["time_utc"] for b in bars[:2]],
                             ["2025-10-27T00:00:00+00:00", "2025-10-27T00:05:00+00:00"])
            self.assertEqual(len({b["time_utc"] for b in bars}), len(bars))

    def test_out_of_range_holdout_row_still_fails_closed(self):
        class FutureBroker(FakeBroker):
            def copy_rates_range(self, symbol, timeframe, start, end):
                return [bar(DEV_CUTOFF_UTC + timedelta(days=30))]

        with tempfile.TemporaryDirectory() as tmp, \
                self.assertRaisesRegex(ValidationError, "holdout_data_forbidden"):
            export_dev_bars(FutureBroker(), ("EURUSD.vx",), start=ORIGIN,
                            end=ORIGIN + timedelta(days=1), out=tmp)


if __name__ == "__main__":
    unittest.main()
