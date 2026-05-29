# Chapter 11 — MCP (Model Context Protocol)

## The opening question

> *Anthropic launched MCP in late 2024 and by mid-2026 every serious AI product is talking about it. What is it actually, why should a PM care, and is it just Anthropic vendor lock-in dressed up as a protocol?*

MCP is the most important infrastructure shift in AI products since tool calling. **It's the "USB-C for AI" — a single protocol that lets any model talk to any tool, any data source, any service.** Get this chapter right and you understand a lever that will define your roadmap for the next 3 years. Get it wrong and your product gets stuck doing custom integrations forever, slower than competitors who adopted MCP early.

---

## Why MCP is a PM problem (not just an engineering protocol)

The naive PM response to MCP is: *"that's a protocol, engineering owns it."* Wrong, for the same reason API design is a PM problem: **MCP determines what your AI product can do, with whom, and how fast you can integrate.**

If your engineering team builds 30 custom integrations from scratch (one for Notion, one for Google Drive, one for Linear, etc.), each takes weeks. **If they adopt MCP, the same integrations take days because someone else already wrote the MCP server.** You ship 5x faster.

Conversely: a PM who doesn't understand MCP can't reason about whether to build vs adopt, can't negotiate with vendors who claim "MCP support," can't decide whether to expose your own product as an MCP server (huge distribution play in 2026).

This chapter teaches MCP the way a Senior AI PM owns it.

---

## Topic 11.1 — What MCP actually is (the mental model)

### The concept (in plain words)

Before MCP, every AI product that wanted to connect to a data source or tool had to build a **custom integration.** Cursor wanted to read your codebase: Cursor wrote a custom Cursor↔filesystem integration. Notion AI wanted to search Linear: Notion wrote a custom Notion↔Linear integration. Claude wanted to use Google Drive: Anthropic wrote a custom Claude↔GDrive integration.

Result: **N×M integrations.** N AI products × M tools = a quadratic explosion of bespoke code. Every new tool needs an integration with every AI product. Every new AI product needs integrations with every tool.

**MCP is a protocol that turns N×M into N+M.** Each AI product (Claude, Cursor, Cline, Continue.dev) speaks MCP. Each tool/data source (filesystem, GitHub, Notion, Postgres, your own product) builds **one** MCP server. They all talk through MCP. Linear effort, not quadratic.

### The architecture (in one diagram)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   AI APPS (MCP CLIENTS)                                         │
│   ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │
│   │ Claude   │  │ Cursor   │  │ Cline    │  │ Your AI  │        │
│   │ Desktop  │  │ IDE      │  │ extension│  │ product  │        │
│   └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘        │
│        │             │             │             │              │
│        └─────────────┴──────┬──────┴─────────────┘              │
│                             │                                   │
│                             │  MCP PROTOCOL                     │
│                             │  (JSON-RPC over stdio or SSE/HTTP)│
│                             │                                   │
│        ┌─────────────┬──────┴──────┬─────────────┐              │
│        │             │             │             │              │
│   ┌────▼─────┐  ┌────▼─────┐  ┌────▼─────┐  ┌────▼─────┐        │
│   │ filesystem│ │ GitHub   │  │ Postgres │  │ Your data│        │
│   │ MCP svr   │ │ MCP svr  │  │ MCP svr  │  │ MCP svr  │        │
│   └───────────┘ └──────────┘  └──────────┘  └──────────┘        │
│                                                                 │
│   MCP SERVERS (TOOLS / DATA SOURCES)                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

The AI apps are **clients.** The tools/data sources are **servers.** They speak the same protocol. Either side can be swapped without rewriting the other.

### Why this is a business problem worth solving

Three independent business problems collapse into MCP:

1. **Integration speed.** Adopting an existing MCP server = days. Building a custom integration = weeks. **5-10x faster.**
2. **Vendor lock-in mitigation.** If Anthropic raises prices, you switch your client to Cline (which speaks MCP), keep all the same servers. The integration layer is portable.
3. **Distribution.** If your product (e.g., Notion) ships an MCP server, suddenly every Claude / Cursor / Cline user can use Notion natively. **Your product becomes a default tool in a thousand AI apps overnight.**

