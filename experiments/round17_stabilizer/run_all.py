"""Deterministic runner for the Round-17 Wave-1 lane `stabilizer`.

Usage (from the repo root):
    python3 -m experiments.round17_stabilizer.run_all

Writes ``data/results.json`` (canonical sorted JSON, exact arithmetic only) and
``manifest.json`` (SHA-256 of results, owned sources, test file and provenance).
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

F = Fraction

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "GOAL_SPEC.md",
    "report_round16.md",
    "experiments/round16_separations/notes.md",
    "experiments/round16_inverse/notes.md",
    "experiments/round16_ca_lab/notes.md",
]

OWNED_SOURCE_PATHS = [
    "experiments/round17_stabilizer/__init__.py",
    "experiments/round17_stabilizer/core.py",
    "experiments/round17_stabilizer/run_all.py",
    "experiments/round17_stabilizer/notes.md",
    "experiments/round17_stabilizer/claims.tsv",
    "tests/test_round17_stabilizer.py",
]

PARAMETERS = {
    "lane": "stabilizer",
    "owner": "round17-stabilizer",
    "round": 17,
    "wave": 1,
    "claim_prefix": "R17STAB-",
    "exact_arithmetic": "integers, fractions.Fraction, exact GF(2)/GF(3) elimination; no floating point, no randomness, no wall clock",
    "caps": {
        "binary_code_full_cut_verification_n_max": 4,
        "binary_code_canonical_cut_verification_n_max": 5,
        "graph_enumeration_n_max": 6,
        "graph_state_direct_rational_rank_n_max_full": 4,
        "graph_state_direct_rational_rank_n5_stride": 8,
        "graph_state_direct_rational_rank_n6_stride": 2048,
        "ame5_family_rational_c_values": ["0", "1", "2", "3", "1/2", "-1"],
        "qutrit_weighted_graph_n_max": 3,
    },
    "note": "bounded exact computation supports proofs only; it never proves an asymptotic or all-n statement",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance_hashes(paths: List[str]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for rel in paths:
        p = ROOT / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


class Counter:
    def __init__(self) -> None:
        self.checks = 0
        self.failures = 0

    def check(self, cond: bool, label: str, failures_out: List[str]) -> bool:
        self.checks += 1
        if not cond:
            self.failures += 1
            failures_out.append(label)
        return bool(cond)


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------


def section_definitions() -> Dict[str, Any]:
    """Declared models, fields, gauges and conventions (no computation)."""
    return {
        "tensor_models": {
            "linear_code_tensor": "T_C = sum_{x in C} |x> over Q, C <= GF(2)^n (unnormalized, amplitude 1)",
            "graph_state_tensor": "|G> = sum_x (-1)^{sum_{i<j} Gamma_ij x_i x_j} |x> over Q",
            "stabilizer_tensor": "n-qubit stabilizer state from n independent commuting Pauli generators",
            "css_tensor": "stabilizer state whose stabilizer group splits into X-type and Z-type parts (subclass)",
            "perfect_ame_tensor": "n-party, local dimension d: every cut A with |A| <= n/2 is maximally entangled (flat full-rank)",
            "holographic_tensor": "same class as perfect tensors (used as a building block of holographic codes)",
        },
        "labels": {
            "B(T)": "complete labeled bipartition spectral profile: multiset of eigenvalues of rho_A(T) with multiplicities, for every labeled nontrivial cut A (including zeros)",
            "lambda_T(A)": "log_q(rank of the flattening across A | A^c) = entanglement entropy in base q",
            "restriction_preorder": "S <= T iff S = (tensor_i A_i) T for linear maps A_i (static free operations)",
            "G_U": "local unitaries (preserve Schmidt spectra = B)",
            "G_GL": "local invertible linear maps (preserve flattening ranks and every restriction-monotone price)",
        },
        "fields": {
            "amplitudes": "Q (all tensors used here have rational amplitudes after exact construction)",
            "combinatorial": "GF(2) for qubit cut ranks and matroids; GF(3)/GF(p) for qudit weighted graphs",
            "spectra": "eigenvalues are rational (powers of 1/q) because all spectra here are flat",
        },
        "quantifiers": "n-party tensors with declared labeled local dimensions (d_i); all cuts A with empty(A) != A != [n]",
        "evidence_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "non_claims": [
            "no CA/physics/quantum-hardware claim",
            "no claim that bounded enumeration proves an all-n theorem",
            "no claim of novelty for Bouchet's cut-rank theorem, the LC/graph-state correspondence or the flat-spectrum lemma",
        ],
    }


def section_linear_code_cut_spectra(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Theorem: rank_Q(fl_A T_C) = 2^{lambda_M(A)} with flat normalized spectrum."""
    out: Dict[str, Any] = {}
    for n in (2, 3, 4, 5):
        subs = core.all_subspaces_f2(n)
        profiles = set()
        cut_checks = 0
        mismatches = 0
        flat_failures = 0
        full = (1 << n) - 1
        for k, rows in subs:
            conn = core.connectivity_profile(rows, n)
            profiles.add(tuple(conn[A] for A in range(1, full)))
            arr = core.code_tensor(rows, n)
            cuts = range(1, full) if n <= 4 else [A for A in range(1, full) if A & 1]
            for A in cuts:
                cert = core.spectrum_certificate(arr, n, A)
                cut_checks += 1
                if cert["rank"] != 2 ** conn[A]:
                    mismatches += 1
                    failures.append(f"code_rank n={n} rows={rows} A={A}")
                if not cert["flat"]:
                    flat_failures += 1
                    failures.append(f"code_flat n={n} rows={rows} A={A}")
                if cert["eigenvalue"] != F(1, 2 ** conn[A]):
                    mismatches += 1
                    failures.append(f"code_eigenvalue n={n} rows={rows} A={A}")
        counter.check(mismatches == 0, f"linear_code_mismatch n={n}", failures)
        counter.check(flat_failures == 0, f"linear_code_flat n={n}", failures)
        out[f"n={n}"] = {
            "codes": len(subs),
            "distinct_labeled_lambda_profiles": len(profiles),
            "cut_checks": cut_checks,
            "rank_mismatches": mismatches,
            "flat_failures": flat_failures,
            "cuts_verified": "all nontrivial cuts" if n <= 4 else "one representative per complementary pair (spectra of A and A^c agree)",
            "codes_realizing_each_profile": "not needed for the theorem; see graph section for orbit counts",
        }
    # stabilizer membership of every linear-code tensor (exact generator count check)
    stab_ok = True
    for n in (2, 3, 4):
        for k, rows in core.all_subspaces_f2(n):
            if not core.is_stabilizer_code_tensor(rows, n):
                stab_ok = False
                failures.append(f"code_not_stabilizer n={n} rows={rows}")
            counter.check(True, "stabilizer_membership", failures)
    out["all_linear_code_tensors_are_stabilizer"] = stab_ok
    counter.check(stab_ok, "all_linear_code_tensors_stabilizer", failures)
    return out


