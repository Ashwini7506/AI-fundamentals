# Chapter 2 — How LLMs Work (PM Mental Model)

## The opening question

> *I'm a PM, not an ML engineer. What do I actually need to know about how LLMs work to do my job well?*

Enough to: defend a model choice, reason about cost, understand why hallucinations happen, talk to engineers without translation, evaluate a vendor's "we trained our own model" claim.

You don't need transformer math. You need **a working mental model** that survives a senior interview probe. This chapter gives you that.

---

## Topic 2.1 — The 7 things a PM must understand mechanically

### Why this topic exists (the business problem)

In every AI PM interview after Round 1, an engineer or CTO is in the room. They will probe: *"explain attention to me."* *"Why does latency grow with context?"* *"What's a token?"* **They aren't testing if you can do ML.** They're testing whether you can be trusted to make cost / latency / quality tradeoffs — because every AI feature is a series of those tradeoffs, and every wrong tradeoff costs the company real money.

**The trap:** PMs who can't answer get smiled at and quietly down-leveled. Hand-wavy answers ("the model just learns from data") signal you'll defer to engineering on every cost decision. **The mental model in this topic is the minimum bar to own AI features.** No more, no less.

```
            ┌──────────┐    ┌──────────┐    ┌──────────┐
   Text ──► │ TOKENIZE │──► │  MODEL   │──► │  SAMPLE  │──► next token
            └──────────┘    │ (forward │    │ (temp,   │       │
                            │   pass + │    │  top-p)  │       │
                            │attention)│    └──────────┘       │
                            └──────────┘                        │
                                  ▲                             │
                                  └─────── append, repeat ──────┘
```

The 7 mechanical concepts below trace this exact loop. Master them and you can defend any model choice.

### Let me walk you through one prompt — start to finish

Forget the textbook. Picture this: you open claude.ai, type —

> *"Translate this to Hindi: Hi Priya, the meeting is moved to 4 PM tomorrow."*

— and press **Enter**. Three seconds later, you see Hindi. **What actually happened?**

The 7 things every PM should know are just the 7 things that happened in those 3 seconds. I'll explain each one in order.

---

#### Step 1 — Your sentence is chopped into pieces (these pieces are called **TOKENS**)

The model can't read English. It only does math. So before anything else, the system breaks your sentence into chunks and turns each chunk into a number.

A chunk is called a **token**. A token is roughly part of a word. Your sentence above becomes about **20 tokens**.

Useful rule of thumb:
- **1 token ≈ ¾ of an English word**
- So 100 English words ≈ 130 tokens

**The catch for India:** Hindi takes **2–3x more tokens** than English to say the same thing. The tokenizer was built mostly on English text, so "Hindi" is one tidy token, but "नमस्ते" gets chopped into 4–5 little pieces.

**Why this matters for you:**
- API vendors charge **per token**, both for what you send in and what comes out. So a Hindi chatbot costs 2–3x more than the same chatbot in English. Real money if you're targeting India.
- "200K context window" = 200K tokens, **not 200K words.** That's roughly 150K English words OR only 50K Hindi words.
- *(Try it yourself: paste any Hindi sentence into platform.openai.com/tokenizer and watch the count.)*

---

