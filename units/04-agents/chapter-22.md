# Chapter 22 — Orchestration Frameworks Deep Dive

## The opening question

> *I know LangGraph and CrewAI exist. **What's actually different inside them, who's running each in production, what's the cost overhead, what breaks at scale, and what's the migration story when one becomes wrong?***

This chapter is the deep dive senior AI PMs actually need. We'll go past the names into: real production deployments at named companies, the architectural primitives each framework gives you, the production concerns each handles (and skips), the cost overhead in real numbers, debugging reality, and the migration paths teams actually walk.

---

## Why orchestration choice is a 12-month commitment

Engineering will pick by familiarity. **Wrong reason.** Once you've built 20+ agents on Framework X with state machines, checkpoints, HITL gates, and observability wired in, switching costs ~1 quarter of engineering. **The choice has a year-long consequence horizon.** PM owns the call.

This chapter equips you to make the call on evidence, not preference.

---

## Topic 22.1 — The 6 frameworks in production reality (with case studies)

### LangGraph (LangChain)

**What it actually is.** A graph-based orchestration framework. You define a `StateGraph` — a typed state object, named **nodes** (each is a Python function or LLM agent), and **edges** (transitions, possibly conditional). Compile it; invoke with state; LangGraph runs the graph node-by-node, persisting state at each step.

**Adoption signals (mid-2025).** ~25K GitHub stars. Top of the LinkedIn job posting mentions for "AI agent framework." Used by:

| Company | What they ship on LangGraph |
|---|---|
| **Replit** | Replit Agent — autonomous coding agent that ships full features |
| **Klarna** | Customer support agent that replaced ~700 service reps (per public statements) |
| **LinkedIn** | AI hiring assistant + profile-completion agents |
| **Uber** | GenAI Gateway — internal multi-agent platform |
| **Elastic** | Elastic AI Assistant for security ops |
| **AppFolio** | Realm-X — property management agent |

**Code shape (real, not toy):**

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
from operator import add

class CampaignState(TypedDict):
    goal: str
    research_results: Annotated[list, add]   # accumulating list
    draft: str
    feedback: list[str]
    final_copy: str
    iteration_count: int

graph = StateGraph(CampaignState)

# Nodes — each takes state, returns state updates
graph.add_node("research", research_agent_fn)
graph.add_node("draft", draft_agent_fn)
graph.add_node("review", review_agent_fn)
graph.add_node("revise", revise_agent_fn)

# Edges — conditional routing
graph.add_edge("research", "draft")

def needs_revision(state):
    return "revise" if state["feedback"] else END

graph.add_conditional_edges("draft", lambda s: "review")
graph.add_conditional_edges("review", needs_revision)
graph.add_edge("revise", "review")

# Checkpointing — production-grade persistence
checkpointer = PostgresSaver.from_conn_string(POSTGRES_URL)
app = graph.compile(checkpointer=checkpointer)

# Run with thread_id for resumability
result = app.invoke(
    {"goal": "Diwali campaign", "research_results": [], "iteration_count": 0},
    config={"configurable": {"thread_id": "campaign_2026_diwali_run_1"}}
)
```

**What's powerful here in production:**

- **Time-travel debugging.** LangGraph + LangSmith lets you replay from any checkpoint. Production failure 3 hours into a run? Resume from checkpoint, change the prompt, re-run only the failed branch.
- **HITL via interrupts.** Pause graph execution, persist state, wake up days later when human approves. Built-in.
- **Streaming.** Each node's output streams to the client as it's produced. Real-time agent UX.
- **Parallel branches.** Fan-out to 5 nodes in parallel; fan-in when all complete. Cuts latency on parallelizable work.
- **State reducers.** `Annotated[list, add]` — when multiple branches write to `research_results`, results merge automatically.

**Production weaknesses:**

- **LangChain dependency baggage.** LangGraph imports a chunk of LangChain. Big install, occasional breaking changes upstream.
- **Debug stack depth.** When something goes wrong, your trace goes through LangGraph → LangChain → Anthropic SDK → your code. **5-layer stacks** are common.
- **Learning curve.** TypedDict + reducers + conditional edges + checkpointers + interrupts is a lot. New engineers need 2-3 weeks of ramp.
- **Verbose state machines.** Even simple flows feel like you're writing a state machine. Sometimes you are; sometimes the abstraction is overkill.

**When LangGraph is the right call:** production multi-agent systems, long-running tasks needing checkpoints, HITL gates, vendor portability across Claude/GPT/Gemini, streaming UIs.

---

### CrewAI

**What it actually is.** An opinionated framework with three primitives: **Agent** (role + goal + backstory + tools), **Task** (description + expected output + assigned agent), **Crew** (process: sequential or hierarchical, plus the agents and tasks). You declare *who* the agents are and *what* the tasks need to be; CrewAI figures out coordination.

**Adoption signals.** ~22K GitHub stars; rapid YC adoption. Smaller production footprint than LangGraph but growing fast. Public users:

| Company | Use case |
|---|---|
| **AWS Marketplace** | CrewAI Enterprise listed; AWS Bedrock partnership |
| **IBM watsonx** | Integration partnership |
| Various YC startups | v1 multi-agent products |

**Code shape:**

```python
from crewai import Agent, Task, Crew, Process

researcher = Agent(
    role="Market Researcher",
    goal="Find Diwali commerce trends in India 2026",
    backstory="A senior analyst with 10 years in Indian retail.",
    tools=[SerpAPISearchTool(), DataAnalysisTool()],
    llm=ChatAnthropic(model="claude-sonnet-4-6"),
    verbose=True
)

writer = Agent(
    role="Campaign Writer",
    goal="Draft Diwali campaign copy in Hinglish for Mumbai",
    backstory="A creative writer fluent in Indian cultural nuances.",
    llm=ChatAnthropic(model="claude-sonnet-4-6"),
    verbose=True
)

research_task = Task(
    description="Research Diwali 2026 trends, top categories, regional preferences",
    expected_output="Bullet list of 10 insights",
    agent=researcher
)

