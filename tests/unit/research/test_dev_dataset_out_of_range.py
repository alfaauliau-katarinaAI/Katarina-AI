"""A0-D2: MT5 answers a request before its local history window ("Max bars in chart") with the
earliest stored bar instead of nothing. The exporter must not convert that bar with another
chunk's clock shift; it reports the chunk as unavailable and keeps the holdout guard."""
from tests.unit.research._manifest_fixture import fixture_pin
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

from katarina.research.dev_dataset import DEV_CUTOFF_UTC, _bar_stream, export_dev_bars, load_dev_dataset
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
        return dict(verified=True, raw_exclusions=[], symbol=symbol, timeframe=timeframe, time_basis="INDEPENDENT_UTC",
                    shift_hours=self.shift(start), source_sha256="d" * 64)

    def copy_rates_range(self, symbol, timeframe, start, end):
        server = FIRST + timedelta(hours=self.shift(FIRST))
        seconds = FRAMES[timeframe]
        server += timedelta(seconds=(-int(server.timestamp())) % seconds)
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
            bars = load_dev_dataset(tmp, manifest_pin=fixture_pin(tmp))["EURUSD.vx"]["M5"]
            self.assertEqual([b["time_utc"] for b in bars[:2]],
                             ["2025-10-27T00:00:00+00:00", "2025-10-27T00:05:00+00:00"])
            self.assertEqual(len({b["time_utc"] for b in bars}), len(bars))

    def test_partial_then_missing_chunk_partitions_entire_request(self):
        start = datetime(2026, 3, 11, tzinfo=UTC)
        day = timedelta(days=1)
        frame = timedelta(minutes=5)
        for missing, reason in [(None, "BROKER_HISTORY_UNAVAILABLE"), ([], "BROKER_SERVER_EMPTY"),
                                ([bar(FIRST)], "BROKER_RETURNED_OUT_OF_RANGE")]:
            with self.subTest(reason=reason):
                class Partial(FakeBroker):
                    def copy_rates_range(self, symbol, timeframe, lower, upper):
                        if lower == start + day:
                            return missing
                        # Unsorted, duplicate, internal gap and one harmless stray.
                        return [bar(lower + 2 * frame), bar(lower), bar(lower), bar(FIRST)]

                events = list(_bar_stream(Partial(), "EURUSD.vx", "M5", start, start + 3 * day, 1, []))
                cursor = start.isoformat()
                gaps = []
                for row, gap in events:
                    begin, end = (row[0], row[-1]) if row else gap[:2]
                    self.assertEqual(begin, cursor)
                    self.assertLess(begin, end)
                    cursor = end
                    if gap:
                        gaps.append(gap)
                self.assertEqual(cursor, (start + 3 * day).isoformat())
                self.assertIn(((start + day).isoformat(), (start + 2 * day).isoformat(), reason), gaps)

    def test_unaligned_start_does_not_split_a_bar_between_chunk_proofs(self):
        start = ORIGIN + timedelta(minutes=1)
        end = ORIGIN + timedelta(days=2)

        class WholeBars(FakeBroker):
            def copy_rates_range(self, symbol, timeframe, lower, upper):
                return [bar(ORIGIN + timedelta(hours=h)) for h in range(4, 48, 4)
                        if lower <= ORIGIN + timedelta(hours=h) <= upper]

        evidence = []
        events = list(_bar_stream(WholeBars(), "EURUSD.vx", "H4", start, end, 1, evidence))
        self.assertEqual(evidence[0]["end_utc"], (ORIGIN + timedelta(days=1)).isoformat())
        gaps = [gap for _, gap in events if gap]
        self.assertEqual(gaps, [(start.isoformat(), (ORIGIN + timedelta(hours=4)).isoformat(),
                                 "BROKER_BAR_GAP")])
        self.assertEqual(len(events), 12)
        self.assertEqual(events[-1][0][-1], end.isoformat())

    def test_unverified_stray_checks_latest_possible_close_before_prices(self):
        from unittest.mock import Mock
        broker = Mock(wraps=MaxBarsBroker())
        end = ORIGIN + timedelta(days=1)
        for minutes in (60, 12 * 60 + 4, 12 * 60 + 5):
            # Timestamp only: an out-of-window price must never be inspected.
            broker.copy_rates_range.return_value = [
                {"time": int((DEV_CUTOFF_UTC - timedelta(minutes=minutes)).timestamp())}]
            with self.subTest(minutes=minutes):
                stream = _bar_stream(broker, "EURUSD.vx", "M5", ORIGIN, end, 1, [])
                if minutes == 12 * 60 + 5:
                    self.assertEqual(list(stream), [(None, (ORIGIN.isoformat(), end.isoformat(),
                                                            "BROKER_RETURNED_OUT_OF_RANGE"))])
                else:
                    with self.assertRaisesRegex(ValidationError, "holdout_data_forbidden"):
                        list(stream)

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
