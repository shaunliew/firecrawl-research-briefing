# Firecrawl Research Briefing

A small daily research briefing that checks every included item against its primary source with Firecrawl, not search snippets.

![Sanitized Telegram briefing example showing evidence-backed items, canonical source links, and concrete implications.](docs/assets/telegram-briefing-example.jpg)

## What it does

1. Finds candidates with **Firecrawl Search**.
2. Reads the official page with **Firecrawl Scrape**.
3. Writes only from extracted evidence, then avoids repeats from the last 14–30 days.
4. Saves a Markdown briefing and a `sources.json` audit record.
5. Optionally sends the finished briefing to Telegram.

![Workflow diagram: Search candidates, scrape official pages, verify claims, deduplicate archive, then write and optionally deliver the briefing.](docs/assets/how-it-works.png)

The pipeline uses only Firecrawl Search and Scrape. It does not treat search snippets or social posts as evidence.

## Used with Hermes, portable anywhere

This workflow was first deployed as a scheduled **Hermes Agent** research briefing: Hermes triggered the run and delivered the update to Telegram. The repository itself is plain Python, so it also works with ordinary cron, a CI scheduler, or another agent runner.

For Hermes, run the script from this repository in a scheduled job, keep credentials in the profile environment, and do not put keys or chat IDs in the job prompt.

## Run it

```bash
git clone https://github.com/YOUR_ACCOUNT/firecrawl-research-briefing.git
cd firecrawl-research-briefing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
cp config.example.yaml config.yaml
```

Then:

1. Add your Firecrawl and OpenAI-compatible LLM keys to `.env`.
2. Edit `topic`, `audience`, and `queries` in `config.yaml`.
3. Validate, then run:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
python scripts/run_briefing.py --config config.yaml
```

Your files appear in the configured archive folder:

```text
YYYY-MM-DD-research-briefing.md
YYYY-MM-DD-sources.json
```

## Customise

Use `config.yaml` to change:

- topic and audience;
- focused search queries;
- 14–30 day lookback window;
- archive folder;
- delivery: `file` by default, or optional Telegram.

For scheduling, run the command above with your preferred scheduler. Keep `.env`, archive output, logs, and caches out of Git.

## Useful files

- [config.example.yaml](config.example.yaml) — configuration reference.
- [examples/sample-briefing.md](examples/sample-briefing.md) — sanitized real briefing example.
- [docs/mcp-setup.md](docs/mcp-setup.md) — Firecrawl MCP setup for Claude Code and Codex.
- [AGENTS.md](AGENTS.md) — instructions for coding agents working on this repository.

## Limits

Primary sources can still be incomplete, and LLM summaries still need review before publication. Some sites block extraction; the workflow skips them instead of falling back to snippets.

## Licence

[MIT](LICENSE)
