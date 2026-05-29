# Unit 4 Project — Dakshin Agent System Design Doc

**Time:** Days 5–6 (~10–14 hrs across 2 days)
**Output:** `capstone/04-agent-system-design-doc.md` — the longest, most senior-PM-style artifact in the entire course.

---

## What you're building

A **complete Agent System Design Doc** for Dakshin's voice agent. Not a "we'll use LangChain." A doc that defines:

1. **Agent topology** — single-agent, multi-agent, or hybrid? Which HARD-MAP pattern?
2. **Layered architecture** — which combination of Skills + ADK + Orchestration?
3. **Skills registry** — every Dakshin skill with NSVDA scoring + AICL design patterns
4. **ADK choice** — Anthropic Agent SDK / OpenAI / Google ADK / Bedrock — VSCC scored
5. **Orchestration framework** (if needed) — LangGraph / CrewAI / AutoGen — picked with rationale
6. **A2A topology** (if multi-agent) — TASCo hand-off contracts
7. **Computer Use / Browser surface** (if any) — VIA-CHILDR defenses
8. **Sandbox plan** for code execution — NICEL scored
9. **Persistent / long-running design** — state machine + checkpointing + recovery
10. **Observability** — tracing, eval, debug pipeline (LangSmith / Langfuse / Helicone)
11. **Security & guardrails** — JIDS attack matrix + PROMPT-D defenses applied to the agent
12. **Cost forecast** — per-call + per-conversation + monthly at p50/p95 user volume

This is what an AI PM at Lindy, Cursor, Salesforce Agentforce, or Sierra ships in their Q1 plan. **You produce it across 2 days.**

---

## Why this matters

Dakshin without an agent system design = a chatbot that can do one thing per call. With one = an agent that can chain 3-7 actions, recover from failures, and coordinate multi-step tasks (Diwali bulk-order, family calendar sync, recurring monthly tasks).

The agent is **where Dakshin becomes a product, not a feature.** The design doc is where the choices that matter get committed before code is written.

---

## Real-world reference points

Study these as you draft:

- **Cursor's agent mode** — single agent + Claude Sonnet 4.6 + clever tool design
- **Lindy.ai workflows** — multi-agent assembly line for routine tasks
- **Salesforce Agentforce** — enterprise multi-agent, A2A + Bedrock
- **Devin (Cognition Labs)** — single long-running agent with checkpointing
- **Sierra customer support agents** — production multi-agent at scale
- **Sarvam-Swiggy voice ordering agent** — closest reference for Dakshin

---

## Deliverable structure

Your `04-agent-system-design-doc.md` must have these 12 sections.

### Section 1 — Topology decision (Ch 21)

Score MULT (Modularity, Use-case isolation, Latency, Team-org). Pick single-agent or multi-agent. Map to HARD-MAP pattern. Document rationale.

### Section 2 — Layered architecture (Ch 20)

Score STOC (Single-vs-multi, Tool richness, One-vendor vs portable, Control-flow complexity). Decide layer stack:

- [ ] Tools + MCP (always)
- [ ] Skills
- [ ] ADK (which?)
- [ ] Orchestration (which?)

### Section 3 — Skills registry (Ch 24)

8-15 Dakshin skills, each with full SKILL.md + NSVDA scoring. Include `process_diwali_bulk_order`, `morning_briefing`, `pay_monthly_bills`, `coordinate_family_event`.

### Section 4 — ADK choice (Ch 23)

VSCC scorecard. Primary ADK + secondary fallback. Code-shape sketch.

### Section 5 — Orchestration framework (if Section 2 calls for it) (Ch 22)

Pick from LangGraph / CrewAI / AutoGen / DSPy / Semantic Kernel. Justify with FAIRS scoring (Ch 22).

### Section 6 — A2A topology (if multi-agent) (Ch 25)

Define every hand-off with TASCo contract. Document agent registry, capability negotiation, error-handling-on-handoff.

### Section 7 — Computer Use / Browser surface (Ch 26)

If Dakshin needs to operate any UI without API (e.g., booking via a portal): VIA-CHILDR plan. Otherwise: document why no Computer Use needed.

### Section 8 — Sandbox plan (Ch 27)

