# THE AI PRODUCT MANAGER'S HANDBOOK

**A 14-day mastery course written as a book.**
**Author:** Ashwini Mishra
**Co-author / Teacher:** Claude
**Started:** 2026-05-02
**Curriculum revision:** 2026-05-03 (+13 chapters added for Skills, ADKs, A2A, Vertex/Bedrock, sandboxes, gateways, voice stack, synthetic data, workflow tools, incidents catalogue, APIs deep dive)

---

## How to read this book

This is both a **course** and a **reference book**.

- As a course: follow the daily structure. 14 days, ~5 chapters per day average, ~5-7 hours/day.
- As a reference: jump to any unit/chapter when you need it.

Each chapter has:
1. The opening question — what real problem this chapter answers
2. Topics with 6-beat doctrine (concept → business problem → trap → fixes → forward pointer → action)
3. Mnemonics (acrostic-sentence) for every multi-dimension matrix
4. Skeletal scorecards / templates copy-paste-ready
5. Concrete walkthroughs with Indian / Hinglish examples
6. Tasks for the reader (every chapter has 3–6 actionable tasks)
7. PM checklist
8. Self-check questions
9. Interview questions + full plain-English model answers
10. Cited resources & further reading

Each unit has:
- A per-unit project (proves working knowledge of that unit)
- A project SOP (Standard Operating Procedure)

The capstone project (**Dakshin** — voice-first AI commerce for Indian vernacular users) runs across all 14 days.

---

## INDEX

### PART I — Foundations

#### Unit 1 — AI as a Product Discipline *(Days 1-2)*
- Ch 1: Why AI Product Management Exists
- Ch 2: How LLMs Work (PM mental model, no math)
- Ch 3: The 2026 Model Landscape
- Ch 4: AI in the Business Value Chain
- Ch 5: AI Hardware & Infrastructure 101
- Ch 6: Reasoning Models (the o1/R1 paradigm)
- Ch 7: Multimodal Models (vision, audio, video)

### PART II — The Stack

#### Unit 2 — Prompting as a Product Discipline *(Day 3)*
- Ch 8: Prompting Beyond Tricks
- Ch 9: Prompt Failure Modes (now includes structured generation libraries: Outlines, Instructor, Guidance)
- Ch 10: Tool Use & Function Calling (now includes Topic 10.7: Skills introduction)
- Ch 11: MCP (Model Context Protocol)
- Ch 12: Adversarial Prompting Deep Dive
- **Ch 13: APIs Deep Dive — streaming, realtime, batch, files, vision, prompt caching, structured outputs** *(new)*

#### Unit 3 — Knowledge Systems (RAG, Memory, Context) *(Day 4)*
- Ch 14: Retrieval Augmented Generation (RAG)
- Ch 15: Memory in AI Products (now includes Mem0, Letta, Zep architectures)
- Ch 16: Context Engineering as Strategy
- Ch 17: Embedding Models Deep Dive
- Ch 18: Vector DB Internals
- Ch 19: GraphRAG vs Vanilla RAG

#### Unit 4 — Agents & Multi-Agent Systems *(Days 5-6)*
- **Ch 20: Skills vs ADKs vs Orchestration — the Layered Architecture Decision** *(new, anchor)*
- Ch 21: What is an Agent + Multi-Agent Patterns
- Ch 22: Orchestration Frameworks Deep Dive (LangGraph, CrewAI, AutoGen, DSPy, Semantic Kernel)
- **Ch 23: Agent Development Kits (ADKs) — Anthropic / OpenAI / Google / Bedrock** *(new)*
- **Ch 24: Skills + Capability Libraries — registry design, scoping, system vs user skills** *(new)*
- **Ch 25: A2A Protocol + Multi-Agent Coordination** *(new)*
- **Ch 26: Computer Use & Browser Agents** *(new)*
- **Ch 27: Code Execution Sandboxes — E2B, Daytona, Modal, Replit Runtime** *(new)*
- Ch 28: Agentic Product Patterns + Sandboxing & Security
- Ch 29: Persistent / Long-Running Agents
- Ch 30: Agent Observability & Debugging

#### Unit 5 — Specialization (Fine-tuning, Training, Local Models) *(Days 7-8)*
- Ch 31: Why Fine-Tune (and when not to)
- Ch 32: Training LLMs from Scratch (the strategic view)
- Ch 33: Methods of Specialization (LoRA, RLHF, DPO, Constitutional AI)
- Ch 34: Local Models in Production
- Ch 35: Distillation
- Ch 36: Inference-Time Compute (the o1 paradigm)
- **Ch 37: Enterprise AI Platforms — Vertex AI / AWS Bedrock / Azure AI Foundry** *(new)*
- **Ch 38: On-Device & Edge AI — Apple Intelligence / Qualcomm AI Stack / Android AICore** *(new)*

