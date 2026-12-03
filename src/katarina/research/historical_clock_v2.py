"""Offline A0 diagnostic. All timestamps are integer open-time epoch coordinates."""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from katarina.domain.market_calendar import is_eu_dst, is_us_dst
from katarina.engines.exposure import pearson
from katarina.persistence.canonical import canonical_json_bytes
from katarina.research.dev_dataset import DEV_CUTOFF_UTC


@dataclass(frozen=True)
class Feed:
    source: str
    symbol: str
    clock: str
    minutes: int
    start: int
    end: int
    sha256: str


@dataclass(frozen=True)
class Plan:
    broker: Feed
    reference: Feed
    # Pre-registered maximum absolute log price difference, in millionths.
    max_log_error_ppm: int
    reference_origin: str
    reviewer: str
    version: str = "historical-clock-v2.1"
    reference_blob_oid: str = ""
    replaces_plan_sha256: str = ""
    replacement_reason: str = ""


def digest(value: dict) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def _validate(plan: Plan, trusted_plan_sha256: str) -> None:
    require(digest(asdict(plan)) == trusted_plan_sha256, "PLAN_HASH")
    require(bool(plan.replaces_plan_sha256) == bool(plan.replacement_reason.strip())
            and (not plan.replaces_plan_sha256 or bool(re.fullmatch("[0-9a-f]{64}", plan.replaces_plan_sha256))),
            "REPLACEMENT_LINEAGE")
    b, r = plan.broker, plan.reference
    require(plan.version == "historical-clock-v2.1", "METHOD_VERSION")
    require(b.source == "ValetaxIntl-Live2" and b.clock == "raw" and b.minutes == 5
            and bool(re.fullmatch(r"[A-Z0-9]+\.vx", b.symbol)), "BROKER_SCOPE")
    require(r.symbol == b.symbol[:-3] and r.clock == "UTC" and r.minutes in (1, 5)
            and bool(r.source.strip()) and r.source != b.source
            and bool(plan.reference_origin.strip()) and bool(plan.reviewer.strip()), "REFERENCE_LINEAGE")
    require(type(plan.max_log_error_ppm) is int and 0 < plan.max_log_error_ppm <= 100000,
            "SCALE_POLICY")
    for feed in (b, r):
        require(type(feed.minutes) is int, "TIMEFRAME")
        step = feed.minutes * 60
        require(all(type(t) is int and t >= 0 and t % step == 0 for t in (feed.start, feed.end))
                and feed.start < feed.end, "WINDOW")
        margin = 12 * 3600 if feed is b else 0
        require(feed.end + margin < DEV_CUTOFF_UTC.timestamp(), "CUTOFF")
        require(bool(re.fullmatch("[0-9a-f]{64}", feed.sha256)), "SOURCE_DIGEST")

    require(b.end - b.start <= 86400, "DAILY_SAMPLE_REQUIRED")


def _unique(items: list) -> dict:
    result = dict(items)
    require(len(result) == len(items), "DUPLICATE_KEY")
    return result


def _closes(path: Path, feed: Feed, limit_ppm: int, blob_oid: str = "") -> dict[int, float]:
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == feed.sha256, "SOURCE_HASH")
    if blob_oid:
        header = f"blob {len(data)}".encode() + bytes([0])
        require(hashlib.sha1(header + data).hexdigest() == blob_oid, "REFERENCE_BLOB")
    packet = json.loads(data, object_pairs_hook=_unique)
    expected = {key: getattr(feed, key) for key in ("source", "symbol", "clock", "minutes")}
    require(isinstance(packet, dict) and packet.get("metadata") == expected, "SOURCE_SCOPE")
    require(type(packet["metadata"]["minutes"]) is int, "SOURCE_SCOPE")
    rows = packet.get("bars")
    require(isinstance(rows, list) and bool(rows), "EMPTY_FEED")
    closes = {}
    for row in rows:
        require(isinstance(row, list) and len(row) == 5, "BAR_FORMAT")
        t, o, h, l, c = row
        require(type(t) is int and feed.start <= t < feed.end, "OUT_OF_RANGE")
        require(t % (60 * feed.minutes) == 0, "ALIGNMENT")
        require(t not in closes, "DUPLICATE_BAR")
        require(all(type(p) in (int, float) and 0 < p <= 1e308 and math.isfinite(p)
                    for p in (o, h, l, c)) and l <= min(o, c) <= max(o, c) <= h, "OHLC")
        require((math.log(h) - math.log(l)) * 1e6 <= limit_ppm, "SCALE_ANOMALY")
        closes[t] = math.log(c)
    for t, price in closes.items():
        previous = closes.get(t - 60 * feed.minutes)
        require(previous is None or abs(price - previous) * 1e6 <= limit_ppm, "SCALE_ANOMALY")
    if feed.minutes == 1:
        return {t: closes[t + 240] for t in closes if t % 300 == 0
                and all(t + i in closes for i in (60, 120, 180, 240))}
    return closes


