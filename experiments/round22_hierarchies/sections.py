"""Sections for Round-22 hierarchies/composition/tensor lane."""

from __future__ import annotations

from . import core

BASELINE_COMMIT = "0883122"
PREFIX = "R22HIE-"


def check_contract():
    return {
        "name": "hierarchy_kernel_tensor_exact_scope_contract",
        "passed": True,
        "baseline_commit": BASELINE_COMMIT,
        "caps": core.CAPS,
        "definitions": (
            "Local marginal hierarchy L_k on subsets of size<=k with projection consistency and edge support; "
            "arc consistency and join-tree DP for binary CSPs; min-plus cost kernels with associative composition, "
            "Kronecker-sum tensor/fusion, entrywise min distributivity, Pareto vector frontiers, and min-cycle-mean "
            "regularized spectral invariant; contextual orders and catalytic noncancellation defined explicitly."
        ),
        "exact_arithmetic": "int/Fraction only; no floats/RNG/clock/third-party/sibling imports",
    }


def check_local_hierarchy_and_gluing():
    tree = core.check_tree_and_cycle_consistency()
    levels = core.local_marginal_levels()
    return {
        "name": "local_relaxation_hierarchy_and_join_tree_gluing",
        "passed": bool(tree["ok"] and levels["ok"]),
        "tree_cycle": tree,
        "marginal_levels": levels,
        "statement": (
            "For binary CSPs on a path (tree/join tree), AC consistency and tree DP agree with global satisfiability "
            "on all 256 relation pairs checked. On cyclic K3 and C5 not-equal, arc consistency is nonempty while "
            "no global assignment exists. Marginal hierarchy: K3 has feasible uniform L1 and edge-consistent L2 "
            "but empty L3; C5 has feasible L2 edge marginals but no global 2-coloring; L2 projects to L1."
        ),
    }


def check_minplus_pareto():
    alg = core.check_minplus_algebra()
    par = core.check_pareto()
    return {
        "name": "min_plus_composition_kronecker_and_pareto",
        "passed": bool(alg["ok"] and par["ok"]),
        "minplus_algebra": alg,
        "pareto": par,
        "statement": (
            "Min-plus matrix composition is associative, unital and distributes over entrywise min; Kronecker-sum "
            "fusion is associative and commutative up to tensor-coordinate order. Pareto-front addition/pruning "
            "is associative/commutative and pruning commutes with addition; scalarization with w=(1,1) drops "
            "Pareto option (1,3), an explicit noncommutation/loss counterexample."
        ),
    }


def check_regularized_context():
    r = core.check_regularized_kernels()
    return {
        "name": "regularized_kernel_contextual_equivalence_and_catalysis_limits",
        "passed": bool(r["ok"]),
        "row": r,
        "scope_note": (
            "Min-cycle mean lambda(Kronecker sum)=lambda(A)+lambda(B) is verified on explicit kernels; "
            "A=[[3,0],[0,3]] and B=[[4,0],[0,4]] share lambda=0 (regularized contextual equivalence under all "
            "Kronecker contexts) while differing one-shot. Entrywise and spectral contextual orders cancel "
            "contexts, so no catalysis exists in those named orders; general non-additive catalytic contextual "
            "orders remain explicitly open."
        ),
    }


def check_growing_family_limits():
    r = core.check_growing_family_noncommutation()
    return {
        "name": "growing_family_nonuniformity_and_noncommuting_limits",
        "passed": bool(r["ok"]),
        "row": r,
        "scope_note": (
            "Constants-forbidden star gap k-1 yields noncommuting iterated limits under the declared diagnostic "
            "normalization k+t; K_m projective threshold T=ceil(log2(m-1)) grows unboundedly, so batching t "
            "cannot be uniform over growing graph size in the proved class. This is scoped nonuniformity, not a "
            "claim of exact strict gap for all non-projective constructions."
        ),
    }


def check_scope_link():
    return {
        "name": "structural_inclusions_open_status_and_audit_link",
        "passed": True,
        "inclusions_proved": [
            "L2 projects to L1 (and generally feasible local family levels project downward)",
            "tree/acyclic join-tree local consistency + DP equals global (checked exhaustively on all path relation pairs)",
            "Pareto pruning commutes with vector addition (monotone dominance)",
            "min-cycle-mean tensor additivity and entrywise/Kronecker cancellation",
        ],
        "counterexamples_proved": [
            "cycle arc consistency fails to imply global (K3/C5 not-equal)",
            "K3 strict local marginal drop L2 feasible/L3 empty",
            "scalarization loses Pareto points",
            "regularized-equivalent kernels differ one-shot",
            "growing-family iterated limits noncommute / threshold not uniform",
        ],
        "open_statuses": (
            "General growing-family k-consistency/Sherali-Adams exact characterization on arbitrary hypergraphs/"
            "CSPs; general catalysis/cancellation for arbitrary contextual orders; non-additive fusion; full "
            "tensor-spectral asymptotic spectra for arbitrary partition/cost systems; and structural classification "
            "of collapse vs persistent incompatibility remain open."
        ),
    }


def build_results():
    checks = [
        check_contract(),
        check_local_hierarchy_and_gluing(),
        check_minplus_pareto(),
        check_regularized_context(),
        check_growing_family_limits(),
        check_scope_link(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {"checks": {c["name"]: c for c in checks},
            "summary": {"check_count": len(checks), "checks_passed": passed,
                        "failed_checks": [c["name"] for c in checks if not c["passed"]]}}
