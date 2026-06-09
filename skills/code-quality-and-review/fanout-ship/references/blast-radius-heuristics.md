# Blast radius heuristics

Use to sort children ASCENDING for merge order. Smallest first = least rebase pain.

## Pick ONE method (or take the MAX of all)

### Method 1: method/function count
- Count public methods/functions added or changed
- 1-2 = tiny | 3-5 = small | 6-10 = medium | 11+ = large

### Method 2: LOC delta (estimate)
- ≤50 = tiny | 51-150 = small | 151-300 = medium | 301-500 = large | >500 = TOO BIG (split)

### Method 3: Cyclomatic complexity (1-10 vibes)
- 1-2 = pure CRUD, no branching
- 3-4 = some conditionals, one external service
- 5-6 = multiple services, retry logic, error paths
- 7-8 = state machine, transactions, rollback
- 9-10 = distributed coordination, concurrency

### Method 4: Test surface
- Tests added: ≤3 = tiny | 4-8 = small | 9-15 = medium | 16+ = large

## When in doubt

Take MAX across methods. Conservative is right — overestimate radius for safer order.

## Ties

Sort tied children by:
1. Fewest external dependencies first (less likely to break CI)
2. Fewest reviewer eyeballs needed first
3. Lowest risk of merge conflict with shared types

## Why ascending order matters

If 12 PRs target one integration branch:
- Merge biggest first → next 11 PRs need huge rebase
- Merge smallest first → tiny rebase footprint, conflicts touch fewer lines

Cumulative rebase cost ≈ sum of (PRs_remaining × LOC_just_merged).
Smallest-first minimizes this sum.

## Example sort

| BR | Title | Why this order |
|----|-------|----------------|
| 1 | UpdateConfig flag | trivial; lands instantly |
| 3 | HMAC middleware | small + standalone |
| 4 | PostsController | medium, common base |
| 5 | ThemeUploader | medium, depends on auth landing first |
| 7 | PluginInstaller | medium, depends on theme infra |
| 9 | UserProfileRepo | larger surface |
| 22 | SubscribedCategories | biggest, most rebases survived |
