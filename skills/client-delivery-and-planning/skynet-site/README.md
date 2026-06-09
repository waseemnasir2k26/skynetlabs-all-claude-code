# skynet-site — Master Website-Design Skill

End-to-end website-design system for SkynetLabs client work. Distilled from 9 shipped builds.

## Files

- `SKILL.md` — main entry point (manifest + master prompt + 8-phase flow)
- `case-studies.md` — 9 shipped builds w/ stack + outcome table
- `design-tokens.md` — niche → palette + font pair lookup (17 niches)
- `scope-questions.md` — 5-8 scope-unlocking Qs per niche
- `pitch-template.md` — verbatim pitch message structure
- `competitor-research-template.md` — 3 parallel research agent prompts

## Trigger

Say: `build a site for [client]` · `design website for [niche]` · `spec build for client` · `/skynet-site` · or paste a website brief / Upwork JD / Fiverr buyer note.

## Output

```
GITHUB/skynetlabs-<niche>-demo/  ← live repo
docs/
├── RESEARCH.md
├── DESIGN-TOKENS.md
├── CLIENT-PITCH.md
└── CLIENT-MESSAGE.md
```

Plus: deployed Vercel URL + GitHub MIT public repo + pitch message ready to paste.

## 8 Phases

1. Inputs (ask if missing)
2. Research (3 parallel agents)
3. Design token lock (from `design-tokens.md`)
4. Stack pick (4-tier decision tree)
5. Build (8-section funnel, locked order)
6. Premium signatures (4-6 picks, niche-fit)
7. Conversion guardrails (Lighthouse ≥90, sticky CTAs, ≤6-field forms)
8. SEO + compliance (noindex 90 days, schema, footer credit)
9. Ship + pitch (gh repo + Vercel + 5-8 scope Qs)

## Hard rules

1. Build first, pitch second
2. Niche-tune everything — no default palette
3. Real photos (Unsplash CDN niche-tagged minimum)
4. Unique testimonials per niche
5. Footer credit "Built by SkynetLabs ↗"
6. noindex spec demos 90 days
7. No batch SEO publish
8. Phase 2 upsell in every pitch
9. 5-8 scope Qs (not 16)
10. First-person if solo founder, "we" if team
