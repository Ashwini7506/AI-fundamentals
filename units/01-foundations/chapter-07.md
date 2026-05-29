# Chapter 7 — Multimodal Models (vision, audio, video)

## The opening question

> *AI used to mean text. Now it's images, voice, video. What does multimodal actually unlock? Where do I use it in MY product? When does it fail spectacularly?*

Multimodal is the second-biggest 2024-2026 paradigm shift (after reasoning). Senior AI PMs need to understand it not as "AI for images" but as a **product capability change** that opens entirely new product categories.

---

## Why multimodal is a category-creating PM bet

Multimodal is not "AI for images." It's the **product capability shift that opened entirely new categories** — voice agents (Daakwala, Sarvam-Swiggy), document AI (Reducto, Klarity), generative media (Midjourney, Sora), screenshot-grounded agents (Claude Computer Use). **None of these existed as products in 2022.** All are billion-dollar categories in 2026.

**Why this matters for your career:** PMs who understand multimodal as a *capability layer* (vision + voice + video each unlocking different product surfaces) get hired into category-creating roles. PMs who treat multimodal as "we'll add image upload" miss the bet entirely.

**The trap:** treating multimodal as a feature add. It's a stack — STT + LLM + TTS for voice, vision encoder + LLM for image, etc. Each layer has its own latency, cost, and failure mode. **Owning the stack is the PM job.**

```
   YOUR PRODUCT
       │
   ┌───┴───┐──── Voice  ──► STT → LLM → TTS
   │ MULTI │──── Vision ──► Image encoder → LLM
   │ MODAL │──── Video  ──► Frame extract → LLM (or generative model)
   │ STACK │──── Doc    ──► OCR → LLM → structured output
   └───────┘──── Multi  ──► Combined modalities → multimodal LLM
```

---

## Topic 7.1 — What "multimodal" actually means

### Modalities = sensory inputs

| Modality | Examples |
|---|---|
| **Text** | Words, code, structured data |
| **Image** | Photos, screenshots, diagrams, charts, OCR scans |
| **Audio** | Voice (speech), music, sound effects, environmental |
| **Video** | YouTube, surveillance, demos, screen recordings |

### Multimodal models can handle multiple modalities

A truly multimodal model can:
- Take text + image as input → output text or image
- Take voice → output voice
- Take text → output image or video
- Take video → output text description

### The 2026 multimodal landscape

| Model | Modalities supported |
|---|---|
| **GPT-4o** | Text, image, audio (in/out), some video understanding |
| **Claude Sonnet 4.6 / Opus 4.7** | Text, image (very strong OCR + vision reasoning) |
| **Gemini 2.5 Pro** | Text, image, audio, video (strongest all-around) |
| **Sora (OpenAI)** | Text → video |
| **Veo 3 (Google)** | Text → video |
| **Suno, Udio** | Text → music |
| **ElevenLabs v3** | Voice cloning, TTS, voice changer |
| **Whisper v3 (OpenAI)** | Audio → text (STT, 99 languages) |
| **Sarvam ASR / TTS** | Indian language voice |

---

## Topic 7.2 — The 5 multimodal product categories

### Category 1 — Voice agents (the Daakwala / Sarvam category)

**User flow:** voice in → AI understands → AI responds via voice

**Examples:**
- Daakwala (your project)
- Swiggy + Sarvam voice ordering
- ElevenLabs Conversational AI
- OpenAI Voice Mode

**Stack:**
- STT (speech → text): Whisper, Sarvam ASR, Deepgram
- LLM (reasoning): any LLM
- TTS (text → speech): ElevenLabs, Sarvam TTS, Google TTS

**Latency budget:** under 2 seconds end-to-end for "feels real"
- STT: ~200-500 ms
- LLM: ~500-1500 ms (streaming)
- TTS: ~200-500 ms

**PM challenges:**
- Latency stack-up (each layer adds delay)
- Multilingual quality varies hugely (English >> Hindi >> Tamil >> regional)
- Voice cloning ethical concerns
- Background noise handling

### Category 2 — Vision-enabled assistants

**User flow:** photo in → AI understands → text answer

**Examples:**
- Be My Eyes (visual help for blind users)
- Apple Visual Intelligence
- Snapchat AI lens
- Doc parsing (DocuSign, etc.)
- ChatGPT vision mode

