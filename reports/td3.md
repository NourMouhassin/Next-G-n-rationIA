# TD 3 report: quantifying and deciding

ESILV · Trustworthy Generative AI · session of 11 December 2026. Three pairs (A, B, C) in one repository, folder `td3/`. All costs in USD, excluding tax. Frequencies are written "x of 20" and describe this batch of 20 questions only. Costs are per question (divided by 20).

Status: working draft. Items in square brackets, `[like this]`, are facts that only the members can fill in (names, hashes, results of checks they ran). They are listed in section 9. This report must be finished before the Moodle deadline, Sunday 13 December 2026, 23:59 Paris time.

## 1. What is real, replayed or synthetic

No call to a provider was made for TD 3. Every figure comes from the TD 1 traces, the day model's recorded lines, and the dated prices of the day.

| Item | Nature | Where | What it means |
|---|---|---|---|
| TD 1 traces of five models | Real calls of an earlier run | `td3/data/traces-td1.csv` | Measured earlier, not in this session. |
| Day model `inclusionai/ling-3.0-flash-sante:free` | **Replay** | `td3/traces-day-model.csv` | Counters of the run that recorded them, not a consumption of the day. Real spend 0 comes from `cost_native` = 0 carried by the trace. No endpoint serves this model, so its paid price does not exist (N/A). |
| Refused calls of the withdrawn `openai/gpt-oss-120b` (Step 5) | **Synthetic** | `td3/modified-case-per-call-costs.csv`, built by `td3/build_modified_case_table.py` | Derived from the traces, one refused call per question (HTTP 404, no value, no tokens, cost 0). Nothing was called. |
| Lines mixing the above | real + replay, real + synthetic, real + replay + synthetic | column `nature` of `td3/configuration-table.csv` and `td3/modified-case-table.csv` | The nature is written on every line. |
| Cost of an error E = 100 USD, of a no answer A = 5 USD | **Assumptions** | `td3/decision.md`, section 2 | Scenario values of Pair B, not measurements. |
| Routing line | In-sample | sixth configuration of `td3/data/configurations.json` | The first model of each family was chosen from the same 20 traces that score it. |

## 2. Work attempted and completed

| Step | Deliverable | Status | Link |
|---|---|---|---|
| 1. Cost table (Pair A) | six lines, one table | Done | `td3/configuration-table.csv`, `td3/per-call-costs.csv`, `td3/build_configuration_table.py` |
| 2. README with a hand-computed call (Pair A) | rebuild command from the repository root, rules, hand-computed priced call | Done | `td3/README.md` |
| 3. Decision and slides (Pair B) | decision, economic assumptions, recommendation | Decision done | `td3/decision.md`, `td3/pair_b_outcomes.py`, `td3/pair_b_summary.csv` |
| 3. Slides | three slides | Outline by Pair B, slides built afterwards [by whom] | `td3/slides-outline.md`, `td3/slides.md` (text copy); exported deck: [file name] |
| 3. Analysis (Pair C) | tipping point, interval, limits | Done | `td3/analysis.md`, `td3/pair_c_analysis.py`, `td3/pair_c_figures.csv` |
| 4. Cross reviews | three review files | Written as drafts; results [to fill after the reviewers ran the checks] | `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` |
| 4. First commit (table + first decision, before the modified case) | one commit before the reviews, one after | [commit hashes] | |
| 5. Modified case | new table, new decision, difference explained | Done | `td3/modified-case.md`, `td3/modified-case-table.csv`, `td3/modified-case-per-call-costs.csv`, `td3/build_modified_case_table.py` |
| 6. Sources of the slide-3 figures | one line per figure, 23 lines | Done; every cited line and every command was checked by us | `td3/slide3-sources.md` |
| 6. Fresh-clone check and three-link check by another pair | | [who, when, result] | |

## 3. Results of the first case

Six configurations scored on the 20 questions against `td3/data/reference-td1.csv`, with the prices of the day (`td3/day-prices.csv`, dated 2026-12-02). Source: `td3/configuration-table.csv`.

| Line | Nature | Right / wrong / no answer | Attempts | Refused | Priced / known usage | API equivalent per question |
|---|---|---|---:|---:|---|---|
| gpt-oss-20b alone | real | 18 / 2 / 0 | 20 | 0 | 20 / 20 | 0.000199405 |
| gpt-oss-120b alone | real | 19 / 1 / 0 | 20 | 0 | 20 / 20 | 0.000373879 |
| Day model alone | replay | 18 / 2 / 0 | 20 | 0 | 0 / 20 | N/A |
| TD 2 quorum (n = 3, k = 2) | real | 16 / 1 / 3 | 64 | 5 | 39 / 59 | N/A |
| Quorum of the day (n = 3, k = 2) | real + replay | 20 / 0 / 0 | 60 | 0 | 40 / 60 | N/A |
| TD 2 routing rule | real | 20 / 0 / 0 | 20 | 0 | 10 / 20 | N/A |

