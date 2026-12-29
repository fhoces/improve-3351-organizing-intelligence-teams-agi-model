"""Planted errors: each is put into a copy of code/, the whole run is repeated, and the checks must fail.

usage: python3 test/planted.py <inputs folder>     (writes out/planted.txt)"""
import os
import shutil
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
inp = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, "inputs"))

PLANTS = [
    ("P1 wrong first-order condition: marginal product without the coordination term log(1+m)(y* - z)",
     "                + math.log(1.0 + m) * (y[2] - z)\n", "", ["specialist_wage", "marginal product formula"]),
    ("P2 wrong entry check: entrants searched among pure-AI firms only",
     "    allowed = [k for k in kinds if use_ai or k != 3]\n", "    allowed = [3]\n", ["entry check finds profit"]),
    ("P3 wrong aggregation over the 14 people: means over the three roles, unweighted",
     '    n = sum(par["supply_" + k] for k in prof)\n    Lbar = sum(par["supply_" + k] * standalone_L(prof[k]) for k in prof) / n\n'
     '    zbar = sum(par["supply_" + k] * prof[k][2] for k in prof) / n\n',
     '    n = len(prof)\n    Lbar = sum(standalone_L(prof[k]) for k in prof) / n\n    zbar = sum(prof[k][2] for k in prof) / n\n',
     ["specialist_wage", "minimal_agi_theta", "population means"]),
    # added by the second check: three errors the first three tests did not catch (exit code 0 before the new checks)
    ("P4 wrong key in the staffing bound: the coordinator cap read from the coder supply (6, not 2)",
     '        cons = [{"type": "ineq", "fun": lambda x: S - np.asarray(x[1:4]) / math.exp(x[0])}] if staffing_bound else []\n',
     '        cons = [{"type": "ineq", "fun": lambda x: S[[0, 1, 0]] - np.asarray(x[1:4]) / math.exp(x[0])}] if staffing_bound else []\n',
     ["bounded_coordinator_wage", "bounded_human firm fits within supplies"]),
    ("P5 boundary condition dropped: a kind at its staffing bound is paid its marginal product, not the zero-profit residual",
     "        if i in binding:\n", "        if False:\n",
     ["bounded_coordinator_wage", "bounded_human firm breaks even"]),
    ("P6 wrong filter in the entry search: entrants never hire coordinators",
     "    allowed = [k for k in kinds if use_ai or k != 3]\n", "    allowed = [k for k in kinds if (use_ai or k != 3) and k != 2]\n",
     ["entry check finds profit when coordinators are paid 1.2"]),
]

lines, all_caught = [], True
for name, old, new, expect in PLANTS:
    tmp = tempfile.mkdtemp(prefix="plant-")
    for d in ["code", "test"]:
        shutil.copytree(os.path.join(root, d), os.path.join(tmp, d))
    src = os.path.join(tmp, "code", "model.py")
    s = open(src).read()
    if s.count(old) != 1:
        raise SystemExit(f"STOP: the text to change for {name} was not found once in model.py")
    open(src, "w").write(s.replace(old, new))
    # the formula tests read code/ next to test/, so they test the planted copy
    out = os.path.join(tmp, "out")
    rc = subprocess.run([sys.executable, os.path.join(tmp, "code", "run_all.py"), inp, out], capture_output=True, text=True).returncode
    chk = open(os.path.join(out, "checks.txt")).read().splitlines() if os.path.exists(os.path.join(out, "checks.txt")) else []
    failed = [ln for ln in chk if ln.startswith("FAIL")]
    caught = rc != 0 and all(any(e in ln for ln in failed) for e in expect)
    all_caught &= caught
    lines.append(f"{'CAUGHT' if caught else 'NOT CAUGHT'}\t{name}\texit code {rc}\tfailed checks: {len(failed)}")
    for ln in failed:
        if any(e in ln for e in expect):
            lines.append("    " + ln)
    shutil.rmtree(tmp)
lines.append("ALL PLANTED ERRORS CAUGHT" if all_caught else "SOME PLANTED ERROR NOT CAUGHT")
os.makedirs(os.path.join(root, "out"), exist_ok=True)
open(os.path.join(root, "out", "planted.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(0 if all_caught else 1)
