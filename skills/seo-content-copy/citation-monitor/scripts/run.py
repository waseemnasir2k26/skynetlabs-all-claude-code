#!/usr/bin/env python3
"""run.py — one-command citelift runner: init DB → query engines → HTML report.

Usage:
    python scripts/run.py            # live engines (needs API keys)
    python scripts/run.py --mock     # offline fixture data, no keys, no cost

The --mock flag sets CITATION_MONITOR_MOCK=1 for this process so you can see a
real HTML report before loading any API key.
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def _run(module: str) -> None:
    runpy.run_path(str(SCRIPTS / module), run_name="__main__")


def main() -> int:
    if "--mock" in sys.argv:
        os.environ["CITATION_MONITOR_MOCK"] = "1"
        print("[run] MOCK MODE — offline fixture data, no API calls.")

    print("[run] 1/3 init_db")
    try:
        _run("init_db.py")
    except SystemExit:
        pass

    print("[run] 2/3 run_daily")
    try:
        _run("run_daily.py")
    except SystemExit as e:
        if e.code not in (0, 2, None):
            return int(e.code or 0)

    print("[run] 3/3 report_html")
    try:
        _run("report_html.py")
    except SystemExit as e:
        if e.code not in (0, None):
            return int(e.code or 0)

    print("[run] done. Open the newest reports/*.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
