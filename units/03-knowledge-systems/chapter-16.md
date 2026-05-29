# Chapter 16 — Context Engineering as Strategy

## The opening question

> *Sonnet 4.6 has a 200K-token context window. **What goes in it?** System prompt? RAG chunks? Conversation history? Tool definitions? Memory? Skills? **All compete for the same window.** How do PMs allocate this scarce resource, and why is "context engineering" the senior craft of 2026?*

Context engineering is **deciding what the model sees, in what order, with what budget.** It's the layer above prompting and RAG. Get it right and your product is fast, cheap, and accurate. Get it wrong and you fight cost spikes, "lost in the middle" hallucinations, and angry CFOs. **This chapter teaches the budgeting discipline that separates senior AI PMs from "I just throw everything in the prompt" APMs.**

---

## Why context engineering is the senior PM craft

The naive PM treats the context window as infinite ("Sonnet has 200K, just put everything in"). The senior PM treats it as a **budget that must be allocated** the same way an ops manager allocates cloud spend.

Concrete: a 200K-token call on Sonnet 4.6 costs ~$0.60 input alone (without caching). At 1M calls/month, that's $600K/month if you fill the window every call. **The PM who allocates this thoughtfully saves the company a senior engineer's salary every month.**

### The trap most teams fall into

Three common failures:

1. **"Lost in the middle."** Models pay attention to the start and end of long contexts; the middle gets neglected. Stuffing 200K tokens drops accuracy on the middle 50% of content by 20-40%.
2. **Cache-breaking.** Putting per-user data at the start of the prompt invalidates the prompt cache; cost jumps 10x.
3. **Stale context.** Including yesterday's data when today's would have been sufficient — slow, expensive, sometimes wrong.

Context engineering = avoiding all three by design.

---

## Topic 16.1 — The context window as a budget

### The 8 things competing for the window

**Mnemonic — STIRRMUO**

> **"System, Tools, Instructions (skills), RAG, Recent turns, Memory, User message, Output reservation"**

```
   ┌─────────────────────────────────────────────────────────┐
   │  S — SYSTEM PROMPT (persona, refusal rules, constraints) │
   │  T — TOOL DEFINITIONS (NDPR schemas)                     │
   │  I — INSTRUCTIONS (skill content, when triggered)        │
   │  R — RAG-RETRIEVED CHUNKS (top-k from vector DB)         │
   │  R — RECENT CONVERSATION TURNS (in-session memory)       │
   │  M — MEMORY (between-session + long-term)                │
   │  U — USER MESSAGE (the actual question)                  │
   │  O — OUTPUT RESERVATION (max_tokens for response)        │
   └─────────────────────────────────────────────────────────┘

   Total must fit in the model's window (e.g., 200K for Sonnet)
```

### A real Dakshin context budget

```
Sonnet 4.6 window: 200K tokens. But realistic working budget = ~50K.

S — System prompt          1,500 tokens (cached)
T — Tool definitions       3,000 tokens (cached)
I — Skill instructions       800 tokens (loaded only on match)
R — RAG chunks             4,000 tokens (top-5 catalog matches)
R — Recent turns           1,200 tokens (last 10 turns, summarized)
M — Memory                 1,500 tokens (user prefs + recent facts)
U — User message              80 tokens (voice utterance)
O — Output reservation     1,000 tokens
─────────────────────
Total per call:          ~13,000 tokens
```

That's reasonable. Compare to "stuff the window":

```
S — System prompt + every tool ever        15,000 tokens
T — All 30 tools across all skills         12,000 tokens
I — All skill content (no lazy load)       18,000 tokens
R — Top-30 RAG chunks (overkill)           24,000 tokens
R — Full conversation history              20,000 tokens
M — All user history                       30,000 tokens
─────────────────────
Total: ~120,000 tokens per call
```

**At 1M calls/month with caching: ~$2K vs $30K.** Context engineering = $28K/month difference.

---

## Topic 16.2 — The 5 levers PMs control

### The mnemonic — **CRSPL**

> **"Cache, Retrieve smart, Summarize, Pin, Lazy-load"**

