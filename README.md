# Firecrawl + Hermes Research Briefing

A scheduled research briefing setup: **Firecrawl verifies sources** and **Hermes runs the recurring job and delivers the result**.

![Sanitized Telegram briefing example showing evidence-backed items, canonical source links, and concrete implications.](docs/assets/telegram-briefing-example.jpg)

## What each part does

- **Firecrawl** finds candidates and extracts canonical source pages. Search snippets and social posts are leads, not evidence.
- **Hermes** is the automation layer: it schedules the briefing, gives the job tools, and can deliver the final result to Telegram.
- **This repository** is the portable Python workflow: extraction, evidence-based writing, URL deduplication, same-day merging, and archive output.

![Workflow diagram: Firecrawl Search and Scrape feed verified claims, archive deduplication, then briefing delivery.](docs/assets/how-it-works.png)

## The workflow

```text
Firecrawl Search → Firecrawl Scrape → verify source claim
→ deduplicate the last 14–30 days → write briefing + sources.json
→ Hermes delivers it to Telegram
```

The code only calls **Firecrawl Search** and **Firecrawl Scrape**. It does not use generic snippets as a fallback.

## Quick start: run once

```bash
git clone https://github.com/YOUR_ACCOUNT/firecrawl-research-briefing.git
cd firecrawl-research-briefing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
cp config.example.yaml config.yaml
```

1. Add your `FIRECRAWL_API_KEY` and LLM key to `.env`.
2. Edit `topic`, `audience`, and `queries` in `config.yaml`.
3. Validate and run:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
python scripts/run_briefing.py --config config.yaml
```

Output is written to the configured archive folder:

```text
YYYY-MM-DD-research-briefing.md
YYYY-MM-DD-sources.json
```

## Run it with Hermes

This is how the workflow was originally used: Hermes runs it on a schedule and sends the briefing to Telegram.

1. Keep Firecrawl, LLM, and Telegram credentials in the Hermes profile environment or another local secret store.
2. Give the scheduled job access to the repository, terminal, and the destination chat.
3. Schedule the command below from the repository directory:

```bash
python scripts/run_briefing.py --config config.yaml
```

See [docs/hermes-setup.md](docs/hermes-setup.md) for the minimal Hermes setup pattern. The repository remains usable with ordinary cron or another agent runner too.

## Customise

Change `config.yaml` to set:

- research topic and audience;
- focused search queries;
- a 14–30 day lookback window;
- archive folder;
- file-only output or optional Telegram delivery.

## Useful files

- [config.example.yaml](config.example.yaml) — configuration reference.
- [docs/hermes-setup.md](docs/hermes-setup.md) — run this workflow as a Hermes scheduled job.
- [docs/mcp-setup.md](docs/mcp-setup.md) — connect Firecrawl MCP to Claude Code or Codex.
- [examples/sample-briefing.md](examples/sample-briefing.md) — sanitized real briefing example.
- [AGENTS.md](AGENTS.md) — instructions for coding agents working on this repository.

## Limits

Primary sources can still be incomplete, and LLM summaries need review before publication. Some sites block extraction; the workflow skips them instead of substituting snippets.

## Licence

[MIT](LICENSE)
