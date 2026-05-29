# Chapter 31 — Why Fine-Tune (and When Not To)

## The opening question

> *Every AI vendor sells fine-tuning like it's the obvious next step. **OpenAI, Google, Together, Cohere, Mistral — all of them.** But most senior AI PMs in 2026 fine-tune almost nothing. Why? When is fine-tune the right call, when is it a $200,000 mistake, and how do you decide without burning a whole quarter finding out?*

This is the chapter the rest of Unit 5 sits on top of. **Fine-tuning is the most over-prescribed move in AI product work.** A better prompt, more examples, or a quick RAG setup handle about 85% of "the model isn't doing what we want" requests. Fine-tune is right for the other 15%, and wrong for the rest.

Get this call right and the next 7 chapters are easy. Get it wrong and you'll spend a quarter shipping the wrong thing.

By the end you'll be able to:

1. Look at a "we should fine-tune this" request and pick the right rung on the ladder of fixes.
2. Name the 6 cases where fine-tune actually wins, with real companies for each.
3. Name the 5 cases where teams thought it would win and lost.
4. Run real cost math — training, inference, vendor lock-in, engineering time.
5. Defend the decision in front of a senior reviewer with numbers, not feelings.

---

## Why the fine-tune call is a 12-month decision (and why the PM owns it)

Engineering reaches for fine-tuning because it feels like the senior move. *"We have data — we can make the model better."* That framing is wrong.

**Fine-tune is a vendor-lock-in decision plus an ongoing-cost decision that compounds for 12+ months.** The PM owns it because the bill lands on:

- **Unit economics.** Every call routes through your fine-tune. Margin shifts 10-300%.
- **Vendor strategy.** A fine-tune on GPT-4o-mini doesn't move to Claude. You've just married a vendor.
- **Roadmap speed.** Base models improve every 3-6 months. Your fine-tune doesn't. Six months later, your "improved" model is worse than the new base out of the box.
- **Hiring.** Once you have a fine-tune in prod, you need someone who can re-train it. ML engineer, not backend engineer. Different salary band.
- **Compliance.** Fine-tunes embed your training data into the model. Now you have a model that contains user data — new legal surface.

### The trap

Common scene:

> *Engineer:* "I trained a LoRA on our data, it works better than the prompt. Let's ship it."
> *PM:* "Cool, ship it."

Six months later:

1. Base model got upgraded; your tune is now worse than base.
2. Your eval set was tuned to the old base, so you can't even tell.
3. The base is being deprecated in 90 days.
4. Migrating off costs another $30K-$300K.
5. The engineer who built it left. Nobody can re-train it.

That's the failure shape. The PM who stops it before it ships is the senior PM. The PM who lets it through is the APM caught in the post-mortem.

---

## Topic 31.0 — A note on naming

This book calls the capstone *Dakshin* in some places and *Daakwala* in others. **Same project.**

- *Dakshin* = the strategic / book framing (voice-first vernacular AI commerce for the next billion).
- *Daakwala* = the actual shipped product (Android app + Bolna telephony + Composio cloud + on-device executor, running `set_alarm`, food booking, music).

From Ch 31 on, when we talk about real production constraints (cost per call, real device reach, real telephony pricing), we use *Daakwala*. When we talk about the strategic framing (the pitch, the wedge, the thesis), we use *Dakshin*. Both names are correct.

---

## Topic 31.1 — The ladder of fixes (10 rungs)

When someone says *"the model isn't doing what we need,"* you have a ladder of moves. From cheap and easy to expensive and locked-in:

```
   CHEAP / FAST / EASY TO UNDO                          EXPENSIVE / SLOW / LOCKED-IN
   ────────────────────────────────────────────────────────────────────────────────►
   
   1. Edit the prompt
   2. Add few-shot examples
   3. Tune the system prompt (Skills, MCP, structured output)
   4. Add RAG
   5. LoRA fine-tune (cheap kind of fine-tune)
   6. Full fine-tune (expensive kind)
   7. Continued pre-training on your domain corpus
   8. RLHF / DPO alignment tuning
   9. Train from scratch on new data ($1M-$10M)
   10. Train a brand-new architecture ($10M+, only big labs)
```

Most PMs only know rungs 1, 4, and "fine-tune." Senior PMs know all 10 and pick the lowest rung that solves the problem.

### Why this matters

The rung you pick decides:

- **How long to fix.** Rungs 1-4 = minutes to days. Rungs 5-6 = weeks. Rungs 7-10 = months.
- **How much it costs.** Rungs 1-4 = $100s. Rungs 5-6 = $1K-$100K. Rungs 7-10 = $100K-$10M+.
- **How locked-in you are.** Rungs 1-2 = portable. Rungs 5-9 = locked to a base model. Rung 10 = locked to your own model.
- **How easy to undo.** Rungs 1-4 = seconds. Rungs 5-10 = migrating production users.

### The trap

Rungs feel substitutable. *"We could prompt-engineer harder, or we could fine-tune."* It sounds like a choice between equal moves. **It isn't.** Prompting and fine-tuning solve different problems.

