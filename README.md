# Project Ashwini — The AI Product Manager's Handbook

A 14-day mastery course written as a book.

**Author:** Ashwini Mishra
**Co-author / Teacher:** Claude
**Started:** 2026-05-02
**Target completion:** 2026-05-15

---

## What this is

This repository is a **course + a book** in one. You can:

- **Use it as a course:** follow the daily flow. Read the day's chapters, do the practical exercises, work on the capstone, log progress.
- **Use it as a reference:** jump to any chapter when you need it later in your career.

---

## How to navigate

| File | Purpose |
|---|---|
| `00-curriculum-index.md` | Full table of contents — every unit, every chapter |
| `PURPOSE.md` | Why I'm doing this course (motivation + end-state) |
| `PROCESS.md` | How I work with Claude (rituals, expectations, grading) |
| `PLAN.md` | Daily timeline + milestones |
| `HANDOFF.md` | Current state — read this first when picking up after a break |
| `CHECKLIST.md` | Running progress tracker — everything marked off |
| `units/` | All chapters organized by unit |
| `capstone/` | Dakshin (the capstone project) — SOP + progress + code |
| `daily-logs/` | One file per day — what I learned + what I built |

---

## How to read this book

Each chapter follows a consistent structure:
1. Opening question — what real problem this chapter answers
2. Topics with subtopics — theory, dense, PM-focused
3. Practical exercises (where useful, not every topic)
4. Decision frameworks / matrices
5. Real-world case studies
6. PM checklist — what to apply
7. Self-check questions
8. Interview questions + model answers
9. Cited resources + further reading

---

## THE WRITING DOCTRINE — what makes a good chapter in this book

This book is not a textbook. It is a **decision-making manual for AI PMs**. Every concept must answer:

**"Why is this a problem worth solving as a PM, and what do I DO about it?"**

If a section reads like a Wikipedia entry, it failed. Every section must hit these beats:

### The 6-beat per-section structure

1. **The concept** — tight, no padding, no preamble
2. **Why this is a business problem worth solving** — connect concept to revenue, cost, risk, customer trust, or career growth
3. **The trap** — the hidden cost / failure mode / counter-intuitive thing that bankrupts naive implementations
4. **High-level fixes** — name 2-3 mitigations even if details come in later chapters
5. **Forward pointer** — when the deep dive is in a later chapter, name it explicitly ("see Unit 7 Ch 22")
6. **What YOU do** — concrete, this-week action OR "for Dakshin, this means..." connection

### Anti-patterns to avoid

- ❌ Fact-dump bullets that end with "this means..." followed by generic implications
- ❌ Lists of definitions without showing where they break in practice
- ❌ "This concept is important" without explaining WHY it's important to your career or your product
- ❌ Treating concepts as isolated when they connect across units
- ❌ Cite-and-move-on: every cited resource should have a "read this BEFORE this chapter" or "read AFTER" guidance

### The foreshadowing rule

When a concept ties to a later chapter, **say so explicitly.** A reader who sees "we'll go deep on this in Unit 7 Ch 22" is not lost — they know to keep going. A reader who sees an unfamiliar term with no pointer is.

### The Dakshin connection rule

When relevant, every major section ends with a **"For Dakshin, this means..."** tie-in. Most concepts will have one. Some won't — don't force it. But default to making the connection.

### The reader-question rule

When you introduce a concept, **anticipate the obvious follow-up question and address it BEFORE the reader has to ask.** Example: introducing pre-trained models? Immediately address "why pre-train when you can just RAG everything?" — don't make the reader stop and wonder.

Each unit has:
- A per-unit project (proves working knowledge of that unit) — see `project-sop.md` in each unit folder
- Connection to the capstone

---

## The capstone — Dakshin

A voice-first vernacular AI commerce platform for the next billion Indian users. Built progressively across 14 days. See `/capstone/DAKSHIN-SOP.md` for the full project spec.

## Portfolio project — Daakwala

Daakwala is a voice-first family agent for Indian households, built as an Android app plus a FastAPI backend. It focuses on Hindi/Hinglish task execution across communication, ordering, money, health, emergency, entertainment, and productivity workflows, with family safety controls, phone-side permissions, provider routing, long-term memory, and human-in-the-loop confirmations.

- Repository: https://github.com/Ashwini7506/daakwala
- Stack: Kotlin/Jetpack Compose Android app, Python FastAPI backend, SQLite/SQLAlchemy, LLM provider routing, Bolna voice integration, Composio app actions, Firebase push, Android accessibility and notification integrations
- Product focus: vernacular voice UX, safe task automation, memory architecture, skill/capability retrieval, onboarding, provider key management, and caregiver-aware workflows

---

## License

This is a personal learning artifact. Treat it as your portfolio.
