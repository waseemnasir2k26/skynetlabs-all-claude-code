# gstack Binary Inventory

This file documents the compiled artifacts that ship with the gstack skill, where they live, what they do, and what's required to (re)build them. Source of truth for the binary layout — keep in sync with `SKILL.md` § "Binary paths".

## Versions

| File | Value |
|------|-------|
| `VERSION` (skill semver) | `0.3.2` |
| `browse/dist/.version` (binary stamp) | `1.0.0+manual-2026-04-30` |
| `SKILL.md` frontmatter | `1.1.0` |

The `.version` file under `browse/dist/` is read by the compiled `find-browse` helper to detect "update available" against a remote ref. Do not edit by hand unless you also rebuild — mismatches between binary stamp and remote will trigger spurious update prompts.

Format: `<semver>+<build-meta>`. `manual-2026-04-30` marks a hand-installed build where no git hash was available (the active skill folder is not a git working tree — see Prerequisites below).

## Compiled artifacts

Run `ls -lh ~/.claude/skills/gstack/browse/dist/` to verify:

| Path | Size | Purpose |
|------|------|---------|
| `browse/bin/find-browse` | 748 B | POSIX bash shim. Cross-platform entry point. Delegates to compiled `find-browse` in `dist/`, falls back to a basic discovery search. **This is the only path other skills should reference.** |
| `browse/dist/find-browse.exe` (Windows) / `browse/dist/find-browse` (macOS/Linux) | ~110 MB | Compiled Bun single-file executable. Adds version checking and emits `META:UPDATE_AVAILABLE` JSON when the local stamp lags behind upstream. Prints the resolved path of `browse` on stdout. |
| `browse/dist/browse.exe` (Windows) / `browse/dist/browse` (macOS/Linux) | ~110 MB | The actual headless-Chromium CLI (Playwright + custom server). All `$B <command>` calls land here. |
| `browse/dist/.version` | 24 B | Plain-text version stamp consumed by the compiled `find-browse`. |

Sizes shown reflect this Windows install (`110M` reported by `ls -lh`, ~114.7 MB on disk). macOS/Linux builds are similar size — Bun's single-file executable bundles the V8 runtime.

## Binary resolution flow

```
caller (skill)
   ↓
browse/bin/find-browse       (~748 B bash shim, cross-platform)
   ├─ if dist/find-browse[.exe] exists → exec it
   │     └─ compiled helper: prints path to dist/browse[.exe], may emit META:
   └─ else → fallback discovery: scan $ROOT/.claude/skills/gstack/... and $HOME/...
```

Callers should always do:

```bash
B=$(~/.claude/skills/gstack/browse/bin/find-browse 2>/dev/null | head -1)
```

…and never hardcode `dist/browse` or `dist/browse.exe` directly. Platform suffix selection happens inside the shim/compiled helper, not in caller code.

## Prerequisites

To rebuild `dist/` from source:

| Tool | Purpose | Install |
|------|---------|---------|
| **Bun** | Compiles `browse/src/**` to a single executable via `bun build --compile` | `curl -fsSL https://bun.sh/install \| bash` (POSIX) or `powershell -c "irm bun.sh/install.ps1\|iex"` (Windows) |
| **Playwright Chromium** | Runtime browser binaries (downloaded once, ~220 MB on disk under `~/.cache/ms-playwright/` or `%LOCALAPPDATA%\ms-playwright\`) | Auto-installed by `./setup` script; manual: `bunx playwright install chromium` |
| **POSIX bash** | Runs the `bin/find-browse` shim | Built-in on macOS/Linux; Git-Bash / WSL / MSYS on Windows |

Build command (run from skill root):

```bash
cd ~/.claude/skills/gstack && ./setup
# or, manually:
bun install && bun run build
```

The active skill folder at `~/.claude/skills/gstack/` is **not** a git working tree on this install — it was placed manually rather than cloned. For a hash-stamped build, clone the upstream repo elsewhere, build there, and copy `browse/dist/*` into the skill folder; or convert this folder into a clone and rebuild.

## Disk footprint

| Bucket | Size | Notes |
|--------|------|-------|
| `browse/dist/` (compiled binaries) | ~219 MB | 2 × 110 MB single-file executables. Both `find-browse` and `browse` ship the full Bun + V8 runtime. |
| `~/.cache/ms-playwright/` (Chromium runtime) | ~220 MB | One-time download, shared across all Playwright projects on the machine. Not part of the skill repo. |
| `node_modules/` | varies | Build-time only. Safe to delete after `./setup` runs if disk is tight. |

Total **runtime** footprint after setup: ~440 MB (binaries + Chromium). Build-time peak adds ~150 MB of `node_modules`.
