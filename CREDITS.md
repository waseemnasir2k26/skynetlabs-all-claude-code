# Credits and third-party attribution

This repository holds 44 skills. 20 were written by SkynetLabs and are released under the [MIT License](LICENSE). The other 24 were written by other people. They are included under their original licences, and each folder carries the upstream licence file, which governs that folder.

Last checked: 2026-12-24.

## Third-party skills (24)

"Modified" compares the copy in this repo with the upstream file history. "Not compared" means the folder was matched to its upstream by name, structure and licence file, but not diffed file by file.

### From [garrytan/gstack](https://github.com/garrytan/gstack): MIT, Copyright (c) 2026 Garry Tan

| Skill | Upstream path | Modified |
|---|---|---|
| [`gstack`](skills/meta-and-tools/gstack/) | repository root | not compared |
| [`browse`](skills/meta-and-tools/browse/) | `browse/` | not compared |
| [`review`](skills/client-delivery-and-planning/review/) | `review/` | no |
| [`ship`](skills/client-delivery-and-planning/ship/) | `ship/` | no |
| [`plan-ceo-review`](skills/client-delivery-and-planning/plan-ceo-review/) | `plan-ceo-review/` | no |
| [`plan-eng-review`](skills/client-delivery-and-planning/plan-eng-review/) | `plan-eng-review/` | yes (about 80% of the text matches upstream) |
| [`qa`](skills/code-quality-and-review/qa/) | `qa/` | no |
| [`retro`](skills/code-quality-and-review/retro/) | `retro/` | no |
| [`setup-browser-cookies`](skills/meta-and-tools/setup-browser-cookies/) | `setup-browser-cookies/` | no |

### From [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman): MIT, Copyright (c) 2026 Julius Brussee

The files here match upstream commits from April 2026, when the whole upstream repository was MIT. Upstream moved to Apache-2.0 on 2026-09-24 (commit `921eab8`). The `LICENSE` in each folder below is the MIT text from upstream commit `af5375d`, the licence that applied to the copied version. Newer upstream versions are under Apache-2.0 and are not included here.

| Skill | Upstream path | Modified |
|---|---|---|
| [`caveman`](skills/token-and-comms/caveman/) | `skills/caveman/` | no |
| [`caveman-commit`](skills/token-and-comms/caveman-commit/) | `skills/caveman-commit/` | no |
| [`caveman-help`](skills/token-and-comms/caveman-help/) | `skills/caveman-help/` | no |
| [`caveman-review`](skills/code-quality-and-review/caveman-review/) | `skills/caveman-review/` | no |
| [`compress`](skills/token-and-comms/compress/) | `skills/compress/` | no (`SKILL.md` identical; other files not compared) |

### From [2389-research/simmer](https://github.com/2389-research/simmer): MIT, Copyright (c) 2026 2389 Research, Inc.

Earlier versions of this file credited these six skills to the gstack project. That was wrong.

| Skill | Upstream path | Modified |
|---|---|---|
| [`simmer`](skills/meta-and-tools/simmer/) | `skills/simmer/` | no |
| [`simmer-setup`](skills/meta-and-tools/simmer-setup/) | `skills/simmer-setup/` | no |
| [`simmer-generator`](skills/meta-and-tools/simmer-generator/) | `skills/simmer-generator/` | no |
| [`simmer-judge`](skills/meta-and-tools/simmer-judge/) | `skills/simmer-judge/` | no |
| [`simmer-judge-board`](skills/meta-and-tools/simmer-judge-board/) | `skills/simmer-judge-board/` | no |
| [`simmer-reflect`](skills/meta-and-tools/simmer-reflect/) | `skills/simmer-reflect/` | no |

### Single skills and bundles

| Skill | Upstream | Licence | Copyright holder | Modified |
|---|---|---|---|---|
| [`humanizer`](skills/seo-content-copy/humanizer/) | [blader/humanizer](https://github.com/blader/humanizer) | MIT | Copyright (c) 2025 Siqi Chen | yes (one `trigger:` line added to the frontmatter) |
| [`n8n-skills`](skills/meta-and-tools/n8n-skills/) | [czlonkowski/n8n-skills](https://github.com/czlonkowski/n8n-skills) | MIT | Copyright (c) 2025 Romuald Członkowski | not compared |
| [`seo-geo`](skills/seo-content-copy/seo-geo/) | [aaron-he-zhu/seo-geo-claude-skills](https://github.com/aaron-he-zhu/seo-geo-claude-skills) | Apache-2.0 | Aaron He Zhu | not compared |
| [`ralph-wiggum-marketer`](skills/content-and-reels/ralph-wiggum-marketer/) | [muratcankoylan/ralph-wiggum-marketer](https://github.com/muratcankoylan/ralph-wiggum-marketer) | MIT (declared) | Muratcan Koylan | not compared |

`ralph-wiggum-marketer`: upstream declares MIT in its plugin manifest but ships no licence file, so the folder carries a `NOTICE` that points to upstream instead of a licence text.

## SkynetLabs skills (20)

`aeo-daily`, `cinematic-reel`, `citation-monitor`, `client-onboard`, `code-audit-fanout`, `comment-bait-reel`, `critic-loop`, `demo-promo`, `deploy`, `easton-reel`, `etsy-empire`, `fanout-ship`, `flagship-build`, `ghl-video-drip`, `jarvis-secure`, `reel-studio`, `skill-builder`, `skynet-site`, `social-stack`, `upwork-proposal`.

How these were checked on 2026-12-24: each folder was scanned for upstream markers (author fields, repository URLs, licence headers), and two or three distinctive sentences from each skill were searched on GitHub code search. The only matches were this repository, other SkynetLabs repositories, and a skill index that lists this repository as its source. No upstream was found for any of the 20.

Limits of that check: GitHub code search covers indexed public repositories only. It does not cover private repositories, gists, blog posts, courses or other sites. Some of these skills also describe a visual style seen in other creators' public videos (`easton-reel`, `reel-studio`, `demo-promo`, `social-stack`); they name that inspiration in the skill text and contain no code or text from those creators as far as the check could tell.

## Corrections

If you are an author listed here and want the credit changed, or want your work removed from this collection, please [open an issue](../../issues).

If you find a skill in the SkynetLabs list that comes from somewhere else, please open an issue with a link to the original.

## How to reuse

When you copy or fork a third-party skill from this repo, keep its `LICENSE` (or `NOTICE`) file and its attribution. The MIT licence at the root of this repository covers only the 20 SkynetLabs skills and the repository scaffolding (README, install scripts, catalog generator, manifests).
