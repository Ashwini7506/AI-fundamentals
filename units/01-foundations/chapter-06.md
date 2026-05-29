# Chapter 6 — Reasoning Models (the o1 / R1 paradigm)

## The opening question

> *Why do OpenAI o1, DeepSeek R1, and Claude 4.7 "Thinking" mode cost 5-50x more per call yet are worth it for some tasks? What is "reasoning at inference time" and when do I use it?*

This is a paradigm shift in how AI products are built — and most APMs don't yet understand it. Senior AI PMs do.

---

## Why reasoning models are a PM-level question

Most PMs hear "reasoning model" and think it's an engineering choice. **It's not — it's a product strategy decision.** Reasoning models cost 5-50x more, take 10-60 seconds, and ship genuinely better answers on hard problems. **Three product variables flip with that one decision:** pricing, UX (sync vs async), and which user segment can actually use the feature.

**The trap:** PMs either (a) avoid reasoning entirely because it's expensive — and lose accuracy on tasks where it would have been the right tool, or (b) default to reasoning everywhere and bankrupt the unit economics. **Senior AI PMs route per task.** This chapter teaches the routing logic.

---

## Topic 6.1 — What "reasoning models" actually are

### The classical LLM paradigm

```
Prompt → forward pass → output
```

One pass. Output is the model's first instinct. Fast but shallow.

### The reasoning model paradigm

```
Prompt → internal "thinking" tokens (hidden) → final output
```

The model spends compute generating thousands of internal "thinking" tokens before answering. Like a human stopping to think before speaking. **That thinking is invisible to the user but billed.**

### The intuition (no math)

A classical LLM is asked "What's 247 × 38?" It tries to predict the answer in one shot. Often gets it wrong.

A reasoning model is asked the same. Internally it thinks: *"Let me break this down. 247 × 30 = 7410. 247 × 8 = 1976. Sum: 9386."* Then outputs **"9386."** Almost always correct.

### Models in this paradigm (2026)

| Model | Lab | Notes |
|---|---|---|
| **OpenAI o1, o3, o3-mini** | OpenAI | First to popularize. Hidden thinking tokens. |
| **DeepSeek R1** | DeepSeek | Open-weights. Visible thinking (chain-of-thought). Disrupted pricing. |
| **Claude Sonnet 4.6 / Opus 4.7 with "Thinking"** | Anthropic | Hybrid — same model, optional "thinking" mode. |
| **Gemini 2.5 Pro Thinking** | Google | Similar approach. |
| **Qwen QwQ** | Alibaba | Open-weights reasoning. |

---

## Topic 6.2 — Where reasoning models WIN

Reasoning models dominate on tasks where:

### 1. Multi-step logical chains
- Math problems
- Logic puzzles
- Code debugging (trace through control flow)
- Legal reasoning (apply rules to facts)
- Medical differential diagnosis

### 2. Verification and correction
- "Find the bug in this code"
- "Did this answer correctly cite the source?"
- "Audit this financial statement for errors"

### 3. Complex planning
- Multi-step agent task decomposition
- Long-horizon strategy
- Resource scheduling under constraints

### 4. Self-criticism / iteration
- Drafting then critiquing then improving
- Single-call equivalent of a multi-agent debate

### Real-world example — Code debugging

| Question | Classical LLM (Sonnet) | Reasoning (Sonnet 4.6 Thinking) |
|---|---|---|
| Cost | 1x | 5-10x |
| Time | ~3 sec | ~30-60 sec |
| Accuracy on hard bugs | ~40-60% | ~70-85% |
| Worth it? | For easy bugs, no | For real bugs, yes |

This is why GitHub Copilot's "agent mode" uses reasoning models, while autocomplete uses classical.

---

## Topic 6.3 — Where reasoning models LOSE

Reasoning is **wrong tool** for:

### 1. Latency-sensitive tasks
- Chat where user expects sub-second response
- Real-time autocomplete
- Voice agents (10-60 sec thinking → user hangs up)

### 2. High-volume routine
- Bulk classification
- Simple summarization
- Standard customer support

### 3. Creative tasks
- Writing copy, drafting emails, creative ideation
- Reasoning models are TOO careful, often boring

### 4. When confidence isn't required
- "Give me 3 options for dinner" — no need to think 30 sec

### The cost tradeoff

