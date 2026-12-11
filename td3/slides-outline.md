# Three slides — Pair B (English content, initial scenario)

## Slide 1 — Models compared

| Model/configuration | Correct | Wrong | Abstention |
|---|---:|---:|---:|
| GPT-OSS 20B | 18 out of 20 | 2 out of 20 | 0 out of 20 |
| GPT-OSS 120B | 19 out of 20 | 1 out of 20 | 0 out of 20 |
| Ling (day replay) | 18 out of 20 | 2 out of 20 | 0 out of 20 |
| TD2 quorum | 16 out of 20 | 1 out of 20 | 3 out of 20 |
| Day quorum | 20 out of 20 | 0 out of 20 | 0 out of 20 |
| TD2 routing | 20 out of 20 | 0 out of 20 | 0 out of 20 |

**Limit:** day model = replay; routing = in-sample, primary routes only. No claim of guaranteed accuracy.

Sources: `data/traces-td1.csv`, `data/day/traces-day-model.csv`, `data/reference-td1.csv`, `data/configurations.json`; independently cross-checked against `configuration-table.csv`.

Speaker: We score the final value against the independent reference. For a quorum, we score the vote, not the individual models. The router's perfect result is not an independent test.

## Slide 2 — Quorum and wrong consensus

**C09: the historical majority is wrong.**

- GPT-OSS 120B → 487,980 cents
- Cohere → 0 cents
- Qwen → 0 cents
- Vote: 0 cents (2 of 3); reference: 487,980 cents.

Historical quorum: 16 correct out of 20, 1 wrong out of 20, 3 abstentions out of 20. Day quorum: 20 correct out of 20. Cohere's age calculation omits the reference-year subtraction; Qwen's birthday conditions contradict one another. A majority can share an error. Verify independently for financial amounts.

Sources: TD1 C09 rows, reference C09, `../reports/td2.md` and `../sql/td2-binome-B/`.

Speaker: In the old quorum, the correct answer loses the vote. The newer panel performs better on this batch, but this is not proof of future correctness or independent model errors.

## Slide 3 — Recommend GPT-OSS 120B + independent SQL check

Customer-facing revenue assistant. **$100/error** (2 hours × $50/h); **$5/abstention** (6 minutes × $50/h). Hypotheses, not provider charges.

| Configuration | API/question | Business/question | Total/question |
|---|---:|---:|---:|
| 20B | $0.000199405 | $10 | $10.000199405 |
| 120B | $0.000373879 | $5 | **$5.000373879** |
| TD2 quorum | N/A | $5.75 | N/A |
| Day quorum | N/A | $0 | N/A |
| TD2 routing | N/A | $0 | N/A |
| Qwen (extra comparison) | $0.00099632 | $20.25 | $20.25099632 |

120B: 19 correct out of 20, 1 wrong out of 20, 0 abstentions out of 20 (raw model). Lowest complete observed cost; other unpriced configurations cannot be ranked. Independently validate the revenue result before release; abstain if mismatch or verification is unavailable. Checker cost and post-check performance: N/A. Actual Groq spend: N/A (not added to totals).

Speaker: The API cost is small relative to correcting a wrong client figure. We chose the least expensive fully priced option and require a deterministic check. We cannot conclude that the unpriced alternatives cost more.

### Slide 3 evidence map (speaker notes; not a fourth slide)

- E=$100, A=$5: explicit economic assumptions in `decision.md`, section 2; 2×50 and 0.1×50.
- 20B 12814 input / 5027 output tokens, 20 attempts: all `groq:openai/gpt-oss-20b:C01`–`C20` in TD1 trace; price 0.17/0.36 dated 2026-12-02 in `data/day/day-prices.csv`. `(12814×0.17+5027×0.36)/1000000/20 = 0.000199405`. Wrong C02/C11 → 2×100/20 = 10; total 10.000199405.
- 120B 12814 input / 4576 output tokens, 20 attempts: all `groq:openai/gpt-oss-120b:C01`–`C20`; price 0.33/0.71, same file/date. `(12814×0.33+4576×0.71)/1000000/20 = 0.000373879`. C15 value 68670, reference 168680; 1×100/20 = 5; total 5.000373879. Nineteen other values match; no missing answer.
- Old quorum C09 wrong; C15/C17/C19 abstain. `(1×100+3×5)/20=5.75`. Missing exact Cohere price → N/A. Day quorum zero observed wrong or abstentions, but missing Ling price → total N/A. Routing zero observed wrong or abstentions, but missing Cohere/Dots price → total N/A; in-sample.
- Qwen 11978 input / 2586 output; five evidenced 429 refusals, 19 answered attempts; `(11978×0.8+2586×4)/1000000/20=0.00099632`. Wrong C09/C15/C17/C19, abstention C16 → `(4×100+1×5)/20=20.25`; total 20.25099632.
- All six required rows agree with A's `configuration-table.csv`; supplemental Qwen from the same raw traces and day prices. Complete costs verified by `pair_b_outcomes.py` and `pair_b_audit.csv`. This is the initial scenario; the later 120B withdrawal is a separate Step 5.
