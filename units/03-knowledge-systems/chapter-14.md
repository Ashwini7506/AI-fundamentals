# Chapter 14 — Retrieval Augmented Generation (RAG)

## The opening question

> *Notion AI answers questions about my workspace. Perplexity cites web sources. Glean searches my company's docs. **All of them call themselves "RAG."** What is RAG actually, why is it the dominant pattern in production AI, and what does the PM own about it?*

RAG is the **single most important pattern in production AI products in 2026.** It's how you stop the model from hallucinating and start grounding answers in real data. **Every B2B AI feature with stakes uses RAG.** Get the architecture right and your product earns trust call by call. Get it wrong and you ship Air Canada's chatbot. This chapter teaches RAG as senior PMs own it.

---

## Why RAG is a PM problem (the trap)

Engineering will say *"we'll add RAG"* and treat it as a single component to plug in. **Wrong frame.** RAG is a pipeline of 6+ stages, each with PM-level decisions:

- What documents enter the index?
- How are they chunked?
- Which embedding model?
- Which vector DB?
- How is retrieval scored / reranked?
- How is retrieved context shown to the model?
- How is the model forced to cite sources?

**Each of these decisions affects accuracy by 10-30%.** Bad chunking alone can drop retrieval recall by 40%. PM owns the architecture and the eval that measures whether it's working. Engineering builds the pipeline.

The trap: teams that "add RAG" without owning these decisions ship a system that retrieves the wrong chunks 30% of the time, the model still hallucinates because retrieval was useless, and the PM blames "the LLM." **The LLM is fine. The retrieval was broken.** This chapter teaches you to diagnose and own.

---

## Topic 14.1 — What RAG is (the mental model)

### The concept

Without RAG, the model knows only what was in its training data + what's in the prompt. It has no way to look anything up.

With RAG, before answering the user's question:
1. The system searches a knowledge base for relevant documents.
2. The most relevant chunks are pulled into the model's context.
3. The model is instructed: *"answer using ONLY these retrieved chunks; cite which chunk each claim came from."*

The result: the model **grounds** its answer in real, current data — not in its frozen training corpus.

### The 6-stage pipeline (the diagram every PM should have in their head)

```
   USER QUESTION: "What's the refund policy on dahi?"
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 1 — INGEST (one-time, when docs change)            │
   │   Documents → chunks → embeddings → vector DB              │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 2 — EMBED THE QUERY                                 │
   │   "refund policy on dahi" → embedding vector               │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 3 — RETRIEVE                                        │
   │   Vector DB returns top-k similar chunks (k=5 typical)     │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 4 — RERANK (optional but powerful)                  │
   │   Cross-encoder rescores k=20 → top 5 most-relevant         │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 5 — GENERATE                                        │
   │   LLM gets: question + retrieved chunks + "cite sources"  │
   │   LLM produces grounded answer                             │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │  STAGE 6 — VERIFY / CITE                                   │
   │   System enforces citations match retrieved chunks         │
   └───────────────────────────────────────────────────────────┘
                       │
                       ▼
   USER GETS: "Refund must be requested within 24 hours of
              delivery for dairy items. Source: refund-policy.md §3.2"
```

**Memorize this.** Six stages. Each one a PM decision.

### Why this is a business problem worth solving

Three commercial wins from RAG:

1. **Grounded answers = legal defensibility.** When your bot cites the source doc, you can defend the claim. Air Canada lost because their bot didn't cite — RAG with citations would have prevented that ruling.
2. **Fresh data = product relevance.** Pre-trained LLMs have a frozen knowledge cutoff. RAG over your live database means the bot knows about today's stock levels, today's order, today's pricing.
3. **Privacy** — RAG over your private data lets the model answer questions about it without that data being in the model's training. Critical for B2B SaaS, healthcare, finance.

**Real example.** Glean ($2B+ valuation by 2024) is essentially "RAG over your enterprise data done right." That's the whole product. Notion AI's Q&A feature is RAG over your workspace. Perplexity is RAG over the public web. **RAG isn't a feature; it's an entire product category.**

### The trap (the most common RAG failures in production)

PM gets bitten by RAG in 4 ways. **Mnemonic — CRRG:**

> **"Chunks, Retrieval, Reranking, Grounding"**

| Letter | Failure | Symptom |
|---|---|---|
| **C** | **C**hunking wrong | Retrieved chunks miss the answer because chunk boundaries cut the context in half |
| **R** | **R**etrieval misses | Top-5 chunks don't contain the answer; recall@5 is 60% not 95% |
| **R** | **R**eranking absent | Vector similarity is necessary but not sufficient; reranking lifts accuracy 15-25% |
| **G** | **G**rounding ignored | Model has retrieved chunks but ignores them and hallucinates anyway |

Each failure has a fix; each requires PM diagnosis. We cover them in Topics 14.4-14.6.

---

## Topic 14.1.5 — RAG vs Web Search vs Context Stuffing — the 3-way decision

A real source of confusion: *"why RAG when I can just stuff everything in the prompt, or just give the agent web search?"* Answer: there are 3 patterns, each wins on a different problem class. Mature products use all three.

### The 3 patterns

