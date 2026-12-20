# Hermes → Telegram deployment

This guide runs the repository as a **Firecrawl-verified briefing job**:

```text
Firecrawl gathers source evidence → Python writes the archive note → Hermes delivers it → Telegram receives it
```

## Recommended delivery model

Let **Hermes own Telegram delivery** and keep the Python config file-only:

```yaml
delivery:
  target: file
```

That gives one message owner, prevents duplicates, and leaves the generated archive note as the source of truth.

## Prerequisites

- This repository and its Python virtual environment are available on the Hermes machine.
- `config.yaml` is copied from `config.example.yaml` and set to your topic.
- The active Hermes profile can access the required secrets through its environment or local secret store:
  - `FIRECRAWL_API_KEY`
  - the configured LLM key
  - Telegram credentials configured for Hermes delivery

Never put keys, tokens, chat IDs, or private archive paths in Git or in the cron-job prompt.

## Hermes scheduled job

Create a Hermes scheduled job with:

- working directory: this repository;
- tool access: `terminal` and `file`;
- delivery target: your Telegram chat or group;
- a weekday/daily schedule of your choice.

Use this job prompt, replacing only the schedule and delivery target in Hermes configuration:

```text
Run the Firecrawl + Hermes + Telegram research briefing workflow.

1. From the repository working directory, run:
   python scripts/run_briefing.py --config config.yaml
2. If the command reports no verified new items, reply exactly [SILENT].
3. Otherwise, read today's YYYY-MM-DD-research-briefing.md from the configured archive folder.
4. Return the briefing Markdown as the final response so Hermes delivers it to Telegram.

Do not use search snippets as evidence. Do not add facts beyond the generated archive note. Do not print secrets, tokens, chat IDs, or environment values.
```

Hermes does not need to search the web itself in this model: the Python workflow performs Firecrawl Search and Scrape directly. Hermes schedules, reads the finished file, and delivers it.

## Safe first run

1. Validate configuration:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
```

2. Trigger the Hermes job once with file-only output.
3. Check the archived Markdown and `sources.json`.
4. Confirm Telegram receives the intended message once.
5. Enable the recurring schedule.

## Verification checklist

- [ ] Firecrawl and LLM credentials are available only through the local environment.
- [ ] `delivery.target` is `file` when Hermes owns Telegram delivery.
- [ ] Hermes has terminal and file access.
- [ ] Hermes uses the repository as its working directory.
- [ ] The Telegram destination is explicit in Hermes configuration.
- [ ] The job does not duplicate the same briefing through both script and Hermes delivery.

For current Hermes cron syntax and configuration, see: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron
