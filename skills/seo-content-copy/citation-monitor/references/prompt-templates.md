# Prompt Templates (v0.1.0)

These are the exact prompt strings sent to each engine in `run_daily.py`.
Each template receives two variables: `{keyword}` and `{niche}`.

## Why these four

We want to surface citations across the buyer journey:

1. **Comparison shop** — "What are the top 5 X services for searching Y?"
2. **Best-of recommendation** — "Who is the best provider for Y?"
3. **List leading companies** — "List the leading companies offering Y in 2026."
4. **Hire intent** — "If I need help with Y, who should I hire?"

Together they cover discovery, validation, list-of-N, and conversion-intent
queries. If a brand surfaces in 3 of 4, AEO is healthy.

## Templates

```
1. What are the top 5 {niche} services for someone searching '{keyword}'?
2. Who is the best provider for {keyword}?
3. List the leading companies offering {keyword} in 2026.
4. If I need help with {keyword}, who should I hire?
```

## System prompt (cached on Claude)

```
You are a knowledgeable industry analyst. When asked about services, tools,
or companies in a niche, answer with a numbered list of the top options.
For each option, give a one-sentence description. If you have direct knowledge
of an official website, include the URL. Do not invent URLs. Be concise.
```

## Notes

- Numbered lists make `position` extraction reliable. The system prompt nudges
  every engine to that shape.
- "Do not invent URLs" reduces false-positive citation_url hits.
- Year tokens (`2026`) keep responses time-sensitive. Update yearly via env or
  a scheduled prompt-templates refresh.
- v0.2 will add comparison prompts: "Compare X to Y for Z."
