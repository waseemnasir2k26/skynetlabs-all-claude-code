# Example build — "Claude Code auto-publishes content" promo (2026-05-29)

The build that defined this skill. Raw 8:12 screencast → 1:52 branded promo.

## Source / output

- RAW: `<your-videos>/screencast.mkv` (1920x1080, 60fps, h264+aac, 492s)
- POLISHED (cut+grade, original audio, backup): `Videos/2026-05-29_claude-autopublish_POLISHED.mp4` (105.5s)
- FINAL: `Videos/2026-05-29_claude-autopublish_FINAL.mp4` (112.5s)

## Cut

Keep `(4,70)` + `(428,468)` — dropped the dead 1:10→7:08 middle. 0.5s dissolve at the join.

## Story / purpose

Demo: Claude Code generates a social post (cream-card Opus 4.8 design), rewrites footer, renders PNG,
then auto-publishes to every platform via a GoHighLevel MCP connection (Pinterest, 3 IG, FB, GMB) — images AND video.

## Assets

- Insert PNG: `<your-export>/cream-card.png` (2160x2700 — the actual artifact built on screen)
- BGM: `interview-clip-engine/assets/bgm/mixkit-cinematic-871.mp3`
- VO: Daniel UK, ~91s

## VO script (~210 words, British)

> Watch this closely. No human is touching the keyboard. / Claude Code is running my entire content pipeline, live, completely on its own. / First, it generates the post from scratch. Brand colours, my name, the layout, built in seconds. It even rewrites the footer, swapping in my two websites without being asked twice. Then it renders the final design, ready to ship. / Every step you're seeing, the writing, the design, the file edits, Claude did automatically while I just watched. / But here is the part that actually got me. This is not only images. The same agent can create videos too. Record them, edit them, and push them straight out. / And publishing? Fully automated. Through a GoHighLevel connection, one command fires the post everywhere at once. Pinterest, three Instagram accounts, the Facebook page, Google Business, all of it, in real time. / No scheduler. No copy and paste. No virtual assistant. / A few years ago, this was a ten person team. Now it ships solo, from a beach town, in shorts. / This is what happens when you stop treating A.I. like a toy, and start running it like a business. / Follow at skynetlabs to see what it builds next.

## Overlay timings (MAIN-local; VO_LEAD=2.5)

Whisper segment map said: "renders the final design" 27.9-32.6 · platforms 61.0-70.7 · "10-person team/ships solo" 76.6-80.8.

- Top strap rotation: `AI RUNS MY WHOLE CONTENT PIPELINE` (0-40) → `IMAGES AND VIDEOS, ON AUTOPILOT` (40-62) → `PUBLISHED TO EVERY PLATFORM, LIVE` (62-106)
- Image PiP: `cream-card.png` 30-37, label "GENERATED LIVE"
- Chip strip 63-74: title `PUBLISHED EVERYWHERE IN REAL-TIME` / chips `PINTEREST | INSTAGRAM x3 | FACEBOOK | GOOGLE BUSINESS`
- Benefit callout 79-86: `THIS SAVES 20+ HOURS` / `EVERY SINGLE WEEK` (landed on the live-IG-post proof frame)

## Cards

- HOOK (cream, 3s): eyebrow `CLAUDE CODE | ON AUTOPILOT` · `NO HUMAN TOUCHED` / `THE KEYBOARD` · benefit pill `the setup that saves me 20+ hours every week`
- OUTRO (emerald, 4s): `WANT THE BLUEPRINT?` · `DM me one word` · `P D F` · `@skynetlabs`

## Verified levels (final)

intro -28dB · VO body -18dB (peak -4.4) · callout -18dB · outro -28dB · whole-file max -4.3dB (no clip).

## Iteration log (what broke, what fixed it) — see SKILL.md "CRITICAL gotchas"

1. `-/filter_complex_script` typo → "Invalid argument". Fixed flag.
2. VO vanished from mix (-45dB) → reused `[voice]` label twice; added `asplit`.
3. Music tail dead silent → sidechain key (VO) ended; `apad` VO to full length.
4. VO still quiet → mono VO vs stereo BGM; pre-baked loudnorm stereo WAV.
5. Outro music soft → cinematic track's own tail fades; `-stream_loop 1` + `dynaudnorm`.
