# Chapter 18 — Vector DB Internals

## The opening question

> *Pinecone, Weaviate, Qdrant, Milvus, pgvector, Chroma. **Six options. Same job (store + search vectors). All claim to be best.** Which one and why? What does the PM need to know about index types, ANN algorithms, and operations to make this call?*

The vector DB is **the storage + retrieval engine** for every RAG, recommender, and semantic-search product. Pick the right one and your product scales from 10K vectors to 100M with the same architecture. Pick wrong and you migrate at 10M vectors (painful) or hit cost cliffs that break unit economics. **This chapter teaches the choice.**

---

## Why vector DB choice is a PM problem

Engineering wants to pick by speed-of-development. Often defaults to "Pinecone is easy" or "we already have Postgres so pgvector." **Both might be wrong** depending on your scale, hosting needs, and feature requirements.

PM should reason about:
- **Scale projection** (10K → 1M → 100M vectors)
- **Latency budget** (p95 must stay < X ms)
- **Hosting model** (managed vs self-host vs hybrid)
- **Feature needs** (metadata filtering, hybrid search, multi-tenancy)
- **Cost trajectory** (per-vector, per-query, infra)

---

## Topic 18.1 — The 6 major vector DBs

### The mnemonic — **PWQM-PC**

> **"Pinecone, Weaviate, Qdrant, Milvus, pgvector, Chroma"**

| DB | Hosting | Managed/OSS | Best for |
|---|---|---|---|
| **P**inecone | Cloud-only | Managed | Fast prototyping, low ops, no infra team |
| **W**eaviate | Cloud or self-host | Both | Hybrid search built-in, modular |
| **Q**drant | Cloud or self-host | Both (OSS leader) | Self-host on AWS Mumbai for DPDP |
| **M**ilvus | Cloud or self-host | Both | Massive scale (100M+ vectors), enterprise |
| **p**gvector | Self-host (on Postgres) | OSS | Already on Postgres, simple needs, < 10M vectors |
| **C**hroma | Cloud or self-host | OSS | Local dev, simple use cases, prototypes |

### Capability matrix

| Feature | Pinecone | Weaviate | Qdrant | Milvus | pgvector | Chroma |
|---|---|---|---|---|---|---|
| Managed cloud | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| Self-host OSS | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Hybrid search (vector + keyword) | ✅ | ✅✅ | ✅ | ✅ | partial | partial |
| Metadata filtering | ✅ | ✅ | ✅✅ | ✅ | ✅ | ✅ |
| Multi-tenancy | ✅ | ✅ | ✅ | ✅ | manual | manual |
| HNSW / IVF / scalar quant | ✅ | ✅ | ✅ | ✅ | HNSW | HNSW |
| GPU acceleration | partial | partial | ✅ | ✅ | ❌ | ❌ |
| Best at scale (100M+) | ✅ | ✅ | ✅ | ✅✅ | ❌ | ❌ |

---

## Topic 18.2 — The 4 PM-relevant axes

### The mnemonic — **SHOP**

> **"Scale, Hosting, Operations, Pricing"**

| Letter | Axis | Question |
|---|---|---|
| **S** | **S**cale projection | What's the vector count at 6 months / 1 year / 3 years? |
| **H** | **H**osting model | Managed cloud OK? Or do we need self-host (DPDP, sovereignty)? |
| **O** | **O**perations | Do we have an infra team? Or do we need turnkey? |
| **P** | **P**ricing | Per-vector? Per-query? Per-namespace? Storage? |

### Decision rules

```
Scale < 1M vectors, no infra team → Pinecone or Chroma.
Scale 1M-100M, want flexibility → Qdrant (cloud or self-host).
Scale 100M+, enterprise → Milvus.
Already on Postgres, < 10M vectors, simple needs → pgvector (don't add new infra).
DPDP / sovereignty mandatory → self-hosted Qdrant on AWS Mumbai.
Heavy hybrid-search requirement → Weaviate.
```