> **🤔 Fun question — what happens if you type in Hinglish?**
>
> *"Bhai kal ka meeting 4 PM kar do, Priya ko bhi bata dena."*
>
> What does the tokenizer do with that?
>
> Two things happen at once:
> - The **English-script Hindi words** ("bhai," "kal," "ka," "kar," "do," "ko," "bhi," "bata," "dena") look like English to the tokenizer — but they're not real English words, so the tokenizer doesn't have a tidy single token for them. It breaks them into smaller pieces ("bh" + "ai", "ba" + "ta"). You burn extra tokens.
> - The **actually-English words** ("meeting," "PM," "Priya") tokenize cleanly.
>
> Net result: Hinglish is **cheaper than Devanagari Hindi** (because at least it's in Latin script the tokenizer kind of understands) but **more expensive than pure English** (because it's wasting tokens on broken-up Hindi words).
>
> **Why this is a PM problem for an Indian product:** most real Indian users don't write pure Hindi *or* pure English — they Hinglish. So your "average call cost" forecast that assumes English will be wrong. **Always estimate cost on real user transcripts, not on clean English samples.** This is the kind of thing a Senior AI PM tests in production before shipping pricing.
>
> *(Try it: paste your own Hinglish WhatsApp message into the OpenAI tokenizer. You'll see the breaks.)*

---

#### Step 2 — Each token is turned into a "meaning fingerprint" (this is an **EMBEDDING**)

A token is just a number — like an ID. The model needs to know what each token *means*. So it converts every token into a long list of numbers (think of it like a fingerprint, ~1500 numbers long). That fingerprint is called an **embedding**.

The cool part: words with **similar meanings get similar fingerprints.** "Hindi," "Tamil," and "Bengali" all sit close together (they're all languages). "Pizza" sits far away.

You don't actively use embeddings in a chat with Claude — it handles them internally. But embeddings power two huge product categories you should know:

1. **Smart search (RAG).** When Notion AI answers a question about your docs, it turns your question into a fingerprint, then finds docs with nearby fingerprints. That's how it finds the right doc without you typing exact keywords.
2. **Recommenders.** Every "find similar X" feature works on embeddings.

**Why this matters for you:**
- The embedding model you pick is a **strategic call.** OpenAI, Cohere, open-source — different costs and different quality on Indian languages.
- **Switching embedding models = re-doing every document you've ever processed.** Real migration cost. Choose carefully the first time.

*(Deep dive on embeddings comes in Unit 3. For now, just remember the word.)*

---

#### Step 3 — The model looks back at every word so far, weighs what's important (this is **ATTENTION**)

Now the model is ready to start writing the Hindi reply. But how does it decide what word to write next?

It uses something called **attention**. Plain-English version:

> *Before writing the next word, the model glances back at every word it's seen so far and asks "how much does each of you matter for what I write next?" Words that matter a lot get heavy weight. Words that don't, get ignored.*

That's it.

When the model is about to translate "Hi Priya," it pays heavy attention to the words **"Translate"** and **"Hindi"** (those define the task) and to **"Priya"** (the actual name). It pays almost no attention to "4 PM tomorrow" — that part is for the next sentence.

**Why this matters for you:**
- Attention is **why models can hold conversations.** Every new word looks back at all earlier words.
- Attention is **expensive — and the cost grows fast.** Doubling your prompt length doesn't double the cost; it can quadruple it. So stuffing huge prompts is brutal on the wallet and on speed.
- Attention is also why **models lose track of stuff buried in the middle of long prompts** (people call it the "lost in the middle" problem). The longer the prompt, the thinner the attention spreads.

---

#### Step 4 — The model writes ONE word at a time, in a loop (this is the **FORWARD PASS**)

This part shocks most PMs: **the model does NOT write the whole answer in one shot.** It writes **one token at a time.**

Here's what's actually happening in those 3 seconds:

```
Step 1: Look at your input → produce next token → "नम"
Step 2: Look at input + "नम" → produce next token → "स्ते"
Step 3: Look at input + "नमस्ते" → produce next token → " प्रिया"
Step 4: ... → ","
Step 5: ... → " कल"
... 50+ more loops until the model says "I'm done."
```

Each loop is called a **forward pass**. The model runs your stuff through billions of internal calculations, every single time, just to produce *one token*. **It does this 50+ times for one short Hindi reply.**

This is why:

- **Latency = how many output tokens × how long each takes.** 500 tokens of output ≈ 5 seconds on Sonnet. 5,000 tokens ≈ 50 seconds.
- That's why ChatGPT and Claude **stream** — they show each token as soon as it's produced, so the user feels the response is fast (~500 ms to the first word) instead of waiting 5 seconds for the whole thing.
- **Batch jobs** (process now, get answer overnight) are **~50% cheaper** than real-time. So if a feature doesn't need instant response (analytics, classification of old records), batch it.

---

#### Step 5 — At every loop, the model gambles between options (this is **SAMPLING**)

Here's the part that breaks most people's mental model: at each loop, the model doesn't pick *one* next token. It produces a **list of options with how likely each one is**. Like this, for the next token after "Hi Priya":

```
"नमस्ते"      → 62% likely
"प्रिया"      → 15%
"हैलो"        → 12%
"नमस्कार"    → 8%
"hi"           → 2%
... thousands more, all tiny ...
```

Then the system has to **pick one.** How it picks is controlled by two settings the PM should know:

- **Temperature.**
  - **Temperature = 0:** always pick the highest-likelihood option. (Always "नमस्ते.") Boring. Predictable.
  - **Temperature = 1:** pick randomly, but weighted by likelihood. Usually "नमस्ते," but sometimes "हैलो."
  - **Temperature = 2:** chaos. Even weird options have a real shot.

- **Top-p.** Top-p just cuts off the long tail of weird options. Top-p = 0.9 means *"only consider options that together make up 90% of the probability — throw out the rest."* Keeps the model from picking junk.

**This is why the same prompt can give you different answers every time.** Not a bug. That's how the dice roll.

**Why this matters for you:**
- **For tasks where you want the right answer** (translation, summary, JSON extraction): **temperature 0 to 0.3.** Stable and predictable.
- **For tasks where you want variety** (writing copy, brainstorming names, marketing ideas): **temperature 0.7 to 1.0.** More creative.
- The API's default is 0.7. **Most production features should be 0, not 0.7.** A lot of "AI is flaky" complaints are just temperature set too high.

---

#### Step 6 — Everything has to fit in a fixed-size box (this is the **CONTEXT WINDOW**)

There's a hard limit on how much text fits into one call. That limit is the **context window**, measured in tokens. Your prompt + the model's reply must both fit in this window combined.

| Model | Context window |
|---|---|
| GPT-4o | 128K tokens |
| Claude Sonnet 4.6 | 200K tokens |
| Claude Opus 4.7 | 200K tokens |
| Gemini 2.5 Pro | 2M tokens |
| Llama 3.3 70B | 128K tokens |

For your translation prompt (20 in + ~80 out = 100 tokens), you're nowhere near the ceiling. But for a chat that's been going for 50 turns, or a feature that stuffs an entire 300-page contract into a single call, the window matters a lot.

**Why this matters for you:**
- The window decides **what's even possible.** Can your feature accept the user's whole codebase? Depends on the window size.
- **The fuller the window, the slower and more expensive every call gets** (because of attention, Step 3).
- "Stuff everything in the prompt" vs "retrieve just the relevant bits (RAG)" is one of the **most common architecture decisions** you'll make as an AI PM. Deep dive in Unit 3.

---

#### Step 7 — What you get back is just text. Don't trust it blindly. (this is the **OUTPUT**)

After 50+ loops, the model produces a special "I'm done" token, and the API returns the final string:

> *"नमस्ते प्रिया, कल मीटिंग 4 बजे शाम को कर दी गई है।"*

That's it. **The model has no idea what it just wrote.** It doesn't "know" Hindi. It just kept picking the most-likely-sounding tokens until it stopped.

This is the most important mental shift of all:

- The output is just a **string of text.** Your code has to parse it. If you expect clean JSON and the model gives you JSON wrapped in fluff, your code crashes.
- **The model has no built-in fact-checker.** If the most-likely-sounding sequence happens to be wrong, you get a confidently wrong answer. That's **hallucination** (covered in Topic 2.2).
- **Structured output** (JSON mode) is an API feature that forces the model to return text matching a schema you define. Use it whenever downstream code needs structured data.

**Why this matters for you:**
- Validating the output is **your product's job**, not the model's. Skip it and your feature breaks.
- "The model said so" is not "it's true." Citations, confidence flags, and graceful "I don't know" responses are how you stay out of an Air Canada–style lawsuit (Topic 2.2).

---

### Zooming out — the whole loop in one picture

```
You type:  "Translate this to Hindi: ..."
              │
              ▼
  ┌──────────────────────────────────────────┐
  │ 1. TOKENIZE → ~20 numbered tokens         │
  │ 2. EMBED → meaning fingerprints           │
  │ 3. Run model with ATTENTION               │
  │ 4. FORWARD PASS produces a list of         │
  │    "next-token options + likelihoods"     │
  │ 5. SAMPLE one (temp, top-p)               │
  │ 6. Append it. Loop back to step 3.        │
  │ 7. Stop when model says "I'm done."       │
  │   (Everything fits in the CONTEXT WINDOW.)│
  └──────────────────────────────────────────┘
              │
              ▼
You see:   "नमस्ते प्रिया, कल मीटिंग..."
```

**Every AI feature you'll ever ship runs this exact loop.** Different models, different prices, different speeds — same loop. Once you have this in your head, every cost / latency / quality conversation gets way easier.

---

### Practical exercise — Trace a single API call mentally

Pick: *"Summarize this email for me"* with a 500-word email.

Walk through:
1. Tokenization: ~700 tokens in (email + prompt + system message)
2. Forward pass: model processes through billions of params
3. Generates output: ~150 tokens
4. Total cost: 700 × $X (input rate) + 150 × $Y (output rate, 3-5x more expensive than input typically)
5. Latency: first token ~500ms, full output ~3 seconds streaming
6. Sampling: temperature 0.3 = mostly deterministic for summarization

*Write this out for one feature you've shipped or want to ship. 15 min.*

---

## Topic 2.2 — Why LLMs hallucinate (mechanically) and what PMs do about it

### Why this is a business problem worth solving

Hallucination isn't a bug — it's a **structural property** of how LLMs work. Pretending otherwise is how Air Canada lost a court case (real precedent, 2024) where its chatbot invented a refund policy the airline was forced to honor. **Every PM shipping an AI feature inherits legal, financial, and trust liability for hallucinations.** This is why Senior AI PM interviews always probe it — the question separates people who treat AI like a magic box from people who treat it like a probabilistic system that needs guardrails.

### The mechanical reason
LLMs don't have facts. They predict next tokens based on patterns in training data. **If the most-likely-token sequence sounds plausible but is wrong → hallucination.** No truth-checker is built in.

### 4 root causes

| Root cause | Mechanism | What PM does |
|---|---|---|
| **Training data gap** | Model didn't see this fact in training | RAG (provide the fact at runtime), or refuse-and-redirect UX |
| **Outdated training cut-off** | Model's training data is from before this fact existed | Always disclose training cut-off date in UX, RAG over recent data |
| **Confident interpolation** | Model fills gaps with plausible-sounding fabrication | Lower temperature, ground in retrieved sources, fact-check pass |
| **Misleading prompt** | User's question itself contains false premise | Prompt design — explicitly handle false-premise cases |

### Mitigation patterns (from product side)

1. **Grounding** — use RAG so the model has the source documents in context
2. **Citation** — force the model to cite where information came from (link to source)
3. **Confidence display** — model returns confidence; UX shows "high/medium/low confidence" or "I'm not sure"
4. **Refusal as feature** — when not confident, say "I don't know" instead of fabricating. Train this behavior in prompts.
5. **Fact-check pass** — second LLM call to verify factual claims in first response

### Real-world case study — Air Canada chatbot lawsuit (2024)

Air Canada's customer service chatbot hallucinated a refund policy. Customer relied on it. Air Canada was forced to pay because the court ruled the chatbot's claim binding. **Hallucination became a legal liability.**

The PM lesson: **Hallucination is a customer trust + legal risk vector.** Not just a quality issue. Senior AI PMs design for this from Day 1.

### Practical exercise — Hallucination audit on your own work

For Daakwala, list 5 types of user queries where hallucination would have:
- Low cost (user just gets minor wrong info)
- High cost (user takes wrong action with real consequence)

For each high-cost case, design the mitigation pattern. *15 min.*

---

## Topic 2.3 — Inference economics (cost, latency, throughput)

### The eternal triangle

```
                 LATENCY
                   /\
                  /  \
                 /    \
                /      \
               /        \
              /          \
             /            \
            /              \
           /________________\
        COST              QUALITY
```

You can optimize 2 of the 3, never all 3 at once.

### Why? (this is the part most PMs never think through)

Each corner of the triangle is fighting against the other two. Let me walk you through each combination, using real models you've heard of.

---

**Combo 1 — Want HIGH QUALITY + LOW LATENCY? You give up CHEAP COST.**

Example: **Claude Opus 4.7.** Top-tier reasoning, fast first-token. But **$15/M input + $75/M output** — easily 25x more expensive than GPT-4o-mini.

Why? To deliver high quality fast, the vendor runs the **biggest model on the fastest GPUs (B200, lots of memory, premium inference servers).** Big model = more parameters to compute per token = more expensive hardware per call. The vendor passes that cost to you.

So: best brains, served fast → premium price. No way around it.

---

**Combo 2 — Want HIGH QUALITY + LOW COST? You give up FAST LATENCY.**

Example: **batch APIs.** Anthropic and OpenAI both offer "batch mode" — you submit work, they process it overnight, you get results back in 24 hours. **50% cheaper** than real-time.

Why? When the vendor doesn't have to answer instantly, they can **pack many users' work onto the same GPU efficiently** (called batching). The GPU runs at 100% utilization instead of sitting idle waiting for the next user. That efficiency is the discount they pass on.

So: top model, cheap, but you wait. Useful for analytics, classifying old records, generating bulk content overnight. Useless for chat.

Same logic applies to **reasoning models (o1, Claude Thinking).** Top-tier quality at moderate cost — but they think for 30+ seconds before answering. Quality + cost, sacrificing latency.

---

**Combo 3 — Want LOW COST + LOW LATENCY? You give up QUALITY.**

Example: **GPT-4o-mini, Gemini Flash-Lite, Haiku 4.5.** Sub-second responses, $0.15/M input. But quality drops noticeably on hard tasks — they hallucinate more, miss nuance, fail on complex reasoning.

Why? These are **smaller models** (fewer parameters) running on cheaper GPUs. Less computation per token = both faster AND cheaper. But fewer parameters = less of the world's knowledge baked in = lower quality on hard tasks.

So: fast and cheap, but not as smart. Fine for simple classification, basic Q&A, low-stakes chat. Wrong tool for legal analysis or medical diagnosis.

---

### The senior PM move

You don't pick one corner of the triangle for your whole product. **You route different tasks to different corners.**

| Task | Corner you want | Model |
|---|---|---|
| User-facing chat reply | Quality + Latency (eat the cost) | Claude Sonnet 4.6 |
| Classifying yesterday's 10K support tickets | Quality + Cost (no rush) | Sonnet **batch API** at 50% off |
| Auto-tagging high-volume blog comments | Latency + Cost (quality flexible) | GPT-4o-mini |
| Hard legal reasoning question | Quality only (slow + expensive OK) | Opus or o1/Thinking |

This is the **model routing** lever from Topic 1.3. Cheap for easy, premium for hard, batch for non-urgent. **That's how production AI products actually keep their economics from blowing up.**

### Real numbers (May 2026, approximate API rates)

| Model | Input ($/M tokens) | Output ($/M tokens) | Context | Speed |
|---|---|---|---|---|
| Claude Opus 4.7 | $15 | $75 | 200K | Slow (~15 tok/s output) |
| Claude Sonnet 4.6 | $3 | $15 | 200K | Fast (~80 tok/s) |
| GPT-5 (full) | ~$10 | ~$50 | ~256K | Medium |
| GPT-4o-mini | $0.15 | $0.60 | 128K | Very fast |
| Gemini 2.5 Pro | $1.25-$2.50 | $10-$15 | 2M | Medium |
| Llama 3.3 70B (self-hosted) | ~$0.50-$1 GPU/hr amortized | — | 128K | Depends on hardware |

### Cost engineering moves (PM levers)

1. **Model routing** — cheap model for easy cases, expensive for hard cases. Route by classification or confidence.
2. **Prompt caching** — Anthropic + OpenAI cache repeated prompt prefixes. Saves ~90% on cached portions.
3. **Output length capping** — set max_tokens. Users rarely need 4K-token responses. Cap at 500.
4. **Batch processing** — non-real-time tasks (analytics, classification) → batch APIs (50% off).
5. **Distillation** — train a small model on the big model's outputs. 10-100x cheaper at inference.
6. **Context compression** — summarize long history; don't re-send full conversation every turn.

### The cost forecast every AI PM must know

**At 1M monthly users with 5 AI calls/user/day:**
- Sonnet baseline: $30K-$80K/month
- With caching + routing: $5K-$15K/month
- Pure Opus on every call: $300K-$1M/month (untenable)

**Senior AI PMs run quarterly cost reviews with Finance.** Cost per call is a product metric.

### Practical exercise — Cost model Dakshin

Estimate Dakshin's cost per call:
- STT (3-min call) — Sarvam pricing or similar
- LLM intent + response — Sonnet baseline
- TTS (2-min response) — Sarvam pricing or ElevenLabs
- Telephony (Bolna)
- Tool calls (catalog lookup, payment)

Total per call. Then: at 100K calls/day, what's monthly cost? At 1M calls/day? What price point makes this profitable?

*30 min. Save in capstone folder.*

---

## Topic 2.4 — Open vs closed models (strategic implications)

### The two camps

| Open (weights public) | Closed (API only) |
|---|---|
| Llama (Meta), Mistral, Qwen (Alibaba), DeepSeek, Phi (Microsoft) | Claude (Anthropic), GPT (OpenAI), Gemini (Google) |
| Run yourself, fine-tune, modify | Use via API, cannot inspect weights |
| Ongoing infrastructure cost | Pay-per-call |
| Privacy: data stays with you | Privacy: vendor's policies (and trust) |
| Quality: catching up but typically slightly behind closed at frontier | Quality: typically leads at frontier |

### Why open matters strategically

1. **Privacy / data residency:** healthcare, finance, gov require on-prem. Open is the only path.
2. **Customization:** fine-tune for domain, voice, language. Closed allows limited fine-tune.
3. **No vendor lock-in:** Anthropic raises prices? Switch.
4. **Cost at scale:** at 100M+ tokens/day, self-hosted often beats API.
5. **Latency control:** colocate model with app, no network round-trip.

### Why closed matters strategically

1. **Best frontier quality** — for the hardest tasks, closed leads.
2. **Zero infra burden** — no GPU lease, no DevOps.
3. **Fast iteration** — vendor releases new model, you switch with one line of code.
4. **Tooling ecosystem** — best observability, structured outputs, tool calling all designed for major closed models.

### The 2026 reality: hybrid

Most production AI products use **both**:
- Closed (Claude/GPT) for hard/strategic tasks
- Open (Llama/Mistral) for high-volume routine tasks

This is your **multi-LLM hybrid router**. Covered in Unit 4.

### Practical exercise — Open-vs-closed audit for Dakshin

For each layer of Dakshin (STT, intent, generation, TTS), decide: open or closed? Why? What's the tradeoff?

*15 min.*

---

## PM checklist — apply this chapter

- [ ] I can explain tokens, embeddings, attention, forward pass, context window, sampling at PM level
- [ ] I know rough API costs for the major models
- [ ] I can map any AI feature onto the cost/latency/quality triangle
- [ ] I understand WHY hallucinations happen mechanically
- [ ] I can articulate when open vs closed models win

---

## Self-check questions

1. Why does the same English sentence cost less than the same Tamil sentence to process?
2. What is "lost in the middle" and why does it matter for long-context products?
3. What's the temperature setting you'd use for: (a) a structured-output JSON extraction, (b) a creative ad copy generator, (c) a customer support chatbot?
4. Why is Output token cost typically 3-5x Input token cost across all major APIs?
5. Name 3 product-side mitigations for hallucination — and why each works mechanically.
6. Why is "switching embedding models" more expensive than "switching LLMs"?
7. When would a 2M-token context window beat RAG? When would RAG beat 2M-token context?

---

## Common interview questions on this chapter

**Q: "Walk me through what happens when a user types a question into a chatbot."**
> *Tokenization → embedding lookup → forward pass through model layers (attention over all prior tokens) → output token sampled (temp/top-p) → repeat until end-of-sequence → response streamed to UI. Total cost = tokens in × input rate + tokens out × output rate. Latency = first-token + (N output tokens × time-per-token).*

**Q: "Why do LLMs hallucinate?"**
> *Mechanically: LLMs predict next tokens from training distribution. If the most-likely-sounding sequence is plausible but factually wrong, the model produces it confidently. Mitigations: ground via RAG, lower temperature, force citations, refusal training, fact-check pass.*

**Q: "How would you decide between Claude and GPT for a feature?"**
> *Compare on (1) capability fit for the task, (2) cost at expected volume, (3) latency budget, (4) ecosystem (tool calling, structured outputs, observability), (5) data residency requirements. Often the answer is "use both with a router" rather than picking one.*

**Q: "Tell me what you know about embeddings."**
> *Vector representations of text. Similar meaning → similar vectors. Foundation of RAG, semantic search, recommendation. Choice of embedding model is strategic — switching costs a full re-embed of all data. Dimensions matter (1536 vs 3072 = cost vs quality).*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Foundational mental models

1. **3Blue1Brown — "But what is a GPT? Visual intro to transformers"** (YouTube)
   - https://www.youtube.com/watch?v=wjZofJX0v4M
   - 30-min visual explanation. **Watch this if you've never seen attention visualized.**

2. **3Blue1Brown — "Attention in transformers, visually explained"** (YouTube)
   - https://www.youtube.com/watch?v=eMlx5fFNoYc
   - The follow-up. Required for the "attention" intuition.

3. **Andrej Karpathy — "Let's build GPT from scratch"** (YouTube, 2 hrs)
   - https://www.youtube.com/watch?v=kCc8FmEb1nY
   - Watch first hour for the conceptual mental model. Skip the code if you don't want.

4. **Sebastian Raschka — "Understanding Large Language Models"** (Magazine of Machine Learning Research)
   - https://magazine.sebastianraschka.com/p/understanding-large-language-models
   - PM-friendly conceptual guide.

### 🎯 Tokenization & embeddings

5. **OpenAI Tokenizer (interactive)**
   - https://platform.openai.com/tokenizer
   - Paste text, see how it tokenizes. **Try Hindi/Tamil — see why Indian languages are 3x more expensive.**

6. **Lilian Weng — "Embeddings: A Brief Survey"**
   - https://lilianweng.github.io/posts/2018-08-12-vae/
   - Foundational. Skip math if you don't want.

### 🎯 Cost & latency economics

7. **Anthropic API pricing**
   - https://docs.anthropic.com/en/api/pricing
   - **Memorize Sonnet + Opus rates. Senior interview material.**

8. **OpenAI API pricing**
   - https://openai.com/api/pricing/
   - Same — memorize at least GPT-5 + GPT-4o-mini rates.

9. **Anthropic prompt caching docs**
   - https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
   - Critical cost lever. Production AI products without prompt caching are leaving 80% savings on the table.

### 🎯 Hallucination & failure modes

10. **Anthropic — "Mapping the mind of a large language model"** (interpretability research)
    - https://www.anthropic.com/research/mapping-mind-language-model
    - Why models hallucinate at the parameter level.

11. **Hamel Husain — "Your AI Product Needs Evals"** (already cited)
    - https://hamel.dev/blog/posts/evals/
    - The Air Canada chatbot case is referenced widely; this article frames the eval response.

12. **Air Canada chatbot ruling** (Reuters / various)
    - Search "Air Canada chatbot Moffatt 2024" — the legal precedent for AI-induced liability.

### 🎯 Open vs closed strategic frame

13. **Stratechery — "The Closed Model Sales Cycle vs Open"**
    - https://stratechery.com/
    - Ben Thompson's writing on open vs closed model economics. Strategic.

14. **Latent Space podcast** — multiple episodes on open vs closed
    - https://www.latent.space/

### 🎯 Hands-on exposure (optional but valuable)

15. **Hugging Face Tokenizer playground**
    - https://huggingface.co/spaces/Xenova/the-tokenizer-playground
    - Try different model tokenizers on the same text.

16. **Cohere — "Embeddings explained"**
    - https://docs.cohere.com/v2/docs/embeddings
    - Plain-English embeddings primer.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | 3Blue1Brown attention video | 30 min |
| 🔥 First | OpenAI Tokenizer (try Hindi/Tamil) | 5 min |
| 🔥 First | Anthropic + OpenAI pricing pages | 15 min |
| Day 2 | Karpathy "Let's build GPT" first hour | 60 min |
| Day 2 | Sebastian Raschka primer | 30 min |
| Background | Lilian Weng embeddings | 30 min |
