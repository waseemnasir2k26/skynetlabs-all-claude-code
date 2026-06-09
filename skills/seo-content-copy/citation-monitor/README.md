# citation-monitor

Track brand mention citations across 4 LLMs. Local-first. Powers citelift.app.

## Quick start

```bash
# 1. Install Python deps
cd ~/.claude/skills/citation-monitor
python -m venv .venv
source .venv/bin/activate    # macOS/Linux
# .venv\Scripts\activate      # Windows
pip install -r requirements.txt

# 2. Configure API keys
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY + OPENAI_API_KEY

# 3. Configure tracked brands
cp tracked-brands.example.json tracked-brands.json
# edit to add your brands + keywords + niche

# 4. Initialize sqlite
python scripts/init_db.py

# 5. First run
python scripts/run_daily.py

# 6. Weekly report
python scripts/weekly_report.py
```

## Schedule daily (cron)

macOS/Linux:

```cron
# Daily 9am local
0 9 * * * cd /path/to/citation-monitor && /path/to/.venv/bin/python scripts/run_daily.py >> data/run.log 2>&1
```

Windows (Task Scheduler) — run `scripts/run_daily.py` daily at 09:00 with the venv
Python interpreter, working dir set to the skill folder.

## Schedule weekly report

```cron
# Mondays 9am
0 9 * * 1 cd /path/to/citation-monitor && /path/to/.venv/bin/python scripts/weekly_report.py
```

## Engines

| Engine     | v0.1.0 status         | Env var               |
|------------|-----------------------|-----------------------|
| Claude     | full (haiku-4-5)      | `ANTHROPIC_API_KEY`   |
| OpenAI     | full (gpt-4o-mini)    | `OPENAI_API_KEY`      |
| Perplexity | stub (NotImplemented) | `PERPLEXITY_API_KEY`  |
| Gemini     | stub (NotImplemented) | `GEMINI_API_KEY`      |

Perplexity + Gemini land in v0.2.

## Cost

~$0.01-0.03 per daily run for 3 brands x 2 engines x 4 prompt templates.
Anthropic prompt caching enabled on system prompt (5-min ephemeral).

## Schema

See `SKILL.md` § Schema. Single `citations` table.

## Output

- `data/citations.db` — sqlite store
- `reports/<yyyy-ww>.md` — weekly markdown summary with WoW deltas
- `data/run.log` — cron stdout/stderr

## Upgrade path

v0.2: Perplexity + Gemini full implementations.
v0.3: Supabase Postgres + n8n cron.
v1.0: citelift.app multi-tenant SaaS dashboard.