**Stack:**
- Vision encoder (built into multimodal LLM, not separate)
- LLM with vision capability (GPT-4o, Claude Sonnet, Gemini 2.5 Pro)

**Latency:** ~2-5 seconds per image

**PM challenges:**
- Image quality variance (glare, blur, low-light)
- OCR errors (Hindi/regional script accuracy still weak)
- Hallucination of details not in image (especially counting objects)
- Privacy (images often contain PII)

### Category 3 — Generative media (image, video, music)

**User flow:** text or reference → AI generates new artifact

**Examples:**
- Midjourney, DALL-E 3, Stable Diffusion (image)
- Sora, Runway Gen-3, Veo 3 (video)
- Suno, Udio (music)
- ElevenLabs (voice cloning)

**Stack:**
- Diffusion or transformer model specialized per modality
- Often hosted via API; some open-weights (Flux, Stable Diffusion)

**Latency:** 5-60 seconds per image; minutes for video

**PM challenges:**
- Cost (10-100x text generation cost per call)
- Quality variance per prompt — iteration UX is critical
- IP / copyright (training on copyrighted media)
- Deepfake / fraud risk
- Watermarking expectations

### Category 4 — Document AI (vision + structured extraction)

**User flow:** document/PDF → AI extracts structured data

**Examples:**
- Reducto (PDF extraction)
- Klarity (legal docs)
- Mindee (receipts, invoices)
- Glean for documents

**Stack:**
- OCR (vision encoder)
- LLM with structured output
- Validation pipeline

