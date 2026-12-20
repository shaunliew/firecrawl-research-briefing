# Firecrawl Research Briefing

A daily research briefing where every included item is checked against its primary source with Firecrawl, not search snippets.

> Suggested alternative name: **verified-research-briefing** is more descriptive if this becomes tool-agnostic later. Keep `firecrawl-research-briefing` for the Ambassador application: the name makes the proof of Firecrawl use immediately clear.

## Why

Search snippets can be stale, incomplete, or simply wrong. Social posts are useful leads, not evidence. This small pipeline searches for candidates, extracts the official page with Firecrawl, verifies the written claim against that extracted page, and saves a source record beside the briefing.

It is intentionally not a generic AI-news bot. You define the topic and audience, and the workflow prefers a few traceable items over a crowded link dump.

## How it works

1. Search for candidate sources with Firecrawl Search.
2. Firecrawl Scrape extracts the candidate's canonical primary page.
3. An LLM summarizes only the extracted source and returns structured prose.
4. The script deduplicates canonical URLs against the last 14-30 days of archived briefings.
5. A rerun safely merges genuinely new items into the same-day note instead of duplicating or overwriting it.
6. The script writes a Markdown briefing and a machine-readable source record.
7. It optionally sends the completed briefing to Telegram; file-only output is the default.

![Workflow diagram: Search candidates, scrape official pages, verify claims, deduplicate archive, then write and optionally deliver the briefing.](docs/assets/how-it-works.png)

### Example Telegram delivery

![Sanitized Telegram briefing example showing evidence-backed items, canonical source links, and concrete implications.](docs/assets/telegram-briefing-example.jpg)

*Sanitized example from a real file-first briefing delivery. The crop removes the bot name, job identifier, chat chrome, and account details.*

## Firecrawl features used

This code calls only two Firecrawl API features:

- **Search** (`POST /v2/search`) to discover candidates for the configured topic.
- **Scrape** (`POST /v2/scrape`) to retrieve clean Markdown from each selected canonical page before writing about it.

It does not call Firecrawl Crawl, Map, Browser, Agent, or Alexandria tools. Keeping the surface small makes the workflow easier to audit and cheaper to run.

## Quick start

### Requirements

- Python 3.10 or newer
- A Firecrawl API key
- An OpenAI-compatible Chat Completions API key
- Telegram credentials only if you enable Telegram delivery

### Run once

```bash
git clone https://github.com/YOUR_ACCOUNT/firecrawl-research-briefing.git
cd firecrawl-research-briefing
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
cp config.example.yaml config.yaml
```

1. Put your own `FIRECRAWL_API_KEY` and `OPENAI_API_KEY` values in `.env`.
2. Edit `config.yaml`: set `topic`, `audience`, and `queries` to the research area you care about.
3. Validate configuration without calling any API:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
```

4. Run the workflow:

```bash
python scripts/run_briefing.py --config config.yaml
```

Output appears in the configured `archive_dir` as:

```text
YYYY-MM-DD-research-briefing.md
YYYY-MM-DD-sources.json
```

The Markdown file is the human-readable briefing. The JSON file records canonical URLs, retrieval times, Firecrawl method, and deduplication decisions.

## Scheduling

Run from the repository directory. Replace the placeholder time with your own schedule:

```cron
30 7 * * 1-5 cd /path/to/firecrawl-research-briefing && /path/to/firecrawl-research-briefing/.venv/bin/python scripts/run_briefing.py --config config.yaml >> logs/briefing.log 2>&1
```

Create the `logs` directory locally before using the command. It is ignored by Git.

## Customising

Edit `config.yaml`:

- **Topic:** define a narrow subject, not a whole industry.
- **Audience:** state the reader's role and the decision the briefing should help them make.
- **Lookback window:** choose any value from 14 to 30 days.
- **Queries:** use multiple focused search queries instead of one broad one.
- **Delivery:** leave `delivery.target: file` for local-only output. Set it to `telegram` only after filling the Telegram environment variables.
- **LLM provider:** change `llm.api_base`, `llm.model`, and `llm.api_key_env` for a compatible Chat Completions endpoint.

## Sample output

See [examples/sample-briefing.md](examples/sample-briefing.md) for a sanitized real-world example and [examples/archive-note.md](examples/archive-note.md) for the archive format.

> A spatial model can fail after it finds the right evidence: access, state construction, memory, and readout are distinct layers. Intervention controls reveal more than one aggregate score.

## Using Firecrawl in Claude Code and Codex

See [docs/mcp-setup.md](docs/mcp-setup.md) for hosted MCP setup and the source-verification rule used by this project. MCP is optional for the script itself; the script uses Firecrawl's REST API directly so a scheduled run has explicit source records.

## Limits and known issues

- The pipeline verifies sources, not truth in an absolute sense. A primary source can still be incomplete or mistaken.
- The LLM receives extracted Markdown and may still summarize poorly. Review material claims before publication.
- URL-level deduplication does not detect two separate URLs that report the same underlying result.
- Some sites may block scraping or render incomplete content. The script skips failed candidates rather than substituting a search snippet.
- The default Telegram sender truncates messages at Telegram's message limit. For long briefings, use file-only mode or extend the sender to split messages.
- This is a reference implementation, not a hosted service. Scheduling, key rotation, observability, and cost controls are the operator's responsibility.

## Licence

[MIT](LICENSE)
