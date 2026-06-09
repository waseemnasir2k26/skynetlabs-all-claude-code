#!/usr/bin/env bash
# Create + push integration branch off base
# Usage: ./create-integration-branch.sh <repo_path> <base_branch> <integration_branch>
set -euo pipefail
REPO="${1:?repo path required}"
BASE="${2:?base branch required}"
INTEG="${3:?integration branch required}"

cd "$REPO"
git checkout "$BASE"
git pull --ff-only origin "$BASE"
git checkout -b "$INTEG"
git push -u origin "$INTEG"
echo "Integration branch ready: $INTEG (← $BASE)"
