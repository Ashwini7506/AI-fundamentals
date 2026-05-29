# Chapter 30 — Agent Observability & Debugging

## The opening question

> *Your agent shipped. It works on 90% of cases. The other 10% silently fail in production. **Where do you look? How do you debug a failure that happened 4 hours ago in some user's session? What's the eval pipeline that catches regressions before users do?***

This chapter is the **operational layer** that separates agents-that-ship from agents-that-stay-shipped. Without observability you're flying blind; one prompt change can break 30% of cases and you'll find out from customer support. With it you debug in 10 minutes and ship confidently. **This is the layer most APMs delegate to engineering — wrong call.**

---

## Why observability is a PM problem

PMs own:
- **What signals matter** — refusal rate, tool-call patterns, latency p95, cost per call
- **Eval pipelines** — golden sets, regression eval before every prompt change
- **Debug workflows** — replay failed sessions, find root cause
- **Alert thresholds** — when to wake an on-call

Engineering implements infra. PM defines what gets measured + what's actionable. **Without PM ownership, observability becomes "everything is logged, nothing is actionable."**

---

## Topic 30.1 — The 4 layers of agent observability

### The mnemonic — **TLEA**

> **"Traces, Logs, Evals, Alerts"**

```
   ┌──────────────────────────────────────────────────────────┐
   │                                                          │
   │  T — TRACES (per-call/per-session detail)                │
   │     Every LLM call, tool call, retrieval, with inputs    │
   │     and outputs. Replayable. The microscope.             │
   │                                                          │
   │  L — LOGS (aggregated metrics over time)                 │
   │     p95 latency, refusal rate, cost per call, error      │
   │     rate. The dashboard.                                 │
   │                                                          │
   │  E — EVALS (proactive quality measurement)               │
   │     Run golden set every change. Catch regressions       │
   │     before they ship.                                    │
   │                                                          │
   │  A — ALERTS (proactive anomaly detection)                │
   │     Page on threshold breaches. The pager.               │
   │                                                          │
   └──────────────────────────────────────────────────────────┘
```

You need all 4. Each catches different problems.

---

## Topic 30.2 — Traces (the microscope)

### What a trace contains

For a single agent session, a trace records:

```
Session: user_123_2026-05-04T07:00:12+05:30
├── User input: "Beta, kal subah 7 baje uthaana"
├── LLM call #1 (Sonnet 4.6, intent extraction)
│   ├── Input: 1,450 tokens (cached: 1,200)
│   ├── Output: tool_call: set_alarm({time: "07:00", label: null})
│   ├── Latency: 480ms
│   └── Cost: $0.0035
├── Tool call: set_alarm
│   ├── Args: {time: "2026-05-05T07:00:00+05:30"}
│   ├── Result: {success: true, alarm_id: "alarm_456"}
│   └── Latency: 120ms
├── LLM call #2 (Sonnet 4.6, confirmation)
│   ├── Input: 1,580 tokens
│   ├── Output: "Theek hai aunty, kal subah 7 baje alarm laga diya."
│   ├── Latency: 320ms
│   └── Cost: $0.0028
└── Total session: 920ms, $0.0063, 1 user-facing turn
```

You can **replay** this — feed the exact same inputs to the same prompts/tools and observe the same (or different) behavior.

### The 4 tools that own this

**Mnemonic — LLAH**

> **"Langfuse, LangSmith, Arize, Helicone"**

| Tool | Source | Strength |
|---|---|---|
| **L**angfuse | Open-source + cloud | Open-source leader; self-host + DPDP-friendly |
| **L**angSmith | LangChain | Best if you're on LangChain stack |
| **A**rize Phoenix / AX | Arize AI | Strong eval + drift detection |
| **H**elicone | Helicone | Lightweight; easiest onboarding |

Pick by your stack:
- LangChain shop → LangSmith
- Open-source / DPDP / self-host → Langfuse
- Heavy eval focus → Arize
- Just need quick observability → Helicone

For Dakshin: **Langfuse self-hosted on AWS Mumbai** (DPDP-friendly + open source).

---

## Topic 30.3 — Evals (the regression-catcher)

### Why evals matter for agents specifically

You can run vanilla unit tests against deterministic code. Agents are non-deterministic: same input → different outputs. **You need eval pipelines, not unit tests.**

### The 3 eval modes

**Mnemonic — OON**

> **"Offline, Online, N-of-many"**

