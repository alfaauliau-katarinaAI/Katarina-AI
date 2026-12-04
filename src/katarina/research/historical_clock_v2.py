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

METHOD_VERSION = "historical-clock-v2.3"
OFFSETS = range(-12, 15)          # raw broker minus UTC, hours
MIN_INFORMATIVE_PAIRS = 100       # pairs with a nonzero return on both feeds (F2)
MIN_R, MIN_MARGIN = .95, .10      # original thresholds, unchanged
TRIM_EXTREMES = 5                 # F1: frozen before testing; per feed, largest |return| removed
# Preregistered in HISTORICAL_CLOCK_V2.md before the F8 trials.
MIN_RANK, MIN_DIRECTION = .85, .80
BLOCK_COUNT, MIN_BLOCK_PAIRS, MIN_BLOCK_R = 4, 20, .80
INFLUENCE_FRACTION, MAX_INFLUENCE = .10, .65
MAX_FEED_BYTES = 8 * 1024 * 1024  # F7
# F7: reference must cover every candidate shift of the broker window (-14 h .. +12 h)
# and may extend at most two further hours on each side.
REF_LEAD_MIN, REF_LEAD_MAX = 14 * 3600 + 300, 16 * 3600
REF_TAIL_MIN, REF_TAIL_MAX = 12 * 3600, 14 * 3600
REVIEWER_PATTERN = r"pending|github:[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})"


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
    version: str = METHOD_VERSION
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
    require(plan.version == METHOD_VERSION, "METHOD_VERSION")
    require(b.source == "ValetaxIntl-Live2" and b.clock == "raw" and b.minutes == 5
            and bool(re.fullmatch(r"[A-Z0-9]+\.vx", b.symbol)), "BROKER_SCOPE")
    require(r.symbol == b.symbol[:-3] and r.clock == "UTC" and r.minutes in (1, 5)
            and bool(r.source.strip()) and r.source != b.source
            and bool(plan.reference_origin.strip()), "REFERENCE_LINEAGE")
    require(isinstance(plan.reviewer, str) and bool(re.fullmatch(REVIEWER_PATTERN, plan.reviewer)),
            "REVIEWER_IDENTITY")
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
    require(REF_LEAD_MIN <= b.start - r.start <= REF_LEAD_MAX
            and REF_TAIL_MIN <= r.end - b.end <= REF_TAIL_MAX, "REFERENCE_WINDOW")


def _unique(items: list) -> dict:
    result = dict(items)
    require(len(result) == len(items), "DUPLICATE_KEY")
    return result


def _closes(path: Path, feed: Feed, limit_ppm: int, blob_oid: str = "") -> dict[int, float]:
    require(path.stat().st_size <= MAX_FEED_BYTES, "FEED_TOO_LARGE")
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
        require((math.log(h) - math.log(l)) * 1e6 <= limit_ppm, "SCALE_ANOMALY_BAR")
        closes[t] = math.log(c)
    for t, price in closes.items():
        previous = closes.get(t - 60 * feed.minutes)
        require(previous is None or abs(price - previous) * 1e6 <= limit_ppm, "SCALE_ANOMALY_BAR")
    if feed.minutes == 1:
        return {t: closes[t + 240] for t in closes if t % 300 == 0
                and all(t + i in closes for i in (60, 120, 180, 240))}
    return closes


def _returns(closes: dict[int, float]) -> dict[int, float]:
    return {t: p - closes[t - 300] for t, p in closes.items() if t - 300 in closes}


# Modules whose code determines the report bytes; hashed so a report binds to all of them.
_DEPENDENCIES = ("katarina.research.historical_clock_v2", "katarina.engines.exposure",
                 "katarina.domain.market_calendar", "katarina.persistence.canonical",
                 "katarina.research.dev_dataset")


def _code_provenance() -> dict:
    """SHA-256 of this module and its result-determining dependencies, line endings normalised."""
    import importlib

    def sha(name: str) -> str:
        source = Path(importlib.import_module(name).__file__).read_bytes().replace(b"\r\n", b"\n")
        return hashlib.sha256(source).hexdigest()

    return dict(module=_DEPENDENCIES[0], module_sha256=sha(_DEPENDENCIES[0]),
                dependencies={name: sha(name) for name in _DEPENDENCIES[1:]})


def _review(plan: Plan) -> dict:
    """The validator never approves. A named reviewer is a claim to be checked outside the code."""
    status = "PENDING" if plan.reviewer == "pending" else "CLAIMED_UNVERIFIED"
    return dict(reviewer=plan.reviewer, status=status, approval="NOT_GRANTED_BY_VALIDATOR")


def _pairs(a: dict[int, float], b: dict[int, float], times, shift: int):
    return [a[t] for t in times], [b[t - shift] for t in times]


