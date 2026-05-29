# Chapter 5 — AI Hardware & Infrastructure 101

## The opening question

> *Why does my AI vendor pricing change so much? Why is GPU shortage a thing? Why do US sanctions on chips matter for my AI strategy?*

You don't need to design GPUs. But as a senior AI PM, you must understand:
- Why frontier model labs pay $100M+ for compute
- Why H100 → H200 → B200 are all in news cycles
- How GPU economics flow into your per-call cost
- Why open models get cheaper while frontier costs stay flat
- Why China-vs-US chip policy affects your product's pricing

This chapter gets you there in 60 minutes.

---

## Why hardware is a PM problem (the trap)

Every AI PM is tempted to delegate hardware to engineering. **Wrong move.** Hardware decisions ripple directly into the PM's domain:

- **Vendor pricing changes** = your unit economics flip overnight.
- **GPU shortages** = your capacity ceiling drops, your roadmap slips.
- **Chip export policy** = your sovereign-AI strategy lives or dies.
- **Inference optimizations** = the same model can cost 10x more or 10x less depending on how engineering serves it.

If you can't reason about hardware at the PM level, you cede pricing, capacity planning, and vendor negotiation to engineering and finance. **Senior AI PMs own all three.** The bar is fluency, not expertise — you don't design GPUs, but you must know enough to defend a cost forecast in a board meeting.

---

## Topic 5.1 — The GPU stack (what every AI PM should know by name)

### NVIDIA — the 90%+ market dominator

| Generation | Year | Key chip | Use |
|---|---|---|---|
| Hopper | 2022 | H100 (80GB) | Frontier training + inference 2022-2024 |
| Hopper Refresh | 2024 | H200 (141GB) | Higher-memory variant |
| Blackwell | 2024-2025 | B100, B200 | 2.5x H100 performance, current frontier |
| Blackwell Ultra | 2025-2026 | B200 Ultra, GB200 NVL72 | 2026 frontier — 72-GPU "superchip" rack |
| Rubin | 2026-2027 | R100 (announced) | Next gen |

### Beyond NVIDIA

| Vendor | Chip | Strategic position |
|---|---|---|
| **AMD** | MI300X, MI325X | NVIDIA challenger. Higher memory. Slowly closing software gap (ROCm vs CUDA) |
| **Google** | TPU v5e, v5p, v6e (Trillium) | Internal to Google. Powers Gemini training. Available on GCP. |
| **AWS** | Trainium, Inferentia | AWS-only. Trainium for training, Inferentia for inference. |
| **Cerebras** | WSE-3 (wafer-scale) | Specialized for very large training. Not for inference. |
| **Groq** | Custom LPU | Inference-only. **3-10x faster** than GPU on Llama-class models. |
| **Apple** | M-series Silicon (M3, M4, etc.) | Mac local inference (MLX framework) |
| **Huawei** | Ascend (910B, 910C) | China-only due to US sanctions. Increasingly capable. |

### What a PM should know

- **NVIDIA H100/B200** = the price-setter. ~$30K-$40K per chip. Cluster of 8 = ~$300K hardware.
- **GPU shortage** = real. Lead times for H100 in 2023-2024 were 6-12 months. Prices spiked.
- **Inference vs training** = different chips matter. Training needs huge memory + interconnect (B200 cluster). Inference benefits from raw speed (Groq, Inferentia).
- **Apple Silicon** = surprising local-inference power. M3 Ultra runs Llama 70B at ~10 tok/s. Fine for personal use.

---

## Topic 5.2 — Why hardware affects your AI strategy

### 1. Training cost — the moat at the top

Training a frontier model:
- GPT-4: estimated $63M+ in compute (OpenAI claim ~$100M)
- Llama 3.3 70B: estimated $20-40M
- Claude 3.5 (Sonnet): unknown, but in similar range
- Gemini Ultra: estimated $100M+ (Google can absorb)
- DeepSeek V3: $5-6M (claimed) — hugely disruptive

**The 2026 gap:** training a frontier model is a $50-200M check. **Only 5-10 entities globally can write that check.** This concentrates power.

**PM implication:** the foundation models you use are made by very few companies. Vendor risk is real.

### 2. Inference cost — what you pay

Running inference on a model:
- **Capex** (buy GPUs) — $30K-$40K per H100, $40K-$50K per B200
- **Opex** (rent) — Lambda Labs, Hyperbolic, RunPod: $1.50-$2.50/hr for H100, $4-$6/hr for B200
- **Cloud markup** — AWS p4d.24xlarge (8 H100s) ~$32/hr → $4/hr per H100, ~2x markup on bare metal

**Why API prices vary:**
- Anthropic / OpenAI buy GPUs at scale, sell access at margin
- Together AI / Fireworks rent GPUs, sell open-model access
- Direct self-host = no API margin but you pay all the infra

