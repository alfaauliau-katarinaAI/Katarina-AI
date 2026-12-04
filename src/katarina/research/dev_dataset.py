"""WP8a development-only broker bars: frozen hash lineage and holdout firewall.

Tahap 1–2, preparing Tahap 4. Read-only broker inputs, research files only;
nothing here sends orders, trains on holdout or promotes a strategy.
"""
from __future__ import annotations

from bisect import bisect_right
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
import math
import os
from functools import partial
import operator
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from katarina.research.dev_checkpoint import acquisition, chunk_events, require_disk_budget
from katarina.persistence.canonical import canonical_json_bytes
from katarina.research.validation import ValidationError, _utc, canonical, sha256_text

DEV_CUTOFF_UTC = datetime(2026, 10, 13, tzinfo=timezone.utc)
MAX_MANIFEST_BYTES = 16 << 20
MIN_SHIFT_HOURS = -12
TIMEFRAMES = {"M5": 5, "M15": 15, "H1": 60, "H4": 240}
CSV_FIELDS = ("time_utc", "open", "high", "low", "close",
              "tick_volume", "spread", "real_volume", "server_open_epoch", "closed_at_utc")
_VALID_SYMBOL = re.compile(r"^[A-Za-z0-9_.#-]{1,40}$")


def _range(start, end):
    start, end = _utc(start), _utc(end)
    if end > DEV_CUTOFF_UTC or start >= DEV_CUTOFF_UTC:
        raise ValidationError("holdout_data_forbidden")
    if start >= end:
        raise ValidationError("development_range_invalid")
    return start, end


def _symbols(core):
    if (not isinstance(core, (list, tuple)) or not core
            or any(type(s) is not str or s in (".", "..") or not _VALID_SYMBOL.fullmatch(s) for s in core)
            or len(set(core)) != len(core) or len(core) > 17):
        raise ValidationError("development_symbols_invalid")
    return tuple(core)


def _metadata(broker, symbol):
    info = broker.symbol_info(symbol)
    if info is None:
        raise ValidationError("broker_symbol_metadata_unavailable")
    if getattr(info, "name", symbol) != symbol:
        raise ValidationError("broker_symbol_metadata_mismatch")
    fields = ("point", "trade_tick_size", "trade_contract_size")
    try:
        raw = tuple(getattr(info, key) for key in fields)
        if any(isinstance(value, bool) for value in raw):
            raise ValidationError("broker_symbol_metadata_invalid")
        values = tuple(float(value) for value in raw)
    except (TypeError, ValueError, AttributeError) as error:
        raise ValidationError("broker_symbol_metadata_invalid") from error
    if not all(math.isfinite(x) and x > 0 for x in values):
        raise ValidationError("broker_symbol_metadata_invalid")
    return dict(zip(fields, values))


def _row(rate, minutes, start, end, *, shift_hours=0):
    try:
        nominal = operator.index(rate["time"])
        epoch = nominal - shift_hours * 3600
        opened = datetime.fromtimestamp(epoch, timezone.utc)
    except (KeyError, ValueError, TypeError, OverflowError, OSError) as error:
        raise ValidationError("development_bar_time_invalid") from error
    if opened >= DEV_CUTOFF_UTC:
        raise ValidationError("holdout_data_forbidden")
    if opened < start or opened >= end:
        return None
    closed = opened + timedelta(minutes=minutes)
    if closed > DEV_CUTOFF_UTC or closed > end:
        raise ValidationError("development_bar_not_closed")
    if nominal % (minutes * 60):
        raise ValidationError("development_bar_time_unaligned")
    try:
        prices = tuple(float(rate[name]) for name in ("open", "high", "low", "close"))
        volume = int(rate["tick_volume"])
        spread = int(rate["spread"])
        real_volume = int(rate["real_volume"])
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise ValidationError("development_bar_values_invalid") from error
    op, hi, lo, cl = prices
    if (not all(math.isfinite(x) and x > 0 for x in prices)
            or lo > min(op, cl) or hi < max(op, cl) or hi < lo
            or min(volume, spread, real_volume) < 0):
        raise ValidationError("development_bar_values_invalid")
    return (opened.isoformat(), *(repr(x) for x in prices),
            volume, spread, real_volume, nominal, closed.isoformat())