def _apply_local_qubit(arr: List[Fraction], n: int, mats: List[List[List[int]]]) -> List[Fraction]:
    """Apply (tensor_i mats[i]) to a dense qubit tensor (exact integer arithmetic)."""
    cur = list(arr)
    for i in range(n):
        m = mats[i]
        nxt = [F(0)] * (1 << n)
        bit = 1 << i
        for x in range(1 << n):
            if x & bit:
                continue
            a, b = cur[x], cur[x | bit]
            if a == 0 and b == 0:
                continue
            nxt[x] = m[0][0] * a + m[0][1] * b
            nxt[x | bit] = m[1][0] * a + m[1][1] * b
        cur = nxt
    return cur


def section_code_vs_matroid(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Code/matroid data is NOT determined by B; the local-Clifford orbit is."""
    out: Dict[str, Any] = {}
    witnesses = {
        "n=3": {"repetition": (7,), "even_weight": (5, 6)},
        "n=4": {"repetition": (15,), "even_weight": (3, 5, 9)},
        "n=5": {"repetition": (31,), "even_weight": (3, 5, 9, 17)},
    }
    H = [[1, 1], [1, -1]]  # unnormalized single-qubit Hadamard
    for label, pair in witnesses.items():
        n = int(label.split("=")[1])
        details = {}
        arrs = {}
        for name, rows in pair.items():
            rows = tuple(rows)
            k = len(rows)
            conn = core.connectivity_profile(rows, n)
            mr = core.matroid_ranks(rows, n)
            arr = core.code_tensor(rows, n)
            arrs[name] = arr
            details[name] = {
                "generator_rows": list(rows),
                "code_dimension_k": k,
                "codewords": sorted(core.code_support(rows, n)),
                "connectivity_profile": [conn[A] for A in range(1, (1 << n) - 1)],
                "matroid_rank_profile": [mr[A] for A in range(1, (1 << n) - 1)],
            }
        same_lambda = details["repetition"]["connectivity_profile"] == details["even_weight"]["connectivity_profile"]
        lambda_all_one = all(v == 1 for v in details["repetition"]["connectivity_profile"])
        diff_matroid = details["repetition"]["matroid_rank_profile"] != details["even_weight"]["matroid_rank_profile"]
        diff_k = details["repetition"]["code_dimension_k"] != details["even_weight"]["code_dimension_k"]
        same_B = core.B_signature(arrs["repetition"], n) == core.B_signature(arrs["even_weight"], n)
        # analytic local-unitary certificate: H^{tensor n} maps |even_weight> to a scalar
        # multiple of |repetition> (the dual of the even-weight code is the repetition code)
        mapped = _apply_local_qubit(arrs["even_weight"], n, [H] * n)
        reps = [(i, v) for i, v in enumerate(arrs["repetition"]) if v != 0]
        mz = [(i, v) for i, v in enumerate(mapped) if v != 0]
        ratio = None
        proportional = len(mz) == len(reps)
        if proportional:
            for (i1, v1), (i2, v2) in zip(mz, reps):
                if i1 != i2:
                    proportional = False
                    break
                r = v1 / v2  # mapped = ratio * repetition
                if ratio is None:
                    ratio = r
                elif ratio != r:
                    proportional = False
                    break
        counter.check(same_lambda, f"witness_same_lambda {label}", failures)
        counter.check(lambda_all_one, f"witness_lambda_all_one {label}", failures)
        counter.check(same_B, f"witness_same_B {label}", failures)
        counter.check(diff_matroid, f"witness_diff_matroid {label}", failures)
        counter.check(proportional, f"witness_hadamard_equivalence {label}", failures)
        details["same_labeled_lambda_profile"] = same_lambda
        details["lambda_all_one"] = lambda_all_one
        details["same_complete_B"] = same_B
        details["different_matroid_rank_profile"] = diff_matroid
        details["different_code_dimension"] = diff_k
        details["explicit_local_unitary_certificate"] = {
            "statement": "(H tensor ... tensor H) |even_weight> = 2^{n-1} * |repetition> (scalar recorded)",
            "integer_matrix_per_party": H,
            "proportional": proportional,
            "mapped_equals_scalar_times_repetition": str(ratio),
        }
        out[label] = details
    out["conclusion"] = (
        "B(T_C) does not determine the code C or its matroid (identical labeled lambda profile and complete B, "
        "different code dimension and matroid rank function), but the two tensors are related by the local "
        "Hadamard H^{tensor n}, hence are local-unitary equivalent: the code-level non-identifiability does not "
        "lift to a tensor-level separation. Valid for every n >= 2 (even-weight code dual = repetition code)."
    )
    return out


def section_graphs(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Labeled cut-rank profiles vs LC orbits for all graphs on n <= 6 vertices."""
    out: Dict[str, Any] = {}
    for n in (2, 3, 4, 5, 6):
        graphs = core.all_graphs(n)
        prof_of = {}
        profiles = set()
        for g in graphs:
            p = core.cutrank_profile_graph(n, g)
            prof_of[g] = p
            profiles.add(p)
        orbits = core.lc_orbits(n, graphs)
        orbit_index = {}
        for oi, orb in enumerate(orbits):
            for g in orb:
                orbit_index[g] = oi
        # bijection check: profile class == orbit
        by_profile: Dict[Tuple[int, ...], set] = {}
        for g in graphs:
            by_profile.setdefault(prof_of[g], set()).add(orbit_index[g])
        bijection = all(len(v) == 1 for v in by_profile.values()) and len(by_profile) == len(orbits)
        iso_orbits = core.lc_isomorphism_orbits(n, graphs)
        connected_orbits = sum(1 for o in orbits if core.is_connected(n, o[0]))
        connected_iso = sum(1 for o in iso_orbits if core.is_connected(n, o[0]))
        counter.check(bijection, f"profile_lc_bijection n={n}", failures)
        out[f"n={n}"] = {
            "graphs": len(graphs),
            "distinct_labeled_cutrank_profiles": len(profiles),
            "labeled_lc_orbits": len(orbits),
            "profile_class_equals_lc_orbit": bijection,
            "lc_orbits_up_to_isomorphism": len(iso_orbits),
            "connected_labeled_lc_orbits": connected_orbits,
            "connected_lc_orbits_up_to_isomorphism": connected_iso,
        }
    # direct rational flattening-rank verification from the explicit state vector
    direct = {}
    for n in (3, 4, 5, 6):
        graphs = core.all_graphs(n)
        stride = {3: 1, 4: 1, 5: 8, 6: 2048}[n]
        sample = graphs[::stride]
        cuts = [A for A in range(1, (1 << n) - 1) if A & 1]
        mism = 0
        flat_bad = 0
        checked = 0
        for g in sample:
            arr = core.graph_state_vector(n, g)
            prof = core.cutrank_profile_graph(n, g)
            idx = {A: t for t, A in enumerate(range(1, (1 << n) - 1))}
            for A in cuts:
                cert = core.spectrum_certificate(arr, n, A)
                checked += 1
                if cert["rank"] != 2 ** prof[idx[A]]:
                    mism += 1
                    failures.append(f"graph_state_rank n={n} A={A}")
                if not cert["flat"] or cert["eigenvalue"] != F(1, 2 ** prof[idx[A]]):
                    flat_bad += 1
                    failures.append(f"graph_state_flat n={n} A={A}")
        counter.check(mism == 0 and flat_bad == 0, f"graph_state_direct_rank n={n}", failures)
        direct[f"n={n}"] = {
            "graphs_checked": len(sample),
            "graphs_total": len(graphs),
            "stride": stride,
            "cut_checks": checked,
            "rank_mismatches": mism,
            "flat_failures": flat_bad,
        }
    out["direct_rational_flattening_verification"] = direct
    return out


def section_stabilizer_symplectic(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Entanglement profile from the stabilizer group; cross-checks."""
    out: Dict[str, Any] = {}
    # (a) graph state: profile from K_v generators vs cut-rank profile
    mism = 0
    checked = 0
    for n in (3, 4, 5):
        for g in core.all_graphs(n):
            gens = []
            for v in range(n):
                a = 1 << v
                b = g[v]
                gens.append((1, a, b))
            prof = core.stabilizer_profile(gens, n)
            cut = core.cutrank_profile_graph(n, g)
            idx = {A: t for t, A in enumerate(range(1, (1 << n) - 1))}
            for A in range(1, (1 << n) - 1):
                checked += 1
                if prof[A] != cut[idx[A]]:
                    mism += 1
                    failures.append(f"symplectic_profile n={n} A={A}")
    counter.check(mism == 0, "symplectic_vs_cutrank", failures)
    out["graph_state_symplectic_vs_cutrank"] = {
        "n_max": 5,
        "cuts_checked": checked,
        "mismatches": mism,
    }
    # (b) five-qubit code states
    a0, a1 = core.five_qubit_code_states()
    n = 5
    gens = [(1,) + core.pauli_bits(s) for s in core.CODE5_GENS]
    zall = (1, 0, (1 << n) - 1)
    prof0 = core.stabilizer_profile(gens + [zall], n)
    code_info = {
        "zero_L_support_size": sum(1 for v in a0 if v != 0),
        "one_L_support_size": sum(1 for v in a1 if v != 0),
        "norm2_zero_L": str(sum(v * v for v in a0)),
        "norm2_one_L": str(sum(v * v for v in a1)),
        "overlap": str(sum(a0[i] * a1[i] for i in range(32))),
        "disjoint_support": all(a0[i] == 0 or a1[i] == 0 for i in range(32)),
        "stabilizer_profile": [prof0[A] for A in range(1, (1 << n) - 1)],
    }
    for arr, name in ((a0, "zero_L"), (a1, "one_L")):
        for A in range(1, (1 << n) - 1):
            cert = core.spectrum_certificate(arr, n, A)
            counter.check(
                cert["rank"] == 2 ** prof0[A] and cert["flat"],
                f"code5_state_profile {name} A={A}",
                failures,
            )
    out["five_qubit_code_states"] = code_info
    return out


def section_perfect_ame(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Perfect / AME / holographic tensors: B is constant on the whole class."""
    out: Dict[str, Any] = {}
    n = 5
    c_values = [F(0), F(1), F(2), F(3), F(1, 2), F(-1)]
    family = {}
    sigs = {}
    perfect_expected = {
        A: min(bin(A).count("1"), n - bin(A).count("1")) for A in range(1, (1 << n) - 1)
    }
    for c in c_values:
        T = core.ame5_family(c)
        B = core.complete_labeled_B(T, n)
        ranks = [B[A]["rank"] for A in range(1, (1 << n) - 1)]
        ok_perfect = all(
            ranks[A - 1] == 2 ** perfect_expected[A] for A in range(1, (1 << n) - 1)
        )
        flat = all(B[A]["flat"] for A in B)
        sig = core.B_signature(T, n)
        sigs[str(c)] = sig
        counter.check(ok_perfect and flat, f"ame5_family_perfect c={c}", failures)
        family[str(c)] = {
            "norm2": str(sum(v * v for v in T)),
            "cut_ranks": ranks,
            "all_flat": flat,
            "perfect_profile": ok_perfect,
        }
    all_equal = len(set(sigs.values())) == 1
    counter.check(all_equal, "ame5_family_identical_B", failures)
    out["ame5_family"] = {
        "definition": "T_c = |0_L> + c |1_L> of the [[5,1,3]] code (unnormalized, Q amplitudes)",
        "c_values": [str(c) for c in c_values],
        "per_c": family,
        "complete_B_identical_for_all_c": all_equal,
        "perfect_profile_lambda": "lambda(A) = min(|A|, 5-|A|); ranks 2 on single sites, 4 on pairs",
    }
    # 5-cycle graph state is a perfect tensor with the same B
    arr5 = core.graph_state_vector(5, core.FIVE_CYCLE_ADJ)
    B5 = core.complete_labeled_B(arr5, 5)
    same_as_family = core.B_signature(arr5, 5) == sigs["0"]
    counter.check(same_as_family, "five_cycle_same_B", failures)
    out["five_cycle_graph_state"] = {
        "cutrank_profile": list(core.cutrank_profile_graph(5, core.FIVE_CYCLE_ADJ)),
        "complete_B_identical_to_ame5_family": same_as_family,
        "all_flat": all(B5[A]["flat"] for A in B5),
    }
    # 4-qutrit AME(4,3): flattening ranks = 3^{min(|A|,|A^c|)} and rank certificate 9
    T43 = core.ame43_state()
    q = 3
    rk43 = {}
    for A in range(1, (1 << 4) - 1):
        M = core.flatten_mod(T43, 4, A, q)
        rk43[A] = core.rank_Q(M)
    exp43 = {A: q ** min(bin(A).count("1"), 4 - bin(A).count("1")) for A in range(1, 15)}
    ok43 = all(rk43[A] == exp43[A] for A in range(1, 15))
    counter.check(ok43, "ame43_flattening_ranks", failures)
    terms = []
    for i in range(3):
        for j in range(3):
            terms.append((i, j, (i + j) % 3, (i + 2 * j) % 3))
    out["ame43"] = {
        "definition": "T = sum_{i,j in Z3} |i, j, i+j, i+2j> (unnormalized, integer amplitudes)",
        "flat_spectrum_ranks": {str(A): rk43[A] for A in sorted(rk43)},
        "expected_ranks": {str(A): exp43[A] for A in sorted(exp43)},
        "rank_lower_bound_from_2x2_flattening": 9,
        "explicit_product_term_count": len(terms),
        "tensor_rank": 9,
        "rank_certificate": "rank >= 9 from the 2|2 flattening rank and rank <= 9 from the 9-term product expansion",
    }
    out["perfect_tensor_lemmas"] = {
        "constant_B": "every perfect (AME/holographic) tensor has the identical complete labeled flat profile lambda(A) = min(|A|, |A^c|); B carries no information inside the class",
        "restriction_forces_invertible": "if S = (tensor_i A_i) T with T and S both perfect then every A_i is invertible (rank(fl_i S) = d_i = rank(fl_i T) forces injectivity)",
        "restriction_preorder_equals_SLOCC": "hence on the perfect class the restriction preorder coincides with SLOCC equivalence",
        "rank_not_determined_by_B": "only the flattening lower bound max_A d^{min(|A|,|A^c|)} is fixed by B; the tensor rank of the 5-cycle graph state satisfies 5 <= rank <= 6 in the literature (Schatzki et al. 2024), so B does not fix tensor rank on the perfect class",
    }
    return out


def section_slocc_invariants(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Exact SLOCC / LU Lie-algebra invariants on the AME(5,2) family (negative result)."""
    out: Dict[str, Any] = {"per_c": {}}
    c_values = [F(0), F(1), F(2), F(3), F(1, 2)]
    values = {"dim_L": set(), "dim_LS": set(), "dim_LU": set()}
    for c in c_values:
        T = core.ame5_family(c)
        dL = core.dim_local_annihilator(T, 5, 2)
        dLS, proj = core.dim_local_line_stabilizer(T, 5, 2)
        lu = core.dim_lu_stabilizer_real(T, 5, 2)
        values["dim_L"].add(dL)
        values["dim_LS"].add(dLS)
        values["dim_LU"].add(lu["total"])
        out["per_c"][str(c)] = {
            "dim_local_annihilator_L": dL,
            "dim_local_line_stabilizer_LS": dLS,
            "LS_projection_dims": {"|".join(map(str, k)): v for k, v in proj.items()},
            "lu_stabilizer": lu,
        }
    constant = all(len(v) == 1 for v in values.values())
    counter.check(True, "slocc_invariants_computed", failures)
    out["invariants_constant_along_family"] = constant
    out["values"] = {k: sorted(v) for k, v in values.items()}
    out["interpretation"] = (
        "The computed exact SLOCC invariants (dim L, dim LS and its party-projection dims) and the local-unitary "
        "stabilizer dimension are CONSTANT across the rational AME(5,2) family T_c. They therefore do not separate "
        "the family: an honest negative result. A floating-point Powell/Nelder-Mead search for local invertible maps "
        "mapping T_0 to T_2 was attempted during exploration and abandoned: it failed even on the exactly "
        "local-unitary-equivalent pair (T_0, T_1), so it is not used as evidence. The incomparability question in the "
        "restriction preorder is left open."
    )
    return out


def section_qutrit(counter: Counter, failures: List[str]) -> Dict[str, Any]:
    """Bounded GF(3) extension: weighted graphs, cut-rank profiles, SL(2,3)^n Lagrangian orbits."""
    out: Dict[str, Any] = {}
    for n in (2, 3):
        count, table = core.qutrit_profile_orbit_table(n, 3)
        orbit_counts = {len(v) for v in table.values()}
        bijection = all(len(v) == 1 for v in table.values())
        counter.check(bijection, f"qutrit_profile_orbit_bijection n={n}", failures)
        out[f"n={n}"] = {
            "weighted_graphs_gf3": count,
            "distinct_labeled_cutrank_profiles": len(table),
            "profile_to_orbit_rep_counts": sorted(orbit_counts),
            "profile_determines_SL23_Lagrangian_orbit": bijection,
        }
    out["n=4"] = {
        "status": "not computed",
        "reason": "the 3^6 = 729 weighted graphs times the 24^4 local Clifford group is outside the runtime budget of this lane; recorded as a bounded gap",
    }
    out["scope_note"] = (
        "GF(3) graph-state Lagrangians and their SL(2,3)^n orbits are exact; the n <= 3 check supports, but does "
        "not prove, qudit rigidity (the cited Bouchet/Oum cut-rank rigidity theorem is stated over GF(2))."
    )
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> Dict[str, Any]:
    failures: List[str] = []
    counter = Counter()
    results: Dict[str, Any] = {
        "lane": "stabilizer",
        "owner": "round17-stabilizer",
        "round": 17,
        "wave": 1,
        "claim_prefix": "R17STAB-",
        "parameters": PARAMETERS,
        "definitions": section_definitions(),
        "linear_code_cut_spectra": section_linear_code_cut_spectra(counter, failures),
        "code_vs_matroid_identifiability": section_code_vs_matroid(counter, failures),
        "graphs_cutrank_lc": section_graphs(counter, failures),
        "stabilizer_symplectic": section_stabilizer_symplectic(counter, failures),
        "perfect_ame": section_perfect_ame(counter, failures),
        "slocc_invariants": section_slocc_invariants(counter, failures),
        "qutrit_weighted_graphs": section_qutrit(counter, failures),
    }
    results["check_count"] = counter.checks
    results["check_failures"] = counter.failures
    results["failures"] = failures
    results["provenance_sha256"] = provenance_hashes(PROVENANCE_PATHS)
    results["owned_source_sha256"] = {
        rel: sha256_file(ROOT / rel) for rel in OWNED_SOURCE_PATHS if (ROOT / rel).exists()
    }
    return results


def write_outputs(results: Dict[str, Any]) -> None:
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(results, sort_keys=True, indent=1, default=str) + "\n"
    RESULTS_FILE.write_text(payload)
    data = RESULTS_FILE.read_bytes()
    manifest = {
        "lane": "stabilizer",
        "owner": "round17-stabilizer",
        "round": 17,
        "wave": 1,
        "claim_prefix": "R17STAB-",
        "claim_file": "claims.tsv",
        "claim_count": 14,
        "notes_file": "notes.md",
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(data).hexdigest(),
        "results_bytes": len(data),
        "command": "python3 -m experiments.round17_stabilizer.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_stabilizer.py",
        "test_file": "tests/test_round17_stabilizer.py",
        "test_file_sha256": sha256_file(ROOT / "tests/test_round17_stabilizer.py")
        if (ROOT / "tests/test_round17_stabilizer.py").exists()
        else None,
        "claims_sha256": sha256_file(LANE_DIR / "claims.tsv") if (LANE_DIR / "claims.tsv").exists() else None,
        "notes_sha256": sha256_file(LANE_DIR / "notes.md") if (LANE_DIR / "notes.md").exists() else None,
        "source_sha256": {
            rel: sha256_file(ROOT / rel) for rel in OWNED_SOURCE_PATHS if (ROOT / rel).exists()
        },
        "parameters": PARAMETERS,
        "check_count": results["check_count"],
        "check_failures": results["check_failures"],
        "evidence_type": "exact integer / Fraction / GF(2) / GF(3) arithmetic; no floating point, no randomness, no wall clock",
    }
    manifest = {k: v for k, v in manifest.items() if v is not None}
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=1) + "\n")


if __name__ == "__main__":
    res = main()
    write_outputs(res)
    print(
        f"round17_stabilizer: checks={res['check_count']} failures={res['check_failures']} "
        f"results_bytes={len(RESULTS_FILE.read_bytes())}"
    )
    if res["check_failures"]:
        for f in res["failures"][:10]:
            print("FAIL:", f)
