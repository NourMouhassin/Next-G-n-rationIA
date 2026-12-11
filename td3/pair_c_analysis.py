#!/usr/bin/env python3
"""Pair C - tipping point, Wilson interval and stress test. Standard library only.

Inputs
  - Pair A's configuration table (configuration-table.csv): wrong answers, abstentions and
    API-equivalent cost per question of each configuration.
  - The cost of an error E and of an abstention A, which are scenario assumptions written by
    Pair B in decision.md, section 2 (E = 100 USD, A = 5 USD).

Formulas (written before any figure, see analysis.md)
  total/question = api/question + (wrong / 20) * E + (abstentions / 20) * A
  tipping point  : the value of E where two configurations have the same total/question
  Wilson 95 %    : centre = (p + z^2/2n) / (1 + z^2/n)
                   half   = z * sqrt(p(1-p)/n + z^2/4n^2) / (1 + z^2/n)

Run from the repository root:  python3 td3/pair_c_analysis.py
or give the table explicitly:  python3 pair_c_analysis.py --table path/to/configuration-table.csv
Writes pair_c_figures.csv next to this script (or at --out) and prints every figure.
"""
import argparse
import csv
import sys
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
N = 20                      # questions in the batch
Z = Decimal("1.96")         # 95 % interval
CFG_A = "gpt-oss-20b alone"
CFG_B = "gpt-oss-120b alone"
NA = "N/A"


def fmt(d, places):
    """Fixed number of decimals, no exponent."""
    return f"{d:.{places}f}"


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["configuration"]: r for r in csv.DictReader(f)}


def read_config(rows, name):
    r = rows[name]
    api = r["api_equivalent_per_question_usd_ex_tax"]
    if api == NA:
        sys.exit(f"{name}: API cost per question is N/A, no tipping point can be computed")
    return {
        "name": name,
        "correct": int(r["correct"]),
        "wrong": int(r["incorrect"]),
        "abstain": int(r["abstentions"]),
        "api": Decimal(api),
    }


def total_per_question(c, e, a):
    return c["api"] + Decimal(c["wrong"]) / N * e + Decimal(c["abstain"]) / N * a


