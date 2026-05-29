# Chapter 37 — Enterprise AI Platforms (Vertex / Bedrock / Azure AI Foundry)

## The opening question

> *Most B2B AI deployment in 2026 doesn't happen on Anthropic.com or OpenAI.com directly. It happens on **Vertex AI, AWS Bedrock, or Azure AI Foundry.** Why? What do these platforms add, what do they take away, and how do PMs decide?*

This is the chapter that turns "we'll just use the API" into "we'll deploy on the right platform with the right compliance posture, the right enterprise contracts, and the right model portfolio." **For any B2B AI product targeting enterprises, the platform decision is the contract decision.** This chapter teaches it.

---

## Why platform choice is a PM problem

Engineering will pick the platform they're most comfortable with. **Wrong reason.** Platform choice determines:

- **Compliance** (SOC 2, HIPAA, FedRAMP, EU data residency, India DPDP)
- **Enterprise contract leverage** (volume discounts, custom SLAs, dedicated capacity)
- **Model portfolio** (which models are available; which can you swap to)
- **Existing-customer fit** (does your customer already buy from AWS/GCP/Azure?)
- **Cost economics at scale** (per-token vs reserved capacity; integrated billing)

PM owns this call. It rolls into the AI PRD, the compliance review, and sales conversations.

---

## Topic 37.1 — The 3 major platforms

### The mnemonic — **VBA**

> **"Vertex, Bedrock, Azure"**

| Platform | Vendor | Strength |
|---|---|---|
| **V**ertex AI | Google Cloud | Gemini-native, ADK + A2A integration, BigQuery + data integration |
| **B**edrock | AWS | Multi-vendor models (Claude, Mistral, Nova, Llama, Cohere) on AWS infra |
| **A**zure AI Foundry | Microsoft | Azure-native, deep OpenAI partnership, enterprise compliance |

### The capability matrix

| Feature | Vertex | Bedrock | Azure AI |
|---|---|---|---|
| Native models | Gemini 2.5, Imagen, Veo | Claude, Mistral, Nova, Llama, Cohere | OpenAI (GPT-5, etc.), Phi, Mistral |
| Multi-vendor model menu | ✅ also hosts Claude, Llama | ✅✅✅ broadest | ✅ growing |
| Enterprise contracts | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Compliance certifications | SOC 2, HIPAA, FedRAMP, EU AI Act | SOC 2, HIPAA, FedRAMP, GovCloud | SOC 2, HIPAA, FedRAMP, EU |
| Data residency (India) | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ Mumbai region | ⭐⭐⭐⭐ Pune region |
| Native agent framework | Vertex AI Agent Builder + ADK | Bedrock Agents | Azure AI Agent Service |
| Best-fit customer | Google Cloud-shop, Workspace customers | AWS-shop, multi-vendor | Microsoft-shop, OpenAI customers |

---

## Topic 37.2 — When each platform wins

### The mnemonic — **CASES**

> **"Customer-stack, Agent-needs, Sovereignty, Economics, Specialty-models"**

Score 1-5; high = matters more.

| Letter | Axis | Question |
|---|---|---|
| **C** | **C**ustomer stack alignment | Does the target customer already use AWS / GCP / Azure? |
| **A** | **A**gent / orchestration needs | Need first-class agent runtime + multi-vendor models? |
| **S** | **S**overeignty / compliance | FedRAMP, GovCloud, EU, India DPDP? |
| **E** | **E**conomics | Volume discounts, reserved capacity, dedicated tenancy? |
| **S** | **S**pecialty models | Need access to specific model not on other platforms? |

### Decision rules

```
Customer is AWS-heavy → Bedrock (path of least resistance)
Customer is Microsoft-heavy → Azure AI Foundry
Customer is Google Cloud / Workspace → Vertex
Multi-vendor model portfolio mandatory → Bedrock (broadest menu)
GovCloud / FedRAMP-strict → Bedrock GovCloud or Azure Gov
India DPDP + sovereignty → Mumbai region on AWS Bedrock or Pune on Azure
You need Gemini 2.5 specifically → Vertex
You need GPT-5 specifically → Azure AI Foundry (or OpenAI direct)
You need Claude with multi-vendor flexibility → Bedrock
```

### The skeletal scorecard

```
PRODUCT: __________________________

C Customer stack          ___ / 5    notes: _______________
A Agent / orchestration   ___ / 5    notes: _______________
S Sovereignty / compliance ___ / 5    notes: _______________
E Economics               ___ / 5    notes: _______________
S Specialty models        ___ / 5    notes: _______________

PRIMARY PLATFORM: ___________________________________
RATIONALE: __________________________________________
```