```
   ┌────────────────────────────────────────────────────────────┐
   │                                                            │
   │  PATTERN 1 — CONTEXT STUFFING                              │
   │     Put the data directly in the prompt.                   │
   │     Wins when: corpus is SMALL (<50K tokens) and STABLE    │
   │     Examples: a single PDF analysis, one product spec,     │
   │              one transcript, current conversation turns    │
   │                                                            │
   │  PATTERN 2 — WEB SEARCH TOOL                               │
   │     Agent has a search() tool; calls it on the public web. │
   │     Wins when: data is PUBLIC and FRESHNESS matters        │
   │     Examples: ChatGPT search, Perplexity, Claude web,      │
   │              Tavily, Exa                                   │
   │                                                            │
   │  PATTERN 3 — RAG                                           │
   │     Index your private corpus; retrieve top-k per query.   │
   │     Wins when: data is PRIVATE / AUTH-PROTECTED /          │
   │                HIGH-VOLUME / LATENCY-SENSITIVE /           │
   │                CITATION-CONTROLLED                         │
   │     Examples: Notion AI workspace Q&A, Glean enterprise    │
   │              search, Cursor codebase, Dakshin catalog      │
   │                                                            │
   └────────────────────────────────────────────────────────────┘
```

### The decision tree

```
Is your knowledge data PUBLIC and FRESHNESS matters?
   YES → WEB SEARCH TOOL.
   NO  → continue.

Is the corpus small (< 50K tokens) and stable?
   YES → CONTEXT STUFFING (prompt or files API).
   NO  → continue.

Does your need fit any of: private data, auth-protected, high-volume,
latency-sensitive, or you need citation control?
   YES → RAG.
```

### Why context stuffing fails for big corpuses

For Dakshin's 100K-SKU catalog: 100K SKUs × ~50 tokens each = **5M tokens**. Sonnet's window is 200K. Even Gemini 2.5 Pro's 2M-token window holds only 40% of the catalog. **It does not fit.** And:

- Cost: 200K input tokens per call × $3/M = $0.60. At 1M calls/month: **$600K just for the input tokens.**
- Latency: 200K context = 5-10 sec processing time before output.
- Lost-in-the-middle: accuracy drops 30 points on data buried in middle.

Context stuffing is for small, stable corpuses. Not for product catalogs.

### Why web search fails for private + high-volume + latency-sensitive

For Dakshin's catalog: **the catalog is not on the open web.** Private DB. Web search returns zero relevant results.

For high volume: web search per call costs ~$0.025 (search API + page fetch + processing). RAG per call costs ~$0.001. **RAG is ~25x cheaper.** At 1M queries/month: $25K (web) vs $1K (RAG).

For latency: web search adds 2-4 sec per call. Dakshin's voice-loop budget is 2 sec total. **Web search makes the product impossible.**

### Why RAG specifically wins for the "private + scale + speed + control" quadrant

Seven concrete reasons RAG beats the alternatives for a class of products:

1. **Private/proprietary data** — not on the open web. Crawl gets nothing.
2. **Auth-protected data** — even if technically online, behind login.
3. **Cost at high volume** — ~25x cheaper than web search per call.
4. **Latency** — ~100ms vs 2-4 sec for web search.
5. **Citation control** — you choose which docs back the answer; web search gives you whatever Google ranks.
6. **Multi-tenant scoping** — Customer A's data stays separate from Customer B's; web search has zero concept of tenants.
7. **Compliance / data residency** — DPDP, GDPR, HIPAA require data stays in specific regions; can't make Google's index "stay in India."

### The senior PM call — products use ALL three

Almost every mature AI product uses all three patterns, routed per query type:

| Product | Web search | RAG | Context stuffing |
|---|---|---|---|
| **ChatGPT** | ✅ "search the web" mode | ✅ over user's uploaded files | ✅ for short conversations |
| **Perplexity** | ✅ primary mode | ✅ for academic/focused mode | rare |
| **Notion AI** | rare | ✅ primary (workspace docs) | for short docs |
| **Claude Projects** | optional tool | ✅ over project files | for individual chats |
| **Cursor** | rare | ✅ over codebase | ✅ for current file |
| **Dakshin** | ✅ "what's the news today" | ✅ catalog + policies | ✅ recent voice turns |

**Routing logic — the architecture decision:**

```
Dakshin query type → pattern
"Find me dahi under ₹50"            → RAG over catalog
"What's today's weather?"            → web search tool (or weather API)
"Repeat what I just said"            → context stuffing (last 5 turns)
"Refund policy on dairy?"            → RAG over policy docs
"What was Sarvam-Swiggy news?"      → web search tool
```

PM owns this routing per intent. Ship with the right pattern for each.

### The decision sentence (memorize this)

> **"RAG is for PRIVATE + HIGH-VOLUME + LATENCY-SENSITIVE + CITATION-CONTROLLED. Web search is for PUBLIC + FRESH + CURIOSITY-DRIVEN. Context stuffing is for SMALL + STABLE + SIMPLE."**

Most products use a mix.

---

## Topic 14.1.7 — The RAG family — vanilla and the variants

I've been throwing around "vanilla RAG" without defining it. **Vanilla RAG = the basic 6-stage pipeline from Topic 14.1.** Documents → chunks → embeddings → vector search → top-k → LLM. Called "vanilla" because it's the **default flavor** — no fancy routing, no agentic logic, no graph awareness.

It works for ~70% of use cases. For the other 30%, you reach for variants. **The PM signal is knowing which variant fits which problem** — not picking the most sophisticated one by default.

