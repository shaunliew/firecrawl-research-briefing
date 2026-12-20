#!/usr/bin/env python3
"""Create a Firecrawl-verified research briefing from a YAML configuration.

The workflow deliberately keeps discovery, source extraction, deduplication,
writing, and optional delivery in deterministic code. An LLM only turns
already-extracted evidence into concise prose.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
URL_RE = re.compile(r"https?://[^\s)>\]}\"']+")


def load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE entries without overriding the shell environment."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    request = Request(url, data=data, headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with urlopen(request, timeout=90) as response:
            parsed = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code} from {url}: {body}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach {url}: {exc.reason}") from exc
    if not isinstance(parsed, dict):
        raise RuntimeError(f"Unexpected non-object response from {url}")
    if parsed.get("success") is False:
        raise RuntimeError(f"API request failed: {parsed}")
    return parsed


def firecrawl_search(query: str, config: dict[str, Any]) -> list[dict[str, Any]]:
    base = config["api_base"].rstrip("/")
    key = require_env(config["api_key_env"])
    response = post_json(
        f"{base}/search",
        {"query": query, "limit": int(config["search_limit_per_query"])},
        {"Authorization": f"Bearer {key}"},
    )
    data = response.get("data", [])
    if isinstance(data, dict):
        data = data.get("web", data.get("results", []))
    return [item for item in data if isinstance(item, dict) and item.get("url")]


def firecrawl_scrape(url: str, config: dict[str, Any]) -> str:
    base = config["api_base"].rstrip("/")
    key = require_env(config["api_key_env"])
    response = post_json(
        f"{base}/scrape",
        {"url": url, "formats": ["markdown"]},
        {"Authorization": f"Bearer {key}"},
    )
    data = response.get("data", response)
    markdown = data.get("markdown", "") if isinstance(data, dict) else ""
    if not isinstance(markdown, str) or not markdown.strip():
        raise RuntimeError(f"Firecrawl scrape returned no markdown for {url}")
    return markdown


def canonical_urls(markdown: str) -> set[str]:
    return {url.rstrip(".,;:") for url in URL_RE.findall(markdown)}


def recent_archive_urls(archive_dir: Path, lookback_days: int) -> set[str]:
    cutoff = datetime.now(UTC).date() - timedelta(days=lookback_days)
    found: set[str] = set()
    if not archive_dir.exists():
        return found
    for path in archive_dir.glob("*.md"):
        match = re.match(r"(\d{4}-\d{2}-\d{2})", path.name)
        if not match:
            continue
        try:
            note_date = datetime.strptime(match.group(1), "%Y-%m-%d").date()
        except ValueError:
            continue
        if note_date >= cutoff:
            found |= canonical_urls(path.read_text(encoding="utf-8"))
    return found


def strip_json_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise RuntimeError("LLM did not return a JSON object")
    return text[start : end + 1]


def summarize_with_llm(url: str, markdown: str, topic: str, audience: str, llm: dict[str, Any]) -> dict[str, str]:
    key = require_env(llm["api_key_env"])
    excerpt = markdown[:18000]
    prompt = f"""You are writing one careful item for a research briefing.
Use only the extracted source below. Do not add facts that are absent.
Topic: {topic}
Audience: {audience}
Return ONLY valid JSON with keys: title, source_date, summary, why_it_matters.
summary must be 2-4 sentences. why_it_matters must be one concrete evaluation,
experiment, or engineering implication. If the date is unavailable, use
\"Date not stated\". Never cite a search snippet; the source URL is {url}.

