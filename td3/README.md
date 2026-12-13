# TD 3 - Pair A: configuration table

Status: the six lines are computed on the data of the day (traces of TD 1, `traces-day-model.csv`, prices of `day-prices.csv` dated 2026-12-02). Real spend of the Groq calls is `N/A` until a free-plan proof (source and date) is added to `data/plan-evidence.csv`.

## Files

| File | Role |
|---|---|
| `build_configuration_table.py` | Computes the table. Standard library only. |
| `data/traces-td1.csv`, `data/reference-td1.csv` | Kit inputs, unchanged copies. |
| `day-prices.csv`, `traces-day-model.csv` | The data of the day, as received (20 lines of the day model; dated prices of the day, which replace the kit prices of 2026-10-05). The command below reads these two files. |
| `data/day/` | Byte-identical copies of the two files above, plus `traces-day-model.jsonl` (checked: same content as the CSV) and `modified-case-en.md`. Kept because `decision.md` and `pair_b_outcomes.py` read this path. |
| `data/prices-td1.csv` | Kit prices of 2026-10-05 and 2026-10-14, kept for the models that `day-prices.csv` does not change. |
| `data/configurations.json` | Definition of the six lines, including the routing rule (first model per question family). |
| `data/plan-evidence.template.csv` | Empty template for a free-plan proof (model, plan, checked date, source). Not used until filled and passed with `--plan-evidence`. |
| `configuration-table.csv` | Result: the columns of `configuration-comparison-en.csv`, then the columns named in the assignment. |
| `per-call-costs.csv` | One line per call made: state, tokens, price used, cost or `N/A`. Every total can be rebuilt from it. |
| `decision.md`, `pair_b_outcomes.py`, `pair_b_summary.csv`, `pair_b_audit.csv`, `pair_b_audit.log`, `pair_b_call_evidence.csv`, `pair_b_question_evidence.csv` | Pair B: decision, economic assumptions, independent recomputation of the six lines (`python3 td3/pair_b_outcomes.py`, from the repository root). |
| `slides.pdf`, `slides-outline.md`, `slides.md` | The three slides: `slides.pdf` is the deck itself (3 pages, one per slide); `slides.md` is its text copy; `slides-outline.md` is Pair B's outline. |
| `analysis.md`, `pair_c_analysis.py`, `pair_c_figures.csv` | Pair C: tipping point, Wilson interval, stress test, limits (`python3 td3/pair_c_analysis.py`, from the repository root). |
| `review-A.md`, `review-B.md`, `review-C.md` | Cross reviews of step 4: what each reviewer recomputed, found and fixed. |
| `modified-case.md`, `modified-case-table.csv`, `modified-case-per-call-costs.csv`, `build_modified_case_table.py` | Step 5: the day's modified case (`openai/gpt-oss-120b` withdrawn). The refused calls are synthetic, derived from the traces. The command is in `modified-case.md`. |
| `slide3-sources.md` | Step 6: one line per figure of slide 3, with its evidence and its inputs. |
| `.gitattributes` | `*.csv -text`: Git keeps the line endings of the CSV files exactly as the scripts write them, so a fresh clone rebuilds them byte for byte. |
| `../reports/td3.md` | Report of the TD (repository root, folder `reports/`). |

Rebuild the table from the repository root (fresh clone, standard library only):

```
python3 td3/build_configuration_table.py \
  --traces td3/data/traces-td1.csv td3/traces-day-model.csv \
  --reference td3/data/reference-td1.csv \
  --prices td3/data/prices-td1.csv td3/day-prices.csv \
  --configs td3/data/configurations.json \
  --out td3/configuration-table.csv --calls-out td3/per-call-costs.csv
```

## Rules applied

- Missing data is `N/A`. A zero is written only when it is established (a provider-reported `cost_native`, a refused call, a documented free plan).
- API-equivalent cost of a call = (input tokens x input price + output tokens x output price) / 1,000,000, with a dated price of the exact same model. No price is borrowed from a similar model.
- `attempts` counts every call made: retries, each quorum member, failed calls.
- A call refused before any answer (HTTP 429, 401, 404, network error) has no token counter. It stays in `attempts` and `access_failures`, it is not in `known_usage_attempts`, and it costs 0, with the HTTP status as proof.
- The API-equivalent total is `N/A` as soon as one call that returned an answer cannot be costed. The known subtotal is then given in its own column and is never projected as the configuration cost.
- `coverage` = `costed_attempts` / `known_usage_attempts`, written on every line.
- `actual_spend_usd_ex_tax`: `cost_native` when given; otherwise 0 only with a free-plan proof (source and date); otherwise `N/A`. `actual_spend_evidence` says which case applies.
- Real spend and API-equivalent cost are never added together.
- `api_equivalent_per_question_usd_ex_tax` = API-equivalent total / 20, only when the total is complete.

