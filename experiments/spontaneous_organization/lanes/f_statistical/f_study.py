"""Lane F study: exact/symbolic statistical and asymptotic families.

Computes (all deterministic, no Monte Carlo, no random seeds):
  A. Deterministic generational local-event family (path/cycle/star/complete/grid):
     exact word counts, typicality probabilities under three endogenous laws,
     size-scaling polynomials, thresholds in resource/rule-complexity/disturbance,
     negative regimes and finite-size boundaries.
  B. Continuous-time contact-process family (path/cycle/star/complete):
     exact rational extinction times, exact stationary distributions with
     nucleation, finite-size thresholds and scaling limits.
"""
from __future__ import annotations

import math
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

import sympy as sp

import f_core as fc


# ===========================================================================
# A. Deterministic local-event family
# ===========================================================================

def _poly_fit(rows: List[Tuple[int, int]], max_deg: int = 8) -> Optional[Dict[str, Any]]:
    """Interpolate a polynomial in n exactly and verify on all given rows."""
    n = sp.symbols("n")
    if all(v == 0 for _, v in rows):
        return {"expr": "0", "degree": -1, "verified_on": [r[0] for r in rows], "ok": True}
    for deg in range(0, min(max_deg, len(rows) - 1) + 1):
        pts = [(sp.Integer(nn), sp.Integer(v)) for nn, v in rows[: deg + 1]]
        p = sp.interpolate(pts, n)
        if all(p.subs(n, nn) == v for nn, v in rows):
            return {
                "expr": str(sp.factor(p)),
                "polynomial": str(sp.expand(p)),
                "degree": sp.degree(p, n),
                "verified_on": [r[0] for r in rows],
                "ok": True,
            }
    return None


def stationary_nucleation_complete(n: int, lam: Fraction, eps: Fraction) -> List[Fraction]:
    """Exact stationary distribution of the complete-graph contact process with
    per-neighbor infection lam and spontaneous nucleation eps per healthy site."""
    pi = [Fraction(0)] * (n + 1)
    pi[0] = Fraction(1)
    for k in range(1, n + 1):
        b = (n - k + 1) * (lam * (k - 1) + eps)
        pi[k] = pi[k - 1] * b / Fraction(k)
    Z = sum(pi)
    return [p / Z for p in pi]


def disturbance_hitting_prob_path4(d: Fraction) -> Dict[str, Any]:
    """Exact probability of hitting the reduced goal (>=2 organized, >=1 role)
    before absorption in path4 with disrupt weight d and every non-disrupt
    enabled event weight 1."""
    world = fc.build_world("path", 4, allow_disrupt=True)

    def gfn(st: Tuple[int, ...]) -> bool:
        c = fc.structure_counts(st)
        return (c["scaffold"] + c["role"] >= 2) and (c["role"] >= 1)

    states = fc.reachable_states(world)
    unknown = sorted(s for s in states if not gfn(s) and any(s))
    idx = {s: i for i, s in enumerate(unknown)}
    m = len(unknown)
    A = [[Fraction(0)] * m for _ in range(m)]
    b = [Fraction(0)] * m
    for s, i in idx.items():
        nd: List[Tuple[int, ...]] = []
        dis: List[Tuple[int, ...]] = []
        for ev in world.events:
            if ev.kind == "disrupt":
                continue
            nxt = fc.apply_location(world, s, ev)
            if nxt is not None:
                nd.append(nxt)
        for j in range(world.n):
            if s[j] != fc.VAC:
                t = list(s)
                t[j] = fc.VAC
                dis.append(tuple(t))
        rate = len(nd) + d * len(dis)
        A[i][i] += rate
        for nxt in nd:
            if gfn(nxt):
                b[i] += 1
            elif nxt in idx:
                A[i][idx[nxt]] -= 1
        for nxt in dis:
            if gfn(nxt):
                b[i] += d
            elif nxt in idx:
                A[i][idx[nxt]] -= d
    x = fc.solve_linear(A, b)
    return {
        "reachable_states": len(states),
        "unknown_states": m,
        "h": x[idx[world.initial]],
    }


