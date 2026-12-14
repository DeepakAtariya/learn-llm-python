# Prompt Design — Part 4: Prompt iteration

*Month 2 · Week 1 · 2026-12-14*

## 1. Prompts are code

A prompt change is a code change: it can fix one case and **quietly break three others**. Iterating by vibes (try one input, looks better, ship it) is like testing a backend change by hitting one endpoint once.

## 2. The loop

```
1. Build a fixed test set      → 10–20 inputs, including the nasty ones
2. Run the current prompt      → record every output
3. Read the failures           → why did each one fail?
4. Form ONE hypothesis         → "it misses emails written as 'name at domain dot com'"
5. Change ONE thing            → add that rule, or one example
6. Re-run the WHOLE set        → not just the case you were fixing
7. Compare before vs after     → case by case, not only the total
```

## 3. Rules that make it work

| Rule | Why |
|---|---|
| **Fixed test set** | If inputs change between runs, you can't tell whether the prompt improved or the inputs got easier. |
| **Edge cases on purpose** | Missing fields, two people, Arabic, injection attempts (Part 1), very long input. Easy inputs pass with any prompt. |
| **One change at a time** | Change several things together and you can't attribute the effect. Same as debugging. |
| **Re-run everything** | Catches **regressions**: the fix for case 7 breaks case 3. |
| **Control randomness** | Sampling → same prompt, different outputs. Temperature 0 for extraction; run important cases more than once. One lucky run proves nothing. |
| **Every bug becomes a test** | A production failure gets added to the set so it can't silently come back. |
| **Version prompts** | Keep them in git so you can diff "what changed" when quality drops. |

Backend mapping: test set = **regression suite**; "every bug becomes a test" = how I'd treat a production incident. Month 5 formalises this as **evals** (golden datasets, automatic scoring, LLM-as-judge).

### What to measure for the `Person` extractor
- **Valid output rate:** did `Person.model_validate_json()` succeed?
- **Field accuracy:** each field vs the expected answer written for that input.
- **No invention:** no email in the input → `email` is null, not made up.

## 4. Worked case: 12/15 → 12/15 after two changes

**Setup:** Version A passes 12/15. Two changes at once ("never invent an email" rule + a new few-shot example). Version B also passes 12/15.

**Got right:** run the suite several times. A single 12 vs 12 may just be noise.

**Misconception I had:** "same score = the same 3 cases still fail, nothing changed."
**Wrong.** The total only counts passes, not *which* cases passed:

| Case | A | B |
|---|---|---|
| #4 no email in text | ❌ | ✅ fixed by the rule |
| #9 two people | ❌ | ✅ fixed by the example |
| #11 Arabic | ✅ | ❌ **broken** |
| #13 "name at domain" email | ✅ | ❌ **broken** |
| #15 very long text | ❌ | ❌ |

*(Illustrative.)* B fixed 2 and broke 2: the total score hid a **regression**. Two changes at once → can't tell which change caused which effect (maybe they cancelled out).

**Next steps:**
1. Compare **case by case**: which cases flipped, in which direction?
2. **Split the changes:** A + rule only, then A + example only.
3. **Read the newly broken cases:** e.g. a new English example pulling the Arabic case off (surface copying, Part 2).

### Beware chasing 15/15
- Tweaking until *these exact 15* pass can **overfit** the prompt to the test set, not to real inputs.
- Some failures don't belong in the prompt: a 50-page input is a chunking problem, a malformed email is a validation problem in code.
- Ask: **why does each case fail, and is the prompt the right place to fix it?**

## Key takeaway

> **A total score hides regressions. Change one thing, re-run everything, and compare case by case.**