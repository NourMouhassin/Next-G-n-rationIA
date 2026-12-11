# TD3 — Step 3 cross-review — Pair B's work, reviewed by Pair A

**Status: DRAFT.** Fields in [brackets] are for the reviewers. Run each command yourself from the repository root, then write your result and your name. A line that nobody ran is not a recomputation.

**Reviewers (Pair A):** [first name last name], [first name last name]
**Reviewed:** `td3/decision.md` (cost per question and recommendation), `td3/slides-outline.md`, `td3/pair_b_summary.csv`
**Date and time of the check:** [dd/mm/yyyy hh:mm]

## What was recomputed

1. **One decision: the total cost per question of the recommended configuration (GPT-OSS 120B).** Inputs from Pair A's `td3/configuration-table.csv`: API cost per question 0.000373879 USD, 1 wrong answer of 20, 0 abstentions of 20; error cost E = 100 USD and abstention cost A = 5 USD from `decision.md` section 2.
   `python3 -c "from decimal import Decimal as D; print(D('0.000373879') + D(1)/20*100 + D(0)/20*5)"` gives **5.000373879**. `decision.md` states 5.000373879. Result of your run: [match / mismatch].
2. **The same decision for GPT-OSS 20B.** 0.000199405 + 2/20 × 100 = **10.000199405**; `decision.md` states 10.000199405. Result: [match / mismatch].
3. **The wrong consensus on C09 (slide 2).** `python3 -I -c "import csv; [print(r['model_requested'], r['value'], r['verdict']) for r in csv.DictReader(open('td3/data/traces-td1.csv', newline='', encoding='utf-8')) if r['case_id']=='C09']"` lists the five models. Expected: 487980 for gpt-oss-120b and gpt-oss-20b, 0 for qwen3.8-27b, north-mini-code and dots-3 (reference 487980). In the 2-of-3 panel the two models that return 0 form the majority. Result: [match / mismatch].
4. **Counts of the six lines against Pair A's table.** `td3/pair_b_summary.csv` against `td3/configuration-table.csv`, 6 lines × 12 columns (correct, incorrect, abstentions, attempts, access_failures, known_usage_attempts, costed_attempts, input_tokens, output_tokens, known subtotal, API equivalent, API per question):

   ```
   python3 -I - <<'EOF'
   import csv
   from decimal import Decimal
   a = {r['configuration']: r for r in csv.DictReader(open('td3/configuration-table.csv', newline='', encoding='utf-8'))}
   b = {r['configuration']: r for r in csv.DictReader(open('td3/pair_b_summary.csv', newline='', encoding='utf-8'))}
   cols = ['correct', 'incorrect', 'abstentions', 'attempts', 'access_failures', 'known_usage_attempts',
           'costed_attempts', 'input_tokens', 'output_tokens', 'known_subtotal_usd_ex_tax',
           'api_equivalent_usd_ex_tax', 'api_equivalent_per_question_usd_ex_tax']
   bad = 0
   for n in a:
       for c in cols:
           x, y = a[n][c], b[n][c]
           if x != y:
               try: ok = Decimal(x) == Decimal(y)
               except Exception: ok = False
               bad += not ok
   print('differences:', bad)
   EOF
   ```

   Expected: `differences: 0`. Result of your run: [0 differences / list].

## What was found

- **F1 (slide 1).** The outline of slide 1 shows counts per configuration. The assignment lists for slide 1 the models-by-questions table of TD 1 with the day model added, the cause of the failures and the dated price of each paid route. These three items are not in the outline. To check against the assignment: [confirmed / not confirmed].
- **F2 (slide 3).** The outline of slide 3 has the costs per question, the check and N/A for what is unknown. The tipping point, the 95 % interval and the list of what the work does not cover come from Pair C (`td3/analysis.md`, section 4) and are not yet in the outline.
- **F3 (routing check).** `decision.md` section 1 says that `td2/binome-C/policy.json` and `routing-rule-en.md` agree with Pair A's `td3/data/configurations.json`. Pair A could not open those two files when it built its table. Result of your check of the first model of each family: [confirmed / not confirmed].
- **Observation, not an error.** With E = 100 USD and A = 5 USD, the raw 120B (5.000373879 USD per question) costs about the same as sending all 20 questions to a human (20 abstentions of 20 × 5 USD = 5 USD per question). The advantage of the recommendation therefore rests on the deterministic check, whose cost and post-check error rate `decision.md` correctly leaves as N/A.

## What was fixed

- F1 and F2: to be added to the slides by Pair B, with the figures of Pair C. Status: [open / fixed in commit …].
- F3: [nothing to fix / fixed in commit …].
