# Chapter 38 — On-Device & Edge AI

## The opening question

> *Apple Intelligence runs models on the iPhone. Qualcomm AI Stack puts inference on Android. Google Gemini Nano lives in Pixel. **Why does AI run on the device, not the cloud?** When does it win, when does it lose, and what does the PM own?*

On-device AI is the **privacy + latency frontier.** It's why Apple can ship "AI on your iPhone, your data never leaves" and why Dakshin's hybrid architecture works at all. **For any consumer AI product in 2026, on-device is no longer optional to consider** — privacy regulations and user expectations both demand it. This chapter teaches the platform layer.

---

## Why on-device matters for PMs

Three pressures push toward on-device:

1. **Privacy.** *"Your data never leaves the device"* is the marketing line. Real users care. EU AI Act + DPDP + GDPR all reward on-device.
2. **Latency.** No network round-trip. <100 ms responses.
3. **Cost.** No API call. Effectively free at the unit level.

But on-device has hard trade-offs:

- **Capability ceiling.** On-device models are 1-8B params; cloud frontier is 100-2T. Quality gap is real.
- **Battery / heat.** Inference drains battery; users notice.
- **Storage.** A 4GB model takes up real space on the device.
- **Hardware fragmentation.** iPhone 13 ≠ iPhone 16; Pixel 6 ≠ Pixel 9.

PM owns the **hybrid decision:** what runs on-device, what falls back to cloud, what's blocked entirely on certain devices.

---

## Topic 38.1 — The 4 platforms

### The mnemonic — **AQAG**

> **"Apple, Qualcomm, Android (AICore), Gemini Nano"**

| Platform | Vendor | Reach |
|---|---|---|
| **A**pple Intelligence | Apple | iPhone 15 Pro+, iPad M-series, Mac M-series |
| **Q**ualcomm AI Stack | Qualcomm | Snapdragon 8 Gen 3+ Android phones (most premium Android) |
| **A**ndroid AICore | Google | Android 14+ devices with NPU |
| **G**emini Nano | Google | Pixel 8 Pro+, integrated into AICore |

### The capability matrix

