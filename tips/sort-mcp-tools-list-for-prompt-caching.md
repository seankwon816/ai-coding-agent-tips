# Sort MCP tools/list deterministically and set explicit ttlMs and cacheScope

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** MCP Specification (2026-07-28 `server/tools.md`, `server/utilities/caching.md`), Anthropic Prompt Caching Documentation, and OpenAI Prompt Caching Documentation, 2026-12-09, rechecked 2026-12-21

## What goes wrong

Many MCP servers store registered tools in a hash map, Go map, or parallel async plugin loader and return whatever iteration order the runtime produces on `tools/list`. The list looks identical in an inspector because every tool name and schema is still present, yet shifting the order breaks LLM prompt caching across multi-turn sessions.

Both Anthropic and OpenAI serialize tool definitions at the front of the cached prefix. On Anthropic's API, the prefix hierarchy runs `tools`, then `system`, then `messages`, and modifying tool definitions invalidates the entire cache. On OpenAI's API, any change in tool names, descriptions, schemas, or ordering before a cache breakpoint blocks prefix reuse. Because cache writes bill at 1.25x base input tokens (5-minute TTL on Anthropic, 30-minute default on GPT-5.6+) while cache reads bill at 0.1x (or 0.05x on newer models), swapping two entries in `tools/list` forces a full uncached prefix rewrite for the conversation history behind it.

Three common patterns trigger this silently:

- **Unordered maps or async registration:** Iterating a Go map (which randomizes order) or importing tool plugins concurrently changes the array order on restarts and reconnects.
- **Omitted `ttlMs`:** Under the MCP caching model, clients treat a missing `ttlMs` as `0` (immediately stale), causing frequent refreshes that reset the prefix whenever tool ordering or descriptions drift.
- **Multi-server aggregation without a fixed key:** Parallel `tools/list` fetches across servers finish in network order, and `serverInfo.name` is not guaranteed to be unique across servers.

There is also an authorization boundary catch when adding caching fields. MCP allows `tools/list` to vary by caller credentials so a server returns only tools permitted by the caller's scopes. Copying `"cacheScope": "public"` onto a scope-filtered server lets a client or shared proxy reuse that cached tool list outside the original authorization context across different access tokens.

## Fix

### 1. Sort `tools/list` by name and set explicit `ttlMs` and `cacheScope` on the server

Keep tool descriptions static, sort by tool `name` before serializing, and mark scope-filtered responses `"cacheScope": "private"`:

```python
def handle_tools_list(tools: list[dict], user_scoped: bool) -> dict:
    ordered = sorted(tools, key=lambda tool: tool["name"])
    return {
        "resultType": "complete",
        "tools": ordered,
        "ttlMs": 300_000,
        "cacheScope": "private" if user_scoped else "public",
    }
```

### 2. Canonicalize upstream tool lists on the client or gateway

Key each upstream server by your own configured server ID rather than `serverInfo.name`, sort by `(server_id, tool_name)`, and canonicalize JSON Schema object keys before sending the combined `tools` array to the model:

```python
import json


def normalize_tools(entries: list[tuple[str, dict]]) -> list[dict]:
    ordered = sorted(entries, key=lambda item: (item[0], item[1]["name"]))
    return [
        json.loads(json.dumps(tool, sort_keys=True))
        for _, tool in ordered
    ]
```

## Source

- https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md: "Servers **SHOULD** return tools in a deterministic order (i.e., the same ordering across requests when the underlying set of tools has not changed). Deterministic ordering enables clients to reliably cache the tool list and improves LLM prompt cache hit rates when tools are included in model context."
- https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md: "The set **MAY** vary by the authorization presented on the request ... returning only the tools the caller's granted scopes permit ... since credentials are per-request input, not connection state."
- https://modelcontextprotocol.io/specification/2026-07-28/server/tools.md: "The server `name` (from `serverInfo`) is not guaranteed to be unique across ... servers and **SHOULD NOT** be relied upon for disambiguation."
- https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching.md: "If `ttlMs` is absent, clients **SHOULD** assume a default of `0` (immediately stale) and rely on their own caching heuristics or notifications."
- https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching.md: "A `cacheScope` of `\"public\"` indicates that the response does not contain user-specific data and can be safely shared. Servers MUST be aware that responses with a `\"public\"` `cacheScope` may be shared between callers even if the Result is coming from an authenticated endpoint."
- https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching.md: "For example, the Result from an authenticated `tools/list` call with a `\"public\"` `cacheScope` may be cached by a client and may be shared outside of the initial request's authorization context (i.e. different access tokens can leverage the same cache)."
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md: "Cache prefixes are created in the following order: `tools`, `system`, then `messages`. This order forms a hierarchy where each level builds upon the previous ones."
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md: "Modifying tool definitions (names, descriptions, parameters) invalidates the entire cache"
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md: "Cache write tokens with a 5-minute TTL are 1.25 times the base input tokens price."
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md: "Cache read tokens are 0.1 times the base input tokens price"
- https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md: "Cache hits and refreshes on Claude Opus 5.6, Claude Opus 5.5, Claude Sonnet 5.6, and Claude Sonnet 5.5 are priced at 0.05x the base input price."
- https://developers.openai.com/api/docs/guides/prompt-caching.md: "Cache reuse requires the entire rendered prefix to match. If content or a relevant setting changes before a breakpoint, the prefix after that change cannot match the existing cache entry."
- https://developers.openai.com/api/docs/guides/prompt-caching.md: "Changes tool names, descriptions, schemas, ordering, or tool-specific instructions."
- https://developers.openai.com/api/docs/guides/prompt-caching.md: "For GPT-5.6 and later, cache writes cost 1.25× the standard, uncached input-token rate for the default 30-minute lifetime."
- https://developers.openai.com/api/docs/guides/prompt-caching.md: "Cache reads cost 0.1× the ordinary input rate on most of these models and 0.05× on"

---

[All verified fixes & 1-command config auditor](../README.md)
