<!-- readme-summary: Isolate ChatGPT Dots email workflows with a dedicated @dotmail.com address and draft-only Customize > Behavior rules -->
# Isolate ChatGPT Dots email workflows with Dotmail and draft-only rules

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT).

**Checked on:** OpenAI Help Center (Dotmail & Controller Policy) and OpenAI ChatGPT Learn (Dots Controls), 2026-12-10, rechecked 2026-12-14

## What goes wrong

Connecting a full primary Gmail or Outlook inbox to a proactive AI assistant on day one gives it broad visibility across private threads. If an outbound instruction is too loose or a sender gets added to a thread unexpectedly, one unwanted auto-reply can expose confidential details. On the other extreme, manually copying and pasting threads into chat every morning eats up time.

## Fix

Isolate email triage inside ChatGPT Dots using three documented boundaries before granting direct inbox access:

1. **Create a dedicated Dotmail address (`@dotmail.com` or `@workspace.dotmail.com`):** Giving your dot its own email address does not require connecting Gmail or Outlook and does not expose the rest of your inbox. If your dot can receive email from other people, their replies and attachments go to its inbox, and you can ask it to read them or use them for a task you already gave it. A reply by itself does not start a new task or give your dot permission to send an email. Forward the thread to your dot alone for a private reply: only you get the reply, and names and addresses in the forwarded text do not add anyone to the reply.
2. **Keep replies in draft-only mode:** Automatic action review checks every external step against your instructions, permissions, and custom rules. Asking your dot to draft replies does not grant permission to send them.
3. **Define explicit who, what, and when rules in Customize > Behavior:** Write a narrow scope rule and review or pause recurring schedules anytime in **Activity** and **Scheduled**.

### Copy-paste Behavior scope rule

```text
# ChatGPT Dots -> Customize -> Behavior
Scope: Inbox Triage
Identity: Handle only mail sent or forwarded to my @dotmail.com inbox.
Sender: Accept instructions strictly from my verified account email.
Triage: Group urgent client requests and flag billing terms.
Output: Draft plain English replies for my manual review.
Schedule: Deliver one morning summary at 08:30 local time.
Boundary: Never auto-send, delete messages, or share attachments.
```

### Verification checklist

1. Forward one non-sensitive thread to your `@dotmail.com` address alone so only your verified account receives the response.
2. Confirm the dot produces a draft reply rather than sending an outbound message directly.
3. Open **Activity** and **Scheduled** in the desktop app to verify timing, destination, and 1-click pause controls.

## Source

- https://help.openai.com/en/articles/20001732-set-up-and-use-your-dots-email: "Your dot can have its own email address. Email it a task, forward it a thread or attachment, or CC it on a conversation you'd like help with. You don't need to connect your Gmail or Outlook inbox."
- https://help.openai.com/en/articles/20001732-set-up-and-use-your-dots-email: "Your dot can read what you forward. Giving it an email address doesn't give it access to the rest of your inbox."
- https://help.openai.com/en/articles/20001732-set-up-and-use-your-dots-email: "If your dot can receive email from other people, their replies and attachments go to its inbox. You can ask your dot to read them or use them for a task you've already given it. A reply by itself doesn't start a new task or give your dot permission to send an email."
- https://help.openai.com/en/articles/20001732-set-up-and-use-your-dots-email: "If you forward that same thread to your dot alone, only you get the reply. Names and addresses in the forwarded text don't add anyone to the reply."
- https://learn.chatgpt.com/docs/dots/controls: "Before your dot takes an action that could affect your accounts or share information, an automatic review checks it against your instructions, permissions, custom rules, and built-in safety requirements."
- https://learn.chatgpt.com/docs/dots/controls: "Give ongoing instructions a clear scope: who can take part, what should happen, and when. Asking your dot to draft replies doesn't give it permission to send them."
- https://learn.chatgpt.com/docs/dots/controls: "Open the sidebar and select Customize > Behavior"
- https://help.openai.com/en/articles/20001728-controller-policy: "Background research can look for helpful information between conversations, but cannot send emails, make changes in your apps or control your computer or browser."

---

[All verified fixes & 1-command config auditor](../README.md)
