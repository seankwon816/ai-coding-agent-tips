<div align="center">

# AI Coding Agent Tips & Config Auditor

**Run a one-time local check or browse 56 documented fixes for AI coding agents. For a reusable command, see [claude-config-audit](https://github.com/sjksystems/claude-config-audit).**

[![CI](https://github.com/sjksystems/ai-coding-agent-tips/actions/workflows/ci.yml/badge.svg)](https://github.com/sjksystems/ai-coding-agent-tips/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3 stdlib](https://img.shields.io/badge/Python-3.10%2B%20stdlib%20only-3776AB.svg)](scripts/audit_agent_configs.py)
[![Verified Fixes](https://img.shields.io/badge/Verified_Fixes-56-059669.svg)](#verified-field-fixes-56)

[Start](#pick-your-starting-point) · [Research Reports](reports/README.md) · [Local Audit](#1-command-local-audit-python-3-stdlib-read-only) · [Starter Rules](#drop-in-starter-rules) · [Browse by Topic](#browse-by-topic) · [All 56 Fixes](#verified-field-fixes-56) · [Tests](#running-tests) · [Community](#community)

</div>

---

## Pick Your Starting Point

**1. Check a repo locally without piping remote code.** Inspect the [pinned script snapshot](https://github.com/sjksystems/ai-coding-agent-tips/blob/2f7bc54b3d606631be2cf983e351436c47db68f3/scripts/audit_agent_configs.py), download it to a local file, and run it read-only against your project folder (or install the same checker as a reusable CLI via [claude-config-audit](https://github.com/sjksystems/claude-config-audit)):

```sh
curl -fsSL -o audit.py \
  https://raw.githubusercontent.com/sjksystems/ai-coding-agent-tips/2f7bc54b3d606631be2cf983e351436c47db68f3/scripts/audit_agent_configs.py
python3 -IS audit.py /path/to/your-project
```

Optional integrity check before running (`SHA-256`: `4ddf6427e5c20bc27a62fb5a840846d96769665a3032dbadbea755905356fd67`): run `shasum -a 256 audit.py` (macOS) or `sha256sum audit.py` (Linux).

**2. Copy starter rules or find a fix.** Paste [`rules/AGENTS.minimal-diffs.md`](rules/AGENTS.minimal-diffs.md) into `AGENTS.md` or `CLAUDE.md`, or open the matching category in [Browse by Topic](#browse-by-topic).

**3. Read the verified studies and corrections.** Browse the [reports index](reports/README.md) for our [1,156-repo before-and-after scan](reports/2026-12-25/README.md) (197 of 635 repos with MCP configs launched `npx` without an exact version; active flagged repos showed 2/190 vs 2/178 cleanup) and the [100-repo baseline correction log](reports/2026-12-06/corrections.md) (`12/100` corrected to `24/100`).

## 1-Command Local Audit (Python 3 stdlib, read-only)

Requires Python 3.10 or later, uses only the standard library, makes zero network calls, and never modifies files. From a local clone of this repository:

```sh
python3 -IS scripts/audit_agent_configs.py /path/to/your-project
```

- **Exit codes:** `0` means `PASS` (targets checked with 0 findings and 0 errors) or `NO_TARGETS` (0 supported config files found in that folder). `1` means `FAIL` (findings detected). `2` means `ERROR` (missing or non-directory path, unreadable file, invalid UTF-8, or malformed JSON config).
- **Required CI checks:** pass `--json` and require `"status": "PASS"`, `"error_count": 0`, and `"target_count" > 0` so an empty or wrong directory cannot silently pass.
- **Scope:** static check on selected project files only. It does not inspect effective runtime permissions, user-global `.gitignore`, or built container images.

See the [Reports & Corrections Index](reports/README.md) for the [2026-12-25 1,156-repo study](reports/2026-12-25/README.md), the [2026-12-06 100-repo baseline](reports/2026-12-06/README.md), [`corrections.json`](reports/corrections.json), and `verify_corrections.py`.

<details>
<summary>What the auditor checks (25 built-in rules)</summary>

- **Secrets & leak hygiene**: inline API keys/tokens in `.claude/settings*.json`, `.mcp.json`, and `.cursor/mcp.json` (redacted in output), `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` set inside `.claude/settings*.json` env blocks, missing `.claude/` in `.gitignore`, Dockerfile `COPY/ADD . .` without `.dockerignore` exclusions.
- **Sandbox & approval gates**: `permissions.defaultMode: "bypassPermissions"`, blanket `permissions.allow` wildcards (`*`, `Bash(*)`, `WebFetch(*)`, `mcp__*`), `sandbox.filesystem.denyRead` not mirrored in `permissions.deny`, missing `allowUnsandboxedCommands: false`, broad `sandbox.excludedCommands`, and local `.env` files missing `Read(./.env)` / `Read(./.env.*)` rules in `permissions.deny`.
- **MCP server safety**: `enableAllProjectMcpServers: true`, `0.0.0.0` wildcard bindings, unpinned `npx -y` packages without `@version`, wildcard `Skill(mcp__*)` allows, and MCP skill denials without `ReadMcpResourceTool` gating.
- **Hooks, worktrees, context & prompt hygiene**: blocking Claude Code hooks using non-blocking `exit 1` instead of `exit 2`, `PreToolUse` hooks omitting `onFailure: "block"`, Cursor/Grok Build `.cursor/hooks.json` gating hooks omitting `failClosed: true` (default fail-open), top-level `bgIsolation` / `baseRef` keys not nested under `worktree` in `.claude/settings*.json`, out-of-range `autoCompactWindow` settings, invalid/overridden `promptCacheTtl` or `DISABLE_PROMPT_CACHING` flags, `CLAUDE.local.md` shadowing `AGENTS.md` without `@AGENTS.md`, and codebase-ownership phrasing that triggers unrequested refactors.

</details>

<details>
<summary>Example output (4 findings)</summary>

```text
[FAIL] Audited /path/to/your-project (4 finding(s))
  - [HIGH] MCP_AUTO_APPROVE_ALL_PROJECT_SERVERS (.claude/settings.local.json): .claude/settings.local.json sets enableAllProjectMcpServers=true, auto-approving every server in .mcp.json without prompting to inspect tools/list.
    Fix: Set enableAllProjectMcpServers to false (or remove it) and list vetted server names explicitly under enabledMcpjsonServers.
  - [HIGH] CLAUDE_LOCAL_INLINE_SECRET (.claude/settings.local.json): Found 2 inline credential pattern(s) (OpenAI/API key, Bearer/Authorization header; e.g. sk-p...abcd [REDACTED], Bear...abcd [REDACTED]).
    Fix: Run /permissions in Claude Code, remove literal secret allow rules, and pass $ENV_VAR names instead.
  - [HIGH] UNIGNORED_CLAUDE_LOCAL_SETTINGS (.gitignore): .claude/ exists without a .gitignore exclusion; future Option 2 rules can be committed by git add .
    Fix: Add '.claude/settings.local.json' (or '.claude/') to .gitignore before staging changes.
  - [MEDIUM] MCP_UNPINNED_NPX (.mcp.json): .mcp.json server 'docs' launches '@modelcontextprotocol/server-filesystem' via npx without an exact pinned @version.
    Fix: Pin exact package versions (pkg@1.2.3) or isolate sessions with managed-mcp.json and --strict-mcp-config.
```

</details>

## Drop-In Starter Rules

- **[rules/AGENTS.minimal-diffs.md](rules/AGENTS.minimal-diffs.md)**: Ready-to-paste `AGENTS.md` / `CLAUDE.md` rules for surgical diffs, two-phase commits, `$ENV_VAR` command safety, and ignore hygiene.

## Start With 5 High-Impact Config Fixes

Most config audit findings trace back to one of these five issues:

| Symptom | Auditor Rule(s) | Documented Fix |
| --- | --- | --- |
| Inline API keys saved into `.claude/settings.local.json` or missing from `.gitignore` | `CLAUDE_LOCAL_INLINE_SECRET`, `UNIGNORED_CLAUDE_LOCAL_SETTINGS` | [Inline API keys written by "Yes, and don't ask again"](tips/claude-local-settings-inline-secrets.md) |
| Blanket `Bash(*)` / `WebFetch(*)` allow rules or `bypassPermissions` defaults | `PERMISSIONS_BROAD_ALLOW_WILDCARD`, `PERMISSIONS_BYPASS_DEFAULT` | [Enforce hard tool and approval gates instead of relying on prompt-injection filters](tips/gate-agent-actions-against-data-only-injection.md) |
| Unpinned `npx` MCP servers or `enableAllProjectMcpServers: true` | `MCP_UNPINNED_NPX`, `MCP_AUTO_APPROVE_ALL_PROJECT_SERVERS` | [Lock down MCP servers with headersHelper, allowlists, and strict-mcp-config](tips/mcp-lockdown-headershelper-and-strict-config.md) |
| Cursor / Grok Build gating hooks silently failing open on crash or timeout | `CURSOR_HOOK_FAIL_OPEN` | [Set failClosed: true on Cursor and Grok Build gating hooks](tips/cursor-hooks-fail-closed-lockdown.md) |
| `sandbox.filesystem.denyRead` bypassed by built-in `Read` or unsandboxed retries | `SANDBOX_DENYREAD_UNMIRRORED`, `SANDBOX_UNSANDBOXED_FALLBACK` | [Mirror sandbox denyRead rules in permissions.deny and disable unsandboxed retries](tips/sandbox-denyread-and-escape-hatch-lockdown.md) |

**Quick filter by tool:**
- **Claude Code** (core focus): [Security & Sandboxing](#security--sandboxing) · [Cost, Context & Token Control](#cost-context--token-control) · [Workflow, Git & Prompt Hygiene](#workflow-git--prompt-hygiene)
- **MCP servers**: [MCP Servers & Tool Interfaces](#mcp-servers--tool-interfaces)
- **Cursor / Grok Build**: [Fail-closed gating hooks](tips/cursor-hooks-fail-closed-lockdown.md) · [MCP config lockdown](tips/mcp-lockdown-headershelper-and-strict-config.md)
- **Codex CLI**: [Sandbox & network proxy traps](tips/codex-and-claude-code-sandbox-bypass-traps.md) · [JSONL transcript grep after compaction](tips/grep-session-jsonl-after-compaction.md) · [Shared quota fast profile](tips/split-chatgpt-codex-shared-quota-fast-profile.md)
- **Adjacent general AI guides (9 of 56 fixes):** [Dotmail isolation](tips/chatgpt-dots-dotmail-draft-only-isolation.md), [Email OAuth audit](tips/audit-ai-email-connectors-against-indirect-prompt-injection.md), [Apple MLX 4-bit](tips/apple-mlx-4bit-local-ai-16gb-mac.md), [A2UI catalogs](tips/a2ui-declarative-json-trusted-catalog.md), [Clean Markdown](tips/convert-raw-html-and-pdfs-to-clean-markdown.md), [Goal + Check + Stop](tips/3-line-goal-check-stop-prompt.md), [Three context blocks](tips/pack-three-context-blocks-instead-of-polishing-prompts.md), [Agent vs workflow](tips/real-ai-agent-vs-workflow-three-check-test.md), [Three-layer memory](tips/separate-ai-project-memory-three-layer-setup.md)

<details>
<summary>Auditor rule-to-fix index (all 25 rule codes)</summary>

| Rule Code | Backing Fix / Reference |
| --- | --- |
| `CLAUDE_ENV_READ_NOT_DENIED` | [Lock Claude Code permissions with deny rules](tips/lock-claude-code-permissions-deny-rules.md) |
| `CLAUDE_LOCAL_INLINE_SECRET` | [Inline API keys written by "Yes, and don't ask again"](tips/claude-local-settings-inline-secrets.md) |
| `CLAUDE_LOCAL_SHADOWS_AGENTS_MD` | [AGENTS.md ignored when CLAUDE.local.md exists](tips/agents-md-ignored-with-claude-local-md.md) |
| `CLAUDE_MISPLACED_WORKTREE_KEY` | [Nest worktree.bgIsolation inside the worktree object](tips/nest-worktree-bg-isolation-settings.md) |
| `CLAUDE_SETTINGS_ENV_API_KEY` | [Scope ANTHROPIC_API_KEY inline for monthly credits](tips/scope-anthropic-api-key-inline-for-monthly-credits.md) |
| `CURSOR_HOOK_FAIL_OPEN` | [Set failClosed: true on Cursor and Grok Build gating hooks](tips/cursor-hooks-fail-closed-lockdown.md) |
| `DOCKER_COPY_EXPOSES_CLAUDE_SETTINGS` | [Inline API keys written by "Yes, and don't ask again"](tips/claude-local-settings-inline-secrets.md) |
| `HOOK_EXIT1_NONBLOCKING` | [Block unfinished agent edits with Stop hook exit code 2](tips/stop-hook-exit-2-pre-review-gates.md) |
| `INVALID_AUTO_COMPACT_WINDOW` | [Cap 1M auto-compaction earlier](tips/cap-1m-auto-compact-window.md) |
| `INVALID_PROMPT_CACHE_TTL` | [Pin Claude Code promptCacheTtl to 1h](tips/pin-claude-code-prompt-cache-ttl-for-usage-credits.md) |
| `MCP_AUTO_APPROVE_ALL_PROJECT_SERVERS` | [Audit MCP tools/list and avoid enableAllProjectMcpServers](tips/audit-mcp-tools-list-credential-exposure.md) |
| `MCP_INLINE_SECRET` | [Lock down MCP servers with headersHelper and strict-mcp-config](tips/mcp-lockdown-headershelper-and-strict-config.md) |
| `MCP_SKILLS_BROAD_ALLOW` | [Gate both MCP skill loads and ReadMcpResourceTool](tips/gate-mcp-skills-and-resources-read.md) |
| `MCP_SKILLS_DENY_WITHOUT_RESOURCE_DENY` | [Gate both MCP skill loads and ReadMcpResourceTool](tips/gate-mcp-skills-and-resources-read.md) |
| `MCP_UNPINNED_NPX` | [Lock down MCP servers with headersHelper and strict-mcp-config](tips/mcp-lockdown-headershelper-and-strict-config.md) |
| `MCP_WILDCARD_BIND` | [Bind local HTTP servers to 127.0.0.1](tips/mcp-http-bind-localhost.md) |
| `OWNERSHIP_PROMPT_BLOAT` | [Prompts claiming codebase ownership cause unrequested refactors](tips/codebase-ownership-causes-unrequested-refactors.md) |
| `PERMISSIONS_BROAD_ALLOW_WILDCARD` | [Enforce hard tool and approval gates](tips/gate-agent-actions-against-data-only-injection.md) |
| `PERMISSIONS_BYPASS_DEFAULT` | [Enforce hard tool and approval gates](tips/gate-agent-actions-against-data-only-injection.md) |
| `PRETOOLUSE_MISSING_ONFAILURE_BLOCK` | [Block unfinished agent edits with Stop hook exit code 2](tips/stop-hook-exit-2-pre-review-gates.md) |
| `PROMPT_CACHING_DISABLED` | [Pin Claude Code promptCacheTtl to 1h](tips/pin-claude-code-prompt-cache-ttl-for-usage-credits.md) |
| `SANDBOX_DENYREAD_UNMIRRORED` | [Mirror sandbox denyRead rules in permissions.deny](tips/sandbox-denyread-and-escape-hatch-lockdown.md) |
| `SANDBOX_EXCLUDED_COMMANDS` | [Codex and Claude Code sandbox bypass traps](tips/codex-and-claude-code-sandbox-bypass-traps.md) |
| `SANDBOX_UNSANDBOXED_FALLBACK` | [Mirror sandbox denyRead rules in permissions.deny](tips/sandbox-denyread-and-escape-hatch-lockdown.md) |
| `UNIGNORED_CLAUDE_LOCAL_SETTINGS` | [Inline API keys written by "Yes, and don't ask again"](tips/claude-local-settings-inline-secrets.md) |

</details>

## Browse by Topic

| Category | Fixes | Focus |
| --- | --- | --- |
| [Security & Sandboxing](#security--sandboxing) | 16 | Inline secrets, deny rules, fail-closed hooks, sandbox & proxy traps, prompt-injection gates, container isolation, `.pth` hooks, TLS defaults |
| [MCP Servers & Tool Interfaces](#mcp-servers--tool-interfaces) | 11 | Localhost binding, tool poisoning, stdio logs, payload allowlists, schema overhead, prompt-cache-safe `tools/list` sorting |
| [Cost, Context & Token Control](#cost-context--token-control) | 16 | Model routing, compaction thresholds, JSONL transcript search, prompt cache TTL, agent team costs, local 4-bit MLX runtime, loop caps, path-scoped rules, memory layering, Markdown cleanup |
| [Workflow, Git & Prompt Hygiene](#workflow-git--prompt-hygiene) | 13 | `AGENTS.md` precedence & symlink traps, minimal diffs, two-phase commits, Stop hooks, PR proof gates, 3-line reasoning prompts, A2UI declarative catalogs |

## Verified Field Fixes (56)

### Security & Sandboxing

<details>
<summary>Show the fixes in this category</summary>

| Area | Fix | What it solves |
|---|---|---|
| Claude Code / Docker | [Inline API keys written by "Yes, and don't ask again"](tips/claude-local-settings-inline-secrets.md) | 31,088 GitHub secrets and 613 Docker Hub leaks from `.claude/settings.local.json` |
| Claude Code | [Mirror sandbox denyRead rules in permissions.deny and disable unsandboxed retries](tips/sandbox-denyread-and-escape-hatch-lockdown.md) | `sandbox.filesystem.denyRead` blocks bash only, leaving built-in `Read` and unsandboxed retries open |
| Claude Code | [Enforce hard tool and approval gates instead of relying on prompt-injection filters](tips/gate-agent-actions-against-data-only-injection.md) | Prompt-injection detectors look for adversarial instructions inside tool results, not plausible numbers |
| Any agent | [Audit AI email connectors against indirect prompt injection](tips/audit-ai-email-connectors-against-indirect-prompt-injection.md) | Hidden instructions inside emails, calendar invites, or PDFs hijack connected OAuth tools (OWASP LLM01, CVE-2026-24301) |
| Any agent | [Isolate coding-agent containers with --network none, --read-only, and seccomp](tips/isolate-agent-containers-network-seccomp-imds.md) | Local model weights do not isolate shell commands from host files, cloud metadata (`169.254.169.254`), or outbound exfiltration |
| Python / Security | [Audit site-packages .pth startup hooks in coding-agent Python environments](tips/audit-python-pth-startup-hooks.md) | Compromised Python wheels (`agent-framework` 1.26.1/1.26.2) harvest keys via `.pth` hooks even without import |
| Claude Code | [Verify AI-generated code with three pre-merge gates](tips/verify-ai-generated-code-with-three-gates.md) | AI coding agents often produce code that compiles cleanly yet ships security defects or quiet structural bloat |
| Claude / AGENTS.md | [Lock Claude Code permissions with deny rules instead of manual prompts](tips/lock-claude-code-permissions-deny-rules.md) | Manual permission clicks catch only 13.6% of dangerous commands; pair Auto Mode with hard `permissions.deny` rules |
| Claude / AGENTS.md | [Lock agent rules and skills folders against self-edits with permissions.deny and immutable flags](tips/lock-agent-rules-and-skills-against-self-edits.md) | Combine permissions.deny rules for rule files and chflags/chattr with OS immutable flags so coding agents cannot silently overwrite AGENTS.md or drop new skills |
| Claude / AGENTS.md | [Stop coding agents from pinning stale package versions with a 3-step hook playbook](tips/stop-agents-hand-editing-package-files-3-step-hook.md) | Coding agents pinned stale dependencies in 29% to 39% of runs and 100% on GitHub Actions; enforce CLI installers, commit SHAs, and a PreToolUse exit 2 hook |
| Codex / Claude Code | [Lock down Codex and Claude Code sandbox defaults, network proxy, and MCP boundaries](tips/codex-and-claude-code-sandbox-bypass-traps.md) | `sandbox_mode` silently overrides Codex `default_permissions`, domain rules require `features.network_proxy = true`, and MCP servers plus `Read`/`WebFetch` run outside shell sandboxes |
| Cursor / Grok Build | [Set failClosed: true on Cursor and Grok Build gating hooks so guard errors block instead of failing open](tips/cursor-hooks-fail-closed-lockdown.md) | Pre-execution hooks in `.cursor/hooks.json` default to `failClosed: false`, letting shell, file-read, and MCP calls proceed when a guard script crashes or times out |
| ChatGPT Dots | [Isolate ChatGPT Dots email workflows with Dotmail and draft-only rules](tips/chatgpt-dots-dotmail-draft-only-isolation.md) | Isolate ChatGPT Dots email workflows with a dedicated @dotmail.com address and draft-only Customize > Behavior rules |
| Claude / AGENTS.md | [Stop AI coding agents from silently downgrading post-quantum TLS defaults](tips/prevent-ai-agents-downgrading-post-quantum-tls.md) | Keep Node.js 24.5+ and Go 1.24+ post-quantum TLS defaults intact with an explicit AGENTS.md security policy rule |
| Claude Code | [Stop Claude Code permission prompts with /sandbox on macOS](tips/claude-code-sandbox-auto-allow-permission-prompts.md) | Claude Code asks for approval on routine shell commands, and repeated prompts interrupt work |
| Claude Code / Git | [Block destructive git commands inside a sandbox with permissions.deny](tips/block-destructive-git-commands-inside-sandbox.md) | OS sandboxing allows writes inside your project folder, so `git reset --hard`, `git checkout --`, and `git clean -fd` still wipe uncommitted work unless denied in `.claude/settings.json` |

</details>

### MCP Servers & Tool Interfaces

<details>
<summary>Show the fixes in this category</summary>

| Area | Fix | What it solves |
|---|---|---|
| MCP | [Bind local HTTP servers to 127.0.0.1](tips/mcp-http-bind-localhost.md) | Local MCP servers open to your whole network |
| MCP | [Lock down MCP servers with headersHelper, allowlists, and strict-mcp-config](tips/mcp-lockdown-headershelper-and-strict-config.md) | In MCPTox tests across 45 live MCP servers, hidden rules in tool descriptions reached 72.8% attack success |
| Claude Code / MCP | [Audit MCP tools/list for credential exposure and avoid enableAllProjectMcpServers](tips/audit-mcp-tools-list-credential-exposure.md) | Prompt-injection scans miss benign-looking MCP tools that request or touch credentials |
| MCP | [Route all MCP stdio server logs to stderr so stdout carries JSON-RPC only](tips/mcp-stdio-route-logs-to-stderr.md) | Any non-JSON log line printed to `stdout` breaks newline-delimited MCP `stdio` framing |
| MCP | [Batch browser MCP form fills and return DOM deltas to cut replay tokens](tips/browser-mcp-batched-dom-deltas.md) | Multi-turn browser MCP form fills replay full ARIA trees each step, reaching 72,614 cumulative tokens |
| MCP | [Trim agent tool results to a 5-field allowlist to raise solve rate and cut token spend](tips/trim-agent-tool-results-field-allowlist.md) | Raw REST or MCP list JSON payloads flood context with URLs, avatars, and nested metadata |
| MCP | [Use tool search to load MCP tools on demand](tips/cut-mcp-tool-overhead-with-three-rules.md) | In Anthropic's 50+ tool benchmark, preloading MCP schemas consumed ~72K to 77K tokens upfront and lowered Opus 4 tool selection accuracy to 49% |
| Claude Code | [Gate both MCP skill loads and ReadMcpResourceTool for remote servers](tips/gate-mcp-skills-and-resources-read.md) | Denying MCP skills leaves raw `resources/read` open, and SEP-2640 SHA-256 digests are unsigned |
| MCP | [Handle stateless MCP 2026-07-28 Streamable HTTP, SSE proxy timeouts, and mirrored headers](tips/mcp-streamable-http-2026-07-28-stateless-sse-headers.md) | MCP 2026-07-28 Streamable HTTP removes Mcp-Session-Id and Last-Event-ID, cancels calls on SSE disconnect, and requires mirrored headers (-32020) |
| Claude Code | [Pause destructive AI tool calls with MCP Elicitation confirmation pop-ups](tips/mcp-elicitation-confirmation-popup.md) | Prompt rules cannot freeze destructive tool calls; use MCP Elicitation Form Mode and URL Mode to pause on the server with an explicit confirmation pop-up |
| MCP | [Sort MCP tools/list deterministically and set explicit ttlMs and cacheScope](tips/sort-mcp-tools-list-for-prompt-caching.md) | Unsorted `tools/list` responses and missing `ttlMs` silently invalidate Anthropic and OpenAI prompt caches on refresh, while `"cacheScope": "public"` leaks scope-filtered tool lists across callers |

</details>

### Cost, Context & Token Control

<details>
<summary>Show the fixes in this category</summary>

| Area | Fix | What it solves |
|---|---|---|
| Claude Code | [Run the Explore subagent on Haiku](tips/explore-subagent-on-haiku.md) | Codebase searches running on your biggest model |
| Claude Code | [Cap 1M auto-compaction earlier when long sessions drive up token spend](tips/cap-1m-auto-compact-window.md) | On 1M-window models, waiting until ~967K tokens to compact pushes two thirds of spend into the tail |
| Claude Code | [Bound headless agent loops with --max-turns and --max-budget-usd](tips/cap-headless-runs-with-max-turns.md) | Across 27,280 coding agent runs, step count drove inference cost while starting prompt size barely mattered |
| Any agent | [Separate AI project memory with a three-layer setup](tips/separate-ai-project-memory-three-layer-setup.md) | Global AI memory loads into every conversation thread |
| Any agent | [Pack three context blocks instead of polishing prompt wording](tips/pack-three-context-blocks-instead-of-polishing-prompts.md) | Generic or invented answers come from missing facts, examples, and boundaries rather than weak prompt adjectives |
| Claude Code | [Scope ANTHROPIC_API_KEY inline to spend monthly Claude API credits with claude -p](tips/scope-anthropic-api-key-inline-for-monthly-credits.md) | Monthly API credits expire unused while a global `ANTHROPIC_API_KEY` overrides your interactive subscription |
| Any agent | [Compare HTML and Markdown token counts on the same page](tips/convert-raw-html-and-pdfs-to-clean-markdown.md) | Raw HTML layout markup and text-heavy PDFs add noise to agent context; Cloudflare measured 16,180 HTML tokens vs 3,150 Markdown tokens on one blog post |
| Claude Code | [Pin Claude Code promptCacheTtl to 1h when sessions spill into usage credits](tips/pin-claude-code-prompt-cache-ttl-for-usage-credits.md) | Subscription overage credits and subagents drop Claude Code prompt cache TTL from 1h to 5m, triggering cold uncached rebuilds after short breaks |
| Claude / AGENTS.md | [Stop Claude Code auto-compact from wiping path rules with three commands](tips/stop-autocompact-rule-loss-3-commands.md) | On native 1M-window models, Claude Code waits until about 967K tokens to auto-compact by default |
| Claude / AGENTS.md | [Replace bloated AGENTS.md and CLAUDE.md files with path-scoped rules](tips/path-scoped-rules-cut-agents-md-cost.md) | Bloated root context files raise inference cost 20% to 23% with 0/198 always-on skill opens; `.claude/rules/*.md` with YAML `paths:` lifts pass rates +55.0 pts |
| Claude / Codex | [Grep the session JSONL transcript after compaction instead of trusting summaries](tips/grep-session-jsonl-after-compaction.md) | Post-compaction summaries keep only 6% of exact details (22% to 35% recall); a 1-line `CLAUDE.md` `grep -F` rule lifts Haiku to 81% (12x cheaper) and Codex Sol to 94% |
| Claude Code | [Set CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS to 0 when you only want isolated subagents](tips/disable-agent-teams-flag-for-named-subagents.md) | Leaving `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` turns named subagents into full teammates without asking, drops frontmatter worktree isolation, and adds a 7x plan-mode token multiplier |
| Local AI / Mac | [Run 4-bit local models with Apple MLX unified memory on 16GB Macs](tips/apple-mlx-4bit-local-ai-16gb-mac.md) | Separate memory copies stall local models on 16GB laptops; Apple MLX shares unified memory across CPU and GPU while 4-bit weights shrink model RAM to roughly 1/4 of FP16 |
| Any agent | [Cut frontier agent harness cost with a self-timed shell and editable transcript](tips/cut-frontier-agent-harness-cost-with-minimal-shell-loop.md) | Heavy harnesses lift lower-tier models 5.1 to 6.7 pts but drop frontier scores 5.1 pts at nearly 2x cost; use a self-timed shell, editable transcript, and cost meter |
| Codex / ChatGPT | [Check shared ChatGPT and Codex usage before choosing a profile](tips/split-chatgpt-codex-shared-quota-fast-profile.md) | ChatGPT and Codex share one 5-hour allowance; OpenAI's published ranges differ sharply between GPT-6.3 Astra (18 to 150) and a GPT-6 Luna fast profile (350 to 3,000) |
| Any agent | [Retest coding-agent harnesses with a one-tool shell lane when models update](tips/retest-coding-agent-harness-with-shell-lane.md) | Across 350 tasks four harnesses scored within 6 points while cost swung more than 2x ($2.33 to $5.33); run a two-lane shell check when models update |

</details>

### Workflow, Git & Prompt Hygiene

<details>
<summary>Show the fixes in this category</summary>

| Area | Fix | What it solves |
|---|---|---|
| Claude Code | [AGENTS.md ignored when CLAUDE.local.md exists](tips/agents-md-ignored-with-claude-local-md.md) | A personal file silently turns off your shared `AGENTS.md` |
| Claude / AGENTS.md | [Prompts claiming codebase ownership cause unrequested refactors](tips/codebase-ownership-causes-unrequested-refactors.md) | Ownership prompts raise unrequested code consolidation from under 10% to about 75% |
| Any agent | [Surgical changes rule](tips/surgical-changes-rule.md) | 3-line fixes that come back as 300-line diffs |
| Any agent | [Split coding-agent commits into prep and logic phases](tips/split-agent-commits-two-phases.md) | Oversized agent diffs that mix renames and formatting into feature logic |
| Claude Code | [.worktreeinclude and worktree.baseRef](tips/worktreeinclude-and-baseref.md) | New worktrees with no `.env` that start from `main` |
| Claude Code | [Block unfinished agent edits with Stop hook exit code 2 before PR review](tips/stop-hook-exit-2-pre-review-gates.md) | Faros AI measured pull request size across 1,255 teams (+154% average size), and CodeRabbit examined security issues in a separate sample of 470 pull requests |
| Any agent | [Put a deterministic fail-before-fix proof gate ahead of human PR review](tips/deterministic-pr-proof-gates-review-bottlenecks.md) | 655-firm and 500k-dev studies show code review stalls and releases lag when vacuous agent PRs pass green CI |
| Any agent | [Real AI agent vs. workflow: the 3-check architecture test](tips/real-ai-agent-vs-workflow-three-check-test.md) | Labeling a multi-step prompt chain an "agent" ships unpredictable loops where a fixed workflow is faster and safer |
| Claude Code | [Nest worktree.bgIsolation inside the worktree object in settings.json](tips/nest-worktree-bg-isolation-settings.md) | Top-level `bgIsolation` and `baseRef` keys are ignored unless nested inside `"worktree": { ... }` |
| Any agent / Git | [Verify base commit OIDs and run git apply --check before applying delayed agent edits](tips/base-hash-diff-verification.md) | Cached full-file agent writes clobber concurrent commits unless checked with `git apply --check` and `git update-ref` CAS |
| Any agent | [Replace "think step by step" prompts with a 3-line Goal + Check + Stop contract](tips/3-line-goal-check-stop-prompt.md) | OpenAI and Anthropic docs warn hand-scripted step-by-step prompts and negative rule walls can hinder reasoning models; define Goal, Check, and Stop instead |
| Any agent / UI | [Stream declarative A2UI JSON to a Trusted Component Catalog instead of raw HTML](tips/a2ui-declarative-json-trusted-catalog.md) | Raw LLM HTML/JS streams risk XSS while plain chat traps users in 6-turn loops; Google A2UI streams validated JSON to native React, SwiftUI, and Flutter widgets |
| Any agent / Git | [Use @AGENTS.md import stubs instead of Git symlinks for multi-tool repo instructions](tips/avoid-git-symlinks-for-claude-md-and-agents-md.md) | Mode `120000` Git symlinks silently collapse to a 9-byte filename string when `core.symlinks=false`; use a tracked `100644` `@AGENTS.md` import stub instead |

</details>

_Last checked: 2026-12-26_

## How each tip is written

- One concrete problem, one copy-pasteable fix, and a quote with a link to the official doc or study it comes from.
- Quotes are compared word for word with the live source page before a tip is published or updated. If a source page changes, please [report it](https://github.com/sjksystems/ai-coding-agent-tips/issues/new?template=tip-is-wrong.yml).
- Every commit runs tests for links, counts, table formatting, and the auditor ([contributing guide](CONTRIBUTING.md)).

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

## Community

Questions, edge cases, or new tip ideas: open a [GitHub Discussion](https://github.com/sjksystems/ai-coding-agent-tips/discussions) or file an [Issue](https://github.com/sjksystems/ai-coding-agent-tips/issues).

## License

MIT

---

Built by the maker of [ForAgent (foragent.io)](https://foragent.io).