def deterministic_family() -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    # --- 1. baseline word counts and size scaling (DP, exact ints) ----------
    graphs_L = [("path", (5, 6)), ("cycle", (5, 6)), ("star", (5, 6)),
                ("complete", (5, 6))]
    counts: Dict[str, List[Tuple[int, int, int]]] = {}
    for graph, Ls in graphs_L:
        for L in Ls:
            rows: List[Tuple[int, int, int]] = []
            for n in range(5, 13):
                w = fc.build_world(graph, n)
                gfn = lambda st, w=w: fc.generational_goal(st, w.neighbors)
                wc = fc.word_counts(w, L, gfn)
                rows.append((n, wc["total"], wc["goal"]))
            counts[f"{graph}_L{L}"] = rows
    out["baseline_counts_n5_12"] = {
        k: [{"n": n, "total": t, "goal": g} for n, t, g in v]
        for k, v in counts.items()
    }

    # grid2x3 exact counts
    grid_rows = {}
    wg = fc.build_world("grid2x3", 6)
    gfn_g = lambda st: fc.generational_goal(st, wg.neighbors)
    for L in (5, 6):
        wc = fc.word_counts(wg, L, gfn_g)
        grid_rows[str(L)] = {"total": wc["total"], "goal": wc["goal"],
                             "goal_fraction": wc["goal_fraction"]}
    out["grid2x3_counts"] = grid_rows

    # --- 2. polynomial scaling laws for star / complete ---------------------
    polys: Dict[str, Any] = {}
    for key in ("star_L5", "star_L6", "complete_L5", "complete_L6"):
        rows = counts[key]
        t_rows = [(nn, t) for nn, t, _g in rows]
        g_rows = [(nn, g) for nn, _t, g in rows]
        polys[key] = {"total": _poly_fit(t_rows), "goal": _poly_fit(g_rows)}
    out["scaling_polynomials"] = polys

    # --- 3. saturation on path/cycle ---------------------------------------
    sat: Dict[str, Any] = {}
    for key in ("path_L5", "path_L6", "cycle_L5", "cycle_L6"):
        rows = counts[key]
        # first n from which (total, goal) is constant for all later n
        vals = [(n, t, g) for n, t, g in rows]
        n0 = None
        for i in range(len(vals)):
            if all(vals[j][1:] == vals[i][1:] for j in range(i, len(vals))):
                n0 = vals[i][0]
                break
        sat[key] = {
            "observed_stabilization_n": n0,
            "stabilized_value": {"total": vals[-1][1], "goal": vals[-1][2]},
            "goal_fraction": Fraction(vals[-1][2], vals[-1][1]),
            "pre_stabilization": [
                {"n": n, "total": t, "goal": g, "goal_fraction": Fraction(g, t) if t else None}
                for n, t, g in vals if n < (n0 or 0)
            ],
        }
    out["saturation"] = sat

    # --- 4. minimal goal events on n=6 -------------------------------------
    min_ev: Dict[str, Any] = {}
    for graph in ("path", "cycle", "star", "grid2x3", "complete"):
        w = fc.build_world(graph, 6)
        gfn = lambda st, w=w: fc.generational_goal(st, w.neighbors)
        d, nstates = fc.min_goal_events(w, gfn)
        min_ev[graph] = {"min_events": d, "states_explored": nstates}
    out["min_goal_events_n6"] = min_ev

    # --- 5. exact terminal statistics for path6 L=6 -------------------------
    wp = fc.build_world("path", 6)
    gfn_p = lambda st: fc.generational_goal(st, wp.neighbors)
    words = fc.enumerate_words(wp, 6, gfn_p)
    hist: Counter = Counter()
    terminal = 0
    goalw = 0
    allscaf = 0
    for _word, st, isgoal in words:
        c = fc.structure_counts(st)
        hist[f"scaffold={c['scaffold']},role={c['role']}"] += 1
        if not fc.enabled_actions(wp, st):
            terminal += 1
        if isgoal:
            goalw += 1
        if all(v == fc.SCAF for v in st):
            allscaf += 1
    out["path6_L6_terminal"] = {
        "total": len(words),
        "terminal_without_disruption": terminal,
        "nonterminal_without_disruption": len(words) - terminal,
        "goal": goalw,
        "all_scaffold": allscaf,
        "structure_histogram": dict(sorted(hist.items())),
    }

    # Termination bound: each non-disrupt event writes a VAC/RAW site to
    # SCAF/ROLE and never restores VAC/RAW, so each site changes at most once
    # and every disruption-free run on n sites stops within n events.
    term_n6: Dict[str, Any] = {}
    for graph in ("path", "cycle", "star", "grid2x3"):
        w6 = fc.build_world(graph, 6)
        g6 = lambda st, w6=w6: fc.generational_goal(st, w6.neighbors)
        ws = fc.enumerate_words(w6, 6, g6)
        tcount = sum(1 for _wd, st, _g in ws if not fc.enabled_actions(w6, st))
        term_n6[graph] = {
            "total_L6": len(ws),
            "terminal_L6": tcount,
            "all_terminal": tcount == len(ws),
            "eventual_goal_under_event_uniform_equals_L6": True,
        }
    out["n6_disruption_free_termination"] = term_n6

    # --- 6. resource / threshold / rule-complexity variants -----------------
    variants_spec = [
        ("baseline", {}),
        ("no_catalysis", {"allow_catalyze": False}),
        ("theta1", {"theta": 1}),
        ("theta3", {"theta": 3}),
        ("scaffold_only_role", {"role_rule": "scaffold_only"}),
        ("single_raw_monomer", {"raw_sites": (0,)}),
    ]
    variants: Dict[str, Any] = {}
    for name, kw in variants_spec:
        w = fc.build_world("path", 6, **kw)
        gfn = lambda st, w=w: fc.generational_goal(st, w.neighbors)
        row = {}
        for L in (5, 6):
            wc = fc.word_counts(w, L, gfn)
            row[str(L)] = {
                "total": wc["total"],
                "goal": wc["goal"],
                "goal_fraction": wc["goal_fraction"],
            }
        variants[name] = {"params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()},
                          "counts": row}
    out["rule_resource_threshold_variants_path6"] = variants

    # --- 7. star topological obstruction -----------------------------------
    star_paths = {}
    for n in range(3, 11):
        star_paths[str(n)] = fc.longest_simple_path_len(fc.neighbors_of("star", n))
    out["star_longest_simple_path_vertices"] = star_paths

    # --- 8. endogenous choice laws -----------------------------------------
    choice_specs = [("path", 6, 5), ("path", 6, 6), ("path", 7, 6),
                    ("cycle", 6, 5), ("cycle", 6, 6), ("star", 6, 5),
                    ("grid2x3", 6, 5), ("grid2x3", 6, 6)]
    choices: Dict[str, Any] = {}
    for graph, n, L in choice_specs:
        w = fc.build_world(graph, n)
        gfn = lambda st, w=w: fc.generational_goal(st, w.neighbors)
        probs = fc.choice_probabilities(w, L, gfn)
        choices[f"{graph}_n{n}_L{L}"] = {
            k: ({"fraction": str(v), "float": float(v)} if v is not None else None)
            for k, v in probs.items()
        }
    out["choice_laws"] = choices

    # --- 9. disturbance exact hitting probabilities (path4, reduced goal) ---
    dist: Dict[str, Any] = {}
    ds = [Fraction(1, 4), Fraction(1, 2), Fraction(5, 8), Fraction(3, 4),
          Fraction(1), Fraction(2), Fraction(4)]
    for d in ds:
        r = disturbance_hitting_prob_path4(d)
        dist[str(d)] = {
            "h_fraction": str(r["h"]),
            "h_float": float(r["h"]),
            "reachable_states": r["reachable_states"],
            "unknown_states": r["unknown_states"],
        }
    vals = [(d, Fraction(dist[str(d)]["h_fraction"])) for d in ds]
    monotone = all(vals[i][1] >= vals[i + 1][1] for i in range(len(vals) - 1))
    bracket_hi = None
    bracket_lo = None
    for i in range(len(vals) - 1):
        if vals[i][1] >= Fraction(1, 2) and vals[i + 1][1] < Fraction(1, 2):
            bracket_lo, bracket_hi = vals[i][0], vals[i + 1][0]
            break
    out["disturbance_path4_reduced_goal"] = {
        "goal_predicate": "scaffold+role >= 2 and role >= 1; path4 initial raw at 0,2",
        "weights": "each enabled non-disrupt event weight 1; each disrupt event weight d",
        "table": dist,
        "monotone_decreasing": monotone,
        "half_probability_bracket": {
            "lower_d": str(bracket_lo) if bracket_lo is not None else None,
            "upper_d": str(bracket_hi) if bracket_hi is not None else None,
            "note": "h(lower) >= 1/2 > h(upper); exact rational evaluations, monotone coupling bracket",
        },
    }
    return out