| Feature | Apple | Qualcomm | AICore | Gemini Nano |
|---|---|---|---|---|
| On-device LLM | ⭐⭐⭐⭐ (Apple's 3B) | ⭐⭐⭐⭐ (Llama 3.2 3B) | ⭐⭐⭐⭐ (Gemini Nano) | ⭐⭐⭐⭐ |
| On-device image gen | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| On-device speech | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Developer SDK access | ⭐⭐⭐⭐⭐ (Foundation Models API) | ⭐⭐⭐⭐ (QNN SDK) | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Hybrid cloud fallback | ⭐⭐⭐⭐⭐ (Private Cloud Compute) | ⭐⭐⭐ (BYO) | ⭐⭐⭐⭐ (Vertex fallback) | ⭐⭐⭐⭐ |
| India device penetration | ⭐⭐ (premium iPhones only) | ⭐⭐⭐⭐ (broad Android) | ⭐⭐⭐ | ⭐⭐ |

---

## Topic 38.2 — When on-device wins

### The mnemonic — **PLST**

> **"Privacy, Latency, Scale-cost, Token-volume"** — score 1-5; high = on-device wins more.

| Letter | Axis | Question |
|---|---|---|
| **P** | **P**rivacy sensitivity | Does the data benefit from never leaving the device? |
| **L** | **L**atency budget | Need sub-100ms? |
| **S** | **S**cale-cost concern | High-volume usage that would otherwise rack up API bills? |
| **T** | **T**ask simplicity | Can an 8B model handle the task? |

### Decision rules

```
PLST sum 16-20 → on-device first. Cloud as fallback.
PLST sum 10-15 → hybrid. Default to on-device; escalate to cloud for hard cases.
PLST sum  4-9  → cloud first. On-device not worth the complexity.
```

Plus: **device reach.** If your target users have low-end Android (entry-level Snapdragon, no NPU), on-device might not be available. PM owns the device-fragmentation matrix.

---

## Topic 38.3 — The hybrid pattern (the senior PM move)

Real products don't pick "all on-device" or "all cloud." They route per task.

### The hybrid architecture

```
   ┌────────────────────────────────────────────────────────┐
   │   ON-DEVICE                                            │
   │   ┌────────────────────────────────────────────────┐   │
   │   │  Easy / private / latency-critical:            │   │
   │   │   - Voice intent extraction                    │   │
   │   │   - Simple Q&A                                 │   │
   │   │   - PII redaction before any cloud call        │   │
   │   │   - Quick suggestions                          │   │
   │   └────────────────────────────────────────────────┘   │
   │                          │                             │
   │                          │ if intent is hard           │
   │                          ▼                             │
   │   ┌────────────────────────────────────────────────┐   │
   │   │  CLOUD FALLBACK                                │   │
   │   │   - Complex reasoning                          │   │
   │   │   - Long-form generation                       │   │
   │   │   - Tool calls that require server-side state  │   │
   │   └────────────────────────────────────────────────┘   │
   └────────────────────────────────────────────────────────┘
```

**Apple's "Private Cloud Compute"** is the cleanest example: most stays on-device; when the model can't handle it, it escalates to a privacy-preserving cloud (Apple-controlled, no logs).

### What you do for Dakshin

- **On-device:** voice → text (Sarvam-style local STT), simple intent classification, PII redaction.
- **Cloud:** complex reasoning, tool calls (UPI, WhatsApp), commerce search.
- **Routing logic:** PM-defined; engineering implements.

This is exactly the hybrid LLM router from Unit 1 Ch 3, applied to device + cloud.

---

## Tasks for this chapter

- [ ] **Task 38.1** — Memorize AQAG and PLST. *Time: 15 min.*
- [ ] **Task 38.2** — Score PLST for 3 Dakshin features (voice intent, UPI payment confirm, casual chat). Decide which run on-device, which cloud. Document. *Time: 30 min.*
- [ ] **Task 38.3** — Read Apple's Foundation Models framework docs OR Qualcomm AI Stack overview. Understand what's available to ship today. *Time: 45 min.*
- [ ] **Task 38.4** — Sketch a hybrid routing diagram for Dakshin's full feature set. *Time: 30 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know AQAG (4 platforms) and reach of each.
- [ ] I score PLST before recommending on-device.
- [ ] I have a hybrid routing plan, not a binary cloud-or-device decision.
- [ ] I've audited device penetration for my target user base.

---

## Self-check questions

1. Why does on-device matter — name 3 reasons.
2. AQAG — name the 4 platforms and reach.
3. PLST — recite and explain.
4. What's the hybrid pattern? Where does each task land?
5. Why is "on-device only" usually wrong?

---

## Common interview questions

**Q: "How would you decide what runs on-device for a consumer AI product?"**

> *Score PLST: privacy sensitivity, latency needs, scale-cost concern, task simplicity. Then map device reach for the target user base — premium iPhone vs entry-level Android = very different on-device capability. The senior call is hybrid: easy/private/fast tasks on-device (voice intent extraction, PII redaction, simple suggestions); hard/complex tasks escalate to cloud (multi-step reasoning, search, tool calls). Apple's Private Cloud Compute model is the gold standard — most stays on-device, escalation happens to a privacy-preserving cloud. For Dakshin, voice intent extraction stays on-device; UPI payment + commerce search go cloud. PM owns the routing rules; engineering implements.*

---

## CITED RESOURCES

1. Apple Intelligence + Foundation Models framework — https://developer.apple.com/apple-intelligence/
2. Qualcomm AI Stack — https://www.qualcomm.com/products/technology/artificial-intelligence/qualcomm-ai-stack
3. Android AICore — https://developer.android.com/ai/aicore
4. Gemini Nano — https://ai.google.dev/gemini-api/docs/models/gemini#gemini-nano
5. Apple Private Cloud Compute — https://security.apple.com/blog/private-cloud-compute/