Item 3 is why every B2B SaaS in 2026 is shipping MCP servers. It's free distribution into the agent ecosystem.

### The trap

Two common traps:

1. **"MCP = vendor lock-in to Anthropic."** Wrong. MCP was Anthropic-led but is **open protocol**, supported by Cursor, Cline, Continue.dev, OpenAI's emerging tooling, etc. Treating it as Anthropic-only misses the ecosystem effect.
2. **"We'll wait until it stabilizes."** It already stabilized. The cost of late-adoption is missing the distribution window. Every quarter you delay = competitors capture default-tool position in agent apps.

---

## Topic 11.2 — What lives inside an MCP server (the 3 capabilities)

### The mnemonic — **TPR**

Every MCP server exposes three kinds of capabilities. Memorize:

> **"Tools, Prompts, Resources"** — **TPR**

| Letter | Capability | What it is |
|---|---|---|
| **T** | **T**ools | Functions the AI can CALL (set_alarm, create_file, query_db) |
| **P** | **P**rompts | Reusable prompt templates the user/AI can pick |
| **R** | **R**esources | Read-only data (a file, a doc, query results) the AI can pull into context |

### Each one in detail (with examples)

**Tools.** Same as Ch 10 — a function with name, description, params schema, return schema. The MCP server exposes a list of tools the client can discover and call. Example: a Postgres MCP server exposes `query`, `execute`, `list_tables`.

**Prompts.** Pre-written prompt templates with parameters. Example: a "code review" MCP server exposes a prompt like `review_pr(pr_url)` that the user can invoke from Claude Desktop. Claude fills in `pr_url`, the server returns a structured prompt that Claude then runs against its model.

**Resources.** Read-only context. Example: a filesystem MCP server exposes resources like `file:///Users/me/project/README.md`. The client can fetch the content and include it as context. Different from tools — resources are **data**, not actions.

### Why three capabilities, not just one?

Because the AI client interacts with each differently:

- **Tools** → model decides to call them (autonomous loop).
- **Prompts** → user picks them (explicit user action).
- **Resources** → either the user attaches them OR the model pulls them via tool call.

Mixing all three into "tools" would be possible but messy. The TPR split mirrors how AI products actually use external systems.

---

## Topic 11.3 — Building / adopting MCP: the build-vs-buy matrix

### The mnemonic for evaluation — **HOST**

Score every potential MCP integration with:

> **"How Often Should this Travel?"** — **HOST**

| Letter | Dimension | Question |
|---|---|---|
| **H** | **H**igh-stakes | Does this tool touch money, data deletion, or user trust? |
| **O** | **O**wnership | Do we own the data, or does a third party? |
| **S** | **S**peed | How fast must the integration go live? |
| **T** | **T**rust | Can we trust an existing MCP server's quality + security? |

### Decision rules

```
H = high-stakes:
  Yes (payment / delete / PII) → BUILD your own MCP server (audit, secure)
  No (read-only public data)   → ADOPT existing MCP server is fine

O = ownership:
  We own data → BUILD our own server (we control what's exposed)
  Third party (GitHub, Notion) → ADOPT their official server if available

S = speed:
  Need it this week → ADOPT (if mature option exists), else custom-build minimal
  Can wait a quarter → BUILD your own properly

T = trust:
  Existing server from reputable source (Anthropic, vendor official) → ADOPT
  Existing from random GitHub user → audit the code, then decide
  No existing → BUILD
```

### Scoring rubric (1-5)

```
For each candidate MCP integration:

H Stakes        ___ / 5  (5 = touches money/PII, 1 = read-only public)
O Ownership     ___ / 5  (5 = our data, 1 = fully third-party)
S Speed needed  ___ / 5  (5 = ship this week, 1 = year+ horizon)
T Trust         ___ / 5  (5 = official + audited, 1 = sketchy)

Decision logic:
  H≥4 → BUILD (always own high-stakes)
  H≤3 AND T≥4 AND S≥3 → ADOPT existing
  H≤3 AND T≤2 → BUILD (better to own than depend on sketchy code)
  Otherwise → ADOPT with audit
```

