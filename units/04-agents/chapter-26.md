# Chapter 26 — Computer Use & Browser Agents

## The opening question

> *Anthropic Computer Use, OpenAI Operator, Browserbase, MultiOn — agents that control screens, click buttons, fill forms. What's actually different about these vs normal tool-calling agents? When do they win, when do they fail spectacularly, and what does the PM own?*

This is the most powerful AND most dangerous frontier in 2026 agents. **Computer Use lets an agent operate any software that has a UI**, even ones without APIs. Game-changer for products integrating with legacy software, complex SaaS UIs, government portals. Also catastrophic if it clicks the wrong button. This chapter teaches when to use it and how not to get fired.

---

## Topic 26.1 — What Computer Use actually is

### The mental model

```
Normal agent + tool calling:           Computer Use agent:

User: "Book me a flight"               User: "Book me a flight"
                                       
Agent calls flight_api(...)            Agent takes a screenshot
                                       Agent reasons: "Click search box"
                                       Agent emits action: click(x=320, y=180)
                                       Agent types "Mumbai to Delhi"
                                       Agent takes another screenshot
                                       Agent reasons: "Click search button"
                                       ... and so on, 30+ steps later ...
```

**Key difference:** the agent isn't calling a structured API. It's **looking at pixels and emitting mouse/keyboard actions.** Like an automation script that can think.

### The 3 components of any Computer Use agent

1. **Vision input** — screenshots of the screen at each step.
2. **Action output** — structured commands: `click(x, y)`, `type("text")`, `key("Enter")`, `scroll(y)`, etc.
3. **Loop** — agent emits action → action runs → screenshot taken → fed back to agent → next action.

This is just a tool-calling agent where the tools are mouse/keyboard primitives and the input includes vision.

---

## Topic 26.2 — Why Computer Use matters (and why it's risky)

### Why it matters

**The killer use case:** any software that has a UI but no API (or a bad API). That's most enterprise software. Salesforce edge cases. Government portals. Legacy ERPs. Internal tools no one will rebuild. Computer Use unlocks automation in places APIs can't reach.

**Other big use cases:**
- Research (browse the web, click through results, gather data)
- Form filling (compliance forms, applications)
- Data extraction from web UIs
- Cross-app workflows (move data from app A's UI to app B's UI)

### Why it's risky

**Every action is irreversible at the speed of UI interaction.** The agent can:
- Click "Delete" instead of "Cancel."
- Submit a form with wrong data.
- Pay the wrong amount.
- Send an email to the wrong person.

**Computer Use agents fail more often than tool-calling agents** because the input space is messier (any pixel layout) and the action space is unstructured (any mouse position). Failures cost more because actions on UIs are often irreversible.

---

## Topic 26.3 — The 4 vendor approaches

### The mnemonic — **AOMB**

> **"Anthropic, OpenAI, MultiOn, Browserbase"**

| Vendor | Product | Approach |
|---|---|---|
| **A**nthropic Computer Use | Claude can directly emit mouse/keyboard actions | Most general: any desktop app |
| **O**penAI Operator | Web-only, OpenAI-managed virtual browser | Easiest to use; locked to web |
| **M**ultiOn | Web-only, agent-as-a-service | Plug-and-play; managed |
| **B**rowserbase | Headless browser infra for agents | Foundation layer; bring your own agent |

### Trade-offs

**Anthropic Computer Use:** most powerful, runs anywhere, requires sandboxing.
**OpenAI Operator:** easy onboarding, web-only, OpenAI-hosted virtual browser.
**MultiOn:** managed agents, less control, fast to ship.
**Browserbase:** infra layer; pair with any agent for headless browser automation.

---

## Topic 26.4 — Defense layers for Computer Use (the PM's job)

### The mnemonic — **VIA-CHILDR**

> **"Vision, Intent, Authorization — Confirmation, Human-in-the-loop, Idempotency, Limits, Differentials, Recordings."**

Long mnemonic because Computer Use is dangerous enough to need 9 defenses.

