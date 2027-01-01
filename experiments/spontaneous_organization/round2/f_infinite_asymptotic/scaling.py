#!/usr/bin/env python3
"""Round 2 Program F4: active-connectivity self-maintenance scaling.

Self-contained deterministic study (no Monte Carlo, no random seeds).

Model ACSM (active-connectivity self-maintenance), on a finite potential
graph P:
  state: node activity a_i in {0,1}, active-edge indicator e_uv in {0,1}
  local one-site-write event kinds with positive weights (no physical clock):
    node decay    a_i: 1 -> 0                         weight 1
    edge decay    e_uv: 1 -> 0                        weight 1
    edge growth   e_uv: 0 -> 1 if a_u=1 or a_v=1      weight alpha
    conduction    a_v: 0 -> 1 if edge uv active and a_u=1   weight lam
  At each state an enabled event is selected with probability proportional to
  its weight. This is a purely event-counted process measure; weights are
  relative selection weights, not a global time. (If lam, alpha are rational,
  weights can be realised as integer event multiplicities.)

Primary temporal measures:
  * N_abs: number of local events until the all-inactive/all-closed absorbing
    state (event-count clock, intrinsic).
  * event-indexed quasi-stationary distribution (QSD): Perron left eigenvector
    of the transient event-chain transition matrix.
  * continuous-time-Poisson representation is used only to compare with the
    contact-process literature; total event rate R(s) satisfies
    1 <= R(s) <= 1 + N(2 + alpha + lam), so exponential-in-N rates are identical
    and log differences are O(log N).

The star S_N is lumped exactly by leaf permutation symmetry:
  state = (h; n00,n01,n10,n11), n_ae = number of leaves with activity a,
  edge state e. Number of lumped states = 2*C(N+3,3) = Theta(N^3).

Run: python3 scaling.py
Requires numpy/scipy for the floating-point sparse solves and Perron vectors;
the exact-rational tables for small N use the standard library only.
"""
from __future__ import annotations

import math
import sys
import time
from collections import defaultdict, deque
from fractions import Fraction

try:
    import numpy as np
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import eigs, spsolve
    HAVE_NP = True
except Exception as exc:  # pragma: no cover
    HAVE_NP = False
    NP_IMPORT_ERROR = str(exc)


# ===========================================================================
# 1. Exact lumped star chain
# ===========================================================================

def _cats_to_leaves(cats):
    leaves = []
    for c, cnt in enumerate(cats):
        a, e = c // 2, c % 2
        leaves += [(a, e)] * cnt
    return leaves


def _rep_from(h, leaves):
    c = [0, 0, 0, 0]
    for a, e in leaves:
        c[a * 2 + e] += 1
    return (h,) + tuple(c)


def star_events(rep, N, lam, alpha):
    """Enabled local events of the lumped star representative.

    Returns list of (weight, next_rep). Weight is Fraction or float depending
    on inputs. Each leaf event is one local event; identical events for
    different leaves appear with their multiplicity through the loop.
    """
    h = rep[0]
    cats = rep[1:]
    leaves = _cats_to_leaves(cats)
    out = []
    if h == 1:
        # hub decay
        out.append((1, _rep_from(0, leaves)))
    for i, (a, e) in enumerate(leaves):
        if a == 1:
            # leaf node decay
            lv = leaves.copy(); lv[i] = (0, e)
            out.append((1, _rep_from(h, lv)))
        if e == 1:
            # edge decay
            lv = leaves.copy(); lv[i] = (a, 0)
            out.append((1, _rep_from(h, lv)))
        if e == 0 and (h == 1 or a == 1):
            # edge growth (at least one endpoint active)
            lv = leaves.copy(); lv[i] = (a, 1)
            out.append((alpha, _rep_from(h, lv)))
        if e == 1 and a == 1 and h == 0:
            # conduction leaf -> hub
            out.append((lam, _rep_from(1, leaves)))
        if e == 1 and h == 1 and a == 0:
            # conduction hub -> leaf
            lv = leaves.copy(); lv[i] = (1, e)
            out.append((lam, _rep_from(h, lv)))
    return out


