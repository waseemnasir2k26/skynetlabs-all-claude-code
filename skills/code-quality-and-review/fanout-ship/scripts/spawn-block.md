# Spawn block (Claude assistant copies + fills + emits in ONE message)

For each task in `tasks.json`, emit ONE `Agent` tool call. ALL calls in single
assistant message = true parallel.

Claude — when running fanout-ship, generate this code-shape (pseudocode for clarity):

```
for task in tasks.json:
  Agent(
    description = f"Phase {N} #{task.child_issue}",
    subagent_type = "general-purpose",
    isolation = "worktree",
    run_in_background = True,
    prompt = <fill agent-prompt.md template with task fields>
  )
```

In actual execution: emit one `<Agent>` tool-use block per task, all inside the
SAME assistant turn. Do NOT separate across turns.

## Per-task variable substitution

Pull from `tasks.json[i]`:

| Template var | Source |
|---|---|
| `<N>` | i + 1 (1-indexed position) |
| `<TOTAL>` | `tasks | length` |
| `<PARENT>` | `parent_issue` |
| `<CHILD_ISSUE>` | `tasks[i].child_issue` |
| `<repo_url>` | `https://github.com/{repo}` |
| `<base_branch>` | `base_branch` |
| `<integration_branch>` | `integration_branch` |
| `<scope_description>` | `tasks[i].scope` |
| `<file_list>` | `tasks[i].files` joined |
| `<acceptance_criteria>` | `tasks[i].acceptance` joined |
| `<test_cmd>` | top-level `test_cmd` |
| `<slug>` | `tasks[i].slug` |
| `<BR>` | `tasks[i].blast_radius` |
| `<test scenarios>` | `tasks[i].test_scenarios` |

## Idempotency

If a child issue's PR already exists (same `head` branch on remote) → skip
spawning that agent. Use:
```bash
gh pr list --head "feat/issue-${CHILD}-${slug}" --json number --jq '.[0].number'
```

## After spawn

Background agents run independently. User gets PushNotification on each
completion. Claude main thread is free to continue other work.

Claude reports:
- "Spawned N agents in parallel. Notify on each PR open."
- Optional: schedule `/loop` to call `status-table.sh` every 5min.
