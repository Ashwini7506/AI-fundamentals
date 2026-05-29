# Chapter 58 — Voice & Realtime AI Stack

## The opening question

> *Dakshin is voice-first. So is Sarvam-Swiggy. So are 10K customer-support deployments. **What's actually in a production voice agent stack — Pipecat, LiveKit, Vapi, Bolna — and how do PMs reason about latency, vendor mix, and Indian telephony?***

This is the chapter for any voice-first product. **The voice stack is its own discipline** because voice has constraints (sub-2-second latency, audio quality, telephony) that text-only AI doesn't. Get the stack right and Dakshin feels like a person. Get it wrong and it feels like a 2010 IVR.

---

## Topic 58.1 — The voice agent stack (5 layers)

### The mnemonic — **TASTE-T**

> **"Telephony, ASR, Smart-LLM, TTS, Echo / VAD, Tools"**

```
   ┌────────────────────────────────────────────────────────────┐
   │  USER (phone or web/app)                                   │
   │       ▲              │                                     │
   │       │ audio out    │ audio in                            │
   │       │              ▼                                     │
   │  T  ─ TELEPHONY (Bolna, Twilio, Plivo, Exotel, LiveKit)    │
   │       │              │                                     │
   │       │              ▼                                     │
   │  E  ─ ECHO / VAD (cancel echo, detect end-of-utterance)    │
   │       │              │                                     │
   │       │              ▼                                     │
   │  A  ─ ASR / STT (Sarvam, Whisper, Deepgram, AssemblyAI)    │
   │       │              │                                     │
   │       │              ▼                                     │
   │  S  ─ SMART-LLM (Claude, GPT, Sarvam-M)                    │
   │       │              │                                     │
   │       │              ▼                                     │
   │  T  ─ TOOLS (Ch 10) — set_alarm, upi_pay, ...              │
   │       │              │                                     │
   │       │              ▼                                     │
   │  T  ─ TTS (ElevenLabs, Sarvam, OpenAI TTS, Cartesia)       │
   │       │              │                                     │
   │       └──── audio ───┘                                     │
   └────────────────────────────────────────────────────────────┘
```

Or — using **realtime APIs** — Smart-LLM + ASR + TTS collapse into one provider (OpenAI Realtime API):

```
   T → E → REALTIME (audio in / audio out, native) → Tools
```

Two architectures, different trade-offs. PM picks per product.

---

## Topic 58.2 — The latency budget (the hard constraint)

For voice to feel real, end-to-end ≤ ~2 seconds.

```
T  Telephony ingress    ~50-150 ms
E  VAD detect end       ~200-400 ms
A  ASR                  ~200-500 ms (streaming)
S  Smart-LLM first tok  ~300-800 ms
   LLM streams to TTS   concurrent
T  TTS first audio      ~200-400 ms
T  Telephony egress     ~50-150 ms
                        ────────────────
                        ~1,000-2,400 ms
```

**Realtime API collapses the middle 3 layers** into ~300-600 ms total — game-changer for voice UX.

### What you do as PM

Own the **per-layer latency budget**. Document it. Track p50 and p99 in production. **Voice that crosses 3 sec p99 = users hang up.**

---

## Topic 58.3 — The 4 frameworks

### The mnemonic — **PLVB**

> **"Pipecat, LiveKit, Vapi, Bolna"**

| Framework | Approach | Best for |
|---|---|---|
| **P**ipecat | Open-source, Python, composable | Custom production stacks; max control |
| **L**iveKit Agents | Open-source + cloud, multi-language | WebRTC-native, great for app/web voice |
| **V**api | Hosted SaaS | Fastest onboarding; managed |
| **B**olna | Indian-market focused | Indian telephony + multilingual support |

For Dakshin specifically, **Bolna + Sarvam + Claude Sonnet** is the canonical stack. Voice on the phone (Bolna), Indian-language STT/TTS (Sarvam), reasoning (Claude).

---

## Topic 58.4 — Indian telephony specifically

### What's different about India

- **Voice still beats chat** for older users.
- **Code-switching** (Hinglish, Tanglish) is the norm, not the exception.
- **Background noise** in homes (kitchen, kids, traffic).
- **Telephony providers** — Bolna, Exotel, Plivo dominate India; Twilio less so.
- **DPDP compliance** — call recordings need consent + retention rules.

### The Indian voice stack defaults

| Layer | Recommended for India |
|---|---|
| Telephony | Bolna (India-native) or Exotel |
| ASR | Sarvam ASR (best Hindi/Tamil/Bengali) or Bhashini |
| LLM | Claude Sonnet 4.6 (tool reliability) |
| TTS | Sarvam TTS or Bhashini TTS |
| Framework | Pipecat (custom) or Bolna (managed for India) |

---

## Tasks for this chapter

- [ ] **Task 58.1** — Memorize TASTE-T and PLVB. *Time: 15 min.*
- [ ] **Task 58.2** — Build a per-layer latency budget for Dakshin. Document target p50 and p99 for each layer. *Time: 30 min.*
- [ ] **Task 58.3** — Decide Dakshin's stack: framework + ASR + TTS + LLM + telephony provider. Document and justify. *Time: 30 min.*
- [ ] **Task 58.4** — Read Pipecat repo + Bolna docs + Sarvam ASR docs. *Time: 60 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know TASTE-T and what each layer adds in latency.
- [ ] I know PLVB and which framework wins per scenario.
- [ ] I have a per-layer latency budget for any voice product I PM.
- [ ] I know the Indian-default stack (Bolna + Sarvam + Claude).

---

## Self-check questions

1. TASTE-T — recite.
2. What's the 2-second budget — name each layer's contribution.
3. When does realtime API beat the modular stack?
4. PLVB — name each and one strength.
5. Why is Bolna the default for India over Twilio?

---

## Common interview questions

**Q: "Walk me through the architecture of an Indian voice agent."**

> *Five layers: telephony (Bolna for India — handles inbound/outbound calls, supports Hindi voice quality, DPDP-compliant recordings), VAD/echo cancellation, ASR (Sarvam — best for Hindi/Tamil/Bengali), reasoning LLM (Claude Sonnet 4.6 — tool reliability for the action layer), TTS (Sarvam or ElevenLabs for natural voice). Latency budget: under 2 seconds p99 end-to-end. The realtime API alternative collapses ASR + LLM + TTS into one provider but loses Sarvam's Indian-language quality. So for Dakshin: modular stack with Bolna + Sarvam + Claude, eat the latency tax for the language quality.*

---

## CITED RESOURCES

1. Pipecat — https://github.com/pipecat-ai/pipecat
2. LiveKit Agents — https://docs.livekit.io/agents/
3. Vapi — https://docs.vapi.ai/
4. Bolna — https://www.bolna.dev/
5. Sarvam ASR + TTS — https://docs.sarvam.ai/
6. Bhashini — https://bhashini.gov.in/
7. OpenAI Realtime API — https://platform.openai.com/docs/guides/realtime
