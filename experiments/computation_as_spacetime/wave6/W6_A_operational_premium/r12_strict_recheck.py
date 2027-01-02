"""Side recheck: re-run Wave-5 R12's two exhaustive boxes under the strict
functional-chart semantics (rho functional on state pairs), to check whether
R12's reported premium-zero conclusions survive the functionality correction.

Loads R12 experiment.py read-only and monkey-patches its verify at runtime; no
prior file is modified.  Run from the repository root:

    python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/r12_strict_recheck.py
"""
from __future__ import annotations

from collections import deque
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
R12_PATH = ROOT / "experiments" / "computation_as_spacetime" / "wave5" / \
    "R12_operational_factorization" / "experiment.py"


def strict_verify(spec, supps, trans, lossless):
    """R12-compatible strict verifier (adds pair-level functionality)."""
    seen = {(spec.q0, 0, 0)}
    pair_q = {(0, 0): spec.q0}
    dq = deque(seen)
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            return None
        for a in range(spec.A):
            r0 = bool(X0 & _en_mask(spec, a))
            r1 = bool(X1 & _en_mask(spec, a))
            if (r0 and r1) != bool((spec.masks[q] >> a) & 1):
                return None
            if (spec.masks[q] >> a) & 1:
                k0, k1 = (0, s0, a), (1, s1, a)
                if k0 not in trans or k1 not in trans:
                    return None
                n0, n1 = trans[k0], trans[k1]
                nq = spec.step[q][a]
                if not ((supps[0][n0] >> nq) & 1 and (supps[1][n1] >> nq) & 1):
                    return None
                if (n0, n1) in pair_q and pair_q[(n0, n1)] != nq:
                    return None
                pair_q[(n0, n1)] = nq
                st = (nq, n0, n1)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    for q in range(spec.R):
        Aq = {st for st, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {st for st, Y in enumerate(supps[1]) if (Y >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        if {a for a, b in Eq} != Aq or {b for a, b in Eq} != Bq:
            return None
        if lossless and Eq != {(a, b) for a in Aq for b in Bq}:
            return None
    return seen


def _en_mask(spec, a):
    b = 0
    for q in range(spec.R):
        if (spec.masks[q] >> a) & 1:
            b |= 1 << q
    return b


def main():
    sp = importlib.util.spec_from_file_location("r12_experiment", R12_PATH)
    r12 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(r12)
    r12.verify = strict_verify
    r3 = r12.box_R3_A1_all_outputs()
    r4 = r12.box_R4_grid_A1()
    out = {
        "R3_strict": {
            "n_specs": r3["n_specs"],
            "n_feasible": r3["n_feasible"],
            "premium_peak_distribution": r3["premium_peak_distribution"],
            "premium_total_distribution": r3["premium_total_distribution"],
            "max_raw_join_loss": r3["max_raw_join_loss"],
        },
        "R4_grid_strict": {
            "n_specs": r4["n_specs"],
            "n_feasible": r4["n_feasible"],
            "premium_peak_distribution": r4["premium_peak_distribution"],
            "premium_total_distribution": r4["premium_total_distribution"],
            "max_raw_join_loss": r4["max_raw_join_loss"],
        },
        "matches_R12_committed": (
            r3["n_specs"] == 576 and r3["n_feasible"] == 72
            and r3["premium_peak_distribution"] == {"0": 72}
            and r4["n_specs"] == 256 and r4["n_feasible"] == 24
            and r4["premium_peak_distribution"] == {"0": 24}
        ),
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0 if out["matches_R12_committed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
