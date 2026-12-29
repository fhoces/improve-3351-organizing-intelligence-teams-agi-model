"""The worked example of "Organizing Intelligence" (Imas, Koh, Legg 2026), Section 2 and Appendix E.

Our own code, written from the formulas printed in the paper. Every number comes from the files in the inputs folder.
"""
import csv
import math

import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar

KINDS = ["coder", "writer", "coordinator", "ai"]


def read_inputs(folder):
    import os
    need = ["table1.tsv", "parameters.tsv"]
    for f in need:
        if not os.path.exists(os.path.join(folder, f)):
            raise SystemExit(f"STOP: input file {f} is missing in {folder}")
    with open(os.path.join(folder, "table1.tsv")) as fh:
        roles = {r["role"]: r for r in csv.DictReader(fh, delimiter="\t")}
    with open(os.path.join(folder, "parameters.tsv")) as fh:
        par = {r["name"]: float(r["value"]) for r in csv.DictReader(fh, delimiter="\t")}
    prof = {}
    for k in ["coder", "writer", "coordinator"]:
        r = roles[k]
        prof[k] = (float(r["skill_coding"]), float(r["skill_writing"]), float(r["coordination"]))
        par["supply_" + k] = float(r["supply"])
    return prof, par


def standalone_L(y):
    return 2.0 / (1.0 / y[0] + 1.0 / y[1])


def population_means(prof, par):
    """Mean standalone competence and mean coordination over the 14 people (E.1), weighted by supply."""
    n = sum(par["supply_" + k] for k in prof)
    Lbar = sum(par["supply_" + k] * standalone_L(prof[k]) for k in prof) / n
    zbar = sum(par["supply_" + k] * prof[k][2] for k in prof) / n
    return Lbar, zbar


class Economy:
    def __init__(self, prof, par, ai_profile=None):
        self.par = par
        self.phi = par["phi"]
        self.r = par["compute_cost_r"]
        self.Y = [prof["coder"], prof["writer"], prof["coordinator"]]
        self.has_ai = ai_profile is not None
        self.Y.append(ai_profile if self.has_ai else (1.0, 1.0, 0.0))
        self.Y = np.array(self.Y, dtype=float)
        self.supply = np.array([par["supply_coder"], par["supply_writer"], par["supply_coordinator"]])

    # ---- firm technology (Section 2.1) ----
    def means(self, n):
        n = np.asarray(n, float)
        m = n.sum()
        yb = n @ self.Y / m
        return m, yb

    def output(self, n):
        m, yb = self.means(n)
        L = 2.0 / (1.0 / yb[0] + 1.0 / yb[1])
        z = yb[2]
        return m * L * math.exp(self.phi * m / (1.0 + m)) * (1.0 + m) ** (z - 1.0)

    def marginal_product(self, n, y):
        """Full marginal product D_yF of an added worker with profile y (Appendix E.2)."""
        m, yb = self.means(n)
        L = 2.0 / (1.0 / yb[0] + 1.0 / yb[1])
        z = yb[2]
        gradL = np.array([L * L / (2.0 * yb[0] ** 2), L * L / (2.0 * yb[1] ** 2)])
        F = self.output(n)
        term = (1.0 + gradL @ (np.asarray(y[:2]) - yb[:2]) / L
                + math.log(1.0 + m) * (y[2] - z)
                + m * (z - 1.0) / (1.0 + m)
                + self.phi * m / (1.0 + m) ** 2)
        return F / m * term

    # ---- best pure-AI firm (E.1, E.2) ----
    def best_ai_firm(self):
        f = lambda m: -self.output([0, 0, 0, m]) / m
        res = minimize_scalar(f, bounds=(1e-6, 1e4), method="bounded", options={"xatol": 1e-12, "maxiter": 10000})
        m = res.x
        apc = self.output([0, 0, 0, m]) / m
        return m, apc, self.r / apc