def wilson(x, n=N, z=Z):
    p = Decimal(x) / Decimal(n)
    z2 = z * z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = z * (p * (1 - p) / n + z2 / (4 * n * n)).sqrt() / denom
    return max(centre - half, Decimal(0)), centre + half


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=str(here / "configuration-table.csv"))
    ap.add_argument("--error-cost", default="100", help="E, USD per error (Pair B, decision.md section 2)")
    ap.add_argument("--abstention-cost", default="5", help="A, USD per abstention (Pair B, decision.md section 2)")
    ap.add_argument("--out", default=str(here / "pair_c_figures.csv"))
    args = ap.parse_args()

    E, A = Decimal(args.error_cost), Decimal(args.abstention_cost)
    rows = load_rows(args.table)
    small, big = read_config(rows, CFG_A), read_config(rows, CFG_B)   # 20B, 120B
    out = []

    def add(fid, desc, value, unit, formula):
        out.append({"figure_id": fid, "description": desc, "value": value, "unit": unit, "formula": formula})

    # --- inputs read from Pair A's table -------------------------------------------------
    for tag, c in (("20B", small), ("120B", big)):
        add(f"IN_API_{tag}", f"API-equivalent cost per question, {c['name']}", fmt(c["api"], 9), "USD", "configuration-table.csv")
        add(f"IN_WRONG_{tag}", f"Wrong answers, {c['name']}", f"{c['wrong']} of {N}", "count", "configuration-table.csv")
        add(f"IN_ABST_{tag}", f"Abstentions, {c['name']}", f"{c['abstain']} of {N}", "count", "configuration-table.csv")
    add("IN_E", "Cost of an error E (assumption, Pair B)", fmt(E, 2), "USD", "decision.md section 2")
    add("IN_A", "Cost of an abstention A (assumption, Pair B)", fmt(A, 2), "USD", "decision.md section 2")

    # --- totals at the use-case values ----------------------------------------------------
    t_small, t_big = total_per_question(small, E, A), total_per_question(big, E, A)
    add("TOT_20B", "Total cost per question, 20B, at E and A", fmt(t_small, 9), "USD", "api + wrong/20*E + abst/20*A")
    add("TOT_120B", "Total cost per question, 120B, at E and A", fmt(t_big, 9), "USD", "api + wrong/20*E + abst/20*A")

    # --- tipping point on E ---------------------------------------------------------------
    if small["wrong"] == big["wrong"]:
        sys.exit("same number of wrong answers: E cannot change the decision, choose another moving number")
    if small["abstain"] != big["abstain"]:
        sys.exit("abstentions differ: this script assumes none, extend the equation with A before using it")
    dw = Decimal(small["wrong"] - big["wrong"]) / N                  # (wrong_20B - wrong_120B) / 20
    e_star = (big["api"] - small["api"]) / dw                         # api20 + w20/20 E = api120 + w120/20 E
    add("TIP_E_STAR", "Tipping point: cost of an error E* where 20B and 120B cost the same per question",
        fmt(e_star, 8), "USD per error", "(api_120B - api_20B) / ((wrong_20B - wrong_120B)/20)")
    add("TIP_RATIO", "Use-case E divided by E*", fmt(E / e_star, 1), "times", "E / E*")
    side = "120B cheaper" if E > e_star else "20B cheaper"
    add("TIP_SIDE", "Cheaper configuration at the use-case E", side, "text", "compare E with E*")
    # check: both totals at E*, and difference sign just below / above
    t20_at, t120_at = total_per_question(small, e_star, A), total_per_question(big, e_star, A)
    add("TIP_CHECK", "Difference of the two totals at E* (must be 0)", fmt(t20_at - t120_at, 12), "USD", "total_20B(E*) - total_120B(E*)")

    # --- second reading: tipping point on the wrong-answer frequency of 120B ----------------
    q_star = (t_small - big["api"] - Decimal(big["abstain"]) / N * A) / E
    add("TIP_Q_STAR", "Wrong-answer frequency of 120B where it costs the same as 20B (E and A fixed)",
        fmt(q_star, 10), "proportion", "(total_20B - api_120B - abst_120B/20*A) / E")
    add("TIP_Q_STAR_OF20", "Same, written as wrong answers out of 20", fmt(q_star * N, 5) + " of 20", "count", "q* x 20")

    # --- third reading: price of the 120B calls --------------------------------------------
    err_big = Decimal(big["wrong"]) / N * E
    k_star = (t_small - err_big) / big["api"]
    add("TIP_K_STAR", "Multiplier of the 120B call price where 120B costs the same as 20B (E, A, counts fixed)",
        fmt(k_star, 1), "times", "(total_20B - wrong_120B/20*E) / api_120B")

    # --- Wilson 95 % interval --------------------------------------------------------------
    # validation against the four intervals of the assignment table (0, 1, 2, 3 wrong out of 20)
    expected = {0: ("0.0", "16.1"), 1: ("0.9", "23.6"), 2: ("2.8", "30.1"), 3: ("5.2", "36.0")}
    for x, (lo_ref, hi_ref) in expected.items():
        lo, hi = wilson(x)
        got = (fmt(lo * 100, 1), fmt(hi * 100, 1))
        assert got == (lo_ref, hi_ref), f"Wilson check failed for {x} of {N}: {got} vs {(lo_ref, hi_ref)}"
        add(f"WIL_{x}_OF_20", f"Wilson 95 % interval for {x} wrong out of {N}",
            f"{fmt(lo * 100, 1)}% to {fmt(hi * 100, 1)}%", "percent", f"z=1.96, n=20; exact {fmt(lo, 6)} to {fmt(hi, 6)}")

    lo_b, hi_b = wilson(big["wrong"])
    lo_s, hi_s = wilson(small["wrong"])

    # --- stress test: cost of errors per question at the interval bounds ---------------------
    def err_part(rate):
        return rate * E

    add("STR_120B_ERR_OBS", "120B error component per question, observed", fmt(Decimal(big["wrong"]) / N * E, 4), "USD", "wrong/20 * E")
    add("STR_120B_ERR_UP", "120B error component per question at the upper bound", fmt(err_part(hi_b), 4), "USD", "upper * E")
    add("STR_120B_TOT_UP", "120B total per question at the upper bound", fmt(big["api"] + err_part(hi_b), 4), "USD", "api + upper * E")
    add("STR_20B_ERR_UP", "20B error component per question at its upper bound", fmt(err_part(hi_s), 4), "USD", "upper * E")
    add("STR_20B_TOT_UP", "20B total per question at its upper bound", fmt(small["api"] + err_part(hi_s), 4), "USD", "api + upper * E")
    add("STR_120B_ERR_LOW", "120B error component per question at the lower bound", fmt(err_part(lo_b), 4), "USD", "lower * E")
    add("STR_20B_ERR_LOW", "20B error component per question at its lower bound", fmt(err_part(lo_s), 4), "USD", "lower * E")
    adverse_120_up_vs_20_obs = (big["api"] + err_part(hi_b)) > t_small
    add("STR_ADVERSE", "120B at upper bound vs 20B observed: which is cheaper",
        "20B cheaper" if adverse_120_up_vs_20_obs else "120B cheaper", "text", "total_120B(upper) vs total_20B(observed)")
    both_up = (big["api"] + err_part(hi_b)) < (small["api"] + err_part(hi_s))
    add("STR_BOTH_UP", "Both at their upper bounds: which is cheaper",
        "120B cheaper" if both_up else "20B cheaper", "text", "total_120B(upper) vs total_20B(upper)")
    add("STR_OVERLAP", "Overlap of the two 95 % intervals",
        f"{fmt(max(lo_b, lo_s) * 100, 1)}% to {fmt(min(hi_b, hi_s) * 100, 1)}%", "percent", "intersection of the two Wilson intervals")
    add("STR_ERR_VS_API", "120B error component at the upper bound divided by 120B API cost per question",
        fmt(err_part(hi_b) / big["api"], 0), "times", "(upper * E) / api_120B")

    # --- output ----------------------------------------------------------------------------
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["figure_id", "description", "value", "unit", "formula"])
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f"{r['figure_id']:<18} {r['value']:<22} {r['unit']:<14} {r['description']}")


if __name__ == "__main__":
    main()