EXTRACTED SOURCE:
{excerpt}"""
    response = post_json(
        f"{llm['api_base'].rstrip('/')}/chat/completions",
        {
            "model": llm["model"],
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": "Be precise, conservative, and return JSON only."},
                {"role": "user", "content": prompt},
            ],
        },
        {"Authorization": f"Bearer {key}"},
    )
    try:
        content = response["choices"][0]["message"]["content"]
        item = json.loads(strip_json_fence(content))
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("LLM response was not usable JSON") from exc
    required = ("title", "source_date", "summary", "why_it_matters")
    if not all(isinstance(item.get(field), str) and item[field].strip() for field in required):
        raise RuntimeError("LLM JSON is missing a required non-empty field")
    return {field: item[field].strip() for field in required}


def render_item(item: dict[str, str]) -> str:
    return (
        f"### {item['title']}\n\n"
        f"Source/date: {item['source_date']}\n\n"
        f"{item['summary']}\n\n"
        f"Source: {item['url']}\n\n"
        f"**Why it matters:** {item['why_it_matters']}\n"
    )


def make_briefing(topic: str, items: list[dict[str, str]], evidence: list[dict[str, str]], today: str) -> str:
    body = [f"# Research Briefing — {today}", "", f"## Topic\n\n{topic}", "", "## Verified items", ""]
    body.extend(render_item(item) for item in items)
    body.extend(["## Evidence record", "", "```json", json.dumps(evidence, indent=2), "```", ""])
    return "\n".join(body)


def merge_same_day(existing: str, fresh: str) -> str:
    """Keep an existing note intact and append only a labeled new run."""
    return existing.rstrip() + "\n\n## Additional update\n\n" + fresh.split("## Verified items", 1)[-1].lstrip()


def telegram_send(markdown: str, chat_id: str) -> None:
    token = require_env("TELEGRAM_BOT_TOKEN")
    endpoint = f"https://api.telegram.org/bot{token}/sendMessage"
    post_json(endpoint, {"chat_id": chat_id, "text": markdown[:4096], "disable_web_page_preview": True}, {})


def validate_config(config: dict[str, Any]) -> None:
    required = {"topic", "audience", "queries", "lookback_days", "max_items", "archive_dir", "delivery", "llm", "firecrawl"}
    missing = sorted(required - set(config))
    if missing:
        raise RuntimeError(f"Config is missing: {', '.join(missing)}")
    if not isinstance(config["queries"], list) or not config["queries"]:
        raise RuntimeError("queries must be a non-empty YAML list")
    if not 14 <= int(config["lookback_days"]) <= 30:
        raise RuntimeError("lookback_days must be between 14 and 30")
    if config["delivery"].get("target") not in {"file", "telegram"}:
        raise RuntimeError("delivery.target must be file or telegram")


def run(config: dict[str, Any]) -> Path | None:
    validate_config(config)
    archive_dir = (ROOT / config["archive_dir"]).resolve()
    archive_dir.mkdir(parents=True, exist_ok=True)
    seen_urls = recent_archive_urls(archive_dir, int(config["lookback_days"]))
    candidates: list[str] = []
    for query in config["queries"]:
        for result in firecrawl_search(str(query), config["firecrawl"]):
            url = str(result["url"])
            if url not in seen_urls and url not in candidates:
                candidates.append(url)
    candidates = candidates[: int(config["firecrawl"]["scrape_candidates"])]

    items: list[dict[str, str]] = []
    evidence: list[dict[str, str]] = []
    for url in candidates:
        if len(items) >= int(config["max_items"]):
            break
        try:
            markdown = firecrawl_scrape(url, config["firecrawl"])
            item = summarize_with_llm(url, markdown, config["topic"], config["audience"], config["llm"])
        except RuntimeError as exc:
            print(f"Skipping {url}: {exc}", file=sys.stderr)
            continue
        item["url"] = url
        items.append(item)
        evidence.append(
            {
                "url": url,
                "retrieved_at": datetime.now(UTC).isoformat(),
                "firecrawl_method": "scrape",
                "deduplication_decision": "new",
            }
        )

    if not items:
        print("No verified new items found; no briefing written.")
        return None
    today = datetime.now().date().isoformat()
    fresh = make_briefing(config["topic"], items, evidence, today)
    note = archive_dir / f"{today}-research-briefing.md"
    output = merge_same_day(note.read_text(encoding="utf-8"), fresh) if note.exists() else fresh
    note.write_text(output, encoding="utf-8")
    evidence_path = archive_dir / f"{today}-sources.json"
    prior_evidence: list[dict[str, str]] = []
    if evidence_path.exists():
        try:
            prior_evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"Warning: leaving malformed evidence file untouched: {evidence_path}", file=sys.stderr)
    evidence_path.write_text(json.dumps(prior_evidence + evidence, indent=2) + "\n", encoding="utf-8")

    if config["delivery"]["target"] == "telegram":
        chat_env = config["delivery"]["telegram_chat_id_env"]
        telegram_send(output, require_env(chat_env))
    print(f"Wrote {note}")
    return note


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a Firecrawl-verified daily research briefing.")
    parser.add_argument("--config", default="config.yaml", help="Path to a YAML configuration file.")
    parser.add_argument("--validate-config", action="store_true", help="Validate config without API calls.")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    config_path = Path(args.config).resolve()
    if not config_path.exists():
        raise SystemExit(f"Config file not found: {config_path}. Copy config.example.yaml to config.yaml first.")
    with config_path.open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    if not isinstance(config, dict):
        raise SystemExit("Configuration must be a YAML mapping.")
    try:
        validate_config(config)
        if args.validate_config:
            print("Configuration is valid.")
        else:
            run(config)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
