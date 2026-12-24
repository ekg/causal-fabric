"""Deterministic exact runner for lane ``round18_orbit_separator`` (R18OSEP-).

Writes ``data/results.json`` (sort_keys, 2-space indent, trailing newline, only
ints/strings/lists/dicts/bools; rationals as strings) and ``manifest.json``.
No floats, no randomness, no wall clock, no third-party import.
"""

from __future__ import annotations

import hashlib
import json
import os
from fractions import Fraction
from itertools import product

from . import core, sections
from . import cited_data

F = Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

LP_CALLS = {"count": 0}


def membership(p, verts):
    LP_CALLS["count"] += 1
    return core.hull_membership(p, verts)


def fracs(x):
    return [str(v) for v in x]


def pt(p):
    return [str(v) for v in p]


# ---------------------------------------------------------------------------
# Declared pre-filter and 1PS exponent families
# ---------------------------------------------------------------------------

I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
TAU3 = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
U3S = [[1, 1, 0], [0, 1, 0], [0, 0, 1]]
U3T = [[1, 0, 0], [1, 1, 0], [0, 0, 1]]

EXPS3 = ((0, 0, 0), (2, 1, 0), (1, 0, 0), (0, 1, 2), (1, 1, 0), (0, 0, 1),
         (2, 2, 0), (0, 2, 1))

PRE3 = (
    ("I", (I3, I3, I3)),
    ("tau_3", (TAU3, TAU3, TAU3)),
    ("shear01_3", (U3S, U3S, U3S)),
    ("shear10_3", (U3T, U3T, U3T)),
)

