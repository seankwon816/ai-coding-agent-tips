# Stream declarative A2UI JSON to a Trusted Component Catalog instead of raw HTML

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** A2UI Official Website (`a2ui.org`) and A2UI GitHub Repository (`a2ui-project/a2ui`, Apache 2.0), 2026-12-04

## What goes wrong

When users ask an AI agent to handle structured tasks such as booking a table, picking dates, or editing settings, plain chat interfaces trap them in 5 to 6 back-and-forth text turns.

The naive shortcut, letting an LLM stream raw HTML or JavaScript directly into the host app or an embedded WebView, creates serious security and UX problems:

- Arbitrary executable HTML or script tags from untrusted model output open XSS and code-injection paths across trust boundaries.
- Sandboxed iframes break visual consistency, theme tokens, and native accessibility across Web and Mobile surfaces.
- One-off HTML blobs cannot be reused cleanly across React, Angular, Lit, Flutter, SwiftUI, and Jetpack Compose.

## Fix

Use Google's open-source A2UI (Agent-to-User Interface, Apache 2.0) pattern to separate agent intent from UI rendering: the agent streams declarative JSON data only, and the host app validates every widget against a pre-approved Trusted Component Catalog before mounting native controls.

```json
{
  "surfaceUpdate": "dinner_booking",
  "components": ["DatePicker", "SeatStepper", "ConfirmButton"],
  "rawHtml": false
}
```

In the A2UI v1.0 wire protocol (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`), roll out safe agent UIs in three steps:

1. **Define a Trusted Component Catalog:** Allowlist only vetted host widgets (such as `Card`, `DatePicker`, `Button`, or `TextField`) and enforce schema validation on every incoming payload so arbitrary executable code never crosses the boundary.
2. **Stream declarative JSON only:** Instruct the agent to emit flat component IDs and data bindings (`updateComponents`, `updateDataModel`) with zero raw HTML or inline JavaScript.
3. **Render with native framework adapters:** Map the validated JSON stream to native components in React, Angular, Lit, Flutter, SwiftUI, or Jetpack Compose so generated surfaces inherit your app's design system, theme, and accessibility automatically.

## Source

- https://github.com/a2ui-project/a2ui: "A schema for the data exchanged between the agent and the renderer enforces strict capability boundaries for the agent, keeping agent-generated experiences safe and aligned with the business requirements of your application."
- https://github.com/a2ui-project/a2ui: "Security first: The app developer controls what the agent can and cannot do in the app. A2UI provides a framework for specifying and enforcing the necessary guardrails, such as expressing UI as data, validating inputs and outputs against a schema, and disallowing arbitrary executable code."
- https://github.com/a2ui-project/a2ui: "A2UI renders UI using the framework of your choice, typically one that the host app itself is written in. WebViews or HTML are not required."
- https://a2ui.org: "A2UI achieves low latency, predictability, and visual fidelity across all screens."
- https://a2ui.org: "RENDERS NATIVELY IN React Lit Angular Flutter SwiftUI Jetpack Compose"

---

[All verified fixes & 1-command config auditor](../README.md)