### 3. The China-US chip policy story

US restricts NVIDIA selling top-tier chips (H100, H200, B200) to China.

**Effects:**
- Chinese labs (Alibaba, DeepSeek, Baidu, Moonshot) develop on **Huawei Ascend** or older NVIDIA chips
- DeepSeek's $5-6M training run at frontier quality = proof China is innovating around the constraint
- Chinese open models (Qwen, DeepSeek) flood the market, often free of charge
- US labs respond with proprietary efficiency innovations

**PM implication:** Indian companies have **two hardware paths**:
1. Buy NVIDIA at premium (limited US export support to India)
2. Use cloud (AWS / GCP / Azure India) — vendor lock-in but easy
3. Sovereign hardware — slowly emerging (Cerebras opening India ops, IBM India)

For Dakshin and similar Indian-product roadmaps, **GCP + AWS Mumbai region is the realistic path** for cloud.

---

## Topic 5.3 — Inference architecture (the part PMs need)

### The inference stack

```
User request
   ↓
API Gateway (auth, rate limit)
   ↓
Load balancer
   ↓
Inference server (vLLM, TGI, TensorRT-LLM, sglang)
   ↓
GPU(s) running the model
   ↓
Response → user
```

### Inference servers — the names you'll hear

| Server | Built by | Notes |
|---|---|---|
| **vLLM** | UC Berkeley / community | Open-source, dominant for self-host. PagedAttention for throughput. |
| **TGI (Text Generation Inference)** | Hugging Face | Production-ready. Strong batching. |
| **TensorRT-LLM** | NVIDIA | Vendor-locked, but fastest on NVIDIA. |
| **sglang** | UC Berkeley | Newer, even faster than vLLM in some cases. |
| **Ollama** | Open community | Local-only, Mac-friendly. |
| **MLX** | Apple | Mac M-series local inference. |

**As PM, know vLLM is the default for production self-host.** Engineers will choose between these; you don't pick.

### Inference optimizations (the names matter)

You'll hear these in vendor pitches and engineer conversations:

- **PagedAttention** — efficient memory use during inference. Allows higher throughput per GPU.
- **KV cache** — cache attention computations across tokens. Massive speedup for long contexts.
- **Speculative decoding** — small "draft" model proposes next tokens, big model verifies. ~2x faster.
- **Quantization** — store model weights in 4-bit or 8-bit instead of 16-bit. ~2-4x faster, slight quality loss.
- **Batching** — process multiple requests together. Higher throughput, same latency per request (almost).

**As PM, understand:** these are all levers your eng team has to **trade quality for cost or speed.** Each has a cost.

---

## Topic 5.4 — Hardware strategy for Indian / Sovereign AI

### The Indian context

Indian AI startups (Sarvam, Krutrim, Dhruva) face a hardware reality:
- NVIDIA H100/H200 export to India = approved but expensive
- AWS Mumbai / GCP India = available; data stays in country (mostly)
- Sovereign clouds (Yotta, Ola Krutrim Cloud) = emerging
- Open-model self-host = realistic for inference

### The Indian startup hardware playbook

```
Phase 1 (0-1K users): use vendor APIs (Anthropic, OpenAI)
Phase 2 (1K-100K users): hybrid (vendor APIs + Together/Fireworks for cheap routine)
Phase 3 (100K-10M users): self-host open models + vendor APIs for hard tasks
Phase 4 (10M+ users): own GPUs (cloud or colo) + sovereign infra
```

For **Dakshin**, you're at Phase 1 today. Plan Phase 2-3 for the 12-month roadmap.

### Government push

- **IndiaAI Mission** (₹10,000 crore) — building national AI infrastructure including GPU clusters
- **Bhashini** — government's national language platform; STT/TTS/translation models open-source
- **Compute subsidies** for Indian startups (announced 2024, deployed 2025-2026)

**PM implication:** apply for IndiaAI compute subsidies if you're at scale. Real money on the table.

---

## Topic 5.5 — Vendor evaluation through hardware lens

When a vendor says *"we're 30% cheaper than Anthropic"*, ask:

1. **What hardware are they running?** (Older A100s? H100s? B200s?)
2. **What inference server?** (vLLM with optimizations? Or basic?)
3. **What quantization?** (FP16? FP8? AWQ?)
4. **What's the latency tradeoff?** (P99 latency stable, or spikes?)
5. **What's the throughput cap?** (How many concurrent users before degradation?)

**These questions sound technical. They're actually product/business questions.**

If a vendor is 30% cheaper but uses INT4 quantization and runs on A100s with no optimization, **you're getting worse quality at slightly lower price.** That's not a deal — that's a trap.

---

## PM checklist — apply this chapter

