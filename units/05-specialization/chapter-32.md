# Chapter 32 — Training LLMs from Scratch (the Strategic View)

## The opening question

> *Mistral trained Mistral Large for ~$20M. Meta trained Llama 3.1 405B for ~$80M. OpenAI trained GPT-4 for ~$100M+. DeepSeek shook the industry by training V3 for just $5.5M. **Should YOUR company train its own LLM?** When does rung 9 of the ladder (Ch 31) actually make sense, and when is it ego?*

This chapter answers when training from scratch is the right call. The honest answer for almost every product company in 2026: **never.** This chapter proves it — with real costs, real failures (Bloomberg GPT), and real successes (Sarvam, Mistral, DeepSeek) — and teaches you how to defend "we should NOT train our own model" in front of a CEO who's been pitched by an enthusiastic ML engineer.

By the end you'll be able to:

1. Tell the difference between fine-tune (rung 5) and train-from-scratch (rung 9) and explain why it's a 100x cost gap.
2. Run the real cost math — compute, data, talent, eval, ops — for a from-scratch training run.
3. Name the 3 categories of company that actually train from scratch in 2026.
4. Defend the "no, we shouldn't" memo in front of leadership.
5. Decide whether India should train its own LLMs (the Krutrim / Sarvam / AI4Bharat debate) — and the same question for any country, vertical, or company asking it.

---

## Why this is a PM problem (not a research-lab problem)

When a CEO reads about DeepSeek's $5.5M training run, the next conversation is:

> *CEO: "Should we train our own model? It's only $5.5M."*

The PM has to answer this in 90 seconds with the right number. The right number is **not $5.5M.** It's $30M-$100M when you include talent, data, eval, ops, and the 12-18 months you spent not shipping features. The PM who can recite this and defend it lives. The PM who can't gets dragged into a doomed project.

### The trap

Training from scratch sounds like the ultimate AI moat — *"we'll have our own model."* In practice it's:

- The most expensive AI decision you'll ever make.
- The most likely to be obsolete by the time it ships.
- The hardest to defend in a board meeting 18 months later when GPT-5 is better than your custom model at a tenth of the operating cost.

**Bloomberg GPT is the canonical warning** (we touched it in Ch 31). $10M+ on training, 18 months of researcher time, never became a commercial product. By the time it shipped, GPT-4 was as good or better on most financial tasks.

The PM's job in 2026 is to **be the firewall against unforced rung-9 errors.** This chapter is that firewall.

---

## Topic 32.1 — What "training from scratch" actually means

### Fine-tune vs from-scratch

| | Fine-tune (rung 5-6) | Train from scratch (rung 9) |
|---|---|---|
| Starting point | Someone else's pre-trained model | Random weights — nothing |
| Training data | ~10K-1M examples | ~1T-15T tokens (terabytes) |
| Training time | Hours to days | Months |
| Training cost | $5-$50K | $5M-$100M+ |
| GPUs needed | 1-8 | 1,000-10,000+ |
| Engineers | 1-2 | 20-100+ |
| Risk if it fails | Wasted weeks | Wasted year + $50M |

**The gap between rungs 5 and 9 is roughly 1,000x in cost and 100x in risk.**

The middle rung (7 — continued pre-training on your domain corpus) is real but rare for product companies. Mostly it's the big labs and a handful of national-AI bets.

### What you actually do in a from-scratch run

In simplified PM-mental-model terms:

1. **Get the data.** Scrape the internet (Common Crawl, Refined Web, FineWeb), license proprietary corpora (books, papers, code), gather domain-specific data. **Target: 1T-15T tokens of clean text.**

2. **Tokenize it.** Build or pick a tokenizer (BPE, SentencePiece). Indic-friendly tokenizers cost extra.

3. **Pick an architecture.** Transformer (everyone). Mixture-of-Experts variant if you're optimizing for compute (DeepSeek, Mistral).

4. **Set up the cluster.** Lease 1,000-10,000+ H100s or B200s. NVIDIA GPUs preferred; AMD MI300X possible but harder. Hyperscaler (AWS, GCP, Azure) or specialist (CoreWeave, Lambda, Crusoe).

5. **Train it.** Run the cluster for weeks to months. Babysit it. Restart when it crashes (it will).

6. **Post-train.** Fine-tune on instruction data + RLHF / DPO / Constitutional AI for alignment.

