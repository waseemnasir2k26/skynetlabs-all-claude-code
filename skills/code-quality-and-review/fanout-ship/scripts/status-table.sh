#!/usr/bin/env bash
# Show fanout PR status as markdown table
# Usage: ./status-table.sh <integration_branch>
set -euo pipefail
INTEG="${1:?integration branch required}"

echo "| #  | PR | Title | Status | Mergeable | CI |"
echo "|----|----|-------|--------|-----------|----|"

gh pr list --base "$INTEG" --state all --limit 50 \
  --json number,title,state,mergeable,statusCheckRollup,headRefName \
  --jq '.[] | "\(.number)\t\(.title)\t\(.state)\t\(.mergeable)\t\(.statusCheckRollup | map(.conclusion) | unique | join(","))"' \
| awk -F'\t' 'BEGIN{i=1} {printf "| %d | #%s | %s | %s | %s | %s |\n", i++, $1, $2, $3, $4, $5}'
