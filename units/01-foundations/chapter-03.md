# Chapter 3 — The 2026 Model Landscape

## The opening question

> *In 2026, there are 50+ frontier and open-weights models. As an AI PM, which do I pick, and how do I defend the choice?*

Most APMs answer "we'll use GPT-4." That's the wrong answer in 2026. The right answer is: **the model is a portfolio decision, not a single bet.** This chapter gives you the portfolio.

---

## Why model selection is a PM problem (not an engineering one)

**The trap:** PMs treat "which model do we use" as an engineering decision. It isn't. Model choice **directly determines** unit economics, latency budget, vendor risk exposure, multilingual reach, and what UX the product can support. **Engineering implements; PM owns the choice.** Senior interviewers ask *"defend your model choice"* precisely because most candidates can't.

**The map you need:** four camps, each with a different strategic role. You don't pick a model — you build a portfolio across camps.

```
                   ┌─────────────────────────────────────┐
                   │       YOUR AI PRODUCT               │
                   │     (router decides which tier)     │
                   └────┬────────┬────────┬────────┬─────┘
                        │        │        │        │
                ┌───────▼──┐ ┌───▼────┐ ┌─▼─────┐ ┌▼───────┐
                │  CLOSED  │ │  OPEN  │ │SPECIA-│ │SOVE-   │
                │ FRONTIER │ │WEIGHTS │ │ LIZED │ │REIGN   │
                │ (Claude, │ │(Llama, │ │(Whis- │ │(Sarvam,│
                │  GPT)    │ │Mistral)│ │ per)  │ │Krutrim)│
                └──────────┘ └────────┘ └───────┘ └────────┘
                  Best        Self-host   Best     Vernacular
                  quality     control     at task  + privacy
```

---

## Topic 3.1 — The four model camps in 2026

### Camp 1 — Closed frontier (the "best quality" tier)

| Lab | Flagship | Tier-2 | Tier-3 |
|---|---|---|---|
| **Anthropic** | Claude Opus 4.7 | Claude Sonnet 4.6 | Claude Haiku 4.5 |
| **OpenAI** | GPT-5 | GPT-5-mini, GPT-4o | GPT-4o-mini |
| **Google** | Gemini 2.5 Pro | Gemini 2.5 Flash | Gemini 2.0 Flash-Lite |

**Strategic position:** sell API access. Quality leadership at frontier. Premium pricing.

### Camp 2 — Open-weights frontier (the "self-host or use" tier)

| Org | Model | Notes |
|---|---|---|
| **Meta** | Llama 3.3 70B / 405B | Most popular open foundation. Hindi-trained for Llama 3.3. |
| **Mistral** | Mistral Large 2, Codestral | French. Apache 2.0 mostly. |
| **Alibaba** | Qwen 2.5 (7B-72B) | Strong Chinese + multilingual. |
| **DeepSeek** | DeepSeek V3, R1 | Best open reasoning model 2026. Disrupted pricing. |
| **Microsoft** | Phi-3, Phi-4 | Small (3-14B) but high quality for size. |

**Strategic position:** open weights, self-host or use via providers (Together AI, Fireworks, Groq).

### Camp 3 — Specialized closed models (best-in-class for specific tasks)

| Domain | Best model 2026 |
|---|---|
| **Code generation** | Claude Sonnet 4.6, DeepSeek-Coder, Qwen 2.5-Coder |
| **Reasoning (math, logic)** | OpenAI o1, DeepSeek R1, Claude Sonnet 4.6 Thinking |
| **Embeddings** | OpenAI text-embedding-3-large, Cohere Embed v3 |
| **Voice (STT)** | Whisper v3, Sarvam ASR (Indian languages), AssemblyAI |
| **Voice (TTS)** | ElevenLabs v3, OpenAI TTS, Sarvam TTS |
| **Vision** | GPT-4o, Claude Sonnet 4.6, Gemini 2.5 Pro, Qwen2-VL |

**Strategic position:** beat general models on specific tasks. Often cheaper for that task.

### Camp 4 — Indian / Sovereign AI (the regional play)

| Lab | Model | Position |
|---|---|---|
| **Sarvam AI** | Sarvam-1, Sarvam-M (Indian languages) | Best multilingual Indian language models. Just announced Swiggy partnership. |
| **Krutrim** (Ola) | Krutrim, Krutrim-2 | Indian general LLM. |
| **CoRover** (BharatGPT) | BharatGPT | Indian B2B-focused. |
| **TII (UAE)** | Falcon series | Open Arabic + multilingual. |