### The 4 family tiers — VASG

> **"Vanilla, Advanced, Self-aware, Graph"**

```
                            RAG FAMILY
                                │
        ┌──────────┬─────────────┼──────────────┬──────────┐
        │          │             │              │          │
     VANILLA   ADVANCED      SELF-AWARE       GRAPH     SPECIALIZED
                (hybrid +    (model decides)              │
                 rerank)                              ┌───┴────┐
        │          │             │                   │        │
        ▼          ▼             ▼                   ▼        ▼
     baseline    + HyDE        Self-RAG          GraphRAG  Multimodal
     6-stage     + Reranker    CRAG              (entity   RAG (img +
                 + Query       Adaptive RAG       graph)    text + tables)
                   rewrite     Agentic RAG
                 + Recursive
                   chunking
```

---

### Tier 1 — Vanilla RAG (the baseline)

What's in Topic 14.1. Single-pass: embed query → top-k → LLM. **Default starting point.** Most teams ship this first.

### Tier 2 — Advanced RAG (the production upgrade)

Vanilla + 4 enhancements. Lifts accuracy 15-30% over vanilla.

- **HyDE (Hypothetical Document Embeddings).** Before retrieving, ask the LLM to write a *hypothetical* answer to the query. Embed THAT, search with it instead of the raw query. Counter-intuitive but works — hypothetical answer's embedding sits closer to real answer chunks than the question's embedding does.
- **Reranker** (already in Ch 14).
- **Query rewriting.** LLM cleans messy queries before embedding. *"yo what dahi prices like"* → *"current price of dahi"*.
- **Recursive / hierarchical chunking.** Chunks have parent-child structure. Retrieve leaf (precise), expand to parent for context.

**Most production-grade RAG in 2026 is Advanced RAG.** When teams say "we ship RAG," they usually mean this tier, not vanilla.

### Tier 3 — Self-aware RAG (the model orchestrates retrieval)

The model itself decides when, what, and whether to trust retrieval.

- **Self-RAG** — model emits special tokens to decide *"do I need to retrieve here?"* and *"is this chunk relevant?"* Self-judges.
- **CRAG (Corrective RAG)** — evaluator scores chunk quality post-retrieval; **falls back to web search** if RAG retrieval is bad. Robust against "index doesn't have the answer."
- **Adaptive RAG** — classifies query type (simple lookup vs multi-hop vs synthesis) and picks retrieval strategy per query.
- **Agentic RAG** — a full agent runs multiple retrievals, refines query, combines results across passes. **This is what Perplexity Deep Research and Claude's research mode do under the hood.**

### Tier 4 — Graph + specialized

- **GraphRAG** (Ch 19) — entity graph + multi-hop reasoning.
- **Multimodal RAG** — retrieves images + text + tables together. Required for product catalogs with photos, medical imaging, financial statements with charts.
- **Long-context RAG** — uses Gemini 2.5 Pro's 2M-token window to skip retrieval entirely for medium corpuses (<2M tokens). Trade-off: cost + lost-in-the-middle.

---

### The decision rule (when to use which)

```
Default: Vanilla RAG. Ship it. See what breaks.

If accuracy < target after vanilla:
  - Add reranker (biggest single lift: +15-25%).
  - Add hybrid (vector + keyword + filter).
  - Add HyDE if recall is the bottleneck.
  → You're at ADVANCED RAG.

If quality varies wildly by query type:
  - Add Self-RAG / Adaptive routing.
  → You're at SELF-AWARE RAG.

If domain is entity / relationship heavy:
  - Layer GraphRAG alongside vanilla.
  → You're at GRAPH RAG.

If queries involve images / charts / tables:
  - Multimodal RAG.
```

The senior PM call: **start vanilla, evolve as evidence forces it.** Jumping to Agentic RAG when vanilla would have shipped = engineering theater.

### For Dakshin

- **Catalog queries:** Advanced RAG (vector + keyword filter on pincode + reranker).
- **Refund policy:** Vanilla RAG (small corpus, simple lookup).
- **"What's similar to what mom ordered last Diwali":** could be Agentic RAG (multi-step retrieval) but DB query is simpler — start there.
- **Future Dakshin Pro with social commerce graphs:** GraphRAG layer.

Right tier per query. Don't over-build.

---

## Topic 14.2 — When RAG is the right tool (and when it's not)

### The decision matrix — **CASE-S**

> **"Currency, Authority, Size, Edges, Sensitivity"** — score 1-5; high = RAG mandatory.

| Letter | Axis | Question |
|---|---|---|
| **C** | **C**urrency | Does the answer change over time? (stock levels, prices, news) |
| **A** | **A**uthority | Must answers cite a source? (legal, medical, finance) |
| **S** | **S**ize | Is the knowledge too big for the context window? (>200K tokens) |
| **E** | **E**dges | Are user questions about edge cases the model wasn't trained on? |
| **S** | **S**ensitivity | Is the data private/proprietary, NOT in pre-training? |

### Decision rules

```
CASE-S sum 18-25 → RAG mandatory.
CASE-S sum 11-17 → RAG likely; consider hybrid (RAG + model knowledge).
CASE-S sum  5-10 → RAG optional; model alone may suffice.
```

### Worked examples