### The skeletal scorecard

```
INTEGRATION: ____________________________

H High-stakes      ___ / 5    notes: _________________________
O Ownership        ___ / 5    notes: _________________________
S Speed            ___ / 5    notes: _________________________
T Trust            ___ / 5    notes: _________________________

DECISION (build / adopt / hybrid): ________________________
RATIONALE: ________________________________________________
OWNER + DEADLINE: _________________________________________
```

### Worked example for Dakshin

| Integration | H | O | S | T | Decision |
|---|---|---|---|---|---|
| Filesystem (read user's downloaded music for alarm sounds) | 2 | 1 | 3 | 5 | ADOPT — official Anthropic filesystem MCP server |
| WhatsApp send | 4 | 1 | 4 | 2 | BUILD — high-stakes (sending on user's behalf) + no audited official server |
| UPI payments | 5 | 5 | 3 | 1 | BUILD — money + ownership + no trustworthy existing |
| Indian commerce catalog (Dakshin's own) | 3 | 5 | 4 | n/a | BUILD — we own the catalog |
| Weather | 1 | 1 | 5 | 4 | ADOPT — official weather MCP server, low-stakes |
| Google Calendar | 3 | 1 | 3 | 5 | ADOPT — Google's official MCP server |

This goes into Section 4 of the Day-3 deliverable.

---

## Topic 11.4 — The strategic play: shipping YOUR product as an MCP server

### The concept

Until 2024, "AI integrations" meant building a chatbot inside your product. In 2026, **the inverse is the play:** ship an MCP server that exposes your product's capabilities, and let users invoke your product **from inside Claude / Cursor / Cline / any agent app.**

### Why this is huge

Distribution. **Every Claude Desktop user can suddenly use your product** the moment your MCP server ships. No need for them to install your app, learn your UI, or even know your brand name — they just notice "oh, this MCP server can do X" and start using it.

Examples already shipping in 2026:
- **Linear** — MCP server lets Claude users create/update/comment issues in Linear.
- **Stripe** — MCP server lets agents process refunds, query transactions.
- **Notion** — MCP server lets agents read/write Notion docs.
- **GitHub** — official MCP server. Used by every coding agent.

If you're a B2B SaaS in 2026 and don't have an MCP server, **your competitors who do are eating your distribution.**

### The PM ownership

Shipping an MCP server is a product decision, not an eng decision. Questions you own:

- **Scope.** Which capabilities do we expose? (Read-only first, or also write?)
- **Auth.** How do users authenticate? (OAuth, API keys, session tokens?)
- **Permissions.** What CAN'T be done via MCP? (Don't let agents delete projects.)
- **Pricing.** Free? Paid tier required? Rate-limited per-token?
- **Go-to-market.** Listed in the official MCP registry? Featured in Anthropic's directory?

These are PM calls. Engineering builds; PM shapes.

### Worked example — Dakshin as an MCP server

Imagine Dakshin grows. A power user wants to invoke Dakshin's commerce search from inside Claude Desktop ("Claude, find me a good rice cooker in Mumbai under ₹3,000"). If Dakshin ships an MCP server with `find_product`, `get_seller_reviews`, `place_order`, this just works. **Dakshin gets distribution into every Claude Desktop user globally.**

Trade-off: now you also have to handle non-voice users, English-only users, agentic edge cases. But for the PM, this is a high-leverage GTM lever — and an exam-ready strategic answer in interviews.

### What you do this week

For your current company (or OutX), draft a 1-paragraph case for "should we ship an MCP server for [product]?" Cover: capabilities exposed, auth model, distribution upside, eng cost estimate. **This is a legitimate strategy memo a Senior AI PM would write.**

---

## Topic 11.4.5 — API vs MCP — the fundamental difference

A real source of confusion. Let's nail it.

### The clean definitions

- **API** = a direct interface to one specific service. Stripe's REST API. WhatsApp Business API. Each one has its own endpoints, auth, schema, rate limits.
- **MCP** = a protocol layer **on top of** APIs. An MCP server wraps APIs (or data sources, or tools) and exposes them in a standardized way that any AI agent can discover and use.

**MCP doesn't replace APIs. MCP standardizes how AI agents discover and call them.**

### The architecture diagram

```
   Without MCP:                          With MCP:

   AI agent code:                        AI agent code:
   ┌──────────────────┐                  ┌──────────────────┐
   │ if user wants    │                  │ load 3 MCP       │
   │   refund:        │                  │ servers at start │
   │   call Stripe    │                  │                  │
   │   API directly   │                  │ AI auto-discovers│
   │                  │                  │ tools available  │
   │ if user wants    │                  │ AI picks + calls │
   │   ship update:   │                  │ the right tool   │
   │   call Shippo    │                  └────────┬─────────┘
   │   API directly   │                           │ MCP protocol
   │                  │                           ▼
   │ if user wants ...│                  ┌──────────────────┐
   │  N more APIs ... │                  │ Stripe MCP server│
   │                  │                  │  (wraps Stripe   │
   └────────┬─────────┘                  │   REST API)      │
            │ N×M custom integrations    └────────┬─────────┘
            ▼                                     │
   ┌─────────┐ ┌─────────┐ ...           ┌────────▼─────────┐
   │ Stripe  │ │ Shippo  │               │ Stripe REST API  │
   │ API     │ │ API     │               └──────────────────┘
   └─────────┘ └─────────┘
```

### The Stripe example (real, May 2026)

Stripe has had its REST API for years (`POST /v1/refunds`, `POST /v1/charges`, etc.). In 2025, Stripe shipped an **MCP server** that wraps that REST API and exposes it for AI agents.

The MCP server doesn't replace Stripe's API. It's a thin layer on top:

```
AI agent → MCP protocol → Stripe MCP server → Stripe REST API → Stripe core
```

When an AI agent says *"refund order #123 for ₹500,"* the MCP server translates that into the appropriate Stripe REST call, gets the response, returns it to the agent in MCP format.

**As a PM, this means:** for any product whose underlying service has an API, MCP is a thin wrapper. Building an MCP server for your product = building a wrapper layer over your existing API. The hard work (the API itself) you've already done.

---

## Topic 11.4.6 — Is "Skills + API + CLI agents" = MCP?

You'll meet this question in real architecture conversations. Sharp answer: **sort of within one runtime; not across runtimes.**

### Within one agent runtime (Claude Code, OpenClaw)

You CAN do this:

```
   Skills (workflow bundles)          ──┐
                                        ├── invoked by ── Claude Code  ──→ APIs (Stripe, etc.)
   APIs (the underlying capability)   ──┘
```

Inside Claude Code, a skill bundle says *"to refund, call Stripe API with these params."* Claude Code reads the skill, calls the API directly via shell or Python. **No MCP needed.** Works today.

This is how **OpenClaw works internally for OutX:** Skills + your APIs + the CLI agent runtime. No MCP overhead.

### Across multiple agent runtimes

Now imagine you want the SAME refund capability available in:
- Claude Code (your CLI)
- Cursor (developer IDE)
- Cline (extension)
- Claude Desktop (Anthropic's app)
- OpenAI Operator
- Some future agent

Without MCP: 6 custom integrations. Every runtime needs to learn how to call your API.

With MCP: write the MCP server once. **Every MCP-compliant agent uses it.** This is the portability play.

### The decision

| Use case | Stack |
|---|---|
| Internal team using one runtime (e.g., OpenClaw on OutX) | **Skills + API + CLI agent.** Skip MCP. |
| Product capabilities you want exposed to many AI agents | **Build an MCP server.** Get distribution. |
| You want to be in Anthropic's MCP server registry | **MCP mandatory.** |

**For Dakshin:** internal team uses Claude Code + Skills + Dakshin APIs (no MCP). When Dakshin Pro launches and we want it invokable from Claude Desktop / Cursor / etc., add MCP wrappers around the Dakshin API.

This is the architectural insight: **MCP is the cross-runtime portability layer. Within one runtime, Skills + APIs + CLI agent does the same job, simpler.**

---

## Topic 11.4.7 — Is this the end of MCP? (the future-of-MCP question)

Honest answer: **no, but MCP isn't the only protocol that will matter.** Three forces shape the next 3 years.

### Force 1 — MCP becomes ubiquitous (the USB-C trajectory)

By 2027, every serious B2B SaaS will ship an MCP server. Why: distribution. The cost is small (wrap your API), the upside is large (your product becomes invokable in every AI agent automatically).

### Force 2 — A2A converges with or coexists alongside MCP

Google's A2A is for **agent-to-agent** communication. MCP is for **agent-to-tool/data**. The boundary blurs because an agent IS a tool from another agent's perspective.

Likely outcome: MCP and A2A coexist as companion protocols — MCP for tool calls, A2A for delegating to specialized agents — and there's pressure for them to align on shared primitives (auth, capability negotiation, streaming).

### Force 3 — Skills + Computer Use partially absorb MCP's role

For products **without APIs**, Computer Use lets agents bypass MCP entirely (just use the UI). For products **with formal APIs**, Skills become the user-facing wrapper while MCP stays as the protocol-level plumbing.

**Bet for 2028:** MCP is the TCP/IP of agent integration — invisible plumbing that everything else runs on. Not replaced; absorbed.

---

## Topic 11.4.8 — Token math: why MCP costs more (and how to control it)

Real numbers, May 2026 Sonnet 4.6 pricing.

### The hard-coded baseline

```
WITHOUT MCP — tools defined inline in system prompt:

System prompt (cached):
  Persona                  200 tok
  Tool descriptions (5)    500 tok   (100 each)
  Few-shots                300 tok
  ─────────────────
  Total system prompt    1,000 tok cacheable

Per-call cost on Sonnet 4.6 (with caching):
  System prompt (cached)   1,000 × $0.30/M  = $0.0003
  User input                  50 × $3/M     = $0.00015
  Output                     200 × $15/M    = $0.003
  ─────────────────
  Per-call cost:                              ~$0.0035
```

### The MCP cost

```
WITH MCP — 5 servers, dynamic discovery:

System prompt (cached):
  Persona                    200 tok
  MCP server URLs            100 tok
  ─────────────────
  Total cached prompt        300 tok

PER CALL — MCP discovery overhead:
  list_tools server 1      ~400 tok loaded into context
  list_tools server 2      ~400 tok
  list_tools server 3      ~400 tok
  list_tools server 4      ~400 tok
  list_tools server 5      ~400 tok
  ─────────────────
  Discovery overhead     2,000 tok added per call

Per-call cost on Sonnet 4.6:
  System prompt (cached)     300 × $0.30/M  = $0.00009
  MCP discovery (uncached) 2,000 × $3/M     = $0.006
  User input                  50 × $3/M     = $0.00015
  Output                     200 × $15/M    = $0.003
  ─────────────────
  Per-call cost:                              ~$0.0093

NET: MCP costs 2.6× more tokens than hard-coded.
At 1M calls/month: extra $5,800/month for the portability.
```

### The 5 reasons MCP costs more

1. **Tool discovery overhead** — each server's tool list loads into context per session.
2. **Schema verbosity** — MCP's standardized format is more verbose than minimal ad-hoc schemas.
3. **Multi-server tax** — connect 5 MCP servers, pay 5× discovery cost.
4. **Resource pulls** — files/data fetched via MCP add tokens.
5. **Protocol overhead** — JSON-RPC framing adds ~10-50 tokens per round-trip.

### How to control it — **CLAP**

> **"Cache, Limit, Aggregate, Pin"**

| Letter | Mitigation |
|---|---|
| **C** | **C**ache MCP tool listings — most don't change call-to-call; treat like prompt cache |
| **L** | **L**imit servers loaded per session — load only the 3 you need, not all 30 |
| **A** | **A**ggregate calls — batch list_tools into one round-trip if your client supports it |
| **P** | **P**in to specific tools — when the agent's task is known, pre-load only the matching tool's schema |

**Applied to Dakshin's hypothetical 5-server MCP setup:**

- Cache MCP tool listings → 80% of discovery becomes cached at $0.30/M not $3/M.
- Limit servers per session → only 2 servers load for voice calls (set_alarm + send_whatsapp), not all 5.
- Pin to specific tools when the orchestrator knows the intent → bypass discovery for ~70% of calls.

After CLAP applied, MCP cost drops to ~1.2× hard-coded baseline. **Worth the portability for any product that wants cross-runtime distribution.**

### The senior PM call

You don't reject MCP because of the token tax. You **budget for it** in your unit economics, then apply CLAP to control it. The fully-loaded MCP cost (with CLAP) is usually 15-25% higher than hard-coded — for that, you get cross-runtime portability AND the ability to ship as a published MCP server (free distribution).

---

## Topic 11.5 — MCP failure modes (the quiet ones)

### The 4 failures the PM owns

**Mnemonic: VEDA**

| Letter | Failure | One-liner |
|---|---|---|
| **V** | **V**ersion drift | Server changes its tool schema; client breaks silently |
| **E** | **E**xcessive scope | Server exposes too many capabilities; agent gets confused / abuses |
| **D** | **D**ata leakage | Server returns more data than the agent needs; PII spreads |
| **A** | **A**uth confusion | User auth state mismatches across servers; agent acts on wrong account |

### Per-failure fix

**Version drift.** Treat MCP servers like APIs — semver, deprecation policy, changelog. **Client-side schema validation** on every tool call response.

**Excessive scope.** Trim the registry. If your MCP server has 40 tools, the agent's tool selection accuracy is bad. Prefer 5-10 well-named tools.

**Data leakage.** Resource and tool returns should expose **only what's needed.** No "return the full user object" — return only the fields the agent specifically requested.

**Auth confusion.** One auth context per session. Never let the agent silently switch accounts. If the agent picks up a stale auth token, fail loud.

---

## Tasks for this chapter

- [ ] **Task 11.1** — Memorize TPR (3 capabilities) and HOST (build/adopt scoring) and VEDA (failure modes). Flashcards. *Time: 20 min.*
- [ ] **Task 11.2** — For each of Dakshin's 8 tools (from Ch 10 Task 10.2), score with HOST and decide: BUILD a Dakshin-specific MCP server, or ADOPT an existing one? Document the rationale. *Time: 45 min.*
- [ ] **Task 11.3** — Group the BUILD-decided tools into MCP servers. Should `set_alarm` and `send_whatsapp` live in the same `phone-os.mcp` server, or separate? Apply atomicity. Document your server boundaries. *Time: 30 min.*
- [ ] **Task 11.4** — Write a 1-paragraph strategy memo: *"Should Dakshin itself ship an MCP server?"* Cover: capabilities exposed, who consumes it, distribution upside, risks. *Time: 30 min.*
- [ ] **Task 11.5** — Pick one real B2B SaaS (Notion / Linear / Slack / etc.). Look up their MCP server status (do they have one?). Write 3 sentences on what they expose and what's missing. *Time: 20 min.*

**Total chapter time: ~2.5 hours.** Output goes into Section 4 of your Day-3 deliverable + the strategy memo is a portable asset for interviews.

---

## PM checklist — apply this chapter

- [ ] I can explain MCP in plain language (N×M → N+M, one diagram).
- [ ] I know TPR (Tools, Prompts, Resources) and what each is for.
- [ ] I can score any potential integration with HOST and decide build vs adopt.
- [ ] I know the 4 failure modes (VEDA) and the PM-side fix for each.
- [ ] I have a strategic POV on whether my company should ship an MCP server.

---

## Self-check questions

1. Why is MCP "USB-C for AI" — what mathematical problem does it solve?
2. Walk me through the difference between Tools, Prompts, and Resources in an MCP server.
3. When would you BUILD your own MCP server instead of adopting an existing one?
4. Why is shipping YOUR product as an MCP server a distribution play in 2026?
5. What are the 4 quiet failure modes and how do you mitigate them?
6. Is MCP vendor lock-in to Anthropic? Defend your answer.
7. For Dakshin: which 2 MCP servers would you build first, and why?

---

## Common interview questions on this chapter

**Q: "Why does MCP matter for an AI product company?"**

> *Three reasons. First, integration economics: pre-MCP, every AI product had to write custom integrations N×M, which is quadratic. MCP makes it N+M, linear. Translates to 5-10x faster integration shipping. Second, vendor portability: if I build my product on top of MCP servers, I can swap clients (Anthropic vs OpenAI vs Cline) without rewriting integrations. Third, distribution: if I ship an MCP server for my own product, I get free placement in every agent app — Claude Desktop, Cursor, Cline. In 2026, B2B SaaS without an MCP server is leaving distribution on the table.*

**Q: "Should every B2B SaaS ship an MCP server?"**

> *Almost yes, with two filters. (1) High-stakes operations (deleting data, transferring money, sending external messages) must require explicit user confirmation flows; the MCP server enforces this server-side. (2) Permissions and auth need to be robust before shipping — exposing your data to AI agents without proper scope controls is how you end up in a security incident. Most B2B SaaS get to "yes, ship it" with 4-6 weeks of work. The cost is small; the distribution upside is large.*

**Q: "How would you decide between adopting an existing MCP server vs building your own?"**

> *I use a 4-factor scorecard — call it HOST: High-stakes (does this touch money, data deletion, PII?), Ownership (is this OUR data, or third-party?), Speed (is this needed this week or this quarter?), Trust (is the existing server official and audited?). High-stakes always tips to BUILD. Third-party data with a vendor-official MCP server tips to ADOPT. The ambiguous middle — adopt with an audit. Concrete: for Dakshin, I'd adopt the official Google Calendar and weather MCP servers, but BUILD our own UPI-payments server because money is involved.*

---

## CITED RESOURCES & FURTHER READING

### 🎯 The protocol itself

1. **Model Context Protocol — official site**
   - https://modelcontextprotocol.io/
   - The reference. Specification, examples, server registry.

2. **Anthropic — "Introducing MCP"** (announcement, Nov 2024)
   - https://www.anthropic.com/news/model-context-protocol
   - The original framing.

3. **Anthropic MCP docs**
   - https://docs.anthropic.com/en/docs/build-with-claude/mcp
   - Practical integration guide.

### 🎯 Server / client implementations

4. **Official MCP servers (Anthropic-maintained)**
   - https://github.com/modelcontextprotocol/servers
   - Reference implementations: filesystem, GitHub, Postgres, Slack, more.

5. **MCP Server Registry**
   - https://www.pulsemcp.com/
   - Community + commercial server directory. Discover what's available.

6. **Cline MCP support docs**
   - https://docs.cline.bot/
   - Cline (open-source AI assistant) was an early MCP adopter.

### 🎯 Building your own server

7. **MCP TypeScript SDK**
   - https://github.com/modelcontextprotocol/typescript-sdk

8. **MCP Python SDK**
   - https://github.com/modelcontextprotocol/python-sdk

9. **"How to build an MCP server"** — Anthropic tutorial
   - https://docs.anthropic.com/en/docs/build-with-claude/mcp#building-mcp-servers

### 🎯 Strategic / commentary

10. **Latent Space — MCP episodes**
    - https://www.latent.space/
    - Search "MCP" — multiple deep-dive interviews with the protocol designers.

11. **Stratechery — "AI integration economics"** (search)
    - https://stratechery.com/
    - Ben Thompson on the strategic implications of MCP.

12. **Simon Willison's blog — MCP coverage**
    - https://simonwillison.net/tags/mcp/
    - Independent practitioner perspective.

### 🎯 Real shipped MCP servers (worth studying)

13. **Linear MCP server** — https://linear.app/changelog (search "MCP")
14. **Stripe MCP server** — https://stripe.com/blog (search "MCP")
15. **GitHub MCP server (official)** — in the modelcontextprotocol/servers repo

### Suggested order

| Priority | Resource | Time |
|---|---|---|
| 🔥 First | modelcontextprotocol.io overview | 30 min |
| 🔥 First | Anthropic "Introducing MCP" | 15 min |
| 🔥 First | Anthropic MCP docs (concepts section) | 30 min |
| Day 3 | PulseMCP registry — browse 10 servers | 20 min |
| Day 3 | One Latent Space MCP episode | 60 min |
| Background | Stratechery on MCP | 30 min |
| Background | Build a toy MCP server in Python (do this in Unit 4) | 2 hrs |
