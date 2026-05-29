# Chapter 10 — Tool Use & Function Calling

## The opening question

> *Claude / GPT can talk. How do they actually DO things — set an alarm, send WhatsApp, place an order? What does "tool calling" mean mechanically, and what does the PM own about it?*

This is the chapter where AI stops being a chatbot and starts being a product that takes action. **Tool calling is the layer where AI products generate real-world value** — every agent, every assistant, every workflow that reads, writes, or transacts uses tool calls. If you can design tools well, you can build agents. If you can't, your agents will hallucinate, drop calls, or take destructive actions on user data. This chapter teaches tool design as a senior PM craft.

---

## Why tool design is a PM problem (the trap most teams fall into)

In every team building agents, there's an inevitable conversation:

> *Engineering: "We added a `do_everything` tool that takes a freeform string and an action type. The model figures out what to call."*
> *PM: "Cool, ship it."*

**Six weeks later**, the model is hallucinating action types that don't exist, parameters are inconsistent, the agent loops forever on edge cases, and nobody can debug what went wrong because tool boundaries are mush.

**The fix is upstream.** Tools are a **product surface**, not an engineering implementation detail. The PM who treats them like UI components — naming carefully, scoping tightly, documenting clearly — ships agents that work. The PM who delegates this to engineering ships demos.

This chapter teaches you how to design tools the way Anthropic, OpenAI, and Cursor's PMs do.

---

## Topic 10.1 — What "tool calling" actually is (the mental model)

### The concept

A **tool** (also called a "function call") is a structured way for the LLM to say *"I want to do X with these parameters."* Instead of replying with text, the model emits structured JSON like:

```json
{
  "tool_name": "set_alarm",
  "parameters": {
    "time": "2026-05-04T07:00:00+05:30",
    "label": "Doodh wala"
  }
}
```

Your code reads this JSON, runs the actual function, gets a result, and sends the result back to the model. **The model is not running anything itself.** It's deciding *what* to run and *with what arguments.* You run it.

### The agent loop (the mental model every PM must own)

```
┌───────────────────────────────────────────────────────────────┐
│                                                               │
│   USER says/types something                                   │
│              │                                                │
│              ▼                                                │
│   ┌─────────────────────┐                                     │
│   │  MODEL reasons      │  ← reads system prompt + tool list  │
│   │  "What should I do?"│                                     │
│   └──────┬──────────────┘                                     │
│          │                                                    │
│          ├── if needs to act: emits TOOL CALL JSON            │
│          │                                                    │
│          ▼                                                    │
│   ┌─────────────────────┐                                     │
│   │ YOUR CODE runs the  │                                     │
│   │ function, gets back │                                     │
│   │ a result            │                                     │
│   └──────┬──────────────┘                                     │
│          │                                                    │
│          ▼                                                    │
│   ┌─────────────────────┐                                     │
│   │ result fed back     │                                     │
│   │ into MODEL context  │                                     │
│   └──────┬──────────────┘                                     │
│          │                                                    │
│          ├── model can call MORE tools (loop)                 │
│          │                                                    │
│          ▼                                                    │
│   USER gets a final reply                                     │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

This loop is the **heart of every agent.** Once you have it, agents are just "this loop with a clever set of tools."

### Why this is a business problem worth solving

The quality of an agent IS the quality of its tool registry. Small tool sets with clear boundaries → reliable agents. Big sloppy tool sets → broken agents. **The PM owns the registry.** Engineering owns the implementation behind each tool, but the *list* of tools, their names, their descriptions, their parameter schemas — that's product work.

### The trap

Two common traps:

1. **The "do_everything" tool.** One tool with a freeform string. Sounds flexible. Actually disastrous — model picks wrong arguments, can't be eval'd, can't be governed.
2. **The "200 tools" registry.** Every micro-action as a separate tool. Sounds modular. Actually disastrous — the model can't fit 200 tool definitions in attention; tool selection accuracy collapses.

**The right answer is in between.** This chapter teaches the principles.

---

## Topic 10.1.5 — What's actually inside a "tool" (the part most people get wrong)

### The two halves you must keep straight

When someone says *"add a tool to the agent,"* they actually mean two artifacts, glued together:

```
┌──────────────────────────────────┐    ┌──────────────────────────────────┐
│  HALF 1 — SCHEMA                 │    │  HALF 2 — IMPLEMENTATION         │
│  (metadata for the LLM)          │    │  (the actual function)           │
│                                  │    │                                  │
│  YAML / JSON describing:         │    │  Real code in Python / TS / Go:  │
│  - name: set_alarm               │    │                                  │
│  - description: when to use it   │    │  def set_alarm(time, label,      │
│  - parameters schema             │    │                 repeat="once"):  │
│  - returns schema                │    │      result = phone_api          │
│                                  │    │          .create_alarm(...)      │
│  Sent to the LLM at the start    │    │      return {"success": True,   │
│  of the call so it knows WHEN    │    │              "alarm_id": ...}    │
│  and HOW to call.                │    │                                  │
└──────────────────────────────────┘    └──────────────────────────────────┘
            ▲                                        ▲
            │                                        │
       LLM reads this                          YOUR CODE runs this
       to decide what to do                    when LLM emits a tool call
```

**The schema** is what I showed you in the next topic. **The implementation** is the actual function your engineers write that talks to the phone OS / database / payment provider / whatever.

### The flow at runtime — what really happens

```
1. You register the SCHEMA with the LLM:
   ┌─────────────────────────────────────────────┐
   │ client.messages.create(                     │
   │   tools=[{set_alarm schema}, {...other...}],│
   │   messages=[{role: "user", content: "..."}],│
   │ )                                           │
   └─────────────────────────────────────────────┘

