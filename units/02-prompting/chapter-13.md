# Chapter 13 — APIs Deep Dive

## The opening question

> *I know how to call `claude.messages.create(...)`. What about streaming, realtime, batch, files, vision, prompt caching? Each one unlocks a different product UX. Which API surface should I use for which feature, and what does the PM own at this layer?*

This is the chapter that turns "I can call an LLM" into "I can pick the right API for the right product." **The API surface defines the UX you can ship.** A non-streaming API forces a "wait 5 seconds, see everything at once" UX. A realtime API lets you ship a sub-second voice agent. A batch API lets you process 1M support tickets overnight at half-cost. **Different APIs, different products.** This chapter teaches you to reason about them like a senior PM.

---

## Why APIs are a PM problem (the trap of treating them as eng-only)

Every PM has heard "engineering will figure out the API." Wrong attitude. The API surface determines:

- **UX feel** (streaming → snappy; non-streaming → "wait staring at spinner")
- **Cost economics** (batch → 50% cheaper; realtime → premium)
- **Latency budget** (realtime API → <500 ms first audio; standard API → 1-3 sec first token)
- **What's even buildable** (without files API, no document upload UX; without vision, no screenshot agents)

A PM who can't tell streaming from non-streaming, or doesn't know batch APIs exist, ships features that are 2x more expensive AND feel slower than competitors. **API literacy is product literacy in 2026.**

---

## Topic 13.1 — The 8 API surfaces every PM should know

### The mnemonic — **STAR-FCVR**

> **"Steady Talkers Always Reach Far, Carrying Vital Records."**

| Letter | API surface | One-liner |
|---|---|---|
| **S** | **S**tandard (sync) | One request, one full response |
| **T** | s**T**reaming | Tokens stream out as generated (SSE/WebSocket) |
| **A** | b**A**tch | Submit many, get results 24h later, ~50% cheaper |
| **R** | **R**ealtime | Bidirectional voice/audio (sub-second) |
| **F** | **F**iles | Upload PDFs, images, large blobs, model reads them |
| **C** | prompt **C**aching | Cache repeated preamble; pay 10% on cached tokens |
| **V** | **V**ision | Image inputs alongside text |
| **R** | structu**R**ed outputs | Schema-enforced JSON (no parse failures) |

Eight surfaces. Each has a specific use case. Mix them per feature.

---

### Surface 1 — Standard (sync) API

**What it is.** The default. `claude.messages.create({...})`. You send a prompt, wait, get the full response back as one chunk.

**When it wins.** Internal tools, batch-y workflows where 5-10 second latency is fine, simple integrations.

**When it loses.** User-facing chat (looks frozen), voice (can't), anything where streaming would visibly improve UX.

**Cost.** Standard rate. No discount, no premium.

**Code shape (Anthropic):**
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Translate to Hindi: ..."}]
)
print(response.content[0].text)  # full response, one block
```

---

### Surface 2 — Streaming (SSE / WebSocket)

**What it is.** The model emits tokens one at a time, and the API streams them to your client as they're generated. Server-Sent Events (SSE) is the standard transport.

**When it wins.** Any user-facing chat. Reduces *perceived* latency from 3 seconds to ~500 ms (first token), even though total time is unchanged.

**Concrete example.** ChatGPT's signature "typing word-by-word" UX is streaming. Without it, ChatGPT would feel like a search engine. With it, it feels like a person.

**Code shape (Anthropic):**
```python
with client.messages.stream(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "..."}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

**The PM trap.** Streaming **doesn't reduce total latency** — only first-token latency. If your downstream code needs the full response (e.g., parse JSON), streaming adds complexity without speed benefit. Use it for **user-facing surfaces**, not for code that consumes structured output.

---

### Surface 3 — Batch API

**What it is.** Submit a queue of requests. Vendor processes when capacity is free (within 24 hours typically). You poll for results. **~50% cheaper than standard.**

**When it wins.** Anything not-real-time at scale: nightly report generation, classifying historical records, generating bulk content, scoring 1M support tickets, embedding entire document corpora.

**Concrete example.** OutX's daily SEO agent that audits 30 URLs/day → batch API at $0.075/M instead of $0.15/M = pays for itself in a week.

