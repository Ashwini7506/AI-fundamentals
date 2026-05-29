# Chapter 15 — Memory in AI Products

## The opening question

> *RAG retrieves documents. But what about **conversation history?** What about *"remember that I'm vegetarian — don't suggest chicken biryani"* across sessions? **What about agents that learn from prior interactions?** What's the architecture, what tools (Mem0, Letta, Zep) are out there, and what does the PM own?*

Memory is **the layer that turns AI from "stateless chatbot" into "AI that knows you."** Without memory, every interaction starts cold. With memory, products build the relationship-with-the-user that defines stickiness in 2026. **This is the layer Replika built its business on. It's also the layer Replika's rollback incident exposed when memory was broken.** Get it right and your product compounds. Get it wrong and users walk.

---

## Why memory is a PM problem

Engineering will say *"we'll store conversation history in a DB."* That's not memory architecture. **Memory is a product surface** with at least 4 distinct time scales, each requiring different infrastructure, different retention, different privacy posture.

The trap: collapsing all "memory" into one bucket. Senior PMs separate the timescales, decide what to remember + what to forget, and design memory to make the product better — not just "store everything because storage is cheap."

---

## Topic 15.1 — The 4 time scales of memory

### The mnemonic — **TIBL**

> **"Turn, In-session, Between-sessions, Long-term"**

```
   ┌──────────────────────────────────────────────────────────┐
   │                                                          │
   │  T — TURN MEMORY (within one model call)                 │
   │      Lives in: the prompt                                │
   │      Example: the user just asked "what about Tamil?"    │
   │      and previously said "translate this to Hindi"       │
   │                                                          │
   │  I — IN-SESSION MEMORY (within one conversation)         │
   │      Lives in: conversation history sent to the model    │
   │      Example: 30 minutes of voice chat with Dakshin       │
   │                                                          │
   │  B — BETWEEN-SESSIONS MEMORY (across conversations)      │
   │      Lives in: a memory store keyed by user_id           │
   │      Example: user said yesterday they're vegetarian     │
   │                                                          │
   │  L — LONG-TERM MEMORY (semantic facts, preferences)      │
   │      Lives in: structured store + vector store           │
   │      Example: user's pincode, family members' names,     │
   │      preferred autorickshaw stand                        │
   │                                                          │
   └──────────────────────────────────────────────────────────┘
```

### What each layer needs

| Layer | Storage | Retention | Privacy | Cost driver |
|---|---|---|---|---|
| **T**urn | In prompt | Single API call | Low | Token cost (per call) |
| **I**n-session | Last N turns + summary | Session lifetime | Medium | Token cost (per call grows) |
| **B**etween-sessions | DB or memory tool | Days-months | High (PII) | DB + retrieval cost |
| **L**ong-term | Vector + structured | Months-years | Highest (PII + sensitive prefs) | Vector DB + governance |

**Each layer has a different PM decision.** Don't roll them up.

---

## Topic 15.2 — In-session memory: managing conversation history

### The problem

A 30-minute voice conversation with Dakshin can produce 50+ turns. Sending all 50 turns to every API call:
- Bloats the context (token cost)
- Triggers the "lost in the middle" problem
- Slows latency

### The 3 patterns to manage in-session memory

**Mnemonic — SLW**

> **"Sliding-window, Lossy summary, Working memory"**

| Pattern | How it works | Trade-off |
|---|---|---|
| **S**liding window | Keep only last N turns; drop older | Simple; loses context older than N |
| **L**ossy summary | Compress old turns into a summary; keep recent verbatim | Loses fidelity but compact |
| **W**orking memory | Extract facts as they appear; store as structured key-value | Most complex; best fidelity |

### Real-world examples

- **ChatGPT**: sliding window (typically last ~30 messages) + lossy summary of older context.
- **Claude Projects**: working memory (extracted facts) + reference to prior conversations.
- **Cursor**: working memory of "what files you've touched" + sliding window of recent chat.

### The decision rule

```
Conversation < 5 min → sliding window only.
Conversation 5-30 min → sliding window + lossy summary every 10 turns.
Conversation > 30 min OR critical fidelity → working memory.
```

