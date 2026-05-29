# CAPSTONE SOP — DAKSHIN

**A voice-first vernacular AI commerce platform for the next billion Indian users.**

---

## 1. Goal / Outcome

Build a working prototype of Dakshin — an AI agent that an Indian user (especially low-digital-literacy, vernacular-speaking) can call from any phone (smartphone or feature phone) and:

- Speak in their preferred Indian language (Hindi, Tamil, Telugu, Bengali, Marathi, etc.)
- State a goal in natural language ("I want to order 1 kg rice")
- Have the agent execute the task end-to-end: discovery → cart → payment → confirmation
- Receive voice confirmation in the same language

**By Day 14, you must be able to:**

1. Demo a working voice flow for 1 commerce vertical (food OR groceries OR utilities)
2. Defend every architectural decision in a PM interview
3. Show the eval pipeline + production-readiness plan
4. Pitch it as a fundable product in 90 seconds

**Success metric:** A non-technical Indian user (age 60+, Hindi-speaker, no English) can call your prototype and successfully order one item without any human intervention.

---

## 2. Why this project exists

Dakshin tests every unit in this course:

| Unit | What Dakshin tests |
|---|---|
| 1 | AI strategy thinking — where AI fits in this product, what NOT to build with AI |
| 2 | Prompting — intent classification, slot-filling, tone management for elder users |
| 3 | RAG — over the catalog (rice brands, prices, availability) |
| 4 | Agents — task decomposition (find rice → confirm with user → add to cart → pay) |
| 5 | Specialization — fine-tuning for vernacular STT/TTS, intent classifiers per language |
| 6 | Data — sourcing speech data, privacy for elder users, IP for vernacular models |
| 7 | Eval — voice flow quality, intent accuracy, latency budget, dropout rate |
| 8 | Production — telephony integration, observability, cost per call |
| 9 | Scaling — from 100 testers to 100K users in 12 months |
| 10 | Cross-functional — eng + sales + ops + legal alignment |
| 11 | Trust/safety/regulation — consent, recording, payment security, DPDP |
| 12 | Architecture — voice-first vs app-first decision; build vs buy on Sarvam |

---

## 3. Inputs you start with

- Existing Daakwala codebase at `/Users/ashwinimishra/Documents/voice-family-agent` (rename pending)
- Bolna telephony integration (working — calls in/out)
- On-device Android executor (working — set_alarm functions end-to-end)
- Composio cloud BYOK for tool integrations
- This course's daily learnings

**You do NOT need to start from scratch.** You're extending Daakwala into Dakshin.

---

## 4. Phased process across 14 days

### Phase 1 (Days 1-2) — Strategy & Architecture
- Define the wedge — pick 1 commerce vertical (food, groceries, utility bills, or train tickets)
- Write strategy memo: who's the user, what's the wedge, why now, why us
- Architecture sketch: voice → STT → intent → action → TTS → voice

**Deliverable:** `/capstone/01-strategy-memo.md`

### Phase 2 (Day 3) — Prompting & Intent Layer
- Design intent classifier prompts for the 3 most common user goals in your vertical
- Build slot-filling prompts (extract item, quantity, address)
- Test on 10 example utterances per intent

**Deliverable:** `/capstone/02-prompting-doc.md` + working prompts in code

### Phase 3 (Day 4) — Knowledge & Catalog Layer
- Set up a small catalog (50-100 SKUs in your vertical)
- Build RAG over catalog (chunking, embedding, vector DB)
- Test retrieval accuracy on 20 queries

**Deliverable:** `/capstone/03-knowledge-architecture.md` + working RAG

### Phase 4 (Days 5-6) — Agent & Orchestration
- Wire the full agent: voice in → intent → catalog lookup → cart → payment → confirmation
- Use LangChain or CrewAI (your choice — defend it)
- One end-to-end happy-path call working

**Deliverable:** `/capstone/04-agent-design-doc.md` + working agent end-to-end

### Phase 5 (Days 7-8) — Specialization
- Decision memo: do we use Sarvam (vendor) or fine-tune our own STT/TTS?
- If fine-tune: do a small LoRA experiment on Hindi data
- If vendor: integrate Sarvam APIs

**Deliverable:** `/capstone/05-specialization-memo.md`

### Phase 6 (Day 9) — Data Strategy
- Where does training data come from?
- Privacy policy for recording user calls
- Data labeling pipeline plan

**Deliverable:** `/capstone/06-data-strategy.md`

### Phase 7 (Days 10-11) — Eval
- Define eval rubric: voice quality, intent accuracy, completion rate, fallback rate, user satisfaction
- Build 50-scenario golden set
- Run eval; document baseline scores

**Deliverable:** `/capstone/07-eval-rubric.md` + golden-set CSV

### Phase 8 (Day 12) — Production
- Observability plan (what to log, how to monitor)
- Cost plan (per-call cost, runway projections)
- SLA target

**Deliverable:** `/capstone/08-production-plan.md`

### Phase 9 (Day 13) — Scaling Plan
- 0 → 1K: pilot strategy
- 1K → 10K: cohort expansion
- 10K → 100K: scaling architecture changes

**Deliverable:** `/capstone/09-scaling-roadmap.md`

### Phase 10 (Day 14) — Defense + Pitch
- 90-second pitch (memorized)
- Full system walkthrough doc
- 5 mock interviews with me as interviewer

**Deliverable:** `/capstone/10-defense-doc.md` + pitch script

---

## 5. Success criteria (how I grade)

For final defense:

| Dimension | Pass bar | Excellent bar |
|---|---|---|
| Working demo | One end-to-end call works | 5/5 demo calls work flawlessly |
| Architecture defense | Can explain every layer | Can explain WHY each layer is what it is |
| Eval rigor | Defined metrics + golden set | Hit metrics + drift plan + per-cohort eval |
| Cost economics | Knows cost per call | Has unit economics path to profitability |
| Stakeholder alignment | Knows who owns what | Has decision rights map for the team |
| Pitch | 90-sec without notes | 90-sec compelling enough that an investor would say yes |

---

## 6. Time estimate

~50-60 hours total across 14 days. Most days 3-5 hours of capstone work after theory.

---

## 7. Common pitfalls

- **Scope creep** — don't try to do all 8 verticals. Pick ONE.
- **Over-engineering** — don't build perfect infrastructure on Day 4. Ship something ugly that works.
- **Skipping eval** — most builders forget eval. You shouldn't.
- **Vendor lock-in** — don't fully couple to Sarvam without an exit plan.
- **Ignoring cost** — voice is expensive. Track per-call cost from Day 1.

---

## 8. Stretch goals

- Multi-language switching mid-conversation
- Caller authentication (avoid stranger calls)
- Emergency escalation (if agent fails, route to human)
- Fundable pitch deck (10 slides) ready by Day 14
