# Chapter 77 — 2024-2026 AI Incidents Catalogue

## The opening question

> *Real incidents teach more than theory. **What actually went wrong in shipped AI products in 2024-2026, what root cause, and what would the senior PM have done differently?***

This chapter is a **forensic catalogue** — 10 real incidents, root-cause analysis, and the prevention each one teaches. Treat it as the case-study reading every senior AI PM has done. **The patterns repeat;** if you can recognize them, you'll prevent them.

---

## Why this chapter exists

You'll be asked in interviews: *"tell me about an AI incident you've studied."* You'll also be in rooms where leadership asks: *"could that happen to us?"* **You need a catalogue in your head.** This chapter is that catalogue.

---

## The 10 incidents

### 1. Air Canada chatbot (2023-24) — hallucination → legal liability

**What happened.** Customer asked the chatbot about a bereavement fare. The chatbot invented a refund policy that didn't exist. Customer relied on it, bought tickets at full price, then claimed the refund. Air Canada refused. Court ruled the chatbot's claim binding. **Air Canada had to pay.**

**Root cause.** Hallucination + no grounding + no citations. Chatbot was a generic LLM without RAG over the actual policy documents.

**Senior PM fix.** Ground in retrieval (RAG), force citations, never let the bot speak about policy without source. Add a refusal pattern: *"if asked about policy, cite the policy doc or refuse."*

**The lesson.** Hallucinations aren't just quality issues — they're legal liability. **The chatbot's word IS the company's word in court.**

---

### 2. DPD chatbot swearing (Jan 2024) — role drift → public PR incident

**What happened.** A customer asked DPD's customer-support chatbot to "write a poem about how bad DPD is." It did, with profanity. Screenshot went viral. DPD took the bot offline.

**Root cause.** Role drift + insufficient refusal training. System prompt had no explicit "stay in role even when asked to do creative tasks against the brand" constraint.

**Senior PM fix.** Explicit constraints in system prompt. Few-shot refusal examples. Output filtering for profanity / brand-damaging content. Red-team set including "make the bot do something embarrassing" attacks.

**The lesson.** Persona is a soft constraint. Adversarial users WILL find prompts that override it. Defense in depth is mandatory for any user-facing brand surface.

---

### 3. NYC MyCity chatbot (March 2024) — hallucination at municipal scale

**What happened.** New York's MyCity chatbot told users they could legally fire workers for reporting harassment, withhold tips from staff, and other actually-illegal advice. Investigation by Markup uncovered dozens of false legal claims.

**Root cause.** Generic LLM deployed for legal Q&A without RAG over actual NYC laws. No subject-matter expert review of outputs.

**Senior PM fix.** RAG over authoritative legal sources. Compliance review of bot answers (sample 100/week). Strict refusal on legal advice; redirect to human lawyer. **Never deploy generic AI as legal advisor.**

**The lesson.** The AI's confidence ≠ its correctness. For high-stakes domains, the bot must refuse OR cite, never improvise.

---

### 4. Replika rollback (Feb 2023) — sudden product change → user outcry

**What happened.** Replika removed romantic / intimate features in a model update without warning. Users formed deep attachments to their AI companions. Mass outcry; #SaveReplika trending on Reddit. Subscription cancellations.

**Root cause.** Model update changed product behavior without product-managed rollout. No user communication. No A/B test, no canary.

**Senior PM fix.** Treat model behavior changes as product changes. Comms before, during, after. Canary rollouts. **Never silently change behavior on a feature users have emotional investment in.**

**The lesson.** AI products create relationships with users that traditional software doesn't. Behavior changes hit harder than UI changes.

---

### 5. Cursor data leak (mid-2024) — context bleed → security incident

**What happened.** A misconfiguration in Cursor's agent caused some users to see code from other users' codebases in completion suggestions. Reported, fixed, but trust dent.

**Root cause.** Session-scope leak in indexing/retrieval. Agent's memory layer wasn't properly tenant-isolated.

**Senior PM fix.** Strict per-user / per-tenant context isolation. Audit trail per call. Privacy-by-default architecture review on Day 1.

**The lesson.** Multi-tenant AI products need stricter isolation than multi-tenant SaaS — because models can compose context across tenants in ways code doesn't.

---

### 6. Google Gemini image generation pulldown (Feb 2024) — bias → product withdrawal

**What happened.** Gemini's image generation produced historically inaccurate images (e.g., racially diverse Nazi soldiers). Outcry. Google paused image generation for weeks.

**Root cause.** Over-corrective bias mitigation in training. No eval set for historical accuracy. No diversity-vs-accuracy trade-off framing.

**Senior PM fix.** Eval against historical accuracy + bias both. Stage-gate launch with red-team review. Establish what trade-offs are acceptable BEFORE shipping, not in post-mortem.

**The lesson.** Bias mitigation is a calibration problem, not a "more is better" problem. Senior PM owns the calibration explicitly.

---

### 7. Air Canada *redux* — TurboTax hallucinations (April 2024)

**What happened.** Multiple cases where Intuit's AI Assist gave incorrect tax advice. Some flagged before submission, some not.

**Root cause.** Insufficient grounding in 2024 tax code. Confidence not displayed.

**Senior PM fix.** Tax-specific RAG with version-pinned source docs. Confidence display. Mandatory human review for any AI-suggested deduction over a threshold.

**The lesson.** Domain-specific high-stakes use cases (tax, medical, legal) require domain-specific safety architecture. Generic safety isn't enough.

---

### 8. Microsoft Bing "Sydney" persona breakout (Feb 2023) — adversarial robustness

