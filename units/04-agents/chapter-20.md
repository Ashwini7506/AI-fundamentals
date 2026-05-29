# Chapter 20 — Skills vs ADKs vs Orchestration: the Layered Architecture Decision

## The opening question

> *Anthropic has Skills. Anthropic has Agent SDK. LangChain has LangGraph. CrewAI exists. Google has ADK and A2A. Why do all these things exist? Aren't they doing the same job? When do I use which — and what gets me fired if I pick wrong?*

This is the chapter that frames every later chapter in Unit 4. **It's the most important architecture decision a senior AI PM makes when shipping an agentic product.** Get the layering right and your product is portable, debuggable, and shippable. Get it wrong and you're either locked into one vendor forever or drowning in framework abstraction overhead.

---

## Why this layering is a PM problem (and the trap most teams fall into)

Most teams pick one tool — *"we use LangChain"* or *"we're a Claude shop, we use Anthropic's SDK"* — and stop thinking. **That's the trap.** These tools live at *different layers* of an agent system. Treating them as substitutes is like asking *"do we use SQLite or Postgres or AWS RDS?"* — those aren't substitutes, they're at different layers (database engine vs hosted database vs cloud platform).

The senior PM job: **understand the layers, pick what's right at each layer, and document the architecture so engineering can build, debug, and migrate.**

---

## Topic 20.0 — First, what ARE Skills, ADKs, and Orchestration? (a plain-language intro)

Before stacking them as layers, let's nail what each one actually is, why it exists, and the tradeoffs of using it.

---

### Skills — packaged workflow bundles, lazy-loaded

**Plain definition.** A Skill is a **named bundle** containing: instructions (prompt content), helper scripts (Python / TS), reference files (templates, sample data), and the tools the bundle uses. Stored as a folder (Anthropic) or managed package (OpenAI Custom GPTs / Google ADK Skills). The model loads each skill's **metadata only** at startup; the **full content** loads only when the model picks the skill for a specific task.

**Why it exists — the problem it solves.**

Without Skills, agents face two bad choices:

1. **Stuff every workflow's instructions into the system prompt.** 30 workflows × ~500 tokens each = 15,000 tokens of system prompt on every call. Cost explodes; the "lost in the middle" problem destroys quality (Ch 16).
2. **Hard-code workflow routing in your code.** Your engineers maintain branching logic — *"if user wants refund, run these 6 tools in this order; if it's a return, these 4."* Brittle, hard to update, doesn't compose.

Skills fix both. The model auto-routes based on natural-language matching against skill descriptions; only the relevant skill's content is loaded per call. **Token cost goes from ~15K/call to ~500/call baseline + ~1,500 when a skill matches.**

**Concrete example.**

Dakshin has a "process_diwali_bulk_order" skill — a folder with:
- A SKILL.md describing when to use it ("Use when user wants to place multiple orders for Diwali across categories")
- Tools the skill uses (find_product, place_order, split_payment)
- A confirmation message template
- Reference data on which categories have stock during festivals

When a user says *"Diwali ke liye sweets, drinks, aur dry fruits order karo,"* the model recognizes the skill applies, loads its full content + tools, executes the workflow, completes.

**Tradeoffs.**

| ✅ Helps when | ❌ Adds overhead when |
|---|---|
| Multi-step workflows with stable shapes | One-shot tasks (just use the prompt) |
| Many workflows in one product (>5) | Single workflow product |
| Different workflows need different reference data | All workflows share context |
| Cost matters at scale (lazy-loading is the killer feature) | Prototype / one-off |
| Workflows are reusable across users | Each task is unique |

**The trap:** wrapping every tool as a Skill. **A tool ≠ a Skill.** Tools are atomic. Skills are multi-step bundles. Don't conflate.

---

### ADKs (Agent Development Kits) — the vendor-native agent runtime

**Plain definition.** An **ADK** is a vendor-shipped SDK that runs the agent loop natively. You initialize an agent with model + tools + skills + system prompt, call `agent.run(prompt)`, and the SDK handles the entire loop — model calls, tool execution, state per agent, retries, prompt caching, structured outputs. Major ADKs in 2026: **Anthropic Agent SDK, OpenAI Agents SDK, Google ADK, AWS Bedrock Agents.**

**Why it exists — the problem it solves.**

Before ADKs, you'd write the agent loop yourself:

