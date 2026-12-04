"""Test-only publisher for synthetic manifests. Production pins come from an independent ledger."""
import hashlib
from pathlib import Path


def fixture_pin(directory):
    return hashlib.sha256((Path(directory) / "manifest.json").read_bytes()).hexdigest()