| Product | C | A | S | E | S | Sum | Decision |
|---|---|---|---|---|---|---|---|
| **Notion AI Q&A** (workspace docs) | 5 | 4 | 5 | 3 | 5 | **22** | RAG mandatory |
| **Perplexity** (web search) | 5 | 5 | 5 | 4 | 2 | **21** | RAG mandatory |
| **GitHub Copilot autocomplete** | 1 | 1 | 5 | 4 | 5 | **16** | RAG over user codebase (mandatory) |
| **Dakshin "set alarm for 7am"** | 1 | 1 | 1 | 1 | 1 | **5** | NO RAG. Just intent extraction. |
| **Dakshin "what's the refund on dahi?"** | 4 | 5 | 3 | 4 | 5 | **21** | RAG mandatory |
| **Generic ChatGPT-style chatbot** | 2 | 2 | 3 | 3 | 1 | **11** | Optional / hybrid |

**Notice:** even within Dakshin, some queries need RAG, some don't. The PM decision is **per query type, not per product.**

---

## Topic 14.3 — Stage 1: Ingestion (where most RAG fails before it starts)

### The mnemonic — **PCEM**

> **"Parse, Clean, Embed, Maintain"**

The 4 sub-stages of ingestion. Most RAG failures trace back to bad ingestion.

#### Parse — extract text from source

Sources are messy. PDFs have multi-column layouts that break naively. HTML has nav menus. Slack messages reference threads. Each source format needs a parser:

- **PDFs** → pdfplumber, PyMuPDF, or vendor-grade Reducto / LlamaParse
- **Web pages** → trafilatura, Readability
- **Slack/Discord** → use vendor's export + thread-aware splitting
- **Images of text** → OCR (vision models from Ch 7 — Claude Sonnet 4.6 or Gemini 2.5 Pro)
- **Code** → tree-sitter for AST-aware chunking

**Reducto** ($28M Series A by 2024) is a real company built entirely around "parse PDFs well for AI." That's how hard this is.

#### Clean — remove garbage

Boilerplate (footers, headers, nav menus). Malformed encoding. Multiple-language documents that need language detection. **PII redaction** if data is sensitive — Microsoft Presidio is the open-source default.

#### Embed — turn cleaned text chunks into vectors

(Deep dive: Ch 17.) For now: pick an embedding model, run every chunk through it, store the resulting vector + chunk text + metadata in your vector DB.

#### Maintain — keep the index fresh