| Letter | Defense | What it does |
|---|---|---|
| **V** | **V**ision verification | Agent narrates what it sees before acting; you can audit |
| **I** | **I**ntent confirmation | Agent restates what it's about to do; user confirms |
| **A** | **A**uth scoping | Agent only has permissions for current task |
| **C** | **C**onfirmation gates | Irreversible actions (payment, delete) require explicit user OK |
| **H** | **H**uman-in-the-loop | Mandatory checkpoint at decision points |
| **I** | **I**dempotency | Same action twice = no double-execution |
| **L** | **L**imits | Hard caps on # of clicks, $ spent, items affected |
| **D** | **D**ifferentials | Show diff of "before vs after" before each high-stakes action |
| **R** | **R**ecordings | Every session screen-recorded; audit trail mandatory |

### What you do this week

For any Computer Use feature in your product (or hypothetical for Dakshin), audit it against the 9 defenses. Most products ship with 2-3; senior PMs ship with 7+.

---

## Topic 26.5 — When to NOT use Computer Use

### The reverse decision

| Situation | Use Computer Use? |
|---|---|
| Target software has a clean API | ❌ Use the API |
| Action is irreversible AND high-stakes | ❌ Build proper integration |
| Latency budget < 5 seconds | ❌ Computer Use is slow |
| Volume > 10K actions/day | ❌ Cost explodes |
| Compliance / audit requirements | ⚠️ Recordings + extensive review needed |

**Computer Use is the integration layer of last resort.** Use it when no API exists, the workflow is genuinely UI-bound, and the human-in-the-loop budget is generous.

---

## Tasks for this chapter

- [ ] **Task 26.1** — Memorize AOMB and VIA-CHILDR. *Time: 20 min.*
- [ ] **Task 26.2** — Identify ONE workflow at OutX (or your product) where Computer Use would unlock value. Sketch it: target app, expected actions, defenses needed. *Time: 30 min.*
- [ ] **Task 26.3** — Try Anthropic Computer Use demo OR OpenAI Operator on a real task. Document what worked and what broke. *Time: 60 min.*
- [ ] **Task 26.4** — Write a 1-page risk register for the workflow from 26.2: what can go wrong, what's the defense. *Time: 30 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I can explain Computer Use as "tool-calling where the tools are mouse + keyboard."
- [ ] I know AOMB (4 vendor approaches) and the trade-offs.
- [ ] I can recite VIA-CHILDR (9 defense layers).
- [ ] I have a "when not to use" decision rubric.

---

## Self-check questions

1. How is Computer Use different from regular tool calling?
2. Why is Computer Use riskier than API-based agents?
3. AOMB — name the 4 vendors and one differentiator each.
4. VIA-CHILDR — recite the 9 defenses.
5. When is Computer Use the WRONG tool?

---

## Common interview questions

**Q: "Walk me through how you'd ship a Computer Use feature safely."**

> *Layered defense — VIA-CHILDR. Vision verification (agent narrates what it sees so I can audit), intent confirmation (agent restates planned action before doing), auth scoping (agent only has permissions for THIS task, not the whole account), confirmation gates on irreversible actions (payment, delete, send-external), human-in-the-loop checkpoints at decision points, idempotency (same action key = no double-execution), hard limits (max clicks, max $ spent, max items affected), differentials (show before/after of high-stakes change), and recordings (every session screen-recorded for audit). Plus a clear "when not to use Computer Use" rubric — if there's a clean API, use it instead. Computer Use is the integration layer of last resort.*

**Q: "Why hasn't every B2B SaaS replaced their integrations with Computer Use?"**

> *Because Computer Use is slower, more expensive per action, less reliable, and harder to debug than a real API integration. It wins specifically when no API exists or the API is so bad that UI automation is preferable. For an integration that runs 10K times a day, you build a real API connection. For an integration that runs once a quarter through a legacy government portal, Computer Use is the right tool. PM call: when API < UI for the long-term, build the API. When the workflow is irreducibly UI-bound, accept the trade-offs and ship Computer Use with proper defenses.*

---

## CITED RESOURCES

1. Anthropic Computer Use — https://docs.anthropic.com/en/docs/agents/computer-use
2. OpenAI Operator — https://operator.openai.com/
3. MultiOn — https://multion.ai/
4. Browserbase — https://browserbase.com/
5. Anthropic safety paper on Computer Use — https://www.anthropic.com/research
