"""Shared read-only SQLite access for local history reports."""

import sqlite3
from pathlib import Path


def open_history(path):
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError("History database not found; no replacement was created")
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)


def is_channel(db):
    return db.execute("SELECT 1 FROM metadata WHERE key IN ('channel_id','channel_role') LIMIT 1").fetchone() is not None
