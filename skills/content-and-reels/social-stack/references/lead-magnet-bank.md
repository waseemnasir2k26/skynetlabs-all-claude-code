# Lead Magnet Bank — Variants Per Keyword

DM keyword fires → ManyChat sends a magnet. **Don't send the same magnet to everyone.** Test variants. Track conversion.

## Active keywords + magnets

| Keyword    | Magnet                         | Format                   | Conversion goal           |
| ---------- | ------------------------------ | ------------------------ | ------------------------- |
| `JARVIS`   | The 1-Man Agency Stack         | PDF (12 pages)           | Email signup → newsletter |
| `GITHUB`   | GitHub Setup for Solo Founders | PDF (8 pages)            | Email signup → calendly   |
| `CITELIFT` | AEO Audit Early Access         | Loom (4 min) + form      | Waitlist signup           |
| `N8N`      | n8n Setup Script + Diagrams    | ZIP (script + 3 PDFs)    | Email + Discord invite    |
| `STACK`    | Live Tools Spreadsheet         | Google Sheet (read-only) | Email signup              |

## Variant strategy

Each keyword can serve **2-3 magnet variants** for A/B testing:

```
JARVIS-A: PDF (visual heavy, design-led)
JARVIS-B: Notion doc (interactive, link-rich)
JARVIS-C: 5-min Loom video walkthrough
```

ManyChat splits 33/33/33 → track which converts to email at highest rate after 100 hits.

## Magnet format ranking (from shipped data)

| Format               | Open rate           | Email-conversion | Effort               |
| -------------------- | ------------------- | ---------------- | -------------------- |
| PDF (10-15 pages)    | High (90%+)         | Medium (30-40%)  | High (design + copy) |
| Loom video (3-5 min) | Medium (60-70%)     | High (50-60%)    | Low (talk through)   |
| Notion doc           | High (80%)          | Low (15-20%)     | Low (link share)     |
| Google Sheet         | Medium (50%)        | Medium (30%)     | Low (template)       |
| ZIP (code + docs)    | High for devs (95%) | Very High (70%)  | Medium (package)     |

Loom + ZIP = highest conversion. PDF is "feels premium" but lower email yield.

## Reserved keywords (DO NOT collide)

These are taken — don't use for new flows:

- `JARVIS` — agency stack
- `GITHUB` — github setup
- `CITELIFT` — AEO tool
- `N8N` — n8n setup
- `STACK` — tools sheet
- `<NDA-CLIENT>` — DO NOT USE on FB/IG/Pin (under NDA)
- `<WEDDING-CLIENT>` — wedding client trigger word

## Adding a new keyword

1. Check this list for collision
2. Pick magnet format(s) — recommend 2 variants for A/B
3. Submit ManyChat WA template (24-72h Meta soak)
4. Wire IG / FB / WA flows in ManyChat
5. Set GHL tag on trigger
6. Update this table
7. Update `references/manychat-keyword-flow.md`

## Conversion-tracking template

Per keyword, log monthly:

```
KEYWORD: JARVIS
Month: 2026-05
Hits (DMs received): 47
WA delivered: 47 (100%)
Email captured: 22 (47%)
Booked call: 5 (11%)
Closed: 1 ($1500)

Best variant: JARVIS-B (Notion doc) — 58% email conv vs PDF 38%
Action: kill JARVIS-A (PDF), promote B to default, build C (Loom)
```

## Future magnet ideas (parking lot)

- "AI agency pricing calculator" (interactive Google Sheet)
- "AEO score teardown" (free Loom of CiteLift on user's site)
- "n8n flow library" (50+ JSON workflows, GitHub repo)
- "1-week social pack" (10 ready-to-paste posts, Notion doc)
- "Client onboarding kit" (Doc + scripts, ZIP)

Build when audience hits 5K LI followers + need higher-quality leads.
