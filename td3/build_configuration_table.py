#!/usr/bin/env python3
"""TD 3, pair A: configuration table (cost per call, per configuration).

Standard library only. Rules (enonce-td3, methode-cout-en, modified-case-en):
  - missing data is written N/A, never 0;
  - API-equivalent cost of a call = (input_tokens * input_price + output_tokens * output_price) / 1,000,000,
    with a dated price of the EXACT same model (the prices of the day replace the kit prices);
  - attempts = every call made (retries, quorum members, failed calls);
  - a call refused before any answer (HTTP 429, 401, 404, network error) has no token counter,
    stays in attempts and access_failures, is NOT in known_usage_attempts and costs 0, HTTP status as proof;
  - the API-equivalent total is N/A as soon as one call that returned an answer cannot be costed;
    the known subtotal then stays in its own column, labelled, never projected;
  - coverage = costed_attempts / known_usage_attempts;
  - actual spend = cost_native when given; else 0 only with proof of the free plan (source and date); else N/A;
  - real spend and API-equivalent cost are never added together.

Usage (from td3/):
  python3 build_configuration_table.py \
      --traces data/traces-td1.csv data/day/traces-day-model.csv \
      --reference data/reference-td1.csv \
      --prices data/prices-td1.csv data/day/day-prices.csv \
      --configs data/configurations.json \
      --out configuration-table.csv --calls-out per-call-costs.csv

Later price files override earlier ones for the same model. Two price layouts are read:
kit layout (model_requested,route,input_usd_per_m,...) and day layout (model_id,paid_route,input_usd_per_million,...).
"""
import argparse
import csv
import json
import sys
from collections import Counter
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
NA = "N/A"
MILLION = Decimal(1_000_000)

# Columns of configuration-comparison-en.csv, then the columns named in the assignment (step 1).
COLUMNS = [
    "configuration", "panel", "threshold", "case_ids", "nature", "questions_submitted",
    "correct", "incorrect", "abstentions", "access_failures", "attempts", "elapsed_seconds",
    "actual_spend_usd_ex_tax", "api_equivalent_usd_ex_tax", "known_usage_attempts",
    "trace_file", "limitations",
    "costed_attempts", "coverage", "input_tokens", "output_tokens",
    "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax",
    "actual_spend_evidence", "price_date", "price_source", "missing_for_complete_total",
]


# ----------------------------------------------------------------------------- parsing helpers
def to_int(x):
    x = (x or "").strip()
    return int(float(x)) if x != "" else None


def to_dec(x):
    x = (x or "").strip()
    return Decimal(x) if x not in ("", "N/A") else None


def fmt(d):
    """Exact decimal text, no exponent, no trailing zeros; None -> N/A."""
    if d is None:
        return NA
    s = format(d.normalize(), "f")
    return "0" if s in ("-0", "") else s


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_traces(paths):
    rows = []
    for p in paths:
        p = Path(p)
        if p.suffix in (".jsonl", ".ndjson"):
            raw = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
            raw = [{k: ("" if v is None else str(v)) for k, v in r.items()} for r in raw]
        else:
            raw = read_csv(p)
        for r in raw:
            rows.append({
                "cell_id": r["cell_id"], "model": r["model_requested"], "case_id": r["case_id"],
                "value": to_int(r.get("value")), "verdict": r.get("verdict", ""),
                "http_status": to_int(r.get("http_status")),
                "latency_ms": to_dec(r.get("latency_ms")),
                "tokens_prompt": to_int(r.get("tokens_prompt")),
                "tokens_completion": to_int(r.get("tokens_completion")),
                "tokens_reasoning": to_int(r.get("tokens_reasoning")),
                "cost_native": to_dec(r.get("cost_native")),
                "attempts": to_int(r.get("attempts")) or 1,
                "nature": r.get("nature", ""), "file": p.name,
            })
    return rows