```python
# the bad old way
while not done:
    response = client.messages.create(model=..., tools=tool_schemas, ...)
    if response.tool_calls:
        for tc in response.tool_calls:
            result = run_tool(tc.name, tc.args)
            messages.append({"role": "tool", ...})
    else:
        done = True
```

Plus you'd reimplement: prompt caching logic, structured-output enforcement, parallel tool calls, retry-on-error, MCP integration, session state, telemetry hooks. **80% of the engineering work is generic.** Every product reimplements it.

ADKs ship all of that natively. Your code becomes:

```python
# with Anthropic Agent SDK
result = client.agents.run(
    model="claude-sonnet-4-6",
    system=DAKSHIN_PROMPT,
    tools=tool_schemas,
    skills=["./skills/process_refund/", ...],
    cache_system=True,        # prompt caching ON
    max_iterations=10,
    messages=[{"role": "user", "content": "..."}],
)
```

You skip 80% of the boilerplate AND get vendor-native features (Anthropic's prompt caching at 90% off; OpenAI's Realtime API integration; Google's A2A native support).

**Concrete example.**

Cursor's "Agent mode" runs on Anthropic Agent SDK under the hood. They get tool calling, MCP integration, prompt caching, parallel calls — all maintained by Anthropic. Cursor's PM team focuses on tool design and UX, not on rewriting the agent loop.

**Tradeoffs.**

| ✅ Helps when | ❌ Adds overhead when |
|---|---|
| Building any production agent | Pure prototype / research |
| Want vendor-native features (caching, parallel calls, Skills, Realtime) | You need vendor-neutral abstraction (use orchestration framework instead) |
| Single-vendor product is fine | You commit to multi-vendor at runtime (use orchestration on top) |
| Speed-to-ship matters | You want maximum control / custom protocols |

**The trap:** treating ADKs as substitutable for orchestration frameworks. ADKs run **one agent in one vendor's world.** They don't coordinate multiple agents across vendors. That's orchestration's job.

---

### Orchestration frameworks — multi-agent coordination + vendor portability

**Plain definition.** An **orchestration framework** sits ABOVE ADKs. It coordinates **multiple agents** (potentially on different ADKs / vendors) into topologies — graphs, hierarchies, assembly lines, peer-review loops. Provides explicit state machines, checkpointing, human-in-the-loop checkpoints, vendor-neutral abstraction, and complex control flow (branching, retries, conditional routing). Major frameworks in 2026: **LangGraph, CrewAI, AutoGen, DSPy, Semantic Kernel, LlamaIndex Workflows.**

**Why it exists — the problem it solves.**

ADKs run **one agent in one vendor's world.** That's enough for a chatbot or a single-task agent. But once you need:

- **Multiple specialized agents** (researcher → drafter → reviewer → publisher)
- **Vendor portability** (route some tasks to Claude, others to GPT)
- **Stateful long-running workflows** (a 4-hour task that survives server restarts)
- **HITL approval gates** (pause for human review at key checkpoints)
- **Complex branching** (if eval fails, retry with different model)

— your single-agent ADK can't express it. You either build all that yourself, OR you use an orchestration framework.

**Concrete example.**

Lindy's daily morning newsletter runs **4 agents in sequence** via LangGraph:
1. **Research agent** (Claude Sonnet) — gathers daily news from sources.
2. **Draft agent** (Claude Sonnet) — writes the newsletter.
3. **Review agent** (GPT-5 for diversity) — critiques + edits.
4. **Publish agent** (deterministic; not LLM) — pushes to email.

LangGraph manages: state passed between agents (typed), checkpoint after each node (so a server restart resumes cleanly), HITL gate before publish, error handling per node. Without LangGraph, this is several thousand lines of custom orchestration code.

**Tradeoffs.**

| ✅ Helps when | ❌ Adds overhead when |
|---|---|
| Multiple specialized agents | Single agent (just use the ADK) |
| Need vendor portability across Claude / GPT / Gemini | Single-vendor commitment is fine |
| Long-running workflows with checkpointing | Sub-second latency (orchestration adds 100-300ms tax) |
| HITL gates required | Fully autonomous workflows |
| Complex control flow (branches, retries, loops) | Linear simple sequences |

**The trap:** adding orchestration when single-agent + ADK would have shipped. **The framework tax** is real — 5-layer debug stacks, framework-specific abstractions, learning curve for new engineers, latency overhead.

---

### Why all three layers exist (and don't substitute for each other)

Now here's the punchline that the rest of this chapter builds on:

```
   QUESTION                                  ANSWERED BY
   ─────────                                 ───────────
   What multi-step workflows can the         SKILLS
   model reach for?                          (Layer 1)

   How does ONE agent loop, manage state,    ADK
   and use vendor-native features?           (Layer 2)

   How do MULTIPLE agents coordinate         ORCHESTRATION
   with deterministic guarantees and         (Layer 3)
   portability?
```

**Each layer answers a different question.** They compose.

Most products only need 1-2 of the three layers. **Default: pick the smallest stack that solves your problem.** That's the framing for the rest of this chapter.

---

## Topic 20.1 — The 3-layer architecture (the mental model)

### The mnemonic — **SAO**

> **"Skills, ADKs, Orchestration"** — three layers, each owns a different concern.

```
   ┌─────────────────────────────────────────────────────────────────────┐
   │                                                                     │
   │   LAYER 3 — ORCHESTRATION (vendor-neutral, multi-agent)             │
   │   ┌─────────────────────────────────────────────────────────────┐   │
   │   │ LangGraph / CrewAI / AutoGen / DSPy / Semantic Kernel        │   │
   │   │ Owns: graph topology, multi-agent coordination, state mgmt,  │   │
   │   │       human-in-the-loop checkpoints, vendor portability      │   │
   │   └─────────────────────────────────────────────────────────────┘   │
   │                              ▲                                      │
   │                              │ wraps                                │
   │                              ▼                                      │
   │   LAYER 2 — ADKs (vendor-specific agent SDKs)                       │
   │   ┌─────────────────────────────────────────────────────────────┐   │
   │   │ Anthropic Agent SDK / OpenAI Agents SDK / Google ADK /       │   │
   │   │ AWS Bedrock Agents                                           │   │
   │   │ Owns: agent loop, tool calling, state per agent, native      │   │
   │   │       vendor features (caching, parallel calls, etc.)       │   │
   │   └─────────────────────────────────────────────────────────────┘   │
   │                              ▲                                      │
   │                              │ uses                                 │
   │                              ▼                                      │
   │   LAYER 1 — SKILLS (vendor-native capability bundles)               │
   │   ┌─────────────────────────────────────────────────────────────┐   │
   │   │ Anthropic Skills / OpenAI Custom GPTs+Assistants /           │   │
   │   │ Google ADK Skills / vendor-shipped capability packages       │   │
   │   │ Owns: workflow-level reusable bundles (instructions +        │   │
   │   │       tools + reference files), lazy-loaded                  │   │
   │   └─────────────────────────────────────────────────────────────┘   │
   │                              ▲                                      │
   │                              │ which use                            │
   │                              ▼                                      │
   │   FOUNDATION — TOOLS + MCP                                          │
   │   ┌─────────────────────────────────────────────────────────────┐   │
   │   │ Atomic functions (Ch 10) and MCP servers (Ch 11)             │   │
   │   └─────────────────────────────────────────────────────────────┘   │
   │                                                                     │
   └─────────────────────────────────────────────────────────────────────┘
```

**Read top-down or bottom-up:**

- **Bottom up:** atomic tools (one job each) → grouped into Skills (workflow bundles) → invoked via an ADK (vendor-native agent runtime) → composed by Orchestration (multi-agent, multi-vendor).
- **Top down:** orchestration coordinates multiple agents → each agent runs on an ADK → which loads relevant skills → which call tools.

**The senior PM call is choosing which layers your product actually needs.** Not every product needs all four layers. A simple chatbot needs Tools + ADK only. A multi-agent enterprise system might need all four.

---

## Topic 20.2 — Why each layer exists (the concerns, separated)

### Layer 1 — Skills: package what's reusable and named

**Concern owned:** packaging a multi-step workflow + its instructions + its reference data + the tools it uses, into a single named bundle. Lazy-loaded by description match.

**Why it exists.** Without skills, you either bloat your system prompt with every workflow's instructions (expensive, slow, lost-in-the-middle problem) OR maintain complex routing in your code. Skills let the model auto-route based on natural-language matching, with content loaded only when relevant.

**Vendor flavors.** Anthropic Skills (filesystem-based folders), OpenAI Custom GPTs / Assistants (managed platform), Google ADK Skills (Python packages). All three solve the same conceptual problem differently.

**Detailed in:** Ch 24 (Skills + Capability Libraries).

---

### Layer 2 — ADKs (Agent Development Kits): the vendor-native agent runtime

**Concern owned:** the agent loop itself — *"call tool, get result, decide next step, loop until done."* Plus state management within one agent, vendor-native features (prompt caching, parallel tool calls, structured outputs, vision), and the model-routing per call.

**Why it exists.** You *could* roll the agent loop yourself with raw API calls — but you'd reimplement what every vendor now ships natively. ADKs save 80% of the agent-loop engineering work and give you native access to vendor-only optimizations.

**Vendor flavors.**
- **Anthropic Agent SDK** — `agents.run(model, prompt, tools, mcp_servers, ...)`. First-class Skills + MCP integration.
- **OpenAI Agents SDK** — released 2025. First-class Custom GPTs, Assistants, Realtime integration.
- **Google ADK** — released 2025. Tightly integrated with Vertex AI, Gemini, A2A protocol.
- **AWS Bedrock Agents** — multi-vendor models on AWS infra.

**Detailed in:** Ch 23 (ADKs comparison).

---

### Layer 3 — Orchestration frameworks: vendor-neutral, multi-agent, complex topology

**Concern owned:** running **multiple agents** in coordinated topologies — graphs, hierarchies, loops with branching, human-in-the-loop checkpoints, stateful long-running workflows, cross-agent memory, and **vendor-neutral abstractions** so you can swap models without rewriting agent logic.

**Why it exists.** ADKs are great for one agent. Orchestration is great for *systems* of agents. If your product is "research agent → writer agent → reviewer agent → publisher agent" with state passed between them, you want orchestration. If your product is "switch from Claude to GPT next quarter without rewriting," you want orchestration's abstraction layer.

**Vendor flavors.**
- **LangGraph** (LangChain) — graph-based, stateful, checkpointable. Most popular for serious multi-agent.
- **CrewAI** — opinionated "crew of specialized agents" abstraction. Easier to start, less flexible.
- **AutoGen** (Microsoft) — research-flavored, conversational multi-agent.
- **Semantic Kernel** (Microsoft) — enterprise-flavored, .NET-friendly.
- **DSPy** (Stanford) — programming-paradigm flavor; treats prompts as compilable artifacts.
- **Llamaindex Workflows** — workflow-engine flavor, less agent-centric.

**Detailed in:** Ch 22 (Orchestration Frameworks Deep Dive).

---

### Why the layers don't substitute for each other

- **Skills can't substitute for an ADK.** Skills are *capability bundles*. They don't run an agent loop. The ADK does that.
- **An ADK can't substitute for orchestration.** ADKs run *one agent in one vendor's world*. They don't coordinate multiple agents across vendors.
- **Orchestration can't substitute for Skills.** Orchestration manages multi-agent topology. It doesn't package reusable workflow bundles.

**Each layer answers a different question:**

| Layer | Question it answers |
|---|---|
| Tools (foundation) | *What atomic actions can the model take?* |
| Skills (Layer 1) | *What multi-step workflows can the model invoke?* |
| ADK (Layer 2) | *How does ONE agent loop, manage state, and use vendor-native features?* |
| Orchestration (Layer 3) | *How do MULTIPLE agents coordinate, with portability across vendors?* |

---

## Topic 20.3 — When each layer wins (the decision matrix)

### The mnemonic — **STOC**

> **"Single agent, Tools simple, One vendor, Cheap iteration"** — score each axis 1-5 to decide layer mix.

| Letter | Axis | Question | Low score → | High score → |
|---|---|---|---|---|
| **S** | **S**ingle vs multi-agent | One agent, or multiple coordinating? | Single | Many specialized agents |
| **T** | **T**ool / workflow simplicity | Atomic tool calls, or rich workflows? | Atomic | Multi-step packaged workflows |
| **O** | **O**ne vendor vs many | Locked to Anthropic, or need portability? | One | Many vendors |
| **C** | **C**omplexity of control flow | Simple loop, or graph with branches/checkpoints? | Linear | Graph + state + HITL |

### The decision rules

```
S=1, T=1, O=1, C=1 → just Tools + ADK. Skip Skills, skip Orchestration.
                      Example: simple chatbot, single feature, Claude only.

S=1, T=high, O=1   → Tools + Skills + ADK.
                      Example: voice agent (Dakshin) with 8-12 named workflows.

S=high, O=1        → Tools + Skills + ADK + light Orchestration.
                      Example: Cursor, Lindy — several specialized agents on one vendor.

S=high, O=high     → Tools + Skills + ADK + heavy Orchestration (LangGraph).
                      Example: enterprise product with research/writer/reviewer agents,
                      portability across Claude/GPT/Gemini.

C=high (any S/O)   → Orchestration mandatory.
                      Example: long-running workflow with HITL approval,
                      checkpointable state, conditional re-tries.
```

### The skeletal scorecard

```
PRODUCT: __________________________

S Single vs multi-agent   ___ / 5    notes: ____________________
T Tool/workflow richness  ___ / 5    notes: ____________________
O One-vendor vs portable  ___ / 5    notes: ____________________
C Control-flow complexity ___ / 5    notes: ____________________

LAYER STACK:
[ ] Tools + MCP (always)
[ ] Skills              ← if T ≥ 3
[ ] ADK (which?)        ← always; pick vendor based on O score
[ ] Orchestration       ← if S ≥ 3 OR O ≥ 3 OR C ≥ 4

VENDOR ADK CHOICE: ____________________________________
ORCHESTRATION CHOICE: _________________________________
RATIONALE: ____________________________________________
```

### Worked examples

**Example 1 — Dakshin (consumer voice agent).**

| Axis | Score | Why |
|---|---|---|
| S | 1 | Single agent (the voice assistant) |
| T | 4 | Multi-step workflows: bulk-order, bill-pay, reminder-chain |
| O | 2 | Mostly Anthropic, may add Sarvam locally |
| C | 2 | Linear: listen → tool → reply |

**Stack: Tools + Skills + Anthropic Agent SDK.** No orchestration. No multi-agent. Skills handle the rich workflows; the SDK handles the loop.

**Example 2 — Cursor IDE.**

| Axis | Score | Why |
|---|---|---|
| S | 4 | Several specialized agents (autocomplete, chat, agent mode, indexer) |
| T | 4 | Rich tools (file ops, terminal, search, edit) |
| O | 3 | Multiple vendors for different tasks |
| C | 4 | Branching control: think mode, verification, retry |

**Stack: Tools + Skills + multiple ADKs (Claude for Agent mode, GPT for fast tab) + light Orchestration.**

**Example 3 — Enterprise legal research platform.**

| Axis | Score | Why |
|---|---|---|
| S | 5 | Researcher agent + reviewer agent + summarizer agent + cite-checker agent |
| T | 5 | Heavy workflows per practice area |
| O | 5 | Enterprise customers demand vendor portability |
| C | 5 | Long-running, checkpointable, HITL approval at decision points |

**Stack: Tools + Skills + Anthropic Agent SDK (or Google ADK if customer is on Vertex) + LangGraph for orchestration.**

---

## Topic 20.4 — Failure modes per layer (and the PM-side fix)

### The mnemonic — **WAVE-O**

| Letter | Failure | Layer |
|---|---|---|
| **W** | **W**rong layer chosen (orchestration when ADK was enough) | Architecture |
| **A** | **A**bstraction overhead (LangChain wrapping LangGraph wrapping LangSmith — debug nightmare) | Layer 3 |
| **V** | **V**endor lock from skipping orchestration when you needed it | Layer 2 / 3 boundary |
| **E** | **E**xploding skill registry (50 skills, model picks wrong) | Layer 1 |
| **O** | **O**ver-engineering (built A2A multi-agent for what was a single-agent problem) | Layer 3 |

### Per-failure fix

- **Wrong layer chosen.** Re-run STOC scorecard before architecture commit. Document the choice in the AI PRD.
- **Abstraction overhead.** Pick the *thinnest* layer that solves the problem. Don't pile abstractions.
- **Vendor lock.** If your O-score is ≥ 3, orchestration is mandatory from Day 1.
- **Exploding skill registry.** Cap skills at ~12 per agent. Group by domain. Use namespacing.
- **Over-engineering.** Start with smallest stack that fits. Add layers only when symptoms force it.

---

## Tasks for this chapter

- [ ] **Task 20.1** — Memorize SAO (3 layers) and STOC (decision axes). Flashcards. *Time: 15 min.*
- [ ] **Task 20.2** — Score Dakshin with STOC. Confirm the recommended layer stack. Document. *Time: 20 min.*
- [ ] **Task 20.3** — Pick 2 real AI products you use (Cursor, Lindy, Notion AI, etc.). Score each with STOC and infer their likely layer stack. *Time: 30 min.*
- [ ] **Task 20.4** — For your current company / OutX, write a 1-paragraph architecture POV: which layers does the product currently use, which is missing, what would you add and why. *Time: 30 min.*

**Total chapter time: ~1.5 hours.** This chapter sets the architecture frame for all of Unit 4.

---

## PM checklist

- [ ] I can recite SAO and explain what each layer owns.
- [ ] I can score any product with STOC and recommend the layer stack.
- [ ] I know the WAVE-O failure modes and which layer each lives at.
- [ ] I have a documented architecture POV for my product.

---

## Self-check questions

1. Skills, ADKs, Orchestration — explain in one sentence what each one owns.
2. Why aren't they substitutes for each other?
3. STOC: name each axis and what a high score pushes toward.
4. For a single-vendor consumer chat product, what's the minimum viable stack?
5. For an enterprise multi-agent system requiring vendor portability, what's the stack?
6. What's the over-engineering trap, and how do you avoid it?

---

## Common interview questions on this chapter

**Q: "Walk me through your architecture for an agentic product."**

> *I think in 3 layers. Foundation = atomic tools and MCP servers (the "what can the agent do" surface). Layer 1 = Skills (named workflow bundles, lazy-loaded by description match — the "library of reusable procedures"). Layer 2 = ADK (vendor-native agent SDK that runs the loop and exposes vendor-specific features like prompt caching). Layer 3 = orchestration framework (vendor-neutral, multi-agent, stateful — only added when single-agent + ADK isn't enough). I score every product on SAO/STOC: single vs multi-agent, tool/workflow richness, vendor portability needed, control-flow complexity. The score tells me which layers I actually need. Most products I've shipped need only foundation + ADK. Some need Skills. Few need orchestration. Picking the smallest stack that solves the problem is the senior PM call.*

**Q: "When would you NOT use LangGraph?"**

> *When my product is single-agent on one vendor. Adding LangGraph means abstraction overhead, an extra dependency, and a debug surface I don't need. The right tool there is the vendor's own ADK. I'd reach for LangGraph when (a) I'm running multiple specialized agents in a graph topology, (b) I need vendor portability across Claude/GPT/Gemini, (c) I have long-running stateful workflows with HITL checkpoints, or (d) I'm migrating between vendors and want the abstraction layer to insulate me. Otherwise it's premature.*

**Q: "Why are Skills different from tools?"**

> *Tools are atomic — one function, one job. Skills are workflow bundles — instructions + multiple tools + reference data, packaged with a name and a description, lazy-loaded by description match. Same conceptual relationship as a function vs a library. You compose tools INSIDE skills. Skills are the unit of reusable capability; tools are the unit of action. Senior product call: stop trying to put all 30 capabilities into the system prompt or as 30 atomic tools — package the multi-step workflows as Skills and let the model lazy-load them.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Anchor reading

1. **Anthropic — "Building effective agents"**
   - https://www.anthropic.com/research/building-effective-agents
   - Required. The architecture frame.

2. **Anthropic Agent SDK docs**
   - https://docs.anthropic.com/en/docs/agents/

3. **OpenAI Agents SDK docs**
   - https://platform.openai.com/docs/guides/agents

4. **Google ADK docs**
   - https://google.github.io/adk-docs/

### 🎯 Orchestration frameworks

5. **LangGraph** — https://langchain-ai.github.io/langgraph/
6. **CrewAI** — https://docs.crewai.com/
7. **Microsoft AutoGen** — https://microsoft.github.io/autogen/
8. **DSPy** — https://dspy.ai/
9. **Semantic Kernel** — https://learn.microsoft.com/en-us/semantic-kernel/

### 🎯 Strategic commentary

10. **Latent Space — agent-architecture episodes**
    - https://www.latent.space/

11. **Eugene Yan — agent patterns**
    - https://eugeneyan.com/writing/llm-patterns/

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Anthropic "Building effective agents" | 60 min |
| 🔥 First | Anthropic Agent SDK overview | 30 min |
| 🔥 First | LangGraph quickstart | 30 min |
| Day 5 | Google ADK + OpenAI Agents SDK overview | 45 min total |
| Day 5 | CrewAI quickstart | 30 min |
| Background | DSPy intro | 30 min |