def build_star(N, lam, alpha, extra_starts=()):
    """Reachable lumped states from hub seed, leaf seed and optional extras."""
    starts = [(1, N, 0, 0, 0), (0, N - 1, 0, 1, 0)] + list(extra_starts)
    reach = {}
    q = deque()
    for s in starts:
        if s not in reach:
            reach[s] = len(reach)
            q.append(s)
    rows = {}
    while q:
        s = q.popleft()
        cnt = defaultdict(lambda: 0)
        total = 0
        for w, ns in star_events(s, N, lam, alpha):
            cnt[ns] += w
            total += w
        rows[s] = (total, dict(cnt))
        for ns in cnt:
            if ns not in reach:
                reach[ns] = len(reach)
                q.append(ns)
    return reach, rows


# ===========================================================================
# 2. Exact rational expected event counts (small N)
# ===========================================================================

def exact_rational_events_star(N, lam=Fraction(1), alpha=Fraction(1)):
    """Exact Fraction expected event counts to absorption (hub and leaf seed)."""
    lam = Fraction(lam)
    alpha = Fraction(alpha)
    reach, rows = build_star(N, lam, alpha)
    states = list(reach)
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    M = [[Fraction(0)] * m for _ in range(m)]
    b = [Fraction(1)] * m
    for s in states:
        i = idx[s]
        total, cnt = rows[s]
        if total == 0:
            M[i][i] = Fraction(1)
            b[i] = Fraction(0)
            continue
        M[i][i] = Fraction(1)
        for ns, w in cnt.items():
            M[i][idx[ns]] -= w / total
    # Dense exact Gaussian elimination.
    for col in range(m):
        piv = None
        for r in range(col, m):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise RuntimeError("singular exact system")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            b[col], b[piv] = b[piv], b[col]
        pv = M[col][col]
        for c in range(col, m):
            M[col][c] /= pv
        b[col] /= pv
        rowc = M[col]
        for r in range(m):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                rowr = M[r]
                for c in range(col, m):
                    rowr[c] -= f * rowc[c]
                b[r] -= f * b[col]
    sh = (1, N, 0, 0, 0)
    sl = (0, N - 1, 0, 1, 0)
    return b[idx[sh]], b[idx[sl]], m


# ===========================================================================
# 3. Floating-point sparse solves (numpy/scipy)
# ===========================================================================

def _sparse_solve_events(rows, starts):
    states = list(rows.keys())
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    A = lil_matrix((m, m))
    b = np.zeros(m)
    for s in states:
        i = idx[s]
        total, cnt = rows[s]
        A[i, i] = 1.0
        if total == 0:
            continue
        b[i] = 1.0
        for ns, w in cnt.items():
            A[i, idx[ns]] -= w / total
    t = spsolve(A.tocsr(), b)
    return {name: float(t[idx[s]]) for name, s in starts.items()}, m


def expected_events_star(N, lam, alpha):
    reach, rows = build_star(N, lam, alpha)
    starts = {"hub": (1, N, 0, 0, 0), "leaf": (0, N - 1, 0, 1, 0)}
    vals, m = _sparse_solve_events(rows, starts)
    return vals["hub"], vals["leaf"], m


def expected_ct_star(N, lam, alpha):
    """Continuous-time Poisson representation expected absorption time."""
    reach, rows = build_star(N, lam, alpha)
    trans = [s for s in reach if rows[s][0] > 0]
    idx = {s: i for i, s in enumerate(trans)}
    m = len(trans)
    Q = lil_matrix((m, m))
    b = -np.ones(m)
    for s in trans:
        i = idx[s]
        total, cnt = rows[s]
        Q[i, i] = total
        for ns, w in cnt.items():
            if ns in idx:
                Q[i, idx[ns]] -= w
    t = spsolve(Q.tocsr(), b)
    starts = {
        "hub": (1, N, 0, 0, 0),
        "leaf": (0, N - 1, 0, 1, 0),
    }
    return {k: float(t[idx[s]]) for k, s in starts.items() if s in idx}


