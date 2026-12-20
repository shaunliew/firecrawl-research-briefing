# Run the briefing with Hermes

Hermes is optional for the Python workflow, but it is the intended automation runtime for this project: it schedules the briefing and delivers the result to a chat destination.

## Prerequisites

- This repository is available on the machine running Hermes.
- Python dependencies are installed in the repository virtual environment.
- `config.yaml` is copied from `config.example.yaml` and adjusted for your topic.
- Secrets stay in the active Hermes profile environment or another local secret store:
  - `FIRECRAWL_API_KEY`
  - your configured LLM key
  - `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` only when using direct Telegram delivery

Do not put keys, tokens, or chat IDs in a Hermes cron prompt, `AGENTS.md`, or Git.

## Scheduled-job shape

Create a Hermes scheduled job that runs from the repository directory and has terminal access. Its core command is:

```bash
python scripts/run_briefing.py --config config.yaml
```

If the job writes files, grant it file access too. If it uses Hermes web tools rather than the standalone script for supplementary research, keep Firecrawl source extraction as the required verification step.

## Delivery choices

- **File only:** set `delivery.target: file`. Hermes can deliver a short status message while the full briefing remains in the archive.
- **Telegram from the script:** set `delivery.target: telegram` and provide the Telegram environment variables locally.
- **Telegram from Hermes:** keep the script file-only and configure the Hermes job's delivery target. This is often simpler because the scheduler owns message delivery.

Choose one delivery owner to avoid duplicate Telegram messages.

## Safe first run

1. Validate configuration:

```bash
python scripts/run_briefing.py --config config.yaml --validate-config
```

2. Run once with file-only output.
3. Inspect the generated Markdown and `sources.json` record.
4. Enable scheduled delivery only after the result looks correct.

## Verify the job

After creating the Hermes job, verify that it has:

- a schedule and explicit destination;
- terminal access, plus file access if it archives notes;
- access to the Firecrawl and LLM credentials through the profile environment;
- a working directory set to this repository;
- no secrets embedded in the prompt or repository.

For Hermes cron commands and current configuration details, see the official documentation: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron
