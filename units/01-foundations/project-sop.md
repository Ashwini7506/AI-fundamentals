# UNIT 1 — PROJECT SOP

**Project:** AI Strategy Memo for Dakshin
**Days:** 1-2
**Time estimate:** 4-6 hours

---

## 1. Goal / Outcome

Write a 5-7 page strategy memo for Dakshin that demonstrates you understand:
- What AI Product Management actually means (vs traditional PM)
- How LLMs work at a working level
- The 2026 model landscape and where you'd play
- Where AI fits in Dakshin's value chain (and where it doesn't)
- The decision tree: build vs buy vs partner

**Deliverable:** `/capstone/01-strategy-memo.md`

**Success metric:** I read it as if I'm an investor or a CPO. Does it make me believe you're a senior AI PM who could run an AI division? Pass / fail.

---

## 2. Why this project exists

Most APMs can't write a 5-page strategy memo without sounding generic. Senior AI PMs can do it in their sleep. **This memo is your interview-leave-behind for every AI PM role you apply to from now on.**

It also forces you to:
- Synthesize Unit 1's theory into a concrete product
- Make real decisions (not abstract frameworks)
- Defend each decision with reasoning grounded in Unit 1's chapters

---

## 3. Inputs needed

- All 7 chapters of Unit 1 (read fully)
- Existing Daakwala documentation (HANDOFF.md in repo)
- Brief familiarity with Sarvam, Krutrim, Bolna (5 min Google each)
- Current 2026 LLM landscape (covered in Ch 3)

---

## 4. Step-by-step process

### Step 1 — Read all 7 chapters of Unit 1 (Day 1, 3-4 hrs)
File: each `chapter-NN.md` in `/units/01-foundations/`
Do the self-check questions at the end of each.

### Step 2 — Pick the wedge (Day 2, 30 min)
Decide which commerce vertical Dakshin tackles first:
- **Food ordering** (highest competition — Swiggy + Sarvam already there)
- **Groceries** (Instamart, Zepto territory)
- **Utility bills + recharges** (massive, underserved by voice)
- **Government / banking forms** (high need, regulatory complex)
- **Train / bus tickets** (IRCTC frustration is universal)

Document why this wedge in 200 words.

### Step 3 — Write the memo using this structure (Day 2, 2-3 hrs):

```markdown
# Dakshin — AI Strategy Memo
*Voice-first vernacular AI commerce for the next billion Indian users*

## 1. The User
[Specific persona. Who, age, language, phone type, current pain.]

## 2. The Wedge
[Which vertical first, why this one]

## 3. The Insight
[What's broken today that AI uniquely solves]

## 4. AI Where It Belongs
[Specific places AI is the right tool]

## 5. AI Where It Doesn't Belong
[Where rule-based, traditional UI, or human is better]

## 6. The Stack Decision
- Foundation model: ??? (Claude / GPT / Gemini / Llama / hybrid)
- STT/TTS: build or buy (Sarvam? Bhashini? Eleven Labs?)
- Telephony: Bolna (already integrated)
- Catalog: how is it sourced
- Defend each choice with cost + control + quality + scale reasoning

## 7. Build vs Buy vs Partner
[Per layer, decision + reasoning]

## 8. The 12-Month Path
[Pilot → 1K users → 10K users → 100K users]

## 9. The 3 Biggest Risks
[Hallucination at scale, cost-per-call economics, regulatory — and your mitigation]

## 10. The Wedge North Star
[Single metric you'd track for the first 6 months]
```

### Step 4 — Self-grade (Day 2, 30 min)
Use rubric in Section 5 below. Honest pass/fail per row.

### Step 5 — Submit for review
Drop the link in chat with me. I grade against rubric.

---

## 5. Grading rubric (how I'll grade)

| Dimension | Pass | Excellent |
|---|---|---|
| User definition | Specific persona named | Persona + 1-day-in-the-life with feelings + pain |
| Wedge clarity | One vertical chosen with reason | Reason cites market structure, competition, user pain |
| AI fit | Lists where AI helps | Lists where AI helps + where it DOESN'T (rare PM skill) |
| Stack defense | Each layer has a choice | Each choice has cost / control / quality / scale reasoning |
| Build vs buy | Decision per layer | Decision + exit cost + dependency risk per layer |
| Path | 0 → 100K outlined | Specific gates between phases (e.g., "fine-tune only after 10K labeled calls") |
| Risk | Top 3 risks named | Top 3 + concrete mitigation each |
| North star | One metric chosen | Metric + why this and not adjacent (e.g., "task completion rate, not call volume") |

**Pass = 6 of 8 rows. Excellent = 8 of 8.**

---

## 6. Common pitfalls

- **Generic AI talk** — "we'll use cutting-edge AI to revolutionize commerce." Cut this language. Be specific.
- **Listing every feature** — this is strategy, not feature spec. Stay 1 level above.
- **Vendor name-drops without reasoning** — "we'll use Sarvam" is empty. "We'll use Sarvam because…" is strategy.
- **Skipping where-AI-doesn't-belong** — the most senior signal in the memo. Don't skip it.

---

## 7. Stretch goal

After grading, refine the memo into a **10-slide investor pitch deck** mockup (still in markdown — slides as headed sections). This becomes a real artifact you can show to angels / pre-seed funds for Dakshin if you ever want to fundraise.
