# Chapter 4 — AI in the Business Value Chain

## The opening question

> *AI is everywhere. As a senior PM, where in MY product does AI actually belong — and where doesn't it?*

The wrong answer is "let's add AI everywhere." That's how you blow your AI budget, anger your customers, and create technical debt. The right answer is a **decision framework** for AI placement.

---

## Why "where AI belongs" is the senior PM signal

Junior PMs see AI features and ask *"what should we build?"* Senior PMs ask *"where does AI actually belong, and where doesn't it?"* The second question is harder, scarcer, and pays 2-3x more. **Every senior interview tests this.** The questions sound like:

- *"Walk me through a feature where you decided AI didn't belong."*
- *"How do you decide whether a feature should use AI?"*
- *"What's an AI feature you'd never ship?"*

A confident answer requires two maps: (1) the **5 patterns** where AI fits, (2) the **anti-patterns** where AI is the wrong tool. This chapter gives you both, plus the ROI test, the build-vs-buy tree, and the cost-center-vs-revenue-lever frame. **Use these as scaffolding for every AI feature decision in your career.**

```
            AI feature idea
                  │
         ┌────────┴────────┐
         ▼                 ▼
   Anti-pattern?       Fits 1 of 5 patterns?
   (4.2)               (4.1)
         │                 │
       SKIP              ROI test (4.3)
                            │
                       Build/Buy/Host (4.4)
                            │
                       Cost vs revenue framing (4.5)
                            │
                          SHIP
```

---

## Topic 4.1 — The 5 patterns of AI products

Every AI feature falls into one of five patterns. Memorize them.

### Pattern 1 — Copilot (assist, don't replace)

**User flow:** User initiates → AI suggests → user accepts/edits/rejects.

**Examples:**
- GitHub Copilot — suggests code, dev approves
- Notion AI summarize — user clicks, AI drafts, user edits
- Empuls Recognition Suggester — manager triggers, AI drafts message, manager sends

**When to use:** Task is creative or judgment-driven. Stakes are moderate. Human is willing to edit.

**Why it works:** Human stays in control. AI accelerates without replacing.

**PM design rules:**
- Make accept/edit/reject explicit
- Capture the edit (closed-loop training data)
- Default to "AI off" for power users who hate suggestions

---

### Pattern 2 — Agent (autonomous task execution)

**User flow:** User states goal → AI executes multi-step task → AI returns result.

**Examples:**
- Cursor's "agent mode" — write me code that does X
- Daakwala — call number, say "set alarm for 8am," alarm gets set
- Salesforce Agentforce — autonomous SDR

**When to use:** Task is well-defined, multi-step, and tool-using.

**Why it works:** Removes manual orchestration burden.

**PM design rules:**
- Set clear success criteria upfront
- Plan for failure modes (loops, wrong tool, hallucinated tool calls)
- HITL escalation when confidence drops
- Audit trail mandatory

---

### Pattern 3 — Search / Retrieval-Augmented (find what you need)

**User flow:** User asks question → AI retrieves relevant context → AI answers grounded in retrieved.

**Examples:**
- Perplexity — search → cite sources → answer
- Notion's Q&A — search workspace → answer with citations
- Glean (enterprise search) — search internal docs → answer

**When to use:** User has factual question. You have authoritative source data.

**Why it works:** Combines LLM reasoning with grounding. Reduces hallucination.

**PM design rules:**
- Always cite sources
- Show confidence
- Surface "don't know" gracefully when retrieval fails
- Keep retrieval index fresh

---

### Pattern 4 — Recommender (personalized suggestion)

**User flow:** User context (history, profile, current state) → AI ranks options → AI surfaces best.

**Examples:**
- Spotify Discover Weekly
- Netflix recommendations
- Amazon "customers also bought"
- AI-personalized email subject lines

**When to use:** Many candidate items. Per-user personalization beats one-size-fits-all. Engagement is success metric.

**Why it works:** Reduces choice overload. Increases engagement.

**PM design rules:**
- Diversity vs relevance tradeoff (filter bubble risk)
- Cold-start handling (new user → use proxy data or popular items)
- Explainability ("because you watched X")
- Exploration vs exploitation balance

---

### Pattern 5 — Generator (create from nothing)

**User flow:** User specifies intent → AI generates artifact → user uses or iterates.

**Examples:**
- Midjourney, DALL-E (image generation)
- ElevenLabs voice clones
- Claude / GPT generating an email
- Sora (video generation)

**When to use:** Creating something is expensive (time, skill); rough draft saves hours.

**Why it works:** Lowers cost of creation. Democratizes skilled output.

**PM design rules:**
- Iteration UX (regenerate, refine, fork)
- Quality variance — manage expectations
- Attribution and licensing on outputs
- Cost can spike (image gen is 10-100x text gen cost per call)