2. User says: "Set alarm for 7am tomorrow."

3. LLM decides to call set_alarm. INSTEAD of replying in text,
   it emits a structured tool_call block:
   ┌─────────────────────────────────────────────┐
   │ response.tool_calls = [                     │
   │   {                                         │
   │     name: "set_alarm",                      │
   │     arguments: {                            │
   │       time: "2026-05-04T07:00:00+05:30",    │
   │       label: null,                          │
   │       repeat: "once"                        │
   │     }                                       │
   │   }                                         │
   │ ]                                           │
   └─────────────────────────────────────────────┘

4. YOUR CODE intercepts the tool_call:
   ┌─────────────────────────────────────────────┐
   │ if tool_call.name == "set_alarm":           │
   │     result = set_alarm(**tool_call.args)    │
   │     # ↑ calls the actual Python function    │
   └─────────────────────────────────────────────┘

5. YOUR CODE sends the result back to the LLM:
   ┌─────────────────────────────────────────────┐
   │ messages.append({                           │
   │   role: "tool",                             │
   │   tool_call_id: tool_call.id,               │
   │   content: JSON.stringify(result),          │
   │ })                                          │
   │ next_response = client.messages.create(...) │
   └─────────────────────────────────────────────┘

6. LLM sees the result and continues. Usually replies in text:
   "Done — alarm set for 7 AM tomorrow."
```

The schema and the implementation **must match exactly** — same param names, same types. If your schema says `time: string` but your function expects `datetime`, it crashes. Schema validation libraries (Pydantic in Python, Zod in TS) are how you keep them aligned.

### Why this confusion is so common

Most blog posts show only the YAML schema and call it "the tool." They skip the implementation half because *"obviously you write a function."* Newcomers see the YAML and ask the right question: *"Where's the actual code?"* The answer: it's separate, and the engineering team owns it. The PM owns the schema design (Topic 10.2) — the function implementation is engineering work.

---

## Topic 10.1.6 — Tool calling vs "prompt-asks-for-JSON" (why the old way is dead)

### Two ways to get structured action out of an LLM

**Approach A — Old way: tell the model to output JSON in its text reply.**

```
System prompt: "When the user requests an action, respond ONLY with
JSON like: {action: 'set_alarm', time: '...', label: '...'}"

User: "Set alarm for 7am"

Model output (as text):
  {"action": "set_alarm", "time": "07:00", "label": null}

