# Chapter 57 — AI Gateways

## The opening question

> *LiteLLM. Portkey. OpenRouter. Helicone. They all sit between my code and the LLM vendors. **What do they actually do, why is "AI gateway" its own architectural layer, and which one do I pick?***

AI gateways are the **single most underrated infra in production AI products in 2026.** They give you cost routing, vendor failover, prompt caching, rate-limit smoothing, observability, semantic caching, and key management — all in one layer. **Skip the gateway and you reinvent half of these from scratch.** This chapter teaches the layer and the choice.

---

## Topic 57.1 — What an AI gateway does

### The mental model

```
   YOUR APP CODE
         │
         ▼
   ┌───────────────────────────────┐
   │   AI GATEWAY                  │
   │   ─────────────────           │
   │   - Vendor routing            │
   │   - Failover                  │
   │   - Cost-based routing        │
   │   - Semantic caching          │
   │   - Rate-limit smoothing      │
   │   - Observability + logging   │
   │   - Key management            │
   │   - Prompt management (some)  │
   └───────┬───────────────────────┘
           │
   ┌───────┴────────────┬───────────┬──────────┐
   ▼                    ▼           ▼          ▼
ANTHROPIC          OPENAI       GOOGLE     SELF-HOST
                                           (vLLM, Together, etc.)
```

Your app doesn't know which vendor is serving the call. Gateway decides. Gateway switches if a vendor fails. Gateway caches identical / semantically-similar requests. **Your app stays simple.**

### The 7 things gateways own

**Mnemonic: SCRIVOK**

> **"Smart routing, Caching, Reliability (failover), Insights (observability), Vendor abstraction, Optimization (cost), Keys"**

| Letter | Capability | What it gives you |
|---|---|---|
| **S** | **S**mart routing | Pick vendor based on cost / latency / capability per call |
| **C** | **C**aching | Exact + semantic cache for repeated queries |
| **R** | **R**eliability | Failover on 429s, 5xx, timeouts |
| **I** | **I**nsights | Per-call logs, latency histograms, cost dashboards |
| **V** | **V**endor abstraction | One API surface (usually OpenAI-compatible) for all vendors |
| **O** | **O**ptimization | Prompt caching, request batching, semantic dedup |
| **K** | **K**ey management | Centralized key rotation, per-team keys, usage limits |

---

## Topic 57.2 — The 4 major gateways

### The mnemonic — **LPOH**

> **"LiteLLM, Portkey, OpenRouter, Helicone"**

| Gateway | Open vs hosted | Strength |
|---|---|---|
| **L**iteLLM | Both (open-source + hosted) | Most popular OSS; vendor-neutral |
| **P**ortkey | Hosted (with OSS components) | Strongest features (semantic cache, governance) |
| **O**penRouter | Hosted | Easiest onboarding; broadest model menu |
| **H**elicone | Hosted (lighter touch) | Best observability-first lightweight option |

### Decision matrix

| Need | Pick |
|---|---|
| Self-host required, OSS | **LiteLLM** (proxy mode) |
| Enterprise governance + semantic caching | **Portkey** |
| 100+ model menu, easy onboarding | **OpenRouter** |
| Simple observability layer, not full gateway | **Helicone** |
| All-in-one with full PM control | **Portkey** |

---

## Topic 57.3 — When (NOT) to use a gateway

### When gateway = mandatory

- Multi-vendor product (Claude + GPT + Llama, switching at runtime)
- High volume (>10K calls/day) — caching pays itself
- Enterprise (need governance, audit, key rotation)
- Cost-sensitive (semantic cache + smart routing = 30-60% savings)

### When gateway = optional

- Single vendor, low volume, prototype phase
- You're already on Bedrock / Vertex / Azure (their multi-vendor abstraction substitutes for gateway)
- Latency-critical realtime (gateway adds 10-50ms; might matter for voice)

### The trap

The trap is **adding a gateway after you have problems.** Migration is annoying — every API call site needs to change. **Adding it Day 1** is cheap; doing it Month 18 takes a quarter.

---

## Tasks for this chapter

- [ ] **Task 57.1** — Memorize SCRIVOK and LPOH. *Time: 15 min.*
- [ ] **Task 57.2** — Estimate gateway-savings for Dakshin: at 100K calls/month with semantic cache hit rate of 20% (typical), what's the saving? Show math. *Time: 20 min.*
- [ ] **Task 57.3** — Try LiteLLM's proxy mode locally. Route one Anthropic call through it. Observe. *Time: 30 min.*
- [ ] **Task 57.4** — Write a 1-page gateway recommendation for Dakshin: which one, why, when to deploy. *Time: 30 min.*

**Total: ~1.5 hours.**

---

## PM checklist

- [ ] I know SCRIVOK — what gateways own.
- [ ] I know LPOH and the strengths.
- [ ] I have a Day 1 gateway recommendation for any new AI product I scope.
- [ ] I track gateway as its own line item in cost forecasts.

---

## Self-check questions

1. SCRIVOK — recite.
2. Why is "add a gateway after we have problems" a trap?
3. When does Bedrock/Vertex substitute for a gateway?
4. Semantic cache vs exact cache — what's the difference?

---

## Common interview questions

**Q: "What's an AI gateway and why do I need one?"**

> *A gateway sits between your app and LLM vendors. It owns SCRIVOK — smart routing, caching, reliability, insights, vendor abstraction, optimization, keys. Concretely: when Anthropic 429s, gateway routes to GPT automatically. When the same query hits twice (semantic cache hit), the second is free. When you want to switch vendors next quarter, you change a config — not 200 call sites in code. Cost savings of 30-60% are typical from caching alone. Skip the gateway and you reimplement half this from scratch — adding an hour of debug pain to every incident.*

**Q: "LiteLLM vs Portkey vs OpenRouter — when each?"**

> *LiteLLM: when you need OSS + self-host (regulated industries, GovCloud). Portkey: when you need enterprise governance — semantic caching at scale, prompt management, audit. OpenRouter: easiest onboarding + broadest model menu — good for product teams that want options without enterprise overhead. For Dakshin, I'd start with LiteLLM (free, OSS, self-host on AWS Mumbai for DPDP). If we cross 1M calls/month, migrate to Portkey for the governance layer.*

---

## CITED RESOURCES

1. LiteLLM — https://www.litellm.ai/
2. Portkey — https://portkey.ai/
3. OpenRouter — https://openrouter.ai/
4. Helicone — https://www.helicone.ai/
5. Anthropic on multi-vendor architecture — https://www.anthropic.com/news