- [ ] I can name the major NVIDIA generations (Hopper → Blackwell → Rubin)
- [ ] I know the rough cost of training a frontier model ($50-200M)
- [ ] I understand the China-US chip policy and its effect on open models
- [ ] I know vLLM, TGI, TensorRT-LLM are inference servers (without needing to set them up)
- [ ] I have a hardware strategy roadmap for Dakshin (Phase 1 → 4)

---

## Self-check questions

1. Why does Anthropic Claude cost more per token than DeepSeek-R1? (Hint: compute economics)
2. What's the difference between training cost and inference cost, and why does it matter for my AI strategy?
3. Why is the H100 → B200 transition a big deal for AI labs?
4. Name 3 inference optimizations that affect cost without changing model.
5. What's the strategic significance of DeepSeek's $5-6M training run claim?
6. Why might an Indian startup self-host on AWS Mumbai vs use Anthropic API?

---

## Common interview questions on this chapter

**Q: "How do GPU economics affect AI product pricing?"**
> *Two layers: training cost (one-time, amortized over all users) and inference cost (per-call, scales with usage). Training is concentrating among a few labs that can afford $100M+ runs. Inference is competitive — vendors compete on $/M tokens. Open models break inference economics by removing the vendor margin. As PM, I track both: vendor API price (for hard tasks) and self-host cost (for routine).*

**Q: "If Anthropic pricing doubles tomorrow, what do you do?"**
> *Three responses, parallel: (1) rate-limit lower-value queries to capped tokens, (2) accelerate self-host migration for routine tasks (probably already in roadmap), (3) communicate to customers honestly. Long-term: this is why we have multi-vendor abstraction (LiteLLM/OpenRouter) — switch providers in code, not in PRD.*

**Q: "Why are Chinese open models so cheap?"**
> *Several factors: (1) lower margin on cloud serving (Together, Fireworks, etc.), (2) China-developed models like DeepSeek demonstrably trained for less ($5-6M for V3), (3) Hopper-class chips with mature optimizations make inference cheap, (4) competitive pressure from many Chinese labs. As PM, take advantage by routing routine tasks to open models hosted on Together / Fireworks / similar.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 The hardware story

1. **Stratechery — "NVIDIA's Innovation Strategy"**
   - https://stratechery.com/
   - Search "NVIDIA" — multiple essays on chip strategy.

2. **SemiAnalysis (Dylan Patel)**
   - https://semianalysis.com/
   - Most authoritative source on AI chip economics. **Subscribe.**

3. **NVIDIA H100 / B200 launch announcements**
   - https://blogs.nvidia.com/
   - Vendor PoV but useful for capability claims.

4. **The Information — "AI Spending"** (multiple articles)
   - https://www.theinformation.com/
   - Detail on which labs are buying how many GPUs.

### 🎯 Inference optimizations

5. **vLLM blog & docs**
   - https://docs.vllm.ai/
   - PagedAttention paper linked. **Bookmark.**

6. **Hugging Face — "Production LLM serving" docs**
   - https://huggingface.co/docs/text-generation-inference/index
   - TGI documentation.

7. **Anthropic engineering blog**
   - https://www.anthropic.com/engineering
   - Search caching, inference for relevant posts.

### 🎯 The China / sovereign AI angle

8. **"DeepSeek V3 / R1 Technical Report"** (paper)
   - https://arxiv.org/abs/2412.19437
   - Read the abstract + cost claims. Don't read the math.

9. **Stratechery on DeepSeek**
   - https://stratechery.com/2025/deepseek-faq/
   - Strategic implications of DeepSeek's cost claims.

10. **MERICS (China research) on AI**
    - https://merics.org/
    - Geopolitics of AI infrastructure.

### 🎯 India-specific

11. **IndiaAI Mission portal**
    - https://www.indiaai.gov.in/
    - Government initiative. Compute subsidies info.

12. **Sarvam AI infrastructure blog**
    - https://www.sarvam.ai/blogs
    - Indian AI infra perspective.

13. **Krutrim Cloud** (Ola)
    - https://krutrim.ai/
    - Sovereign cloud / GPU lease offer.

14. **AWS Mumbai region** docs
    - https://aws.amazon.com/local/india/
    - Data residency for Indian customers.

### 🎯 Optional deep-dive

15. **Latent Space podcast — episodes on AI infra**
    - https://www.latent.space/
    - Search "vLLM," "Groq," "TGI" — multiple deep-dive interviews.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | SemiAnalysis — one recent article on H100/B200 | 30 min |
| 🔥 First | Stratechery DeepSeek FAQ | 30 min |
| Day 2 | vLLM docs intro | 20 min |
| Day 2 | NVIDIA H200/B200 announcements | 20 min |
| Background | IndiaAI Mission overview | 15 min |
| Optional | DeepSeek V3 paper abstract | 15 min |
