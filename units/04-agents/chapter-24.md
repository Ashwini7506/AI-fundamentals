# Chapter 24 — Skills + Capability Libraries

## The opening question

> *Skills got introduced in Ch 10 and Ch 20. Now I'm running real agents with 30+ workflows. How do I actually design the skills registry, scope skills (system / org / team / user), version them, and not let the registry explode? What's the difference between an Anthropic Skill, an OpenAI Custom GPT, and a Google ADK Skill in practice — and which one do I bet on?*

This is the deep dive. Skills as a product surface, not a vendor feature. **The skills registry is the product architecture's most strategic asset** — it's where reusable workflows live, where new capabilities are added, and where governance happens. Get it right and your team ships 5x faster than competitors. Get it wrong and you have skill bloat, naming chaos, and a model that picks the wrong skill 30% of the time.

---

## Topic 24.1 — Skills are a registry, not a feature

The first mental shift: **skills aren't "things you add to a prompt."** Skills are an **internal capability registry** the same way a code library is a registry. Everything that follows from this — naming, versioning, scoping, deprecation, governance — applies to skills exactly as it applies to internal libraries.

If your team would never let a junior engineer push to `npmjs.com` without review, why would you let one push a new Skill to your production agent without the same review? **You wouldn't, once you treat skills correctly.**

### What lives in a skill (the package contents)

Anthropic's Skills format is the cleanest mental model. A skill is a **folder** containing:

```
my-skill/
├── SKILL.md              ← description + instructions (the "manifest")
├── tools.json            ← (optional) tool schemas this skill needs
├── helpers/              ← (optional) Python/TS scripts the model can run
│   └── format_invoice.py
└── reference/            ← (optional) reference files
    ├── invoice_template.md
    └── refund_policy.md
```

The model **doesn't load the whole folder upfront.** It reads `SKILL.md` (especially the description) at the top of every call. Only when the description matches the user's task does the model pull in the rest.

### What `SKILL.md` looks like (the manifest)

```markdown
---
name: process_refund
description: |
  Process a refund for a Dakshin commerce order. Use when a user explicitly
  asks for a refund or return on a placed order. Do NOT use for cancellations
  before delivery — those use cancel_order skill. Do NOT use for product
  exchanges — those use process_exchange skill.
version: 1.4.0
---

# Process Refund

## When to use this skill
... (concrete trigger examples) ...

## Step-by-step procedure
1. Verify order using `query_order(order_id)` tool.
2. Check refund eligibility ...
3. ...

## Templates
See reference/refund_confirmation.md for the customer message template.

## Failure modes to handle
- Order not found → respond gracefully, do not call refund tool.
- Order > 30 days old → escalate to human.
- ...
```

This is identical in spirit to Ch 8's 6-element prompt — same doctrine applies *inside* the SKILL.md.

---

## Topic 24.2 — Vendor flavors of Skills (Anthropic / OpenAI / Google)

### The mnemonic — **FMP**

> **"Folder, Managed, Package"** — three ways to package the same idea.

| Vendor | Format | Where it lives | Strength |
|---|---|---|---|
| **Anthropic Skills** | **F**older (filesystem) | Your repo | Git-versioned, transparent, easily inspected |
| **OpenAI Custom GPTs / Assistants** | **M**anaged (platform) | OpenAI's servers | Easy distribution to ChatGPT users, GPT Store |
| **Google ADK Skills** | Python **P**ackage | Your repo / pip | Strongly-typed, integrates with Vertex |

### Trade-offs

**Anthropic Skills (folder format).**
- ✅ Git-versioned by default. Code-review them like code.
- ✅ No vendor lock-in on packaging — you can move folders.
- ✅ Composable with MCP servers natively.
- ❌ No managed UI for non-engineers to author.

**OpenAI Custom GPTs / Assistants API.**
- ✅ Easy for non-engineers (managed UI).
- ✅ Distribution into ChatGPT itself (GPT Store).
- ❌ Locked into OpenAI infrastructure.
- ❌ Versioning + audit log is platform-mediated, not git-native.