**Strategic position:** sovereignty, vernacular, regulatory advantage in their region.

---

## Topic 3.2 — The strategic comparison matrix

### The mnemonic — one sentence, 8 dimensions

> **"Clever Llamas Cost Crores Talking Many Private Vendors."**

| Word | Dimension |
|---|---|
| **C**lever | **C**apability fit |
| **L**lamas | **L**atency |
| **C**ost | **C**ost |
| **C**rores | **C**ontext window |
| **T**alking | **T**ool / function calling |
| **M**any | **M**ultilinguality |
| **P**rivate | **P**rivacy / data residency |
| **V**endors | **V**endor risk |

Say it out loud once. You'll never forget the 8 parameters again.

---

### How they cluster — JOB, BILL, RISK

Once you've memorized the 8, group them into 3 buckets to **decide which weigh more for your use case:**

> *"Will this model do the JOB, fit the BILL, and not blow up our RISK profile?"*

```
   ┌─────────────────────────────────────────────────────┐
   │                                                     │
   │     JOB FIT (4 dims)        Can it do the work?     │
   │     ───────────────                                 │
   │     • Capability fit                                │
   │     • Tool / function calling                       │
   │     • Context window                                │
   │     • Multilinguality                               │
   │                                                     │
   │     BILL (2 dims)           Can we afford it?       │
   │     ──────────────                                  │
   │     • Cost ($/M tokens)                             │
   │     • Latency (UX cost)                             │
   │                                                     │
   │     RISK (2 dims)           Will it screw us later? │
   │     ──────────────                                  │
   │     • Privacy / data residency                      │
   │     • Vendor risk (deprecation, pricing, outages)   │
   │                                                     │
   └─────────────────────────────────────────────────────┘
```

**Memory trick:** *"Does it have the brains, the price, and the trust?"* Brains = JOB. Price = BILL. Trust = RISK.

---

### The 8 dimensions (with what to actually look at while scoring)

| Bucket | Dimension | What it measures | What to look at while scoring |
|---|---|---|---|
| **JOB** | Capability fit | Does it actually do the task well? | Run **YOUR real prompts** (not lab benchmarks). 20 representative inputs, score outputs blind. |
| **JOB** | Tool calling | Quality of structured tool use | Test agent loops with 3-5 tool calls. Check JSON validity rate, hallucinated tool names. |
| **JOB** | Context window | How much fits per call | Match to your real use case (chat history? whole doc? codebase?). Window size means little if "lost in the middle" hits you. |
| **JOB** | Multilinguality | Handles your target languages | Score per language separately. Hindi quality and Tamil quality are NOT the same metric. |
| **BILL** | Cost | $ per 1M input + 1M output | Calc fully-loaded cost per call (system prompt + tools + history + RAG + I/O), not just per-token rate. |
| **BILL** | Latency | First-token + tokens/sec | First-token latency = perceived speed. Total latency = throughput. Both matter, differently. |
| **RISK** | Privacy / residency | Does data leave your infra? | Read the contract. Default opt-out for training? Data residency in India? Compliance certifications? |
| **RISK** | Vendor risk | Stability, deprecation, pricing | Vendor's track record. How often do they deprecate? Have they raised prices? Single-region? |

---

### How to score (the implementation playbook)

This is the part interview answers and PRDs both need. **Don't just score 1-5 and average.** Average scoring loses signal — a model that's a 5 on everything but a 1 on privacy might be unusable. Here's the actual workflow:

**Step 1 — Define dealbreakers FIRST.** Before scoring, list any dimension where score < 3 = automatic disqualification. Common dealbreakers:

- **Privacy < 3** → drop the model. (No point evaluating further if data residency fails compliance.)
- **Multilinguality < 3** for an Indian product → drop.
- **Capability fit < 3** → drop.

**Step 2 — Weight the buckets by use case.** Not every product weighs JOB / BILL / RISK equally.

| Product type | JOB weight | BILL weight | RISK weight |
|---|---|---|---|
| Consumer chatbot at scale | 30% | 50% | 20% |
| Enterprise SaaS feature | 40% | 20% | 40% |
| Healthcare / fintech | 30% | 10% | 60% |
| Internal R&D prototype | 60% | 30% | 10% |
| **Voice consumer (Dakshin)** | **40%** | **40%** | **20%** |

