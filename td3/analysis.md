# TD3 — Step 3 / Pair C — Analysis

**Initial scenario, before the modified case.** ESILV · Trustworthy Generative AI · 11 December 2026. All costs in USD, excluding tax. Every frequency is written "x of 20" and is an observation of this batch of 20 questions only. Costs are divided by the 20 questions, not by the number of answers returned. No new API call was made and no file of Pair A or Pair B was changed.

Figures come from [`configuration-table.csv`](configuration-table.csv) (Pair A, prices of the day dated 2026-12-02) and from the two economic assumptions of Pair B in [`decision.md`](decision.md), section 2. The computation is in [`pair_c_analysis.py`](pair_c_analysis.py); every figure below has an identifier in [`pair_c_figures.csv`](pair_c_figures.csv).

## 0. Formulas first

Total cost per question of a configuration (same formula as Step 2):

```
total/question = api/question + (wrong / 20) × E + (abstentions / 20) × A
```

with `api/question` the API-equivalent cost of the calls divided by 20, `E` the cost of an error and `A` the cost of an abstention.

**Tipping point.** Two configurations `s` and `b` have the same total cost per question when

```
api_s + (wrong_s / 20) × E  =  api_b + (wrong_b / 20) × E
⇒  E* = (api_b − api_s) / ((wrong_s − wrong_b) / 20)
```

This holds when the abstentions of the two configurations are equal (then `A` cancels) and when `wrong_s ≠ wrong_b`.

**Wilson interval, 95 %** (observed rate `p`, `n = 20`, `z = 1.96`):

```
centre     = (p + z² / 2n) / (1 + z² / n)
half-width = z × √( p(1−p)/n + z² / 4n² ) / (1 + z² / n)
interval   = centre ± half-width
```

**Stress test.** Error cost per question at the upper bound = `upper bound × E`.

## 1. Tipping point

