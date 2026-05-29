# Chapter 17 — Embedding Models Deep Dive

## The opening question

> *Embeddings power RAG, recommenders, semantic search, dedup, classification. Most teams pick OpenAI's text-embedding-3-large by default and move on. **That's a Senior-PM mistake.** Which embedding model? Why? What happens on migration? How do they fail in Hindi?*

Embedding model choice is **a strategic decision with a million-dollar tail.** Pick wrong and you re-embed your entire corpus when you migrate (real cost: weeks of compute + downtime). Pick right and your retrieval quality is 20-30% better than competitors. **For Indian-language products like Dakshin, the embedding choice is the difference between "works" and "doesn't work."**

---

## Why embedding choice is a PM problem

Engineering will say "we'll use OpenAI." That's the safe-default answer. **It's also wrong** for at least three product types:
- Indian-language heavy products (OpenAI's English bias hurts retrieval quality)
- Privacy-sensitive products (sending embeddings to OpenAI = sending data)
- Cost-sensitive products at scale (OpenAI's pricing tier compounds)

PM owns the choice. Engineering implements. The choice has a 12-18 month consequence horizon (migration cost), so getting it right matters.

---

## Topic 17.1 — What an embedding actually is (the right mental model)

Re-grounding from Ch 2: an embedding is a long list of numbers (e.g., 1,536 or 3,072 numbers per chunk of text) that represents *meaning*. Similar meanings → similar number patterns.

```
"Buy organic dahi"        → [0.42, -0.91, 0.13, ..., 0.07]  (1,536 nums)
"Get me yogurt"           → [0.39, -0.88, 0.15, ..., 0.09]  ← similar
"How's the weather?"      → [-0.12, 0.55, -0.34, ..., 0.71] ← far away
```

Embedding models = the function that turns text into these number lists. Different models produce different number lists with different qualities.

### Why the choice matters

Two embedding models are NOT interchangeable. They produce different vector spaces. **You cannot mix vectors from Model A and Model B in the same index.** This is why migration is expensive.

---

## Topic 17.2 — The 6 embedding models that matter in 2026

### The mnemonic — **OCVAIB**

> **"OpenAI, Cohere, Voyage, AI4Bharat, Indic-models, BGE"**

| Provider | Model | Dim | Strength | Indian-language quality |
|---|---|---|---|---|
| **O**penAI | text-embedding-3-large | 3,072 | Default safe choice | ⭐⭐⭐ (English-biased) |
| OpenAI | text-embedding-3-small | 1,536 | Cheaper version | ⭐⭐⭐ |
| **C**ohere | Embed v3 | 1,024 | Best for retrieval, 100+ languages | ⭐⭐⭐⭐ |
| **V**oyage | voyage-3 / voyage-large-2 | 1,024-1,536 | Strong on code + technical docs | ⭐⭐⭐ |
| **A**I4Bharat | IndicSBERT, IndicBERT | 768 | Built for Indian languages | ⭐⭐⭐⭐⭐ |
| **I**ndic-specific | Sarvam embeddings | 768-1,024 | Production-grade Indian | ⭐⭐⭐⭐⭐ |
| **B**GE | bge-large-en, bge-m3 | 1,024 | Best open-source; multilingual | ⭐⭐⭐⭐ |

### Real cost numbers (May 2026)

| Model | $/M tokens | Hosting |
|---|---|---|
| OpenAI text-embedding-3-large | $0.13 | API only |
| OpenAI text-embedding-3-small | $0.02 | API only |
| Cohere Embed v3 | $0.10 | API only |
| Voyage voyage-3 | $0.06 | API only |
| BGE-m3 (open-source) | ~$0.005 self-hosted on cheap GPU | Self-host |
| AI4Bharat IndicSBERT | ~$0.005 self-hosted | Self-host |
| Sarvam embeddings | check Sarvam pricing | API + self-host |

For Dakshin at 100K embed calls/month: OpenAI = ~$13/month; self-hosted BGE = ~$5/month. Difference is small at small scale; at 100M calls/month, the gap is $13K vs $5K — meaningful.

---

## Topic 17.3 — The 4 selection axes

### The mnemonic — **QILC**

> **"Quality (target language), Inference cost, Latency, Context window"**

For each candidate model, score 1-5:

| Axis | Question |
|---|---|
| **Q**uality | How does it perform on YOUR data, especially target languages? |
| **I**nference cost | $/M tokens at expected volume |
| **L**atency | Time per embedding call (matters for real-time products) |
| **C**ontext window | How much text per chunk can it embed (typical: 512-8192 tokens) |

### The dealbreaker — your retrieval recall@5 on YOUR data

**No vendor benchmark matters as much as your own.** Score every candidate on your golden set:
- 50-200 query-answer pairs from your real domain.
- Run each candidate.
- Measure recall@5 per model.
- Pick the winner.

For Dakshin: build a 100-pair golden set in Hindi/Hinglish/Tamil. Run OpenAI vs Cohere vs AI4Bharat IndicSBERT. **AI4Bharat will likely win on Hindi recall by 15-25 points.** This is the kind of evidence that justifies the choice in a PRD.

---

## Topic 17.4 — Migration cost (the 12-month consequence)

### What migration actually costs

Switching embedding models = **re-embedding every document in your corpus.**

For Dakshin's 100K-SKU catalog:
- Re-embed 100K chunks × ~50 tokens each = 5M tokens
- At Cohere v3 ($0.10/M): $0.50 (cheap!)
- BUT: also rebuild the entire vector DB index, switch query embedding, run regression eval

**Engineering time:** 2-4 weeks for a careful migration with eval. **Plus** any production downtime risk.

### How to avoid migration in the future

**Mnemonic — DAVI**

> **"Dual-write, A/B-eval, Versioned index, Insulate code"**

| Letter | Practice |
|---|---|
| **D** | **D**ual-write embeddings during transitions (old + new index serving in parallel) |
| **A** | **A**/B eval continuously (run new candidate against current; track delta) |
| **V** | **V**ersion the index (e.g., `prod-v1-cohere`, `prod-v2-ai4bharat`) |
| **I** | **I**nsulate code from the embedding model (one function returns embeddings; vendor swap is a one-line change) |

If you do these from Day 1, switching embeddings goes from a quarter-long project to a sprint.

---

## Topic 17.5 — Multilingual + code-switching reality

### Why English-trained embeddings underperform on Hindi

Most embedding models were trained on web text dominated by English. Hindi (and especially Hinglish, Tamil, Bengali) is undertrained — meaning:
- Vector quality is lower
- "Similar" Hindi sentences end up not-as-close in vector space
- Code-switched Hinglish (mostly Latin script) gets weird tokenization → bad vectors

**Real symptom for Dakshin.** Query: *"Doodh bhejo"* (send milk). Naive English-only embedding might cluster this near *"deliver dough"* (English semantic confusion) instead of near *"send milk"*.

### The fix: Indian-language-trained embeddings

- **AI4Bharat IndicSBERT** — IIT Madras research; specifically trained on Indian languages.
- **Sarvam embeddings** — production-grade, optimized for Indian commerce/voice.
- **BGE-m3** — multilingual; competitive on Hindi.

For Dakshin: **AI4Bharat or Sarvam, evaluated on the golden set.** Don't default to OpenAI for an Indian-language product.

---

## Tasks for this chapter

- [ ] **Task 17.1** — Memorize OCVAIB, QILC, DAVI. *Time: 20 min.*
- [ ] **Task 17.2** — For Dakshin, score 3 candidate embedding models with QILC. Justify pick. *Time: 30 min.*
- [ ] **Task 17.3** — Calculate migration cost for Dakshin's catalog (100K SKUs) — both compute cost and engineering time. *Time: 20 min.*
- [ ] **Task 17.4** — Build a 50-pair Hindi/Hinglish golden set. Run OpenAI vs AI4Bharat. Compare recall@5. *Time: 90 min.*
- [ ] **Task 17.5** — Read AI4Bharat blog + Sarvam's multilingual post. *Time: 45 min.*

**Total: ~3.5 hours.** Output goes into Section 3 of the Day-4 deliverable.

---

## PM checklist

- [ ] I know OCVAIB and which models lead per use case.
- [ ] I score QILC before recommending an embedding model.
- [ ] I have a migration cost estimate for my chosen model.
- [ ] I follow DAVI to make future migration cheap.
- [ ] I evaluate candidates on MY golden set, not vendor benchmarks.

---

## Self-check questions

1. Why are OpenAI embeddings the default + when are they wrong?
2. OCVAIB — name the 6 model families.
3. Why can't you mix embeddings from two different models in one index?
4. What's the migration cost calculation?
5. For an Indian voice product, which embedding family wins?

---

## Common interview questions

**Q: "How would you pick an embedding model for an Indian-language commerce product?"**

> *Score QILC on Indian-language quality first — that's the dominant factor here. Default candidates: AI4Bharat IndicSBERT (research-grade, free), Sarvam embeddings (production-grade, paid), Cohere Embed v3 (multilingual, decent Hindi). Build a 100-pair golden set in Hindi/Hinglish/Tamil from real product queries. Run each candidate, measure recall@5 per language. Likely winner: AI4Bharat or Sarvam beat OpenAI by 15-25 points on Hindi. Then check inference cost (self-hosted IndicSBERT ~$5/month at low scale; Sarvam API rates) and latency (sub-100ms p95). Migration plan: dual-write during transition; A/B eval continuously; versioned index. The senior PM signal: I'd never default to OpenAI for an Indian-language product just because it's "the safe choice." That's how you ship 20% worse retrieval than what's possible.*

---

## CITED RESOURCES

1. **OpenAI text-embedding-3 docs** — https://platform.openai.com/docs/guides/embeddings
2. **Cohere Embed v3** — https://cohere.com/embed
3. **Voyage AI** — https://www.voyageai.com/
4. **AI4Bharat** — https://ai4bharat.iitm.ac.in/
5. **Sarvam embedding models** — https://docs.sarvam.ai/
6. **BGE (BAAI)** — https://huggingface.co/BAAI/bge-m3
7. **MTEB leaderboard** — https://huggingface.co/spaces/mteb/leaderboard
   The standard benchmark. Compare candidates on multiple tasks.
