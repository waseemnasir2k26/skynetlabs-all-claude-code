#!/usr/bin/env python3
"""report_html.py — bright, standalone HTML weekly report for citelift.

Reads the sqlite DB and renders a single self-contained HTML file:
  - Visibility leaderboard (your brand vs competitors, ranked by AEO score)
  - Brand x engine table with week-over-week delta
  - Per-keyword breakdown (which prompts you win / lose)
  - Per-engine grounding status footer

Light theme, print-friendly (matches SkynetLabs review-doc convention).

    python scripts/report_html.py            # writes reports/<iso-week>.html
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from html import escape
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
PRIMARY_BRAND = os.getenv("CITATION_MONITOR_PRIMARY_BRAND", "SkynetLabs")

# Grounding status per engine — surfaced in the report footer for honesty.
GROUNDING = {
    "gemini": "web-grounded (Google Search)",
    "perplexity": "web-grounded (sonar native)",
    "claude": "base model (no web search) — grounding TODO",
    "openai": "base model (no web search) — grounding TODO",
    "mock": "OFFLINE FIXTURE — synthetic data, not real",
}


def position_score(position: Any) -> int:
    if position == 1:
        return 5
    if position == 2:
        return 3
    if position == 3:
        return 2
    if position is not None:
        return 1
    return 0


def row_score(mention_count: int, position: Any, citation_url: Any) -> int:
    return mention_count + position_score(position) + (3 if citation_url else 0)


def fetch_window(conn: sqlite3.Connection, since: datetime, until: datetime) -> List[tuple]:
    cur = conn.execute(
        """
        SELECT brand, engine, keyword, mention_count, position, citation_url
        FROM citations
        WHERE created_at >= ? AND created_at < ?
        """,
        (since.isoformat(sep=" "), until.isoformat(sep=" ")),
    )
    return cur.fetchall()


def brand_scores(rows: List[tuple]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for brand, _engine, _kw, mc, pos, url in rows:
        out[brand] = out.get(brand, 0) + row_score(mc or 0, pos, url)
    return out


def by_brand_engine(rows: List[tuple]) -> Dict[str, Dict[str, Any]]:
    agg: Dict[str, Dict[str, Any]] = {}
    for brand, engine, _kw, mc, pos, url in rows:
        key = f"{brand}|{engine}"
        a = agg.setdefault(
            key,
            {"brand": brand, "engine": engine, "mentions": 0, "calls": 0,
             "pos_sum": 0, "pos_n": 0, "urls": 0, "score": 0},
        )
        a["mentions"] += mc or 0
        a["calls"] += 1
        if pos is not None:
            a["pos_sum"] += pos
            a["pos_n"] += 1
        if url:
            a["urls"] += 1
        a["score"] += row_score(mc or 0, pos, url)
    return agg


def primary_by_keyword(rows: List[tuple], brand: str) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for b, _engine, kw, mc, pos, url in rows:
        if b != brand:
            continue
        a = out.setdefault(kw, {"mentions": 0, "best_pos": None, "urls": 0, "calls": 0})
        a["mentions"] += mc or 0
        a["calls"] += 1
        if url:
            a["urls"] += 1
        if pos is not None and (a["best_pos"] is None or pos < a["best_pos"]):
            a["best_pos"] = pos
    return out


def delta_badge(now: int, prev: int) -> str:
    d = now - prev
    if d > 0:
        return f'<span class="up">▲ +{d}</span>'
    if d < 0:
        return f'<span class="down">▼ {d}</span>'
    return '<span class="flat">– 0</span>'


def render(this_rows: List[tuple], prev_rows: List[tuple], iso_week: str,
           since: datetime, until: datetime) -> str:
    this_brand = brand_scores(this_rows)
    prev_brand = brand_scores(prev_rows)
    agg = by_brand_engine(this_rows)
    engines_seen = sorted({a["engine"] for a in agg.values()})
    kw = primary_by_keyword(this_rows, PRIMARY_BRAND)

    # Leaderboard rows
    leaderboard = sorted(this_brand.items(), key=lambda kv: kv[1], reverse=True)
    lb_html = []
    for rank, (brand, score) in enumerate(leaderboard, 1):
        is_you = brand.lower() == PRIMARY_BRAND.lower()
        cls = ' class="you"' if is_you else ""
        marker = " 👈 you" if is_you else ""
        lb_html.append(
            f"<tr{cls}><td>{rank}</td><td>{escape(brand)}{marker}</td>"
            f"<td class='num'>{score}</td><td>{delta_badge(score, prev_brand.get(brand,0))}</td></tr>"
        )

    # Brand x engine table
    be_html = []
    for a in sorted(agg.values(), key=lambda x: (x["brand"], x["engine"])):
        avg_pos = f"{a['pos_sum']/a['pos_n']:.1f}" if a["pos_n"] else "—"
        cite_rate = f"{100*a['urls']/a['calls']:.0f}%" if a["calls"] else "—"
        is_you = a["brand"].lower() == PRIMARY_BRAND.lower()
        cls = ' class="you"' if is_you else ""
        be_html.append(
            f"<tr{cls}><td>{escape(a['brand'])}</td><td>{escape(a['engine'])}</td>"
            f"<td class='num'>{a['calls']}</td><td class='num'>{a['mentions']}</td>"
            f"<td class='num'>{avg_pos}</td><td class='num'>{cite_rate}</td>"
            f"<td class='num'><b>{a['score']}</b></td></tr>"
        )

    # Per-keyword (primary brand)
    kw_html = []
    for keyword, a in sorted(kw.items(), key=lambda kv: kv[1]["mentions"], reverse=True):
        pos = a["best_pos"] if a["best_pos"] is not None else "—"
        cite_rate = f"{100*a['urls']/a['calls']:.0f}%" if a["calls"] else "—"
        win = "win" if a["mentions"] > 0 else "miss"
        kw_html.append(
            f"<tr class='{win}'><td>{escape(keyword)}</td><td class='num'>{a['mentions']}</td>"
            f"<td class='num'>{pos}</td><td class='num'>{cite_rate}</td>"
            f"<td>{'✅ cited' if a['mentions']>0 else '❌ invisible'}</td></tr>"
        )

    you_score = this_brand.get(PRIMARY_BRAND, 0)
    you_prev = prev_brand.get(PRIMARY_BRAND, 0)
    you_rank = next((i for i, (b, _) in enumerate(leaderboard, 1)
                     if b.lower() == PRIMARY_BRAND.lower()), None)
    total_calls = len(this_rows)

    grounding_rows = "".join(
        f"<li><b>{e}</b> — {GROUNDING.get(e, 'unknown')}</li>" for e in engines_seen
    )
    mock_warn = ""
    if "mock" in engines_seen:
        mock_warn = ('<div class="warn">⚠️ This report contains <b>MOCK / synthetic</b> '
                     'data (no API key yet). Numbers are fixtures to prove the pipeline — '
                     'not real LLM citations. Load <code>GEMINI_API_KEY</code> and re-run '
                     'for live data.</div>')

    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>citelift — AEO Citation Report {iso_week}</title>
<style>
:root{{--bg:#f7f8fb;--card:#fff;--ink:#1a2233;--muted:#5b6677;--line:#e3e8f0;--brand:#0b7a5b;--brand2:#0a6cf1;--bad:#c4392f;--warn:#b8860b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}}
.wrap{{max-width:960px;margin:0 auto;padding:28px 22px 70px}}
header{{background:linear-gradient(135deg,#0b7a5b,#0a6cf1);color:#fff;border-radius:16px;padding:28px 30px}}
header .kick{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;opacity:.85;font-weight:600}}
header h1{{margin:.3em 0 .15em;font-size:27px;font-weight:800}}
header p{{margin:.15em 0;opacity:.95;font-size:14px}}
.stat-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0}}
@media(max-width:700px){{.stat-grid{{grid-template-columns:1fr 1fr}}}}
.stat{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:15px}}
.stat .big{{font-size:24px;font-weight:800;color:var(--brand)}}
.stat .lbl{{font-size:12px;color:var(--muted);margin-top:2px}}
h2{{font-size:19px;font-weight:800;margin:34px 0 8px}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden;font-size:14px;margin:8px 0}}
th,td{{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line)}}
th{{background:#eef2f8;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:#445}}
tr:last-child td{{border-bottom:none}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
tr.you{{background:#f2fbf7}}
tr.you td{{font-weight:600}}
tr.miss td:first-child{{color:var(--bad)}}
.up{{color:var(--brand);font-weight:700}}.down{{color:var(--bad);font-weight:700}}.flat{{color:var(--muted)}}
.warn{{background:#fcf4e2;border:1px solid #f0e0bb;color:#7a5c00;border-radius:10px;padding:12px 16px;margin:14px 0}}
footer{{margin-top:36px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:13px}}
footer ul{{margin:6px 0;padding-left:18px}}
code{{background:#eef2f8;padding:1px 6px;border-radius:5px;font-size:13px}}
@media print{{body{{background:#fff}}.stat,table{{box-shadow:none}}}}
</style></head><body><div class="wrap">
<header>
  <div class="kick">citelift · AEO Citation Monitor</div>
  <h1>Weekly Visibility Report — {iso_week}</h1>
  <p>Tracking <b>{escape(PRIMARY_BRAND)}</b> across {len(engines_seen)} answer engine(s)</p>
  <p>Window: {since.date()} → {until.date()}</p>
</header>
{mock_warn}
<div class="stat-grid">
  <div class="stat"><div class="big">{you_score}</div><div class="lbl">{escape(PRIMARY_BRAND)} AEO score {delta_badge(you_score, you_prev)}</div></div>
  <div class="stat"><div class="big">{'#'+str(you_rank) if you_rank else '—'}</div><div class="lbl">Rank vs {max(len(leaderboard)-1,0)} competitors</div></div>
  <div class="stat"><div class="big">{sum(a['mentions'] for a in agg.values() if a['brand'].lower()==PRIMARY_BRAND.lower())}</div><div class="lbl">Total mentions this week</div></div>
  <div class="stat"><div class="big">{total_calls}</div><div class="lbl">Queries run</div></div>
</div>

<h2>🏆 Visibility leaderboard</h2>
<p style="color:var(--muted);margin:0 0 6px">Who the answer engines name when asked about this niche. Score = mentions + position weight + citation bonus.</p>
<table><thead><tr><th>#</th><th>Brand</th><th class="num">AEO score</th><th>WoW</th></tr></thead>
<tbody>{''.join(lb_html) or '<tr><td colspan=4>No data in window.</td></tr>'}</tbody></table>

<h2>🔍 Brand × engine breakdown</h2>
<table><thead><tr><th>Brand</th><th>Engine</th><th class="num">Calls</th><th class="num">Mentions</th><th class="num">Avg pos</th><th class="num">Cite rate</th><th class="num">Score</th></tr></thead>
<tbody>{''.join(be_html) or '<tr><td colspan=7>No data.</td></tr>'}</tbody></table>

<h2>🎯 {escape(PRIMARY_BRAND)} per-keyword — where you win &amp; lose</h2>
<table><thead><tr><th>Keyword / prompt theme</th><th class="num">Mentions</th><th class="num">Best pos</th><th class="num">Cite rate</th><th>Verdict</th></tr></thead>
<tbody>{''.join(kw_html) or '<tr><td colspan=5>No data for primary brand.</td></tr>'}</tbody></table>

<footer>
  <p><b>Scoring rubric:</b> mention = 1 · position 1 = 5, pos 2 = 3, pos 3 = 2, pos 4+ = 1 · citation URL present = 3.</p>
  <p><b>Engine grounding status:</b></p>
  <ul>{grounding_rows}</ul>
  <p>Generated {until.date()} · citelift internal build · SkynetLabs</p>
</footer>
</div></body></html>"""


def main() -> int:
    if not DB_PATH.exists():
        print(f"[report_html] DB not found at {DB_PATH}. Run init_db.py + run_daily.py first.")
        return 1
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    this_start = now - timedelta(days=7)
    prev_start = now - timedelta(days=14)

    conn = sqlite3.connect(DB_PATH)
    try:
        this_rows = fetch_window(conn, this_start, now)
        prev_rows = fetch_window(conn, prev_start, this_start)
    finally:
        conn.close()

    iso_year, iso_week_no, _ = now.isocalendar()
    iso_week = f"{iso_year}-W{iso_week_no:02d}"
    out_path = REPORTS_DIR / f"{iso_week}.html"
    out_path.write_text(render(this_rows, prev_rows, iso_week, this_start, now), encoding="utf-8")
    print(f"[report_html] wrote {out_path} ({len(this_rows)} rows this window)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
