"""Formula tests that need no printed result: python3 test/test_formulas.py [<inputs folder>] [<code folder>]"""
import math
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
inp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "inputs")
code = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "code")
sys.path.insert(0, code)
import numpy as np  # noqa: E402
import model as M  # noqa: E402

prof, par = M.read_inputs(inp)
theta, zM = M.population_means(prof, par)
eco = M.Economy(prof, par, (theta, theta, zM))
ok_all = True


def report(name, ok, detail):
    global ok_all
    ok_all &= ok
    print(f"{'PASS' if ok else 'FAIL'}\t{name}\t{detail}")


# 1. Printed marginal product formula against finite differences of F, in several firms
worst = 0.0
for n in [np.array([2.5, 2.5, 2.0, 0.0]), np.array([1.0, 3.0, 0.5, 4.0]), np.array([0.0, 0.0, 0.0, 7.0]), np.array([3, 3, 1, 0.0])]:
    for i in range(4):
        h = 1e-6
        e = np.zeros(4); e[i] = h
        fd = (eco.output(n + e) - eco.output(n - e)) / (2 * h)
        worst = max(worst, abs(fd - eco.marginal_product(n, eco.Y[i])) / abs(fd))
report("marginal product formula = finite difference of F", worst < 1e-6, f"largest relative gap {worst:.2e}")

# 2. Best size and scale factor against the closed forms of Section 2.1 and E.1
phi = par["phi"]
for z in [0.75, zM, 0.9]:
    mstar = phi / (1 - z) - 1
    Gc = math.exp(phi - (1 - z)) * ((1 - z) / phi) ** (1 - z)
    Gn = M.G_numeric(phi, z)
    report(f"G({z:.4f}) numeric = closed form", abs(Gn / Gc - 1) < 1e-10, f"{Gn:.10f} vs {Gc:.10f}")
e2 = M.Economy(prof, par, (theta, theta, zM))
m, apc, p = e2.best_ai_firm()
report("best AI firm size = phi/(1-z) - 1", abs(m - (phi / (1 - zM) - 1)) < 1e-5, f"{m:.8f} vs {phi / (1 - zM) - 1:.8f}")

# 3. Entry check detects a profitable entrant when the specialist wage is set too low (2.5)
gain = M.entry_check(eco, p, [2.5, 2.5, 1.3, par["compute_cost_r"]], use_ai=True, starts=40)
report("entry check finds profit when specialists are paid 2.5", gain > 1e-3, f"largest gain per input {gain:.4f}")

# 3b (added by the second check). With the staffing bound, the entry check detects a profitable entrant when coordinators
# are paid too little (1.2), specialists getting their margin in AI firms: an entrant must be allowed to hire coordinators.
ws_ai = p * eco.marginal_product(np.array([0, 0, 0, m]), eco.Y[0])
gain_c = M.entry_check(eco, p, [ws_ai, ws_ai, 1.2, par["compute_cost_r"]], use_ai=True, starts=40, staffing_bound=True)
report("bounded entry check finds profit when coordinators are paid 1.2", gain_c > 1e-3, f"largest gain per input {gain_c:.4f}")

# 4. Population means over the 14 people, computed here independently from the rows of Table 1
import csv  # noqa: E402
rows = list(csv.DictReader(open(os.path.join(inp, "table1.tsv")), delimiter="\t"))
people = []
for r in rows:
    y1, y2, ys = float(r["skill_coding"]), float(r["skill_writing"]), float(r["coordination"])
    people += [(2 / (1 / y1 + 1 / y2), ys)] * int(r["supply"])
th_ind = sum(p_[0] for p_ in people) / len(people)
z_ind = sum(p_[1] for p_ in people) / len(people)
report("population means over each of the 14 people", len(people) == 14 and abs(theta - th_ind) < 1e-12 and abs(zM - z_ind) < 1e-12,
       f"people {len(people)}, theta {theta:.10f} vs {th_ind:.10f}, coordination {zM:.10f} vs {z_ind:.10f}")

sys.exit(0 if ok_all else 1)
