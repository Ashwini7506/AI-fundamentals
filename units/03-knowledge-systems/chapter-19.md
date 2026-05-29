# Chapter 19 — GraphRAG vs Vanilla RAG

## The opening question

> *Vanilla RAG retrieves chunks. **GraphRAG retrieves connected entities + relationships.** Microsoft made noise about it in 2024. **When does graph beat vector? When is it overkill? What does the PM own about the choice?***

GraphRAG is the **structural retrieval pattern** that wins on multi-hop questions, relationship-heavy domains, and "tell me how X connects to Y" workloads. It's not better than vanilla RAG — it's **better at a specific class of problem.** Senior PMs know which class. APMs apply GraphRAG everywhere because it sounds sophisticated and ship slow expensive products.

---

## Why this is a PM problem

GraphRAG adds substantial complexity: graph construction, multi-hop retrieval, more compute, more storage. **Adding it without justification = engineering debt that won't pay off.** PM owns the call.

The trap: hearing about GraphRAG, getting excited, and asking engineering to "add a graph layer." Without a clear use case for multi-hop reasoning, you're paying ~3-5x the cost of vanilla RAG for the same accuracy.

---

## Topic 19.1 — What GraphRAG actually is

### The mental model

**Vanilla RAG:** documents → chunks → embeddings → similarity search → top-k chunks.

**GraphRAG:** documents → entities + relationships → graph structure → query against graph (multi-hop) → relevant subgraph + chunks.

```
   VANILLA RAG:
   Query: "What did the CEO of Notion say about AI in 2024?"
        │
        ▼
   embed query → similarity search → top-5 chunks → LLM
   (might miss the connection if chunks discuss CEO + AI separately)

   GRAPHRAG:
   Query: "What did the CEO of Notion say about AI in 2024?"
        │
        ▼
   entity extract: [Notion (Org), CEO (Role), AI (Topic), 2024 (Time)]
        │
        ▼
   graph walk:
     Notion → has_role → CEO (Ivan Zhao)
     Ivan Zhao → spoke_about → topics
     Filter: topic = AI, time = 2024
        │
        ▼
   subgraph + chunks → LLM → "Ivan Zhao said: ..."
```

### What's new at each stage

1. **Ingestion adds entity extraction** — an LLM pass over each document extracting (entity, relationship, entity) triples.
2. **Storage adds a graph DB** — Neo4j, ArangoDB, or vector DB with graph features (Weaviate, FalkorDB).
3. **Retrieval becomes multi-hop** — query plans like "find all entities connected to X via relationships of type Y."
4. **Generation can show paths** — "I derived this answer by linking A → B → C," which is interpretability.

---

## Topic 19.2 — When GraphRAG wins

### The mnemonic — **MERGE**

> **"Multi-hop, Entities, Relationships, Granular, Explainability"**

| Letter | Reason GraphRAG wins | Example |
|---|---|---|
| **M** | **M**ulti-hop questions ("who reports to whom") | Org chart, supply chain, social network |
| **E** | **E**ntity-centric domain | Pharma research, legal entities, M&A |
| **R** | **R**elationships matter as much as content | Knowledge graphs of papers + citations |
| **G** | **G**ranular structure exists | Code (function calls), enterprise data (tables) |
| **E** | **E**xplainability required | Compliance, audit — "show your work" |

### When vanilla RAG wins (the default)

- Most consumer / commerce / support / docs use cases.
- When relationships aren't first-class.
- When latency budget is tight (graph queries add 100-500ms).
- When you don't have an entity-rich domain.

**Rule of thumb:** if the user's question can be answered by reading 3-5 adjacent paragraphs, vanilla RAG is better. If it requires connecting facts that live in different documents, consider GraphRAG.

### Real numbers — Microsoft's GraphRAG paper

Microsoft Research published GraphRAG in 2024 with these comparative results:

- **Vanilla RAG accuracy on holistic questions** (e.g., "what are the main themes in this corpus?"): ~50%
- **GraphRAG accuracy on the same:** ~75%

But on simple factual queries, vanilla RAG was as accurate AND 3-5x cheaper.

**Translation:** GraphRAG wins on the questions vanilla RAG was bad at, not on every question.

---

## Topic 19.3 — The cost reality

### What GraphRAG actually costs

```
INGESTION COST (one-time per document):
  Vanilla RAG: 1 embedding call per chunk           = baseline
  GraphRAG:    1 embedding + 1 LLM extraction       = 5-10x baseline

QUERY COST (per query):
  Vanilla RAG: 1 embedding + 1 retrieval            = baseline
  GraphRAG:    1 embedding + multi-hop traversal +
               possibly LLM-mediated query planning = 2-3x baseline

STORAGE COST:
  Vanilla RAG: vectors only                          = baseline
  GraphRAG:    vectors + graph DB                   = 1.5-2x baseline
```

Net: GraphRAG is **3-10x more expensive end-to-end.** Worth it for the specific problem class; wasteful otherwise.

---

## Topic 19.4 — When the hybrid wins (vanilla + graph)

For most real products, the answer is **vanilla RAG by default + graph for specific query types.**

### The hybrid pattern

```
   USER QUERY
       │
       ▼
   Classify intent:
     - factual / chunk-level → vanilla RAG
     - multi-hop / structural → GraphRAG
     - both → run both, merge
       │
       ▼
   Route accordingly
```

