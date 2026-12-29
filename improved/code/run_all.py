"""Run the whole calculation: python3 code/run_all.py <inputs folder> [<out folder>]

Writes <out>/results.tsv and <out>/choices.tsv, then runs the checks in test/ (which write <out>/checks.txt)."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M  # noqa: E402


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    inp = sys.argv[1]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(root, "out")
    os.makedirs(out, exist_ok=True)
    prof, par = M.read_inputs(inp)
    rows = []

    prefix = [""]

    def put(name, value, note=""):
        rows.append((prefix[0] + name, value, note))

    for pre, sb in [("", False), ("bounded_", True)]:
        # pre "": the frozen reading; "bounded_": the staffing bound of Appendix E.1, a reading added after the first run
        prefix[0] = pre
        # Human-only benchmark (Section 2.2, E.3)
        eco0 = M.Economy(prof, par, None)
        p0 = par["human_only_price"]
        sol0 = M.solve_humans(eco0, p0, use_ai=False, staffing_bound=sb)
        w0 = M.wages(eco0, p0, sol0, staffing_bound=sb)
        put("baseline_firm_size", sol0["per_firm"].sum(), "human-only recipe, fractional activity")
        put("baseline_activity", sol0["activity"])
        put("baseline_specialist_wage", w0["coder"]["wage"])
        put("baseline_writer_wage", w0["writer"]["wage"])
        put("baseline_coordinator_wage", w0["coordinator"]["wage"])
        put("baseline_employed_total", sum(w0[k]["employed"] for k in w0))
        W0 = [w0["coder"]["wage"], w0["writer"]["wage"], w0["coordinator"]["wage"], 0.0]
        put("baseline_entry_gain_per_input", M.entry_check(eco0, p0, W0, use_ai=False, staffing_bound=sb))
        # E.3: marginal products at size exactly seven, three coders, three writers, one coordinator
        n7 = np.array([3.0, 3.0, 1.0, 0.0])
        put("baseline_mp_specialist_size7", eco0.marginal_product(n7, eco0.Y[0]))
        put("baseline_mp_coordinator_size7", eco0.marginal_product(n7, eco0.Y[2]))

        # Minimal AGI (Section 2.3, E.1, E.4)
        theta, zM = M.population_means(prof, par)
        put("minimal_agi_theta", theta, "mean standalone competence of the 14 people")
        put("minimal_agi_ai_coordination", zM, "mean coordination of the 14 people")
        eco = M.Economy(prof, par, (theta, theta, zM))
        mAI, apc, p = eco.best_ai_firm()
        put("ai_firm_size", mAI)
        put("ai_output_per_copy", apc)
        put("deep_price_unit_cost", p)
        sol = M.solve_humans(eco, p, use_ai=True, staffing_bound=sb)
        w = M.wages(eco, p, sol, staffing_bound=sb)
        t = sol["totals"]
        put("human_firm_activity", sol["activity"])
        put("human_firm_size_per_unit_activity", sol["per_firm"].sum())
        put("human_firm_specialists", t[0] + t[1], "total over activity")
        put("human_firm_coordinators", t[2], "total over activity")
        put("human_firm_ai_copies", t[3], "total over activity")
        put("specialists_in_ai_firms", eco.supply[0] + eco.supply[1] - t[0] - t[1])
        put("specialist_wage", w["coder"]["wage"], "MAIN")
        put("writer_wage", w["writer"]["wage"])
        for k in ["coder", "writer", "coordinator"]:
            put(f"{k}_wage_in_human_firm", w[k]["wage_in_firm"] if w[k]["wage_in_firm"] is not None else float("nan"))
            put(f"{k}_wage_elsewhere", w[k]["wage_elsewhere"] if w[k]["wage_elsewhere"] is not None else float("nan"))
        put("coordinator_wage", w["coordinator"]["wage"])
        put("specialists_employed", w["coder"]["employed"] + w["writer"]["employed"])
        put("coordinators_employed", w["coordinator"]["employed"])
        put("employed_total", sum(w[k]["employed"] for k in w))
        W = [w["coder"]["wage"], w["writer"]["wage"], w["coordinator"]["wage"], par["compute_cost_r"]]
        nf = sol["per_firm"]
        put("human_firm_profit_per_input", (p * eco.output(nf) - float(np.dot(W, nf))) / nf.sum(),
            "zero profit of the human firm at the computed wages (added by the second check)")
        put("human_firm_largest_share_of_supply", float(max(nf[:3] / eco.supply)),
            "per-firm count over supply, largest of the three kinds; above one breaks E.1 (added by the second check)")
        put("entry_gain_per_input", M.entry_check(eco, p, W, use_ai=True, staffing_bound=sb))
        # Niche market (E.4)
        Qniche = par["demand_scale"] * par["niche_N"] * (1 - p / par["demand_intercept"])
        Fai = eco.output([0, 0, 0, mAI])
        if Qniche < Fai:
            raise SystemExit("STOP: a best-size AI firm does not fit in the niche; this case is not built")
        put("niche_output", Qniche)
        put("niche_internal_price", p)
        put("niche_demand_price", par["demand_intercept"] * (1 - Qniche / (par["demand_scale"] * par["niche_N"])))
        put("niche_ai_activity", Qniche / Fai)

    prefix[0] = ""

    # Runner-up: between-firm displacement threshold (E.5)
    put("between_firm_threshold", M.between_firm_threshold(prof, par))

    with open(os.path.join(out, "results.tsv"), "w") as fh:
        fh.write("name\tvalue\tnote\n")
        for n_, v, note in rows:
            fh.write(f"{n_}\t{v!r}\t{note}\n")
    with open(os.path.join(out, "choices.tsv"), "w") as fh:
        fh.write(CHOICES)
    print(f"wrote {out}/results.tsv ({len(rows)} rows)")
    test = os.path.join(root, "test", "check_targets.py")
    if os.path.exists(test):
        rc = subprocess.call([sys.executable, test, os.path.join(out, "results.tsv"), os.path.join(out, "checks.txt"),
                              os.path.abspath(inp), os.path.dirname(os.path.abspath(__file__))])
        sys.exit(rc)


CHOICES = """choice\toption taken\tplace in the paper
deep-market price with AI\tunit cost of the best pure-AI firm, found by numerical maximization of output per copy\tAppendix E.2 (p = r / [theta G(y*)])
human allocation\tone finite recipe with fractional activity, plus infinitesimal shares in pure-AI firms or the outside option\tAppendix E.2 (activity weights; minimize cost, maximize surplus), E.4
solver\tSLSQP, ftol 1e-15, 40 starts, seed 3351; best size by bounded scalar search, xatol 1e-12\tnot printed
wages\tprice times full marginal product where the type works\tAppendix E.2 (w = p D_yF)
entry check\tprofit per input over all firms of the four kinds, 200 starts, pass below 1e-6\tAppendix E.2 and E.6 (the paper reports below 1e-10)
niche market\tpriced at the AI unit cost when a best-size AI firm fits\tAppendix E.4
human-only benchmark\tprice 0.3, same solver without AI; marginal products also at size exactly seven\tAppendix E.2, E.3
population means\tweighted by the supplies of Table 1 over the 14 people\tAppendix E.1
between-firm threshold\troot of 4 G(y) = 5 G(0.75), brentq, xtol 1e-14\tAppendix E.5
staffing bound (reading added after the first run)\tsecond set of results, prefix bounded_: a complete firm holds at most the supply of each human kind, and a kind at its bound is paid the firm's zero-profit residual; the frozen reading had no bound\tAppendix E.1 (size at most 12/ss and 2/sc) and E.2 (boundary condition)
"""

if __name__ == "__main__":
    main()
