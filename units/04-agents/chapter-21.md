# Chapter 21 — What is an Agent + Multi-Agent Patterns

## The opening question

> *"Agent" is the most overused word in AI in 2026. Cursor calls itself an agent. Lindy is an agent platform. Devin is an agent. Sarvam-Swiggy ships voice agents. **What actually IS an agent, when does it stop being one, and when do you need MORE than one?***

This is the foundational chapter for Unit 4. **Get the agent definition right** and every later chapter (orchestration, A2A, observability) makes sense. **Get it wrong** and you ship "agentic" features that are really just chatbots with tool calls, miss the architectural opportunities, and lose to competitors who actually built agents.

---

## Why this chapter exists (and why most APMs skip it)

Most APMs treat "agent" as a marketing word. Senior PMs treat it as a **specific architectural pattern with measurable properties.** The difference shows up in interviews when someone asks *"what makes your product an agent?"* — APMs flounder; senior PMs answer in 30 seconds.

This chapter gives you that 30-second answer + the framework to know when one agent isn't enough.

---

## Topic 21.1 — What an agent actually is (the precise definition)

### The 4 properties — **GOAL**

> **"Goal-directed, Observation, Autonomy, Loop"**

An agent is a system that:

| Letter | Property | What it means |
|---|---|---|
| **G** | **G**oal-directed | Pursues a stated objective, not just one input → one output |
| **O** | **O**bservation | Takes in feedback from the environment (tool results, user replies) |
| **A** | **A**utonomy | Decides next steps itself; not pre-scripted |
| **L** | **L**oop | Iterates: think → act → observe → think... until done |

If a system has all 4 → it's an agent. Missing any → it's something simpler (chatbot, function, classifier, RAG app).

### Examples — what counts and what doesn't

| System | Goal | Observation | Autonomy | Loop | Agent? |
|---|---|---|---|---|---|
| ChatGPT vanilla chat | ❌ each turn independent | ❌ | ❌ | ❌ | ❌ NOT an agent |
| Notion AI Q&A (one-shot RAG) | ❌ | ✅ | ❌ | ❌ | ❌ Not an agent |
| Cursor's autocomplete | ❌ | ❌ | ❌ | ❌ | ❌ |
| Cursor's "Agent mode" | ✅ | ✅ | ✅ | ✅ | ✅ Yes |
| Lindy's email auto-reply flow | ✅ | ✅ | ✅ | ✅ | ✅ Yes |
| Devin (coding agent) | ✅ | ✅ | ✅ | ✅ | ✅ Yes |
| Sarvam-Swiggy voice ordering | ✅ | ✅ | ✅ | ✅ | ✅ Yes |
| Dakshin's voice agent | ✅ | ✅ | ✅ | ✅ | ✅ Yes |

**Key insight:** ChatGPT in vanilla chat mode is NOT an agent. ChatGPT in agent-mode (with tools, looping, goals) IS. Same model, different architecture wrapped around it. **The wrapper makes the agent, not the model.**

---

## Topic 21.1.5 — Workflow vs agent — the foundational distinction

Before going deeper, the question every senior PM eventually asks: *"my product has 5 steps and uses LLMs at each — is this an agent or a workflow?"*

Anthropic's *"Building Effective Agents"* paper makes this distinction precisely. Memorize it.

### The clean definition

> **WORKFLOW** = a system where LLMs are called at **predefined steps** in a **hard-coded sequence**. The **CODE** decides what runs next.
>
> **AGENT** = a system where the LLM **dynamically directs** its own actions and tool use. The **MODEL** decides what runs next.

**The dividing line is autonomy.** Workflows can use LLMs at every step and still be workflows. Agents let the model own the control flow.

### Three worked examples

**Example 1 — Linear workflow (NOT an agent):**

```python
def daily_report():
    data = fetch_data()                     # tool (deterministic)
    summary = llm.summarize(data)           # LLM call
    polished = llm.polish(summary)          # LLM call
    send_email(polished)                    # tool
```

Two LLM calls. Shared state. Goal-directed. **Still a workflow** — code decides the order. LLM is a step, not the conductor.