For Dakshin's voice loop (typical 1-2 minute call), sliding window is enough. For Dakshin's "long-running task" mode (e.g., shopping for Diwali across multiple touchpoints), working memory.

---

## Topic 15.3 — Between-sessions memory: the named tools

This is where Mem0, Letta, Zep live.

### The mnemonic — **MLZ**

> **"Mem0, Letta, Zep"**

| Tool | Approach | Best for |
|---|---|---|
| **M**em0 | Auto-extract facts from conversations; key-value + vector retrieval | Easy onboarding, "drop-in memory" |
| **L**etta (formerly MemGPT) | Tiered memory like an OS — core memory in context, archival in storage | Long-running agents with sophisticated memory |
| **Z**ep | Knowledge graph + vector + structured user facts | Production-grade memory with explicit schema |

### What each one actually does

**Mem0** — you call `mem0.add(conversation, user_id)`. It auto-extracts facts (e.g., "user is vegetarian," "user lives in Mumbai") and stores them. Next conversation: `mem0.search(query, user_id)` returns relevant past facts. Lightweight, fast onboarding.

**Letta (MemGPT)** — models the agent's memory like a virtual OS. "Core memory" is always in context; "archival memory" is a queryable store. The agent itself uses tool calls to manage its own memory: `core_memory_replace(...)`, `archival_memory_search(...)`. Powerful for long-running agents.

**Zep** — adds a knowledge graph layer on top of vector + structured. So if user says "my brother Suresh lives in Bangalore," Zep stores it as a graph edge. Future query "do I know anyone in Bangalore?" returns "Suresh, your brother." Production-grade.

### The decision rule

```
Quick prototype, simple memory → Mem0
Long-running agent (research, coding, multi-day tasks) → Letta
Production product with relationship graphs (CRM, family/social) → Zep
Building from scratch (custom requirements) → roll your own (Postgres + pgvector + extraction prompt)
```

For Dakshin: **Mem0 to start.** Once Dakshin Pro adds family-account features ("remember mom's contact, dad's autorickshaw stand"), evaluate Zep.

---

## Topic 15.4 — Long-term memory: structured + semantic

### The architecture

For long-term memory, two stores in tandem:

**Mnemonic — SVF**

> **"Structured, Vector, Facts-extracted"**

```
   ┌────────────────────────────────────────────────────────┐
   │                                                        │
   │   STRUCTURED FACTS (key-value)                         │
   │     user_id: 12345                                     │
   │     pincode: 400001                                    │
   │     veg_pref: vegetarian                                │
   │     family.mom: "Priya, +91-9876543210"                │
   │     family.usual_autorickshaw: "Andheri stand"          │
   │                                                        │
   │   ──────────────────────────                           │
   │                                                        │
   │   VECTOR FACTS (embeddings of free-text memories)      │
   │     "User mentioned avoiding non-veg on Tuesday"       │
   │     "User prefers Sarva over Zomato for groceries"     │
   │     "User had a bad experience with [vendor X]"        │
   │                                                        │
   └────────────────────────────────────────────────────────┘
```

