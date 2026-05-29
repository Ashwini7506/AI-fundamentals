# Chapter 29 — Persistent / Long-Running Agents

## The opening question

> *Devin codes for hours. Lindy runs daily morning routines. Replit Agent ships entire features overnight. **How does an agent survive a server restart, a network blip, a crashed sub-task — and resume cleanly? What state does it persist, and what does the PM own?***

Long-running agents are the **2026 frontier of AI products.** They're how you get from "AI does one thing per call" to "AI does a 4-hour task autonomously and reports back when done." **The architecture for this is not the same as a chat agent.** This chapter teaches the state, recovery, and operational concerns specific to persistent agents.

---

## Why persistent design is a PM problem

Engineering will say "we'll add a database." That's not a persistent-agent design. **Persistent agents need:**

- **State machine semantics** — what stages exist, what transitions are valid
- **Checkpointing strategy** — when state is saved, what's recoverable
- **Recovery semantics** — on resume, where does work pick up
- **Failure modes** — what happens when the model is wrong / a tool fails / the environment changes
- **HITL (human-in-the-loop) checkpoints** — when to pause for approval
- **Operational visibility** — can ops see what state the agent is in

PM owns these decisions; engineering implements within them.

---

## Topic 29.1 — When agents need persistence

### Single-call agents (no persistence)

```
User: "Set alarm for 7am"
Agent: extracts intent, calls set_alarm, replies "done"
[Done. State discarded.]
```

No persistence needed. State lives in the request.

### Multi-call session agents (in-memory state)

```
30-minute voice conversation with Dakshin.
State = conversation history, working memory.
Lives in: in-memory + cache. Drops at session end.
```

Light persistence: cache for the session.

### Long-running task agents (mandatory persistence)

```
"Lindy: triage my inbox every morning at 7am, draft replies for high-priority emails, leave for me to review."
State = the agent's running context, partial completions, pending HITL approvals.
Lives in: durable database with checkpoints.
Survives: restarts, crashes, model swaps.
```

This is where persistent agent design kicks in.

### When persistence becomes mandatory — **CHASM**

> **"Chunked work, HITL, Async, Stateful, Multi-step"**

Score 1-5; ≥3 dimensions at 4+ = persistent agent.

| Letter | Axis | Question |
|---|---|---|
| **C** | **C**hunked work | Does work span > 5 minutes? |
| **H** | **H**ITL | Are there approval checkpoints with humans? |
| **A** | **A**sync | Is work async (e.g., scheduled, background)? |
| **S** | **S**tateful | Does the agent need to remember work across sessions? |
| **M** | **M**ulti-step | Is the agent doing > 5-10 tool calls? |

For Dakshin's main voice loop: CHASM = low. **No persistence needed.**

For Dakshin's "remind me to take my pill every day at 8am for the next 3 months" feature: CHASM = high. **Persistence required.**

---

## Topic 29.2 — The state machine model

### The mental model

A long-running agent is a **state machine:**

```
   ┌─────────────┐
   │   PENDING   │ ← created; not started yet
   └──────┬──────┘
          │ start
          ▼
   ┌─────────────┐
   │   RUNNING   │ ← model is iterating
   └──────┬──────┘
          │
          ├──── needs HITL ────► ┌─────────────────┐
          │                      │  AWAITING_HITL  │ ← human approval needed
          │                      └──────┬──────────┘
          │                             │ approved / rejected
          │                             ▼
          │                          back to RUNNING (or FAILED)
          │
          ├──── tool failed ────► ┌─────────────┐
          │                       │ RECOVERING  │ ← retry / fallback
          │                       └──────┬──────┘
          │                              │
          │                              ▼
          │                          back to RUNNING (or FAILED)
          │
          ├──── done ────► ┌─────────────┐
          │                │  COMPLETED  │
          │                └─────────────┘
          │
          └──── unrecoverable ────► ┌─────────────┐
                                    │   FAILED    │
                                    └─────────────┘
```

**Every long-running agent is in exactly one state at all times.** Transitions are explicit + logged. Persistence captures (current state + accumulated context).

---

## Topic 29.3 — Checkpointing — what to save when

### The 3 checkpoint moments

**Mnemonic — TBI**

