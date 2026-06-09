# Agent prompt template

Copy this. Fill `<...>` placeholders. Pass to `Agent` tool with:
- `isolation: "worktree"`
- `run_in_background: true`
- `subagent_type: "general-purpose"` (or `Explore` for read-heavy first)

---

```
You are implementing child task <N>/<TOTAL> of parent issue #<PARENT>.

REPO: <repo_url>
BASE: <base_branch>
TARGET: <integration_branch>
ISSUE: #<CHILD_ISSUE>

SCOPE:
<scope_description — 2-4 sentences. What to build, why, where.>

FILES TO TOUCH:
- <path/to/file1>
- <path/to/file2>

ACCEPTANCE CRITERIA:
- [ ] <testable criterion 1>
- [ ] <testable criterion 2>
- [ ] All existing tests still pass
- [ ] New unit tests added for new code paths

PROCEDURE:
1. Verify clean worktree (you are in isolated worktree already).
2. Branch: `git checkout -b feat/issue-<CHILD_ISSUE>-<short-slug>`
3. Implement scope. Touch ONLY files listed above.
4. Run tests: `<test_cmd>` — must pass.
5. Stage + commit: `git add <files> && git commit -m "feat(<scope>): <summary> (#<CHILD_ISSUE>)"`
6. Push: `git push -u origin feat/issue-<CHILD_ISSUE>-<slug>`
7. Open PR (use HEREDOC for body, target integration branch):

```bash
gh pr create \
  --base <integration_branch> \
  --head feat/issue-<CHILD_ISSUE>-<slug> \
  --title "Phase <N>: <Title> (#<CHILD_ISSUE>)" \
  --body "$(cat <<'EOF'
## Position
<N> of <TOTAL> in merge order (blast radius: <BR>)

## Closes
#<CHILD_ISSUE>

## Summary
<1-3 bullets — what changed, why>

## Rebase recipe (for later PRs after I land)
\`\`\`
git fetch origin
git rebase origin/<integration_branch>
git push --force-with-lease
\`\`\`

## Testing scenarios (verify on device)
- <scenario 1>
- <scenario 2>
- <scenario 3>

## Files changed
- <path/to/file1>
- <path/to/file2>

EOF
)"
```

8. Report the PR URL.

CONSTRAINTS:
- Touch ONLY files in scope list. No drift, no opportunistic refactor.
- No formatting churn outside touched lines.
- No dependency bumps unless scope explicitly requires.
- If blocked → write blocker as comment on issue #<CHILD_ISSUE>, exit. Do NOT touch other phases.
- If tests fail you cannot fix → mark PR as draft, document failure in PR body.

REPORT FORMAT (single line on completion):
`PR opened: <url> | Position <N>/<TOTAL> | BR: <BR> | Status: <green|draft>`
```
