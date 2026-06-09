#!/usr/bin/env bash
# Merge next-smallest open PR targeting integration branch.
# Comments rebase nudge on remaining open PRs.
# Usage: ./merge-next.sh <integration_branch>
set -euo pipefail
INTEG="${1:?integration branch required}"

# Find lowest-numbered OPEN, MERGEABLE PR — assumes child issues created in blast-radius order
PR=$(gh pr list --base "$INTEG" --state open --json number,mergeable \
  --jq 'map(select(.mergeable=="MERGEABLE")) | sort_by(.number) | .[0].number')

if [[ -z "$PR" || "$PR" == "null" ]]; then
  echo "No mergeable PR found targeting $INTEG"
  exit 0
fi

echo "Merging PR #$PR..."
gh pr checks "$PR" || { echo "CI not green on #$PR"; exit 1; }
gh pr merge "$PR" --squash --delete-branch

echo "Merged #$PR. Nudging remaining PRs to rebase..."

REMAINING=$(gh pr list --base "$INTEG" --state open --json number --jq '.[].number')
for r in $REMAINING; do
  gh pr comment "$r" --body "🔄 Rebase needed — PR #$PR landed on \`$INTEG\`. Run:
\`\`\`
git fetch origin
git rebase origin/$INTEG
git push --force-with-lease
\`\`\`"
done
echo "Done."
