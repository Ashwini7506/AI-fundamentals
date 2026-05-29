# Unit 3 Project — Dakshin Knowledge Architecture Spec

**Time:** Day 4 (~5–7 hrs)
**Output:** `capstone/03-knowledge-architecture-spec.md` — the artifact senior AI PMs ship in Week 2.

---

## What you're building

A **Knowledge Architecture Spec** for Dakshin. Not a "we'll use RAG." A doc that defines:

1. **The knowledge domains** Dakshin needs to ground in (catalog, user history, locality data, refund policy, etc.)
2. **The retrieval architecture per domain** (vector / graph / keyword / hybrid)
3. **The embedding model choice** (which one, why, what happens on migration)
4. **The vector DB choice** (Pinecone / Weaviate / Qdrant / pgvector / Chroma) with cost projections
5. **The memory architecture** (per-user state, conversation history, long-term preferences)
6. **The context budget** (how the 200K-token window gets allocated)
7. **The eval approach** for retrieval quality (recall@k, faithfulness, citation accuracy)

This is what an AI PM at Sarvam, Cursor, Lindy, or Notion AI ships in their first sprint. **You produce it on Day 4.**

---

## Why this matters

Dakshin's voice agent needs to ground every action in real data:

- *"Is this product in stock in my pincode?"* → catalog retrieval over 100K SKUs
- *"What's the refund policy on dairy?"* → policy-doc grounding
- *"Did I order this last Diwali?"* → user-history retrieval
- *"What's the auntie next door buying these days?"* → social/locality signals (carefully scoped)

Without a knowledge architecture, the agent hallucinates ("yes ₹500 worth of dahi was delivered, even though it wasn't"). With one, it grounds every claim. **Hallucination is a legal liability** (Air Canada precedent) — knowledge architecture is the prevention.

---

## Real-world reference points

Study these before drafting:

- **Notion AI Q&A** — RAG over a customer's workspace docs. Cited sources, confidence display.
- **Glean enterprise search** — RAG over Slack + Drive + Confluence + Jira. Production at 1M+ users.
- **Perplexity** — public-web RAG with mandatory citations.
- **Sarvam-Swiggy voice ordering** — RAG over restaurant catalog + user order history, in vernacular.
- **Cursor codebase search** — RAG over your repo, embeddings + hybrid keyword + AST-aware chunking.

Each of these solved knowledge architecture differently. Your job: pick what fits Dakshin.

---

## The deliverable structure

Your `03-knowledge-architecture-spec.md` must have these 7 sections.

### Section 1 — Knowledge domain inventory

Table of every knowledge domain Dakshin uses, with size, freshness needs, sensitivity:

| Domain | Source | Size (rows / docs) | Freshness | Sensitivity | Retrieval pattern |
|---|---|---|---|---|---|
| Product catalog | SQL DB | ~100K SKUs/locality | Daily refresh | Low | Hybrid: vector + keyword + filters |
| User order history | App DB | ~per-user, 0-500 orders | Real-time | High (PII) | Per-user scoped, filter-first |
| Refund policy | Notion docs | ~20 documents | Quarterly | Low (public) | Vector RAG with citations |
| Locality + pincode rules | API | ~150K pincodes | Static + real-time updates | Low | Direct lookup, no LLM |
| Social context (e.g., "what's popular near you") | Anon. aggregated | Per-region | Hourly | Medium (privacy) | Vector + filter |
| ... | ... | ... | ... | ... | ... |

### Section 2 — Retrieval architecture per domain

For each domain in Section 1, specify the architecture:

- **Vanilla RAG?** (vector embed + similarity search)
- **GraphRAG?** (entity graph + multi-hop reasoning)
- **Hybrid?** (vector + keyword + filters, reranked)
- **Direct lookup?** (no LLM — just SQL/API)
- **No retrieval?** (agent knows from prompt alone)

**Justify each choice.** Most products over-RAG everything. Senior PMs reach for direct lookup when it works.

### Section 3 — Embedding model choice

Cover:

- Which embedding model (OpenAI text-embedding-3-large / Cohere Embed v3 / Voyage AI / open-source like BGE / Indian-language models like AI4Bharat IndicSBERT)
- Why this one — score on Indian language quality, cost, vector dimension, migration risk
- Migration cost if you ever switch (re-embedding 100K SKUs = $X, takes Y hours)