Real spend is N/A on every line with Groq calls (no proof of a free plan, `td3/decision.md`, line 66). It is 0 on the day model line, from `cost_native`. It is never added to the API-equivalent cost.

**Decision (Pair B, `td3/decision.md`).** With E = 100 USD and A = 5 USD, GPT-OSS 120B costs 5.000373879 USD per question and GPT-OSS 20B costs 10.000199405 USD per question, both before any check. The recommendation is GPT-OSS 120B with an independent deterministic SQL check before any customer-visible amount. On a mismatch, an unsupported question or an unavailable check, the answer is withheld and goes to a human. The other four lines have a total of N/A, so they are not ranked.

**Tipping point (Pair C, `td3/analysis.md`).** E* = 0.00348948 USD per error: above it the 120B is cheaper than the 20B. Our E is about 28,658 times larger, so the 120B applies in this scenario.

**Uncertainty.** One wrong answer of 20 for the 120B has a 95 % Wilson interval of 0.9 % to 23.6 %. At the upper bound the 120B's error cost would be 23.6136 USD per question instead of 5.00. The intervals of the two models overlap (2.8 % to 23.6 %), so this batch does not establish that the 120B is better than the 20B. The independent check is what the recommendation rests on, and its accuracy and cost were not measured.

## 4. Modified case: `openai/gpt-oss-120b` withdrawn (Step 5)

All 20 calls to the withdrawn model are refused (HTTP 404, synthetic, cost 0). Quorums keep n = 3 and k = 2, and a refused member does not vote. A routing question sent to the withdrawn model has no answer because no other route serves it. Source: `td3/modified-case.md`.

| Line | Nature | Right / wrong / no answer | Refused | Priced / known usage |
|---|---|---|---:|---|
| 20B alone | real | 18 / 2 / 0 | 0 | 20 / 20 |
| 120B alone (withdrawn) | synthetic | 0 / 0 / 20 | 20 | 0 / 0 |
| Day model alone | replay | 18 / 2 / 0 | 0 | 0 / 20 |
| TD 2 quorum | real + synthetic | 10 / 1 / 9 | 25 | 19 / 39 |
| Quorum of the day | real + replay + synthetic | 16 / 0 / 4 | 20 | 20 / 40 |
| TD 2 routing rule | real + synthetic | 16 / 0 / 4 | 4 | 6 / 16 |

The recommendation changes to GPT-OSS 20B with the same independent check (10.000199405 USD per question, before the check). The withdrawal costs 10.000199405 − 5.000373879 = 4.999825526 USD per question in this scenario. On its raw numbers the 20B costs more than handing every question to a human (5.00 USD per question), so the recommendation holds only if the check works. The quorum of the day and the routing rule have the lowest business subtotal (1.00 USD per question) but an N/A total, so they are not ranked.

## 5. Successes and failures

**Successes**

- The table rebuilds identically from a fresh copy of the files with the README command, from the repository root. Evidence: `td3/README.md`, `td3/configuration-table.csv`.
- Pair B recomputed the six lines independently: 12 numeric and coverage fields per line, no difference with Pair A, and the available per-call prices match. Evidence: `td3/pair_b_audit.csv`, `td3/pair_b_audit.log`, `td3/pair_b_outcomes.py`.
- Pair C's script reproduces the four intervals given in the assignment (0 to 3 wrong of 20) before it prints its own. Evidence: `td3/pair_c_analysis.py`.
- Every figure of slide 3 has a line in `td3/slide3-sources.md` with a file, a line number and a command. We checked that every cited line exists, that the value is at 33 of the targets, and that the 16 commands run from the repository root and print the value. A check by a member of another pair is still to be done (section 2).

**Failures and defects**

- *Wording defect in the table.* Pair B found that the text of the column `limitations` counted unpriced calls twice in the denominator of "x of y calls that returned an answer". Fixed in `td3/build_configuration_table.py`; only the text of that column changed on four lines, and all numeric columns are identical.
- *Wrong answers.* GPT-OSS 20B: C02 and C11. GPT-OSS 120B: C15. Day model: C18 and C19. TD 2 quorum: a wrong consensus on C09 (votes 487980, 0, 0 for a reference of 487980) and no answer on C15, C17 and C19 (three different values each). Evidence: `python3 td3/pair_b_outcomes.py` (error output) and the cells `groq:openai/gpt-oss-20b:C02` (`td3/data/traces-td1.csv`, line 123), `groq:openai/gpt-oss-20b:C11` (line 172), `groq:openai/gpt-oss-120b:C15` (line 54), `groq:openai/gpt-oss-120b:C09` (line 20), `openrouter:cohere/north-mini-code:free:C09` (line 446), `groq:qwen/qwen3.8-27b:C09` (line 290).
- *No value, not a wrong one.* `groq:qwen/qwen3.8-27b:C16` returned HTTP 429 on both attempts. `openrouter:dots-studio/dots-3-note-preview:free:C17` returned SQL with a syntax error (verdict `sql_invalid`).
- *Not resolved.* Real spend of the Groq calls stays N/A: no free-plan proof was available. The routing line follows the text of `reports/td2.md`; the one-page rule and `policy.json` were not open when the table was built, and Pair B reports in `td3/decision.md` (section 1) that it found the same first model for every family. [Confirmation by a member who opened both files.]

