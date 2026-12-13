#!/usr/bin/env python3
"""TD 3, step 5: table of the modified case of the day (withdrawal of openai/gpt-oss-120b).

Standard library only. It reuses the rules and the functions of build_configuration_table.py (step 1) and
changes only the input: the trace lines of the withdrawn model are replaced by refused calls, as written in
modified-case-en.md.

Rules of modified-case-en.md applied here
  - every question sent to the withdrawn model becomes ONE refused call: HTTP 404, no value, no token counter,
    cost 0. It stays in `attempts` and in `access_failures`, it is not in `known_usage_attempts`;
  - the withdrawn model alone gives no answer on any question;
  - a quorum keeps n = 3 and k = 2; the withdrawn member stays in n and does not vote;
  - the routing rule keeps its text (see the note written in the `limitations` column of line 6);
  - a line that never calls the withdrawn model does not change.

The refused calls are SYNTHETIC: they are derived from the traces, no network call is made, so they have no
measured latency. `elapsed_seconds` is therefore N/A on every line that contains one.

Usage, from the repository root:
  python3 td3/build_modified_case_table.py \
      --traces td3/data/traces-td1.csv td3/traces-day-model.csv \
      --reference td3/data/reference-td1.csv \
      --prices td3/data/prices-td1.csv td3/day-prices.csv \
      --configs td3/data/configurations.json \
      --out td3/modified-case-table.csv --calls-out td3/modified-case-per-call-costs.csv
"""
import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_configuration_table as base  # noqa: E402  (step 1 code, unchanged)

WITHDRAWN = "openai/gpt-oss-120b"
SYNTHETIC_FILE = "synthetic HTTP 404 (derived from traces-td1.csv)"
NA = base.NA


def withdraw(rows, model, cases):
    """Replace the trace lines of `model` by one refused call per question."""
    out, done = [], set()
    for r in rows:
        if r["model"] != model:
            out.append(r)
            continue
        if r["case_id"] in done or r["case_id"] not in cases:
            continue
        done.add(r["case_id"])
        out.append({
            "cell_id": r["cell_id"] + "#withdrawn-404", "model": model, "case_id": r["case_id"],
            "value": None, "verdict": "refused_http_404", "http_status": 404, "latency_ms": None,
            "tokens_prompt": None, "tokens_completion": None, "tokens_reasoning": None,
            "cost_native": None, "attempts": 1, "nature": "synthetic", "file": SYNTHETIC_FILE,
        })
    return out, len(done)


def calls_withdrawn_model(cfg, model):
    if cfg["kind"] == "routing":
        return any(f["first"] == model for f in cfg["families"].values())
    return model in (cfg.get("panel") or [])


def modified_note(cfg, model):
    """Text added to the `limitations` column; replaces the note of the first table."""
    if not calls_withdrawn_model(cfg, model):
        return f"MODIFIED CASE: line unchanged, it never calls {model}"
    common = (f"MODIFIED CASE: {model} is withdrawn: every call to it is refused before any answer "
              "(HTTP 404, no value, no token counter, cost 0); these refused calls are SYNTHETIC (derived from the "
              "traces, no network call), one per question sent to the model, with no measured latency")
    if cfg["kind"] == "single":
        return common + "; the withdrawn model alone gives no answer on any question"
    if cfg["kind"] == "quorum":
        return (common + "; n = 3 and k = 2 unchanged, the withdrawn member stays in n and does not vote, "
                "a question has an answer only when the two other members return the same value")
    fams = [name for name, f in cfg["families"].items() if f["first"] == model]
    qs = sum(len(cfg["families"][n]["cases"]) for n in fams)
    return (common + f"; routing rule unchanged: its first model for {', '.join(fams)} ({qs} questions) is the withdrawn model. "
            "Per reports/td2.md (Step 3, Pair C) only gpt-oss-120b got every question of this family right in TD 1 and a "
            "model that is not correct on all cells of a family is not used as a downgrade; no other route serves this exact "
            "model; so no next model is called and these questions have no answer today (counted as abstentions). The other "
            "first calls are unchanged. The checks of the rule are not LLM calls and add no call; the rule was built from these "
            "same 20 TD 1 traces (in-sample)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", nargs="+", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--prices", nargs="+", required=True)
    ap.add_argument("--configs", required=True)
    ap.add_argument("--withdraw", default=WITHDRAWN)
    ap.add_argument("--plan-evidence", help="optional CSV: model_requested,plan,checked_date,source")
    ap.add_argument("--out", default="modified-case-table.csv")
    ap.add_argument("--calls-out", default="modified-case-per-call-costs.csv")
    a = ap.parse_args()

    rows = base.read_traces(a.traces)
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in base.read_csv(a.reference)}
    prices = base.read_prices(a.prices)
    plan_evidence = {}
    if a.plan_evidence:
        for r in base.read_csv(a.plan_evidence):
            plan_evidence[r["model_requested"]] = f'{r["plan"]}, checked {r["checked_date"]}, {r["source"]}'
    configs = json.loads(Path(a.configs).read_text(encoding="utf-8"))

    rows, n_refused = withdraw(rows, a.withdraw, set(reference))
    print(f"{a.withdraw}: {n_refused} trace lines replaced by {n_refused} synthetic refused calls (HTTP 404)", file=sys.stderr)

    table, evidence = [], []
    for cfg in configs:
        cfg = dict(cfg)
        cfg["note"] = modified_note(cfg, a.withdraw)
        row, calls = base.build_row(cfg, rows, reference, prices, plan_evidence)
        if "synthetic" in row["nature"]:
            measured = row["elapsed_seconds"]
            row["elapsed_seconds"] = NA
            if row["nature"] == "synthetic":
                tail = "no real call, so no measured latency"
            else:
                tail = f"the measured latencies of the real calls add up to {measured} s"
            row["limitations"] += f"; elapsed_seconds N/A: the refused calls are synthetic and have no latency ({tail})"
        table.append(row)
        evidence.extend(calls)

    import csv
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=base.COLUMNS)
        w.writeheader()
        w.writerows(table)

    seen = set()
    with open(a.calls_out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cell_id", "attempt", "model", "case_id", "nature", "http_status", "state",
                    "tokens_prompt", "tokens_completion", "tokens_reasoning_info_only",
                    "input_usd_per_m", "output_usd_per_m", "price_date",
                    "api_equivalent_usd_ex_tax", "cost_native", "trace_file"])
        for r, state, cost in evidence:
            key = (r["cell_id"], r["attempts"], r["file"])
            if key in seen:
                continue
            seen.add(key)
            pr = prices.get(r["model"]) or {}
            nz = lambda v: NA if v is None else v
            w.writerow([r["cell_id"], r["attempts"], r["model"], r["case_id"], r["nature"],
                        nz(r["http_status"]), state, nz(r["tokens_prompt"]), nz(r["tokens_completion"]),
                        nz(r["tokens_reasoning"]), base.fmt(pr.get("in")), base.fmt(pr.get("out")),
                        pr.get("date", NA), base.fmt(cost), base.fmt(r["cost_native"]), r["file"]])

    show = ["configuration", "nature", "correct", "incorrect", "abstentions", "access_failures", "attempts",
            "known_usage_attempts", "costed_attempts", "coverage", "api_equivalent_usd_ex_tax",
            "api_equivalent_per_question_usd_ex_tax", "actual_spend_usd_ex_tax"]
    print(" | ".join(show))
    for r in table:
        print(" | ".join(str(r[c]) for c in show))


if __name__ == "__main__":
    main()