**Step 3 — Score each candidate 1-5 per dimension.** Use this rubric so scoring is consistent across reviewers:

```
5 = Best in class. Vendor leads the industry on this dimension.
4 = Strong. Comfortably above the requirement bar.
3 = Acceptable. Meets the bar but no margin.
2 = Below bar. Workable only with mitigations.
1 = Fails. Dealbreaker.
```

**Step 4 — Compute weighted bucket scores, NOT a single average.** Show the buckets separately. A model that's strong on JOB and BILL but weak on RISK should look weak on RISK in the output, not "averaged 4.2."

**Step 5 — Run real benchmarks for top 2-3, then decide.** Lab benchmarks lie. Use your own 20-50 prompt golden set. Whichever wins on JOB **after real benchmarks** is the candidate.

---

### Skeletal scorecard you can copy into a doc tomorrow

```
MODEL: ________________      USE CASE: _____________________

JOB FIT (weight: ___%)
  Capability fit ______ / 5    notes: _______________________
  Tool calling   ______ / 5    notes: _______________________
  Context window ______ / 5    notes: _______________________
  Multilingual   ______ / 5    notes: _______________________
                   ─────
                   JOB subtotal: ___/20  →  weighted: ___

BILL (weight: ___%)
  Cost           ______ / 5    notes: _______________________
  Latency        ______ / 5    notes: _______________________
                   ─────
                   BILL subtotal: ___/10  →  weighted: ___

RISK (weight: ___%)
  Privacy        ______ / 5    notes: _______________________
  Vendor risk    ______ / 5    notes: _______________________
                   ─────
                   RISK subtotal: ___/10  →  weighted: ___

DEALBREAKERS HIT? ___________________________________________
RECOMMENDATION: _____________________________________________
```

Use this verbatim in a vendor evaluation memo. **It's the artifact a Senior AI PM produces; most APMs never do.** Pulling this out in an interview signals you've done it before.

---

### The 2026 "winners by dimension" cheat sheet

Use this as your starting hypothesis — then verify with real prompts on your own use case.

| Dimension | Winner |
|---|---|
| Frontier capability (JOB) | Claude Opus 4.7, GPT-5 |
| Tool calling (JOB) | Claude Sonnet 4.6 (best in class for agents) |
| Long context (JOB) | Gemini 2.5 Pro (2M tokens) |
| Multilingual — Indian (JOB) | Sarvam, Llama 3.3 (with prompt) |
| Reasoning (JOB) | OpenAI o1, DeepSeek R1 |
| Coding (JOB) | Claude Sonnet 4.6, DeepSeek-Coder |
| Vision (JOB) | GPT-4o, Claude Sonnet 4.6 |
| Speed cheap (BILL) | GPT-4o-mini, Gemini 2.0 Flash-Lite |
| Cost — open self-host (BILL) | Llama 3.3 70B, Mistral 7B |
| Privacy / sovereignty (RISK) | Self-hosted open models, Sarvam (India) |
| Vendor stability (RISK) | Anthropic, OpenAI (large, well-funded), Google |

---

## Topic 3.3 — The portfolio approach (the senior PM move)

### Why hybrid wins

No single model wins on all 8 dimensions. **The portfolio approach:**

```
Tier 1 (frontier, slow, expensive)
   → Use for hard / high-stakes / complex tasks
   → e.g., investor outreach copy, contract review, complex reasoning
   → Claude Opus 4.7, GPT-5

Tier 2 (default, balanced)
   → Use for 80% of tasks
   → e.g., agent inner loop, standard generation, classification
   → Claude Sonnet 4.6, GPT-5-mini, Gemini 2.5 Flash

Tier 3 (cheap, fast)
   → Use for high-volume routine tasks
   → e.g., bulk classification, simple summaries
   → GPT-4o-mini, Gemini Flash-Lite, Llama 3.3 70B (self-hosted)

Specialized
   → Use for specific tasks
   → Whisper for STT, ElevenLabs for TTS, Cohere Embed for embeddings,
     o1/R1 for reasoning
```

### Routing logic (the PM's call)

