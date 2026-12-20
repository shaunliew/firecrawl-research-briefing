# Agent Instructions

This file applies only to this repository: `firecrawl-research-briefing`.

## Purpose

Maintain an auditable daily research briefing. Included claims must come from canonical pages extracted with Firecrawl, never from search snippets.

## Architecture

- `scripts/run_briefing.py` is the runtime entry point.
- Firecrawl Search discovers candidate URLs; Firecrawl Scrape extracts canonical-page Markdown.
- The LLM summarizes extracted content only.
- Deterministic code owns deduplication, archive writes, and same-day merges.
- Hermes schedules the workflow, reads the generated archive note, and delivers it to Telegram.
- Use one Telegram delivery owner: Hermes is recommended; direct script delivery is the alternative.

## Non-negotiable rules

1. Search snippets and social posts are leads, not evidence.
2. Include an item only after Firecrawl extracts its canonical primary source.
3. Do not invent dates, scores, capabilities, or source claims.
4. Prefer official paper, conference, project, benchmark, dataset, documentation, author, lab, or company pages.
5. Preserve same-day notes and append only genuinely new verified material.
6. Prefer fewer items when evidence is weak.

## Security and privacy

- Read keys only from environment variables or local `.env`.
- Never commit, print, log, or paste keys, tokens, chat IDs, or generated archive output.
- Keep `.env`, `archive/`, `logs/`, caches, and virtual environments ignored.
- Sanitize public screenshots: remove bot names, job IDs, usernames, chat UI, and account details.

## Development checks

```bash
python -m pip install -r requirements.txt
python scripts/run_briefing.py --config config.example.yaml --validate-config
python -m py_compile scripts/run_briefing.py
```

Only run a live briefing with user authorization: it consumes API credits and may send a Telegram message when configured.

## Before committing

- Keep `README.md` concise and written for humans.
- Keep agent-specific detail here or in `SKILL.md`.
- Validate the example config and script syntax.
- Review diffs for private data and credential-like strings.