---

### The decision tree — pick the right pattern

```
Is the user creating something? → Generator
Is the user finding something? → Search/RAG
Is the user choosing from many options? → Recommender
Is the user delegating a multi-step task? → Agent
Is the user being assisted on their work? → Copilot
```

If multiple patterns apply, that's normal. Most real products are 2-3 patterns combined.

---

## Topic 4.2 — Where AI does NOT belong (the anti-patterns)

This is the senior PM signal. Most APMs only know "where AI fits." Senior PMs also know **where AI is the wrong tool.**

### Anti-pattern 1 — Deterministic compliance / regulatory logic

**Examples:** Tax calculation, KYC verification rules, GDPR consent flows, payment processing.

**Why AI fails:** These need exact, auditable, repeatable logic. Probabilistic outputs are unacceptable. A 0.01% error rate on 10M transactions = 1000 lawsuits.

**What to use instead:** Rule-based engines. AI can ASSIST (e.g., classify documents into rule categories) but never decide.

---

### Anti-pattern 2 — Real-time control loops

**Examples:** Trading systems (sub-millisecond), industrial control (factory robots), self-driving steering decisions.

**Why AI fails:** LLM inference latency (100ms-3s) is too slow. Cost too high.

**What to use instead:** Specialized small models, hand-tuned controllers, or non-AI rule systems.

---

### Anti-pattern 3 — Tasks where deterministic UX is the value

**Examples:** Calculator, search filters (price < $50), navigation menus.

**Why AI fails:** User expects instant, predictable response. AI adds latency, cost, uncertainty for zero benefit.

**What to use instead:** Just code it.

---

### Anti-pattern 4 — Where mistakes have catastrophic cost and human can't intervene

**Examples:** Medical diagnoses sent directly to patients (without doctor review), legal decisions affecting people's lives, autonomous weapons.

**Why AI fails:** Hallucination → real-world harm. Even 99.9% accuracy is unacceptable when stakes are life/death.

**What to use instead:** AI as decision support, not decision maker. Human in the loop is non-negotiable.

---

### Anti-pattern 5 — Tasks better solved by good UX

**Examples:** "Help me find what I want" — sometimes a better filter UI beats an AI search. "Help me write" — sometimes a template beats an AI draft.

**Why AI fails:** AI is expensive AND inferior to a good non-AI solution.

**What to use instead:** Better design.

---

### The "AI fit" checklist

For any feature you're considering AI for, answer:

- [ ] Is the task probabilistic-tolerant (some variance acceptable)?
- [ ] Is the cost-per-call sustainable at expected volume?
- [ ] Is eval feasible (can you tell when it's working)?
- [ ] Can failure modes be handled gracefully in UX?
- [ ] Is non-AI baseline (good UX, rules) clearly inferior?

If all 5 are yes → AI fits.
If any are no → reconsider.

---

## Topic 4.3 — ROI framework for AI features

### The 4-quadrant model

```
                        HIGH IMPACT
                            ↑
             [Q2: build]    |    [Q1: build first]
                            |
        ←————————————————————+————————————————————→
        LOW EFFORT          |          HIGH EFFORT
                            |
             [Q3: maybe]    |    [Q4: skip]
                            |
                            ↓
                        LOW IMPACT
```

Standard 2x2 — apply to AI features.

### What changes for AI features specifically

**Effort axis** is harder to estimate because:
- Eval design takes longer than feature build
- Cost economics are uncertain
- Vendor dependencies add risk

**Impact axis** is harder to estimate because:
- Quality variance — feature might score great in offline eval but flop with users
- Cost might offset value — saved hours but at $X/call

### The 5-question ROI test

Before greenlighting any AI feature:

1. **What's the user value, in concrete terms?** (Saves X minutes, reduces Y errors, unlocks Z task)
2. **What's the cost per call, fully loaded?** (LLM tokens + retrieval + post-processing)
3. **What's the eval cost?** (Time to build golden set, run A/B)
4. **What's the failure cost?** (Customer trust if it hallucinates, support tickets, brand damage)
5. **What's the opportunity cost?** (What didn't get built because we built this)

### Example: ROI on Notion AI Q&A

- **Value:** users answer their own questions instead of asking colleagues. Saves ~5-10 min/query.
- **Cost per call:** ~$0.01-$0.05 (Claude Sonnet, RAG over workspace)
- **Eval cost:** Notion built golden sets, A/B tested rollout
- **Failure cost:** Wrong answer = customer trust damage. Need confidence display + citations.
- **Opportunity cost:** Engineering hours not on Calendar, Forms, etc.

Notion shipped it. ROI positive at scale because their workspace data is high-quality (people pay for clean docs).

### Example: ROI on AI feature for utility bill payment app

