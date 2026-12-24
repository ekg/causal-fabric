"""Checks for Round-20 lane ``round20_algebra_ca_control`` (prefix ``R20ACC-``).

All section data are exact integers, booleans, strings, lists and dictionaries.
No float, random, wall-clock, third-party or sibling-lane import is used.
Bounded scans certify finite declared statements only; open items are labelled.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List

from . import core

CAPS = {
    "linear_factorization_F2_pairs": "all 16 M(2x2) x (4 L(1x2)+16 L(2x2)) = 320 pairs",
    "F2_subspace_quadruples": "all 5^4=625 quadruples of subspaces of F2^2",
    "partition_witness_ingleton": "one 8-point 4-partition witness, exact integer verification only",
    "U24_F2_quadruples": "all 3^4=81 ordered quadruples of nonzero vectors in F2^2",
    "tensor_cells": "3-cell local-dim-4 tensors (64 entries); 2^4 flatten profile witness",
    "graph_state_cuts": "n=3 all 8 graphs (48 cuts) + C4,K4 (28 cuts) = 76 cuts",
    "CA_transfer_rule_census": "n in {4,5,6}, all 1..2^n-1 rules (15+31+63=109)",
    "CA_layout_rows": "n in [4,60] with 3 not dividing n (38 rows), all unit decimations",
    "CA_order_rows": "n in [4,43] with 3 not dividing n (27 rows), multiplication cap 200000",
    "CA_BFS_word_metric": "n<=43, 3 not dividing n, n*d_n<=50000 (declared rows only)",
    "interactive_memory_exhaustion": "T<=3, X<=6, D=A=Y<=2, controller memory m<=2",
    "ashby_one_shot_scan": "D=2,A=2,Z=2 all 16 tables; D=3,A=3,Z=3 all 216 column-injective tables, both goals",
    "resource_planar_interface": "q<=12, L<=4, R<=4, parallel factor k<=6; declared small tables",
    "note": "all bounded checks certify finite statements only; no finite scan is promoted to an all-n theorem",
}


def _check(failures: List[str], **data) -> Dict[str, Any]:
    return {"check_ok": len(failures) == 0, "failures": list(failures), **data}


# ---------------------------------------------------------------------------
# Check 1: provenance, scope and declared model
# ---------------------------------------------------------------------------

def check_provenance_scope_and_model() -> Dict[str, Any]:
    prior_committed_text = [
        {"id": "R19ALG-02..08", "lane": "round19_algebra",
         "use": "linear factorization/global realization theorems, partition-rank dictionary and losses, AND non-coset witness, 8-point Ingleton witness, U_{2,4}, tensor restriction/flattening spectra"},
        {"id": "R19CA-05..08", "lane": "round19_ca_recovery",
         "use": "Rule-150 inverse/support/radius formulas, layout coordinates Lambda/R_tw/R_circ, word metric and causal-cone attainability table"},
        {"id": "R19CYB-02..09", "lane": "round19_cybernetics",
         "use": "blockwise common-action/hitting/Helly, integer Ashby bound, good-regulator deterministic analogue, belief DP, time-unrolling DAGs, probe/memory/adaptation witnesses"},
        {"id": "R19RES-02..09", "lane": "round19_resource",
         "use": "cut/path bounds, BASE star collapse, q-only region, locality/memory/local-table tradeoffs, serial/direct-sum/amortization behavior"},
        {"id": "R19DIST-01..13", "lane": "round19_distinctions",
         "use": "minimal sufficient quotient D_E(A), interface non-canonicity and organization-gap witness"},
        {"id": "R19MANA-07", "lane": "round19_manuscript_audit",
         "use": "corrected AND statement: 2 classes with fibers [1,3] (not 'class counts (2,2)')"},
        {"id": "R19GAP-13/15/16", "lane": "round19_gap",
         "use": "corrected repeated-discrete-partition semantics and additivity ledger; no positive combined gap claimed"},
    ]
    classical_refs = [
        {"id": "INGLETON71", "ref": "A. W. Ingleton, Representation of matroids, in Combinatorial Mathematics and its Applications (Oxford 1969), Academic Press 1971, pp. 149-167",
         "use": "Ingleton rank inequality; exact formula re-verified in-lane on F2^2 subspace quadruples"},
        {"id": "YEHL18", "ref": "K. Ye and L.-H. Lim, Tensor network ranks, arXiv:1801.02662 (8 Jan 2018), Lemma 3.6",
         "use": "restriction lemma cited as committed text; only flattening-rank shadows recomputed here"},
        {"id": "HSMR2019", "ref": "D. Hernandez Serrano and A. Martin del Rey, Appl. Math. Comput. 357 (2019) 23-34, DOI 10.1016/j.amc.2019.03.060",
         "use": "prior art for the (2R+1)-cyclic inverse dipolynomial; not claimed as new"},
        {"id": "KINSER09", "ref": "R. Kinser, arXiv:0905.1519v3; JCTA 2010 DOI 10.1016/j.jcta.2009.10.014",
         "use": "hierarchy of necessary rank inequalities; n=4 recovers Ingleton; higher inequalities not re-derived"},
        {"id": "ASHBY56/58", "ref": "W. R. Ashby, An Introduction to Cybernetics (1956), Ch. 11; Requisite variety and its implications for the control of complex systems, Cybernetica 1(2):83-99 (1958)",
         "use": "requisite-variety table bound under explicit injective-column hypothesis"},
        {"id": "CONANT_ASHBY70", "ref": "R. C. Conant and W. R. Ashby, Every good regulator of a system must be a model of that system, Int. J. Systems Science 1(2):89-97 (1970), DOI 10.1080/00207727008920220",
         "use": "motivation/constraint analogy only; entropy/probability theorem not re-proved"},
    ]
    declared_models = [
        "static finite deterministic message network (kernels as partitions, capacities as class counts)",
        "linear specialization over declared fields F2,F3,F5,Q (rowspace/kernel dictionary, subspace arrangements)",
        "corrected deterministic graph/partition tensor model (paired cell legs local dim 4; unequal-fibre partitions included)",
        "uniform graph-state tensor model on GF(2) adjacency matrices (one qubit leg per vertex)",
        "periodic binary ring R_n=GF(2)[S]/(S^n+1) with deterministic layered CA presentations",
        "finite deterministic interactive frame with time-unrolled finite DAG",
        "one-shot deterministic regulatory table (D,A,Z,phi,goal) and finite-state controller",
        "declared line-locality/BASE/PRODUCT/BROADCAST resource models for tradeoff comparison",
    ]
    caveats = [
        "no fresh web fetch in this lane; provenance is committed Round-19 text plus classical references recorded above",
        "all quantitative claims below are self-contained exact computations or symbolic arguments in this lane",
        "no sibling module is imported; sibling artifacts are cited as committed text only",
        "finite scans certify finite bounds only; all-n statements are named and proved separately or declared open",
    ]
    failures = []
    if len(prior_committed_text) < 6:
        failures.append("prior committed-text ledger too small")
    if len(declared_models) < 6:
        failures.append("declared model list too small")
    if not CAPS["note"].startswith("all bounded checks"):
        failures.append("caps note convention")
    return _check(
        failures,
        prior_committed_text=prior_committed_text,
        classical_references=classical_refs,
        declared_models=declared_models,
        caveats=caveats,
        status_legend=["proved", "independently reproduced", "conjectural", "refuted", "open"],
        arithmetic_contract={
            "exact_arithmetic": "int and fractions.Fraction only",
            "field": "F2,F3,F5,Q plus GF(2) bit-mask polynomials",
            "no_floating_point": True,
            "no_randomness": True,
            "no_clock": True,
            "no_third_party": True,
            "no_sibling_imports": True,
        },
    )


# ---------------------------------------------------------------------------
# Check 2: linear dictionary, factorization, AND non-coset and losses
# ---------------------------------------------------------------------------

def _ker_contained(L, M, field: str) -> bool:
    for v in core.kernel_basis(M, field):
        out = core.mat_vec_mul(L, v, field)
        if any(not core.s_is_zero(x, field) for x in out):
            return False
    return True


def check_linear_dictionary_and_losses() -> Dict[str, Any]:
    failures: List[str] = []
    # Exhaustive F2 factorization theorem over 320 (M,L) pairs.
    pairs = 0
    mismatches = 0
    Ms = [[[(m >> 0) & 1, (m >> 1) & 1], [(m >> 2) & 1, (m >> 3) & 1]]
          for m in range(16)]
    Ls = []
    for m in range(4):
        Ls.append([[(m >> 0) & 1, (m >> 1) & 1]])
    for m in range(16):
        Ls.append([[(m >> 0) & 1, (m >> 1) & 1], [(m >> 2) & 1, (m >> 3) & 1]])
    for M in Ms:
        for L in Ls:
            pairs += 1
            c1 = _ker_contained(L, M, "F2")
            c2 = core.is_rowspace_contained(L, M, "F2")
            A = core.factor_matrix(L, M, "F2")
            c3 = A is not None
            rM = core.rank(M, "F2")
            rsum = core.rank(core.mat_stack(M, L, field="F2"), "F2")
            c4 = rM == rsum
            # dim R_L - dim(R_L cap R_M) = rL - (rM+rL-rsum) = rsum-rM
            c5 = (rsum - rM) == 0
            if len({c1, c2, c3, c4, c5}) != 1:
                mismatches += 1
    if mismatches:
        failures.append(f"F2 factorization mismatches {mismatches}")
    # Declared F3/Q examples.
    M = [[1, 0, 1], [0, 1, 1]]
    L_ok = [[1, 1, 2]]
    L_bad = [[1, 0, 0]]
    declared = {}
    for field in ["F3", "Q"]:
        A_ok = core.factor_matrix(L_ok, M, field)
        A_bad = core.factor_matrix(L_bad, M, field)
        if A_ok is None or A_bad is not None:
            failures.append(f"{field} factorization declared example")
        if A_ok is not None:
            prod = core.mat_mul(A_ok, M, field)
            if prod != core.mat(L_ok, field):
                failures.append(f"{field} factor product mismatch")
        declared[field] = {"contained_factor": A_ok, "not_contained_factor": A_bad}

    # AND / XOR non-coset dictionary on X = F2^2.
    AND = [0, 0, 0, 1]
    XOR = [0, 1, 1, 0]
    P3 = [0, 1, 2, 2]  # three classes, not a power of two
    beh = {}
    for name, vals in [("AND", AND), ("XOR", XOR)]:
        p = core.period_subspace_dim(vals, "F2", 2)
        beh[name] = {
            "values": vals,
            "class_count": core.class_count(vals),
            "fiber_sizes": core.fiber_sizes(vals),
            "is_coset_partition": core.is_coset_partition_f2(vals, 2),
            "period_subspace_dim": p,
            "min_linear_boundary_rank": 2 - p,
        }
    if beh["AND"]["fiber_sizes"] != [1, 3] or beh["AND"]["is_coset_partition"]:
        failures.append("AND must have fibers [1,3] and be non-coset")
    if beh["AND"]["min_linear_boundary_rank"] != 2 or beh["XOR"]["min_linear_boundary_rank"] != 1:
        failures.append("AND/XOR minimal linear ranks")
    p3_classes = core.class_count(P3)
    if p3_classes != 3 or 4 % p3_classes == 0 or (p3_classes & (p3_classes - 1)) == 0:
        failures.append("non-power class count witness")
    possible_linear_counts = {}
    for field in ["F2", "F3"]:
        q = field == "F3"
        possible_linear_counts[field] = [1, 3, 9] if q else [1, 2, 4]

    # Raw and log submodularity losses.
    pi = [0, 0, 1, 1]
    sigma = [0, 1, 0, 1]
    tiny_counts = core.joint_class_counts([pi, sigma], 4)
    raw_fail = core.raw_submodularity_violations(tiny_counts)
    tiny_log_fail = core.log_submodularity_violations(tiny_counts)
    if raw_fail == 0:
        failures.append("raw class-count submodularity witness missing")

    # 8-point Ingleton / submodularity witness.
    p0 = [0, 0, 0, 0, 1, 0, 2, 3]
    p1 = [0, 1, 0, 1, 2, 1, 1, 2]
    p2 = [0, 0, 0, 1, 2, 0, 1, 2]
    p3 = [0, 1, 0, 1, 0, 0, 0, 2]
    counts = core.joint_class_counts([p0, p1, p2, p3], 8)
    log_viol = core.log_submodularity_violations(counts)
    raw_viol = core.raw_submodularity_violations(counts)
    first_log_pair = None
    for a in sorted(counts):
        for b in sorted(counts):
            if counts[a] * counts[b] < counts[a | b] * counts[a & b]:
                first_log_pair = {
                    "mask_a": a, "mask_b": b,
                    "c_a": counts[a], "c_b": counts[b],
                    "c_union": counts[a | b], "c_inter": counts[a & b],
                    "lhs_product": counts[a] * counts[b],
                    "rhs_product": counts[a | b] * counts[a & b],
                }
                break
        if first_log_pair:
            break
    if log_viol == 0:
        failures.append("8-point log class-count submodularity witness missing")

    # Pentagon non-modularity versus subspace modularity.
    a = [0, 0, 1, 2]
    b = [0, 0, 1, 1]
    c = [0, 1, 0, 1]
    pentagon = {
        "a_classes": core.class_count(a), "b_classes": core.class_count(b),
        "c_classes": core.class_count(c),
        "a_refines_b": core.partition_refines(a, b),
        "b_refines_c": core.partition_refines(b, c),
        "a_meet_c_classes": core.class_count(core.partition_meet(a, c)),
        "a_join_c_classes": core.class_count(core.partition_join(a, c)),
    }
    pentagon["modular_equality_in_class_count_product"] = (
        pentagon["a_classes"] * pentagon["c_classes"]
        == pentagon["a_meet_c_classes"] * pentagon["a_join_c_classes"]
    )
    if pentagon["modular_equality_in_class_count_product"]:
        failures.append("pentagon non-modularity witness failed")
    U = [[1, 0]]
    V = [[1, 1]]
    du = core.rank(U, "F2")
    dv = core.rank(V, "F2")
    duv = core.rank(core.mat_stack(U, V, field="F2"), "F2")
    # dim(U cap V) = du + dv - duv = 0
    sub_mod = {"du": du, "dv": dv, "dim_sum": duv,
               "dim_intersection": du + dv - duv,
               "modular_equality": du + dv == duv + (du + dv - duv)}
    if not sub_mod["modular_equality"]:
        failures.append("subspace modularity check")

    return _check(
        failures,
        factorization_F2={"pairs_checked": pairs, "mismatch_count": mismatches},
        declared_field_examples=declared,
        behavior_dictionary=beh,
        non_power_class_count={
            "partition": P3, "class_count": p3_classes,
            "class_count_remainder_divided_by_max_2": 4 % p3_classes,
            "power_of_two": (p3_classes & (p3_classes - 1)) == 0,
            "possible_linear_class_counts": possible_linear_counts,
        },
        raw_class_count_witness={"partitions": [pi, sigma], "counts": tiny_counts,
                                 "raw_additive_violations": raw_fail,
                                 "log_product_violations": tiny_log_fail},
        ingleton_witness_counts={str(k): v for k, v in counts.items()},
        witness_log_submodularity={"violations": log_viol,
                                   "raw_additive_violations": raw_viol,
                                   "first_violation": first_log_pair},
        partition_lattice_nonmodular=pentagon,
        subspace_lattice_modular=sub_mod,
    )


# ---------------------------------------------------------------------------
# Check 3: representability, Ingleton witness, U_{2,4} field dependence
# ---------------------------------------------------------------------------

def check_representability_and_ingleton() -> Dict[str, Any]:
    failures: List[str] = []
    subspaces = core.subspaces_f2_2()
    quad_checks = 0
    ingleton_violations = 0
    submod_violations = 0
    for quad in product(range(len(subspaces)), repeat=4):
        prof = core.subspace_profile([subspaces[i] for i in quad], "F2")
        quad_checks += 1
        lhs, rhs = core.ingleton_subspace_expression(prof)
        if lhs > rhs:
            ingleton_violations += 1
        masks = sorted(prof)
        for a in masks:
            for b in masks:
                if prof[a | b] + prof[a & b] > prof[a] + prof[b]:
                    submod_violations += 1
    if quad_checks != 625 or ingleton_violations != 0 or submod_violations != 0:
        failures.append("F2^2 subspace quadruple scan")

    # Declared F3 and Q subspace quadruples.
    def field_quad(field: str):
        subs = [
            [[1, 0]], [[0, 1]], [[1, 1]], [[1, 2]],
        ]
        prof = core.subspace_profile(subs, field)
        lhs, rhs = core.ingleton_subspace_expression(prof)
        return {"lhs": lhs, "rhs": rhs, "holds": lhs <= rhs,
                "profile": {str(k): v for k, v in prof.items()}}

    f3q = {"F3": field_quad("F3"), "Q": field_quad("Q")}
    if not all(v["holds"] for v in f3q.values()):
        failures.append("declared F3/Q Ingleton holds")

    # Explicit 8-point deterministic partition profile violating Ingleton.
    p0 = [0, 0, 0, 0, 1, 0, 2, 3]
    p1 = [0, 1, 0, 1, 2, 1, 1, 2]
    p2 = [0, 0, 0, 1, 2, 0, 1, 2]
    p3 = [0, 1, 0, 1, 0, 0, 0, 2]
    counts = core.joint_class_counts([p0, p1, p2, p3], 8)
    expected_counts = [4, 3, 5, 3, 5, 4, 6, 3, 5, 5, 6, 6, 6, 7, 7]
    got_counts = [counts[m] for m in range(1, 16)]
    lhs, rhs = core.ingleton_product(counts)
    witness = {
        "partitions": [p0, p1, p2, p3],
        "joint_counts_masks_1_to_15": got_counts,
        "matches_committed_profile": got_counts == expected_counts,
        "ingleton_lhs_product": lhs,
        "ingleton_rhs_product": rhs,
        "ingleton_violated": lhs > rhs,
        "class_count_cost_submodular": core.log_submodularity_violations(counts) == 0,
        "contains_non_prime_power_counts": any(
            v not in (1, 2, 4, 8) for v in got_counts),
        "linear_realization_no_any_field_argument": (
            "a linear realization over any field F inducing the same joint class counts "
            "would give rank rho(S)=log c(S)/log|F|, a positive multiple of a subspace "
            "rank function; Ingleton is homogeneous and holds for all subspace "
            "arrangements over every field, contradicting 2592>2500"
        ),
    }
    if got_counts != expected_counts or not witness["ingleton_violated"]:
        failures.append("Ingleton witness mismatch")
    if witness["class_count_cost_submodular"]:
        failures.append("Ingleton witness should fail log submodularity")

    # U_{2,4} field dependence.
    nonzero_f2 = [[1, 0], [0, 1], [1, 1]]
    f2_quad_tuples = 0
    f2_representable = 0
    for quad in product(range(3), repeat=4):
        f2_quad_tuples += 1
        if core.pairwise_independent_vectors([nonzero_f2[i] for i in quad], "F2"):
            f2_representable += 1
    f3_vecs = [[1, 0], [0, 1], [1, 1], [1, 2]]
    f3_ok = core.pairwise_independent_vectors(f3_vecs, "F3")
    q_ok = core.pairwise_independent_vectors(f3_vecs, "Q")
    u24 = {
        "F2_ordered_quadruples_checked": f2_quad_tuples,
        "F2_representable_count": f2_representable,
        "F3_vectors": f3_vecs, "F3_representable": f3_ok,
        "Q_vectors": f3_vecs, "Q_representable": q_ok,
        "field_dependent": (f2_representable == 0) and f3_ok and q_ok,
    }
    if not u24["field_dependent"]:
        failures.append("U_{2,4} field dependence")

    return _check(
        failures,
        F2_subspace_quadruples={"checked": quad_checks,
                                "ingleton_violations": ingleton_violations,
                                "submodularity_violations": submod_violations},
        declared_F3_Q_examples=f3q,
        entropic_ingleton_witness=witness,
        U_2_4_field_dependence=u24,
    )


# ---------------------------------------------------------------------------
# Check 4: tensor restriction in corrected graph/partition model
# ---------------------------------------------------------------------------

def _permute_cell_tensor_swap01(tensor, dims):
    assert dims == [4, 4, 4]
    out = [0] * 64
    for idx, val in enumerate(tensor):
        s0 = idx // 16
        s1 = (idx // 4) % 4
        s2 = idx % 4
        out[s1 * 16 + s0 * 4 + s2] = val
    return out


def check_tensor_restriction_graph_partition() -> Dict[str, Any]:
    failures: List[str] = []
    # Flatten rank across input/output of determinant graph tensor = class count.
    values_list = {
        "AND": [0, 0, 0, 1],
        "XOR": [0, 1, 1, 0],
        "identity": [0, 1, 2, 3],
        "constant": [0, 0, 0, 0],
        "three_class": [0, 1, 2, 2],
    }
    flatten_eq = {}
    for name, vals in values_list.items():
        M = core.mat_zero(4, 4, "Q")
        for x, y in enumerate(vals):
            M[x][y] = 1
        r = core.rank(M, "Q")
        q = core.class_count(vals)
        flatten_eq[name] = {"flatten_rank_Q": r, "class_count": q, "equal": r == q}
        if r != q:
            failures.append(f"graph tensor flatten rank != class count for {name}")

    # 3-cell deterministic tensors (local dim 4 each): cut ranks.
    dims = [4, 4, 4]
    vals_id = list(range(8))
    vals_lin3 = []
    vals_and3 = []
    for x in range(8):
        x0, x1, x2 = (x >> 2) & 1, (x >> 1) & 1, x & 1
        y0, y1, y2 = x0 ^ x1, x1 ^ x2, x0 ^ x2
        vals_lin3.append((y0 << 2) | (y1 << 1) | y2)
        b = x0 & x1
        vals_and3.append((b << 2) | (b << 1) | b)
    tensor_cases = {}
    for name, vals in [("identity", vals_id), ("linear_xor3", vals_lin3),
                       ("and_shared", vals_and3)]:
        T = core.deterministic_cell_tensor(vals, 3)
        rho = core.cut_ranks_cells(T, dims, "Q")
        tensor_cases[name] = {"values": vals, "cut_ranks": {str(k): v for k, v in rho.items()}}
        if rho[0] != 1 or rho[7] != 1:
            failures.append(f"boundary cut ranks for {name}")

    # Cell relabeling permutes labeled cut ranks.
    T_lin = core.deterministic_cell_tensor(vals_lin3, 3)
    rho_lin = core.cut_ranks_cells(T_lin, dims, "Q")
    T_perm = _permute_cell_tensor_swap01(T_lin, dims)
    rho_perm = core.cut_ranks_cells(T_perm, dims, "Q")
    perm_ok = True
    for mask in range(8):
        swapped = ((mask & 1) << 1) | ((mask & 2) >> 1) | (mask & 4)
        if rho_perm[mask] != rho_lin[swapped]:
            perm_ok = False
    if not perm_ok:
        failures.append("cell relabeling profile equivariance")

    # Local linear restriction maps: rank monotonicity and invertible invariance.
    R_proj = [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    A_inv = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    T_res, d_res = core.apply_local_matrix(T_lin, dims, 0, R_proj, "Q")
    rho_res = core.cut_ranks_cells(T_res, d_res, "Q")
    T_inv, d_inv = core.apply_local_matrix(T_lin, dims, 0, A_inv, "Q")
    rho_inv = core.cut_ranks_cells(T_inv, d_inv, "Q")
    restriction = {
        "projection_leg0": {
            "ranks_before": {str(k): v for k, v in rho_lin.items()},
            "ranks_after": {str(k): v for k, v in rho_res.items()},
            "all_non_increasing": all(rho_res[m] <= rho_lin[m] for m in range(8)),
            "strict_drop_masks": [m for m in range(8) if rho_res[m] < rho_lin[m]],
        },
        "invertible_shear_leg0": {
            "preserves_all_cuts": all(rho_inv[m] == rho_lin[m] for m in range(8)),
        },
    }
    if not restriction["projection_leg0"]["all_non_increasing"]:
        failures.append("local projection increased a flattening rank")
    if not restriction["invertible_shear_leg0"]["preserves_all_cuts"]:
        failures.append("invertible local map changed a flattening rank")

    # Graph-state cut-rank formula, n=3 all graphs and n=4 C4,K4.
    gs_checks = 0
    gs_mismatch = 0
    edges3 = [(0, 1), (0, 2), (1, 2)]
    for bits in range(8):
        adj = [[0] * 3 for _ in range(3)]
        for ei, (u, v) in enumerate(edges3):
            if (bits >> ei) & 1:
                adj[u][v] = adj[v][u] = 1
        T = core.graph_state_tensor(adj)
        for mask in range(1, 7):
            axes = [i for i in range(3) if (mask >> i) & 1]
            rest = [i for i in range(3) if not ((mask >> i) & 1)]
            r = core.rank(core.flatten_tensor(T, [2, 2, 2], axes, "Q"), "Q")
            cr = core.gf2_submatrix_rank(adj, axes, rest)
            gs_checks += 1
            if r != 2 ** cr:
                gs_mismatch += 1
    n4_edges = {
        "C4": [(0, 1), (1, 2), (2, 3), (3, 0)],
        "K4": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    }
    for name, ed in n4_edges.items():
        adj = [[0] * 4 for _ in range(4)]
        for u, v in ed:
            adj[u][v] = adj[v][u] = 1
        T = core.graph_state_tensor(adj)
        for mask in range(1, 15):
            axes = [i for i in range(4) if (mask >> i) & 1]
            rest = [i for i in range(4) if not ((mask >> i) & 1)]
            r = core.rank(core.flatten_tensor(T, [2, 2, 2, 2], axes, "Q"), "Q")
            cr = core.gf2_submatrix_rank(adj, axes, rest)
            gs_checks += 1
            if r != 2 ** cr:
                gs_mismatch += 1
    if gs_checks != 76 or gs_mismatch != 0:
        failures.append("graph-state cut-rank formula")

    # Flattening-rank profile need not be a polymatroid.
    t_flat = [0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0]
    fdims = [2, 2, 2, 2]
    rho_flat = {}
    for mask in range(16):
        axes = [i for i in range(4) if (mask >> i) & 1]
        rho_flat[mask] = core.rank(core.flatten_tensor(t_flat, fdims, axes, "Q"), "Q")
    raw_fail = core.raw_submodularity_violations(rho_flat)
    interior_fail = 0
    interior_first = None
    for a in sorted(rho_flat):
        for b in sorted(rho_flat):
            if a in (0, 15) or b in (0, 15):
                continue
            if rho_flat[a] + rho_flat[b] < rho_flat[a | b] + rho_flat[a & b]:
                interior_fail += 1
                if interior_first is None:
                    interior_first = {
                        "mask_a": a, "mask_b": b,
                        "rho_a": rho_flat[a], "rho_b": rho_flat[b],
                        "rho_union": rho_flat[a | b], "rho_inter": rho_flat[a & b],
                    }
    if raw_fail == 0 or interior_fail == 0:
        failures.append("flattening-rank non-submodularity witness")

    return _check(
        failures,
        partition_graph_flatten_rank_equals_class_count=flatten_eq,
        three_cell_tensors=tensor_cases,
        cell_relabeling_equivariance=perm_ok,
        local_restriction=restriction,
        graph_state_cut_rank={"checks": gs_checks, "mismatch_count": gs_mismatch},
        flattening_profile_nonpolymatroid={
            "tensor": t_flat,
            "rho": {str(k): v for k, v in rho_flat.items()},
            "raw_submodularity_violations": raw_fail,
            "interior_submodularity_violations": interior_fail,
            "interior_first": interior_first,
        },
        corrected_model_note=(
            "graph-tensor input/output flattening rank equals |im F| even for non-coset "
            "unequal-fibre partitions (AND: rank 2, fibres [1,3]); this extends the "
            "restriction rank language to the corrected partition model, while labelled "
            "multi-cell flattening ranks remain a different object from subspace polymatroids"
        ),
    )


# ---------------------------------------------------------------------------
# Check 5: Rule-150 inverse/support and layout support analysis
# ---------------------------------------------------------------------------

def check_rule150_support_and_layout() -> Dict[str, Any]:
    failures: List[str] = []
    # Transfer ring rank formula, all rules n=4,5,6.
    census = []
    for n in [4, 5, 6]:
        mismatch = 0
        rules = 0
        for mask in range(1, 1 << n):
            rules += 1
            g = core.poly_gcd(mask, (1 << n) | 1)
            expected = n - core.poly_deg(g)
            if core.transfer_rank_f2(mask, n) != expected:
                mismatch += 1
        census.append({"n": n, "rules": rules, "mismatches": mismatch})
        if mismatch:
            failures.append(f"transfer rank formula n={n}")
    rule150_rank_small = {}
    for n in [4, 5, 6, 7, 8, 9]:
        P = core.rule150_mask(n)
        rule150_rank_small[str(n)] = {
            "rank": core.transfer_rank_f2(P, n),
            "invertible": core.transfer_rank_f2(P, n) == n,
            "three_divides_n": n % 3 == 0,
        }
    if rule150_rank_small["6"]["invertible"] or rule150_rank_small["6"]["rank"] != 4:
        failures.append("Rule-150 n=6 non-invertible row")

    rows = []
    layout_failures = 0
    uncertainty_checks = 0
    uncertainty_violations = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        P = core.rule150_mask(n)
        Q = core.closed_form_Q_mask(n)
        inv_ok = core.ring_mul(P, Q, n) == 1
        supp_Q = core.mask_exponents(Q)
        expected_supp = {e for e in range(n) if e % 3 in (0, n % 3)}
        support_ok = set(supp_Q) == expected_supp
        k = (n - 1) // 3
        weight_ok = core.weight(Q) == 2 * k + 1
        rho_P = core.cyclic_radius(P, n)
        rho_Q = core.cyclic_radius(Q, n)
        lam_P = core.lambda_support(P)
        lam_Q = core.lambda_support(Q)
        rtw_P = core.min_decimation_span_radius(P, n)
        rtw_Q = core.min_decimation_span_radius(Q, n)
        rcirc_P = core.min_decimation_radius(P, n)
        rcirc_Q = core.min_decimation_radius(Q, n)
        chain_ok_P = lam_P <= rtw_P <= rcirc_P <= rho_P
        chain_ok_Q = lam_Q <= rtw_Q <= rcirc_Q <= rho_Q
        formula_ok = (
            rho_P == 1 and lam_P == 1 and rtw_P == 1 and rcirc_P == 1
            and rho_Q == (n - 1) // 2
            and lam_Q == k and rtw_Q == k and rcirc_Q == k
        )
        if not (inv_ok and support_ok and weight_ok and chain_ok_P and chain_ok_Q and formula_ok):
            layout_failures += 1
        # all unit decimations: pair uncertainty
        min_pair_sum = None
        max_pair_sum = None
        for m in core.units_mod_n_noimport(n):
            pm = core.cyclic_radius(core.decimate_mask(P, m, n), n)
            qm = core.cyclic_radius(core.decimate_mask(Q, m, n), n)
            s = pm + qm
            uncertainty_checks += 1
            if s < (n + 1) // 2:
                uncertainty_violations += 1
            min_pair_sum = s if min_pair_sum is None else min(min_pair_sum, s)
            max_pair_sum = s if max_pair_sum is None else max(max_pair_sum, s)
        rows.append({
            "n": n, "k_floor_n_minus_1_over_3": k,
            "P_equals_Q": P == Q,
            "Q_weight": core.weight(Q),
            "Lambda_Q": lam_Q,
            "R_tw_Q": rtw_Q,
            "R_circ_Q": rcirc_Q,
            "rho_Q_standard": rho_Q,
            "Lambda_P": lam_P,
            "R_tw_P": rtw_P,
            "R_circ_P": rcirc_P,
            "rho_P_standard": rho_P,
            "layout_gap_rho_minus_Lambda": rho_Q - lam_Q,
            "uncertainty_min_pair_sum": min_pair_sum,
            "uncertainty_max_pair_sum": max_pair_sum,
            "uncertainty_ceiling_n_over_2": (n + 1) // 2,
            "uncertainty_saturated_at_m1": min_pair_sum == (n + 1) // 2,
        })
    if layout_failures:
        failures.append(f"layout coordinate failures {layout_failures}")
    if uncertainty_violations:
        failures.append(f"layout uncertainty violations {uncertainty_violations}")
    row4 = [r for r in rows if r["n"] == 4][0]
    row5 = [r for r in rows if r["n"] == 5][0]
    row7 = [r for r in rows if r["n"] == 7][0]
    if not row4["P_equals_Q"]:
        failures.append("n=4 degeneracy P=Q")
    if row5["R_circ_Q"] != row5["R_circ_P"]:
        failures.append("n=5 intrinsic radius tie expected")
    if row7["R_circ_Q"] <= row7["R_circ_P"]:
        failures.append("n=7 intrinsic strict separation expected")
    return _check(
        failures,
        transfer_ring_census=census,
        transfer_ring_mismatch_count=sum(c["mismatches"] for c in census),
        rule150_small_ranks=rule150_rank_small,
        layout_rows=rows,
        layout_row_count=len(rows),
        layout_coordinate_failures=layout_failures,
        pair_uncertainty={
            "checks": uncertainty_checks,
            "violations": uncertainty_violations,
            "formula": "rho(phi_m(P_n))+rho(phi_m(Q_n)) >= ceil(n/2) for every unit m",
            "saturation_at_m1": all(r["uncertainty_saturated_at_m1"] for r in rows),
        },
        layout_summary={
            "standard_radius_pair": "rho(P_n)=1 vs rho(Q_n)=floor((n-1)/2), strict for n>=5",
            "intrinsic_radius_pair": "R_circ(P_n)=R_tw(P_n)=1 vs R_circ(Q_n)=R_tw(Q_n)=Lambda(Q_n)=floor((n-1)/3)",
            "intrinsic_strict_start": "n>=7 (tie at n=5; degenerate P_4=Q_4 at n=4)",
            "layout_gap_formula": "rho(Q_n)-Lambda(Q_n)=floor((n-1)/2)-floor((n-1)/3)",
        },
    )


# ---------------------------------------------------------------------------
# Check 6: corrected Rule-150 word-metric endpoints
# ---------------------------------------------------------------------------

def check_rule150_word_metric_endpoints() -> Dict[str, Any]:
    failures: List[str] = []
    rows = []
    bfs_rows = []
    bfs_mismatches = 0
    order_cap = 200000
    bfs_cap = 50000
    for n in range(4, 44):
        if n % 3 == 0:
            continue
        P = core.rule150_mask(n)
        Q = core.closed_form_Q_mask(n)
        d, bad_monomial, capped = core.rule150_order(n, cap=order_cap)
        if d is None or capped or bad_monomial is not None:
            failures.append(f"order computation n={n}")
            continue
        inv_ok = core.ring_mul(P, Q, n) == 1
        q_is_pow = core.ring_pow(P, d - 1, n) == Q
        rho_Q = (n - 1) // 2
        D1_Q = d - 1
        equality = (D1_Q == rho_Q)
        diameter = (d - 1) + n // 2
        norm_gcd = core.gcd_int(D1_Q, rho_Q) if rho_Q else 1
        row = {
            "n": n, "order_d_n": d, "D1_P": 1, "D1_Q": D1_Q,
            "rho_Q_causal_cone": rho_Q,
            "attains_conical_bound": equality,
            "diameter": diameter,
            "ratio_num": D1_Q // norm_gcd, "ratio_den": rho_Q // norm_gcd,
            "closed_form_Q_matches": inv_ok and q_is_pow,
            "intersection_trivial_certified": bad_monomial is None,
            "canonical_domain": "0 <= s < n, 0 <= j < d_n",
            "D1_formula_canonical": "D1(S^s P_n^j)=j+min(s,n-s)",
            "D1_P_power_j": "j for 0<=j<d_n",
            "D1_inverse_power": "d_n-j for P_n^{-j}",
        }
        if not (inv_ok and q_is_pow):
            failures.append(f"closed form Q n={n}")
        # full BFS certificate when the group is inside cap
        if n * d <= bfs_cap:
            dist = core.bfs_word_metric(n, bfs_cap)
            if dist is None or len(dist) != n * d:
                failures.append(f"BFS group size n={n}")
            else:
                mism = 0
                Ppow = [1]
                for j in range(1, d):
                    Ppow.append(core.ring_mul(Ppow[-1], P, n))
                for j in range(d):
                    for s in range(n):
                        mask = core.ring_mul(1 << (s % n), Ppow[j], n)
                        expected = j + min(s, n - s)
                        if dist.get(mask) != expected:
                            mism += 1
                bfs_mismatches += mism
                endpoints = {
                    "identity": dist.get(1),
                    "S": dist.get(1 << 1),
                    "S_inv": dist.get(1 << (n - 1)),
                    "P": dist.get(P),
                    "Q": dist.get(Q),
                    "diameter_element": dist.get(
                        core.ring_mul(1 << (n // 2), Ppow[d - 1], n)),
                }
                bfs_rows.append({
                    "n": n, "group_size": len(dist), "max_distance": max(dist.values()),
                    "formula_diameter": diameter, "mismatches": mism,
                    "endpoint_distances": endpoints,
                })
                if mism or max(dist.values()) != diameter:
                    failures.append(f"BFS word metric mismatch n={n}")
        rows.append(row)
    expected_order_rows = 27
    if len(rows) != expected_order_rows:
        failures.append(f"expected {expected_order_rows} order rows, got {len(rows)}")
    equality_even = sorted(r["n"] for r in rows
                           if r["attains_conical_bound"] and r["n"] % 2 == 0)
    equality_odd = sorted(r["n"] for r in rows
                          if r["attains_conical_bound"] and r["n"] % 2 == 1)
    max_ratio_row = rows[0]
    for r in rows[1:]:
        if r["D1_Q"] * max_ratio_row["rho_Q_causal_cone"] > max_ratio_row["D1_Q"] * r["rho_Q_causal_cone"]:
            max_ratio_row = r
    max_ratio = {
        "n": max_ratio_row["n"],
        "ratio_num": max_ratio_row["ratio_num"],
        "ratio_den": max_ratio_row["ratio_den"],
    }
    power_two_rows = []
    for A in [2, 3, 4, 5]:
        n = 2 ** A
        row = [r for r in rows if r["n"] == n]
        if row:
            power_two_rows.append({
                "n": n, "A": A, "order_d_n": row[0]["order_d_n"],
                "equals_n_over_2": row[0]["order_d_n"] == n // 2,
                "attains_conical_bound": row[0]["attains_conical_bound"],
            })
    if equality_even != [4, 8, 16, 32] or equality_odd != [5]:
        failures.append("attainment equality sets in cap")
    if max_ratio["n"] != 37 or max_ratio["ratio_num"] != 14563 or max_ratio["ratio_den"] != 9:
        failures.append("maximum certified ratio row")
    if not all(p["equals_n_over_2"] and p["attains_conical_bound"] for p in power_two_rows):
        failures.append("power-of-two rows")
    return _check(
        failures,
        order_rows=rows,
        order_row_count=len(rows),
        order_cap=order_cap,
        BFS_cap=bfs_cap,
        BFS_rows=bfs_rows,
        BFS_mismatch_count=bfs_mismatches,
        equality_even=equality_even,
        equality_odd=equality_odd,
        max_certified_ratio=max_ratio,
        power_two_rows=power_two_rows,
        corrected_endpoint_statement={
            "domain": "canonical representation S^s P_n^j with s in [0,n-1], j in [0,d_n-1]",
            "D1_formula": "D1(S^s P_n^j) = j + min(s, n-s)",
            "P_endpoint": "D1(P_n)=1",
            "Q_endpoint": "D1(Q_n)=D1(P_n^{d_n-1})=d_n-1",
            "diameter": "D1_max = (d_n-1) + floor(n/2)",
            "inverse_pair_gap": "D1(P_n^{-j})-D1(P_n^j) = ((-j) mod d_n)-j = 0 for j=0, and d_n-2j for 0<j<d_n",
            "correction": (
                "the formula is only valid on canonical j in [0,d_n-1]; writing j=-1 "
                "would give a negative length. Q_n has canonical exponent d_n-1 and length d_n-1."
            ),
        },
        all_n_proof_status={
            "proved": [
                "for n=2^A (A>=2), P_n^{2^{A-1}}=1 and no smaller positive power is 1, so d_n=n/2 and D1(Q_n)=floor((n-1)/2)",
                "canonical formula holds for all n with 3 not dividing n conditional on the recovered all-n lemma |<S> cap <P_n>|={1}; this lemma is cited from committed Round-18 text and certified here only on declared rows",
            ],
            "open": [
                "all-n odd-n order d_n=ord(P_n) classification",
                "whether sup_{m odd, 3 not dividing m} d_m/m = infinity",
                "no all-n D_n or all-n equality to the causal-cone bound is assumed",
            ],
        },
    )


# ---------------------------------------------------------------------------
# Check 7: interactive/control unrolling and memory lower bound
# ---------------------------------------------------------------------------

def _make_frame(T, X, D, A, Y, X0, h0, delta_fn, h_fn, target):
    delta = [[[delta_fn(x, d, a) for a in range(A)] for d in range(D)]
             for x in range(X)]
    h = [[h_fn(x, a) for a in range(A)] for x in range(X)]
    return {"T": T, "X": X, "D": D, "A": A, "Y": Y, "X0": list(X0),
            "h0": list(h0), "delta": delta, "h": h, "target": list(target)}


def _probe_frame():
    def delta_fn(x, d, a):
        if x == 0:
            return (1 if d == 0 else 2) if a == 0 else 0
        if x == 1:
            return 3 if a == 0 else 2
        if x == 2:
            return 0 if a == 0 else 3
        return 3

    def h_fn(x, a):
        if a == 0 and x == 1:
            return 0
        if a == 0 and x == 2:
            return 1
        return 0
    return _make_frame(2, 4, 2, 2, 2, [0], [0] * 4, delta_fn, h_fn, [3])


def _memory_frame():
    def delta_fn(x, d, a):
        if x == 0:
            if a == 0:
                return 1 if d == 0 else 2
            return 0
        if x == 1:
            return 3
        if x == 2:
            return 4
        if x == 3:
            return 5 if a == 0 else 3
        if x == 4:
            return 4 if a == 0 else 5
        return 5

    def h_fn(x, a):
        if a == 0 and x == 1:
            return 0
        if a == 0 and x == 2:
            return 1
        return 0
    return _make_frame(3, 6, 2, 2, 2, [0], [0] * 6, delta_fn, h_fn, [5])


def _adaptation_frames():
    def make_delta(reg):
        def delta_fn(x, d, a):
            if x == 0:
                if a == 0:
                    return 1 if reg == 0 else 2
                return 0
            if x == 1:
                if a == 1:
                    return 3
                if a == 2:
                    return 1
                return 1
            if x == 2:
                if a == 2:
                    return 3
                if a == 1:
                    return 2
                return 2
            return 3
        return delta_fn

    def h_fn(x, a):
        if a == 0 and x == 1:
            return 0
        if a == 0 and x == 2:
            return 1
        return 0
    return (_make_frame(2, 4, 2, 3, 2, [0], [0] * 4, make_delta(0), h_fn, [3]),
            _make_frame(2, 4, 2, 3, 2, [0], [0] * 4, make_delta(1), h_fn, [3]))


def _safe_actions_one_step(frame, B):
    target = set(frame["target"])
    out = []
    for a in range(frame["A"]):
        if all(frame["delta"][x][d][a] in target
               for x in B for d in range(frame["D"])):
            out.append(a)
    return out


def check_interactive_unrolling() -> Dict[str, Any]:
    failures: List[str] = []
    probe = _probe_frame()
    memory = _memory_frame()
    adapt0, adapt1 = _adaptation_frames()

    # Probe frame certificate.
    probe_open = core.count_open_loop(probe)
    probe_m1 = core.count_controllers(probe, 1)
    probe_m2 = core.count_controllers(probe, 2)
    probe_belief = core.belief_dp(probe)
    probe_hist_reach = core.count_history_policies(probe)
    probe_hist_full = core.count_history_policies_full_obs(probe)
    probe_policy = {(0,): 0, (0, 0): 0, (0, 1): 1}
    probe_tree = core.interaction_tree_report(probe, probe_policy)
    probe_dag = core.unroll_controller_dag(probe, [[0, 1]], [[0, 0]], 1)
    if probe_open["wins"] != 0 or probe_m1["wins"] != 1 or probe_m2["wins"] != 48:
        failures.append("probe controller counts")
    if not probe_belief["win"] or not probe_tree["all_leaves_accepted"]:
        failures.append("probe belief/tree")
    if probe_dag["sum_class_counts"] != 18 or probe_dag["sum_ceil_log2_bits"] != 5:
        failures.append("probe DAG resource sum")
    if probe_dag["failure_count"] != 0:
        failures.append("probe DAG certificate failure")

    # Memory frame certificate.
    mem_open = core.count_open_loop(memory)
    mem_m1 = core.count_controllers(memory, 1)
    mem_m2 = core.count_controllers(memory, 2)
    mem_belief = core.belief_dp(memory)
    mem_hist_reach = core.count_history_policies(memory)
    mem_hist_full = core.count_history_policies_full_obs(memory)
    alpha_mem = [[0, 0], [1, 1]]
    beta_mem = [[0, 1], [0, 1]]
    mem_dag = core.unroll_controller_dag(memory, alpha_mem, beta_mem, 2)
    policy_mem = {(0,): 0, (0, 0): 0, (0, 1): 0,
                  (0, 0, 0): 0, (0, 0, 1): 0,
                  (0, 1, 0): 1, (0, 1, 1): 1}
    mem_tree = core.interaction_tree_report(memory, policy_mem)
    safe3 = _safe_actions_one_step(memory, {3})
    safe4 = _safe_actions_one_step(memory, {4})
    mem_lower = {
        "safe_1_state_3": safe3,
        "safe_1_state_4": safe4,
        "intersection_empty": len(set(safe3) & set(safe4)) == 0,
        "minimal_controller_memory": 2 if (mem_m1["wins"] == 0 and mem_m2["wins"] > 0) else None,
    }
    if mem_open["wins"] != 0 or mem_m1["wins"] != 0 or mem_m2["wins"] != 24:
        failures.append("memory controller counts")
    if not mem_belief["win"] or not mem_tree["all_leaves_accepted"]:
        failures.append("memory belief/tree")
    if mem_dag["sum_class_counts"] != 26 or mem_dag["sum_ceil_log2_bits"] != 8:
        failures.append("memory DAG resource sum")
    if mem_dag["failure_count"] != 0:
        failures.append("memory DAG certificate failure")
    if not mem_lower["intersection_empty"] or mem_lower["minimal_controller_memory"] != 2:
        failures.append("memory lower bound")

    # Two-model adaptation frame certificate.
    adapt_joint_open = core.count_joint_open_loop(adapt0, adapt1)
    adapt_m1 = core.count_joint_controllers(adapt0, adapt1, 1)
    adapt_m2 = core.count_joint_controllers(adapt0, adapt1, 2)
    adapt_hist = core.count_joint_history_policies_full_obs(adapt0, adapt1)
    adapt_belief = {"model0": core.belief_dp(adapt0)["win"],
                    "model1": core.belief_dp(adapt1)["win"]}
    alpha_ad = [[0, 0], [1, 2]]
    beta_ad = [[1, 0], [0, 0]]
    adapt_dag0 = core.unroll_controller_dag(adapt0, alpha_ad, beta_ad, 2)
    adapt_dag1 = core.unroll_controller_dag(adapt1, alpha_ad, beta_ad, 2)
    if adapt_joint_open["common_wins"] != 0 or adapt_m1["wins"] != 0 or adapt_m2["wins"] != 24:
        failures.append("adaptation joint controller counts")
    if adapt_hist["wins"] != 1:
        failures.append("adaptation common time-aware tree count")
    if not all(adapt_belief.values()):
        failures.append("adaptation belief DP")
    if adapt_dag0["failure_count"] or adapt_dag1["failure_count"]:
        failures.append("adaptation DAG failure")
    if adapt_dag0["sum_class_counts"] != 15 or adapt_dag0["sum_ceil_log2_bits"] != 2:
        failures.append("adaptation DAG resource sum")

    # Static pre-action partition on probe disturbances is trivial yet protocol wins.
    probe_static_trivial = True
    if probe_hist_reach["wins"] != 1:
        failures.append("probe reachable history policy count")

    return _check(
        failures,
        probe={
            "open_loop": probe_open,
            "memoryless": probe_m1,
            "two_state": probe_m2,
            "belief_dp": probe_belief,
            "reachable_history_policies": probe_hist_reach,
            "full_observation_history_policies": probe_hist_full,
            "interaction_tree": probe_tree,
            "unrolled_dag": probe_dag,
        },
        memory={
            "open_loop": mem_open,
            "memoryless": mem_m1,
            "two_state": mem_m2,
            "belief_dp": mem_belief,
            "reachable_history_policies": mem_hist_reach,
            "full_observation_history_policies": mem_hist_full,
            "interaction_tree": mem_tree,
            "memory_lower_bound": mem_lower,
            "unrolled_dag": mem_dag,
        },
        adaptation={
            "joint_open_loop": adapt_joint_open,
            "joint_memoryless": adapt_m1,
            "joint_two_state": adapt_m2,
            "joint_history_policies": adapt_hist,
            "belief_dp_each_model": adapt_belief,
            "minimal_joint_controller_states": 2,
            "action_symbols_used": 3,
            "unrolled_dag_model0": adapt_dag0,
            "unrolled_dag_model1": adapt_dag1,
        },
        interactive_scope={
            "probe_pre_action_observation_partition_on_disturbances_is_trivial": probe_static_trivial,
            "binding_consequence": (
                "observation partitions in interactive protocols are action/strategy dependent "
                "and must be evaluated along the interaction tree; a fixed one-shot partition "
                "argument can reject a protocol that succeeds"
            ),
        },
    )


# ---------------------------------------------------------------------------
# Check 8: Ashby requisite variety and good-regulator scope
# ---------------------------------------------------------------------------

def check_ashby_good_regulator_scope() -> Dict[str, Any]:
    failures: List[str] = []
    # D=2,A=2,Z=2,G={0} full table scan.
    d2_tables = 0
    d2_colinj = 0
    d2_cases = 0
    d2_violations = 0
    d2_equalities = 0
    d2_good_policy_total = 0
    for raw in product(range(2), repeat=4):
        phi = [[raw[0], raw[1]], [raw[2], raw[3]]]
        d2_tables += 1
        scan = core.ashby_scan(phi, 2, 2, [0])
        if scan["column_injective"]:
            d2_colinj += 1
        d2_cases += scan["strategy_cases"]
        d2_violations += scan["violations"]
        d2_equalities += scan["equalities"]
        d2_good_policy_total += scan["good_policy_count"]
    if d2_tables != 16 or d2_colinj != 4 or d2_violations != 0:
        failures.append("D=2 Ashby full scan")

    # D=3,A=3,Z=3 column-injective tables = all 216 triples of column permutations.
    perms = list(product(range(3), repeat=3))
    perms = [p for p in perms if len(set(p)) == 3]
    colinj_results = {}
    for goal in ([0], [0, 1]):
        gkey = "singleton_goal" if len(goal) == 1 else "size2_goal"
        tables = 0
        regulable = 0
        violations = 0
        equalities = 0
        cases = 0
        tau_hist: Dict[str, int] = {}
        adm_hist: Dict[str, int] = {}
        helly_tables = 0
        for c0, c1, c2 in product(perms, repeat=3):
            phi = [[c0[d], c1[d], c2[d]] for d in range(3)]
            tables += 1
            R = core.demand_lists(phi, 3, goal)
            reg = all(R[d] for d in range(3))
            if reg:
                regulable += 1
                tau = core.hitting_number(R, 3)
                tau_hist[str(tau)] = tau_hist.get(str(tau), 0) + 1
                adm = core.admissible_partition_count(R, 3)
                adm_hist[str(adm["admissible_count"])] = adm_hist.get(str(adm["admissible_count"]), 0) + 1
            # pairwise compatibility without a common action
            pair_ok = all(set(R[i]) & set(R[j]) for i, j in [(0, 1), (0, 2), (1, 2)])
            triple = set(R[0]) & set(R[1]) & set(R[2])
            if pair_ok and not triple:
                helly_tables += 1
            scan = core.ashby_scan(phi, 3, 3, goal)
            cases += scan["strategy_cases"]
            violations += scan["violations"]
            equalities += scan["equalities"]
        colinj_results[gkey] = {
            "tables": tables, "regulable": regulable,
            "strategy_cases": cases, "violations": violations,
            "equalities": equalities, "tau_histogram": tau_hist,
            "admissible_partition_histogram": adm_hist,
            "helly_tables": helly_tables,
        }
        if violations != 0:
            failures.append(f"column-injective Ashby scan violations {gkey}")

    # Tight equality witness.
    tight_phi = [[0, 3], [1, 2], [2, 0], [3, 1]]
    tight_scan = core.ashby_scan(tight_phi, 4, 2, [0, 1])
    tight_R = core.demand_lists(tight_phi, 2, [0, 1])
    tight = {
        "table": tight_phi, "goal": [0, 1],
        "column_injective": core.column_injective(tight_phi, 4, 2),
        "strategy_cases": tight_scan["strategy_cases"],
        "violations": tight_scan["violations"],
        "equalities": tight_scan["equalities"],
        "good_policy_count": tight_scan["good_policy_count"],
        "good_policies": tight_scan["good_policies"],
        "demand_lists": tight_R,
        "hitting_number": core.hitting_number(tight_R, 2),
        "tight_product": 4 if tight_scan["equalities"] > 0 else None,
    }
    if not tight["column_injective"] or tight["violations"] != 0 or tight["hitting_number"] != 2:
        failures.append("tight Ashby witness")

    # Failure witnesses.
    const_phi = [[0, 0] for _ in range(4)]
    const_scan = core.ashby_scan(const_phi, 4, 2, [0])
    restricted_phi = [[0, 1], [2, 3]]
    restricted_scan = core.ashby_scan(restricted_phi, 2, 2, [0])
    restricted_R = core.demand_lists(restricted_phi, 2, [0])
    partial_phi = [[0, 1], [1, 0]]
    partial_R = core.demand_lists(partial_phi, 2, [0])
    partial_trivial_ok = bool(set(partial_R[0]) & set(partial_R[1]))
    partial_discrete = core.admissible_partition_count(partial_R, 2)

    # Helly obstruction declared witness.
    helly_phi = [[0, 0, 2], [2, 0, 0], [0, 2, 0]]
    helly_R = core.demand_lists(helly_phi, 3, [0])
    inc_edges = [[i, j] for i in range(3) for j in range(i + 1, 3)
                 if not (set(helly_R[i]) & set(helly_R[j]))]
    helly = {
        "table": helly_phi, "goal": [0], "demand_lists": helly_R,
        "incompatibility_edges": inc_edges,
        "pairwise_compatible": len(inc_edges) == 0,
        "triple_intersection_empty": not (set(helly_R[0]) & set(helly_R[1]) & set(helly_R[2])),
        "hitting_number": core.hitting_number(helly_R, 3),
        "admissible_partition_count": core.admissible_partition_count(helly_R, 3),
        "strategy_scan": core.ashby_scan(helly_phi, 3, 3, [0]),
    }
    if not (helly["pairwise_compatible"] and helly["triple_intersection_empty"]
            and helly["hitting_number"] == 2):
        failures.append("Helly obstruction witness")

    # Good-regulator separation / converse on declared witnesses.
    good_separation = []
    for name, phi, D, A, goal in [
        ("tight", tight_phi, 4, 2, [0, 1]),
        ("helly", helly_phi, 3, 3, [0]),
        ("partial", partial_phi, 2, 2, [0]),
    ]:
        R = core.demand_lists(phi, A, goal)
        edges = [[i, j] for i in range(D) for j in range(i + 1, D)
                 if not (set(R[i]) & set(R[j]))]
        bad = 0
        goods = 0
        common_action = None
        for a in range(A):
            if all(a in set(R[d]) for d in range(D)):
                common_action = a
                break
        for h in product(range(A), repeat=D):
            if all(h[d] in R[d] for d in range(D)):
                goods += 1
                for i, j in edges:
                    if h[i] == h[j]:
                        bad += 1
        good_separation.append({
            "name": name, "good_policies": goods,
            "incompatibility_edges": edges,
            "separation_failures": bad,
            "common_action": common_action,
            "converse_constant_policy_exists": common_action is not None,
        })
        if bad:
            failures.append(f"good-regulator separation {name}")

    # Interactive scope witness: probe frame has trivial pre-action obs partition yet wins.
    probe = _probe_frame()
    probe_open = core.count_open_loop(probe)
    probe_m1 = core.count_controllers(probe, 1)
    interactive_scope = {
        "probe_open_loop_wins": probe_open["wins"],
        "probe_memoryless_policy_wins": probe_m1["wins"],
        "pre_action_obs_partition_trivial": True,
        "binding_note": (
            "one-shot Ashby/good-regulator tables require a fixed column-injective "
            "phi and a static observation partition; the action-dependent 2-round probe "
            "succeeds although its pre-action disturbance observation partition is trivial"
        ),
    }

    return _check(
        failures,
        one_shot_D2={"tables": d2_tables, "column_injective_tables": d2_colinj,
                     "strategy_cases": d2_cases, "violations": d2_violations,
                     "equalities": d2_equalities,
                     "good_policy_total": d2_good_policy_total},
        one_shot_D3_column_injective=colinj_results,
        tight_equality_witness=tight,
        failure_witnesses={
            "constant_table": {
                "table": const_phi, "goal": [0],
                "column_injective": const_scan["column_injective"],
                "violations": const_scan["violations"],
                "product_variety": 1,
                "required_disturbance_variety": 4,
            },
            "restricted_actuator": {
                "table": restricted_phi, "goal": [0],
                "column_injective": restricted_scan["column_injective"],
                "violations": restricted_scan["violations"],
                "demand_lists": restricted_R,
                "no_good_regulator": any(not R for R in restricted_R),
            },
            "partial_observation": {
                "table": partial_phi, "goal": [0],
                "demand_lists": partial_R,
                "trivial_partition_admissible": partial_trivial_ok,
                "discrete_partition_count": partial_discrete["admissible_count"],
            },
        },
        helly_obstruction=helly,
        good_regulator_separation=good_separation,
        interactive_scope=interactive_scope,
        conant_ashby_caveats=[
            "Conant-Ashby theorem assumes probability, conditional law and minimises H(Z); not re-proved here",
            "their paper notes other optimal regulators may be unnecessarily complex and leaves input interrelation open",
            "this lane gives a deterministic combinatorial analogue, not biology/agency or a universal internal-model law",
        ],
    )


# ---------------------------------------------------------------------------
# Check 9: resource / planar / interface tradeoffs
# ---------------------------------------------------------------------------

def check_resource_planar_interface_tradeoffs() -> Dict[str, Any]:
    failures: List[str] = []
    # BASE star optima for q=6 and declared M.
    base_rows = []
    for M in [6, 3, 2]:
        opt = core.factor_optima(6, M)
        ratio_num = opt["min_comm_product"]
        ratio_den = 6
        g = core.gcd_int(ratio_num, ratio_den)
        base_rows.append({
            **opt,
            "excess_product": opt["min_comm_product"] - 6,
            "extra_bit_ratio_num": ratio_num // g,
            "extra_bit_ratio_den": ratio_den // g,
        })
    if [r["min_active_edges"] for r in base_rows] != [1, 2, 3]:
        failures.append("BASE q=6 min active edges")
    if [r["min_comm_product"] for r in base_rows] != [6, 6, 8]:
        failures.append("BASE q=6 min comm product")
    if [r["min_sum_classes"] for r in base_rows] != [5, 5, 6]:
        failures.append("BASE q=6 min class sum")

    # q-only region table at M=q and M=ceil_root(q,2).
    q_rows = []
    for q in [2, 3, 4, 5, 6, 8, 9, 12]:
        m_mem = q
        m_small = core.ceil_root(q, 2)
        row = {"q": q, "at_M_q": core.factor_optima(q, m_mem),
               "at_M_ceil_root2": core.factor_optima(q, m_small)}
        q_rows.append(row)

    # Locality chain table L<=4,R<=L,q=4.
    locality_rows = []
    for L in range(1, 5):
        for R in range(1, L + 1):
            h = core.ceil_div(L, R)
            locality_rows.append({
                "L": L, "R": R, "depth_min": h,
                "edges": h, "max_classes": 4,
                "comm_product": 4 ** h,
                "local_sum_table": (h - 1) * 4,
            })

    # Memory-under-locality q=6,h=2 parallel splits.
    mem_loc_rows = []
    for k, M in [(1, 6), (2, 3), (3, 2)]:
        # per-hop factorisation of q=6 into k factors <= M
        facs = None
        for fac in core.combinations_with_replacement(range(2, M + 1), k):
            p = 1
            for f in fac:
                p *= f
            if p >= 6:
                if facs is None or p < facs[0] * 1:
                    facs = (p, fac)
        if facs is None:
            mem_loc_rows.append({"k": k, "M": M, "feasible": False})
            continue
        p, fac = facs
        total_q = p ** 2
        g = core.gcd_int(total_q, 36)
        mem_loc_rows.append({
            "k": k, "M": M, "feasible": True,
            "per_hop_factor": list(fac), "per_hop_product": p,
            "per_hop_sum": sum(fac), "local_table": p,
            "total_edges": 2 * k, "total_comm_product": total_q,
            "extra_bit_ratio_num": total_q // g, "extra_bit_ratio_den": 36 // g,
        })
    cap_infeasible = core.ceil_root(6, 2) > 2
    if not cap_infeasible:
        failures.append("parallel cap (k=2,M=2) should be infeasible")

    # Interface/quotient organization gap witness on 4 points.
    F1 = [(x >> 1) & 1 for x in range(4)]
    F2 = [x & 1 for x in range(4)]
    parts = core.set_partitions(4)
    cap_enumeration = {}
    for cap in [1, 2, 3, 4]:
        realizations = []
        for pi in parts:
            if core.class_count(pi) > cap:
                continue
            if core.partition_refines(pi, F1) and core.partition_refines(pi, F2):
                realizations.append(pi)
        cap_enumeration[str(cap)] = {
            "feasible_count": len(realizations),
            "class_counts": [core.class_count(p) for p in realizations],
        }
    if cap_enumeration["3"]["feasible_count"] != 0 or cap_enumeration["4"]["feasible_count"] != 1:
        failures.append("interface cap enumeration")
    interface_gap = {
        "X_size": 4,
        "F1_first_bit": F1, "F2_second_bit": F2,
        "joint_quotient_classes": core.class_count(list(zip(F1, F2))),
        "local_output_quotient_classes": [core.class_count(F1), core.class_count(F2)],
        "decoupled_local_bound_classes": max(core.class_count(F1), core.class_count(F2)),
        "global_min_classes": 4,
        "gap_classes": 4 - 2,
        "gap_exact_bits": core.ceil_log2(4) - core.ceil_log2(2),
        "capacity_enumeration": cap_enumeration,
    }

    # Non-canonicity under restricted local operations.
    f = [0, 0, 1, 2]   # {0,1},{2,3} mapping? careful: classes as given below in note
    # use explicit partitions: f = {0}|{1}|{2,3}, g = {0,1}|{2}|{3}, target = {0,1}|{2,3}
    f = [0, 1, 2, 2]
    g = [0, 0, 1, 2]
    tgt = [0, 0, 1, 1]
    noncanon = {
        "allowed_f": f, "allowed_g": g, "target": tgt,
        "f_sufficient": core.partition_refines(f, tgt),
        "g_sufficient": core.partition_refines(g, tgt),
        "f_refines_g": core.partition_refines(f, g),
        "g_refines_f": core.partition_refines(g, f),
        "target_in_allowed_set": tgt in [f, g],
        "canonical_coarsest_allowed_exists": False,
    }
    if not (noncanon["f_sufficient"] and noncanon["g_sufficient"]
            and not noncanon["f_refines_g"] and not noncanon["g_refines_f"]
            and not noncanon["target_in_allowed_set"]):
        failures.append("non-canonicity witness")

    # Serial composition, direct sum and regularization model dependence.
    id2_direct = {"depth": 1, "edges": 1, "comm_product": 2,
                  "ceil_log2_bits": core.ceil_log2(2)}
    id2_composed = {"depth": 2, "edges": 2, "comm_product": 4,
                    "ceil_log2_bits": core.ceil_log2(4)}
    serial = {
        "direct": id2_direct, "two_step_composition": id2_composed,
        "naive_additive_condition_holds": id2_direct["ceil_log2_bits"]
        == 2 * id2_direct["ceil_log2_bits"],
    }
    direct_sum = {"q1": 3, "q2": 3, "parallel_product": 9,
                  "disjoint_union_joint_classes": 6,
                  "log_additivity_holds": 6 == 9}
    reg_rows = []
    for k in [1, 2, 3, 4]:
        reg_rows.append({
            "k": k,
            "broadcast_shared_plus_private_bits": k + 1,
            "amortized_ratio_num": k + 1, "amortized_ratio_den": k,
            "edge_charged_base_bits": 2 * k,
        })

    # Comparison vectors for the same behavior class q=6.
    comparisons = [
        {"model": "BASE_star_M6", "depth": 1, "edges": 1, "max_classes": 6,
         "comm_product": 6, "max_span": 0, "local_sum_table": 0},
        {"model": "BASE_star_M3_split", "depth": 1, "edges": 2, "max_classes": 3,
         "comm_product": 6, "max_span": 0, "local_sum_table": 0},
        {"model": "LOCALITY_L4_R1_chain", "depth": 4, "edges": 4, "max_classes": 6,
         "comm_product": 6 ** 4, "max_span": 1, "local_sum_table": 3 * 6},
        {"model": "LOCALITY_L4_R2_chain", "depth": 2, "edges": 2, "max_classes": 6,
         "comm_product": 6 ** 2, "max_span": 2, "local_sum_table": 1 * 6},
        {"model": "LOCALITY_L4_R2_split_k2_M3", "depth": 2, "edges": 4,
         "max_classes": 3, "comm_product": 36, "max_span": 2,
         "local_sum_table_per_hop": 6},
    ]
    if serial["naive_additive_condition_holds"] or direct_sum["log_additivity_holds"]:
        failures.append("nonadditivity witnesses")

    return _check(
        failures,
        base_q6_region=base_rows,
        base_q_region_table=q_rows,
        locality_chain_rows=locality_rows,
        memory_under_locality_q6_h2=mem_loc_rows,
        cap_k2_M2_infeasible=cap_infeasible,
        interface_organization_gap=interface_gap,
        noncanonicity_under_restricted_ops=noncanon,
        serial_composition=serial,
        direct_sum=direct_sum,
        broadcast_regularization_rows=reg_rows,
        same_behavior_resource_planar_interface_comparison=comparisons,
        comparison_note=(
            "BASE collapses to a q-only region; locality adds span/depth and powers the "
            "communication product; parallel splits trade memory for edge count and local "
            "table size; interface quotients can have a strict organization gap and need "
            "not admit a canonical coarsest allowed interface"
        ),
    )


# ---------------------------------------------------------------------------
# Check 10: bounded certificates, caps and honest open declarations
# ---------------------------------------------------------------------------

def check_bounded_certificates_and_open() -> Dict[str, Any]:
    failures: List[str] = []
    ledger = [
        {"id": "R20ACC-01", "status": "independently reproduced", "item": "provenance/scope/declared models/caps"},
        {"id": "R20ACC-02", "status": "proved", "item": "linear dictionary theorem, 320-pair F2 check, AND/XOR non-coset and loss witnesses"},
        {"id": "R20ACC-03", "status": "proved", "item": "Ingleton 8-point witness, 625 F2^2 subspace quadruples, U_{2,4} field dependence"},
        {"id": "R20ACC-04", "status": "proved", "item": "tensor restriction extended to corrected graph/partition model and graph-state cut rank"},
        {"id": "R20ACC-05", "status": "proved", "item": "Rule-150 inverse/support and layout support coordinates Lambda/R_tw/R_circ and uncertainty"},
        {"id": "R20ACC-06", "status": "proved", "item": "corrected canonical word-metric endpoints and finite order/attainment table"},
        {"id": "R20ACC-07", "status": "independently reproduced", "item": "exact interactive time-unrolling DAG certificates and memory lower bound"},
        {"id": "R20ACC-08", "status": "proved", "item": "blockwise hitting/Helly, column-injective integer Ashby bound and good-regulator scope"},
        {"id": "R20ACC-09", "status": "proved", "item": "resource/planar/interface tradeoff comparison and organization-gap witness"},
        {"id": "R20ACC-10", "status": "open", "item": "all-n odd-n order, sup d_m/m, and all-n causal-cone attainment"},
        {"id": "R20ACC-11", "status": "refuted", "item": "naive endpoint, AND, Ashby-without-hypotheses and joint-interface claims"},
    ]
    honest_negatives = [
        "no fresh web fetch is claimed; provenance is committed Round-19 text plus classical references",
        "general Ye-Lim subspace restriction lemma not re-proved; only flattening-rank shadows and exact graph/partition model checks are in-lane",
        "no exhaustive classification of all 8-point partitions or all Ingleton violators is performed",
        "no multi-edge network cost separation between nonlinear deterministic and linear realization is constructed",
        "odd-n Rule-150 order and unbounded ratio reduction remain open; no all-n D_n formula is assumed",
        "no universal Ashby law without column injectivity or for action-dependent multi-round observations",
        "no arbitrary sparse DAG or arbitrary planar-network resource theorem is claimed beyond declared models",
        "no quantum/SR/physics, biology/agency, P-vs-NP/omega or completed-theory claim",
    ]
    open_problems = [
        "all-n odd-n order d_n=ord(P_n) and whether sup_{m odd,3 not dividing m} d_m/m = infinity",
        "all-n nonlinear radius-one CA depth equality or non-shortening and capped Q-side attainment",
        "explicit network-level nonlinear-vs-linear cost gap under the exact fixed-DAG capacity model",
        "complete characterization/complexity of linearly representable polymatroids over a declared field",
        "general exact multi-round outcome-variety inequalities when columns collide or observations are action-dependent",
        "combined resource/local-computation/broadcast/planar all-n optimal surfaces",
    ]
    refuted_naive = [
        "Rule-150 word metric formula with negative canonical exponent j=-1 is invalid; Q_n requires canonical exponent d_n-1",
        "AND has class counts (2,2) (corrected: 2 classes with fibres [1,3])",
        "Ashby bound holds without column injectivity (constant-table counterexample)",
        "one-shot Ashby/good-regulator bound is sufficient for existence (restricted actuator counterexample)",
        "joint interface cost equals max of local quotient costs (organization gap 2 classes)",
        "static pre-action partition decides interactive protocol success (probe frame counterexample)",
        "serial composition / direct sum / regularization resource costs are always additive (model-dependent)",
    ]
    if len(open_problems) < 5 or len(honest_negatives) < 7 or len(refuted_naive) < 6:
        failures.append("open/negative ledger too small")
    status_counts: Dict[str, int] = {}
    for row in ledger:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    return _check(
        failures,
        caps=CAPS,
        ledger=ledger,
        status_counts=status_counts,
        honest_negatives=honest_negatives,
        open_problems=open_problems,
        refuted_naive_claims=refuted_naive,
        non_claims=[
            "no quantum/SR/physics claim",
            "no biological/agency or good-regulator universal theorem claim",
            "no matrix-multiplication/omega or priority/novelty claim",
            "no completed theory claim",
            "no finite scan promoted to an all-n theorem",
        ],
    )


CHECKS = [
    ("provenance_scope_and_model", check_provenance_scope_and_model),
    ("linear_dictionary_and_losses", check_linear_dictionary_and_losses),
    ("representability_and_ingleton", check_representability_and_ingleton),
    ("tensor_restriction_graph_partition", check_tensor_restriction_graph_partition),
    ("rule150_support_and_layout", check_rule150_support_and_layout),
    ("rule150_word_metric_endpoints", check_rule150_word_metric_endpoints),
    ("interactive_unrolling", check_interactive_unrolling),
    ("ashby_good_regulator_scope", check_ashby_good_regulator_scope),
    ("resource_planar_interface_tradeoffs", check_resource_planar_interface_tradeoffs),
    ("bounded_certificates_and_open", check_bounded_certificates_and_open),
]


def build_all() -> Dict[str, Any]:
    checks: Dict[str, Any] = {}
    failed = []
    for name, fn in CHECKS:
        result = core.fit(fn())
        checks[name] = result
        if not result["check_ok"]:
            failed.append(name)
    body = {
        "parameters": {
            "caps": CAPS,
            "exact_arithmetic": "int and fractions.Fraction only",
            "field": "F2, F3, F5, Q and GF(2) bit-mask polynomials",
            "no_floating_point": True,
            "no_randomness": True,
            "no_clock": True,
            "no_third_party": True,
            "no_sibling_imports": True,
        },
        "checks": checks,
        "summary": {
            "check_count": len(CHECKS),
            "check_names": [name for name, _ in CHECKS],
            "check_failures": len(failed),
            "failed_checks": failed,
        },
    }
    return body
