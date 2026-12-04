"""Claude QA regressions on d42d79bd (synthetic keys and brokers only).

R1: ambient Git configuration could select the SSH verifier and forge a "G" signature.
R2: trust revocation or server change after the last chunk still published a manifest.
"""
import os
import stat
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import katarina.research.dev_dataset as dd
from katarina.persistence.canonical import canonical_json_bytes
from katarina.research.validation import ValidationError
from tests.integration import test_historical_clock_proof as proof_tests
from tests.unit.research.test_dev_dataset_wp8a import FakeBroker


def harness(case):
    fixture = proof_tests.SignedProofTests("test_signed_replay_and_export")
    fixture.setUp()
    case.addCleanup(fixture.doCleanups)
    fixture.broker.symbol_info.return_value = SimpleNamespace(point=.01, trade_tick_size=.01,
                                                              trade_contract_size=100.)
    return fixture


@unittest.skipIf(os.name == "nt", "POSIX shell script stands in for a hostile verifier")
class AmbientVerifierTests(unittest.TestCase):
    def test_hostile_global_or_env_git_config_cannot_forge_review(self):
        t = harness(self)
        work = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(work)]))
        fake = work / "verifier"
        fake.write_text("#!/bin/sh\n"
                        "out=$(ssh-keygen \"$@\" 2>&1) && { printf '%s\\n' \"$out\"; exit 0; }\n"
                        "case \"$*\" in *find-principals*) echo review; exit 0;; esac\n"
                        f"echo 'Good \"git\" signature for review with ED25519 key {t.policy['review']['fingerprint']}'\n")
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        attacker = work / "attacker"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(attacker)], check=True)
        (t.repo / "review.json").write_bytes(canonical_json_bytes(t.review))
        t.git("-c", "gpg.ssh.program=ssh-keygen", "-c", f"user.signingkey={attacker}",
              "commit", "-q", "--allow-empty", "-S", "-m", "signed by an untrusted key")
        t.policy["review"]["commit"] = t.git("rev-parse", "HEAD")
        (t.trust / "active.json").write_bytes(canonical_json_bytes(t.policy))
        config = work / "hostile.gitconfig"
        config.write_text(f'[gpg "ssh"]\n\tprogram = {fake}\n')
        hostile = [{"GIT_CONFIG_GLOBAL": str(config)},
                   {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "gpg.ssh.program",
                    "GIT_CONFIG_VALUE_0": str(fake)}]
        for env in hostile:
            with self.subTest(env=sorted(env)), mock.patch.dict(os.environ, env), \
                    self.assertRaisesRegex(ValidationError, "CLOCK_PROOF_SIGNATURE"):
                t.load()
        t.broker.copy_rates_range.assert_not_called()