def _chunk(broker, symbol, frame, minutes, cursor, upper, shift, folds):
    latest_safe_raw_open = DEV_CUTOFF_UTC.timestamp() + MIN_SHIFT_HOURS * 3600 - minutes * 60
    # Query using verified server-clock coordinates for this exact chunk.
    raw_start = cursor + timedelta(hours=shift)
    raw_end = upper + timedelta(hours=shift)
    seconds = minutes * 60
    raw_start = datetime.fromtimestamp(math.ceil(raw_start.timestamp() / seconds) * seconds, timezone.utc)
    raw_end = datetime.fromtimestamp(math.floor(raw_end.timestamp() / seconds) * seconds, timezone.utc)
    if raw_start >= raw_end:
        yield None, (cursor.isoformat(), upper.isoformat(), "BROKER_PARTIAL_CANDLE")
        return
    rows = broker.copy_rates_range(symbol, frame, raw_start, raw_end - timedelta(microseconds=1))
    if rows is None or len(rows) == 0:
        reason = "BROKER_HISTORY_UNAVAILABLE" if rows is None else "BROKER_SERVER_EMPTY"
        yield None, (cursor.isoformat(), upper.isoformat(), reason)
    else:
        if len(rows) > 50000:
            raise ValidationError("DEVELOPMENT_CHUNK_OVER_LIMIT")
        dedup = {}
        lower_epoch, upper_epoch = raw_start.timestamp(), raw_end.timestamp()
        for raw in rows:
            try:
                nominal = operator.index(raw["time"])
            except (KeyError, ValueError, TypeError, OverflowError) as error:
                raise ValidationError("development_bar_time_invalid") from error
            if not lower_epoch <= nominal < upper_epoch:
                # Only the nominal open is known. Check the latest possible close
                # across all supported offsets before discarding this stray.
                if nominal > latest_safe_raw_open:
                    raise ValidationError("holdout_data_forbidden")
                continue
            if nominal % seconds:
                raise ValidationError("development_bar_time_unaligned")
            if _intersects_fold(nominal, seconds, folds):
                dedup[nominal] = None
                continue
            row = _row(raw, minutes, cursor, upper, shift_hours=shift)
            if nominal in dedup and dedup[nominal] != row:
                raise ValidationError("DEVELOPMENT_CONFLICTING_BAR")
            dedup[nominal] = row

        # Finish each chunk before advancing. Every emitted interval starts
        # exactly where its predecessor ended, regardless of the next response.
        covered = cursor.isoformat()
        for key in sorted(dedup):
            row = dedup[key]
            if row is None:
                opened = datetime.fromtimestamp(key - shift * 3600, timezone.utc)
                if covered < opened.isoformat():
                    yield None, (covered, opened.isoformat(), "BROKER_BAR_GAP")
                covered = (opened + timedelta(seconds=seconds)).isoformat()
                yield None, (opened.isoformat(), covered, "BROKER_CLOCK_FOLD")
                continue
            if covered < row[0]:
                yield None, (covered, row[0], "BROKER_BAR_GAP")
            yield row, None
            covered = row[-1]
        if covered < upper.isoformat():
            reason = "BROKER_BAR_GAP" if dedup else "BROKER_RETURNED_OUT_OF_RANGE"
            yield None, (covered, upper.isoformat(), reason)


def _check_server(broker, server: str) -> None:
    if getattr(broker.account_info(), "server", None) != server:
        raise ValidationError("development_checkpoint_server_changed")


def _raw_exclusions(proof):
    spans = proof.get("raw_exclusions")
    if (not isinstance(spans, list) or any(
            not isinstance(pair, list) or len(pair) != 2 or not all(type(x) is int for x in pair)
            or pair[0] >= pair[1] for pair in spans)):
        raise ValidationError("development_raw_clock_coverage_unverified")
    return spans