def read_prices(paths):
    prices = {}
    for p in paths:
        for r in read_csv(p):
            if "model_id" in r:      # layout of day-prices.csv
                key, route = r["model_id"], r["paid_route"]
                pin, pout = r["input_usd_per_million"], r["output_usd_per_million"]
                date, source = r["price_date"], r["price_source"]
            else:                    # layout of data/prices-td1.csv
                key, route = r["model_requested"], r["route"]
                pin, pout = r["input_usd_per_m"], r["output_usd_per_m"]
                date, source = r["price_date"], r["source"]
            prices[key] = {"in": to_dec(pin), "out": to_dec(pout), "date": date,
                           "source": source, "route": route, "file": Path(p).name}
    return prices


# ----------------------------------------------------------------------------- classification of a call
def is_refused(r):
    """Refused before any answer: HTTP status other than 200 (429, 401, 404, network error)."""
    return r["http_status"] != 200


def classify(r, price):
    """Return (state, API-equivalent USD or None)."""
    if is_refused(r):
        return "refused", Decimal(0)          # no tokens, costs 0, HTTP status is the proof
    if r["tokens_prompt"] is None or r["tokens_completion"] is None:
        return "no_counters", None
    if price is None or price["in"] is None or price["out"] is None:
        return "unpriced", None
    # Output tokens = tokens_completion only: reasoning tokens are already inside it (see README).
    cost = (Decimal(r["tokens_prompt"]) * price["in"] + Decimal(r["tokens_completion"]) * price["out"]) / MILLION
    return "costed", cost


def spend_of(r, plan_evidence):
    """Real spend of one call: (Decimal or None, evidence label)."""
    if r["cost_native"] is not None:
        return r["cost_native"], "cost_native given"
    if is_refused(r):
        return Decimal(0), f"HTTP {r['http_status'] if r['http_status'] is not None else 'none'}: refused, no consumption"
    if r["model"] in plan_evidence:
        return Decimal(0), "free-plan proof: " + plan_evidence[r["model"]]
    return None, "cost_native empty and no free-plan proof"


# ----------------------------------------------------------------------------- outcomes
def last_attempt(rows, model, case):
    cand = [r for r in rows if r["model"] == model and r["case_id"] == case]
    return max(cand, key=lambda r: r["attempts"]) if cand else None


def outcome_single(row, ref):
    # No value delivered (refused call, invalid SQL) = abstention, never a guess.
    if row is None or row["value"] is None:
        return "abstain"
    return "correct" if row["value"] == ref else "incorrect"


def outcome_quorum(rows, panel, k, case, ref):
    votes = Counter()
    for m in panel:
        r = last_attempt(rows, m, case)
        if r is not None and r["value"] is not None:   # only executed proposals vote
            votes[r["value"]] += 1
    if votes:
        value, n = votes.most_common(1)[0]
        if n >= k:
            return "correct" if value == ref else "incorrect"   # incorrect = wrong consensus
    return "abstain"