### PART III — Operations

#### Unit 6 — Data Strategy *(Day 9)*
- Ch 39: Why Data is the Real Moat
- Ch 40: Data Privacy at Scale
- Ch 41: Data Licensing & IP
- Ch 42: The Data Flywheel as Strategy
- **Ch 43: Synthetic Data Generation** *(new)*

#### Unit 7 — Evaluation: The AI PM's Core Craft *(Days 10-11)*
- Ch 44: Why Eval is THE AI PM Skill
- Ch 45: Eval Methodology Spectrum
- Ch 46: Eval for Different AI Types (prompts, RAG, agents, fine-tuned, multimodal)
- Ch 47: Eval at Scale
- Ch 48: Eval as Cross-Functional Practice
- Ch 49: Eval Frameworks & Tools 2026 (incl. Braintrust, Patronus, Galileo)
- Ch 50: Eval Metrics Deep Dive (BLEU, ROUGE, BERTScore, factuality)
- Ch 51: Red-Teaming Methodology

#### Unit 8 — Production AI *(Day 12)*
- Ch 52: AI in Production
- Ch 53: Observability for AI
- Ch 54: Cost Engineering for AI Products
- Ch 55: Serving Infrastructure Deep Dive (vLLM, TGI, TensorRT-LLM)
- Ch 56: Multi-Provider Architecture (failover, vendor diversification)
- **Ch 57: AI Gateways — LiteLLM / Portkey / OpenRouter / Helicone** *(new)*
- **Ch 58: Voice & Realtime AI Stack — Pipecat / LiveKit / Vapi / Bolna / Exotel** *(new)*

#### Unit 9 — Scaling AI Products from 0 → 100K *(Day 13)*
- Ch 59: 0 → 1 (validation)
- Ch 60: 1 → 100 (early scale)
- Ch 61: 100 → 10K (real scale)
- Ch 62: 10K → 100K (enterprise scale)
- Ch 63: Rollout Strategies for AI (canary, dark launch, cohort gating)

### PART IV — Strategy & Leadership

#### Unit 10 — AI PM as Cross-Functional Leader *(Day 14)*
- Ch 64: AI PM as the Bridge
- Ch 65: Stakeholder Management
- Ch 66: AI PRDs as Product Artifacts
- Ch 67: Vendor & Build-Buy-Partner Decisions
- Ch 68: Marketing, Sales, CS for AI Products
- Ch 69: The AI Org Structure Decision (CoE vs distributed)
- **Ch 70: AI Workflow Tools — n8n / Make / Zapier-with-AI / Pipedream** *(new)*

#### Unit 11 — Trust, Safety, Regulation *(Day 14)*
- Ch 71: Hallucination — The Hardest Problem
- Ch 72: Alignment & RLHF
- Ch 73: Safety, Bias, Moderation
- Ch 74: Regulation 2026 (EU AI Act, DPDP, GDPR, HIPAA, SOC2)
- Ch 75: Safety Evals & Frameworks (NIST AI RMF, HELM)
- Ch 76: AI Liability & Indemnity
- **Ch 77: 2024-2026 Real-World AI Incidents Catalogue — DPD / Air Canada / NYC MyCity / Replika / Cursor leak** *(new)*

#### Unit 12 — AI Strategy & Architecture *(Day 14)*
- Ch 78: Designing AI Systems at Company Level
- Ch 79: Vendor Lock-In Strategy
- Ch 80: Make-or-Break AI Architecture Decisions

### PART V — Mastery

#### Unit 13 — Capstone Defense + Interview Mastery *(Day 14)*
- Ch 81: Bringing It All Together (Dakshin walkthrough)
- Ch 82: AI PM Interview Mastery
- Ch 83: Career Strategy

---

**Total chapters: 83** (was 70 in v1; 13 new chapters added in revision).

---

## CAPSTONE PROJECT — DAKSHIN

A voice-first vernacular AI commerce platform for the next billion Indian users. Built across all 14 days. SOP at `/capstone/DAKSHIN-SOP.md`.

---

## PER-UNIT PROJECTS

