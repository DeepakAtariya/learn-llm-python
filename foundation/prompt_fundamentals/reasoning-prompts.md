# Prompt Design — Part 3: Reasoning prompts

*Month 2 · Week 1 · 2026-12-14*

## 1. Why "think step by step" works

- A model generates **one token at a time**, and each token gets roughly the **same fixed amount of computation**.
- It has no hidden scratchpad: **the only way to "think more" is to write more tokens**. Every written token becomes context the next token can attend to (attention, Month 1 Day 3).

| Order | What happens |
|---|---|
| **Answer first**: `"Total: 340 AED. Because..."` | The answer token gets one token's worth of thought. What follows is justification after the model has committed. |
| **Reasoning first**: `"Fee 1: 120... Fee 2: 220... so total: 340 AED"` | The arithmetic is already in context when the answer token is written. |

> **Rule:** reasoning must come **before** the answer. Reasoning after the answer is decoration.

## 2. Two ways to get reasoning

1. **Prompted chain-of-thought (CoT):** "Think step by step, then give the final answer after `ANSWER:`." Works on any model.
2. **Reasoning models:** thinking is built in. **`gpt-oss-120b` (my exercise model) is one.** It reasons by default, with adjustable effort.
   - Groq: `reasoning_effort` (e.g. low / medium / high) sets how much it thinks; `reasoning_format` controls how the reasoning is returned (check Groq docs for exact values).

## 3. The cost: reasoning tokens are output tokens

- **Billed**, usually at the higher output-token price.
- **Latency:** you wait longer for the final answer.
- **Shared `max_tokens` budget:** set it too low and the model can spend it all thinking → truncated answer, `finish_reason: "length"` (Month 1 W2).

## 4. When it's worth it

| Task | Reasoning? |
|---|---|
| Multi-step maths, fee calculations, logic, comparing policy clauses | ✅ high: real accuracy gains |
| Classification with fuzzy rules (urgent / normal) | 🟡 low to medium: helps borderline cases |
| Simple extraction (`Person`: name, email, age) | ❌ low / none: nothing to reason about, just paying for tokens |

## 5. The trap for structured output

Prompted CoT puts reasoning text in the same output as the JSON → `model_validate_json()` fails on `"Let me think... {"name": ...}"`.

Fixes:
- Use a reasoning model: thinking arrives in a **separate field** from `content`. Parse only `content`.
- Or put a `reasoning` field in the schema **before** the answer field: `{"reasoning": "...", "label": "urgent"}`. Field order matters for the same "reasoning before answer" reason.

## 6. Worked case: "high effort on every request + reasoning after the label"

**Field order:** ✅ I got this right. `reasoning` before `label`; otherwise the label is chosen with one token of thought.

**High effort on every request:** wrong mainly because of **cost and latency at volume**:
- Thousands of complaints a day → many more expensive output tokens for little gain on the easy majority.
- Irony: a **fraud complaint waits longer to be routed**. For urgent cases, latency is part of accuracy.
- Better: low/medium by default; **escalate** borderline (low-confidence) cases to higher effort or a human = **model routing** (Month 5).

**Misconception I had:** "cache the repeated reasoning for similar cases to save tokens."
Right instinct, wrong layer:
1. **Exact-match caching almost never hits:** every customer words things differently.
2. **Semantic caching is dangerous for decisions:** "I **authorized** this transfer" vs "I **didn't authorize** this transfer" have near-identical embeddings but opposite labels (same lesson as my Day 2 love/HATE = 0.82). A cached `normal` for a fraud victim is the worst possible error.

**The right cache = prompt caching:** what's actually identical on every call is the **prefix** (system prompt + few-shot examples). Providers cache it → cheaper and faster (Month 5).

> Cache what's **identical** (the prompt prefix). Never cache a **decision** based on inputs that merely **look** alike.

## Key takeaway

> **A model can only think by writing. Make it write the reasoning before the answer, and pay for that only where the task needs it.**