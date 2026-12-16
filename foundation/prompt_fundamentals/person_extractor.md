# Prompt Design — Part 5: Building the Person extractor

*Month 2 · Week 1 · 2026-12-16 · code: `foundation/prompt_fundamentals/assignment.py`*

## What I built
A `Person` extractor (name, email, age) using everything from Parts 1–4:
- a five-part system prompt (Part 1)
- few-shot examples (Part 2)
- `reasoning_effort="low"` (Part 3)
- a per-case PASS/FAIL test runner (Part 4)

## Bugs I hit, and what each taught me

| Bug | Lesson |
|---|---|
| Copied a teaching snippet whole into `FEW_SHOT`: a 2nd system message + a literal `{real_input}` placeholder | One set of instructions only. Example lists hold only user/assistant **pairs**; the code adds the system message and the real input. |
| `safe()` escaped `<` before `&` → `&lt;` became `&amp;lt;` | Escape the escape character **first** (same rule as SQL/HTML). |
| `"<text>{safe('...')}</text>"` without `f` → the model saw literal Python | Not an f-string = no interpolation. And `safe()` was defined after its use (NameError if it were an f-string). No need to escape my own trusted example text. |
| Runner only caught `ValidationError` | Also catch `Exception`, so one API error doesn't stop the run. Compute inside `try`, compare outside it. |
| Replaced old test cases when adding new ones | A test set only **grows**. Dropping cases = lost regression coverage (the Shelly case was the one testing the age rule). |

## The big lesson: green ≠ correct
- 3/3 PASS **with known bugs**: the easy test set didn't exercise the broken code.
- 4/4 PASS **with literal code text in the few-shot**: a strong system prompt carried the task alone. That's a hint that the examples may be unnecessary → test by removing them (an **ablation**).

> A passing suite proves only what it tests.

## Spec gaps: the Shelly case ("I born in 1990")
- Old prompt: "If a field is missing, return null". Is age *missing* if only a birth year is given? **Ambiguous.**
- **Low effort** took the helpful shortcut → `36` → PASS (luck).
- **High effort** read the rules literally → "not stated" → `null` → FAIL.

**Misconception I had:** "high effort failed, so high effort is worse" / "extraction needs high reasoning".
**Corrected:** high effort didn't extract worse. It **exposed a gap in my spec**. More reasoning = more literal about my instructions, gaps included.

Fix: state it explicitly — `age = {CURRENT_YEAR} - birth year` — and pass the year in from code, because **the model doesn't know today's date**.

### Choosing reasoning effort
- Fix the spec first, then run the suite at low **and** high.
- Both pass → ship **low** (cheaper, faster, and now proven enough).
- Only high passes → is it a **spec gap** (fix the prompt) or a **reasoning limit** (pay for it, maybe only on hard cases via routing, Month 5)?
- Use high effort as a **diagnostic** during development: where low and high disagree, look for an ambiguity.
- `reasoning_effort` is part of the prompt: change one thing, re-run everything.

## Ablation: deleting a "redundant" rule
If "Never guess or invent a value" is removed, **low effort** starts filling gaps with shortcuts:
- "My email is nothing" → `email="nothing"`
- the no-person text → an invented name
- the two-people case → Karim's email on Leena (partly still blocked by "Never use another person's email": defence in depth)

**Misconception I had:** "it fails because high reasoning follows the prompt strictly."
**Corrected:** with the rule gone, high effort has nothing to be strict about, and the main risk is **low effort inventing values**. In KYC, an invented email is worse than a null one.

> A rule that looks redundant is often the only thing stopping a low-effort shortcut. Prove it by deleting it and re-running the suite.

## Key takeaway

> **Every decision my tests rely on must be written in the prompt. Anything left unsaid is decided by luck, and luck changes with settings.**