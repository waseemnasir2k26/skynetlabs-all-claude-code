#!/usr/bin/env bash
# Bulk gh issue create from tasks.json
# Usage: ./create-child-issues.sh <repo_path> <tasks.json>
# Writes child_issue numbers back into tasks.json (in place).
set -euo pipefail
REPO="${1:?repo path required}"
TASKS="${2:?tasks.json path required}"
cd "$REPO"

PARENT=$(jq -r '.parent_issue' "$TASKS")
COUNT=$(jq '.tasks | length' "$TASKS")

for i in $(seq 0 $((COUNT-1))); do
  TITLE=$(jq -r ".tasks[$i].title" "$TASKS")
  SCOPE=$(jq -r ".tasks[$i].scope" "$TASKS")
  ACCEPT=$(jq -r ".tasks[$i].acceptance | map(\"- [ ] \" + .) | join(\"\n\")" "$TASKS")

  BODY=$(cat <<EOF
Parent: #$PARENT

## Scope
$SCOPE

## Acceptance
$ACCEPT
EOF
)

  ISSUE_URL=$(gh issue create --title "$TITLE" --body "$BODY" --label "fanout")
  ISSUE_NUM=$(echo "$ISSUE_URL" | grep -oE '[0-9]+$')
  echo "  created #$ISSUE_NUM — $TITLE"

  # write back
  jq ".tasks[$i].child_issue = $ISSUE_NUM" "$TASKS" > "$TASKS.tmp" && mv "$TASKS.tmp" "$TASKS"
done

echo "All child issues created. tasks.json updated."