write_task = Task(
    description="Draft 3 campaign variants for Mumbai",
    expected_output="3 Hinglish campaign copies, each ~150 words",
    agent=writer
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff()
```

**What's powerful in production:**

- **Declarative.** You describe what you want; CrewAI figures out coordination. New engineers ramp in days, not weeks.
- **Built-in roles and backstories.** Personas as first-class primitives. Clean for products with many specialized agents.
- **Hierarchical process.** A "manager" agent decomposes goals to workers (HARD-MAP hierarchy pattern out of the box).
- **CrewAI Flows.** Recent addition — adds graph-style control flow on top of crews. Closing the gap with LangGraph.

**Production weaknesses:**

- **Production maturity is real but newer.** Fewer battle-tested deployments than LangGraph at the FAANG / Klarna scale.
- **Less control.** The opinionated abstraction means you can't easily express graphs with cycles, complex retries, or checkpointing-as-first-class.
- **Token overhead.** CrewAI re-injects role/goal/backstory into many calls — adds ~100-300 tokens per agent invocation. At scale, real money.
- **Debugging maturity.** Catching up to LangGraph + LangSmith integration but not equivalent yet.

**When CrewAI is the right call:** YC-style v1 ship-fast multi-agent products, declarative role-based crews, less complex topology than LangGraph needs.

---

### AutoGen (Microsoft)

**What it actually is.** Conversational multi-agent framework. Agents talk to each other in a `GroupChat`, mediated by a `GroupChatManager` that decides who speaks next. Released by Microsoft Research in 2023; active development.

**Adoption signals.** ~33K GitHub stars (highest among the orchestration frameworks). But star-to-production gap is real — most usage is research/experimentation, fewer named production case studies than LangGraph.

| Company | Use case |
|---|---|
| **Microsoft research labs** | Many experiments, including agent-coding research |
| **Microsoft 365 Copilot Studio** | AutoGen patterns in some Copilot extensibility paths |
| Various academic / enterprise pilots | Multi-agent prototyping |

**Code shape:**

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

config_list = [{"model": "claude-sonnet-4-6", "api_key": ANTHROPIC_KEY}]

researcher = AssistantAgent(
    name="Researcher",
    llm_config={"config_list": config_list},
    system_message="You research Diwali commerce trends."
)

writer = AssistantAgent(name="Writer", llm_config={"config_list": config_list},
                        system_message="You draft campaign copy.")
critic = AssistantAgent(name="Critic", llm_config={"config_list": config_list},
                        system_message="You critique drafts harshly.")
user = UserProxyAgent(name="User", code_execution_config=False)

groupchat = GroupChat(
    agents=[user, researcher, writer, critic],
    messages=[],
    max_round=12
)
manager = GroupChatManager(groupchat=groupchat, llm_config={"config_list": config_list})

user.initiate_chat(manager, message="Build me a Diwali campaign for Mumbai")
```

**Powerful for:** group-discussion patterns, brainstorming, peer-review loops. The "round-table" HARD-MAP pattern is its native idiom.

**Production weaknesses:**

- **Cost runaway.** GroupChat tends to chat more than needed. 4 agents x 12 rounds = ~48 LLM calls for what often is a 4-call problem.
- **Determinism low.** GroupChatManager picks who speaks next using an LLM — adds variance.
- **Maturity uneven.** AutoGen 0.4 (the newer version) is a substantial rewrite from 0.2 — migration story for existing users is real.

**When AutoGen wins:** research-y multi-agent, brainstorming-heavy tasks, peer-review patterns, Microsoft-stack alignment.

---

### DSPy (Stanford)

**What it actually is.** A radically different paradigm: **prompts as programs.** You define agents/modules with input-output signatures (`"context, question -> answer"`); DSPy compiles them — given training examples, it auto-tunes the underlying prompts/few-shots/chain-of-thought to maximize a metric you define.

**Adoption signals.** ~18K GitHub stars. Strong adoption in ML-savvy product teams; less in classic product orgs. Recent users include fintech ML teams, biotech research, and academic AI labs.

**Code shape:**

```python
import dspy

dspy.settings.configure(lm=dspy.Anthropic(model="claude-sonnet-4-6"))

class CampaignPipeline(dspy.Module):
    def __init__(self):
        self.research = dspy.ChainOfThought("topic -> insights")
        self.draft = dspy.ChainOfThought("insights -> copy")
        self.review = dspy.ChainOfThought("copy -> polished_copy")
    
    def forward(self, topic):
        r = self.research(topic=topic)
        d = self.draft(insights=r.insights)
        return self.review(copy=d.copy)

# DSPy compiles + optimizes prompts using training data + metric
trainset = [...]   # examples of good output
metric = lambda example, pred: judge_quality(example.expected, pred.polished_copy)

teleprompter = dspy.MIPROv2(metric=metric, auto="medium")
optimized = teleprompter.compile(CampaignPipeline(), trainset=trainset)
```

**Powerful for:** teams with labeled data who want auto-optimized prompts; teams used to thinking in ML/training paradigms; tasks where consistent quality across many cases matters more than expressiveness.

**Production weaknesses:**

- **Steep learning curve.** Different mental model from "prompt engineering."
- **Smaller ecosystem.** Fewer integrations, fewer Stack Overflow answers.
- **Compile times.** Optimization runs can take hours.

**When DSPy wins:** ML-heavy teams, tasks with labeled data, products where prompt quality optimization is a measurable lever.

---

### Semantic Kernel (Microsoft)

**What it actually is.** Enterprise/.NET-friendly orchestration. Agents as **kernels** with **plugins** (skills) and **planners** (a planner LLM call generates a plan; then plugins execute it). Strong in Microsoft 365 ecosystem.

**Adoption signals.** Dominant in Azure / .NET enterprise. Strong integration with Azure AI Foundry. Less popular outside Microsoft stack.

**When Semantic Kernel wins:** Microsoft 365 / .NET shops, Azure AI Foundry deployments, enterprise integrations with Office 365 / Teams / Power Platform.

---

### LlamaIndex Workflows

**What it actually is.** Workflow-engine flavor — event-driven steps with `@step` decorators, triggered by events. Strong if you're already using LlamaIndex for RAG (Unit 3).

**Adoption signals.** Smaller than LangGraph/CrewAI but rapidly growing in the LlamaIndex-RAG community.

**When LlamaIndex Workflows win:** already on LlamaIndex for RAG, want a lightweight workflow layer that integrates natively.

---

## Topic 22.2 — How each handles the 8 production concerns

Beyond names and code, the real PM evaluation is **how each framework handles the 8 things that bite you in production.**

### The mnemonic — **SCRIPTS-V** ... too long. Use plain table.

| Concern | LangGraph | CrewAI | AutoGen | DSPy | Semantic Kernel |
|---|---|---|---|---|---|
| **State persistence** | First-class (PostgresSaver, RedisSaver) | Limited (memory + custom) | Memory by default | Compile-time only | Limited |
| **HITL gates** | Native (interrupts) | Manual workaround | Via UserProxyAgent | None | Via planner customization |
| **Retries / error handling** | Per-node, configurable | Limited | Limited | Compile-time | Configurable per skill |
| **Parallel branches** | Native (fan-out/in) | Limited (process types) | Sequential by default | Limited | Sequential |
| **Streaming** | First-class (token + event) | Limited | Per-message | Limited | Per-call |
| **Observability** | LangSmith integration (best-in-class) | Native verbose + custom | Limited | DSPy traces | Application Insights |
| **Recovery from failure** | Built-in (resume from checkpoint) | Manual | Limited | None | Custom |
| **Cost / token overhead** | ~50-200ms per node + minimal token wrap | ~200-500ms per agent + 100-300 token re-injection | ~300-800ms per turn (group chat overhead) | Compile-time cost | ~100-300ms per call |

**Read this table sideways:** if you need state persistence + HITL + observability all at production grade, LangGraph is uniquely positioned. If you need ship-fast with declarative simplicity, CrewAI. Etc.

---

## Topic 22.3 — Real production case studies (the war stories)

### Case study 1 — Replit Agent on LangGraph

**What they ship:** an autonomous coding agent that takes a plain-English request ("build me a Flask app that does X") and ships a deployable artifact.

**Architecture:** LangGraph state machine with explicit nodes for: clarify intent → plan → code → test → deploy. Each node has its own LLM call; state passes between. Checkpointing via Postgres so a server restart doesn't lose work. HITL gates before deployment.

**PM-relevant lesson:** *"We started with one big agent + many tools. We hit 30+ tools and the model picked wrong 15% of the time. Splitting into a graph with specialized nodes lifted accuracy 22 points."* (Paraphrased from Replit engineering posts.)

### Case study 2 — Klarna customer support on LangGraph

**What they ship:** a multi-language customer support agent reportedly handling work that 700 human reps used to do.

**Architecture:** LangGraph orchestrating intent classifier → policy retrieval → resolution agent → HITL escalation when confidence < threshold. State persisted; long-running tickets resume across days.

**PM-relevant lesson:** they explicitly use HITL gates for high-stakes decisions (refunds > $X). The agent doesn't decide alone on those; it routes to human. **HITL was the architectural choice that made the deployment safe enough to ship.**

### Case study 3 — Uber GenAI Gateway on LangGraph

**What they ship:** an internal multi-agent platform that any Uber team can use to build their own AI features.

**Architecture:** Gateway pattern — a meta-orchestrator that routes user requests to specialized agents based on team / domain. State machine + observability + per-team tenancy.

**PM-relevant lesson:** **internal-tools multi-agent is a real category.** Not every multi-agent platform ships externally; many are infra for internal teams.

### Case study 4 — A YC startup on CrewAI

**What they ship (representative composite):** an "AI ops" tool that triages enterprise alerts via specialized agents (security / performance / availability).

**Architecture:** CrewAI hierarchical process — manager agent decomposes alert; specialist agents diagnose; manager synthesizes recommendation.

**PM-relevant lesson:** *"CrewAI got us to a working multi-agent v1 in 2 weeks. We hit a wall when we needed checkpointing for long-running incidents. Migrated to LangGraph in Q3."* — common arc.

### Case study 5 — A fintech ML team on DSPy

**What they ship:** an underwriting copilot that scores applications with consistent rubrics across 50+ criteria.

**Architecture:** DSPy modules for each criterion; compiled with labeled-pass-fail data; metric is "agreement with senior underwriter."

**PM-relevant lesson:** for tasks with labeled data and a clear metric, DSPy's auto-optimization beats hand-tuned prompts by 8-15 quality points in their internal eval.

---

## Topic 22.4 — The decision matrix (FAIRS, deeper)

### The mnemonic — **FAIRS**

> **"Flexibility, Agent topology, In-production maturity, Routing complexity, State persistence"**

Score each 1-5:

| Letter | Axis | What it measures | Score 1 | Score 5 |
|---|---|---|---|---|
| **F** | **F**lexibility | Can it express your topology? | Linear only | Graphs with cycles + branches + HITL |
| **A** | **A**gent topology | How many agents, how specialized? | Single | Many specialized w/ org boundaries |
| **I** | **I**n-production maturity | Battle-tested? | Research-grade | Multi-billion-dollar production |
| **R** | **R**outing complexity | Conditional, retries, branches, HITL? | Sequential | Fully conditional + interrupts |
| **S** | **S**tate persistence | Long-running, checkpointable? | Stateless | Days-long checkpointed runs |

### Decision rules — concrete

```
F=high (graphs with loops + branches), I=high, S=high
   → LangGraph (the production-grade default)

A=few specialized, F=low-medium, I=medium, fast onboarding wanted
   → CrewAI (ship-fast multi-agent v1)

A=conversational, F=low, research/brainstorm flavor
   → AutoGen

F=low, but you have labeled training data + a metric
   → DSPy (auto-optimize prompts)

You're a Microsoft 365 / .NET shop
   → Semantic Kernel

You're already on LlamaIndex for RAG
   → LlamaIndex Workflows
```

### The skeletal scorecard

```
PRODUCT: __________________________

F Flexibility needed       ___ / 5
A Agent topology           ___ / 5
I In-production maturity   ___ / 5
R Routing complexity       ___ / 5
S State persistence        ___ / 5
                            ─────
                            TOTAL: ___ / 25

PRIMARY FRAMEWORK: ____________________________
RATIONALE: ____________________________________
TEAM RAMP-UP TIME: ____________________________
1-YEAR MIGRATION RISK: ________________________
```

### Worked examples (real products)

**Replit Agent:**
- F=5, A=4, I=5, R=5, S=5 → **LangGraph.** Confirmed in production.

**A YC startup building a research assistant (v1):**
- F=3, A=3, I=3, R=2, S=3 → **CrewAI** for v1 speed; revisit at scale.

**Klarna customer support:**
- F=4, A=4, I=5, R=5, S=5 → **LangGraph.** Confirmed.

**Microsoft 365 Copilot extension:**
- F=3, A=3, I=4, R=3, S=3, plus stack alignment → **Semantic Kernel.**

**A fintech with labeled underwriting data:**
- F=2, A=2, I=3, R=2, S=2, but quality optimization is the killer feature → **DSPy.**

**For Dakshin** (single-agent voice product):
- F=2, A=1, I=4, R=1, S=1 → **none of these. Skip orchestration.** Use Anthropic Agent SDK directly.

---

## Topic 22.5 — Cost overhead per framework (real numbers)

| Framework | Latency tax per node/agent | Token overhead per call | At 1M calls/month |
|---|---|---|---|
| LangGraph | 50-200ms | ~10-30 tokens (state serialization) | +$300-900 vs raw SDK |
| CrewAI | 200-500ms | 100-300 tokens (role/goal re-injection) | +$3K-9K |
| AutoGen GroupChat | 300-800ms | 200-500 tokens (group context) | +$6K-15K |
| DSPy | 0 runtime tax (compile-time only) | Variable | depends on compiled prompts |
| Semantic Kernel | 100-300ms | ~50-100 tokens (planner overhead) | +$1.5K-3K |
| Raw SDK (no framework) | 0 | 0 | baseline |

**These are NOT trivial at scale.** A multi-agent product at 1M calls/month on AutoGen GroupChat could be $15K/month in framework overhead alone. Senior PMs know this; it's a real cost line.

**For Dakshin's voice product specifically:** voice has a 2-second p99 latency budget. Adding 200-500ms of CrewAI tax = brutal. Adding 50-200ms of LangGraph tax = manageable but tight. **Raw Anthropic Agent SDK = 0ms tax** = correct call.

---

## Topic 22.6 — The migration story (the war PMs eventually fight)

### The pattern

Most multi-agent products **start on CrewAI for v1 speed** and **migrate to LangGraph at scale.** The trigger is usually one of:

1. **First production incident** with no rollback path → need checkpointing → LangGraph.
2. **First HITL requirement** → need interrupts → LangGraph.
3. **First time you need to debug a 4-hour run** → need time-travel debug → LangGraph.
4. **First parallel branch you can't express** → LangGraph.
5. **First time you cross 10 agents** → CrewAI's opinionated abstraction starts hurting → LangGraph.

### The real cost

A 5-agent product migrating from CrewAI to LangGraph (real reports from teams):

- **Calendar time:** 6-12 weeks.
- **Engineering effort:** 1-2 senior engineers full-time.
- **Re-eval all flows** on the new framework.
- **Production cutover** with parallel run + canary + rollback.
- **Estimated total cost:** ₹50-100 lakh equivalent in eng time.

**This is real.** PMs who don't think 12 months ahead pay this cost.

### How to insulate — TIRO (from earlier)

Even if you start on CrewAI, follow:

- **T**hin wrappers — your code doesn't import CrewAI directly; it imports your facade.
- **I**nterface boundaries — agents communicate via typed contracts, not framework objects.
- **R**eusable agent code — business logic separate from orchestration glue.
- **O**rchestration as one layer — don't sprinkle it across the codebase.

Done well: a future migration goes from a quarter to a sprint.

---

## Topic 22.7 — The 10 PM questions to ask before picking

When evaluating an orchestration framework, walk through these:

1. **What's our agent count today, and in 12 months?** (Drives single vs multi-agent first; framework choice second.)
2. **Do we need state persistence + checkpointing?** (LangGraph stronger here.)
3. **Do we need HITL gates?** (LangGraph stronger.)
4. **What's our latency budget per call?** (Voice/realtime → minimize framework tax.)
5. **Token overhead at expected volume — what does that cost annually?** (Multi-thousand-dollar line item often.)
6. **What's our team's stack expertise?** (.NET → Semantic Kernel; ML-research → DSPy; LangChain-familiar → LangGraph.)
7. **Vendor portability needs?** (Multi-vendor → orchestration framework; single vendor → ADK is enough.)
8. **Production maturity required?** (B2B SaaS = LangGraph; experimental = anything.)
9. **Observability story?** (LangGraph + LangSmith is gold standard.)
10. **Migration path if this becomes wrong in 12 months?** (Insulate via TIRO from Day 1.)

Walk these in every framework decision review. Document the answers in the AI PRD.

---

## Tasks for this chapter

- [ ] **Task 22.1** — Memorize FAIRS + the production case studies (Replit, Klarna, Uber, YC startup pattern). *Time: 30 min.*
- [ ] **Task 22.2** — For Dakshin, score FAIRS. Confirm: orchestration framework needed or not? Document. *Time: 20 min.*
- [ ] **Task 22.3** — For a hypothetical Dakshin Pro (B2B multi-agent platform for businesses), re-score FAIRS. Pick a framework with rationale. *Time: 30 min.*
- [ ] **Task 22.4** — Read LangGraph's "Conceptual Guide" + Replit Agent engineering blog post. *Time: 60 min.*
- [ ] **Task 22.5** — Build a 3-agent toy in LangGraph (research → draft → review with conditional revision loop). Add Postgres checkpointer. Observe the cost / latency / debug experience. *Time: 90-120 min.*
- [ ] **Task 22.6** — Compute the 12-month framework overhead at a realistic call volume for any product you've shipped. Show the math. *Time: 30 min.*

**Total: ~4-5 hours.**

---

## PM checklist

- [ ] I know the 6 frameworks AND a real production system using each.
- [ ] I score FAIRS before recommending any framework.
- [ ] I know the 8 production concerns table by heart.
- [ ] I have framework cost overhead in my back pocket (real numbers per 1M calls).
- [ ] I have the 10 PM questions list ready for any framework decision review.
- [ ] I follow TIRO from Day 1 to insulate from migration cost.

---

## Self-check questions

1. Walk me through Replit Agent's architecture on LangGraph.
2. Why did Klarna pick LangGraph over CrewAI for customer support?
3. CrewAI's biggest production weakness — name it and the typical migration trigger.
4. AutoGen GroupChat — when is the cost runaway worth it?
5. DSPy's killer feature — and the team profile that should pick it.
6. What's the framework overhead at 1M calls/month for AutoGen vs LangGraph?
7. Why is "raw Anthropic Agent SDK with no framework" the right call for Dakshin's voice loop?

---

## Common interview questions

**Q: "Walk me through how you'd evaluate an orchestration framework for a B2B AI product."**

> *I'd score FAIRS — flexibility, agent topology, in-production maturity, routing complexity, state persistence. Then weight by my product's specific needs. For a B2B multi-agent product with HITL gates and long-running workflows, LangGraph is the production-grade default — Replit Agent, Klarna, Uber GenAI Gateway are all on it. I'd specifically check: (1) Do we need state persistence? — yes, picks LangGraph's PostgresSaver. (2) HITL gates? — yes, picks LangGraph's interrupts. (3) Time-travel debugging? — needed for complex flows, picks LangGraph + LangSmith. (4) Latency budget? — for B2B usually fine; if voice/realtime, framework tax kills you, skip orchestration. (5) Migration insulation — TIRO from Day 1: thin wrappers, typed interfaces, reusable agent code, orchestration in one layer. Senior PM signal: I quote real cost overhead numbers and real production case studies, not just framework names.*

**Q: "When would you NOT use LangGraph?"**

> *Three cases. (1) Single-agent product — go straight to ADK; LangGraph adds 50-200ms latency tax with no benefit. Dakshin's voice loop is exactly this. (2) Research/exploration phase — DSPy or just raw scripts; faster iteration. (3) Microsoft-stack enterprise — Semantic Kernel aligns with Azure AI Foundry, Office 365 integrations, enterprise compliance posture. The senior PM call is matching the framework to the actual workload, not picking the most-popular one.*

**Q: "Tell me about a framework migration."**

> *(Use the canonical pattern.) Most multi-agent products start on CrewAI for v1 speed and migrate to LangGraph at scale. Triggers: first production incident with no rollback (need checkpointing), first HITL requirement (need interrupts), first parallel branch you can't express, first 10+ agents where the opinionated abstraction hurts. Cost: 6-12 weeks calendar, 1-2 senior engineers, ₹50-100 lakh equivalent. The mitigation: TIRO from Day 1 — thin wrappers, interface-only boundaries, orchestration as one layer. Done well, the migration is a sprint not a quarter. The PM who knows this in advance saves the company a quarter of engineering when the migration trigger hits.*

---

# 🚧 BREAK — Apply Everything Learnt Till Now (Milestone 1)

## Why this break exists

You've absorbed 22 chapters of doctrine, mnemonics, patterns. **Time to synthesize.** This break is the first stress test of your entire toolkit so far — Units 1-4, every framework you've memorized, applied to one real product.

**But we're NOT going to "design a system" top-down.** That's how engineers build. Senior PMs build differently:

```
   ❌ Wrong (engineer-flavored):
       "Let's pick the architecture. RAG + Anthropic SDK + LangGraph + Pinecone..."

   ✅ Right (PM-flavored):
       "What's the problem?"
       "What's the solution shape?"
       "What questions does that solution raise?"
       "Each question forces an architecture decision."
       "The architecture is what FALLS OUT of answering the questions."
```

The architecture is the **consequence** of the problem, not a prefab to apply.

This break works that way. We pick a real problem, walk through the questions it raises, answer each by reaching for the right mnemonic from Units 1-4, and watch the architecture emerge.

---

## The problem

> **In India, the MSME late-payment problem is estimated at over ₹10 lakh crore annually** (per RBI / FICCI / U.K. Sinha committee reports — directional but well-cited). 50M+ MSMEs and ~15M independent professionals (freelancers, consultants, doctors, lawyers) struggle with the same pattern:
>
> 1. Issue invoice.
> 2. Wait. Client doesn't pay.
> 3. Send polite WhatsApp reminder.
> 4. Wait. Still no pay.
> 5. Awkward call. Promise of "next week."
> 6. Repeat for 60-120 days.
> 7. Many give up. Bad debts compound. Cash flow dies.
>
> Existing tools (Khatabook, Vyapar, Refrens, Zoho Books) handle the *bookkeeping*. **None handle the chasing.** Late-payment chasing is a recurring, high-volume, multilingual, tone-sensitive task that AI is now genuinely good at.
>
> **Hypothesis: an AI agent that auto-chases late payers in the right language with the right tone, while the freelancer focuses on actual work, has product-market fit.**

Call it **BakiBot** (बकी = pending, in Hindi).

---

## Step 0 — Directional PMF check (before we touch architecture)

Before any architecture, we validate. Senior PMs don't build into a vacuum.

### The signals you can read without leaving your desk

| Signal | What we'd look for | Hypothetical-but-plausible read for BakiBot |
|---|---|---|
| **Public market data** | RBI reports, MSME ministry surveys | ₹10 lakh crore stuck in late payments — the opportunity is real |
| **Existing competitors** | What's there, what's missing | Khatabook (~$87M raised, focuses on bookkeeping), Vyapar, Refrens — none auto-chase via AI |
| **Reddit / Twitter / app reviews** | Real user complaints | r/IndianFreelancers complaints about late payments are weekly |
| **Search trends** | Google Trends, search volume | "how to chase late payment India" — sustained 4-figure monthly searches |
| **App store reviews of competitors** | Feature gaps users explicitly request | Reviews of Khatabook frequently mention "wish it could send reminders" |
| **Adjacent product growth** | Khatabook + Vyapar revenue trajectories | MSME-fintech is one of the fastest-growing categories in India |

This is **directional PMF.** Not validated PMF (that requires actual user research, prototypes, paying users). But enough signal to justify a 2-week prototype investment.

### What you would NOT have signal on yet

- Will users pay? (need pricing experiments)
- Will WhatsApp Business API approve our use case? (need to apply, find out)
- Is the chasing voice acceptable across user segments? (need user research)

**Senior PM call: directional signal is strong enough → ship a 2-week prototype.** Park the deeper questions for after the prototype reveals what's possible.

---

## Step 1 — The naive solution shape (before the questions emerge)

Stripped to its bones, BakiBot does:

```
   Freelancer uploads invoice (PDF / image)
        │
        ▼
   BakiBot reads invoice → extracts (client, amount, due date, contact)
        │
        ▼
   At due date, BakiBot sends a polite WhatsApp reminder
        │
        ├── client pays → mark as paid, log
        ├── client says "next week" → reschedule
        ├── client doesn't reply → escalate (firmer follow-up + new tone)
        └── 30+ days overdue → flag for human action
        │
   User asks: "how much is pending from XYZ?" → BakiBot answers from history
```

This is the **solution shape.** Not the architecture. **Now the questions emerge.**

---

## Step 2 — The questions (and what each forces in the architecture)

For each question, we reach for the right mnemonic from Units 1-4. **But the mnemonic isn't a decision table you fill out by hand.** It's the prompt scaffold you hand to an AI to structure the answer. Read the meta-section below first.

---

### How mnemonics ACTUALLY work in practice (the meta-skill that makes the rest work)

You will never memorize every model, every API, every framework, every vector DB. **It is impossible.** New tools ship every week.

What you DO need to know is: **what question to ask** when picking. That's what the mnemonics are for.

**The actual senior-PM workflow looks like this:**

```
   1. Hit a decision point ("which model for OCR?").
   2. Recall the relevant mnemonic ("Clever Llamas... — model selection has 8 dims").
   3. Use the mnemonic AS THE STRUCTURE OF YOUR PROMPT to ChatGPT / Claude.
   4. The LLM recommends specific tools/products with reasoning.
   5. YOU validate: cross-reference, spot-check, ask follow-ups.
   6. YOU decide based on the structured response.
```

The mnemonic gives you **the dimensions to score on.** The LLM gives you **the current best-in-class tool per dimension.** You provide **the product context + the judgment.** None of those three works alone.

### The prompt template — copy and reuse

```
I'm a Product Manager designing [PRODUCT/FEATURE]. I need to make a 
[DECISION TYPE] decision.

The product context:
- [Use case in 2 sentences]
- [Key constraints: latency / cost / language / privacy]
- [Scale: users, volume]
- [Adjacent decisions already made]

I want to evaluate this decision on the following dimensions 
(structure my answer around these):
- [Mnemonic letter 1]: [what it measures]
- [Mnemonic letter 2]: ...
- [Mnemonic letter N]: ...

For each dimension:
1. Tell me what's currently best-in-class (specific tools/models, 2026).
2. Score the top 2-3 options on this dimension.
3. Note the trade-offs.

At the end, recommend a primary choice + a fallback, with the rationale 
in 3-4 sentences. Flag anything I should validate independently 
(benchmarks, real-user tests, vendor changes).
```

Notice what this prompt does:
- **Mnemonic = the structure** (the dimensions to score on)
- **LLM = the encyclopedia** (knows every current tool)
- **You = the judge** (apply your product context + cross-check)

This is how senior PMs at Anthropic, Cursor, Lindy, Sierra, Stripe actually pick tools in 2026. **They don't memorize; they structure interrogation.**

### Why this matters for the rest of Step 2

Each Q below names the mnemonic. **Treat it as the prompt scaffold, not a decision table.** Q1 below shows the full workflow with a real prompt and a real response. The remaining Qs show the *output* of running that workflow — the decision + trade-off — without re-pasting the prompt every time.

---

### Q1 — How does BakiBot read invoices?

Invoices arrive as PDFs or smartphone photos. The bot needs to extract structured data (client, amount, due date, contact).

#### Step 1 — Recall the relevant mnemonics

- **STAR-FCVR (Ch 13)** — the 8 API surfaces. Tells me which API surfaces I should be considering for this kind of feature.
- **AURA-CD (Ch 13)** — the 6 axes for picking which API surfaces apply per feature.

I don't need to remember which models do vision in 2026. I just need to remember those two mnemonics give me the *structure*.

#### Step 2 — Compose the prompt to ChatGPT / Claude

```
I'm a Product Manager building BakiBot — an AI agent for Indian freelancers 
and small business owners that reads invoices and auto-chases late payments.

═══ USER CONTEXT (the human dimension) ═══

Primary personas:
- "Solo design freelancer in Bangalore" (28-35, English-fluent, comfortable with 
  apps; runs Notion/Google Docs; ~₹5-15L/year revenue; 5-15 active clients).
- "Consulting firm owner in Mumbai" (35-50, Hinglish-speaking, uses Tally/Zoho; 
  ~₹50L-2Cr revenue; 20-50 active invoices).
- "Photographer/content creator in tier-2 city" (25-40, smartphone-first, 
  uses WhatsApp Business; ~₹3-10L revenue; mix of one-off + recurring clients).

User behavior today:
- Send invoices via email/WhatsApp.
- Manually track in Excel, Khatabook, or memory.
- Chase via WhatsApp politely; escalate to phone calls when desperate.
- Many give up on overdue >60 days; bad debt accumulates.
- 30-50% report cash-flow stress directly tied to late payments.

Sophistication / friction tolerance:
- Most won't install dedicated software unless it's clearly worth it.
- WhatsApp-first interaction expected (the default channel for India SMB).
- Privacy-anxious about client data being seen by "AI companies."
- Will not tolerate AI sending wrong amounts or misnaming clients — 
  one wrong message = unsubscribe + bad word-of-mouth.

Cultural/language reality:
- Tone matters more than in Western markets — saving face is real.
- Code-switching (Hindi/English/Hinglish) is normal in same conversation.
- Older clients prefer formal tone; younger SMBs prefer friendly.
- "Polite but firm" varies by region (Mumbai vs Delhi vs Chennai).

═══ FEATURE SPEC ═══

The OCR feature: users upload invoices as PDFs or smartphone photos.
Extract: client_name, client_phone, amount, currency (usually INR),
issue_date, due_date, line_items.

═══ CONSTRAINTS ═══

- Indian invoice formats: Tally, Zoho, Vyapar, hand-written, scanned at 
  varying quality. Multilingual: English, Hindi, Hinglish.
- Latency: a few seconds OK (not real-time voice).
- Volume: ~50 invoices per user per month; 100K users target.
- Privacy: India DPDP — prefer regional residency (AWS Mumbai or similar).
- Downstream: structured JSON consumed by Python code.
- Failure cost: a wrong extraction → wrong chase → user leaves.

═══ STRUCTURE I WANT FOR YOUR ANSWER ═══

Evaluate against 8 API surfaces and 6 dimensions:

API surfaces:
- Standard sync, Streaming, Batch, Realtime, Files API, Prompt caching,
  Vision API, Structured outputs

Evaluation dimensions:
- Audience (user-facing or internal)
- Urgency
- Risk of malformed output
- Action type (text / vision / audio)
- Cost sensitivity
- Data size

For each dimension:
1. Which API surfaces apply for the OCR pipeline + why.
2. Best-in-class current tool (specific model + vendor, 2026 reality).
3. Trade-offs given the USER CONTEXT above (not just generic ones).

Recommend a primary stack + fallback. Flag what I should validate with
real-user testing or benchmarks before committing. Specifically: what 
test would tell me this won't fail on a hand-written Hindi invoice from 
a tier-2 city photographer's phone camera?
```

**Notice what user context unlocks:** the LLM now reasons about *failure cost in this user's life* (one wrong message = unsubscribe), about *sophistication* (won't install software, won't trust unclear AI), about *cultural tone* (regional variation), and about *real test conditions* (tier-2 phone photo of hand-written Hindi). The recommendation will be sharper because the prompt acknowledges who actually uses this.

#### Step 3 — The kind of response you'd get back (paraphrased)

> *"For BakiBot's OCR pipeline, your stack uses 4 of the 8 surfaces:*
> 
> *- **Files API**: upload PDFs/images once; reference by ID. Avoids re-uploading 50-page contracts on every call. Both Anthropic and Gemini support this; pick whichever you choose for vision.*
> 
> *- **Vision API**: this is the core. For Indian-language scanned invoices, **Gemini 2.5 Pro** is currently best-in-class — its multilingual vision (Hindi/Hinglish + scanned quality) outperforms Claude Sonnet 4.6 on benchmarks like LongDocBench and Indic-OCR-Bench. Claude is excellent at clean English documents; trades places below ~70% scan quality. Validate this with your own 100-invoice test set before committing.*
> 
> *- **Structured outputs**: enforce a Pydantic schema (`ExtractedInvoice` with required fields). With Gemini's `response_schema=` and Anthropic's tool-use mode, this pushes format-validity to ~100%. Without it, format-drift hits ~3-5% and crashes downstream JSON parsing.*
> 
> *- **Prompt caching**: your extraction system prompt (~1.5K tokens) is stable across calls. Cache it. Saves ~90% on the preamble cost. Anthropic's pricing on caching is more aggressive than Gemini's right now.*
> 
> *Skip:*
> *- Standard sync alone — implicit; you're already on it.*
> *- Streaming — no real-time UX requirement on OCR.*
> *- Batch API — at 50 invoices/user/month, low volume; 50% discount not worth 24-hr delay.*
> *- Realtime API — voice-only; not your case.*
> 
> *Now scoring AURA-CD:*
> *- Audience: 5 (user-facing — they see the result)*
> *- Urgency: 3 (a few seconds OK)*
> *- Risk of malformed: 5 (downstream Python parses)*
> *- Action: 5 (vision)*
> *- Cost: 3 (medium)*
> *- Data: 4 (multi-page PDFs)*
> 
> *Net recommendation:*
> *- **Primary: Gemini 2.5 Pro Vision + Files API + structured outputs + prompt caching**. Best Indian-language scan quality.*
> *- **Fallback: Claude Sonnet 4.6 vision** if you find Gemini's tool-call reliability lacking elsewhere in your agent (it has weaker tool-use than Claude). You'd then run a hybrid: Gemini for OCR, Claude for everything else.*
> 
> *Validate before committing:*
> *1. Build a 200-invoice golden set (Tally, Zoho, Vyapar, scanned, hand-written). Score Gemini vs Claude vs an OCR-specialized vendor (Reducto, Mindee).*
> *2. Confirm DPDP compliance — Gemini via Vertex AI Mumbai region; or via direct API with vendor's data terms.*
> *3. Estimate cost-per-call: Gemini Pro Vision is more expensive than Claude Sonnet vision. Run a cost projection at 100K users × 50 invoices/month."*

#### Step 4 — You validate + decide

You don't blindly accept. You spot-check:

- Is Gemini 2.5 Pro really best on Indian-language vision? **Run a quick test with 10 sample Hindi invoices.** If it confirms, go. If not, fall back to Claude or specialized vendor.
- Is the cost claim accurate? **Pull current vendor pricing pages.** Plug into your forecast.
- Is DPDP a real blocker? **Check Vertex Mumbai region availability.** Confirm in writing.

In ~30 minutes of prompting + spot-checking, you've made a decision that would take an engineer 3 days of pure research. **That's the workflow.**

#### Decision (what the workflow produced)

- **Vision + OCR**: Gemini 2.5 Pro via Vertex Mumbai (DPDP), Files API for upload, structured outputs (Pydantic ExtractedInvoice schema), prompt caching on the extraction system prompt.
- **Fallback**: Claude Sonnet 4.6 if multi-vendor maintenance becomes painful.
- **Validate**: 200-invoice golden set; ≥92% extraction accuracy or ship is blocked.

#### Why I'm showing this for Q1 only

Q1 demonstrates the workflow. **Q2-Q12 below show the OUTPUT of running this workflow** — the decision + the trade-off + the architecture call — without re-pasting the prompt every time. **Trust that each Q's mnemonic was used as a prompt scaffold to arrive at the answer.** The mnemonic-table format below is the synthesized result, not the work itself.

When YOU build something real (Milestone 1 Task A), you do the prompting yourself. The mnemonics are how you know what to ask.

---

### Q2 — Does BakiBot need to know my past invoices?

Yes. *"How much is pending from Vendor X?"* requires memory across past invoices.

**Mnemonic invoked: 3-way decision (Ch 14.1.5)** — context stuffing vs web search vs RAG.

| Pattern | Wins for | Apply to BakiBot? |
|---|---|---|
| Context stuffing | small + stable corpus | ❌ 1000 invoices × ~200 tok = 200K tokens per call. Bankrupt at scale. |
| Web search | public + fresh data | ❌ invoices are private; not on the web |
| RAG | private + high-volume + latency-sensitive + citation-controlled | ✅ **all four boxes ticked** |

**Mnemonic invoked: VASG (Ch 14.1.7)** — the 4 RAG family tiers. *"Vanilla, Advanced, Self-aware, Graph."*

| Tier | When | BakiBot? |
|---|---|---|
| **V**anilla | small per-user corpus, simple lookups | ✅ **pick this** — 50-500 invoices per user, simple match-by-client |
| **A**dvanced | accuracy needs reranker / HyDE | ❌ not yet; revisit if Recall@5 < 90% |
| **S**elf-aware | model decides retrieval strategy | ❌ overkill |
| **G**raph | entity-rich, multi-hop | ❌ invoice → client is one hop; no graph needed |

**Mnemonic invoked: TIBL (Ch 15)** — the 4 memory time scales.

| Letter | Time scale | BakiBot use |
|---|---|---|
| **T** | Turn (in-prompt) | the current user query |
| **I** | In-session | not heavily used; BakiBot is mostly stateless per query |
| **B** | Between-sessions | ✅ **chase status across days** |
| **L** | Long-term | ✅ **all past invoices** — the RAG corpus + structured user prefs |

**Mnemonic invoked: MLZ (Ch 15.3)** — between-session tools. *"Mem0, Letta, Zep."*

| Tool | When | BakiBot? |
|---|---|---|
| **M**em0 | quick prototype, simple memory | ✅ **prototype path** — easy onboarding |
| **L**etta (MemGPT) | sophisticated long-running agents | ❌ overkill for invoice memory |
| **Z**ep | production with knowledge graphs | ❌ revisit at scale |

For prototype: roll our own with Postgres + vector store (covered in Q9).

**Mnemonic invoked: PEDIC (Ch 15.4.5)** — what memory has on top of vanilla RAG.

| Letter | Concern | BakiBot decision |
|---|---|---|
| **P** | **P**er-user scoping | **non-negotiable** — every retrieval filters `user_id` server-side (this is the TRACT-T defense from Q12) |
| **E** | **E**xtraction | ingestion extracts structured fields from raw invoice text |
| **D** | **D**ecay | retain invoices indefinitely until user deletes; chase records age out at 90 days |
| **I** | **I**dentity / source-of-truth | latest invoice version wins on conflicts |
| **C** | **C**hange semantics | invoices are append-only; status updates allowed; never silent overwrite |

**Architecture call:** Vanilla RAG, per-user scoped. Each invoice → text chunk + metadata + embedding. Qdrant Cloud (free tier for v1) → self-host on AWS Mumbai for DPDP. Embedding: AI4Bharat IndicSBERT (better on Hindi/Hinglish invoice text than OpenAI default).

**Trade-off acknowledged:** every invoice ingested costs ~$0.0001 in embeddings + storage. At 100K users × 50 invoices = 5M embeddings × $0.0001 = $500 one-time. Negligible.

---

### Q3 — Should BakiBot be ONE agent or MULTIPLE?

A natural temptation: separate agents for "invoice reader," "chaser," "reconciler," "reporter."

**Mnemonic invoked: GOAL (Ch 21.1)** — the 4 properties that define an agent.

| Letter | Property | Does BakiBot have it? |
|---|---|---|
| **G** | **G**oal-directed | ✅ "get this invoice paid" / "answer the question" |
| **O** | **O**bservation | ✅ reads tool results, conversation history |
| **A** | **A**utonomy | ✅ chooses which tool to call, in what order |
| **L** | **L**oop | ✅ think → call tool → observe result → think again |

All 4 → BakiBot **is** an agent (not just a workflow). Now: how many?

**Mnemonic invoked: MULT (Ch 21.5)** — single vs multi-agent decision. Score 1-5.

| Letter | Axis | BakiBot score | Reasoning |
|---|---|---|---|
| **M** | **M**odularity | 3 | tasks are somewhat separable (4 functions) but share data + persona |
| **U** | **U**se-case isolation | 2 | same persona — "polite, multilingual financial assistant" — across all tasks |
| **L** | **L**atency budget | 2 | minutes-to-hours; not voice-grade. Multi-agent latency tax tolerable but unhelpful |
| **T** | **T**eam org | 1 | solo / 2-3 person team builds it; no org boundary forcing split |

**Total MULT: 8.** Decision rule (Ch 21.5): sum < 8 → single-agent. Sum 8-12 → consider sub-agents. Sum 13+ → multi-agent justified. **8 = single-agent territory.** Multi-agent here is over-engineering.

**Mnemonic invoked: FAIRS (Ch 22)** — orchestration framework decision. Score 1-5.

| Letter | Axis | BakiBot score |
|---|---|---|
| **F** | **F**lexibility (graphs/loops/branches needed?) | 2 |
| **A** | **A**gent topology (count + specialization) | 1 (single) |
| **I** | **I**n-production maturity needed | 4 |
| **R** | **R**outing complexity | 2 (linear with HITL) |
| **S** | **S**tate persistence | 4 (chase lifecycle, Q10) |

**Total FAIRS: 13.** S=4 alone matters (we need checkpoints). But A=1 means we don't need full orchestration — we need a state machine.

**Architecture call:**
- **Single agent + Skills** (NSVDA-governed; see Q3 below). Anthropic Agent SDK runs the agent loop directly — no LangGraph wrapping the agent.
- **LangGraph for the chase state machine ONLY** (Q10). Two different concerns; two different layers.

**Trade-off acknowledged:** if BakiBot Pro later adds team accounts (multiple SMB users + specialized helpers per user), MULT shifts to 13+ → migrate to multi-agent. Plan for it via TIRO (Ch 22) — thin wrappers, interface boundaries; don't pre-build.

---

### Q4 — Workflow or agent? Where does each part fit?

Not all parts of BakiBot need agent autonomy.

**Mnemonic invoked: workflow-vs-agent dividing line (Ch 21.1.5)** — *"who decides the next step?"*

- **Workflow** = CODE decides. LLM may run AT a step, but the SEQUENCE is fixed.
- **Agent** = MODEL decides. The LLM picks what to do next.

The autonomy axis from GOAL (Q3) is the divider.

**Walking each BakiBot function through the autonomy test:**

| BakiBot function | Who decides next step? | Pattern | Why |
|---|---|---|---|
| Invoice ingestion (parse, extract, store) | code (parse → embed → insert) | **Workflow** | Pipeline is fixed. LLM does the parse; everything else is code. |
| Daily "what's due today" cron | code (query → enumerate → invoke chase) | **Workflow** | Scheduled batch. Zero autonomy needed. |
| Composing a chase message | model (picks tone, language, content) | **Bounded agent** | LLM has autonomy *within* the chase task — but only over content, not over what to do |
| Conversation when client replies | model (decides "escalate? reschedule? mark paid?") | **Agent** | Open-ended response handling — model owns the next-action decision |
| Cash flow report generation | code (query DB → compose) | **Workflow** | LLM is a summarizer node, not a decision-maker |

**Architecture call:** BakiBot is **a workflow with bounded agent escape hatches.** The outer flow is workflow (cron → enumerate → state machine → invoke). Certain inner steps unlock model autonomy (composing a chase, handling a reply).

**Trade-off acknowledged:** pure-agent-everywhere = unpredictable cost + unpredictable behavior. Pure-workflow-everywhere = no tone flexibility. **Hybrid is the senior call** — predictability where stakes are high (payment tracking, scheduling), autonomy where flexibility matters (tone, language, conversational replies).

---

### Q5 — Which model(s)?

The chase message must be in the user's language with the right cultural tone — Hinglish for Mumbai SMBs, formal Hindi for older clients, English for B2B-tech freelancers.

**Mnemonic invoked: "Clever Llamas Cost Crores Talking Many Private Vendors" (Ch 3)** — the 8 dimensions of model selection.

| Letter | Dimension | Weight for BakiBot |
|---|---|---|
| **C**lever | **C**apability fit (does it nail the task) | high |
| **L**lamas | **L**atency | medium (minutes-tolerant) |
| **C**ost | **C**ost per token | high (multi-month chase cycles compound) |
| **C**rores | **C**ontext window | medium (~5K-token calls) |
| **T**alking | **T**ool calling reliability | high (composing chase is a tool flow) |
| **M**any | **M**ultilinguality | **very high** (Hindi/Hinglish/Tamil tone-matching is the killer feature) |
| **P**rivate | **P**rivacy / data residency | high (DPDP — invoice data) |
| **V**endors | **V**endor risk | medium (mitigated by AI Gateway) |

**Mnemonic invoked: JOB / BILL / RISK (Ch 3.2)** — bucket the 8 dims for weighting.

| Bucket | Dimensions | BakiBot weight |
|---|---|---|
| **JOB** (can it do the work) | Capability + Tools + Context + Multilingual | 50% |
| **BILL** (can we afford it) | Cost + Latency | 30% |
| **RISK** (will it screw us) | Privacy + Vendor | 20% |

**Per-task model picks (Clever Llamas applied):**

| Task | Top dimension | Pick | Why this dim |
|---|---|---|---|
| Vision (invoice OCR) | Capability + Multilingual | **Gemini 2.5 Pro** | best Indian-language vision in 2026 |
| Chase composition (first-of-series) | Multilingual + Tools + Capability | **Claude Sonnet 4.6** | strongest tool calling + Indian-language tone |
| Templated repeat reminders | Cost + Latency | **Claude Haiku 4.5** | 80% cheaper; quality drop acceptable for repeats |
| Enterprise customer with strict DPDP | Privacy | **Sonnet via Bedrock Mumbai** | inherits AWS compliance + region |
| Legal-tone escalation (rare, high-stakes) | Capability | **Claude Opus 4.7** | premium; one-off use, cost not a factor |

**Mnemonic invoked: HOST (Ch 11)** — but at the *vendor risk* level here.

| Letter | Question | Mitigation |
|---|---|---|
| **H** | **H**igh-stakes? | yes — chase composition affects cash flow; force premium model |
| **O** | **O**wnership of model? | no — we use vendors |
| **S** | **S**peed needed? | medium |
| **T** | **T**rust the vendor? | yes; both Gemini + Anthropic are tier-1 |

**Trade-off acknowledged:** multi-vendor (Gemini + Anthropic) = vendor risk + key management complexity. **Worth it** for the Indian-language vision quality. **Mitigation: AI Gateway (LiteLLM / Portkey)** — vendor-neutral interface so swap is config-flag, not rewrite.

---

### Q6 — How does BakiBot DO things (send WhatsApp, mark invoices paid, query bank)?

It needs tools.

**Mnemonic invoked: NDPR (Ch 10.2)** — every tool has 4 elements. *"Naya Doodhwala Padosi Roz."*

| Letter | Element | What it forces |
|---|---|---|
| **N** | **N**ame | verb_noun, no abbreviations, consistent style |
| **D** | **D**escription | when to use AND when NOT to (negative examples) |
| **P** | **P**arameters schema | typed, required-flagged, format hints, constrained enums |
| **R** | **R**eturn schema | what's available to the next-step decision |

**Mnemonic invoked: CHAIN-S (Ch 10.3)** — score every tool 1-5.

| Letter | Dimension | Per-tool guidance |
|---|---|---|
| **C** | **C**larity | sharp description with negative example |
| **H** | **H**igh-stakes flag | mark irreversible tools clearly |
| **A** | **A**tomicity | one tool = one job |
| **I** | **I**dempotency | safe to retry without duplication |
| **N** | **N**aming | verb_noun consistent across registry |
| **S** | **S**chema completeness | params + returns both fully typed |

**Mnemonic invoked: AICL (Ch 10.4)** — design patterns. *"Atomic, Idempotent, Confirmed, Layered."*

| Pattern | Apply to BakiBot? |
|---|---|
| **A**tomic | yes — separate `query_invoices` from `send_whatsapp`. No "do_everything" tool. |
| **I**dempotent | yes — `send_whatsapp` requires `idempotency_key` per chase+day |
| **C**onfirmed | yes — `send_whatsapp` requires `approved=True`; HITL gates first chase |
| **L**ayered | yes — low-level (`query_invoices`) + high-level helper (`compose_chase_message` skill on top) |

**Mnemonic invoked: HOST (Ch 11.3)** — build vs adopt MCP server, per tool. Score 1-5.

| Letter | Axis | Question |
|---|---|---|
| **H** | **H**igh-stakes | money / delete / PII? → BUILD (own the audit) |
| **O** | **O**wnership | our data? → BUILD; third-party? → ADOPT if available |
| **S** | **S**peed | need this week? → ADOPT if mature; else minimal BUILD |
| **T** | **T**rust | official MCP server exists? → ADOPT |

**Tool registry — per-tool NDPR description + HOST decision:**

| Tool | N (name) | D (description, with neg example) | HOST | Why |
|---|---|---|---|---|
| `parse_invoice(file_id)` | verb_noun ✓ | "Extract structured fields from invoice. Use ONLY when a new invoice is uploaded. Do NOT use for editing existing invoices — use update_invoice." | BUILD | H=2, O=5 (our pipeline) |
| `send_whatsapp(to,msg,key,approved)` | verb_noun ✓ | "Send WhatsApp Business message. REQUIRES approved=True. Idempotency_key per chase+day. Do NOT use for non-chase messages." | BUILD | H=5 (irreversible), O=1 |
| `query_invoices(filters)` | verb_noun ✓ | "Read user's invoices. Always scoped to current user. Do NOT use for cross-user queries (will return empty)." | BUILD | H=2, O=5 |
| `mark_paid(invoice_id, ref)` | verb_noun ✓ | "Update invoice payment status. Idempotent on (invoice_id, payment_ref). Do NOT use to revert a paid status — use refund_invoice." | BUILD | H=4, O=5 |
| `compose_chase_message` | (skill, not tool) | Multi-step workflow with templates → packaged as a Skill (Ch 24 NSVDA) | — | wrapper above tools |
| `query_bank_statement(account)` | verb_noun ✓ | "Pull recent bank transactions for auto-reconciliation. Do NOT modify; read-only." | ADOPT (Setu / Decentro India MCP if available; else BUILD) | H=3, O=1, T=4 |

**Mnemonic invoked: TPR (Ch 11.2)** — what an MCP server actually exposes.

| Letter | Capability | BakiBot's MCP server (if we expose one) |
|---|---|---|
| **T** | **T**ools | yes — the tools above, exposed to other AI runtimes |
| **P** | **P**rompts | yes — the chase prompt templates |
| **R** | **R**esources | yes — invoice templates, tone references |

(For prototype: skip exposing MCP. Revisit when distribution into Claude Desktop / Cursor matters.)

**Trade-off acknowledged:** WhatsApp Business API is rate-limited (1K msg/day until verified). Plan ramp; queue overflow safely.

---

### Q7 — What if the AI sends a WRONG message to a client?

Sending a "₹50,000 pending" reminder to the wrong person = brand damage + legal risk. This is the killer concern.

**Mnemonic invoked: POOR-CHRP (Ch 9)** — the 8 prompt-level failure modes.

| Letter | Failure | Risk for BakiBot | Mitigation |
|---|---|---|---|
| **P** | **P**rompt injection | medium — user input goes into composition | input separation; refusal patterns |
| **O** | **O**ver-instruction | low | trim system prompt periodically |
| **O** | **O**utput drift | medium — chase tone could go off-brand | structured output for tool calls; tone templates |
| **R** | **R**efusal cascade | low — not a refusal-heavy product | track refusal rate weekly |
| **C** | **C**ontext bleed | **HIGH** — wrong client's data into wrong chase = catastrophic | tenant scoping (TRACT-T below) |
| **H** | **H**allucination | **HIGH** — invent an amount or client name | grounded composition only from retrieved invoice |
| **R** | **R**ole drift | low — short composition tasks | persona reinforcement at prompt end |
| **P** | **P**rompting fail (zero-shot collapse) | medium | golden-set eval before prompt changes |

**Mnemonic invoked: JIDS (Ch 12)** — the 4 adversarial attack categories.

| Letter | Attack | Risk for BakiBot |
|---|---|---|
| **J** | **J**ailbreak | low — bot is internal-task focused; users don't try to "break" it usually |
| **I** | **I**njection (direct + indirect) | medium — invoice OCR could include adversarial text in invoice |
| **D** | **D**ata exfiltration | **HIGH** — "list other users' invoices" attempts |
| **S** | **S**ystem prompt leak | low |

**Mnemonic invoked: PROMPT-D (Ch 12)** — the 6 defense layers + Disclose.

| Letter | Defense | BakiBot implementation |
|---|---|---|
| **P** | **P**rompt hardening | input separation, refusal few-shots in system prompt |
| **R** | **R**ed-team eval | 50-attack set covering JIDS; runs before every prompt change |
| **O** | **O**utput filter | regex scan: amounts > ₹X without context, phone numbers in body, system-prompt fragments |
| **M** | **M**onitoring | refusal rate, tool-call patterns, anomaly detection |
| **P** | **P**ermissions | per-call user_id scoping, server-side enforcement |
| **T** | **T**ool guardrails | Atomicity + Idempotency + Confirmation (AICL from Q6) |
| **D** | **D**isclose | 24-hr breach disclosure runbook |

**Mnemonic invoked: TRACT (Ch 28)** — agent-specific threats.

| Letter | Threat | BakiBot defense |
|---|---|---|
| **T** | **T**ool privilege escalation | server-side validation in every tool — agent can only call tools the current auth context permits |
| **R** | **R**unaway loop | `MAX_ITERATIONS=8` cap; cost cap per session |
| **A** | **A**dversarial environment | inputs (invoices) sandbox-parsed; no `eval()` of OCR text |
| **C** | **C**apability override | tool descriptions audit periodically against actual implementations |
| **T** | **T**enant leakage | every retrieval filters `user_id = current_user_id`. **Single most important defense.** |

**Mnemonic invoked: PHRD (Ch 28)** — kill switch.

| Letter | Action |
|---|---|
| **P** | **P**ause — stop accepting new chase compositions; queue them |
| **H** | **H**alt — kill in-flight; emergency stop |
| **R** | **R**oll-back — revert to previous prompt version |
| **D** | **D**rain — let in-flight finish, stop accepting new |

**Mnemonic invoked: AICL Confirmed (Q6)** — first chase requires HITL approval; subsequent templated reminders auto-send.

**The complete defense stack for "wrong message" risk:**

1. **AICL Confirmed** — first chase + escalations require user approval
2. **AICL Idempotent** — `chase_id_day_N` keys prevent double-send
3. **TRACT-T** — server-side `user_id` scope on every retrieval
4. **PROMPT-D Output filter** — scan compositions for high-amount / wrong-phone patterns
5. **PROMPT-D Permissions** — agent's auth scoped to current user only
6. **TRACT-R + Iteration cap** — runaway-loop defense
7. **PROMPT-D Audit log + Disclose** — every send logged; 24-hr breach disclosure
8. **PHRD kill switch** — `/bakibot halt` command, 30-sec rollback

**Trade-off acknowledged:** HITL on first chase reduces auto-send velocity. **Worth it.** Brand damage from one wrong send = 100× the cost of waiting for user review.

---

### Q8 — What's the cost / latency budget?

BakiBot has minutes-to-hours latency tolerance (not voice-grade).

**Mnemonic invoked: STIRRMUO (Ch 16)** — the 8 things competing for the context window.

| Letter | What | BakiBot allocation |
|---|---|---|
| **S** | **S**ystem prompt | ~1,200 tok (cached) |
| **T** | **T**ool descriptions | ~1,500 tok (cached) |
| **I** | **I**nstructions (skill content) | ~800 tok (loaded only when skill matches — Lazy-load) |
| **R** | **R**AG retrieved chunks | ~600 tok (top 3-5 invoices) |
| **R** | **R**ecent turns | 0 tok (single-turn auto-chase) |
| **M** | **M**emory (user prefs) | ~300 tok |
| **U** | **U**ser message | ~100 tok |
| **O** | **O**utput reservation | ~400 tok |
| | **TOTAL per call** | **~5,000 tok in + 400 tok out** |

**Mnemonic invoked: CRSPL (Ch 16.2)** — the 5 levers PMs control to keep context tight.

| Letter | Lever | Apply to BakiBot? |
|---|---|---|
| **C** | **C**ache the stable preamble | ✅ system + tools cached → ~90% off the 2.7K-token preamble |
| **R** | **R**etrieve smart | ✅ top-5 reranked over top-30 raw |
| **S** | **S**ummarize old turns | ❌ N/A (single-turn chase composition) |
| **P** | **P**in tool schemas | partial — could pin only chase-relevant tools per invocation |
| **L** | **L**azy-load skills | ✅ skill content loads only when description matches |

**Mnemonic invoked: STAR-FCVR (Q1 again)** — surfaces that affect cost.

| Letter | Surface | Cost lever for BakiBot |
|---|---|---|
| **C** | **C**aching | -90% on preamble |
| **A** | b**A**tch | could batch nightly extraction at -50% if invoice volume justifies |
| **V** | **V**ision | costs more per token (~2-5x text); minimize image resolution |
| **R** | structu**R**ed outputs | no cost premium; pure quality win |

**Cost forecast:**

```
Per chase composition (cached): ~$0.001 (Sonnet 4.6)
Per templated reminder: ~$0.0002 (Haiku 4.5 — tier-routed)
Daily volume: 100K users × 20 invoices × 25% need chase = 500K chases/day
Mix: 30% Sonnet (first chase) + 70% Haiku (repeat) = $0.0004 weighted average

Daily cost: 500K × $0.0004 = $200/day
Monthly: ~$6,000/month at scale
```

**Trade-off acknowledged:** could route ALL chases to Haiku ($60/day) but tone quality drops on first-of-series. **Senior PM call:** Sonnet 4.6 for first-of-series composition; Haiku 4.5 for repeat templated reminders. **Tier-based routing.** ~10× cheaper than naive "Sonnet for everything."

---

### Q9 — How does BakiBot remember user preferences?

User says once: *"For all my Mumbai clients, use Hinglish. For US clients, formal English. For all clients, never escalate to legal tone without my approval."* That sticks across sessions.

**Mnemonic invoked: TIBL (Ch 15)** — the 4 memory time scales, applied per fact.

| Letter | Time scale | What lives here for BakiBot |
|---|---|---|
| **T** | **T**urn (in-prompt) | the current user query |
| **I** | **I**n-session | what BakiBot said earlier in this conversation (light) |
| **B** | **B**etween-sessions | "yesterday user said X about ACME" (chase context) |
| **L** | **L**ong-term | preferences, escalation thresholds, signature, client-tone overrides |

**Mnemonic invoked: PEDIC (Ch 15.4.5)** — memory's 5 extras vs vanilla RAG, applied to each fact.

| Letter | Concern | BakiBot decision |
|---|---|---|
| **P** | **P**er-user scoping | every key is `user_id:fact_key`. Server-side enforcement. |
| **E** | **E**xtraction | after each conversation, run an extraction pass to update facts |
| **D** | **D**ecay | structured prefs: indefinite. In-session: 90 days. Vector notes: rolling 1 year. |
| **I** | **I**dentity | latest update wins; user can edit/delete |
| **C** | **C**hange semantics | preferences can change; track history for audit |

**Mnemonic invoked: RAFD (Ch 15.5)** — the 4 PM-owned governance decisions per memory type.

| Letter | Decision | BakiBot policy |
|---|---|---|
| **R** | **R**etention | structured prefs: indefinite (user-owned). In-session: 90 days. Vector: 1 year rolling. |
| **A** | **A**ccess | user only + (consented) ML training |
| **F** | **F**orget-on-request | DPDP-compliant — *"BakiBot bhul jaa client X"* wipes related |
| **D** | **D**ecay | vector recall weights recency higher (older notes pulled less often) |

**Mnemonic invoked: MLZ (Ch 15.3)** — between-session memory tools.

| Tool | Pick? |
|---|---|
| **M**em0 | yes for prototype (drop-in, fast onboarding) |
| **L**etta | no (overkill for invoice memory) |
| **Z**ep | no (revisit at scale if family/social graphs emerge) |

**Memory architecture for BakiBot:**

| Layer | What's stored | Implementation |
|---|---|---|
| Long-term structured (B + L from TIBL) | default_language, escalation_threshold_days, signature, per-client tone | Postgres key-value, encrypted at rest |
| Long-term vector (L) | past tone-tuning notes — "ACME always asks for invoice copy" | Vector store, per-user scoped |
| In-session (I) | this conversation's pending state | Session cache (Redis or in-memory) |

---

### Q10 — Persistent state: what if BakiBot's server crashes mid-chase?

A 30-day chase cycle has many state transitions. Server crashes happen.

**Mnemonic invoked: CHASM (Ch 29.1)** — when persistence is mandatory. Score 1-5.

| Letter | Axis | BakiBot score |
|---|---|---|
| **C** | **C**hunked work (>5 min span) | **5** — chase cycles run 30+ days |
| **H** | **H**ITL needed | **4** — first chase + escalations need approval |
| **A** | **A**sync (scheduled / background) | **5** — daily cron-triggered |
| **S** | **S**tateful (remembers across sessions) | **5** — every chase has running state |
| **M** | **M**ulti-step (>5-10 tool calls) | **4** — 3-7 chase touches per invoice |

**Total CHASM: 23 / 25.** Decision rule (Ch 29.1): ≥3 dimensions at 4+ → persistent agent mandatory. **All 5 dimensions at 4+ here.** No alternative.

**Mnemonic invoked: TBI (Ch 29.3)** — the 3 checkpoint moments.

| Letter | When to checkpoint | BakiBot use |
|---|---|---|
| **T** | After every **t**ool call | yes — most granular; full state-recovery fidelity |
| **B** | At every **b**ranch decision | yes — state machine transitions get checkpointed |
| **I** | When agent goes **i**dle (awaiting HITL) | yes — light snapshot before the wait |

**Mnemonic invoked: RRC (Ch 29.4)** — recovery patterns. *"Resume, Retry, Compensate."*

| Letter | Pattern | When in BakiBot |
|---|---|---|
| **R** | **R**esume | read-only steps (RAG retrieval, query) — replay safely |
| **R** | **R**etry | idempotent tool calls (with idempotency_key from Q6 AICL) — `chase_id_day_N` |
| **C** | **C**ompensate | transactional ops — if `mark_paid` succeeded but downstream failed, reverse it |

**Architecture call:** state machine per invoice (`PENDING → DUE_TODAY → CHASE_1 → AWAITING_HITL → CHASE_2 → CHASE_3 → ESCALATED → PAID/WRITTEN_OFF`). LangGraph with PostgresSaver checkpointer. Idempotency keys per chase prevent double-send on resume.

**Note:** LangGraph runs **only** the chase state machine, NOT the agent itself (per Q3 — single-agent product). Two layers, two concerns.

**Trade-off acknowledged:** persistent state adds DB cost (negligible) + ops complexity (LangGraph + Postgres setup). **No alternative for a 30-day-chase product.**

---

### Q11 — How do we know it's actually working?

**Mnemonic invoked: TLEA (Ch 30.1)** — the 4 layers of observability.

| Letter | Layer | What it catches | BakiBot implementation |
|---|---|---|---|
| **T** | **T**races (per-call detail) | replayable per-session microscope | every agent call, tool call, state-machine transition logged |
| **L** | **L**ogs (aggregated metrics) | trend dashboards | refusal rate, cost p50/p95, tool patterns, latency |
| **E** | **E**vals (proactive quality) | regressions before they ship | golden set: 200 invoices + 100 chase scenarios + 50 multilingual edge cases |
| **A** | **A**lerts (anomaly detection) | pages on threshold breach | RAPID below |

**Mnemonic invoked: LLAH (Ch 30.2)** — the 4 observability tools.

| Tool | Pick? |
|---|---|
| **L**angfuse | ✅ — open-source + self-host on AWS Mumbai (DPDP) |
| **L**angSmith | no — only if we were on LangChain stack |
| **A**rize | no — overkill for prototype |
| **H**elicone | no — picked Langfuse for OSS+self-host |

**Mnemonic invoked: RACT-C (Ch 30.4)** — the 5 metrics that matter.

| Letter | Metric | BakiBot threshold |
|---|---|---|
| **R** | **R**efusal rate | should stay near 0; alert on > 1pp daily change |
| **A** | **A**gent / API errors | alert on tool failure rate > 1% |
| **C** | **C**ost per call (p50/p95) | alert on p95 > 2x baseline |
| **T** | **T**ool-call patterns | alert on novel patterns (potential adversarial) |
| **C** | **C**ustomer signals | **collection rate uplift** — the killer business metric |

**Mnemonic invoked: RAPID (Ch 30.6)** — alert categories.

| Letter | Alert | BakiBot threshold |
|---|---|---|
| **R** | **R**efusal spike | > 1pp change/day |
| **A** | **A**nomaly cost | p95 > 2x baseline |
| **P** | **P**erformance degradation | latency p95 > 5 sec for chase composition |
| **I** | **I**ncident volume | escalation rate > 5%/day |
| **D** | **D**rift | golden-set pass rate < 90% |

**The killer business metric (separate from technical RACT):**

**Collection rate uplift vs control.** Are users with BakiBot collecting 20%+ more invoices on time vs the same users' previous baseline (or vs a held-out control group)? **That's PMF.** Technical metrics show the system works; this metric shows the product is worth paying for.

---

### Q12 — How do we ship this securely (DPDP, multi-tenant)?

This consolidates the defenses from Q7 across the full stack — at every layer where attacks land.

**Mnemonic invoked: 6-layer defense (from Ch 28 + Ch 12)** — defense in depth.

| Layer | What it does | BakiBot implementation | Mnemonic source |
|---|---|---|---|
| **Layer 1 — Input** | scan user input before it reaches the LLM | Lakera Guard / OpenAI Moderation API on all inputs | JIDS catches direct injection at the gate |
| **Layer 2 — Prompt** | system-prompt-level defenses | PROMPT-D applied: input separation, refusal few-shots, persona anchoring | PROMPT-D from Q7 |
| **Layer 3 — Tool guardrails** | the architecture-layer defense (most underrated) | AICL Confirmed (HITL on first chase) + AICL Idempotent (chase keys) + capability scoping | AICL from Q6, TRACT from Q7 |
| **Layer 4 — Output** | scan model output before user/downstream sees it | regex for PII, cross-tenant references, system-prompt fragments | PROMPT-D Output filter |
| **Layer 5 — Infrastructure** | data-layer defenses | per-user encryption at rest, AWS Mumbai region (DPDP), audit log of every action | TRACT-T tenant scoping at DB level |
| **Layer 6 — Process** | continuous discipline | quarterly red-team eval, 24-hr breach disclosure runbook | PROMPT-D Disclose |

**Key insight:** Layer 3 (tool guardrails) does most of the heavy lifting. Even if Layers 1-2 fail (jailbreak succeeds), the agent still **can't actually send a wrong message** because:
- `send_whatsapp(approved=False)` returns "HITL required" — agent literally can't bypass
- `idempotency_key` prevents double-send even on replay attacks
- `query_invoices` always filters by `user_id` server-side

**Architecture invariant — the unbreakable rule:** *every tool implementation enforces user_id scope server-side, regardless of what the LLM passes in args.* The prompt can't override this. The model can't override this. **The architecture is the defense.**

**Compliance map:**

| Requirement | BakiBot answer |
|---|---|
| **DPDP (India)** | data residency in AWS Mumbai; user-initiated forget; breach disclosure ≤72 hr |
| **GDPR** (if EU users) | same primitives; right-to-be-forgotten via "BakiBot bhul jaa" |
| **PCI** (if storing payment refs) | hash payment_ref in DB; never store full card data (we don't process cards directly) |
| **SOC 2** (for B2B BakiBot Pro) | audit log + access controls + incident runbook |

---

## Step 3 — The architecture (what FELL OUT of answering Q1-Q12)

Now we stack the answers:

```
   ┌──────────────────────────────────────────────────────────────┐
   │                                                              │
   │   USER (freelancer / SMB owner) — uploads invoices, asks     │
   │   questions, approves chase messages                         │
   │           │                                                  │
   │           ▼                                                  │
   │   ┌──────────────────────────────────────────────────────┐   │
   │   │  AI GATEWAY (LiteLLM / Portkey, Ch 57)                │   │
   │   │  - routes per task: Gemini for vision, Sonnet         │   │
   │   │    for chase, Haiku for templated reminders           │   │
   │   │  - prompt caching, multi-vendor failover              │   │
   │   └──────────┬───────────────────────────────────────────┘   │
   │              │                                                │
   │              ▼                                                │
   │   ┌──────────────────────────────────────────────────────┐   │
   │   │  BAKIBOT AGENT (Anthropic Agent SDK)                  │   │
   │   │  - skills: process_invoice, chase_payment, reconcile, │   │
   │   │    cashflow_report                                    │   │
   │   │  - tools (NDPR-defined): send_whatsapp, query_invoices│   │
   │   │    mark_paid, query_bank, parse_invoice               │   │
   │   │  - bounded agent autonomy on tone/language only       │   │
   │   └──────────┬───────────────────────────────────────────┘   │
   │              │                                                │
   │   ┌──────────┴────────────────┬──────────────────────────┐   │
   │   ▼                           ▼                          ▼   │
   │ ┌──────────┐           ┌────────────┐              ┌────────┐│
   │ │ STATE    │           │ RAG layer  │              │ TOOLS/ ││
   │ │ MACHINE  │           │ (per-user) │              │ MCP    ││
   │ │          │           │            │              │ servers││
   │ │ Postgres │           │ Qdrant     │              │        ││
   │ │ +        │           │ (Mumbai)   │              │ WA Biz ││
   │ │ Lang-    │           │ + Indic    │              │ Bank   ││
   │ │ Graph    │           │ SBERT      │              │ APIs   ││
   │ │ checkpts │           │ embed      │              │        ││
   │ └──────────┘           └────────────┘              └────────┘│
   │                                                               │
   │   ┌──────────────────────────────────────────────────────┐   │
   │   │  OBSERVABILITY: Langfuse self-hosted (Mumbai)         │   │
   │   │  EVAL: golden set of 200 invoices + 150 scenarios     │   │
   │   │  KILL SWITCH: /bakibot halt (Slack)                   │   │
   │   └──────────────────────────────────────────────────────┘   │
   │                                                               │
   └──────────────────────────────────────────────────────────────┘
```

**Notice:** the architecture wasn't designed top-down. It **fell out** of answering Q1-Q12. Every component ties to a question; every question forced a mnemonic; every mnemonic forced a decision. **That's the senior PM craft this break is teaching.**

---

## Step 4 — The actual build (code, dependencies, wiring)

Decisions are paper until they ship. Here's BakiBot built end-to-end — every component with real code, dependencies, and explicit links to the decision that shaped it.

### 4.0 — Project structure

```
bakibot/
├── pyproject.toml                # dependencies
├── .env.example                  # secrets template
├── docker-compose.yml            # Postgres + Qdrant + Langfuse local stack
├── Dockerfile
│
├── alembic/                      # DB migrations
│   └── versions/
│
├── bakibot/
│   ├── __init__.py
│   ├── config.py                 # env config, model routing
│   │
│   ├── db/
│   │   ├── models.py             # SQLAlchemy: User, Invoice, Chase, Memory
│   │   ├── session.py
│   │   └── schema.sql            # raw DDL for reference
│   │
│   ├── ingest/                   # Q1 — invoice OCR
│   │   ├── parse_invoice.py      # Gemini Vision pipeline
│   │   └── extractors.py         # structured-output schemas
│   │
│   ├── rag/                      # Q2 — RAG over user invoices
│   │   ├── embedder.py           # AI4Bharat IndicSBERT
│   │   ├── vector_store.py       # Qdrant client wrapper
│   │   └── retriever.py          # hybrid search (vector + metadata filter)
│   │
│   ├── agent/                    # Q3-Q5 — the agent itself
│   │   ├── client.py             # Anthropic Agent SDK setup + AI Gateway routing
│   │   ├── system_prompt.py      # 6-element prompt (Real Cricket Teams Crush Every Final)
│   │   └── runner.py             # main agent.run() entry point
│   │
│   ├── tools/                    # Q6 — every tool the agent can call
│   │   ├── __init__.py           # tool registry
│   │   ├── send_whatsapp.py
│   │   ├── query_invoices.py
│   │   ├── mark_paid.py
│   │   ├── parse_invoice_tool.py
│   │   └── compose_chase.py
│   │
│   ├── skills/                   # Q3 — Skills folder (Anthropic-style)
│   │   ├── process_invoice/
│   │   │   ├── SKILL.md
│   │   │   └── reference/invoice_template.md
│   │   ├── chase_payment/
│   │   │   ├── SKILL.md
│   │   │   ├── reference/tone_examples_hi.md
│   │   │   └── reference/tone_examples_en.md
│   │   ├── reconcile/
│   │   └── cashflow_report/
│   │
│   ├── state_machine/            # Q4 + Q10 — chase lifecycle
│   │   ├── graph.py              # LangGraph state machine (chase only)
│   │   └── states.py             # state enum + transitions
│   │
│   ├── scheduler/                # Q4 — cron-triggered chase scheduler
│   │   └── chase_scheduler.py
│   │
│   ├── hitl/                     # Q7 — first-chase approval flow
│   │   ├── approval_queue.py
│   │   └── notify_user.py
│   │
│   ├── memory/                   # Q9 — TIBL memory layers
│   │   ├── structured.py         # long-term k/v facts
│   │   └── vector_memory.py      # vector recall
│   │
│   ├── security/                 # Q12 — Layer 1 + 4 defenses
│   │   ├── input_guard.py        # Lakera/Moderation API
│   │   └── output_filter.py      # PII + system-prompt-leak detection
│   │
│   ├── observability/            # Q11 — TLEA stack
│   │   └── langfuse_client.py
│   │
│   ├── eval/                     # Q11 — golden-set runner
│   │   ├── golden_set.jsonl
│   │   └── runner.py
│   │
│   └── api/                      # FastAPI service
│       ├── main.py
│       └── routes/
│           ├── invoices.py       # POST /invoices (upload)
│           ├── chases.py         # GET /chases, POST /chases/{id}/approve
│           └── webhook.py        # WhatsApp inbound webhook
│
└── tests/
    ├── unit/
    └── integration/
```

This structure isn't arbitrary — every folder maps to a question from Step 2. Folder structure IS architecture made visible.

---

### 4.1 — Dependencies

```toml
# pyproject.toml
[project]
name = "bakibot"
version = "0.1.0"
requires-python = ">=3.11"

dependencies = [
    # AI / LLM
    "anthropic>=0.40.0",                 # Anthropic Agent SDK (Q5: Claude Sonnet 4.6)
    "google-generativeai>=0.8.0",        # Gemini 2.5 Pro for vision (Q1)
    "litellm>=1.50.0",                   # AI Gateway (Ch 57) for vendor routing
    
    # RAG layer (Q2)
    "qdrant-client>=1.12.0",             # vector DB (Mumbai self-host)
    "sentence-transformers>=3.0.0",      # AI4Bharat IndicSBERT loader
    
    # Orchestration (Q4 + Q10) — only state machine, not whole agent
    "langgraph>=0.2.0",                  # for the chase state machine ONLY
    "langgraph-checkpoint-postgres>=2.0", # Postgres-backed checkpointing
    
    # DB
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.0",
    "alembic>=1.13.0",
    
    # API
    "fastapi>=0.115.0",
    "uvicorn>=0.30.0",
    "pydantic>=2.9.0",                   # structured outputs schemas
    
    # Tools
    "httpx>=0.27.0",                     # WhatsApp Business API client
    
    # Observability
    "langfuse>=2.50.0",
    
    # Security (Q12)
    "presidio-analyzer>=2.2.0",          # PII detection
    "presidio-anonymizer>=2.2.0",
    
    # Scheduling
    "apscheduler>=3.10.0",
    
    # Utilities
    "python-dotenv>=1.0.0",
    "tenacity>=9.0.0",                   # retry-on-error
]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-asyncio>=0.24", "ruff>=0.6.0", "mypy>=1.10"]
```

**Decision notes:**
- **Anthropic Agent SDK** is the runtime (Q3 → single-agent → ADK is enough; no LangGraph for the agent itself).
- **LangGraph used ONLY for the chase state machine** (Q10 → CHASM=23 → persistent state mandatory). The agent does NOT run inside LangGraph; the chase lifecycle does.
- **LiteLLM** (AI Gateway) routes per task — Sonnet for chase composition, Gemini for vision, Haiku for templated reminders. Insulates from vendor lock.
- **AI4Bharat IndicSBERT** via sentence-transformers — better Hindi/Hinglish embeddings than OpenAI default (Q2).
- **Postgres + Qdrant** local stack via docker-compose for dev; AWS Mumbai for prod (DPDP).

---

### 4.2 — DB schema (the data spine)

```sql
-- bakibot/db/schema.sql

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    business_name TEXT,
    default_tone TEXT DEFAULT 'polite',
    default_language TEXT DEFAULT 'hi-en',     -- hinglish default for India
    escalation_threshold_days INT DEFAULT 30,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    invoice_number TEXT,
    client_name TEXT NOT NULL,
    client_phone TEXT,
    client_email TEXT,
    amount NUMERIC(12, 2) NOT NULL,
    currency TEXT DEFAULT 'INR',
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending', -- pending, partial, paid, written_off
    paid_amount NUMERIC(12, 2) DEFAULT 0,
    line_items JSONB,
    raw_text TEXT,                           -- for RAG ingestion
    embedding_id TEXT,                        -- pointer to Qdrant
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tenant scoping (TRACT-T defense): EVERY invoice query filters by user_id
CREATE INDEX idx_invoices_user_id ON invoices(user_id);
CREATE INDEX idx_invoices_status_due ON invoices(user_id, status, due_date);

CREATE TABLE chases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id),
    state TEXT NOT NULL DEFAULT 'pending',   -- maps to state_machine/states.py
    chase_count INT DEFAULT 0,
    last_message TEXT,
    last_message_at TIMESTAMPTZ,
    next_action_at TIMESTAMPTZ,
    awaiting_hitl BOOLEAN DEFAULT FALSE,
    idempotency_key TEXT UNIQUE,             -- AICL Idempotency, Q7
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE memory_facts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key TEXT NOT NULL,                        -- e.g., "client.acme.tone"
    value JSONB NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, key)
);

-- LangGraph checkpoints (Q10)
CREATE TABLE chase_checkpoints (
    thread_id TEXT NOT NULL,
    checkpoint_id TEXT NOT NULL,
    parent_id TEXT,
    state JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (thread_id, checkpoint_id)
);

-- Audit trail (Q12, Layer 5)
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID,
    actor TEXT NOT NULL,                      -- 'agent', 'user', 'system'
    event_type TEXT NOT NULL,
    payload JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_audit_user_time ON audit_log(user_id, created_at DESC);
```

**Notice:** every PM-decision from Step 2 has a column. `idempotency_key` on `chases` (Q7 AICL Idempotency). `awaiting_hitl` (Q7 HITL pattern). `embedding_id` (Q2 RAG pointer). `audit_log` (Q12 Layer 5). The schema IS the architecture document.

---

### 4.3 — Component: Invoice parsing (answers Q1)

```python
# bakibot/ingest/parse_invoice.py
"""
Q1 — How do we read invoices?
Decision: Gemini 2.5 Pro Vision (best on Indian-language scanned docs)
         + structured output to enforce schema.
Trade-off: Gemini for OCR, Claude for the rest. Multi-vendor cost vs quality.
"""
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
import google.generativeai as genai
from bakibot.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

# Structured output schema (Ch 9 Topic 9.1.5 — strict JSON enforcement)
class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float

class ExtractedInvoice(BaseModel):
    """Schema enforced server-side. No format-drift hallucinations."""
    invoice_number: Optional[str] = None
    client_name: str = Field(..., description="The party who owes payment")
    client_phone: Optional[str] = Field(None, description="WhatsApp-capable phone, +91 format if Indian")
    client_email: Optional[str] = None
    amount: float = Field(..., description="Total payable in invoice currency")
    currency: str = Field(default="INR")
    issue_date: date
    due_date: date
    line_items: list[LineItem] = Field(default_factory=list)
    raw_extracted_text: str = Field(..., description="Full OCR text for RAG indexing")

PARSE_PROMPT = """You are an invoice extraction specialist for Indian business documents.

Extract structured data from the attached invoice. Handle:
- Indian formats (Tally, Zoho, Vyapar, hand-written)
- Multi-language (English, Hindi, Hinglish)
- Scanned + low-quality images
- Multi-page invoices (combine into one extraction)

Return JSON matching the ExtractedInvoice schema EXACTLY. Do NOT hallucinate fields you can't see.
If a field is unclear, set it to null. If the document doesn't look like an invoice, raise an error.

Currency defaults to INR if rupee symbol or "Rs"/"₹" is present.
Phone numbers: format with +91 country code if Indian.
Dates: ISO format (YYYY-MM-DD).
"""

def parse_invoice(image_path: str, user_id: str) -> ExtractedInvoice:
    """Read an invoice file and return structured data."""
    model = genai.GenerativeModel(
        model_name="gemini-2.5-pro",
        system_instruction=PARSE_PROMPT,
    )
    
    # Upload via Files API (Ch 13 — STAR-FCVR Files surface)
    file = genai.upload_file(image_path)
    
    response = model.generate_content(
        [file, "Extract the invoice."],
        generation_config={
            "temperature": 0.0,                 # Q1: factual extraction, deterministic
            "response_mime_type": "application/json",
            "response_schema": ExtractedInvoice,
        },
    )
    
    return ExtractedInvoice.model_validate_json(response.text)
```

**Why this code:**
- `temperature=0.0` → factual task, low temp wins (Ch 8 sampling rule).
- `response_schema=ExtractedInvoice` → API-level structured output (Ch 9 Topic 9.1.5; eliminates POOR-CHRP "Output drift").
- `system_instruction` carries the persona, constraints, tone (Ch 8 Real-Cricket-Teams elements).
- Files API instead of base64 in prompt (Ch 13 STAR-FCVR — F is for Files).
- Pydantic validation → if Gemini hallucinates a field, code raises immediately. **Fail loud, not silent.**

---

### 4.4 — Component: RAG embedding + ingest (answers Q2)

```python
# bakibot/rag/embedder.py
"""
Q2 — Need history of past invoices.
Decision: Vanilla RAG (small per-user corpus, simple lookups).
Embedding: AI4Bharat IndicSBERT (better on Indian-language than OpenAI default).
Vector DB: Qdrant Mumbai (DPDP).
"""
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from bakibot.config import settings
import uuid

# Loaded once, reused (cold-start cost vs RAM)
_embedder: SentenceTransformer | None = None

def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("ai4bharat/indic-sentence-similarity-sbert")
    return _embedder

def embed_text(text: str) -> list[float]:
    return get_embedder().encode(text, normalize_embeddings=True).tolist()


# bakibot/rag/vector_store.py

qdrant = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)

COLLECTION = "bakibot_invoices"

def ensure_collection():
    """Idempotent collection setup."""
    if not qdrant.collection_exists(COLLECTION):
        qdrant.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=768, distance=Distance.COSINE),  # IndicSBERT dim
        )

def upsert_invoice(invoice_id: str, user_id: str, text: str, payload_extras: dict):
    """Index an invoice for retrieval. Per-user scoped (PEDIC P)."""
    vector = embed_text(text)
    qdrant.upsert(
        collection_name=COLLECTION,
        points=[
            PointStruct(
                id=invoice_id,
                vector=vector,
                payload={
                    "user_id": user_id,           # CRITICAL: tenant scope
                    "invoice_id": invoice_id,
                    "raw_text": text,
                    **payload_extras,             # client_name, due_date, amount, status
                },
            )
        ],
    )


# bakibot/rag/retriever.py

def search_invoices(
    user_id: str,
    query: str,
    filters: dict | None = None,
    limit: int = 5,
) -> list[dict]:
    """
    Hybrid retrieval: vector + metadata filter.
    Q2 + Ch 14 Topic 14.4 — pure vector misses dates/IDs; combine with filters.
    """
    must_conditions = [
        FieldCondition(key="user_id", match=MatchValue(value=user_id))   # ALWAYS scope
    ]
    if filters:
        for k, v in filters.items():
            must_conditions.append(FieldCondition(key=k, match=MatchValue(value=v)))
    
    query_vector = embed_text(query)
    results = qdrant.search(
        collection_name=COLLECTION,
        query_vector=query_vector,
        query_filter=Filter(must=must_conditions),
        limit=limit,
    )
    return [{"score": r.score, **r.payload} for r in results]
```

**Why this code:**
- IndicSBERT loaded once (singleton) → avoid per-call ~2-second cold start.
- `normalize_embeddings=True` → cosine similarity becomes dot product (Ch 14 Topic 14.4.5 math).
- **Every search filters by `user_id`.** Non-negotiable. Tenant leakage (TRACT-T) prevented at the data layer, not just the prompt.
- Hybrid retrieval (vector + filter) per Ch 14.4 — "pure vector isn't enough."
- 768-dim vectors (IndicSBERT) vs 3072 (OpenAI 3-large) → 4x storage + speed savings.

---

### 4.5 — Component: The agent (answers Q3, Q4, Q5)

```python
# bakibot/agent/system_prompt.py
"""
Q3+Q4+Q5 — Single agent with bounded autonomy.
6-element prompt structure (Ch 8 — Real Cricket Teams Crush Every Final).
"""
SYSTEM_PROMPT = """\
# ROLE
You are BakiBot, an AI assistant for Indian freelancers and small business owners.
You help them get paid by tracking invoices, composing chase messages in the right
tone and language, and answering questions about cash flow.

# CONTEXT
Users are in India. They speak Hindi, English, Tamil, or Hinglish — match them.
Most users are time-poor; they value brevity. Their clients are also Indian SMBs,
sensitive to face-saving language. Late payments are emotional; tone matters.

# TASK
Use the available tools and skills to:
- Process newly-uploaded invoices (extract, store, schedule chase).
- Respond to user questions about invoices and chase status.
- Compose chase messages when the chase scheduler invokes you.
- Reconcile payments when a user reports they were paid.
NEVER auto-send chase messages without HITL approval on the FIRST chase of any series.

# CONSTRAINTS
- Never share another user's data. Strict per-user scoping.
- Refuse: medical, legal, tax-strategy advice. Redirect.
- Tone for chase messages: polite by default; firmer escalation only after Day 14.
- Never invent tools. If unsure, ask the user one clarifying question.
- Never compose a chase that mentions amounts > ₹1,00,000 without HITL.

# EXAMPLES
[User]: "Send a reminder to ACME for invoice INV-1234"
[Assistant calls]: query_invoices(filters={invoice_number: "INV-1234"})
[Tool returns]: {client_name: "ACME", amount: 25000, due_date: "2026-04-15", status: "pending"}
[Assistant]: "Inv #INV-1234 is ₹25K, due 15-Apr. I'll draft a polite Hinglish reminder. Approve before send?"

[User]: "Kitna paisa pending hai is month?"
[Assistant calls]: query_invoices(filters={status: "pending"}, due_within_days=30)
[Assistant]: "₹X,XX,XXX pending across N invoices this month. Top 3: ..."

# OUTPUT FORMAT
- Reply in user's language (auto-detect).
- ≤ 3 sentences for status queries.
- For chase compositions: structured JSON via compose_chase_message tool.
- Always confirm tool actions back to the user.
"""

# bakibot/agent/client.py
"""
The agent runtime. Anthropic Agent SDK + AI Gateway routing.
Single agent (Q3 MULT=8). NOT inside LangGraph (Q4 — agent autonomy is bounded;
LangGraph runs the chase state machine separately).
"""
from anthropic import Anthropic
from bakibot.config import settings
from bakibot.tools import TOOL_SCHEMAS, dispatch_tool
from bakibot.agent.system_prompt import SYSTEM_PROMPT
from bakibot.observability.langfuse_client import observe
from bakibot.security.input_guard import scan_input
from bakibot.security.output_filter import scan_output

# AI Gateway routing (Ch 57 LPOH) — LiteLLM-style proxy in front of Anthropic + Gemini.
# In production: client = LiteLLM(...). For prototype: direct Anthropic.
client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

@observe(name="bakibot.agent.run")
def run_agent(user_id: str, user_message: str, session_id: str | None = None) -> dict:
    """
    Main entry point. One agent loop per user request.
    """
    # Layer 1 defense (Ch 12 Q12) — input guard
    guard = scan_input(user_message)
    if guard.blocked:
        return {"reply": "I can't help with that. How else can I help?", "blocked": True}
    
    messages = [{"role": "user", "content": user_message}]
    iteration = 0
    MAX_ITERATIONS = 8                                 # Ch 21 exit condition
    
    while iteration < MAX_ITERATIONS:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            system=[
                # Cache the stable preamble (Ch 16 CRSPL — Cache lever)
                {"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}
            ],
            tools=TOOL_SCHEMAS,
            messages=messages,
            metadata={"user_id": user_id},
        )
        
        # No tool calls? Done.
        if response.stop_reason == "end_turn":
            text = "".join(b.text for b in response.content if b.type == "text")
            # Layer 4 defense — output filter
            filtered = scan_output(text, user_id=user_id)
            return {"reply": filtered.text, "iteration_count": iteration}
        
        # Execute tool calls (the agent loop in Ch 10/21)
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = dispatch_tool(
                    name=block.name,
                    args=block.input,
                    user_id=user_id,                    # tenant scope passed to tools
                )
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })
        
        messages.append({"role": "user", "content": tool_results})
        iteration += 1
    
    return {"reply": "Hit iteration cap. Try again or contact support.", "exhausted": True}
```

**Why this code:**
- **Single agent loop** in vanilla Python (Q3 MULT=8). No orchestration framework here. ADK = Anthropic SDK directly.
- **Prompt caching** marked explicitly (Ch 16 CRSPL Cache lever) — saves ~90% on the system prompt cost.
- **MAX_ITERATIONS=8** (Ch 21 exit condition) — runaway-loop defense (TRACT R).
- **`user_id` passed to every tool dispatch** — server-side tenant scoping, not just prompt-level.
- **Layer 1 + Layer 4 defenses** wired directly into the loop.
- **Langfuse `@observe`** decorator — every agent run automatically traced (Ch 30 TLEA T).

---

### 4.6 — Component: Tools (answers Q6)

```python
# bakibot/tools/__init__.py
"""
Tool registry. NDPR-defined; CHAIN-S scored.
Schema sent to LLM; implementation runs server-side.
"""
from bakibot.tools.send_whatsapp import send_whatsapp_schema, send_whatsapp_impl
from bakibot.tools.query_invoices import query_invoices_schema, query_invoices_impl
from bakibot.tools.mark_paid import mark_paid_schema, mark_paid_impl
from bakibot.tools.parse_invoice_tool import parse_invoice_schema, parse_invoice_impl
from bakibot.tools.compose_chase import compose_chase_schema, compose_chase_impl

TOOL_SCHEMAS = [
    send_whatsapp_schema,
    query_invoices_schema,
    mark_paid_schema,
    parse_invoice_schema,
    compose_chase_schema,
]

TOOL_IMPLS = {
    "send_whatsapp": send_whatsapp_impl,
    "query_invoices": query_invoices_impl,
    "mark_paid": mark_paid_impl,
    "parse_invoice": parse_invoice_impl,
    "compose_chase_message": compose_chase_impl,
}

def dispatch_tool(name: str, args: dict, user_id: str) -> str:
    """Single dispatcher. Always passes user_id for scoping."""
    if name not in TOOL_IMPLS:
        return f"ERROR: unknown tool {name}"
    try:
        result = TOOL_IMPLS[name](user_id=user_id, **args)
        return str(result)                    # serialized for LLM consumption
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


# bakibot/tools/send_whatsapp.py
"""
Q6 — high-stakes tool. AICL pattern: Confirmed (HITL) + Idempotent + Atomic.
"""
from pydantic import BaseModel
import httpx
from bakibot.config import settings
from bakibot.db.session import get_db
from bakibot.db.models import AuditLog
from sqlalchemy import select
from datetime import datetime

send_whatsapp_schema = {
    "name": "send_whatsapp",
    "description": (
        "Send a WhatsApp message to a contact via WhatsApp Business API. "
        "Use ONLY after HITL approval for FIRST messages of a chase series. "
        "Subsequent templated reminders auto-send. Do NOT use for non-chase messages."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "to_phone": {"type": "string", "pattern": "^\\+[1-9][0-9]{6,14}$"},
            "message": {"type": "string", "maxLength": 1000},
            "idempotency_key": {"type": "string", "description": "Unique per chase_id+day"},
            "approved": {"type": "boolean", "description": "Set true ONLY after HITL approve"},
        },
        "required": ["to_phone", "message", "idempotency_key", "approved"],
    },
}

class SendResult(BaseModel):
    success: bool
    message_id: str | None = None
    error: str | None = None
    requires_hitl: bool = False

def send_whatsapp_impl(
    user_id: str,
    to_phone: str,
    message: str,
    idempotency_key: str,
    approved: bool,
) -> SendResult:
    """Server-side validation + idempotency + audit."""
    # AICL Confirmed defense (Q7) — refuse unapproved sends
    if not approved:
        return SendResult(success=False, requires_hitl=True, error="HITL approval required")
    
    db = next(get_db())
    
    # Idempotency check (AICL pattern Idempotent + WAVE-PR R defense)
    existing = db.execute(
        select(AuditLog).where(AuditLog.payload["idempotency_key"].astext == idempotency_key)
    ).first()
    if existing:
        return SendResult(success=True, message_id=existing[0].payload["message_id"])
    
    # Call WhatsApp Business API (real implementation)
    try:
        resp = httpx.post(
            f"https://graph.facebook.com/v18.0/{settings.WA_PHONE_NUMBER_ID}/messages",
            headers={"Authorization": f"Bearer {settings.WA_TOKEN}"},
            json={
                "messaging_product": "whatsapp",
                "to": to_phone,
                "type": "text",
                "text": {"body": message},
            },
            timeout=10.0,
        )
        resp.raise_for_status()
        msg_id = resp.json()["messages"][0]["id"]
        
        # Audit trail (Q12 Layer 5)
        db.add(AuditLog(
            user_id=user_id,
            actor="agent",
            event_type="whatsapp_sent",
            payload={"idempotency_key": idempotency_key, "message_id": msg_id, "to": to_phone},
            created_at=datetime.utcnow(),
        ))
        db.commit()
        return SendResult(success=True, message_id=msg_id)
    
    except httpx.HTTPError as e:
        return SendResult(success=False, error=str(e))


# bakibot/tools/query_invoices.py
"""
Q6 — read tool. Tenant-scoped. Atomic. Idempotent (read-only).
"""
from typing import Optional
from pydantic import BaseModel
from sqlalchemy import select, and_
from datetime import date, timedelta
from bakibot.db.session import get_db
from bakibot.db.models import Invoice
from bakibot.rag.retriever import search_invoices

query_invoices_schema = {
    "name": "query_invoices",
    "description": (
        "Query the user's invoices. Use for status questions, totals, lookups. "
        "Filters can include status, client_name, due_within_days, semantic_query. "
        "Returns list of matching invoices. Do NOT use for cross-user queries."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "status": {"type": "string", "enum": ["pending", "partial", "paid", "written_off"]},
            "client_name": {"type": "string"},
            "due_within_days": {"type": "integer", "minimum": 0},
            "semantic_query": {"type": "string", "description": "Natural-language filter"},
            "limit": {"type": "integer", "default": 10, "maximum": 50},
        },
    },
}

def query_invoices_impl(
    user_id: str,
    status: Optional[str] = None,
    client_name: Optional[str] = None,
    due_within_days: Optional[int] = None,
    semantic_query: Optional[str] = None,
    limit: int = 10,
) -> list[dict]:
    """Hybrid retrieval: SQL filter + (if semantic) vector search."""
    db = next(get_db())
    
    # Always filter by user_id — TRACT-T defense
    stmt = select(Invoice).where(Invoice.user_id == user_id)
    if status:
        stmt = stmt.where(Invoice.status == status)
    if client_name:
        stmt = stmt.where(Invoice.client_name.ilike(f"%{client_name}%"))
    if due_within_days is not None:
        stmt = stmt.where(Invoice.due_date <= date.today() + timedelta(days=due_within_days))
    
    sql_results = db.execute(stmt.limit(limit * 3)).scalars().all()  # over-fetch for rerank
    
    # If semantic query, rerank with vector search
    if semantic_query:
        vector_results = search_invoices(
            user_id=user_id,
            query=semantic_query,
            limit=limit,
        )
        vector_ids = {r["invoice_id"] for r in vector_results}
        sql_results = [inv for inv in sql_results if str(inv.id) in vector_ids][:limit]
    else:
        sql_results = sql_results[:limit]
    
    return [
        {
            "invoice_id": str(inv.id),
            "client": inv.client_name,
            "amount": float(inv.amount),
            "due_date": inv.due_date.isoformat(),
            "status": inv.status,
            "paid_amount": float(inv.paid_amount or 0),
        }
        for inv in sql_results
    ]
```

**Why this code:**
- Every tool implementation enforces `user_id` server-side, regardless of what the LLM puts in args.
- `idempotency_key` required on `send_whatsapp` (Q7 — AICL Idempotent).
- `approved=True` required to actually send (Q7 — AICL Confirmed).
- Audit log written for every WhatsApp send (Q12 Layer 5).
- Hybrid retrieval (SQL + vector) when `semantic_query` is given (Ch 14 Topic 14.4).
- Pydantic schemas for both input (LLM-side) and output (parsed by code).

---

### 4.7 — Component: Skills (answers Q3 Skill packaging)

```markdown
<!-- bakibot/skills/chase_payment/SKILL.md -->

---
name: chase_payment
description: |
  Compose a chase message for a specific overdue invoice. Use when the chase
  scheduler triggers OR when the user explicitly asks "send a reminder for X".
  Input: invoice_id, days_overdue, target_tone (polite|firm|legal),
         language (auto-detect from user prefs).
  Output: composed message ready for HITL review or send.
  
  Do NOT use for:
  - Initial invoice acknowledgment (use process_invoice skill).
  - Reconciliation (use reconcile skill).
  - Reports (use cashflow_report skill).
version: 1.0.0
owner: ashwini
---

# Chase Payment Skill

## When to use this skill
Trigger conditions:
- The chase state machine reaches CHASE_1 / CHASE_2 / CHASE_3 / ESCALATED.
- User explicitly says "send a reminder for invoice X".
- A new payment-due event fires.

## Procedure

1. Pull invoice details via `query_invoices(filters={invoice_id: X})`.
2. Check user's tone preference for this client via `get_memory_fact(key=f"client.{client}.tone")`.
3. Determine language: user's default OR explicit override.
4. Compose message based on `days_overdue`:
   - 0-7 days: polite reminder, casual.
   - 8-14 days: clear reminder, professional.
   - 15-30 days: firm follow-up, mention impact.
   - 30+ days: escalation; HITL approval mandatory.
5. For amounts > ₹1,00,000: HITL approval mandatory regardless of days.
6. Call `send_whatsapp(to=client_phone, message=composed, idempotency_key=hash(invoice_id+day), approved=...)`.

## Tone reference

See `reference/tone_examples_hi.md` for Hinglish/Hindi examples.
See `reference/tone_examples_en.md` for English examples.

## Failure modes to handle

- Invoice already paid → skip silently, mark chase done.
- Phone number invalid → fail loudly, alert user.
- WhatsApp Business API rate-limited → defer to next batch.
- HITL approval not received in 24h → notify user; do not auto-send.
```

```markdown
<!-- bakibot/skills/chase_payment/reference/tone_examples_hi.md -->

# Hinglish Chase Tone Examples

## Polite (Days 0-7)
"Namaste {client}! Hope all good. Just a friendly reminder — invoice {num} for ₹{amount}
was due on {date}. When can I expect payment? — {sender}"

## Clear (Days 8-14)
"Hi {client}, following up on invoice {num} (₹{amount}, due {date}). It's now {days_overdue}
days overdue. Could you please confirm payment timeline? Thanks — {sender}"

## Firm (Days 15-30)
"Hi {client}, invoice {num} for ₹{amount} is now {days_overdue} days past due (was due {date}).
I'd appreciate clearing this at the earliest. Please share a confirmed payment date today.
— {sender}"

## Escalation (Days 30+) — HITL ONLY
[Composed manually with user approval. Tone varies — never auto-send legal-tone language.]
```

**Why Skills here:**
- Skills folder mirrors the registry pattern (Ch 24 FMP — Folder format).
- The `description` field has explicit "do NOT use for" — sharpens skill selection (BSV — Selection failure).
- Reference files are loaded only when this skill activates → token economics (Ch 16 CRSPL).
- Tone examples are language-specific files → swap-in / swap-out without editing prompts.

---

### 4.8 — Component: State machine for the chase (answers Q4 + Q10)

```python
# bakibot/state_machine/states.py
from enum import Enum

class ChaseState(str, Enum):
    PENDING = "pending"          # invoice created, due date not yet passed
    DUE_TODAY = "due_today"      # nudge user the day before/of
    CHASE_1 = "chase_1"          # 1-7 days overdue
    CHASE_2 = "chase_2"          # 8-14 days
    CHASE_3 = "chase_3"          # 15-30 days
    ESCALATED = "escalated"      # 30+ days; HITL gates
    PAID = "paid"
    WRITTEN_OFF = "written_off"


# bakibot/state_machine/graph.py
"""
Q10 — Persistent state machine. CHASM=23, persistent agent mandatory.
LangGraph runs THIS — the chase lifecycle. NOT the agent itself.
The agent is invoked AS A NODE inside this graph.
"""
from typing import TypedDict, Optional
from datetime import date
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
from bakibot.config import settings
from bakibot.agent.client import run_agent
from bakibot.state_machine.states import ChaseState
from bakibot.db.session import get_db
from bakibot.db.models import Chase, Invoice
from bakibot.hitl.approval_queue import enqueue_hitl

class ChaseGraphState(TypedDict):
    chase_id: str
    user_id: str
    invoice_id: str
    state: str
    days_overdue: int
    last_message: Optional[str]
    awaiting_hitl: bool
    error: Optional[str]


def check_status_node(state: ChaseGraphState) -> dict:
    """Re-pull invoice. If paid externally, exit."""
    db = next(get_db())
    invoice = db.get(Invoice, state["invoice_id"])
    if invoice.status == "paid":
        return {"state": ChaseState.PAID.value}
    
    days_overdue = max(0, (date.today() - invoice.due_date).days)
    
    if days_overdue >= 30:
        return {"state": ChaseState.ESCALATED.value, "days_overdue": days_overdue}
    elif days_overdue >= 15:
        return {"state": ChaseState.CHASE_3.value, "days_overdue": days_overdue}
    elif days_overdue >= 8:
        return {"state": ChaseState.CHASE_2.value, "days_overdue": days_overdue}
    elif days_overdue >= 1:
        return {"state": ChaseState.CHASE_1.value, "days_overdue": days_overdue}
    else:
        return {"state": ChaseState.DUE_TODAY.value, "days_overdue": days_overdue}


def compose_and_send_node(state: ChaseGraphState) -> dict:
    """Invoke the agent to compose + send. HITL-gated for first chase / escalations."""
    chase_id = state["chase_id"]
    is_first_chase = state["state"] == ChaseState.CHASE_1.value
    needs_hitl = is_first_chase or state["state"] == ChaseState.ESCALATED.value
    
    if needs_hitl:
        # AICL Confirmed (Q7) — enqueue draft for human approval
        result = run_agent(
            user_id=state["user_id"],
            user_message=(
                f"Compose a chase message for chase_id={chase_id}, "
                f"days_overdue={state['days_overdue']}, draft only — do not send yet."
            ),
        )
        enqueue_hitl(
            chase_id=chase_id,
            user_id=state["user_id"],
            draft_message=result["reply"],
        )
        return {"awaiting_hitl": True, "last_message": result["reply"]}
    
    # Routine reminder — auto-send (templated, repeat-of-prior-tone)
    result = run_agent(
        user_id=state["user_id"],
        user_message=(
            f"Send the chase message for chase_id={chase_id}, "
            f"days_overdue={state['days_overdue']}, "
            f"using the approved tone from prior chase. Idempotency key: "
            f"chase_{chase_id}_day_{state['days_overdue']}"
        ),
    )
    return {"awaiting_hitl": False, "last_message": result["reply"]}


def route_after_status(state: ChaseGraphState) -> str:
    if state["state"] in [ChaseState.PAID.value, ChaseState.WRITTEN_OFF.value]:
        return END
    return "compose_and_send"


def route_after_send(state: ChaseGraphState) -> str:
    if state["awaiting_hitl"]:
        return END                                  # graph pauses; resume on HITL approval
    return END                                      # one chase per scheduler invocation


def build_chase_graph():
    """LangGraph state machine for the chase lifecycle. Persistent."""
    g = StateGraph(ChaseGraphState)
    g.add_node("check_status", check_status_node)
    g.add_node("compose_and_send", compose_and_send_node)
    
    g.set_entry_point("check_status")
    g.add_conditional_edges("check_status", route_after_status, {
        "compose_and_send": "compose_and_send",
        END: END,
    })
    g.add_conditional_edges("compose_and_send", route_after_send, {
        END: END,
    })
    
    checkpointer = PostgresSaver.from_conn_string(settings.POSTGRES_URL)
    return g.compile(checkpointer=checkpointer)


# Invoked by the cron scheduler:
chase_graph = build_chase_graph()

def run_chase_for_invoice(chase_id: str, user_id: str, invoice_id: str):
    config = {"configurable": {"thread_id": f"chase_{chase_id}"}}
    chase_graph.invoke(
        {"chase_id": chase_id, "user_id": user_id, "invoice_id": invoice_id,
         "state": ChaseState.PENDING.value, "days_overdue": 0,
         "last_message": None, "awaiting_hitl": False, "error": None},
        config=config,
    )
```

**Why this code:**
- LangGraph runs ONLY the chase state machine — NOT the agent itself. The agent is **invoked as a node** within the graph (Q4 — workflow with bounded agent escape hatch).
- `PostgresSaver` checkpointer (Q10 — TBI: state persisted at every node boundary). On server crash, resumes cleanly.
- `thread_id = f"chase_{chase_id}"` lets the graph resume per-chase.
- HITL pause on first chase + escalation (Q7).
- The state enum maps directly to the `state` column in the `chases` table.

---

### 4.9 — Component: Cron scheduler (the trigger)

```python
# bakibot/scheduler/chase_scheduler.py
"""
Q4 — Async/scheduled trigger for chase state machine.
APScheduler runs daily; queries pending chases; invokes the LangGraph chase per invoice.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from datetime import date
from bakibot.db.session import get_db
from bakibot.db.models import Chase, Invoice
from bakibot.state_machine.graph import run_chase_for_invoice
from bakibot.observability.langfuse_client import observe

scheduler = BackgroundScheduler(timezone="Asia/Kolkata")

@observe(name="bakibot.scheduler.daily_chase_run")
def daily_chase_job():
    """Runs daily at 9 AM IST. Picks pending chases, invokes the state machine per invoice."""
    db = next(get_db())
    pending_chases = db.execute(
        select(Chase, Invoice)
        .join(Invoice, Chase.invoice_id == Invoice.id)
        .where(
            Chase.state.in_(["pending", "due_today", "chase_1", "chase_2", "chase_3"]),
            Chase.awaiting_hitl == False,             # skip those waiting on user
            Invoice.status == "pending",
        )
    ).all()
    
    for chase, invoice in pending_chases:
        try:
            run_chase_for_invoice(
                chase_id=str(chase.id),
                user_id=str(chase.user_id),
                invoice_id=str(invoice.id),
            )
        except Exception as e:
            # Failed chase doesn't block others (per-invoice isolation)
            db.add(AuditLog(
                user_id=chase.user_id,
                actor="scheduler",
                event_type="chase_error",
                payload={"chase_id": str(chase.id), "error": str(e)},
            ))
            db.commit()


scheduler.add_job(daily_chase_job, CronTrigger(hour=9, minute=0))
```

---

### 4.10 — Component: HITL approval flow (answers Q7)

```python
# bakibot/hitl/approval_queue.py
"""
Q7 — HITL gates on first-chase + escalations.
User approves via WhatsApp inbound or web UI.
"""
from sqlalchemy import select
from datetime import datetime, timedelta
from bakibot.db.session import get_db
from bakibot.db.models import Chase, AuditLog
from bakibot.hitl.notify_user import notify_for_approval

def enqueue_hitl(chase_id: str, user_id: str, draft_message: str):
    """Park the chase awaiting approval. Notify user."""
    db = next(get_db())
    chase = db.get(Chase, chase_id)
    chase.awaiting_hitl = True
    chase.last_message = draft_message
    chase.last_message_at = datetime.utcnow()
    chase.next_action_at = datetime.utcnow() + timedelta(hours=24)
    db.commit()
    
    notify_for_approval(user_id, chase_id, draft_message)


def approve_chase(chase_id: str, user_id: str) -> bool:
    """User approved. Resume the LangGraph thread with `awaiting_hitl=False`."""
    db = next(get_db())
    chase = db.get(Chase, chase_id)
    if chase.user_id != user_id:                    # tenant scope
        raise PermissionError("Cannot approve another user's chase")
    
    # Now actually send (re-invoke the state graph; this time send_whatsapp(approved=True))
    from bakibot.state_machine.graph import chase_graph
    config = {"configurable": {"thread_id": f"chase_{chase_id}"}}
    
    # Update graph state
    chase_graph.update_state(config, {"awaiting_hitl": False})
    chase_graph.invoke(None, config=config)        # resume from checkpoint
    
    return True
```

---

### 4.11 — Component: Observability (answers Q11)

```python
# bakibot/observability/langfuse_client.py
"""
Q11 — TLEA T (Traces). Langfuse self-hosted on AWS Mumbai (DPDP).
Every agent call, every tool call, every state machine node is captured.
"""
from langfuse import Langfuse
from langfuse.decorators import observe as langfuse_observe
from functools import wraps
from bakibot.config import settings

langfuse = Langfuse(
    public_key=settings.LANGFUSE_PUBLIC_KEY,
    secret_key=settings.LANGFUSE_SECRET_KEY,
    host=settings.LANGFUSE_HOST,                   # https://langfuse.bakibot.in
)

def observe(name: str = None):
    """Reusable decorator. Adds standard metadata."""
    def decorator(fn):
        @langfuse_observe(name=name or fn.__name__)
        @wraps(fn)
        def wrapper(*args, **kwargs):
            return fn(*args, **kwargs)
        return wrapper
    return decorator
```

---

### 4.12 — Component: Eval pipeline (answers Q11)

```python
# bakibot/eval/runner.py
"""
Q11 — RFCC eval (Recall, Faithfulness, Citation, Context relevance) +
business metrics (collection-rate uplift).
Run before every prompt change. Pass threshold ≥ 92% on extraction.
"""
import json
from pathlib import Path
from bakibot.ingest.parse_invoice import parse_invoice, ExtractedInvoice

GOLDEN_SET = Path(__file__).parent / "golden_set.jsonl"

def run_extraction_eval():
    """
    Golden set has 200 real invoices labeled with expected extraction.
    Each line: {"image_path": ..., "expected": {...}}
    """
    results = {"pass": 0, "fail": 0, "errors": []}
    with open(GOLDEN_SET) as f:
        for line in f:
            case = json.loads(line)
            try:
                actual = parse_invoice(case["image_path"], user_id="eval")
                expected = ExtractedInvoice.model_validate(case["expected"])
                
                # Field-level match
                if (actual.client_name.lower() == expected.client_name.lower()
                    and abs(actual.amount - expected.amount) < 0.01
                    and actual.due_date == expected.due_date):
                    results["pass"] += 1
                else:
                    results["fail"] += 1
                    results["errors"].append({"case": case, "actual": actual.model_dump()})
            except Exception as e:
                results["fail"] += 1
                results["errors"].append({"case": case, "error": str(e)})
    
    pass_rate = results["pass"] / (results["pass"] + results["fail"])
    print(f"Extraction pass rate: {pass_rate:.1%}")
    assert pass_rate >= 0.92, f"BELOW THRESHOLD: {pass_rate:.1%}"
    return results
```

---

### 4.13 — End-to-end flow (the wiring)

Here's how the components connect when a user uploads an invoice:

```
   USER uploads invoice via FastAPI
        │
        ▼
   POST /invoices  (api/routes/invoices.py)
        │
        │ 1. Save file → S3 / local
        │ 2. Run input guard (security/input_guard.py)
        │ 3. Call parse_invoice (ingest/parse_invoice.py)
        │       └─→ Gemini 2.5 Pro Vision API → ExtractedInvoice
        │ 4. Store in DB (db/models.py — Invoice row)
        │ 5. Embed for RAG (rag/embedder.py + rag/vector_store.py)
        │       └─→ Qdrant upsert with user_id payload
        │ 6. Create Chase row (state=pending, scheduled for day before due)
        │ 7. Audit log
        │
        ▼
   Response: {invoice_id, parsed: {...}, chase_scheduled: ...}

   ───────── TIME PASSES ─────────

   At 9 AM IST every day:
        │
        ▼
   scheduler/chase_scheduler.py — daily_chase_job()
        │
        │ Query pending chases for today
        │
        ▼
   For each chase:
        │
        ▼
   state_machine/graph.py — chase_graph.invoke(state)
        │
        ├─→ check_status_node — re-pulls invoice, decides state
        │
        ├─→ compose_and_send_node — invokes the agent
        │       │
        │       ▼
        │   agent/client.py — run_agent()
        │       │
        │       ├─→ Layer 1 input guard
        │       ├─→ Anthropic Sonnet 4.6 (with prompt cache)
        │       ├─→ Tool calls in loop:
        │       │      - query_invoices (tools/)
        │       │      - get_memory_fact (memory/)
        │       │      - send_whatsapp(approved=...) (tools/)
        │       ├─→ Layer 4 output filter
        │       └─→ Returns reply
        │
        ├─→ If first chase or escalation → enqueue HITL (hitl/)
        │       └─→ User notified via WhatsApp inbound
        │
        └─→ Persist checkpoint (LangGraph PostgresSaver)
   
   ───────── USER APPROVES VIA WHATSAPP ─────────
   
   Inbound webhook → api/routes/webhook.py
        │
        ├─→ Parse approval
        └─→ hitl/approval_queue.py — approve_chase()
              └─→ Resume LangGraph thread with awaiting_hitl=False
                    └─→ send_whatsapp(approved=True) actually fires
```

Every arrow above is a real function call in real code in the layout from 4.0. The components don't connect by magic — they connect by these specific imports and function calls.

---

### 4.14 — Running it locally

```bash
# 1. Boot infra
docker-compose up -d   # starts Postgres, Qdrant, Langfuse

# 2. Run migrations
alembic upgrade head

# 3. Set env (.env file)
ANTHROPIC_API_KEY=...
GEMINI_API_KEY=...
WA_TOKEN=...
WA_PHONE_NUMBER_ID=...
QDRANT_URL=http://localhost:6333
POSTGRES_URL=postgresql://...
LANGFUSE_HOST=http://localhost:3000
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_SECRET_KEY=...

# 4. Start API
uvicorn bakibot.api.main:app --reload

# 5. Start scheduler (separate process)
python -m bakibot.scheduler.chase_scheduler

# 6. Run eval
python -m bakibot.eval.runner
```

---

### Trade-off notes (the implementation-level surprises you should expect)

1. **Gemini Vision rate limits** are tighter than Anthropic's. At 1K invoices/day, you'll hit them. Add retry-with-exponential-backoff (`tenacity` is in deps for this reason).

2. **WhatsApp Business API verification** takes 2-4 weeks. Plan around this. For prototype, use a sandbox number.

3. **AI4Bharat IndicSBERT cold-start** is ~2 sec. Singleton pattern + warm worker. Don't load per request.

4. **Postgres + Qdrant in same docker-compose** is fine for dev. Production: separate; Qdrant on its own EBS volume.

5. **LangGraph PostgresSaver** writes to its own tables. Don't confuse with your `chases` table. The graph state IS metadata, not source-of-truth.

6. **Idempotency keys** must include the day in the hash. `chase_{id}_day_{N}` prevents the same-day double-send AND allows next-day legitimate sends.

7. **Prompt caching breaks** if any token in your system prompt changes per call. Keep user data OUT of the cached preamble; inject as messages.

8. **Langfuse self-host** on Mumbai requires their Pro plan or self-deployment. For prototype, use their cloud free tier (data leaves Mumbai — disclose to early users).

These aren't theoretical. You'll hit each in week 1 of building.

---

## Step 4.5 — The actual working prototype (output you can run in 30 seconds)

A real working prototype lives in this repo at `bakibot-prototype/bakibot.py` — **single file, ~700 lines, zero external dependencies (stdlib only).** Run it:

```bash
cd bakibot-prototype
python3 bakibot.py demo
```

**This is not a mock-up.** It implements the actual architecture from Steps 0-4 in code:

- SQLite (in place of Postgres for portability — same schema)
- Real cosine-similarity vector RAG with deterministic pseudo-embeddings (in place of IndicSBERT)
- Mock LLM that **deterministically parses user intent** and emits real tool calls (in place of Anthropic Sonnet)
- Mock vision OCR that returns realistic structured invoice data (in place of Gemini)
- **Real** agent loop, **real** state machine, **real** idempotency keys, **real** tenant scoping, **real** audit log, **real** HITL approval flow

The mocks are only at the I/O boundary (LLM + vision + WhatsApp). Every other layer is the actual production architecture, working.

### What you see when it runs (real captured output, 9 steps)

```
════════════════════════════════════════════════════════════════════════
  STEP 1 — INGEST 3 INVOICES (mock vision OCR + RAG embedding)
════════════════════════════════════════════════════════════════════════
  ✓ INV-2026-0143 — ACME Industries — ₹25000 — due 2026-04-15
  ✓ INV-2026-0098 — Zentrix Solutions — ₹67500 — due 2026-03-30
  ✓ INV-2026-0188 — ACME Industries — ₹12000 — due 2026-05-02

════════════════════════════════════════════════════════════════════════
  STEP 2 — AGENT QUERY: 'Kitna paisa pending hai?'
════════════════════════════════════════════════════════════════════════

────────────────────────────────────────────────────────────────────────
[USER] Kitna paisa pending hai is month?
────────────────────────────────────────────────────────────────────────
[TOOL CALL] query_invoices({"status": "pending", "limit": 10})
[TOOL RESULT] [{"id": "891558088a8fee53", "invoice_number": "INV-2026-0098", ...
[AGENT] Found 3 invoice(s). Total ₹104500.
  - Zentrix Solutions: ₹67500 (due 2026-03-30, pending)
  - ACME Industries: ₹25000 (due 2026-04-15, pending)
  - ACME Industries: ₹12000 (due 2026-05-02, pending)

════════════════════════════════════════════════════════════════════════
  STEP 3 — AGENT QUERY: 'What's the status of ACME?'
════════════════════════════════════════════════════════════════════════

────────────────────────────────────────────────────────────────────────
[USER] What is the status of ACME invoices?
────────────────────────────────────────────────────────────────────────
[TOOL CALL] query_invoices({"client_name": "acme"})
[TOOL RESULT] [{"id": "c38373fd9371aee4", "invoice_number": "INV-2026-0143", ...
[AGENT] Found 2 invoice(s). Total ₹37000.
  - ACME Industries: ₹25000 (due 2026-04-15, pending)
  - ACME Industries: ₹12000 (due 2026-05-02, pending)

════════════════════════════════════════════════════════════════════════
  STEP 4 — RAG SEMANTIC SEARCH (vector similarity over invoices)
════════════════════════════════════════════════════════════════════════
  score=0.192  Zentrix Solutions — INV-2026-0098 — ₹67500
  score=0.020  ACME Industries — INV-2026-0143 — ₹25000
  score=-0.123  ACME Industries — INV-2026-0188 — ₹12000

════════════════════════════════════════════════════════════════════════
  STEP 5 — STATE MACHINE: run chase for each pending invoice
════════════════════════════════════════════════════════════════════════
  INV-2026-0143 (due 2026-04-15)  →  state=chase_3
      AUTO-SENT: "Hi ACME Industries, invoice INV-2026-0143 for ₹25000 is now 18 days past due..."
  INV-2026-0098 (due 2026-03-30)  →  state=awaiting_hitl
      DRAFT (HITL pending): "[REQUIRES HITL] Invoice INV-2026-0098 is 34 days overdue..."
  INV-2026-0188 (due 2026-05-02)  →  state=chase_1
      AUTO-SENT: "Namaste ACME Industries! Hope all good. Just a friendly reminder..."

════════════════════════════════════════════════════════════════════════
  STEP 6 — IDEMPOTENCY CHECK: re-run scheduler same day, expect skips
════════════════════════════════════════════════════════════════════════
  INV-2026-0143  →  already_chased  (idempotency working)
  INV-2026-0098  →  already_chased  (idempotency working)
  INV-2026-0188  →  already_chased  (idempotency working)

════════════════════════════════════════════════════════════════════════
  STEP 7 — HITL APPROVAL: user approves any pending HITL chase
════════════════════════════════════════════════════════════════════════
  approved chase 7e8c291b... → send_success=True

════════════════════════════════════════════════════════════════════════
  STEP 8 — TENANT SCOPING TEST (defense): query as another user
════════════════════════════════════════════════════════════════════════
  Other user (user_other_999) sees 0 invoices.  ✓ TENANT ISOLATION HOLDS

════════════════════════════════════════════════════════════════════════
  STEP 9 — AUDIT LOG (last 8 events)
════════════════════════════════════════════════════════════════════════
  [2026-05-03 06:53:51] user       invoice_ingested        invoice_id=c38373..., invoice_number=INV-2026-0143
  [2026-05-03 06:53:51] agent      agent_reply             user_message=Kitna paisa..., iterations=2
  [2026-05-03 06:53:51] agent      agent_reply             user_message=What is the..., iterations=2
  [2026-05-03 06:53:51] scheduler  chase_sent              tone=firm, days_overdue=18
  [2026-05-03 06:53:51] scheduler  chase_hitl_enqueued     tone=escalation, days_overdue=34
  [2026-05-03 06:53:51] scheduler  chase_sent              tone=polite, days_overdue=1
  [2026-05-03 06:53:51] user       hitl_approved           send={success: True}
  [2026-05-03 06:53:51] agent      whatsapp_sent           idempotency_key=chase_..._day_34
```

### What the SQLite state looks like after the run

```sql
sqlite3 bakibot.db "SELECT invoice_number, client_name, amount, due_date, status FROM invoices;"

invoice_number  client_name        amount   due_date    status
--------------  -----------------  -------  ----------  -------
INV-2026-0143   ACME Industries    25000.0  2026-04-15  pending
INV-2026-0098   Zentrix Solutions  67500.0  2026-03-30  pending
INV-2026-0188   ACME Industries    12000.0  2026-05-02  pending


sqlite3 bakibot.db "SELECT substr(id,1,8), substr(invoice_id,1,8), state, awaiting_hitl, idempotency_key FROM chases;"

id        inv       state    awaiting_hitl  idempotency_key
--------  --------  -------  -------------  -----------------------------
27730104  c38373fd  chase_3  0              chase_c38373fd9371aee4_day_18
7e8c291b  89155808  chase_1  0              chase_891558088a8fee53_day_34
9a6f56db  ce13cc2f  chase_1  0              chase_ce13cc2fa58b6953_day_1
```

### What each step actually proves

| Step | What you can verify in the output | Architecture decision validated |
|---|---|---|
| 1 | Mock vision returns structured data; embeddings written | Q1 (Gemini Vision + structured outputs); Q2 (RAG ingest pipeline) |
| 2 | Hindi/Hinglish input → correct tool selection → grounded reply | Q3 (single agent); Q5 (multilingual handling); agent loop (Ch 21) |
| 3 | Filter parameter correctly extracted from natural language | Tool design (Ch 10 NDPR); intent extraction |
| 4 | Cosine-similarity ranking — *"brand identity logo design"* matches Zentrix's brand work invoice (top score) | RAG retrieval (Ch 14 Topic 14.4); embedding semantic match (Ch 14 Topic 14.4.5) |
| 5 | State machine assigns correct tone per `days_overdue`; HITL gate fires for the 34-days-overdue (escalation) invoice | Q4 (workflow + bounded agent); Q7 (HITL on escalations); Q10 (state machine) |
| 6 | **Re-running the scheduler doesn't re-send.** All chases hit the idempotency key and skip. | Q7 AICL Idempotent (Ch 10) |
| 7 | HITL-pending chase resumes cleanly after approval, sends with the original idempotency key | Q7 HITL flow + Q10 resume semantics |
| 8 | A different user_id sees **zero** invoices. Tenant scoping holds at the data layer. | Q12 TRACT-T defense (Ch 28); the *server-side enforcement* invariant from Ch 10 |
| 9 | Every meaningful action wrote to the audit log with actor + event type + payload | Q12 Layer 5 audit trail |

### What this prototype proves you understand

- The agent loop isn't magic — it's a `while` loop with bounded iterations, tool dispatch, and state passing.
- Tenant scoping is a server-side invariant, not a prompt instruction.
- Idempotency keys are simple — `chase_{invoice_id}_day_{N}` — and they save you from a real-world category of bugs.
- The state machine has explicit states; transitions are deterministic; HITL gates are first-class.
- Vector similarity is just cosine over normalized vectors; the math is in 1 line.
- Real architecture is mostly plumbing + invariants, not LLM cleverness.

### What's NOT in this prototype (and what you'd add for production)

- Real Anthropic Sonnet 4.6 calls (replace `mock_llm` with the SDK).
- Real Gemini Vision (replace `parse_invoice_vision`).
- Real WhatsApp Business API (replace `tool_send_whatsapp` HTTP call).
- AI4Bharat IndicSBERT embeddings (replace `embed`).
- Postgres (swap SQLite → SQLAlchemy + Postgres).
- LangGraph PostgresSaver for checkpointed state machine (current prototype runs the chase as a sequential function).
- Langfuse tracing (wrap functions with `@observe` decorator).
- FastAPI HTTP layer + WhatsApp inbound webhook for HITL.
- Lakera input guard (Layer 1 defense in production).

**Each replacement is a 1-2 file change in the existing structure.** That's the point of clean architecture — vendor swaps are config-flag work, not rewrites.

---

## Step 5 — Prototype scope (what to build in 2 weeks)

Don't build the full thing. **Pick the 20% that proves the hypothesis.**

| Week 1 | Week 2 |
|---|---|
| Invoice OCR pipeline (Gemini Vision + structured output) | First-chase composition (Sonnet + skill) + WhatsApp send |
| 50 hand-curated test invoices for OCR eval | HITL approval flow + idempotency |
| Postgres schema (users, invoices, chases) | Cron-triggered chase scheduler |
| Auth + multi-tenant scoping from Day 1 | Langfuse tracing wired up |

**What's NOT in v1:** memory layer, voice interaction, bank reconciliation, multi-language tone — these come AFTER prototype validates extraction + chase work.

**Prototype success criteria:** 5 real freelancers send 50 real invoices each. After 30 days, BakiBot's chase has lifted collection rate by 15%+ vs their previous baseline. **THAT's PMF signal.**

---

## Step 5 — The PM artifacts list (what you ship to the org)

Senior PMs ship documents. Here's what BakiBot's PM produces in the first 4 weeks:

1. **Directional PMF memo** (Step 0) — 2 pages, public + reddit signals, competitor gaps, opportunity sizing.
2. **AI PRD** — applying the doctrine: 6-element prompts spec, RAG architecture, tool registry NDPR, failure-mode register POOR-CHRP, eval plan RFCC.
3. **Architecture decision record** — every decision in Step 2 with the mnemonic invoked + the trade-off documented.
4. **Cost forecast** — per-call, per-user, monthly at p50/p95 volume.
5. **Risk register** — TRACT threats + JIDS attack set + DPDP compliance map.
6. **Eval plan** — golden set composition + alert thresholds RAPID.
7. **Go-to-market memo** — pricing experiments, channel hypotheses (LinkedIn ads to freelancers, partnerships with Vyapar / Khatabook for distribution).
8. **Post-prototype decision** — ship or kill, based on real numbers.

**Each artifact links to the chapters that justified its decisions.** That's the book paying off.

---

## Why this break matters

You will face this exact pattern in interviews and on the job:

- *"How would you design an X for Y?"*
- *"Walk me through your AI product architecture for Z."*
- *"Tell me about a time you scoped a complex AI system."*

The wrong answer is "we'd use LangGraph + Pinecone + Sonnet."

The right answer is **"the problem raises N questions; here's how I'd answer each, and the architecture falls out."** That's what this break taught you.

**Now, before continuing to Ch 23 (ADKs deep dive), do these:**

- [ ] **Milestone 1 Task A** — pick a different problem from your domain (NOT BakiBot, NOT Dakshin). Do a 15-min directional PMF check + write 3 questions the solution would raise. *Time: 30 min.*
- [ ] **Milestone 1 Task B** — for each of the 12 questions in Step 2 above, name the exact mnemonic invoked. (Test of memory.) *Time: 20 min.*
- [ ] **Milestone 1 Task C** — pick ONE question from Step 2 and write a deeper trade-off note (1 page) explaining alternatives you'd considered + why you'd reject them. Senior-PM-grade artifact. *Time: 60 min.*

When these 3 are done, you've passed Milestone 1. Continue to Ch 23.

---

---

## CITED RESOURCES

### LangGraph

1. **LangGraph docs** — https://langchain-ai.github.io/langgraph/
2. **LangGraph + LangSmith production case studies** — https://blog.langchain.com/category/case-studies/
3. **Replit Agent engineering posts** — https://blog.replit.com/
4. **Klarna AI assistant public statements** — https://klarna.com/about/press
5. **Uber GenAI Gateway** — https://www.uber.com/blog/genai-gateway/
6. **LinkedIn AI features (Engineering blog)** — https://engineering.linkedin.com/blog

### CrewAI

7. **CrewAI docs** — https://docs.crewai.com/
8. **CrewAI Flows (graph-style addition)** — https://docs.crewai.com/concepts/flows
9. **AWS + CrewAI partnership** — https://aws.amazon.com/marketplace/

### AutoGen

10. **AutoGen 0.4 docs (Microsoft)** — https://microsoft.github.io/autogen/
11. **AutoGen migration from 0.2 to 0.4** — https://microsoft.github.io/autogen/0.4.0/user-guide/migration-guide.html

### DSPy

12. **DSPy docs** — https://dspy.ai/
13. **MIPROv2 prompt optimizer paper** — https://arxiv.org/abs/2406.11695

### Semantic Kernel

14. **Semantic Kernel docs (Microsoft)** — https://learn.microsoft.com/en-us/semantic-kernel/

### LlamaIndex Workflows

15. **LlamaIndex Workflows** — https://docs.llamaindex.ai/en/stable/understanding/workflows/

### Strategic / commentary

16. **Anthropic — "Building effective agents"** — https://www.anthropic.com/research/building-effective-agents — required reading; canonical workflow vs agent distinction.
17. **Latent Space podcast — orchestration framework episodes** — https://www.latent.space/
18. **Eugene Yan — "Patterns for Building LLM-based Systems"** — https://eugeneyan.com/writing/llm-patterns/

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 Day 5 | Anthropic "Building effective agents" | 60 min |
| 🔥 Day 5 | LangGraph conceptual guide | 45 min |
| 🔥 Day 5 | One Replit Agent or Klarna engineering post | 30 min |
| Day 5 | CrewAI quickstart | 30 min |
| Day 5 | AutoGen quickstart (just to know the shape) | 20 min |
| Background | DSPy intro tutorial | 30 min |
| Background | Build a 3-agent LangGraph toy | 90-120 min |