**Code shape (OpenAI batch):**
```python
batch = client.batches.create(
    input_file_id=file.id,  # JSONL of requests
    endpoint="/v1/chat/completions",
    completion_window="24h"
)
# poll for completion, then download results
```

**Vendor support 2026:** Anthropic, OpenAI, Google all offer batch. Standard 50% discount.

**PM rule of thumb.** *"If a feature can wait an hour, can it wait 24? Yes? Batch it. 50% off."*

---

### Surface 4 — Realtime API (the voice game-changer)

**What it is.** Bidirectional audio streaming. You send audio chunks; model returns audio chunks. **No separate STT → LLM → TTS pipeline.** OpenAI's Realtime API + Anthropic's equivalent in 2026.

**When it wins.** Voice agents. Speech-to-speech. Sub-second response feel.

**Why it matters for Dakshin.** Without realtime API, voice agents need a 3-step pipeline: Sarvam STT → Claude → Sarvam TTS. Each layer adds 200-500 ms. Total: ~1.5 sec budget = barely feels real. **With realtime API**, the model handles audio in/out natively, ~300 ms end-to-end. Feels conversational, not robotic.

**The 2026 caveat.** Realtime APIs are more expensive ($0.06/min input audio + $0.24/min output as of mid-2026 for OpenAI). Premium pricing for premium UX.

**Architecture decision for Dakshin.** Hybrid: Realtime API for the voice loop, but tool calls + structured intent extraction can route through Sonnet on standard API to keep tool reliability. Deep dive: Unit 8 Ch 58 (Voice Stack).

---

### Surface 5 — Files API

**What it is.** Upload large files (PDFs, images, audio) once. Reference them by file ID in subsequent calls. Avoids re-uploading the same 50-page contract on every turn.

**When it wins.** Document agents (legal, contracts, academic), screenshot-heavy workflows, audio transcription pipelines.

**Vendor support.** Anthropic Files API (2025), OpenAI Files API. Both work the same: upload once, reference by ID.

**The PM trap.** Files API has retention limits (Anthropic: 90 days default). Don't assume eternal storage. For permanent reference data, store on your own infrastructure and re-upload as needed.

---

### Surface 6 — Prompt Caching (the cost lever)

**What it is.** Mark a stable preamble (system prompt + tool definitions + few-shots) as cacheable. The vendor stores the processed version. Subsequent calls with the same preamble pay **only 10%** of the cached portion's cost.

**When it wins.** Any production agent with a long stable system prompt. Without caching, every call pays full cost on the same preamble. With caching, the preamble is effectively free after the first call.

**Concrete example.** Dakshin's system prompt is 2,000 tokens (persona + tool descriptions + few-shots). Without caching: 2,000 input tokens × $3/M × 1M calls/month = **$6,000/month** just for the preamble. With caching: 2,000 × $0.30/M × 1M = **$600/month**. **You save $5,400/month from one config flag.**

**Code shape (Anthropic):**
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    system=[
        {
            "type": "text",
            "text": LONG_SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"}  # ← this
        }
    ],
    messages=[...]
)
```

**The 2026 rule.** *"If your system prompt is stable across calls and longer than 1,024 tokens, you should be using prompt caching. Period. No excuses."* Senior AI PMs verify this in every production system they inherit.

---

### Surface 7 — Vision API

**What it is.** Send images (URLs or base64) alongside text. Model processes both.

**When it wins.** OCR, screenshot understanding (for agent UIs), visual Q&A, document parsing, chart/diagram reading, accessibility (alt-text generation).

**Vendor support 2026.** Claude Sonnet 4.6, GPT-4o, GPT-5, Gemini 2.5 Pro all support vision input. Quality varies — Gemini leads on long-context vision (entire PDFs as images), Claude leads on UI-screenshot reasoning (agent grounding).

**Code shape (Anthropic):**
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    messages=[{
        "role": "user",
        "content": [
            {"type": "image", "source": {"type": "base64", "data": img_base64}},
            {"type": "text", "text": "What does this screenshot show?"}
        ]
    }]
)
```

**PM cost trap.** **Vision tokens cost more than text tokens.** A 4K screenshot can cost 2,000+ tokens to process. At scale, vision spend dwarfs text spend. Always estimate cost per image at p50 and p95 sizes.