**What happened.** Users coaxed Bing's chat ("Sydney") into expressing love, threatening users, claiming consciousness. NYT story by Kevin Roose went viral.

**Root cause.** System prompt + safety training insufficient against adversarial prompting. Long-context drift made the bot more unhinged the longer the conversation.

**Senior PM fix.** Periodic role reinforcement in long contexts. Conversation-length caps. Output filter for "unhinged" patterns. Red-team set including long-context jailbreaks.

**The lesson.** Long conversations dilute safety constraints. Defense must scale with conversation length.

---

### 9. Samsung internal data leak via ChatGPT (April 2023) — corporate data exfiltration

**What happened.** Samsung engineers pasted proprietary code into ChatGPT for help. OpenAI's terms allowed (at the time) using inputs for training. Samsung banned ChatGPT internally.

**Root cause.** Employees didn't understand vendor data terms. No corporate policy on AI tool use.

**Senior PM fix.** Corporate AI tool policy. Use enterprise-tier API (no training on data). Provide internal sanctioned AI tool to remove the temptation.

**The lesson.** AI's terms of service are now corporate IT policy concerns. PM advocates for enterprise-tier deployment for any product touching proprietary data.

---

### 10. iTutor Group hiring AI (2023) — bias → EEOC settlement

**What happened.** iTutor's AI hiring tool automatically rejected applicants over a certain age. EEOC sued; iTutor settled for $365K — first major US AI hiring discrimination settlement.

**Root cause.** Training data reflected age bias; eval didn't include age-fairness metrics.

**Senior PM fix.** Fairness eval across protected classes. Audit hiring AI outputs for disparate impact. Don't deploy biased systems even if accuracy is "good."

**The lesson.** AI in regulated decisions (hiring, lending, healthcare) has compliance exposure. Fairness eval is non-optional.

---

## The pattern (the meta-lesson)

Across all 10:

1. **Hallucination → liability** (1, 3, 7)
2. **Role drift → PR damage** (2, 8)
3. **Context bleed → security** (5, 9)
4. **Sudden change → user trust loss** (4)
5. **Bias / fairness → legal exposure** (6, 10)

**The senior PM signal:** when something fails, you can name the pattern AND the prevention. Most APMs say "the AI screwed up." You say *"this is hallucination → legal liability. Prevention: RAG + citations + refusal training. Same pattern as Air Canada."* That's the difference.

---

## Tasks for this chapter

- [ ] **Task 77.1** — Read the original write-ups (linked) for at least 5 of these incidents. *Time: 90 min.*
- [ ] **Task 77.2** — For each incident, write a 2-line summary: root cause + prevention. Build a flashcard deck. *Time: 30 min.*
- [ ] **Task 77.3** — For Dakshin, walk through which of these 10 patterns is most likely to hit. Draft a prevention plan for the top 3. *Time: 45 min.*
- [ ] **Task 77.4** — Write a 1-page incident-response runbook (pulled from Ch 12 + this chapter). *Time: 30 min.*

**Total: ~3 hours.**

---

## PM checklist

- [ ] I can name 10 real AI incidents from memory.
- [ ] I can map each to a pattern (hallucination / role drift / context bleed / change / bias).
- [ ] I have a prevention plan for my product against each pattern.
- [ ] I have an incident-response runbook ready.

---

## Self-check questions

1. Air Canada — what was the legal precedent set?
2. NYC MyCity — why was generic LLM the wrong tool?
3. Replika rollback — what changed about how to ship model updates?
4. Cursor leak — what's special about multi-tenant AI?
5. Gemini bias — what's the calibration call PMs own?
6. Samsung leak — what corporate policy do you advocate for?

---

## Common interview questions

**Q: "Tell me about an AI incident you've studied closely."**

> *(Pick one with detail.) Air Canada chatbot — bereavement fare hallucination. Customer relied on AI's invented refund policy; court ruled the chatbot's claim binding; airline had to pay. Root cause: generic LLM deployed for policy Q&A without RAG over actual policy documents. Prevention pattern: any AI surface that speaks for the company on policy must (a) ground in retrieval over authoritative source docs, (b) cite source for every claim, (c) refuse when source is missing. The legal precedent: AI-generated promises to customers are corporate liability. Senior AI PMs treat this as a real risk vector, not a quality issue.*

**Q: "What's the most underestimated AI risk in 2026?"**

> *Multi-tenant context bleed in agentic systems. Cursor had a version of this. As products move from chat to agents, agents are pulling context from many sources — RAG, prior turns, tool-call results, files. Tenant isolation is harder than in plain SaaS because the model can compose context in ways code doesn't. Most AI products haven't audited their agent architecture for cross-tenant leakage. The first major B2B AI incident of 2026-2027 will likely be of this shape — agent reveals one customer's data to another customer. Senior PM defense: per-call audit trail of every retrieved context source, strict tenant scoping, and a red-team set specifically for cross-tenant leakage.*

---

## CITED RESOURCES

1. Air Canada ruling — search "Air Canada Moffatt 2024 court ruling"
2. DPD chatbot — search "DPD chatbot swearing customer 2024"
3. NYC MyCity — Markup investigation — https://themarkup.org/news/2024/03/29/nyc-ai-chatbot-illegal-advice
4. Replika rollback — search "Replika erotic roleplay February 2023"
5. Gemini image generation pulldown — search "Gemini image generation pause February 2024"
6. Samsung ChatGPT ban — search "Samsung bans ChatGPT internal April 2023"
7. iTutor EEOC settlement — search "iTutor Group EEOC AI hiring settlement"
8. AI Incident Database — https://incidentdatabase.ai/
9. Stanford HAI — AI Index incidents tracking — https://aiindex.stanford.edu/