7. **Evaluate.** Benchmark against GPT-4 class on standard tests (MMLU, HumanEval, GSM8K, etc.) + your domain-specific tests.

8. **Serve it.** Set up inference infrastructure. Pay for GPUs to host. Forever.

Steps 1, 5, and 6 are where most of the cost lives. Steps 7 and 8 are where most of the surprise lives.

---

## Topic 32.2 — The real cost math (with named training runs)

Public reporting on training costs is incomplete but improving. Here's what's known or credibly estimated as of May 2026.

### Headline numbers — training compute only

| Model | Year | Params | Training cost (compute only) | Source |
|---|---|---|---|---|
| GPT-3 (175B) | 2020 | 175B | ~$4-12M | OpenAI / public estimates |
| GPT-4 | 2023 | ~1.7T (MoE) | ~$80-100M+ | Estimates; never confirmed |
| Llama 2 70B | 2023 | 70B | ~$5M | Meta paper |
| Llama 3.1 405B | 2024 | 405B | ~$50-80M | Public statements + estimates |
| Mistral Large | 2024 | ~120B | ~$20-30M | Mistral, estimates |
| DeepSeek V3 | 2024 | 671B (MoE) | **$5.5M** | DeepSeek paper |
| Bloomberg GPT | 2023 | 50B | ~$10-13M | Bloomberg paper |
| Krutrim-1 | 2024 | Undisclosed | ~$50M (reported initial training spend) | Krutrim/Ola statements |
| Sarvam (Sarvam-1, 2B variants) | 2024-25 | Various | **Not from scratch** — fine-tuned on Llama-3 base | Sarvam |
| AI4Bharat models | 2022-25 | Various | Research lab budgets ($1-5M range) | AI4Bharat |

**The DeepSeek line is the one that shocked everyone in early 2025.** $5.5M for a 671B-parameter MoE model that benchmarked competitively with GPT-4. We come back to it in Topic 32.4.

### What the headline number leaves out

The published cost is **compute only.** The real total cost is 3-10x higher because:

1. **Talent.** A team of 20-50 researchers + engineers for 12-18 months. At market rates ($300K-$1M per ML researcher), that's $10M-$50M just in salaries.

2. **Data.** Common Crawl is free. **Clean, high-quality data is not.** Licensing books, papers, code costs millions. Curating + filtering + deduplicating costs more.

3. **Eval.** Building eval pipelines + golden sets across the domains you care about. Labor-intensive.

4. **Infra ops.** GPU clusters break. Networking issues. Disk failures. Run cost includes the SRE team that keeps the cluster alive.

5. **Failed runs.** Most teams burn 2-5x the headline compute on failed runs before the one that works.

6. **Ongoing inference.** Once trained, you have to serve it. GPUs cost money sitting idle and money running. The serving infra adds $1M-$50M/year depending on scale.

### Real total cost of a from-scratch run

| Cost component | Range |
|---|---|
| Compute (headline) | $5M - $100M |
| Failed runs (2-5x compute) | $5M - $200M |
| Talent (20-50 researchers, 12-18 mo) | $10M - $50M |
| Data licensing + curation | $1M - $20M |
| Eval infrastructure | $1M - $5M |
| Cluster ops + SRE | $2M - $10M |
| **Total ballpark (Year 1)** | **$25M - $400M** |
| Annual serving infra (ongoing) | $1M - $50M |

**Even DeepSeek's "$5.5M" was almost certainly $30M+ in true total cost.** The published number is compute on the successful run. The rest is real.

---

## Topic 32.3 — The 3 categories of company that actually train from scratch

In 2026, three kinds of companies train their own LLMs. **If you're not one of them, you almost certainly shouldn't.**

### Category 1 — Frontier research labs

**Who:** OpenAI, Anthropic, Google DeepMind, Meta FAIR, xAI, DeepSeek, Mistral, Qwen team (Alibaba), Doubao team (ByteDance), Cohere, AI21.

**Why they train from scratch:**

- The model itself is their product.
- They have $100M-$10B+ in funding earmarked for it.
- They have 100+ researchers including some of the world's top ML talent.
- Their goal is moving the frontier, not solving a customer problem.

**If you're not a frontier lab with $100M+ in funding and 100+ researchers, you're not in this category.** Stop reading and move on.

### Category 2 — Sovereign / national AI bets

