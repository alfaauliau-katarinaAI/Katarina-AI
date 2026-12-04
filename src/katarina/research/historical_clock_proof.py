"""Offline conjunctive M5 proof for WP8a. Owner trust material lives outside packets."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from katarina.domain.market_calendar import is_eu_dst, is_us_dst
from katarina.persistence.canonical import canonical_json_bytes
from katarina.research.bar_clock_evidence import BarClockEvidenceAdapter, load_evidence_report
from katarina.research.dev_checkpoint import acquisition
from katarina.research.dev_dataset import DEV_CUTOFF_UTC, _freeze
from katarina.research.historical_clock_v2 import Feed, Plan, _validate, digest, verify
from katarina.research.validation import ValidationError, _utc

RECORD_LIMIT = 65536
PACKET_LIMIT = 8 << 20


def _require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValidationError(reason)


def _read(path: Path, limit: int) -> bytes:
    _require(path.is_file() and not path.is_symlink(), "CLOCK_PROOF_FILE")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    _require(len(data) <= limit, "CLOCK_PROOF_SIZE")
    return data


def _signed_record(root: Path, policy: dict, role: str) -> dict:
    entry = policy[role]
    commit = entry["commit"]
    _require(re.fullmatch("[a-f0-9]{40}", commit) is not None, "CLOCK_PROOF_COMMIT")
    # The repository, its Git configuration and signer store are Owner-controlled.
    # Packet paths or Git refs never select an authority, executable or revision.
    # Ambient Git configuration (global/system files, GIT_* variables) must not
    # either: otherwise any gpg.ssh.program could report a forged "G" status.
    def git(*args: str) -> bytes:
        try:
            with tempfile.TemporaryDirectory() as isolated:
                empty = Path(isolated) / "empty.gitconfig"
                empty.write_bytes(b"")
                env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
                env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(empty))
                return subprocess.run(
                    ["git", "--no-replace-objects", "-C", str(root / "decisions"),
                     "-c", "gpg.format=ssh", "-c", "gpg.ssh.program=ssh-keygen",
                     "-c", f"gpg.ssh.allowedSignersFile={root / 'allowed_signers'}",
                     *args], capture_output=True, check=True, timeout=10, env=env).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValidationError("CLOCK_PROOF_GIT") from exc

    signature = git("show", "-s", "--format=%G?%x00%GS%x00%GF", commit).decode().strip().split("\0")
    _require(signature == ["G", entry["principal"], entry["fingerprint"]]
             and entry["fingerprint"].startswith("SHA256:"), "CLOCK_PROOF_SIGNATURE")
    obj = f"{commit}:{role}.json"
    _require(int(git("cat-file", "-s", obj)) <= RECORD_LIMIT, "CLOCK_PROOF_SIZE")
    contents = git("cat-file", "blob", obj)
    record = json.loads(contents)
    common = {"schema", "role", "principal", "policy", "purpose", "decision", "issued", "expires"}
    fields = ({"plan_sha256", "report_sha256"} if role == "review" else
              {"server", "symbol", "timeframe", "offset", "start_utc", "end_utc", "wp8_sha256",
               "review_sha256", "interval_sha256"})
    _require(isinstance(record, dict) and set(record) == common | fields, "CLOCK_PROOF_SCHEMA")
    _require(contents == canonical_json_bytes(record), "CLOCK_PROOF_NONCANONICAL")
    _require(record["policy"] == policy["id"] and record["role"] == role
             and record["principal"] == entry["principal"] and record["decision"] == "APPROVED"
             and record["purpose"] == "A0_M5_DEVELOPMENT" and type(record["schema"]) is int and record["schema"] == 1,
             "CLOCK_PROOF_APPROVAL")
    return record


class HistoricalClockProofAdapter:
    """Supply an authenticated formal segment as an additional restriction on WP8c/d.

    trusted_root is private operator configuration; packet is untrusted. A single
    instance represents exactly one symbol and segment. Renewal needs a new instance.
    """

    def __init__(self, broker: object, *, trusted_root: Path, packet: Path, wp8_report: Path):
        self._broker = broker
        self._root = trusted_root.resolve(strict=True)
        _require(not self._root.is_relative_to(packet.resolve()) and
                 not packet.resolve().is_relative_to(self._root), "CLOCK_PROOF_TRUST_ROOT")
        try:
            self._load(packet, wp8_report)
        except (KeyError, TypeError, OSError, OverflowError, ValueError) as exc:
            if isinstance(exc, ValidationError):
                raise
            raise ValidationError(f"CLOCK_PROOF_INVALID: {exc}") from exc

    def _trust(self) -> tuple[bytes, bytes]:
        return (_read(self._root / "active.json", RECORD_LIMIT),
                _read(self._root / "allowed_signers", RECORD_LIMIT))

    def _active(self) -> None:
        _require(self._trust() == self._snapshot, "CLOCK_PROOF_TRUST_CHANGED")
        _require(self._issued <= datetime.now(timezone.utc) < self._expires, "CLOCK_PROOF_EXPIRED")

    def _load(self, packet: Path, wp8_report: Path) -> None:
        self._snapshot = self._trust()
        policy = json.loads(self._snapshot[0])
        review = _signed_record(self._root, policy, "review")
        formal = _signed_record(self._root, policy, "formal")
        _require(policy["review"]["principal"] != policy["formal"]["principal"]
                 and policy["review"]["fingerprint"] != policy["formal"]["fingerprint"],
                 "CLOCK_PROOF_ROLE_CONFLICT")
        self._issued = max(_utc(r["issued"]) for r in (review, formal))
        self._expires = min(_utc(r["expires"]) for r in (review, formal))
        self._active()
        _require(formal["review_sha256"] == digest(review), "CLOCK_PROOF_REVIEW_BINDING")
        interval = _read(packet / "interval.evidence", PACKET_LIMIT)
        _require(hashlib.sha256(interval).hexdigest() == formal["interval_sha256"]
                 and bool(interval), "CLOCK_PROOF_INTERVAL_EVIDENCE")
        fields = json.loads(_read(packet / "plan.json", RECORD_LIMIT))
        plan = Plan(broker=Feed(**fields.pop("broker")), reference=Feed(**fields.pop("reference")), **fields)
        report = json.loads(_read(packet / "report.json", PACKET_LIMIT))
        _require(report["sha256"] == review["report_sha256"], "CLOCK_PROOF_REPORT_BINDING")
        _validate(plan, review["plan_sha256"])
        with tempfile.TemporaryDirectory() as temp:
            private = Path(temp)
            for name in ("broker.json", "reference.json"):
                (private / name).write_bytes(_read(packet / name, PACKET_LIMIT))
            verify(report, plan, review["plan_sha256"], private / "broker.json", private / "reference.json")
            legacy_path = private / "wp8.json"
            legacy_path.write_bytes(_read(wp8_report, PACKET_LIMIT))
            legacy = load_evidence_report(legacy_path)
        self._shift = report["body"]["winner_offset"]
        self._server, self._symbol = plan.broker.source, plan.broker.symbol
        self._start, self._end = _utc(formal["start_utc"]), _utc(formal["end_utc"])
        _require(formal["server"] == self._server and formal["symbol"] == self._symbol
                 and formal["timeframe"] == "M5" and type(formal["offset"]) is int
                 and formal["offset"] == self._shift, "CLOCK_PROOF_SCOPE")
        # Formal document supplies coverage; restrict it further to this replayed sample.
        shift_s = self._shift * 3600
        _require(plan.broker.start <= self._start.timestamp() + shift_s
                 < self._end.timestamp() + shift_s <= plan.broker.end
                 and self._end <= DEV_CUTOFF_UTC
                 and all(t.timestamp() % 300 == 0 for t in (self._start, self._end)),
                 "CLOCK_PROOF_INTERVAL")
        last = self._end - timedelta(microseconds=1)
        _require(all(rule(self._start) == rule(last) for rule in (is_eu_dst, is_us_dst)),
                 "CLOCK_PROOF_TRANSITION")
        _require(legacy["source_sha256"] == formal["wp8_sha256"], "CLOCK_PROOF_WP8_BINDING")
        self._legacy = BarClockEvidenceAdapter(self._broker, legacy)
        self._binding = dict(policy=policy["id"], trust_sha256=hashlib.sha256(self._snapshot[0]).hexdigest(),
                             review_commit=policy["review"]["commit"], formal_commit=policy["formal"]["commit"],
                             review_sha256=digest(review), formal_sha256=digest(formal),
                             interval_sha256=formal["interval_sha256"], plan_sha256=review["plan_sha256"],
                             report_sha256=report["sha256"], wp8_sha256=legacy["source_sha256"],
                             server=self._server, symbol=self._symbol, timeframe="M5", offset=self._shift)
        self._active()

    def verified_historical_bar_shift(self, symbol: str, timeframe: str, start: datetime, end: datetime) -> dict:
        self._active()
        start, end = _utc(start), _utc(end)
        _require(symbol == self._symbol and timeframe == "M5" and self._start <= start < end <= self._end
                 and all(t.timestamp() % 300 == 0 for t in (start, end)), "CLOCK_PROOF_SCOPE")
        info = self._broker.account_info()
        _require(getattr(info, "server", None) == self._server, "CLOCK_PROOF_BROKER_SERVER")
        wp8 = self._legacy.verified_historical_bar_shift(symbol, timeframe, start, end)
        _require(wp8["verified"] is True and wp8["shift_hours"] == self._shift
                 and wp8["source_sha256"] == self._binding["wp8_sha256"], "CLOCK_PROOF_WP8_CONFLICT")
        receipt = dict(self._binding, start_utc=start.isoformat(), end_utc=end.isoformat())
        return dict(verified=True, raw_exclusions=wp8["raw_exclusions"], shift_hours=self._shift, time_basis="INDEPENDENT_UTC",
                    source_sha256=digest(receipt), receipt=receipt)

    def export_m5_sample(self, out: Path, start: datetime, end: datetime) -> dict:
        """Freeze only an approved M5 sample; full WP8a loaders require their own manifest."""
        self.verified_historical_bar_shift(self._symbol, "M5", start, end)
        _require(not out.is_symlink(), "CLOCK_PROOF_OUTPUT_PATH")
        with acquisition(out, self._binding, False):
            # Re-check trust snapshot, expiry, server and WP8 just before the manifest becomes visible.
            return _freeze(self, (self._symbol,), _utc(start), _utc(end), out, 1,
                           None, self._server, sample=True,
                           before_publish=lambda: self.verified_historical_bar_shift(self._symbol, "M5", start, end))

    @property
    def TIMEFRAME_M5(self):
        return getattr(self._broker, "TIMEFRAME_M5", "M5")

    def symbol_info(self, symbol: str):
        _require(symbol == self._symbol, "CLOCK_PROOF_SCOPE")
        return self._broker.symbol_info(symbol)

    def copy_rates_range(self, symbol: str, frame, raw_start: datetime, raw_last: datetime):
        _require(frame == self.TIMEFRAME_M5, "CLOCK_PROOF_SCOPE")
        delta = timedelta(hours=self._shift)
        start = _utc(raw_start) - delta
        end = _utc(raw_last) - delta + timedelta(microseconds=1)
        self.verified_historical_bar_shift(symbol, "M5", start, end)
        rows = self._broker.copy_rates_range(symbol, frame, raw_start, raw_last)
        self.verified_historical_bar_shift(symbol, "M5", start, end)
        return rows