### Real cost projections at Dakshin scale

**Assumption:** 100K SKUs × 1 vector each = 100K vectors. Plus 1M user query vectors stored monthly.

| DB | Setup | ~$/month at 100K vectors | At 10M vectors |
|---|---|---|---|
| Pinecone (managed) | Easy | $70 (starter) | $500-1500 (standard) |
| Qdrant Cloud | Easy | $0 (free tier sufficient) | $300 |
| Qdrant self-host (Mumbai) | Medium | $50 (small EC2) | $400 (m5.xlarge) |
| pgvector (existing Postgres) | Trivial | $0 marginal | $200 (extra disk + compute) |
| Weaviate Cloud | Easy | $50 | $600 |

**For Dakshin specifically:** at launch (100K vectors), pgvector or Qdrant Cloud free tier is fine. **Don't pay for Pinecone at this scale.** Plan migration to self-hosted Qdrant on AWS Mumbai when you cross 1M vectors AND need DPDP self-host.

---

## Topic 18.3 — Index types (the part PMs are scared of, but shouldn't be)

### The 3 main index types

**Mnemonic — HIF**

> **"HNSW, IVF, Flat"**

| Index | How it works (intuition) | Speed | Accuracy | When to use |
|---|---|---|---|---|
| **F**lat | Compare query against every vector | Slow | Perfect | <10K vectors, eval baseline |
| **I**VF (Inverted File) | Cluster vectors, search nearest cluster only | Medium | High | 1M-100M vectors |
| **H**NSW (Hierarchical NSW) | Graph-based, log-time search | Fast | Very high | Most production cases |

### What PM needs to know

- **HNSW is the default for production.** All major vector DBs offer it.
- **Flat is for testing** (when you want guaranteed recall to compare against).
- **IVF is for massive scale** with memory constraints.

You don't pick the algorithm; engineering does. **But you should ask the question** in design reviews — *"are we using HNSW with the right parameters?"* HNSW has 2 main knobs (M and efConstruction) that trade-off accuracy vs build time vs memory. Default values usually fine; tune if you hit issues.

### Quantization (the cost-saver most teams forget)

**Quantization** = compress vectors from 32-bit floats to 8-bit or 4-bit ints. **~4-8x storage savings** with ~1-3% accuracy hit.

```
32-bit floats: 100K vectors × 1536 dim × 4 bytes = 614 MB
8-bit quantized: 100K × 1536 × 1 byte = 154 MB
4-bit quantized: 100K × 1536 × 0.5 byte = 77 MB
```

For huge indexes, this is real money. **All major vector DBs support it.** Senior PM call: at scale, run accuracy eval with vs without quantization; usually worth the trade-off.

---

## Topic 18.4 — Operational concerns (the production reality)

### The 5 things PMs care about in production

**Mnemonic — RUSCB**

> **"Reindex, Upsert, Scale-out, Consistency, Backup"**

| Letter | Operation | Why PM cares |
|---|---|---|
| **R** | **R**eindex | When you change embedding model (Ch 17), you reindex everything |
| **U** | **U**psert latency | New documents flowing in real-time? p95 upsert time matters |
| **S** | **S**cale-out | Going from 1M → 10M vectors — does the DB scale gracefully? |
| **C** | **C**onsistency | Read-after-write — how soon is a new vector queryable? |
| **B** | **B**ackup | Disaster recovery; vector DBs are still rare in standard ops playbooks |

For Dakshin's catalog (refreshed daily): upsert latency must be ≤ 1 hour for daily refresh to complete. For real-time products (live customer-support search): must be ≤ 1 minute.

---

## Topic 18.5 — Real-world walkthroughs

### Walkthrough 1 — Notion AI