Your code: JSON.parse(model_output_text)
```

**Approach B — Modern way: native tool calling.**

The schema is registered separately with the API. The model's response has a dedicated `tool_calls` field that's already structured — no parsing required.

### Why approach A fails in production (and why nobody uses it in 2026)

| | A: JSON-in-prompt | B: Native tool calling |
|---|---|---|
| **Reliability** | Model sometimes wraps in markdown (` ```json ... ``` `), adds preamble (*"Sure, here's the JSON: ..."*), adds postamble. Crashes 3-10% of calls. | API enforces schema via constrained decoding. **Cannot emit invalid JSON.** 100% valid in strict mode. |
| **Model training** | Generic — base behavior. Model has to "remember" to output JSON only. | Modern Claude/GPT/Gemini are RLHF-trained specifically for tool use. They pick "call vs respond in text" much more reliably. |
| **Multi-turn loop** | You manually paste the result into the next prompt. Hand-built orchestration. | First-class API support — send `{role: "tool", tool_call_id, content}` and model continues naturally. |
| **Parallel calls** | One JSON object per turn. Model can't say "call A AND B at once." | Model emits multiple tool_calls in one turn (e.g., search 3 things in parallel). |
| **Ecosystem fit** | Doesn't compose with MCP, Skills, ADKs, LangGraph, CrewAI — they all assume the native protocol. | The foundation everything modern builds on. |
| **Cost** | Same. | Same. |

### The two sound similar — why are they different?

The model in both cases ultimately emits text tokens. **The key difference is *where* that text lands AND *whether the API enforces a schema*:**

- **Approach A:** the JSON is part of the model's normal text output. The vendor doesn't constrain it. Your code parses arbitrary text and prays.
- **Approach B:** the API has a separate "tool_calls" field. Vendors implement constrained decoding — the model is *forced* to emit only tokens that produce valid JSON matching your schema. There's no "prayer step."

In 2026, **always use Approach B.** Approach A is a relic from 2022-2023 before vendors shipped native tool calling. If you see "prompt-asks-for-JSON" in a tutorial, the tutorial is stale.

### When you'd still use JSON-in-prompt (rare exceptions)

- You're using an obscure model that doesn't support native tool calling (some smaller open-source models).
- You're in a research/exploration phase and want minimal setup.
- You're debugging WHY native tool calling is failing (sometimes prompt-style helps isolate model vs API issues).

For production: native tool calling, every time.

---

## Topic 10.2 — The 4-element tool definition

### The mnemonic — **NDPR**

Every tool definition has 4 parts. Memorize this:

> **"Naya Doodhwala Padosi Roz"**
> *(literal: "New milkman, neighbor, every day" — silly but sticks for Indian readers)*

| Letter | Element |
|---|---|
| **N** | **N**ame — what the tool is called |
| **D** | **D**escription — when to use it (one sentence the MODEL reads) |
| **P** | **P**arameter schema — exact inputs the tool accepts |
| **R** | **R**eturn schema — exact shape the tool returns |

A tool definition without all 4 is broken. Let's go through each.

---

### N — Name (the most underrated PM decision)

The model picks tools partly based on **name semantics.** A well-named tool gets called when it should. A poorly-named one gets called when it shouldn't.

**Rules:**
- **Verb_noun** form: `set_alarm`, `send_whatsapp`, `find_product`, `place_order`. Not `alarm`, not `whatsapp_thing`.
- **Specific over generic.** `find_product` (good), `search` (too generic — model might call it for unrelated things).
- **Consistent casing/style** across registry. Pick `snake_case` and stick with it.
- **No abbreviations** the model might misparse. `set_alarm`, not `set_alm`.

**Anti-pattern:** `do_action`. The model has no idea when to use it.

---

### D — Description (where most teams underspecify)

The description is **the most important field.** This is what the model reads to decide *whether to call this tool.* If your description is vague, the model picks wrong tools.

**Good description:**
> *"Sets a phone alarm for a specific time today or tomorrow. Use this when the user explicitly asks for an alarm or wake-up reminder. Do NOT use for calendar events or reminders without an alarm sound."*

**Bad description:**
> *"Sets an alarm."*

The good version tells the model:
- What it does (sets phone alarm)
- The boundary (today/tomorrow, not arbitrary future)
- Positive triggers (alarm, wake-up reminder)
- Negative triggers (don't use for calendar/reminders) ← this is what most PMs forget

**Rule of thumb:** every tool description should have **at least one negative example** — when NOT to use it. This is how you prevent over-calling.

---

### P — Parameter schema (the validation layer)

Parameters use **JSON Schema** in modern tool-calling APIs. Define every parameter with:

- **Type** (string, number, boolean, enum, object, array)
- **Required vs optional**
- **Description** (the model reads this too — explain each param like you're explaining to a junior)
- **Constraints** (e.g., enum values, min/max for numbers, regex for strings)

**Concrete — `set_alarm`:**
```json
{
  "type": "object",
  "properties": {
    "time": {
      "type": "string",
      "format": "iso8601-datetime",
      "description": "The exact time the alarm should fire, in ISO 8601 format including timezone. Example: '2026-05-04T07:00:00+05:30' for 7 AM IST. Convert any user-spoken time to this format."
    },
    "label": {
      "type": "string",
      "description": "Optional short label shown when the alarm fires. Max 30 chars. Example: 'Doodh wala'.",
      "maxLength": 30
    },
    "repeat": {
      "type": "string",
      "enum": ["once", "daily", "weekdays", "weekends"],
      "default": "once",
      "description": "How often the alarm should repeat. Default is 'once'."
    }
  },
  "required": ["time"]
}
```

**The trap most teams hit:** loose parameter schemas. `time: string` (no format). The model emits "tomorrow morning at 7" as the value. Your code can't parse it. Use **format hints + concrete examples** in descriptions.

---

### R — Return schema (the next-step input)

The tool's return shape is fed back to the model. **The model uses it to decide what to do next.** A clear return = good next decisions. A vague return = model gets confused.

**Concrete — `set_alarm` return:**
```json
{
  "type": "object",
  "properties": {
    "success": { "type": "boolean" },
    "alarm_id": { "type": "string", "description": "Use this ID if the user later asks to cancel or modify the alarm." },
    "scheduled_time": { "type": "string", "format": "iso8601-datetime" },
    "error": { "type": "string", "description": "Human-readable error if success=false." }
  },
  "required": ["success"]
}
```

The model now knows: "ok, success=true, scheduled_time=07:00, I should confirm to the user in their language."

**Rule of thumb:** if `success: false`, always include an `error` string the model can read aloud or paraphrase to the user.

---

### Walking through the full thing — Dakshin's `set_alarm` tool, complete

```yaml
name: set_alarm
description: |
  Sets a phone alarm for a specific time today or tomorrow.
  Use when the user explicitly asks for an alarm or wake-up reminder.
  Do NOT use for: calendar events, generic reminders, recurring tasks beyond
  daily alarms. For those, use create_calendar_event or create_reminder.

parameters:
  type: object
  properties:
    time:
      type: string
      format: iso8601-datetime
      description: |
        Exact time alarm fires, ISO 8601 with IST timezone.
        Example: '2026-05-04T07:00:00+05:30' for 7 AM IST.
        Convert all user-spoken times to this format.
        Default to the next occurrence if user is ambiguous (e.g.,
        "7 baje" at 4 PM today → tomorrow 7 AM).
    label:
      type: string
      maxLength: 30
      description: Optional alarm label. Use what user said (e.g., 'Doodh wala', 'Office').
    repeat:
      type: string
      enum: [once, daily, weekdays, weekends]
      default: once
  required: [time]

returns:
  type: object
  properties:
    success: { type: boolean }
    alarm_id: { type: string }
    scheduled_time: { type: string, format: iso8601-datetime }
    error: { type: string }
  required: [success]
```

This is what a production tool definition looks like. **Every tool in your Dakshin registry should be this complete.** Anything less and the agent hallucinates parameters or skips the tool.

---

## Topic 10.3 — The tool registry scoring matrix

### The mnemonic — score every tool with **CHAIN-S**

> *"Cooks Hate Aimless Indian Naming Standards"* (silly, sticks)

| Letter | Dimension | What it measures |
|---|---|---|
| **C** | **C**larity | Is the description sharp + has negative example? |
| **H** | **H**igh-stakes flag | Marked clearly if action is irreversible? |
| **A** | **A**tomicity | One tool = one job (not 5 jobs in one)? |
| **I** | **I**dempotency | Safe to retry without side-effect duplication? |
| **N** | **N**aming | verb_noun, no abbreviations, consistent? |
| **S** | **S**chema completeness | Params + return both fully typed? |

### Scoring rubric (1-5)

```
5 = Best in class. Eng / PM at a top AI company would approve.
4 = Strong. Production-ready.
3 = Acceptable. Has known weaknesses but ships.
2 = Below bar. Needs rework before launch.
1 = Fails. Don't ship.

Dealbreaker rule: any 1 = ship-blocker. Any 2 in CLARITY or
HIGH-STAKES FLAG = ship-blocker.
```

### The skeletal scorecard

```
TOOL: ________________________

C  Clarity (description + neg example)        ___ / 5    notes: __________
H  High-stakes flagged (if irreversible)       ___ / 5    notes: __________
A  Atomicity (one job)                         ___ / 5    notes: __________
I  Idempotency (safe to retry)                 ___ / 5    notes: __________
N  Naming (verb_noun, consistent)              ___ / 5    notes: __________
S  Schema completeness (params + return)       ___ / 5    notes: __________
                                                ─────
                                                TOTAL: ___ / 30

DEALBREAKERS HIT? ____________________________________________
SHIP / REWORK / BLOCK? _______________________________________
```

### Worked example — Dakshin `upi_pay` tool

| Dim | Score | Notes |
|---|---|---|
| C | 5 | Description is sharp, includes "do not use for refunds, use refund_payment" negative example. |
| H | 5 | Flagged as IRREVERSIBLE; spec requires explicit OTP confirmation step. |
| A | 5 | Only does payment initiation. Refund / status check are separate tools. |
| I | 3 | Currently NOT idempotent — double-call could result in double-payment. **Need idempotency_key param.** |
| N | 5 | `upi_pay` (verb_noun, consistent with `upi_refund`). |
| S | 4 | Params complete; return missing `confirmation_required` boolean. |

**Total: 27/30.** Idempotency = ship-blocker; must add idempotency_key before launch.

---

## Topic 10.4 — Tool design patterns (the principles that work)

### The 4 patterns

**Mnemonic:** *"Atomic Idempotent Confirmed Layered"* — **AICL**.

#### Pattern 1 — Atomic (one tool, one job)

**Rule:** every tool does ONE thing. Don't combine "search and order in one call." Separate `find_product` and `place_order`.

**Why:** the model can chain atomic tools cleanly. It can't reliably split a composite tool's intent. Atomic = composable.

**Anti-pattern:** `place_order(product_query, quantity, address, payment_method, urgency)`. Too many concerns. Split into `find_product` → `confirm_address` → `place_order`.

#### Pattern 2 — Idempotent (safe to retry)

**Rule:** if the same tool call is made twice with the same arguments, the system should NOT double-execute.

**Mechanism:** use an **idempotency key** — a unique ID per logical action. Server checks "have I seen this key in the last 24h?" — if yes, return cached result.

**Why:** networks fail. The agent might retry a tool call. Without idempotency, retries cause double payments, duplicate orders, repeated WhatsApp messages.

**The trap:** "we'll add idempotency later." **You won't.** Bake it in from Day 1.

#### Pattern 3 — Confirmed (high-stakes actions need a checkpoint)

**Rule:** any irreversible or high-cost action (payment, deletion, message-send to external person) requires a **confirmation step** before execution.

**Implementation options:**
- **Two-tool flow:** `propose_payment` returns a confirmation token; `confirm_payment(token)` executes.
- **OTP flow:** user explicitly OKs via a separate channel.
- **Voice confirmation:** *"You want to pay ₹5,000 to Suresh Uncle, correct? Say yes to confirm."*

**Why:** even with great prompting, models occasionally pick wrong parameters. For irreversible actions, the cost of one mistake is higher than the friction of one extra step.

#### Pattern 4 — Layered (granular tools below, high-level helpers above)

**Rule:** offer the model **both** low-level primitives AND a few well-designed helpers that wrap common sequences. Let the model pick the right level.

**Example:**
- Low-level: `query_database(sql)`, `format_result(data, template)`, `send_email(to, subject, body)`
- High-level helper: `send_weekly_report(team_id)` — internally chains the three above.

For routine cases, the helper saves model reasoning cost. For one-off cases, the model can reach the primitives.

**Why:** flat tool registries either explode (too many primitives) or restrict (only helpers, model can't handle novel cases). Layering balances.

### What you do this week

For each tool in your Dakshin registry, label which of the 4 patterns it follows. Where any pattern is missing, decide if it's a real gap or genuinely not needed.

---

## Topic 10.5 — Tool calling reliability across models (the 2026 reality)

### The concept

Not all models are equal at tool calling. Tool-calling reliability is a **specific capability** that some models excel at and others struggle with. **Your model choice must factor this in for any agent product.**

### The 2026 leaderboard (approximate, May 2026)

| Model | Tool calling reliability | Best for |
|---|---|---|
| Claude Sonnet 4.6 | ⭐⭐⭐⭐⭐ | Production agents — leads on parallel + sequential calls |
| GPT-5 | ⭐⭐⭐⭐⭐ | Strong, very close to Claude on most benchmarks |
| GPT-4o | ⭐⭐⭐⭐ | Good, faster than the above for simple cases |
| Gemini 2.5 Pro | ⭐⭐⭐⭐ | Strong with very long contexts |
| Claude Haiku 4.5 | ⭐⭐⭐ | Fast + cheap; OK for simple tool calls |
| Llama 3.3 70B | ⭐⭐⭐ | Self-host viable; needs careful schema design |
| Mistral Large 2 | ⭐⭐⭐ | Decent open-weights option |
| Smaller open models (<7B) | ⭐⭐ | Avoid for production tool calling |

**Why Claude Sonnet leads in 2026:** Anthropic specifically trained Sonnet 4.6 for agent reliability. Tool-calling is part of why Cursor, Lindy, and other agent companies default to Claude.

### What you do this week

For Dakshin's tool registry, decide: which model handles which tool tier?

- **Simple read-only tools** (get_weather, find_product) → Haiku 4.5 or GPT-4o-mini (cheap + fast).
- **Multi-step / high-stakes tools** (place_order, upi_pay) → Sonnet 4.6 (reliable).
- **Complex reasoning + tools** (debugging a failed payment) → Sonnet 4.6 with Thinking mode.

This is **model routing for agents** — covered deeply in Unit 4.

---

## Topic 10.6 — Common tool failures (and the PM fix)

### The mnemonic — **WAVE-PR**

| Letter | Failure | One-liner |
|---|---|---|
| **W** | **W**rong tool picked | Model picked tool A when B was right |
| **A** | **A**rgument hallucination | Model made up a parameter value |
| **V** | **V**alue out of range | Model chose enum value not in schema |
| **E** | **E**xpected parameter missing | Required param omitted |
| **P** | **P**arallel call confusion | Model fired 5 calls when 1 was needed |
| **R** | **R**etry storm | Failed call retried infinitely |

### Per-failure fixes

**Wrong tool picked.** Sharpen description (negative examples). Reduce overlap between tools. Run a **tool-selection eval set** — 50 inputs, scored on which tool the model picks.

**Argument hallucination.** Tighten parameter descriptions. Add format hints. Add examples in description text. Use enums where possible (limits hallucination space).

**Value out of range.** Always use enum types when values are bounded. Fail loudly on invalid values rather than silently coercing.

**Expected parameter missing.** Mark required params explicitly. Server-side validation that returns clear error: `"error": "missing required param 'time'"` — model reads this and retries correctly.

**Parallel call confusion.** Use API-level "no parallel calls" mode for sequential workflows. Or add to system prompt: *"Call tools one at a time. Wait for each result before deciding the next."*

**Retry storm.** Implement client-side retry caps (max 3). Idempotency keys (Pattern 2) prevent duplicate execution even if retry storm happens.

---

## Topic 10.7 — Skills: when one tool isn't enough

### The motivation — why we need a layer above tools

By now you've seen tools as the unit of action. **A tool does one thing.** Set an alarm. Send a message. Query a row. Atomicity is a feature (Topic 10.4).

But real workflows aren't atomic. *"Process a refund"* isn't one tool — it's a sequence: look up the order, verify eligibility, calculate the refund amount, initiate payment reversal, update CRM, send confirmation email. **Six tool calls and a paragraph of context that explains how to chain them.**

You have three ways to handle this in 2026:

1. **Trust the model to chain tools on its own.** Give it 6 atomic tools and a vague system prompt and hope. *Result: works for simple chains, fails on complex ones, every refund call burns 500-tokens of model thinking.*
2. **Hard-code the chain in your code.** Write a function `process_refund(order_id)` that orchestrates the 6 calls deterministically. *Result: works reliably but the model can't adapt to edge cases.*
3. **Package the chain as a Skill.** A named, reusable bundle that contains: instructions on when to use it, the sequence of tools to call, reference templates / data, and any helper scripts. The model loads this **only when relevant.** *Result: reliable AND adaptable AND cheap.*

**Skills are option 3.** They're the layer above tools that turns "bag of atomic actions" into "library of named workflows."

### The 3-layer mental model

```
   ┌────────────────────────────────────────────────────────────┐
   │                                                            │
   │   PROMPT          (always loaded, every call)              │
   │   "You are Dakshin... here are your rules..."              │
   │                                                            │
   │   ─────────────────────────────────────────────────        │
   │                                                            │
   │   SKILLS          (lazy-loaded, only when relevant)        │
   │   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
   │   │ "send_invoice│ │ "schedule_  │  │ "process_   │        │
   │   │  _reminder"  │ │  meeting"   │  │  refund"    │        │
   │   │              │ │             │  │             │        │
   │   │ each contains│ │ instructions│  │ + tools     │        │
   │   │ + scripts +  │ │ + tools     │  │ + reference │        │
   │   │ + ref files  │ │             │  │ files       │        │
   │   └──────┬───────┘ └──────┬──────┘  └──────┬──────┘        │
   │          │                │                │               │
   │   ──── ALL SKILLS use ────┼────────────────┘               │
   │                           │                                │
   │   TOOLS           (atomic functions, callable from skills) │
   │   ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
   │   │query_db  │  │send_email│  │charge_card│                │
   │   └──────────┘  └──────────┘  └──────────┘                 │
   │                                                            │
   └────────────────────────────────────────────────────────────┘
```

**Read up:** prompt is always there. Skills sit above tools. Each skill is a packaged workflow — instructions + tools + scripts + reference files — that the model loads only when its description matches the task at hand.

### What goes in each layer (the decision)

**Mnemonic for layer choice:** *"Persona stays in PROMPT. Atomic stays in TOOL. Workflow lives in SKILL."* — **PAW**.

| Layer | What goes here | Examples (Dakshin) |
|---|---|---|
| **P**rompt | Persona, global rules, refusal patterns, output format that applies to EVERY call | "You're Dakshin. Reply in user's language. Never share UPI PIN." |
| **A**tomic tool | A single, repeatable function | `set_alarm`, `send_whatsapp`, `query_catalog` |
| **W**orkflow skill | A multi-step procedure with its own instructions and possibly reference data | `place_diwali_bulk_order` (search → confirm → split-pay across 3 orders → schedule delivery) |

If a capability is just one function call, **it's a tool.** If it requires more than one tool call AND has a stable name + description (like a workflow with a noun-form name), **it's a skill.**

---

### When you use prompt vs tool vs skill (the decision tree)

```
You have a capability to add. Where does it go?

Question 1: Does it apply to EVERY call, regardless of task?
  ✅ Yes → PROMPT. (Persona, refusal rules, output format.)
  ❌ No  → continue to Q2.