**Google ADK Skills (Python package).**
- ✅ Strongly-typed, IDE-friendly.
- ✅ Tight integration with Vertex + Gemini + A2A.
- ❌ Smaller ecosystem (younger).
- ❌ Vendor-locked into Google stack for full feature use.

**The senior PM call:** if your product is engineer-owned, Anthropic Skills' folder format is the cleanest. If you need non-engineer skill authors, OpenAI's managed platform wins. If you're committed to Google Cloud, ADK Skills are mandatory.

---

## Topic 24.3 — Skill scoping (system / org / team / user)

This is the question Ashwini surfaced and it's a real one.

### The 4 scopes

```
                  ┌─── SYSTEM SKILLS (shipped by the LLM vendor) ──────┐
                  │   web_search, code_interpreter, image_gen,         │
                  │   computer_use, file_search                        │
SKILLS ──────────┤                                                     │
                  │   ┌─── USER-DEFINED SKILLS (you ship) ────────────┐│
                  │   │  ORG-LEVEL  (everyone in company sees them)    ││
                  │   │     dakshin_voice_skills/*                     ││
                  │   │                                                ││
                  │   │  TEAM-LEVEL (one team only)                    ││
                  │   │     legal_team/contract_review/*               ││
                  │   │                                                ││
                  │   │  USER-LEVEL (one specific user)                ││
                  │   │     priya/morning_briefing/                    ││
                  │   └────────────────────────────────────────────────┘│
                  └────────────────────────────────────────────────────┘
```

### When to use each scope

| Scope | Examples | Owner | Governance |
|---|---|---|---|
| **System** | web_search, code_interpreter | LLM vendor | None on your side — you only choose to enable/disable |
| **Org** | "process_refund," "send_invoice" | PM org | Highest review bar; affects everyone |
| **Team** | Legal team's "contract_review" | Team PM | Team review; not visible to other teams |
| **User** | Per-user custom GPTs in ChatGPT | End user | None or self-service |

### The "system skill enablement" decision

**You don't write system skills, but you DO decide which to enable.** Critical PM call.

Examples:
- **Web search:** enable for research agents. Disable for kids' products (uncontrolled internet exposure).
- **Code interpreter:** enable for data agents. Disable for consumer voice (no need; attack surface).
- **File search:** enable for document agents. Disable for stateless chat.
- **Computer use:** enable carefully — it's powerful and risky (Ch 26).

**Rule of thumb:** *enable only what your product genuinely needs.* Default-on is wrong; default-off is right.

---

## Topic 24.4 — The skills registry — designing it like a library

### The mnemonic — **NSVDA**

> **"Name, Scope, Version, Description, Audit"** — five governance dimensions per skill.

```
SKILL: process_refund

N Name        → process_refund (verb_noun, namespaced)
S Scope       → org-level, dakshin/commerce
V Version     → 1.4.0 (semver: breaking.feature.patch)
D Description → "Process refund for Dakshin commerce order. Use when user
                 explicitly asks for refund. Do NOT use for cancellations."
A Audit       → owned by @priya, reviewed by @ashwini, last updated 2026-04-29
```

### The skeletal scorecard (per skill)

```
SKILL NAME: __________________________

N Naming clarity (verb_noun, namespaced)    ___ / 5    notes: _______
S Scope appropriately set (sys/org/team/user)___ / 5    notes: _______
V Versioning (semver, changelog)            ___ / 5    notes: _______
D Description quality (with negative examples)___ / 5    notes: _______
A Audit log (owner, reviewer, history)      ___ / 5    notes: _______

DEALBREAKER: any score 1-2 → block from production.
```

### Registry-level rules

1. **Cap skills per agent at ~12.** Beyond that, skill-selection accuracy drops below 90% — model picks wrong.
2. **Namespace by domain.** `dakshin/commerce/process_refund` beats `process_refund`.
3. **Deprecate, don't delete.** Mark old skills `deprecated: true` so existing flows still find them; remove only after a notice period.
4. **Skill review = PRD review.** Every new skill goes through the same product review as a new feature would.

