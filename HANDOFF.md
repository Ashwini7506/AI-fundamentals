# HANDOFF — Current state of Project Ashwini

**Last updated:** 2026-05-03 (late evening — curriculum revised to 83 chapters; Unit 2 expanded; new chapters across Units 4, 5, 6, 8, 10, 11)
**Current day in course:** Day 2 → Day 3 transition
**Current unit:** Unit 2 — Prompting as a Product Discipline (now 6 chapters: Ch 8-13)

---

## Curriculum revision summary (2026-05-03)

After Ashwini flagged gaps (Skills, A2A, ADKs, Vertex/Bedrock, sandboxes, etc.), the curriculum was expanded from 70 → 83 chapters. New chapters written:

### Unit 2 (Prompting) — extended
- ✅ `chapter-13.md` — APIs Deep Dive (streaming, realtime, batch, files, vision, prompt caching, structured outputs)
- ✅ `chapter-09.md` Topic 9.1.5 added — structured generation libraries (Outlines, Instructor, Guidance)
- ✅ `chapter-10.md` — Topics 10.1.5 + 10.1.6 added (schema vs implementation; tool calling vs JSON-in-prompt). Topic 10.7 (Skills) rewritten for natural flow + DRY-PORCH explanation of why skills-as-multi-agent breaks at scale.

### Unit 4 (Agents) — anchor + 5 new chapters written
- ✅ `chapter-20.md` — **Skills vs ADKs vs Orchestration: Layered Architecture** (anchor, SAO + STOC + WAVE-O)
- ✅ `chapter-23.md` — ADKs comparison (AOGB + VSCC)
- ✅ `chapter-24.md` — Skills + Capability Libraries deep dive (FMP + NSVDA + BSV)
- ✅ `chapter-25.md` — A2A Protocol + Multi-Agent Coordination (HARD-MAP + TASCo + MULT)
- ✅ `chapter-26.md` — Computer Use & Browser Agents (AOMB + VIA-CHILDR)
- ✅ `chapter-27.md` — Code Execution Sandboxes (EDMR + NICEL + TRACE)

### Unit 5 (Specialization) — 2 new chapters
- ✅ `chapter-37.md` — Enterprise AI Platforms (VBA + CASES)
- ✅ `chapter-38.md` — On-Device & Edge AI (AQAG + PLST)

### Unit 6 (Data Strategy) — 1 new chapter
- ✅ `chapter-43.md` — Synthetic Data Generation (FERTILE + PSAR + DBLM + SCRIB)

### Unit 8 (Production) — 2 new chapters
- ✅ `chapter-57.md` — AI Gateways (LPOH + SCRIVOK)
- ✅ `chapter-58.md` — Voice & Realtime AI Stack (TASTE-T + PLVB)

### Unit 10 (Cross-functional) — 1 new chapter
- ✅ `chapter-70.md` — AI Workflow Tools (NMZP + VOLT + GORD)

### Unit 11 (Trust/Safety) — 1 new chapter
- ✅ `chapter-77.md` — 2024-2026 AI Incidents Catalogue (10 incidents with root cause + prevention)

### Pending (deferred to when each unit is written)
- ⏳ Unit 3 Ch 15 (Memory in AI Products) — needs Mem0 / Letta / Zep architectures incorporated when written
- ⏳ Unit 3, Unit 4 (existing chapters 21, 22, 28, 29, 30), Unit 5 (Ch 31-36), Unit 6 (Ch 39-42), Unit 7 (Ch 44-51), Unit 8 (Ch 52-56), Unit 9 (Ch 59-63), Unit 10 (Ch 64-69), Unit 11 (Ch 71-76), Unit 12, Unit 13 — all to be written on their respective days

### Critical mnemonics (this unit) — keep in head for interviews

| Concept | Mnemonic |
|---|---|
| 6 prompt elements | Real Cricket Teams Crush Every Final |
| 5 prompt patterns | Frank Cooks Roti Smartly Fast |
| 8 failure modes | POOR-CHRP |
| 4-element tool def | NDPR (Naya Doodhwala Padosi Roz) |
| Tool registry scoring | CHAIN-S |
| Tool design patterns | AICL |
| Tool failures | WAVE-PR |
| MCP capabilities | TPR |
| MCP build/adopt | HOST |
| MCP failures | VEDA |
| Adversarial attacks | JIDS |
| Adversarial defenses | PROMPT-D |
| Layer architecture | SAO + STOC |
| ADKs | AOGB + VSCC |
| Skills vendor flavors | FMP + NSVDA + BSV |
| Multi-agent patterns | HARD-MAP + TASCo + MULT |
| Computer Use defenses | VIA-CHILDR |
| Sandboxes | EDMR + NICEL + TRACE |
| API surfaces | STAR-FCVR + AURA-CD |
| Platforms | VBA + CASES |
| On-device | AQAG + PLST |
| Synthetic data | FERTILE + PSAR + DBLM + SCRIB |
| AI Gateways | LPOH + SCRIVOK |
| Voice stack | TASTE-T + PLVB |
| Workflow tools | NMZP + VOLT + GORD |
| DRY-PORCH | Why skills-as-multi-agent breaks at scale |