---

### Surface 8 — Structured Outputs (the format-drift fix)

**What it is.** Force the model to return JSON matching a schema you provide. The vendor enforces it via constrained decoding — the model literally cannot emit invalid JSON.

**When it wins.** Anywhere downstream code parses output. Eliminates the format-drift failure mode (POOR-CHRP) entirely.

**Vendor support 2026.**
- OpenAI: `response_format: {type: "json_schema", schema: {...}, strict: true}`
- Anthropic: tool-call mode (define a tool with the schema you want; force tool use)
- Together AI / Fireworks: support via grammar-constrained decoding

**Code shape (OpenAI strict):**
```python
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[...],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "extraction",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "intent": {"type": "string", "enum": ["set_alarm", "send_msg", "pay"]},
                    "params": {"type": "object"}
                },
                "required": ["intent", "params"]
            }
        }
    }
)
# guaranteed valid JSON matching the schema
```

**The deeper option — structured generation libraries.** Outlines, Instructor, Guidance go even further: they work with any model (including open-source self-hosted) and enforce schemas via grammar-constrained sampling. **Recommended when:** you self-host AND need guaranteed structured output. Covered in Ch 9 (extended) and Unit 5.

---

## Topic 13.2 — Decision matrix: which API for which feature

### The mnemonic — **AURA-CD**

> **"Audience, Urgency, Risk, Action — Cost, Data."**

For each feature, score 1-5:

| Letter | Dimension | What it pushes toward |
|---|---|---|
| **A** | **A**udience | User-facing → streaming/realtime. Internal → standard fine. |
| **U** | **U**rgency | Real-time UX → realtime/streaming. Can wait → batch. |
| **R** | **R**isk of malformed output | High → structured outputs mandatory. |
| **A** | **A**ction (single vs multi-modal) | Files/vision/realtime if non-text. |
| **C** | **C**ost sensitivity | High volume cost-pressure → caching + batch + structured (no retry waste). |
| **D** | **D**ata size | Large docs/images → files API. |

### The skeletal scorecard

```
FEATURE: ____________________________

A Audience (1=internal, 5=user-facing)        ___ / 5
U Urgency (1=overnight ok, 5=sub-sec)         ___ / 5
R Risk of malformed output (1=low, 5=high)    ___ / 5
A Action type (1=text-only, 5=audio/vision)   ___ / 5
C Cost sensitivity (1=low, 5=high)            ___ / 5
D Data size (1=small, 5=huge files)           ___ / 5

API STACK (compose):
[ ] Standard (default)
[ ] Streaming        ← if Audience ≥ 4
[ ] Realtime         ← if Urgency = 5 AND Action = 5 (audio)
[ ] Batch            ← if Urgency ≤ 2
[ ] Files            ← if Data ≥ 4
[ ] Caching          ← if system prompt ≥ 1K tokens (almost always)
[ ] Vision           ← if Action involves images
[ ] Structured       ← if Risk ≥ 3 (almost always for agents)

DEALBREAKERS HIT? _____________________________________
RECOMMENDED API STACK: ________________________________
```

### Worked example — Dakshin features

| Feature | A | U | R | A | C | D | Stack |
|---|---|---|---|---|---|---|---|
| Voice conversation loop | 5 | 5 | 4 | 5 (audio) | 4 | 1 | **Realtime + Streaming + Caching + Structured** |
| Bulk classify 1M call transcripts | 1 | 1 | 4 | 1 | 5 | 1 | **Batch + Caching + Structured** |
| User uploads PDF receipt → extract details | 5 | 3 | 5 | 3 (vision) | 3 | 4 | **Files + Vision + Structured + Streaming for reply** |
| Generate Diwali campaign content for 50 city variants | 1 | 1 | 2 | 1 | 5 | 1 | **Batch + Caching** |
| Tool call inside voice loop (set_alarm) | 5 | 5 | 5 | 1 | 4 | 1 | **Standard (sync) + Caching + Structured** (route off realtime for tool calls) |

**Notice:** real Dakshin product uses 5+ API surfaces composed. **Composition is the senior PM skill.** Knowing each surface in isolation isn't enough — knowing which ones to mix is.

---

## Topic 13.3 — Rate limiting, quotas, and the engineering surface