**Example 2 — Conditional workflow (still NOT an agent):**

```python
def triage_email(email):
    category = llm.classify(email)
    if category == "urgent":
        llm.draft_reply(email)
        notify_human()
    elif category == "spam":
        archive(email)
    else:
        log(email)
```

LLM classifies. Code's `if/else` decides what happens next. **Still a workflow.** The model decides ONE thing (the category); code decides everything else.

**Example 3 — Real agent:**

```python
client.agents.run(
    model="claude-sonnet-4-6",
    tools=[fetch_data, analyze, draft, send_email, lookup_account, ...],
    messages=[{"role": "user", "content": "Send today's report"}],
    max_iterations=10,
)
```

You give the agent a goal + a toolbox. **The model decides at every step:** "fetch first → analyze → I notice X is unusual, let me investigate via lookup_account → now draft → send." Same goal, different sequences on different runs. **This is an agent.**

### Mapped to GOAL (the 4-property test from Topic 21.1)

| Property | Workflow | Agent |
|---|---|---|
| **G**oal-directed | ✅ | ✅ |
| **O**bservation (reads tool results) | ✅ | ✅ |
| **A**utonomy (decides next steps) | ❌ — code decides | ✅ — model decides |
| **L**oop (iterates think-act-observe) | ❌ — linear or branching | ✅ |

**Only the last 2 properties differ.** Goal and observation are present in both. **Autonomy + loop is what makes an agent.**

### The 2026 reality: most "agent products" are workflows

Dirty secret of production AI: **most "multi-agent systems" you read about are actually multi-step workflows with LLMs at each node.** Lindy's newsletter? Workflow with LLM nodes (research → draft → review → publish — sequence fixed by LangGraph code). Most production LangGraph deployments? Workflow with LLM nodes. **The graph is fixed by code; the LLM doesn't choose its own traversal.**

True agents — where the model has wide autonomy over many steps — are rarer in production because they're harder to debug, harder to control, and unpredictable in cost. **Workflows ship; agents demo.**

### Chaining workflows vs chaining agents (the question Ashwini asked)

```
Multi-workflow chaining:
   Workflow A → output → Workflow B → output → Workflow C
   (code-orchestrated handoffs; predictable cost + behavior)

Multi-agent chaining:
   Agent A (decides what to do, including: "delegate to B")
       → Agent B (decides what to do, including: "ask C for help")
           → Agent C (decides what to do)
   (model-orchestrated; unpredictable cost + behavior)
```

If state transfers between two systems but **code** orchestrates the handoffs → multi-workflow. If a system **decides on its own** to invoke another → multi-agent.

### The 3 PM implications

1. **Workflows are predictable; agents are flexible.** For high-stakes (compliance, medical, finance), prefer workflow architecture even when LLMs do the work at each node. Predictability IS the feature.

2. **Agents are demo gold but production debt.** True agents shine in demos and break unpredictably at scale. Many products start as agents and quietly become workflows after the first incident.

3. **Hybrids win for most products.** A workflow with an *"agent escape hatch"* — a bounded step where the LLM gets autonomy over a small set of actions — captures most of the value with most of the predictability.

### For Dakshin

**The voice loop is workflow + bounded agent.** Outer flow is workflow (intent classification → tool selection → action → reply). The "tool selection + action" step has bounded agent autonomy. The model can pick from N tools and chain 1-3 calls; it can't go off-script for an hour.

This is the right architecture for a high-stakes consumer voice product where you need predictability + flexibility together.

### The decision sentence

> *"Workflows for predictability; agents for flexibility; hybrids for production. The dividing line is autonomy — who decides the next step?"*

Memorize this. It will come up in every senior interview that probes architecture.

---

## Topic 21.2 — The agent loop (the engine you've already seen)

The agent loop = same thing covered in Ch 10 Topic 10.1. To recap:

```
   USER GOAL                                                        
        │                                                           
        ▼                                                           
   ┌──────────────┐                                                
   │  REASON      │   ← model decides "what should I do next?"      
   │  ("I need to │                                                
   │   query the  │                                                
   │   catalog")  │                                                
   └──────┬───────┘                                                
          │                                                         
          ├── if goal complete → reply to user, exit                
          │                                                         
          ▼                                                         
   ┌──────────────┐                                                
   │  ACT         │   ← emit tool call                              
   │  (call       │                                                
   │   query_     │                                                
   │   catalog)   │                                                
   └──────┬───────┘                                                
          │                                                         
          ▼                                                         
   ┌──────────────┐                                                
   │  OBSERVE     │   ← read tool result                            
   │  (catalog    │                                                
   │   returned   │                                                
   │   3 SKUs)    │                                                
   └──────┬───────┘                                                
          │                                                         
          └─────────── loop back to REASON ──────────────           
```

Every agent runs this loop. ADKs (Ch 23) automate the engine. Orchestration frameworks (Ch 22) coordinate multiple loops together.

### What stops the loop (the exit conditions)

The loop exits when:
1. **Goal achieved** — model decides nothing more to do; replies to user.
2. **Iteration cap hit** — runtime cuts the loop after N steps (typical: 10-25). Prevents infinite loops.
3. **Cost cap hit** — accumulated cost crosses budget; runtime halts.
4. **Time cap hit** — clock crosses budget (e.g., 30 sec for voice).
5. **Hard error** — tool fails repeatedly; runtime escalates.

PM owns these caps. Set too low → premature exit. Set too high → runaway cost.

---

## Topic 21.3 — When ONE agent isn't enough (and what to do)

### Single-agent works for:

- One coherent task with one persona
- Linear workflows (research → write → reply)
- Simple branching
- Most consumer / simple-B2B products

### Single-agent breaks when:

- Tasks need different specialized personas (researcher vs writer vs reviewer)
- Different tasks need different LLMs (cheap fast for some, frontier for others)
- Different tasks have conflicting constraints (e.g., one needs creativity, one needs strict accuracy)
- Workload requires parallelism
- Long-running with clear stage handoffs

When any of these hit — **multi-agent** is the answer.

---

## Topic 21.4 — The 7 multi-agent patterns (HARD-MAP, deeper)

You met HARD-MAP in Ch 25. Here's the deeper map for picking patterns.

### The mnemonic — **HARD-MAP**

> **"Hierarchy, Assembly-line, Round-table, Delegate — Mesh, Auction, Peer"**

```
         Manager                 A → B → C → D            Agent A ⟷ Agent B
            │                                                    ⟷
        ┌───┼───┐                                               Agent C
        ▼   ▼   ▼                                  
       W1  W2  W3
   1 HIERARCHY               2 ASSEMBLY LINE          3 ROUND-TABLE
   (top-down)                (linear pipeline)       (group discussion)


   General → calls →                                Many bidders
   Specialist on                A ⇄ B               compete on
   demand                       (peer review)       single task

   4 DELEGATE                   5 PEER              6 AUCTION


            All-to-all
        connections (rare —
        usually too chatty)
   
   7 MESH (use with caution)
```

### Pattern 1 — Hierarchy (the manager-worker pattern)

**Shape:** Manager agent decomposes goal into subtasks; worker agents execute; manager synthesizes results.

**When it wins:** Complex goals that decompose cleanly. Coding agents (manager plans, workers code/test/review). Research agents (manager scopes, workers investigate, manager synthesizes).

**Real example:** **Devin (Cognition Labs)** — manager agent reads the user's task, breaks into steps, dispatches to specialist sub-agents (file ops, terminal, browser), synthesizes a PR.

### Pattern 2 — Assembly line (the pipeline pattern)

**Shape:** A → B → C → D, each agent passes forward.

**When it wins:** Linear workflows with clear stages. Content production (research → outline → draft → edit → publish).

**Real example:** **Lindy newsletter** — research agent → drafter → editor → publisher → analytics. Each is a specialized agent in a fixed sequence.

### Pattern 3 — Round-table (the discussion pattern)

**Shape:** Multiple agents discuss; one moderator synthesizes.

