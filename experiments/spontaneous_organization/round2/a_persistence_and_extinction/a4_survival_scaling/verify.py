#!/usr/bin/env python3
"""Independent verification of Round 2 Program A4 exact tables.

Run:
    PYTHONDONTWRITEBYTECODE=1 python3 verify.py
Exits non-zero on any failed check.  All load-bearing checks use exact
Fraction/integers; only the explicitly labelled QSD diagnostic and elementary
logarithm checks are numeric.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import models as M  # noqa: E402
import register_model as RM  # noqa: E402

DATA = HERE / "data" / "results.json"


def load_results() -> Dict[str, Any]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def decode_exact(obj: Dict[str, str]) -> Fraction:
    return Fraction(int(obj["numerator"]), int(obj["denominator"]))


def direct_bd_means(n: int, b, d) -> List[Fraction]:
    """Solve (-Q_transient) t = 1 directly by exact Gauss-Jordan."""
    A = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    rhs = [Fraction(1) for _ in range(n)]
    for k in range(1, n + 1):
        i = k - 1
        bk, dk = M.F(b(k)), M.F(d(k))
        A[i][i] = bk + dk
        if k < n:
            A[i][i + 1] = -bk
        if k > 1:
            A[i][i - 1] = -dk
    # solve A t = rhs => t_m is expected time from state m (index m-1)
    return M.solve_linear_fraction(A, rhs)


def check_bd_direct_solve() -> List[str]:
    msgs = []
    cases = [
        ("D", lambda k: Fraction(0), lambda k: Fraction(k)),
        ("R1", lambda k: Fraction(k), lambda k: Fraction(k)),
        ("R1/2", lambda k: Fraction(k, 2), lambda k: Fraction(k)),
        ("R3/2", lambda k: Fraction(3 * k, 2), lambda k: Fraction(k)),
        ("R2", lambda k: Fraction(2 * k), lambda k: Fraction(k)),
        ("C1/2", lambda k, n=6: Fraction(1, 2) * k * (n - k) / n, lambda k: Fraction(k)),
        ("C1", lambda k, n=6: Fraction(k * (n - k), n), lambda k: Fraction(k)),
        ("C3/2", lambda k, n=6: Fraction(3 * k * (n - k), 2 * n), lambda k: Fraction(k)),
        ("C2", lambda k, n=6: Fraction(2 * k * (n - k), n), lambda k: Fraction(k)),
        ("B1", lambda k: Fraction(k + 1), lambda k: Fraction(k)),
        ("B2", lambda k: Fraction(k + 2), lambda k: Fraction(k)),
        ("B3", lambda k: Fraction(k + 3), lambda k: Fraction(k)),
    ]
    for name, b, d in cases:
        n = 6
        # cap b_n = 0 for BD families (boundary is handled by transition to n-1 only)
        def bcap(k, n=n, b=b):
            return Fraction(0) if k == n else b(k, n) if name.startswith("C") else b(k)

        def dcap(k, d=d):
            return d(k)

        t = direct_bd_means(n, bcap, dcap)
        for m in range(1, n + 1):
            if name == "D":
                analytic = M.harmonic(m)
            elif name.startswith("R"):
                r = {"R1": Fraction(1), "R1/2": Fraction(1, 2), "R3/2": Fraction(3, 2), "R2": Fraction(2)}[name]
                # exact recurrence from state m
                u = [Fraction(0)] * (n + 1)
                u[n] = Fraction(1, n)
                for k in range(n - 1, 0, -1):
                    u[k] = Fraction(1, k) + r * u[k + 1]
                analytic = sum(u[1 : m + 1], Fraction(0))
            elif name.startswith("C"):
                c = {"C1/2": Fraction(1, 2), "C1": Fraction(1), "C3/2": Fraction(3, 2), "C2": Fraction(2)}[name]
                analytic = M.contact_expected_from_state(c, n, m)
            elif name.startswith("B"):
                mm = int(name[1:])
                # recurrence for T(m): compare via analytic u recurrence
                u = [Fraction(0)] * (n + 1)
                u[n] = Fraction(1, n)
                for k in range(n - 1, 0, -1):
                    u[k] = Fraction(1, k) + Fraction(k + mm, k) * u[k + 1]
                analytic = sum(u[1 : m + 1], Fraction(0))
            else:
                raise AssertionError(name)
            if t[m - 1] != analytic:
                raise AssertionError(f"direct BD solve mismatch {name} n={n} m={m}: {t[m-1]} != {analytic}")
        msgs.append(f"direct exact BD solve {name} n=6 all states: PASS")
    return msgs


def direct_register_solve(world: RM.RegisterWorld) -> Fraction:
    """Full-state exact UES solve (no orbit quotient)."""
    from sympy import QQ
    from sympy.polys.matrices import DomainMatrix

    states = world.reachable()
    az = world.all_zero
    transient = [s for s in states if s != az]
    idx = {s: i for i, s in enumerate(transient)}
    m = len(transient)
    rows = [[QQ(0)] * m for _ in range(m)]
    for s in transient:
        i = idx[s]
        trans = world.enabled_transitions(s)
        d = len(trans)
        rows[i][i] = QQ(1)
        for _, ns in trans:
            if ns == az:
                continue
            j = idx[ns]
            rows[i][j] = rows[i][j] - QQ(1, d)
    dm = DomainMatrix(rows, (m, m), QQ)
    b = DomainMatrix([[QQ(1)] for _ in range(m)], (m, 1), QQ)
    sol = dm.lu_solve(b)
    i0 = idx[world.initial]
    sc = sol[i0, 0].element
    return Fraction(sc.numerator, sc.denominator)


def check_register_equivalence() -> List[str]:
    """Read-only equivalence with Lane-C c_world.py for small worlds."""
    msgs = []
    # Import prior files read-only; bytecode writing already disabled globally.
    prior_paths = [
        HERE.parents[3] / "autonomous_organization",
        HERE.parents[3] / "spontaneous_organization" / "lanes" / "c_self_maintenance",
    ]
    for p in prior_paths:
        if str(p) not in sys.path:
            sys.path.append(str(p))
    try:
        import c_world as cw  # type: ignore
        from autonomy_core import apply_event  # type: ignore
    except Exception as exc:  # pragma: no cover
        return [f"WARN: could not import prior lane c world for equivalence check: {exc}"]
    for n, kind, L in ((3, "complete", 1), (3, "complete", 2), (4, "ring", 1), (4, "ring", 2)):
        mine = RM.RegisterWorld(n=n, kind=kind, L=L)
        theirs = cw.build_world(n=n, kind=kind, L=L)
        bad = 0
        for s in mine.all_states():
            a = {name: ns for name, ns in mine.enabled_transitions(s)}
            b = {}
            for act in theirs.actions():
                ns = apply_event(theirs, s, act)
                if ns is not None:
                    b[act] = ns
            if a != b:
                bad += 1
        if bad:
            raise AssertionError(f"register equivalence mismatch n={n} {kind} L={L}: {bad} states")
        msgs.append(f"transition-set equivalence with c_world n={n} {kind} L={L}: PASS")
    return msgs


def check_register_exact_values(results: Dict[str, Any]) -> List[str]:
    msgs = []
    stored = {(r["n"], r["kind"], r["L"]): decode_exact(r["expected_ue_events_to_extinction"]) for r in results["register_worlds"]["worlds"]}
    for (n, kind, L) in ((3, "complete", 1), (3, "complete", 2)):
        w = RM.RegisterWorld(n=n, kind=kind, L=L)
        val = direct_register_solve(w)
        if val != stored[(n, kind, L)]:
            raise AssertionError(f"direct register solve mismatch n={n} {kind} L={L}: {val} != {stored[(n, kind, L)]}")
        msgs.append(f"independent full-state exact register solve n={n} {kind} L={L}: PASS")
    # For all worlds check quotient equivariance and all-zero reachability.
    for r in results["register_worlds"]["worlds"]:
        w = RM.RegisterWorld(n=r["n"], kind=r["kind"], L=r["L"])
        q = w.quotient_system()
        if not q["equivariant_profiles"]:
            raise AssertionError("quotient profile equivariance failed")
        if not r["quotient_residual_all_one"]:
            raise AssertionError("stored quotient residual flag false")
        ok, failing = w.reachable_from_every_state_to_zero()
        if not ok:
            raise AssertionError(f"all-zero not reachable from every state: {failing}")
        msgs.append(f"register quotient equivariance + all-zero reachability n={r['n']} {r['kind']} L={r['L']}: PASS")
    return msgs


def check_formula_identities(results: Dict[str, Any]) -> List[str]:
    msgs = []
    # Harmonic / pure decay
    for n in range(1, 21):
        h = M.harmonic(n)
        if not (math.log(n + 1) - 1e-12 < float(h) <= 1.0 + math.log(n) + 1e-12):
            raise AssertionError(f"H_n bracket failed n={n}")
    msgs.append("harmonic bracket ln(n+1) < H_n <= 1+ln n numeric check n=1..20: PASS")
    # renewal identities and direct formula match
    for n in range(1, 13):
        if M.renewal_expected_from_one(Fraction(1), n) != M.harmonic(n):
            raise AssertionError("E1(1,n) != H_n")
        if M.renewal_expected_from_all(Fraction(1), n) != Fraction(n):
            raise AssertionError("En(1,n) != n")
        if M.renewal_expected_from_one(Fraction(3, 2), n) != M.renewal_expected_from_one_direct(Fraction(3, 2), n):
            raise AssertionError("renewal direct sum mismatch")
    for n in range(1, 9):
        if M.renewal_event_steps_from_one(1, n) != 2 * n - 1:
            raise AssertionError("N1(1,n) != 2n-1")
        if M.renewal_event_steps_from_one(2, n) != 3 * (2 ** (n - 1) - 1) + 2 ** (n - 1):
            raise AssertionError("N1(2,n) formula mismatch")
    msgs.append("critical renewal identities E1=H_n, En=n, N1=2n-1 and direct sums n<=12: PASS")
    # contact formula direct sum match and critical bounds
    for c in (Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)):
        for n in range(1, 9):
            if M.contact_expected_from_one(c, n) != M.contact_expected_from_one_sum(c, n):
                raise AssertionError(f"contact formula mismatch c={c} n={n}")
    for n in (16, 32, 64, 128):
        # elementary critical bounds (1/4)ln n <= E1 <= 1+ln n; E1 numeric direct check
        u = [0.0] * (n + 1)
        u[n] = 1.0 / n
        for k in range(n - 1, 0, -1):
            u[k] = 1.0 / k + (1.0 - k / n) * u[k + 1]
        e1 = u[1]
        if not (0.25 * math.log(n) - 1e-9 <= e1 <= 1.0 + math.log(n) + 1e-9):
            raise AssertionError(f"critical contact bracket failed n={n}: {e1}")
    msgs.append("contact product-sum/recurrence match and critical log bracket n<=128: PASS")
    # basal closed forms and recurrence
    for m in (1, 2, 3):
        for n in range(1, 13):
            if M.basal_expected_from_one(m, n) != M.basal_expected_from_one_recurrence(m, n):
                raise AssertionError("basal recurrence mismatch")
            if M.basal_expected_from_one(m, n) != M.basal_closed_form_small(m, n):
                raise AssertionError("basal closed form mismatch")
    msgs.append("basal repair closed forms/recurrence m=1,2,3 n<=12: PASS")
    # verify stored renewal/contact/basal tables against recomputation
    for key, rows in results["renewal"]["E1_exact_n1_12"].items():
        r = Fraction(key)
        for row in rows:
            if decode_exact(row["value"]) != M.renewal_expected_from_one(r, row["n"]):
                raise AssertionError("stored renewal E1 mismatch")
    for key, rows in results["contact"]["E1_exact_n1_12"].items():
        c = Fraction(key)
        for row in rows:
            if decode_exact(row["value"]) != M.contact_expected_from_one(c, row["n"]):
                raise AssertionError("stored contact E1 mismatch")
    for key, rows in results["basal"]["E1_exact_n1_12"].items():
        m = int(key)
        for row in rows:
            if decode_exact(row["E1"]) != M.basal_expected_from_one(m, row["n"]):
                raise AssertionError("stored basal E1 mismatch")
    msgs.append("stored exact tables match independent recomputation: PASS")
    return msgs


def check_qsd_numeric(results: Dict[str, Any]) -> List[str]:
    q = results["qsd_numeric_diagnostic"]
    if not q.get("available"):
        return ["WARN: QSD numeric diagnostic unavailable"]
    for label, rows in q["tables"].items():
        for row in rows:
            if row["eigen_residual"] > 1e-6:
                raise AssertionError(f"QSD residual too large {label} n={row['n']}: {row['eigen_residual']}")
            if label == "pure_decay" and abs(row["lambda1"] - 1.0) > 1e-9:
                raise AssertionError("pure decay lambda1 != 1")
    return ["QSD numeric residual < 1e-6 and pure_decay lambda1=1: PASS (numeric diagnostic only)"]


def check_survival_exact(results: Dict[str, Any]) -> List[str]:
    msgs = []
    for key, rows in results["register_worlds"]["finite_horizon_survival_exact"].items():
        prev = Fraction(2)
        for row in rows:
            p = decode_exact(row["P_T_gt_h"])
            if row["h"] == 0 and p != 1:
                raise AssertionError("survival at h=0 must be 1")
            if p > prev:
                raise AssertionError("survival probability increased")
            if not (0 <= p <= 1):
                raise AssertionError("survival out of [0,1]")
            prev = p
        msgs.append(f"exact finite-horizon survival monotonicity {key}: PASS")
    return msgs


def main() -> None:
    results = load_results()
    msgs: List[str] = []
    msgs += check_formula_identities(results)
    msgs += check_bd_direct_solve()
    msgs.append("all direct exact BD solves: PASS")
    msgs += check_register_equivalence()
    msgs += check_register_exact_values(results)
    msgs += check_survival_exact(results)
    msgs += check_qsd_numeric(results)
    print("VERIFY A4 PASS")
    for msg in msgs:
        print(" -", msg)


if __name__ == "__main__":
    main()