# ----------------------------------------------------------------------------- one configuration
def build_row(cfg, rows, reference, prices, plan_evidence):
    cases = sorted(reference)
    out = {c: NA for c in COLUMNS}
    out.update({
        "configuration": cfg["id"],
        "panel": " | ".join(cfg["panel"]) if cfg.get("panel") else NA,
        "threshold": cfg.get("threshold", "-"),
        "case_ids": f"{cases[0]}-{cases[-1]}",
        "questions_submitted": len(cases),
    })
    if cfg.get("pending"):
        out["limitations"] = "PENDING: " + cfg["pending"] + ". Nothing computed, no zero written."
        return out, []

    oc = Counter()
    if cfg["kind"] == "routing":
        # The rule sends each question to the first model of its family. A refused first call has no
        # fallback in this configuration: the question then has no answer (abstention).
        first = {c: fam["first"] for fam in cfg["families"].values() for c in fam["cases"]}
        assert set(first) == set(reference), "routing families must cover the 20 questions exactly once"
        assert sum(len(f["cases"]) for f in cfg["families"].values()) == len(first)
        panel = sorted(set(first.values()))
        mine = [r for r in rows if first.get(r["case_id"]) == r["model"]]
        out["panel"] = " ; ".join(f'{name}: {fam["first"]} ({len(fam["cases"])} q.)'
                                  for name, fam in cfg["families"].items())
        for c in cases:
            oc[outcome_single(last_attempt(rows, first[c], c), reference[c])] += 1
    else:
        panel = cfg["panel"]
        mine = [r for r in rows if r["model"] in panel and r["case_id"] in reference]
        for c in cases:
            if cfg["kind"] == "quorum":
                oc[outcome_quorum(rows, panel, cfg["threshold"], c, reference[c])] += 1
            else:
                oc[outcome_single(last_attempt(rows, panel[0], c), reference[c])] += 1
    if not mine:
        out["limitations"] = "PENDING: no trace line for panel " + ", ".join(panel)
        return out, []
    assert sum(oc.values()) == len(cases)

    # calls, API equivalent
    calls = []
    for r in mine:
        state, cost = classify(r, prices.get(r["model"]))
        calls.append((r, state, cost))
    attempts = len(calls)
    refused = sum(1 for _, s, _ in calls if s == "refused")
    known = [(r, c) for r, s, c in calls if s in ("costed", "unpriced")]
    costed = [(r, c) for r, s, c in calls if s == "costed"]
    unknown = [(r, s) for r, s, _ in calls if s in ("unpriced", "no_counters")]
    subtotal = sum((c for _, s, c in calls if c is not None), Decimal(0))
    complete = not unknown
    n = len(cases)

    missing = Counter()
    for r, s in unknown:
        missing[f'{r["model"]}: ' + ("no exact-model dated price" if s == "unpriced" else "HTTP 200 without token counters")] += 1

    # real spend
    spends = [(r, *spend_of(r, plan_evidence)) for r in mine]
    spend_complete = all(v is not None for _, v, _ in spends)
    spend_total = sum((v for _, v, _ in spends if v is not None), Decimal(0))
    ev = Counter()
    for r, v, label in spends:
        ev[f'{r["model"]}: {label}'] += 1

    # price date and source, one entry per model
    pdate, psrc = [], []
    for m in panel:
        pr = prices.get(m)
        if pr is None:
            pdate.append(f"{m}: N/A"); psrc.append(f"{m}: no price entry")
        elif pr["in"] is None:
            pdate.append(f'{m}: N/A (checked {pr["date"]})'); psrc.append(f'{m}: {pr["route"]} ({pr["source"]})')
        else:
            pdate.append(f'{m}: {pr["date"]}')
            psrc.append(f'{m}: {fmt(pr["in"])}/{fmt(pr["out"])} USD per M in/out, {pr["route"]}, {pr["source"]}')

    natures = sorted({r["nature"] for r in mine})
    limits = [
        "output tokens = tokens_completion only (reasoning already included, tokens_reasoning not added)",
        "elapsed_seconds = sum of per-call latency_ms/1000 over all attempts (sequential, not wall clock)",
        "abstention = no value delivered (refused call, invalid SQL or no consensus)",
        "plain text assumed: no context cache, no separately billed tool",
    ]
    if not complete:
        # `known` already holds the unpriced calls, so they must not be added again from `unknown`.
        # Calls that returned an answer = costed + unpriced (= known) + answered without token counters.
        no_counters = sum(1 for _, s in unknown if s == "no_counters")
        answered = len(known) + no_counters
        limits.insert(0, f"API-equivalent total N/A: {len(unknown)} of {answered} calls that returned an answer cannot be costed; known subtotal covers {len(costed)}/{len(known)} and is NOT the configuration cost")
    if cfg.get("note"):
        limits.append(cfg["note"])
    if "replay" in natures:
        limits.append("replay lines keep the counters of the run that produced them: not a consumption of the day")
    if not spend_complete:
        limits.append("actual spend N/A: some calls have no cost_native and no free-plan proof")

    out.update({
        "nature": " + ".join(natures),
        "correct": oc["correct"], "incorrect": oc["incorrect"], "abstentions": oc["abstain"],
        "access_failures": refused, "attempts": attempts,
        "elapsed_seconds": fmt(sum((r["latency_ms"] or Decimal(0)) for r in mine) / Decimal(1000)),
        "actual_spend_usd_ex_tax": fmt(spend_total) if spend_complete else NA,
        "api_equivalent_usd_ex_tax": fmt(subtotal) if complete else NA,
        "known_usage_attempts": len(known),
        "trace_file": " + ".join(sorted({r["file"] for r in mine})),
        "limitations": "; ".join(limits),
        "costed_attempts": len(costed),
        "coverage": f"{len(costed)}/{len(known)}",
        "input_tokens": sum(r["tokens_prompt"] for r, _ in known if r["tokens_prompt"] is not None) if known else NA,
        "output_tokens": sum(r["tokens_completion"] for r, _ in known if r["tokens_completion"] is not None) if known else NA,
        "known_subtotal_usd_ex_tax": fmt(subtotal) if (costed or refused) else NA,
        "api_equivalent_per_question_usd_ex_tax": fmt(subtotal / n) if complete else NA,
        "actual_spend_evidence": " ; ".join(f"{k} x{v}" for k, v in sorted(ev.items())),
        "price_date": " ; ".join(pdate),
        "price_source": " ; ".join(psrc),
        "missing_for_complete_total": "none" if complete else " ; ".join(f"{k} x{v}" for k, v in sorted(missing.items())),
    })
    return out, calls


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", nargs="+", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--prices", nargs="+", required=True)
    ap.add_argument("--configs", required=True)
    ap.add_argument("--plan-evidence", help="optional CSV: model_requested,plan,checked_date,source")
    ap.add_argument("--out", default="configuration-table.csv")
    ap.add_argument("--calls-out", default="per-call-costs.csv")
    a = ap.parse_args()

    rows = read_traces(a.traces)
    reference = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(a.reference)}
    prices = read_prices(a.prices)
    plan_evidence = {}
    if a.plan_evidence:
        for r in read_csv(a.plan_evidence):
            plan_evidence[r["model_requested"]] = f'{r["plan"]}, checked {r["checked_date"]}, {r["source"]}'
    configs = json.loads(Path(a.configs).read_text(encoding="utf-8"))

    # consistency check: recomputed verdict must match the trace verdict column
    bad = 0
    for r in rows:
        if r["case_id"] in reference and r["value"] is not None and r["verdict"] in ("correct", "incorrect"):
            ours = "correct" if r["value"] == reference[r["case_id"]] else "incorrect"
            bad += ours != r["verdict"]
    if bad:
        print(f"WARNING: {bad} trace verdicts disagree with value vs reference", file=sys.stderr)

    table, evidence = [], []
    for cfg in configs:
        row, calls = build_row(cfg, rows, reference, prices, plan_evidence)
        table.append(row)
        evidence.extend(calls)

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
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
                        nz(r["tokens_reasoning"]), fmt(pr.get("in")), fmt(pr.get("out")),
                        pr.get("date", NA), fmt(cost), fmt(r["cost_native"]), r["file"]])

    show = ["configuration", "nature", "correct", "incorrect", "abstentions", "access_failures", "attempts",
            "known_usage_attempts", "costed_attempts", "coverage", "api_equivalent_usd_ex_tax",
            "api_equivalent_per_question_usd_ex_tax", "actual_spend_usd_ex_tax"]
    print(" | ".join(show))
    for r in table:
        print(" | ".join(str(r[c]) for c in show))


if __name__ == "__main__":
    main()
