# Handle stateless MCP 2026-07-28 Streamable HTTP, SSE proxy timeouts, and mirrored headers

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** Model Context Protocol Specification (`2026-07-28` changelog, transports, Streamable HTTP, and lifecycle), 2026-11-30

## What goes wrong

Older MCP cloud deployment guides still assume sticky load-balancer sessions for `Mcp-Session-Id`, a standalone HTTP `GET` SSE stream, and `Last-Event-ID` event replay. Under the `2026-07-28` Streamable HTTP revision (`SEP-2567`, `SEP-2575`, and `SEP-2243`), those mechanisms are gone, and three transport changes break deployments configured for `2025-11-25`:

1. Proxy idle timeouts cancel in-flight tool calls. On `stdio`, clients cancel a running request by sending `notifications/cancelled`. On `2026-07-28` Streamable HTTP, closing the SSE response stream is the cancellation signal. If nginx, a CDN, or an API gateway closes a quiet SSE response stream on an idle timeout during a slow tool call or `subscriptions/listen` stream, the server treats the disconnect as a client cancellation and stops work.
2. Missing or mismatched mirrored headers fail with HTTP `400` (`-32020`). Every `POST` request must carry `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities` inside `params._meta`, and mirror `MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name` (for `tools/call`, `resources/read`, and `prompts/get`), and any `x-mcp-header` tool parameters (`Mcp-Param-{Name}`) in HTTP headers. Servers must validate header-to-body equality and reject failures with HTTP `400 Bad Request` and JSON-RPC error code `-32020` (`HeaderMismatch`).
3. Mixed `2025-11-25` and `2026-07-28` fleets fail during rollout. Legacy `2025-11-25` clients have no fall-forward path: a modern-only endpoint rejects their `initialize` `POST` with `400 Bad Request` and their `GET` or `DELETE` calls with `405 Method Not Allowed`. Conversely, dual-era clients that blindly fall back to `initialize` on every `400 Bad Request` hide real modern errors (`-32020` `HeaderMismatch`, `-32021` `MissingRequiredClientCapability`, and `-32022` `UnsupportedProtocolVersion`).

## Fix

1. Send the mirrored HTTP headers and `_meta` fields on every `2026-07-28` `POST /mcp` call, using lowercase `=?base64?{Base64EncodedValue}?=` encoding whenever `Mcp-Name` or `Mcp-Param-*` contains non-ASCII characters, control characters, or leading or trailing spaces:

```http
POST /mcp HTTP/1.1
Host: mcp.internal
Content-Type: application/json
Accept: application/json, text/event-stream
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: execute_sql

{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "execute_sql",
    "arguments": {
      "query": "SELECT * FROM users"
    },
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

2. Disable response buffering and keep SSE streams alive through reverse proxies so idle timeouts do not trigger false cancellations. Emit `X-Accel-Buffering: no` on SSE responses, send periodic SSE comment keep-alives (`:\r\n`), and raise proxy read timeouts above your longest expected tool call:

```nginx
location /mcp {
    proxy_pass http://mcp_upstream;
    proxy_http_version 1.1;
    proxy_set_header Connection "";
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 300s;
}
```

3. Support mixed client fleets safely during migration:
   - On the server, handle modern requests carrying `params._meta["io.modelcontextprotocol/protocolVersion"]` statelessly on `POST /mcp`, and keep legacy session state only for clients that start with `initialize`.
   - When an API gateway routes or rate-limits on `Mcp-Method` or `Mcp-Name`, verify `MCP-Protocol-Version` at the edge and always let the MCP server enforce strict header-to-body validation (`-32020`).
   - On dual-era clients, inspect the JSON-RPC error body before falling back on `400 Bad Request`, and re-issue dropped in-flight requests with a new request ID instead of sending `Last-Event-ID`.
   - For long-lived server notifications (`notifications/tools/list_changed`, `notifications/resources/updated`), open an SSE response stream via `POST` `subscriptions/listen` rather than an HTTP `GET` stream.

## Source

- https://modelcontextprotocol.io/specification/2026-07-28/changelog.md: "Remove protocol-level sessions and the `Mcp-Session-Id` header from the Streamable HTTP transport."
- https://modelcontextprotocol.io/specification/2026-07-28/changelog.md: "Make MCP stateless: remove the `initialize`/`notifications/initialized` handshake. Every request now carries its protocol version and client capabilities in `_meta` (`io.modelcontextprotocol/protocolVersion`, `io.modelcontextprotocol/clientCapabilities`)."
- https://modelcontextprotocol.io/specification/2026-07-28/changelog.md: "Remove SSE stream resumability and message redelivery (the `Last-Event-ID` header and SSE event IDs) from the Streamable HTTP transport. A broken response stream loses the in-flight request; to retry, clients send a new request with a new request ID ([SEP-2575](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2575))."
- https://modelcontextprotocol.io/specification/2026-07-28/changelog.md: "Require standard MCP request headers (`Mcp-Method`, `Mcp-Name`) on Streamable HTTP POST requests, and add support for custom headers from tool parameters via `x-mcp-header` (SEP-2243)."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.md: "on stdio the client sends a `notifications/cancelled` notification; on Streamable HTTP it closes the request's response stream."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "Closing the SSE response stream **MUST** be treated by the server as cancellation of that request."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "When initiating an SSE stream, servers **SHOULD** include the `X-Accel-Buffering: no` header in the HTTP response."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "Servers **MUST** reject requests with a `400 Bad Request` HTTP status and JSON-RPC error code `-32020` (`HeaderMismatch`) if any validation fails."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "Mcp-Param-{Name}: =?base64?{Base64EncodedValue}?="
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "HTTP GET or DELETE to the MCP endpoint: respond with `405 Method Not Allowed`."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "On `400 Bad Request`, the client **SHOULD** inspect the response body before falling back: modern servers also use `400` for [`UnsupportedProtocolVersionError`][unsupported-version], `MissingRequiredClientCapabilityError`, and header-validation failures."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md: "Long-lived notification streams are obtained by sending a [`subscriptions/listen`][subscriptions-listen] request. The server's response is itself an SSE stream that stays open and delivers the change notifications the client opted in to (such as `notifications/tools/list_changed` or `notifications/resources/updated`)."
- https://modelcontextprotocol.io/specification/2026-07-28/basic/lifecycle.md: "Legacy clients have no fall-forward mechanism."

---

[All verified fixes & 1-command config auditor](../README.md)