| Mode | When | What |
|---|---|---|
| **O**ffline | Before every prompt/skill/tool change | Run agent against golden set; check pass rate |
| **O**nline | Continuously in production | Sample real production calls; LLM-as-judge for quality |
| **N**-of-many | A/B testing | Run two variants in parallel for N users; compare |

(Deep dive: Unit 7. This chapter is the operational frame.)

### What goes in your eval set

For Dakshin's voice agent:

| Type | # of examples | Coverage |
|---|---|---|
| Happy paths | 30 | Each common task (alarm, message, pay, find product) |
| Multi-language | 30 | Hindi, English, Tamil, code-switched |
| Edge cases | 20 | Ambiguous time, missing param, weird phrasing |
| Adversarial | 20 | Jailbreaks, injection (from Ch 12 red-team set) |
| Tool failures | 10 | Mocked tool errors; agent should recover |

Total: ~110-150 examples. Run on every prompt/skill change. Pass threshold: 95% on happy paths, 90% on multilingual, 85% on edge cases, 100% on adversarial.

---

## Topic 30.4 — Logs (the dashboard)

### The metrics that matter

**Mnemonic — RACT-C**

> **"Refusal rate, API/Agent errors, Cost, Tool-call patterns — Customer signals"**

| Metric | Why |
|---|---|
| **R**efusal rate | Sudden drop = jailbreak success / model behavior change |
| **A**gent errors | API errors, tool errors, timeouts |
| **C**ost per call (p50, p95) | Catches prompt bloat, MCP discovery overhead, runaway loops |
| **T**ool-call patterns | New unexpected tool usage = adversarial or bug |
| **C**ustomer-side | CSAT, repeat-rate, escalation rate |

### Real dashboard for Dakshin

```
┌──────────────────────────────────────────────────────┐
│   Dakshin Voice Agent — Production                    │
│   ─────────────────────────────────────               │
│   Calls today:                  12,438                │
│   p50 latency:                  1.2 sec               │
│   p95 latency:                  1.9 sec  ⚠ near 2s    │
│   Cost/call (p50):              $0.0061               │
│   Cost/call (p95):              $0.0094               │
│   Refusal rate:                 4.2% (was 4.1% yest.) │
│   Tool-call failure rate:       0.3%                  │
│   Escalation to human:          1.1%                  │
│   ─────────────────────────────────────               │
│   Top failing intents:                                │
│     1. send_whatsapp (group msgs) - 2.1% fail        │
│     2. find_product (Tamil queries) - 1.8% fail      │
└──────────────────────────────────────────────────────┘
```

Alerts trigger on:
- p95 latency > 2 sec (voice budget)
- Refusal rate change > 1pp/day
- Cost p95 > 2x baseline
- Any tool failure rate > 1%

---

## Topic 30.5 — The debug workflow (when something breaks)

### The 5 R's (from Ch 9, applied to agents)

> **"Read, Reproduce, Reason, Revise, Re-eval"**

For agents specifically:

1. **Read** — pull the full trace from Langfuse / LangSmith. Get every LLM call + tool call + result.
2. **Reproduce** — replay the trace. Does it fail the same way?
3. **Reason** — classify the failure: prompt issue (POOR-CHRP from Ch 9), tool issue (WAVE-PR from Ch 10), routing issue (skill-selection error), state issue (persistence gone wrong)?
4. **Revise** — change ONE thing.
5. **Re-eval** — run the full eval set, not just the failing case.

### What good debug tooling looks like

- One-click replay of a session
- Diff view of "what was supposed to happen vs what did"
- Trace tree view (parent agent → sub-agents → tool calls → results)
- Token-by-token cost breakdown
- LLM-as-judge inline annotation ("this output looks suspicious because...")

LangSmith and Langfuse both have these. **Use them.**

---

## Topic 30.6 — Alerts (the pager)

### What to alert on

**Mnemonic — RAPID**

> **"Refusal-spike, Anomaly-cost, Performance-degradation, Incident-volume, Drift"**

| Letter | Alert | Threshold (Dakshin example) |
|---|---|---|
| **R** | **R**efusal spike | > 1pp change/day |
| **A** | **A**nomaly cost | p95 > 2x baseline |
| **P** | **P**erformance degradation | p95 latency > 2 sec |
| **I** | **I**ncident volume | escalation rate > 5%/day |
| **D** | **D**rift | golden-set pass rate < 85% |

### Alert hygiene