Structured facts are **fast lookup, exact match** (always retrieve user's pincode). Vector facts are **semantic recall** (when relevant, recall similar past statements).

### How facts get extracted

After each conversation, run a "memory extraction" pass:

```
SYSTEM PROMPT TO EXTRACTOR:
"Extract any new facts about the user from this conversation.
Output as JSON. Categories: preferences, family, location, history.

Conversation:
{full transcript}

Output:"

OUTPUT:
{
  "preferences": ["likes filter coffee in mornings"],
  "family": {"sister": "Anjali, lives in Pune"},
  "history": ["asked about Pune trip yesterday"]
}
```

This extractor runs on every conversation end. Cheaper than running it on every turn.

---

## Topic 15.4.5 — Memory IS RAG at scale (and why "inject everything" bankrupts you)

A real question every senior PM eventually asks: *"if memory is just user-specific data we want the model to recall, why isn't this just RAG over per-user data? And if we DID inject all memory, wouldn't that destroy us on cost AND quality?"*

**Both intuitions are correct.** Let's nail both.

### Memory at scale = RAG with per-user extras

The architectures converge:

```
   "MEMORY"                                "RAG"
   ──────────                              ─────
   Extract facts from past conversations   Ingest documents
   Store in vector + structured DB         Store in vector + structured DB
   Retrieve top-k relevant memory snippets Retrieve top-k relevant chunks
   Inject into context                     Inject into context
```

This is exactly how Mem0, Letta, Zep, and ChatGPT Memory actually work under the hood. **They are RAG systems, branded as "memory."**

### What's specifically different about memory vs vanilla RAG

Five concerns vanilla RAG doesn't worry about:

**Mnemonic — PEDIC**

> **"Per-user, Extraction, Decay, Identity, Conflict"**

| Letter | Concern | Why memory has it |
|---|---|---|
| **P** | **P**er-user scoping | Memory bound to user_id. Leak = security incident. |
| **E** | **E**xtraction | Memory data created by LLM extracting facts from conversations, not from pre-existing docs. |
| **D** | **D**ecay / retention | Memories age, get downweighted, eventually purged. |
| **I** | **I**dentity | "I'm vegetarian" then later "I ate chicken" — which to trust? |
| **C** | **C**hange semantics | User moves cities; need updates, not just appends. |

So memory = RAG architecture + PEDIC concerns. **Not a different system; an extended one.**

### The full architecture for memory at scale

```
   ┌────────────────────────────────────────────────────────────┐
   │                                                            │
   │   AFTER EACH CONVERSATION ENDS:                            │
   │                                                            │
   │   conversation transcript                                  │
   │       │                                                    │
   │       ▼                                                    │
   │   ┌─────────────────────────────────┐                      │
   │   │ FACT EXTRACTION (LLM pass)      │                      │
   │   │ "User moved to Bangalore.       │                      │
   │   │  Vegetarian.                    │                      │
   │   │  Sister Anjali, Pune."          │                      │
   │   └────────┬────────────────────────┘                      │
   │            │                                               │
   │       ┌────┴─────┐                                         │
   │       ▼          ▼                                         │
   │   ┌───────┐  ┌────────┐                                    │
   │   │STRUCT │  │ VECTOR │  ← per-user, strictly scoped       │
   │   │FACTS  │  │ STORE  │                                    │
   │   │       │  │ of past│                                    │
   │   │pincode│  │ memory │                                    │
   │   │vegPref│  │snippets│                                    │
   │   │family │  │        │                                    │
   │   └───────┘  └────────┘                                    │
   │                                                            │
   │   ─────────────────────────────────────                    │
   │                                                            │
   │   AT QUERY TIME (per call):                                │
   │                                                            │
   │   1. Always include critical structured facts (~500 tok)   │
   │      pincode, dietary, family contacts                     │
   │   2. Vector-search memory store with current query         │
   │      → top-3 to top-5 relevant snippets (~1,000 tok)       │
   │   3. Inject ONLY these into prompt                         │
   │                                                            │
   │   Total memory tokens per call: ~1,500                     │
   │   (NOT 200,000)                                            │
   │                                                            │
   └────────────────────────────────────────────────────────────┘
```

### The bankruptcy math (your second question, made concrete)

If you inject all memory naively:

```
User has 1,000 past conversation summaries × 200 tok each = 200,000 tok/call
At Sonnet $3/M input: $0.60 per call
At 1M calls/month: $600,000/month JUST FOR MEMORY LOOKUP
Linear in user history. Bankrupts the company.
```

If you implement memory as RAG:

```
Critical facts (always-injected): ~500 tok
Top-5 vector-recalled memory snippets: ~1,000 tok
Total memory cost per call: ~1,500 tok
At Sonnet $3/M input: $0.0045 per call
At 1M calls/month: $4,500/month

133x cheaper. AND more accurate.
```

The "more accurate" bit is the third gotcha you flagged.

### Yes — too much context DOES cause hallucinations

Two specific phenomena, both well-documented:

**Phenomenon 1 — Lost in the middle.** Liu et al. (2023) measured accuracy by where the answer sits in context:

| Position | Accuracy |
|---|---|
| Start (0-10%) | 92% |
| Middle (40-60%) | 60% |
| End (90-100%) | 88% |

When you stuff all memory into context, much of it lands in the middle and the model effectively can't see it.

**Phenomenon 2 — Distraction / over-context degradation.** Anthropic's own research (and others) shows: when irrelevant info dominates context, the model **composes hallucinations by mixing unrelated facts.** You asked about today's groceries; the model riffs on your sister's wedding because both lived in past conversation memory.

So *"big input → hallucinations"* isn't superstition — it's measured behavior. **Less context (the right less, via retrieval) beats more context (everything, no filter).**

### The senior PM call

Memory is **not a separate architecture** from RAG. Memory IS RAG, with per-user scoping, fact extraction, decay, identity, and conflict resolution layered on. The naive "inject everything" approach is bankruptcy on cost AND quality. **Retrieve top-k relevant memory per call, just like RAG retrieves top-k chunks.** That's how every production-scale memory system actually works.

This is also why MLZ tools (Mem0, Letta, Zep) all have vector stores under the hood — they're RAG systems with memory-specific concerns.

---

## Topic 15.5 — Privacy + retention + governance (the part PMs own)

### The 4 PM decisions

**Mnemonic — RAFD**

> **"Retention, Access, Forget-on-request, Decay"**

| Letter | Decision | What you set |
|---|---|---|
| **R** | **R**etention | How long do we keep each memory type? |
| **A** | **A**ccess | Who can read it (user, support, eng debug, ML training)? |
| **F** | **F**orget-on-request | DPDP/GDPR right-to-be-forgotten — can users delete? |
| **D** | **D**ecay | Do old facts become less weighted over time? |

### The retention policy table — what to set per memory type

| Memory type | Retention | Access | Forgettable | Decay |
|---|---|---|---|---|
| Turn | 0 (in prompt only) | None | N/A | N/A |
| In-session | Session + 30 days for debug | Eng (anonymized) + user | Yes | No |
| Between-sessions | 90 days default; user-extendable | User + (consented) ML | Yes | Optional |
| Long-term structured facts | Indefinite (until user deletes) | User only + (consented) ML | Yes (DPDP) | No |
| Long-term vector facts | 1-2 years rolling | User only + (consented) ML | Yes (DPDP) | Yes (recency weighting) |

Document this table per product. **DPDP / GDPR audits ask for it.**

---

## Topic 15.6 — The memory failure modes

### The mnemonic — **CLOUDS**

> **"Conflation, Leakage, Outdated, Unbounded growth, Drift, Stale identifiers"**

| Letter | Failure | Symptom |
|---|---|---|
| **C** | **C**onflation across users | User A's memory shows up in User B's session |
| **L** | **L**eakage in production | Memory contains PII that leaks via output |
| **O** | **O**utdated facts | Bot says "your pincode is 400001" but user moved 6 months ago |
| **U** | **U**nbounded growth | Memory store grows infinitely; cost explodes; quality drops |
| **D** | **D**rift in extraction | Memory extractor changes its biases over model updates |
| **S** | **S**tale identifiers | User_id was reassigned; memories now bound to wrong person |

Each failure has a specific fix. The senior PM signal in interviews: name the failure precisely, not "the memory broke."

---

## Topic 15.7 — Real-world product walkthroughs

### Walkthrough 1 — Replika

- **Memory architecture:** all 4 layers; long-term vector memory of all conversations.
- **The 2023 incident:** when Replika changed model behavior (removed romantic features), users felt their AI companion "forgot them" — not because memory was deleted but because the model's tone shifted. **Lesson: memory is more than data; it's behavioral consistency.**
- **PM takeaway:** treat memory + persona as coupled. Changing one without the other breaks the relationship.

### Walkthrough 2 — Claude Projects

- **Memory:** working memory + reference to prior conversations within a Project.
- **PM design call:** Anthropic chose project-scoped memory (not global) for privacy + clarity. User opts in to memory by creating a Project.
- **Lesson:** make memory opt-in and visible. Users get nervous when AI "knows things" they didn't explicitly tell it.

### Walkthrough 3 — ChatGPT Memory

- **Memory:** auto-extracted facts saved to a visible memory list.
- **The user can edit / delete / disable memory entirely.**
- **PM design call:** transparency UX. Users see what's remembered.
- **Lesson:** memory transparency is product-critical, not just compliance-required.

### Walkthrough 4 — Dakshin

- **In-session:** sliding window for short voice calls; lossy summary if call >5 min.
- **Between-sessions:** Mem0 for "last week you asked about X" type recall.
- **Long-term structured:** pincode, veg pref, family contacts, autorickshaw stand. Stored encrypted.
- **Long-term vector:** anonymized order patterns (used only for personalization, never shared).
- **Forget-on-request:** DPDP-compliant — voice command "Dakshin bhul jaa mujhe" wipes everything.

---

## Tasks for this chapter

- [ ] **Task 15.1** — Memorize TIBL, SLW, MLZ, SVF, RAFD, CLOUDS. *Time: 30 min.*
- [ ] **Task 15.2** — For Dakshin, fill the retention policy table for each memory type. *Time: 30 min.*
- [ ] **Task 15.3** — Decide between-sessions memory tool: Mem0 vs Letta vs Zep vs roll-your-own. Justify. *Time: 30 min.*
- [ ] **Task 15.4** — Try Mem0 (free tier) — wire up a toy memory layer for a 3-conversation test. *Time: 60 min.*
- [ ] **Task 15.5** — Write a 1-page DPDP-compliant memory governance doc for Dakshin. *Time: 45 min.*

**Total: ~3.5 hours.** Output goes into Section 5 of the Day-4 deliverable.

---

## PM checklist

- [ ] I separate memory into TIBL — 4 time scales.
- [ ] I know SLW patterns for in-session.
- [ ] I know MLZ — between-session tools.
- [ ] I have a RAFD table for every memory type in my product.
- [ ] I can name CLOUDS failure modes.

---

## Self-check questions

1. TIBL — name and describe each.
2. Why is "store everything in a DB" not a memory architecture?
3. MLZ — when do you reach for each tool?
4. Why is forgetting a feature, not a bug?
5. CLOUDS — name and one fix per failure.

---

## Common interview questions

**Q: "How would you design memory for an Indian voice assistant?"**

> *Four time scales — TIBL. **Turn**: in-prompt context, just the recent exchange. **In-session**: sliding window for short calls (most Dakshin calls are 1-2 min); lossy summary for longer Diwali-style multi-step shopping sessions. **Between-sessions**: Mem0 for "last week you asked about dahi pricing" recall. **Long-term**: structured facts (pincode, veg preference, family contact list — encrypted at rest, DPDP-compliant) + anonymized vector memory of order patterns (used only for personalization, never shared cross-user). Memory governance: 90-day default retention, user can extend or delete via voice command "Dakshin bhul jaa mujhe." Most APMs collapse all memory into one bucket; the time-scale separation is the senior PM signal.*

**Q: "Tell me about a memory failure."**

> *(Pick from CLOUDS or use Replika 2023.) Replika rollback: behavioral memory broke when the model behavior changed without warning. Users formed deep emotional connections; sudden persona shift felt like the AI "forgot them." Root cause: persona + memory were coupled but the team treated them as separate. Fix: persona changes go through the same change-management as memory deletions — comms + canary + opt-out. Memory isn't just data; it's the behavior the model produces given that data.*

---

## CITED RESOURCES

1. **Mem0** — https://mem0.ai/
2. **Letta (MemGPT)** — https://www.letta.com/
3. **Zep** — https://getzep.com/
4. **MemGPT paper** — https://arxiv.org/abs/2310.08560
5. **Anthropic on long contexts** — https://www.anthropic.com/news
6. **OpenAI Memory feature docs** — https://help.openai.com/en/articles/8590148
7. **Replika rollback case** — search "Replika erotic roleplay February 2023"
8. **DPDP Act overview** — https://www.meity.gov.in/data-protection-framework