def _segment(broker, symbol, timeframe, start, end):
    provider = getattr(broker, "verified_historical_bar_shift", None)
    if not callable(provider):
        raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
    proof = provider(symbol, timeframe, start, end)
    if not isinstance(proof, dict):
        raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
    shift = proof.get("shift_hours")
    if timeframe != "M5" and (proof.get("symbol"), proof.get("timeframe")) != (symbol, timeframe):
        raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
    evidence_hash = proof.get("source_sha256")
    if (proof.get("verified") is not True
            or proof.get("time_basis") != "INDEPENDENT_UTC"
            or type(shift) is not int or not MIN_SHIFT_HOURS <= shift <= 14
            or not isinstance(evidence_hash, str)
            or re.fullmatch(r"[a-fA-F0-9]{64}", evidence_hash) is None):
        raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
    segment = dict(symbol=symbol, timeframe=timeframe, start_utc=start.isoformat(),
                   end_utc=end.isoformat(), shift_hours=shift, time_basis="INDEPENDENT_UTC",
                   source_sha256=evidence_hash, raw_exclusions=_raw_exclusions(proof))
    for key in ("wp8_source_sha256", "native_source_sha256"):
        if key in proof:
            segment[key] = proof[key]
    if "receipt" in proof:
        if hashlib.sha256(canonical_json_bytes(proof["receipt"])).hexdigest() != evidence_hash:
            raise ValidationError("CLOCK_PROOF_RECEIPT_INVALID")
        segment["receipt"] = proof["receipt"]
    return segment


def _plan_segments(broker, symbol, timeframe, start, end, chunk_days, clock_evidence):
    minutes = TIMEFRAMES[timeframe]
    cursor = start
    frame_seconds = minutes * 60
    proof_bytes = 0
    while cursor < end:
        upper = min(cursor + timedelta(days=chunk_days), end)
        segment_end = getattr(broker, "historical_bar_segment_end", None)
        if callable(segment_end):
            limit = _utc(segment_end(symbol, timeframe, cursor, upper))
            if not cursor < limit <= upper:
                raise ValidationError("development_clock_coverage_invalid")
            upper = limit
        segment = _segment(broker, symbol, timeframe, cursor, upper)
        if upper < end:
            shift_seconds = segment["shift_hours"] * 3600
            boundary = math.floor((upper.timestamp() + shift_seconds) / frame_seconds) * frame_seconds
            aligned = datetime.fromtimestamp(boundary - shift_seconds, timezone.utc)
            if cursor < aligned < upper:
                upper = aligned
                exact = _segment(broker, symbol, timeframe, cursor, upper)
                if exact["shift_hours"] != segment["shift_hours"]:
                    raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
                segment = exact
        proof_bytes += len(canonical(segment)) + 1
        if proof_bytes >= MAX_MANIFEST_BYTES:
            raise ValidationError("development_manifest_over_budget")
        clock_evidence.append(segment)
        cursor = upper


def _folds(evidence):
    """Raw intervals mapped to multiple UTC intervals by the verified segments."""
    edges = Counter()
    for seg in evidence:
        delta = 3600 * seg["shift_hours"]
        edges[_utc(seg["start_utc"]).timestamp() + delta] += 1
        edges[_utc(seg["end_utc"]).timestamp() + delta] -= 1
        # Include known aliases outside the request, even if only one side is requested.
        for left, right in _raw_exclusions(seg):
            edges[left] += 2
            edges[right] -= 2
    depth, starts, ends = 0, [], []
    for stamp, change in sorted(edges.items()):
        if depth < 2 <= depth + change:
            starts.append(stamp)
        if depth >= 2 > depth + change:
            ends.append(stamp)
        depth += change
    return starts, ends


def _intersects_fold(nominal, seconds, folds):
    starts, ends = folds
    index = bisect_right(ends, nominal)
    return index < len(starts) and starts[index] < nominal + seconds


def _bar_stream(broker, symbol, timeframe, start, end, chunk_days, clock_evidence, checkpoint=None,
                disk_root: Path | None = None):
    minutes = TIMEFRAMES[timeframe]
    frame = getattr(broker, "TIMEFRAME_" + timeframe, timeframe)
    _plan_segments(broker, symbol, timeframe, start, end, chunk_days, clock_evidence)
    folds = _folds(clock_evidence)
    fold_pin = sha256_text(canonical(folds))
    for segment in clock_evidence:
        cursor, upper = _utc(segment["start_utc"]), _utc(segment["end_utc"])
        shift = segment["shift_hours"]
        if _segment(broker, symbol, timeframe, cursor, upper) != segment:
            raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
        if disk_root is not None:
            require_disk_budget(disk_root)
        events = _chunk(broker, symbol, frame, minutes, cursor, upper, shift, folds)
        if checkpoint is not None:
            db, metadata, server = checkpoint
            confirm_source = partial(_check_server, broker, server)
            confirm_source()
            slot = f"{symbol}/{timeframe}/{cursor.isoformat()}"
            events = chunk_events(db, slot, dict(metadata=metadata, proof=segment, folds=fold_pin), events, confirm_source)
        yield from events



