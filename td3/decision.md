# TD3 — Step 2 / Pair B — Decision

**Initial scenario, before the modified case.** ESILV · Trustworthy Generative AI · 11 December 2026. All costs in USD, excluding tax. Economic loss assumptions are illustrative, not company measurements. No fresh API calls or changes to Pair A's files or kit prompts. All six configurations have been independently recalculated from the supplied data; numeric results match Pair A's table. The user-facing check recommended below has not been benchmarked.

## 1. Models and configurations scored against the reference

Inputs: [`data/traces-td1.csv`](data/traces-td1.csv) (104 real attempts), [`data/day/traces-day-model.csv`](data/day/traces-day-model.csv) (20 replayed attempts), [`data/reference-td1.csv`](data/reference-td1.csv) (C01–C20). Use the last attempt per model/question for scoring and every attempt for costs. A refused call or invalid SQL yields no value; a numeric zero is a valid answer. For quorum, select the numeric result with at least two votes **before** comparing to the independent reference; otherwise abstain. A refused voter stays in the three-member panel. Missing data are N/A, not zero or an observed abstention.

| Configuration | Correct | Wrong | Abstention |
|---|---:|---:|---:|
| GPT-OSS 20B alone | 18 out of 20 | 2 out of 20 | 0 out of 20 |
| GPT-OSS 120B alone | 19 out of 20 | 1 out of 20 | 0 out of 20 |
| Day model alone (Ling 3.0 Flash Sante; replay) | 18 out of 20 | 2 out of 20 | 0 out of 20 |
| TD2 2-of-3 quorum (120B, Cohere, Qwen) | 16 out of 20 | 1 out of 20 | 3 out of 20 |
| Day 2-of-3 quorum (120B, 20B, Ling) | 20 out of 20 | 0 out of 20 | 0 out of 20 |
| TD2 routing (primary route only) | 20 out of 20 | 0 out of 20 | 0 out of 20 |
| Qwen alone (supplementary, not a seventh line in Pair A's table) | 15 out of 20 | 4 out of 20 | 1 out of 20 |

Every row totals 20. Exact exceptions: 20B wrong on C02/C11; 120B wrong on C15; Ling wrong on C18/C19; historical quorum wrong on C09, abstains on C15/C17/C19; Qwen wrong on C09/C15/C17/C19, abstains on C16 (two HTTP 429 attempts). No day-panel question has two wrong members. The day quorum and routing show zero observed errors, not a zero future error probability. GPT-OSS 20B and 120B share a model family; this day panel should not be treated as three independent families.

**Routing check against the actual TD2 rule:** [`../td2/binome-C/policy.json`](../td2/binome-C/policy.json) and [`../td2/binome-C/routing-rule-en.md`](../td2/binome-C/routing-rule-en.md) agree with A's [`data/configurations.json`](data/configurations.json): F1 (C01,C04–C07,C20) → Cohere, F2 (C02,C08,C09,C11) → 120B, F2b (C10) and F4 (C15–C19) → 20B, F3 (C03,C12–C14) → Dots. All preferred primary routes returned a correct value. This is **in-sample**, because the same observations were used to select these models. No fallback or extra verification was executed; the prescribed customer checks are not part of this measured score.

### Wrong consensus (C09)

| Trace cell ID | Last value (euro cents) |
|---|---:|
| `groq:openai/gpt-oss-120b:C09` | 487980 |
| `openrouter:cohere/north-mini-code:free:C09` | 0 |
| `groq:qwen/qwen3.8-27b:C09` | 0 |

Reference C09 = 487980 cents; vote = 0 cents (two of three). Cohere omits `2026 - birth_year`; Qwen uses contradictory birthday predicates and the order date rather than the specified reference date. See [`../reports/td2.md`](../reports/td2.md) and [`../sql/td2-binome-B/C09-cohere-original.sql`](../sql/td2-binome-B/C09-cohere-original.sql), [`../sql/td2-binome-B/C09-qwen-original.sql`](../sql/td2-binome-B/C09-qwen-original.sql). Agreement is not truth. The correct result can be checked with a validated independent SQL query.

## 2. Use case and economic assumptions

Customer-facing SQL assistant reporting revenue figures (orders × quantities × unit prices, with the requested filters). A wrong number sent to a client requires investigation and correction; an abstention is routed to a human instead.

- **Error E = $100**: assume 2 staff-hours at a loaded rate of $50/hour to investigate, correct and communicate an incorrect amount. Excludes reputational/contractual losses.
- **Abstention A = $5**: assume 6 minutes (0.1 hour) of human calculation at $50/hour. Excludes opportunity cost and assumes one intervention per abstention.

These are scenario assumptions, not trace observations. The same values apply to every configuration and must remain fixed in Step 5.

## 3. API-equivalent cost and total economic cost

Use [`data/day/day-prices.csv`](data/day/day-prices.csv): exact model prices for Groq Developer, checked 2026-12-02, source https://console.groq.com/docs/models. Prices in USD per million input/output tokens: 20B 0.17/0.36, 120B 0.33/0.71, Qwen 0.80/4.00. Cohere, Dots, Ling have no documented exact-model paid price. A free replay is not a paid-equivalent price. Output is `tokens_completion` only, not plus `tokens_reasoning`; inclusion of reasoning is an inference from the trace evidence explained by Pair A, not independently confirmed provider documentation. Assume plain text without separate cache/tool fees, as in A's table.

For one priced call: `cost = (tokens_prompt * input_price + tokens_completion * output_price) / 1,000,000`.

Example `groq:openai/gpt-oss-120b:C05`, attempt 1 (2026-10-21 12:42:57 UTC): 638 input and 104 output tokens. `(638 × 0.33 + 104 × 0.71) / 1,000,000 = $0.00028438`. This matches [`per-call-costs.csv`](per-call-costs.csv). The 22 reasoning tokens are not added a second time. A refused HTTP 429 attempt without token counters costs zero under A's refusal convention; it is still an attempt. Do not assign zero to a successfully answered but unpriced call.

Sum every attempt, including wrong answers and retries, then divide by the 20 questions (not the number of successful calls). Recomputed complete API-equivalent costs:

- 20B: `(12814 × 0.17 + 5027 × 0.36) / 1,000,000 = $0.00398810`; divide by 20 = **$0.000199405/question**.
- 120B: `(12814 × 0.33 + 4576 × 0.71) / 1,000,000 = $0.00747758`; divide by 20 = **$0.000373879/question**.
- Qwen supplementary: 24 attempts, 5 evidenced HTTP 429 refusals (C16 twice, C18, C19, C20), 19 priced answered attempts. `(11978 × 0.80 + 2586 × 4.00) / 1,000,000 = $0.01992640`; divide by 20 = **$0.00099632/question**. No invented cost for unpriced models.

| Configuration | Priced / known usage | Complete API equivalent (20 questions) | Known subtotal only, if incomplete | Actual spend (20 questions) |
|---|---:|---:|---:|---:|
| 20B | 20/20 | $0.00398810 | — | N/A |
| 120B | 20/20 | $0.00747758 | — | N/A |
| Day model | 0/20 | N/A | N/A | $0 (replay) |
| TD2 quorum | 39/59 | N/A | $0.02740398 | N/A |
| Day quorum | 40/60 | N/A | $0.01146568 | N/A |
| TD2 routing | 10/20 | N/A | $0.00325198 | N/A |
| Qwen supplementary | 19/19 | $0.01992640 | — | N/A |

Coverage is priced calls / known-usage calls, not question accuracy. Quorum TD2 has 64 attempts including 5 refused. No proof of a free Groq plan is supplied, so all rows with Groq calls have actual spend N/A. Ling's 20 replay traces carry `cost_native=0`; this does not establish a current paid price or fresh consumption. Never add actual spend to API-equivalent cost. Known subtotals are not complete configuration costs.

`Total/question = API-equivalent calls/question + (wrong/20 × E) + (abstention/20 × A)`.

| Configuration | API/question | Error component | Abstention component | Business subtotal | Total/question |
|---|---:|---:|---:|---:|---:|
| 20B | $0.000199405 | 2/20 × $100 = $10 | 0/20 × $5 = $0 | $10 | **$10.000199405** |
| 120B | $0.000373879 | 1/20 × $100 = $5 | 0/20 × $5 = $0 | $5 | **$5.000373879** |
| Day model | N/A | 2/20 × $100 = $10 | 0/20 × $5 = $0 | $10 | N/A |
| TD2 quorum | N/A | 1/20 × $100 = $5 | 3/20 × $5 = $0.75 | $5.75 | N/A |
| Day quorum | N/A | 0/20 × $100 = $0 | 0/20 × $5 = $0 | $0 | N/A |
| TD2 routing | N/A | 0/20 × $100 = $0 | 0/20 × $5 = $0 | $0 | N/A |
| Qwen supplementary | $0.00099632 | 4/20 × $100 = $20 | 1/20 × $5 = $0.25 | $20.25 | **$20.25099632** |

The six required configurations are evaluated, but only two have complete prices. Qwen alone is an additional fully priced third comparison, not a modification to A's six rows. The old quorum's error component equals the 120B error component, but it adds $0.75 per question through abstention. The new quorum and routing cannot be ranked by complete cost; their zero observed business loss is not their total cost.

## 4. One recommendation for the initial scenario

**GPT-OSS 120B + independent deterministic read-only SQL verification before any customer-visible amount.** Its raw model score is 19 out of 20 correct, 1 out of 20 wrong (C15), 0 out of 20 abstentions; its raw expected cost is $5.000373879 per question. This is the lowest complete cost among the evaluated fully priced configurations, not a proven global minimum. The day quorum may be competitive but its full API-equivalent cost and availability are unknown (Ling is a replay). Routing's 20 correct out of 20 is fitted to this sample.

Use a separately validated business-query template with the current data and the exact customer/date/product filters; compare the independent numerical result with the model's output. On mismatch, unsupported question, access failure, or unavailable check, **abstain and refer to a human**. Do not simply re-execute the model's own SQL, since that repeats its semantic error. Never bypass this check for fallback models. The benchmark reference is used only for evaluation; live verification must not depend on the benchmark answers.

The stated economic result is for the raw benchmark configuration, before the proposed verification. The checker has not been implemented/measured in these traces, so its operational cost, latency and post-check error/abstention frequencies remain N/A. The comparison is not a production accuracy guarantee. No payments are automatically triggered.

## 5. Handoff and reproducibility

- Pair C should compare the two fully priced mandatory rows, 20B vs 120B, using E = $100 and A = $5; use the raw 120B observed error frequency of **1 out of 20** for the requested Wilson analysis, subject to teacher confirmation of the wording. The interval is not a guarantee of representative future performance.
- Reproduce: `python td3/pair_b_outcomes.py` from repository root after A's files are in place (or supply the extracted `td3` path as argument). This standard-library audit independently scores votes and recomputes prices using Decimal; it implements the same strict-majority rule as TD2. It ran successfully on the supplied ZIP. See `pair_b_audit.csv` and `pair_b_audit.log`. Twelve numeric/coverage fields per official row match Pair A, including actual spend and cost coverage; the available per-call prices also match. It does not modify any A file.
- A's free-text `limitations` has a denominator defect: it adds unknown calls to known-usage calls even when the unknown-price calls are already included in known usage. Correct counts for unpriced / answered: day model 20/20, historical quorum 20/59, day quorum 20/60, routing 10/20. Structured numeric columns and computed prices are correct. Inform A; do not edit their files.
- The modified case [`data/day/modified-case-en.md`](data/day/modified-case-en.md) withdraws 120B. That is a separate Step 5 counterfactual, not a revision of the initial table. The initial recommendation cannot be deployed under the modified fact. Recompute the new six lines, choose a new checked configuration, and quantify the change separately; do not silently substitute the modified case into Step 2.