| Letter | Lever | What it does |
|---|---|---|
| **C** | **C**ache the stable preamble | System + tools + few-shots cached → 90% cost cut on preamble |
| **R** | **R**etrieve smart | Top-5 reranked > top-30 raw; quality ↑, tokens ↓ |
| **S** | **S**ummarize old turns | Last 5 turns verbatim + summary of older = compact |
| **P** | **P**in tool schemas to relevant ones | Don't load all 30 if only 3 needed for this turn |
| **L** | **L**azy-load skills | Skill content loads only when description matches |

### Worked example — applying the levers to Dakshin

Without levers (naive):

```
Per-call cost: ~$0.045
Latency: ~5 sec (lots of tokens to process)
```

With levers applied:

```
C — System + tools cached → 90% off preamble
R — RAG top-5 reranked vs top-30 raw → 5K tokens not 24K
S — Last 5 turns + summary → 1K not 20K
P — Only relevant tools per intent → 800 tokens not 3000
L — Skills lazy-load → metadata only baseline → 200 tokens not 18K

Per-call cost: ~$0.005
Latency: ~1.5 sec
```

**9× cheaper. 3× faster.** Same quality (often better — less "lost in middle").

---

## Topic 16.3 — The position-in-context decision (where it goes matters)

Models pay more attention to the start and end of context. The middle is where attention spreads thin.

### The position rules

**Mnemonic — "SET-MUF"**

> **"Stable at Start, Memory + User at End, Filler in Middle if at all"**

```
   ┌────────────────────────────────────────┐
   │  HEAD (high attention)                 │
   │   System prompt                        │
   │   Tools                                │
   │   Skill (if loaded)                    │
   │   RAG chunks (most relevant first)     │
   ├────────────────────────────────────────┤
   │  MIDDLE (low attention — minimize)     │
   │   Old conversation summaries           │
   │   Less-relevant RAG                    │
   ├────────────────────────────────────────┤
   │  TAIL (high attention)                 │
   │   Recent conversation turns            │
   │   Long-term memory facts               │
   │   USER MESSAGE                         │
   │   "Answer in this format..." reminder  │
   └────────────────────────────────────────┘
```

### Why ordering matters — real numbers

Anthropic's "Lost in the Middle" research (2023):
- Same RAG chunks, varying position in 100K context.
- Accuracy when answer is in position 1: 92%
- Position 50 (middle): 60%
- Position 99 (end): 88%

**A 30-point accuracy gap from position alone.** PMs who don't know this ship products that hallucinate on long contexts.

### Mitigation: re-state the user query at the end

Always re-include the user's question / current task at the end of the prompt:

```
[long context here — system, tools, RAG, history...]

USER MESSAGE: {original question}
Now answer the user's question using ONLY the retrieved context.
```

Cheap trick. Big accuracy lift. **Senior PMs build this into every long-context system.**

---

## Topic 16.4 — Cache-aware prompt design

### The cache rule

Anthropic's prompt cache (and OpenAI's equivalent): a stable prefix gets cached. **The instant ANY token in the prefix changes, cache invalidates.**

This means:

```
WRONG ORDER (cache breaks every call):
[user-specific data: "User Priya, last order was..."]
[tool descriptions]
[system prompt]
[user message]

→ Cache invalidates per-user. Cost stays high.
```

```
RIGHT ORDER (cache hits across users):
[system prompt]      ← cacheable across all users + calls
[tool descriptions]  ← cacheable
[skill content]      ← cacheable per skill
[user-specific data] ← can't cache (varies per user)
[user message]       ← varies

→ The first 3 sections cache. Hit rate ~90%. Cost drops.
```

### The PM rule

**Keep ALL stable content at the start; put per-user / per-call content at the END.**

If you violate this, your CFO will ask why prompt caching isn't working. The answer: ordering.

---

## Topic 16.5 — Context engineering for agents (the hardest case)

Agents loop. Each loop adds tool results to the context. After 10 turns of an agent, context can balloon from 5K → 50K tokens. Three patterns to manage this:

### The mnemonic — **TASK**

> **"Trim, Aggregate, Summarize, Keep-essential"**