def _archive(broker, symbol, timeframe, start, end, root, chunk_days, metadata, checkpoint=None):
    path = root / symbol / (timeframe + ".csv.gz")
    if path.parent.is_symlink() or path.is_symlink() or path.with_suffix(".tmp").is_symlink():
        raise ValidationError("development_archive_path_invalid")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    gap_bytes = 0
    count, first, last, gaps, clock_evidence = 0, None, None, [], []
    try:
        with temp.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as zipfile:
                with io.TextIOWrapper(zipfile, encoding="ascii", newline="") as text:
                    writer = csv.writer(text, lineterminator="\n")
                    writer.writerow(CSV_FIELDS)
                    for row, gap in _bar_stream(broker, symbol, timeframe,
                                                start, end, chunk_days, clock_evidence, checkpoint, root):
                        if gap:
                            gaps.append(dict(start_utc=gap[0], end_utc=gap[1],
                                             reason=gap[2]))
                            gap_bytes += len(canonical(gaps[-1])) + 1
                            if gap_bytes >= MAX_MANIFEST_BYTES:
                                raise ValidationError("development_manifest_over_budget")
                        if row:
                            writer.writerow(row)
                            count += 1
                            first = first or row[0]
                            last = row[0]
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return dict(symbol=symbol, timeframe=timeframe, bars=count,
                first_utc=first, last_utc=last, gaps=gaps,
                clock_evidence=clock_evidence, sha256=digest, bytes=path.stat().st_size, **metadata)


def export_dev_bars(broker, core, *, start, out, end=DEV_CUTOFF_UTC,
                    chunk_days: int = 7, resume: bool = False) -> dict:
    """Export closed development bars; source is injected and read-only.

    Each interval is bounded; missing periods are recorded and never filled.
    Actual VPS invocation belongs to Claude, not the observer worker.
    """
    start, end = _range(start, end)
    symbols = _symbols(core)
    if type(chunk_days) is not int or not 1 <= chunk_days <= 7:
        raise ValidationError("development_chunk_days_invalid")
    root = Path(out)
    if root.is_symlink() or (root / "manifest.json").exists():
        raise ValidationError("development_dataset_already_frozen")
    server = None
    if resume:
        account = getattr(broker, "account_info", None)
        server = getattr(account(), "server", None) if callable(account) else None
        if not isinstance(server, str) or not server.strip():
            raise ValidationError("development_checkpoint_server_missing")
    identity = dict(schema_version=2, candle_grid="MT5_SERVER_OPEN", start=start.isoformat(), end=end.isoformat(), symbols=symbols, chunk_days=chunk_days,
                    server=server, exporter_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(
                        b"\r\n", b"\n")).hexdigest())
    with acquisition(root, identity, resume) as db:
        return _freeze(broker, symbols, start, end, root, chunk_days, db if resume else None, server)


def frozen_manifest_bytes(manifest: dict) -> bytes:
    return (canonical(manifest) + "\n").encode("ascii")


def _freeze(broker, symbols, start, end, root, chunk_days, db, server, *, sample=False, before_publish=None):
    frames = ("M5",) if sample else TIMEFRAMES
    manifest_name = "sample-manifest.json" if sample else "manifest.json"
    files = {}
    index_bytes = 0
    for symbol in symbols:
        metadata = _metadata(broker, symbol)
        for timeframe in frames:
            key = symbol + "/" + timeframe + ".csv.gz"
            files[key] = _archive(broker, symbol, timeframe,
                                  start, end, root, chunk_days, metadata,
                                  (db, metadata, server) if db is not None else None)
            index_bytes += len(canonical(files[key])) + len(key)
            if index_bytes >= MAX_MANIFEST_BYTES:
                raise ValidationError("development_manifest_over_budget")
            if db is not None:
                for _ in _iter_archive(root / key, files[key], start, end):
                    pass
    manifest = {"schema_version": 2, "candle_grid": "MT5_SERVER_OPEN", "stage": "A0_VERIFIED_M5_SAMPLE" if sample else "WP8A_DEVELOPMENT_ONLY",
                "development_start": start.isoformat(),
                "development_end": end.isoformat(),
                "cutoff_utc": DEV_CUTOFF_UTC.isoformat(),
                "symbols": list(symbols), "files": files,
                "live_execution_authorized": False}
    if server is not None:
        manifest["broker_server"] = server
    manifest["manifest_sha256"] = sha256_text(canonical(manifest))
    tmp = root / "manifest.tmp"
    try:
        encoded = frozen_manifest_bytes(manifest)
        if len(encoded) > MAX_MANIFEST_BYTES:
            raise ValidationError("development_manifest_over_budget")
        # Source identity and trust may change while archives are written.
        if db is not None:
            _check_server(broker, server)
        if before_publish is not None:
            before_publish()
        tmp.write_bytes(encoded)
        os.replace(tmp, root / manifest_name)
    finally:
        tmp.unlink(missing_ok=True)
    return manifest


