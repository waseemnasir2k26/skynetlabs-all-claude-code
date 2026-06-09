# Cream Feature Card | Photo + Why-It-Matters

SkynetLabs cream/emerald brand card (matches example.com / your-personal-site.com). Fraunces serif headline, gold kicker, faint emerald grid texture, framed photo with caption gradient, 4 icon feature blocks, dark "Why it matters" importance strip, brand + URL footer. Exports **1080×1350** (→ 2160×2700 PNG at scale 2).

First shipped: Opus 4.8 launch post, 2026-05-29 (posted to IG×3 + FB page + Pinterest + GMB).

## Brand tokens (in `.card` CSS vars)

| Token       | Hex       | Use                                   |
| ----------- | --------- | ------------------------------------- |
| `--cream`   | `#f6f1e6` | background                            |
| `--ink`     | `#15302a` | text + importance strip               |
| `--emerald` | `#0d5c45` | accent, headline `<em>`, icons, badge |
| `--gold`    | `#b08338` | kicker, URL                           |

## Files

| File         | Purpose                                                                                                                          |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| `index.html` | Template. Edit the `DATA` array (top of `<script>`) — or `data.json` if served over http. Renders each card + a download button. |
| `data.json`  | Same schema as `DATA`, for http:// / pipeline use.                                                                               |
| `render.js`  | **Reliable** headless PNG exporter (puppeteer-core + Chrome). Works on file://.                                                  |
| `_photos/`   | Drop hero photos here. Reference per card via `"photo": "_photos/x.jpg"`.                                                        |

## Card schema

| Field                      | Notes                                                                     |
| -------------------------- | ------------------------------------------------------------------------- |
| `slug`                     | Output PNG filename + element id. kebab-case.                             |
| `brandLight` / `brandBold` | Footer/header brand, e.g. `Skynet` + `Labs`.                              |
| `badge`                    | Top-right pill. Uppercase tracked.                                        |
| `kick`                     | Gold kicker above headline.                                               |
| `headline`                 | Big serif. Wrap the accent word in `<em>…</em>` (renders emerald italic). |
| `lead`                     | Serif subhead. `<strong>` → emerald bold.                                 |
| `photo`                    | Path to hero image. 1:1 crop area (430×430).                              |
| `photoCap`                 | Caption over photo's bottom gradient.                                     |
| `features[]`               | 4 ideal. Each `{ ico, title, sub }`. `ico` = single glyph/emoji.          |
| `impLabel`                 | Strip label, e.g. "Why it matters".                                       |
| `importance`               | The payoff line. `<b>…</b>` → mint highlight.                             |
| `name` / `handle`          | Footer identity. Handle MUST be `@skynetlabs`.                            |
| `urls`                     | Footer URLs (use `&nbsp;` for spacing).                                   |

## Workflow

```bash
# 1. Fork
cp -r ~/.claude/skills/social-stack/templates/cream-feature  ./my-card
cd my-card

# 2. Add photo
cp /path/to/hero.jpg _photos/

# 3. Edit copy — open index.html, edit DATA array (or data.json)

# 4. Export PNG (reliable, headless)
node render.js            # -> ./out/<slug>.png  (2160x2700)
```

Override Chrome path: `CHROME_PATH="C:/.../chrome.exe" node render.js`

## Notes

- Multiple cards: add more objects to `DATA` / `data.json`. `render.js` exports all.
- No fake claims; publish client savings not fees (house rules).
- For carousels use `carousel-cream-rust`; this is a single hero/announcement card.
