# Firecrawl MCP setup for Claude Code and Codex

This repository runs its scheduled workflow through the Firecrawl REST API so the executed pipeline has a deterministic audit trail. MCP is optional: it is useful when you want an interactive coding agent to research with the same source discipline.

## Rule for agentic web research

Add this rule to the project instructions used by Claude Code or Codex:

```text
For current or externally sourced research, use Firecrawl for discovery and canonical-page extraction. Treat search snippets and social posts only as leads. Before making a factual claim, inspect the extracted primary source and retain its canonical URL. If Firecrawl cannot access a source, say so rather than filling the gap from memory.
```

This is a workflow rule, not a guarantee that a model will never make mistakes. Review claims before publication.

## Claude Code: hosted OAuth connection

Firecrawl documents this hosted OAuth setup for Claude Code:

```bash
claude mcp add --transport http firecrawl https://mcp.firecrawl.dev/v2/mcp-oauth
```

Then:

1. Run `/mcp` inside Claude Code.
2. Select `firecrawl` and complete the browser sign-in.
3. Start a new Claude Code session if the connection was added during an existing session.
4. Verify with a low-risk task such as: `Search for the official release notes for a tool and summarize the cited sources.`

If you prefer the Firecrawl connector tied to a Claude account, Firecrawl also documents a web connector path. Use one connection mode at a time to avoid duplicate servers.

## Codex: hosted OAuth connection

Codex supports HTTP MCP servers and an explicit OAuth login flow. Add the Firecrawl OAuth endpoint:

```bash
codex mcp add firecrawl --url https://mcp.firecrawl.dev/v2/mcp-oauth
codex mcp login firecrawl
codex mcp list
```

Complete browser authentication when prompted. Then start a new Codex session and make one read-only search or scrape request. If your installed Codex version has changed its command syntax, run `codex mcp --help` and follow the current CLI help rather than guessing.

## API-key alternative for unattended tooling

For a non-interactive client, Firecrawl documents `https://mcp.firecrawl.dev/v2/mcp` as the API-key endpoint. Configure the key through an environment-variable reference or your client secret store; do not paste a secret into prompts, repository files, or shell history.

The Python workflow in this repository does not require MCP. It reads `FIRECRAWL_API_KEY` from `.env` or the environment and calls only Firecrawl Search and Scrape endpoints.

## References

- Firecrawl Claude Code quickstart: https://docs.firecrawl.dev/quickstarts/claude-code
- Firecrawl MCP overview: https://docs.firecrawl.dev/mcp-server
- Codex MCP documentation: https://developers.openai.com/codex/mcp