def qsd_ctmc_star(N, lam, alpha):
    """Continuous-time generator QSD (Yaglom limit at fixed time)."""
    reach, rows = build_star(N, lam, alpha)
    states = [s for s in reach if rows[s][0] > 0]
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    Q = lil_matrix((m, m))
    for s in states:
        i = idx[s]
        total, cnt = rows[s]
        Q[i, i] -= total
        for ns, w in cnt.items():
            if ns in idx:
                Q[i, idx[ns]] += w
    Q = Q.tocsr()
    vals, vecs = eigs(Q.T, k=1, sigma=1e-9)
    theta = float(np.real(vals[0]))
    v = np.real(vecs[:, 0])
    v = v / v.sum()
    h = float(sum(v[i] for i, s in enumerate(states) if s[0] == 1))
    cats = np.zeros(4)
    for i, s in enumerate(states):
        cats += v[i] * np.array(s[1:], dtype=float)
    cats /= N
    pa = float(cats[2] + cats[3])
    pe = float(cats[1] + cats[3])
    pae = float(cats[3])
    return {
        "theta": theta,
        "h": h,
        "leaffrac": float(cats[2] + cats[3]),
        "P_a": pa,
        "P_e": pe,
        "P_ae": pae,
        "corr_ratio": (pae / (pa * pe)) if pa * pe > 0 else None,
        "states": m,
    }


def qsd_embedded_star(N, lam, alpha):
    """Event-indexed QSD (Perron left eigenvector of transient event chain)."""
    reach, rows = build_star(N, lam, alpha)
    states = [s for s in reach if rows[s][0] > 0]
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    P = lil_matrix((m, m))
    for s in states:
        i = idx[s]
        total, cnt = rows[s]
        for ns, w in cnt.items():
            if ns in idx:
                P[i, idx[ns]] += w / total
    P = P.tocsr()
    vals, vecs = eigs(P.T, k=1, sigma=1.0 - 1e-4)
    rho = float(np.real(vals[0]))
    v = np.real(vecs[:, 0])
    v = v / v.sum()
    h = float(sum(v[i] for i, s in enumerate(states) if s[0] == 1))
    leaffrac = float(sum(v[i] * (s[3] + s[4]) for i, s in enumerate(states)) / N)
    return {"rho": rho, "one_minus_rho": 1.0 - rho, "h": h,
            "leaffrac": leaffrac, "states": m}


# ===========================================================================
# 4. Generic graph exact finite chain (for topology comparison)
# ===========================================================================

def graph_edges(kind, n):
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    if kind == "cycle":
        return tuple((i, (i + 1) % n) for i in range(n))
    if kind == "star":
        return tuple((0, i) for i in range(1, n))
    raise ValueError(kind)


def graph_events(state, n, edges, lam, alpha):
    out = []
    for i in range(n):
        if (state >> i) & 1:
            out.append((1, state & ~(1 << i)))
    for k, (u, v) in enumerate(edges):
        b = n + k
        e = (state >> b) & 1
        au = (state >> u) & 1
        av = (state >> v) & 1
        if e:
            out.append((1, state & ~(1 << b)))
            if au and not av:
                out.append((lam, state | (1 << v)))
            elif av and not au:
                out.append((lam, state | (1 << u)))
        elif au or av:
            out.append((alpha, state | (1 << b)))
    return out


def expected_events_graph(kind, n, lam, alpha, seed=0):
    edges = graph_edges(kind, n)
    start = 1 << seed
    reach = {start: 0}
    q = deque([start])
    rows = {}
    while q:
        s = q.popleft()
        cnt = defaultdict(float)
        total = 0.0
        for w, ns in graph_events(s, n, edges, lam, alpha):
            cnt[ns] += w
            total += w
        rows[s] = (total, cnt)
        for ns in cnt:
            if ns not in reach:
                reach[ns] = len(reach)
                q.append(ns)
    vals, m = _sparse_solve_events(rows, {"seed": start})
    return vals["seed"], m


# ===========================================================================
# 5. Naive mean-field (independence of node and edge states)
# ===========================================================================

def mf_threshold_amplitude(alpha):
    """Exact large-N naive-MF saddle-node amplitude C(alpha), jump h*.

    Equations for leaf activity x, edge occupancy y, hub activity h:
      x = lam*h*y/(1+lam*h*y)
      y = alpha*(h+x-h*x)/(1+alpha*(h+x-h*x))
      h = lam*N*x*y/(1+lam*N*x*y)
    With z = lam*sqrt(N), h=O(1), x = O(N^{-1/2}); optimizing gives
      z_c(alpha) = sqrt(alpha*(1-y*))/(y*sqrt(alpha-(alpha+1)*y*)),
      y* = (4*alpha+3 - sqrt(8*alpha+9))/(4*(alpha+1)),
      h* = y*/(alpha*(1-y*)).
    """
    a = float(alpha)
    y = (4 * a + 3 - math.sqrt(8 * a + 9)) / (4 * (a + 1))
    zc = math.sqrt(a * (1 - y)) / (y * math.sqrt(a - (a + 1) * y))
    hstar = y / (a * (1 - y))
    return zc, hstar, y


