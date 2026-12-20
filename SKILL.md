---
name: firecrawl-research-briefing
description: Use when running a Firecrawl-verified research briefing scheduled by Hermes and delivered to Telegram, with canonical-source evidence and safe archive deduplication.
version: 1.0.0
license: MIT
metadata:
  tags:
    - firecrawl
    - research
    - briefing
    - citations
---

# Firecrawl-Verified Research Briefing

## Purpose

Create a short research briefing that prioritizes evidence over volume: Firecrawl discovers and verifies sources, Hermes schedules the job and delivers the final note, and Telegram receives the readable update.

## Required workflow

1. Read the configured topic, audience, lookback window, archive location, and delivery mode.
2. Search for candidate sources relevant to the topic.
3. Reject search snippets and social posts as evidence. Use them only as leads.
4. Scrape each candidate's canonical primary page with Firecrawl before selecting it.
5. Write only claims supported by the extracted page. If the source does not support a claim, omit it.
6. Read briefing files from the configured 14-30 day lookback window and deduplicate by canonical URL before writing.
7. When today's archive note already exists, preserve it and append only genuinely new verified items under a labeled update section.
8. Write the briefing and a machine-readable source record. Send it only after the archive write succeeds.

## Source policy

Prefer official paper, conference, project, dataset, benchmark, documentation, author, lab, or company technical pages. Do not invent publication dates, scores, release status, or capabilities.

## Selection standard

Use fewer items when evidence is weak. Each included item should state:

- what the primary source says;
- the canonical source URL;
- one concrete implication for the configured audience.

## Delivery safety

File-only delivery is the default. For the recommended Hermes + Telegram deployment, keep the script file-only, then let Hermes deliver the completed archive note to Telegram. Direct script-to-Telegram delivery is an alternative; never enable both delivery paths for the same run. Never write keys, tokens, chat identifiers, or archive output into the repository.

## Quality gate

- Every selected item has a canonical extracted source.
- Every claim is supported by that source.
- The item is new in the configured lookback window, or clearly labeled as a material update.
- A rerun does not overwrite or duplicate a same-day note.
- The source record names the Firecrawl method used.
