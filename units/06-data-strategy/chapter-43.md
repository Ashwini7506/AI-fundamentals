# Chapter 43 — Synthetic Data Generation

## The opening question

> *I need 10,000 labeled examples to train / fine-tune / eval my AI feature. I don't have them. Real user data takes months to collect and annotation is expensive. Can I just have an LLM generate the data? **What's the playbook, and where does it bite me?***

Synthetic data is one of the highest-leverage moves a senior AI PM makes in 2026. **It collapses data scarcity from "wait 6 months for users to generate it" to "generate 10K examples this week."** It powers eval sets, fine-tune corpora, edge-case discovery, and red-team testing. But it has specific traps — distribution mismatch, mode collapse, leakage of biases — that PMs must understand to use it safely.

---

## Why synthetic data is a PM-level question

The naive view: *"engineering will figure out the training data."* In 2026, the reality is:

- Most companies don't have enough labeled data to fine-tune.
- Real-user data is slow to gather, sensitive (privacy), and expensive to annotate.
- LLMs can generate plausible labeled data in hours.
- The **quality and diversity of synthetic data IS the quality of the trained model.**

PM owns the synthetic data strategy because:
- Generation prompts ARE product decisions (what edge cases to include).
- Distribution targets ARE product decisions (what user mix to model).
- Eval against real data IS a PM-graded discipline.

---

## Topic 43.1 — Where synthetic data wins

### The 5 use cases

**Mnemonic — FERTILE**

> **"Fine-tune corpora, Eval sets, Red-team attacks, Test cases, ILe (instruction-following examples), Edge cases"**

(Slightly over-stuffed but sticks: *"FERTILE soil for AI training."*)

| Use case | Why synthetic |
|---|---|
| **F**ine-tune corpora | 10K-100K examples needed; real data slow |
| **E**val sets / golden sets | Need diverse, representative held-out data |
| **R**ed-team attack sets | Generate 100s of jailbreak/injection variants |
| **T**est cases for regression | Cover edge cases real users haven't hit yet |
| **I**nstruction-following examples | Train the model on your specific instructions |
| **L**E (legal / language edge cases) | Specific languages, dialects, code-switching |
| **E**dge cases | Rare scenarios you want the model to handle |

For Dakshin specifically: synthetic Hinglish utterances covering 100+ regional speech patterns is the killer use case. Real users won't generate this volume in time for launch.

---

## Topic 43.2 — The 4 generation patterns

### The mnemonic — **PSAR**

> **"Persona, Self-Instruct, Augmentation, RLAIF"**

| Letter | Pattern | What it generates |
|---|---|---|
| **P** | **P**ersona-driven | Generate inputs as if from various user personas |
| **S** | **S**elf-Instruct | LLM generates instructions + matching responses |
| **A** | **A**ugmentation | Take 10 real examples, generate 100 variants |
| **R** | **R**LAIF (RL from AI Feedback) | LLM generates labels / preferences for RL training |

### Worked example for Dakshin — persona-driven Hinglish utterances

```
PROMPT TO GENERATOR (Claude / GPT-5):
"Generate 50 voice-utterance examples for an Indian voice assistant.
Each example should:
- Be in Hindi, English, or Hinglish
- Cover one of 10 personas (auntie, grandfather, college student, autorickshaw driver, ...)
- Cover one of 8 intents (set alarm, send WhatsApp, pay UPI, find product, ...)
- Include realistic noise: code-switching, fillers (yaar, na, theek hai)
- Vary length 5-30 words

Output as JSON: { utterance, persona, intent, expected_action }

Examples:
[
  { utterance: 'Beta, kal subah saat baje uthaana, doodh wala bhi aane wala hai',
    persona: 'auntie', intent: 'set_alarm', expected_action: '...' },
  ...
]
"
```

You generate 5,000 examples in 2 hours of compute. **Then you eval them.** Some will be mode-collapsed, some unrealistic, some duplicated. Your job (Topic 43.3) is to filter and keep the good ones.

---

## Topic 43.3 — The 4 traps (and why every PM gets bit at least once)

### The mnemonic — **DBLM**

> **"Distribution mismatch, Bias amplification, Leakage, Mode collapse"**

