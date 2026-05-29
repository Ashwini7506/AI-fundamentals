# Chapter 25 — A2A Protocol + Multi-Agent Coordination

## The opening question

> *MCP gives agents a way to call tools. What about agent-to-agent communication? How do agents delegate tasks to each other, hand off context, and avoid talking past each other? What's Google's A2A protocol about, and is it just MCP for agents?*

A2A (Agent-to-Agent) is the **protocol layer for multi-agent systems** that emerged in 2024-2025. Where MCP standardized how AI talks to tools/data sources, A2A standardizes how AI talks to OTHER AI. **Get this layer right and your agents can collaborate, delegate, and form coordinated systems.** Get it wrong and your "multi-agent product" is just one big agent in a trench coat.

---

## Topic 25.1 — Why A2A matters

In 2026, multi-agent products are the next frontier. Cursor has multiple specialized agents. Lindy runs agent workflows. Salesforce Agentforce coordinates pipelines of agents. **All of these need a standard way for one agent to call another.**

Without a protocol:
- Each multi-agent system invents its own coordination scheme.
- Agents from different vendors can't talk to each other.
- Hand-offs between agents require custom integration code.

A2A solves this the same way MCP solved tool integration: **one protocol, many implementations.**

---

## Topic 25.2 — What A2A is (the architecture)

### The mental model

```
   ┌──────────────────┐         A2A          ┌──────────────────┐
   │  AGENT A         │  ←─── protocol ───→  │  AGENT B         │
   │  (Anthropic SDK) │                      │  (Google ADK)    │
   │  "Researcher"    │                      │  "Writer"        │
   └──────────────────┘                      └──────────────────┘
```

A2A defines:
- **Discovery** — how Agent A finds Agent B (registry of available agents).
- **Capability negotiation** — what Agent B can do, expected I/O.
- **Task hand-off** — Agent A submits a task to Agent B, gets result back.
- **State + context** — how shared context (auth, session, history) flows.
- **Streaming + async** — long-running tasks return progress updates.

Crucially: **A2A is vendor-neutral.** An Anthropic-SDK agent can call a Google-ADK agent over A2A without either knowing the other's internals.

---

## Topic 25.3 — Multi-agent coordination patterns

### The mnemonic — **HARD-MAP**

> **"Hierarchy, Assembly-line, Round-table, Delegate — Mesh, Auction, Peer."**

Seven patterns for how multiple agents can coordinate.

| Pattern | Shape | When to use |
|---|---|---|
| **H**ierarchy | Manager → workers | Clear top-down task decomposition |
| **A**ssembly line | A → B → C → D | Linear pipeline (research → write → review) |
| **R**ound-table | All agents discuss | Brainstorming, consensus |
| **D**elegate | Agent calls specialist | Specialist-on-demand (tax agent, legal agent) |
| **M**esh | All-to-all | Complex collaborative work |
| **A**uction | Bid for task | Many agents, pick best fit |
| **P**eer | Equal collaborators | Two agents critiquing each other |

### Worked examples

**Hierarchy:** Cursor's agent mode = manager agent that delegates to file-reading, code-writing, terminal-running sub-agents.

**Assembly line:** Lindy newsletter = research agent → drafter → editor → publisher.

**Delegate:** A general assistant calls a specialized "legal QA" agent only when legal questions come up.

**Peer:** Two reviewers giving feedback on the same draft, then a synthesizer combines.

---

## Topic 25.4 — Hand-off semantics (the part most teams get wrong)

When Agent A delegates to Agent B, what crosses the boundary?

**The mnemonic — TASCo**

> **"Task, Auth, State, Context"** — the four things in every hand-off.

| Letter | Element | What's transferred |
|---|---|---|
| **T** | **T**ask | The actual ask (with parameters / schema) |
| **A** | **A**uth | Who's the user; what scopes they have |
| **S** | **S**tate | Conversation state, prior turns, intermediate results |
| **Co** | **Co**ntext | System/org context; shared facts the receiving agent needs |