The router decides which tier handles a request. Driven by:
- **Task type** (extracted via cheap classifier)
- **Confidence** (Tier 2 first; if uncertain → Tier 1)
- **User tier** (free users → cheaper; paid users → faster/better)
- **Cost budget** (rate-limit per user/tenant)
- **Latency budget** (real-time UI → faster model)

### Real-world example — Cursor IDE's model routing

Cursor (the AI coding IDE) at peak used:
- GPT-4o for fast autocomplete
- Claude Sonnet for chat / longer reasoning
- Llama for "fast tab" (instant hints)
- Custom model for index/embed
- Now (2026) increasingly Claude Sonnet 4.6 + their own routing

Their power isn't in any one model. It's in the **routing layer.**

---

## Topic 3.4 — The vendor risk you must understand

### Vendor failure modes

1. **Deprecation** — vendor sunsets a model (Anthropic deprecated Claude 1, Claude 2). Your code that depends on `claude-2-1` breaks.
2. **Pricing changes** — vendor raises prices. Your unit economics shift overnight.
3. **Outages** — vendor down. Your AI features down. Customers angry.
4. **Behavior changes** — vendor "improves" model. Your prompts that worked suddenly fail.
5. **Data policy changes** — vendor changes training opt-out terms. You may be forced to migrate.
6. **Geopolitical/regulatory** — US regulator restricts the vendor. EU regulator restricts.

### Mitigation: the multi-vendor abstraction

In 2026, the standard is to abstract above vendor:
- **LiteLLM** (open-source) — single interface, swap providers
- **OpenRouter** — single API, 100+ models
- **Vercel AI SDK** — frontend-friendly abstraction
- **Custom abstraction layer** — many companies build their own

**As AI PM, you push for abstraction.** Engineers will resist (more work, more complexity). Your job is to articulate the cost of NOT abstracting.

### Practical exercise — Vendor risk matrix for Dakshin

For Dakshin, list every vendor dependency:
- LLM (Anthropic? OpenAI? Sarvam?)
- STT (Sarvam? Whisper?)
- TTS (Sarvam? ElevenLabs?)
- Telephony (Bolna)
- Vector DB (Chroma? Pinecone?)

For each: rate vendor risk (1-5) on **deprecation, price, outage, regulation**. Total score. Highest-risk dependencies need abstraction first.

*15 min.*

---

## Topic 3.5 — The model selection decision tree

```
Step 1: What's the task?
   - Generative (long text)? → LLM
   - Classification? → Often a small embedding + classifier
   - Reasoning-heavy? → Reasoning model (o1, R1, Claude Thinking)
   - Code? → Coding-specialized model
   - Multilingual (especially Indian)? → Sarvam or Llama with prompt
   - Embedding? → text-embedding-3-large or Cohere Embed

Step 2: What's the volume?
   - <1K calls/day → don't optimize, use Sonnet/GPT-4o
   - 1K-100K → start routing
   - 100K-10M → multi-tier router mandatory
   - 10M+ → consider self-host for high-volume tasks

Step 3: What's the latency budget?
   - <1s first token → Flash, Haiku, mini variants, or self-host
   - 1-5s → Sonnet, GPT-5
   - 5+s acceptable → Opus, reasoning models, long context

Step 4: What's the privacy requirement?
   - Customer data must NOT leave India → Sovereign (Sarvam, Krutrim) OR self-hosted open model
   - Customer data can transit US → Anthropic, OpenAI, Google
   - Strict no-train (enterprise) → all vendors offer; verify in contract

Step 5: Cost ceiling?
   - <$0.01/call → use cheapest models, cache aggressively
   - <$0.10/call → mid-tier routing
   - >$0.10/call → premium models OK, focus on quality

Output: shortlist of 2-3 models. Run capability test on real prompts.
```

---

## PM checklist — apply this chapter

- [ ] I can name the top 3 models in each of the 4 camps (closed frontier, open, specialized, sovereign)
- [ ] I have rough cost knowledge for the major closed models
- [ ] I understand why hybrid > single-model
- [ ] I can articulate the 6 vendor risks
- [ ] I know LiteLLM / OpenRouter exist as abstraction layers
- [ ] I have run the model-selection decision tree on Dakshin

---

## Self-check questions