class _HashingReader(io.RawIOBase):
    """Hashes exactly the bytes handed to the gzip parser (closes hash/parse TOCTOU)."""

    def __init__(self, raw):
        self._raw, self.digest, self.size = raw, hashlib.sha256(), 0

    def readable(self):
        return True

    def readinto(self, buffer):
        count = self._raw.readinto(buffer)
        if count:
            self.digest.update(memoryview(buffer)[:count])
            self.size += count
        return count

    def drain(self):
        while self.readinto(bytearray(1 << 16)):
            pass


def _iter_archive(path, record, start, end):
    if not path.is_file() or path.is_symlink():
        raise ValidationError("development_file_missing")
    try:
        source = path.open("rb")
    except OSError as error:
        raise ValidationError("development_file_missing") from error
    with source:
        yield from _iter_archive_stream(source, path, record, start, end)


def _iter_archive_stream(source, path, record, start, end):
    # Fail fast on the open handle, then parse from the same handle and re-hash
    # the bytes actually parsed: a file swapped or rewritten after the first
    # hash can neither be read by path nor pass the final digest.
    digest = hashlib.file_digest(source, "sha256").hexdigest()
    if (os.fstat(source.fileno()).st_size != record["bytes"] or digest != record["sha256"]):
        raise ValidationError("development_file_hash_mismatch")
    source.seek(0)
    consumed = _HashingReader(source)
    # A hash alone proves unchanged bytes, not correct broker timezone.
    evidence = record.get("clock_evidence")
    if (not isinstance(evidence, list) or not evidence
            or any(e.get("time_basis") != "INDEPENDENT_UTC"
                   or type(e.get("shift_hours")) is not int
                   or not MIN_SHIFT_HOURS <= e["shift_hours"] <= 14
                   or not isinstance(e.get("source_sha256"), str)
                   or re.fullmatch(r"[a-fA-F0-9]{64}", e["source_sha256"]) is None
                   for e in evidence if isinstance(e, dict))
            or any(not isinstance(e, dict) for e in evidence)):
        raise ValidationError("BROKER_BAR_CLOCK_NOT_VERIFIED")
    proof_cursor = start
    for segment in evidence:
        if not {"start_utc", "end_utc"} <= segment.keys() or _utc(segment["start_utc"]) != proof_cursor:
            raise ValidationError("development_clock_coverage_invalid")
        if (segment.get("symbol"), segment.get("timeframe")) != (record["symbol"], record["timeframe"]):
            raise ValidationError("development_clock_scope_invalid")
        next_cursor = _utc(segment["end_utc"])
        if not proof_cursor < next_cursor <= end:
            raise ValidationError("development_clock_coverage_invalid")
        if "receipt" in segment:
            receipt = segment["receipt"]
            if (hashlib.sha256(canonical_json_bytes(receipt)).hexdigest() != segment["source_sha256"]
                    or not isinstance(receipt, dict)
                    or any(receipt.get(k) != segment[k] for k in ("start_utc", "end_utc"))
                    or receipt.get("symbol") != record["symbol"] or receipt.get("timeframe") != record["timeframe"]
                    or receipt.get("offset") != segment["shift_hours"]):
                raise ValidationError("CLOCK_PROOF_RECEIPT_INVALID")
        proof_cursor = next_cursor
    if proof_cursor != end:
        raise ValidationError("development_clock_coverage_invalid")
    if not isinstance(record.get("gaps"), list):
        raise ValidationError("development_gap_partition_invalid")
    gaps = iter(record["gaps"])
    allowed = {"BROKER_HISTORY_UNAVAILABLE", "BROKER_SERVER_EMPTY", "BROKER_RETURNED_OUT_OF_RANGE",
               "BROKER_BAR_GAP", "BROKER_PARTIAL_CANDLE", "BROKER_CLOCK_FOLD"}

    def consume_gaps(cursor: datetime, until: datetime) -> None:
        while cursor < until:
            gap = next(gaps, None)
            if (not isinstance(gap, dict) or gap.get("reason") not in allowed
                    or _utc(gap.get("start_utc")) != cursor):
                raise ValidationError("development_gap_partition_invalid")
            stop = _utc(gap.get("end_utc"))
            if not cursor < stop <= until:
                raise ValidationError("development_gap_partition_invalid")
            cursor = stop
        if cursor != until:
            raise ValidationError("development_gap_partition_invalid")

    folds = _folds(evidence)
    covered = start
    segment_index = 0
    try:
        with gzip.GzipFile(fileobj=io.BufferedReader(consumed), mode="rb") as unzipped, \
                io.TextIOWrapper(unzipped, encoding="ascii", newline="") as stream:
            reader = csv.DictReader(stream)
            if tuple(reader.fieldnames or ()) != CSV_FIELDS:
                raise ValidationError("development_csv_header_invalid")
            count, first, last, previous = 0, None, None, None
            for item in reader:
                opened = _utc(item["time_utc"])
                closed = _utc(item["closed_at_utc"])
                if opened.microsecond or closed.microsecond:
                    raise ValidationError("development_bar_time_unaligned")
                if opened >= DEV_CUTOFF_UTC or closed > DEV_CUTOFF_UTC:
                    raise ValidationError("holdout_data_forbidden")
                if not start <= opened < end:
                    raise ValidationError("development_bar_outside_export_range")
                if opened + timedelta(minutes=TIMEFRAMES[record["timeframe"]]) != closed:
                    raise ValidationError("development_bar_close_invalid")
                while opened >= _utc(evidence[segment_index]["end_utc"]):
                    segment_index += 1
                if closed > _utc(evidence[segment_index]["end_utc"]):
                    raise ValidationError("development_clock_coverage_invalid")
                shift = evidence[segment_index]["shift_hours"]
                nominal = int(item["server_open_epoch"])
                if _intersects_fold(nominal, TIMEFRAMES[record["timeframe"]] * 60, folds):
                    raise ValidationError("development_ambiguous_raw_time")
                if nominal != int(opened.timestamp()) + shift * 3600:
                    raise ValidationError("development_raw_time_mismatch")
                original = {"time": nominal, **{
                    col: float(item[col]) for col in ("open", "high", "low", "close")},
                    **{col: int(item[col]) for col in ("tick_volume", "spread", "real_volume")}}
                if _row(original, TIMEFRAMES[record["timeframe"]], start, end, shift_hours=shift) is None:
                    raise ValidationError("development_bar_outside_export_range")
                if previous is not None and opened <= previous:
                    raise ValidationError("DEVELOPMENT_BARS_NOT_MONOTONIC")
                consume_gaps(covered, opened)
                covered = closed
                count += 1
                if count > record["bars"]:
                    raise ValidationError("development_file_row_count_mismatch")
                first = first or item["time_utc"]
                last = item["time_utc"]
                previous = opened
                yield {**item, "open": original["open"],
                       "high": original["high"], "low": original["low"],
                       "close": original["close"], "tick_volume": original["tick_volume"],
                       "spread": original["spread"], "real_volume": original["real_volume"]}
    except (OSError, EOFError, UnicodeError, csv.Error, KeyError, ValueError) as error:
        if isinstance(error, ValidationError):
            raise
        raise ValidationError("development_csv_invalid") from error
    try:
        consumed.drain()
    except OSError as error:
        raise ValidationError("development_csv_invalid") from error
    if consumed.size != record["bytes"] or consumed.digest.hexdigest() != record["sha256"]:
        raise ValidationError("development_file_hash_mismatch")
    consume_gaps(covered, end)
    if any(True for _ in gaps):
        raise ValidationError("development_gap_partition_invalid")
    if (count != record["bars"]
            or first != record["first_utc"] or last != record["last_utc"]):
        raise ValidationError("development_file_row_count_mismatch")