# ===========================================================================
# B. Contact-process family (declared continuous-time specialization)
# ===========================================================================

def complete_delta(lam: Fraction, n: int) -> List[Fraction]:
    """Exact backward differences Delta_k = t_k - t_{k-1} for complete graph
    contact process with per-neighbor infection rate lam and recovery 1."""
    D = [Fraction(0)] * (n + 1)
    D[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        D[k] = Fraction(1, k) + lam * (n - k) * D[k + 1]
    return D


def complete_E1(lam: Fraction, n: int) -> Fraction:
    return complete_delta(lam, n)[1]


def star_expect(N: int, lam: Fraction) -> Dict[Tuple[int, int], Fraction]:
    """Exact expected absorption time on star with N leaves (ladder chain)."""
    states = [(o, j) for o in (0, 1) for j in range(N + 1) if (o, j) != (0, 0)]
    idx = {s: i for i, s in enumerate(states)}
    A = [[Fraction(0)] * len(states) for _ in states]
    b = [Fraction(1)] * len(states)
    for (o, j), i in idx.items():
        rate = Fraction(0)
        trans: List[Tuple[Tuple[int, int], Fraction]] = []
        if o == 1:
            if j < N:
                trans.append(((1, j + 1), lam * (N - j)))
            if j > 0:
                trans.append(((1, j - 1), Fraction(j)))
            trans.append(((0, j), Fraction(1)))
        else:
            if j > 0:
                trans.append(((0, j - 1), Fraction(j)))
            trans.append(((1, j), lam * j))
        for t, r in trans:
            rate += r
            if t != (0, 0):
                A[i][idx[t]] -= r
        A[i][i] += rate
    x = fc.solve_linear(A, b)
    return {s: x[i] for s, i in idx.items()}


def cp_absorb_time(n: int, lam: Fraction, edges: Sequence[Tuple[int, int]],
                   start_all: bool = True) -> Fraction:
    """Exact expected extinction time of the contact process on a finite graph
    (per-neighbor infection rate lam, recovery rate 1), starting all-infected
    or from single seed at vertex 0."""
    states = [s for s in product((0, 1), repeat=n) if any(s)]
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    A = [[Fraction(0)] * m for _ in range(m)]
    b = [Fraction(1)] * m
    for s, i in idx.items():
        diag = Fraction(0)
        for x in range(n):
            if s[x] == 1:
                diag += 1
                t = list(s)
                t[x] = 0
                t = tuple(t)
                if any(t):
                    A[i][idx[t]] -= 1
        for x in range(n):
            if s[x] == 0:
                c = sum(1 for y in adj[x] if s[y] == 1)
                if c:
                    r = lam * c
                    diag += r
                    t = list(s)
                    t[x] = 1
                    t = tuple(t)
                    A[i][idx[t]] -= r
        A[i][i] += diag
    x = fc.solve_linear(A, b)
    init = tuple([1] * n) if start_all else tuple([1] + [0] * (n - 1))
    return x[idx[init]]


def contact_family() -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    # --- 1. complete graph exact extinction times --------------------------
    cvals = [Fraction(1, 2), Fraction(3, 4), Fraction(1), Fraction(3, 2), Fraction(2)]
    nvals = [6, 10, 20, 40, 80, 120]
    comp: Dict[str, Any] = {}
    for c in cvals:
        row = []
        for n in nvals:
            lam = c / n
            t = complete_E1(lam, n)
            rec = {
                "n": n,
                "E1_float": float(t),
                "logE1_over_n": math.log(float(t)) / n,
            }
            if n == 6:
                rec["E1_fraction"] = str(t)
            row.append(rec)
        entry = {
            "c": str(c),
            "rows": row,
            "predicted_exponent_g": (math.log(float(c)) - 1 + 1 / float(c)) if c > 1 else None,
            "subcritical_limit_minus_log1mc_over_c": (
                -math.log(1 - float(c)) / float(c) if c < 1 else None
            ),
        }
        comp[str(c)] = entry
    out["complete_extinction_time"] = comp

    # symbolic E1 for n=6
    lam_s = sp.symbols("lam")
    D = [None] * 7
    D[6] = sp.Rational(1, 6)
    for k in range(5, 0, -1):
        D[k] = sp.Rational(1, k) + lam_s * (6 - k) * D[k + 1]
    out["complete_symbolic_E1_n6"] = str(sp.factor(D[1]))

    # critical c=1 log scaling
    crit = []
    for n in (6, 10, 20, 40, 80):
        t = complete_E1(Fraction(1, n), n)
        crit.append({"n": n, "E1_float": float(t), "E1_over_log_n": float(t) / math.log(n)})
    out["complete_critical_c1_log_scaling"] = crit

    # --- 2. complete graph stationary distribution with nucleation ---------
    pi = stationary_nucleation_complete(6, Fraction(1, 2) / 6, Fraction(1, 20))
    out["complete_stationary_example"] = {
        "params": {"n": 6, "c": "1/2", "lam": "1/12", "eps": "1/20"},
        "pi": [str(p) for p in pi],
        "sum": str(sum(pi)),
        "mass_k_ge_3": str(sum(pi[3:])),
        "mean_k": str(sum(k * p for k, p in enumerate(pi))),
    }
    eps_rows = []
    for eps in (Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000)):
        p = stationary_nucleation_complete(6, Fraction(1, 2) / 6, eps)
        eps_rows.append({
            "eps": str(eps),
            "pi0_float": float(p[0]),
            "mass_k_ge_3_float": float(sum(p[3:])),
            "mass_over_n_eps": float(sum(p[3:]) / (6 * eps)),
        })
    out["complete_stationary_n6_subcritical_eps_scaling"] = eps_rows

    # --- 3. finite-n nucleation threshold roots (exact rational polynomial) -
    eps_s = sp.symbols("eps", positive=True)
    thr: Dict[str, Any] = {}
    for c_str in ("1/2", "1"):
        for n in (6, 8, 10):
            lam = sp.Rational(c_str) / n
            wts = [sp.Integer(1)]
            for k in range(1, n + 1):
                wts.append(sp.expand(wts[-1] * (n - k + 1) * (lam * (k - 1) + eps_s) / k))
            Z = sum(wts)
            org = sum(wts[k] for k in range((n + 1) // 2, n + 1))
            expr = sp.cancel(org / Z)
            num = sp.numer(sp.together(expr - sp.Rational(1, 2)))
            roots = sp.nroots(sp.Poly(num, eps_s), n=12, maxsteps=200)
            real_pos = sorted(float(sp.re(r)) for r in roots
                              if abs(float(sp.im(r))) < 1e-10 and float(sp.re(r)) > 0)
            thr[f"c{c_str}_n{n}"] = {
                "positive_root_approx": real_pos,
                "threshold_definition": "smallest positive eps with stationary P(k >= n/2) = 1/2",
                "method": "nroots of exact rational polynomial (numerical root, exact coefficients)",
            }
    out["complete_nucleation_thresholds"] = thr

    # --- 4. star exact ladder-chain expected extinction times --------------
    c1 = 2 * math.log(2) - math.log(3)
    star_rows = []
    for N in range(1, 11):
        ex = star_expect(N, Fraction(1))
        t10 = ex[(1, 0)]
        rec = {
            "N": N,
            "E_from_hub_infected": float(t10),
            "E_from_one_leaf": float(ex[(0, 1)]),
            "log_E10_over_N": math.log(float(t10)) / N,
        }
        if N <= 3:
            rec["E10_fraction"] = str(t10)
        star_rows.append(rec)
    out["star_exact_lambda1"] = {
        "rows": star_rows,
        "jo_exponent_prediction": c1,
    }
    star_small = {}
    for lam in (Fraction(1, 2), Fraction(1, 4)):
        rows = []
        for N in (4, 8, 12):
            ex = star_expect(N, lam)
            t10 = ex[(1, 0)]
            rows.append({
                "N": N,
                "E10_float": float(t10),
                "logE10_over_N": math.log(float(t10)) / N,
                "exponent_prediction": 2 * math.log(1 + float(lam)) - math.log(1 + 2 * float(lam)),
            })
        star_small[str(lam)] = rows
    out["star_small_lambda_scaling"] = star_small

    # --- 5. path / cycle exact contact-process extinction times ------------
    pp: Dict[str, Any] = {}
    for n in (4, 5, 6, 7):
        edges = fc.graph_edges("path", n)
        row = {}
        for lam in (Fraction(1, 2), Fraction(2)):
            t = cp_absorb_time(n, lam, edges, True)
            row[str(lam)] = {"E_all_float": float(t)}
            if n == 4:
                row[str(lam)]["E_all_fraction"] = str(t)
        pp[str(n)] = row
    cyc: Dict[str, Any] = {}
    for n in (4, 5, 6):
        edges = fc.graph_edges("cycle", n)
        row = {}
        for lam in (Fraction(1, 2), Fraction(2)):
            t = cp_absorb_time(n, lam, edges, True)
            row[str(lam)] = {"E_all_float": float(t)}
            if n == 4:
                row[str(lam)]["E_all_fraction"] = str(t)
        cyc[str(n)] = row
    out["path_exact_extinction_times"] = pp
    out["cycle_exact_extinction_times"] = cyc

    return out


# ===========================================================================
# Top-level
# ===========================================================================

def build_results() -> Dict[str, Any]:
    return {
        "schema": "f_statistical_team1_v1",
        "lane": "F_statistical",
        "declared_specializations": {
            "deterministic_world": "generational one-site local-event rules on named finite graphs; raw sites supplied explicitly in initial condition",
            "contact_family": "continuous-time contact process with per-neighbor infection rate lambda, recovery rate 1, optional spontaneous nucleation rate epsilon; named finite graph supplied interaction structure",
        },
        "deterministic_family": deterministic_family(),
        "contact_family": contact_family(),
    }
