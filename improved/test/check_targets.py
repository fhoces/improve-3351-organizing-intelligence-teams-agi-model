"""Compare our results with the numbers printed in the paper. Printed targets live here only.

usage: python3 test/check_targets.py <results.tsv> <checks.txt> <inputs folder> <code folder>
Exit code 1 when the main number or any formula test fails."""
import csv
import os
import subprocess
import sys

# name, printed value, printed decimals (None: count or exact), place in the paper, main?
TARGETS = [
    ("specialist_wage", 2.90072, 5, "Table 4, minimal AGI; 2.90 in Section 2.3", True),
    ("coordinator_wage", 1.29801, 5, "Table 4, minimal AGI; 1.30 in Section 2.3", False),
    ("specialists_employed", 12, None, "Table 4", False),
    ("coordinators_employed", 2, None, "Table 4", False),
    ("employed_total", 14, None, "Section 2.3: all fourteen humans remain employed", False),
    ("ai_firm_size", 7.00654, 5, "Appendix E.4", False),
    ("ai_output_per_copy", 4.94775, 5, "Appendix E.4", False),
    ("deep_price_unit_cost", 0.202112, 6, "Appendix E.4", False),
    ("human_firm_specialists", 5.13592, 5, "Appendix E.4", False),
    ("specialists_in_ai_firms", 6.86408, 5, "Appendix E.4", False),
    ("niche_ai_activity", 1.88246, 5, "Appendix E.4", False),
    ("niche_output", 65.259, 3, "Table 4", False),
    ("niche_internal_price", 0.202112, 6, "Table 4", False),
    ("niche_demand_price", 0.202112, 6, "Table 4", False),
    ("minimal_agi_theta", 59 / 35, 12, "Appendix E.1 (59/35)", False),
    ("minimal_agi_ai_coordination", 547 / 700, 12, "Appendix E.1 (547/700)", False),
    ("baseline_specialist_wage", 4.15, 2, "Section 2.2 and Figure 2", False),
    ("baseline_coordinator_wage", 2.41, 2, "Section 2.2 and Figure 2", False),
    ("baseline_firm_size", 7.00654, 5, "Appendix E.3", False),
    ("baseline_mp_specialist_size7", 13.828, 3, "Appendix E.3", False),
    ("baseline_mp_coordinator_size7", 8.034, 3, "Appendix E.3", False),
    ("between_firm_threshold", 0.85210100, 8, "Appendix E.5 (runner-up, Figure 8b)", False),
]


def judge(x, t, d):
    if d is None:
        ok = abs(x - t) <= 1e-6
        return ok, "count within 1e-6"
    band = abs(x / t - 1) <= 0.04 and (x > 0) == (t > 0)
    rnd = abs(x - t) <= 0.5 * 10 ** (-d) + 1e-12
    return band and rnd, f"band {'ok' if band else 'MISS'}, rounds to printed {d} decimals {'ok' if rnd else 'MISS'}"