Documents change. Old documents go stale. The index needs:
- **Re-ingestion** on document updates (webhook, cron, or live event)
- **Soft-delete** for removed documents (don't hard-delete — keep audit trail)
- **Reindex** when you change embedding models (full re-embed of all chunks)

---

### The chunking decision (where 40% of RAG accuracy lives)

How you split documents into chunks **directly determines retrieval quality.** Three patterns:

**Mnemonic — FRS**

> **"Fixed, Recursive, Semantic"**

| Pattern | How it splits | Best for |
|---|---|---|
| **F**ixed-size | N tokens per chunk (e.g., 500 tok with 50 tok overlap) | Generic documents; baseline |
| **R**ecursive | Split by structure: paragraphs → sentences → words | Documents with clear hierarchy (markdown, HTML) |
| **S**emantic | Embed sentences, group similar ones | Long flowing prose where boundaries aren't structural |

**Real-world usage:**
- LangChain's default = fixed-size with overlap (works OK).
- LlamaIndex offers all three.
- For code: tree-sitter splits by function / class — preserves AST integrity.
- For tables: chunk by row, keep header in every chunk.

**For Dakshin's catalog:** chunk by SKU (each product = one chunk). For refund policy docs: recursive split by section header. For locality data: don't chunk — direct lookup in SQL.

**The trap:** uniform chunking strategy across all data sources. Each source needs the right strategy. **PM owns this call;** engineering implements.

---

## Topic 14.4 — Stage 3: Retrieval (and why pure vector search isn't enough)

### The hybrid retrieval truth

Pure vector similarity (cosine over embeddings) misses ~20-40% of correct chunks in real-world tests. Three reasons:
- **Exact-keyword matches** that embeddings underweight (e.g., a product SKU number).
- **Numbers and dates** — embeddings handle these poorly.
- **Boolean filters** that vector search alone can't enforce ("only refund policy docs from 2024+").

**The fix is hybrid:** combine vector search + keyword search + metadata filtering. Then rerank.

### The hybrid retrieval pipeline

```
   QUERY: "refund policy on dahi from 2024"
              │
              ▼
   ┌─────────────────────┬──────────────────┬─────────────┐
   │  Vector search       │ Keyword search   │ Filter      │
   │  (top-50 by cosine)  │ (BM25 over text) │ (year=2024+,│
   │                      │                  │  category=  │
   │                      │                  │  policy)    │
   └─────────┬────────────┴────────┬─────────┴──────┬──────┘
             │                     │                │
             └──────── merge ──────┴────────────────┘
                                │
                                ▼
                         (top-50 candidates)
                                │
                                ▼
                          ┌─────────────┐
                          │  RERANKER   │
                          │  (cross-    │
                          │  encoder    │
                          │  scores all │
                          │  50)        │
                          └──────┬──────┘
                                 │
                                 ▼
                         (top-5 to LLM)
```

### The reranker — the biggest accuracy lever most teams skip

A **reranker** is a smaller model that scores how relevant each candidate chunk is to the query. Cross-encoders (e.g., **Cohere Rerank**, **bge-reranker-v2**, **Jina Reranker**) are far more accurate than the embedding similarity score alone — typically lifts retrieval accuracy 15-25%.

**Real numbers from Cohere:**
- Vector-only retrieval: recall@10 ~ 65%
- Vector + reranker: recall@10 ~ 85%

**The trade-off:** rerankers add ~100-300ms latency and per-call cost ($0.001-$0.005 per query). For high-stakes products, worth it. For latency-critical voice products like Dakshin, you might skip the reranker for the voice loop and add it for the catalog-search query type.

---

## Topic 14.4.5 — Inside the black box — how vector similarity actually works (with a real invoice example)

You've heard "vector similarity" and "top-k retrieval." Time to see the math, with a concrete walkthrough of building a personal RAG over your own invoices and asking the question you posed: *"the invoice on dd-mm-yyyy had some remaining balance — can't remember which — find me that."*

### The math (in plain words)

Vector similarity is **measuring the angle between two arrows in a high-dimensional space.** The most common measure is **cosine similarity:**

```
cos_sim(A, B) = (A · B) / (||A|| × ||B||)

where:
  A · B   = dot product = A[0]×B[0] + A[1]×B[1] + ... + A[N]×B[N]
  ||A||   = magnitude  = sqrt(A[0]² + A[1]² + ... + A[N]²)
  ||B||   = magnitude  = sqrt(B[0]² + B[1]² + ... + B[N]²)
```

In intuition:
- **cos_sim = 1** → vectors point in the SAME direction → meanings are nearly identical.
- **cos_sim = 0** → vectors are perpendicular → meanings are unrelated.
- **cos_sim = -1** → vectors point in OPPOSITE directions → meanings are opposed (rare in real text).

The system sorts all candidate vectors by cosine similarity to the query, **picks the top-k highest scores**, and passes those to the LLM.

### Tiny example with 3-dimensional vectors

For intuition, imagine embeddings only had 3 numbers each (real ones have 1,536+).

```
"Buy organic dahi"     →  A = [0.7, 0.2, 0.1]
"Get me yogurt"        →  B = [0.6, 0.3, 0.1]   ← similar meaning
"How's the weather?"   →  C = [-0.4, 0.5, 0.6]  ← unrelated

QUERY: "Order curd"    →  Q = [0.65, 0.25, 0.05]

Compute cos_sim(Q, A):
  Q · A   = 0.65×0.7 + 0.25×0.2 + 0.05×0.1 = 0.455 + 0.05 + 0.005 = 0.51
  ||Q||   = sqrt(0.4225 + 0.0625 + 0.0025) = sqrt(0.4875) = 0.698
  ||A||   = sqrt(0.49 + 0.04 + 0.01)       = sqrt(0.54)   = 0.735
  cos_sim = 0.51 / (0.698 × 0.735) = 0.51 / 0.513 = 0.994   ← very similar

Compute cos_sim(Q, B):
  Q · B   = 0.65×0.6 + 0.25×0.3 + 0.05×0.1 = 0.39 + 0.075 + 0.005 = 0.47
  ||B||   = sqrt(0.36 + 0.09 + 0.01)       = sqrt(0.46)   = 0.678
  cos_sim = 0.47 / (0.698 × 0.678) = 0.47 / 0.473 = 0.994   ← also very similar

Compute cos_sim(Q, C):
  Q · C   = 0.65×(-0.4) + 0.25×0.5 + 0.05×0.6 = -0.26 + 0.125 + 0.03 = -0.105
  ||C||   = sqrt(0.16 + 0.25 + 0.36) = sqrt(0.77) = 0.877
  cos_sim = -0.105 / (0.698 × 0.877) = -0.105 / 0.612 = -0.172   ← unrelated

Top-2 ranked: A (0.994) ≈ B (0.994) ≫ C (-0.172).
```

The model sees A and B as the relevant chunks, ignores C.

In production this happens with **1,536-dimensional vectors and 100K candidates** — but the math is identical. The vector DB (Pinecone, Qdrant, etc.) does this calculation in milliseconds using HNSW or IVF indexing (Ch 18) so we don't compare against every vector linearly.

---

### The full walkthrough — your personal invoice RAG

You build a personal RAG over your last 200 invoices (paid + unpaid + partials) so you can ask questions about them via voice. Here's exactly what happens.

#### Setup (one-time)

You have 200 invoices in a folder. Each is a PDF or scanned image with fields like:

```
Invoice #INV-2024-0143
Vendor: Reliance Smart
Date: 15-03-2024
Items: Atta 5kg ₹250, Dal 2kg ₹180, Ghee 1L ₹500
Subtotal: ₹930
Paid: ₹500
Remaining balance: ₹430
Status: PARTIAL
```

**Step 1 — Ingest each invoice into a single text chunk:**

```python
chunk_text = f"""
Invoice INV-2024-0143 from Reliance Smart on 15-03-2024.
Items purchased: Atta 5kg, Dal 2kg, Ghee 1L.
Total amount ₹930. Paid ₹500. Remaining balance ₹430. Status PARTIAL.
"""
```

**Step 2 — Embed the chunk:**

```python
embedding = openai.embeddings.create(
    model="text-embedding-3-large",
    input=chunk_text
).data[0].embedding
# embedding is a list of 3,072 numbers
```

**Step 3 — Store in vector DB with metadata:**

```python
qdrant.upsert(
    collection="my_invoices",
    points=[{
        "id": "INV-2024-0143",
        "vector": embedding,
        "payload": {
            "date": "2024-03-15",          # filterable
            "vendor": "Reliance Smart",
            "balance": 430,
            "status": "PARTIAL",
            "raw_text": chunk_text
        }
    }]
)
```

You repeat this for all 200 invoices. **Now your private corpus is indexed.**

---

#### Query time

You ask the chatbot: *"the invoice on 15-03-2024 had some remaining balance — can't remember which — find me that."*

**Step 1 — Embed the query:**

```python
query_text = "invoice on 15-03-2024 had remaining balance, find me that"
query_vec = openai.embeddings.create(
    model="text-embedding-3-large",
    input=query_text
).data[0].embedding
```

**Step 2 — Vector similarity search (returns top-k candidates):**

```python
results = qdrant.search(
    collection="my_invoices",
    query_vector=query_vec,
    limit=10
)
```

The DB internally:
1. Walks its HNSW graph (Ch 18) to find ~100 nearest candidates in ~5ms.
2. Computes cosine similarity for those candidates against your query.
3. Returns top-10 sorted by score.

**Sample output (made up but realistic):**

```
Rank  ID                  Date         Vendor             Balance  Score
1     INV-2024-0143       2024-03-15   Reliance Smart     430      0.892
2     INV-2024-0188       2024-04-02   DMart              250      0.834
3     INV-2024-0098       2024-02-10   Big Bazaar         600      0.821
4     INV-2024-0217       2024-05-20   Reliance Smart     200      0.819
5     INV-2024-0134       2024-03-08   DMart              0        0.815  ← paid in full
6     INV-2024-0145       2024-03-17   Big Bazaar         350      0.804
7     INV-2024-0150       2024-03-22   DMart              0        0.798
8     INV-2024-0142       2024-03-14   Reliance Smart     0        0.791
9     INV-2024-0156       2024-03-25   DMart              180      0.785
10    INV-2024-0099       2024-02-11   Big Bazaar         0        0.776
```

**Notice the problem:** the right answer (rank 1, INV-2024-0143) is on top BUT — pure vector similarity returned several invoices *near* that date with balances, plus some FULLY PAID invoices that share the word "balance" semantically. **The query mentioned a date AND a balance, but vector similarity doesn't strongly distinguish dates.** Rank 4 is May, not March. Rank 8 has balance 0.

This is **why pure vector search isn't enough.** Hybrid retrieval fixes it.

---

#### The hybrid layer — vector + metadata filter + rerank

**Step 3 — Add a metadata filter** for the date:

```python
results = qdrant.search(
    collection="my_invoices",
    query_vector=query_vec,
    query_filter={
        "must": [
            {"key": "date", "match": {"value": "2024-03-15"}},
            {"key": "balance", "range": {"gt": 0}}    # has remaining balance
        ]
    },
    limit=5
)
```

This filter cuts the candidates to ONLY invoices on 15-03-2024 with non-zero balance — likely 1-3 results, accurately ranked.

**Step 4 — Rerank (optional)** — for trickier queries with more candidates, pass top-20 through a cross-encoder reranker (Cohere Rerank-v3) that scores each candidate against the query more deeply than cosine similarity alone:

```python
reranked = cohere.rerank(
    query=query_text,
    documents=[r.payload["raw_text"] for r in results],
    top_n=3
)
```

**Step 5 — Pass top-k to the LLM:**

```python
top_chunks = [reranked[0], reranked[1], reranked[2]]

system_prompt = """
You are a personal finance assistant. Answer the user's question using ONLY
the retrieved invoice chunks below. Cite the invoice number for every claim.

Retrieved chunks:
{chunks_formatted}

User question: {query}
"""

response = anthropic.messages.create(
    model="claude-sonnet-4-6",
    system=system_prompt.format(chunks_formatted=top_chunks, query=query_text),
    messages=[{"role": "user", "content": query_text}]
)
```

**Final response:**

> *"Found it. **Invoice INV-2024-0143** from Reliance Smart on 15-03-2024. Items: atta, dal, ghee. Total ₹930. You paid ₹500, **₹430 remaining.** Source: INV-2024-0143."*

That's the full pipeline. Cosine similarity does the heavy lifting at retrieval; metadata filters fix the "vector doesn't understand dates well" problem; reranking polishes the top-3.

---

### The 3 PM lessons from this walkthrough

1. **Pure vector similarity is necessary but not sufficient.** Dates, IDs, exact numbers all need metadata filters.
2. **Hybrid retrieval is the rule, not the exception.** Vector + filter + rerank > vector alone.
3. **The LLM's job is to read the top-3 retrieved chunks and answer from them — NOT to know facts.** This is grounding. This is why RAG kills hallucination.

This is also why personal-data RAG is genuinely useful — you'd never be able to crawl your own invoice folder via Google search, and stuffing 200 invoices in a prompt wastes ~1M tokens per call. **RAG is the only viable pattern.**

---

## Topic 14.5 — Stage 5: Generation with citations (forcing the model to ground)

### The system prompt pattern that actually works

```
You are answering a question using ONLY the retrieved chunks below.
DO NOT use any prior knowledge. If the chunks don't contain the answer,
say "I don't have that information."

After every claim, cite the chunk number in [brackets].

Retrieved chunks:
[1] {chunk text 1}
[2] {chunk text 2}
[3] {chunk text 3}
...

Question: {user question}
Answer:
```

This pattern, when paired with output validation that checks every cited number actually exists, **drops hallucination rate from ~15% to ~2%** in well-tuned RAG systems.

### Citation enforcement

After generation, your code checks:
- Every `[N]` citation in the output points to an actual retrieved chunk.
- The cited content actually contains the claim being made.
- If any check fails, you can either fail-closed (return "I don't know") or retry with a stronger prompt.

**Anthropic's docs on this pattern** are the reference; we cite them below.

---

## Topic 14.6 — Real-world product walkthroughs (because theory only goes so far)

### Walkthrough 1 — Notion AI Q&A

- **Sources:** all docs in your workspace (notes, docs, pages, comments).
- **Ingestion:** every edit triggers re-embedding of changed page only.
- **Embedding:** OpenAI text-embedding-3-large (publicly stated by Notion).
- **Vector DB:** custom-built on top of Postgres + pgvector at scale.
- **Retrieval:** hybrid (vector + keyword + workspace ACL filter).
- **Reranking:** yes — uses Cohere Rerank-v3.
- **Generation:** Claude Sonnet 4.6 (or GPT-5 via routing) with strict citation prompt.
- **Failure mode they fight:** "Lost in the middle" with 200K context — solved by aggressive reranking to top-5.

### Walkthrough 2 — Perplexity

- **Sources:** the public web (live crawl) + Wikipedia + indexed pages.
- **Ingestion:** continuous crawl + selective re-indexing on freshness signals.
- **Embedding + retrieval:** internal stack (proprietary, but rumored to use a fine-tuned embedding model + custom vector index).
- **Reranking:** mandatory — quality bar is "every claim has a click-through citation."
- **Generation:** rotating LLM stack (their own Sonar models + Anthropic + OpenAI).
- **Hallucination defense:** if the citation-check fails, the answer is rewritten or the question is refused.

### Walkthrough 3 — Glean

- **Sources:** customer's enterprise stack — Slack, Drive, GitHub, Notion, Confluence, Jira, Salesforce.
- **The hard part:** ACL inheritance. If user X can't see channel Y in Slack, Glean must NOT retrieve Y for X.
- **Ingestion:** per-source connectors with ACL mirroring.
- **Vector DB:** custom (Glean's own).
- **Why they're a $2B company:** parsing + ACL + freshness across 20+ sources is hard. RAG architecture IS the moat.

### Walkthrough 4 — Dakshin's catalog query (illustrative)

- **Sources:** SQL catalog + locality / pincode data + restaurant menus (if delivery-style).
- **Embedding:** AI4Bharat's IndicSBERT (fine-tuned for Indian languages).
- **Vector DB:** Pinecone (managed, low ops cost at small scale) or Qdrant (self-host on AWS Mumbai for DPDP).
- **Retrieval:** hybrid — pincode filter (exact) + vector similarity on product description + metadata filter on availability.
- **Reranking:** skip for voice loop (latency); add for catalog-browse feature.
- **Generation:** Claude Sonnet 4.6 with citation prompt + structured output for "did_find / not_found / clarify."

---

## Topic 14.7 — Eval — how you know RAG is working

### The 4 RAG-specific metrics

**Mnemonic — RFCC**

> **"Recall@k, Faithfulness, Citation accuracy, Context relevance"**

| Metric | What it measures | How to compute |
|---|---|---|
| **R**ecall@k | For top-k retrieved chunks, does at least one contain the right answer? | Golden set: 50-200 query-answer pairs; manual or LLM-as-judge |
| **F**aithfulness | Does the model's answer match the retrieved context (no fabrication)? | LLM-as-judge: "is every claim in the answer supported by context?" |
| **C**itation accuracy | When the model cites chunk X, does X actually contain that claim? | Programmatic: parse citations, verify each |
| **C**ontext relevance | How much of retrieved context is actually relevant? | LLM-as-judge per chunk |

### Real numbers you should aim for

For a well-tuned production RAG:
- Recall@5 ≥ 90%
- Faithfulness ≥ 95%
- Citation accuracy ≥ 98%
- Context relevance ≥ 70%

If you're below 80% on Recall@5, **don't tune the prompt — fix the retrieval pipeline first.** Most teams skip retrieval fixes and waste weeks on prompt engineering.

### Tools

- **Ragas** (open source) — automated RAG evaluation framework.
- **Galileo / Arize / TruLens** — commercial RAG eval.
- **Custom golden set + LLM-as-judge** — what serious teams actually do.

---

## Tasks for this chapter

- [ ] **Task 14.1** — Memorize CRRG, CASE-S, PCEM, FRS, RFCC. Flashcards. *Time: 30 min.*
- [ ] **Task 14.2** — For Dakshin's 6 knowledge domains (from project SOP), score CASE-S and decide RAG / direct-lookup / no-retrieval per domain. *Time: 30 min.*
- [ ] **Task 14.3** — For one Dakshin domain (catalog), design the full 6-stage pipeline. Specify every choice (parser, chunking, embedding model, vector DB, retrieval pattern, reranker, generation prompt). *Time: 60 min.*
- [ ] **Task 14.4** — Read Anthropic's RAG cookbook + Glean engineering blog (one post each). *Time: 60 min.*
- [ ] **Task 14.5** — Stretch: pick a small dataset (e.g., 50 customer-support tickets) and build a toy RAG with LangChain or LlamaIndex. Run 10 queries. Observe failures. *Time: 90 min.*

**Total: ~4.5 hours.** Output goes into Sections 1-2 of your Day-4 deliverable.

---

## PM checklist — apply this chapter

- [ ] I can recite the 6-stage RAG pipeline from memory.
- [ ] I can score CASE-S to decide if RAG is the right pattern.
- [ ] I know CRRG — the 4 common RAG failures.
- [ ] I can name FRS — the 3 chunking patterns.
- [ ] I know RFCC — the 4 RAG eval metrics with target numbers.

---

## Self-check questions

1. Why is RAG the dominant pattern for production AI?
2. Walk through the 6-stage RAG pipeline.
3. CASE-S — when does RAG NOT make sense?
4. Why is hybrid retrieval better than pure vector search?
5. What does a reranker do and why does it lift accuracy?
6. CRRG — name the 4 RAG failure modes.
7. RFCC — what's an acceptable Recall@5 for production RAG?

---

## Common interview questions

**Q: "Walk me through how you'd add RAG to a customer support agent."**

> *Six stages. **Stage 1 — ingest:** pull KB articles + past resolved tickets via webhook on edit; parse via Reducto for any PDF KB; clean + redact PII via Presidio; embed with Cohere Embed v3 (multilingual if international support); store in Pinecone or Qdrant with metadata (article_id, product_line, last_updated). **Stage 2 — embed query:** same embedding model. **Stage 3 — retrieve:** hybrid — vector top-50 + BM25 top-20 + filter by current product context, merged. **Stage 4 — rerank:** Cohere Rerank-v3 down to top-5. **Stage 5 — generate:** Claude Sonnet 4.6 with strict "answer only from retrieved chunks, cite each claim" prompt. **Stage 6 — verify:** parse citations, validate each cited chunk exists, fail-closed on mismatch. Eval with golden set: target recall@5 ≥ 90%, faithfulness ≥ 95%, citation accuracy ≥ 98%. Most APMs build stages 1, 3, 5 and skip 2, 4, 6 — that's where 30% of accuracy lives.*

**Q: "Tell me about a RAG failure you've seen."**

> *(Have a real one or use a Notion/Glean public case.) Generic structure: Recall@5 was 60% in production despite good vector similarity scores. Root cause was chunking — 1200-token chunks were splitting the answer across two chunks. Fix: switch to recursive chunking with semantic boundaries (sentences + paragraphs respected). Recall@5 went to 92%. Senior PM signal: I diagnosed at the retrieval layer, not at the generation layer. Most teams blame the LLM when retrieval is the broken stage.*

**Q: "RAG vs fine-tuning — when each?"**

> *Different problems. RAG = the model needs more facts (current data, private data, large knowledge base). Fine-tuning = the model needs different style or domain expertise. They're complementary. Concrete: an enterprise legal AI uses RAG over the firm's documents (facts) AND fine-tuned on the firm's writing style (tone). Most teams reach for fine-tuning when RAG would have solved the problem; that's a classic mistake. Default to RAG; reach for fine-tune only when the symptoms are about style/persona, not knowledge.*

---

## CITED RESOURCES

### 🎯 Foundational RAG

1. **Anthropic — "Contextual Retrieval"** — https://www.anthropic.com/news/contextual-retrieval
   The 2024 paper that changed how the industry thinks about chunking + embedding. **Required reading.**

2. **OpenAI — RAG cookbook** — https://cookbook.openai.com/examples/question_answering_using_embeddings

3. **Lewis et al. — original RAG paper (2020)** — https://arxiv.org/abs/2005.11401

### 🎯 Production patterns

4. **Eugene Yan — "RAG patterns"** — https://eugeneyan.com/writing/llm-patterns/

5. **Hamel Husain — "Improving RAG"** — https://hamel.dev/blog/posts/

6. **LangChain RAG documentation** — https://python.langchain.com/docs/use_cases/question_answering/

7. **LlamaIndex RAG** — https://docs.llamaindex.ai/

### 🎯 Reranking

8. **Cohere Rerank** — https://cohere.com/rerank
9. **Jina Reranker** — https://jina.ai/reranker

### 🎯 Eval

10. **Ragas** — https://docs.ragas.io/
11. **TruLens** — https://www.trulens.org/
12. **Galileo** — https://www.galileo.ai/

### 🎯 Production case studies

13. **Glean engineering blog** — https://www.glean.com/blog/engineering
14. **Notion engineering on AI Q&A** — https://www.notion.so/blog
15. **Perplexity engineering posts** — https://www.perplexity.ai/

### 🎯 Indian / multilingual RAG

16. **AI4Bharat IndicSBERT** — https://ai4bharat.iitm.ac.in/
17. **Sarvam blog on multilingual retrieval** — https://www.sarvam.ai/blogs

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 Day 4 | Anthropic Contextual Retrieval | 45 min |
| 🔥 Day 4 | Eugene Yan RAG patterns | 30 min |
| 🔥 Day 4 | Glean engineering blog (one post) | 30 min |
| Day 4 | Cohere Rerank docs | 20 min |
| Day 4 | Ragas docs (concepts) | 30 min |
| Background | Original RAG paper | 30 min |