**When it wins:** Brainstorming, decision-making, consensus-building. Risk: chatty (cost balloons), inconclusive.

**Real example:** **AutoGen's GroupChat** — researcher, critic, devil's advocate, decider. Used for harder reasoning tasks.

### Pattern 4 — Delegate (the specialist-on-demand pattern)

**Shape:** General agent calls a specialist for specific sub-tasks.

**When it wins:** Most tasks handled by general agent; rare specialist-needed paths. Tax assistant calls "tax-law specialist agent" only when specific clauses come up.

**Real example:** **Sierra customer support** — general agent handles most queries; delegates to a "billing" sub-agent or "compliance" sub-agent when needed.

### Pattern 5 — Peer (the critique pattern)

**Shape:** Two agents review each other's work; or one drafts and one critiques.

**When it wins:** Quality-critical tasks. Code review (drafter + critic). Legal drafts (writer + auditor).

**Real example:** Many code-generation pipelines use this — Claude drafts, then a "code reviewer" agent (could be GPT for diversity) catches issues.

### Pattern 6 — Auction (the bid pattern)

**Shape:** Many candidate agents, system picks the best fit per task.

**When it wins:** Tasks vary, model strengths vary, you want optimal routing. Agent marketplace style.

**Real example:** Research stuff. Production rare except in agent registries.

### Pattern 7 — Mesh (the all-to-all pattern)

**Shape:** Every agent can call every other agent.

**When it wins:** Genuinely peer-collaborative tasks (rare).

**The trap:** mesh is usually over-engineering. Coordination cost balloons; debugging is brutal. **Use sparingly.**

---

## Topic 21.5 — The decision matrix

### The mnemonic — **MULT** (from Ch 25)

Score 1-5 for your product:

| Letter | Axis | Question |
|---|---|---|
| **M** | **M**odularity | Are tasks naturally separable into specialized agents? |
| **U** | **U**se-case isolation | Different tasks need different system prompts / tools? |
| **L** | **L**atency budget | Have time for sequential agent calls? Multi-agent adds latency. |
| **T** | **T**eam org | Different teams owning different agents? |

### Decision rules

```
Sum < 8   → SINGLE-AGENT. Multi-agent is over-engineering.
Sum 8-12  → SINGLE-AGENT for most; consider sub-agents for parts.
Sum 13+   → MULTI-AGENT justified. Pick HARD-MAP pattern.
```

### Worked example — Dakshin

| Axis | Score | Why |
|---|---|---|
| M | 1 | Single voice assistant; tasks aren't naturally separable |
| U | 2 | Most tasks (alarm/payment/order) share the same persona |
| L | 1 | Voice latency budget is brutal — multi-agent dies here |
| T | 1 | Single-team product |

**Sum: 5. Single-agent.** No question.

### Worked example — Cursor IDE

| Axis | Score | Why |
|---|---|---|
| M | 4 | Autocomplete, chat, agent mode, indexer all separate |
| U | 4 | Different prompts and tool sets per surface |
| L | 3 | Some sub-second, some can take 30+ sec |
| T | 4 | Different teams own each surface |

**Sum: 15. Multi-agent justified.** They use multiple agents in production.

---

## Topic 21.6 — The single-agent → multi-agent migration trap

A real failure mode I see repeatedly: teams **start single-agent** correctly, then add features over months, and end up with a single agent that's secretly multi-agent (1000-line system prompt, 50 tools, branching logic in prompt). It's a worst-of-both world: **the complexity of multi-agent without the modularity benefits.**

### The signs you should split

```
Your single agent has:
  - System prompt > 3,000 tokens
  - Tool registry > 12 tools
  - "If user is asking about X, do Y; if Z, do W..." branching in prompt
  - You catch yourself adding a tool that contradicts another tool's description
  - Prompt edits to one feature break another feature

→ Time to split into specialized agents.
```

### The migration

Pick a clean boundary (usually a sub-domain — e.g., "all payment-related tasks" become a payment agent). Move tools + skills + relevant prompt logic into the new agent. Add an orchestration layer that routes to the right agent. **Cost: typically 2-3 weeks. Saves 6-12 months of compounding complexity.**