**Who:** Krutrim (India), Sarvam (India — partial; they fine-tune more than train from scratch), AI4Bharat (India — research), Mistral (France — both research lab AND national bet), Reka (Japan), Sakana AI (Japan), DeepSeek (China — both research lab AND national bet), Qwen / Doubao / Baichuan / Yi (China), 01.AI, BAAI (China research), Falcon (UAE/TII), Inception Labs (UAE), Aleph Alpha (Germany), Silo AI (Finland), G42 (UAE), Tongyi Qianwen (Alibaba China), AIDC (Saudi Arabia).

**Why they train from scratch:**

- National-AI-sovereignty thesis. Don't want to depend on US labs for inference.
- Government / sovereign capital available ($100M-$10B+ in some cases).
- Languages, cultures, or domains that frontier labs don't prioritize.
- Strategic positioning — being able to say "we built our own."

**The India debate.** Should India train its own LLMs?

- **Krutrim's bet:** yes. They've trained from scratch with significant Indic data. ~$50M initial training spend reported. Currently positioning as India's sovereign AI.
- **Sarvam's bet:** mostly no. They fine-tune Llama-3 base models on Indic data. Cheaper, faster, and arguably better because Llama keeps improving and they ride that wave.
- **AI4Bharat's bet:** research-scale training (smaller budgets), open-source, focused on Indic languages specifically.

**The honest read in 2026:** Sarvam's strategy is winning on velocity. Krutrim's strategy is winning on sovereignty framing. AI4Bharat's strategy is winning on academic / research credibility. **All three can be right at the same time** because they target different goals.

**For product PMs in India:** Krutrim and Sarvam APIs are both available. Use them. Don't train your own.

### Category 3 — Scale-asymmetric strategic plays

**Who:** Meta with Llama. ByteDance with Doubao. Apple with on-device models. NVIDIA (occasionally).

**Why they train from scratch:**

