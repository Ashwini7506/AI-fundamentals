# Chapter 27 — Code Execution Sandboxes

## The opening question

> *Coding agents like Cursor and data-analysis agents like Code Interpreter run code on the fly. Where does that code execute? What's a sandbox, why does every serious agent need one, and what do PMs decide at this layer?*

Code execution sandboxes are **the layer that lets agents safely run untrusted code.** Without sandboxes, an agent that "writes and runs Python" is a security nightmare. With sandboxes — E2B, Daytona, Modal, Replit Agent runtime — agents can run real code in isolated environments, on demand, at scale. **Get this layer right and your agent can do real work** (run analyses, test fixes, transform data). Get it wrong and one prompt injection drops your database.

---

## Topic 27.1 — Why sandboxes are mandatory for code-running agents

### The threat

Without a sandbox, code execution = arbitrary code execution. Examples of what goes wrong:

- Agent generates `os.system('rm -rf /')` and runs it.
- Agent's code reads your `.env` file with API keys.
- Agent's code makes network calls to attacker-controlled URLs.
- Agent's code consumes infinite memory or CPU, takes down your server.

A sandbox isolates the code execution from your real systems. **Filesystem access is restricted. Network access is gated. Memory and CPU are capped. The blast radius is bounded.**

### The trap

PMs sometimes assume "we'll just review the code before running." That doesn't scale. Agents run thousands of code blocks per day. Manual review = bottleneck. **Sandboxing is the only viable answer for agentic code execution at scale.**

---

## Topic 27.2 — The 4 major sandbox providers

### The mnemonic — **EDMR**

> **"E2B, Daytona, Modal, Replit"**

| Provider | Approach | Best for |
|---|---|---|
| **E**2B | Cloud sandboxes via API; per-call container | Agentic data analysis, Code Interpreter clones |
| **D**aytona | Persistent dev environments for agents | Long-running coding sessions |
| **M**odal | Serverless container compute | Custom + scaled workloads |
| **R**eplit Agent runtime | Replit's agent-flavored sandbox | Replit-native agent products |

### The capability matrix

| Feature | E2B | Daytona | Modal | Replit |
|---|---|---|---|---|
| Per-call cold-start latency | Fast (~500ms) | Fast (warm pool) | Medium (~1-3s) | Fast |
| Persistent state between calls | ❌ ephemeral | ✅ persistent | configurable | ✅ persistent |
| GPU support | ✅ | ✅ | ✅ | limited |
| Network policy controls | ✅ | ✅ | ✅ | ✅ |
| Cost model | Per-second | Per-hour | Per-second | Per-tier |
| Best fit | Code Interpreter, data analysis | Coding agents (Cursor-like) | Custom heavy compute | Replit ecosystem |

---

## Topic 27.3 — The 5 sandbox properties PMs care about

### The mnemonic — **NICEL**

> **"Network, Isolation, Cold-start, Egress, Limits"**

| Letter | Property | Why it matters |
|---|---|---|
| **N** | **N**etwork policy | Can the sandbox reach the internet? Specific URLs only? Nothing? |
| **I** | **I**solation | What's the boundary — container, VM, gVisor microVM? |
| **C** | **C**old-start | How fast does a fresh sandbox spin up? (matters for UX) |
| **E** | **E**gress controls | Can data leave the sandbox? PII redaction at the boundary? |
| **L** | **L**imits | CPU / RAM / disk / time caps |

### Decision rules

```
Tight network policy needed (e.g., medical, financial)
  → E2B with allowlist; or Modal with VPC routing.

Persistent state across agent turns (long coding session)
  → Daytona or Modal with volumes.

Cold-start latency-critical (interactive UX)
  → E2B (fast warm pool) or Replit (warm dev environments).

Heavy compute / GPU needs
  → Modal (best GPU access) or E2B with GPU pool.

Audit + compliance critical
  → Modal (enterprise SOC 2) or vendor with VPC support.
```

---

## Topic 27.4 — Defense layers (specific to code sandboxes)

### The mnemonic — **TRACE**

> **"Time-limit, Resource-cap, Audit-log, Code-scan, Egress-filter"**

| Letter | Defense | What it does |
|---|---|---|
| **T** | **T**ime limits | Hard cap on runtime per execution (30s, 5min, etc.) |
| **R** | **R**esource caps | RAM, CPU, disk, file count |
| **A** | **A**udit log | Every code execution logged with input + output |
| **C** | **C**ode scan | Pre-execution scan for known dangerous patterns (`os.system`, network calls to suspicious domains) |
| **E** | **E**gress filter | Outbound network restricted to allowlist |

---

## Tasks for this chapter

- [ ] **Task 27.1** — Memorize EDMR and NICEL and TRACE. *Time: 20 min.*
- [ ] **Task 27.2** — For ONE of OutX's existing agents (or a hypothetical Dakshin agent that does math/calculations), decide: do you need a sandbox? Which one? Score with NICEL. *Time: 30 min.*
- [ ] **Task 27.3** — Try E2B's free tier — spin up a sandbox, run code, observe latency + isolation. *Time: 45 min.*
- [ ] **Task 27.4** — Write a 1-page sandboxing policy: which agents get sandboxes, which don't, what defenses apply, audit trail. *Time: 30 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know why sandboxes are mandatory for code-running agents.
- [ ] I can name EDMR (4 sandbox providers).
- [ ] I score with NICEL (5 properties).
- [ ] I have TRACE (5 defense layers) on every code-running agent.

---

## Self-check questions

1. Why isn't "we'll review the code first" a viable defense?
2. EDMR — name the 4 providers and one strength of each.
3. NICEL — what does each letter measure?
4. TRACE — which is most often skipped in practice?
5. When does an agent NOT need a sandbox?

---

## Common interview questions

**Q: "How would you safely run code an AI agent generates?"**

> *Sandbox it. Pick a provider based on NICEL — network policy, isolation level, cold-start, egress controls, resource limits. For interactive UX (Code Interpreter clones), E2B is the default. For persistent coding sessions (Cursor-like), Daytona. For heavy compute, Modal. Then layer TRACE defenses: time limits, resource caps, audit log, pre-execution code scan for dangerous patterns, egress allowlist. Skip any of these and you have a security incident waiting. The PM call: budget for sandbox infra from Day 1; don't ship code-running agents on raw `eval()`.*

---

## CITED RESOURCES

1. E2B — https://e2b.dev/
2. Daytona — https://daytona.io/
3. Modal — https://modal.com/
4. Replit Agent — https://replit.com/agent
5. OpenAI Code Interpreter docs — https://platform.openai.com/docs/assistants/tools/code-interpreter
6. Anthropic on tool security — https://docs.anthropic.com/en/docs/agents/
