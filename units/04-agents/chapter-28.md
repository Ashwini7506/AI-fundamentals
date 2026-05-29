# Chapter 28 — Agentic Product Patterns + Sandboxing & Security

## The opening question

> *I've seen agents in code, in browsers, in voice, in customer support. **What are the actual product patterns that ship in 2026, and what's the agent-specific security model?***

This chapter ties Unit 4 to product reality. **The 8 product patterns** that dominate agentic AI in 2026 + the **security model** specific to agents (separate from prompt-level security in Ch 12). Get this and you can map any new "agentic" product into a known pattern in 30 seconds.

---

## Topic 28.1 — The 8 agentic product patterns

### The mnemonic — **CARDS-RIB**

> **"Coding, Assistant, Research, Decisioning, Support — Robotic-process, Inbox, Browse"**

| Pattern | Pattern owner | Real example | Killer features |
|---|---|---|---|
| **C**oding agent | dev tools | Cursor agent mode, Devin, Claude Code | Codebase search, terminal, edit, test |
| **A**ssistant agent | consumer / prosumer | ChatGPT agent, Lindy, Dakshin | General task delegation, voice |
| **R**esearch agent | knowledge work | Perplexity Deep Research, You.com | Multi-step web/RAG, citations |
| **D**ecisioning agent | back-office | Salesforce Agentforce, Sierra | High-stakes decisions with HITL |
| **S**upport agent | customer experience | Intercom Fin, Sierra, Decagon | Multi-channel support, escalation |
| **R**obotic process | enterprise | UiPath AI agents, Automation Anywhere | RPA + LLM hybrids; legacy software |
| **I**nbox agent | productivity | Lindy email, Superhuman AI | Email triage, draft, schedule |
| **B**rowse agent | task automation | Anthropic Computer Use, OpenAI Operator | UI-driven actions on any web app |

### Real-world fit per pattern

**Coding:** Cursor's "Agent mode" launched late 2024; uses Claude Sonnet 4.6 + tool calling for file ops, terminal, search. **Devin (Cognition Labs)** is hierarchical: manager + workers. Claude Code is Anthropic's official CLI agent.

**Assistant:** Lindy's killer pattern is "set up an agent that does X every morning." Dakshin is consumer voice flavor. ChatGPT in agent mode for individual users.

**Research:** Perplexity Deep Research runs an agent loop over the web, gathering 30+ sources, citing each. You.com similar.

**Decisioning:** **Salesforce Agentforce** processes 1000s of customer cases/day with explicit HITL on decisions over a threshold. **Sierra** at $4B+ valuation is decisioning + support.

**Support:** **Intercom Fin** ($300M+ ARR) — AI-first customer support. Escalates to human when confidence is low.

**RPA:** UiPath's AI agents do "log into legacy SAP, copy this data, paste into Excel" — RPA workflows + LLM judgment.

**Inbox:** Lindy's email agents triage inbound, draft replies for review, auto-schedule meetings.

**Browse:** Anthropic Computer Use, OpenAI Operator (web-only managed virtual browser), MultiOn — UI-driven actions where APIs don't exist.

### Mapping Dakshin

Dakshin is primarily an **Assistant agent** (consumer voice) with elements of **Inbox agent** (WhatsApp triage in Pro version) and **Browse agent** (only if you ever have to interact with portal-only services).

---

## Topic 28.2 — Per-pattern design rules (what each pattern teaches)

### Coding agents — design rules

- **Sandbox EVERY code execution** (Ch 27).
- **Edit-then-test loop** — never let code reach a user/repo without test pass.
- **Diff-based UX** — show what changed, let user accept/reject.

### Assistant / Voice agents — design rules

- **Confirmation gates on irreversible actions** (UPI pay, send-WhatsApp).
- **Latency under 2 sec p99 or it dies.**
- **Voice-first UX patterns** — say what you're doing, ask before doing.

### Research agents — design rules

- **Citations are non-negotiable.**
- **Distinguish "found" vs "couldn't find"** — never bullshit.
- **Source diversity** — check multiple sources before claiming.

### Decisioning agents — design rules