| Unit | Project |
|---|---|
| 1 | AI Strategy Memo for Dakshin |
| 2 | Prompting Design Doc for Dakshin (system prompt + tool registry + MCP plan + adversarial set + API+versioning policy) |
| 3 | Knowledge Architecture Spec for Dakshin |
| 4 | Agent System Design Doc for Dakshin (incl. skill registry + ADK choice + sub-agent topology + sandbox plan) |
| 5 | Specialization Decision Memo (incl. platform choice: Vertex / Bedrock / on-device) |
| 6 | Data Strategy Plan (incl. synthetic data plan) |
| 7 | Full Eval Rubric + Golden Set + Eval Tooling Choice |
| 8 | Production Observability + Cost + Gateway + Voice Stack Plan |
| 9 | Scaling Roadmap (0 → 100K) |
| 10 | Stakeholder Map + AI PRD + Workflow-Tool Decision |
| 11 | Trust/Safety/Regulation Memo + Incident Response Runbook |
| 12 | AI Strategy Architecture Doc |
| 13 | Capstone Defense + 5 Mock Interviews |

---

## DAILY SCHEDULE (revised for 83 chapters)

| Day | Date | Unit | Chapters | Hrs |
|---|---|---|---|---|
| 1 | 2026-05-02 | Unit 1 | Ch 1, 2, 3, 4 | ~6 |
| 2 | 2026-05-03 | Unit 1 | Ch 5, 6, 7 + Unit 1 project | ~6 |
| 3 | 2026-05-04 | Unit 2 | Ch 8, 9, 10, 11, 12, 13 + Unit 2 project | ~7 |
| 4 | 2026-05-05 | Unit 3 | Ch 14, 15, 16, 17, 18, 19 + Unit 3 project | ~7 |
| 5 | 2026-05-06 | Unit 4 (part 1) | Ch 20, 21, 22, 23, 24 | ~6 |
| 6 | 2026-05-07 | Unit 4 (part 2) | Ch 25, 26, 27, 28, 29, 30 + Unit 4 project | ~7 |
| 7 | 2026-05-08 | Unit 5 (part 1) | Ch 31, 32, 33, 34 | ~5 |
| 8 | 2026-05-09 | Unit 5 (part 2) | Ch 35, 36, 37, 38 + Unit 5 project | ~6 |
| 9 | 2026-05-10 | Unit 6 | Ch 39, 40, 41, 42, 43 + Unit 6 project | ~6 |
| 10 | 2026-05-11 | Unit 7 (part 1) | Ch 44, 45, 46, 47 | ~5 |
| 11 | 2026-05-12 | Unit 7 (part 2) | Ch 48, 49, 50, 51 + Unit 7 project | ~6 |
| 12 | 2026-05-13 | Unit 8 | Ch 52, 53, 54, 55, 56, 57, 58 + Unit 8 project | ~7 |
| 13 | 2026-05-14 | Unit 9 | Ch 59, 60, 61, 62, 63 + Unit 9 project | ~5 |
| 14 | 2026-05-15 | Units 10-13 | Ch 64-83 + capstone defense + mocks | ~10 |

---

## WHERE THINGS LIVE

```
Project Ashwini/
├── 00-curriculum-index.md          ← this file
├── README.md                        ← book intro / how to read
├── PROCESS.md                       ← how Ashwini + Claude work
├── PURPOSE.md                       ← why this course
├── PLAN.md                          ← the 14-day plan
├── HANDOFF.md                       ← current state
├── CHECKLIST.md                     ← progress tracker
├── units/
│   ├── 01-foundations/              (Ch 1-7)
│   ├── 02-prompting/                (Ch 8-13)
│   ├── 03-knowledge-systems/        (Ch 14-19)
│   ├── 04-agents/                   (Ch 20-30)
│   ├── 05-specialization/           (Ch 31-38)
│   ├── 06-data-strategy/            (Ch 39-43)
│   ├── 07-evaluation/               (Ch 44-51)
│   ├── 08-production/               (Ch 52-58)
│   ├── 09-scaling/                  (Ch 59-63)
│   ├── 10-cross-functional/         (Ch 64-70)
│   ├── 11-trust-safety/             (Ch 71-77)
│   ├── 12-ai-strategy/              (Ch 78-80)
│   └── 13-capstone-mastery/         (Ch 81-83)
├── capstone/
│   ├── DAKSHIN-SOP.md
│   ├── DAKSHIN-progress.md
│   └── code/
├── daily-logs/
│   └── YYYY-MM-DD.md
└── glossary.md (built incrementally)
```
