"""Single-writer, local SQLite checkpoint for bounded WP8a acquisition chunks."""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from katarina.intelligence.lab.research_capacity import MAX_DATABASE, MIN_FREE, WRITE_RESERVE
from katarina.research.validation import ValidationError, canonical, sha256_text


def require_disk_budget(root: Path) -> None:
    if shutil.disk_usage(root).free < MIN_FREE + WRITE_RESERVE:
        raise ValidationError("development_checkpoint_disk_budget")


@contextmanager
def acquisition(root: Path, identity: dict, resume: bool):
    root.mkdir(parents=True, exist_ok=True)
    require_disk_budget(root)
    path = root / ".acquisition.sqlite"
    if path.is_symlink():
        raise ValidationError("development_checkpoint_path_invalid")
    db = sqlite3.connect(path, timeout=0)
    try:
        try:
            db.execute("pragma locking_mode=exclusive")
            db.execute("pragma auto_vacuum=full")
            page_size = db.execute("pragma page_size").fetchone()[0]
            db.execute(f"pragma max_page_count={MAX_DATABASE // page_size}")
            db.execute("begin exclusive")
        except sqlite3.OperationalError as exc:
            if exc.sqlite_errorcode in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise ValidationError("development_export_busy") from exc
            raise
        if any((root / name).exists() for name in ("manifest.json", "sample-manifest.json")):
            raise ValidationError("development_dataset_already_frozen")
        db.execute("create table if not exists plan (id integer primary key, pin text not null)")
        db.execute("create table if not exists chunks (slot text primary key, binding text, sha text, data blob)")
        pin = sha256_text(canonical(identity))
        old = db.execute("select pin from plan where id=1").fetchone()
        if resume and old and old[0] != pin:
            raise ValidationError("development_checkpoint_plan_changed")
        if not resume:
            db.execute("delete from chunks")
        db.execute("insert or replace into plan values (1, ?)", (pin,))
        db.commit()  # exclusive locking mode retains the writer lock across chunk commits
        yield db
        with db:
            db.execute("delete from chunks")
    finally:
        db.close()


def chunk_events(db: sqlite3.Connection, slot: str, binding: dict, events, confirm_source):
    """Cache only fully consumed chunks. Interrupted archives are rebuilt from the beginning."""
    pin = sha256_text(canonical(binding))
    hit = db.execute("select binding, sha, length(data) from chunks where slot=?", (slot,)).fetchone()
    if hit:
        if hit[0] != pin or not 0 < hit[2] <= WRITE_RESERVE:
            raise ValidationError("development_checkpoint_binding_invalid")
        data = db.execute("select data from chunks where slot=?", (slot,)).fetchone()[0]
        if hashlib.sha256(data).hexdigest() != hit[1]:
            raise ValidationError("development_checkpoint_hash_mismatch")
        yield from json.loads(data)
        return
    rows = list(events)
    confirm_source()
    data = canonical(rows).encode("ascii")
    if len(data) > WRITE_RESERVE:
        raise ValidationError("development_checkpoint_chunk_budget")
    with db:
        db.execute("insert into chunks values (?,?,?,?)",
                   (slot, pin, hashlib.sha256(data).hexdigest(), data))
    yield from rows
