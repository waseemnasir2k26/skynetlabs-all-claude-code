#!/usr/bin/env python3
"""init_db.py — create sqlite schema for citation-monitor v0.1.0.

Idempotent. Safe to re-run.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("CITATION_MONITOR_DB", ROOT / "data" / "citations.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS citations (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    brand             TEXT    NOT NULL,
    keyword           TEXT    NOT NULL,
    engine            TEXT    NOT NULL,
    query             TEXT    NOT NULL,
    response_excerpt  TEXT,
    mention_count     INTEGER DEFAULT 0,
    position          INTEGER,
    citation_url      TEXT,
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_citations_brand_created
    ON citations (brand, created_at);

CREATE INDEX IF NOT EXISTS idx_citations_engine_created
    ON citations (engine, created_at);

CREATE INDEX IF NOT EXISTS idx_citations_keyword
    ON citations (keyword);
"""


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        print(f"[init_db] schema ready at {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