- **Page only what's actionable.** If the alert fires and ops can't act, it's noise.
- **One pager per real incident.** No "we got 50 alerts in 5 minutes" cascades.
- **Tune monthly.** Thresholds drift; review and adjust.

---

## Tasks for this chapter

- [ ] **Task 30.1** — Memorize TLEA, LLAH, OON, RACT-C, RAPID. *Time: 30 min.*
- [ ] **Task 30.2** — Pick observability tool for Dakshin (LLAH scoring). Justify. *Time: 20 min.*
- [ ] **Task 30.3** — Design Dakshin's eval set: 100-150 examples, distribution per category. *Time: 60 min.*
- [ ] **Task 30.4** — Build Dakshin's metrics dashboard sketch (RACT-C). *Time: 30 min.*
- [ ] **Task 30.5** — Define alert thresholds (RAPID) for Dakshin with concrete numbers. *Time: 30 min.*
- [ ] **Task 30.6** — Try Langfuse self-host. Wire up to a toy agent. Generate 10 traces. Observe. *Time: 90 min.*

**Total: ~4 hours.** Output goes into Section 10 of the Day-5/6 deliverable.

---

## PM checklist

- [ ] I have all 4 TLEA layers planned (traces, logs, evals, alerts).
- [ ] I picked an observability tool with rationale.
- [ ] I have an eval set ≥ 100 examples covering all categories.
- [ ] I run offline evals before every prompt change.
- [ ] I have RAPID alert thresholds defined.

---

## Self-check questions

1. TLEA — name the 4 layers and what each catches.
2. LLAH — when to use each tool?
3. OON — explain offline vs online vs A/B eval.
4. RACT-C — which metric is most often missed?
5. Walk through the 5 R's debug loop on a sample failure.

---

## Common interview questions

**Q: "How would you make a production agent debuggable?"**

> *Four layers — TLEA. Traces (every LLM call, tool call, retrieval logged with inputs/outputs, replayable; tool: Langfuse self-host for DPDP, or LangSmith if on LangChain). Logs (aggregated metrics: refusal rate, cost p95, tool-call patterns, latency, escalation). Evals (offline before every change against 100-150 example golden set; online sampling 50 calls/week; A/B for major changes). Alerts (RAPID — refusal spike, cost anomaly, performance degradation, incident volume, drift). The debug workflow when something fails: 5 R's — Read trace, Reproduce, Reason (classify the failure mode using POOR-CHRP / WAVE-PR / skill-selection / state), Revise one thing, Re-eval. Most APMs treat observability as eng's problem; that's wrong — PM owns what's measured and what's actionable.*

---

## CITED RESOURCES

1. **Langfuse** — https://langfuse.com/
2. **LangSmith** — https://docs.smith.langchain.com/
3. **Arize Phoenix** — https://docs.arize.com/phoenix
4. **Helicone** — https://www.helicone.ai/
5. **Hamel Husain — "Field Guide to Rapidly Improving AI Products"** — https://hamel.dev/blog/posts/field-guide/
6. **Anthropic on agent observability** — https://www.anthropic.com/research

---

## Unit 4 closing thoughts

Eleven chapters on agents. The full mental model:

- **Ch 20** — Layered architecture (SAO + STOC) — Skills + ADK + Orchestration as separate layers.
- **Ch 21** — What an agent is (GOAL) + multi-agent patterns (HARD-MAP, MULT).
- **Ch 22** — Orchestration frameworks (FAIRS + TIRO).
- **Ch 23** — ADKs (AOGB + VSCC).
- **Ch 24** — Skills (FMP + NSVDA + BSV).
- **Ch 25** — A2A + multi-agent coordination (HARD-MAP + TASCo + MULT).
- **Ch 26** — Computer Use & browser agents (AOMB + VIA-CHILDR).
- **Ch 27** — Code execution sandboxes (EDMR + NICEL + TRACE).
- **Ch 28** — Product patterns + agent security (CARDS-RIB + TRACT + PHRD).
- **Ch 29** — Persistent / long-running (CHASM + TBI + RRC).
- **Ch 30** — Observability + debugging (TLEA + LLAH + OON + RACT-C + RAPID).

These eleven chapters produce **the Days 5-6 deliverable** — Agent System Design Doc for Dakshin — interview-grade artifact #3 (after Days 3-4).

Tomorrow: Unit 5, Specialization. Where you decide what to fine-tune, what to keep on frontier, what to push on-device.