- **Likely DB:** custom-built on Postgres + pgvector, scaled out aggressively.
- **Why custom:** workspace ACL inheritance is so complex they didn't trust off-the-shelf vendors.
- **Lesson:** at huge scale + complex multi-tenancy, "build" sometimes wins over "buy."

### Walkthrough 2 — Glean

- **Likely DB:** custom (Glean's own).
- **Reason:** ACL inheritance across 20+ source connectors is the moat; vendor solutions don't quite fit.
- **Lesson:** sometimes the vector DB IS the product differentiator.

### Walkthrough 3 — Cursor

- **Codebase indexing:** local + cloud hybrid; uses tree-sitter + custom embedding pipeline + their own vector store.
- **Lesson:** developer tools often need on-device + cloud hybrid; managed cloud-only doesn't fit.

### Walkthrough 4 — Dakshin

- **At launch:** Qdrant Cloud free tier (100K vectors). Easy ops, fast onboarding.
- **At 1M vectors + DPDP-strict customers:** migrate to self-hosted Qdrant on AWS Mumbai. ~$300/month infra; controlled by us.
- **At 100M+ vectors (hypothetical Dakshin Pro):** Milvus or stay on Qdrant horizontally scaled; revisit at that scale.

---

## Tasks for this chapter

- [ ] **Task 18.1** — Memorize PWQM-PC, SHOP, HIF, RUSCB. *Time: 25 min.*
- [ ] **Task 18.2** — For Dakshin, score SHOP and pick a vector DB for launch + plan the migration to scale. *Time: 30 min.*
- [ ] **Task 18.3** — Set up Qdrant locally, ingest 1000 dummy vectors, run a query. Observe latency. *Time: 60 min.*
- [ ] **Task 18.4** — Calculate Dakshin's vector DB cost projection at 100K, 1M, 10M, 100M vectors. *Time: 30 min.*
- [ ] **Task 18.5** — Read Pinecone vs Qdrant vs Weaviate comparison posts (one each). *Time: 45 min.*

**Total: ~3 hours.** Output goes into Section 4 of the Day-4 deliverable.

---

## PM checklist

- [ ] I know PWQM-PC and the strengths.
- [ ] I score SHOP before recommending a DB.
- [ ] I have a cost projection at 3 scale points.
- [ ] I know HIF — the 3 index types.
- [ ] I include reindex + scale-out + backup in operational planning.

---

## Self-check questions

1. PWQM-PC — name and one strength of each.
2. When does pgvector beat Pinecone? When does it lose?
3. HIF — pick the right index for: 5K vectors / 5M vectors / 100M vectors.
4. What's quantization and what's the trade-off?
5. RUSCB — which is most often skipped in planning?

---

## Common interview questions

**Q: "How do you pick a vector DB?"**

> *Score SHOP. Scale projection (where will we be in 12 months?), Hosting (managed OK or self-host required?), Operations (do we have an infra team?), Pricing (per-vector, per-query, storage). Then map to candidates: Pinecone for fast prototyping with no infra team, Qdrant for self-host flexibility (especially Indian DPDP requirements), Milvus for massive scale, pgvector if already on Postgres and below 10M vectors. For Dakshin specifically: Qdrant — free tier at launch, migrates to self-hosted on AWS Mumbai when DPDP customers need it. Senior PM signal: I include a cost projection at 100K, 1M, 10M vectors so the choice survives 18 months, not 3.*

---

## CITED RESOURCES

1. **Pinecone** — https://www.pinecone.io/
2. **Weaviate** — https://weaviate.io/
3. **Qdrant** — https://qdrant.tech/
4. **Milvus** — https://milvus.io/
5. **pgvector** — https://github.com/pgvector/pgvector
6. **Chroma** — https://www.trychroma.com/
7. **ANN-Benchmarks** — https://ann-benchmarks.com/
   Independent benchmark comparing vector DBs on real datasets.
8. **HNSW paper (Malkov & Yashunin 2018)** — https://arxiv.org/abs/1603.09320