def main():
    res_path, chk_path = sys.argv[1], sys.argv[2]
    with open(res_path) as fh:
        res = {r["name"]: float(r["value"]) for r in csv.DictReader(fh, delimiter="\t")}
    lines, main_ok, all_ok = [], True, True
    frozen_ok, bounded_ok = True, True
    bounded_gate_ok = False
    for pre, label in [("", "FROZEN READING"), ("bounded_", "READING ADDED AFTER THE FIRST RUN: staffing bound of Appendix E.1")]:
        lines.append(f"== {label} ==")
        ok_here = True
        for name, t, d, where, is_main in TARGETS:
            if pre + name not in res:
                continue
            x = res[pre + name]
            ok, how = judge(x, t, d)
            ok_here &= ok
            if is_main and pre == "":
                main_ok = ok
            lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}{name}\tours {x:.10g}\tprinted {t:.10g}\t{how}\t{where}{'  [MAIN]' if is_main and pre == '' else ''}")
        for name in ["entry_gain_per_input", "baseline_entry_gain_per_input"]:
            ok = res[pre + name] < 1e-6
            ok_here &= ok
            lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}{name}\tours {res[pre + name]:.3g}\tbelow 1e-6\tentry check (paper: below 1e-10)")
        ok = abs(res[pre + "writer_wage"] - res[pre + "specialist_wage"]) < 1e-6
        ok_here &= ok
        lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}writer wage equals coder wage\t{res[pre + 'writer_wage']:.10g}\t{res[pre + 'specialist_wage']:.10g}\tsymmetry")
        for k in ["coder", "writer"]:
            a, b = res[f"{pre}{k}_wage_in_human_firm"], res[f"{pre}{k}_wage_elsewhere"]
            if a == a and b == b:
                ok = abs(a - b) < 1e-6
                ok_here &= ok
                lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}{k} wage equal in human firm and in AI firms\t{a:.10g}\t{b:.10g}\tno gain from moving")
        # added by the second check: the human firm breaks even, and (bounded reading) fits within supplies
        x = res[pre + "human_firm_profit_per_input"]
        ok = abs(x) < 1e-6
        ok_here &= ok
        lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}human firm breaks even at the computed wages\tours {x:.3g}\tbelow 1e-6 in size\tzero profit (E.2)")
        x = res[pre + "human_firm_largest_share_of_supply"]
        ok = x <= 1 + 1e-6
        ok_here &= ok
        lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}human firm fits within supplies\tours {x:.6f}\tat most 1\tstaffing bound (E.1)"
                     + ("" if pre else "; the frozen reading has no bound, so this is listed, not required"))
        if pre == "bounded_":
            # the reading on which the reported coordinator match rests: its wages and its two firm checks decide the exit code
            gate = [l_ for l_ in lines if "\t" in l_ and l_.split("\t")[1] in ("bounded_specialist_wage", "bounded_coordinator_wage",
                                                               "bounded_human firm breaks even at the computed wages",
                                                               "bounded_human firm fits within supplies")]
            bounded_gate_ok = len(gate) == 4 and all(l_.startswith("PASS") for l_ in gate)
        b0, b1 = res[pre + "baseline_specialist_wage"], res[pre + "specialist_wage"]
        c0, c1 = res[pre + "baseline_coordinator_wage"], res[pre + "coordinator_wage"]
        ok = b0 > b1 and c0 > c1
        ok_here &= ok
        lines.append(f"{'PASS' if ok else 'FAIL'}\t{pre}wages fall with minimal AGI\tspecialists {b0:.5f} to {b1:.5f}\tcoordinators {c0:.5f} to {c1:.5f}\tdirection")
        if pre == "":
            frozen_ok = ok_here
        else:
            bounded_ok = ok_here
    all_ok = frozen_ok and bounded_ok
    # formula tests
    ft = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_formulas.py"),
                         sys.argv[3], sys.argv[4]],
                        capture_output=True, text=True)
    for ln in ft.stdout.strip().splitlines():
        lines.append(ln)
    all_ok &= ft.returncode == 0
    formula_ok = ft.returncode == 0
    lines.append(f"MAIN NUMBER (frozen reading): {'MATCH' if main_ok else 'MISS'}; frozen reading checks: {'PASS' if frozen_ok else 'SOME FAIL'}; "
                 f"bounded reading checks: {'PASS' if bounded_ok else 'SOME FAIL'}; bounded reading wages and firm checks: "
                 f"{'PASS' if bounded_gate_ok else 'FAIL'}; formula tests: {'PASS' if ft.returncode == 0 else 'FAIL'}")
    with open(chk_path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    # exit code: 1 when the main number misses, a formula test fails, or (added by the second check) the bounded reading's
    # wages or its two firm checks fail; other side misses are listed above
    sys.exit(0 if (main_ok and formula_ok and bounded_gate_ok) else 1)


if __name__ == "__main__":
    main()
