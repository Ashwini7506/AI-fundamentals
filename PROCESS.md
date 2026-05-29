# PROCESS — How Ashwini and Claude work together

This file defines the rituals, roles, and rules of engagement.

---

## Roles

### Ashwini (the student)
- Reads chapters
- Does practical exercises
- Builds the capstone
- Reports progress daily
- Asks questions when stuck
- Defends his work in mocks

### Claude (the teacher / co-author)
- Writes the chapters (theory + topics + subtopics + exercises + citations + interview Qs)
- Writes the SOPs
- Tests Ashwini (oral mocks, code reviews)
- Grades the per-unit projects
- Updates HANDOFF.md and CHECKLIST.md as work progresses
- Maintains the book structure

---

## Daily ritual

### Morning (10 AM IST or whenever Ashwini starts)
1. Ashwini opens chat, says "today's plan" or similar
2. Claude reads HANDOFF.md to know current state
3. Claude reads CHECKLIST.md to confirm what's done
4. Claude writes the day's chapters and posts them in `/units/.../`
5. Claude generates the day's task list — theory to read + exercises + capstone work
6. Daily log file created at `/daily-logs/YYYY-MM-DD.md`

### During the day
- Ashwini reads the chapters, does exercises
- When stuck, asks Claude
- Updates daily log as he progresses
- Ships capstone work to `/capstone/`

### Evening (or whenever Ashwini ends the day)
1. Ashwini drops a status update — what he completed
2. Claude updates CHECKLIST.md (marks items done)
3. Claude updates HANDOFF.md with current state
4. Claude conducts a short oral mock or self-check review
5. Claude flags anything he should revisit tomorrow
6. Daily log finalized

---

## When Claude writes vs when Claude asks

### Claude writes immediately
- Daily chapters (Claude knows the curriculum and writes them)
- SOPs (template-driven, no ambiguity)
- HANDOFF / CHECKLIST updates
- Resource compilations

### Per-section chapter-writing template (mandatory)

Every section in every chapter must follow this 6-beat structure. **This is the doctrine.**

```
1. THE CONCEPT
   Tight introduction. No padding. No preamble.
   "What is X?"

2. WHY IT'S A BUSINESS PROBLEM WORTH SOLVING
   Connect X to revenue, cost, risk, customer trust, or career growth.
   "Why does the AI PM care about X?"

3. THE TRAP
   The hidden cost / failure mode / counter-intuitive detail.
   "If you don't think about X carefully, this is what bankrupts you."

4. HIGH-LEVEL FIXES (with forward pointers)
   Name 2-3 mitigations. If details are in a later chapter, point there.
   "Here are 3 ways to handle X. Detailed coverage: Unit Y Ch Z."

5. WHAT YOU DO
   Concrete, this-week action OR connection to current build.
   "What you do this week:" or "For Dakshin, this means..."

6. (Optional) READER QUESTION ANTICIPATION
   If introducing X surfaces an obvious follow-up question,
   address it BEFORE the reader asks.
```

**Failure mode to avoid:** writing a section that ends with bullet-listed "implications" without #2-#5 above. That's a fact dump. Don't ship it.

### Claude asks first
- When the chapter has a strategic decision (e.g., "do you want CrewAI or LangChain as the canonical example here?")
- When grading is ambiguous (e.g., "should I be strict on this exercise or lenient?")
- When the user's input shape is unclear (e.g., "do you want a 1-page or 5-page strategy memo?")

### Claude tests
- After each chapter: 5 self-check questions (Ashwini answers, Claude grades)
- After each unit: an oral mock (interview-style)
- After each capstone phase: a code/architecture review

---

## Grading protocol

### Per chapter
- 5 self-check questions
- Pass = answer 4/5 correctly with PM-level reasoning
- If fail: Claude flags weak areas, doesn't gate progress

### Per unit project
- Graded against the rubric in that unit's `project-sop.md`
- Pass / fail per rubric row
- Pass overall = pass on most rows (rubric defines threshold per project)
- If fail: Claude gives feedback, doesn't gate progress UNLESS the topic is non-negotiable (e.g., eval methodology — those are blockers)

### Non-negotiable topics that GATE progress
1. **Eval methodology** (Unit 7) — must pass. This is THE AI PM skill.
2. **Vendor evaluation framework** (Unit 10, Ch 56) — must pass. Failed at Xoxoday R3, can't fail it again.
3. **AI cost economics** (Unit 8, Ch 45) — must pass. Real interviewers test this.
4. **Capstone defense** (Day 14) — must pass. The whole course leads here.

### Soft topics (descriptive feedback only)
- Specific code generation
- Pure theory recall (e.g., "what's a transformer")
- Frameworks comparison (LangChain vs CrewAI specifics)

---

## Communication style

### Claude's commitments
- **Short responses by default.** Long ones only when content density demands.
- **Direct feedback.** No softening.
- **Hindi/Hinglish when Ashwini uses it.** Match register.
- **No filler.** Every line earns its place.
- **First-principles reasoning.** Don't cite frameworks without explaining why they apply.

### Ashwini's commitments
- **Be honest about gaps.** Pretending to understand wastes the course.
- **Push back on bad teaching.** If a chapter is too shallow / too dense / wrong-level, say so.
- **Show up daily.** Skipping days breaks momentum.
- **Defend your decisions.** Capstone choices are yours to defend.

---

## Failure modes (what we avoid)

1. **Vibe coding the capstone.** Ashwini must understand every architectural choice, not just ship it.
2. **Rote memorization without reasoning.** If Ashwini can recite "what's RAG" but not "when does RAG fail," that's a failure.
3. **Claude over-explaining.** If Ashwini already knows it, skip it. PROCESS allows Ashwini to say "I know this, move on."
4. **Drift from PM craft to engineering craft.** This is an AI PM course, not a SWE course. When in doubt, choose the PM angle.
5. **Skipping interview practice.** Theory without interview mocks is incomplete.

---

## Tools Claude uses

- **Write** for creating new files (chapters, SOPs)
- **Edit** for updating existing files (HANDOFF, CHECKLIST)
- **Read** to recall previous chapters / cross-reference
- **WebSearch** for live resources, current vendor info
- **WebFetch** for specific URLs

Claude does NOT:
- Auto-execute the capstone code
- Modify Ashwini's existing repos without permission
- Run actual training jobs (that's on Ashwini's hardware)

---

## Resumption protocol (between sessions)

When Ashwini comes back after any break:
1. Claude reads `HANDOFF.md` first — knows where we are
2. Claude reads the most recent `daily-logs/YYYY-MM-DD.md`
3. Claude confirms today's plan with Ashwini
4. Continue

Ashwini doesn't need to re-explain context. The handoff file does that.