| Letter | Pattern |
|---|---|
| **T** | **T**rim — drop tool calls older than N turns |
| **A** | **A**ggregate — collapse redundant tool results into one |
| **S** | **S**ummarize — every M turns, replace with a summary |
| **K** | **K**eep-essential — flag certain results as "must keep" (e.g., the user's stated goal) |

### Real-world example — Cursor's agent mode

When Cursor's agent has been running for 30 turns:
- Old `read_file` results that aren't needed → trimmed.
- Multiple `grep` results in the same file → aggregated.
- Earlier turns summarized into "I previously: searched for X, found Y, edited Z."
- The user's original goal is **always kept** in full at the end of context.

This is why Cursor's agent stays coherent across long sessions while a naive agent loses the plot.

---

## Tasks for this chapter

- [ ] **Task 16.1** — Memorize STIRRMUO, CRSPL, SET-MUF, TASK. *Time: 30 min.*
- [ ] **Task 16.2** — Build Dakshin's context budget table (Section 6 of Day-4 deliverable). Show all 8 components + cached vs uncached + per-call cost. *Time: 60 min.*
- [ ] **Task 16.3** — Re-order Dakshin's prompt for cache-friendliness. Document the before/after order. *Time: 30 min.*
- [ ] **Task 16.4** — Read Anthropic's "Lost in the Middle" research + prompt caching docs. *Time: 45 min.*
- [ ] **Task 16.5** — Stretch: pick a real agent (your favorite) and reverse-engineer its context strategy from observable behavior. *Time: 30 min.*

**Total: ~3 hours.**

---

## PM checklist

- [ ] I know STIRRMUO — the 8 context components.
- [ ] I have a per-call context budget for my product.
- [ ] I apply CRSPL — 5 levers.
- [ ] I order context cache-aware (stable first, varying last).
- [ ] I re-state the user query at the end of long contexts.

---

## Self-check questions

1. STIRRMUO — name the 8 components.
2. Why is cache-aware ordering a 10x cost lever?
3. Walk me through the Dakshin context budget at p50 vs p95.
4. Lost-in-the-middle — what's the accuracy gap and the fix?
5. CRSPL — explain each lever with an example.

---

## Common interview questions

**Q: "Walk me through how you'd budget the context window for a complex agent product."**

> *Six components to allocate. **Cached preamble (60-70% of all tokens but only 10% of cost):** system prompt + tool definitions + few-shots. Stable across calls; benefits from prompt caching. **Lazy-loaded skills:** metadata only baseline; full content only when description matches. **RAG chunks:** top-5 reranked, not top-30 raw. **Recent turns:** sliding window 10 turns + lossy summary of older. **Memory:** structured facts + relevant vector recalls. **User message:** at the end, repeated if the context is long. Total budget: aim for 10-15K tokens at p50, 30K p95. Order matters: stable preamble at the start (caches), per-user/per-call data at the end (can't cache). Re-state the user query at the end to fight lost-in-the-middle. Done well: 9x cheaper, 3x faster than naive "stuff the window" approach.*

**Q: "Why would a 200K-token context window NOT be a free upgrade?"**

> *Three reasons. **Cost** grows non-linearly because attention is quadratic — filling 200K is ~250x more compute than filling 5K. **Quality** drops via lost-in-the-middle — accuracy on info in positions 30-70 of a 100-segment context is 30 points lower than at the start or end. **Latency** scales with input tokens; 200K input adds seconds before first token. The senior PM call: long context is a tool for specific use cases (whole-codebase search, full-document analysis), not a default. For most products, retrieval-based context (RAG with top-5 reranked) beats long-context stuffing.*

---

## CITED RESOURCES

1. **Anthropic prompt caching** — https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
2. **"Lost in the Middle" paper (Liu et al. 2023)** — https://arxiv.org/abs/2307.03172
3. **Anthropic on long context** — https://www.anthropic.com/news
4. **Cursor engineering blog on context management** — https://www.cursor.com/blog
5. **Eugene Yan — context patterns** — https://eugeneyan.com/writing/llm-patterns/