def mf_xy_given_h(h, lam, alpha):
    x = y = 0.2
    for _ in range(500):
        xn = lam * h * y / (1 + lam * h * y)
        yn = alpha * (h + xn - h * xn) / (1 + alpha * (h + xn - h * xn))
        if abs(xn - x) < 1e-15 and abs(yn - y) < 1e-15:
            return xn, yn
        x, y = xn, yn
    return x, y


def mf_nonzero_fixed_point(lam, alpha, N):
    """Largest positive naive-MF fixed point h in (0,1), or None."""
    def residual(h):
        x, y = mf_xy_given_h(h, lam, alpha)
        return lam * N * x * y * (1 - h) - h, x, y

    hs = np.linspace(1e-10, 0.999999, 500)
    prev = None
    roots = []
    for hh in hs:
        r, x, y = residual(hh)
        if prev is not None and prev[1] * r < 0:
            lo, hi = prev[0], hh
            for _ in range(70):
                mid = (lo + hi) / 2
                rm, _, _ = residual(mid)
                if prev[1] * rm <= 0:
                    hi = mid
                else:
                    lo = mid
            roots.append((lo + hi) / 2)
        prev = (hh, r)
    if not roots:
        return None
    h = roots[-1]
    _, x, y = residual(h)
    return {"h": h, "x": x, "y": y}


# ===========================================================================
# 6. Coupling bounds and star-contact-process exponents
# ===========================================================================

def beta_effective(lam, alpha):
    """CP(lam-alpha) lower-bound effective infection rate (Linker-Remenik
    Prop. 2.2 with edge birth alpha, death 1)."""
    s = lam + alpha + 1.0
    return 0.5 * (s - math.sqrt(s * s - 4.0 * lam * alpha))


def kappa_star(theta):
    """Jo (2025) Thm 2.1 star exponential rate 2log(1+t)-log(1+2t)."""
    return 2.0 * math.log(1.0 + theta) - math.log(1.0 + 2.0 * theta)


def fit_log_exponential(Ns, vals, cN_term=True):
    """Least squares log E = c*N + theta*log N + a."""
    y = np.log(np.array(vals, dtype=float))
    X = np.column_stack([np.array(Ns, dtype=float),
                         np.log(np.array(Ns, dtype=float)),
                         np.ones(len(Ns))]) if cN_term else \
        np.column_stack([np.log(np.array(Ns, dtype=float)),
                         np.ones(len(Ns))])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def fit_local_slope_extrapolation(rows):
    """rows: list (N1,N2,E1,E2). Fit local slope = c + theta/N_mid."""
    xs, ys = [], []
    for a, b, ea, eb in rows:
        xs.append(2.0 / (a + b))
        ys.append(math.log(eb / ea) / (b - a))
    coef = np.polyfit(xs, ys, 1)
    return coef[1], coef[0]  # c, theta