**PM challenges:**
- Edge cases (handwritten, multi-language, rotated)
- Schema drift (every customer's invoice format is different)
- Auditability (which fields came from where in the document)

### Category 5 — Multi-input agents

**User flow:** mix of text + image + voice in → AI takes multi-step action

**Examples:**
- Notion AI when you upload a screenshot + ask question
- Cursor IDE with image + code
- Claude with file uploads + chat

**Stack:**
- Multimodal LLM
- Tool use across modalities

**PM challenges:**
- UX for multi-input (how does user know what's accepted?)
- Eval (modality combinations explode test space)
- Cost (vision tokens cost more than text)

---

## Topic 7.3 — Vision models — what PM should know

### How vision-LLMs work (intuition only)

Image is encoded into "image tokens" (similar to text tokens but for visual patches). These are fed into the same LLM context as text tokens. **Model treats image and text the same way.**

This means:
- **Image tokens cost more than text tokens** (a single image ≈ 500-2000 image tokens depending on resolution)
- **Long images = high cost** (4K screenshot can cost $0.50+ per call)
- **Image quality affects output quality** (blurry, low-res = bad results)

### Vision capabilities by 2026 model

| Capability | Best 2026 model |
|---|---|
| OCR (English) | Claude Sonnet 4.6, GPT-4o |
| OCR (Hindi/Tamil/regional) | Gemini 2.5 Pro (slight edge), Sarvam (specialized) |
| Chart/diagram understanding | Gemini 2.5 Pro, Claude Sonnet 4.6 |
| UI screenshot understanding (for agents) | Claude Sonnet 4.6 (strong agent grounding) |
| Counting objects accurately | All struggle. Claim 70-80% accuracy. Don't trust for inventory. |
| Reading handwriting | Gemini 2.5 Pro (best). Still error-prone. |
| Identifying people | All vendors **refuse this** by policy. |

### Vision failure modes

1. **Hallucinated details** — model "sees" things not in image
2. **Counting errors** — bad at counting beyond ~5 objects
3. **Spatial reasoning** — left/right confusion, distance estimation poor
4. **OCR errors** in non-English scripts
5. **Privacy** — model may pick up PII (faces, license plates) you didn't intend

---

## Topic 7.4 — Voice / audio — what PM should know

### Voice stack components

```
USER VOICE
   ↓
[ASR / STT]  ← speech-to-text
   ↓
[Optional: VAD]  ← voice activity detection (when user stops talking)
   ↓
[LLM]  ← reasoning
   ↓
[TTS]  ← text-to-speech
   ↓
USER HEARS
```

### Capability tradeoffs

| Layer | Quality leader 2026 | Cost-effective | Multilingual leader (Indian) |
|---|---|---|---|
| **STT** | Whisper v3, Deepgram Nova-3 | Whisper open-source | Sarvam ASR |
| **TTS** | ElevenLabs v3 | OpenAI TTS, Google TTS | Sarvam TTS, Bhashini |
| **End-to-end voice** | OpenAI Voice Mode, ElevenLabs Conversational AI | Pipecat with open models | Sarvam Conversational AI |

### Latency budget (the hard constraint)

For voice to feel "real" (not phone-tree), end-to-end ≤ 2 seconds:

| Layer | Budget |
|---|---|
| User finishes speaking | 0 ms |
| VAD detects end | 200-500 ms |
| STT completes | 200-500 ms |
| LLM first token | 300-800 ms |
| LLM streams to TTS | concurrent |
| TTS first audio out | 200-500 ms |
| **Total** | **~1500 ms target** |

If any layer slows, user experiences awkward dead air. **PM owns the latency budget across stack.**

### Voice failure modes

1. **STT errors** in noisy environments, regional accents, low-bandwidth phones
2. **Code-switching failure** (user mixes Hindi + English mid-sentence — common in India)
3. **Domain vocabulary gaps** (medical terms, brand names, place names)
4. **TTS unnaturalness** in low-resource languages
5. **Latency spikes** breaking conversation flow

---

## Topic 7.5 — Video models — emerging category

### State of the art (May 2026)

- **Sora (OpenAI)** — text → 60-sec video, photorealistic, expensive
- **Veo 3 (Google)** — competitive with Sora
- **Runway Gen-3** — accessible, fast, lower quality
- **Kling, Hailuo (Chinese)** — strong, often free or cheap
- **Open-weights:** none yet match closed at frontier

### Use cases shipping today

- Marketing video generation (instead of stock footage)
- Personalized video messages (e.g., HeyGen for sales outreach)
- Training video drafts
- Synthetic video data for training other AI models

### What PM should know

- **Cost is huge** — $0.50-$5 per minute of video generation
- **Length is limited** — 60 sec typical, longer is research grade
- **IP risk is real** — using these in customer-facing without legal review = risk
- **Watermarking is becoming legally required** in many jurisdictions

### When to use video AI in product

- **Marketing/personalization** — yes (manageable risk, clear ROI)
- **User-facing creative tools** — yes (give users creative power)
- **Content moderation** — yes (analyze video for safety)
- **Replacing stock footage** — yes (cheaper at scale)
- **Anything requiring factual accuracy** — no (video models hallucinate visually)

---

## Topic 7.6 — The Indian / vernacular multimodal opportunity

This is **directly relevant to Dakshin.**

### Why India is special for multimodal

1. **Voice-first culture** — older generations prefer voice over text
2. **Regional language fragmentation** — 22 official languages, 100+ widely spoken
3. **Code-switching norm** — Hinglish, Tanglish, Banglish in everyday speech
4. **Low-end phones still common** — feature phones, 2G/3G connectivity
5. **Visual literacy lower than text in some segments** — voice + simple UI wins

### Why this is your wedge

Big Western models (Whisper, ElevenLabs) are not optimized for Indian languages. **Specialized Indian models (Sarvam, Bhashini) win on quality but lose on capability vs frontier.**

The 2026 reality:
- **Sarvam** is shipping Indian-language voice with Swiggy (April 2025 announcement)
- **Bhashini** is government-backed open infrastructure
- **Krutrim** is Ola's bet
- **Frontier vendors (OpenAI, Anthropic, Google)** are slowly improving but lag local players in vernacular voice

**For Dakshin, your strategic call:**
- Use Sarvam / Bhashini for STT/TTS (best quality + cost in vernacular)
- Use Claude/GPT for reasoning (better than local LLMs for complex tasks)
- Use prompts with instructions in English but model outputs in target language

This is your **multilingual hybrid stack.**

---

## PM checklist — apply this chapter

- [ ] I can name the 4 modalities and the strongest model in each
- [ ] I understand voice stack latency budget (target <2 sec end-to-end)
- [ ] I know vision models' main failure modes (counting, hallucination, OCR in non-English)
- [ ] I have a multimodal stack design for Dakshin (STT, LLM, TTS, vendor per layer)
- [ ] I understand video AI is emerging but expensive and limited

---

## Self-check questions

1. Why does a 4K screenshot cost more to process than 500 words of text?
2. What's the end-to-end latency budget for "feels-real" voice agent? Walk through layers.
3. Why is vision-counting unreliable beyond ~5 objects?
4. For an Indian product, why might you use Sarvam STT instead of Whisper?
5. Name 3 multimodal failure modes that have product-design implications.
6. What's the strategic significance of Sarvam + Swiggy partnership for the Dakshin thesis?

---

## Common interview questions on this chapter

**Q: "How would you build a multimodal product for Indian users?"**
> *Specific example: voice-first commerce. STT layer = Sarvam/Bhashini for accuracy on Hindi/Tamil/etc. LLM = Claude Sonnet for reasoning (English prompts, output in target language). TTS = Sarvam/ElevenLabs for natural voice. Latency budget = <2 sec end-to-end. Code-switching support is non-negotiable for Indian users. Eval = per-language quality metrics + per-region accent eval.*

**Q: "When does multimodal AI fail?"**
> *Three big failure modes: (1) latency stacks up (voice agent with each layer adding 500ms = unusable), (2) hallucination of details not in image (counting errors, fake citations), (3) modality mismatch (model trained on Western faces failing on Indian faces). PM mitigation: per-modality eval, latency budget enforcement, fallback flows to human or simpler UI.*

**Q: "Why might you use a specialized voice model over GPT-4o?"**
> *Two reasons: cost and language quality. Specialized models like Sarvam ASR for Indian languages are 10x cheaper than GPT-4o on per-call basis AND have higher accuracy on Hindi/Tamil/Bengali. GPT-4o is generalist; vernacular Indian languages are not its strength. As PM, I route by language: English → GPT-4o, Indian languages → Sarvam.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Vision

1. **Anthropic — "Vision capabilities" docs**
   - https://docs.anthropic.com/en/docs/build-with-claude/vision
   - Practical guide for vision use.

2. **OpenAI — "Image understanding"**
   - https://platform.openai.com/docs/guides/vision
   - GPT-4o vision capabilities.

3. **Gemini — "Multimodal capabilities"**
   - https://ai.google.dev/gemini-api/docs/vision
   - Strongest multi-modality 2026.

### 🎯 Voice

4. **OpenAI Whisper paper / repo**
   - https://github.com/openai/whisper
   - Foundational STT.

5. **ElevenLabs blog**
   - https://elevenlabs.io/blog
   - Voice quality leadership.

6. **Sarvam AI documentation**
   - https://docs.sarvam.ai/
   - Indian language voice.

7. **Bhashini portal** (Govt of India)
   - https://bhashini.gov.in/
   - Open multilingual infrastructure.

8. **Pipecat (open-source voice agent framework)**
   - https://github.com/pipecat-ai/pipecat
   - Practical voice agent reference.

### 🎯 Generative media

9. **Sora (OpenAI)**
   - https://openai.com/sora
   - Text-to-video capability.

10. **Veo 3 (Google)**
    - https://deepmind.google/technologies/veo/
    - Competing video model.

11. **Suno**
    - https://www.suno.ai/
    - AI music generation.

### 🎯 Document AI

12. **Reducto** (developer docs)
    - https://reducto.ai/
    - PDF extraction at production scale.

13. **Mindee / Veryfi (receipt extraction)**
    - https://mindee.com/
    - https://www.veryfi.com/

### 🎯 Indian / vernacular

14. **Sarvam blog — multilingual model details**
    - https://www.sarvam.ai/blogs
    - Read every post.

15. **AI4Bharat (IIT Madras research)**
    - https://ai4bharat.iitm.ac.in/
    - Open Indian-language NLP research.

16. **Swiggy + Sarvam announcement (April 2025)**
    - Search "Swiggy Sarvam voice ordering India" — case study.

### 🎯 Latency engineering for voice

17. **Daily.co / Pipecat — "Sub-second voice latency"**
    - https://www.daily.co/blog/
    - Engineering blogs on voice latency.

18. **Cartesia / Sonic — fast TTS**
    - https://cartesia.ai/

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Anthropic vision docs | 20 min |
| 🔥 First | Sarvam blog (one post on multilingual voice) | 30 min |
| 🔥 First | Pipecat repo overview | 30 min |
| Day 2 | Whisper paper | 20 min (skip math) |
| Day 2 | Bhashini portal explore | 15 min |
| Day 2 | One Sora / Veo demo + reading | 30 min |
| Background | AI4Bharat research overview | ongoing |