Question 2: Is it a single, atomic action with a structured input/output?
  ✅ Yes → TOOL. (set_alarm, send_email, query_db.)
  ❌ No  → continue to Q3.

Question 3: Does it need multiple steps + its own context (instructions, examples,
            templates, reference files) to do well?
  ✅ Yes → SKILL. (process_refund, write_quarterly_report, onboard_new_user.)
  ❌ No  → reconsider; you might be conflating two capabilities.
```

**Worked example for Dakshin:**

| Capability | Layer | Why |
|---|---|---|
| "Reply in user's language" | PROMPT | Applies to every interaction |
| "Set an alarm" | TOOL | Single atomic call |
| "Send a WhatsApp message" | TOOL | Single atomic call |
| "Place a UPI payment" | TOOL (with confirmation flow) | Single atomic action; flow handled by tool guardrails |
| "Diwali bulk-order across 3 sellers" | SKILL | Multi-step + needs templates for confirmation, regional logistics knowledge, payment splitting logic |
| "Help an elderly user pay an electricity bill for the first time" | SKILL | Multi-step + needs patient phrasing template + bill-format reference data + escalation logic |

---

### Why skills reduce prompt length (the two-phase loading mechanic)

**Mechanically, skill loading is two phases:**

```
PHASE 1 (every call) — metadata only
  Model reads: name + description of every available skill.
  ~10-15 tokens per skill in metadata. 30 skills = ~300-450 tokens.
  Model decides which skill (if any) matches this turn's task.

PHASE 2 (only on match) — full content load
  Selected skill's full SKILL.md + helper scripts + reference files
  are pulled into the model's context.
  ~1,000-3,000 tokens depending on the skill.
  Loaded ONLY for this call, ONLY for the matched skill.
```

**The economics:**

Without skills, you'd put every workflow's instructions + few-shots inline in the system prompt:
- Persona (200) + tool descriptions for all 30 (4,000) + few-shots covering 30 workflows (2,000) = **~6,200 tokens, every call.**

With skills, the metadata is light:
- Persona (200) + 30 skill descriptions (~400) = **~600 tokens baseline, every call.**
- When a skill matches, +~1,500 tokens loaded JUST for that call.

**Net:** for the 80% of calls that don't trigger a complex skill, you save ~5,600 tokens. At 1M calls/month, that's millions of tokens saved. Real money. Senior PMs make this call.

---

### The "skills-as-multi-agent" pattern (and why it ONLY works for small systems)

You raised an excellent question: can a *system-level skill* orchestrate other skills, with the LLM as the routing brain? Yes — and people do this. It looks like a master-slave multi-agent system where each "slave" is a specialized workflow skill.

**For small systems (≤8-10 skills, simple chains, low-stakes), this works.** It's even elegant: no separate orchestration framework, the model handles routing via natural-language matching, you stay in one vendor's ecosystem.

**For large systems, it breaks on 8 specific dimensions.** This is exactly why orchestration frameworks (LangGraph, CrewAI) exist as a separate layer above Skills. Knowing why is a senior PM signal.

#### The mnemonic — **DRY-PORCH**

> **"Doesn't Route Yet — Probabilistic, Observability, Retry, Concurrency, Hand-off"**

| Letter | Failure dimension at scale | Why skills fail; why orchestration wins |
|---|---|---|
| **D** | **D**eterminism missing | Skill selection is **probabilistic** (description match). At 5 skills, ~98% accuracy. At 50 skills, ~75%. At 200, ~50%. Critical paths need deterministic routing. |
| **R** | **R**egistry bloat → "lost in middle" | Many skills compete for attention. Model misroutes between similar descriptions. Orchestration uses code-level routing — no ambiguity. |
| **Y** | (Y for symmetry — see below) | (mnemonic only) |
| **P** | **P**robabilistic state | State between skills lives in conversation context. As skill chains deepen, context bloats and gets polluted. Orchestration provides typed state passing (LangGraph's StateGraph). |
| **O** | **O**bservability collapses | One big LLM transcript covers all skill invocations. Hard to debug "which skill did what." Orchestration gives per-agent traces. |
| **R** | **R**etry / error handling absent | Skills have no try/catch. Failed skill bubbles to caller as natural language; recovery is hopeful. Orchestration has proper error semantics. |
| **C** | **C**oncurrency none | Skills are sequential. Model picks one, runs it, picks next. For "research 5 sources in parallel," you need orchestration. |
| **H** | **H**and-off / HITL absent | No native concept of "pause for human approval, resume later." Orchestration frameworks support checkpointing. |

**The latency tax stacks too.** A 5-deep skill chain = 5+ LLM calls in sequence = 15-30 seconds total latency. Acceptable for some flows; brutal for voice or anything user-facing.

#### The decision rule

```
Skills count ≤ 8, sequential workflows, low-stakes
   → skills-as-multi-agent is fine. Skip the orchestration framework.