- **Value:** AI reads your bill and pays it for you
- **Cost per call:** ~$0.02 (vision + reasoning)
- **Eval cost:** very high (need to handle every bill format, regional variants)
- **Failure cost:** **catastrophic** (paid wrong amount, paid wrong account, missed deadline)
- **Opportunity cost:** vs adding more billers manually

Most utility apps **don't** ship this. Failure cost is too high vs the savings. **The non-AI solution (templates + barcode scan) is good enough.**

---

## Topic 4.4 — Build vs buy vs API (the cardinal decision)

### The 3 paths and when each wins

| Path | Wins when | Loses when |
|---|---|---|
| **Build (in-house ML)** | (a) Domain is unique enough that vendor models can't compete. (b) Volume is high enough that self-host saves >$1M/yr. (c) Team has ML talent. | High initial cost. Talent hiring is bottleneck. Slow to iterate. |
| **Buy (vendor API)** | (a) Capability is general (vendor models nail it). (b) Volume is low or unpredictable. (c) Team is small. | Cost compounds at scale. Vendor lock-in. Lack of control. |
| **Open-source self-host** | (a) Privacy / data residency requires on-prem. (b) Volume is steady-high. (c) Team can run infra. | Less capable than frontier closed at the very high end. Infra burden. |

### The decision tree

```
Step 1: Does any vendor offer this capability today?
   - No → BUILD
   - Yes → continue

Step 2: What's your monthly volume?
   - <100K calls/month → BUY (vendor API)
   - 100K-1M/month → BUY with monitoring
   - 1M-10M/month → consider hybrid (cheap tasks self-host, hard tasks API)
   - >10M/month → SELF-HOST + API for frontier tasks

Step 3: Privacy / data residency?
   - Strict → SELF-HOST or sovereign vendor
   - Standard → API or hybrid

Step 4: Capability advantage matters?
   - Yes (frontier-quality is differentiator) → BUY
   - No (good-enough wins) → SELF-HOST cheaper model

Step 5: Team capacity?
   - Small (no ML team) → BUY
   - Medium (have eng but no ML) → BUY + invest in team
   - Large (ML team exists) → SELF-HOST or BUILD
```

### The 2026 reality (most companies)

- Default: **API** (closed vendor) for hard tasks
- Hybrid: **Open-weights self-host** for cheap routine
- Specialized: **Vendor APIs** for specific capabilities (Whisper, Sarvam STT, ElevenLabs TTS)
- Custom training: only for **deep domain advantage**

### Practical exercise — Build/buy/API for Dakshin layers

| Layer | Build / Buy / Open-host? | Why |
|---|---|---|
| STT (Indian languages) | ? | ? |
| LLM (intent + dialogue) | ? | ? |
| TTS (Indian languages) | ? | ? |
| Telephony | ? | ? |
| Catalog DB | ? | ? |
| Vector store for RAG | ? | ? |

*Fill in. Defend each choice in 1-2 sentences. 30 min. Save in capstone folder.*

---

## Topic 4.5 — AI as cost center vs revenue lever

A subtle but critical strategic distinction.

### AI as cost center
- AI replaces existing labor cost (e.g., AI customer support replaces human agents)
- Goal: reduce cost-per-ticket
- ROI: human-agent cost minus AI cost
- Examples: Intercom Fin, Salesforce Service Cloud AI

### AI as revenue lever
- AI enables new product capability that customers pay more for
- Goal: increase ARPU or close more deals
- ROI: incremental revenue minus AI cost
- Examples: Notion AI ($10/mo upsell), Salesforce Einstein, GitHub Copilot

### The strategic difference

| | Cost center AI | Revenue lever AI |
|---|---|---|
| Pricing | Reduces existing cost | Adds to existing price |
| Stakeholder | Operations, support, finance | Product, sales |
| Eval focus | Accuracy that doesn't increase escalations | Customer retention, upsell rate |
| Risk profile | Low (worst case = restore human) | High (over-promise = churn) |

### Why this matters for PM career

If you're an AI PM at a cost-center role: you're optimizing **savings**. Career growth is plateaued.

If you're an AI PM at a revenue-lever role: you're driving **growth**. Career growth is uncapped.