class PublishRecheckTests(unittest.TestCase):
    def test_revocation_after_last_chunk_blocks_sample_manifest(self):
        t = harness(self)
        adapter = t.load()
        real = dd._archive

        def archive_then_revoke(*args, **kwargs):
            result = real(*args, **kwargs)
            (t.trust / "active.json").write_text("{}")
            return result

        out = t.root / "sample"
        with mock.patch.object(dd, "_archive", archive_then_revoke), \
                self.assertRaisesRegex(ValidationError, "CLOCK_PROOF_TRUST_CHANGED"):
            adapter.export_m5_sample(out, t.start, t.end)
        self.assertFalse((out / "sample-manifest.json").exists())

    def test_server_change_after_last_chunk_blocks_resumable_manifest(self):
        broker = FakeBroker()
        broker.server = "Synthetic-Live"
        broker.account_info = lambda: SimpleNamespace(server=broker.server)
        real = dd._freeze.__globals__["_archive"]
        calls = {"n": 0}

        def archive_then_switch(*args, **kwargs):
            result = real(*args, **kwargs)
            calls["n"] += 1
            if calls["n"] == len(dd.TIMEFRAMES):
                broker.server = "Other-Live"
            return result

        start = datetime(2026, 10, 12, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(dd, "_archive", archive_then_switch), \
                self.assertRaisesRegex(ValidationError, "development_checkpoint_server_changed"):
            dd.export_dev_bars(broker, ("EURUSD.vx",), start=start, end=start + timedelta(days=1),
                               out=tmp, resume=True)
            self.assertFalse((Path(tmp) / "manifest.json").exists())


if __name__ == "__main__":
    unittest.main()


class ArchiveSwapTests(unittest.TestCase):
    """R3/N1 audit: the archive parsed must be the archive hashed (no hash/parse TOCTOU)."""

    @staticmethod
    def _same_size_tamper(path):
        import gzip
        import io
        text = gzip.decompress(path.read_bytes()).decode("ascii").splitlines(True)
        row = text[1].split(",")
        high, low = float(row[2]), float(row[3])
        for digit in "0123456789":
            candidate = row[4][:-1] + digit
            if candidate != row[4] and low <= float(candidate) <= high:
                row[4] = candidate
                break
        text[1] = ",".join(row)
        payload, size = "".join(text).encode("ascii"), path.stat().st_size

        def pack(level, name):
            buffer = io.BytesIO()
            with gzip.GzipFile(filename=name, fileobj=buffer, mode="wb", compresslevel=level, mtime=0) as stream:
                stream.write(payload)
            return buffer.getvalue()

        for level in range(9, 0, -1):  # pad the gzip FNAME header to reach the pinned size
            short = size - len(pack(level, ""))
            if short == 0 or short >= 2:
                data = pack(level, "n" * (short - 1) if short else "")
                if len(data) == size and data != path.read_bytes():
                    return data
        raise AssertionError("same-size tamper not constructible")

    def _export(self, tmp):
        from tests.integration.test_native_dataset import START, NativeBroker
        dd.export_dev_bars(NativeBroker(2), ["EURUSD"], start=START, end=START + timedelta(days=1),
                           out=tmp, chunk_days=1)
        pin = __import__("tests.unit.research._manifest_fixture", fromlist=["x"]).fixture_pin(tmp)
        return pin, Path(tmp) / "EURUSD" / "M5.csv.gz"

    def test_swapped_or_rewritten_archive_after_hash_is_never_parsed(self):
        # Windows refuses to replace a file that is open, so only the rewrite path applies there.
        for mode in (("rewrite",) if os.name == "nt" else ("rename", "rewrite")):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                pin, target = self._export(tmp)
                genuine = dd.load_dev_dataset(tmp, manifest_pin=pin)["EURUSD"]["M5"][0]["close"]
                evil = self._same_size_tamper(target)
                real = dd.hashlib.file_digest

                def digest_then_swap(stream, name):
                    result = real(stream, name)
                    if Path(stream.name) == target:
                        if mode == "rename":
                            side = target.with_suffix(".evil")
                            side.write_bytes(evil)
                            os.replace(side, target)
                        else:
                            with open(target, "r+b") as handle:
                                handle.write(evil)
                    return result

                with mock.patch.object(dd.hashlib, "file_digest", digest_then_swap):
                    try:
                        loaded = dd.load_dev_dataset(tmp, manifest_pin=pin)["EURUSD"]["M5"][0]["close"]
                    except ValidationError as error:
                        self.assertEqual(str(error), "development_file_hash_mismatch")
                    else:
                        self.assertEqual(loaded, genuine)

    def test_schema_1_manifest_rejected_even_with_matching_pin(self):
        import hashlib
        import json
        with tempfile.TemporaryDirectory() as tmp:
            self._export(tmp)
            path = Path(tmp) / "manifest.json"
            manifest = json.loads(path.read_bytes())
            manifest["schema_version"] = 1
            manifest.pop("candle_grid")
            body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            manifest["manifest_sha256"] = dd.sha256_text(dd.canonical(body))
            path.write_bytes(dd.frozen_manifest_bytes(manifest))
            pin = hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ValidationError, "development_manifest_metadata_invalid"):
                dd.load_dev_dataset(tmp, manifest_pin=pin)
            with self.assertRaisesRegex(ValidationError, "development_external_manifest_pin_required"):
                dd.load_dev_dataset(tmp)