**Configurations compared:** GPT-OSS 20B alone and GPT-OSS 120B alone (lines 1 and 2 of Pair A's table). They are the only two of the six lines whose API-equivalent cost is complete (20 of 20 calls priced). The four other lines have an API-equivalent total of N/A, so no tipping point can be computed with them.

**Number that moves:** the cost of an error `E`. Everything else stays fixed. `A` plays no role: both configurations have 0 of 20 abstentions. The edge case of an equal number of wrong answers does not apply: 2 of 20 against 1 of 20.

| | GPT-OSS 20B | GPT-OSS 120B |
|---|---:|---:|
| `api/question` (table, column `api_equivalent_per_question_usd_ex_tax`) | 0.000199405 | 0.000373879 |
| Wrong answers | 2 of 20 | 1 of 20 |
| Abstentions | 0 of 20 | 0 of 20 |

Equation with the figures of the table:

```
0.000199405 + (2/20) × E  =  0.000373879 + (1/20) × E
0.1 E − 0.05 E            =  0.000373879 − 0.000199405
0.05 E                    =  0.000174474
E*                        =  0.00348948 USD per error
```

Check: at `E*` both totals equal 0.000199405 + 0.1 × 0.00348948 = 0.000373879 + 0.05 × 0.00348948 = 0.000548353 USD per question.

**Which configuration applies on each side.** Below `E*` = 0.00348948 USD per error, GPT-OSS 20B is the cheaper configuration: the one extra wrong answer of the 20B costs `E / 20` per question, which is less than the 0.000174474 USD per question by which the 120B calls are dearer. Above `E*`, GPT-OSS 120B is the cheaper one. Our use case (customer-facing revenue figures, `E` = 100 USD, assumption of Pair B) is about 28,658 times above `E*`, so GPT-OSS 120B applies: 5.000373879 USD per question against 10.000199405 USD for the 20B.

Two other readings of the same comparison, with `E` = 100 USD and `A` = 5 USD fixed:

- **Frequency of wrong answers of the 120B.** The two totals are equal when the 120B is wrong on a fraction `q* = 0.0999982553`, which is 1.99997 of 20. The 120B stays cheaper only while it makes fewer than about 2 of 20 wrong answers; it makes 1 of 20 here. At 2 of 20 the two make the same number of errors and the 20B is cheaper by 0.000174474 USD per question, the difference of their call costs.
- **Price of the 120B calls.** The two totals are equal if the 120B call price is multiplied by about 13,374 (13,373.8). The price of the calls does not drive this decision, the number of errors does.

## 2. Uncertainty

**Frequency used by the decision:** the 120B is wrong on **1 of 20** (question C15; Pair B, `decision.md`, section 5). Wilson 95 % interval with `p = 0.05`, `n = 20`, `z = 1.96`: centre 0.12251, half-width 0.11363, so **0.9 % to 23.6 %** (exact 0.008881 to 0.236136). It matches the reference table of the assignment (1 wrong of 20: 0.9 % to 23.6 %). For comparison, the 20B is wrong on 2 of 20: 2.8 % to 30.1 % (exact 0.027866 to 0.301038). The two intervals overlap from 2.8 % to 23.6 %.

**Stress test, cost of errors per question at the bounds** (`E` = 100 USD):

| Case | Wrong frequency | Error cost per question | Total per question (with API) |
|---|---:|---:|---:|
| 120B, observed | 1 of 20 (5.0 %) | 5.0000 USD | 5.0004 USD |
| 120B, upper bound | 23.6 % | 23.6136 USD | 23.6140 USD |
| 20B, observed | 2 of 20 (10.0 %) | 10.0000 USD | 10.0002 USD |
| 20B, upper bound | 30.1 % | 30.1038 USD | 30.1040 USD |

At the upper bound the error cost of the 120B is 23.61 USD per question instead of 5.00 USD, about 4.7 times more. It is about 63,158 times the API cost of the 120B calls (0.000373879 USD per question).

**Does the recommendation still hold?** It depends on which part.

- **The check holds, and the stress test strengthens it.** Without a check, a 120B at the upper bound would cost up to 23.61 USD of errors per question. The recommendation of Pair B puts an independent deterministic check before any customer-visible amount, and it is that check, not the model price, that limits the loss. The error rate and the cost of that check after verification are N/A: they were not measured.
- **The preference of the 120B over the 20B is not established.** If the 120B were at its upper bound (23.6 %) while the 20B stays at its observed 2 of 20, the 20B would be cheaper: 10.0002 USD against 23.6140 USD. If both are at their upper bounds, the 120B stays cheaper: 23.6140 USD against 30.1040 USD. The two intervals overlap and the observed gap is one question out of 20. This batch cannot rank the two models. Pair B's statement that the 120B has the lowest complete cost among the fully priced configurations stays true as an observation on this batch; "the 120B is the better model" cannot be concluded.

The Wilson interval assumes 20 independent draws. They are not (limit 1), so the real uncertainty is probably wider than the interval shown.

## 3. Limits

1. **The 20 questions are not independent and are not drawn from real traffic.** They belong to five question types of the test bench (F1 6 questions, F2 4, F2b 1, F3 4, F4 5; see `data/configurations.json`). Errors cluster by type: both wrong answers of the 20B are in F2 (C02, C11), both of the day model are in F4 (C18, C19), and the wrong answer of the 120B is in F4 (C15). The Wilson interval treats the 20 questions as independent draws and should be read as indicative.
2. **The reference values exist only on this test bench.** In production there is no reference to compare with, so a live check must not depend on the benchmark answers. The accuracy of the check itself was not measured.
3. **The day model's lines are replays.** The 20 lines of `inclusionai/ling-3.0-flash-sante:free` come from an earlier run. They are not fresh calls and say nothing about its present availability, latency or paid price (no exact-model paid price exists, so its API-equivalent cost is N/A). The same applies to the day quorum, which includes it.
4. **Twenty questions give no general error rate, no permanent ranking of models and no error bound guaranteed by a quorum.** In the TD 2 quorum on C09, two of three models returned the same wrong value (0 cents against 487980 cents) and the vote was wrong. The two GPT-OSS models also share a model family, so their errors may be correlated.
5. **The routing line is in-sample.** The first model of each family was chosen from these same 20 traces, so its 20 of 20 is not a test on new questions.
6. **The cost of an error and of an abstention are assumptions, and only two lines are fully priced.** `E` = 100 USD and `A` = 5 USD are illustrative values of Pair B, not measurements. The tipping point exists only between the two configurations with a complete API cost; the other four cannot be placed on it. Real spend on Groq calls is N/A (no free-plan proof).

This analysis covers the initial scenario. The modified case (withdrawal of the 120B) is Step 5 and is treated separately in `modified-case.md`.

## 4. Figures for slide 3 and where they come from

Slide 3 text (figures of Pair C):

> **Tipping point (20B vs 120B, moving number: cost of an error):** E* = 0.00348948 USD per error. Below it the 20B is cheaper, above it the 120B. Our use case, 100 USD per error, is about 28,658 times above: 120B.
> **Interval (120B wrong on 1 of 20):** 0.9 % to 23.6 % (Wilson, 95 %). At the upper bound the error cost is 23.61 USD per question instead of 5.00 USD. The check stays necessary; the choice of 120B over 20B is not established.
> **Not covered:** 20 questions that are not independent nor real traffic, reference values only on the bench, day model replayed, no general error rate.

| Figure | Value | Source |
|---|---|---|
| API cost per question, 20B / 120B | 0.000199405 / 0.000373879 USD | `configuration-table.csv`, lines "gpt-oss-20b alone" and "gpt-oss-120b alone", column `api_equivalent_per_question_usd_ex_tax`; per-call detail in `per-call-costs.csv`; `pair_c_figures.csv` IN_API_20B, IN_API_120B |
| Wrong answers, 20B / 120B | 2 of 20 / 1 of 20 | same table, column `incorrect`; `decision.md` section 1 (C02, C11 and C15) |
| `E` and `A` | 100 USD and 5 USD | `decision.md` section 2 |
| Total per question, 20B / 120B | 10.000199405 / 5.000373879 USD | `pair_c_figures.csv` TOT_20B, TOT_120B; `decision.md` section 3 |
| Tipping point `E*` | 0.00348948 USD per error | section 1 equation; `pair_c_figures.csv` TIP_E_STAR; check TIP_CHECK = 0 |
| Wilson interval, 1 of 20 | 0.9 % to 23.6 % | section 2; `pair_c_figures.csv` WIL_1_OF_20 |
| Stress test, 120B upper bound | 23.6136 USD error cost per question | section 2 table; `pair_c_figures.csv` STR_120B_ERR_UP |

## 5. Reproduce

From the repository root, with Pair A's table in `td3/`: `python3 td3/pair_c_analysis.py`. The script uses only the standard library, reads `configuration-table.csv`, writes `pair_c_figures.csv` and stops with an error if its Wilson function does not reproduce the four intervals of the assignment table (0, 1, 2 and 3 wrong of 20). To use other assumptions: `--error-cost` and `--abstention-cost`. The tipping point and the intervals were also recomputed with a second method (exact fractions for `E*`, the quadratic form of the Wilson interval): same values. Pair B recomputes the tipping point in the cross-review of Step 4.