# ===========================================================================
# 7. Main report
# ===========================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("F4 ACTIVE-CONNECTIVITY SELF-MAINTENANCE SCALING (deterministic)")
    print("=" * 78)
    print("Models: ACSM binary active edges on star S_N, path, cycle.")
    print("Primary measures: event-count absorption N_abs and event-indexed QSD.")
    print("Weights: decay nodes/edges 1; edge growth alpha; conduction lam.")
    print("No physical clock: weights are relative event-selection weights.")
    print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("A. EXACT RATIONAL EXPECTED EVENT COUNTS (star, lam=1, alpha=1)")
    print("-" * 78)
    for N in range(2, 7):
        eh, el, m = exact_rational_events_star(N, Fraction(1), Fraction(1))
        print(f"N={N} lumped_states={m}")
        print(f"  E_events(hub_seed)  = {eh}")
        print(f"  E_events(leaf_seed) = {el}")
        print(f"  decimals: hub={float(eh):.12f} leaf={float(el):.12f}")
    print()

    if not HAVE_NP:
        print("numpy/scipy unavailable; skipping floating-point sections:",
              NP_IMPORT_ERROR)
        return

    # ------------------------------------------------------------------
    print("-" * 78)
    print("B. EXACT FINITE-SIZE EVENT COUNTS AND EXPONENTIAL-RATE FITS")
    print("-" * 78)
    combos = [(1.0, 1.0), (2.0, 1.0), (1.0, 4.0), (2.0, 4.0)]
    Ns = [8, 12, 16, 20, 24, 28, 32]
    star_data = {}
    for lam, alpha in combos:
        vals = []
        states = []
        for N in Ns:
            eh, el, m = expected_events_star(N, lam, alpha)
            vals.append(eh)
            states.append(m)
        star_data[(lam, alpha)] = vals
        c_fit, theta_fit, a_fit = fit_log_exponential(Ns, vals)
        rows = [(Ns[i], Ns[i + 1], vals[i], vals[i + 1])
                for i in range(len(Ns) - 1)]
        c_ext, theta_ext = fit_local_slope_extrapolation(rows)
        beta = beta_effective(lam, alpha)
        kb, kl = kappa_star(beta), kappa_star(lam)
        print(f"lam={lam} alpha={alpha}  states={states}")
        print("  N:      " + " ".join(f"{n:>9d}" for n in Ns))
        print("  E_hub:  " + " ".join(f"{v:9.4g}" for v in vals))
        print(f"  fit log E = c N + theta log N + a: c={c_fit:.5f} "
              f"theta={theta_fit:.4f} a={a_fit:.3f}")
        print(f"  local-slope extrapolation: c={c_ext:.5f} theta={theta_ext:.4f}")
        print(f"  coupling bound beta={beta:.6f}; "
              f"kappa(beta)={kb:.5f} <= c_ACSM <= kappa(lam)={kl:.5f}")
        print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("C. NAIVE-MF SADDLE-NODE THRESHOLD AND QSD COMPARISON")
    print("-" * 78)
    for alpha in [0.5, 1.0, 2.0, 4.0]:
        zc, hstar, ystar = mf_threshold_amplitude(alpha)
        print(f"alpha={alpha}: z_c(alpha)=lam_c*sqrt(N)={zc:.6f} "
              f"jump h*={hstar:.5f} y*={ystar:.5f}")
    print("  (alpha=1: naive-MF z_c=4.199604; MF fixed point at z=4.2,N=32:)")
    mf = mf_nonzero_fixed_point(4.2 / math.sqrt(32), 1.0, 32)
    print("   ", {k: round(v, 5) for k, v in mf.items()} if mf else None)
    print()

    # QSD scan in z = lam*sqrt(N)
    z_list = [3.5, 3.8, 4.0, 4.2, 6.0]
    qsd_states = {}
    Nq = [12, 16, 20, 24, 28, 32]
    for z in z_list:
        rows = []
        for N in Nq:
            lam = z / math.sqrt(N)
            q = qsd_ctmc_star(N, lam, 1.0)
            rows.append((N, q))
        qsd_states[z] = rows
        hvals = [q["h"] for _, q in rows]
        th = [q["theta"] for _, q in rows]
        # effective decay exponent over N=16..32
        Ns_fit = [n for n, _ in rows if n >= 16]
        y = np.log([abs(q["theta"]) for n, q in rows if n >= 16])
        slope = np.polyfit(np.log(Ns_fit), y, 1)[0]
        print(f"z={z:.1f}: CTMC-QSD h_N=" +
              " ".join(f"{h:.4f}" for h in hvals) +
              f"  drift h32-h12={hvals[-1]-hvals[0]:+.4f}  "
              f"a_theta={-slope:.3f}")
    print()

    # Crossing estimate via linear interpolation of drift between z=3.5 and 3.8
    drifts = {z: qsd_states[z][-1][1]["h"] - qsd_states[z][0][1]["h"]
              for z in z_list}
    zcross = None
    for a, b in zip(z_list, z_list[1:]):
        if drifts[a] <= 0 <= drifts[b]:
            zcross = a + (b - a) * (-drifts[a]) / (drifts[b] - drifts[a])
            break
    print(f"Candidate QSD drift-zero crossing z_* ~ {zcross:.3f} "
          f"(linear interpolation of N=12..32 h drift)" if zcross else
          "no drift-zero bracket found")
    print("  Compare naive MF z_c(alpha=1) = 4.199604.")
    print()

    # Correlation counterexample
    print("QSD node-edge correlations (CTMC QSD, alpha=1):")
    for z, N in [(4.0, 24), (4.2, 32), (6.0, 24)]:
        q = qsd_ctmc_star(N, z / math.sqrt(N), 1.0)
        print(f"  z={z} N={N}: P(a=1)={q['P_a']:.4f} P(e=1)={q['P_e']:.4f} "
              f"P(a=1,e=1)={q['P_ae']:.4f} product={q['P_a']*q['P_e']:.4f} "
              f"P(a|e)/P(a)={q['corr_ratio']:.3f}")
    print()

    # Embedded event-indexed QSD vs CTMC QSD
    print("Measure dependence: CTMC QSD vs event-indexed QSD (alpha=1):")
    for z in [3.8, 4.2, 6.0]:
        for N in [12, 20, 32]:
            lam = z / math.sqrt(N)
            qc = qsd_ctmc_star(N, lam, 1.0)
            qe = qsd_embedded_star(N, lam, 1.0)
            print(f"  z={z:.1f} N={N:2d}: CTMC h={qc['h']:.4f} "
                  f"theta={qc['theta']:.5f} | EVENT h={qe['h']:.4f} "
                  f"1-rho={qe['one_minus_rho']:.5f}")
    print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("D. CRITICAL-WINDOW LIFETIME GROWTH AT lam = z/sqrt(N)")
    print("-" * 78)
    Ns_z = [12, 16, 20, 24, 28, 32]
    for z in [4.0, 6.0, 8.0]:
        vals = []
        for N in Ns_z:
            eh, el, m = expected_events_star(N, z / math.sqrt(N), 1.0)
            vals.append(eh)
        slope_eff = np.polyfit(np.log(Ns_z), np.log(vals), 1)[0]
        print(f"z={z}: E_hub(events)=" +
              " ".join(f"{v:8.3f}" for v in vals) +
              f" | effective log-log slope 12..32 = {slope_eff:.3f}")
        print(f"      Huang-Durrett eq(4) upper-bound scale e^(2 z^2) log N = "
              f"{math.exp(2*z*z)*math.log(32):.3e} at N=32 "
              "(enormous beyond N=32; finite-N growth is pre-asymptotic)")
    print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("E. TOPOLOGY COMPARISON (exact full-state chain, single seed)")
    print("-" * 78)
    for lam, alpha in [(1.0, 1.0), (2.0, 4.0)]:
        print(f"lam={lam} alpha={alpha}:")
        for n in [4, 5, 6]:
            row = []
            for kind in ["path", "cycle", "star"]:
                eh, m = expected_events_graph(kind, n, lam, alpha)
                row.append(f"{kind}={eh:.4f}({m} st)")
            print(f"  n={n}: " + "  ".join(row))
    print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("F. EVENT-COUNT vs CONTINUOUS-TIME MEASURE CHECK")
    print("-" * 78)
    for lam, alpha in [(1.0, 1.0), (2.0, 4.0)]:
        print(f"lam={lam} alpha={alpha}:")
        for N in [8, 12, 16]:
            eh, el, m = expected_events_star(N, lam, alpha)
            ct = expected_ct_star(N, lam, alpha)
            Rmax = 1.0 + N * (2.0 + alpha + lam)
            Rmin = min(1.0, lam, alpha)
            print(f"  N={N}: E_ct(hub)/E_events(hub)={ct['hub']/eh:.5f} "
                  f"bounds [{1.0/Rmax:.5f}, {1.0/Rmin:.3f}] "
                  f"ok={1.0/Rmax <= ct['hub']/eh <= 1.0/Rmin}")
            print(f"        E_events hub={eh:.5f} ct={ct['hub']:.5f}; "
                  f"leaf_events={el:.5f} ct_leaf={ct['leaf']:.5f}")
    print()

    # ------------------------------------------------------------------
    print("-" * 78)
    print("G. SUMMARY OF EXACT BOUNDS / CANDIDATE EXPONENTS")
    print("-" * 78)
    print("Small-lam theorem (from sandwich): "
          "liminf c(lam,alpha)/lam^2 >= (alpha/(1+alpha))^2, "
          "limsup <= 1, so c=Theta(lam^2).")
    print("At fixed z=lam*sqrt(N), Huang-Durrett eq(4) via ACSM<=CP(lam): "
          "E_events <= C(z) log N up to R_max factor; asymptotic exponent 0, "
          "with C(z)=exp(2z^2) enormous.")
    print("Naive-MF threshold exponent 1/2 with amplitude z_c(alpha) above.")
    print(f"Elapsed {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
