#!/usr/bin/env python3
"""weekly_report.py — render markdown report for citation-monitor v0.1.0.

Reads sqlite, computes this-week vs last-week aggregates per brand x engine,
writes reports/<yyyy-ww>.md.

Score formula (see references/aeo-scoring-rubric.md):
    score = mentions * 1
          + (5 if position == 1 else (3 if position == 2 else (2 if position == 3 else (1 if position else 0))))
          + (3 if citation_url else 0)
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("CITATION_MONITOR_DB", ROOT / "data" / "citations.db"))
REPORTS_DIR = ROOT / "reports"


def position_score(position: int | None) -> int:
    if position == 1:
        return 5
    if position == 2:
        return 3
    if position == 3:
        return 2
    if position is not None:
        return 1
    return 0


def row_score(mention_count: int, position: int | None, citation_url: str | None) -> int:
    return (
        mention_count
        + position_score(position)
        + (3 if citation_url else 0)
    )


def aggregate(conn: sqlite3.Connection, since: datetime, until: datetime) -> List[Dict[str, Any]]:
    cur = conn.execute(
        """
        SELECT brand, engine,
               SUM(mention_count)              AS mentions,
               AVG(CASE WHEN position IS NOT NULL THEN position END) AS avg_pos,
               SUM(CASE WHEN citation_url IS NOT NULL AND citation_url != ''
                        THEN 1 ELSE 0 END)     AS urls,
               COUNT(*)                        AS calls,
               mention_count, position, citation_url
        FROM citations
        WHERE created_at >= ? AND created_at < ?
        GROUP BY brand, engine
        ORDER BY brand, engine
        """,
        (since.isoformat(sep=" "), until.isoformat(sep=" ")),
    )
    rows: List[Dict[str, Any]] = []
    for r in cur.fetchall():
        rows.append(
            {
                "brand": r[0],
                "engine": r[1],
                "mentions": r[2] or 0,
                "avg_pos": r[3],
                "urls": r[4] or 0,
                "calls": r[5] or 0,
            }
        )
    return rows


def total_score(conn: sqlite3.Connection, since: datetime, until: datetime) -> Dict[str, int]:
    cur = conn.execute(
        """
        SELECT brand, engine, mention_count, position, citation_url
        FROM citations
        WHERE created_at >= ? AND created_at < ?
        """,
        (since.isoformat(sep=" "), until.isoformat(sep=" ")),
    )
    totals: Dict[str, int] = {}
    for brand, engine, mc, pos, url in cur.fetchall():
        key = f"{brand}|{engine}"
        totals[key] = totals.get(key, 0) + row_score(mc or 0, pos, url)
    return totals


def render(this_week: List[Dict[str, Any]], last_week_scores: Dict[str, int],
           this_week_scores: Dict[str, int], iso_week: str, since: datetime,
           until: datetime) -> str:
    lines: List[str] = []
    lines.append(f"# Citation Monitor Weekly Report — {iso_week}")
    lines.append("")
    lines.append(f"Window: {since.date()} to {until.date()}")
    lines.append("")
    lines.append("## Brand x Engine summary")
    lines.append("")
    lines.append("| Brand | Engine | Calls | Mentions | Avg Pos | URLs | Score | WoW |")
    lines.append("|-------|--------|-------|----------|---------|------|-------|-----|")

    for row in this_week:
        key = f"{row['brand']}|{row['engine']}"
        score = this_week_scores.get(key, 0)
        last = last_week_scores.get(key, 0)
        delta = score - last
        delta_str = f"+{delta}" if delta > 0 else (str(delta) if delta < 0 else "0")
        avg_pos = f"{row['avg_pos']:.1f}" if row['avg_pos'] else "n/a"
        lines.append(
            f"| {row['brand']} | {row['engine']} | {row['calls']} | "
            f"{row['mentions']} | {avg_pos} | {row['urls']} | {score} | {delta_str} |"
        )

    if not this_week:
        lines.append("| (no data in window) | | | | | | | |")

    lines.append("")
    lines.append("## Scoring rubric")
    lines.append("")
    lines.append("- mention: 1 point each")
    lines.append("- position 1: 5 points; pos 2: 3; pos 3: 2; pos 4+: 1")
    lines.append("- citation_url present: 3 points")
    lines.append("")
    lines.append("See `references/aeo-scoring-rubric.md` for the full rubric.")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    if not DB_PATH.exists():
        print(f"[weekly_report] DB not found at {DB_PATH}. Run scripts/init_db.py first.")
        return 1

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    this_week_start = now - timedelta(days=7)
    last_week_start = now - timedelta(days=14)

    conn = sqlite3.connect(DB_PATH)
    try:
        this_week_rows = aggregate(conn, this_week_start, now)
        this_week_scores = total_score(conn, this_week_start, now)
        last_week_scores = total_score(conn, last_week_start, this_week_start)
    finally:
        conn.close()

    iso_year, iso_week_no, _ = now.isocalendar()
    iso_week = f"{iso_year}-W{iso_week_no:02d}"

    out_path = REPORTS_DIR / f"{iso_week}.md"
    md = render(this_week_rows, last_week_scores, this_week_scores,
                iso_week, this_week_start, now)
    out_path.write_text(md, encoding="utf-8")
    print(f"[weekly_report] wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
