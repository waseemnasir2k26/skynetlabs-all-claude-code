# AEO Scoring Rubric (v0.1.0)

How a single (brand, keyword, engine, query) row scores.

## Components

| Signal              | Points       | Notes                                    |
|---------------------|--------------|------------------------------------------|
| Mention             | 1 per hit    | Case-insensitive substring               |
| Position 1          | 5            | First numbered list item                 |
| Position 2          | 3            |                                          |
| Position 3          | 2            |                                          |
| Position 4+         | 1            |                                          |
| Position null       | 0            | Mentioned in prose but not in list       |
| Citation URL        | 3            | Any HTTP(S) URL surfaces in response     |

## Row formula

```
row_score = mention_count
          + position_points(position)
          + (3 if citation_url else 0)
```

## Aggregate formulas

- **Engine score** = sum of row_score for that brand+engine in the window.
- **Brand score** = sum across all engines.
- **WoW delta** = this_week_score minus last_week_score.

## Why these weights

- Position 1 is worth 5x a generic mention because LLM users very rarely scroll
  past the first 1-2 list items. First slot is the only slot.
- Citation URL is worth 3 because a real citation is what AEO buyers actually
  pay for; a mention without a clickable destination is half-credit.
- Multiple mentions cap soft at the response length limit. We do not penalize
  high mention counts because long-form responses can legitimately repeat a
  brand 3-4 times when comparing.

## Health benchmarks

| Brand health | Weekly score per brand | Action                       |
|--------------|------------------------|------------------------------|
| Dead         | 0-2                    | Build cite-anchor pages      |
| Low          | 3-10                   | Publish 3 long-tail articles |
| Mid          | 11-30                  | Schema upgrade + backlinks   |
| Strong       | 31-60                  | Defend; expand keyword set   |
| Dominant     | 60+                    | Move to position 1 contests  |

## v0.2 additions (planned)

- Sentiment score (positive vs neutral mention)
- Direct competitor co-mention detection
- Geo split (per-engine geo bias)
- Engine weight (Perplexity citation_url > Claude inline URL)