| Letter | Trap | Symptom |
|---|---|---|
| **D** | **D**istribution mismatch | Synthetic looks plausible but doesn't match real-user distribution |
| **B** | **B**ias amplification | Generator's biases get baked into synthetic data |
| **L** | **L**eakage | Synthetic accidentally contains training-set artifacts (e.g., model's name, copyright phrases) |
| **M** | **M**ode collapse | All synthetic examples sound the same; lacks diversity |

### Per-trap fix

**Distribution mismatch.** Always validate synthetic distribution against a small REAL sample. If real users say "alarm laga de" 30% of the time, your synthetic set should reflect that.

**Bias amplification.** Multiple generator models (Claude + GPT + Llama). Compare distributions; reject any single-source biases.

**Leakage.** Output filter: scan synthetic data for known leak patterns (e.g., "As an AI language model"). Discard.

**Mode collapse.** Diversity metrics — measure n-gram overlap, semantic clustering. If 80% of synthetic examples cluster tightly, regenerate with stronger persona variation.

---

## Topic 43.4 — The 5-step PM workflow

### The mnemonic — **SCRIB**

> **"Spec, Cover, Run, Inspect, Blend"**

| Step | What you do |
|---|---|
| **S**pec | Define goal: how many examples, what distribution, what coverage |
| **C**over | Build persona × intent × edge-case matrix; generate to cover every cell |
| **R**un | Generate via prompt(s), batched (Batch API for cost) |
| **I**nspect | Sample 200 examples manually; eval distribution, bias, leakage, mode collapse |
| **B**lend | Mix synthetic with real labeled data (ratio depends on quality — start at 30% real / 70% synthetic) |

The blend ratio is the key PM call. Pure synthetic = brittle. Pure real = slow + expensive. Hybrid = best of both.

---

## Tasks for this chapter

- [ ] **Task 43.1** — Memorize FERTILE, PSAR, DBLM, SCRIB. *Time: 25 min.*
- [ ] **Task 43.2** — For Dakshin, write a generation prompt that produces 50 Hinglish voice utterances covering 5 personas × 4 intents = 20 cells. Aim for 200 examples. *Time: 60 min.*
- [ ] **Task 43.3** — Run the prompt against Claude or GPT-5. Inspect 30 outputs manually. Score for mode collapse + distribution match + leakage. *Time: 45 min.*
- [ ] **Task 43.4** — Write a 1-page Synthetic Data Plan for Dakshin: goals, generation method, eval, blend ratio. *Time: 30 min.*

**Total: ~3 hours.**

---

## PM checklist

- [ ] I know FERTILE — 5+ use cases.
- [ ] I know PSAR — 4 generation patterns.
- [ ] I know DBLM — 4 traps and the fix for each.
- [ ] I follow SCRIB workflow before shipping any synthetic data into training.

---

## Self-check questions

1. Name 5 places synthetic data wins.
2. PSAR — describe each pattern with an example.
3. DBLM — which trap is most insidious and why?
4. What's the blend-ratio call and how do you decide it?
5. Walk me through SCRIB on a Dakshin example.

---

## Common interview questions

**Q: "Tell me about a time you used synthetic data."**

> *(Have a real example; if none, frame around Dakshin.) Generic structure: name the use case (eval set / fine-tune / red-team), the generation method (PSAR — likely persona-driven), the inspection process (sampled X examples, found Y issues — distribution mismatch / mode collapse), the fix (regenerated with stronger persona variation, added real-data anchor), the blend ratio with real data, the eval result that justified the approach. Senior signal: I track DBLM (distribution / bias / leakage / mode collapse) explicitly. APMs miss the inspection step and ship synthetic data that looks fine but trains badly.*

**Q: "When does synthetic data fail you?"**

> *Distribution mismatch is the most common — synthetic looks plausible but doesn't match what real users actually do. Fix: always validate against a small real sample. Bias amplification is the most insidious — your generator (Claude or GPT) has biases that get baked into the synthetic set, then into the trained model. Fix: multi-source generation. Mode collapse is the most boring — synthetic data that all sounds the same. Fix: diversity metrics + stronger persona variation. The PM owns catching these BEFORE training; if you find out post-fine-tune, you've wasted weeks.*

---

## CITED RESOURCES

1. Anthropic — synthetic data guide — https://www.anthropic.com/research
2. "Self-Instruct" paper — https://arxiv.org/abs/2212.10560
3. "Constitutional AI" paper — https://arxiv.org/abs/2212.08073
4. NVIDIA NeMo on synthetic data — https://developer.nvidia.com/nemo
5. Hugging Face datasets — https://huggingface.co/datasets