def _read_archive(path, record, start, end):
    return list(_iter_archive(path, record, start, end))


def read_pinned_manifest(path, manifest_pin: str | None) -> dict:
    if not isinstance(manifest_pin, str) or not re.fullmatch(r"[a-f0-9]{64}", manifest_pin):
        raise ValidationError("development_external_manifest_pin_required")
    root = Path(path)
    try:
        with (root / "manifest.json").open("rb") as stream:
            data = stream.read(MAX_MANIFEST_BYTES + 1)
        if len(data) > MAX_MANIFEST_BYTES:
            raise ValidationError("development_manifest_over_budget")
        if hashlib.sha256(data).hexdigest() != manifest_pin:
            raise ValidationError("development_external_manifest_pin_mismatch")
        return json.loads(data)
    except ValidationError:
        raise
    except (OSError, UnicodeError, ValueError) as error:
        raise ValidationError("development_manifest_unreadable") from error


def _validated_manifest(path, manifest_pin):
    root = Path(path)
    manifest = read_pinned_manifest(root, manifest_pin)
    if (not isinstance(manifest, dict) or manifest.get("stage") != "WP8A_DEVELOPMENT_ONLY"
            or manifest.get("schema_version") != 2 or manifest.get("candle_grid") != "MT5_SERVER_OPEN" or manifest.get("live_execution_authorized") is not False):
        raise ValidationError("development_manifest_metadata_invalid")
    digest = manifest.get("manifest_sha256")
    body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    if sha256_text(canonical(body)) != digest:
        raise ValidationError("development_manifest_hash_mismatch")
    if manifest.get("cutoff_utc") != DEV_CUTOFF_UTC.isoformat():
        raise ValidationError("holdout_data_forbidden")
    start, end = _range(manifest["development_start"], manifest["development_end"])
    symbols = _symbols(manifest["symbols"])
    expected = {symbol + "/" + tf + ".csv.gz" for symbol in symbols for tf in TIMEFRAMES}
    if set(manifest["files"]) != expected:
        raise ValidationError("development_manifest_files_invalid")
    for key, record in manifest["files"].items():
        if (not isinstance(record, dict)
                or not isinstance(record.get("symbol"), str)
                or not isinstance(record.get("timeframe"), str)
                or record["symbol"] + "/" + record["timeframe"] + ".csv.gz" != key
                or type(record.get("bars")) is not int or record["bars"] < 0):
            raise ValidationError("development_manifest_metadata_invalid")
        for name in ("point", "trade_tick_size", "trade_contract_size"):
            value = record.get(name)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValidationError("broker_symbol_metadata_invalid")
    return root, manifest, start, end, symbols