---

## Topic 24.5 — Skill failure modes (the ones unique to skills)

### The mnemonic — **BSV**

> **"Bloat, Selection, Version-drift"** — the three skill-specific failures.

| Letter | Failure | Symptom | Fix |
|---|---|---|---|
| **B** | **B**loat | 50+ skills; model picks wrong | Cap registry; namespace; archive unused |
| **S** | **S**election error | Right skill exists; model picks adjacent wrong one | Sharpen descriptions with negative examples |
| **V** | **V**ersion drift | Skill updated; downstream callers break | Semver + changelog + deprecation notice |

(All the POOR-CHRP failures from Ch 9 still apply *inside* skills — they have prompts.)

---

## Tasks for this chapter

- [ ] **Task 24.1** — Memorize FMP, NSVDA, BSV. *Time: 15 min.*
- [ ] **Task 24.2** — For Dakshin's identified skill candidates (from Ch 10 Task), write full SKILL.md for 2 of them (e.g., `process_refund`, `diwali_bulk_order`). Use the manifest format. *Time: 90 min.*
- [ ] **Task 24.3** — Score each skill with NSVDA. Identify weak rows; fix them. *Time: 30 min.*
- [ ] **Task 24.4** — Decide system-skill enablement for Dakshin: enable / disable / require auth for each (web_search, code_interpreter, file_search, computer_use). Justify each. *Time: 20 min.*
- [ ] **Task 24.5** — Write a 1-page skills governance policy: review process, naming convention, deprecation policy, audit requirements. *Time: 30 min.*

**Total: ~3 hours.** Output goes into the Unit 4 project.

---

## PM checklist

- [ ] I treat skills as a registry (versioned, audited, scoped).
- [ ] I know FMP — the 3 vendor packaging flavors.
- [ ] I can name the 4 scopes (system/org/team/user) and what governance each needs.
- [ ] I score every skill with NSVDA.
- [ ] I cap registry size and deprecate cleanly.

---

## Self-check questions

1. Why is "skill" different from "tool" different from "prompt"?
2. FMP — what's the trade-off of each vendor flavor?
3. When would you scope a skill org-level vs team-level?
4. Why is system-skill enablement (not just authoring) a PM call?
5. NSVDA — which dimension is most often neglected?
6. BSV — what's the fix for each?

---

## Common interview questions

**Q: "How do you design a skills registry for a multi-product AI company?"**

> *Treat it like an internal library. Apply NSVDA: every skill has a name (verb_noun, namespaced like `domain/skill_name`), a scope (system/org/team/user), a version (semver with changelog), a description (with negative examples), and an audit log (owner + reviewer + history). Cap registry at ~12 skills per agent because model selection accuracy drops with bloat. Deprecate old skills instead of deleting. Review every new skill like a PRD. For multi-product, namespace heavily — `dakshin/commerce/process_refund` and `dakshin/voice/morning_briefing` shouldn't collide. The registry IS the product architecture's strategic asset; treat it accordingly.*

**Q: "Anthropic Skills vs OpenAI Custom GPTs — which would you pick for an enterprise product?"**

> *Depends on who authors skills. Anthropic Skills (folder format, git-versioned) wins when engineers own skill authoring — code review, branching, semantic versioning all work natively. OpenAI Custom GPTs / Assistants wins when non-engineers (subject-matter experts) need to author — managed UI, no git literacy required. For an enterprise legal product where lawyers want to define skills themselves, OpenAI. For a developer-tooling product where engineers own the skill registry, Anthropic. The format matches who's authoring; that's the call.*

---

## CITED RESOURCES

1. Anthropic Skills docs — https://docs.anthropic.com/en/docs/agents/skills
2. OpenAI Custom GPTs / Assistants docs — https://platform.openai.com/docs/assistants/
3. Google ADK Skills — https://google.github.io/adk-docs/skills/
4. Anthropic blog on Skills — https://www.anthropic.com/news/skills
5. Latent Space — Skills design episodes
6. PromptLayer / Humanloop — skill governance tooling
