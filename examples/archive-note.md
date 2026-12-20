---
date: 2026-12-19
topic: VLM spatial perception and reasoning
source_policy: Firecrawl search plus Firecrawl scrape of canonical sources
---

# Research Briefing — 2026-12-19

## Signal
- Spatial capability should be tested as a chain: evidence access, state construction, memory, and final readout can fail independently.

## Item

### Example benchmark with intervention controls

A benchmark can distinguish a model that finds useful evidence from a model that retains and uses it. Its value is not just a single accuracy number, but the controls that localise a failure.

Source: https://arxiv.org/abs/2611.31215

**Why it matters:** Evaluate evidence selection, retained state, and final answers separately when a workflow uses multiple views or tools.

## Evidence record

```json
[
  {
    "url": "https://arxiv.org/abs/2611.31215",
    "retrieved_at": "2026-12-19T00:00:00Z",
    "firecrawl_method": "scrape",
    "deduplication_decision": "new"
  }
]
```