def iter_dev_bars(path, symbol, timeframe, *, manifest_pin=None):
    """Bounded-RAM reader for one development archive; consume FULL iterator.

    SHA-256 is checked before streaming. Final count and last-bar checks are
    performed at exhaustion, so prematurely stopping cannot certify a file.
    """
    root, manifest, start, end, symbols = _validated_manifest(path, manifest_pin)
    if symbol not in symbols or timeframe not in TIMEFRAMES:
        raise ValidationError("development_symbol_or_timeframe_invalid")
    key = symbol + "/" + timeframe + ".csv.gz"
    record = manifest["files"][key]
    return _iter_archive(root / key, record, start, end)


def load_dev_dataset_with_manifest(path, *, manifest_pin=None, max_total_bars=100_000):
    """Eager offline loader with a 2GB-VPS memory guard.

    Large research datasets should instead use iter_dev_bars() per archive.
    The cap covers all symbols/timeframes, not each file individually.
    """
    if type(max_total_bars) is not int or max_total_bars < 1:
        raise ValidationError("development_memory_budget_invalid")
    root, manifest, start, end, symbols = _validated_manifest(path, manifest_pin)
    total = sum(record["bars"] for record in manifest["files"].values())
    if total > max_total_bars:
        raise ValidationError("development_dataset_exceeds_memory_budget")
    output = {}
    for symbol in symbols:
        output[symbol] = {}
        for timeframe in TIMEFRAMES:
            key = symbol + "/" + timeframe + ".csv.gz"
            record = manifest["files"][key]
            output[symbol][timeframe] = _read_archive(root / key, record, start, end)
    return manifest, output

def load_dev_dataset(path, *, manifest_pin=None, max_total_bars=100_000):
    """Load frozen bars using an independently obtained exact-byte manifest pin."""
    return load_dev_dataset_with_manifest(path, manifest_pin=manifest_pin, max_total_bars=max_total_bars)[1]