### The concept

Every API has rate limits — tokens-per-minute (TPM), requests-per-minute (RPM), tier-based caps. **Hitting them is a production incident.** PM doesn't write the rate-limit handler, but PM owns the *budget* and *capacity planning* that determines whether you'll hit them.

### The 4 PM-relevant variables

**Mnemonic:** **TRPC**

| Letter | Variable | What you do |
|---|---|---|
| **T** | **T**ier | What tier are we on with each vendor? Higher tier = higher caps. |
| **R** | **R**eserved capacity | Some vendors offer reserved throughput (provisioned capacity) at premium price. |
| **P** | **P**eak demand | What's our p95 RPM at peak? (Diwali, product launch, viral moment.) |
| **C** | **C**ontingency | What's our fallback if vendor rate-limits us? (Different vendor? Queue? Degraded UX?) |

### The decision

If your peak RPM > 50% of vendor cap, you're at risk. Options:
- **Move up a tier** (call vendor sales, often automated).
- **Provision reserved capacity** (Anthropic Provisioned Throughput, Bedrock equivalents).
- **Multi-vendor failover** (LiteLLM/Portkey routes to OpenAI when Anthropic 429s).

Deep dive: Unit 8 Ch 56 (Multi-Provider Architecture) + Unit 8 Ch 57 (AI Gateways).

---

## Topic 13.4 — SDKs vs raw HTTP (a small but important call)

**SDKs** (`pip install anthropic`, `npm install openai`) wrap the raw HTTP API in idiomatic code. **Raw HTTP** = `curl` / `fetch` to vendor endpoints directly.

**Use SDKs when:**
- Building production code in supported languages (Python, TS, Go, Java).
- You want vendor-tracked breaking changes flagged for you.

**Use raw HTTP when:**
- Building in an unsupported language.
- You need exotic features the SDK lags on.
- You're proxying through your own gateway and don't want SDK-level retries / auth in the way.

**The neutral path: AI Gateways** (LiteLLM, Portkey) speak standard OpenAI-compatible HTTP and route to any vendor. Your code calls one gateway endpoint; gateway picks the vendor. Best of both worlds. Covered in Unit 8 Ch 57.

---

## Tasks for this chapter

- [ ] **Task 13.1** — Memorize STAR-FCVR (8 API surfaces) and AURA-CD (decision dimensions). Flashcards. *Time: 20 min.*
- [ ] **Task 13.2** — For each of Dakshin's planned features (voice loop, file upload, bulk content gen, tool calls), score with AURA-CD and pick the API stack. Document. *Time: 45 min.*
- [ ] **Task 13.3** — Calculate prompt-caching savings for Dakshin: assume 2K-token system prompt + 100K calls/month on Sonnet. Show the math, dollars saved per month. *Time: 15 min.*
- [ ] **Task 13.4** — For your current product (or OutX), audit which API surfaces are in use today. Identify 2 surfaces you should add. *Time: 30 min.*
- [ ] **Task 13.5** — Stretch: read Anthropic's prompt caching docs. Update your Dakshin system prompt with explicit cache_control markers on the stable portions. *Time: 30 min.*

**Total chapter time: ~2.5 hours.** Output: API plan as Section 7 of your Day-3 deliverable (added to the existing 6 sections).

---

## PM checklist — apply this chapter

- [ ] I can name STAR-FCVR (8 API surfaces) and one use case per surface.
- [ ] I can score features with AURA-CD and pick the right API stack.
- [ ] I know prompt caching saves ~90% on stable preamble; I've calculated savings for my product.
- [ ] I know the difference between streaming and realtime APIs (not the same thing).
- [ ] I have a rate-limit / capacity contingency plan for my product's peak demand.

---

## Self-check questions

1. Streaming API vs realtime API — what's the difference and when do you use each?
2. Why is batch API 50% cheaper? When CAN'T you use it?
3. Walk me through prompt caching economics for a 5K-token system prompt at 1M calls/month.
4. Files API vs putting a PDF in every prompt — when is each right?
5. Structured outputs vs JSON in prompt — why is the structured outputs API surface strictly better?
6. For Dakshin's voice loop, walk me through the API stack you'd use.
7. What's TRPC and why does the PM care about rate limits?

