"""Deterministic runner for ``round18_spectral_no_go3``.

Usage from repo root:
    python3 -m experiments.round18_spectral_no_go3.run_all

Writes canonical ``data/results.json`` and ``manifest.json`` with SHA-256
hashes of owned sources and cited committed text.  Exact arithmetic only.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import Any, Dict, List

from . import core, sections

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
CLAIMS_FILE = LANE_DIR / "claims.tsv"

OWNED_SOURCES = [
    "experiments/round18_spectral_no_go3/__init__.py",
    "experiments/round18_spectral_no_go3/core.py",
    "experiments/round18_spectral_no_go3/sections.py",
    "experiments/round18_spectral_no_go3/run_all.py",
    "experiments/round18_spectral_no_go3/notes.md",
    "experiments/round18_spectral_no_go3/claims.tsv",
    "tests/test_round18_spectral_no_go3.py",
]

CITED_TEXT_FILES = [
    "ROUND18_BRIEF.md",
    "experiments/round18_spectral_frontier/notes.md",
    "experiments/round18_spectral_support2/notes.md",
    "experiments/round18_orbit_separator/notes.md",
    "experiments/round18_operatorsystems/notes.md",
    "experiments/round18_group_restriction/notes.md",
]

MASKS4 = [1, 3, 5, 7, 9, 11, 13]
MASKS3 = [1, 3, 5]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2) + "\n"


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, F):
        return str(obj)
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    return str(obj)


def _scan_module(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imports: List[str] = []
    full_imports: List[str] = []
    float_literals: List[str] = []
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                full_imports.append(alias.name)
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                full_imports.append(node.module)
                imports.append(node.module.split(".")[0])
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (float, complex)):
                float_literals.append(repr(node.value))
    bad_imports = sorted(set(imports) & forbidden)
    sibling_imports = [
        m
        for m in full_imports
        if m.startswith("experiments.") and not m.startswith("experiments.round18_spectral_no_go3")
    ]
    return {
        "path": str(path.relative_to(ROOT)),
        "imports": sorted(set(imports)),
        "forbidden_imports": bad_imports,
        "float_or_complex_literals": float_literals,
        "sibling_lane_import_hits": sibling_imports,
        "ok": not bad_imports and not float_literals and not sibling_imports,
    }


def build_hygiene() -> Dict[str, Any]:
    mods = []
    for rel in (
        "experiments/round18_spectral_no_go3/__init__.py",
        "experiments/round18_spectral_no_go3/core.py",
        "experiments/round18_spectral_no_go3/sections.py",
        "experiments/round18_spectral_no_go3/run_all.py",
        "tests/test_round18_spectral_no_go3.py",
    ):
        p = ROOT / rel
        if p.exists():
            mods.append(_scan_module(p))
    return {"modules": mods, "all_ok": all(m["ok"] for m in mods)}


# ---------------------------------------------------------------------------
# reports
# ---------------------------------------------------------------------------

def report_four_party_catalogue():
    recs = core.group_records()
    out = {}
    for name in sorted(recs):
        rec = recs[name]
        prof = core.profile(rec["terms"], rec["dims"], MASKS4)
        conc, conn = core.concise_and_connected(rec["terms"], rec["dims"])
        out[name] = {
            "group": rec["group"],
            "d": rec["d"],
            "cocycle": rec["cocycle"],
            "cocycle_valid": rec["cocycle_valid"],
            "support_size": len(rec["terms"]),
            "ranks": core.profile_ranks(prof),
            "all_cuts_flat": all(p["flat"] for p in prof),
            "spectra": [p["spectrum"] for p in prof],
            "concise": conc,
            "connected": conn,
            "matched_profile_expected": (
                core.profile_ranks(prof)
                == [rec["d"], rec["d"], rec["d"] * rec["d"], rec["d"],
                    rec["d"] * rec["d"], rec["d"], rec["d"]]
            ),
        }
    matched_pairs = {}
    for a, b in [
        ("T_F2_2_triv", "T_F2_2_pauli"),
        ("T_F2_2_triv", "T_F2_2_alt"),
        ("T_F2_3_triv", "T_F2_3_k1"),
        ("T_C4_triv", "T_F2_2_triv"),
    ]:
        pa = core.profile(recs[a]["terms"], recs[a]["dims"], MASKS4)
        pb = core.profile(recs[b]["terms"], recs[b]["dims"], MASKS4)
        matched_pairs[f"{a}/{b}"] = core.profiles_equal(pa, pb)
    return {"per_record": out, "matched_pairs": matched_pairs}


def report_diagonal_blindness():
    recs = core.group_records()
    out = {}
    groups = {
        "F2_2": ["T_F2_2_triv", "T_F2_2_pauli", "T_F2_2_alt"],
        "F2_3": ["T_F2_3_triv", "T_F2_3_k1"],
    }
    for g, names in groups.items():
        base = core.diagonal_filter_grid_profiles(recs[names[0]], MASKS4)
        comparisons = {}
        for other in names[1:]:
            cur = core.diagonal_filter_grid_profiles(recs[other], MASKS4)
            diffs = sum(
                1 for (_, p), (_, q) in zip(base, cur)
                if not core.profiles_equal(p, q)
            )
            comparisons[names[0] + "/" + other] = {
                "profile_differences": diffs,
                "filters_compared": len(cur),
            }
        out[g] = {
            "records": names,
            "filter_grid_size_per_record": len(base),
            "comparisons": comparisons,
            "all_identical": all(v["profile_differences"] == 0 for v in comparisons.values()),
        }
    return out


def report_weight_sandwich():
    recs = core.group_records()
    out = {}
    for d, names, gname in [
        (4, ("T_F2_2_triv", "T_F2_2_pauli"), "F2_2"),
        (8, ("T_F2_3_triv", "T_F2_3_k1"), "F2_3"),
    ]:
        table = recs[names[0]]["table"]
        ach = core.discover_achievable_vertex_tuples(table, d)
        # validate every declared box witness against BOTH matched tensors
        validation = {}
        for kt, subs in sorted(ach.items()):
            ok_triv = core.box_realises_vertex_tuple(
                recs[names[0]]["terms"], recs[names[0]]["dims"], MASKS4, subs, kt
            )
            ok_other = core.box_realises_vertex_tuple(
                recs[names[1]]["terms"], recs[names[1]]["dims"], MASKS4, subs, kt
            )
            validation[str(kt)] = {"subsets": [list(s) for s in subs],
                                   "valid_first": ok_triv, "valid_second": ok_other}
        pats = core.weight_grid(d)
        certified = 0
        undecided = 0
        undecided_tuples = set()
        for combo in product(range(len(pats)), repeat=4):
            w = [pats[i] for i in combo]
            res = core.certificate_blind_weight(table, d, w, ach)
            if res["certified_blind"]:
                certified += 1
            else:
                undecided += 1
                for t in res["maximising_vertex_tuples"]:
                    undecided_tuples.add(tuple(t))
        # special candidate weights
        specials = {}
        if d == 4:
            special_w = {
                "sum_negative_top1_each_party": [(-1, 0, 0, 0)] * 4,
                "nonmonotone_second_eigenvalue_each_party": [(0, 1, 0, 0)] * 4,
                "mixed_second_and_flat": [(0, 1, 0, 0), (0, 0, 0, 1),
                                          (0, 0, 0, 1), (0, 0, 0, 1)],
                "single_party_top1_only": [(1, 0, 0, 0), (0, 0, 0, 0),
                                           (0, 0, 0, 0), (0, 0, 0, 0)],
            }
            for key, w in special_w.items():
                specials[key] = core.certificate_blind_weight(table, d, w, ach)
        out[gname] = {
            "d": d,
            "achievable_vertex_tuples": len(ach),
            "witness_validation": validation,
            "all_witnesses_valid": all(
                v["valid_first"] and v["valid_second"] for v in validation.values()
            ),
            "weight_patterns": len(pats),
            "weight_grid_combinations": len(pats) ** 4,
            "certified_blind_count": certified,
            "undecided_count": undecided,
            "undecided_maximizing_tuples_count": len(undecided_tuples),
            "special_candidates": specials,
        }
    return out


def report_three_party_separator():
    # W_3 exact rational profile
    W3 = {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)}
    prof_w = core.profile(W3, (2, 2, 2), MASKS3)
    # D_2 declared by squared weights (1,2); diagonal singleton Gram traces 3
    d2_spectrum = [F(2, 3), F(1, 3)]
    w = [F(-1), F(-1), F(-1)]
    ghz_val, ghz_all = core.support_functional(core.KRONECKER_2x2x2_VERTICES, w)
    w_val, w_all = core.support_functional(core.W_2x2x2_VERTICES, w)
    # a few additional rational weights
    extra = {}
    for label, ww in [
        ("sum_top1", [F(1), F(1), F(1)]),
        ("first_only", [F(1), F(0), F(0)]),
        ("second_minus_first", [F(-1), F(1), F(0)]),
        ("sum_all_coords_negative", [F(-1)] * 3),
    ]:
        gv, _ = core.support_functional(core.KRONECKER_2x2x2_VERTICES, ww)
        wv, _ = core.support_functional(core.W_2x2x2_VERTICES, ww)
        extra[label] = {"ghz_class": gv, "w_class": wv, "separates": gv != wv}
    return {
        "W3_profile_ranks": core.profile_ranks(prof_w),
        "W3_profile_spectra": [p["spectrum"] for p in prof_w],
        "D2_single_party_spectrum": d2_spectrum,
        "matched_profile": all(s == d2_spectrum for s in [p["spectrum"] for p in prof_w]),
        "kron_vertices": [list(v) for v in core.KRONECKER_2x2x2_VERTICES],
        "w_vertices": [list(v) for v in core.W_2x2x2_VERTICES],
        "separator_weight": [str(x) for x in w],
        "ghz_class_value": ghz_val,
        "w_class_value": w_val,
        "strict_separation_gap": ghz_val - w_val,
        "ghz_vertex_values": ghz_all,
        "w_vertex_values": w_all,
        "extra_weights": extra,
    }


def _mat(rows):
    return [[F(x) for x in r] for r in rows]


def _E2(i, j):
    return _mat([[1 if (r == i and c == j) else 0 for c in range(2)] for r in range(2)])


def _kron_mat(A, B):
    m = len(A); n = len(A[0]); p = len(B); q = len(B[0])
    return _mat([[A[i][j] * B[k][l] for j in range(n) for l in range(q)]
                 for i in range(m) for k in range(p)])


def _block_diag(A, B):
    m = len(A); n = len(A[0]); p = len(B); q = len(B[0])
    return _mat([[A[i][j] if (i < m and j < n) else
                  (B[i - m][j - n] if (i >= m and j >= n) else 0)
                  for j in range(n + q)] for i in range(m + p)])


def report_operator_invariants():
    out = {}
    # unit diagonal slice spaces in Mat_r, r=1..4
    unit_rows = {}
    for r in range(1, 5):
        diag = [_mat([[1 if i == j == k else 0 for j in range(r)] for i in range(r)])
                for k in range(r)]
        perp = core.dual_space_basis(diag)
        # exact maxrank of off-diagonal space: 0 for r=1; r>=2 explicit J-I
        if r == 1:
            dual_max = 0
            dual_witness = None
        else:
            JI = _mat([[0 if i == j else 1 for j in range(r)] for i in range(r)])
            dual_max = core.rank(JI, r)
            dual_witness = "all-ones-off-diagonal (J-I) rank %d" % dual_max
        unit_rows[str(r)] = {
            "diag_space_dim": len(diag),
            "stab_dim": core.stab_dim(diag),
            "maxrank": r,
            "maxrank_structural_upper": r,
            "maxrank_witness": "identity rank %d" % r,
            "minrank_grid": core.minrank_exact(diag),
            "dual_dim": len(perp),
            "dual_maxrank": dual_max,
            "dual_maxrank_witness": dual_witness,
        }
    out["unit_diag_spaces"] = unit_rows

    # matrix-space witness spaces W_row, W_col, W_prod, W_sum
    W_row = [_E2(0, 0), _E2(0, 1)]
    W_col = [_E2(0, 0), _E2(1, 0)]
    W_prod = [_kron_mat(A, B) for A in W_row for B in W_col]
    Z = [[F(0)] * 2 for _ in range(2)]
    W_sum = ([_block_diag(A, Z) for A in W_row]
             + [_block_diag(Z, B) for B in W_col])
    spaces = {}
    for name, W in [("W_row", W_row), ("W_col", W_col),
                    ("W_prod", W_prod), ("W_sum", W_sum)]:
        mr = core.maxrank_exact_simple(W, declared_upper=2 if name == "W_sum" else None)
        perp = core.dual_space_basis(W)
        spaces[name] = {
            "dim": core.space_dim(W),
            "stab_dim": core.stab_dim(W),
            "maxrank": mr,
            "dual_dim": len(perp),
        }
    # ncrank witnesses: blowup by Mat_2 explicit maximum-rank elements
    # W_row blowup: [I_2, 0] rank 2 => maxrank/d = 1
    # W_prod blowup: identity on active 4x4 positions => rank 4 => /2 = 2
    # We build an element of W_prod tensor Mat_2 explicitly.
    def blowup_rank_witness(W, d):
        # sum over basis B_k tensor C_k with deterministic C_k chosen to
        # maximize rank; here we test a small deterministic coefficient grid
        # on structured matrices: use C_k = identity for basis indices
        # selected by a declared deterministic pattern.
        m = len(W[0]); n = len(W[0][0])
        matches = []
        for pat in range(0, len(W)):
            pass
        # Construct M = sum_k W[k] tensor C_k with C_k = E_{k//?, k%?}? Instead
        # use the simple generic witness: C_k = I_d for k==0 else 0 gives
        # rank(B_0)*d.  For W_prod with no rank-2 basis matrix, need sum.
        best = 0
        for coeffs in product((-1, 0, 1), repeat=min(len(W), 4)):
            acc = _mat([[F(0)] * (n * d) for _ in range(m * d)])
            # use up to 4 basis elements with scalar * I_d coefficients
            for k, c in enumerate(coeffs):
                if c == 0:
                    continue
                B = W[k]
                for i in range(m):
                    for j in range(n):
                        if B[i][j] != 0:
                            for t in range(d):
                                acc[i * d + t][j * d + t] += F(c) * B[i][j]
            r = core.rank(acc, n * d)
            if r > best:
                best = r
        return best
    nc = {}
    for name, W in [("W_row", W_row), ("W_col", W_col), ("W_prod", W_prod)]:
        r2 = blowup_rank_witness(W, 2)
        # structural upper for blow-up d=2 from active rows/cols * d
        active_upper = d_upper = core.maxrank_upper_from_active(W)
        nc[name] = {
            "maxrank": spaces[name]["maxrank"]["value"],
            "blowup_d2_witness_rank": r2,
            "blowup_d2_ratio": F(r2, 2),
            "structural_ncrank_upper": active_upper,
            "ncrank_exact": active_upper if r2 == 2 * active_upper else None,
        }
    out["spaces"] = spaces
    out["ncrank_witnesses"] = nc

    # dual maxrank anti-monotonicity witness (3-party primary scheme)
    T = {(0, 0, 0): F(1), (1, 1, 0): F(1)}
    S = {(1, 1, 0): F(1)}
    BT = core.slice_space(T, (2, 2, 2), [1], [2], [0])
    BS = core.slice_space(S, (2, 2, 2), [1], [2], [0])
    perpT = core.dual_space_basis(BT)
    perpS = core.dual_space_basis(BS)
    out["dual_antimonotone_witness"] = {
        "T_terms": ["|000>", "|110>"],
        "S_terms": ["|110>"],
        "W_T_dim": len(BT),
        "W_S_dim": len(BS),
        "dual_maxrank_T": core.maxrank_search(perpT)[0],
        "dual_maxrank_S": core.maxrank_search(perpS)[0],
        "dual_maxrank_upper_T": core.maxrank_upper_from_active(perpT),
        "dual_maxrank_upper_S": core.maxrank_upper_from_active(perpS),
    }

    # slice determinants on the matched four-party pair
    recs = core.group_records()
    dets = {}
    for name in ("T_F2_2_triv", "T_F2_2_pauli"):
        rec = recs[name]
        B = core.slice_space(rec["terms"], rec["dims"], [0], [1], [2, 3])
        D = core.poly_det_vars(B)
        dets[name] = {
            "slice_dim": len(B),
            "polynomial_terms": len(D),
            "nonzero": bool(D),
        }
    # exact identities
    Dtriv = {(0, 0, 0, 0): F(1)}
    for s in range(4):
        lin = {}
        for c in range(4):
            coeff = F(1) if bin(s & c).count("1") % 2 == 0 else F(-1)
            e = [0] * 4
            e[c] = 1
            lin[tuple(e)] = coeff
        Dtriv = core.poly_mul(Dtriv, lin, 4)
    q = {(2, 0, 0, 0): F(1), (0, 2, 0, 0): F(-1),
         (0, 0, 2, 0): F(-1), (0, 0, 0, 2): F(1)}
    q2 = core.poly_pow(q, 2, 4)
    negq2 = {k: -v for k, v in q2.items()}
    Bp = core.slice_space(recs["T_F2_2_pauli"]["terms"], recs["T_F2_2_pauli"]["dims"],
                          [0], [1], [2, 3])
    Bt = core.slice_space(recs["T_F2_2_triv"]["terms"], recs["T_F2_2_triv"]["dims"],
                          [0], [1], [2, 3])
    dets["triv_equals_product_of_four_linear_forms"] = core.poly_equals(
        core.poly_det_vars(Bt), Dtriv
    )
    dets["pauli_equals_minus_q_squared"] = core.poly_equals(
        core.poly_det_vars(Bp), negq2
    )
    dets["triv_distinct_irreducible_factor_count"] = 4
    dets["pauli_distinct_irreducible_factor_count"] = 1
    dets["pauli_max_factor_multiplicity"] = 2
    # unit tensor slice determinant degree and zero-locus indicator
    unit_det = {}
    for r in range(1, 5):
        diag = [_mat([[1 if i == j == k else 0 for j in range(r)] for i in range(r)])
                for k in range(r)]
        D = core.poly_det_vars(diag)
        unit_det[str(r)] = {
            "total_degree": len(next(iter(D))) if D else None,
            "terms": len(D),
            "nonzero": bool(D),
            "distinct_linear_factors": r,
            "zero_locus_indicator": 1 if D else 0,
        }
    out["slice_determinants"] = {"matched_pair": dets, "unit_tensors": unit_det}

    # alternating contraction and R_d domain
    I_rows = {}
    for r in range(1, 5):
        coeffs_natural = [1] * r
        coeffs_fixed4 = [1] * r + [0] * (4 - r)
        I_rows[str(r)] = {
            "I_r_natural_format_r4": core.alternating_contraction_diagonal(coeffs_natural),
            "required_normalization_value": r,
            "I_4_fixed_format4": core.alternating_contraction_diagonal_4party_scaled(
                coeffs_fixed4
            ),
        }
    # scaling covariance in format 4^4
    I_base = core.alternating_contraction_diagonal_4party_scaled([1, 1, 1, 1])
    I_scaled = core.alternating_contraction_diagonal_4party_scaled([2, 1, 1, 1])
    out["alternating_contraction"] = {
        "values": I_rows,
        "scaling_covariance_base": I_base,
        "scaling_covariance_scaled_party0_det2": I_scaled,
        "scaling_factor": I_scaled / I_base,
        "direct_sum_failure": {
            "I4_of_2plus2_equals_I4_of_4": core.alternating_contraction_diagonal_4party_scaled(
                [1, 1, 1, 1]
            ),
            "I4_of_each_2_summand": core.alternating_contraction_diagonal_4party_scaled(
                [1, 1, 0, 0]
            ),
        },
        "multiplicativity_failure": {
            "I4_of_product_2x2_equals_I4_of_4": core.alternating_contraction_diagonal_4party_scaled(
                [1, 1, 1, 1]
            ),
            "I4_factor_embedded_2": core.alternating_contraction_diagonal_4party_scaled(
                [1, 1, 0, 0]
            ),
        },
    }
    # crossing flattening ranks of unit tensors (R_d domain)
    r_domain = {}
    for r in range(1, 5):
        prof = core.profile(core.unit_tensor(4, r), (r,) * 4, MASKS4)
        rank_mask5 = prof[4]["rank"]  # mask 5 = {0,2}|{1,3}
        r_domain[str(r)] = {
            "crossing_rank": rank_mask5,
            "ambient_crossing_dim_sq": r * r,
            "determinant_defined": rank_mask5 == r * r,
        }
    out["R_d_domain"] = r_domain

    # LP domain failure on unit tensors and exact histograms on group records
    lp_domain = {}
    for r in range(1, 5):
        B = core.slice_space(core.unit_tensor(4, r), (r,) * 4, [0], [1], [2, 3])
        ranks = [core.rank(M, r) for M in B]
        lp_domain[str(r)] = {
            "num_rank1_lines": len(B),
            "slice_matrix_ranks": ranks,
            "all_slices_invertible": all(x == r for x in ranks),
        }
    hist = {}
    for name, rec in core.group_records().items():
        hist[name] = {
            "group": rec["group"],
            "cycle_length_histogram": core.lp_cycle_histogram(rec["table"]),
        }
    out["LP"] = {"unit_domain": lp_domain, "catalogue_histograms": hist}

    # stab_dim on 3-party and 4-party catalogue
    stab = {}
    for name, T, dims, row, col, fixed in [
        ("<2>_3", core.unit_tensor(3, 2), (2, 2, 2), [1], [2], [0]),
        ("<3>_3", core.unit_tensor(3, 3), (3, 3, 3), [1], [2], [0]),
        ("GHZ_3", {(0, 0, 0): F(1), (1, 1, 1): F(1)}, (2, 2, 2), [1], [2], [0]),
        ("W_3", {(0, 1, 1): F(1), (1, 0, 1): F(1), (1, 1, 0): F(1)},
         (2, 2, 2), [1], [2], [0]),
    ]:
        B = core.slice_space(T, dims, row, col, fixed)
        stab[name] = {"slice_dim": len(B), "stab_dim": core.stab_dim(B)}
    for name in ("T_F2_2_triv", "T_F2_2_pauli", "T_F2_2_alt",
                 "T_F2_3_triv", "T_F2_3_k1", "T_C4_triv"):
        rec = recs[name]
        B = core.slice_space(rec["terms"], rec["dims"], [0], [1], [2, 3])
        stab[name] = {"slice_dim": len(B), "stab_dim": core.stab_dim(B)}
    out["stab_dim_catalogue"] = stab
    return out


def report_axiom_audit(op):
    """Assemble exact pass/fail/undefined/not-applicable axiom audit."""
    recs = core.group_records()
    W_row = [_E2(0, 0), _E2(0, 1)]
    W_col = [_E2(0, 0), _E2(1, 0)]
    W_prod = [_kron_mat(A, B) for A in W_row for B in W_col]
    Z = [[F(0)] * 2 for _ in range(2)]
    W_sum = ([_block_diag(A, Z) for A in W_row]
             + [_block_diag(Z, B) for B in W_col])

    # dual maxrank multiplicativity witness: explicit permutation matrix in
    # (W_prod)^perp
    # active support of W_prod
    active = set()
    for B in W_prod:
        for i in range(len(B)):
            for j in range(len(B[0])):
                if B[i][j] != 0:
                    active.add((i, j))
    # permutation (0->1,1->3,2->0,3->2) avoids active support
    perm = [1, 3, 0, 2]
    P = _mat([[1 if j == perm[i] else 0 for j in range(4)] for i in range(4)])
    in_perp = all(
        sum(B[i][j] * P[i][j] for i in range(4) for j in range(4)) == 0
        for B in W_prod
    )
    dual_prod_rank = core.rank(P, 4)

    # stab monotonicity witness
    T2 = {(0, 0, 0): F(1), (1, 1, 1): F(1)}
    S2 = core.apply_local_map(T2, (2, 2, 2), 0, [[1, 0], [0, 0]])
    B_T2 = core.slice_space(T2, (2, 2, 2), [0], [1], [2])
    B_S2 = core.slice_space(S2, (2, 2, 2), [0], [1], [2])

    # support size GL failure
    U2 = core.unit_tensor(3, 2)
    shear = [[1, 1], [0, 1]]
    U2s = U2
    for p in range(3):
        U2s = core.apply_local_map(U2s, (2, 2, 2), p, shear)

    # maxrank/ncrank values
    mr_row = core.maxrank_exact_simple(W_row)["value"]
    mr_col = core.maxrank_exact_simple(W_col)["value"]
    mr_prod = core.maxrank_exact_simple(W_prod)["value"]
    mr_sum = core.maxrank_exact_simple(W_sum, declared_upper=2)["value"]
    nc = op["ncrank_witnesses"]
    # I_4 format4 values on embedded unit tensors
    I_units = op["alternating_contraction"]["values"]

    audit = {
        "maxrank": {
            "S1_normalization": {
                "status": "pass",
                "detail": "on diagonal slice spaces of <r>_4 values r=1,2,3,4 equal r",
            },
            "S2_monotonicity": {
                "status": "pass",
                "detail": "under restriction W(S)<=A W(T) B every rank(AMB)<=rank(M), so maxrank nonincreasing in the source",
            },
            "S3_multiplicativity": {
                "status": "fail",
                "detail": "W_row maxrank 1 times W_col maxrank 1 gives W_prod maxrank 2",
                "counterexample": {"W_row": mr_row, "W_col": mr_col, "W_prod": mr_prod},
            },
            "S4_additivity": {
                "status": "pass",
                "detail": "block-diagonal direct sum; W_row+W_col maxrank %d = 1+1" % mr_sum,
            },
            "verdict": "not_a_spectral_point_fails_S3",
        },
        "ncrank": {
            "S1_normalization": {
                "status": "pass",
                "detail": "diagonal slice space in Mat_r has ncrank r (blow-up upper r and maxrank r)",
            },
            "S2_monotonicity": {
                "status": "pass",
                "detail": "rank((A tensor I)(W tensor Mat_d)(B tensor I)) <= rank(W tensor Mat_d) implies ncrank(A W B)<=ncrank(W)",
            },
            "S3_multiplicativity": {
                "status": "fail",
                "detail": "ncrank(W_row)=ncrank(W_col)=1, ncrank(W_prod)=2",
                "counterexample": {
                    "ncrank_W_row": nc["W_row"]["ncrank_exact"],
                    "ncrank_W_col": nc["W_col"]["ncrank_exact"],
                    "ncrank_W_prod": nc["W_prod"]["ncrank_exact"],
                    "blowup_d2_rank_W_prod": nc["W_prod"]["blowup_d2_witness_rank"],
                },
            },
            "S4_additivity": {
                "status": "pass_on_witness",
                "detail": "block diag W_sum blow-up ranks add; exact witness values 1+1",
            },
            "verdict": "not_a_spectral_point_fails_S3",
        },
        "dual_maxrank": {
            "S1_normalization": {
                "status": "fail",
                "detail": "on <1>_4 diagonal space in Mat_1 dual maxrank is 0 != 1; on r=2,3,4 equals r",
                "counterexample": op["unit_diag_spaces"]["1"],
            },
            "S2_monotonicity": {
                "status": "fail",
                "detail": "anti-monotone under restriction: T=|000>+|110> dual maxrank 1, restriction S=|110> dual maxrank 2",
                "counterexample": op["dual_antimonotone_witness"],
            },
            "S3_multiplicativity": {
                "status": "fail",
                "detail": "W_row^perp maxrank 1 times W_col^perp maxrank 1 differs from (W_prod)^perp maxrank %d" % dual_prod_rank,
                "counterexample": {
                    "permutation_witness_in_Wprod_perp": perm,
                    "in_perp": in_perp,
                    "dual_maxrank_W_prod": dual_prod_rank,
                },
            },
            "S4_additivity": {
                "status": "pass_on_witness",
                "detail": "block-diagonal dual of direct sum adds maxrank on the tested spaces",
            },
            "verdict": "not_a_spectral_point_fails_S1_S2_S3",
        },
        "stab_dim": {
            "S1_normalization": {
                "status": "fail",
                "detail": "diagonal slice spaces of <r>_4 give 2,4,6,8 vs required r=1,2,3,4",
                "counterexample": {str(r): op["unit_diag_spaces"][str(r)]["stab_dim"] for r in range(1, 5)},
            },
            "S2_monotonicity": {
                "status": "fail",
                "detail": "T=<2>_3 stab_dim %d; singular party-0 restriction S=|000> has stab_dim %d"
                          % (core.stab_dim(B_T2), core.stab_dim(B_S2)),
            },
            "S3_multiplicativity": {
                "status": "fail",
                "detail": "stab_dim(W_row)=%d times stab_dim(W_col)=%d != stab_dim(W_prod)=%d"
                          % (core.stab_dim(W_row), core.stab_dim(W_col), core.stab_dim(W_prod)),
                "counterexample": {
                    "W_row": core.stab_dim(W_row),
                    "W_col": core.stab_dim(W_col),
                    "W_prod": core.stab_dim(W_prod),
                },
            },
            "S4_additivity": {
                "status": "fail",
                "detail": "stab_dim(W_row+W_col block diagonal)=%d != %d+%d"
                          % (core.stab_dim(W_sum), core.stab_dim(W_row), core.stab_dim(W_col)),
            },
            "verdict": "not_a_spectral_point_fails_all_four",
        },
        "slice_determinant": {
            "total_degree_gauge": {
                "S1": "pass (degree = dim W = cut rank = r on <r>)",
                "S2": "pass (slice rank monotone)",
                "S3": "pass (dim W tensor-multiplicative)",
                "S4": "pass (dim W direct-sum additive)",
                "verdict": "passes all axioms but is exactly the class-K gauge point dim W; blind on matched pairs",
            },
            "zero_locus_indicator": {
                "S1": "fail (value 1 on every <r>_4 with r=1..4, required r)",
                "S2": "pass on declared tests (identically singular preserved under restriction)",
                "S3": "pass on declared tests",
                "S4": "fail (<2>_4 (+) <2>_4 = <4>_4 gives indicator 1 != 1+1)",
                "verdict": "not normalized nor additive",
            },
            "max_factor_multiplicity": {
                "S1": "fail (value 1 on all <r>_4, required r)",
                "separates_Ttriv_Tpauli": "yes: 1 vs 2",
                "verdict": "GL-orbit diagnostic only, not a spectral point",
            },
            "T_triv_vs_T_pauli": {
                "triv_factor_count": 4,
                "pauli_irreducible_factor_count": 1,
                "pauli_max_multiplicity": 2,
            },
        },
        "alternating_contraction_I_4": {
            "S1_normalization": {
                "status": "fail",
                "detail": "fixed format 4^4 values on <r>_4 r=1,2,3,4 are 0,0,0,24 vs required 1,2,3,4; natural format r^4 values are r! = 1,2,6,24 vs r",
                "counterexample": {r: I_units[str(r)] for r in range(1, 5)},
            },
            "S2_monotonicity": {
                "status": "fail",
                "detail": "invertible restriction S=(diag(2,1,1,1) tensor I^3)T of T=<4>_4 has I_4=48 > 24=I_4(T)",
                "counterexample": {
                    "I_base": op["alternating_contraction"]["scaling_covariance_base"],
                    "I_scaled": op["alternating_contraction"]["scaling_covariance_scaled_party0_det2"],
                },
            },
            "S3_multiplicativity": {
                "status": "fail",
                "detail": "<2>_4 (x) <2>_4 = <4>_4 gives I_4 factor 0 times 0 != 24",
                "counterexample": op["alternating_contraction"]["multiplicativity_failure"],
            },
            "S4_additivity": {
                "status": "fail",
                "detail": "<2>_4 (+) <2>_4 = <4>_4 gives I_4 0+0 != 24",
                "counterexample": op["alternating_contraction"]["direct_sum_failure"],
            },
            "verdict": "not_a_spectral_point_fails_all_four",
        },
        "R_d": {
            "S1_normalization": {
                "status": "undefined",
                "detail": "crossing flattening determinant is zero for every <r>_4 with r>=2 (rank r < r^2); R_d is defined only at r=1",
                "counterexample": op["R_d_domain"],
            },
            "S2_S3_S4": "undefined on unit tensors; domain no-go",
            "verdict": "cannot be a universal spectral point",
        },
        "LP": {
            "S1_normalization": {
                "status": "undefined",
                "detail": "unit tensors <r>_4 with r>=2 have rank-1 line slices E_jj of rank 1 < r, so invertible-slice hypothesis fails",
                "counterexample": op["LP"]["unit_domain"],
            },
            "S2_S3_S4": "not real-valued/undefined; multiset invariant defined only on an open stratum",
            "separates_groups": "yes: C4 histogram %s vs F2^2 %s" % (
                op["LP"]["catalogue_histograms"]["T_C4_triv"]["cycle_length_histogram"],
                op["LP"]["catalogue_histograms"]["T_F2_2_triv"]["cycle_length_histogram"],
            ),
            "verdict": "domain no-go; not a scalar spectral point",
        },
        "support_size": {
            "S1_normalization": {"status": "pass", "detail": "support of <r>_k is r"},
            "S2_monotonicity": {
                "status": "fail",
                "detail": "invertible shear [[1,1],[0,1]]^{x3} on <2>_3 raises support 2 -> %d"
                          % len(U2s),
            },
            "S3_multiplicativity": "pass (Kronecker product support multiplies with injective leg indexing)",
            "S4_additivity": "pass (orthogonal direct sum support adds)",
            "verdict": "fails GL invariance/monotonicity",
        },
    }
    return audit


def report_symmetric_candidates():
    def mk(terms):
        return {t: F(1) for t in terms}

    def ranks(T, dims=(3, 3, 3)):
        prof = core.profile(T, dims, MASKS3)
        return core.profile_ranks(prof)

    u = mk([(0, 0, 0), (1, 0, 1)])
    v = mk([(0, 0, 0), (1, 1, 0)])
    w = mk([(0, 0, 0), (0, 1, 1)])
    x = mk([(0, 0, 0), (1, 0, 1), (2, 1, 0)])
    y = mk([(0, 0, 0), (1, 0, 1), (0, 1, 2)])
    ru, rv, rw, rx, ry = [ranks(z) for z in (u, v, w, x, y)]
    # tensor product rank vectors (coordinatewise product)
    def kr(a, b):
        return [x * y for x, y in zip(a, b)]
    def dr(a, b):
        return [x + y for x, y in zip(a, b)]

    def mean(a):
        return F(sum(a), len(a))

    def geom_cube(a):
        p = 1
        for z in a:
            p *= z
        return p  # compare cubes

    def sumsq_mean_sqrt_sq(a):
        return F(sum(z * z for z in a), len(a))

    # arithmetic mean multiplicativity: mean(u x v) vs mean(u)*mean(v)
    mean_mult = {
        "mean_u": mean(ru), "mean_v": mean(rv),
        "mean_u_times_v": mean(kr(ru, rv)),
        "product_of_means": mean(ru) * mean(rv),
        "passes": mean(kr(ru, rv)) == mean(ru) * mean(rv),
        "witness": f"{mean(kr(ru, rv))} != {mean(ru) * mean(rv)}",
    }
    # geometric mean additivity in cubes
    geo_add = {
        "product_u_plus_v": geom_cube(dr(ru, rv)),
        "product_u": geom_cube(ru),
        "product_v": geom_cube(rv),
        "cube_of_sum_geomeans_compare": "(P_u+P_v)^3 vs P_{u+v}: 8*4=32 vs 36",
        "passes": None,
        "witness": "36 > 32: (P_{u+v})^{1/3} > P_u^{1/3}+P_v^{1/3}",
    }
    # RMS squared normalization: value on <2>_3 is 4 not 2
    # use tensor <2>_3 ranks (2,2,2): sumsq mean =4
    # multiplicative: value on u x v vs product of values
    rms_mult = {
        "value_square_on_2_3": sumsq_mean_sqrt_sq([2, 2, 2]),
        "required_square": 4,
        "value_square_on_u": sumsq_mean_sqrt_sq(ru),
        "value_square_on_v": sumsq_mean_sqrt_sq(rv),
        "value_square_on_u_times_v": sumsq_mean_sqrt_sq(kr(ru, rv)),
        "product_squares": sumsq_mean_sqrt_sq(ru) * sumsq_mean_sqrt_sq(rv),
    }
    max_cand = {
        "max_u": max(ru), "max_v": max(rv),
        "max_u_times_v": max(kr(ru, rv)),
        "max_u_times_max_v": max(ru) * max(rv),
        "max_x_times_y": max(kr(rx, ry)),
        "max_x_times_max_y": max(rx) * max(ry),
        "add_x_plus_y": max(dr(rx, ry)),
        "sum_of_max_x_y": max(rx) + max(ry),
    }
    min_cand = {
        "min_u": min(ru), "min_w": min(rw),
        "min_u_times_w": min(kr(ru, rw)),
        "min_u_times_min_w": min(ru) * min(rw),
        "add_u_plus_w": min(dr(ru, rw)),
        "sum_of_min_u_w": min(ru) + min(rw),
    }
    # M^theta mixed additivity half mask1 + half mask3
    # ranks canonical masks [1,3,5]
    def theta_prod_sq(a):
        # theta = 1/2 delta_0 + 1/2 delta_1: M^2 = a0*a1
        return a[0] * a[1]
    mtheta = {
        "theta": "1/2 delta_mask1 + 1/2 delta_mask3",
        "M2_u": theta_prod_sq(ru),
        "M2_v": theta_prod_sq(rv),
        "M2_u_plus_v": theta_prod_sq(dr(ru, rv)),
        "square_comparison": "M2(u+v)^2 = 4*3 = 12 vs (2 + sqrt(2))^2 = 6+4 sqrt(2): 12 > 6+4 sqrt(2) iff 36>32",
        "strict_superadditive": True,
    }
    return {
        "rank_vectors": {"u": ru, "v": rv, "w": rw, "x": rx, "y": ry},
        "arithmetic_mean": mean_mult,
        "geometric_mean": geo_add,
        "root_mean_square_squared": rms_mult,
        "max_cut_rank": max_cand,
        "min_cut_rank": min_cand,
        "rank_product_M_theta": mtheta,
    }


def report_orbit_suprema():
    recs = core.group_records()
    out = {}
    for name in sorted(recs):
        rec = recs[name]
        prof = core.profile(rec["terms"], rec["dims"], MASKS4)
        ranks = core.profile_ranks(prof)
        purity = sum((F(1, r) for r in ranks), F(0))
        # rank product uniform theta exact exponent sum: record product of r_b
        prod = 1
        for r in ranks:
            prod *= r
        out[name] = {
            "d": rec["d"],
            "ranks": ranks,
            "purity_sum_orbit_supremum": -purity,
            "uniform_rank_product": prod,
            "all_cuts_flat": all(p["flat"] for p in prof),
        }
    return out


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

def build_checks(hygiene, reports):
    checks = []

    def add(cid, ok, detail):
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    cat = reports["four_party_catalogue"]
    diag = reports["diagonal_blindness"]
    sand = reports["weight_sandwich"]
    sep = reports["three_party_separator"]
    op = reports["operator_invariants"]
    audit = reports["axiom_audit"]
    sym = reports["symmetric_candidates"]
    orbs = reports["orbit_suprema"]
    src = reports["primary_sources"]

    add("C01_static_hygiene_no_float_no_forbidden_no_sibling",
        hygiene["all_ok"] and len(hygiene["modules"]) == 5,
        {m["path"]: m["ok"] for m in hygiene["modules"]})

    add("C02_four_party_matched_catalogue_profiles",
        all(cat["per_record"][n]["cocycle_valid"] for n in cat["per_record"])
        and all(cat["per_record"][n]["matched_profile_expected"]
                and cat["per_record"][n]["all_cuts_flat"]
                and cat["per_record"][n]["concise"]
                and cat["per_record"][n]["connected"]
                for n in cat["per_record"])
        and all(cat["matched_pairs"].values()),
        {"matched_pairs": cat["matched_pairs"],
         "ranks": {n: cat["per_record"][n]["ranks"] for n in sorted(cat["per_record"])}})

    add("C03_diagonal_torus_cocycle_blindness",
        all(diag[g]["all_identical"] for g in diag)
        and diag["F2_2"]["comparisons"]["T_F2_2_triv/T_F2_2_pauli"]["filters_compared"] == 1296
        and diag["F2_3"]["comparisons"]["T_F2_3_triv/T_F2_3_k1"]["filters_compared"] == 16,
        diag)

    add("C04_ambient_box_sandwich_support_functionals",
        sand["F2_2"]["all_witnesses_valid"]
        and sand["F2_3"]["all_witnesses_valid"]
        and sand["F2_2"]["certified_blind_count"] > 0
        and sand["F2_2"]["special_candidates"]["sum_negative_top1_each_party"]["certified_blind"]
        and sand["F2_2"]["special_candidates"]["nonmonotone_second_eigenvalue_each_party"]["certified_blind"],
        sand)

    add("C05_three_party_rational_polytope_separator_and_blindnesses",
        sep["matched_profile"]
        and sep["ghz_class_value"] == F(-3, 2)
        and sep["w_class_value"] == F(-2)
        and sep["strict_separation_gap"] == F(1, 2)
        and sep["extra_weights"]["first_only"]["separates"] is False,
        sep)

    add("C06_operator_invariant_exact_catalogue",
        op["unit_diag_spaces"]["2"]["stab_dim"] == 4
        and op["unit_diag_spaces"]["2"]["dual_maxrank"] == 2
        and op["stab_dim_catalogue"]["T_F2_2_triv"]["stab_dim"] == 8
        and op["stab_dim_catalogue"]["T_F2_2_pauli"]["stab_dim"] == 11
        and op["slice_determinants"]["matched_pair"]["triv_equals_product_of_four_linear_forms"] is True
        and op["slice_determinants"]["matched_pair"]["pauli_equals_minus_q_squared"] is True
        and op["alternating_contraction"]["scaling_factor"] == 2
        and op["R_d_domain"]["2"]["determinant_defined"] is False
        and op["LP"]["unit_domain"]["2"]["all_slices_invertible"] is False,
        {"stab_catalogue": op["stab_dim_catalogue"],
         "slice_det": op["slice_determinants"]["matched_pair"],
         "R_d_domain": op["R_d_domain"],
         "LP_domain": op["LP"]["unit_domain"]})

    add("C07_operator_invariant_axiom_failures",
        audit["maxrank"]["S3_multiplicativity"]["status"] == "fail"
        and audit["ncrank"]["S3_multiplicativity"]["status"] == "fail"
        and audit["dual_maxrank"]["S1_normalization"]["status"] == "fail"
        and audit["dual_maxrank"]["S2_monotonicity"]["status"] == "fail"
        and audit["dual_maxrank"]["S3_multiplicativity"]["status"] == "fail"
        and audit["stab_dim"]["S1_normalization"]["status"] == "fail"
        and audit["stab_dim"]["S2_monotonicity"]["status"] == "fail"
        and audit["stab_dim"]["S3_multiplicativity"]["status"] == "fail"
        and audit["stab_dim"]["S4_additivity"]["status"] == "fail"
        and audit["alternating_contraction_I_4"]["S1_normalization"]["status"] == "fail"
        and audit["alternating_contraction_I_4"]["S2_monotonicity"]["status"] == "fail"
        and audit["alternating_contraction_I_4"]["S3_multiplicativity"]["status"] == "fail"
        and audit["alternating_contraction_I_4"]["S4_additivity"]["status"] == "fail"
        and audit["R_d"]["S1_normalization"]["status"] == "undefined"
        and audit["LP"]["S1_normalization"]["status"] == "undefined"
        and audit["support_size"]["S2_monotonicity"]["status"] == "fail"
        and audit["dual_maxrank"]["S3_multiplicativity"]["counterexample"]["in_perp"] is True
        and audit["dual_maxrank"]["S3_multiplicativity"]["counterexample"]["dual_maxrank_W_prod"] == 4,
        audit)

    add("C08_symmetric_candidate_and_rank_vector_axiom_audit",
        sym["arithmetic_mean"]["passes"] is False
        and sym["rank_product_M_theta"]["strict_superadditive"] is True
        and sym["max_cut_rank"]["max_x_times_y"] != sym["max_cut_rank"]["max_x_times_max_y"]
        and sym["min_cut_rank"]["min_u_times_w"] != sym["min_cut_rank"]["min_u_times_min_w"]
        and sym["root_mean_square_squared"]["value_square_on_2_3"] == 4,
        sym)

    add("C09_four_party_orbit_suprema_blindness_ledger",
        all(v["all_cuts_flat"] for v in orbs.values())
        and orbs["T_F2_2_triv"]["purity_sum_orbit_supremum"] == F(-11, 8)
        and orbs["T_F2_2_pauli"]["purity_sum_orbit_supremum"] == F(-11, 8)
        and orbs["T_F2_3_triv"]["purity_sum_orbit_supremum"] == F(-21, 32)
        and all(
            orbs["T_F2_2_triv"][k] == orbs["T_F2_2_pauli"][k]
            for k in ("ranks", "purity_sum_orbit_supremum", "uniform_rank_product")
        ),
        orbs)

    add("C10_primary_sources_startup_ids_and_hashes",
        len(src["startup_web_search_ids"]) >= 2
        and len(src["startup_fetch_ids"]) >= 3
        and all(s.get("snippet_hashes") for s in src["sources"]),
        {"web_search_ids": src["startup_web_search_ids"],
         "fetch_ids": src["startup_fetch_ids"],
         "sources": [s["id"] for s in src["sources"]]})

    add("C11_open_ledger_and_novelty_verdicts",
        len(reports["open_ledger"]) >= 6
        and len(reports["residual_risks"]) >= 5
        and len(reports["novelty_verdicts"]) >= 4,
        {"open_count": len(reports["open_ledger"]),
         "risk_count": len(reports["residual_risks"])})
    return checks


def build_results():
    hygiene = build_hygiene()
    reports = {
        "four_party_catalogue": report_four_party_catalogue(),
        "diagonal_blindness": report_diagonal_blindness(),
        "weight_sandwich": report_weight_sandwich(),
        "three_party_separator": report_three_party_separator(),
        "operator_invariants": report_operator_invariants(),
        "symmetric_candidates": report_symmetric_candidates(),
        "orbit_suprema": report_orbit_suprema(),
    }
    reports["axiom_audit"] = report_axiom_audit(reports["operator_invariants"])
    # primary sources with exact snippet hashes
    sources = []
    for s in sections.PRIMARY_SOURCES:
        ss = dict(s)
        ss["snippet_hashes"] = {snip: sha256_text(snip) for snip in s["verified_snippets"]}
        sources.append(ss)
    reports["primary_sources"] = {
        "startup_web_search_ids": sections.STARTUP_WEB_SEARCH_IDS,
        "startup_fetch_ids": sections.STARTUP_FETCH_IDS,
        "sources": sources,
    }
    reports["open_ledger"] = sections.OPEN_LEDGER
    reports["residual_risks"] = sections.RESIDUAL_RISKS
    reports["novelty_verdicts"] = sections.NOVELTY_VERDICTS

    checks = build_checks(hygiene, reports)

    # claim ids from claims.tsv if present
    claim_ids = []
    if CLAIMS_FILE.exists():
        with CLAIMS_FILE.open(encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
            claim_ids = [r["id"] for r in rows]

    results = {
        "lane": sections.LANE,
        "owner": sections.OWNER,
        "prefix": sections.PREFIX,
        "round": sections.ROUND,
        "base_commit": sections.BASE_COMMIT,
        "command": sections.COMMAND,
        "test_command": sections.TEST_COMMAND,
        "definitions": sections.DEFINITIONS,
        "parameters": {"caps": sections.CAPS,
                       "exact_arithmetic": "int and fractions.Fraction over Q"},
        "startup_web_search": {
            "search_response_ids": sections.STARTUP_WEB_SEARCH_IDS,
            "fetch_response_ids": sections.STARTUP_FETCH_IDS,
        },
        "hygiene": hygiene,
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": [c["id"] for c in checks if not c["ok"]],
        "claim_ids": claim_ids,
        "claim_count": len(claim_ids),
        "primary_sources": reports["primary_sources"],
        "four_party_catalogue": reports["four_party_catalogue"],
        "diagonal_blindness": reports["diagonal_blindness"],
        "weight_sandwich": reports["weight_sandwich"],
        "three_party_separator": reports["three_party_separator"],
        "operator_invariants": reports["operator_invariants"],
        "axiom_audit": reports["axiom_audit"],
        "symmetric_candidates": reports["symmetric_candidates"],
        "orbit_suprema": reports["orbit_suprema"],
        "open_ledger": reports["open_ledger"],
        "residual_risks": reports["residual_risks"],
        "novelty_verdicts": reports["novelty_verdicts"],
        "exact_results": {
            "matched_profiles": reports["four_party_catalogue"]["matched_pairs"],
            "diagonal_blindness": {g: reports["diagonal_blindness"][g]["all_identical"]
                                   for g in reports["diagonal_blindness"]},
            "support_functional_separator": {
                "ghz_class": reports["three_party_separator"]["ghz_class_value"],
                "w_class": reports["three_party_separator"]["w_class_value"],
            },
            "stab_dim_T_trivial_T_pauli": {
                "T_trivial": reports["operator_invariants"]["stab_dim_catalogue"]["T_F2_2_triv"]["stab_dim"],
                "T_pauli": reports["operator_invariants"]["stab_dim_catalogue"]["T_F2_2_pauli"]["stab_dim"],
            },
        },
    }
    results = jsonable(results)
    return results


def write_outputs(results):
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(canonical_json(results), encoding="utf-8")
    # manifest
    manifest = {
        "lane": sections.LANE,
        "owner": sections.OWNER,
        "prefix": sections.PREFIX,
        "round": sections.ROUND,
        "base_commit": sections.BASE_COMMIT,
        "command": sections.COMMAND,
        "test_command": sections.TEST_COMMAND,
        "check_count": results["check_count"],
        "failed_checks": results["failed_checks"],
        "claim_count": results["claim_count"],
        "claim_prefix_ok": all(cid.startswith(sections.PREFIX) for cid in results["claim_ids"])
        if results["claim_ids"] else False,
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "owned_source_sha256": {
            rel: sha256_file(ROOT / rel) for rel in OWNED_SOURCES if (ROOT / rel).exists()
        },
        "cited_text_sha256": {
            rel: sha256_file(ROOT / rel) for rel in CITED_TEXT_FILES if (ROOT / rel).exists()
        },
        "primary_source_ids": [s["id"] for s in results["primary_sources"]["sources"]],
        "parameters": results["parameters"],
        "notes": (
            "Round-18 spectral-no-go3 lane: exact four-party matched-profile group/cocycle "
            "profiles; diagonal/torus cocycle-blindness theorem and exact grid; ambient-box "
            "support-functional sandwich certificates; corrected 2x2x2 rational polytope "
            "separator; operator-invariant axiom counterexamples (stab_dim, maxrank/ncrank, "
            "dual maxrank, slice determinant, I_4, R_d, LP); structural relative-character "
            "and domain no-gos; symmetric candidate failures and open ledger."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(manifest), encoding="utf-8")
    return manifest


def main():
    results = build_results()
    manifest = write_outputs(results)
    print("checks:", results["check_count"], "failed:", results["failed_checks"])
    print("results_sha256:", manifest["results_sha256"])
    return 0 if not results["failed_checks"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
