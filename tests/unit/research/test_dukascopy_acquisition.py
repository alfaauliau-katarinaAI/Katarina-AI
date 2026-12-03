"""Network-free acquisition guards: no holdout or overwrite."""
import importlib.util
import lzma
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[3] / "scripts/research/dukascopy_xau_tick.py"
SPEC = importlib.util.spec_from_file_location("dukascopy_acquisition_test", SCRIPT)
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)

class AcquisitionGuardTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.day = date(2024, 1, 2)

    def test_cutoff_rejected_before_io(self):
        with patch.object(m, "fetch_hour") as fetch:
            with self.assertRaisesRegex(ValueError, "DEVELOPMENT_DATE_OUTSIDE_SCOPE"):
                m.acquire_day(m.DEV_CUTOFF, self.root, 0, 1)
            fetch.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_overwrite_rejected(self):
        folder = self.root / self.day.isoformat()
        folder.mkdir()
        with patch.object(m, "fetch_hour") as fetch:
            with self.assertRaises(FileExistsError):
                m.acquire_day(self.day, self.root, 0, 1)
            fetch.assert_not_called()

    def test_missing_hour_incomplete(self):
        with patch.object(m, "fetch_hour", return_value=(None, "HTTP_404_NO_FILE", "fixture")):
            r = m.acquire_day(self.day, self.root, 0, 1)
        self.assertEqual(r["status"], "INCOMPLETE_NOT_BACKTEST_READY")
        self.assertEqual(r["network_or_decode_failures"], 1)

    def test_empty_hour_incomplete(self):
        with patch.object(m, "fetch_hour", return_value=(b"", "HTTP_200", "fixture")):
            r = m.acquire_day(self.day, self.root, 0, 1)
        self.assertEqual(r["status"], "INCOMPLETE_NOT_BACKTEST_READY")
        self.assertEqual(r["network_or_decode_failures"], 1)

    def test_empty_decoded_hour_incomplete(self):
        with patch.object(m, "fetch_hour", return_value=(lzma.compress(b""), "HTTP_200", "fixture")):
            r = m.acquire_day(self.day, self.root, 0, 1)
        self.assertEqual(r["status"], "INCOMPLETE_NOT_BACKTEST_READY")
        self.assertEqual(r["network_or_decode_failures"], 1)

    def test_good_chunk_not_backtest_ready(self):
        raw = m.RECORD.pack(1234, 2065123, 2065012, 0.3, 0.5)
        with patch.object(m, "fetch_hour", return_value=(lzma.compress(raw), "HTTP_200", "fixture")):
            r = m.acquire_day(self.day, self.root, 0, 1)
        self.assertEqual(r["status"], "ACQUIRED_CHUNK_PENDING_REASSEMBLY")
        self.assertEqual(r["tick_count"], 1)
        self.assertEqual(r["orders_sent"], 0)
        self.assertEqual(r["provider"], "Dukascopy (NOT Valetax)")

    def test_invalid_bounds_rejected_before_io(self):
        with patch.object(m, "fetch_hour") as fetch:
            with self.assertRaisesRegex(ValueError, "INVALID_ACQUISITION_BOUNDS"):
                m.acquire_day(self.day, self.root, 0, 2, 23)
            fetch.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])

if __name__ == "__main__":
    unittest.main()