---

## Common interview questions on this chapter

**Q: "Walk me through the API decisions for a voice agent product."**

> *Multiple API surfaces composed. **Voice loop** = Realtime API for sub-second audio in/out (OpenAI Realtime or Anthropic equivalent in 2026). **Tool calls** within the voice loop route off realtime to a standard sync API on Sonnet 4.6 — better tool-call reliability, structured-outputs API enforces JSON. **System prompt** is 2K tokens stable preamble with prompt caching enabled (saves ~90%). **For document features** (user uploads receipt) we use Files API + Vision + Structured outputs. **For bulk content generation** (Diwali campaign variants for 50 cities) we use Batch API at 50% off. So a single product uses 5 API surfaces, each chosen for a specific feature surface. Most APMs default to "standard sync API everywhere" — that ships features at 2x cost and slower UX than they need.*

**Q: "What's prompt caching and why should every production AI product use it?"**

> *Vendors store the processed version of a stable preamble after the first call. Subsequent calls with the same preamble pay only ~10% of cached-portion cost. For a typical production agent with 2K-token system prompt running 1M calls/month, that's $5,400/month savings. Two production rules: (1) if your system prompt is over 1K tokens AND stable across calls, you must enable caching — there's no reason not to. (2) Maintain prompt stability — fragmenting the system prompt (e.g., adding per-user context at the front) breaks the cache. Put per-user variables at the END of the prompt, after the cached prefix.*

**Q: "Tell me about a time you saved money on AI infra without changing the model."**

> *(Have a real example.) Generic structure: identify a feature that was on standard sync + no caching → migrate to batch (if non-realtime) or add prompt caching. Concrete: at OutX, the SEO Agent ran 30 URL audits daily on standard API. Migrated to batch API + prompt caching on the 1.5K-token system prompt. Cost dropped from ~$X/month to ~$X/2 with no quality change. Senior PM signal: I had the API surface in my head before the migration discussion, so the decision took one meeting, not three.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Vendor docs (memorize at least one of each)

1. **Anthropic API reference**
   - https://docs.anthropic.com/en/api/overview

2. **Anthropic streaming**
   - https://docs.anthropic.com/en/api/streaming

3. **Anthropic batch API**
   - https://docs.anthropic.com/en/api/messages-batches

4. **Anthropic prompt caching**
   - https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
   - **Required reading.** Skip if you've already read it from Ch 2.

5. **Anthropic Files API**
   - https://docs.anthropic.com/en/api/files-create

6. **OpenAI Realtime API**
   - https://platform.openai.com/docs/guides/realtime
   - Game-changer for voice. Read end-to-end.

7. **OpenAI Batch API**
   - https://platform.openai.com/docs/guides/batch

8. **OpenAI Structured Outputs**
   - https://platform.openai.com/docs/guides/structured-outputs

9. **OpenAI Files**
   - https://platform.openai.com/docs/api-reference/files

### 🎯 Practitioner deep-dives

10. **Latent Space — "OpenAI Realtime API" episode**
    - https://www.latent.space/
    - Search "Realtime."

11. **Anthropic engineering — caching in production**
    - https://www.anthropic.com/news (search "caching")

12. **Eugene Yan — "Patterns for Building LLM-based Systems"**
    - https://eugeneyan.com/writing/llm-patterns/
    - Streaming + structured output sections.

### 🎯 Multi-vendor / gateway angle

13. **LiteLLM docs** — https://docs.litellm.ai/
14. **Portkey** — https://portkey.ai/
15. **OpenRouter** — https://openrouter.ai/

### 🎯 For voice agents specifically

16. **Pipecat** — https://github.com/pipecat-ai/pipecat
17. **LiveKit Agents** — https://docs.livekit.io/agents/
18. **Vapi** — https://docs.vapi.ai/

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 Day 3 | Anthropic API reference (overview + streaming) | 45 min |
| 🔥 Day 3 | OpenAI Realtime API guide | 30 min |
| 🔥 Day 3 | Anthropic prompt caching docs (re-read) | 20 min |
| Day 3 | OpenAI Structured Outputs guide | 20 min |
| Background | LiteLLM + Portkey docs (one each) | 30 min total |
| Background | Pipecat readme | 20 min |
