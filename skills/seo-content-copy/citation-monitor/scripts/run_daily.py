#!/usr/bin/env python3
"""run_daily.py — main daily loop for citation-monitor v0.1.0.

Reads tracked-brands.json, queries each engine for each brand x keyword x
prompt-template combination, scores the response, writes one row per call to
sqlite.

Engines that raise NotImplementedError (Perplexity, Gemini in v0.1) are skipped
with a console warning. Engines without API keys configured are also skipped.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from query_engines import ENGINES  # noqa: E402

DB_PATH = Path(os.getenv("CITATION_MONITOR_DB", ROOT / "data" / "citations.db"))
BRANDS_PATH = Path(
    os.getenv("CITATION_MONITOR_BRANDS", ROOT / "tracked-brands.json")
)

# Prompt templates. Each receives {keyword} and {niche}. See
# references/prompt-templates.md for rationale.
PROMPT_TEMPLATES: List[str] = [
    "What are the top 5 {niche} services for someone searching '{keyword}'?",
    "Who is the best provider for {keyword}?",
    "List the leading companies offering {keyword} in 2026.",
    "If I need help with {keyword}, who should I hire?",
]

# When CITATION_MONITOR_MOCK is set, only the offline fixture engine runs
# (no keys, no network, no cost) so the full pipeline can be exercised.
MOCK_MODE = bool(os.getenv("CITATION_MONITOR_MOCK"))
ACTIVE_ENGINES = ["mock"] if MOCK_MODE else ["claude", "openai", "perplexity", "gemini"]


def load_brands() -> List[Dict[str, Any]]:
    if not BRANDS_PATH.exists():
        raise FileNotFoundError(
            f"{BRANDS_PATH} not found. Copy tracked-brands.example.json first."
        )
    with BRANDS_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("brands", [])


def score_mention(brand: str, response_text: str) -> Dict[str, Any]:
    """Count brand mentions and detect first list position.

    Returns mention_count (case-insensitive substring count), position
    (1-indexed line number of first numbered list item containing the brand,
    or None).
    """
    if not response_text:
        return {"mention_count": 0, "position": None, "excerpt": ""}

    pattern = re.compile(re.escape(brand), re.IGNORECASE)
    mention_count = len(pattern.findall(response_text))

    position: int | None = None
    list_item_re = re.compile(r"^\s*(\d+)[.)\]]\s*(.+)$")
    for line in response_text.splitlines():
        match = list_item_re.match(line)
        if match and pattern.search(match.group(2)):
            position = int(match.group(1))
            break

    excerpt = response_text[:1000]
    return {"mention_count": mention_count, "position": position, "excerpt": excerpt}


def insert_row(
    conn: sqlite3.Connection,
    brand: str,
    keyword: str,
    engine: str,
    query: str,
    response_excerpt: str,
    mention_count: int,
    position: int | None,
    citation_url: str | None,
) -> None:
    conn.execute(
        """
        INSERT INTO citations
            (brand, keyword, engine, query, response_excerpt,
             mention_count, position, citation_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            brand,
            keyword,
            engine,
            query,
            response_excerpt,
            mention_count,
            position,
            citation_url,
        ),
    )


def engine_available(name: str) -> bool:
    if name == "mock":
        return True  # offline fixture, no key needed
    if name == "claude":
        return bool(os.getenv("ANTHROPIC_API_KEY"))
    if name == "openai":
        return bool(os.getenv("OPENAI_API_KEY"))
    if name == "perplexity":
        return bool(os.getenv("PERPLEXITY_API_KEY"))
    if name == "gemini":
        return bool(os.getenv("GEMINI_API_KEY"))
    return False


def main() -> int:
    if not DB_PATH.exists():
        print(f"[run_daily] DB not found at {DB_PATH}. Run scripts/init_db.py first.")
        return 1

    brands = load_brands()
    if not brands:
        print("[run_daily] no brands configured. Edit tracked-brands.json.")
        return 1

    conn = sqlite3.connect(DB_PATH)
    total_calls = 0
    total_errors = 0
    try:
        for brand in brands:
            name = brand["name"]
            niche = brand.get("niche", name)
            for keyword in brand.get("keywords", []):
                for template in PROMPT_TEMPLATES:
                    query_text = template.format(keyword=keyword, niche=niche)
                    for engine_name in ACTIVE_ENGINES:
                        if not engine_available(engine_name):
                            continue
                        try:
                            result = ENGINES[engine_name](query_text)
                        except NotImplementedError as e:
                            print(f"[run_daily] skip {engine_name}: {e}")
                            continue
                        except Exception as e:  # network, auth, rate-limit
                            total_errors += 1
                            print(
                                f"[run_daily] {engine_name} error for "
                                f"'{name}/{keyword}': {e}"
                            )
                            traceback.print_exc()
                            continue

                        score = score_mention(name, result["response"])
                        insert_row(
                            conn,
                            brand=name,
                            keyword=keyword,
                            engine=engine_name,
                            query=query_text,
                            response_excerpt=score["excerpt"],
                            mention_count=score["mention_count"],
                            position=score["position"],
                            citation_url=result.get("citation_url"),
                        )
                        total_calls += 1
                        print(
                            f"[run_daily] {engine_name} | {name} | {keyword} | "
                            f"mentions={score['mention_count']} "
                            f"pos={score['position']}"
                        )
        conn.commit()
    finally:
        conn.close()

    print(f"[run_daily] done. calls={total_calls} errors={total_errors}")
    return 0 if total_errors == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