```
Cost increase (5-50x) makes sense when:
✅ Failure cost is high (legal, medical, financial)
✅ Volume is low (not millions of calls/day)
✅ Latency tolerance exists (user can wait 30+ sec)

Cost increase doesn't justify when:
❌ User-facing chat (UX dies)
❌ High volume (cost explodes)
❌ Creative tasks (overthinking ruins output)
❌ Easy tasks (overkill)
```

---

## Topic 6.4 — How to USE reasoning models in production

### The 4 deployment patterns

#### Pattern 1 — User-triggered "deep mode"

User UI has a toggle: *"Standard mode | Deep think (slower)"*. User chooses.

**Examples:**
- Claude.ai's "Extended thinking" toggle
- ChatGPT's "Reason" model selector
- Cursor's "Agent mode" vs autocomplete

**PM design rules:**
- Default OFF (most users prefer fast)
- Show estimated wait time
- Show "thinking" animation (manage perception)

#### Pattern 2 — Auto-routing by task complexity

Cheap classifier decides: easy → classical, hard → reasoning. User doesn't see the routing.

**Examples:**
- Cursor — autocomplete uses fast model, "fix this bug" uses reasoning
- Some legal AI tools — classify query → easy goes to fast model, hard goes to o1

**PM design rules:**
- Classifier accuracy = product quality (false negatives → wrong tool used)
- Eval the routing layer separately
- Cost ceiling on reasoning calls (rate limit)

#### Pattern 3 — Critic / verifier role

Classical model drafts → reasoning model critiques → classical model finalizes.

**Examples:**
- Multi-agent eval (drafter + critic pattern)
- Code review systems (drafter writes, reasoner reviews)

**PM design rules:**
- 2-3x cost of single classical call (worth it for high-stakes)
- Latency adds up (sequential chain)
- Show critique to user (transparency builds trust)

#### Pattern 4 — Background task

Reasoning happens async. User sees pending state, gets result later.

**Examples:**
- "Generate a weekly report" — runs overnight, available morning
- Compass commission audit — runs after hours, results in inbox

**PM design rules:**
- Set expectations on UX ("estimated 5-10 min")
- Allow cancellation
- Notify completion (email, push, in-app)

---

## Topic 6.5 — DeepSeek R1 and the open reasoning revolution

DeepSeek released **R1** (open-weights reasoning model) in early 2025. This was a **major industry event**.

### Why it mattered