def _score(left: list[float], right: list[float]) -> float | None:
    """Pearson r, or None unless MIN_INFORMATIVE_PAIRS pairs move on both feeds (F2)."""
    if (sum(1 for x, y in zip(left, right) if x != 0 and y != 0) < MIN_INFORMATIVE_PAIRS
            or min(left) == max(left) or min(right) == max(right)):
        return None
    return pearson(left, right)


def _trimmed(a: dict[int, float], b: dict[int, float], times: list[int], shift: int) -> float | None:
    """F1: r after removing the TRIM_EXTREMES largest absolute returns of each feed."""
    drop = set(sorted(times, key=lambda t: (-abs(a[t]), t))[:TRIM_EXTREMES])
    drop |= set(sorted(times, key=lambda t: (-abs(b[t - shift]), t))[:TRIM_EXTREMES])
    return _score(*_pairs(a, b, [t for t in times if t not in drop], shift))


def _fmt(value: float | None) -> str | None:
    return None if value is None else format(value, ".15g")


def _midranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(order)
    start = 0
    while start < len(order):
        end = start + 1
        while end < len(order) and values[order[start]] == values[order[end]]:
            end += 1
        for index in order[start:end]:
            ranks[index] = (start + end - 1) / 2
        start = end
    return ranks


def _influence(left: list[float], right: list[float]) -> float:
    n = len(left)
    x_mean, y_mean = sum(left) / n, sum(right) / n
    weights = sorted((abs((x - x_mean) * (y - y_mean)) for x, y in zip(left, right)),
                     reverse=True)
    total = sum(weights)
    return sum(weights[:math.ceil(n * INFLUENCE_FRACTION)]) / total if total else 1.0