**Pick revenue-lever roles when you can.** They pay more (you're driving revenue, not saving cost) and the work is more strategic.

---

## PM checklist — apply this chapter

- [ ] I can name the 5 AI product patterns and give an example of each
- [ ] I can name 3 anti-patterns where AI doesn't belong
- [ ] I have an ROI checklist I apply before recommending any AI feature
- [ ] I know the build / buy / open-host decision tree
- [ ] I can articulate cost center vs revenue lever positioning
- [ ] I have decided each layer of Dakshin: build / buy / open-host

---

## Self-check questions

1. Give 3 examples of features that LOOK like AI fits but actually don't.
2. What's the difference between a copilot pattern and an agent pattern?
3. Why is "use AI for tax calculation" a bad idea even if AI is 99.9% accurate?
4. Cost center vs revenue lever — which is harder to PM, and why?
5. When would you self-host an open model instead of using a vendor API?
6. What are the 3 layers of vendor lock-in you must plan for?

---

## Common interview questions on this chapter

**Q: "How do you decide whether a feature should use AI?"**
> *Apply 5-question framework: (1) is task probabilistic-tolerant, (2) is cost-per-call sustainable, (3) is eval feasible, (4) does UX handle failure gracefully, (5) is non-AI baseline clearly worse. If all 5 yes, AI fits. Then pick which of 5 patterns (copilot, agent, search, recommender, generator). Then build/buy/host decision based on volume + privacy + team.*

**Q: "Walk me through a situation where you'd push back on adding AI."**
> *Real example: regulatory compliance task at a fintech. Requires exact, auditable rules. AI hallucinations at 0.01% rate × 10M transactions = lawsuits. Pushed for rules engine + AI as classifier on top to reduce manual review (cost center reduction without compliance risk). The "AI doesn't belong here" insight is the senior signal.*

**Q: "Cost center AI vs revenue lever AI — which would you target as a senior AI PM?"**
> *Revenue lever, almost always. Cost center work plateaus career and pays less. Revenue lever work tied to ARR growth is what scales career. Specific example: at OutX, FunnelMind started cost-center (reducing churn-management labor) but evolved into revenue-lever (CLTV +10%). Designing for the revenue-lever framing from Day 1 changes architecture decisions.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Foundational frameworks

1. **NfX — "How AI changes the SaaS playbook"**
   - https://www.nfx.com/post/ai-saas-playbook
   - VC framing on AI as cost center vs revenue lever.

2. **a16z — "Who Owns the Generative AI Platform?"**
   - https://a16z.com/who-owns-the-generative-ai-platform/
   - Build / buy decisions at the platform level.

3. **First Round — "What I Learned Watching All 213 YC S24 Companies Pitch in 47 Days"**
   - Search "First Round YC AI"
   - Pattern matching on AI product types from cohort.

### 🎯 The 5 patterns in practice

4. **OpenAI — "Practices for Governing Agentic AI Systems"**
   - https://openai.com/index/practices-for-governing-agentic-ai-systems/
   - Agent pattern at the model lab level.

5. **Anthropic — "Building effective agents"**
   - https://www.anthropic.com/research/building-effective-agents
   - The canonical Anthropic agent design guide. **Required reading.**

6. **Notion AI launch retrospective**
   - https://www.notion.so/blog/notion-ai
   - Real PM artifact for shipping copilot pattern.

### 🎯 ROI and decision frameworks

7. **Reforge — "Building AI Products"**
   - https://www.reforge.com/
   - Search AI Products program. Strong AI PM thinking.

8. **Marty Cagan — "AI for Product Managers"**
   - https://www.svpg.com/
   - Search "AI" on SVPG. PM craft applied to AI.

9. **Lenny Rachitsky — "How AI is changing product management"**
   - https://www.lennysnewsletter.com/
   - Multiple newsletter issues + podcast episodes.

### 🎯 Build vs buy decision

10. **a16z — "The Generative AI Reference Architecture"**
    - https://a16z.com/emerging-architectures-for-llm-applications/
    - Layer-by-layer build/buy framing.

11. **AWS — "Build vs Buy AI"** whitepaper
    - https://aws.amazon.com/
    - Search build vs buy AI. Vendor framing but useful framework.

### 🎯 Anti-patterns / where AI doesn't fit

12. **Hamel Husain — "Where AI products fail"**
    - https://hamel.dev/blog/posts/
    - Multiple blog posts on AI failure modes.

13. **Air Canada chatbot ruling** (2024)
    - Search "Air Canada Moffatt 2024 court ruling"
    - Legal precedent for AI hallucination liability.

### 🎯 Real-world case studies

14. **Cursor AI engineering blog**
    - https://www.cursor.com/blog
    - Routing logic + model choices for production AI IDE.

15. **Glean** — enterprise search
    - https://www.glean.com/blog
    - RAG pattern for enterprise context.

16. **Intercom Fin (AI customer support) blog**
    - https://www.intercom.com/blog/
    - Cost-center AI executed well.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Anthropic "Building effective agents" | 60 min — required |
| 🔥 First | a16z "Generative AI Reference Architecture" | 30 min |
| 🔥 First | NfX "AI SaaS playbook" | 30 min |
| Day 2 | Marty Cagan AI PM essays | 30 min |
| Day 2 | Cursor / Glean / Notion AI engineering blog (one each) | 45 min total |
| Background | Lenny / First Round AI content | ongoing |
