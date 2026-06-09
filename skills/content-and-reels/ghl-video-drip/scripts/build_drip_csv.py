#!/usr/bin/env python3
"""Build a GHL Social Planner video-drip CSV (39-col, 2 header rows).

Usage:
    python3 build_drip_csv.py <input.json> <output.csv>

input.json schema:
{
  "start_date": "2026-06-01",      # YYYY-MM-DD, first video posts this day
  "time": "19:00:00",              # daily post time, in GHL LOCATION timezone
  "videos": [
    {
      "video_url": "https://assets.cdn.filesafe.space/<loc>/media/<id>.mp4",
      "content": "caption text...\n\n#hashtags #skynetlabs",
      "yt_title": "YouTube title",
      "tags": "tag1,tag2",          # optional
      "category": "Content",        # optional, default "Content"
      "follow_up": "Pinned comment / lead-magnet line"  # optional
    }
  ]
}

One video per day, +1 day each. Posts each clip to TikTok + IG Reel + YT Short + LinkedIn.
Video URL is placed in videoUrls (col 6) — NEVER gifUrl (col 5).
"""
import csv
import json
import sys
from datetime import datetime, timedelta

HEADER_GROUPS = (
    ["All Social"] * 11
    + ["Facebook", "Instagram", "LinkedIn", "LinkedIn"]
    + ["Google (GBP)"] * 10
    + ["YouTube", "YouTube", "YouTube"]
    + ["TikTok"] * 7
    + ["Community", "Community", "Pinterest", "Pinterest"]
)

HEADER_FIELDS = [
    "postAtSpecificTime (YYYY-MM-DD HH:mm:ss)", "content", "OGmetaUrl (url)",
    "imageUrls (comma-separated)", "gifUrl", "videoUrls (comma-separated)",
    "mediaOptimization (true/false)", "applyWatermark (true/false)",
    "tags (comma-separated)", "category", "followUpComment",
    "type (post/story/reel)", "type (post/story/reel)", "pdfTitle",
    "postAsPdf (true/false)", "eventType (call_to_action/event/offer)",
    "actionType (none/order/book/shop/learn_more/call/sign_up)", "title",
    "offerTitle", "startDate (YYYY-MM-DD HH:mm:ss)", "endDate (YYYY-MM-DD HH:mm:ss)",
    "termsConditions", "couponCode", "redeemOnlineUrl", "actionUrl", "title",
    "privacyLevel (private/public/unlisted)", "type (video/short)",
    "privacyLevel (everyone/friends/only_me)", "promoteOtherBrand (true/false)",
    "enableComment (true/false)", "enableDuet (true/false)", "enableStitch (true/false)",
    "videoDisclosure (true/false)", "promoteYourBrand (true/false)", "title",
    "notifyAllGroupMembers (true/false)", "title", "link",
]

assert len(HEADER_GROUPS) == 39, len(HEADER_GROUPS)
assert len(HEADER_FIELDS) == 39, len(HEADER_FIELDS)


def build_row(when, v):
    return [
        when,                                  # 1 postAtSpecificTime
        v["content"],                          # 2 content
        "", "", "",                            # 3 OGmeta, 4 imageUrls, 5 gifUrl
        v["video_url"],                        # 6 videoUrls  <-- video HERE
        "TRUE", "FALSE",                       # 7 mediaOptimization, 8 applyWatermark
        v.get("tags", ""),                     # 9 tags
        v.get("category", "Content"),          # 10 category
        v.get("follow_up", ""),                # 11 followUpComment
        "reel", "reel",                        # 12 FB type, 13 IG type
        "", "",                                # 14 pdfTitle, 15 postAsPdf
        "", "", "", "", "", "", "", "", "", "",  # 16-25 Google GBP (10)
        v["yt_title"],                         # 26 YT title
        "public", "short",                     # 27 YT privacy, 28 YT type
        "everyone",                            # 29 TikTok privacy
        "FALSE", "TRUE", "TRUE", "TRUE",       # 30 promoteOther, 31-33 comment/duet/stitch
        "FALSE", "FALSE",                      # 34 videoDisclosure, 35 promoteYourBrand
        "", "",                                # 36 Community title, 37 notify
        "", "",                                # 38 Pinterest title, 39 link
    ]


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: build_drip_csv.py <input.json> <output.csv>")
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    start = datetime.strptime(cfg["start_date"], "%Y-%m-%d")
    tm = cfg.get("time", "19:00:00")
    rows = []
    for i, v in enumerate(cfg["videos"]):
        day = (start + timedelta(days=i)).strftime("%Y-%m-%d")
        rows.append(build_row(f"{day} {tm}", v))
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(HEADER_GROUPS)
        w.writerow(HEADER_FIELDS)
        for r in rows:
            assert len(r) == 39, f"row has {len(r)} fields"
            w.writerow(r)
    print(f"OK: wrote {len(rows)} video rows -> {sys.argv[2]}")
    for i, v in enumerate(cfg["videos"]):
        day = (start + timedelta(days=i)).strftime("%Y-%m-%d")
        print(f"  {day} {tm} | {v['yt_title']}")


if __name__ == "__main__":
    main()