> **"Tool-call boundary, Branch decision, Idle"**

| Letter | Moment | What's saved |
|---|---|---|
| **T** | After every **t**ool call | Full state — most granular, highest recovery fidelity |
| **B** | At every **b**ranch decision | State at each fork in the graph |
| **I** | When agent goes **i**dle (waiting for HITL) | Light snapshot before the wait |

### How LangGraph does it

```python
checkpointer = PostgresCheckpointer()
app = graph.compile(checkpointer=checkpointer)

# every node executes; state persisted to PG after each node
result = app.invoke({"goal": "..."}, config={"thread_id": "user_123_task_456"})

# server restarts; new instance can resume
result = app.invoke(None, config={"thread_id": "user_123_task_456"})  # picks up where it left off
```

LangGraph's checkpointer abstracts this. **Postgres / Redis / SQLite are the common backends.** Pick by scale + ops maturity.

### What to put in state

State should include (everything the agent needs to resume):
- Current step / node ID
- Accumulated context (conversation, RAG retrievals, tool results)
- Working memory (extracted facts, intermediate results)
- HITL approval status
- Cost + iteration counters

**Not in state:** secrets, full PII, things that change externally (re-fetch on resume).

---

## Topic 29.4 — Recovery semantics

### The 3 recovery patterns

**Mnemonic — RRC**

> **"Resume, Retry, Compensate"**

| Letter | Pattern | When |
|---|---|---|
| **R** | **R**esume | Pick up exactly where it left off (deterministic re-entry) |
| **R** | **R**etry | Re-run the failed step (idempotent ops) |
| **C** | **C**ompensate | Undo previous steps; restart from earlier point (transactional ops) |

### When to use each

- **Resume** for read-only / non-side-effecting work: RAG queries, computation.
- **Retry** for idempotent tool calls (with idempotency keys from Ch 10).
- **Compensate** for transactional operations: e.g., paid via UPI but the order failed → refund the payment, retry the order.

For Dakshin's "schedule a payment for tomorrow morning" task: persistence required. If the system reboots between intent capture and payment time, the agent should **resume + retry** (with idempotency key). If the payment partially completes (e.g., debited but order failed), **compensate** (refund + notify).

---

## Topic 29.5 — HITL checkpoints (the design-pattern that makes long-running agents safe)

### The pattern

Long-running agents that take real-world action (payments, sending external messages, deleting data) should pause at **explicit checkpoints** for human approval before irreversible action.

### Implementation

```python
# pseudocode
def schedule_diwali_orders(agent):
    plan = agent.draft_orders()  # multi-step planning
    
    # checkpoint: human approval before placing 50K worth of orders
    yield AwaitHITL(
        message=f"Place these {len(plan.orders)} orders, total ₹{plan.total}?",
        approve_fn=lambda: agent.execute_orders(plan),
        reject_fn=lambda: agent.cancel(plan)
    )
    
    return agent.confirm_to_user(plan)
```

The agent goes into `AWAITING_HITL` state. User gets a notification. User approves or rejects. Agent resumes.

### The PM rules for HITL checkpoints