### Worked examples

**Dakshin** — consumer, India, Anthropic-leaning.
- C=2 (consumer, no enterprise stack), A=4, S=4 (DPDP), E=2 (small scale), S=3
- **Primary: Anthropic direct API** (skip platforms — small consumer scale doesn't need enterprise platform overhead). If Dakshin Pro for businesses ships, revisit and consider Bedrock Mumbai.

**Indian B2B SaaS for healthcare** — multi-tenant, HIPAA, India operations.
- C=3 (some AWS), A=4, S=5, E=4, S=3
- **Primary: AWS Bedrock Mumbai** (HIPAA + Mumbai region + multi-vendor flexibility).

**EU enterprise customer** with Microsoft 365 deployment.
- C=5, A=3, S=5 (EU AI Act), E=5, S=4 (need GPT-5)
- **Primary: Azure AI Foundry** (Microsoft alignment + EU compliance + GPT-5 access).

---

## Topic 37.3 — The PM's platform-decision artifacts

### What you produce

A **Platform Decision Memo** for the AI PRD. Contains:

- CASES scorecard with scores + rationale
- Primary platform + secondary fallback
- Compliance certification list mapped to customer requirements
- Cost projection on the platform (per-token rates × expected volume × discount tier)
- Migration path if the choice has to change later

This is not engineering work. **This is product/strategy work the PM owns.** Most APMs delegate this to engineering and lose strategic control.

---

## Tasks for this chapter

- [ ] **Task 37.1** — Memorize VBA and CASES. *Time: 15 min.*
- [ ] **Task 37.2** — For Dakshin (consumer) AND a hypothetical Dakshin-for-business, score CASES and pick a primary platform for each. Document. *Time: 30 min.*
- [ ] **Task 37.3** — For your current company / OutX, audit current AI deployment platform. Identify gaps. *Time: 30 min.*
- [ ] **Task 37.4** — Write a 1-page Platform Decision Memo for the strongest candidate. *Time: 45 min.*

**Total: ~2 hours.**

---

## PM checklist

- [ ] I know VBA and the strengths of each.
- [ ] I score CASES before recommending a platform.
- [ ] I produce Platform Decision Memos with compliance + cost + migration path.
- [ ] I know the difference between platform and SDK (Bedrock = platform; Anthropic SDK = SDK; you can use SDK ON Bedrock).

---

## Self-check questions

1. Why doesn't every B2B AI product just call Anthropic / OpenAI APIs directly?
2. VBA — name the 3 platforms and one strength of each.
3. CASES — recite the 5 axes.
4. When does Bedrock win even if you only use Claude?
5. For an Indian healthcare SaaS, which platform and why?

---

## Common interview questions

**Q: "How do you pick between Vertex / Bedrock / Azure AI Foundry?"**

> *Score CASES — customer stack alignment, agent/orchestration needs, sovereignty/compliance, economics, specialty models. Customer stack is usually the dominant factor. If the target enterprise customer is on AWS, Bedrock — easier procurement, integrated billing, AWS-native compliance. If Microsoft 365 / Azure shop, Azure AI Foundry — same logic. If Google Workspace customer, Vertex. Where the customer doesn't have a stack preference, the secondary factors decide: Bedrock for multi-vendor flexibility, Vertex for Gemini-specific features and tight A2A integration, Azure for OpenAI-specific access. The PM call: don't pick the platform you're comfortable with; pick the one that minimizes your customer's procurement and compliance friction.*

**Q: "Why use Bedrock for Claude when you can use Anthropic directly?"**

> *Three reasons. Compliance: Bedrock inherits AWS's compliance certifications (HIPAA, FedRAMP, GovCloud) which Anthropic alone doesn't always provide. Procurement: enterprise customers often have AWS contracts already; adding Bedrock is a procurement amendment, not a new vendor. Multi-vendor: same Bedrock contract gives you Claude + Mistral + Nova + Llama + Cohere — flexibility without 5 separate vendor contracts. The trade-off: Bedrock typically lags Anthropic direct by 1-3 months on new model releases and may not have all features (e.g., Skills, MCP) at full parity.*

---

## CITED RESOURCES

1. Vertex AI — https://cloud.google.com/vertex-ai
2. AWS Bedrock — https://aws.amazon.com/bedrock/
3. Azure AI Foundry — https://azure.microsoft.com/en-us/products/ai-foundry/
4. Bedrock multi-vendor model card — https://docs.aws.amazon.com/bedrock/latest/userguide/foundation-models.html
5. Anthropic on Bedrock partnership — https://www.anthropic.com/news/aws-bedrock
6. Stratechery — "AI platform economics" essays