- **Explicit confidence display.**
- **HITL escalation thresholds** (auto-decide < $X; HITL > $X).
- **Audit trail mandatory** — every decision logged with reasoning.

### Support agents — design rules

- **Smooth human handoff** — context transfers cleanly.
- **CSAT proxy metric** — measure resolution + satisfaction together.
- **Refusal gracefully** — "I'll connect you to a human" beats hallucination.

### RPA agents — design rules

- **Idempotency** — replays don't duplicate.
- **Schema validation** at every step (legacy systems break weirdly).
- **Recovery from partial failures.**

### Inbox agents — design rules

- **Drafts, not auto-sends** for high-stakes messages.
- **Rules + AI hybrid** — let users define hard rules.
- **Priority scoring** — agent reads everything, surfaces top 5.

### Browse agents — design rules

(Already covered in Ch 26's VIA-CHILDR — keep that frame.)

---

## Topic 28.3 — Agent-specific security model

Ch 12 covered prompt-level adversarial defense. Agents add **new attack surface** beyond prompts:

### The 5 agent-specific threats

**Mnemonic — TRACT**

> **"Tool privilege escalation, Runaway loop, Adversarial environment, Capability override, Tenant leakage"**

| Letter | Threat | Example |
|---|---|---|
| **T** | **T**ool privilege escalation | Agent jailbroken; tries to call admin tools it shouldn't have |
| **R** | **R**unaway loop | Agent enters infinite loop; consumes all budget |
| **A** | **A**dversarial environment | Page agent reads contains hidden instructions (indirect injection from Ch 12) |
| **C** | **C**apability override | Skill description claims more than the tool actually does; agent over-trusts |
| **T** | **T**enant leakage | Multi-tenant agent surfaces Customer A's data in B's session |

### Per-threat defense

**T — Tool privilege escalation.**
- **Capability scoping** at runtime — agent can only call tools its current auth allows.
- **Server-side validation** — every tool call re-checks permissions.
- **Audit trail** — log every tool call with auth context.

**R — Runaway loop.**
- **Iteration cap** (default 10-25 from Ch 21).
- **Cost cap** per session.
- **Time cap** per session.
- **Repetition detector** — if agent calls same tool with same args 3+ times, halt.

**A — Adversarial environment.**
- **Input separation** at every boundary (user input, document content, web content).
- **Output filter** for known exfil patterns.
- **Sandbox** untrusted content (Ch 27).

**C — Capability override.**
- **Capability registry** — single source of truth for what each tool/skill actually does.
- **Description vs implementation audit** — run periodically to catch drift.
- **Dry-run mode** — agent says what it WOULD do; user approves.

**T — Tenant leakage.**
- **Strict tenant scoping** at retrieval (Ch 14, Glean's ACL inheritance).
- **Per-call auth context** — never share state across sessions.
- **PII redaction** at every boundary.

---

## Topic 28.4 — The agent kill switch (the operational defense)

Production agents can fail in ways that pre-deployment testing misses. **Every production agent needs a kill switch.**

### The mnemonic — **PHRD**

> **"Pause, Halt, Roll-back, Drain"**

| Letter | Action |
|---|---|
| **P** | **P**ause (per-user or globally) — stop new requests; queue them |
| **H** | **H**alt (immediate) — kill in-flight; stop accepting |
| **R** | **R**oll-back — revert to previous prompt/skill/tool version |
| **D** | **D**rain — let in-flight finish but stop accepting new |

### The ops requirement

The kill switch should:
- Be one-command (Slack bot, dashboard button, CLI).
- Not require eng-on-call.
- Have clear "who can pull it" policy (PM + sr eng + on-call).
- Be tested quarterly. **If you've never tested rollback, it doesn't work.**

For Dakshin: a Slack `/dakshin halt` command + 30-second rollback path is the minimum bar.

---

## Topic 28.5 — Real incidents per pattern (what bites which pattern)

### Coding agents that bit (real)

- **Devin / Cursor early bugs** — agents stuck in loops, edited unrelated files, deleted tests. Fix: better iteration caps + diff approval UX.
- **Replit Agent code execution** — sandbox escape attempts found in public code that the agent ran.

### Decisioning agents that bit

- **iTutor Group hiring AI (2023)** — automatic age-based rejection. Bias-audit failure. EEOC settlement $365K.

### Support agents that bit

- **Air Canada chatbot** — hallucinated refund. Court ruling.
- **DPD chatbot** — role drift to swearing.

### Browse / Computer Use that bit

- Various — browser agents clicking wrong buttons, navigating to login walls, getting stuck.

### Research agents — the Gemini incident

- **Gemini "racially diverse Nazi" image generation (Feb 2024)** — bias-mitigation overcorrection. Pulled image gen for weeks.

**The pattern:** every agent pattern has its own failure modes. Per-pattern design rules (Topic 28.2) + per-threat defenses (Topic 28.3) + kill switch (Topic 28.4) = the production-grade stack.

---

## Tasks for this chapter

- [ ] **Task 28.1** — Memorize CARDS-RIB, TRACT, PHRD. *Time: 25 min.*
- [ ] **Task 28.2** — Map Dakshin to its primary CARDS-RIB pattern + 1-2 secondary. Document. *Time: 15 min.*
- [ ] **Task 28.3** — For Dakshin, run TRACT scoring. Document defense for each threat. *Time: 45 min.*
- [ ] **Task 28.4** — Design Dakshin's kill switch — PHRD with concrete operational steps. Half-page. *Time: 30 min.*
- [ ] **Task 28.5** — Pick 3 real production agents (Cursor, Sierra, Lindy). For each: pattern + likely failure mode + likely defense. *Time: 45 min.*

**Total: ~2.5 hours.** Output goes into Sections 7, 11 of the Day-5/6 deliverable.

---

## PM checklist

- [ ] I know CARDS-RIB and can map any agent product to a pattern.
- [ ] I know per-pattern design rules.
- [ ] I know TRACT — agent-specific threats.
- [ ] I have a PHRD kill-switch design for any agent in production.

---

## Self-check questions

1. CARDS-RIB — name the 8 patterns and one example each.
2. TRACT — which threat is most often missed?
3. Why do agents need security beyond prompt-level (Ch 12)?
4. PHRD — design a kill switch for Dakshin.
5. Which patterns are highest-stakes? Lowest?

---

## Common interview questions

**Q: "What product patterns dominate agentic AI in 2026?"**

> *Eight patterns — CARDS-RIB. Coding (Cursor, Devin, Claude Code), Assistant (Lindy, Dakshin, ChatGPT agent mode), Research (Perplexity Deep Research), Decisioning (Salesforce Agentforce, Sierra), Support (Intercom Fin, Decagon), Robotic-process (UiPath), Inbox (Lindy email, Superhuman), Browse (Anthropic Computer Use, OpenAI Operator). Each has its own design rules — coding agents need sandboxing + diff UX; voice/assistant agents need sub-2-sec latency + confirmation gates; decisioning agents need explicit HITL thresholds. The senior PM call is mapping a new product idea into one of these patterns in 30 seconds — that's how you reason about architecture and risk efficiently.*

**Q: "How would you secure a production agent?"**

> *Three layers beyond prompt-level (PROMPT-D from Ch 12). Layer 1 — TRACT threats: tool privilege escalation (capability scoping at runtime + server-side validation), runaway loop (iteration/cost/time caps + repetition detector), adversarial environment (sandboxing untrusted content), capability override (capability registry + description-vs-impl audit), tenant leakage (strict scoping + per-call auth). Layer 2 — kill switch (PHRD): pause/halt/rollback/drain, one-command, tested quarterly. Layer 3 — operational (continuous red-team, anomaly monitoring, audit trail). The senior PM signal: I name agent-specific threats, not just prompt-level ones.*

---

## CITED RESOURCES

1. Anthropic — "Building effective agents"
2. Cursor blog — agent mode design
3. Lindy.ai blog — workflow patterns
4. Sierra AI on customer support agents
5. Salesforce Agentforce docs
6. AI Incident Database — https://incidentdatabase.ai/
7. OWASP LLM Top 10 — https://owasp.org/www-project-top-10-for-large-language-model-applications/