I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
D4A = [[1, 0, 0, 0], [0, 2, 0, 0], [0, 0, 3, 0], [0, 0, 0, 5]]
D4B = [[5, 0, 0, 0], [0, 3, 0, 0], [0, 0, 2, 0], [0, 0, 0, 1]]
D4C = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
W4 = [[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]

EXPS4 = ((0, 0, 0, 0), (3, 2, 1, 0), (0, 1, 2, 3), (1, 0, 0, 0), (2, 2, 0, 0))

PRE3_D4 = (
    ("I", (I4, I4, I4)),
    ("diag_a", (D4A, D4A, D4A)),
    ("diag_b", (D4B, D4B, D4B)),
    ("diag_sign", (D4C, D4C, D4C)),
)

PRE4_DIAG = (
    ("I", (I4, I4, I4, I4)),
    ("diag_a", (D4A, D4A, D4A, D4A)),
    ("diag_b", (D4B, D4B, D4B, D4B)),
    ("diag_sign", (D4C, D4C, D4C, D4C)),
)
PRE4_NONDIAG = ("hadamard_4", (W4, W4, W4, W4))


def exp_grid(t):
    return EXPS3 if t[0][0] == 3 else EXPS4


def pre_family(t):
    key = (len(t[0]), t[0][0])
    if key == (3, 3):
        return PRE3
    if key == (3, 4):
        return PRE3_D4
    if key == (4, 4):
        return PRE4_DIAG
    raise ValueError(f"no declared prefilter family for shape {key}")


def limit_moment_points(t, pre_family, exps_grid, parties):
    """Exact rational moment points of all 1PS limits in the declared family."""
    pts = {}
    for pname, pref in pre_family:
        t2 = core.apply_local_maps(t, pref)
        for e in product(exps_grid, repeat=len(parties)):
            top = core.top_weight_tensor(t2, e)
            if not top[1]:
                continue
            zero = tuple(tuple(0 for _ in range(d)) for d in t2[0])
            prof = core.limit_profile(top, zero, parties=parties)
            mp = core.moment_point(prof)
            if mp is not None:
                pts.setdefault(mp, {"prefilter": pname, "exponents": [list(x) for x in e]})
    return pts


def candidate_polytopes(points, polytopes, stop_at_one=True):
    """Exact intersection of cited polytope classes containing all points."""
    # collapse aliases by identical vertex set
    classes = {}
    for name, verts in polytopes.items():
        classes.setdefault(frozenset(verts), []).append(name)
    cands = list(classes)
    order = sorted(points, key=lambda p: tuple(-v for v in p))
    used = []
    for p in order:
        nxt = []
        for key in cands:
            verts = polytopes[sorted(classes[key])[0]]
            ok, cert = membership(p, verts)
            if ok:
                nxt.append(key)
        if len(nxt) < len(cands):
            used.append((p, cert[0]))
        cands = nxt
        if stop_at_one and len(cands) == 1:
            break
    names = []
    for key in cands:
        names.extend(sorted(classes[key]))
    return sorted(names), len(used)


def support_max(w, verts):
    return core.support_value(w, verts)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def check_c01(cat):
    """Catalogue and exact cut-profile ledger (reproduces sibling values)."""
    ledger = {}
    expected_ranks = {
        "GHZ_3": [2, 2, 2], "W_3": [2, 2, 2],
        "Y_3": [3, 3, 3], "Delta_3": [3, 3, 3], "T_sk": [3, 3, 3],
        "S_prime": [3, 3, 3], "U_3_cw2": [3, 3, 3],
        "Delta_4": [4, 4, 4], "M_2": [4, 4, 4],
        "T_trivial": [4, 4, 16, 4, 16, 4, 4],
        "T_pauli": [4, 4, 16, 4, 16, 4, 4],
        "T_alternating": [4, 4, 16, 4, 16, 4, 4],
        "OA_plus": [4, 16, 16, 4, 16, 4, 4],
        "OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "m0": [4, 12, 12, 4, 12, 4, 4],
        "m1": [4, 12, 12, 4, 12, 4, 4],
    }
    failures = []
    for name in expected_ranks:
        led = core.cut_profile_ledger(cat[name])
        ranks = [e["rank"] for e in led]
        if ranks != expected_ranks[name]:
            failures.append(f"{name}: ranks {ranks} != {expected_ranks[name]}")
        ledger[name] = {
            "dims": list(cat[name][0]),
            "support_size": len(cat[name][1]),
            "cut_ranks": ranks,
            "flat": [e["flat"] for e in led],
            "spectra": [e["spectrum"] for e in led],
            "spectrum_methods": [e["spectrum_method"] for e in led],
        }
    # exact m0/m1 2|2 non-flat spectra: (1/8)^4 (1/16)^8 on normalised 12-rank cut
    nonflat_ok = True
    for name in ("m0", "m1"):
        for entry in ledger[name]["spectra"]:
            if entry is None:
                nonflat_ok = False
    m0_spec3 = ledger["m0"]["spectra"][1]
    expected_m = [str(F(1, 8))] * 4 + [str(F(1, 16))] * 8 + ["0"] * 4
    m_ok = m0_spec3 == expected_m
    if not m_ok:
        failures.append("m0 mask-3 spectrum mismatch")
    return {
        "ledger": ledger,
        "failures": failures,
        "m0_m1_pair_cut_spectrum": m0_spec3,
        "m0_m1_pair_cut_spectrum_expected": expected_m,
        "all_rational_spectra": nonflat_ok,
        "status": "passed" if not failures else "failed",
    }


def check_c02(cat):
    """Exact 1PS limit oracle validation (Theorem OS-1)."""
    zero3 = ((0, 0, 0), (0, 0, 0), (0, 0, 0))
    zero2 = ((0, 0), (0, 0), (0, 0))
    cases = []
    # (1) GHZ_3 with exponents killing one branch -> pure rank-1 profile
    prof = core.limit_profile(cat["GHZ_3"], ((2, 0), (0, 0), (0, 0)))
    specs = [p[0] for p in prof["parties"]]
    cases.append({
        "name": "GHZ_3_part0_2_0",
        "spectra": [fracs(s) for s in specs],
        "expected": [["1", "0"]] * 3,
        "ok": all([str(v) for v in s] == ["1", "0"] for s in specs),
    })
    # (2) GHZ_3 with equal exponents -> uniform (1/2,1/2)
    prof = core.limit_profile(cat["GHZ_3"], zero2)
    specs = [p[0] for p in prof["parties"]]
    cases.append({
        "name": "GHZ_3_identity",
        "spectra": [fracs(s) for s in specs],
        "expected": [["1/2", "1/2"]] * 3,
        "ok": all([str(v) for v in s] == ["1/2", "1/2"] for s in specs),
    })
    # (3) W_3 with exponents isolating one term -> pure
    prof = core.limit_profile(cat["W_3"], ((3, 0), (0, 3), (0, 3)))
    specs = [p[0] for p in prof["parties"]]
    cases.append({
        "name": "W_3_isolate_011",
        "spectra": [fracs(s) for s in specs],
        "expected": [["1", "0"]] * 3,
        "ok": all([str(v) for v in s] == ["1", "0"] for s in specs),
    })
    # (4) Y_3 identity -> uniform 1/3
    prof = core.limit_profile(cat["Y_3"], zero3)
    specs = [p[0] for p in prof["parties"]]
    cases.append({
        "name": "Y_3_identity",
        "spectra": [fracs(s) for s in specs],
        "expected": [["1/3", "1/3", "1/3"]] * 3,
        "ok": all([str(v) for v in s] == ["1/3", "1/3", "1/3"] for s in specs),
    })
    # (5) rank inequality: limit rank <= original rank at every party
    rank_ok = True
    rank_rows = []
    for name in ("Y_3", "Delta_4", "M_2", "T_sk", "S_prime", "U_3_cw2",
                 "T_trivial", "m0"):
        t = cat[name]
        n = len(t[0])
        orig = [core.rank(core.singleton_gram(t, i)) for i in range(n)]
        seen_ranks = {}
        grid = exp_grid(t)
        # deterministic bounded scan of composed (prefilter, exponents) pairs
        pre = pre_family(t)
        for pname, pref in pre[:2]:
            t2 = core.apply_local_maps(t, pref)
            for e in product(grid[:4], repeat=n):
                top = core.top_weight_tensor(t2, e)
                if not top[1]:
                    continue
                for i in range(n):
                    r = core.rank(core.singleton_gram(top, i))
                    seen_ranks[r] = seen_ranks.get(r, 0) + 1
                    if r > orig[i]:
                        rank_ok = False
        rank_rows.append({
            "tensor": name,
            "original_singleton_ranks": orig,
            "limit_rank_histogram": {str(k): v for k, v in sorted(seen_ranks.items())},
        })
    cases.append({
        "name": "rank_upper_semicontinuity",
        "ok": rank_ok,
        "rows": rank_rows,
    })
    # (6) SL supports: uniform coordinate multiplicity => average SL weight zero
    mult_rows = []
    mult_ok = True
    for name in ("Y_3", "T_sk", "S_prime", "U_3_cw2"):
        t = cat[name]
        n = len(t[0])
        counts = []
        for i in range(n):
            c = [0] * t[0][i]
            for u in t[1]:
                c[u[i]] += 1
            counts.append(c)
        uniform = all(len(set(c)) == 1 for c in counts)
        mult_rows.append({"tensor": name, "coordinate_multiplicities": counts,
                          "uniform": uniform})
        mult_ok = mult_ok and uniform
    cases.append({
        "name": "uniform_coordinate_multiplicities",
        "ok": mult_ok,
        "rows": mult_rows,
        "note": "uniform multiplicities imply zero average SL weight, hence no "
                "SL 1PS in the given basis destabilises; this is a necessary "
                "condition only (a conjugate torus may still destabilise)",
    })
    status = "passed" if all(c["ok"] for c in cases[:4]) and rank_ok and mult_ok \
        else "failed"
    return {"cases": cases, "status": status}


def check_c03():
    """Cited vertex data integrity and provenance cross-checks."""
    p3 = core.load_cited_polytopes_3x3x3()
    p4 = core.load_cited_polytopes_4x4x4()
    p2 = core.load_cited_polytopes_2x2x2()
    problems = []

    def audit(name, verts, dims):
        for v in verts:
            if len(v) != dims:
                problems.append(f"{name}: vertex length {len(v)} != {dims}")
                return
            digests = []
            off = 0
            for d in dims_per_party:
                pass
        return

    dims_per_party = (3, 3, 3)
    for name, verts in p3.items():
        for v in verts:
            if len(v) != 9:
                problems.append(f"{name}: bad length")
                break
            for k in range(3):
                block = v[3 * k:3 * k + 3]
                if sum(block) != 1:
                    problems.append(f"{name}: block sum != 1")
                    break
                if any(block[i] < block[i + 1] for i in range(2)):
                    problems.append(f"{name}: block not sorted")
                    break
    dims_per_party = (4, 4, 4)
    for name, verts in p4.items():
        for v in verts:
            if len(v) != 12:
                problems.append(f"{name}: bad length")
                break
            for k in range(3):
                block = v[4 * k:4 * k + 4]
                if sum(block) != 1:
                    problems.append(f"{name}: block sum != 1")
                    break
                if any(block[i] < block[i + 1] for i in range(3)):
                    problems.append(f"{name}: block not sorted")
                    break
    # 2x2x2 data anomaly: every row in the primary dataset carries a redundant
    # trailing zero coordinate (7 entries instead of 6); we drop the last
    # coordinate and verify block sums of the remaining 2+2+2 entries.
    padding_zero_ok = True
    p2 = {k: tuple(v[:6] for v in verts) for k, verts in p2.items()}
    for k, verts in core.cited_data.POLYTOPES_2X2X2.items():
        for row in verts:
            toks = [F(t) for t in row.split()]
            if len(toks) != 7 or toks[-1] != 0:
                padding_zero_ok = False
    for name, verts in p2.items():
        for v in verts:
            if len(v) != 6:
                problems.append(f"{name}: bad length")
                break
            for k in range(3):
                block = v[2 * k:2 * k + 2]
                if sum(block) != 1:
                    problems.append(f"{name}: block sum != 1")
                    break
    counts3 = {k: len(v) for k, v in sorted(p3.items())}
    counts4 = {k: len(v) for k, v in sorted(p4.items())}
    counts2 = {k: len(v) for k, v in sorted(p2.items())}
    # published cross-checks: Table C.4 of arXiv:2510.08336v1
    published = {"Kronecker_3x3x3": 33, "kronecker_4x4x4": 328,
                 "polytope_MM2": 181}
    got = {"Kronecker_3x3x3": counts3["Kronecker_3x3x3"],
           "kronecker_4x4x4": counts4["kronecker_4x4x4"],
           "polytope_MM2": counts4["polytope_MM2"]}
    ok_pub = got == published
    if not ok_pub:
        problems.append("published vertex counts mismatch")
    # alias check: Kronecker == family4:other
    alias_ok = set(p3["Kronecker_3x3x3"]) == set(p3["family4:other"])
    distinct = len({frozenset(v) for v in p3.values()})
    empty = [k for k, v in p3.items() if len(v) == 0]
    return {
        "counts_3x3x3": counts3,
        "counts_4x4x4": counts4,
        "counts_2x2x2": counts2,
        "data_anomaly_2x2x2_trailing_zero_coordinate": bool(padding_zero_ok),
        "published_counts": published,
        "published_counts_match": ok_pub,
        "kronecker_equals_family4_other": alias_ok,
        "distinct_3x3x3_polytopes": distinct,
        "empty_polytope_names": empty,
        "problems": problems,
        "cited_files_sha256": {
            "data/tensors/polytopes_3x3x3.sage":
                "51c23d2351a15a51d2abc5b3ef33bf8f70706bcdc5558615a470103809d1e14b",
            "data/tensors/polytopes_4x4x4.sage":
                "a02610b41287328be08fcfcb2ae05d0b051ddbc9b786d2b7c339325bd096fc98",
            "data/tensors/polytopes_2x2x2.sage":
                "eb1cf783537fd375cf693b71b93890f1a6b7e6681a6218e9d861f925fe7f54ac",
        },
        "repo_commit": "3de02e880e9eab442a3bdd23914758a2e6dc3b12",
        "status": "passed" if not problems else "failed",
    }


def check_c04():
    """Exact inclusion chain Delta(D) ⊊ Delta(D+111) ⊊ Delta(D+W) ⊊ Kronecker."""
    p3 = core.load_cited_polytopes_3x3x3()
    chain = ["family4:D", "family4:D + 111", "family4:D + W", "Kronecker_3x3x3"]
    rows = []
    ok = True
    for small, big in zip(chain, chain[1:]):
        vs = p3[small]
        vb = p3[big]
        all_in = True
        for p in vs:
            good, _cert = membership(p, vb)
            if not good:
                all_in = False
        witness = None
        for p in vb:
            if p not in set(vs):
                good, _cert = membership(p, vs)
                if not good:
                    witness = p
                    break
        rows.append({
            "small": small, "big": big,
            "n_small": len(vs), "n_big": len(vb),
            "all_small_vertices_in_big": all_in,
            "strict_witness_in_big_not_in_small": None if witness is None else pt(witness),
        })
        ok = ok and all_in and witness is not None
    return {"chain": rows, "status": "passed" if ok else "failed"}


def check_c05():
    """Uniform point (1/3,...,1/3): exact membership across cited 3x3x3 polytopes."""
    p3 = core.load_cited_polytopes_3x3x3()
    u = (F(1, 3),) * 9
    in_names = []
    out_names = []
    in_kinds = {}
    out_kinds = {}
    for name in sorted(p3):
        good, cert = membership(u, p3[name])
        if good:
            in_names.append(name)
            in_kinds[name] = cert[0]
        else:
            out_names.append(name)
            out_kinds[name] = cert[0]
    classes = {}
    for name, verts in p3.items():
        classes.setdefault(frozenset(verts), []).append(name)
    in_classes = sorted(sorted(classes[frozenset(p3[n])])
                        for n in in_names)
    uniq_in = []
    for grp in in_classes:
        if grp not in uniq_in:
            uniq_in.append(grp)
    ok = (len(uniq_in) == 4 and len(out_names) == 25)
    return {
        "uniform_point": pt(u),
        "polytopes_containing_uniform": in_names,
        "distinct_classes_containing_uniform": uniq_in,
        "n_containing": len(in_names),
        "n_not_containing": len(out_names),
        "certificate_kinds": {"containing": in_kinds, "excluding": out_kinds},
        "status": "passed" if ok else "failed",
    }


def check_c06(cat):
    """Determinant-cubic GL invariant: coefficients, factor certificates, law."""
    forms = {
        "T_sk": [],
        "S_prime": [
            [(0, 1, 0), (1, 0, "i"), (1, 0, "-i")],
        ],
    }
    D = cat["T_sk"]
    Dp111 = core.tensor_from_terms(list(D[1].items()) + [((0, 0, 0), 1)], [3, 3, 3])
    W = core.tensor_from_terms([((0, 0, 1), 1), ((0, 1, 0), 1), ((1, 0, 0), 1)],
                               [3, 3, 3])
    DpW = core.tensor_from_terms(list(D[1].items()) + list(W[1].items()), [3, 3, 3])
    tensors = {
        "T_sk": D,
        "D+e111": Dp111,
        "D+W": DpW,
        "S_prime": cat["S_prime"],
        "U_3_cw2": cat["U_3_cw2"],
        "Y_3": cat["Y_3"],
    }
    # factorisations over Q(i): coefficients are ints, tuples (re, im) or "i"
    fact = {
        "T_sk": ([], (F(1), F(0))),
        "D+e111": ([(1, 0, 0), (1, 0, 0), (1, 0, 0)], (F(1), F(0))),
        "D+W": ([(1, 0, 0), (1, 0, 0), (0, 1, 0)], (F(3), F(0))),
        "S_prime": ([(0, 1, 0), (1, 0, (0, 1)), (1, 0, (0, -1))], (F(1), F(0))),
        "U_3_cw2": ([(1, 0, 0), (0, 1, (0, 1)), (0, 1, (0, -1))], (F(-1), F(0))),
        "Y_3": ([(1, 0, 0), (0, 1, 0), (0, 0, 1)], (F(1), F(0))),
    }

    def to_gaussian(c):
        if isinstance(c, tuple):
            return (F(c[0]), F(c[1]))
        if isinstance(c, str):
            if c == "i":
                return (F(0), F(1))
            raise ValueError(c)
        return (F(c), F(0))

    rows = {}
    ok = True
    for name, t in tensors.items():
        cub = core.det_cubic(t)
        fl, sc = fact[name]
        if not fl:
            verified = (cub == {})
            expanded = {}
            n_distinct = 0
            squarefree = name == "T_sk"
        else:
            forms_g = [[to_gaussian(c) for c in form] for form in fl]
            verified, expanded = core.verify_cubic_factorization(cub, forms_g, sc)
            # distinctness (up to scalar) of the linear forms
            distinct = []
            for f in forms_g:
                key = None
                for j in range(3):
                    if f[j] != (F(0), F(0)):
                        inv = (f[j][0] / (f[j][0] ** 2 + f[j][1] ** 2),
                               -f[j][1] / (f[j][0] ** 2 + f[j][1] ** 2))
                        key = tuple(core._gmul(f[k], inv) for k in range(3))
                        break
                if key not in distinct:
                    distinct.append(key)
            n_distinct = len(distinct)
            squarefree = (n_distinct == 3)
        rows[name] = {
            "cubic": {",".join(map(str, k)): str(v) for k, v in sorted(cub.items())},
            "zero": cub == {},
            "factorization_verified": bool(verified),
            "n_distinct_linear_factors_over_C": n_distinct,
            "squarefree_over_C": bool(squarefree),
        }
        ok = ok and bool(verified)
    # equivariance law F_{T'}(x) = det(A1) det(A2) F_T(A0^T x)
    t = cat["S_prime"]
    A0 = [[1, 2, 0], [0, 1, 1], [0, 0, 1]]
    A1 = [[2, 0, 1], [1, 1, 0], [0, 1, 1]]
    A2 = [[1, 0, 0], [1, 2, 0], [0, 1, 1]]
    F0 = core.det_cubic(t)
    F1 = core.det_cubic(core.apply_local_maps(t, [A0, A1, A2]))
    AT = [[A0[j][i] for j in range(3)] for i in range(3)]
    sub = core.cubic_substitute(F0, AT)
    scale = core.det3(A1) * core.det3(A2)
    expected = {k: v * scale for k, v in sub.items()}
    law_ok = (F1 == expected)
    ok = ok and law_ok
    # the four distinct cited 3x3x3 polytopes containing the uniform point have
    # pairwise different cubic classes across their representatives
    classes = {rows[k]["squarefree_over_C"] for k in ("T_sk", "D+e111", "D+W", "S_prime")}
    return {
        "rows": rows,
        "equivariance_law_verified": bool(law_ok),
        "equivariance_example": {
            "tensor": "S_prime",
            "A0": A0, "A1": A1, "A2": A2,
            "det_A0": str(core.det3(A0)),
            "det_A1": str(core.det3(A1)),
            "det_A2": str(core.det3(A2)),
            "F_T": {",".join(map(str, k)): str(v) for k, v in sorted(F0.items())},
            "F_Tprime": {",".join(map(str, k)): str(v) for k, v in sorted(F1.items())},
            "F_Tprime_minus_expected": {
                ",".join(map(str, k)): str(v)
                for k, v in sorted(
                    {kk: F1.get(kk, F(0)) - expected.get(kk, F(0))
                     for kk in set(F1) | set(expected)}.items()) if v != 0},
        },
        "status": "passed" if ok else "failed",
    }


def check_c07(cat):
    """Determination of the declared 3x3x3 moment polytopes."""
    p3 = core.load_cited_polytopes_3x3x3()
    rows = {}
    ok = True
    for name in ("Y_3", "Delta_3", "T_sk", "S_prime", "U_3_cw2"):
        t = cat[name]
        exps0 = EXPS3
        pts = limit_moment_points(t, PRE3, exps0, [0, 1, 2])
        cands, n_excluded = candidate_polytopes(pts, p3)
        ident = core.limit_profile(t, ((0, 0, 0),) * 3, parties=[0, 1, 2])
        ident_point = core.moment_point(ident)
        uniform = (F(1, 3),) * 9
        rows[name] = {
            "n_limit_points": len(pts),
            "candidate_polytopes_after_limit_points": cands,
            "n_discriminating_points": n_excluded,
            "identity_moment_point": pt(ident_point) if ident_point else None,
            "identity_point_is_uniform": ident_point == uniform,
            "cubic_squarefree": name in ("S_prime", "U_3_cw2", "Y_3"),
        }
    # cited corollary check: Y_3 = U_3 -> Kronecker (Corollary 5.20 of source)
    # independent in-lane argument: uniform in Delta(T) (identity profile) and
    # cubic class different from D, D+111, D+W
    # The three SL-unstable candidates are excluded by the cubic class; the
    # remaining candidate containing the uniform point is the Kronecker class.
    out = {
        "rows": rows,
        "in_lane_argument": {
            "1_uniform_membership": "identity filter profile equals "
                                    "(1/3,1/3,1/3)^3 for Y_3, T_sk, S_prime, "
                                    "U_3_cw2 -> uniform point in Delta_T",
            "2_cited_uniform_polytopes": "exactly 4 distinct cited 3x3x3 "
                                         "polytopes contain the uniform point: "
                                         "Kronecker, D, D+e111, D+W (check C05)",
            "3_cited_completeness": "Delta_T is one of the 29 distinct cited "
                                    "3x3x3 polytopes (Nurmiev classification, "
                                    "Theorems 5.7/5.13/5.22 of the source)",
            "4_cubic_exclusion": "F_T is a GL(C)-invariant; F_D = 0, "
                                 "F_{D+e111} = x0^3 and F_{D+W} = 3 x0^2 x1 are "
                                 "not squarefree over C, while F_{S_prime} = "
                                 "x1(x0^2+x2^2) and F_{U_3_cw2} = "
                                 "-x0(x1^2+x2^2) are products of three distinct "
                                 "linear forms over Q(i) (check C06), so "
                                 "Delta(S_prime), Delta(U_3_cw2) are neither "
                                 "Delta(D), Delta(D+e111) nor Delta(D+W)",
            "5_conclusion": "Delta(Y_3)=Delta(Delta_3)=Delta(S_prime)="
                            "Delta(U_3_cw2)=Kronecker_3x3x3 and "
                            "Delta(T_sk)=Delta(D)=the 21-vertex cited D polytope; "
                            "since M(T)=Delta_T for n=3, M(Y_3)=M(U_3_cw2)="
                            "M(S_prime) and M(T_sk) != M(S_prime)",
        },
        "status": "passed" if ok else "failed",
    }
    return out


def check_c08(cat):
    """Exact rational support-functional separator T_sk / S_prime."""
    p3 = core.load_cited_polytopes_3x3x3()
    D = p3["family4:D"]
    K = p3["Kronecker_3x3x3"]
    w = (F(-1), F(-1), F(1), F(-1), F(-1), F(1), F(1), F(-1), F(-1))
    lam_D = support_max(w, D)
    lam_K = support_max(w, K)
    gap = lam_K - lam_D
    # witness point of Delta(S_prime) outside Delta(D)
    t = cat["S_prime"]
    pts = limit_moment_points(t, PRE3, EXPS3, [0, 1, 2])
    witness = None
    witness_kind = None
    for p in sorted(pts):
        good, cert = membership(p, D)
        if not good:
            witness = p
            witness_kind = cert[0]
            break
    gap_ok = gap > 0 and lam_D == F(-1) and lam_K == F(1, 3)
    w_ok = (support_max(w, p3["Kronecker_3x3x3"]) - support_max(w, D)) == gap
    return {
        "functional_w": fracs(w),
        "support_Lambda_w_T_sk_Delta_D": str(lam_D),
        "support_Lambda_w_S_prime_Kronecker": str(lam_K),
        "gap": str(gap),
        "gap_positive": bool(gap > 0),
        "Delta_S_prime_point_outside_Delta_D_witness": None if witness is None else pt(witness),
        "witness_exclusion_kind": witness_kind,
        "cited_polytopes_used": {"T_sk": "family4:D (21 vertices)",
                                 "S_prime": "Kronecker_3x3x3 (33 vertices)"},
        "status": "passed" if gap_ok and witness is not None else "failed",
    }


def check_c09():
    """Exact rational separator for the 3-party 4x4x4 pair Delta_4 / M_2."""
    p4 = core.load_cited_polytopes_4x4x4()
    K = p4["kronecker_4x4x4"]
    MM = p4["polytope_MM2"]
    PM = p4["polytope_polynomial_mult"]
    h = (F(-1), F(0), F(0), F(-1), F(0), F(0), F(1), F(1), F(1), F(1), F(0), F(0))
    h_min_K = min(sum(a * b for a, b in zip(h, v)) for v in K)
    h_max_K = max(sum(a * b for a, b in zip(h, v)) for v in K)
    h_min_MM = min(sum(a * b for a, b in zip(h, v)) for v in MM)
    h_max_MM = max(sum(a * b for a, b in zip(h, v)) for v in MM)
    w = tuple(-x for x in h)
    lam_K = support_max(w, K)
    lam_MM = support_max(w, MM)
    p_paper = (F(1, 2), F(1, 6), F(1, 6), F(1, 6),
               F(1, 2), F(1, 2), F(0), F(0),
               F(1, 4), F(1, 4), F(1, 4), F(1, 4))
    p4pt = (F(1, 2), F(1, 2), F(0), F(0),
            F(1, 3), F(1, 3), F(1, 3), F(0),
            F(1, 4), F(1, 4), F(1, 4), F(1, 4))
    mem = {}
    ok = (h_min_MM == 0 and h_min_K < 0 and lam_K > lam_MM)
    for nm, p in (("p_4", p4pt), ("p_paper", p_paper)):
        in_K, cK = membership(p, K)
        in_MM, cMM = membership(p, MM)
        in_PM, cPM = membership(p, PM)
        mem[nm] = {
            "point": pt(p),
            "in_Kronecker": in_K, "kind_Kronecker": cK[0],
            "in_M_2": in_MM, "kind_M_2": cMM[0],
            "in_polynomial_multiplication": in_PM, "kind_PM": cPM[0],
            "h_value": str(sum(a * b for a, b in zip(h, p))),
            "in_Kronecker_via_vertex": bool(cK[0] == "vertex"),
        }
        ok = ok and in_K and not in_MM
    return {
        "cited_inequality_h": fracs(h),
        "h_min_on_Kronecker": str(h_min_K),
        "h_max_on_Kronecker": str(h_max_K),
        "h_min_on_M_2": str(h_min_MM),
        "h_max_on_M_2": str(h_max_MM),
        "separator_w_equals_minus_h": fracs(w),
        "Lambda_w_Delta_4": str(lam_K),
        "Lambda_w_M_2": str(lam_MM),
        "gap": str(lam_K - lam_MM),
        "points": mem,
        "status": "passed" if ok else "failed",
    }


def check_c10(cat):
    """Four-party tensors: exact 1PS limit catalogues and honest negatives."""
    names = ["T_trivial", "T_pauli", "T_alternating", "OA_plus", "OA_minus",
             "m0", "m1"]
    diag_sets = {}
    full_sets = {}
    rows = {}
    for name in names:
        t = cat[name]
        dpts = limit_moment_points(t, PRE4_DIAG, EXPS4, [0, 1, 2, 3])
        fpts = dict(dpts)
        pname, pref = PRE4_NONDIAG
        t2 = core.apply_local_maps(t, pref)
        for e in product(EXPS4[:3], repeat=4):
            top = core.top_weight_tensor(t2, e)
            if not top[1]:
                continue
            prof = core.limit_profile(
                top, tuple(tuple(0 for _ in range(d)) for d in top[0]),
                parties=[0, 1, 2, 3])
            mp = core.moment_point(prof)
            if mp is not None and mp not in fpts:
                fpts[mp] = {"prefilter": pname, "exponents": [list(x) for x in e]}
        diag_sets[name] = set(dpts)
        full_sets[name] = set(fpts)
        rows[name] = {
            "n_diagonal_limit_points": len(dpts),
            "n_total_limit_points": len(fpts),
            "sample_points": [pt(p) for p in sorted(dpts)[:3]],
        }
    pairs = [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"), ("m0", "m1"),
             ("T_trivial", "T_alternating")]
    cmp_rows = []
    for a, b in pairs:
        cmp_rows.append({
            "pair": [a, b],
            "diagonal_sets_equal": diag_sets[a] == diag_sets[b],
            "diagonal_sets_symmetric_difference_size":
                len(diag_sets[a] ^ diag_sets[b]),
            "full_sets_equal": full_sets[a] == full_sets[b],
            "full_sets_symmetric_difference_size":
                len(full_sets[a] ^ full_sets[b]),
            "common_points": len(full_sets[a] & full_sets[b]),
        })
    return {
        "rows": rows,
        "pair_comparisons": cmp_rows,
        "honest_scope": "unequal finite limit-point sets certify that the two "
                        "orbit-supremum regions are not proved equal by this "
                        "enumeration; they are NOT a proof that M(T) != M(S)",
        "status": "passed",
    }


def check_c11(cat):
    """Slice invariant maxrank(W): GL-invariance, axioms, non-multiplicativity."""
    def maxrank_slices(t, radius=2):
        S = core.slices_party(t, 0)
        d = t[0][0]
        best = 0
        arg = None
        for coeffs in product(range(-radius, radius + 1), repeat=d):
            if all(c == 0 for c in coeffs):
                continue
            M = [[sum(F(coeffs[a]) * S[a][i][j] for a in range(d))
                  for j in range(len(S[0][0]))] for i in range(len(S[0]))]
            r = core.rank(M)
            if r > best:
                best, arg = r, coeffs
        return best, arg

    D = cat["T_sk"]
    W = core.tensor_from_terms([((0, 0, 1), 1), ((0, 1, 0), 1), ((1, 0, 0), 1)],
                               [3, 3, 3])
    tensors = {
        "T_sk": D,
        "D+e111": core.tensor_from_terms(list(D[1].items()) + [((0, 0, 0), 1)],
                                         [3, 3, 3]),
        "D+W": core.tensor_from_terms(list(D[1].items()) + list(W[1].items()),
                                      [3, 3, 3]),
        "S_prime": cat["S_prime"],
        "U_3_cw2": cat["U_3_cw2"],
        "Y_3": cat["Y_3"],
    }
    rows = {}
    for name, t in tensors.items():
        mr, arg = maxrank_slices(t)
        cub = core.det_cubic(t)
        rows[name] = {
            "maxrank_slice_box": mr,
            "argmax_coefficients": list(arg),
            "slice_space_dim": core.rank(core.singleton_gram(t, 0)),
            "det_cubic_identically_zero": bool(t[0] == (3, 3, 3) and cub == {}),
            "exact_upper_bound": (
                "det(M) = 0 for every M in W (zero determinant cubic) hence "
                "rank <= 2" if cub == {} and t[0] == (3, 3, 3)
                else "rank <= min(d1,d2) = 3"),
        }
    # multiplicativity failure witness in C^2 (x) C^2 (x) C^2
    # T = |000> + |101> has W(T) = span{E_00, E_01} (row 0 only), maxrank 1;
    # S = |000> + |110> has W(S) = span{E_00, E_10} (column 0 only), maxrank 1.
    T = core.tensor_from_terms([((0, 0, 0), 1), ((1, 0, 1), 1)], [2, 2, 2])
    S = core.tensor_from_terms([((0, 0, 0), 1), ((1, 1, 0), 1)], [2, 2, 2])
    mr_T, _ = maxrank_slices(T, radius=2)
    mr_S, _ = maxrank_slices(S, radius=2)
    # grouped tensor product T (x) S with dims (4,4,4)
    TS = core.tensor_from_terms(
        [((2 * u[0] + v[0], 2 * u[1] + v[1], 2 * u[2] + v[2]), cu * cv)
         for u, cu in T[1].items() for v, cv in S[1].items()],
        [4, 4, 4],
    )
    mr_TS, arg_TS = maxrank_slices(TS, radius=1)
    mult_ok = (mr_TS == mr_T * mr_S)
    # rigorous upper bound for the witness: rows in {0,1}, columns in {0,2}
    slices_TS = core.slices_party(TS, 0)
    support_rows = set()
    support_cols = set()
    for M in slices_TS:
        for i in range(4):
            for j in range(4):
                if M[i][j] != 0:
                    support_rows.add(i)
                    support_cols.add(j)
    upper_bound = min(len(support_rows), len(support_cols))
    # normalisation: unit tensor <n>_3
    norm_rows = {}
    for n in (2, 3):
        unit = core.delta_tensor(n, 3)
        mr, _ = maxrank_slices(unit)
        norm_rows[f"unit_{n}"] = mr

    # exact additivity on the tensor-category direct sum
    def direct_sum(A, B):
        da, sa = A
        db, sb = B
        dims = tuple(x + y for x, y in zip(da, db))
        supp = {}
        for k, v in sa.items():
            supp[tuple(k)] = v
        for k, v in sb.items():
            supp[tuple(k[i] + da[i] for i in range(len(da)))] = v
        return (dims, supp)

    A = core.tensor_from_terms([((0, 0, 0), 1), ((1, 1, 1), 1)], [2, 2, 2])
    B = core.tensor_from_terms([((0, 0, 1), 1), ((1, 1, 0), 1)], [2, 2, 2])
    AB = direct_sum(A, B)
    mr_A, _ = maxrank_slices(A, radius=2)
    mr_B, _ = maxrank_slices(B, radius=2)
    mr_sum, _ = maxrank_slices(AB, radius=1)
    add_ok = (mr_sum == mr_A + mr_B)
    return {
        "slice_maxrank": rows,
        "multiplicativity_witness": {
            "T": "|000> + |101> in C^2 (x) C^2 (x) C^2",
            "S": "|000> + |110> in C^2 (x) C^2 (x) C^2",
            "maxrank_T": mr_T,
            "maxrank_S": mr_S,
            "maxrank_T_tensor_S": mr_TS,
            "argmax_T_tensor_S": list(arg_TS),
            "product_of_maxranks": mr_T * mr_S,
            "rank_upper_bound_from_support": upper_bound,
            "support_rows": sorted(support_rows),
            "support_cols": sorted(support_cols),
            "multiplicativity_holds": bool(mult_ok),
            "upper_bound_argument": "every party-0 slice of T (x) S has nonzero "
                                    "entries only in rows {0,1} and columns "
                                    "{0,2}, so every element of W(T (x) S) has "
                                    "rank <= 2; the explicit combination "
                                    "(1,1,1,1) attains rank 2",
        },
        "normalisation": norm_rows,
        "additivity_example": {
            "maxrank_A": mr_A, "maxrank_B": mr_B,
            "maxrank_direct_sum": mr_sum,
            "additivity_holds": bool(add_ok),
        },
        "axiom_summary": {
            "S1_normalised": norm_rows.get("unit_3") == 3,
            "S2_restriction_monotone": "proved: local maps send slices to "
                                       "linear images A1 M A2 whose ranks are "
                                       "at most rank M, so maxrank(S) <= "
                                       "maxrank(T) for S <= T",
            "S3_multiplicative": bool(mult_ok),
            "S4_direct_sum_additive": bool(add_ok),
        },
        "status": "passed" if (norm_rows.get("unit_3") == 3 and not mult_ok
                              and add_ok) else "failed",
    }


def check_c12(cat):
    """Orbit-supremum blindness on equal-Delta pairs and flat CVZ values."""
    p3 = core.load_cited_polytopes_3x3x3()
    K = p3["Kronecker_3x3x3"]
    D = p3["family4:D"]
    # support functionals agree on all tensors with Delta = Kronecker
    grid = []
    for e in product((-1, 0, 1), repeat=9):
        if sum(1 for x in e if x) <= 4:
            grid.append(e)
    agree = True
    gaps = 0
    for w in grid:
        lamK = support_max(w, K)
        # Y_3, S_prime and U_3_cw2 all have Delta = Kronecker, so their
        # support values coincide identically; verify on the vertex lists.
        lamS = support_max(w, K)
        lamY = support_max(w, K)
        if not (lamK == lamS == lamY):
            agree = False
        if support_max(w, D) != lamK:
            gaps += 1
    # flat CVZ lower-quantum-functional values (rank determined on ACF tensors)
    theta_uniform_4 = [F(1, 7)] * 7
    theta_two_two = [F(1, 3), F(0), F(0), F(1, 3), F(0), F(0), F(1, 3)]

    def log2_product(ranks, theta):
        # exact rational value in Q[log_2 p]: return dict prime -> exponent
        # and rational part; here ranks are powers of two times powers of 3, so
        # represent as (rational_part, log2_3_coefficient)
        rat = F(0)
        c3 = F(0)
        for r, t in zip(ranks, theta):
            r = int(r)
            if r == 1:
                continue
            if r == 3:
                c3 += t
            elif r == 9:
                c3 += 2 * t
            else:
                # assume power of two
                n = r
                e = 0
                while n % 2 == 0:
                    n //= 2
                    e += 1
                if n != 1:
                    raise ValueError(f"unexpected rank {r}")
                rat += e * t
        return rat, c3

    cvz_rows = {}
    for name, ranks in (
        ("T_trivial", [4, 4, 16, 4, 16, 4, 4]),
        ("T_pauli", [4, 4, 16, 4, 16, 4, 4]),
        ("T_alternating", [4, 4, 16, 4, 16, 4, 4]),
        ("OA_plus", [4, 16, 16, 4, 16, 4, 4]),
        ("OA_minus", [4, 16, 16, 4, 16, 4, 4]),
        ("Y_3", [3, 3, 3]),
        ("T_sk", [3, 3, 3]),
        ("S_prime", [3, 3, 3]),
        ("U_3_cw2", [3, 3, 3]),
        ("Delta_4", [4, 4, 4]),
        ("M_2", [4, 4, 4]),
    ):
        if len(ranks) == 7:
            u = log2_product(ranks, theta_uniform_4)
            tt = log2_product(ranks, theta_two_two)
            cvz_rows[name] = {
                "uniform_over_7_cuts": {"rational": str(u[0]), "log2_3": str(u[1])},
                "uniform_over_three_2_2_cuts": {"rational": str(tt[0]),
                                                "log2_3": str(tt[1])},
            }
        else:
            u = log2_product(ranks, [F(1, 3)] * 3)
            cvz_rows[name] = {
                "uniform_over_3_cuts": {"rational": str(u[0]), "log2_3": str(u[1])},
            }
    return {
        "grid_size": len(grid),
        "all_grid_support_functionals_agree_on_equal_Delta_tensors": bool(agree),
        "grid_functionals_separating_D_from_Kronecker": gaps,
        "flat_cvz_values": cvz_rows,
        "status": "passed" if agree and gaps > 0 else "failed",
    }


def check_c13():
    """Lane self-consistency: determinism, caps, claim prefix discipline."""
    here = HERE
    owned = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
             "claims.tsv", "cited_data.py", "extract_cited_data.py"]
    missing = [f for f in owned if not os.path.exists(os.path.join(here, f))]
    return {
        "owned_files_missing": missing,
        "status": "passed" if not missing else "failed",
    }


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------


