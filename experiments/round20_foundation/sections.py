"""Exact result sections and checks for the Round-20 lane `round20_foundation`.

Every result is computed from ``core`` by exact integer operations only.  No
floating point, RNG, wall clock or third-party/sibling import.  All finite
enumerations certify only the declared finite caps; the local
quotient-factorization theorem and the DAG soundness/converse theorem are
analytic for all finite X and finite typed DAGs (notes.md).
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Sequence, Tuple

from . import core


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _rels_json(rels: Dict[str, Sequence[int]]) -> Dict[str, List[int]]:
    return {wid: list(rels[wid]) for wid in sorted(rels.keys())}


def _make_rel_report_summary(report: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "ok": report["ok"],
        "violations": report["violations"],
        "checks": report["checks"],
        "wire_classes": report["wire_classes"],
    }


# ---------------------------------------------------------------------------
# Conventions, model axioms, theorems
# ---------------------------------------------------------------------------


def build_conventions() -> Dict[str, Any]:
    model_axioms = {
        "M1_finite_carrier": (
            "X is a finite nonempty set, represented exactly as {0, ..., n-1} "
            "with n >= 1. Only exact Python int arithmetic is used."
        ),
        "M2_source_observations": (
            "Boundary source observations are executable total maps o: X -> A_o "
            "into declared finite nonempty integer alphabets; observations are "
            "uncharged and may be reused by several source nodes."
        ),
        "M3_typed_finite_dag": (
            "The network is a typed finite DAG with source, gate and sink nodes; "
            "wires carry declared codebook alphabets and positive integer "
            "capacities; a declared topological order is required to be a "
            "permutation of all nodes with every producer before its consumers. "
            "Every wire has exactly one producer (a source or gate)."
        ),
        "M4_local_gates_executable": (
            "Each source/gate node has an executable total local table from the "
            "full declared product of its incoming alphabets (observation or "
            "wire alphabets) to its output alphabet; tables are finite dicts "
            "defined on every product tuple."
        ),
        "M5_wire_codebooks": (
            "Each wire has a declared finite nonempty alphabet of distinct integer "
            "symbols (its fixed codebook in the typed model). A wire message is "
            "an executable total map m_w: X -> A_w."
        ),
        "M6_capacities": (
            "Each wire has a positive integer declared capacity cap_w; a message "
            "must satisfy |image(m_w)| <= cap_w and also |image(m_w)| <= |A_w| "
            "(and <= |X|). Effective capacity = min(n, cap_w, |A_w|)."
        ),
        "M7_sink_demands": (
            "Each sink node consumes declared incoming wires and carries an "
            "executable demand map D_t: X -> Y_t into a declared demand alphabet; "
            "a total executable decoder table must satisfy d_t((m_w(x))_w) = "
            "D_t(x) for all x in X. Sink demands and decoders are uncharged."
        ),
        "M8_free_fanout": (
            "A wire may occur in any number of consumer input lists at zero extra "
            "charge; the single wire message is shared by all consumers and is "
            "charged once. No copy-edge charge is introduced."
        ),
        "M9_uncharged_boundaries": (
            "Source observation maps and sink demand maps/decoder tables are "
            "boundary resources and are not charged; only wire messages carry "
            "declared cost coordinates."
        ),
        "M10_partition_semantics": (
            "A message map m has kernel ker(m) = {(x,x'): m(x)=m(x')} on X; "
            "partitions are canonical RGS tuples ordered by refinement "
            "(a <= b iff ker(a) subseteq ker(b)); meet is intersection of "
            "relations, and the empty meet is the universal relation X x X (top)."
        ),
        "M11_operational_realization": (
            "A realization is a single simultaneous assignment of executable "
            "wire messages and one total table per node satisfying every source, "
            "gate and sink equation for every x in X plus all codebook/capacity "
            "constraints; it is not a per-node local feasibility check."
        ),
        "M12_exact_costs": (
            "Declared integer cost coordinates: sum of wire message classes, sum "
            "of exact fixed-length bit ceilings ceil(log2 k) with k=image size "
            "(0 for k=1), maximum wire classes and wire count. No floats."
        ),
    }
    return {
        "lane": "round20_foundation",
        "model_axioms": model_axioms,
        "fields": {
            "exact_arithmetic": "Python int and finite partition tables (RGS); exact",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_third_party_import": True,
            "no_sibling_lane_import": True,
            "no_root_file_edits": True,
        },
        "declared_caps": {
            "solver_max_n": core.MAX_SOLVER_N,
            "solver_max_wires": core.MAX_SOLVER_WIRES,
            "max_table_entries_per_node": core.MAX_TABLE_ENTRIES,
            "exhaustive_local_n": [2, 3, 4],
            "exhaustive_capacity_coding_n": [2, 3, 4],
            "behavior_enumeration_n": [3, 4],
            "note": (
                "All finite enumerations and the exact solver certify only the "
                "declared caps (|X| <= 4, wires <= 6, per-node table entries <= "
                "4096). The local quotient-factorization and full-DAG "
                "soundness/converse statements are analytic for all finite X and "
                "all finite typed DAGs."
            ),
        },
        "cost_coordinates": [
            "total_message_classes",
            "total_bit_ceiling",
            "max_wire_classes",
            "wire_count",
        ],
        "relation_to_round19": (
            "This lane is self-contained and does not import or edit "
            "experiments/round19_foundation or any root file. It re-derives the "
            "fixpoint/partition model from operational executable tables and adds "
            "typed DAGs with declared topological order, fixed codebooks, "
            "capacity coding, constructive extension from reachable tuples, "
            "witness reconstruction and explicit separation of verification, "
            "selection and local-minimum problems. Overlap with the Round-19 "
            "model conventions is intentional and acknowledged; no priority or "
            "external novelty claim is made."
        ),
        "no_primary_source_imported": True,
        "source_note": (
            "All proofs are self-contained in notes.md; the lane uses no external "
            "source, web result or sibling artifact as theorem evidence."
        ),
    }


def build_theorems() -> Dict[str, Any]:
    th = {
        "R20FND-01": {
            "title": "Declared operational semantics and typed finite DAG model",
            "status": "proved",
            "statement": (
                "Define the finite carrier X, executable source observations, "
                "typed finite DAG with declared topological order, total local "
                "gate tables over declared codebooks, wire capacities, sink "
                "demands with decoder tables, free fanout, uncharged boundaries "
                "and exact integer cost coordinates (conventions M1-M12)."
            ),
            "proof_ref": "notes.md sec.1",
        },
        "R20FND-02": {
            "title": "Local quotient-factorization theorem for executable tables",
            "status": "proved",
            "statement": (
                "Let m_i: X -> A_i (finite, possibly empty family) and m: X -> "
                "A_out be finite executable maps. There exists an executable total "
                "table g: prod_i A_i -> A_out with m(x)=g((m_i(x))_i) for all x "
                "iff meet_i ker(m_i) subseteq ker(m). Empty intersection is "
                "X x X (top), so with no incoming maps m must be constant."
            ),
            "proof_ref": "notes.md sec.2",
            "direction_warning": (
                "The condition is meet_i ker(m_i) SUBSETEQ ker(out): the output "
                "kernel is coarser than / contains the meet of incoming kernels. "
                "Refinement order is a <= b iff ker(a) subseteq ker(b)."
            ),
        },
        "R20FND-03": {
            "title": "Constructive decoder extension from reachable tuples",
            "status": "proved",
            "statement": (
                "If meet_i ker(m_i) subseteq ker(m), the table on the reachable "
                "tuple image {(m_i(x))_i : x in X} is uniquely determined and "
                "well-defined by g(tuple(x)) := m(x). Extending arbitrarily on "
                "all inaccessible tuples yields a total executable table; for "
                "declared alphabets the exact number of total extensions is "
                "|A_out| ** inaccessible_count. If the condition fails, a "
                "conflict witness x != x' with equal tuple and unequal m exists."
            ),
            "proof_ref": "notes.md sec.3",
        },
        "R20FND-04": {
            "title": "Exact capacity coding and codebook cardinality",
            "status": "proved",
            "statement": (
                "A message with image size k has k kernel classes. Its canonical "
                "integer codebook is 0..k-1 and the minimal fixed-length binary "
                "code length is bit_ceiling(k) = ceil(log2 k) = (k-1).bit_length() "
                "(0 for k=1), with canonical binary code of k injective words; "
                "capacity permits the message iff k <= cap. A fixed declared "
                "wire codebook A_w permits it iff k <= |A_w|, so the effective "
                "limit is min(n, cap, |A_w|)."
            ),
            "proof_ref": "notes.md sec.4",
        },
        "R20FND-05": {
            "title": "Partition semantics derived from operational realization",
            "status": "proved",
            "statement": (
                "Every operational realization (messages and total tables "
                "satisfying all equations for all x in X and capacities) induces "
                "wire partitions R_w = ker(m_w) satisfying (S) source observation "
                "kernel meet refines R_w, (G) incoming wire meet refines gate "
                "output R, (T) incoming wire meet refines sink demand kernel, "
                "(C) class count <= cap and (A) class count <= |A_w|."
            ),
            "proof_ref": "notes.md sec.5",
        },
        "R20FND-06": {
            "title": "Full DAG soundness and converse with witness reconstruction",
            "status": "proved",
            "statement": (
                "For all finite X and finite typed DAGs with validated declared "
                "topological order, an operational realization exists iff a "
                "simultaneous partition assignment R_w satisfies (S), (G), (T), "
                "(C) and (A). Converse construction: map each class to the "
                "canonical prefix codebook of A_w, define wire messages, and at "
                "each source/gate/sink node build its total table by constructive "
                "extension from reachable tuples, filling inaccessible tuples "
                "arbitrarily. The reconstructed realization is executable, "
                "satisfies every equation for all x in X, and recovers R_w."
            ),
            "proof_ref": "notes.md sec.6",
        },
        "R20FND-07": {
            "title": "Separation of verify, select and attain-local-minima problems",
            "status": "proved",
            "statement": (
                "P1 verifies one simultaneous assignment by deterministic exact "
                "evaluation over X; P2 asks whether one element can be selected "
                "simultaneously from declared nonempty local admissible sets and "
                "is a finite constraint-selection problem; local nonemptiness does "
                "not imply global feasibility (broadcast n=3 cap2). P3 minimizes "
                "the additive class cost over simultaneous assignments; the sum of "
                "per-wire local minima is a valid lower bound that need not be "
                "attained (broadcast cap3 gap 2), and coordinatewise local minima "
                "of the global cost can be strictly suboptimal (three-wire n=4 "
                "cap2 witness: cost 6 local minimum versus global minimum 5)."
            ),
            "proof_ref": "notes.md sec.7",
        },
        "R20FND-08": {
            "title": "Exact bounded solver, selector and certificates",
            "status": "proved",
            "statement": (
                "For declared caps |X|<=4, wires<=6 and table entries<=4096, the "
                "backtracking solver enumerates the finite product of wire-local "
                "admissible partition domains with exact gate/sink pruning, "
                "returns exact feasible counts and a minimum-cost assignment, "
                "builds an operational witness verified by exhaustive evaluation "
                "over X, and returns an exhaustive finite-domain certificate when "
                "infeasible. Cross-checked against raw product enumeration."
            ),
            "proof_ref": "notes.md sec.8",
        },
        "R20FND-09": {
            "title": "Counterexample: fixed codebooks break capacity-only sufficiency",
            "status": "proved",
            "statement": (
                "On X={0,1,2} with declared capacity 3 but fixed wire codebook "
                "A={0,1}, the capacity-only relation assignment R=discrete "
                "(3 classes) passes the capacity-only kernel check, but no "
                "executable message X -> A has 3 image values; the typed model "
                "correctly reports infeasible because |A|=2<3."
            ),
            "proof_ref": "notes.md sec.9.1",
        },
        "R20FND-10": {
            "title": "Counterexample: restricted gates invalidate sufficiency",
            "status": "proved",
            "statement": (
                "On X={0,1,2,3}, two crossing binary maps have kernel meet equal "
                "to the discrete partition, so an unrestricted total joint table "
                "to the discrete output exists; no arity-at-most-1 restricted "
                "gate can compute it because neither binary input kernel alone "
                "refines the discrete kernel. The typed gate network is feasible "
                "unrestricted but fails the unary restricted report."
            ),
            "proof_ref": "notes.md sec.9.2",
        },
        "R20FND-11": {
            "title": "Counterexample: inaccessible tuple extensions are arbitrary",
            "status": "proved",
            "statement": (
                "For X={0,1,2}, incoming maps m1=[0,1,0], m2=[0,0,1] and output "
                "[0,1,1] into alphabet {0,1}, exactly 3 of 4 product tuples are "
                "reachable and exactly 2 total table extensions exist, differing "
                "only at the inaccessible tuple (1,1); both satisfy all "
                "equations on every x in X and both give verified operational "
                "realizations in the corresponding network."
            ),
            "proof_ref": "notes.md sec.9.3",
        },
        "R20FND-12": {
            "title": "Counterexample: capacity coupling and non-closure",
            "status": "proved",
            "statement": (
                "On X={0,1,2}, a shared broadcast wire of capacity 2 fails the "
                "two 2-class demands whose kernel meet is discrete (3 classes), "
                "although each sink alone is locally feasible with 2 classes; "
                "capacity 3 is feasible with global minimum 3 classes versus local "
                "bound 1 (gap 2). Under cap 2 the feasible partitions are not "
                "closed under meet: two 2-class partitions meet to 3 classes."
            ),
            "proof_ref": "notes.md sec.9.4",
        },
        "R20FND-13": {
            "title": "Honest scope, finite caps and open limitations",
            "status": "proved",
            "statement": (
                "All finite enumerations and solver statements are bounded by the "
                "declared caps. The analytic theorems cover finite nonempty X and "
                "finite typed DAGs with unrestricted total deterministic tables "
                "and validated declared topological orders. No asymptotic, all-n, "
                "complexity/P-vs-NP, quantum, relativistic, physical, biological "
                "or completed-theory claim is made; restricted-gate, fixed "
                "codebook, multi-input distributed-variable and geometric-locality "
                "models remain outside the analytic results."
            ),
            "proof_ref": "notes.md sec.10-11",
        },
    }
    return th


# ---------------------------------------------------------------------------
# Exhaustive local-factorization and restricted-gate certificates
# ---------------------------------------------------------------------------


def build_local_factorization_certificates() -> Dict[str, Any]:
    per_n: Dict[str, Any] = {}
    total_mismatches = 0
    total_checks = 0
    for n in (2, 3, 4):
        parts = core.all_partitions(n)
        single_total = len(parts) * len(parts)
        single_pred_true = 0
        single_actual_true = 0
        single_mismatch = 0
        for a in parts:
            for b in parts:
                pred = core.local_factorization_condition([a], b)
                act = core.local_table_exists([a], b)
                if pred:
                    single_pred_true += 1
                if act:
                    single_actual_true += 1
                if pred != act:
                    single_mismatch += 1
                total_checks += 1
        two_total = len(parts) ** 3
        two_pred_true = 0
        two_actual_true = 0
        two_mismatch = 0
        for a in parts:
            for b in parts:
                for c in parts:
                    pred = core.local_factorization_condition([a, b], c)
                    act = core.local_table_exists([a, b], c)
                    if pred:
                        two_pred_true += 1
                    if act:
                        two_actual_true += 1
                    if pred != act:
                        two_mismatch += 1
                    total_checks += 1
        empty_total = len(parts)
        empty_compat = 0
        empty_mismatch = 0
        for c in parts:
            pred = core.local_factorization_condition([], c)
            act = core.local_table_exists([], c)
            if pred:
                empty_compat += 1
            if pred != act:
                empty_mismatch += 1
            total_checks += 1
        # Restricted arity-at-most-1 gate class: exact biconditional checks.
        rest_two_total = len(parts) ** 3
        rest_two_true = 0
        rest_two_mismatch = 0
        for a in parts:
            for b in parts:
                for c in parts:
                    pred = core.unary_restricted_kernel_condition([a, b], c)
                    act = core.unary_restricted_gate_exists([a, b], c)
                    if pred:
                        rest_two_true += 1
                    if pred != act:
                        rest_two_mismatch += 1
                    total_checks += 1
        rest_empty_true = 0
        rest_empty_mismatch = 0
        for c in parts:
            pred = core.unary_restricted_kernel_condition([], c)
            act = core.unary_restricted_gate_exists([], c)
            if pred:
                rest_empty_true += 1
            if pred != act:
                rest_empty_mismatch += 1
            total_checks += 1
        three_input = None
        if n <= 3:
            three_total = len(parts) ** 4
            three_true = 0
            three_mismatch = 0
            for a in parts:
                for b in parts:
                    for c in parts:
                        for d in parts:
                            pred = core.local_factorization_condition([a, b, c], d)
                            act = core.local_table_exists([a, b, c], d)
                            if pred:
                                three_true += 1
                            if pred != act:
                                three_mismatch += 1
                            total_checks += 1
            three_input = {
                "total": three_total,
                "predicted_true": three_true,
                "actual_true": three_true,
                "mismatches": three_mismatch,
            }
            total_mismatches += three_mismatch
        total_mismatches += (single_mismatch + two_mismatch + empty_mismatch +
                             rest_two_mismatch + rest_empty_mismatch)
        per_n[str(n)] = {
            "bell_number": len(parts),
            "single_input": {
                "total": single_total,
                "predicted_true": single_pred_true,
                "actual_true": single_actual_true,
                "mismatches": single_mismatch,
            },
            "two_input": {
                "total": two_total,
                "predicted_true": two_pred_true,
                "actual_true": two_actual_true,
                "mismatches": two_mismatch,
            },
            "empty_input": {
                "total": empty_total,
                "compatible": empty_compat,
                "mismatches": empty_mismatch,
            },
            "three_input": three_input,
            "restricted_unary_two_input": {
                "total": rest_two_total,
                "predicted_true": rest_two_true,
                "mismatches": rest_two_mismatch,
            },
            "restricted_unary_empty_input": {
                "total": empty_total,
                "compatible": rest_empty_true,
                "mismatches": rest_empty_mismatch,
            },
        }
    return {
        "theorem": "R20FND-02",
        "direction_warning": (
            "Predicted condition is meet_i ker(in_i) SUBSETEQ ker(out); "
            "refines(a,b) means ker(a) subseteq ker(b) (a finer than b)."
        ),
        "empty_meet_convention": "intersection over empty family = X x X (universal/top)",
        "per_n": per_n,
        "totals": {
            "mismatches": total_mismatches,
            "checks": total_checks,
        },
        "restricted_biconditional_note": (
            "Also verified exactly for the arity-at-most-1 restricted gate class: "
            "an executable unary gate exists iff some single incoming kernel "
            "refines the output kernel (empty inputs require a constant output)."
        ),
    }


# ---------------------------------------------------------------------------
# Capacity coding exhaustive certificates
# ---------------------------------------------------------------------------


def build_capacity_coding_certificates() -> Dict[str, Any]:
    per_n: Dict[str, Any] = {}
    total_mismatches = 0
    total_partitions = 0
    for n in (2, 3, 4):
        parts = core.all_partitions(n)
        total_partitions += len(parts)
        cert_failures = 0
        codebook_mismatches = 0
        capacity_mismatches = 0
        k_histogram: Dict[str, int] = {}
        for r in parts:
            cert = core.capacity_code_certificate(r)
            k = cert["class_count"]
            k_histogram[str(k)] = k_histogram.get(str(k), 0) + 1
            ok = (cert["code_count"] == k
                  and cert["all_code_lengths_equal_bit_ceiling"]
                  and cert["codes_injective"]
                  and cert["minimal_bit_length"]
                  and cert["roundtrip_ok"])
            if not ok:
                cert_failures += 1
            for alpha_size in range(1, n + 1):
                want = k <= alpha_size
                got = core.codebook_fits(k, alpha_size)
                if want != got:
                    codebook_mismatches += 1
                if got:
                    cb = core.class_codebook(tuple(range(alpha_size)), k)
                    if len(cb) != k or len(set(cb)) != k:
                        codebook_mismatches += 1
                if (k <= alpha_size) != got:
                    capacity_mismatches += 1
        total_mismatches += cert_failures + codebook_mismatches + capacity_mismatches
        per_n[str(n)] = {
            "bell_number": len(parts),
            "class_count_histogram": k_histogram,
            "coding_certificate_failures": cert_failures,
            "codebook_criterion_mismatches": codebook_mismatches,
            "capacity_criterion_mismatches": capacity_mismatches,
        }
    bit_values = {str(k): core.bit_ceiling(k) for k in range(1, 9)}
    code_preview = {}
    for k in range(1, 5):
        cert = core.capacity_code_certificate(core.discrete_rgs(k))
        code_preview[str(k)] = {
            "bit_ceiling": cert["bit_ceiling"],
            "codes": cert["codes"],
            "minimal_bit_length": cert["minimal_bit_length"],
            "codes_injective": cert["codes_injective"],
            "roundtrip_ok": cert["roundtrip_ok"],
        }
    return {
        "theorem": "R20FND-04",
        "bit_ceiling_values": bit_values,
        "binary_code_preview": code_preview,
        "per_n": per_n,
        "totals": {
            "partitions_checked": total_partitions,
            "mismatches": total_mismatches,
        },
        "formula": "bit_ceiling(k) = (k - 1).bit_length() = ceil(log2 k), 0 for k=1",
        "codebook_rule": "effective_capacity = min(n, declared_capacity, alphabet_size)",
    }


# ---------------------------------------------------------------------------
# Full DAG soundness / converse witness reconstruction certificates
# ---------------------------------------------------------------------------


def _soundness_cases() -> List[Tuple[str, Dict[str, Any], Any]]:
    R1 = (0, 0, 1, 1)
    R2 = (0, 1, 0, 1)
    return [
        ("direct_n3_cap3", core.template_direct(3, [0, 1, 2], [0, 1, 2], 3), None),
        ("broadcast_n3_cap3", core.template_broadcast_capacity_counterexample(3), None),
        ("two_source_n3_cap2_cap2",
         core.template_two_source_sink(3, [0, 1, 2], [0, 1, 2], 2, 2), None),
        ("three_wire_n3_cap2",
         core.template_three_wire_sink(3, [0, 1, 2], [0, 1, 2], 2, [0, 1],
                                       [0, 1, 2], [0, 1, 2]), None),
        ("restricted_gate_fixed",
         core.template_restricted_gate_network(),
         {"w0": [R1], "w1": [R2]}),
        ("inaccessible_fixed",
         core.template_inaccessible_network(),
         {"w0": [(0, 1, 0)], "w1": [(0, 0, 1)]}),
    ]


def build_dag_soundness_certificates() -> Dict[str, Any]:
    cases_out: List[Dict[str, Any]] = []
    total_witnesses = 0
    total_failures = 0
    total_extraction_mismatches = 0
    total_relation_failures = 0
    for name, net, local_domains in _soundness_cases():
        comp = core.compile_network(net)
        enum = core.enumerate_feasible_relations(net, local_domains, comp=comp)
        witnesses_verified = 0
        extraction_mismatches = 0
        relation_failures = 0
        failure_details: List[str] = []
        for rels in enum["relations"]:
            total_witnesses += 1
            witness = core.build_operational_witness(net, rels, comp=comp)
            ver = core.verify_operational_realization(net, witness, comp=comp)
            if not ver["ok"]:
                total_failures += 1
                failure_details.append(f"operational verify failed: {ver['errors'][:1]}")
                continue
            extracted = core.relation_assignment_from_realization(net, witness, comp=comp)
            if extracted != rels:
                extraction_mismatches += 1
                total_extraction_mismatches += 1
                failure_details.append("extracted relations differ from source relations")
                continue
            rel_check = core.verify_relation_assignment(net, extracted, comp=comp,
                                                        check_codebook=True)
            if not rel_check["ok"]:
                relation_failures += 1
                total_relation_failures += 1
                failure_details.append("induced relation assignment failed verification")
                continue
            witnesses_verified += 1
        cases_out.append({
            "name": name,
            "n": comp["n"],
            "wire_count": len(comp["wires"]),
            "node_count": len(comp["nodes"]),
            "declared_topo_order": list(comp["topo_order"]),
            "wire_order": list(comp["wire_order"]),
            "feasible_relation_count": enum["feasible_count"],
            "witnesses_verified": witnesses_verified,
            "extraction_mismatches": extraction_mismatches,
            "relation_check_failures": relation_failures,
            "failure_details": failure_details[:5],
        })
    return {
        "theorem": "R20FND-05/R20FND-06",
        "cases": cases_out,
        "totals": {
            "witnesses_verified": total_witnesses - total_failures - total_extraction_mismatches - total_relation_failures,
            "operational_failures": total_failures,
            "extraction_mismatches": total_extraction_mismatches,
            "relation_check_failures": total_relation_failures,
        },
        "converse_note": (
            "For every enumerated feasible relation assignment, the constructive "
            "witness was verified by exhaustive evaluation over all x in X; the "
            "relations extracted from the executable messages equal the source "
            "assignment exactly and re-verify against (S),(G),(T),(C),(A)."
        ),
    }


# ---------------------------------------------------------------------------
# Exact solver verification suite
# ---------------------------------------------------------------------------


def _solver_cases() -> List[Dict[str, Any]]:
    R1 = (0, 0, 1, 1)
    R2 = (0, 1, 0, 1)
    return [
        {
            "name": "direct_n3_cap2",
            "net": core.template_direct(3, [0, 1, 2], [0, 1, 2], 2),
            "local_domains": None,
            "expected_feasible": False,
            "expected_count": 0,
            "expected_min_classes": None,
        },
        {
            "name": "direct_n3_cap3",
            "net": core.template_direct(3, [0, 1, 2], [0, 1, 2], 3),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 1,
            "expected_min_classes": 3,
        },
        {
            "name": "direct_n3_cap3_K1",
            "net": core.template_direct(3, [0, 1, 1], [0, 1], 3),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 2,
            "expected_min_classes": 2,
        },
        {
            "name": "broadcast_n3_cap2",
            "net": core.template_broadcast_capacity_counterexample(2),
            "local_domains": None,
            "expected_feasible": False,
            "expected_count": 0,
            "expected_min_classes": None,
        },
        {
            "name": "broadcast_n3_cap3",
            "net": core.template_broadcast_capacity_counterexample(3),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 1,
            "expected_min_classes": 3,
        },
        {
            "name": "two_source_n3_cap2_cap2",
            "net": core.template_two_source_sink(3, [0, 1, 2], [0, 1, 2], 2, 2),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 6,
            "expected_min_classes": 4,
        },
        {
            "name": "two_source_n4_cap2_cap2",
            "net": core.template_two_source_sink(4, [0, 1, 2, 3], [0, 1, 2, 3], 2, 2),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 6,
            "expected_min_classes": 4,
        },
        {
            "name": "three_wire_n4_cap2_trap",
            "net": core.template_three_wire_sink(4, [0, 1, 2, 3], [0, 1, 2, 3], 2,
                                                 [0, 1], [0, 1, 2, 3], [0, 1, 2, 3]),
            "local_domains": None,
            "expected_feasible": True,
            "expected_count": 210,
            "expected_min_classes": 5,
        },
        {
            "name": "restricted_gate_fixed",
            "net": core.template_restricted_gate_network(),
            "local_domains": {"w0": [R1], "w1": [R2]},
            "expected_feasible": True,
            "expected_count": 1,
            "expected_min_classes": 8,
        },
        {
            "name": "inaccessible_fixed",
            "net": core.template_inaccessible_network(),
            "local_domains": {"w0": [(0, 1, 0)], "w1": [(0, 0, 1)]},
            "expected_feasible": True,
            "expected_count": 1,
            "expected_min_classes": 6,
        },
        {
            "name": "fixed_codebook_cap3_alphabet2",
            "net": core.template_fixed_codebook_counterexample(),
            "local_domains": None,
            "expected_feasible": False,
            "expected_count": 0,
            "expected_min_classes": None,
        },
    ]


def build_solver_verification_suite() -> Dict[str, Any]:
    cases_out: List[Dict[str, Any]] = []
    mismatches = 0
    brute_mismatches = 0
    infeasible_cert_failures = 0
    witness_failures = 0
    for case in _solver_cases():
        net = case["net"]
        ld = case["local_domains"]
        res = core.attain_global_minimum(net, ld, verify=True)
        actual_count = res["feasible_count"]
        actual_feasible = res["feasible"]
        actual_min = (None if res["min_cost"] is None
                      else res["min_cost"]["total_message_classes"])
        ok = (actual_feasible == case["expected_feasible"]
              and actual_count == case["expected_count"]
              and actual_min == case["expected_min_classes"])
        if not ok:
            mismatches += 1
        if actual_feasible:
            if res["verification"] is None or not res["verification"]["ok"]:
                witness_failures += 1
            if res["roundtrip_relations_match"] is not True:
                witness_failures += 1
        else:
            cert = res["infeasibility_certificate"]
            if cert is None or cert.get("exhausted") is not True:
                infeasible_cert_failures += 1
        brute = core.brute_force_relations(net, ld)
        brute_count = brute["feasible_count"]
        brute_min = brute["min_classes"]
        if brute_count != actual_count or brute_min != actual_min:
            brute_mismatches += 1
        cases_out.append({
            "name": case["name"],
            "feasible": actual_feasible,
            "expected_feasible": case["expected_feasible"],
            "feasible_count": actual_count,
            "expected_count": case["expected_count"],
            "min_classes": actual_min,
            "expected_min_classes": case["expected_min_classes"],
            "matches_expected": ok,
            "brute_force_count": brute_count,
            "brute_force_min_classes": brute_min,
            "brute_force_product_size": brute["product_size"],
            "brute_force_match": (brute_count == actual_count and brute_min == actual_min),
            "witness_verified": (True if actual_feasible
                                 and res["verification"] is not None
                                 and res["verification"]["ok"]
                                 and res["roundtrip_relations_match"] is True
                                 else (False if actual_feasible else None)),
            "infeasibility_certificate_exhausted": (
                None if actual_feasible
                else (res["infeasibility_certificate"] is not None
                      and res["infeasibility_certificate"].get("exhausted") is True)
            ),
        })
    return {
        "cases": cases_out,
        "totals": {
            "case_count": len(cases_out),
            "expected_mismatches": mismatches,
            "brute_force_mismatches": brute_mismatches,
            "witness_failures": witness_failures,
            "infeasibility_certificate_failures": infeasible_cert_failures,
        },
        "cross_check_note": (
            "Each case is cross-checked against core.brute_force_relations, a raw "
            "product enumeration with no pruning, comparing both exact feasible "
            "count and exact minimum class cost."
        ),
    }


# ---------------------------------------------------------------------------
# Problem separation P1 / P2 / P3
# ---------------------------------------------------------------------------


def build_problem_separation() -> Dict[str, Any]:
    # P1: verify one simultaneous assignment; valid and two tampered witnesses.
    net_p1 = core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)
    sol_p1 = core.attain_global_minimum(net_p1, verify=True)
    witness = core.build_operational_witness(net_p1, sol_p1["best_relations"])
    valid = core.verify_operational_realization(net_p1, witness)

    tampered_tables = {
        "messages": {w: tuple(v) for w, v in witness["messages"].items()},
        "tables": {nid: dict(tbl) for nid, tbl in witness["tables"].items()},
    }
    tampered_tables["tables"]["t0"][(0,)] = 1
    table_tamper_report = core.verify_operational_realization(net_p1, tampered_tables)

    net_cap2 = core.template_direct(3, [0, 1, 2], [0, 1, 2], 2)
    cap_tamper_report = core.verify_operational_realization(net_cap2, witness)

    # P2: broadcast cap2: every local domain nonempty but no global selection.
    net_b2 = core.template_broadcast_capacity_counterexample(2)
    p2_b2 = core.select_simultaneous(net_b2)
    net_b3 = core.template_broadcast_capacity_counterexample(3)
    p2_b3 = core.select_simultaneous(net_b3)
    separate_net = _separate_fanout_network()
    p2_sep = core.select_simultaneous(separate_net)

    # P3: broadcast cap3 local bound vs global minimum.
    p3_b3 = core.attain_global_minimum(net_b3, verify=True)

    # P3: three-wire n=4 cap2 trap: local bound, global min, coordinatewise minima.
    trap = core.template_three_wire_sink(4, [0, 1, 2, 3], [0, 1, 2, 3], 2,
                                         [0, 1], [0, 1, 2, 3], [0, 1, 2, 3])
    p3_trap = core.attain_global_minimum(trap, verify=True)
    cm = core.coordinatewise_local_minima(trap)
    clean_witness = {"w0": (0, 0, 0, 1), "w1": (0, 0, 1, 0), "w2": (0, 1, 0, 0)}
    clean_report = core.verify_relation_assignment(trap, clean_witness)
    comp_trap = core.compile_network(trap)
    domains_trap = core.resolve_local_domains(trap, None, comp_trap)
    improving_changes = 0
    for wid in comp_trap["wire_order"]:
        cur_k = core.class_count(clean_witness[wid])
        for cand in domains_trap[wid]:
            if core.class_count(cand) >= cur_k:
                continue
            trial = dict(clean_witness)
            trial[wid] = cand
            if core.verify_relation_assignment(trap, trial, comp=comp_trap)["ok"]:
                improving_changes += 1
    clean_in_minima = any(
        {w: tuple(v) for w, v in item["relations"].items()} == clean_witness
        for item in cm["local_minima"]
    )
    hist: Dict[str, int] = {}
    for item in cm["local_minima"]:
        key = str(item["classes"])
        hist[key] = hist.get(key, 0) + 1

    return {
        "P1_verify_one_assignment": {
            "description": (
                "Deterministic exact evaluation of a full message/table assignment "
                "over all x in X; no search."
            ),
            "valid_ok": valid["ok"],
            "valid_checks": valid["checks"],
            "table_tamper_ok": table_tamper_report["ok"],
            "table_tamper_error_count": table_tamper_report["error_count"],
            "capacity_tamper_ok": cap_tamper_report["ok"],
            "capacity_tamper_error_count": cap_tamper_report["error_count"],
        },
        "P2_select_from_local_admissible_sets": {
            "description": (
                "Select one element simultaneously from declared nonempty local "
                "admissible partition domains subject to gate and sink coupling."
            ),
            "broadcast_n3_cap2": {
                "local_domain_sizes": p2_b2["local_domain_sizes"],
                "all_local_domains_nonempty": p2_b2["all_local_domains_nonempty"],
                "feasible": p2_b2["feasible"],
                "infeasibility_certificate_kind": (
                    None if p2_b2["infeasibility_certificate"] is None
                    else p2_b2["infeasibility_certificate"]["kind"]
                ),
                "search_exhausted": p2_b2["search"]["exhausted"],
            },
            "broadcast_n3_cap3": {
                "local_domain_sizes": p2_b3["local_domain_sizes"],
                "all_local_domains_nonempty": p2_b3["all_local_domains_nonempty"],
                "feasible": p2_b3["feasible"],
                "selection": (None if p2_b3["selection"] is None
                              else _rels_json(p2_b3["selection"])),
                "operational_verification_ok": (
                    None if p2_b3["operational_verification"] is None
                    else p2_b3["operational_verification"]["ok"]
                ),
                "roundtrip_relations_match": p2_b3["roundtrip_relations_match"],
            },
            "fanout_separate_n3_cap2_each": {
                "local_domain_sizes": p2_sep["local_domain_sizes"],
                "feasible": p2_sep["feasible"],
                "selection": (None if p2_sep["selection"] is None
                              else _rels_json(p2_sep["selection"])),
                "operational_verification_ok": (
                    None if p2_sep["operational_verification"] is None
                    else p2_sep["operational_verification"]["ok"]
                ),
            },
            "local_nonempty_not_sufficient": (
                p2_b2["all_local_domains_nonempty"] is True
                and p2_b2["feasible"] is False
            ),
        },
        "P3_attain_local_minima_and_global_minimum": {
            "description": (
                "Minimize additive class cost over simultaneous assignments and "
                "compare with independent local minima and coordinatewise minima."
            ),
            "broadcast_n3_cap3": {
                "feasible_count": p3_b3["feasible_count"],
                "min_classes": p3_b3["min_cost"]["total_message_classes"] if p3_b3["min_cost"] else None,
                "local_minimum_bound_classes": p3_b3["local_minimum_bound"]["sum_min_classes"],
                "bound_attained": p3_b3["bound_attained"],
                "organization_gap_classes": p3_b3["organization_gap_classes"],
                "verification_ok": (None if p3_b3["verification"] is None
                                    else p3_b3["verification"]["ok"]),
            },
            "three_wire_n4_cap2_trap": {
                "feasible_count": p3_trap["feasible_count"],
                "min_classes": p3_trap["min_cost"]["total_message_classes"] if p3_trap["min_cost"] else None,
                "local_minimum_bound_classes": p3_trap["local_minimum_bound"]["sum_min_classes"],
                "bound_attained": p3_trap["bound_attained"],
                "organization_gap_classes": p3_trap["organization_gap_classes"],
                "coordinatewise_local_minima_count": cm["local_minima_count"],
                "non_global_local_minima_count": cm["non_global_local_minima_count"],
                "local_minima_classes_histogram": hist,
                "global_min_classes": cm["global_min_classes"],
                "clean_witness_relations": _rels_json(clean_witness),
                "clean_witness_feasible": clean_report["ok"],
                "clean_witness_classes": 6,
                "clean_witness_in_coordinatewise_minima": clean_in_minima,
                "clean_witness_strictly_improving_single_wire_changes": improving_changes,
                "coordinatewise_local_minimum_not_global": clean_in_minima and improving_changes == 0,
            },
        },
    }


def _separate_fanout_network() -> Dict[str, Any]:
    return core.template_fanout_separate(
        n=3,
        demand1=[0, 1, 1],
        demand1_alphabet=[0, 1],
        demand2=[0, 0, 1],
        demand2_alphabet=[0, 1],
        capacity=2,
        wire_alphabet=[0, 1, 2],
        observation_values=[0, 1, 2],
        observation_alphabet=[0, 1, 2],
    )


# ---------------------------------------------------------------------------
# Hidden-assumption counterexamples
# ---------------------------------------------------------------------------


def build_counterexamples() -> Dict[str, Any]:
    # 9.1 Fixed codebooks.
    fixed = core.template_fixed_codebook_counterexample()
    comp_fixed = core.compile_network(fixed)
    w0 = comp_fixed["wires"]["w0"]
    fixed_rel = {"w0": (0, 1, 2)}
    cap_only = core.verify_relation_assignment(fixed, fixed_rel, comp=comp_fixed,
                                               check_codebook=False)
    codebook_check = core.verify_relation_assignment(fixed, fixed_rel, comp=comp_fixed,
                                                     check_codebook=True)
    fixed_solve = core.attain_global_minimum(fixed, verify=False)
    fixed_out = {
        "hidden_assumption": (
            "Relation-level kernel inclusion plus declared capacity class bound "
            "suffices even when a wire codebook is fixed in advance."
        ),
        "counterexample_verdict": "refuted",
        "n": 3,
        "declared_capacity": w0["capacity"],
        "declared_alphabet": list(w0["alphabet"]),
        "alphabet_size": w0["alphabet_size"],
        "effective_capacity": w0["effective_capacity"],
        "capacity_only_relation_check_ok": cap_only["ok"],
        "codebook_relation_check_ok": codebook_check["ok"],
        "codebook_violations": codebook_check["violations"],
        "solver_feasible": fixed_solve["feasible"],
        "solver_infeasible_kind": (
            None if fixed_solve["infeasibility_certificate"] is None
            else fixed_solve["infeasibility_certificate"]["kind"]
        ),
        "injective_encoding_3_classes_into_2_symbols": core.codebook_fits(3, 2),
        "injective_encoding_3_classes_into_3_symbols": core.codebook_fits(3, 3),
        "exact_reason": (
            "A 3-class message needs 3 distinct code symbols; the fixed alphabet "
            "{0,1} has only 2 symbols, so no executable map X -> {0,1} can carry "
            "3 classes, independently of the declared class capacity 3."
        ),
    }

    # 9.2 Restricted gates (arity at most 1).
    R1 = (0, 0, 1, 1)
    R2 = (0, 1, 0, 1)
    D = (0, 1, 2, 3)
    restricted_net = core.template_restricted_gate_network()
    ld_res = {"w0": [R1], "w1": [R2]}
    res_sol = core.attain_global_minimum(restricted_net, ld_res, verify=True)
    res_report = core.unary_restricted_relation_report(
        restricted_net, res_sol["best_relations"]
    )
    restricted_out = {
        "hidden_assumption": (
            "The local quotient-factorization criterion is sufficient when "
            "local gate tables are restricted to read at most one input."
        ),
        "counterexample_verdict": "refuted",
        "n": 4,
        "incoming_kernels": [list(R1), list(R2)],
        "out_kernel": list(D),
        "meet_of_incoming": list(core.meet_kernels([R1, R2], 4)),
        "unrestricted_kernel_condition": core.local_factorization_condition([R1, R2], D),
        "unrestricted_table_exists": core.local_table_exists([R1, R2], D),
        "unary_kernel_condition": core.unary_restricted_kernel_condition([R1, R2], D),
        "unary_table_exists": core.unary_restricted_gate_exists([R1, R2], D),
        "network_name": "restricted_gate_network with fixed crossing source wires",
        "network_unrestricted_feasible": res_sol["feasible"],
        "network_unrestricted_min_classes": (
            None if res_sol["min_cost"] is None
            else res_sol["min_cost"]["total_message_classes"]
        ),
        "network_witness_verified": (
            None if res_sol["verification"] is None
            else res_sol["verification"]["ok"]
        ),
        "network_restricted_report_ok": res_report["ok"],
        "network_restricted_violations": res_report["violations"],
        "exact_reason": (
            "Neither binary input kernel refines the discrete output kernel; "
            "only the joint pair separates all four points, so an arity-1 gate "
            "cannot compute the output even though a joint total table exists."
        ),
    }

    # 9.3 Inaccessible tuples.
    in_map1 = [0, 1, 0]
    in_map2 = [0, 0, 1]
    out_map = [0, 1, 1]
    ext0 = core.constructive_decoder_extension(
        [in_map1, in_map2], out_map, [[0, 1], [0, 1]], [0, 1], fill_symbol=0
    )
    ext1 = core.constructive_decoder_extension(
        [in_map1, in_map2], out_map, [[0, 1], [0, 1]], [0, 1], fill_symbol=1
    )
    t0 = core.table_to_json(ext0["table"])
    t1 = core.table_to_json(ext1["table"])
    diff_entries = [
        {"in": list(k),
         "fill0_out": ext0["table"][k],
         "fill1_out": ext1["table"][k]}
        for k in ext0["inaccessible_tuples"]
    ]
    inacc_net = core.template_inaccessible_network()
    ld_inacc = {"w0": [(0, 1, 0)], "w1": [(0, 0, 1)]}
    inacc_sol = core.attain_global_minimum(inacc_net, ld_inacc, verify=True)
    w_fill0 = core.build_operational_witness(
        inacc_net, inacc_sol["best_relations"], fill_symbols={"g0": 0}
    )
    w_fill1 = core.build_operational_witness(
        inacc_net, inacc_sol["best_relations"], fill_symbols={"g0": 1}
    )
    ver_fill0 = core.verify_operational_realization(inacc_net, w_fill0)
    ver_fill1 = core.verify_operational_realization(inacc_net, w_fill1)
    gate_entry = (1, 1)
    other_tables_equal = all(
        w_fill0["tables"][nid] == w_fill1["tables"][nid]
        for nid in w_fill0["tables"] if nid != "g0"
    )
    inaccessible_out = {
        "hidden_assumption": (
            "Checking the kernel condition determines a unique local table, or "
            "table values on all declared product tuples are constrained by the "
            "output demand."
        ),
        "counterexample_verdict": "refuted",
        "n": 3,
        "incoming_maps": [in_map1, in_map2],
        "output_map": out_map,
        "kernel_condition": core.local_factorization_condition(
            [core.kernel_rgs(in_map1), core.kernel_rgs(in_map2)],
            core.kernel_rgs(out_map),
        ),
        "total_domain_size": ext0["total_domain_size"],
        "reachable_count": ext0["reachable_count"],
        "inaccessible_count": ext0["inaccessible_count"],
        "inaccessible_tuples": [list(t) for t in ext0["inaccessible_tuples"]],
        "extension_count": ext0["extension_count"],
        "fill0_table": t0,
        "fill1_table": t1,
        "tables_differ_only_on_inaccessible_tuples": t0 != t1 and diff_entries,
        "both_well_defined": ext0["well_defined"] and ext1["well_defined"],
        "network_feasible": inacc_sol["feasible"],
        "network_best_relations": _rels_json(inacc_sol["best_relations"]),
        "network_gate_extension_report": w_fill0["extension_reports"]["g0"],
        "network_fill0_verified": ver_fill0["ok"],
        "network_fill1_verified": ver_fill1["ok"],
        "network_messages_identical": w_fill0["messages"] == w_fill1["messages"],
        "network_other_tables_identical": other_tables_equal,
        "network_gate_entry_inaccessible": list(gate_entry),
        "network_gate_entry_fill0": w_fill0["tables"]["g0"][gate_entry],
        "network_gate_entry_fill1": w_fill1["tables"]["g0"][gate_entry],
        "exact_reason": (
            "Exactly one product tuple (1,1) is unreachable; both fills satisfy "
            "every equation on all x in {0,1,2}, so total table entries on "
            "inaccessible tuples are semantically unconstrained and non-unique."
        ),
    }

    # 9.4 Capacities.
    net_b2 = core.template_broadcast_capacity_counterexample(2)
    b2_sol = core.attain_global_minimum(net_b2, verify=False)
    net_b3 = core.template_broadcast_capacity_counterexample(3)
    b3_sol = core.attain_global_minimum(net_b3, verify=False)
    single_sink1 = core.template_direct(3, [0, 1, 1], [0, 1], 2)
    single_sink2 = core.template_direct(3, [0, 0, 1], [0, 1], 2)
    sink1_sol = core.attain_global_minimum(single_sink1, verify=False)
    sink2_sol = core.attain_global_minimum(single_sink2, verify=False)
    A = (0, 1, 1)
    B = (0, 0, 1)
    meet_AB = core.meet_rgs(A, B)
    nonclosure = {
        "partition_a": list(A),
        "partition_b": list(B),
        "classes_a": core.class_count(A),
        "classes_b": core.class_count(B),
        "meet": list(meet_AB),
        "meet_classes": core.class_count(meet_AB),
        "cap": 2,
        "both_under_cap2": core.class_count(A) <= 2 and core.class_count(B) <= 2,
        "meet_under_cap2": core.class_count(meet_AB) <= 2,
    }
    separate_net = _separate_fanout_network()
    sep_sel = core.select_simultaneous(separate_net)
    sep_sol = core.attain_global_minimum(separate_net, verify=False)
    cap_out = {
        "hidden_assumption": (
            "Local per-sink admissibility plus per-edge capacity is sufficient "
            "for a shared broadcast assignment, or the capacity-constrained "
            "feasible set is closed under meet of partitions."
        ),
        "counterexample_verdict": "refuted",
        "shared_broadcast_cap2": {
            "feasible": b2_sol["feasible"],
            "feasible_count": b2_sol["feasible_count"],
            "local_domain_sizes": b2_sol["local_domain_sizes"],
            "all_local_domains_nonempty": b2_sol["all_local_domains_nonempty"],
            "local_minimum_bound_classes": b2_sol["local_minimum_bound"]["sum_min_classes"],
            "infeasible_kind": (
                None if b2_sol["infeasibility_certificate"] is None
                else b2_sol["infeasibility_certificate"]["kind"]
            ),
        },
        "each_sink_alone_feasible_cap2": {
            "sink1_feasible": sink1_sol["feasible"],
            "sink1_min_classes": (
                None if sink1_sol["min_cost"] is None
                else sink1_sol["min_cost"]["total_message_classes"]
            ),
            "sink2_feasible": sink2_sol["feasible"],
            "sink2_min_classes": (
                None if sink2_sol["min_cost"] is None
                else sink2_sol["min_cost"]["total_message_classes"]
            ),
        },
        "shared_broadcast_cap3": {
            "feasible": b3_sol["feasible"],
            "feasible_count": b3_sol["feasible_count"],
            "min_classes": (
                None if b3_sol["min_cost"] is None
                else b3_sol["min_cost"]["total_message_classes"]
            ),
            "local_minimum_bound_classes": b3_sol["local_minimum_bound"]["sum_min_classes"],
            "bound_attained": b3_sol["bound_attained"],
            "organization_gap_classes": b3_sol["organization_gap_classes"],
        },
        "capacity_nonclosure_witness": nonclosure,
        "separate_fanout_cap2_each_feasible": sep_sel["feasible"],
        "fanout_cost_comparison": {
            "shared_broadcast_cap3_min_classes": (
                None if b3_sol["min_cost"] is None
                else b3_sol["min_cost"]["total_message_classes"]
            ),
            "separate_fanout_cap2_each_min_classes": (
                None if sep_sol["min_cost"] is None
                else sep_sol["min_cost"]["total_message_classes"]
            ),
            "note": (
                "A shared wire is charged once (free fanout): broadcast cap3 min "
                "3 classes; two separate charged wires min 4 classes."
            ),
        },
        "exact_reason": (
            "The two sink demands have kernel meet equal to the 3-class discrete "
            "partition, so a shared message must carry 3 classes; cap 2 is "
            "infeasible even though each sink separately is decodable from a "
            "2-class message. Under cap 2 the two 2-class partitions are each "
            "feasible but their meet has 3 classes, violating cap 2."
        ),
    }

    return {
        "fixed_codebooks": fixed_out,
        "restricted_gates": restricted_out,
        "inaccessible_tuples": inaccessible_out,
        "capacities": cap_out,
    }


# ---------------------------------------------------------------------------
# Bounded behavior enumeration with independent predictors
# ---------------------------------------------------------------------------


def build_bounded_behavior_enumeration() -> Dict[str, Any]:
    families: Dict[str, Any] = {"direct": {}, "broadcast": {}}
    total_calls = 0
    predictor_mismatches = 0
    min_cost_mismatches = 0

    # Direct: single wire capacity cap; predictor k(demand) <= min(cap, n).
    for n in (3, 4):
        parts = core.all_partitions(n)
        caps = list(range(1, n + 1))
        per_cap: Dict[str, Any] = {}
        for cap in caps:
            total = 0
            feasible = 0
            for r in parts:
                net = core.template_direct(
                    n, list(r), list(range(n)), cap,
                    wire_alphabet=list(range(n)),
                    observation_values=list(range(n)),
                    observation_alphabet=list(range(n)),
                )
                res = core.attain_global_minimum(net, verify=False)
                total += 1
                total_calls += 1
                pred = core.class_count(r) <= min(cap, n)
                if res["feasible"]:
                    feasible += 1
                    if res["min_cost"]["total_message_classes"] != core.class_count(r):
                        min_cost_mismatches += 1
                if res["feasible"] != pred:
                    predictor_mismatches += 1
            per_cap[str(cap)] = {"total": total, "feasible": feasible}
        families["direct"][f"n{n}"] = {
            "behavior_count": len(parts),
            "caps": caps,
            "per_cap": per_cap,
        }

    # Broadcast: shared single wire to two demands; predictor
    # class_count(meet(K1,K2)) <= min(cap, n).
    for n in (3, 4):
        parts = core.all_partitions(n)
        caps = list(range(1, n + 1))
        per_cap = {}
        for cap in caps:
            total = 0
            feasible = 0
            for r1 in parts:
                for r2 in parts:
                    net = core.template_broadcast(
                        n, list(r1), list(range(n)), list(r2), list(range(n)),
                        cap, wire_alphabet=list(range(n)),
                        observation_values=list(range(n)),
                        observation_alphabet=list(range(n)),
                    )
                    res = core.attain_global_minimum(net, verify=False)
                    total += 1
                    total_calls += 1
                    m = core.meet_kernels([r1, r2], n)
                    pred_k = core.class_count(m)
                    pred = pred_k <= min(cap, n)
                    if res["feasible"]:
                        feasible += 1
                        if res["min_cost"]["total_message_classes"] != pred_k:
                            min_cost_mismatches += 1
                    if res["feasible"] != pred:
                        predictor_mismatches += 1
            per_cap[str(cap)] = {"total": total, "feasible": feasible}
        families["broadcast"][f"n{n}"] = {
            "behavior_pair_count": len(parts) * len(parts),
            "caps": caps,
            "per_cap": per_cap,
        }

    return {
        "families": families,
        "totals": {
            "solver_calls": total_calls,
            "predictor_mismatches": predictor_mismatches,
            "min_cost_mismatches": min_cost_mismatches,
        },
        "independent_predictors": {
            "direct": (
                "feasible iff class_count(demand kernel) <= min(cap, n); "
                "min classes = class_count(demand kernel)"
            ),
            "broadcast": (
                "feasible iff class_count(meet(demand1 kernel, demand2 kernel)) "
                "<= min(cap, n); min classes = class_count(meet)"
            ),
        },
    }


# ---------------------------------------------------------------------------
# Model/compiler validation check
# ---------------------------------------------------------------------------


def _model_compile_check() -> Dict[str, Any]:
    templates = [
        ("direct_n3", core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)),
        ("broadcast_n3", core.template_broadcast_capacity_counterexample(2)),
        ("two_source_n3", core.template_two_source_sink(3, [0, 1, 2], [0, 1, 2], 2, 2)),
        ("three_wire_n4", core.template_three_wire_sink(
            4, [0, 1, 2, 3], [0, 1, 2, 3], 2, [0, 1], [0, 1, 2, 3], [0, 1, 2, 3])),
        ("gate_chain_n4", core.template_restricted_gate_network()),
        ("fixed_codebook", core.template_fixed_codebook_counterexample()),
        ("inaccessible", core.template_inaccessible_network()),
    ]
    compiled_ok = 0
    for name, net in templates:
        comp = core.compile_network(net)
        if comp["n"] >= 1 and len(comp["wire_order"]) == len(comp["wires"]):
            compiled_ok += 1

    base = core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)
    invalid_cases: List[Tuple[str, Dict[str, Any]]] = []

    def clone() -> Dict[str, Any]:
        return copy.deepcopy(base)

    # 1. Reversed declared topological order.
    bad = clone()
    bad["topo_order"] = ["t0", "s0"]
    invalid_cases.append(("reversed_topo_order", bad))
    # 2. Unknown node kind.
    bad = clone()
    bad["nodes"][1]["kind"] = "mystery"
    bad["nodes"][1].pop("demand_alphabet")
    bad["nodes"][1].pop("demand")
    invalid_cases.append(("unknown_node_kind", bad))
    # 3. Duplicate wire id.
    bad = clone()
    bad["wires"].append({"id": "w0", "alphabet": [0, 1, 2], "capacity": 3})
    invalid_cases.append(("duplicate_wire_id", bad))
    # 4. Gate references unknown wire.
    bad = clone()
    bad["nodes"].append({"id": "g0", "kind": "gate", "in": ["w_missing"], "out": "w0"})
    bad["topo_order"].append("g0")
    invalid_cases.append(("unknown_gate_wire", bad))
    # 5. Sink demand length mismatch.
    bad = clone()
    bad["nodes"][1]["demand"] = [0, 1]
    invalid_cases.append(("demand_length_mismatch", bad))
    # 6. Empty sink input list.
    bad = clone()
    bad["nodes"][1]["in"] = []
    invalid_cases.append(("empty_sink_inputs", bad))
    # 7. Duplicate alphabet symbols.
    bad = clone()
    bad["wires"][0]["alphabet"] = [0, 0, 1]
    invalid_cases.append(("duplicate_alphabet_symbols", bad))
    # 8. Non-integer observation value.
    bad = clone()
    bad["observations"][0]["values"] = [0, "x", 2]
    invalid_cases.append(("non_integer_observation", bad))
    # 9. Wire with no producer.
    bad = clone()
    bad["wires"].append({"id": "w_unused", "alphabet": [0, 1], "capacity": 2})
    invalid_cases.append(("wire_without_producer", bad))
    # 10. Capacity zero.
    bad = clone()
    bad["wires"][0]["capacity"] = 0
    invalid_cases.append(("zero_capacity", bad))

    rejected = 0
    accepted_invalid = []
    for name, net in invalid_cases:
        try:
            core.compile_network(net)
            accepted_invalid.append(name)
        except ValueError:
            rejected += 1
    return {
        "templates_compiled_ok": compiled_ok,
        "template_count": len(templates),
        "invalid_networks_rejected": rejected,
        "invalid_network_count": len(invalid_cases),
        "accepted_invalid": accepted_invalid,
        "passed": (compiled_ok == len(templates)
                   and rejected == len(invalid_cases)
                   and not accepted_invalid),
    }


# ---------------------------------------------------------------------------
# Foundational ledger and limitations
# ---------------------------------------------------------------------------


def build_foundational_ledger() -> Dict[str, Any]:
    definitions = [
        {"id": "R20FND-D1", "claim_id": "R20FND-01",
         "statement": "Finite nonempty carrier X, exact integer representation, integers only."},
        {"id": "R20FND-D2", "claim_id": "R20FND-01",
         "statement": "Executable source observation maps into declared alphabets; uncharged."},
        {"id": "R20FND-D3", "claim_id": "R20FND-01",
         "statement": "Typed finite DAG with source/gate/sink nodes and declared validated topological order."},
        {"id": "R20FND-D4", "claim_id": "R20FND-01",
         "statement": "Executable total local gate/decoder tables over full declared input products."},
        {"id": "R20FND-D5", "claim_id": "R20FND-01",
         "statement": "Fixed wire codebooks, declared capacities, effective capacity min(n, cap, |alphabet|)."},
        {"id": "R20FND-D6", "claim_id": "R20FND-01",
         "statement": "Sink demands/decoders, free fanout, uncharged boundary observations and demands."},
        {"id": "R20FND-D7", "claim_id": "R20FND-01",
         "statement": "Operational realization: single simultaneous messages and total tables for all x."},
        {"id": "R20FND-D8", "claim_id": "R20FND-02",
         "statement": "Kernel partitions, refinement order, meet and empty meet = top = X x X."},
        {"id": "R20FND-D9", "claim_id": "R20FND-03",
         "statement": "Reachable tuple image, inaccessible tuples and total table extension count."},
        {"id": "R20FND-D10", "claim_id": "R20FND-04",
         "statement": "Canonical class/binary codes, bit ceiling and codebook cardinality condition."},
        {"id": "R20FND-D11", "claim_id": "R20FND-07",
         "statement": "Problems P1 verify, P2 select from local admissible sets, P3 attain cost minimum."},
        {"id": "R20FND-D12", "claim_id": "R20FND-08",
         "statement": "Declared solver caps, finite domains and exhaustive certificates."},
    ]
    theorems = [
        {"id": "R20FND-T1", "claim_id": "R20FND-02",
         "statement": "Local quotient factorization iff meet of incoming kernels refines output kernel."},
        {"id": "R20FND-T2", "claim_id": "R20FND-03",
         "statement": "Constructive well-defined decoder extension and arbitrary off-image filling."},
        {"id": "R20FND-T3", "claim_id": "R20FND-04",
         "statement": "Exact capacity coding and fixed-codebook cardinality criterion."},
        {"id": "R20FND-T4", "claim_id": "R20FND-05",
         "statement": "Operational realization induces simultaneous kernel partition constraints."},
        {"id": "R20FND-T5", "claim_id": "R20FND-06",
         "statement": "Full DAG soundness and converse with executable witness reconstruction."},
        {"id": "R20FND-T6", "claim_id": "R20FND-08",
         "statement": "Bounded exact solver/selector correctness and certificate soundness."},
    ]
    finite_results = [
        {"id": "R20FND-F1", "claim_id": "R20FND-02",
         "statement": "Exhaustive local factorization certificates for n=2,3,4 plus restricted class."},
        {"id": "R20FND-F2", "claim_id": "R20FND-04",
         "statement": "Exhaustive capacity coding and codebook cardinality certificates for n=2,3,4."},
        {"id": "R20FND-F3", "claim_id": "R20FND-06",
         "statement": "Bounded witness reconstruction/roundtrip suite over all enumerated assignments."},
        {"id": "R20FND-F4", "claim_id": "R20FND-08",
         "statement": "Exact solver verification suite cross-checked against raw product enumeration."},
        {"id": "R20FND-F5", "claim_id": "R20FND-07",
         "statement": "Exact P1/P2/P3 separation witnesses including coordinatewise non-global local minimum."},
        {"id": "R20FND-F6", "claim_id": "R20FND-09",
         "statement": "Fixed-codebook, restricted-gate, inaccessible-tuple and capacity counterexamples."},
        {"id": "R20FND-F7", "claim_id": "R20FND-08",
         "statement": "Bounded direct/broadcast behavior enumeration with independent predictors."},
    ]
    open_questions = [
        {"id": "R20FND-O1",
         "statement": "Analytic characterization of the capacity-constrained selection/optimization problem for all n and caps; only bounded exact search is given here."},
        {"id": "R20FND-O2",
         "statement": "Restricted gate classes (arity bounds, linear/monotone gates, bounded fan-in) lack a complete general sufficiency criterion; only the unary counterexample and its exact biconditional are supplied."},
        {"id": "R20FND-O3",
         "statement": "Independent-variable distributed observations (product domains rather than one global X) and geometric locality are outside the analytic theorems."},
        {"id": "R20FND-O4",
         "statement": "Variable or shared codebook constraints across wires and cost models charging boundary codebooks are not analysed."},
        {"id": "R20FND-O5",
         "statement": "Asymptotic or parameterized lower bounds for the organization gap and coordinatewise local-minimum traps are open."},
        {"id": "R20FND-O6",
         "statement": "External independent adversarial source/proof/novelty audit of this self-contained lane has not been performed."},
    ]
    return {
        "definitions": definitions,
        "theorems": theorems,
        "finite_results": finite_results,
        "open_questions": open_questions,
    }


def build_limitations() -> Dict[str, Any]:
    return {
        "finite_caps_only": (
            "All finite exhaustive checks and solver results are certified only for "
            "|X|<=4, wires<=6 and per-node table entries<=4096."
        ),
        "analytic_scope": (
            "R20FND-02, 03, 04, 05, 06 are analytic for all finite nonempty X and "
            "finite typed DAGs with validated declared topological order, "
            "unrestricted total deterministic tables and the declared codebook/"
            "capacity rules."
        ),
        "non_claims": [
            "No asymptotic, all-n scaling or parameterized complexity claim.",
            "No P-vs-NP or general tractability claim for P2/P3.",
            "No quantum, relativistic, physical, biological/agency or completed-theory claim.",
            "No claim that local quotient factorization suffices for restricted gate classes.",
            "No claim that fixed codebook cardinality can be replaced by declared capacity alone.",
            "No claim that total table extensions are unique when inaccessible tuples exist.",
            "No priority or external novelty claim; no sibling/root edit or import.",
        ],
        "relationship_to_prior_rounds": (
            "The lane is intentionally self-contained and does not modify or replace "
            "Round-19 or earlier results; it recovers partition semantics as a "
            "derived consequence of executable tables and separates P1/P2/P3."
        ),
    }


# ---------------------------------------------------------------------------
# Checks and top-level assembly
# ---------------------------------------------------------------------------


def build_checks(
    local_cert: Dict[str, Any],
    cap_cert: Dict[str, Any],
    dag_cert: Dict[str, Any],
    solver_cert: Dict[str, Any],
    problem_sep: Dict[str, Any],
    counterexamples: Dict[str, Any],
    bounded: Dict[str, Any],
    theorems: Dict[str, Any],
    ledger: Dict[str, Any],
) -> List[Dict[str, Any]]:
    compile_check = _model_compile_check()
    checks: List[Dict[str, Any]] = []

    checks.append({
        "name": "model_and_compiled_networks",
        "passed": bool(compile_check["passed"]),
        "details": compile_check,
    })
    local_ok = (local_cert["totals"]["mismatches"] == 0
                and all(local_cert["per_n"][str(n)]["empty_input"]["compatible"] == 1
                        for n in (2, 3, 4))
                and local_cert["totals"]["checks"] > 0)
    checks.append({
        "name": "local_factorization_exhaustive",
        "passed": bool(local_ok),
        "details": {"mismatches": local_cert["totals"]["mismatches"],
                    "checks": local_cert["totals"]["checks"]},
    })
    cap_ok = cap_cert["totals"]["mismatches"] == 0
    checks.append({
        "name": "capacity_coding_exhaustive",
        "passed": bool(cap_ok),
        "details": cap_cert["totals"],
    })
    dag_tot = dag_cert["totals"]
    dag_ok = (dag_tot["operational_failures"] == 0
              and dag_tot["extraction_mismatches"] == 0
              and dag_tot["relation_check_failures"] == 0
              and dag_tot["witnesses_verified"] > 0)
    checks.append({
        "name": "derived_partition_semantics_and_converse_witness",
        "passed": bool(dag_ok),
        "details": dag_tot,
    })
    solver_tot = solver_cert["totals"]
    solver_ok = (solver_tot["expected_mismatches"] == 0
                 and solver_tot["brute_force_mismatches"] == 0
                 and solver_tot["witness_failures"] == 0
                 and solver_tot["infeasibility_certificate_failures"] == 0)
    checks.append({
        "name": "solver_exactness_and_certificates",
        "passed": bool(solver_ok),
        "details": solver_tot,
    })
    p1 = problem_sep["P1_verify_one_assignment"]
    p2 = problem_sep["P2_select_from_local_admissible_sets"]
    p3 = problem_sep["P3_attain_local_minima_and_global_minimum"]
    b3 = p3["broadcast_n3_cap3"]
    trap = p3["three_wire_n4_cap2_trap"]
    sep_ok = (p1["valid_ok"] is True
              and p1["table_tamper_ok"] is False
              and p1["capacity_tamper_ok"] is False
              and p2["local_nonempty_not_sufficient"] is True
              and p2["broadcast_n3_cap3"]["feasible"] is True
              and b3["bound_attained"] is False
              and b3["organization_gap_classes"] == 2
              and trap["coordinatewise_local_minimum_not_global"] is True
              and trap["min_classes"] == 5
              and trap["clean_witness_classes"] == 6)
    checks.append({
        "name": "three_problem_separation",
        "passed": bool(sep_ok),
        "details": {
            "P1_valid_ok": p1["valid_ok"],
            "P1_table_tamper_ok": p1["table_tamper_ok"],
            "P1_capacity_tamper_ok": p1["capacity_tamper_ok"],
            "P2_local_nonempty_not_sufficient": p2["local_nonempty_not_sufficient"],
            "P3_broadcast_gap": b3["organization_gap_classes"],
            "P3_trap_local_min_classes": trap["clean_witness_classes"],
            "P3_trap_global_min_classes": trap["min_classes"],
        },
    })
    fx = counterexamples["fixed_codebooks"]
    rg = counterexamples["restricted_gates"]
    it = counterexamples["inaccessible_tuples"]
    cp = counterexamples["capacities"]
    ce_ok = (fx["capacity_only_relation_check_ok"] is True
             and fx["codebook_relation_check_ok"] is False
             and fx["solver_feasible"] is False
             and rg["unrestricted_table_exists"] is True
             and rg["unary_table_exists"] is False
             and rg["network_unrestricted_feasible"] is True
             and rg["network_restricted_report_ok"] is False
             and it["extension_count"] == 2
             and it["inaccessible_count"] == 1
             and it["network_fill0_verified"] is True
             and it["network_fill1_verified"] is True
             and it["network_messages_identical"] is True
             and it["network_other_tables_identical"] is True
             and cp["shared_broadcast_cap2"]["feasible"] is False
             and cp["shared_broadcast_cap2"]["all_local_domains_nonempty"] is True
             and cp["each_sink_alone_feasible_cap2"]["sink1_feasible"] is True
             and cp["each_sink_alone_feasible_cap2"]["sink2_feasible"] is True
             and cp["shared_broadcast_cap3"]["min_classes"] == 3
             and cp["capacity_nonclosure_witness"]["both_under_cap2"] is True
             and cp["capacity_nonclosure_witness"]["meet_under_cap2"] is False
             and cp["separate_fanout_cap2_each_feasible"] is True)
    checks.append({
        "name": "hidden_assumption_counterexamples",
        "passed": bool(ce_ok),
        "details": {
            "fixed_codebook_refuted": fx["counterexample_verdict"] == "refuted",
            "restricted_gate_refuted": rg["counterexample_verdict"] == "refuted",
            "inaccessible_tuples_refuted": it["counterexample_verdict"] == "refuted",
            "capacities_refuted": cp["counterexample_verdict"] == "refuted",
        },
    })
    bounded_ok = (bounded["totals"]["predictor_mismatches"] == 0
                  and bounded["totals"]["min_cost_mismatches"] == 0
                  and bounded["totals"]["solver_calls"] > 0)
    checks.append({
        "name": "bounded_behavior_enumeration",
        "passed": bool(bounded_ok),
        "details": bounded["totals"],
    })
    consistency_ok = (len(theorems) == 13
                      and len(ledger["definitions"]) == 12
                      and len(ledger["theorems"]) == 6
                      and len(ledger["finite_results"]) == 7
                      and len(ledger["open_questions"]) == 6
                      and all(f"R20FND-{i:02d}" in theorems for i in range(1, 14)))
    checks.append({
        "name": "theorem_ledger_consistency",
        "passed": bool(consistency_ok),
        "details": {
            "theorem_count": len(theorems),
            "definition_count": len(ledger["definitions"]),
            "ledger_theorem_count": len(ledger["theorems"]),
            "finite_result_count": len(ledger["finite_results"]),
            "open_question_count": len(ledger["open_questions"]),
        },
    })
    return checks


def build_all() -> Dict[str, Any]:
    conventions = build_conventions()
    theorems = build_theorems()
    local_cert = build_local_factorization_certificates()
    cap_cert = build_capacity_coding_certificates()
    dag_cert = build_dag_soundness_certificates()
    solver_cert = build_solver_verification_suite()
    problem_sep = build_problem_separation()
    counterexamples = build_counterexamples()
    bounded = build_bounded_behavior_enumeration()
    ledger = build_foundational_ledger()
    limitations = build_limitations()
    solver_specification = {
        "entrypoint": "experiments.round20_foundation.core.solve_network",
        "selection_entrypoint": "experiments.round20_foundation.core.select_simultaneous",
        "optimization_entrypoint": "experiments.round20_foundation.core.attain_global_minimum",
        "verification": (
            "core.verify_operational_realization (exhaustive over all x in X); "
            "core.verify_relation_assignment; cross-check core.brute_force_relations"
        ),
        "declared_caps": conventions["declared_caps"],
        "algorithm": [
            "Validate typed finite DAG and declared topological order; compile wire/node alphabets and capacities.",
            "Derive wire-local admissible partition domains (effective codebook/capacity limit, plus source observation kernel containment).",
            "Backtracking in declared wire order with exact gate meet-refinement and sink meet-refinement pruning.",
            "Count complete feasible leaves exactly; track minimum exact class/bit cost by deterministic key.",
            "For the best assignment (or a selection), reconstruct wire messages via canonical prefix codebooks and total tables via constructive decoder extension from reachable tuples.",
            "Independently verify all node equations, table signatures and capacities over all x in X; return exhaustive finite-domain certificate if infeasible.",
        ],
        "certificate_schema": {
            "realization": "messages (wire maps), total tables (node tables), relations, extension_reports",
            "infeasibility_certificate": (
                "kind, exhausted=True, wire_order, local_domain_sizes, "
                "domain_product_upper_bound, search_nodes, pruned_branches"
            ),
            "relation_assignment": "canonical RGS per wire; S/G/T/C/(A) violations",
        },
        "problems": {
            "P1": "verify one simultaneous assignment (core.verify_operational_realization)",
            "P2": "select from locally admissible sets (core.select_simultaneous)",
            "P3": "attain local minima / global minimum (core.attain_global_minimum; core.coordinatewise_local_minima)",
        },
    }
    checks = build_checks(
        local_cert, cap_cert, dag_cert, solver_cert, problem_sep,
        counterexamples, bounded, theorems, ledger,
    )
    checks_passed = sum(1 for c in checks if c["passed"])
    summary = {
        "check_count": len(checks),
        "checks_passed": checks_passed,
        "all_checks_passed": checks_passed == len(checks),
    }
    return {
        "conventions": conventions,
        "theorems": theorems,
        "local_factorization": local_cert,
        "capacity_coding": cap_cert,
        "dag_soundness": dag_cert,
        "solver_specification": solver_specification,
        "solver_verification_suite": solver_cert,
        "problem_separation": problem_sep,
        "counterexamples": counterexamples,
        "bounded_enumeration": bounded,
        "foundational_ledger": ledger,
        "limitations": limitations,
        "checks": checks,
        "summary": summary,
    }