### Section 4 — Vector DB choice

Pick from Pinecone / Weaviate / Qdrant / pgvector / Chroma / Milvus. Cover:

- Why this DB (latency at p95, cost at expected volume, hosting model)
- Index type (HNSW / IVF / flat)
- Metadata filtering capability
- Hybrid-search support
- Cost projection at 100K, 1M, 10M vectors

### Section 5 — Memory architecture

How does Dakshin remember:
- **Within a single call** (what was said 30 sec ago)
- **Across calls in a session** (the 5-minute conversation)
- **Long-term** ("you ordered this last Diwali"; "your usual autorickshaw stand is X")

Pick: Mem0 / Letta / Zep / build-your-own. Decide retention policy (auto-expire vs persist forever) per memory type.

### Section 6 — Context budget allocation

200K-token Sonnet window. How do you spend it?

```
SYSTEM PROMPT          ___ tokens (cached)
TOOL DESCRIPTIONS      ___ tokens (cached)
SKILL META             ___ tokens
RAG-RETRIEVED CONTEXT  ___ tokens (per call)
USER MEMORY (long-term) ___ tokens
CONVERSATION HISTORY   ___ tokens (last N turns)
USER MESSAGE           ___ tokens
RESERVED FOR OUTPUT    ___ tokens
─────────────────────
TOTAL                  ___ tokens
```

Show the math. Include the cost calc per call (with prompt caching applied).

### Section 7 — Retrieval eval approach

How do you measure retrieval quality?
- **Recall@k** — for the top-k retrieved chunks, what fraction contain the right answer?
- **Faithfulness** — does the model's answer actually come from retrieved sources?
- **Citation accuracy** — when the model cites source X, does X actually contain that claim?
- **Hindi-specific eval** — separate scores for Hindi/Tamil/Bengali/code-switched.

Define your golden set: how big, who labels, how often it's re-run.

---

## Grading rubric (out of 35, pass = 25)

| # | Row | Excellent (5) | Pass (3) | Fail (0) |
|---|---|---|---|---|
| 1 | Domain inventory completeness | 6+ domains, all dimensions filled | 4-5 domains | <4 |
| 2 | Retrieval architecture per domain | Justified choice; not all "vector RAG" | Some justification | Defaulted to vector for everything |
| 3 | Embedding model rationale | Indian-language tested, migration cost calculated | Picked one, weak rationale | "OpenAI default" |
| 4 | Vector DB rationale | Cost projection + p95 latency + filtering tested | Picked one with notes | "We'll use Pinecone" |
| 5 | Memory architecture | Per-time-scale memory + retention policy | Single memory layer | "We'll figure it out" |
| 6 | Context budget math | All allocations sum; cached portions explicit; per-call $ shown | Approximate | Hand-waved |
| 7 | Eval plan | Multilingual + faithfulness + citation; golden set sized | Basic recall@k only | "We'll trust it" |

**Non-negotiable rows for capstone progression:** #2, #6, #7. The rest are scored but won't gate Day 5.

---

## How to attack this in 5–7 hours

**Hour 1 — Ch 14 (RAG)** — read + draft Section 1 (domain inventory) + Section 2 (per-domain architecture).
**Hour 2 — Ch 15 (Memory)** — read + draft Section 5.
**Hour 3 — Ch 16 (Context Engineering)** — read + Section 6.
**Hour 4 — Ch 17 (Embeddings)** — read + Section 3.
**Hour 5 — Ch 18 (Vector DBs)** — read + Section 4.
**Hour 6 — Ch 19 (GraphRAG)** — read + audit Section 2 (any domains where graph beats vector?).
**Hour 7 — Section 7 (Eval) + final review + commit.**

---

## Stretch goal

Use synthetic data generation (Ch 43, foreshadowed) to create a small Hindi/Hinglish eval set of 50 retrieval queries. Run them against a quick Pinecone + OpenAI embeddings setup. Document recall@5 per language. **This is real eval work** — most APMs have never done it.

---

*This SOP is your contract for Day 4. The 7 sections are interview-grade artifacts. Carry them.*