---

## Tasks for this chapter

- [ ] **Task 21.1** — Memorize GOAL (the 4 agent properties), HARD-MAP (7 multi-agent patterns), MULT (decision axes). *Time: 30 min.*
- [ ] **Task 21.2** — For 5 real products (Cursor, ChatGPT, Notion AI, Lindy, Dakshin), classify each as agent or not using GOAL. Justify. *Time: 30 min.*
- [ ] **Task 21.3** — Score MULT for Dakshin. Confirm single-agent. Document. (Section 1 of Day-5 deliverable.) *Time: 20 min.*
- [ ] **Task 21.4** — Pick a real multi-agent product (Cursor, Lindy, Salesforce Agentforce, Sierra). Identify which HARD-MAP pattern it uses. Sketch the topology. *Time: 30 min.*
- [ ] **Task 21.5** — Audit your current single-agent (or hypothetical Dakshin in 2 years). When would you split it? Write the migration trigger conditions. *Time: 30 min.*

**Total: ~2.5 hours.**

---

## PM checklist

- [ ] I can recite GOAL — the 4 agent properties.
- [ ] I can classify any system as agent / not-agent.
- [ ] I know HARD-MAP — the 7 multi-agent patterns with one example each.
- [ ] I score MULT before recommending multi-agent.
- [ ] I know the single-agent → multi-agent migration trigger conditions.

---

## Self-check questions

1. GOAL — what makes a system an agent vs a chatbot?
2. Walk through the agent loop. What are the 5 exit conditions?
3. Cursor autocomplete vs Cursor agent mode — which is an agent, why?
4. HARD-MAP — name the 7 patterns and one example each.
5. MULT — for Dakshin, what's the score and the decision?
6. When does a single agent need to split?

---

## Common interview questions

**Q: "What makes a product an agent vs a chatbot?"**

> *Four properties — GOAL: goal-directed (pursues an objective across multiple turns, not turn-by-turn independent), observation (takes in environmental feedback from tool calls and user replies), autonomy (decides next steps without pre-scripted logic), and loop (iterates think-act-observe until done). All four together = agent. Missing any → chatbot or simpler. Concrete: ChatGPT vanilla chat is NOT an agent (no goal, no loop). ChatGPT in agent-mode with tools IS. Same model, different wrapper. The wrapper makes the agent, not the underlying model.*

**Q: "When would you go multi-agent?"**

> *Score MULT — modularity (tasks separable?), use-case isolation (different prompts/tools?), latency (have time for sequential calls?), team org (different owners?). Sum 13+ out of 20 = multi-agent justified. Concrete: for a consumer voice product like Dakshin, MULT = 5 — single-agent is right. For Cursor with autocomplete + chat + agent + indexer owned by different teams with different SLA budgets, MULT = 15 — multi-agent is justified. Multi-agent looks impressive but adds latency, multiplies failure modes, and complicates debug. Default to single; reach for multi only when score forces it.*

**Q: "Tell me about a multi-agent pattern you've shipped."**

> *(Have a real story.) Generic structure: name the pattern (HARD-MAP), describe the topology, document the TASCo handoffs (Ch 25), share a metric that justified the choice. Senior signal: explicit acknowledgment that multi-agent costs more (latency, complexity) but specific metric improvements (recall, accuracy, throughput) made the trade worth it.*

---

## CITED RESOURCES

1. **Anthropic — "Building effective agents"** — https://www.anthropic.com/research/building-effective-agents — required reading.
2. **Lilian Weng — "LLM-powered Autonomous Agents"** — https://lilianweng.github.io/posts/2023-06-23-agent/ — foundational essay.
3. **Cognition (Devin)** — https://www.cognition.ai/ — manager-worker hierarchy in production.
4. **Lindy.ai blog** — https://www.lindy.ai/blog — assembly-line patterns.
5. **AutoGen GroupChat docs** — https://microsoft.github.io/autogen/ — round-table.
6. **Sierra AI** — https://sierra.ai/ — customer support multi-agent at scale.
