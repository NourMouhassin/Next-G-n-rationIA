# Slides: text copy of the three slides

Same figures as the deck "TD3 — Trustworthy GenAI: three slides" (three slides, Slides artifact). Sources of every figure of slide 3: `td3/slide3-sources.md`. Frequencies are "x of 20"; costs are USD per question, excluding tax.

## Slide 1: Models compared

Last attempt of each question, against `td3/data/reference-td1.csv`. R = right value, W = wrong value, - = no value. Totals are right / wrong / no value, of 20 questions.

| Model | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | Totals |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gpt-oss-20b | R | W | R | R | R | R | R | R | R | R | W | R | R | R | R | R | R | R | R | R | 18 / 2 / 0 |
| gpt-oss-120b | R | R | R | R | R | R | R | R | R | R | R | R | R | R | W | R | R | R | R | R | 19 / 1 / 0 |
| north-mini-code | R | W | R | R | R | R | R | W | W | W | W | R | R | R | W | R | W | W | W | R | 11 / 9 / 0 |
| qwen3.8-27b | R | R | R | R | R | R | R | R | W | R | R | R | R | R | W | - | W | R | W | R | 15 / 4 / 1 |
| dots-3 | R | W | R | R | R | R | R | W | W | W | W | R | R | R | R | R | - | W | R | R | 13 / 6 / 1 |
| Ling (day, replay) | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | W | W | R | 18 / 2 / 0 |

Why they fail:

- Wrong values appear only on age questions. The 10 period and product questions are right for every model.
- C09: north-mini-code drops 2026 minus birth year; qwen mixes birthday conditions and the order date.
- No value rather than a wrong one: qwen on C16 (HTTP 429), dots-3 on C17 (invalid SQL).

Paid routes, dated (`td3/day-prices.csv`):

- Groq Developer, 2026-12-02, USD per million tokens, input / output: 120B 0.33 / 0.71; 20B 0.17 / 0.36; qwen 0.80 / 4.00.
- No exact paid price: north-mini-code, dots-3 (2026-10-14); Ling, no endpoint (2026-12-02).

The day model (Ling) is a replay of recorded calls, not a fresh run.

## Slide 2: Quorum and wrong consensus

| 2-of-3 vote (n = 3, k = 2) | Right | Wrong | No answer |
|---|---|---|---|
| Without the day model: 120B, north-mini-code, qwen3.8-27b | 16 of 20 | 1 of 20 | 3 of 20 |
| With the day model: 120B, 20B, Ling | 20 of 20 | 0 of 20 | 0 of 20 |

No answer without the day model: C15, C17 and C19, each with three different values.

C09: the majority is wrong.

| Model | Value (cents) |
|---|---|
| gpt-oss-120b | 487980 |
| north-mini-code | 0 |
| qwen3.8-27b | 0 |

Vote: 0 cents (2 of 3). Reference: 487980 cents. The right value was the minority.

What would have detected it: an independent deterministic SQL query for the same question, run beside the vote: its 487980 differs from the vote's 0, so the amount is withheld and a human decides. Agreement is not proof. The day panel is right on all 20 questions of this batch, but this is one batch, and two of its members share a model family.

## Slide 3: Recommended configuration

USD per question, excluding tax.

| Configuration | Real spend | API equivalent | Errors, no answers | Total |
|---|---|---|---|---|
| GPT-OSS 20B | N/A | 0.000199405 | 10.00 | 10.000199405 |
| GPT-OSS 120B | N/A | 0.000373879 | 5.00 | 5.000373879 |
| TD 2 quorum | N/A | N/A | 5.75 | N/A |
| Day quorum | N/A | N/A | 0.00 | N/A |
| TD 2 routing | N/A | N/A | 0.00 | N/A |

Recommendation: GPT-OSS 120B + an independent deterministic SQL check before any customer-visible amount; on a mismatch, abstain and refer to a human. It has the lowest complete cost; the N/A totals are not ranked.

An error costs 100 USD (2 h × 50 USD/h), a no answer 5 USD (0.1 h × 50 USD/h), divided by the 20 questions: hypotheses, not provider charges.

- E* = 0.00348948 USD. Tipping point between the 20B and the 120B: the cost of one error above which the 120B is cheaper. Our case: 100 USD.
- 0.9% to 23.6%. 95 % interval for the 120B's 1 wrong answer of 20. At the upper bound the error cost is 23.61 USD per question, not 5.00.

Not covered: 20 questions that are not independent nor real traffic; reference values only on this bench; day model replayed; no general error rate; check cost and post-check accuracy N/A.