def _returns(closes: dict[int, float]) -> dict[int, float]:
    return {t: p - closes[t - 300] for t, p in closes.items() if t - 300 in closes}


def diagnose(plan: Plan, trusted_plan_sha256: str, broker: Path, reference: Path) -> dict:
    """Pass an independently pinned plan digest. Rejected inputs raise ValueError."""
    _validate(plan, trusted_plan_sha256)
    raw = _closes(broker, plan.broker, plan.max_log_error_ppm)
    ref = _closes(reference, plan.reference, plan.max_log_error_ppm, plan.reference_blob_oid)
    a, b = _returns(raw), _returns(ref)
    candidates = []
    support = {}
    scores = []
    for offset in range(-12, 15):
        shift = offset * 3600
        times = sorted(t for t in a if t - shift in b)
        left = [a[t] for t in times]
        right = [b[t - shift] for t in times]
        score = None
        if len(times) >= 100 and min(left) < max(left) and min(right) < max(right):
            score = pearson(left, right)
            scores.append((score, offset))
        bars = sorted(t for t in raw if t - shift in ref)
        error = max((abs(raw[t] - ref[t - shift]) for t in bars), default=None)
        candidates.append(dict(offset=offset, pairs=len(times), overlap_bars=len(bars),
                               r=None if score is None else format(score, ".15g"),
                               max_log_error=None if error is None else format(error, ".15g")))
        support[offset] = times
    scores.sort(reverse=True)
    reason = "INSUFFICIENT_CANDIDATES"
    observed = []
    if len(scores) >= 2:
        (best, offset), (runner, _) = scores[:2]
        if best < .95:
            reason = "LOW_CORRELATION"
        elif best - runner < .10:
            reason = "AMBIGUOUS_OFFSET"
        elif any(abs(raw[t] - ref[t - offset * 3600]) * 1e6 > plan.max_log_error_ppm
                 for t in raw if t - offset * 3600 in ref):
            reason = "SCALE_ANOMALY"
        else:
            reason = "PASS"
            for t in support[offset]:
                moment = datetime.fromtimestamp(t - offset * 3600, timezone.utc)
                observed.append(dict(raw=t, offset=offset, eu_dst=is_eu_dst(moment),
                                     us_dst=is_us_dst(moment)))
    body = dict(plan=asdict(plan), plan_sha256=trusted_plan_sha256, candidates=candidates,
                runner_up_offset=scores[1][1] if len(scores) >= 2 else None,
                diagnostic=reason, observed=observed, formal_gate="BLOCKED")
    return dict(body=body, sha256=digest(body))


def verify(report: dict, plan: Plan, trusted_plan_sha256: str, broker: Path, reference: Path) -> None:
    """Verify against an independently selected plan for this exact sample."""
    expected = diagnose(plan, trusted_plan_sha256, broker, reference)
    require(canonical_json_bytes(report) == canonical_json_bytes(expected), "REPORT_MISMATCH")
    require(expected["body"]["diagnostic"] == "PASS", "DIAGNOSTIC_REJECTED")


def matching_clock_rules(samples: list[tuple[Plan, str, Path, Path]]) -> dict[str, int]:
    """Fit a standard offset per rule on observed pairs only. Multiple matches are ambiguous."""
    require(bool(samples), "NO_OBSERVATIONS")
    bases: dict[str, set[int]] = {"fixed": set(), "EU": set(), "US": set()}
    timeline: dict[int, int] = {}
    for plan, pin, raw, ref in samples:
        require(plan.broker.symbol == samples[0][0].broker.symbol, "SCOPE_CONFLICT")
        body = diagnose(plan, pin, raw, ref)["body"]
        require(body["diagnostic"] == "PASS", "DIAGNOSTIC_REJECTED")
        for row in body["observed"]:
            offset = row["offset"]
            require(timeline.setdefault(row["raw"], offset) == offset, "OFFSET_CONFLICT")
            bases["fixed"].add(offset)
            bases["EU"].add(offset - int(row["eu_dst"]))
            bases["US"].add(offset - int(row["us_dst"]))
    return {rule: next(iter(values)) for rule, values in bases.items() if len(values) == 1}