---

## Unit 2 — fully written

All chapters follow the doctrine validated on Unit 1:
- 6-beat per topic (concept → business problem → trap → fixes → forward pointer → action)
- Acrostic-sentence mnemonics for every matrix (e.g., "Real Cricket Teams Crush Every Final" for the 6 prompt elements)
- Bucket grouping for weighting where applicable
- Scoring rubrics with dealbreaker rules
- Skeletal scorecard templates (copy-paste ready)
- Concrete walkthroughs (Hindi/Hinglish examples — Dakshin alarm + UPI flows)
- Tasks in every chapter (since Ashwini asked: stack-based unit, every chapter has 4-5 actionable tasks)
- Forward pointers to later units (Skills foreshadowed in Ch 8, deferred to Unit 4 + Unit 8)

### Unit 2 chapters

- ✅ `units/02-prompting/project-sop.md` — Day-3 deliverable spec (Dakshin Prompting Design Doc, 6 sections, rubric)
- ✅ `chapter-08.md` — Prompting Beyond Tricks (mnemonics: Real Cricket Teams Crush Every Final + Frank Cooks Roti Smartly Fast + Smart Reviewers Roll Versions). Topic 8.2.5 foreshadows Skills.
- ✅ `chapter-09.md` — Prompt Failure Modes (mnemonic: POOR-CHRP + 5 R's debug loop + S×L severity matrix)
- ✅ `chapter-10.md` — Tool Use & Function Calling (NDPR + CHAIN-S + AICL + WAVE-PR)
- ✅ `chapter-11.md` — MCP (TPR capabilities + HOST decision + VEDA failures + the "ship your product as MCP server" strategy play)
- ✅ `chapter-12.md` — Adversarial Prompting (JIDS attacks + PROMPT-D defenses + 5 PER coverage rule + 24-hour incident runbook)

---

## Unit 1 doctrine pass — done

Every chapter in Unit 1 has been audited and upgraded for the 6-beat per-section doctrine (concept → business problem → trap → fixes → forward pointer → action). Diagrams added where they help intuition.

- Ch 1: Topics 1.3, 1.4, 1.5 rewritten with doctrine + 3-challenges diagram + token cost ASCII
- Ch 2: Strong opening framing + tokenize/forward-pass/sample diagram for Topic 2.1; hallucination business framing for Topic 2.2
- Ch 3: 4-camp portfolio diagram + "model selection is a PM problem" framing
- Ch 4: Senior-PM-signal framing + decision-tree diagram before Topic 4.1
- Ch 5: "Hardware is a PM problem" framing block
- Ch 6: Reasoning-as-product-strategy framing
- Ch 7: Multimodal-as-category-creating-bet framing + stack diagram

---

## What's done

### Meta files
- ✅ `README.md`
- ✅ `00-curriculum-index.md`
- ✅ `PURPOSE.md`
- ✅ `PROCESS.md`
- ✅ `PLAN.md`
- ✅ `CHECKLIST.md` (initial state)
- ✅ `HANDOFF.md` (this file)

### Capstone
- ✅ `capstone/DAKSHIN-SOP.md` (full SOP with 10 phases)

### Unit 1 — Foundations
- ✅ `units/01-foundations/project-sop.md`
- ✅ `units/01-foundations/chapter-01.md` — Why AI Product Management Exists
- ✅ `units/01-foundations/chapter-02.md` — How LLMs Work (PM mental model)
- ✅ `units/01-foundations/chapter-03.md` — The 2026 Model Landscape
- ✅ `units/01-foundations/chapter-04.md` — AI in the Business Value Chain
- ✅ `units/01-foundations/chapter-05.md` — AI Hardware & Infrastructure 101
- ✅ `units/01-foundations/chapter-06.md` — Reasoning Models (the o1/R1 paradigm)
- ✅ `units/01-foundations/chapter-07.md` — Multimodal Models

### Daily log
- ✅ `daily-logs/2026-05-02.md` — Day 1 log started

---

## What's in progress
- Ashwini reading Unit 1 chapters
- Ashwini drafting AI Strategy Memo for Dakshin (Phase 1 of capstone)

---

## What's next (Day 2 — 2026-05-03)

### When Ashwini opens chat tomorrow
1. He confirms what he completed from Day 1
2. Claude updates CHECKLIST.md
3. Claude conducts oral mock on Unit 1 (5-10 mins)
4. Claude writes Unit 2 chapters: Ch 8-12 (Prompting unit)
5. Claude generates Day 2 daily log + tasks

### Expected Day 2 output
- Ashwini submits Unit 1 project (AI Strategy Memo for Dakshin)
- Claude grades against the rubric in `units/01-foundations/project-sop.md`
- Ashwini reads Unit 2 chapters
- Ashwini begins Phase 2 of capstone (prompting design doc)

---

## Pending decisions / open questions

- None right now. All open questions resolved during course design.

---

## Resumption protocol

If Ashwini takes a break and comes back later:
1. Read this HANDOFF.md first
2. Read the most recent file in `daily-logs/`
3. Read CHECKLIST.md to see what's marked done
4. Confirm with Ashwini before generating new content

This file is the **single source of truth for current state.**