| Problem | Right rung | Wrong rung |
|---|---|---|
| Output style is wrong | 1, 2, 3 (prompt + few-shot) | 5, 6 (fine-tune) |
| Model doesn't know recent facts | 4 (RAG) | 5, 6 |
| Model can't speak Tamil well | 5, 6 (fine-tune on Indic) | 1, 2 |
| Too expensive at our volume | 5 + distillation (Ch 35) | 1 |
| Needs to run on a Pixel 8 | 5, 6 + distillation | 4 (RAG won't fit) |
| Model hallucinates | 4 (RAG) | 5 |
| Model refuses things we want | 8 (RLHF / Constitutional) | 1 |
| Wrong tone | 1, 2, 3 (tone is prompt-shaped) | 5 |

Every row is a real failure I've seen. The most common: fine-tuning to fix tone when 5 few-shot examples would have fixed it in a day.

### The rule

> **Always try the lowest rung that could plausibly work. Move up only when measured eval says the lower rung has hit a wall.**

That sentence is the whole specialization doctrine for Unit 5. Two parts to it:

1. **"Could plausibly work" needs honesty.** Prompting can't make GPT-4o-mini fluent in Marathi. Few-shot can't teach 50 legal precedent patterns. RAG can't fix tone. Knowing each rung's ceiling is the senior skill.
2. **"Hit a wall" needs eval.** If you don't have a 50+ example eval set with a measured baseline, you don't know if you're stuck — you're guessing.

### For Daakwala

Daakwala's voice intent classifier — *is the user saying "set alarm" or "place order" or "send message"?* — is the canonical fine-tune candidate. Before going to rung 5, the question is: with the best prompt (Ch 8), 10 Hinglish examples, and a cheap base (Haiku 4.5 or GPT-4o-mini), what's our accuracy on a 100-utterance Hindi-Tamil-English eval set?

- 87% → not stuck. Add 10 more examples, re-measure.
- 95% and we need 99% → maybe stuck, fine-tune is a real candidate.
- 70% after 8 prompt iterations → the problem is probably "wrong base model" (use Sarvam) or "wrong architecture" (split STT + text intent), not "we need to fine-tune."

The rung-selection rule keeps you from spending $30K solving the wrong problem.

### "But what about Harvey AI, Sarvam, Cursor's early days?"

They were on the right rung **because they had specific evidence the lower rungs had hit a wall.** Harvey measured GPT-4 + best prompts at 73% acceptance from senior attorneys; ship bar was 91%; they tried 6 months of prompt work first. Sarvam measured GPT-4 transcribing Tamil at 64% WER on real audio — a base-model gap no prompt fixes. Cursor's early voice/autocomplete fine-tunes were dropped once Claude got fast enough.

**Every legit fine-tune in the public record had a measured baseline + measured wall + clear business need.** The bad ones had vibes.

---

## Topic 31.2 — What fine-tuning actually does (the mental model)

Skip the math. Here's the intuition.

A pre-trained LLM is a giant neural network — billions of values that got nudged over months of training on the internet. Those values encode patterns: what English looks like, what Hindi looks like, what code looks like, what legal documents look like.

When you fine-tune, you take that pre-trained model and **keep training it on your data, nudging the values so the model leans toward your patterns.**

```
   PRE-TRAINED MODEL              FINE-TUNED MODEL
   "speaks generic internet"      "speaks generic internet,
                                   but when asked, leans toward
                                   YOUR style, YOUR vocabulary,
                                   YOUR refusal patterns"
```

### 4 things every PM should know

**1. Fine-tuning doesn't reliably add facts.** It nudges behavior. If your training data says *"Daakwala uses Bolna for telephony,"* the fine-tune doesn't reliably remember that fact. It might pick up *"Daakwala is the kind of product that uses cloud telephony,"* but for actual facts, **RAG is better than fine-tune.**

**2. Fine-tuning teaches form much better than content.** Style, tone, output structure, vocabulary, refusal patterns — all transfer well. Specific facts, recent events, dynamic data — don't.

**3. Fine-tuning is a little destructive.** When you push the model toward your style, you slightly degrade other things. A model fine-tuned on legal opinions gets very good at legal opinions and slightly worse at writing casual emails. Called *catastrophic forgetting* — usually mild with LoRA, can be bad with full fine-tune.

**4. LoRA vs full fine-tune is a cost trade-off.** LoRA touches ~0.1-3% of the model's values (cheaper, less forgetting). Full fine-tune touches all of them (more expressive, more expensive, more forgetting risk). Ch 33 goes deep on methods; **default to LoRA unless you have a specific reason for full.**

### Quick classifier

For any "fine-tune to fix X" request:

| X is... | Fine-tune helps? | Why |
|---|---|---|
| Style / tone / vocabulary | ✅ Yes | Form transfers well |
| Specific factual gap | ❌ Use RAG | Facts don't reliably embed |
| Multilingual gap | ✅ Yes, especially low-resource languages | Form transfers across languages |
| Latency problem | ⚠️ Only with distillation (Ch 35) | Fine-tune alone doesn't make it faster |
| Cost problem | ⚠️ Only with distillation | A LoRA'd Sonnet still costs Sonnet |
| Hallucination | ❌ Use RAG | Fine-tune makes confident output more confident |
| Reasoning depth | ⚠️ Inference-time compute (Ch 36) usually better | |
| Refusal / safety | ✅ Yes — alignment tuning works | |
| Structured output | ⚠️ Try API-level structured outputs first (Ch 13) | |

Keep this table in your head.

---

## Topic 31.3 — When fine-tune actually wins (6 cases with real companies)

Six situations consistently make fine-tune the right call in 2026. Each has named cases. If your problem isn't one of these six, **fine-tune is probably wrong.**

1. **Vernacular / low-resource languages**
2. **Domain-specific style or output structure**
3. **High-volume cost reduction (via distillation)**
4. **IP / data-residency / on-prem constraints**
5. **Edge / on-device deployment**
6. **Refusal / safety / behavioral alignment**

---

### Case 1 — Vernacular / low-resource languages

**The problem.** Base models from OpenAI, Anthropic, Google were trained mostly on English. They handle Hindi, Tamil, Marathi, Bengali okay for easy tasks (translate this) but break on hard ones (transcribe spoken Marathi at 35dB noise, code-switch English/Hindi, generate idiomatic Bhojpuri).

For Indian products, this is structural — no prompt fixes it.

**Why fine-tune wins.** Fine-tuning a base model on a few hundred thousand to a few million tokens of Indic data measurably improves Indic performance. Lower-rung moves max out at 10-15% lift; fine-tune routinely delivers 30-60%.

**Real case — Sarvam AI.** The textbook Indic fine-tune story:

- Started from Llama-3 base models (8B and 70B).
- Fine-tuned on ~100B tokens of Indic data across 10+ languages.
- Released **Sarvam-2B** open-weights, **Sarvam-1** commercial, plus audio models (**Shuka**, **Saaras**, **Saarika**).
- Reported Hindi/Tamil WER on conversational audio: ~14% (vs GPT-4-class ~25%).
- API pricing: ~$1.50-$3.00/hour of audio. Commercial users include Indian banks and telecom.

**Other real cases:**

- **AI4Bharat (IIT Madras)** — published IndicBERT, IndicBART, IndicTrans2. Open source. Used as starting points by many Indian startups.
- **CoRover.ai** — Indic conversational AI used by IRCTC ("Ask Disha 2.0"). Fine-tuned on ~10M+ IRCTC user queries.
- **Krutrim (Ola's bet)** — Krutrim-1 and Krutrim-2 with significant Indic tuning. Initial training cost reported ~$50M (this is rung-9 territory, see Ch 32).

**Lesson:** Don't be Sarvam. Use Sarvam. The fine-tune work is done — buy the API.

**For Daakwala.** Use Sarvam for STT/TTS. Don't redo their work. Only consider your own Indic fine-tune if Sarvam's accuracy on your specific accent / domain (e.g., elderly Mumbai-Marathi speakers ordering groceries) leaves 5+ accuracy points on the table.

---

### Case 2 — Domain-specific style or output structure

**The problem.** The model can do the work, but in a generic voice. You need a specific voice. Legal opinions in a senior partner's voice. Medical summaries in hospital format. Investment memos in your firm's style.

**Why fine-tune wins.** Prompting + few-shot gets you 70-85% of the way. Fine-tune gets you 90-97%. For products where the last 5-10 points decide "the senior reviewer accepts it" vs "rewrites it," that gap is the entire business.

**Real case — Harvey AI.** Legal AI startup. $500M+ raised by 2025. Clients include Allen & Overy, A&O Shearman, PwC's legal team, hundreds more.

- Base model: GPT-4 series (deep OpenAI partnership).
- Fine-tuned on a large legal corpus — case law, contracts, memos, filings — sourced through customer partnerships.
- Multiple specialized tunes per use case: contract review, M&A diligence, regulatory comparison, drafting.

**Why Harvey's fine-tune is the right call:**

- Senior attorney's hour costs $400-$1,500.
- A fine-tune that saves 2 hours per matter × 10,000 matters/month dwarfs training cost.
- Harvey charges $300-$1,500 per seat per month because the fine-tune produces outputs partners accept.

**Other real cases:**

- **Casetext** (acquired by Thomson Reuters for $650M, 2023) — CoCounsel, fine-tuned for legal research.
- **PathAI** — fine-tuned medical imaging + text models for pathology reports.
- **Tome AI's early product** — fine-tuned slide-generation models. **Later abandoned the fine-tune** and moved back to prompting + structured outputs when Sonnet 4 / GPT-4o got good enough. Covered in Topic 31.4.

**When this case wins:**

- Output has high economic value per unit.
- Reviewer is expensive (senior attorney, doctor, partner).
- Accuracy lift translates directly to revenue.

**When it doesn't:**

- Output is high-volume / low-value (customer service replies, marketing emails).
- Reviewer is cheap or absent.
- Style differences don't translate to revenue.

**For Daakwala.** Daakwala's voice needs to be conversational, warm, and varied — not "legal-opinion specific." Prompting + few-shot + a tone-guide Skill (Ch 24) covers 95%. **Don't fine-tune for style on Daakwala.**

---

### Case 3 — High-volume cost reduction (only with distillation)

**The problem.** You call the LLM 1M+ times a day. You're spending $30K-$300K/month on inference. The big model (Sonnet 4.6, GPT-4o) is needed for quality, but cost is eating margin.

**Why fine-tune wins.** Combined with **distillation** (Ch 35), you train a smaller model (Haiku 4.5, Llama-3 8B) to mimic the big model's outputs on YOUR task distribution. Once distilled, you serve the small model at 10-50x lower cost while keeping quality on your traffic.

**Important.** A fine-tune on Sonnet doesn't make Sonnet cheaper — Sonnet still costs Sonnet. The cost win is specifically **distilling to a smaller base.** Plain fine-tune without distillation rarely cuts cost.

**Real case — Klarna's evolution.** Famous Feb 2024 press release: "AI Assistant doing the work of 700 reps, 2.3M conversations in month one." Less reported is what happened next:

- **2024:** Built on GPT-4 API + heavy prompting + RAG over customer database.
- **Late 2024:** Reports of internal LoRA experiments on Llama-3 70B for support traffic.
- **2025:** Klarna walked back some "AI replacing 700 reps" framing. Re-hired humans in some markets.
- The core stack remained prompted-base + RAG, with fine-tune as a supporting layer, not the centerpiece.

**Why this matters.** Even at Klarna's volume, the cost case for fine-tuning was harder than expected:

1. Base model prices kept dropping (GPT-4 → 4o → 4o-mini = ~10x cost cut over 18 months).
2. RAG + prompt caching delivered most savings without lock-in.
3. Fine-tunes locked them to specific base versions.

**Heuristic.** At any volume under ~3-5M calls/month, distillation rarely beats prompt caching + cheaper base + better RAG. **Engineering cost dwarfs the savings.**

**Distillation that did work:**

- **Anthropic's Haiku family** — distilled from larger Anthropic models. Users get Haiku-tier prices ($0.25/M input) on tasks where Haiku is good enough. Distillation at the vendor level.
- **DeepSeek R1's distilled variants** — R1-distill-Llama-70B, R1-distill-Qwen-14B. Public weights, used by many teams as cheap "reasoning-lite" tier.
- **Together AI's customer distillations** — explicit service: distill GPT-4 / Sonnet to a smaller open-weights model. Together publishes case studies of 20-50x cost reduction at maintained quality.

**For Daakwala.** At 100K daily voice calls × 3 LLM calls × 30 days = ~9M calls/month, **we're in distillation territory.** But not yet — distillation is a Phase 7+ move after we've shipped and have stable traffic. Ch 35 goes deep.

---

### Case 4 — IP / data-residency / on-prem constraints

**The problem.** Your customer is a hospital, bank, defense contractor, regulator. They can't ship data to OpenAI / Anthropic / Google APIs. The model must run inside their VPC. **API base models are off the table.**

**Why fine-tune wins.** Take an open-weights base (Llama 3.3 70B, Mistral Large, Qwen, DeepSeek), fine-tune on customer data, deploy on customer infra. Customer data never leaves their walls. Compliance is achievable.

**Real case — Anthropic + Palantir + AWS GovCloud** (announced late 2024). Claude available in GovCloud with strict data-residency for U.S. government. Fine-tune is less about new training, more about deployable customization.

**Other real cases:**

- **Bloomberg GPT** (2023). 50B-parameter model trained from scratch on Bloomberg's financial corpus + general data. Cost ~$10M+. **Considered a partial failure** — by the time it shipped, GPT-4 was as good or better at a tenth of the cost. Quietly de-prioritized. Cautionary tale covered in Topic 31.4.
- **JPMorgan IndexGPT / LLM Suite** — fine-tune open-weights on internal financial data, hosted on JP's own infra. No external API can touch the data.
- **Sierra AI** — deploys variants on customer-preferred cloud (Azure for a Microsoft-bound customer) with appropriate fine-tuning.

**Lesson.** IP-driven fine-tunes are about **where the model lives,** not how smart it is. You're not making the model smarter — you're making a smart model legally deployable in your customer's environment.

**For Daakwala.** Consumer voice + cloud. DPDP applies but doesn't force on-prem. **This case doesn't apply unless Daakwala Pro for Business launches and signs a customer with hard data-residency requirements** (e.g., a private bank that doesn't want corporate-card queries hitting external APIs).

---

### Case 5 — Edge / on-device deployment

**The problem.** Your product runs on the user's phone. Low bandwidth. Sub-100ms latency required. A 70B cloud model is off the table — too big, too slow.

**Why fine-tune wins.** Take a small base (1B-8B params; Llama-3.2 3B, Phi-3.5 mini, Gemma 2B), fine-tune for your task, ship embedded in the app. Combined with quantization (4-bit, 8-bit) and Apple CoreML / Qualcomm QNN / Android AICore runtimes.

**Real case — Apple Intelligence.** Shipped in iOS 18.x / 19.x. ~3B-parameter on-device model on iPhone 15 Pro+. Apple confirmed it's a custom model fine-tuned for Apple Intelligence use cases — summarization, rewriting, intent classification, smart replies. **Apple's strategy:**

- On-device for privacy + latency-sensitive tasks.
- **Private Cloud Compute** (privacy-preserving cloud) for tasks the small model can't handle.

This is the textbook hybrid pattern. Ch 38 goes deep.

**Real case — Sarvam-Indic on-device.** Sarvam published smaller models for edge — Sarvam-1, Shuka, variants in the 1-3B range. Critical for users on Snapdragon entry-level Androids common in tier-2/3 India.

**Real case — Pixel + Gemini Nano.** ~2B-parameter model on Pixel 8 Pro+. Used for smart replies in Messages, Recorder summarization, on-device translation. Fine-tuned for those tasks.

**Other real cases:**

- **Phi-3.5 mini (Microsoft)** — edge-targeted, open-weights for further fine-tune.
- **MediaPipe LLM Inference (Google)** — runtime for small fine-tuned models on Android, iOS, web.
- **Microsoft Recall** — on-device fine-tuned models for screen-content summarization.

**When this wins:**

1. Privacy mandates on-device (PII, payments, health).
2. Latency requires <100ms (gaming, voice, autocomplete).
3. Offline operation matters (rural deployments, on-flight, patchy connectivity).

**When it loses:**

1. Quality requires frontier capability (long-context reasoning, complex multi-step).
2. Target users don't have devices that can run it (entry-level Android, older iPhones).
3. App update size becomes a problem (multi-GB models kill download conversion).

**For Daakwala.** Real on-device opportunities:

- Voice intent classification — small, latency-sensitive, privacy-aligned. Strong candidate.
- Wake-word / "Hey Daakwala" trigger — already on-device by necessity.
- PII redaction (strip phone numbers, UPI IDs before cloud call) — perfect on-device task.

Deep dive in Ch 38.

---

### Case 6 — Refusal / safety / behavioral alignment

**The problem.** Your model needs to consistently refuse certain things (medical advice without disclaimers, payments above a threshold without OTP, sharing system prompts). Prompting + few-shot gets you 80-95% reliable refusal; adversarial users find the 5-20% that fails. For safety-critical products, that's not enough.

**Why fine-tune wins.** **RLHF, DPO, Constitutional AI** (all in Ch 33) are fine-tuning techniques that train the model on human or AI-judge preferences over outputs: *"this refusal is better than that one."* Done well, can push refusal reliability from 90% to 99%+.

**Real case — Anthropic's Constitutional AI.** Anthropic's signature alignment technique. They train Claude with a constitution (be helpful, harmless, honest) plus AI-generated preferences between candidate outputs. You experience this as "Claude is harder to jailbreak than most other models." For most products, you don't redo this — you inherit it when you use Claude.

**When you'd alignment-tune yourself:**

- Your product has a **specific refusal surface** Claude's general alignment doesn't cover (e.g., a medical chatbot needing stricter refusal than base Claude).
- You have a **custom "harmful" category** that's domain-specific (kids' educational product).
- You operate in a regulated industry where the regulator wants documented alignment eval.

**Real case — Sierra AI.** Enterprise customer support agents (Sonos, ADT, Casper). Each customer wants specific refusal behavior: never promise a refund without human approval; never recommend a competitor; never share another customer's info. Public talks indicate Sierra layers fine-tuning (likely DPO-style alignment on customer-specific refusal sets) on top of base models per customer.

**Heuristic.** Most products inherit enough alignment from the base. Reach for this only when:

1. You've measured refusal reliability on a red-team set (Ch 12 — JIDS) and it's stuck below your bar.
2. You have a labeled preference set (good refusal vs bad) of 1,000-5,000 examples.
3. You have engineering willing to maintain it across base model upgrades.

**For Daakwala.** Daakwala has real refusal surface (no medical / financial advice; never set "secret" alarms; never bypass UPI OTPs). Base Claude / GPT alignment + prompt-level refusal patterns (Ch 12's PROMPT-D) get 95%+. **Not a Phase 5 move; Phase 8+ if refusal failures stay stuck.**

---

### Summary table

| Case | Win when | Real example | For Daakwala? |
|---|---|---|---|
| 1. Vernacular | Indic / regional dialect; base WER >20% | Sarvam, AI4Bharat | Use Sarvam — don't redo |
| 2. Domain style | High-value output, expensive reviewer | Harvey AI, Casetext | No — conversational style is prompt-shaped |
| 3. Volume + distillation | >3-5M calls/month, plateaued on caching | DeepSeek distilled, Together AI | Phase 7+ |
| 4. IP / on-prem | Regulated industry, no API allowed | JPMorgan, Bloomberg GPT | Only if Pro signs regulated B2B |
| 5. Edge / on-device | <100ms latency or privacy mandate | Apple Intelligence, Gemini Nano | Yes — Phase 5+ for intent + PII redaction |
| 6. Refusal / safety | Custom refusal surface, stuck | Sierra AI, Anthropic Constitutional | Phase 8+ if refusal stays stuck |

**If your problem isn't in this table, you probably don't need to fine-tune.** That's the unit's most important sentence.

---

## Topic 31.4 — When fine-tune loses (5 failure shapes)

Each failure shows up in named teams' post-mortems.

### Failure 1 — The base-model-upgrade obsolescence

**The shape.** Team A fine-tunes GPT-4o-mini in Q1. 12% accuracy lift on their task. Six months later, OpenAI releases GPT-4o-nano which is faster, cheaper, AND 8% better than their fine-tuned 4o-mini. **Their fine-tune is now worse than the new base.** Six months and $80K on a moat that evaporated.

**Why.** Base models improve every 3-6 months in 2025-2026. Fine-tunes don't auto-port — you re-train from scratch on each new base. By the time you re-train, the next base ships.

**Real case — Tome AI.** Tome maintained a custom fine-tuned slide-generation pipeline in 2023-2024, then **abandoned it in late 2024.** GPT-4o and Sonnet 4 had gotten good enough that prompting + structured output matched the fine-tune, without the maintenance burden.

**Lesson.** Treat fine-tune as a **time-bounded bet.** Set a 90-day review: *"is the fine-tune still better than current base + best prompt?"* If no, retire. If yes, schedule next review in 90 days. **Tunes you don't re-evaluate become silent liabilities.**

---

### Failure 2 — Fine-tune that fixes the wrong problem

**The shape.** Team B has a chatbot that hallucinates. Engineering: *"Fine-tune on our data and it'll know our product."* They fine-tune. Hallucination rate stays the same. Worse — hallucinations are now MORE confident because the model has internalized the team's vocabulary.

**Why.** Fine-tune doesn't reliably embed facts. RAG does. The team confused a **content problem (facts)** with a **form problem (style).**

**Real case (composite).** Hundreds of small AI startups in 2023-2024 hit this. Founder team without ML background fine-tunes on their FAQ. Six weeks in, model still hallucinates product details (now in a more on-brand voice). They switch to RAG over the same data and the problem resolves.

**Lesson.** Before approving a fine-tune, force the proposer to answer: *"is the problem form or content?"* If content, RAG. If form, fine-tune. **Conflating these is the most common fine-tune mistake.**

---

### Failure 3 — The "we have data so we should fine-tune" trap

**The shape.** Team C has 10,000 historical support tickets. Someone says *"that's training data, let's fine-tune."* Three weeks of data cleaning, run the fine-tune, deploy. Scores 2% better than the prompt baseline. Engineering cost paid for 200 months of API calls at the higher rate.

**Why.** Possession of data isn't a reason to fine-tune. **Fine-tune is justified when lower rungs hit a wall — not when data exists.** "We have data" is a vibe, not a reason.

**Lesson.** Data is more often a **few-shot resource** (curate 20 high-quality examples), an **eval-set resource** (label 200 to measure output), or a **RAG resource** (index and retrieve at runtime). Default to those; fine-tune only if the lower rungs measurably hit a wall on the same data.

---

### Failure 4 — The Bloomberg GPT cautionary tale

**The shape.** Team D decides not to fine-tune but to **train from scratch**, reasoning their domain is unique. Spend $5-50M on compute, 12-18 months on the project. By the time it ships, the latest GPT or Claude is as good or better at their domain at a tenth of the cost.

**Real case — Bloomberg GPT (2023).** 50B parameters. Mix of proprietary financial news + general web. Compute cost ~$10M+. Model performed well on Bloomberg tasks at launch. **By 2024, GPT-4 was outperforming it on most financial tasks at a fraction of operating cost.** Bloomberg quietly de-prioritized it.

**Lesson.** Training from scratch (rung 9) is **almost never** the right move for a non-research-lab company in 2026. Exceptions:

1. Public release as strategic asset (Sarvam, Krutrim, AI4Bharat).
2. Scale advantage no vendor can match (Meta with Llama, ByteDance with Doubao).
3. Regulatory / IP constraint that forces full ownership (rare).

If you're a product company solving a customer problem, **almost certainly your right rung is 5 (LoRA on open-weights base), not rung 9.** Ch 32 goes deep on this.

---

### Failure 5 — The fine-tune nobody can maintain

**The shape.** Team E hires a strong ML engineer who fine-tunes their model brilliantly. Six months later the engineer leaves. The remaining team can't reproduce the training run — data pipeline depended on an undocumented preprocessing script; eval set on the engineer's laptop; base model deprecated. **Fine-tune is now a black box.**

**Why.** Fine-tunes need ML engineering discipline (versioned data, reproducible training, eval-as-code) most product teams haven't built. When the discipline is one engineer's tribal knowledge, it walks out the door with them.

**Lesson.** Before approving a fine-tune, require engineering to commit to:

1. **Versioned data pipeline** — every run reproducible from data version + base model + config.
2. **Eval-as-code** — eval set + harness checked into the repo, not on someone's laptop.
3. **Retraining playbook** — new engineer can rerun in their first week.

If engineering can't commit to all three, fine-tuning is too risky. Stay at lower rungs until the discipline exists.

---

### The unwinding cost

When a fine-tune turns out to be wrong, unwinding is expensive:

- **Migration eval** — prove the lower-rung alternative is at least as good. New eval set, run, compare.
- **Production rollout** — gradual cohort migration. 2-6 weeks of engineering.
- **Customer comms** — if your fine-tune was a public feature, unwinding has marketing consequences.
- **Sunk-cost framing** — teams resist unwinding even when right. PM has to push through.

**Typical unwinding: 4-12 engineering weeks.** The PM who calls it right the first time saves a quarter.

---

## Topic 31.5 — The decision tree

```
   "Should we fine-tune?"
            │
            ▼
   Q1: Do we have a 6-element prompt with ≥5 few-shot examples?
            │
       NO → STOP. Do that first.
       YES → Q2
            │
            ▼
   Q2: Have we measured baseline on a 50+ example eval set?
            │
       NO → STOP. Build the eval set first.
       YES → Q3
            │
            ▼
   Q3: Is the gap to shipping bar > 5 percentage points?
            │
       NO → STOP. Ship the prompted version.
       YES → Q4
            │
            ▼
   Q4: Is the problem form (style/structure) OR vernacular?
            │
       NO → Pick the right tool for the symptom:
              - Facts → RAG
              - Hallucination → RAG + refusal
              - Latency → cheaper base
              - Safety → alignment tune (Case 6)
       YES → Q5
            │
            ▼
   Q5: Have we tried RAG + better prompt + more capable base?
            │
       NO → STOP. Try those first.
       YES → Q6
            │
            ▼
   Q6: Can we commit to versioned data + eval + retrain playbook?
            │
       NO → STOP. Build the discipline first.
       YES → FINE-TUNE. Probably LoRA. Schedule 90-day review.
```

**Six gates.** Each filters out a category of fine-tune that shouldn't ship. Most "should we fine-tune?" conversations should die at Q1, Q2, or Q3 — and that's a good thing.

---

## Topic 31.6 — Real cost economics (with money math)

PMs lose fine-tune arguments because they walk in with vibes. Walk in with money math and you win.

### Cost components

A fine-tune has four costs:

1. **Training cost** (one-time, per base model). Per training token or per GPU-hour.
2. **Hosting cost** (ongoing). Either a multiplier on inference (vendor APIs) or a GPU-hour cost (self-hosted).
3. **Inference cost** (ongoing). Usually higher than base model on vendor APIs; can be lower if you distilled.
4. **Engineering cost** (one-time + ongoing). Data prep, eval, training pipeline, retraining cadence, debugging.

### Real numbers — vendor APIs (May 2026 approximate)

| Vendor | Base model | Training cost | Inference (input/output) | Hosting |
|---|---|---|---|---|
| OpenAI | GPT-4o-mini | ~$3 / 1M training tokens | $0.30 / $1.20 per 1M (~2x base) | $0 |
| OpenAI | GPT-4o | ~$25 / 1M tokens | ~$3.75 / $15 per 1M (~1.5x base) | $0 |
| OpenAI | o3-mini | ~$25 / 1M tokens | ~$2 / $8 per 1M | $0 |
| Anthropic | Claude (via Bedrock, limited) | Custom | ~1.5-2x base | Provisioned throughput |
| Google | Gemini Pro / Flash (Vertex) | ~$8-$20 / 1M tokens | ~1.5x base | Vertex hosting fee |
| Cohere | Command R / R+ | ~$3-$10 / 1M tokens | Varies | Hosted |
| Mistral | Mistral Large / Medium | Varies | ~1.5-2x base | Hosted |
| Together AI | Open-weights (Llama, Mistral, Qwen) | $0.50-$3 / 1M tokens | $0.20-$2 / 1M | ~$0.10-$0.50/hr per GPU |
| Self-host | Any open-weights | $0 vendor; GPU rental | $0 vendor; GPU rental | $0.50-$4/hr per GPU |

**Note on Anthropic.** Anthropic does not offer broad public Claude fine-tune as of May 2026. Limited fine-tune via AWS Bedrock for enterprise; custom pricing. Anthropic's product strategy emphasizes Skills, prompt caching, and MCP as the customization surfaces — not fine-tune. **That's itself a strategic signal:** for most enterprise customization, prompt + skill + RAG is the right surface, not fine-tune.

### Concrete cost-out — Daakwala Hindi intent classification

**Assumptions:**

- Daily volume: 50,000 voice sessions × 1 intent call = 50K/day = 1.5M/month.
- Per call: ~500 input tokens, ~50 output tokens.
- Eval: 200 labeled Hinglish utterances. Baseline GPT-4o-mini = 91%. Target = 96%.

**Option A — Base + better prompt + 10 few-shot:**

```
Cost/call:    500 × $0.15/M + 50 × $0.60/M = $0.000105
Monthly:      1.5M × $0.000105 = $157.50
```

**Option B — Fine-tuned GPT-4o-mini on 5,000 labeled utterances:**

```
One-time:     5,000 × 500 × $3/M = $7.50 (negligible)
              Engineering: ~40hr × $100/hr = $4,000

Cost/call:    500 × $0.30/M + 50 × $1.20/M = $0.00021
Monthly:      1.5M × $0.00021 = $315
              + retraining every 90 days (~$1,000) = $333/month
```

**Marginal cost of fine-tune:** $333 - $157 = $176/month, plus $4,000 setup. ~$6,100 Year 1.

**Justification:** Does a 5-point accuracy lift (91 → 96%) save more than $6,100 in friction?

```
1.5M × 5% = 75,000 calls/month with correct intent that would have been wrong
If each wrong intent costs ~$0.05 in user friction (retry, abandonment, support):
  75,000 × $0.05 = $3,750/month saved
Annual: $45K saved. Yes — IF the accuracy lift holds AND base doesn't upgrade.
```

**Risk:** GPT-4o-mini gets upgraded in 4 months. Base now at 95% on its own. Your fine-tune gap shrinks. Re-train cost not recovered.

**PM call:** Marginal. Probably pays back IF accuracy plateau is real AND base upgrades don't close the gap. Right move: measure baseline more rigorously, expand few-shot to 20+, test on multiple bases (GPT-4o-mini, Sonnet, Haiku 4.5, Gemini Flash), fine-tune only if no base + best-prompt crosses 96%.

### What changes the math

**Higher volume → fine-tune wins more.**

```
At 5M calls/month:
  Option A: $525/month
  Option B: $1,050/month + $333 retrain = $1,383/month
  Marginal: $858/month, ~$10K/year
  Friction savings at 5% lift: ~$12,500/month
  Clearly profitable.
```

**Lower volume → fine-tune loses.**

```
At 100K calls/month:
  Option A: $10.50/month
  Option B: $21 + $333 = $354/month
  Net: fine-tune COSTS $343 more/month
  Friction savings: ~$250/month
  Clearly loses.
```

**Volume threshold for fine-tune to pay back: roughly 1-3M calls/month.** Below that, lower rungs almost always win.

### The lever PMs miss most often

**Prompt caching.** Anthropic, OpenAI, Google all support it now (May 2026). For a fine-tune candidate where the system prompt + few-shot is mostly stable, caching cuts input-token cost by 80-90% on cached portions.

**Re-running Daakwala math with caching:**

```
Option A (base + caching):
  Cached system prompt (450 tokens, 90% hit, 10% of price):
    450 × 0.1 × $0.15/M = ~$0.000007
  Uncached input (50 tokens utterance):
    50 × $0.15/M = $0.0000075
  Output: 50 × $0.60/M = $0.00003
  Total: ~$0.00004/call
  Monthly: 1.5M × $0.00004 = $60/month
```

**With caching: base costs $60/month. Fine-tune still $333/month.** The fine-tune gets even harder to justify.

**Senior PM heuristic:** before fine-tuning, ensure prompt caching is on. Caching often closes the cost gap that motivated the fine-tune in the first place.

---

## Topic 31.7 — Vendor surfaces (where fine-tunes actually live)

Three buckets:

```
   BUCKET 1 — VENDOR API
   You upload data, vendor trains, vendor hosts. Call via API.
   Examples: OpenAI fine-tune, Cohere Custom Models, Mistral, Vertex.

   BUCKET 2 — HOSTED OPEN-WEIGHTS
   Pick open base (Llama, Mistral, Qwen). Hosted service trains + hosts.
   Examples: Together AI, Replicate, OctoAI, Modal.

   BUCKET 3 — SELF-HOST
   You rent GPUs. You run training. You host inference.
   Examples: regulated industries, Indian startups wanting full control.
```

### Trade-offs

| Dimension | Bucket 1 | Bucket 2 | Bucket 3 |
|---|---|---|---|
| Speed to first ship | Fastest (1-3 days) | Fast (3-7 days) | Slowest (2-6 weeks) |
| Engineering complexity | Lowest | Medium | Highest |
| Cost at low volume | Highest | Medium | Lowest (if GPUs sitting) |
| Cost at high volume | Highest | Medium | Lowest (if you have eng) |
| Vendor lock-in | Highest | Medium | Lowest |
| Data control | Vendor sees | Provider sees | You see |
| Model portability | None | High | Total |
| On-prem | Limited | Limited | Full |

### Per-vendor quick takes

**OpenAI fine-tune.** Models: GPT-4o-mini, GPT-4o, o3-mini. Simplest API. Locks you to OpenAI. Use for: prototyping a fine-tune to test if the rung is right.

**Cohere Custom Models.** Models: Command R / R+. Strong multilingual. Use for: multilingual products, especially European or Indian languages.

**Google Vertex AI.** Models: Gemini Pro / Flash. Integrated with GCP. Use for: customer is GCP-shop; Gemini-specific features matter.

**Anthropic (limited).** Models: Claude via Bedrock for enterprise only. Use for: rarely; only when you've exhausted Claude's prompt + Skills surface and are on Bedrock.

**Mistral.** Models: Large, Medium, Small, Codestral. EU residency. Some weights open. Use for: European customer; data-residency mandate.

**Together AI.** Models: Llama 3.1-3.3 (all sizes), Mistral, Qwen, DeepSeek, Gemma, Phi. LoRA available. Can export weights. Use for: open-weights fine-tune without infra overhead. **Canonical choice for Indian startups doing Indic fine-tunes.**

**Replicate, Modal, OctoAI.** Similar menus to Together. Replicate is most developer-friendly. Modal / OctoAI for infra-as-code teams.

**Self-host stack:**

- **Compute:** Lambda ($1.20-$3/hr A100, $3-$6/hr H100), Hyperstack (India), RunPod, Vast.
- **Training:** HuggingFace TRL + Accelerate, OR Axolotl, OR LLaMA-Factory, OR Unsloth (memory-efficient LoRA).
- **Serving:** vLLM (high throughput), TGI, TensorRT-LLM (fastest), Ollama (dev / on-prem).

### Decision rule

```
Prototype / first fine-tune        → OpenAI fine-tune (fastest)
Indic / multilingual              → Together AI on Sarvam-2B or Llama-3.3 base
B2B regulated, on-prem            → Self-host on customer cloud
European data residency           → Mistral or self-host
Google Cloud-shop customer        → Vertex AI
AWS-shop customer                 → Bedrock + open-weights or Anthropic-enterprise
You'll later self-host            → Together AI (export-friendly)
Cost is dominant, you have eng    → Self-host
```

**For Daakwala:** if we ever fine-tune, the right surface is **Together AI on Sarvam-2B or Llama-3.3 8B base.** Cheap, exportable, no GCP/AWS lock-in. Graduate to self-host on Hyperstack (India) if volume + cost demand it.

---

## Topic 31.8 — Production case studies

### Case 1 — Sarvam AI: textbook Indic fine-tune win

**Background.** Founded 2023 by Vivek Raghavan and Pratyush Kumar (deep AI4Bharat lineage). Pre-seed + Series A from Khosla, Lightspeed, Peak XV.

**What they did.** Started from Llama-3 base (8B and 70B). Fine-tuned on ~100B tokens across 10+ Indic languages. Released Sarvam-2B open-weights, Sarvam-1 commercial, plus audio models (Shuka, Saaras, Saarika). Alignment + safety layer on top.

**Cost.** Not fully disclosed. Likely $1M-$5M in compute + 12-18 months of researcher team.

**Outcome.** Hindi conversational WER ~14% (vs GPT-4-class ~25%). Customers include Indian banks, telecom carriers, state governments. Pricing: $1.50-$3/hr audio.

**Why this is a textbook win:**

1. **Real plateau** — base models had measurable Indic weakness no prompting fixed.
2. **Real volume** — Indic users are a 1B+ market; modest share supports training cost.
3. **Strategic asset** — fine-tuned models ARE their product, not just a feature.
4. **Discipline** — versioned data, reproducible training, eval-as-code.

**Lesson.** Don't be Sarvam. Use Sarvam.

### Case 2 — Harvey AI: textbook style fine-tune win

**Background.** Founded 2022. By 2025: $500M+ raised, $5B+ valuation. Clients: Allen & Overy, A&O Shearman, PwC legal, hundreds more.

**What they did.** Strategic OpenAI partnership. Fine-tuned GPT-4-series on large legal corpus (case law, contracts, regulatory filings, memos). Multiple specialized tunes per use case. Heavy eval investment with law-firm partners.

**Cost.** Several million across data licensing, eval labeling, training compute, ongoing ML engineering.

**Outcome.** $300-$1,500/seat/month enterprise pricing. Thousands of attorneys using daily. Likely $50M-$100M+ ARR by mid-2025. Quality enables senior associates to skip 1-3 hours of drafting per matter.

**Why textbook:**

1. Right problem shape — legal output style is heavy, specific, reviewer-validated.
2. Right economics — senior attorney hour = $400-$1,500. Fine-tune saves 2 hrs per matter × thousands of matters.
3. Defensibility — fine-tune + corpus + eval discipline is a real moat.

### Case 3 — Klarna: partially walked-back fine-tune

**Background.** Klarna (Swedish BNPL, $6-$15B valuation). Aggressive AI-first customer service.

**What they did.** Feb 2024 PR: "AI Assistant doing work of 700 reps, 2.3M conversations in month one." Stack: heavily prompted base + RAG over customer database. Reports indicated fine-tune experiments through 2024.

**Outcome.** Fine-tune did not become Klarna's primary stack. Walked back some "AI replacing humans" framing in 2025; re-hired humans in some markets. Core stack: prompted base + RAG + workflow.

**Why this matters:**

1. Even at huge volume, fine-tune isn't auto-justified. Cost case didn't beat prompt caching + better RAG + base model upgrades.
2. Base prices kept dropping — fine-tune's marginal cost looked worse over time.
3. Maintenance burden was real.

**Lesson.** Even at scale, don't assume fine-tune is the answer. High-volume prompted base + RAG + workflow + selective fine-tune is the modern shape.

### Case 4 — Bloomberg GPT: cautionary tale

**Background.** Bloomberg LP. Massive financial-data company. Wanted a financial AI moat.

**What they did.** Trained 50B params **from scratch** (rung 9). Mix of proprietary financial news + general web. 2023. Compute cost ~$10M-$13M.

**Outcome.** Performed well on Bloomberg tasks at launch. By 2024, GPT-4 outperformed it on most financial tasks at a tenth of operating cost. Quietly de-prioritized.

**Why it failed:**

1. **Wrong rung.** Specialised financial NLP was a rung-5 (fine-tune) problem, not rung-9 (from scratch).
2. **Bad timing.** Frontier moved faster than their training cycle.
3. **No commercial path.** Building the model wasn't tied to a product that needed it more than they needed GPT-4.

**Lesson.** Training from scratch is almost never the right move (Ch 32 goes deep). Fine-tune on an open-weights base. If your "moat" depends on training your own model, your moat is probably weaker than you think.

### Case 5 — Cursor: anti-fine-tune stance

**Background.** Cursor (Anysphere). AI-native code editor. Billions in valuation. $100M+ ARR by mid-2025.

**What they did.** Did **not** fine-tune. Heavy reliance on Claude Sonnet and Opus via direct API. Differentiation through: tool design, MCP integration, Anthropic Skills, exceptional UX, agent loop quality, custom retrieval over codebases. Cursor's "Tab" autocomplete uses smaller models with heavy prompt engineering — not their own fine-tune.

**Outcome.** Industry-leading code editor. Defensibility through product surface, not weights. Captured Sonnet 4.6 improvements within days of release.

**Why textbook anti-fine-tune:**

1. **Speed.** Cursor doesn't retrain when Anthropic ships new models. They inherit improvements directly.
2. **Engineering focus.** ML talent goes into agent design, retrieval, UX — not training infrastructure.
3. **Cost.** Same per-call cost as Anthropic charges; no training amortization.

**Lesson.** For product companies, **moat through fine-tune is often weaker than moat through product surface.** Cursor's moat is the agent loop, the tool ecosystem, the UX — not custom weights. This is the dominant shape of successful AI products in 2026.

---

## Topic 31.9 — Embedded walkthrough: Should Daakwala fine-tune Hindi intent?

The point isn't to debate fine-tune in the abstract. It's to make the actual call.

### The problem

Daakwala's voice intent classification is load-bearing. User says something in Hindi, Hinglish, or sometimes Tamil; Daakwala classifies the intent (set_alarm, place_order, send_message, get_info, chat) and dispatches.

**Current state (May 2026):**

- Base: GPT-4o-mini via direct API.
- Prompt: 6-element (Ch 8) with 12 Hinglish few-shot.
- Eval: 200-utterance labeled set from real Daakwala calls.
- Baseline: **89%.**
- Shipping bar: **96%.**
- Gap: **7 points.**

### 8 questions

**Q1. Do we have a 6-element prompt with ≥5 few-shot?**

Yes. 12 examples covering common intents. Versioned in `prompts/intent_classifier_v7.md`. **Pass. → Q2.**

**Q2. Measured baseline on 50+ eval set?**

Yes. 200 utterances, hand-labeled.

| Category | N | Accuracy |
|---|---|---|
| Pure Hindi | 60 | 87% |
| Pure English | 40 | 96% |
| Hinglish (code-switched) | 80 | 88% |
| Pure Tamil | 15 | 80% |
| Background noise / multi-speaker | 5 | 80% |

Failure concentrated in Hindi and Tamil. **Pass. → Q3.**

**Q3. Gap > 5 points?**

Yes — 89 vs 96 = 7 points. **Pass. → Q4.**

**Q4. Form or vernacular?**

**Vernacular.** Hindi and Tamil are where we lose. English is already at 96%. **Case 1 candidate. → Q5.**

**Q5. Have we tried RAG + better prompt + more capable base?**

Partially. We have:

- GPT-4o-mini + 12 few-shot → 89%.
- GPT-4o same prompt → 92% (3-point lift, ~10x cost).
- Haiku 4.5 same prompt → 88%.
- Sonnet 4.6 same prompt → 94%.
- **Have NOT tried Sarvam-2B** (Indic-specialised).
- **Have NOT expanded few-shot to 20+** with failure-case examples.
- **Have NOT tried a two-stage classifier** (language detect → language-specific prompt).

**Fail.** We haven't exhausted lower-rung options. The senior move here is **NOT to fine-tune.** Do the rung-3-and-4 work first:

a. **Try Sarvam-2B as the base.** Sarvam already fine-tuned for Indic; their API may give us most of the lift for free.

b. **Expand few-shot to 30 examples** specifically covering eval failure cases.

c. **Two-stage** — cheap language detection (Sarvam STT returns language) routing to language-specific prompts.

d. **Measure (a)(b)(c) on the same 200-utterance set.**

If still <96% after all three, **then** proceed to Q6.

**Q6 (hypothetical).** Versioned data + eval + retrain playbook?

Today, no — small team, no ML engineering discipline yet. **Fail.** Fine-tune is not a Phase 5 move.

**Q7 (when Q6 eventually passes).** If we fine-tune, what surface?

**Together AI on Sarvam-2B or Llama-3.3 8B base.** Indic-friendly, exportable, no vendor lock-in.

**Q8 (operational).** Schedule.

Day 0: baseline eval + held-out 100-utterance future set.
Day 30: re-eval. Check for distribution drift.
Day 90: mandatory re-eval AND comparison vs current best base + best prompt. If gap shrunk <2 points, retire the fine-tune.
Day 180: mandatory re-train or retire.

### The decision

**For Daakwala today: do NOT fine-tune.** Specifically:

1. **Phase 5 work (Day 7-8):** try Sarvam-2B base. Run the 200-utterance eval. Measure. Likely gets us to 93-95%.
2. If <96%, **expand few-shot + two-stage routing.** Likely +1-2 points.
3. If still <96% after both, **revisit fine-tune.** Until then, lower rungs aren't exhausted.
4. **Document this** in `capstone/05-specialization-memo.md` — measured baseline, gap analysis, explicit "no fine-tune until we've measured Sarvam + expanded few-shot."
5. **Schedule revisit for Day 90 post-Phase-5 ship.**

### What this proves

The decision is more interesting than the answer. **We didn't fine-tune** — but we walked the full decision with named alternatives, real numbers, and a documented review schedule. That's the senior signal. APMs say "let's fine-tune" without doing this walk; senior PMs say "not yet, here's the measured gap, here's the next experiment, here's when we revisit."

The written memo is portable to any future interview. Carry it.

---

## Topic 31.10 — When to revisit / unwind an existing fine-tune

### 90-day revisit checklist

- [ ] Run current best base + best prompt against the same eval set. Record.
- [ ] Run the fine-tune against the same set. Record.
- [ ] Compute the gap. If <2 points, fine-tune isn't worth maintaining.
- [ ] Check operational cost. Is the fine-tune's inference cost more than latest base + prompt caching? Often yes after base price drops.
- [ ] Vendor signals — is the base being deprecated? Must re-train or migrate within the window.
- [ ] Team capacity — is the engineer who built it still around? If not, can the current team rerun training?

### Unwinding sequence

1. Prove the base + best-prompt alternative meets your shipping bar.
2. Cohort migration — 5% to base, 95% on fine-tune for a week. Compare production metrics, not just eval.
3. Expand gradually: 25%, 50%, 100% across 2-4 weeks.
4. Sunset the fine-tune. Archive the data and eval set. Document.
5. Re-baseline unit economics.

### When NOT to unwind

- Gap >5 points and material to business.
- Base model stable for next 12+ months.
- Working retraining pipeline + team capacity.
- Operational cost acceptable.

When you keep it, **set next review for 90 days out.** Tunes are never permanent.

---

## Tasks for this chapter

~3 hours of deliberate practice. Output goes into Section 1 of the Unit 5 deliverable (`capstone/05-specialization-memo.md`).

- [ ] **Task 31.1 — Map the ladder.** For OutX or any product you've shipped, name 3 features and place each on the 10-rung ladder. Justify each rung in 2 sentences. *30 min.*

- [ ] **Task 31.2 — The plateau test.** Pick ONE Daakwala feature (intent, response gen, tool selection). Document current baseline + shipping bar + experiments not yet tried. This is the artifact that proves you haven't hit the wall. *45 min.*

- [ ] **Task 31.3 — Cost-out.** Pick one Daakwala feature where fine-tune is a candidate. Build a spreadsheet computing: (a) base + prompt + caching at current volume, (b) fine-tuned base at same volume, (c) marginal cost per accuracy point, (d) breakeven volume. *45 min.*

- [ ] **Task 31.4 — Case study read.** Pick 2 of the 5 cases in Topic 31.8. Deep-read one public source per case (30 min each). Write a paragraph per case on what the source confirmed or contradicted. *60 min.*

- [ ] **Task 31.5 — Decision memo.** Write Section 1 of the Unit 5 deliverable: 1-2 page Specialization Decision Memo for Daakwala using the Topic 31.9 structure. End with explicit fine-tune / no-fine-tune call + rationale + revisit date. *60 min.*

- [ ] **Task 31.6 — Anti-fine-tune drill.** For any feature where someone has said "we should fine-tune," write a 1-paragraph counter naming the lower rung to try first and the eval that would prove the lower rung has hit a wall. *30 min.*

---

## PM checklist

- [ ] I can name the 10 rungs and place any feature on them.
- [ ] I default to **the lowest rung that could plausibly work** and require measured plateau evidence before climbing.
- [ ] I can name the **6 cases where fine-tune wins** with one real example each.
- [ ] I can name the **5 failure shapes** and the unwinding cost of each.
- [ ] For any active fine-tune in my product, I have versioned data, eval-as-code, and a retrain playbook.
- [ ] I have a **90-day revisit schedule** for every fine-tune in production.
- [ ] **Prompt caching is on** before I consider fine-tune as a cost lever.
- [ ] I can produce a Specialization Decision Memo defensible in front of a senior reviewer.

---

## Self-check

Answer in your daily log. No Googling. If you miss more than 2, re-read.

1. Why is "we have data so we should fine-tune" a failure mode, not a reason?
2. Walk the 10 rungs. Place Daakwala's intent classifier on the right rung today.
3. Name the 6 cases where fine-tune wins. One real example per case.
4. Why did Bloomberg GPT not work despite $10M+ investment?
5. Why doesn't fine-tuning on your FAQ make the model stop hallucinating about your product?
6. What's the volume threshold above which distillation starts paying back?
7. Why does Cursor not fine-tune, despite being a top AI product in 2026?
8. When you inherit an existing fine-tune, what's the 90-day revisit?
9. LoRA vs full fine-tune — which is the default in 2026 and why?
10. For Daakwala intent today: what's the right rung and why?

---

## Common interview questions

**Q: "When would you fine-tune a model?"**

> *Six specific cases — none of them is "we have data." First, vernacular or low-resource languages where the base has measurable gaps no prompt fixes — Sarvam's Indic work is the textbook example. Second, domain-specific style with high-value output and expensive reviewers — Harvey AI's legal fine-tunes save senior attorney time that pays for training in weeks. Third, high-volume cost reduction through distillation — only above 3-5M calls/month, and only because you're distilling to a smaller base, not fine-tuning the same one. Fourth, IP / data-residency / on-prem where API base models are off the table — JPMorgan, Bloomberg, regulated industries. Fifth, edge / on-device where you need a small fine-tuned model that fits on a phone — Apple Intelligence, Gemini Nano. Sixth, refusal / safety / alignment specific to your product — Sierra AI's customer-specific refusal sets. If the problem isn't one of these six, the right move is usually a lower rung. Most APMs reach for fine-tune as default. Senior PMs default to the lowest rung that could plausibly work and require measured plateau evidence before climbing.*

**Q: "Walk me through fine-tune cost economics."**

> *Four cost components: training (one-time, $5 for a small OpenAI tune to $10M+ for Bloomberg-class from-scratch), hosting (ongoing, either vendor multiplier or self-hosted GPU bill), inference (typically 1.5-2x base on vendor APIs, can be lower if distilled), and engineering (data prep + eval + retraining cadence). Volume threshold for fine-tune to beat base + prompt caching is roughly 1-3M calls/month at typical pricing — below that, base + great prompt + caching almost always wins. The lever most PMs miss is prompt caching — Anthropic, OpenAI, Google all support 80-90% input-token discounts on cached portions, which often closes the cost gap that motivated fine-tuning. For Daakwala at 1.5M calls/month, fine-tune costs ~$333/month vs base + caching at ~$60/month. That extra ~$3K/year only justifies if accuracy lift translates to measurable friction savings exceeding it. Run that math before approving any fine-tune.*

**Q: "Tell me about a fine-tune you decided NOT to do."**

> *(Tell the Daakwala intent story from Topic 31.9.) At Daakwala, the canonical fine-tune candidate is Hindi intent classification. Baseline on GPT-4o-mini is 89% on a 200-utterance eval; ship bar is 96%; gap is 7 points, which looks fine-tune-shaped. But the gap is concentrated in Hindi and Tamil — not English — so it's a Situation-1 vernacular problem. Before fine-tuning, lower rungs we hadn't exhausted: try Sarvam-2B as the base (someone's already done the Indic fine-tune), expand few-shot to 30 examples covering failure cases, two-stage with language detection routing to language-specific prompts. Each is days of work, not weeks. Fine-tune is a month minimum + ongoing maintenance + vendor lock-in + 90-day revisit cycle. Senior call: don't fine-tune yet, exhaust lower rungs, revisit in 90 days with production data. We documented it in a Specialization Memo — that artifact proves you can be trusted to make the call rather than burn six weeks on the wrong rung.*

---

## Cited resources

### Foundational on fine-tune decision

1. **OpenAI fine-tuning docs** — https://platform.openai.com/docs/guides/fine-tuning. Read the "When to use" section.
2. **Anthropic on customization** — https://docs.anthropic.com/en/docs/build-with-claude. Their strategy leans toward Skills + caching + MCP, not fine-tune.
3. **Hamel Husain — "Fine-tuning is broken"** — https://hamel.dev/blog/posts/fine-tuning/. The canonical "you probably shouldn't fine-tune" essay.
4. **Eugene Yan — "Patterns for Building LLM-based Systems"** — https://eugeneyan.com/writing/llm-patterns/.

### The methods (deep in Ch 33)

5. **Sebastian Raschka — "Practical Tips for Finetuning LLMs"** — https://magazine.sebastianraschka.com/p/practical-tips-for-finetuning-llms.
6. **HuggingFace PEFT** — https://huggingface.co/docs/peft/index.

### Vernacular / Indic

7. **Sarvam AI blog** — https://www.sarvam.ai/blogs.
8. **AI4Bharat** — https://ai4bharat.iitm.ac.in/.
9. **Krutrim AI** — https://www.olakrutrim.com/.

### Real cases

10. **Harvey AI** — https://www.harvey.ai/.
11. **Klarna AI Assistant** — https://www.klarna.com/about/press/.
12. **Bloomberg GPT paper** — https://arxiv.org/abs/2303.17564. Cautionary lesson on training from scratch.
13. **Cursor blog** — https://www.cursor.com/blog. The explicit non-fine-tune strategy.
14. **Sierra AI** — https://sierra.ai/.

### Vendor surfaces (deep in Ch 37, 38)

15. **Together AI fine-tuning** — https://docs.together.ai/docs/fine-tuning-overview.
16. **Cohere Custom Models** — https://docs.cohere.com/docs/custom-models.
17. **Mistral Le Plateforme** — https://docs.mistral.ai/.
18. **AWS Bedrock + Anthropic** — https://aws.amazon.com/bedrock/anthropic/.
19. **Google Vertex AI tuning** — https://cloud.google.com/vertex-ai/docs/generative-ai/models/tune-models.

### Self-host stack

20. **Axolotl** — https://github.com/OpenAccess-AI-Collective/axolotl.
21. **LLaMA-Factory** — https://github.com/hiyouga/LLaMA-Factory.
22. **Unsloth** — https://github.com/unslothai/unsloth.
23. **vLLM** — https://github.com/vllm-project/vllm.

### Cost

24. **Lambda Labs GPU pricing** — https://lambdalabs.com/service/gpu-cloud.
25. **Hyperstack** (India GPUs) — https://www.hyperstack.cloud/.
26. **Together AI pricing** — https://www.together.ai/pricing.
27. **OpenAI pricing** — https://openai.com/api/pricing.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | OpenAI fine-tuning docs (skim + "When to use") | 30 min |
| 🔥 First | Hamel Husain "Fine-tuning is broken" | 30 min |
| 🔥 First | Sarvam blog (2 posts) | 30 min |
| Day 7 | Sebastian Raschka LoRA tips | 45 min |
| Day 7 | Together AI fine-tuning docs | 30 min |
| Day 8 | Eugene Yan LLM patterns | 30 min |
| Day 8 | Bloomberg GPT paper (abstract + intro only) | 20 min |
| Background | Harvey AI case studies | 30 min |
| Background | Klarna AI + 2025 walk-back coverage | 30 min |

---

## Closing

This chapter is the gate. The rest of Unit 5 hangs on the rung-selection rule:

> **Always try the lowest rung that could plausibly work. Move up only when measured eval says the lower rung has hit a wall.**

Carry that into every chapter that follows.

Next up: Ch 32, where we look at the train-from-scratch decision — Bloomberg GPT, Mistral, Sarvam, Krutrim, AI4Bharat — and answer when rung 9 is actually justified and when it's hubris. The default answer is "almost never." We'll prove it.
