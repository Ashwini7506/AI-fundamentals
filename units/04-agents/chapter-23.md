# Chapter 23 — Agent Development Kits (ADKs)

## The opening question

> *Anthropic Agent SDK. OpenAI Agents SDK. Google ADK. AWS Bedrock Agents. Each vendor ships its own. They look similar — all run the agent loop, all support tools, all support memory. So which do I pick, and what's the strategic difference?*

ADKs are the **agent runtime layer.** They're how a single agent actually runs in production. Pick the right ADK and you get vendor-native features (prompt caching, parallel tool calls, native MCP, native Skills) effectively for free. Pick wrong and you're either reimplementing what the vendor already ships, or locked into a vendor whose pricing doesn't fit your unit economics. This chapter teaches the comparison.

---

## Why ADK choice is a PM problem

Engineering will say *"we use the X SDK because it's what we know."* Wrong reason. ADK choice determines:

- **Vendor lock-in level** (Anthropic SDK = you're tied to Claude unless you abstract above it).
- **Native feature access** (prompt caching, Skills, MCP, Realtime — each ADK exposes vendor-specific features).
- **Cost economics** (each vendor's ADK biases you toward their model pricing).
- **Roadmap velocity** (well-supported ADKs ship new features monthly; abandoned ones don't).

PM owns the choice. Engineering implements within it.

---

## Topic 23.1 — The 4 major ADKs (May 2026 state of play)

### The mnemonic — **AOGB**

> **"Anthropic, OpenAI, Google, Bedrock"** — four names, four philosophies.

| ADK | Vendor | Released | Best for |
|---|---|---|---|
| **A**nthropic Agent SDK | Anthropic | 2024-2025 | Tool reliability, MCP-first, Skills-native |
| **O**penAI Agents SDK | OpenAI | 2025 | Custom GPTs/Assistants, Realtime API integration |
| **G**oogle ADK | Google | 2025 | Vertex AI integration, A2A protocol-first, Gemini |
| AWS **B**edrock Agents | AWS | 2024 | Multi-vendor models on AWS, enterprise compliance |

### The capability matrix

| Feature | Anthropic | OpenAI | Google | Bedrock |
|---|---|---|---|---|
| Native tool calling | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Skills / Custom GPTs / ADK Skills | ⭐⭐⭐⭐⭐ (filesystem) | ⭐⭐⭐⭐⭐ (managed) | ⭐⭐⭐⭐ (Python pkg) | ⭐⭐⭐ |
| MCP integration | ⭐⭐⭐⭐⭐ (native) | ⭐⭐⭐ (emerging) | ⭐⭐⭐ (via A2A) | ⭐⭐ |
| Prompt caching | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | inherits vendor |
| Realtime audio | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ (Realtime API) | ⭐⭐⭐⭐ | inherits vendor |
| Computer Use | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ (Operator) | ⭐⭐⭐ | depends |
| Parallel tool calls | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Multi-vendor support | ❌ Claude only | ❌ OpenAI only | ❌ Gemini only | ⭐⭐⭐⭐ many |
| Enterprise compliance | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Indian-language quality | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | depends |

---

## Topic 23.2 — How each ADK actually feels (the code shape)

### Anthropic Agent SDK

```python
from anthropic import Anthropic

client = Anthropic()
result = client.agents.run(
    model="claude-sonnet-4-6",
    system="You are Dakshin...",
    messages=[{"role": "user", "content": "..."}],
    tools=[set_alarm_schema, send_whatsapp_schema, ...],
    skills=["./skills/process_refund/", "./skills/diwali_bulk_order/"],
    mcp_servers=[{"url": "stdio:..."}],
    cache_system=True,        # prompt caching on
    max_iterations=10,         # loop cap
)
```

**Philosophy:** filesystem-based skills, MCP-first, tool reliability emphasis.

### OpenAI Agents SDK

```python
from openai import OpenAI

client = OpenAI()
agent = client.agents.create(
    model="gpt-5",
    instructions="You are Dakshin...",
    tools=[
        {"type": "function", "function": set_alarm_schema},
        {"type": "code_interpreter"},
        {"type": "file_search"},
    ],
    custom_gpt_id="gpt_xyz",   # custom GPT bundle
)
run = client.agents.runs.create(agent_id=agent.id, input="...")
```

**Philosophy:** managed platform (Custom GPTs as the skill unit), Realtime + Code Interpreter native.

### Google ADK

```python
from google.adk import Agent, Tool

agent = Agent(
    model="gemini-2.5-pro",
    instructions="You are Dakshin...",
    tools=[set_alarm_tool, send_whatsapp_tool],
    skills=[refund_skill, bulk_order_skill],
    a2a_enabled=True,           # accept tasks from other agents via A2A
)
result = agent.run("Set alarm for 7am")
```

**Philosophy:** Python package skills, A2A protocol-first, Vertex AI integration.

### AWS Bedrock Agents

```python
import boto3

bedrock = boto3.client("bedrock-agent-runtime")
response = bedrock.invoke_agent(
    agentId="...",
    sessionId="...",
    inputText="...",
)
```

**Philosophy:** multi-vendor (Claude, Mistral, Llama, Cohere, Nova), enterprise-first, AWS-integrated.

---

## Topic 23.3 — The decision matrix

### The mnemonic — **VSCC**

> **"Vendor, Stack, Compliance, Cost"** — score each 1-5.

| Letter | Axis | Question |
|---|---|---|
| **V** | **V**endor commitment | How locked-in are we already to one vendor? |
| **S** | **S**tack alignment | Do we already use one vendor's other services (Vertex / Bedrock / Azure)? |
| **C** | **C**ompliance / region | Do we need data residency, GovCloud, on-prem? |
| **C** | **C**ost & feature priorities | Which native features do we need most (caching, realtime, computer use)? |

### Decision rules

```
V high (committed to Claude) → Anthropic Agent SDK
V high (committed to OpenAI / Custom GPTs) → OpenAI Agents SDK
S high (already on Vertex / Google Cloud) → Google ADK
S high (already on AWS) → Bedrock Agents (multi-vendor on AWS infra)
C high (regulated industry, data residency) → Bedrock or Vertex (enterprise contracts)
Realtime audio is critical → OpenAI Agents SDK (Realtime API leader)
Tool reliability + Skills + MCP critical → Anthropic Agent SDK
A2A multi-agent + Vertex → Google ADK
```

### The skeletal scorecard

```
PRODUCT: __________________________

V Vendor commitment       ___ / 5    notes: _____________________
S Stack alignment         ___ / 5    notes: _____________________
C Compliance / region     ___ / 5    notes: _____________________
C Cost & feature priorities ___ / 5  notes: _____________________

PRIMARY ADK: _________________________________________
SECONDARY ADK (if multi-vendor): _____________________
RATIONALE: ___________________________________________
```

### Worked examples

**Dakshin** (consumer voice, India, Claude-leaning).
- V=4 (Anthropic-leaning), S=2 (no AWS / GCP commitment yet), C=3 (DPDP compliance), C=4 (need MCP + Skills + tool reliability).
- **Primary: Anthropic Agent SDK.** Secondary: maybe Google ADK later for Sarvam-on-Vertex if we move there.

**Enterprise legal product** (multi-tenant, SOC 2, on AWS).
- V=2 (no vendor commitment), S=5 (AWS shop), C=5 (compliance), C=3 (multiple model providers desired).
- **Primary: AWS Bedrock Agents.** Lets you use Claude, Mistral, Nova on AWS infra under one compliance umbrella.

---

## Topic 23.4 — When ADKs aren't enough (escalating to Orchestration)

ADKs run *one* agent. If your product is multi-agent (Cursor, Lindy, enterprise pipelines), you need orchestration on top. Common pattern:

```
   ┌──────────────────────────────────┐
   │   LangGraph (orchestration)      │
   │   ┌────────┐  ┌────────┐         │
   │   │ Agent A│  │ Agent B│  ...    │
   │   │ (Claude│  │ (GPT-5 │         │
   │   │  via   │  │  via   │         │
   │   │ Anth   │  │ OpenAI │         │
   │   │ SDK)   │  │ SDK)   │         │
   │   └────────┘  └────────┘         │
   └──────────────────────────────────┘
```

Each agent runs on its preferred ADK. LangGraph coordinates. **You get vendor-portability AND native ADK features.** This is the modern shape for serious multi-agent products.

---

## Tasks for this chapter

- [ ] **Task 23.1** — Memorize AOGB (4 ADKs) and VSCC (decision axes). *Time: 15 min.*
- [ ] **Task 23.2** — Score Dakshin with VSCC. Pick primary ADK. Document. *Time: 20 min.*
- [ ] **Task 23.3** — Read each vendor's quickstart (Anthropic, OpenAI, Google, Bedrock). Note the mental-model differences. *Time: 60 min.*
- [ ] **Task 23.4** — For your current product, score VSCC and identify if the current ADK choice is right or wrong. Justify. *Time: 30 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know AOGB and which philosophy each ADK leans into.
- [ ] I can score VSCC and recommend the right ADK.
- [ ] I know when an ADK is enough vs when orchestration is mandatory.
- [ ] I have a documented ADK choice for my product.

---

## Self-check questions

1. Why does each cloud vendor ship its own ADK?
2. Anthropic Agent SDK vs OpenAI Agents SDK — name 2 philosophical differences.
3. When does Bedrock win over Anthropic Agent SDK even if you're using Claude?
4. Why doesn't an ADK substitute for an orchestration framework?
5. For Dakshin, which ADK and why?
6. What 4 axes (VSCC) do you use to decide?

---

## Common interview questions

**Q: "How do you decide which Agent SDK to use?"**

> *Score VSCC: vendor commitment, stack alignment, compliance, cost & feature priorities. Concrete examples: if we're an AWS-shop with strict SOC2 + multi-model needs, Bedrock Agents wins because it gives Claude/Mistral/Nova under one compliance umbrella. If we're Anthropic-committed and need MCP + Skills + tool reliability, Anthropic Agent SDK. If we're already on Vertex AI and need A2A multi-agent coordination, Google ADK. If voice realtime is the killer feature, OpenAI Agents SDK with Realtime API. The choice cascades: ADK → vendor → cost economics → which native features you can use.*

**Q: "Why not just use LangGraph for everything?"**

> *Because LangGraph (orchestration) doesn't replace the agent runtime — it sits above it. Inside LangGraph nodes, you still call ADKs (or raw API). LangGraph is for multi-agent coordination + portability + complex control flow. For a single-agent product, going straight to the ADK is simpler, faster to debug, and gives you vendor-native features (prompt caching, Skills, MCP) without an abstraction layer. Reach for LangGraph when you actually have multi-agent topology or need vendor swap.*

---

## CITED RESOURCES

1. Anthropic Agent SDK — https://docs.anthropic.com/en/docs/agents/
2. OpenAI Agents SDK — https://platform.openai.com/docs/guides/agents
3. Google ADK — https://google.github.io/adk-docs/
4. AWS Bedrock Agents — https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
5. Latent Space — Agent SDK comparison episodes
6. Anthropic engineering blog — agent patterns
