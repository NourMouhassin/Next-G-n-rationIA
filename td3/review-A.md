# TD3 — Step 3 cross-review — Pair A's work, reviewed by Pair C

**Status: DRAFT.** Fields in [brackets] are for the reviewers. Run each command yourself from the repository root, then write your result and your name. The second part below was done by Pair B and is real evidence in the repository; the first part must be done by Pair C.

**Reviewers (Pair C):** [first name last name], [first name last name]
**Reviewed:** `td3/configuration-table.csv`, `td3/per-call-costs.csv`, `td3/README.md`
**Date and time of the check:** [dd/mm/yyyy hh:mm]

## What was recomputed

**By Pair C: one cost line of Pair A, "gpt-oss-120b alone".** Price line: `td3/day-prices.csv`, line 2 (Groq Developer, 0.33 USD input and 0.71 USD output per million tokens, dated 2026-12-02). Trace lines: `td3/data/traces-td1.csv`, model `openai/gpt-oss-120b`, questions C01 to C20 (20 lines).

```
python3 -I - <<'EOF'
import csv
from decimal import Decimal as D
rows = [r for r in csv.DictReader(open('td3/data/traces-td1.csv', newline='', encoding='utf-8'))
        if r['model_requested'] == 'openai/gpt-oss-120b']
tin = sum(int(r['tokens_prompt']) for r in rows)
tout = sum(int(r['tokens_completion']) for r in rows)
print(len(rows), tin, tout, (tin * D('0.33') + tout * D('0.71')) / 10**6)
EOF
```

Expected output: `20 12814 4576 0.00747758` (20 calls, 12814 input tokens, 4576 output tokens; `tokens_reasoning` is not added). The table states `api_equivalent_usd_ex_tax` = 0.00747758 and 0.000373879 per question (÷ 20). Result of your run: [match / mismatch].

**By Pair B (extra, in the repository).** Pair B recomputed the six lines independently with `td3/pair_b_outcomes.py` (`td3/pair_b_audit.csv`, `td3/pair_b_audit.log`): 12 numeric and coverage fields per line match Pair A, including actual spend, and the available per-call prices also match.

## What was found

- **F1 (found by Pair B, written in `decision.md` section 5).** The free text of the `limitations` column counted the calls without a price twice in the denominator of "x of y calls that returned an answer cannot be costed": 20 of 40 instead of 20 of 20 (day model), 20 of 79 instead of 20 of 59 (TD 2 quorum), 20 of 80 instead of 20 of 60 (quorum of the day), 10 of 30 instead of 10 of 20 (routing). The numeric columns and the computed prices were correct.
- **Found by Pair C:** [findings, or "none"].

## What was fixed

- **F1:** fixed by Pair A in `td3/build_configuration_table.py` (the denominator is now the calls that returned an answer) and the table was regenerated. Only the `limitations` column of those four lines changed; every numeric column and `per-call-costs.csv` are identical to the previous version.
- Pair C findings: [fixed in commit … / nothing to fix].