def _robust_duel(window: Feed, times: list[int], x: list[float], y: list[float],
                 z: list[float]) -> tuple[str, dict]:
    """x = raw; y and z are aligned winner/rival. Each comparison uses identical rows."""
    indices = [i for i in range(len(times)) if x[i] and y[i] and z[i]]
    n = len(indices)
    evidence = {"informative_common": n}
    if n < MIN_INFORMATIVE_PAIRS:
        return "INSUFFICIENT_COMMON_SUPPORT", evidence
    ts = [times[i] for i in indices]
    x, y, z = ([series[i] for i in indices] for series in (x, y, z))
    mine, rival = _score(x, y), _score(x, z)
    evidence.update(r_common=_fmt(mine), r_common_rival=_fmt(rival))
    if mine is None or rival is None or mine < MIN_R or mine - rival < MIN_MARGIN:
        return "COMMON_SUPPORT_UNSTABLE", evidence

    removed = set()
    for series in (x, y, z):
        removed.update(sorted(range(n), key=lambda i: (-abs(series[i]), ts[i]))[:TRIM_EXTREMES])
    xx, yy, zz = ([v for i, v in enumerate(series) if i not in removed] for series in (x, y, z))
    mine, rival = _score(xx, yy), _score(xx, zz)
    evidence.update(trimmed_common=len(xx), trimmed_winner=_fmt(mine), trimmed_rival=_fmt(rival))
    if mine is None or rival is None:
        # Fewer than MIN_INFORMATIVE_PAIRS rows (or no variance) left after the joint trim:
        # still a rejection, but for missing support rather than for an outlier.
        return "INSUFFICIENT_TRIMMED_SUPPORT", evidence
    if mine < MIN_R or mine - rival < MIN_MARGIN:
        return "OUTLIER_SENSITIVE", evidence

    ranks = _midranks(x)
    rank, rival_rank = pearson(ranks, _midranks(y)), pearson(ranks, _midranks(z))
    direction, rival_direction = (sum((u > 0) == (v > 0) for u, v in zip(x, series)) / n
                                  for series in (y, z))
    influence = _influence(x, y)
    evidence.update(spearman=_fmt(rank), spearman_rival=_fmt(rival_rank),
                    direction=_fmt(direction), direction_rival=_fmt(rival_direction),
                    influence=_fmt(influence))
    if rank < MIN_RANK or rank - rival_rank < MIN_MARGIN:
        return "RANK_DISAGREEMENT", evidence
    if direction < MIN_DIRECTION or direction - rival_direction < MIN_MARGIN:
        return "DIRECTION_DISAGREEMENT", evidence
    if influence > MAX_INFLUENCE:
        return "CONCENTRATED_INFLUENCE", evidence
    blocks = [[] for _ in range(BLOCK_COUNT)]
    for i, stamp in enumerate(ts):
        blocks[(stamp - window.start) * BLOCK_COUNT // (window.end - window.start)].append(i)
    evidence["blocks"] = []
    for block in blocks:
        bx, by, bz = ([series[i] for i in block] for series in (x, y, z))
        evidence["blocks"].append({"pairs": len(block)})
        if len(block) < MIN_BLOCK_PAIRS or any(min(s) == max(s) for s in (bx, by, bz)):
            return "INSUFFICIENT_BLOCK_SUPPORT", evidence
        mine, rival = pearson(bx, by), pearson(bx, bz)
        evidence["blocks"][-1].update(winner=_fmt(mine), rival=_fmt(rival))
        if mine < MIN_BLOCK_R or mine - rival < MIN_MARGIN:
            return "BLOCK_INCONSISTENT", evidence
    return "PASS", evidence


def _evidence_scope(observed: list[dict], comparisons: list[dict]) -> dict:
    """The offset is a whole-sample verdict. Observed rows are the winner's paired returns; each
    duel and its trim used only a subset, so a row is covered, not individually proven."""
    duels = [row["robust"] for row in comparisons if "robust" in row]
    return dict(level="SAMPLE", observed=len(observed),
                informative=sum(1 for row in observed if row["informative"]),
                min_duel_common=min((d["informative_common"] for d in duels), default=None),
                min_duel_trimmed=min((d.get("trimmed_common", 0) for d in duels), default=None),
                per_timestamp_proof=False)


def diagnose(plan: Plan, trusted_plan_sha256: str, broker: Path, reference: Path) -> dict:
    """Pass an independently pinned plan digest. Rejected inputs raise ValueError."""
    _validate(plan, trusted_plan_sha256)
    raw = _closes(broker, plan.broker, plan.max_log_error_ppm)
    ref = _closes(reference, plan.reference, plan.max_log_error_ppm, plan.reference_blob_oid)
    a, b = _returns(raw), _returns(ref)
    candidates, support, scores, trimmed = [], {}, {}, {}
    for offset in OFFSETS:
        shift = offset * 3600
        times = sorted(t for t in a if t - shift in b)
        informative = [t for t in times if a[t] != 0 and b[t - shift] != 0]
        score = _score(*_pairs(a, b, times, shift))
        if score is not None:
            scores[offset] = score
            trimmed[offset] = _trimmed(a, b, times, shift)
        bars = sorted(t for t in raw if t - shift in ref)
        error = max((abs(raw[t] - ref[t - shift]) for t in bars), default=None)
        candidates.append(dict(offset=offset, pairs=len(times), informative_pairs=len(informative),
                               overlap_bars=len(bars), r=_fmt(score),
                               r_trimmed=_fmt(trimmed.get(offset)), max_log_error=_fmt(error)))
        support[offset] = times
    reason, observed, winner, runner_up, comparisons = "INSUFFICIENT_CANDIDATES", [], None, None, []
    # F3: every candidate must be scorable; the winner is then compared with each rival on the
    # pairs both share, so r and the margin are never measured on different samples.
    if len(scores) == len(OFFSETS):
        winner = max(scores, key=lambda k: (scores[k], -abs(k)))
        reason = "LOW_CORRELATION" if scores[winner] < MIN_R else "PASS"
        worst = None
        for rival in OFFSETS if reason == "PASS" else ():
            if rival == winner:
                continue
            common = sorted(set(support[winner]) & set(support[rival]))  # same broker returns
            mine = _score(*_pairs(a, b, common, winner * 3600))
            theirs = _score(*_pairs(a, b, common, rival * 3600))
            row = dict(rival=rival, common_pairs=len(common), r_winner=_fmt(mine), r_rival=_fmt(theirs))
            comparisons.append(row)
            if mine is None or theirs is None:
                reason = "INSUFFICIENT_COMMON_SUPPORT"
                break
            if worst is None or mine - theirs < worst[0]:
                worst = (mine - theirs, mine, rival)
            if mine < MIN_R:
                reason = "LOW_CORRELATION"
                break
        if reason == "PASS":
            runner_up = worst[2]
            if worst[0] < MIN_MARGIN:
                reason = "AMBIGUOUS_OFFSET"
        if reason == "PASS":
            # Retain F1's full-feed eligibility and winner floor. Compare rivals only
            # on identically trimmed support, never by ranking unrelated samples.
            if any(v is None for v in trimmed.values()):
                reason = "INSUFFICIENT_TRIMMED_SUPPORT"
            elif trimmed[winner] < MIN_R:
                reason = "OUTLIER_SENSITIVE"
        if reason == "PASS":
            for row in comparisons:
                rival = row["rival"]
                common = sorted(set(support[winner]).intersection(support[rival]))
                x, y = _pairs(a, b, common, winner * 3600)
                z = [b[t - rival * 3600] for t in common]
                reason, row["robust"] = _robust_duel(plan.broker, common, x, y, z)
                if reason != "PASS":
                    break
        if reason == "PASS" and any(abs(raw[t] - ref[t - winner * 3600]) * 1e6 > plan.max_log_error_ppm
                                    for t in raw if t - winner * 3600 in ref):
            reason = "SCALE_ANOMALY_FIT"
        if reason == "PASS":
            for t in support[winner]:
                moment = datetime.fromtimestamp(t - winner * 3600, timezone.utc)
                observed.append(dict(raw=t, offset=winner, eu_dst=is_eu_dst(moment),
                                     us_dst=is_us_dst(moment),
                                     informative=a[t] != 0 and b[t - winner * 3600] != 0))
    body = dict(plan=asdict(plan), plan_sha256=trusted_plan_sha256, code=_code_provenance(),
                method=dict(offsets=[OFFSETS.start, OFFSETS.stop - 1],
                            min_informative_pairs=MIN_INFORMATIVE_PAIRS, min_r=_fmt(MIN_R),
                            min_margin=_fmt(MIN_MARGIN), trim_extremes=TRIM_EXTREMES),
                robust_policy=dict(min_spearman=_fmt(MIN_RANK), min_direction=_fmt(MIN_DIRECTION),
                                   blocks=BLOCK_COUNT, min_block_pairs=MIN_BLOCK_PAIRS,
                                   min_block_r=_fmt(MIN_BLOCK_R), influence_fraction=_fmt(INFLUENCE_FRACTION),
                                   max_influence=_fmt(MAX_INFLUENCE), min_margin=_fmt(MIN_MARGIN)),
                candidates=candidates, winner_offset=winner, runner_up_offset=runner_up,
                comparisons=comparisons, diagnostic=reason, observed=observed,
                evidence_scope=_evidence_scope(observed, comparisons),
                review=_review(plan), formal_gate="BLOCKED")
    return dict(body=body, sha256=digest(body))


def verify(report: dict, plan: Plan, trusted_plan_sha256: str, broker: Path, reference: Path,
           require_reviewer: bool = False) -> None:
    """Verify against an independently selected plan for this exact sample.

    A diagnostic PASS is not an approval. With require_reviewer, a pending reviewer is rejected;
    a named reviewer is still only a claim that must be checked against the review record.
    """
    expected = diagnose(plan, trusted_plan_sha256, broker, reference)
    require(canonical_json_bytes(report) == canonical_json_bytes(expected), "REPORT_MISMATCH")
    require(expected["body"]["diagnostic"] == "PASS", "DIAGNOSTIC_REJECTED")
    require(not require_reviewer or expected["body"]["review"]["status"] != "PENDING", "REVIEW_PENDING")


def matching_clock_rules(samples: list[tuple[Plan, str, Path, Path]]) -> dict:
    """Fit a standard offset per rule on observed pairs only.

    status is UNIQUE only when exactly one of fixed/EU/US fits; several fits are AMBIGUOUS and
    none is NONE. The result is evidence for the observed raw timestamps only, never for dates,
    symbols or timeframes outside coverage.
    """
    require(bool(samples), "NO_OBSERVATIONS")
    first = samples[0][0]
    bases: dict[str, set[int]] = {"fixed": set(), "EU": set(), "US": set()}
    timeline: dict[int, int] = {}
    eu_states, us_states, plans = set(), set(), set()
    informative: set[int] = set()
    for plan, pin, raw, ref in samples:
        require(plan.broker.symbol == first.broker.symbol and plan.broker.source == first.broker.source
                and plan.broker.minutes == first.broker.minutes, "SCOPE_CONFLICT")
        require(pin not in plans, "DUPLICATE_SAMPLE")
        plans.add(pin)
        body = diagnose(plan, pin, raw, ref)["body"]
        require(body["diagnostic"] == "PASS", "DIAGNOSTIC_REJECTED")
        for row in body["observed"]:
            offset = row["offset"]
            require(timeline.setdefault(row["raw"], offset) == offset, "OFFSET_CONFLICT")
            if row["informative"]:
                informative.add(row["raw"])
            eu_states.add(row["eu_dst"])
            us_states.add(row["us_dst"])
            bases["fixed"].add(offset)
            bases["EU"].add(offset - int(row["eu_dst"]))
            bases["US"].add(offset - int(row["us_dst"]))
    rules = {rule: next(iter(values)) for rule, values in bases.items() if len(values) == 1}
    status = {0: "NONE", 1: "UNIQUE"}.get(len(rules), "AMBIGUOUS")
    coverage = dict(source=first.broker.source, symbol=first.broker.symbol,
                    minutes=first.broker.minutes, samples=len(samples), observed=len(timeline),
                    informative=len(informative), evidence_level="SAMPLE",
                    first_raw=min(timeline, default=None), last_raw=max(timeline, default=None),
                    eu_dst_states=sorted(eu_states), us_dst_states=sorted(us_states),
                    valid_for="OBSERVED_RAW_TIMESTAMPS_ONLY")
    return dict(status=status, rules=rules, coverage=coverage)