For any tool that runs code (e.g., user wants Dakshin to compute their EMI, expense splits): NICEL scoring + EDMR pick + TRACE defenses.

### Section 9 — Persistent / long-running design (Ch 29)

Which Dakshin tasks are long-running (e.g., "remind me every morning at 7 to check soil moisture")? Define state machine, checkpoint strategy, recovery behavior.

### Section 10 — Observability (Ch 30)

Logging strategy, eval pipeline, debug-replay capability. Pick tool (LangSmith vs Langfuse vs Helicone vs Arize). Define alerting thresholds.

### Section 11 — Security & guardrails (Ch 28 + Ch 12)

Apply JIDS + PROMPT-D from Unit 2 to the agent surface. Plus agent-specific security: tool-permission scoping, audit trail, kill switch.

### Section 12 — Cost forecast

Per-call cost (with all layers), per-conversation cost (typical 2-min Dakshin call ~3-5 LLM calls), monthly cost at 100K and 1M conversations. Include caching savings + agent loop overhead.

---

## Grading rubric (out of 60, pass = 42)

| # | Section | Excellent (5) | Pass (3) | Fail (0) |
|---|---|---|---|---|
| 1 | Topology decision | MULT scored, HARD-MAP justified | Picked one, weak rationale | "We'll use multi-agent" |
| 2 | Layered architecture | STOC scored, layer stack diagram | Picked layers | "We'll use LangChain" |
| 3 | Skills registry | 8-15 skills with full SKILL.md + NSVDA | 5-7 skills, partial | <5 skills |
| 4 | ADK choice | VSCC scored, sketch code | Picked one | "We'll use Anthropic SDK" |
| 5 | Orchestration | FAIRS scored OR explicit "not needed" reason | Picked one | "We'll use LangGraph because" |
| 6 | A2A | TASCo contracts per handoff (or N/A) | Some handoffs documented | Hand-waved |
| 7 | Computer Use | VIA-CHILDR or explicit not-needed reason | Mentioned briefly | Not addressed |
| 8 | Sandbox | NICEL + EDMR + TRACE for any code-running tools | Some defense | None |
| 9 | Persistent design | State machine + checkpoint + recovery | Mentioned | "We'll figure it out" |
| 10 | Observability | Tool picked + traces + eval + alerts | Tool picked | "We'll add later" |
| 11 | Security | JIDS attack set + PROMPT-D defenses + agent scoping | Some defenses | Hand-waved |
| 12 | Cost forecast | Per-call/conv/month at p50/p95 | Approximate | None |

**Non-negotiable rows for capstone progression:** #1, #2, #11, #12. The rest are scored but won't gate Day 7.

---

## How to attack across 2 days

### Day 5 (~5-7 hrs)

- **Hour 1 — Ch 21** (single vs multi-agent) → Section 1
- **Hour 2 — Ch 22** (orchestration) → Section 5
- **Hour 3-4 — Skill registry expansion (Ch 24 redux)** → Section 3 (8-15 full SKILL.md files; this is the densest hour)
- **Hour 5 — Ch 28** (product patterns + security) → Sections 7, 11
- **Hour 6 — Ch 29** (persistent agents) → Section 9
- **Hour 7 — Ch 30** (observability) → Section 10

### Day 6 (~5-7 hrs)

- **Hour 1-2** — Sections 2, 4, 6 (architecture + ADK + A2A)
- **Hour 3** — Section 8 (sandbox)
- **Hour 4** — Section 12 (cost forecast — show the math)
- **Hour 5-6** — Synthesis: read end-to-end, tighten contradictions, fix gaps
- **Hour 7** — Final commit; stretch goal below

---

## Stretch goal (Day 6 if time)

Build a working **toy Dakshin agent** in code:
- Anthropic Agent SDK or LangGraph (your choice)
- 3 real tools (e.g., set_alarm, send_whatsapp, query_catalog mock)
- 1 Skill (process_morning_briefing)
- Wire to a CLI you can interact with

Even a 2-hour toy demonstrates you can ship the architecture you've designed. **This is interview gold.**

---

*The 12 sections are interview-grade. Carry this artifact to every AI PM interview. Most candidates have nothing close to it.*