**Common failures:**
- **Lost auth.** Agent A authenticated as User X; Agent B does the work but logs as System. Audit trail breaks.
- **State leak.** Agent A's full history sent to Agent B; Agent B exposes private details.
- **Context implicit.** Agent A "obviously knows" something; Agent B doesn't have it. Hallucinations follow.
- **Re-entrancy.** Agent A delegates to B, B delegates back to A's tool — infinite loop or surprising side effects.

**Fix: define hand-off contracts explicitly.** Every hand-off has a declared schema for T/A/S/Co. PR review enforces it.

---

## Topic 25.5 — The decision: when to go multi-agent (and when NOT)

### The mnemonic — **MULT**

> **"Modularity, Use-case-isolation, Latency-budget, Team-org."**

Score 1-5; high score → multi-agent justified.

| Letter | Axis | Question |
|---|---|---|
| **M** | **M**odularity | Are tasks naturally separable into specialized agents? |
| **U** | **U**se-case isolation | Do different tasks need different system prompts / tools? |
| **L** | **L**atency budget | Do you have time for sequential agent calls? (multi-agent adds latency) |
| **T** | **T**eam org | Are different teams owning different agents? |

### Decision rules

```
Sum < 8  → single agent. Multi-agent is over-engineering.
Sum 8-12 → consider multi-agent for parts; single agent for rest.
Sum 13+  → multi-agent justified; design HARD-MAP topology.
```

### The trap

**Multi-agent looks impressive but adds latency, cost, debug surface.** Each agent handoff = ~1-3 sec extra latency. Each agent = its own system prompt, its own tool registry, its own failure modes. **A 5-agent pipeline can have 5x the failure modes of a single agent.**

**Default to single-agent.** Reach for multi-agent only when MULT score forces it.

---

## Tasks for this chapter

- [ ] **Task 25.1** — Memorize HARD-MAP, TASCo, MULT. *Time: 20 min.*
- [ ] **Task 25.2** — For Dakshin, score MULT. Justify whether to stay single-agent or go multi-agent. Document. *Time: 25 min.*
- [ ] **Task 25.3** — Pick a real multi-agent product (Cursor, Lindy, Devin). Identify which HARD-MAP pattern they use. Sketch the topology. *Time: 30 min.*
- [ ] **Task 25.4** — Read Google A2A protocol overview + one A2A implementation. *Time: 60 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know the 7 HARD-MAP patterns and one example each.
- [ ] I know what crosses a hand-off (TASCo).
- [ ] I score MULT before recommending multi-agent.
- [ ] I default to single-agent unless score forces multi.

---

## Self-check questions

1. What's the analogy between MCP and A2A?
2. Name the 7 HARD-MAP patterns and an example of each.
3. TASCo — what 4 things cross a hand-off, and what fails when each is missed?
4. Why is multi-agent often a trap?
5. For Dakshin, single or multi? Defend.

---

## Common interview questions

**Q: "When would you go multi-agent vs single-agent?"**

> *I score MULT — modularity, use-case isolation, latency, team org. Default to single-agent. Multi-agent justified only when score is 13+ out of 20. Each agent handoff adds 1-3 sec latency, multiplies system prompts to maintain, and multiplies failure modes. Multi-agent looks impressive in demos but is operational debt at scale. Concrete: for Dakshin (consumer voice, single use case), single-agent. For Cursor (autocomplete + chat + agent mode + indexer, separate teams own each), multi-agent justified. The line is real; don't cross it for fashion.*

**Q: "What's A2A and how is it different from MCP?"**

> *Same architectural philosophy, different concern. MCP standardizes how an AI agent talks to tools and data sources (N×M → N+M for tool integration). A2A standardizes how AI agents talk to OTHER AI agents — discovery, capability negotiation, task delegation, hand-off semantics. Think of it as: MCP = "USB-C for tools," A2A = "USB-C for agent collaboration." Google led A2A; ecosystem is forming. For a multi-agent product, you want both protocols in your stack.*

---

## CITED RESOURCES

1. Google A2A Protocol — https://a2aprotocol.org/
2. Anthropic — multi-agent design patterns — https://www.anthropic.com/research
3. Microsoft AutoGen multi-agent docs — https://microsoft.github.io/autogen/
4. CrewAI multi-agent patterns — https://docs.crewai.com/
5. Latent Space — multi-agent episodes
