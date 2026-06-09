#!/usr/bin/env bash
# fanout-ship preflight — verify gh auth, clean tree, base branch reachable
# Usage: ./preflight.sh <repo_path> <base_branch>
set -euo pipefail

REPO="${1:?repo path required}"
BASE="${2:?base branch required}"

cd "$REPO"

echo "== fanout-ship preflight =="

# 1. gh auth
if ! gh auth status >/dev/null 2>&1; then
  echo "FAIL: gh CLI not authenticated. Run: gh auth login"
  exit 1
fi
echo "  ok   gh auth"

# 2. clean tree
if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: working tree dirty. Commit or stash first."
  git status --short
  exit 1
fi
echo "  ok   clean tree"

# 3. base branch exists locally + remote
git fetch origin "$BASE" --quiet
if ! git rev-parse --verify "origin/$BASE" >/dev/null 2>&1; then
  echo "FAIL: origin/$BASE not found"
  exit 1
fi
echo "  ok   base branch origin/$BASE"

# 4. on base branch + up to date
git checkout "$BASE" --quiet
git pull --ff-only origin "$BASE" --quiet
echo "  ok   on $BASE, up-to-date"

# 5. gh worktree feature available
if ! git worktree --help >/dev/null 2>&1; then
  echo "FAIL: git worktree unavailable (need git ≥2.5)"
  exit 1
fi
echo "  ok   git worktree"

echo "== preflight green =="