- They have a **strategic reason to release the model as a public good** (Meta releasing Llama disrupts OpenAI's pricing power, which helps Meta indirectly).
- They have **a unique data advantage** (Meta's social graph; ByteDance's TikTok data).
- They have **distribution that can amortize the cost** (Apple's iPhone install base, NVIDIA's GPU monopoly).
- The training cost is small relative to the strategic gain.

**Meta's Llama strategy.** Meta has reportedly spent $1B+ on Llama training across versions. **They give the weights away for free.** Why? Because:

1. It commoditizes their competitors' models.
2. It builds developer mindshare around Meta's stack.
3. It gives Meta a recruitment advantage in ML.
4. It's a relatively small bet against Meta's market cap.

**Apple's on-device models.** Apple Intelligence's ~3B-param on-device model. Trained from scratch (or substantially from scratch). Why? Because Apple needs **a model they fully own and control** to run on iPhone, with their specific privacy + capability + latency trade-offs. No vendor's open-weights base would have given them exactly what they needed at the scale they ship (1B+ active devices).

**If you're a $1T+ market-cap company with a strategic scale advantage, you might be in this category. Otherwise no.**

### What this means for product companies

If you are:

- A SaaS company (any size)
- A fintech / health-tech / ed-tech / B2B AI startup
- A consumer AI app
- A vertical AI tool
- A research lab WITHOUT $100M+ funding

**You should not train from scratch. Period.** Use a base model (closed-API or open-weights), fine-tune if needed (Ch 31's rules), and ship.

This is not a hedge. This is the senior-AI-PM consensus in 2026. The exceptions you've heard of (Sarvam, Krutrim, Mistral) all fall into Category 2 (sovereign / national bets) or partial-Category-1 (research-lab-grade with $100M+).

---

## Topic 32.4 — DeepSeek's disruption and what it actually means

In Jan 2025, DeepSeek released **DeepSeek V3** (671B-param MoE model) and the paper claiming **$5.5M training cost**. The model benchmarked competitively with GPT-4-class on math, code, and reasoning.

The next month, DeepSeek released **R1** (reasoning model rivaling OpenAI's o1) at ~30x cheaper inference cost.

The industry briefly lost its mind. NVIDIA stock dropped 17% in one day on the news. Articles asked if frontier-model economics had been broken.

### What DeepSeek actually did

Reading the V3 paper carefully, the $5.5M number is real but selective:

1. **Architecture innovations.** Mixture-of-Experts (only some parameters activated per token) cuts compute. Multi-Head Latent Attention reduces KV cache memory.
2. **FP8 training.** Mixed-precision training in FP8 (8-bit floats) instead of BF16 (16-bit). Roughly halves memory + speed cost.
3. **Efficient parallelism.** Pipeline + expert parallelism tuned hard.
4. **High-quality data curation.** Cleaner data = faster convergence.
5. **Selective benchmarking.** The published $5.5M is for the successful final training run, not for all the failed runs that came before, not for the talent costs, not for the data prep.

DeepSeek's team is small (~150 people reportedly) and well-funded by High-Flyer (a Chinese quant hedge fund). Their full cost is almost certainly $30M-$100M+ when you include talent, failed runs, data work.

### What it means for product PMs

**It does NOT mean "now we can all train our own models."** It means:

1. **The floor for training a competitive model has dropped** — but it dropped from $100M to maybe $30M, not to $5.5M.
2. **Open-weights models will keep improving faster** as more teams adopt DeepSeek's techniques. Llama-4, Qwen-3, etc. will benefit.
3. **Inference costs continue to fall** as MoE architectures spread. This is good for product companies — base models get cheaper.
4. **The frontier is more contested.** Multiple teams (Mistral, DeepSeek, Qwen) can now play in the frontier lab space. Good for diversity.

**The PM lesson.** When someone cites the "$5.5M DeepSeek training" in your boardroom to justify training your own model, you say:

> *"The $5.5M is compute on the final run. The real total cost — including talent, data, failed runs, and ongoing inference — is $30M-$100M. We don't have 150 ML researchers. We don't have a successful training run history. Even if we did, by the time our model shipped (12-18 months), Llama-5 / Qwen-4 / Mistral-Next would be better than what we trained, and we'd have spent the year not shipping product. The right move is to use the best available base + fine-tune if needed."*

That paragraph saves your company $30M.

---

## Topic 32.5 — Why product companies that DO train from scratch usually regret it

We covered Bloomberg GPT in Ch 31 as a Case 4 (IP / on-prem) failure. Let's expand it here and add a few more.

### Bloomberg GPT (2023)

- 50B parameters. Trained from scratch on Bloomberg's financial-news corpus + general web data.
- Reported compute cost: $10M-$13M.
- Total cost: likely $30-50M including talent and 18 months of researcher time.
- **Outcome:** by the time it shipped, GPT-4 was as good or better on most financial tasks at a tenth of operating cost. Bloomberg quietly de-prioritized it. Never became a public product. Compute + 18 months of researcher time did not return commercial value.
- **What they should have done:** fine-tune GPT-4 (or wait for fine-tune access) on their financial corpus, OR fine-tune Llama-2/Llama-3 on financial data for on-prem deployments.

### The "we trained our own" graveyards

Less publicly tracked but real:

- **Many fintech startups (2022-23)** trained domain-specific models from scratch on "financial data we have." By 2024, GPT-4 + RAG over the same data outperformed every one of them. The startup either pivoted to a thin wrapper on GPT-4 or shut down.
- **Several Indian AI startups** (pre-Sarvam era, 2022-23) trained Indic language models from scratch with $1-10M budgets. By 2024, AI4Bharat's open releases + Sarvam's commercial offerings made these in-house models obsolete.
- **A handful of legal-tech, medical-tech, and code-completion startups** trained their own models. By 2024-25, Harvey AI (fine-tune on GPT-4), Anthropic Claude Code (no training), and Cursor (no training) had eaten their lunch using base + fine-tune + great UX.

### The pattern

```
Year 0:   "We're training our own model. It'll be our moat."
Year 0.5: $15M spent. Model is 6 months out.
Year 1:   Model ships. Benchmarks just below GPT-4.
Year 1.5: GPT-5 ships. Closed-source. Better than our model on every benchmark.
          Llama-4 ships. Open-source. Also better than our model.
          We have spent $40M total and 18 months. We have a worse product.
Year 2:   Quiet pivot. Either rebuild on GPT-5 / Llama-4 (wasting the in-house model)
          OR maintain the model at significant ongoing cost.
```

This pattern repeats with high reliability for product companies. **The frontier moves faster than your training cycle.** Your moat evaporates because the next base model upgrade closed your gap.

### When in-house training actually paid back (rare cases)

- **Sarvam** (sort of) — they didn't train from scratch, they fine-tuned Llama. But they invested deeply in Indic specialization that paid back because no frontier lab was prioritizing Indic.
- **Harvey AI** — but they fine-tuned GPT-4, didn't train from scratch.
- **Anthropic, OpenAI, Google** — but they ARE frontier labs.

**Notice the pattern:** the public successes are either frontier labs or fine-tune wins, not product companies that trained from scratch.

---

## Topic 32.6 — Decision tree: should we train from scratch?

```
   "Should we train our own LLM from scratch?"
              │
              ▼
   Q1: Are we a frontier research lab with $100M+ funding 
       and 100+ researchers?
              │
       NO → Q2
       YES → Maybe. (You probably don't need this chapter.)
              │
              ▼
   Q2: Are we a sovereign / national AI bet with government
       or sovereign capital?
              │
       NO → Q3
       YES → Maybe. (Krutrim, Mistral, Falcon path.)
              │
              ▼
   Q3: Do we have a strategic scale-asymmetric reason
       (Meta-with-Llama, Apple-on-device)?
              │
       NO → STOP. Do not train from scratch.
       YES → Maybe. (Be very honest about whether this is real.)
              │
              ▼
   Q4: Have we exhausted fine-tune on the best open-weights 
       base (Llama, Mistral, Qwen, DeepSeek, Sarvam)?
              │
       NO → STOP. Fine-tune first.
       YES → Q5
              │
              ▼
   Q5: Do we have $30M-$100M in funding earmarked for this AND
       18 months of runway where shipping nothing else is OK?
              │
       NO → STOP. The cost is bigger than you think.
       YES → Q6
              │
              ▼
   Q6: Do we have a credible plan to keep this model competitive
       across the next 2 base-model upgrades from the frontier?
              │
       NO → STOP. Your moat will evaporate.
       YES → Train from scratch. With our blessing.
```

**Most decisions die at Q1, Q2, or Q3.** That's correct. If you're past Q3 you're probably a frontier lab, sovereign bet, or have a very specific strategic justification.

---

## Topic 32.7 — When to consider continued pre-training (rung 7) instead

Rung 7 is the middle path: take a pre-trained base, continue training it on your domain corpus. Cheaper than from-scratch, more expressive than fine-tune.

### When rung 7 makes sense

- Your domain is so different from the base model's training distribution that fine-tune (1-10K examples) can't capture it.
- You have hundreds of millions to billions of tokens of clean domain data.
- You have ML engineering capability.
- Your budget is $1M-$10M (not $30M+).

### Real examples

- **Sarvam-2B** is essentially continued pre-training of Llama-3 on Indic data. They didn't train from scratch; they didn't just fine-tune. They continued training the base on ~100B Indic tokens.
- **Code Llama (Meta)** — continued pre-training of Llama on code-heavy data.
- **MedPaLM 2 (Google)** — continued pre-training of PaLM on medical literature.

### When rung 7 still loses

- Your domain isn't that different. Fine-tune covers it.
- You don't have billions of tokens of clean data.
- Frontier base models keep improving and absorb your "specialization gap" passively.

**Rung 7 is real but narrow.** Most product companies who think they need rung 7 actually need rung 5 (LoRA fine-tune). The senior PM call is honest: how different IS our domain from what the base already handles?

---

## Topic 32.8 — The artifact you produce as PM: the "no" memo

If you do this right, the most valuable artifact you produce in Ch 32 is a **written memo defending the decision NOT to train your own model.** This is portable to any interview, any board meeting, any "shouldn't we have our own AI?" conversation.

### Structure of the "no" memo

```
1. The proposal (what someone is suggesting)
   "Engineering / leadership has proposed we train our own LLM for X."

2. The headline cost (what they think it costs)
   "Reported public costs range from $5.5M (DeepSeek) to $100M+ (GPT-4)."

3. The real total cost (what it actually costs)
   "Compute is 20-40% of total. Including talent, data, eval, ops, and
    failed runs, expect $30M-$100M+ in Year 1 plus $1M-$50M/year ongoing."

4. The opportunity cost (what we don't ship while training)
   "18 months of researcher and engineer time = ~$15M in salaries +
    everything we don't ship in that window."

5. The frontier-moves-faster argument
   "By the time our model ships, the best open-weights or API model
    will likely be better than ours. Bloomberg GPT cautionary tale."

6. The alternative (what to do instead)
   "Fine-tune the best available open-weights base (Llama-X, Mistral-Y,
    Sarvam for Indic). Or use API. Cost: $50K-$500K Year 1."

7. The strategic question (what would have to be true to change the answer)
   "We'd train from scratch if (a) we became a frontier research lab,
    OR (b) we needed sovereign AI for a regulated market,
    OR (c) we had a Meta-with-Llama strategic reason to release weights publicly.
    None of these apply to us today."

8. Recommendation
   "Do not train from scratch. Revisit in 18 months if the funding,
    talent, or strategic context fundamentally changes."
```

### When to write this memo

Whenever leadership or engineering proposes a from-scratch training run. The memo:

- Saves the company $30M-$100M.
- Makes the PM look strategic (you said no with numbers, not vibes).
- Doubles as a portable interview artifact.

I recommend writing one even if it's not currently proposed — having it ready makes you the person leadership turns to when this question comes up.

---

## Topic 32.9 — Embedded walkthrough: should we train an India-specific LLM?

Let's run the actual call for a hypothetical: "Should Daakwala (or any India-focused product) train its own India-specific LLM from scratch?"

### Q1 — Are we a frontier research lab with $100M+ funding?

**No.** Daakwala is a product. We have product funding, not research-lab funding. **Fail Q1.**

### Q2 — Are we a sovereign / national AI bet with government backing?

**No.** We're a startup. **Fail Q2.**

But the question is interesting at the country level. Should *India* train its own LLM?

- Krutrim is doing this with $50M+ reported.
- Sarvam is taking the fine-tune path instead.
- AI4Bharat is taking the research-scale path.

**The country-level answer (informally):** all three approaches are running in parallel. India will have sovereign-AI options through Krutrim, fine-tuned-on-Llama options through Sarvam, and research-grade options through AI4Bharat. **As a product company, you don't pick one — you use Sarvam's API for production and watch Krutrim mature.**

### Q3 — Strategic scale-asymmetric reason?

**No.** Daakwala doesn't have Meta-with-Llama distribution. Doesn't have Apple-scale device install base. **Fail Q3. STOP. Do not train from scratch.**

We never get past Q3. The decision is made.

### What would change the answer?

Three things, none of which are true today:

1. **We become a sovereign-AI infrastructure play.** If Daakwala / Dakshin pivots from consumer commerce to "India's voice AI infrastructure layer" and raises $100M+ of sovereign capital, Q2 might pass.
2. **Indic-specific frontier gap becomes structural and persistent.** If Sarvam / Krutrim disappear and no one is making world-class Indic LLMs available via API, we might have to. (Very unlikely.)
3. **A specific Indic dialect / domain becomes critical and no one is serving it.** E.g., we discover Bhojpuri-speaking elderly users are a key user base and no one is fine-tuning for them. **In which case the answer is still fine-tune (rung 5), not from-scratch (rung 9).**

### The decision

**For Daakwala: do NOT train from scratch.** Use Sarvam for Indic STT/TTS + Indic LLM. Use Claude or GPT for English-leaning reasoning tasks. Fine-tune later if and only if Ch 31's rules trigger.

Documented in `capstone/05-specialization-memo.md` Section 2.

---

## Topic 32.10 — What the next 24 months probably look like

Predictions, calibrated:

1. **Frontier training costs continue to fall** (DeepSeek-style architectural innovations spread). Expect a competitive 671B-MoE model to cost $3M-$10M in pure compute by mid-2026, $1M-$5M by end of 2026. Total cost still $20M-$50M.

2. **Open-weights models close the gap with closed APIs faster.** Llama-5, Mistral-Next, Qwen-3 etc. will catch up to GPT-5 / Claude 5 / Gemini 3 within 3-6 months of release.

3. **More sovereign-AI bets get funded.** Saudi (G42, AIDC), Singapore, France, Germany, Japan, Korea will all have their own training-from-scratch programs by 2027.

4. **Specialized verticals make their own bets** (legal: Harvey-style; medical: a few labs; defense: opaque). Most of these will still be fine-tune wins, not from-scratch.

5. **The PM job stays the same:** be the firewall against unforced rung-9 errors at your own company.

The economics shift around the edges. The senior PM call doesn't.

---

## Tasks for this chapter

~2.5 hours of practice. Output goes into Section 2 of the Unit 5 deliverable.

- [ ] **Task 32.1 — The cost-out.** For one named training run (Bloomberg GPT, DeepSeek V3, Mistral Large, or Llama 3.1 405B), find the public compute cost and estimate the real total cost using the framework in Topic 32.2. *30 min.*

- [ ] **Task 32.2 — The no-memo.** Write the "should we train our own model?" memo for Daakwala using the structure in Topic 32.8. End with the explicit "no" + the revisit condition. *45 min.*

- [ ] **Task 32.3 — The India debate.** In 1 page, lay out the Krutrim vs Sarvam vs AI4Bharat positions. Pick which one a product PM should rely on today and defend the choice. *45 min.*

- [ ] **Task 32.4 — The DeepSeek deconstruction.** Read the DeepSeek V3 paper abstract + cost section. In 1 paragraph each: (a) what the $5.5M is actually counting, (b) what the real total cost is, (c) what this means (and doesn't mean) for your product. *30 min.*

- [ ] **Task 32.5 — Pre-emptive memo file.** Add the "no-memo" to your portfolio folder. This is now an artifact you can pull out in any interview when asked "have you ever defended a no-decision?" *15 min.*

---

## PM checklist

- [ ] I know the 3 categories of company that actually train from scratch (frontier labs, sovereign bets, scale-asymmetric strategic).
- [ ] I know my company is almost certainly none of them.
- [ ] I can recite real training costs for at least 4 named runs (GPT-4, Llama 3.1 405B, Mistral Large, DeepSeek V3, Bloomberg GPT).
- [ ] I can explain why DeepSeek's "$5.5M" is not the real total cost.
- [ ] I have a written "no" memo defending against hypothetical from-scratch proposals at my own company.
- [ ] I know the difference between rung 5 (fine-tune), rung 7 (continued pre-training), and rung 9 (from scratch).
- [ ] I can defend "use Sarvam, don't train your own Indic model" in front of an Indian CEO.

---

## Self-check

1. What's the real total-cost multiplier on top of published training compute? Why?
2. Why was DeepSeek V3's $5.5M figure misleading? What's the more honest total?
3. Name the 3 categories of company that train from scratch in 2026.
4. Why did Bloomberg GPT fail despite the $10M+ investment?
5. Sarvam vs Krutrim vs AI4Bharat — what's each one's specific bet, and which serves product PMs best?
6. What's rung 7 (continued pre-training) and when does it win over rung 5 (fine-tune)?
7. Walk me through the "no-memo" structure.
8. What would have to be true for Daakwala to legitimately consider training from scratch?
9. Why does "the frontier moves faster than your training cycle" kill most from-scratch bets?
10. Apple trains its on-device model from scratch. Why does the same logic not apply to your product?

---

## Common interview questions

**Q: "Should we train our own LLM?"**

> *Almost certainly no. Three categories of company actually train from scratch in 2026: frontier research labs (OpenAI, Anthropic, Google, Meta, Mistral, DeepSeek) — they have $100M+ funding and the model IS their product. Sovereign / national bets (Krutrim, Sarvam partially, Mistral, Falcon, DeepSeek partially) — they have government or sovereign capital and a national-AI thesis. Scale-asymmetric strategic plays (Meta with Llama, Apple on-device) — they have $1T+ market cap and a strategic reason to own the weights. If you're not one of these three, training from scratch is a $30M-$100M unforced error. The real cost includes talent, data, eval, ops, failed runs, and the 18 months you spent not shipping product. By the time your model ships, the best open-weights base will likely be better than yours. The right move is to use the best available base — closed API or open weights — and fine-tune if Ch 31's rules trigger. The PM job is to be the firewall against this proposal when it comes up.*

**Q: "What's the real cost of training a frontier LLM in 2026?"**

> *Published numbers range from $5.5M (DeepSeek V3) to $80-100M+ (GPT-4 estimated, Llama 3.1 405B). Those are compute costs on the successful run. Real total cost is 3-10x higher because of talent (20-50 researchers × 12-18 months × $300K-$1M salary = $10-50M), data licensing and curation ($1-20M), eval infrastructure ($1-5M), cluster ops and SRE ($2-10M), and 2-5x compute burned on failed runs before the one that works. So DeepSeek's "$5.5M" is probably $30M+ total. GPT-4's "$100M" is probably $300-500M total. Plus ongoing inference infrastructure of $1M-$50M/year forever. Anyone citing the headline number to justify in-house training is missing 60-80% of the real cost.*

**Q: "Tell me about when you decided NOT to train your own model."**

> *(Tell the Daakwala India-LLM walkthrough from Topic 32.9.) At Daakwala the question came up — "should we train our own Indic LLM for sovereign positioning?" I ran the decision tree. Q1: are we a frontier lab with $100M+ funding and 100+ researchers? No. Q2: are we a sovereign / national AI bet with government capital? No. Q3: do we have a Meta-with-Llama scale-asymmetric reason? No. Decision tree fails at Q3. STOP. The right move is to use Sarvam (Indic fine-tune on Llama base, already done by a team of Indic AI specialists) for STT/TTS and Indic LLM tasks, use Claude or GPT for English-leaning reasoning, and fine-tune later only if Ch 31's rules trigger. I wrote the memo. Documented the revisit condition: we'd only revisit if Daakwala pivoted to sovereign-AI infrastructure with $100M+ raised, or if a specific Indic dialect became critical and Sarvam disappeared. Neither is likely. Documented decision; revisit in 18 months. The senior PM signal: I said no with numbers, not vibes.*

---

## Cited resources

### Foundational

1. **DeepSeek V3 paper** — https://arxiv.org/abs/2412.19437. Read abstract + the "Training Cost" section.
2. **DeepSeek R1 paper** — https://arxiv.org/abs/2501.12948.
3. **Bloomberg GPT paper** — https://arxiv.org/abs/2303.17564. The cautionary tale.
4. **Llama 3.1 paper** — https://arxiv.org/abs/2407.21783. Public statements on cost.
5. **Mistral 7B / Mistral Large announcements** — https://mistral.ai/news/.

### Sovereign / national bets

6. **Sarvam AI blog + announcements** — https://www.sarvam.ai/blogs.
7. **Krutrim launch + press** — https://www.olakrutrim.com/.
8. **AI4Bharat** — https://ai4bharat.iitm.ac.in/.
9. **Mistral France strategy coverage** — major tech press.
10. **Falcon (TII, UAE)** — https://www.tii.ae/.

### Analysis

11. **Stratechery — "DeepSeek FAQ"** — https://stratechery.com/2025/deepseek-faq/. Strategic framing of R1's impact.
12. **Latent Space podcast — DeepSeek deep dive** — https://www.latent.space/.
13. **Anthropic — "Building effective agents"** — https://www.anthropic.com/research/building-effective-agents. Implicit philosophy of not-from-scratch.
14. **Karpathy on training economics** — Twitter / podcast appearances.

### Frontier-lab framing

15. **Sam Altman / OpenAI public statements on training cost trajectory** — various.
16. **Meta Llama strategy posts** — https://ai.meta.com/blog/.

### The economics

17. **Epoch AI estimates of training cost** — https://epoch.ai/.
18. **Semianalysis on training costs** — https://www.semianalysis.com/.
19. **CoreWeave, Lambda Labs, Crusoe pricing pages** — for what the H100/B200 hours actually cost.

### Cautionary tales (for the "no" memo arsenal)

20. **Bloomberg GPT (above, repeated for emphasis).**
21. **Coverage of failed AI startups 2023-25** — various tech press; watch for "trained their own model" + "shut down" patterns.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Stratechery DeepSeek FAQ | 30 min |
| 🔥 First | DeepSeek V3 paper (abstract + cost section only) | 20 min |
| 🔥 First | Bloomberg GPT paper (abstract + conclusion) | 20 min |
| Day 7-8 | Sarvam blog (2 posts on Indic strategy) | 30 min |
| Day 7-8 | Krutrim launch coverage | 30 min |
| Day 7-8 | Llama 3.1 paper (training cost section) | 30 min |
| Background | Epoch AI training-cost estimates | 30 min |
| Background | Latent Space DeepSeek podcast | 60 min |

---

## Closing

This chapter is the firewall. Most of the time you won't be asked to train from scratch. When you are, you have:

1. The 3 categories of who actually does it.
2. The real cost math.
3. The decision tree.
4. The "no" memo.

The senior-AI-PM call in 2026 is "no, almost always." Defend it with numbers, not vibes.

Next: Ch 33 (Methods of Specialization — LoRA, RLHF, DPO, Constitutional AI). Once Ch 31 says "yes, fine-tune is right" and Ch 32 says "no, don't train from scratch," Ch 33 covers the actual techniques. This is where we get into LoRA vs full fine-tune, when to use RLHF vs DPO, what Constitutional AI is and when it earns its complexity. The chapter that follows is hands-on — it includes the LoRA walkthrough that anchors the entire unit.