1. Name 3 ways a closed-model vendor can break your AI product.
2. When would you pick Llama 3.3 70B (self-hosted) over Claude Sonnet?
3. For an Indian voice product (Hindi/Tamil), what's your STT shortlist? Why?
4. Why is Gemini 2.5 Pro's 2M context window not a free win?
5. What's the difference in PM thinking between "we use GPT-4" and "we use a portfolio"?
6. What's prompt caching and why does it change cost calculations?
7. If you had to recommend one model for a startup that needs reliable tool calling for agents, which? Why?

---

## Common interview questions on this chapter

**Q: "Why would you choose Claude over GPT for a feature?"**
> *Depends on the feature. Claude wins on tool calling reliability for agents and long-context reasoning. GPT wins on multimodal vision (especially OCR-heavy tasks) and structured output reliability. Cost-wise, Claude Sonnet ~3x cheaper than GPT-5 for similar quality. For an agent-heavy product, Claude is my default. For OCR + vision, GPT.*

**Q: "How do you decide between using a vendor API vs self-hosting?"**

> **First, what are these two things?**
> - **Vendor API:** you call Anthropic / OpenAI / Google over the internet, pay per token. Like ordering from Swiggy — somebody else cooks, you just pay.
> - **Self-hosting:** you download an open-weights model (Llama 3.3, Mistral, DeepSeek), run it on your own GPU server in AWS Mumbai or on-prem. Like cooking at home — no markup, but you own the kitchen.
>
> **Decision is per-feature, on 5 factors. Each factor tilts one way:**
>
> 1. **Volume.** Low volume (≤100K calls/month) → vendor API wins (renting a GPU costs ~$1,500/month minimum, vendor charge for that volume might be $300). Very high volume (100M+/month) → self-host wins because the vendor's per-call markup compounds into crores.
>
> 2. **Latency.** Strict latency budget (sub-second voice, real-time UX) → self-host wins because the GPU sits in the same datacenter as your app, no internet round-trip. Flexible latency → vendor API is fine.
>
> 3. **Privacy / data residency.** Strict (healthcare, banking, gov, "data must stay in India") → self-host wins. Standard B2B SaaS → vendor API is fine; their SOC 2 + no-train terms cover most needs.
>
> 4. **Capability.** Frontier tasks (hardest reasoning, novel problems) → vendor API wins because closed frontier models lead open ones by a few months. Routine tasks (bulk classification, simple summaries) → self-host wins because Llama 3.3 70B does these as well as Claude at a fraction of the cost.
>
> 5. **Team capacity.** Small team / no ML engineer → vendor API wins; self-hosting means owning vLLM, GPU monitoring, inference optimization. That's a full-time job. Bigger team with infra/ML eng → self-host becomes viable.
>
> **Why most companies end up hybrid:** you don't pick one for the whole product. You route per task. Hard tasks → Claude API. High-volume routine → self-hosted Llama. PII-heavy layers → self-hosted in India. Specialized (Hindi STT) → Sarvam. That mix is what every mature AI product looks like in 2026.

**Q: "Tell me about vendor lock-in for AI products."**

> **What is lock-in?** Once you've built on Vendor X, switching to Vendor Y becomes so painful that you don't — even when Y is cheaper or better. The vendor knows this and uses it to raise prices, deprecate models, dictate terms.
>
> **For AI products, lock-in shows up in 3 layers — most PMs only see Layer 1:**
>
> **Layer 1 — API surface (the obvious one).** Each vendor has its own SDK, endpoint names, parameters, error types. If your code calls Anthropic in 200 places, switching to OpenAI = rewriting 200 places.
> *Mitigation:* **abstraction layer** (LiteLLM, OpenRouter). Your code calls one function `llm.complete(...)` and the abstraction routes to whichever vendor you pick. Switching = config change, not code rewrite.
>
> **Layer 2 — Prompt design (the hidden one — this bites APMs).** Prompts you tune for Claude often fall apart on GPT or Gemini. Concrete example: you spend 3 weeks tuning a prompt for Claude that produces clean JSON for invoice extraction. CFO says "Anthropic raised prices, switch to GPT-5." You point your code at GPT-5 (abstraction handles that easily)... and the JSON is malformed 30% of the time. The Claude-tuned prompt doesn't work on GPT. Now you need 3 more weeks of prompt engineering just to migrate.
> *Mitigation:* write prompts that work across models from day one. Test on 2 vendors before locking in. Avoid Claude-specific tricks (XML tags, etc.) unless you've verified they degrade gracefully. Maintain a **prompt golden set** that runs on multiple models so you can see quality side-by-side.
>
> **Layer 3 — Ecosystem (the strategic one).** Around each vendor, a tooling ecosystem grows. These tools are best-polished for the dominant vendor.
> - LangSmith (observability) is built by LangChain, optimized for OpenAI/Anthropic — works on open models with rough edges.
> - Anthropic's MCP (Model Context Protocol) works best with Claude.
> - Tool-calling: Claude leads here; if your agents assume Claude-quality tool calling and you switch to a worse model, your agent breaks.
>
> You don't notice this lock-in until you try to leave. Then you find out half your tooling stack assumed that model.
> *Mitigation:* vendor-neutral tooling (Langfuse over LangSmith, self-hosted vector DBs). **Multi-vendor eval pipeline** from day one — same tests run against 2-3 models, so you know your real switching cost before you need to switch.
>
> **The bottom line:** switching cost is real and grows over time. A new feature has zero switching cost. A 2-year-old feature with tuned prompts, vendor-specific tools, and 50 places in code calling the API has massive switching cost. **The senior PM move:** budget abstraction work *before* you have a problem. Most teams build cheap and direct on Day 1, then panic when their vendor raises prices in Month 18 and discover migration takes a quarter. The PM who pushed for LiteLLM in Month 1 looks like a hero in Month 18.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Live model leaderboards & comparisons

