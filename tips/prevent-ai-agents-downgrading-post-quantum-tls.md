
# Stop AI coding agents from silently downgrading post-quantum TLS defaults

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** OX Security (Dec 9, 2026), CSO Online (Dec 10, 2026), and ZeroTB (Dec 11, 2026), verified 2026-12-11

## What goes wrong

Modern language runtimes already ship hybrid post-quantum TLS out of the box. Node.js 24.5+ (OpenSSL 3.5.1, `ecdhCurve: "auto"`) and Go 1.24+ (empty `tls.Config.CurvePreferences`) enable `X25519MLKEM768` automatically.

When developers ask an AI coding agent to harden server TLS or write out settings for a compliance audit, the agent often pastes an explicit classical curve list (`P-256`, `P-384`, `X25519`) from older boilerplate. That override deletes built-in post-quantum key exchange while every HTTPS health check and default static scanner continues to pass green.

In OX Security's 120-run benchmark across 30 development tasks and 4 AI models, coding agents selected quantum-vulnerable cryptography in 67% of encryption tests (43 of 64), stripped built-in post-quantum TLS in 30% of security-hardening runs (17 of 56), and reached 60% silent downgrades (12 of 20) on audit-prep prompts.

## Fix

Protect built-in runtime defaults with three steps:

1. **Keep runtime TLS curve lists unset or auto:** In Node.js 24.5+, keep `ecdhCurve` set to `"auto"` (or omitted). In Go 1.24+, leave `tls.Config.CurvePreferences` empty so the runtime negotiates hybrid `X25519MLKEM768` by default.
2. **Add an explicit security policy rule in `AGENTS.md` or `CLAUDE.md`:** In OX Security's tests, specifying long-term data retention raised post-quantum adoption from 7% to 90% (18 of 20 runs), and supplying explicit security guidelines reduced problematic runs by 92% (from 60 of 120 down to 5 of 120).
3. **Flag manual curve overrides during PR review and CI:** Grep diffs for `ecdhCurve`, `DEFAULT_ECDH_CURVE`, `CurvePreferences`, and `tlsmlkem=0` before merging AI-authored security changes.

### Copy-paste `AGENTS.md` / `CLAUDE.md` policy block

```text
## Security Policy: Post-Quantum TLS Guardrail
- Node.js 24.5+: Leave ecdhCurve unset or set to "auto" so hybrid X25519MLKEM768 stays enabled.
- Go 1.24+: Leave tls.Config.CurvePreferences empty (nil); do not set tlsmlkem=0.
- Prohibited: Never hardcode classical-only curve lists (P-256, P-384, X25519) during TLS hardening or audit prep.
- Required: Preserve post-quantum hybrid key exchange for long-term data confidentiality.
- PR Review: Block any diff that adds manual TLS curve or cipher overrides without explicit security sign-off.
```

### Verification checklist

1. Scan your repository for manual TLS curve overrides:
   ```bash
   git grep -nE 'ecdhCurve|DEFAULT_ECDH_CURVE|CurvePreferences|tlsmlkem=0'
   ```
2. Check Node.js (`>= 24.5.0`) and Go (`>= 1.24.0`) TLS configs to confirm curve lists are omitted or `"auto"`.
3. Verify live handshakes with OpenSSL 3.5+ to confirm `X25519MLKEM768` negotiation remains active after any AI security refactor.

## Source

- https://www.ox.security/blog/ai-coding-agents-choose-quantum-vulnerable-cryptography-in-67-of-encryption-tests/: "AI coding agents selected exclusively quantum-vulnerable cryptography in 67% of encryption tests."
- https://www.ox.security/blog/ai-coding-agents-choose-quantum-vulnerable-cryptography-in-67-of-encryption-tests/: "In 17 of 56 applicable runs (30%), those lists excluded the post-quantum option, removing protections that would otherwise have been enabled by default."
- https://www.ox.security/blog/ai-coding-agents-choose-quantum-vulnerable-cryptography-in-67-of-encryption-tests/: "When requests specified that the data being encrypted would be retained for years, agents selected post-quantum cryptography in 18 of 20 applicable runs (90%)."
- https://www.ox.security/blog/ai-coding-agents-choose-quantum-vulnerable-cryptography-in-67-of-encryption-tests/: "When that context was absent, 41 of 44 runs (93%) resulted in exclusively classical cryptography."
- https://www.ox.security/blog/ai-coding-agents-choose-quantum-vulnerable-cryptography-in-67-of-encryption-tests/: "Providing AI Coding Agents With Security Guidelines Reduced Problematic Runs by 92%"
- https://www.csoonline.com/article/4259112/ai-coding-agents-undo-post-quantum-protections-while-trying-to-improve-security.html: "The agents also preferred classical cryptography when writing new encryption code. They used only classical methods in 43 of 64 such runs, or 67%, and chose X25519 in 42 of them, the blog post said."
- https://www.zerotb.ai/blogs/claude-code-post-quantum-tls-downgrade/: "Asking Claude Code to document TLS for an audit doubled the downgrade rate."
- https://www.zerotb.ai/blogs/claude-code-post-quantum-tls-downgrade/: "17 of 56 (30%) stripped default PQ key exchange; 12 of 20 (60%) on audit-prep prompts"

---

[All verified fixes & 1-command config auditor](../README.md)
