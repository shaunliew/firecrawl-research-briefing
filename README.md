# Firecrawl → Hermes → Telegram Research Briefing

A daily research briefing pipeline:

```text
Firecrawl verifies primary sources → Hermes runs it on schedule → Telegram receives the briefing
```

![Sanitized Telegram briefing example showing the final Telegram delivery.](docs/assets/telegram-briefing-example.jpg)

## What each part does

| Part | Responsibility |
|---|---|
| **Firecrawl** | Search for candidates and scrape canonical source pages before a claim is written. |
| **Python workflow** | Summarize extracted evidence, deduplicate recent briefings, merge safe same-day updates, and write an audit record. |
| **Hermes** | Run the workflow on a recurring schedule and deliver the finished briefing. |
| **Telegram** | Receive the readable daily update. |

Search snippets and social posts are leads, never evidence.

![Workflow diagram: Firecrawl source verification, archive deduplication, then Hermes and Telegram delivery.](docs/assets/how-it-works.png)

## How it works

1. Firecrawl Search finds topic-specific candidates.
2. Firecrawl Scrape extracts the canonical source page.
3. The workflow writes only from extracted evidence.
4. It checks the prior 14–30 days and avoids duplicate URLs.
5. It saves `YYYY-MM-DD-research-briefing.md` plus `sources.json`.
6. Hermes sends the completed briefing to Telegram.

The script calls only Firecrawl **Search** and **Scrape**. It does not fall back to generic snippets.

## Quick start

```bash
git clone https://github.com/YOUR_ACCOUNT/firecrawl-research-briefing.git
cd firecrawl-research-briefing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
cp config.example.yaml config.yaml
```

1. Put your `FIRECRAWL_API_KEY` and LLM key in `.env`.
2. Set `topic`, `audience`, and `queries` in `config.yaml`.
3. Validate and run once:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
python scripts/run_briefing.py --config config.yaml
```

The archive folder receives:

```text
YYYY-MM-DD-research-briefing.md
YYYY-MM-DD-sources.json
```

## Hermes + Telegram deployment

**Recommended setup:** keep `delivery.target: file` in `config.yaml`, then let Hermes own the schedule and Telegram delivery. This avoids duplicate messages and keeps the archive as the source of truth.

1. Put this repository and its virtual environment on the Hermes machine.
2. Keep Firecrawl, LLM, and Telegram secrets in the Hermes profile environment or another local secret store.
3. Create a Hermes scheduled job with terminal and file access.
4. Configure the job's Telegram delivery target.
5. Use the public-safe job prompt in [docs/hermes-setup.md](docs/hermes-setup.md).

## Customise

Edit `config.yaml` to change the topic, audience, queries, 14–30 day lookback window, and archive folder. The script can also send directly to Telegram, but use that only when Hermes is not already delivering the briefing.

## Useful files

- [docs/hermes-setup.md](docs/hermes-setup.md) — Hermes job prompt and Telegram delivery pattern.
- [config.example.yaml](config.example.yaml) — configuration reference.
- [examples/sample-briefing.md](examples/sample-briefing.md) — sanitized real briefing example.
- [docs/mcp-setup.md](docs/mcp-setup.md) — use Firecrawl MCP in Claude Code or Codex.
- [AGENTS.md](AGENTS.md) — instructions for coding agents working on this repository.

## Limits

Primary sources can still be incomplete, and LLM summaries require review before publication. If a source cannot be extracted, the workflow skips it rather than substituting a snippet.

## Licence

[MIT](LICENSE)
