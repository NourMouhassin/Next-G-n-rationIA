# TD3 — Step 5 — Modified case of the day: `openai/gpt-oss-120b` withdrawn

ESILV · Trustworthy Generative AI · 11 December 2026. All costs in USD, excluding tax. Frequencies are written "x of 20", as observations of this batch only; costs are divided by the 20 questions.

**The fact** (`data/day/modified-case-en.md`): the provider withdrew `openai/gpt-oss-120b`. Every call to it is refused before any answer (HTTP 404, no value, no token counter); no other route serves this exact model. Prices of the day and the other models do not change. The model of line 2 of our table is the withdrawn model.

**Unchanged:** the use case (customer-facing SQL assistant reporting revenue figures), the cost of an error E = 100 USD and the cost of an abstention A = 5 USD (`decision.md`, section 2). The first table `configuration-table.csv` and the first decision `decision.md` are not modified; this file starts from them.

## 1. The new table

Files: [`modified-case-table.csv`](modified-case-table.csv) (same columns as the first table), [`modified-case-per-call-costs.csv`](modified-case-per-call-costs.csv) (one line per call, including the refused ones), computed by [`build_modified_case_table.py`](build_modified_case_table.py), which reuses the code of the first table. From the repository root:

```
python3 td3/build_modified_case_table.py \
  --traces td3/data/traces-td1.csv td3/traces-day-model.csv \
  --reference td3/data/reference-td1.csv \
  --prices td3/data/prices-td1.csv td3/day-prices.csv \
  --configs td3/data/configurations.json \
  --out td3/modified-case-table.csv --calls-out td3/modified-case-per-call-costs.csv
```

**How the fact was applied.** No network call; we start again from the traces.

- The 20 trace lines of the withdrawn model are replaced by 20 refused calls, one per question sent to it: HTTP 404, no value, no token counter, cost 0. They are marked `synthetic` (derived, not measured). They stay in `attempts` and `access_failures` and are not in `known_usage_attempts`.
- The withdrawn model alone gives no answer on any question.
- A quorum keeps n = 3 and k = 2. The withdrawn member stays in n and does not vote: a question has an answer only when the two other members return the same value.
- The routing rule keeps its text. Its first model for F2 (age on date: C02, C08, C09, C11) is the withdrawn model. In `reports/td2.md` (Step 3) only gpt-oss-120b got every F2 question right in TD 1, and a model that is not correct on all the cells of a family is not used as a downgrade when the primary route fails. No other route serves this exact model, so no next model is called. A deferral would give no answer today either; here there is no refill to wait for. The 4 questions have no answer (counted as abstentions). The other 16 first calls are unchanged.
- The lines that never call the withdrawn model (lines 1 and 3) do not change.

| Line | Nature | Right / wrong / no answer (of 20) | Attempts | Refused | Known usage | Priced | Coverage | API equivalent | Per question | Real spend |
|---|---|---|---:|---:|---:|---:|---|---|---|---|
| 1. gpt-oss-20b alone | real | 18 / 2 / 0 | 20 | 0 | 20 | 20 | 20/20 | 0.0039881 | 0.000199405 | N/A |
| 2. gpt-oss-120b alone (withdrawn) | synthetic | 0 / 0 / 20 | 20 | 20 | 0 | 0 | 0/0 | 0 | 0 | 0 |
| 3. Day model alone | replay | 18 / 2 / 0 | 20 | 0 | 20 | 0 | 0/20 | N/A | N/A | 0 |
| 4. TD 2 quorum (n = 3, k = 2) | real + synthetic | 10 / 1 / 9 | 64 | 25 | 39 | 19 | 19/39 | N/A | N/A | N/A |
| 5. Quorum of the day (n = 3, k = 2) | real + replay + synthetic | 16 / 0 / 4 | 60 | 20 | 40 | 20 | 20/40 | N/A | N/A | N/A |
| 6. TD 2 routing rule | real + synthetic | 16 / 0 / 4 | 20 | 4 | 16 | 6 | 6/16 | N/A | N/A | N/A |

Known subtotals, not configuration costs: 0.0199264 USD for the TD 2 quorum (19 priced calls), 0.0039881 USD for the quorum of the day (20 priced calls) and 0.00140386 USD for the routing rule (6 priced calls). The totals of lines 4, 5 and 6 stay N/A because of the models without an exact paid price (north-mini-code, the day model, dots-3; see `modified-case-table.csv`, column `missing_for_complete_total`).

Line 2 costs 0 because its 20 calls are refused (HTTP 404, no tokens); its real spend is 0 for the same reason. `elapsed_seconds` is N/A on every line that contains a synthetic call, because those calls have no measured latency (the column `limitations` gives the sum of the measured latencies of the real calls). On each line right + wrong + no answer = 20.

**Three questions checked by hand.**

- *Line 5, C02 (reference 590320).* The 120B is refused and does not vote. The 20B returns 0 and the day model returns 590320: two different values, none reaches k = 2, so no answer. In the first table the 120B's 590320 made the majority with the day model.
- *Line 4, C09 (reference 487980).* north-mini-code and qwen3.8-27b both return 0: consensus on 0, wrong. It is the same wrong consensus as in the first table, where the 120B was the outvoted minority.
- *Line 6, C02.* The first model of F2 is the withdrawn model: refused (HTTP 404), no next model, no answer.

## 2. The new decision

Total cost per question = API cost per question + (wrong / 20) × E + (no answer / 20) × A. Every figure is read in `modified-case-table.csv`.

