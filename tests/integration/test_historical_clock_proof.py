"""End-to-end signed synthetic review, formal interval, WP8d and V2 packet."""
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from katarina.persistence.canonical import canonical_json_bytes
from katarina.research.bar_clock_evidence import DEFAULT_CALENDAR_PATH, build_evidence_report
from katarina.research.dev_dataset import load_dev_dataset
from katarina.research.historical_clock_proof import HistoricalClockProofAdapter
from katarina.research.historical_clock_v2 import diagnose, digest
from katarina.research.validation import ValidationError
from tests.unit.research import test_historical_clock_v2 as fixtures


class SignedProofTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.trust = self.root / "trust"
        self.repo = self.trust / "decisions"
        self.repo.mkdir(parents=True)
        self.packet = self.root / "packet"
        self.packet.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "synthetic")
        self.git("config", "user.email", "synthetic@example.invalid")
        self.git("config", "gpg.format", "ssh")
        self.git("config", "core.autocrlf", "false")
        self.policy = {"id": "unit-policy"}
        signers = []
        for role in ("review", "formal"):
            key = self.root / role
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
            pub = key.with_suffix(".pub").read_text().split()
            fingerprint = subprocess.check_output(["ssh-keygen", "-lf", str(key.with_suffix(".pub"))],
                                                   text=True).split()[1]
            self.policy[role] = dict(principal=role, fingerprint=fingerprint)
            signers.append(f"{role} {pub[0]} {pub[1]}")
        (self.trust / "allowed_signers").write_text("\n".join(signers) + "\n")
        f = fixtures.ClockTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.start = getattr(self, "sample_start", datetime(2025, 1, 15, tzinfo=timezone.utc))
        self.end = self.start + timedelta(days=1)
        delta = int(self.start.timestamp()) - f.start
        f.context = [[t + delta, *p] for t, *p in f.context]
        f.rows = [[t + delta, *p] for t, *p in f.rows]
        f.start += delta
        args = f.inputs()
        plan, pin, raw, reference = args
        report = diagnose(*args)
        (self.packet / "plan.json").write_bytes(canonical_json_bytes(asdict(plan)))
        (self.packet / "report.json").write_bytes(canonical_json_bytes(report))
        shutil.copyfile(raw, self.packet / "broker.json")
        shutil.copyfile(reference, self.packet / "reference.json")
        self.legacy = self.root / "legacy.json"
        self.legacy_record = self.wp8(2)
        self.review = self.record("review", plan_sha256=pin, report_sha256=report["sha256"])
        evidence = b"independent synthetic server interval record, M5"
        (self.packet / "interval.evidence").write_bytes(evidence)
        self.formal = self.record("formal", review_sha256=digest(self.review),
                                  wp8_sha256=self.legacy_record["source_sha256"],
                                  interval_sha256=hashlib.sha256(evidence).hexdigest(),
                                  start_utc=self.start.isoformat(), end_utc=self.end.isoformat(),
                                  server=plan.broker.source, symbol=plan.broker.symbol, timeframe="M5", offset=2)
        self.sign("review", self.review)
        self.sign("formal", self.formal)
        self.broker = Mock()
        self.broker.account_info.return_value = SimpleNamespace(server=plan.broker.source)
        self.broker.copy_rates_range.return_value = []

    def wp8(self, shift):
        report = build_evidence_report(DEFAULT_CALENDAR_PATH.read_text(),
                                       [dict(release_utc="2025-01-10T13:30:00+00:00",
                                             shift_hours=shift, bars_sha256="1" * 64)])
        self.legacy.write_text(json.dumps(report))
        return report

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def record(self, role, **fields):
        now = datetime.now(timezone.utc)
        return dict(role=role, principal=role, policy=self.policy["id"], decision="APPROVED",
                    purpose="A0_M5_DEVELOPMENT", schema=1, issued=(now-timedelta(hours=1)).isoformat(),
                    expires=(now+timedelta(hours=1)).isoformat(), **fields)

    def sign(self, role, record, signer=None):
        (self.repo / f"{role}.json").write_bytes(canonical_json_bytes(record))
        self.git("add", f"{role}.json")
        self.git("-c", "gpg.ssh.program=ssh-keygen", "-c", f"user.signingkey={self.root / (signer or role)}",
                 "commit", "-q", "--allow-empty", "-S", "-m", "test decision")
        self.policy[role]["commit"] = self.git("rev-parse", "HEAD")
        (self.trust / "active.json").write_bytes(canonical_json_bytes(self.policy))

    def load(self):
        return HistoricalClockProofAdapter(self.broker, trusted_root=self.trust,
                                           packet=self.packet, wp8_report=self.legacy)

    def test_signed_replay_and_export(self):
        broker = self.load()
        proof = broker.verified_historical_bar_shift("EURUSD.vx", "M5", self.start, self.end)
        self.assertEqual(proof["shift_hours"], 2)
        self.assertEqual(proof["source_sha256"], digest(proof["receipt"]))
        out = self.root / "out"
        self.broker.symbol_info.return_value = SimpleNamespace(point=.01, trade_tick_size=.01,
                                                              trade_contract_size=100.)
        sample = broker.export_m5_sample(out, self.start, self.end)
        self.assertFalse((out / "manifest.json").exists())
        with self.assertRaises(ValidationError):
            load_dev_dataset(out)
        rec = sample["files"]["EURUSD.vx/M5.csv.gz"]
        self.assertEqual(rec["clock_evidence"][0]["receipt"], proof["receipt"])
        for tf in ("M15", "H1", "H4", "tick"):
            with self.assertRaisesRegex(ValidationError, "SCOPE"):
                broker.verified_historical_bar_shift("EURUSD.vx", tf, self.start, self.end)
        for sym, end in [("EURUSD", self.end), ("EURUSD.vx", self.end + timedelta(minutes=5))]:
            with self.assertRaisesRegex(ValidationError, "SCOPE"):
                broker.verified_historical_bar_shift(sym, "M5", self.start, end)
        self.broker.account_info.return_value.server = "wrong"
        with self.assertRaisesRegex(ValidationError, "SERVER"):
            broker.verified_historical_bar_shift("EURUSD.vx", "M5", self.start, self.end)
        (self.trust / "active.json").write_text("{}")
        with self.assertRaisesRegex(ValidationError, "TRUST_CHANGED"):
            broker.verified_historical_bar_shift("EURUSD.vx", "M5", self.start, self.end)

    def test_substitution(self):
        for name in ("interval.evidence", "plan.json", "report.json", "broker.json", "reference.json"):
            p = self.packet / name
            before = p.read_bytes()
            p.write_bytes(b"{}")
            with self.subTest(name=name), self.assertRaises(ValidationError):
                self.load()
            p.write_bytes(before)
        self.sign("review", self.review, signer="formal")
        with self.assertRaisesRegex(ValidationError, "SIGNATURE"):
            self.load()
        self.broker.copy_rates_range.assert_not_called()

    def test_signed_but_stale_code_or_unapproved_report(self):
        p = self.packet / "report.json"
        report = json.loads(p.read_bytes())
        report["body"]["code"]["dependencies"]["katarina.research.dev_dataset"] = "0"*64
        report["sha256"] = digest(report["body"])
        p.write_bytes(canonical_json_bytes(report))
        review = dict(self.review, report_sha256=report["sha256"])
        self.sign("review", review)
        self.sign("formal", dict(self.formal, review_sha256=digest(review)))
        with self.assertRaisesRegex(ValidationError, "REPORT_MISMATCH"):
            self.load()
        self.broker.copy_rates_range.assert_not_called()

    def test_shared_key_rejected_even_with_two_valid_signatures(self):
        review_key = self.root / "review.pub"
        key = " ".join(review_key.read_text().split()[:2])
        (self.trust / "allowed_signers").write_text(f"review {key}\n")
        self.policy["formal"].update(principal="review", fingerprint=self.policy["review"]["fingerprint"])
        self.sign("formal", dict(self.formal, principal="review"), signer="review")
        with self.assertRaisesRegex(ValidationError, "ROLE_CONFLICT"):
            self.load()

    def test_server_switch_during_fetch_cannot_freeze(self):
        broker = self.load()
        self.broker.symbol_info.return_value = SimpleNamespace(point=.01, trade_tick_size=.01,
                                                              trade_contract_size=100.)
        def switch(*args):
            self.broker.account_info.return_value.server = "wrong"
            return []
        self.broker.copy_rates_range.side_effect = switch
        out = self.root / "sample"
        with self.assertRaisesRegex(ValidationError, "SERVER"):
            broker.export_m5_sample(out, self.start, self.end)
        self.assertFalse((out / "sample-manifest.json").exists())

    def test_formal_decisions(self):
        for field, value, reason in [("offset", 3, "SCOPE"), ("decision", "PENDING", "APPROVAL"),
                                     ("expires", self.start.isoformat(), "EXPIRED"),
                                     ("review_sha256", "0"*64, "BINDING"),
                                     ("end_utc", "2026-10-14T00:00:00Z", "INTERVAL"),
                                     ("segments", [], "SCHEMA"), ("wp8_sha256", "0"*64, "WP8_BINDING")]:
            self.sign("formal", dict(self.formal, **{field: value}))
            with self.subTest(field=field), self.assertRaisesRegex(ValidationError, reason):
                self.load()
        legacy = self.wp8(3)
        self.sign("formal", dict(self.formal, wp8_sha256=legacy["source_sha256"]))
        with self.assertRaisesRegex(ValidationError, "WP8_CONFLICT"):
            self.load().verified_historical_bar_shift("EURUSD.vx", "M5", self.start, self.end)
        self.broker.copy_rates_range.assert_not_called()

class TransitionTests(unittest.TestCase):
    def test_signed_interval_crossing_eu_transition_refused(self):
        fixture = SignedProofTests()
        fixture.sample_start = datetime(2025, 3, 30, tzinfo=timezone.utc)
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        with self.assertRaisesRegex(ValidationError, "CLOCK_PROOF_TRANSITION"):
            fixture.load()
        fixture.broker.copy_rates_range.assert_not_called()