## Column definitions

| Column | Definition |
|---|---|
| `nature` | `real`, `replay`, or `real + replay` when a line mixes them. |
| `attempts` | Trace lines of the panel models on C01-C20, retries and refused calls included. |
| `access_failures` | Refused calls (HTTP status other than 200). |
| `known_usage_attempts` | Calls that returned an answer with token counters. |
| `costed_attempts` | Known-usage calls with a dated price of the exact same model. |
| `input_tokens`, `output_tokens` | Sums over the known-usage calls. Output = `tokens_completion` only. |
| `correct / incorrect / abstentions` | Per question, from the last attempt of each panel member, against `reference-td1.csv`. Sum = 20. For a quorum, `incorrect` is a wrong consensus. |
| Abstention | No value delivered: refused call, invalid SQL, or no consensus. |
| `elapsed_seconds` | Sum of `latency_ms` / 1000 over all attempts. A sum of call latencies, not a wall-clock time. |

## Decisions and assumptions

1. **Output tokens = `tokens_completion` only.** `tokens_reasoning` is information only. The Groq reasoning page we read does not say whether reasoning is inside `completion_tokens`, so this rests on a check of our traces. On the `sql` text, characters per token are 2.68 (gpt-oss-120b) and 2.55 (gpt-oss-20b) when reasoning tokens are subtracted, against 2.35 to 2.73 for the three models whose reasoning counter is 0 or empty (qwen3.8-27b, north-mini-code, dots-3). Without the subtraction the gpt-oss figures would be 1.46 and 1.44, which is implausible. This is an inference from the data, not a provider statement.
2. **Prices of the day replace the kit prices.** `day-prices.csv` updates `openai/gpt-oss-120b` (0.33 / 0.71 USD per million, input / output) and `openai/gpt-oss-20b` (0.17 / 0.36). `qwen/qwen3.8-27b` is unchanged (0.80 / 4.00, dated 2026-12-02). Against the kit prices, the API-equivalent cost of the gpt-oss lines is about 1.60 times higher (120b) and 1.62 times higher (20b).
3. **No exact paid price for three models:** `cohere/north-mini-code:free` and `dots-studio/dots-3-note-preview:free` (kit, checked 2026-10-14), and the day model `inclusionai/ling-3.0-flash-sante:free` (`day-prices.csv`: no endpoint serves this model). Any line that contains one of them has an API-equivalent total of `N/A`.
4. **The day model lines are replays.** They keep the counters of the run that produced them and are not a consumption of the day. They are counted in `attempts`, `known_usage_attempts` and tokens, because they are calls of the configuration, and the line `nature` says `replay`. Their real spend is the `cost_native` they carry, which is 0. *To confirm: the assignment does not say more about the real spend of the day model.*
5. **Real spend of Groq calls is `N/A`.** `cost_native` is empty on Groq lines and no free-plan proof is in our files. A derived zero needs a line in a `plan-evidence.csv` file (`--plan-evidence`) with plan, date and source.
6. The script recomputes each verdict (value against reference) and compares it with the trace `verdict` column. No disagreement on any trace. Pair B recomputed the six lines independently and found the same numbers. It also found a wording defect in the `limitations` text (unpriced calls were counted twice in the denominator of "x of y calls that returned an answer"); fixed, numeric columns unchanged.
7. **Line 6, the TD 2 routing rule.** Taken from `reports/td2.md` (Step 3, Pair C). Each question goes to the first model of its family: F1 period (C01, C04-C07, C20) to `cohere/north-mini-code:free`; F2 age on date (C02, C08, C09, C11) to `openai/gpt-oss-120b`; F2b age at order (C10) to `openai/gpt-oss-20b`; F3 product list (C03, C12-C14) to `dots-studio/dots-3-note-preview:free`; F4 combinations (C15-C19) to `openai/gpt-oss-20b`. One call per question. The checks of the rule (deterministic reference SQL, human review) are declared by the rule, are not LLM calls, and are not executed here, so they add no call and no cost. No first call was refused, so no fallback is used. If a first call were refused, this configuration has no fallback and the question would count as an abstention. *The one-page rule `td2/binome-C/routing-rule-en.md` and `policy.json` were not available when this table was built. Pair B reports in `decision.md` (section 1) that it compared them with `data/configurations.json` and found the same first model for every family; open the two files and confirm before the oral.*
8. **The routing line is scored on the data that built the rule.** Pair C selected the first models from these same 20 TD 1 traces (a model is eligible for a family only if it got every question of the family right). Its 20 / 0 / 0 is therefore an in-sample result and says nothing about future error rates.

