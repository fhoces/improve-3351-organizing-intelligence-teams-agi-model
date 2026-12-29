"""Diagnostics added AFTER the first run (coordinator wage side miss). Not part of the frozen method.
usage: python3 test/diagnostics.py <inputs folder>
Kept in test/ because D3 and D4 use the printed wages (moved from code/ by the second check)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
import numpy as np
from scipy.optimize import minimize_scalar
import model as M

prof, par = M.read_inputs(sys.argv[1])
theta, zM = M.population_means(prof, par)
eco = M.Economy(prof, par, (theta, theta, zM))
mAI, apc, p = eco.best_ai_firm()
ws = p * eco.marginal_product(np.array([0, 0, 0, mAI]), eco.Y[0])
print(f"specialist wage at AI firms {ws:.8f}, price {p:.8f}")
# D1: one human firm with activity fixed at one, both coordinators, balanced specialists s, no AI
f = lambda s: -(p * eco.output([s / 2, s / 2, 2, 0]) - ws * s)
r = minimize_scalar(f, bounds=(0.01, 12), method="bounded", options={"xatol": 1e-12})
s = r.x; n = np.array([s / 2, s / 2, 2, 0])
print(f"D1 activity one: specialists {s:.5f}, coordinator wage (marginal product) {p*eco.marginal_product(n, eco.Y[2]):.5f}, "
      f"coordinator residual (profit/2) {(p*eco.output(n)-ws*s)/2:.5f}, specialist MP wage {p*eco.marginal_product(n, eco.Y[0]):.5f}")
# D2: activity fixed at one with AI copies allowed
from scipy.optimize import minimize
g = lambda x: -(p * eco.output([x[0] / 2, x[0] / 2, 2, x[1]]) - ws * x[0] - x[1])
best = min((minimize(g, [s0, k0], bounds=[(0, 12), (0, 50)], method="L-BFGS-B") for s0 in [1, 5, 10] for k0 in [0, 2, 10]), key=lambda q: q.fun)
s2, k2 = best.x; n2 = np.array([s2 / 2, s2 / 2, 2, k2])
print(f"D2 activity one, AI allowed: specialists {s2:.5f}, AI {k2:.5f}, coordinator MP wage {p*eco.marginal_product(n2, eco.Y[2]):.5f}")
# D3: profit per input at the printed wages of an entrant with our recipe
sol = M.solve_humans(eco, p, use_ai=True)
W = [2.90072, 2.90072, 1.29801, 1.0]
n3 = sol["per_firm"]
print(f"D3 our frozen-reading recipe per firm (4.3 coordinators, more than the 2 that exist) {np.round(n3,5)}, profit per input at printed wages {(p*eco.output(n3)-np.dot(W,n3))/n3.sum():.6f}")
print(f"D3 entry search at printed wages, frozen reading WITHOUT the staffing bound (entrants may hold more coordinators than exist): "
      f"largest gain per input {M.entry_check(eco, p, W, use_ai=True):.6f}")
print(f"D4 entry search at printed wages WITH the staffing bound of E.1 (the paper's reading): "
      f"largest gain per input {M.entry_check(eco, p, W, use_ai=True, staffing_bound=True):.2e}")
