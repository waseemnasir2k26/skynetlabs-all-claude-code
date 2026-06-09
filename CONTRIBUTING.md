# Contributing

Thanks for wanting to make this collection better. New skills, bug fixes, and doc improvements are all welcome.

## Add a new skill

1. Create a folder under the right category: `skills/<category>/<skill-name>/`.
   Categories: `content-and-reels`, `seo-content-copy`, `client-delivery-and-planning`, `code-quality-and-review`, `token-and-comms`, `meta-and-tools`, `ecommerce`. (Propose a new one in your PR if none fit.)
2. Add a `SKILL.md` with valid frontmatter:

   ```yaml
   ---
   name: your-skill-name # kebab-case, matches the folder, 1–64 chars
   description: One or two sentences. Say WHAT it does and WHEN to use it —
     this is the signal Claude uses to auto-load the skill.
   ---
   # Instructions for the model go here. Keep it concise and actionable.
   ```

3. Put any supporting files in `scripts/`, `references/`, or `templates/` inside the skill folder, and reference them from `SKILL.md`.
4. Regenerate the catalog: `python scripts/gen_catalog.py` and commit the updated `CATALOG.md` (and the README table if you sync it).
5. Open a PR. Use the [new-skill issue template](.github/ISSUE_TEMPLATE/new-skill.md) if you want to propose first.

## Hard rules (so the repo stays safe to share publicly)

- **No secrets.** No API keys, tokens, passwords, `.env` values, or connected-account IDs. Use placeholders (`<API_KEY>`, `you@example.com`, `<ACCOUNT_ID>`).
- **No personal or client data.** No real names, phone numbers, emails, private file paths, or named client engagements. Genericize to neutral descriptors ("a SaaS client", "your-site.com", "~/your-images").
- **No platform-locked binaries or `node_modules/`.** They're gitignored — ship source, not build artifacts.
- **Attribute third-party work.** If you include someone else's skill, keep its `LICENSE` and add a row to [CREDITS.md](CREDITS.md).

## Style

- Keep `SKILL.md` tight — it stays in context once loaded. Lead with the trigger, then the procedure.
- Prefer real, runnable commands and concrete examples over prose.
- Match the voice of the surrounding skills.

## Reporting issues

Found a bug, a broken link, or leftover private data? [Open an issue](../../issues). Privacy reports are triaged first.
