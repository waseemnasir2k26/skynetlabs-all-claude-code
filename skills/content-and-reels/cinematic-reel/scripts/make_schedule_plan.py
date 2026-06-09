#!/usr/bin/env python3
"""
cinematic-reel :: make_schedule_plan.py
Pure (no network) builder for a staggered GHL multi-platform schedule plan.
Claude then fires each entry via the mcp__ghl__social-media-posting_create-post tool.

  python make_schedule_plan.py schedule.config.json

WHY a plan builder, not an API client: scheduling runs through the GHL MCP tool at
runtime (auth handled there). This script just turns captions + accounts + a base
time into the exact per-platform payloads, staggered, in the LOCATION timezone.

CONFIG (JSON):
{
  "location_id": "<GHL_LOCATION_ID>",        // also used as body_userId (works)
  "video_url": "https://.../clip.mp4",
  "base_date": "2026-05-30",                  // YYYY-MM-DD in the GHL location tz
  "tz_offset": "+05:00",                      // GHL location timezone offset (Asia/Karachi = +05:00)
  "stagger_minutes": 30,                       // gap between platforms
  "start_time": "18:00",                       // first slot (HH:MM)
  "platforms": [
    {"name":"facebook","type":"post","accountIds":["..."],"caption":"...","minute_offset":0},
    {"name":"instagram","type":"reel","accountIds":["...","..."],"caption":"...","minute_offset":30}
  ]
}
minute_offset is optional; if omitted, slots auto-stagger by stagger_minutes in array order.
"""
import json
import sys
from pathlib import Path


def hhmm_plus(start_hhmm, add_min):
    h, m = map(int, start_hhmm.split(":"))
    total = h * 60 + m + add_min
    return f"{(total // 60) % 24:02d}:{total % 60:02d}:00"


def main():
    if len(sys.argv) < 2:
        print("usage: python make_schedule_plan.py schedule.config.json"); sys.exit(2)
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))

    loc = cfg["location_id"]
    url = cfg["video_url"]
    date = cfg["base_date"]
    off = cfg.get("tz_offset", "+05:00")
    stagger = cfg.get("stagger_minutes", 30)
    start = cfg.get("start_time", "18:00")

    plan = []
    for i, p in enumerate(cfg["platforms"]):
        mo = p.get("minute_offset", i * stagger)
        when = f"{date}T{hhmm_plus(start, mo)}{off}"
        plan.append({
            "platform": p["name"],
            "mcp_tool": "mcp__ghl__social-media-posting_create-post",
            "args": {
                "body_accountIds": p["accountIds"],
                "body_type": p.get("type", "post"),
                "body_status": "scheduled",
                "body_scheduleDate": when,
                "body_userId": loc,
                "body_createdBy": "claude",
                "body_summary": p["caption"],
                "body_media": [{"url": url, "type": "video/mp4"}],
            },
        })

    print(json.dumps({"count": len(plan), "plan": plan}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