## 6. Observed causes and hypotheses

**Observed in the traces** (last attempt of each question of each model, against the reference):

- All the wrong values and missing answers of the six models are on the ten questions with an age condition (C02, C08 to C11, C15 to C19). The ten questions with only a period or a product list (C01, C03 to C07, C12 to C14, C20) are right for every model.
- C09: north-mini-code writes an age formula with the birth year but without the reference year (`td3/data/traces-td1.csv`, line 446), and qwen3.8-27b compares the order date, not the reference date, with the birthday (line 290). Both return 0 cents instead of 487980.
- GPT-OSS 120B, which returned 487980 on C09, was outvoted two to one. A majority of two is not a check.

**Hypotheses, not tested here**

- Age-at-a-date questions need date arithmetic with a birthday correction, which is a harder SQL pattern than a period filter. We did not run an ablation or change a prompt to test it.
- The two small models may make correlated mistakes because they reuse similar patterns. The two GPT-OSS models also share a model family, so a panel of the day that is right on 20 of 20 is not independent evidence.
- Output tokens are counted as `tokens_completion` only, because on our traces the reasoning tokens appear to be included in it (characters per token: 2.68 for the 120B and 2.55 for the 20B once reasoning is subtracted; 1.46 and 1.44 without it). This is an inference from the data, not a provider statement (`td3/README.md`, decision 1).

## 7. Limitations

1. The 20 questions are not independent and not real traffic; errors cluster by type. The interval treats them as independent.
2. The reference values exist only on this bench; a live check cannot use them. The accuracy and the cost of the independent check were not measured.
3. The day model's lines are replays. They say nothing about its availability, latency or price today.
4. Twenty questions give no general error rate, no permanent ranking of models and no bound guaranteed by a quorum (C09).
5. The routing result is in-sample.
6. E and A are assumptions; only two lines have a complete API cost, so the tipping point exists only between them. Real spend of Groq calls is N/A.
7. The modified case uses synthetic refused calls; it shows what the rules give, not what a provider would do.

Details: `td3/analysis.md`, section 3.

## 8. Contributions

| Pair | Members | Contribution |
|---|---|---|
| A | [names] | Cost table and its script, README with a hand-computed call, correction of the `limitations` wording, modified-case table and script. |
| B | [names] | Decision and economic assumptions, independent recomputation of the six lines (`td3/pair_b_*`), slides outline. |
| C | [names] | Tipping point, Wilson interval and stress test (`td3/analysis.md`, `td3/pair_c_*`). |
| Reviews | [names of the reviewers who actually ran each check] | `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md`. |

Use of AI: the scripts of Pair A (`td3/build_configuration_table.py`, `td3/build_modified_case_table.py`), the text of Pair A and of Pair C, the three slides and this draft were drafted with an AI assistant (Claude), as the assignment allows for code and text. [Pair B: state your own use of AI. Everyone: who reviewed what.] The oral and the quiz are done without AI.

## 9. Next steps and open items

- Fill the items in brackets: commit hashes, names, reviewers' results, who built the slides, the name of the exported deck, the fresh-clone check and the three-link check.
- Open `td2/binome-C/routing-rule-en.md` and `policy.json` and confirm the first model of each family (section 5).
- Measure the independent check: its cost per question and the error and no-answer frequencies after it. Until then the total cost of the recommended configuration is only a raw model cost.
- If a free-plan proof exists for the Groq calls, add it (source and date) to `td3/data/plan-evidence.csv` and rerun the table; otherwise real spend stays N/A.
- Test the routing rule and the quorum on questions that were not used to build them.

## 10. Reproduce

From the repository root, standard library only:

```
python3 td3/build_configuration_table.py --traces td3/data/traces-td1.csv td3/traces-day-model.csv --reference td3/data/reference-td1.csv --prices td3/data/prices-td1.csv td3/day-prices.csv --configs td3/data/configurations.json --out td3/configuration-table.csv --calls-out td3/per-call-costs.csv
python3 td3/build_modified_case_table.py --traces td3/data/traces-td1.csv td3/traces-day-model.csv --reference td3/data/reference-td1.csv --prices td3/data/prices-td1.csv td3/day-prices.csv --configs td3/data/configurations.json --out td3/modified-case-table.csv --calls-out td3/modified-case-per-call-costs.csv
python3 td3/pair_b_outcomes.py
python3 td3/pair_c_analysis.py
```

Prompts: none was written or changed in TD 3; the prompts of TD 1 are those recorded in the traces (`prompt_sha256` column of `td3/data/traces-td1.csv`).