def solve_humans(eco, p, use_ai, starts=40, seed=3351, staffing_bound=False):
    """Surplus at price p in the deep-market limit, one finite recipe with fractional activity (Appendix E.2).

    Variables: activity a and totals t (coders, writers, coordinators, AI copies) used by the recipe.
    People outside the recipe take the better of the outside option and an infinitesimal share of pure-AI firms.
    staffing_bound (reading added after the first run, Appendix E.1): a complete firm holds at most the supply of each kind."""
    out_opt = eco.par["outside_option"]
    S = eco.supply
    if use_ai:
        mAI, _, _ = eco.best_ai_firm()
        nAI = np.array([0, 0, 0, mAI])
        alt = np.array([max(p * eco.marginal_product(nAI, eco.Y[i]), out_opt) for i in range(3)])
    else:
        alt = np.array([out_opt] * 3)

    def value(x):
        a = math.exp(x[0])
        t = np.array(x[1:5])
        if not use_ai:
            t[3] = 0.0
        if t.sum() < 1e-9:
            return float(alt @ S)
        v = a * p * eco.output(t / a) - eco.r * t[3]
        return float(v + alt @ (S - t[:3]))

    rng = np.random.default_rng(seed)
    hi_ai = 200.0 if use_ai else 0.0
    bounds = [(math.log(1e-4), math.log(1e3)), (0, S[0]), (0, S[1]), (0, S[2]), (0, hi_ai)]
    best = None
    for s in range(starts):
        x0 = [rng.uniform(math.log(0.05), math.log(20))] + [rng.uniform(0.1, b[1]) if b[1] > 0 else 0.0 for b in bounds[1:]]
        cons = [{"type": "ineq", "fun": lambda x: S - np.asarray(x[1:4]) / math.exp(x[0])}] if staffing_bound else []
        res = minimize(lambda x: -value(x), x0, method="SLSQP", bounds=bounds, constraints=cons,
                       options={"ftol": 1e-15, "maxiter": 2000})
        if best is None or res.fun < best.fun:
            best = res
    a = math.exp(best.x[0])
    t = np.array(best.x[1:5])
    if not use_ai:
        t[3] = 0.0
    return {"activity": a, "totals": t, "per_firm": t / a, "value": -best.fun, "alt": alt}


def wages(eco, p, sol, tol=1e-6, staffing_bound=False):
    """Dual wages: p D_yF where a type works (Appendix E.2); report both values when a type works in two places.
    With staffing_bound, a kind whose per-firm count sits at its supply is paid the firm's zero-profit residual (E.2)."""
    out_opt = eco.par["outside_option"]
    S = eco.supply
    res = {}
    n = sol["per_firm"]
    binding = [i for i in range(3) if staffing_bound and sol["totals"][i] > tol and n[i] >= S[i] - 1e-5]
    if len(binding) > 1:
        raise SystemExit("STOP: more than one staffing bound binds; this case is not built")
    mp = [p * eco.marginal_product(n, eco.Y[i]) for i in range(4)]
    for i, k in enumerate(["coder", "writer", "coordinator"]):
        in_firm = sol["totals"][i] > tol
        rest = S[i] - sol["totals"][i] > tol
        w_firm = mp[i] if in_firm else None
        if i in binding:
            others = sum(mp[j] * n[j] for j in range(3) if j != i) + eco.r * n[3]
            w_firm = (p * eco.output(n) - others) / n[i]
        w_rest = sol["alt"][i] if rest else None
        w = w_firm if w_firm is not None else w_rest
        employed = sol["totals"][i] + ((S[i] - sol["totals"][i]) if sol["alt"][i] > out_opt + 1e-12 else 0.0)
        res[k] = {"wage": w, "wage_in_firm": w_firm, "wage_elsewhere": w_rest, "employed": employed}
    return res


def entry_check(eco, p, w_vec, use_ai, starts=200, seed=3351, kinds=(0, 1, 2, 3), staffing_bound=False):
    """Largest profit per input of an entrant firm at price p and wages w_vec (coder, writer, coordinator, AI).
    staffing_bound: the entrant's complete firm holds at most the supply of each human kind (Appendix E.1)."""
    rng = np.random.default_rng(seed)
    w_vec = np.asarray(w_vec, float)
    allowed = [k for k in kinds if use_ai or k != 3]

    def gain(x):
        n = np.zeros(4)
        n[allowed] = x
        m = n.sum()
        if m < 1e-3:
            return -1e9
        return (p * eco.output(n) - w_vec @ n) / m

    best = -np.inf
    cap = {0: eco.supply[0], 1: eco.supply[1], 2: eco.supply[2], 3: 300.0} if staffing_bound else {k: 300.0 for k in range(4)}
    bounds = [(0, cap[k]) for k in allowed]
    for s in range(starts):
        x0 = np.minimum(rng.uniform(0, 1, len(allowed)) * rng.choice([1, 5, 20, 100]), [b[1] for b in bounds])
        res = minimize(lambda x: -gain(x), x0, method="SLSQP", bounds=bounds, options={"ftol": 1e-14, "maxiter": 1000})
        best = max(best, -res.fun)
    return best


def G_numeric(phi, z):
    f = lambda m: -(math.exp(phi * m / (1 + m)) * (1 + m) ** (z - 1))
    res = minimize_scalar(f, bounds=(1e-6, 1e6), method="bounded", options={"xatol": 1e-12, "maxiter": 10000})
    return -res.fun


def between_firm_threshold(prof, par):
    """E.5: AI coordination where theta G(y) equals the unit output of a balanced coder-writer firm, 5 G(0.75)."""
    phi = par["phi"]
    theta_ai = par["e5_ai_task_skill"]
    c, w = prof["coder"], prof["writer"]
    human_L = standalone_L(((c[0] + w[0]) / 2, (c[1] + w[1]) / 2))
    human_z = (c[2] + w[2]) / 2
    target = human_L * G_numeric(phi, human_z)
    return brentq(lambda y: theta_ai * G_numeric(phi, y) - target, 0.76, 0.99, xtol=1e-14)