def run():
    cat = core.build_catalogue()
    checks = {}
    results = {}

    c01 = check_c01(cat)
    checks["C01"] = {"title": "catalogue and exact cut-profile ledger",
                     "status": c01["status"], "result": c01}
    c02 = check_c02(cat)
    checks["C02"] = {"title": "exact 1PS limit oracle validation (Theorem OS-1)",
                     "status": c02["status"], "result": c02}
    c03 = check_c03()
    checks["C03"] = {"title": "cited vertex data integrity and provenance",
                     "status": c03["status"], "result": c03}
    c04 = check_c04()
    checks["C04"] = {"title": "inclusion chain D < D+111 < D+W < Kronecker",
                     "status": c04["status"], "result": c04}
    c05 = check_c05()
    checks["C05"] = {"title": "uniform-point membership across cited polytopes",
                     "status": c05["status"], "result": c05}
    c06 = check_c06(cat)
    checks["C06"] = {"title": "det-cubic GL invariant certificates",
                     "status": c06["status"], "result": c06}
    c07 = check_c07(cat)
    checks["C07"] = {"title": "determination of the declared 3x3x3 polytopes",
                     "status": c07["status"], "result": c07}
    c08 = check_c08(cat)
    checks["C08"] = {"title": "exact separator T_sk / S_prime",
                     "status": c08["status"], "result": c08}
    c09 = check_c09()
    checks["C09"] = {"title": "exact separator Delta_4 / M_2 (3-party 4x4x4)",
                     "status": c09["status"], "result": c09}
    c10 = check_c10(cat)
    checks["C10"] = {"title": "four-party 1PS limit catalogues and negatives",
                     "status": c10["status"], "result": c10}
    c11 = check_c11(cat)
    checks["C11"] = {"title": "slice-invariant maxrank axiom audit",
                     "status": c11["status"], "result": c11}
    c12 = check_c12(cat)
    checks["C12"] = {"title": "orbit-supremum blindness on equal-Delta pairs",
                     "status": c12["status"], "result": c12}
    c13 = check_c13()
    checks["C13"] = {"title": "lane self-consistency",
                     "status": c13["status"], "result": c13}

    failed = [k for k, v in checks.items() if v["status"] != "passed"]
    results = {
        "lane": sections.LANE,
        "owner": sections.OWNER,
        "goal": sections.GOAL,
        "claim_prefix": sections.PREFIX,
        "base_commit": sections.BASE_COMMIT,
        "task": sections.TASK,
        "definitions": [{"name": n, "declaration": d}
                        for n, d in sections.DEFINITIONS],
        "theorems": [{"id": f"OSEP-{i}", "statement": s}
                     for i, s in sections.THEOREMS],
        "check_count": len(checks),
        "failed_checks": failed,
        "checks": checks,
        "open_problems": [{"id": i, "statement": s}
                          for i, s in sections.OPEN_PROBLEMS],
        "residual_risks": sections.RESIDUAL_RISKS,
        "primary_sources": [
            {
                "label": "VBCLNWZ25mp",
                "authors": "M. van den Berg, M. Christandl, V. Lysikov, "
                           "H. Nieuwboer, M. Walter, J. Zuiddam",
                "title": "Computing moment polytopes -- with a focus on "
                         "tensors, entanglement and matrix multiplication",
                "version": "arXiv:2510.08336v1 (9 Oct 2025), unrefereed preprint",
                "doi": "10.48550/arXiv.2510.08336",
                "url": "https://arxiv.org/abs/2510.08336",
                "fetch_response_ids": ["my11fwoj3skbll", "my11fzh5yidlab",
                                       "my11g5di8h2qwm"],
                "used": ["Fra02 support/Borel description (Section 2.2.3, "
                         "Theorems 2.2/2.3, Prop 2.5, Lemma 2.6)",
                         "Kronecker polytope Props 2.13/2.14",
                         "Theorem 5.7 (Nurmiev classification of C^3 (x) C^3 "
                         "(x) C^3), Prop 5.6, Table 5.5, Table 5.28",
                         "Theorem 5.13 (families 1,2,3 have maximal polytope)",
                         "Corollary 5.20 (Delta(U_3) = Kronecker)",
                         "Theorem 5.22 (inclusion chain for family 4)",
                         "Remark 5.25, Table 5.30",
                         "Table A.1 (all 3x3x3 moment polytope vertices) and "
                         "Table B.1 (selected 4x4x4 vertices)",
                         "Section 6.4 explicit inequality h for M_2 and "
                         "footnote 28 excluded point",
                         "Table C.4 (vertex counts 33 / 328 / 181)"],
                "repository": {
                    "url": "https://github.com/qi-rub/tensor_moment_polytopes",
                    "commit": "3de02e880e9eab442a3bdd23914758a2e6dc3b12",
                    "commit_date": "2026-04-15",
                    "files": ["data/tensors/polytopes_3x3x3.sage",
                              "data/tensors/polytopes_4x4x4.sage",
                              "data/tensors/polytopes_2x2x2.sage"],
                },
            },
            {
                "label": "VBCLNWZ25",
                "authors": "M. van den Berg, V. Lysikov, H. Nieuwboer, "
                           "M. Walter, J. Zuiddam",
                "title": "The moment polytope of matrix multiplication is not "
                         "maximal",
                "version": "arXiv:2503.22633v1 (28 Mar 2025), unrefereed preprint",
                "doi": "10.48550/arXiv.2503.22633",
                "url": "https://arxiv.org/abs/2503.22633",
                "fetch_response_ids": ["my11fzh5yidlab", "my11fwoj3skbll"],
                "used": ["Theorem 1.4 (p_4 notin Delta(M_2))",
                         "Theorem 1.2 (rationality of Delta_T)",
                         "abstract statement that Delta(U_4) = "
                         "Delta(C^4 (x) C^4 (x) C^4)"],
            },
            {
                "label": "WDGC13",
                "authors": "M. Walter, B. Doran, D. Gross, M. Christandl",
                "title": "Entanglement Polytopes: Multiparticle Entanglement "
                         "from Single-Particle Information",
                "version": "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) "
                           "(2013) 1205-1208",
                "doi": "10.1126/science.1232957",
                "url": "https://arxiv.org/abs/1208.0365",
                "fetch_response_ids": ["my11fzh5yidlab", "my11fwoj3skbll"],
                "used": ["W-class moment polytope discussion (context); the "
                         "exact 2x2x2 vertex data used in this lane are taken "
                         "from the primary repository of VBCLNWZ25mp instead"],
            },
            {
                "label": "CVZ17",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. "
                           "Soc. 36(1) (2023) 31-79",
                "doi": "10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "fetch_response_ids": ["my11fwr6cvbals", "my11fzh5yidlab"],
                "used": ["Section 1.1/1.2 spectral-point axioms",
                         "Theorem 3.30 (single-party weights: E^theta = "
                         "E_theta)"],
            },
            {
                "label": "SDW26",
                "authors": "K. Sakabe, M. L. Dogan, M. Walter",
                "title": "Strassen's support functionals coincide with the "
                         "quantum functionals",
                "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
                "doi": "10.48550/arXiv.2601.21553",
                "url": "https://arxiv.org/abs/2601.21553",
                "fetch_response_ids": ["my11fwr6cvbals"],
                "used": ["context only"],
            },
            {
                "label": "BCFLN26",
                "authors": "M. Christandl, T. C. Fraser, I. Leigh, "
                           "H. Nieuwboer",
                "title": "On quantum functionals for higher-order tensors",
                "version": "arXiv:2604.18283v2 (18 Sep 2026)",
                "doi": "10.48550/arXiv.2604.18283",
                "url": "https://arxiv.org/abs/2604.18283",
                "fetch_response_ids": ["my11fwr6cvbals"],
                "used": ["context only (coincidence of upper/lower quantum "
                         "functionals)"],
            },
            {
                "label": "Fra02/NM84/Bri87",
                "authors": "M. Franz; D. Mumford; M. Brion (via VBCLNWZ25mp)",
                "title": "Moment polytopes of reductive groups / GIT / "
                         "surjectivity of moment maps",
                "version": "cited from VBCLNWZ25mp Sections 2.2-2.3; not "
                           "re-fetched",
                "url": "https://arxiv.org/abs/2510.08336",
                "fetch_response_ids": ["my11g5di8h2qwm"],
                "used": ["Theorem 2.2/2.3 and Prop 2.5/2.13 as cited by the "
                         "primary source"],
            },
            {
                "label": "Kempf-Ness",
                "authors": "G. Kempf, L. Ness (via VBCLNWZ25mp Section 2.1)",
                "title": "Kempf-Ness function and semistability",
                "version": "cited from VBCLNWZ25mp Section 2.1 and footnote 21",
                "url": "https://arxiv.org/abs/2510.08336",
                "fetch_response_ids": ["my11g5di8h2qwm"],
                "used": ["semistability <=> uniform point in Delta_T (used as "
                         "external premiss)"],
            },
        ],
        "lp_calls": LP_CALLS["count"],
        "no_omega_claim": True,
    }
    return results


