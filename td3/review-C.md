# TD3 — Step 3 cross-review — Pair C's work, reviewed by Pair B

**Status: DRAFT.** Fields in [brackets] are for the reviewers. Run each command yourself from the repository root, then write your result and your name.

**Reviewers (Pair B):** [first name last name], [first name last name]
**Reviewed:** `td3/analysis.md` (tipping point, interval, limits), `td3/pair_c_analysis.py`, `td3/pair_c_figures.csv`
**Date and time of the check:** [dd/mm/yyyy hh:mm]

## What was recomputed

1. **The tipping point, by hand.** Two configurations: GPT-OSS 20B alone and GPT-OSS 120B alone. Moving number: the cost of an error E. Figures from `td3/configuration-table.csv`: API cost per question 0.000199405 (20B) and 0.000373879 (120B); wrong answers 2 of 20 and 1 of 20; no abstention in either.
   `0.000199405 + (2/20) E = 0.000373879 + (1/20) E` gives `0.05 E = 0.000174474`, so **E\* = 0.00348948 USD per error**. `analysis.md` states 0.00348948. Result of your calculation: [match / mismatch].
2. **Which side applies.** At E = 100 USD (`decision.md` section 2): 20B 10.000199405 USD per question, 120B 5.000373879 USD per question, so the 120B is cheaper above E\*. Result: [match / mismatch].
3. **The program.** `python3 td3/pair_c_analysis.py` prints `TIP_E_STAR 0.00348948`, `TIP_CHECK 0.000000000000` and the Wilson intervals. Result of your run: [match / mismatch].
4. **The 95 % interval for 1 wrong answer of 20.** Wilson with p = 0.05, n = 20, z = 1.96: expected 0.9 % to 23.6 %, the value of the assignment table. The program stops with an error if it does not reproduce the four intervals of that table (0, 1, 2 and 3 wrong of 20). Result of your calculation: [match / mismatch].
5. **The stress test.** Error cost per question at the upper bound: 0.236136 × 100 = 23.6136 USD (instead of 5.00 USD observed). Result: [match / mismatch].

## What was found

[Findings, or "none". Check in particular: the sentence on each side of the tipping point, the use of "x of 20", costs divided by 20, and at least three limits including the non-independence and the bench-only reference values.]

## What was fixed

[Fixes, with the commit, or "nothing to fix".]