1. **Quality:** R1 matched or beat o1 on math, coding, scientific reasoning benchmarks
2. **Cost:** ~30x cheaper at inference (~$0.55/M input, $2.19/M output vs OpenAI o1's ~$15/M input)
3. **Open weights:** anyone could self-host
4. **Visible thinking:** unlike o1, R1's chain-of-thought is exposed (debugging easier)

### Industry response

- OpenAI dropped o1 prices (within weeks)
- Anthropic released "Thinking" mode in Sonnet 4.6
- Google accelerated Gemini Thinking
- Open ecosystem flooded with R1 distillations (R1-distilled-Llama-70B, etc.)

### PM implications

**For your product strategy:**
- Reasoning is **now affordable for routine high-stakes use**
- You can self-host R1 for sensitive use cases (legal, medical, finance) where data residency matters
- Vendor lock-in on reasoning was real (only OpenAI had o1) — now it's broken

### Practical exercise — Reasoning audit for Dakshin

For Dakshin, identify 3 use cases where reasoning would help vs hurt:

| Use case | Help / hurt | Why |
|---|---|---|
| User asks "show me cheapest rice" | ? | ? |
| User says "I want to send ₹5000 to my son in Mumbai" | ? | ? |
| Agent decides which UPI app to use for a payment | ? | ? |
| Agent debugs a failed payment | ? | ? |
| Agent generates a casual chat response | ? | ? |

*15 min. Fill in.*

---

## Topic 6.6 — The strategic question every AI PM must answer

> *In your product, how do you decide reasoning vs classical for each AI call?*

Three options, ranked by sophistication:

### Option A — All classical (default)
Use Claude Sonnet / GPT-4o for everything. Simple. Cheap.
**Best for:** early-stage products, standard SaaS use cases, when reasoning isn't worth the cost.

### Option B — Classical + reasoning toggle for users
Add a "deep think" toggle. Power users opt in for hard tasks.
**Best for:** developer tools, prosumer apps, products where users have varied needs.

### Option C — Auto-routing
Classifier decides per-call. Invisible to user.
**Best for:** mature products with eval discipline. Required for products at scale where cost matters.

**The senior AI PM call:** start at A, plan for B/C as scale demands. **Don't over-engineer Option C from Day 1.**

---

## PM checklist — apply this chapter

- [ ] I can name 5 reasoning models in 2026
- [ ] I know the cost differential (5-50x) of reasoning vs classical
- [ ] I can describe 4 deployment patterns (user toggle, auto-routing, critic, background)
- [ ] I understand DeepSeek R1's strategic significance
- [ ] I have decided Dakshin's reasoning strategy

---

## Self-check questions

1. Why is Claude Sonnet 4.6 "Thinking" mode 5-10x more expensive per call?
2. Give 3 use cases where reasoning models LOSE to classical.
3. How do auto-routed reasoning systems decide which model to use?
4. Why was DeepSeek R1 a major industry event?
5. For an Indian voice product like Dakshin, would you use reasoning? When?
6. What's the difference between "chain-of-thought prompting" (classical) and "reasoning models"?

---

## Common interview questions on this chapter

**Q: "When would you use o1 / Claude Thinking over Claude Sonnet?"**
> *When (1) failure cost is high (legal/medical/financial), (2) latency tolerance exists, (3) volume is low. Concrete example: bug detection in code review = reasoning. Autocomplete suggestions = classical. Same product (a coding tool), different routing per surface.*

**Q: "What's the strategic significance of DeepSeek R1?"**
> *Three things: (1) broke vendor lock-in on reasoning (only OpenAI had o1), (2) collapsed reasoning costs by ~30x, (3) proved Chinese labs can ship frontier-class models. Made reasoning a viable production tool, not just a research curiosity. PM implication: reasoning becomes an affordable lever for high-stakes use cases that previously couldn't justify the cost.*

**Q: "How do you decide between adding reasoning vs adding more eval / RAG / fine-tuning?"**
> *Reasoning fixes problems where the model needs to think harder. RAG fixes problems where the model needs more facts. Fine-tuning fixes problems where the model needs different style/domain. Eval fixes problems where you don't know if the model is right. They're not substitutes — they target different failure modes. Senior PM picks based on specific symptoms in production.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Foundational

1. **OpenAI — "Introducing OpenAI o1"**
   - https://openai.com/o1/
   - Original o1 announcement.

2. **OpenAI — "o1 system card"**
   - https://cdn.openai.com/o1-system-card.pdf
   - Capabilities + safety analysis. PM-relevant.

3. **DeepSeek — R1 paper**
   - https://arxiv.org/abs/2501.12948
   - "DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning"
   - Read abstract + intro + cost section.

4. **Anthropic — "Extended thinking"** documentation
   - https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking
   - How to use Claude Thinking in production.

### 🎯 Strategic analysis

5. **Stratechery — DeepSeek FAQ**
   - https://stratechery.com/2025/deepseek-faq/
   - Strategic framing of R1's industry impact.

6. **Latent Space — DeepSeek deep dive**
   - https://www.latent.space/
   - Search DeepSeek R1.

7. **Sequoia — "The Reasoning Renaissance"**
   - https://www.sequoiacap.com/
   - VC framing of reasoning model commercialization.

### 🎯 Practical

8. **Anthropic — "Building agents with extended thinking"**
   - https://www.anthropic.com/engineering
   - How agents leverage reasoning models specifically.

9. **OpenAI — "Reasoning best practices"**
   - https://platform.openai.com/docs/guides/reasoning-best-practices
   - When to use o-series vs GPT.

10. **Hugging Face — open reasoning models**
    - https://huggingface.co/collections/
    - Search "reasoning" — many R1 distillations.

### 🎯 Eval for reasoning

11. **Hamel Husain — eval on reasoning models**
    - https://hamel.dev/
    - Special considerations for reasoning eval.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | OpenAI o1 announcement page | 15 min |
| 🔥 First | Stratechery DeepSeek FAQ | 30 min |
| 🔥 First | Anthropic Extended Thinking docs | 30 min |
| Day 2 | DeepSeek R1 paper (abstract + intro only) | 20 min |
| Day 2 | OpenAI reasoning best practices | 15 min |
| Background | Latent Space podcast on DeepSeek | 60 min |