- **Always for irreversible high-stakes** (payments, data delete, external comms, contract changes).
- **Threshold-based** for medium-stakes (e.g., HITL for orders > ₹10K).
- **Never for low-stakes routine** (don't make users approve every email tagged "promotional").
- **Time-bounded** — if HITL doesn't respond in N hours, default behavior (cancel? notify? retry?).

---

## Topic 29.6 — Real product walkthroughs

### Devin (Cognition Labs)

- **Pattern:** long-running coding agent; can run hours.
- **Persistence:** explicit checkpointing; user can resume / inspect state.
- **HITL:** at PR-creation time (user reviews before merge).
- **Failure mode:** runaway-loop detector + cost cap.
- **Lesson:** even sophisticated long-running agents need explicit HITL gates and operational visibility.

### Lindy daily workflows

- **Pattern:** scheduled triggers; runs every morning at 7am for each user.
- **Persistence:** cron + workflow state in DB; resumes from last completed step on failure.
- **HITL:** drafts emails for review (don't auto-send by default).
- **Lesson:** scheduled long-running agents are basically cron + state machine with LLM nodes.

### Replit Agent

- **Pattern:** ships entire features; runs for tens of minutes to hours.
- **Persistence:** explicit task DB; user can pause / resume / see progress.
- **HITL:** before destructive ops (delete file, modify shared resource).
- **Sandbox:** every code execution in isolated container (Replit's runtime).
- **Lesson:** long-running ≠ unsafe. Sandbox + HITL + state visibility = safe long-running.

### Dakshin's "monthly bill payments" flow (hypothetical)

- **Pattern:** user says once "pay these 5 bills automatically every month."
- **Persistence:** state = (user_id, bill_list, last_paid_dates, schedule).
- **Trigger:** monthly cron; activates the agent.
- **HITL:** if any bill amount changes by > 10%, pause for user confirmation.
- **Compensation:** if a payment partially fails, refund + notify.
- **Lesson:** even simple consumer flows benefit from state-machine thinking when they're recurring.

---

## Tasks for this chapter

- [ ] **Task 29.1** — Memorize CHASM, TBI, RRC. *Time: 20 min.*
- [ ] **Task 29.2** — For Dakshin, identify which features need persistence. Score CHASM. *Time: 30 min.*
- [ ] **Task 29.3** — Design the state machine for Dakshin's "monthly bill payments." Document states, transitions, HITL checkpoints. *Time: 45 min.*
- [ ] **Task 29.4** — Read LangGraph checkpointer docs. *Time: 30 min.*
- [ ] **Task 29.5** — Stretch: implement a 3-state persistent agent in LangGraph (PENDING → RUNNING → COMPLETED) with PostgresCheckpointer. *Time: 90 min.*

**Total: ~3 hours.** Output goes into Section 9 of the Day-5/6 deliverable.

---

## PM checklist

- [ ] I know CHASM and when persistence is mandatory.
- [ ] I can draw a state machine diagram for any long-running agent feature.
- [ ] I know TBI — when to checkpoint.
- [ ] I know RRC — recovery patterns.
- [ ] I have explicit HITL checkpoints for irreversible high-stakes actions.

---

## Self-check questions

1. CHASM — when does persistence become mandatory?
2. Walk through the state machine for a long-running agent.
3. TBI — what gets saved at each moment?
4. RRC — when to use each recovery pattern?
5. Why do Devin / Lindy / Replit Agent all have HITL checkpoints?

---

## Common interview questions

**Q: "How would you design a long-running agent feature?"**

> *State-machine first. Define the states (PENDING → RUNNING → AWAITING_HITL → RECOVERING → COMPLETED → FAILED) and the transitions. Pick a checkpointer — LangGraph + Postgres is the production default. Save state at TBI moments — every tool-call boundary, every branch decision, when going idle. Define recovery semantics per step — RRC: Resume for read-only, Retry for idempotent (with idempotency keys), Compensate for transactional. Add HITL checkpoints for irreversible high-stakes actions. Time-bound HITL waits with a default. Add operational visibility — ops can see what state every agent instance is in. Plus the CHASM check: was persistence even justified, or am I over-engineering? Many teams add it when a single-call design would have worked.*

**Q: "What's the difference between a chat agent and a long-running agent?"**

> *Chat agents are stateless or session-stateful only — state lives in memory or session cache, dropped after. Long-running agents are durably stateful — they survive server restarts, network blips, sub-task failures, even model swaps. They have explicit state machines, persistent checkpoints, recovery semantics, HITL checkpoints, and operational visibility (can ops see what state each agent is in?). Architecturally completely different. The same LangGraph framework can express both, but the design discipline is different. PM signal: I score CHASM before deciding which one — most products think they need long-running, actually need session-stateful, ship faster.*

---

## CITED RESOURCES

1. **LangGraph checkpointers** — https://langchain-ai.github.io/langgraph/concepts/persistence/
2. **Cognition (Devin)** — https://www.cognition.ai/
3. **Lindy.ai** — https://www.lindy.ai/
4. **Replit Agent** — https://replit.com/agent
5. **Anthropic on long-running agents** — https://www.anthropic.com/research/building-effective-agents
6. **Temporal (workflow engine, sometimes used for AI workflows)** — https://temporal.io/