## Hand-computed calls

**Priced call (prices of the day).** Trace line `groq:openai/gpt-oss-120b:C05`, attempt 1, `date_utc` 2026-10-21 12:42:57. `tokens_prompt` = 638, `tokens_completion` = 104 (of which `tokens_reasoning` = 22, not added). Price: Groq Developer, 0.33 USD input and 0.71 USD output per million tokens, dated 2026-12-02, source https://console.groq.com/docs/models.

```
(638 x 0.33 + 104 x 0.71) / 1,000,000 = (210.54 + 73.84) / 1,000,000 = 284.38 / 1,000,000 = 0.00028438 USD excl. tax
```

Real spend of this call: `N/A` (`cost_native` empty, no free-plan proof). The same value is in `per-call-costs.csv`.

**Refused call.** `groq:qwen/qwen3.8-27b:C16`, attempts 1 and 2: HTTP 429, no token counter. Both stay in `attempts` and `access_failures`, neither is in `known_usage_attempts`, each costs 0 (proof: HTTP 429).

**Call without a paid price.** `openrouter:inclusionai/ling-3.0-flash-sante:free:C01` (day model, replay): tokens known (648 input, 94 output), no endpoint serves this model, so the API equivalent is `N/A`. `cost_native` = 0 is carried by the trace.

## Result (TD 1 traces + day-model traces, prices of the day)

| Configuration | Nature | Correct / wrong / abstain | Attempts | Refused | Known usage | Costed | Coverage | API equivalent (USD) | Per question (USD) |
|---|---|---|---:|---:|---:|---:|---|---|---|
| gpt-oss-20b alone | real | 18 / 2 / 0 | 20 | 0 | 20 | 20 | 20/20 | 0.0039881 | 0.000199405 |
| gpt-oss-120b alone | real | 19 / 1 / 0 | 20 | 0 | 20 | 20 | 20/20 | 0.00747758 | 0.000373879 |
| Day model alone | replay | 18 / 2 / 0 | 20 | 0 | 20 | 0 | 0/20 | N/A | N/A |
| TD 2 quorum (gpt-oss-120b, north-mini-code, qwen3.8-27b) | real | 16 / 1 / 3 | 64 | 5 | 59 | 39 | 39/59 | N/A | N/A |
| Quorum of the day (gpt-oss-120b, gpt-oss-20b, day model) | real + replay | 20 / 0 / 0 | 60 | 0 | 60 | 40 | 40/60 | N/A | N/A |
| TD 2 routing rule (first model per family) | real | 20 / 0 / 0 | 20 | 0 | 20 | 10 | 10/20 | N/A | N/A |

Known subtotals, not configuration costs: 0.02740398 USD for the TD 2 quorum (39 priced calls), 0.01146568 USD for the quorum of the day (40 priced calls) and 0.00325198 USD for the routing rule (10 priced calls: 4 gpt-oss-120b and 6 gpt-oss-20b). The routing total is `N/A` because its 10 calls to north-mini-code (F1) and dots-3-note-preview (F3) have no exact paid price.

Real spend is `N/A` on the lines that contain Groq calls. It is 0 on the day model line, from the `cost_native` = 0 carried by its 20 lines.

Reading note for the quorum of the day: gpt-oss-120b is wrong on C15, gpt-oss-20b on C02 and C11, the day model on C18 and C19. No question has two wrong members, so every question has at least two correct votes.

## Still to do

- [ ] Confirm yourself the first model of each family against `td2/binome-C/routing-rule-en.md` and `policy.json` (decision 7; Pair B reports a match).
- [ ] Add a free-plan proof for the Groq calls, if the sub-group has one (source and date), in `data/plan-evidence.csv`, then rerun with `--plan-evidence data/plan-evidence.csv`. Without it, real spend stays `N/A` on every line that contains a Groq call.
- [ ] The first table (`configuration-table.csv`) and the first decision (`decision.md`) go in the 15:30 commit unchanged. The modified case has its own files and does not change them.
- [ ] Fill the brackets of the three review files and of `../reports/td3.md` (names, hashes, results of the checks) before the last commit.