1. **Artificial Analysis — model comparison platform**
   - https://artificialanalysis.ai/
   - **Bookmark this.** Live latency/cost/quality comparisons across all major models. Updated continuously.

2. **LMSYS Chatbot Arena**
   - https://chat.lmsys.org/?leaderboard
   - Crowdsourced human preference rankings. Treat as one signal, not the only one.

3. **Hugging Face Open LLM Leaderboard**
   - https://huggingface.co/spaces/HuggingFaceH4/open_llm_leaderboard
   - For open models specifically.

### 🎯 Vendor pricing pages (memorize)

4. **Anthropic API pricing** — https://docs.anthropic.com/en/api/pricing
5. **OpenAI API pricing** — https://openai.com/api/pricing/
6. **Google Gemini pricing** — https://ai.google.dev/pricing
7. **Together AI pricing** (open-model serving) — https://www.together.ai/pricing
8. **Sarvam AI pricing** — https://www.sarvam.ai/

### 🎯 Strategic / industry analysis

9. **Stratechery (Ben Thompson)** on AI economics
   - https://stratechery.com/
   - Search "AI" — multiple essays on frontier model economics.

10. **Sequoia Capital — "Generative AI: A Creative New World"**
    - https://www.sequoiacap.com/article/generative-ai-a-creative-new-world/
    - VC framing of the model landscape.

11. **a16z — "AI Stack Reports"**
    - https://a16z.com/
    - Search AI stack. Annual reports on infra layers.

### 🎯 Multi-vendor abstraction layers

12. **LiteLLM (open source)**
    - https://www.litellm.ai/
    - Standard library for swapping providers.

13. **OpenRouter**
    - https://openrouter.ai/
    - Single API, 100+ models.

14. **Vercel AI SDK**
    - https://sdk.vercel.ai/
    - Frontend-friendly multi-vendor.

### 🎯 Indian / Sovereign AI specifically

15. **Sarvam AI blog**
    - https://www.sarvam.ai/blogs
    - Read on Indian language model strategy.

16. **Swiggy + Sarvam announcement (April 2025)**
    - Search "Swiggy Sarvam voice commerce" — major case study for Dakshin.

### 🎯 Vendor risk reading

17. **"Anthropic deprecates Claude 1" / "Claude 2"** — historical examples of vendor deprecation
    - Search Anthropic deprecation policy.

18. **Hamel Husain — "Lessons from a Failed AI Migration"**
    - https://hamel.dev/blog/posts/llm-migration/
    - When switching models breaks production.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Artificial Analysis platform | 20 min exploring |
| 🔥 First | All major vendor pricing pages | 15 min total |
| 🔥 First | Stratechery — one essay on AI economics | 30 min |
| Day 2 | LMSYS leaderboard + Hugging Face | 15 min |
| Day 2 | Sarvam blog (multilingual strategy) | 30 min |
| Background | LiteLLM docs, OpenRouter docs | 20 min |