This is the pattern at Microsoft (their own GraphRAG implementation also uses vanilla retrieval as a fallback) and at most enterprise products that ship hybrid.

---

## Topic 19.5 — Real-world walkthroughs

### Walkthrough 1 — Microsoft's GraphRAG (research → product)

- **Use case:** holistic questions over an entire corpus ("what are the main themes," "summarize the relationships").
- **Architecture:** entity extraction via LLM → graph DB → community detection (Leiden algorithm) → query against communities.
- **Cost:** documented as 5-10x ingestion cost vs vanilla RAG.
- **Outcome:** wins on holistic questions; not for everyday Q&A.

### Walkthrough 2 — Pharma research at a Big Pharma

- **Use case:** "Find all compounds related to receptor X that have been studied in trials with patient population Y."
- **Why graph wins:** multi-hop, entities are first-class, relationships matter.
- **Architecture:** Neo4j + vector embeddings on chunks + LLM-mediated query planning.

### Walkthrough 3 — Code search (Cursor-style)

- **Use case:** "Find all callers of function X."
- **Why graph wins:** code IS a graph (function calls, imports, type relationships).
- **Architecture:** tree-sitter to extract AST → graph + vector hybrid → multi-hop search.

### Walkthrough 4 — Dakshin (mostly vanilla, some graph)

- **Vanilla RAG for catalog queries:** "find me a good rice cooker" → similarity search.
- **Possible graph use:** "what did my mom order last Diwali?" — this is a multi-hop user → family → orders → time question. Could be solved with structured DB queries OR with GraphRAG. **Likely DB queries are simpler** than building a graph for this.
- **Verdict:** Dakshin doesn't need GraphRAG at launch. Maybe at Dakshin Pro scale if "social commerce" features ship.

---

## Tasks for this chapter

- [ ] **Task 19.1** — Memorize MERGE. *Time: 10 min.*
- [ ] **Task 19.2** — For Dakshin's 6 knowledge domains (from Ch 14 task), audit which (if any) need GraphRAG. Justify NOT using it for the rest. *Time: 30 min.*
- [ ] **Task 19.3** — Read Microsoft's GraphRAG announcement + paper abstract. *Time: 30 min.*
- [ ] **Task 19.4** — Find ONE real product where you'd argue for GraphRAG (not Dakshin). Write a 1-paragraph case. *Time: 30 min.*

**Total: ~1.5 hours.**

---

## PM checklist

- [ ] I can explain GraphRAG's value vs vanilla RAG in one sentence.
- [ ] I know MERGE — when graph wins.
- [ ] I default to vanilla RAG and reach for graph on justified use cases.
- [ ] I know the 3-10x cost premium for GraphRAG.

---

## Self-check questions

1. What's the structural difference between vanilla RAG and GraphRAG?
2. MERGE — name 5 reasons graph wins.
3. Why doesn't every product use GraphRAG?
4. When is hybrid (vanilla + graph) the right answer?
5. For Dakshin, why is vanilla RAG enough?

---

## Common interview questions

**Q: "When would you use GraphRAG?"**

> *Specific problem class — multi-hop questions, entity-rich domains, relationships-as-first-class. Microsoft's research showed ~25-point accuracy lift on holistic questions ("what are the main themes in this corpus?") vs vanilla RAG. But it's 3-10x more expensive end-to-end (LLM-based entity extraction at ingest, multi-hop graph traversal at query time). For everyday factual Q&A, vanilla RAG matches accuracy at a fraction of the cost. Senior PM call: default to vanilla; reach for graph when the use case is genuinely multi-hop (org charts, pharma research, code search). For Dakshin, vanilla suffices — even relationship-y queries like "what did mom order last Diwali" are better handled by structured DB queries than a graph layer.*

---

## CITED RESOURCES

1. **Microsoft GraphRAG announcement** — https://www.microsoft.com/en-us/research/blog/graphrag-unlocking-llm-discovery-on-narrative-private-data/
2. **GraphRAG paper** — https://arxiv.org/abs/2404.16130
3. **GraphRAG GitHub** — https://github.com/microsoft/graphrag
4. **Neo4j + LLMs guide** — https://neo4j.com/developer-blog/category/llm/
5. **LlamaIndex GraphRAG implementation** — https://docs.llamaindex.ai/

---

## Unit 3 closing thoughts

You've now covered knowledge systems end-to-end:

- **Ch 14 (RAG):** the 6-stage pipeline, hybrid retrieval, citations. Mnemonics: CRRG, CASE-S, PCEM, FRS, RFCC.
- **Ch 15 (Memory):** TIBL — 4 time scales. SLW, MLZ, SVF, RAFD, CLOUDS.
- **Ch 16 (Context Engineering):** STIRRMUO budget. CRSPL, SET-MUF, TASK.
- **Ch 17 (Embeddings):** OCVAIB families. QILC scoring. DAVI for migration safety.
- **Ch 18 (Vector DBs):** PWQM-PC, SHOP, HIF, RUSCB.
- **Ch 19 (GraphRAG):** MERGE — when graph wins; default to vanilla.

These six chapters produce **the Day-4 deliverable** — Knowledge Architecture Spec for Dakshin — which is interview-grade artifact #2 (after the Day-3 Prompting Design Doc).

Tomorrow, Unit 4: agents. The frame from Ch 20's layered architecture (Skills + ADKs + Orchestration) becomes the architecture decision. Onwards.