Skills count 8-15, mostly linear, some branching
   → skills + light orchestration (CrewAI's simple "crew").

Skills count > 15, complex topology, parallel branches, HITL,
multi-vendor portability needed, deterministic critical paths
   → mandatory orchestration framework (LangGraph) above the skill layer.
```

This is exactly the layered architecture from Ch 20: **Skills handle "what workflows exist," ADKs handle "one agent's loop," Orchestration handles "many agents coordinating with deterministic guarantees."** Each layer earns its place when you outgrow the layer below.

#### For Dakshin

Dakshin has ~8-12 skills. Sequential workflows. Single agent. **Skills-as-multi-agent works.** No LangGraph needed. If Dakshin grows into B2B (Dakshin for businesses with 50+ workflows, parallel processes, HITL approvals on payments), you'll cross the line and need to add orchestration. **Plan for the migration; don't pre-build it.**

---

### System skills vs user skills (the access-control distinction you raised)

Both Anthropic and OpenAI distinguish two kinds:

**System skills** (also called "platform skills" or "built-in capabilities").
- Built into the platform itself. Examples: web search, code interpreter, image generation, file analysis, computer use.
- The model gets these "for free" — they're available without you authoring anything.
- You as PM control: which system skills are *enabled* for your product (e.g., "no web search for the kids' product"), but you don't write them.

**User skills** (also called "custom skills" or "user-authored skills").
- Skills YOU package and ship. Custom GPTs in OpenAI's world. Anthropic Skills folders. Google ADK skill packages.
- Can be scoped to a specific product, team, or user.
- You as PM own: the registry, naming, scoping, versioning.

The deeper hierarchy in enterprise products:

```
                ┌── SYSTEM SKILLS ── (provided by the LLM vendor)
SKILLS ─────────┤
                └── USER SKILLS ─────┬── ORG-LEVEL (visible to everyone in company)
                                     ├── TEAM-LEVEL (visible to specific team)
                                     └── USER-LEVEL (visible to one user, like custom GPTs)
```

**For Dakshin:** you own org-level user skills. You probably don't expose user-level skills (consumer voice product), but if Dakshin Pro for businesses ships, *that* will need org-level skills (e.g., "process_business_invoice" for one B2B client only).

---

### Do the same prompting rules apply to skills?

**Mostly yes, with two important additions.**

✅ **Apply directly to skill content:**
- The 6 elements (Real Cricket Teams Crush Every Final) — every skill's `SKILL.md` is itself a prompt. Use the same structure.
- The 5 patterns (Frank Cooks Roti Smartly Fast) — few-shot, CoT, structured I/O all apply inside skills.
- POOR-CHRP failure modes — skills hallucinate, drift, leak system prompt fragments just like inline prompts.
- JIDS attacks + PROMPT-D defenses — adversarial users can try to invoke wrong skills, jailbreak skill personas, etc.

➕ **Two NEW failure modes specific to skills:**
1. **Skill-selection error.** Model picks the wrong skill for the task (analogous to wrong-tool-picked but at the skill layer). Fix: sharpen skill descriptions, run a skill-selection eval set.
2. **Skill bloat.** Too many skills in the registry → skill-selection accuracy drops. Fix: trim registry, namespace skills, group by domain.

**Mnemonic for skill-specific failures:** *"BS"* (Bloat + Selection). Easy to remember, hard to prevent without discipline.

---

### What you do this week

For Dakshin's 8 tools (from Task 10.2), apply the PAW decision tree. Most will stay as tools — that's correct. **Identify 1-2 candidates that might be skills** (multi-step workflows like "Diwali bulk-order"). Sketch a SKILL.md for one of them as a stretch goal.

### Forward pointer

This chapter introduced Skills. The deep dive — skill registry design, skill versioning, scope (org / team / user), the comparison across **Anthropic Skills vs OpenAI Custom GPTs/Assistants vs Google ADK Skills**, and the strategic question *"when do we use skills vs ADKs vs orchestration frameworks (LangGraph, CrewAI)?"* — comes in:

- **Unit 4 Ch 24 — Skills + Capability Libraries** (registry design, scoping, system vs user skills, vendor comparison)
- **Unit 4 Ch 20 — Skills vs ADKs vs Orchestration: the Layered Architecture Decision** (the strategic call senior PMs make)
- **Unit 8 Ch 54 — Cost Engineering** (skill economics + lazy loading at production scale)

For Day 3, this introduction is enough. You'll see why Skills become the central design lever once we introduce agents in Unit 4.

---

## Tasks for this chapter

- [ ] **Task 10.1** — Memorize NDPR (4-element definition) and AICL (4 design patterns). Flashcards. *Time: 20 min.*
- [ ] **Task 10.2** — Write 8 complete tool definitions for Dakshin (set_alarm, send_whatsapp, upi_pay, find_product, place_order, get_weather, call_contact, read_message). Use the YAML format from Topic 10.2. *Time: 90 min.*
- [ ] **Task 10.3** — Score every tool with CHAIN-S. Identify any dealbreakers. Fix them in your definitions. *Time: 30 min.*
- [ ] **Task 10.4** — For each tool, label its design pattern (AICL). Note where Confirmation/Idempotency is missing for high-stakes tools — add the appropriate flow. *Time: 20 min.*
- [ ] **Task 10.5** — Decide model tiering for the registry: which tools route to Haiku, which to Sonnet 4.6, which to Sonnet Thinking. *Time: 20 min.*

**Total chapter time: ~3 hours.** Output goes into Section 3 of your Day-3 deliverable.

---

## PM checklist — apply this chapter

- [ ] I can explain the agent loop (model → tool call → execution → result back → model continues).
- [ ] I know NDPR and can define a tool with all 4 elements.
- [ ] I can score any tool with CHAIN-S and identify dealbreakers.
- [ ] My high-stakes tools have idempotency keys and confirmation flows.
- [ ] I have a model-routing plan for tool calls (cheap model for easy tools, premium for hard).

---

## Self-check questions

1. Walk me through the agent loop. What does the model do, what does the code do?
2. Why is the tool description the most important field?
3. Why is "do_everything" tool a disaster? Why is "200 tools" also a disaster?
4. What's the difference between atomicity and idempotency?
5. For a UPI payment tool, walk me through how confirmation should work.
6. Why does Claude Sonnet 4.6 lead on tool calling in 2026?
7. WAVE-PR: name each failure mode and the PM-side fix.

---

## Common interview questions on this chapter

**Q: "How would you design tools for an autonomous SDR agent?"**

> *I'd start with the agent loop and the action surface. The SDR's actions: research a prospect, draft an email, send the email, log the activity, schedule follow-up. Five candidate tools. Apply atomicity (don't combine draft + send), idempotency (don't double-send the same email — use a unique email_id key), confirmation (sending requires a separate `send_email(draft_id)` after `draft_email(...)` returns a draft_id), layering (offer `send_first_outreach(prospect_id)` as a high-level helper that internally chains the primitives). Each tool has a sharp description with negative examples ("do not use draft_email for replies — use draft_reply"). Parameter schemas are tight; required fields are explicit; enums for tone/urgency. Return schemas tell the model what next-step is reasonable. Then route: research and draft via Sonnet 4.6, simple log/schedule via Haiku.*

**Q: "What's the most important PM decision in tool design?"**

> *Naming and description. Names create the model's mental ontology — the model picks tools based on semantic match between user intent and tool name. Descriptions tell the model when to use it AND when not to. Most agent failures I've seen trace back to vague names (`search`, `process`, `do`) or descriptions without negative examples. Specificity isn't just style — it's the primary lever for tool selection accuracy.*

**Q: "How do you keep an agent from taking destructive actions on user data?"**

> *Three layers. **Layer 1 — design:** every irreversible action goes through a 2-step confirmation flow (propose → confirm). The propose step generates a token; only confirm with a valid token executes. **Layer 2 — schema:** strict parameter validation server-side. Out-of-range values fail loudly. **Layer 3 — eval + monitoring:** maintain a destructive-action eval set (50+ scenarios where agent should refuse or confirm before acting); run before any prompt or tool change. Production monitoring on confirm:propose ratio — if propose calls happen but confirms don't, that's a usability or trust issue.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 Foundational

1. **Anthropic — "Tool use with Claude"**
   - https://docs.anthropic.com/en/docs/build-with-claude/tool-use
   - The reference. Read every page.

2. **OpenAI — "Function calling"**
   - https://platform.openai.com/docs/guides/function-calling
   - OpenAI's flavor. Slightly different schema philosophy.

3. **Anthropic — "Building effective agents"**
   - https://www.anthropic.com/research/building-effective-agents
   - The canonical agent design guide. **Required reading.**

### 🎯 Patterns & design

4. **Eugene Yan — "Patterns for Building LLM-based Systems"**
   - https://eugeneyan.com/writing/llm-patterns/
   - Especially the agent and tool-use sections.

5. **LangChain — "Tools"** documentation
   - https://python.langchain.com/docs/concepts/tools/
   - Useful even if you don't use LangChain — names patterns clearly.

6. **Cursor engineering blog**
   - https://www.cursor.com/blog
   - Real production agent design — they live and die by tool reliability.

### 🎯 Reliability benchmarks

7. **Berkeley Function Calling Leaderboard**
   - https://gorilla.cs.berkeley.edu/leaderboard.html
   - Live tool-calling benchmark across models.

8. **Tau-bench (Sierra AI)**
   - https://github.com/sierra-research/tau-bench
   - Real-world agent benchmark; tool-call reliability one of the metrics.

### 🎯 Practitioner / case studies

9. **Lindy.ai engineering posts**
   - https://www.lindy.ai/
   - Production agent product; sometimes shares tool design lessons.

10. **Sierra AI blog**
    - https://sierra.ai/
    - Customer support agents at scale; serious tool design content.

11. **Cognition Labs (Devin) blog**
    - https://www.cognition.ai/
    - Coding agent; agent loop design at frontier.

### 🎯 For voice agents specifically (Dakshin-relevant)

12. **Pipecat (open-source voice agent framework)**
    - https://github.com/pipecat-ai/pipecat
    - How voice agents wire tools into real-time loops.

13. **Bolna.dev** (voice telephony for agents)
    - https://www.bolna.dev/
    - Indian-market focused; relevant for Dakshin.

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | Anthropic "Building effective agents" | 60 min |
| 🔥 First | Anthropic tool use docs | 45 min |
| 🔥 First | Eugene Yan LLM patterns (agent + tools) | 30 min |
| Day 3 | Cursor blog (any agent-design post) | 30 min |
| Day 3 | Berkeley Function Calling Leaderboard scan | 15 min |
| Background | LangChain tools concepts | 30 min |
| Background | Pipecat repo readme | 20 min |