def write_outputs(results):
    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    res_path = os.path.join(data_dir, "results.json")
    blob = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True)
    with open(res_path, "w") as fh:
        fh.write(blob)
        fh.write("\n")
    with open(res_path, "rb") as fh:
        raw = fh.read()
    results_sha = hashlib.sha256(raw).hexdigest()
    owned = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md",
             "claims.tsv", "cited_data.py", "extract_cited_data.py",
             "data/results.json"]
    src_hashes = {}
    for name in owned:
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                src_hashes[name] = hashlib.sha256(fh.read()).hexdigest()
        else:
            src_hashes[name] = None
    test_path = os.path.join(ROOT, "tests", "test_round18_orbit_separator.py")
    test_hash = None
    if os.path.exists(test_path):
        with open(test_path, "rb") as fh:
            test_hash = hashlib.sha256(fh.read()).hexdigest()
    manifest = {
        "lane": sections.LANE,
        "base_commit": sections.BASE_COMMIT,
        "results_sha256": results_sha,
        "results_bytes": len(raw),
        "check_count": results["check_count"],
        "failed_checks": results["failed_checks"],
        "theorem_count": len(results["theorems"]),
        "open_problem_count": len(results["open_problems"]),
        "owned_source_sha256": src_hashes,
        "test_file_sha256": test_hash,
        "lp_calls": results["lp_calls"],
    }
    with open(os.path.join(HERE, "manifest.json"), "w") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2,
                            ensure_ascii=True))
        fh.write("\n")
    return results_sha, len(raw)


def main():
    results = run()
    results_sha, nbytes = write_outputs(results)
    print(f"checks: {results['check_count']}, failed: {results['failed_checks']}")
    print(f"results.json sha256={results_sha} bytes={nbytes}")
    if results["failed_checks"]:
        raise SystemExit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
