# Decomposition checklist

Read BEFORE fanout. Bad decomposition = merge conflict storm.

## The disjoint-files rule

Each child task MUST touch a set of files that does not intersect with any sibling's set.

Test:
```
file_set(child_i) ∩ file_set(child_j) == ∅  for all i ≠ j
```

If two children must edit the same file → either:
- Merge them into one child, OR
- Sequence them (one ships first, second rebases)

## Shared-resource red flags

| Resource | Risk | Mitigation |
|---|---|---|
| DB migrations | Schema collision | One migration child ships FIRST, others depend |
| Shared config (`*.config.js`, `package.json`) | Auto-merge clobber | Solo edit before fanout, or freeze |
| Lockfile (`package-lock.json`, `yarn.lock`) | Always conflicts | Regenerate at integration merge time |
| Type definitions touched by all | Cascade conflicts | Extract to its own child, ship first |
| Routing table / DI container | Centralized registration | Fan out implementations; integration child wires up |
| i18n / translation files | Multiple keys per file | Avoid fanout, batch in single PR |

## Acceptance criteria test

Each child must be:
- [ ] **Testable in isolation** — child's tests pass without other children landing
- [ ] **Reverts cleanly** — single revert PR removes child without breaking siblings
- [ ] **CI green standalone** — full suite passes on child's branch alone
- [ ] **Documented in PR** — testing scenarios cover the slice

If a child fails any → re-decompose.

## Blast radius estimate

Use the LARGER of:
- Method count touched
- Lines of code added/changed (estimate)
- Cyclomatic complexity (1-10 vibes scale)

Sort children ASCENDING by blast radius. Smallest ships first.

Why: small PRs land faster + force fewer rebases on remaining queue.

## Sizing target

- Child PR: 50-300 LOC ideal. >500 = consider splitting further.
- Total children: 4-20. >20 = batch into waves.
- Wall-clock per child: 10-60 min. >60 = scope too big.

## Anti-patterns

- ❌ "Children share a util file but only add new functions" → still risks formatter conflicts
- ❌ "We'll resolve conflicts at merge time" → that's the cost you came to avoid
- ❌ "One child does scaffolding, others fill in" → sequence, don't fanout
- ❌ "Big-bang refactor across all files" → not a fanout candidate, do solo