| Configuration | API per question | Error part | Abstention part | Business subtotal | Total per question |
|---|---:|---:|---:|---:|---:|
| 1. 20B alone | 0.000199405 | 2/20 × 100 = 10.00 | 0/20 × 5 = 0.00 | 10.00 | **10.000199405** |
| 2. 120B alone (withdrawn) | 0 | 0/20 × 100 = 0.00 | 20/20 × 5 = 5.00 | 5.00 | 5.00 |
| 3. Day model alone | N/A | 2/20 × 100 = 10.00 | 0/20 × 5 = 0.00 | 10.00 | N/A |
| 4. TD 2 quorum | N/A | 1/20 × 100 = 5.00 | 9/20 × 5 = 2.25 | 7.25 | N/A |
| 5. Quorum of the day | N/A | 0/20 × 100 = 0.00 | 4/20 × 5 = 1.00 | 1.00 | N/A |
| 6. TD 2 routing rule | N/A | 0/20 × 100 = 0.00 | 4/20 × 5 = 1.00 | 1.00 | N/A |

Where the cost of the calls is N/A, the total is N/A: only the error and abstention parts are known. The 5.00 of line 2 is not a service: it is the price of handing all 20 questions to a human (20 no answers of 20), because the withdrawn model answers nothing.

**Recommendation: GPT-OSS 20B + an independent deterministic read-only SQL check before any customer-visible amount** (raw cost 10.000199405 USD per question, before the check).

- **Check:** the same as in the first decision. A separately validated business query, with the exact customer, date and product filters, is computed independently of the model; its number is compared with the model's output. On a mismatch, an unsupported question, an access failure or an unavailable check, the answer is withheld and the question goes to a human. The benchmark reference is used only for evaluation. This configuration calls only the 20B: there is no next model, so there is no unchecked fallback.
- **Why this one:** it is the only configuration that still answers questions and has a complete cost, and the first decision ranked the configurations by complete cost in the same way. The three other configurations that answer have an N/A total, so they cannot be ranked against it.
- **What the ranking does not say:** the quorum of the day and the routing rule have the lowest observed business subtotal (1.00 USD per question: 0 wrong, 4 no answers of 20). They would be more expensive than the 20B only if their unknown API part exceeded 10.000199405 − 1.00 = 9.000199405 USD per question. No price confirms or excludes that, so we do not rank them. The routing result is in-sample, and the quorum of the day depends on a replayed free model whose paid price does not exist. A majority of two is not a check (C09).
- **Condition:** on its raw numbers the 20B (10.000199405 USD per question) costs more than handing every question to a human (5.00 USD per question, line 2). The recommendation therefore holds only if the check works. The cost of the check and the error and abstention frequencies after the check were not measured: N/A.

## 3. The difference explained

**Line by line (first table → new table).**

| Line | What changes | Why |
|---|---|---|
| 1. 20B alone | Nothing. | It never calls the withdrawn model. |
| 2. 120B alone | Right 19 of 20 → 0; wrong 1 → 0; no answer 0 → 20; refused 0 → 20; known usage 20 → 0; priced 20 → 0; coverage 20/20 → 0/0; API total 0.00747758 → 0; real spend N/A → 0. Attempts stay 20. | All 20 calls are refused (HTTP 404), cost 0, and give no answer. |
| 3. Day model alone | Nothing. | It never calls the withdrawn model. |
| 4. TD 2 quorum | Right 16 → 10; wrong 1 → 1; no answer 3 → 9; refused 5 → 25; known usage 59 → 39; priced 39 → 19; coverage 39/59 → 19/39; known subtotal 0.02740398 → 0.0199264. Attempts stay 64. Total stays N/A. | The 20 calls to the 120B become refused calls. With two voters left, any disagreement gives no consensus: C02, C08, C10, C11, C16 and C18 were right by 2 of 3 with the 120B and now have no answer. The wrong consensus on C09 does not change. |
| 5. Quorum of the day | Right 20 → 16; wrong 0 → 0; no answer 0 → 4; refused 0 → 20; known usage 60 → 40; priced 40 → 20; coverage 40/60 → 20/40; known subtotal 0.01146568 → 0.0039881. Attempts stay 60. Total stays N/A. | The 120B was the tie-breaker. The 20B is wrong on C02 and C11 and the day model on C18 and C19: those four questions now have no answer. |
| 6. Routing | Right 20 → 16; wrong 0 → 0; no answer 0 → 4; refused 0 → 4; known usage 20 → 16; priced 10 → 6; coverage 10/20 → 6/16; known subtotal 0.00325198 → 0.00140386. Attempts stay 20. Total stays N/A. | The 4 F2 questions (C02, C08, C09, C11) were sent to the 120B; the rule has no eligible next model, so they have no answer. |

**Does the recommendation change?** Yes. The first recommendation was GPT-OSS 120B + the independent check (5.000373879 USD per question, raw). With the 120B withdrawn it becomes GPT-OSS 20B + the same check (10.000199405 USD per question, raw).

**What the withdrawal costs per question for this use case:** 10.000199405 − 5.000373879 = **4.999825526 USD per question** (raw model cost, before the check). It is 5.00 USD more for errors (2 of 20 wrong instead of 1 of 20, × 100 USD / 20) less 0.000174474 USD for the calls (the 20B is cheaper per call). The business subtotal of the other lines also rises: TD 2 quorum 5.75 → 7.25, quorum of the day 0.00 → 1.00, routing 0.00 → 1.00 USD per question, plus an API part that stays N/A.

**Limits of this file.** The refused calls are synthetic, derived from the traces; nothing was called. The routing line applies the text of the TD 2 rule as written in `reports/td2.md`; the one-page rule `td2/binome-C/routing-rule-en.md` should be checked for the same case. The result of 20 questions is not a general error rate, and the quorum and routing results come from the same batch that built them.
