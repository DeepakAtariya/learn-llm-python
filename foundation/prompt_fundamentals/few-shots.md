# Prompt Design — Part 2: Few-shot examples

*Month 2 · Week 1 · 2026-12-14*

## 1. Zero-shot vs few-shot

- **Zero-shot:** describe the task, give no examples.
- **Few-shot:** also *show* 2–5 worked examples (input → output) before the real input.

Why it works: a model continues patterns. A rule like "classify the sentiment" leaves judgement calls open; three examples settle them.

### Where few-shot helps
- **Format and style** that's hard to describe in words ("write commit messages like *these*").
- **Fuzzy labels:** is "the app is fine I guess" positive or neutral? An example decides it.
- **Edge cases:** show exactly what to do when a field is missing.

## 2. How to send examples: fake conversation turns

```python
messages = [
  {"role": "system", "content": "Extract name, email, age as JSON. Missing → null."},
  {"role": "user", "content": "<text>Ali here, ali@x.com</text>"},
  {"role": "assistant", "content": '{"name":"Ali","email":"ali@x.com","age":null}'},   # example 1
  {"role": "user", "content": "<text>Sara, 28, no email yet</text>"},
  {"role": "assistant", "content": '{"name":"Sara","email":null,"age":28}'},           # example 2: edge case
  {"role": "user", "content": "<text>{real_input}</text>"},                              # the real input
]
```

The model is **stateless**, so it can't tell fabricated history from real history. I'm writing the history I want it to continue.

## 3. The catch: examples are stronger than instructions

The model copies **everything** about the examples, including things I didn't mean to teach.

| Bias | What happens |
|---|---|
| **Majority label** | 4 of 5 examples say "positive" → the model drifts toward "positive". |
| **Recency** | The *last* example pulls hardest. |
| **Surface copying** | Every example is short and English → long or Arabic input is handled worse. Every urgent example says "fraud" → the model learns "urgent = says fraud". |
| **Value leakage** | The model reuses a name or number from an example when the real input lacks one. |

### Cost
Examples are resent on **every call** (stateless). 5 examples × 100 tokens = +500 input tokens per request, forever (illustrative numbers). Prompt caching (Month 5) addresses this.

### Rule of thumb
Few, **varied**, representative examples: mix the labels, include at least one edge case, make the last example a typical case, and make sure no single word or trait appears in every example of one label.

## 4. Worked case: bank complaint classifier

**Setup:** labels `urgent` / `normal`. 4 few-shot examples; all `urgent` ones mention "fraud", and all are in English.
**Input (Arabic):** "Someone withdrew 5,000 AED from my account that I didn't authorize."

Both failures end with the same wrong label (`normal`), but they have **different causes**:

1. **Language → surface copying.** Urgent "looks like this English text"; Arabic doesn't match the pattern well. Fix: include Arabic (and other real-world) examples. (A strong multilingual model may still get it right: it's a risk, not a certainty.)
2. **Keyword shortcut → surface copying.** The model learns "urgent = contains *fraud*". The customer *describes* fraud ("withdrew… didn't authorize") without the word, so the shortcut says `normal`.
   Fix: vary the urgent examples ("my card was stolen", "a transfer I never made", "can't log in and my balance changed") **and** define the label by meaning in the instruction: *"urgent = possible unauthorized access or money movement, whatever words are used."*

**My mistake:** for #2 I restated the *outcome* ("won't be treated as urgent") instead of the *cause*. When asked "why", name the mechanism.

### Banking angle: errors are not symmetric
- False `urgent` → a few minutes wasted.
- Missed fraud → money lost + regulatory trouble.

So in finance, add: *"If unsure, choose `urgent`."* Choosing which error you'd rather make is a **design decision**, not a model problem.

## Key takeaway

> **The model learns from what my examples share, not from what I meant. Vary everything except the thing I'm teaching.**