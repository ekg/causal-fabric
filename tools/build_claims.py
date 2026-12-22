#!/usr/bin/env python3
"""Merge lane-local claim ledgers into the integrated claims.tsv."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]
ID_PREFIX = {
    "experiments/contextual_theory/claims.tsv": "R3THEORY-",
    "experiments/contextual_ca/claims.tsv": "R3CA-",
    "experiments/contextual_tensor/claims.tsv": "R3TENSOR-",
    "experiments/contextual_control/claims.tsv": "R3CONTROL-",
    "experiments/contextual_composition/claims.tsv": "R3COMP-",
    "sources/round3_claims.tsv": "R3SOURCE-",
    "experiments/contextual_adversarial/claims.tsv": "R3ADV-",
    "experiments/contextual_bridge/claims.tsv": "R3BRIDGE-",
    "experiments/contextual_use/claims.tsv": "R3USE-",
    "experiments/context4_collapse/claims.tsv": "R4COLLAPSE-",
    "experiments/context4_partial/claims.tsv": "R4PARTIAL-",
    "experiments/context4_ca_partial/claims.tsv": "R4CAPART-",
    "experiments/context4_scan/claims.tsv": "R4SCAN-",
    "experiments/context4_tensor/claims.tsv": "R4TENSOR-",
    "experiments/context4_composition/claims.tsv": "R4COMP-",
    "experiments/context4_adversarial/claims.tsv": "R4ADV-",
    "sources/round4_claims.tsv": "R4SOURCE-",
    "experiments/context4_use/claims.tsv": "R4USE-",
    "proofs/lean/context4_claims.tsv": "R4LEAN-",
    "experiments/round5_amortized_theory/claims.tsv": "R5AMORT-",
    "experiments/round5_shared_program/claims.tsv": "R5PROG-",
    "experiments/round5_boundary_theory/claims.tsv": "R5BOUND-",
    "experiments/round5_boundary_ca/claims.tsv": "R5BCA-",
    "experiments/round5_hierarchy_theory/claims.tsv": "R5HIER-",
    "experiments/round5_hierarchy_bench/claims.tsv": "R5HBENCH-",
    "experiments/round5_adversarial/claims.tsv": "R5ADV-",
    "sources/round5_claims.tsv": "R5SOURCE-",
    "experiments/round5_use/claims.tsv": "R5USE-",
    "proofs/lean/round5_claims.tsv": "R5LEAN-",
    "experiments/r5b_predictors/claims.tsv": "R5BPRED-",
    "experiments/r5b_partition/claims.tsv": "R5BPART-",
    "experiments/r5b_approx/claims.tsv": "R5BAPPROX-",
    "experiments/r5b_unknown_env/claims.tsv": "R5BENV-",
    "experiments/r5b_lower_bounds/claims.tsv": "R5BLB-",
    "experiments/r5b_causal_stochastic/claims.tsv": "R5BCAUSAL-",
    "experiments/r5b_library/claims.tsv": "R5BLIB-",
    "experiments/r5b_grammar_infer/claims.tsv": "R5BGRAM-",
    "experiments/r5b_incompressibility/claims.tsv": "R5BINCOMP-",
    "sources/round5b_claims.tsv": "R5BSOURCE-",
    "experiments/round6_invariant/claims.tsv": "R6INV-",
    "experiments/round6_feedback_bounds/claims.tsv": "R6FB-",
    "experiments/round6_predictors/claims.tsv": "R6PRED-",
    "experiments/round6_partitions/claims.tsv": "R6PART-",
    "experiments/round6_linear_grammar/claims.tsv": "R6LINGRAM-",
    "experiments/round6_query_bounds/claims.tsv": "R6QUERY-",
    "experiments/round6_library_hardness/claims.tsv": "R6LIBH-",
    "experiments/round6_approx_cascade/claims.tsv": "R6APPROX-",
    "experiments/round6_causal_generator/claims.tsv": "R6CAUSAL-",
    "experiments/round6_adversarial/claims.tsv": "R6ADV-",
    "proofs/lean/round7/round7_claims.tsv": "R7LEAN-",
    "experiments/round7_clockfree_theory/claims.tsv": "R7CLOCK-",
    "experiments/round7_clockfree_models/claims.tsv": "R7MODELS-",
    "experiments/round7_compressed_theory/claims.tsv": "R7COMPTHEORY-",
    "experiments/round7_slp_algorithms/claims.tsv": "R7SLP-",
    "experiments/round7_nonlinear_screen/claims.tsv": "R7NLSCREEN-",
    "experiments/round7_hardness/claims.tsv": "R7HARD-",
    "sources/round7_claims.tsv": "R7SOURCE-",
    "experiments/round7_adversarial/claims.tsv": "R7ADV-",
    "experiments/round7_goal_bench/claims.tsv": "R7GOAL-",
    "experiments/round7b_async/claims.tsv": "R7BASYNC-",
    "experiments/round7b_observe/claims.tsv": "R7BOBS-",
    "experiments/round7b_clock_cost/claims.tsv": "R7BCOST-",
    "experiments/round7b_nonlinear_algebra/claims.tsv": "R7BALG-",
    "experiments/round7b_slp_bounds/claims.tsv": "R7BSLP-",
    "experiments/round7b_nonlinear_families/claims.tsv": "R7BNLFAM-",
    "experiments/round7b_hardness/claims.tsv": "R7BHARD-",
    "proofs/lean/round7b/claims.tsv": "R7BLEAN-",
    "experiments/round7b_bench/claims.tsv": "R7BBENCH-",
    "experiments/round7b_goals/claims.tsv": "R7BGOALS-",
    "experiments/round8_additive_theory/claims.tsv": "R8A1-",
    "experiments/round8_additive_algos/claims.tsv": "R8A2-",
    "experiments/round8_additive_bounds/claims.tsv": "R8A3-",
    "experiments/round8_additive_boundary/claims.tsv": "R8A4-",
    "experiments/round8_additive_adv/claims.tsv": "R8A5-",
    "experiments/round8_rule110_h1/claims.tsv": "R8B1-",
    "experiments/round8_rule110_gadgets/claims.tsv": "R8B2-",
    "experiments/round8_nonlinear_hardness/claims.tsv": "R8B3-",
    "experiments/round8_rule110_adv/claims.tsv": "R8B4-",
    "experiments/round8_partial_feedback/claims.tsv": "R8C1-",
    "experiments/round8_partial_models/claims.tsv": "R8C2-",
    "proofs/lean/round8/claims.tsv": "R8C3-",
    "experiments/round8_partial_adv/claims.tsv": "R8C4-",
    "sources/round8_claims.tsv": "R8SOURCE-",
    "experiments/round8_global_adv/claims.tsv": "R8X1-",
    "experiments/round8_goal/claims.tsv": "R8X2-",
    "experiments/round8_bench/claims.tsv": "R8X3-",
    "experiments/round8_bridge/claims.tsv": "R8X4-",
    "experiments/round8_certcheck/claims.tsv": "R8X5-",
    "experiments/round9_renorm_model/claims.tsv": "R9MODEL-",
    "experiments/round9_renorm_compose/claims.tsv": "R9COMP-",
    "experiments/round9_renorm_additive/claims.tsv": "R9ADD-",
    "experiments/round9_renorm_nonlinear/claims.tsv": "R9NL-",
    "experiments/round9_renorm_frame/claims.tsv": "R9FRAME-",
    "experiments/round9_object_theory/claims.tsv": "R9OBJTH-",
    "experiments/round9_object_rule110/claims.tsv": "R9OBJ110-",
    "experiments/round9_object_rule184/claims.tsv": "R9OBJ184-",
    "sources/round9_claims.tsv": "R9SOURCE-",
    "proofs/lean/round9/claims.tsv": "R9LEAN-",
    "experiments/round9_renorm_bench/claims.tsv": "R9BENCH-",
    "experiments/round9_renorm_spec_adv/claims.tsv": "R9SPECADV-",
    "experiments/round9_renorm_horizon/claims.tsv": "R9HORIZON-",
    "experiments/round9_renorm_natural_boundaries/claims.tsv": "R9NATB-",
    "experiments/round9_renorm_selfsimilar/claims.tsv": "R9SELF-",
    "experiments/round9_object_rule54/claims.tsv": "R9OBJ54-",
    "experiments/round9_object_intervention/claims.tsv": "R9INTERV-",
    "experiments/round9_renorm_geometry/claims.tsv": "R9GEOM-",
    "experiments/round9_renorm_adv/claims.tsv": "R9ADV-",
    "experiments/round9_object_adv/claims.tsv": "R9OBJADV-",
    "experiments/round10_qca_model/claims.tsv": "R10QCA-",
    "experiments/round10_qca_nosignal/claims.tsv": "R10NOSIG-",
    "experiments/round10_sr_discrete_boost/claims.tsv": "R10SRBOOST-",
    "experiments/round10_sr_continuum_limit/claims.tsv": "R10SRCONT-",
    "experiments/round10_qca_dirac/claims.tsv": "R10DIRAC-",
    "experiments/round10_qca_doubling/claims.tsv": "R10DOUB-",
    "experiments/round10_qm_hilbert_born/claims.tsv": "R10BORN-",
    "experiments/round10_qm_stabilizer_clifford/claims.tsv": "R10STAB-",
    "experiments/round10_qca_entanglement_geometry/claims.tsv": "R10ENTGEO-",
    "experiments/round10_relativistic_objects/claims.tsv": "R10RELOBJ-",
    "sources/round10_claims.tsv": "R10SOURCE-",
    "proofs/lean/round10/claims.tsv": "R10LEAN-",
    "experiments/round10_qca_bench/claims.tsv": "R10BENCH-",
    "experiments/round10_sr_adv/claims.tsv": "R10SRADV-",
    "experiments/round10_qm_adv/claims.tsv": "R10QMADV-",
    "experiments/round10_spec_adv/claims.tsv": "R10SPECADV-",
    "experiments/round11_vacuum_discovery/claims.tsv": "R11VAC-",
    "experiments/round11_object_discovery/claims.tsv": "R11OBJDISC-",
    "experiments/round11_rule110_catalog/claims.tsv": "R11R110CAT-",
    "experiments/round11_collisions/claims.tsv": "R11COLL-",
    "experiments/round11_conserved/claims.tsv": "R11CONS-",
    "experiments/round11_simulator/claims.tsv": "R11SIM-",
    "experiments/round11_rule110_long/claims.tsv": "R11LONG-",
    "experiments/round11_intrinsic_boundaries/claims.tsv": "R11INTB-",
    "sources/round11_claims.tsv": "R11SOURCE-",
    "proofs/lean/round11/claims.tsv": "R11LEAN-",
    "experiments/round11_bench/claims.tsv": "R11BENCH-",
    "experiments/round11_adv/claims.tsv": "R11ADV-",
    "experiments/round11_sim_intrinsic_adv/claims.tsv": "R11SIADV-",
    "experiments/round11_spec_adv/claims.tsv": "R11SPECADV-",
    "experiments/round12_closure_model/claims.tsv": "R12CLOS-",
    "experiments/round12_rule110_closure/claims.tsv": "R12R110-",
    "experiments/round12_panel_closure/claims.tsv": "R12PANEL-",
    "experiments/round12_sustained/claims.tsv": "R12SUS-",
    "experiments/round12_conserved_bridge/claims.tsv": "R12BRIDGE-",
    "experiments/round12_cybernetic/claims.tsv": "R12CYB-",
    "experiments/round12_hierarchy/claims.tsv": "R12HIER-",
    "sources/round12_claims.tsv": "R12SOURCE-",
    "proofs/lean/round12/claims.tsv": "R12LEAN-",
    "experiments/round12_bench/claims.tsv": "R12BENCH-",
    "experiments/round12_adv/claims.tsv": "R12ADV-",
    "experiments/round12_spec_adv/claims.tsv": "R12SPECADV-",
}

LEDGERS = [
    "experiments/reference/claims.tsv",
    "experiments/matroids/claims.tsv",
    "experiments/geometry/claims.tsv",
    "sources/lane4_claims.tsv",
    "experiments/ring_atlas/claims.tsv",
    "experiments/transducer/claims.tsv",
    "experiments/observability/claims.tsv",
    "experiments/composition/claims.tsv",
    "experiments/adversarial/claims.tsv",
    "experiments/adversarial/round2_claims.tsv",
    "experiments/frames/claims.tsv",
    "experiments/contextual_theory/claims.tsv",
    "experiments/contextual_ca/claims.tsv",
    "experiments/contextual_tensor/claims.tsv",
    "experiments/contextual_control/claims.tsv",
    "experiments/contextual_composition/claims.tsv",
    "sources/round3_claims.tsv",
    "experiments/contextual_adversarial/claims.tsv",
    "experiments/contextual_bridge/claims.tsv",
    "experiments/contextual_use/claims.tsv",
    "proofs/lean/contextual_claims.tsv",
    "experiments/context4_collapse/claims.tsv",
    "experiments/context4_partial/claims.tsv",
    "experiments/context4_ca_partial/claims.tsv",
    "experiments/context4_scan/claims.tsv",
    "experiments/context4_tensor/claims.tsv",
    "experiments/context4_composition/claims.tsv",
    "experiments/context4_adversarial/claims.tsv",
    "sources/round4_claims.tsv",
    "experiments/context4_use/claims.tsv",
    "proofs/lean/context4_claims.tsv",
    "experiments/round5_amortized_theory/claims.tsv",
    "experiments/round5_shared_program/claims.tsv",
    "experiments/round5_boundary_theory/claims.tsv",
    "experiments/round5_boundary_ca/claims.tsv",
    "experiments/round5_hierarchy_theory/claims.tsv",
    "experiments/round5_hierarchy_bench/claims.tsv",
    "experiments/round5_adversarial/claims.tsv",
    "sources/round5_claims.tsv",
    "experiments/round5_use/claims.tsv",
    "proofs/lean/round5_claims.tsv",
    "experiments/r5b_predictors/claims.tsv",
    "experiments/r5b_partition/claims.tsv",
    "experiments/r5b_approx/claims.tsv",
    "experiments/r5b_unknown_env/claims.tsv",
    "experiments/r5b_lower_bounds/claims.tsv",
    "experiments/r5b_causal_stochastic/claims.tsv",
    "experiments/r5b_library/claims.tsv",
    "experiments/r5b_grammar_infer/claims.tsv",
    "experiments/r5b_incompressibility/claims.tsv",
    "sources/round5b_claims.tsv",
    "experiments/round6_invariant/claims.tsv",
    "experiments/round6_feedback_bounds/claims.tsv",
    "experiments/round6_predictors/claims.tsv",
    "experiments/round6_partitions/claims.tsv",
    "experiments/round6_linear_grammar/claims.tsv",
    "experiments/round6_query_bounds/claims.tsv",
    "experiments/round6_library_hardness/claims.tsv",
    "experiments/round6_approx_cascade/claims.tsv",
    "experiments/round6_causal_generator/claims.tsv",
    "experiments/round6_adversarial/claims.tsv",
    "proofs/lean/round7/round7_claims.tsv",
    "experiments/round7_clockfree_theory/claims.tsv",
    "experiments/round7_clockfree_models/claims.tsv",
    "experiments/round7_compressed_theory/claims.tsv",
    "experiments/round7_slp_algorithms/claims.tsv",
    "experiments/round7_nonlinear_screen/claims.tsv",
    "experiments/round7_hardness/claims.tsv",
    "sources/round7_claims.tsv",
    "experiments/round7_adversarial/claims.tsv",
    "experiments/round7_goal_bench/claims.tsv",
    "experiments/round7b_async/claims.tsv",
    "experiments/round7b_observe/claims.tsv",
    "experiments/round7b_clock_cost/claims.tsv",
    "experiments/round7b_nonlinear_algebra/claims.tsv",
    "experiments/round7b_slp_bounds/claims.tsv",
    "experiments/round7b_nonlinear_families/claims.tsv",
    "experiments/round7b_hardness/claims.tsv",
    "proofs/lean/round7b/claims.tsv",
    "experiments/round7b_bench/claims.tsv",
    "experiments/round7b_goals/claims.tsv",
    "experiments/round8_additive_theory/claims.tsv",
    "experiments/round8_additive_algos/claims.tsv",
    "experiments/round8_additive_bounds/claims.tsv",
    "experiments/round8_additive_boundary/claims.tsv",
    "experiments/round8_additive_adv/claims.tsv",
    "experiments/round8_rule110_h1/claims.tsv",
    "experiments/round8_rule110_gadgets/claims.tsv",
    "experiments/round8_nonlinear_hardness/claims.tsv",
    "experiments/round8_rule110_adv/claims.tsv",
    "experiments/round8_partial_feedback/claims.tsv",
    "experiments/round8_partial_models/claims.tsv",
    "proofs/lean/round8/claims.tsv",
    "experiments/round8_partial_adv/claims.tsv",
    "sources/round8_claims.tsv",
    "experiments/round8_global_adv/claims.tsv",
    "experiments/round8_goal/claims.tsv",
    "experiments/round8_bench/claims.tsv",
    "experiments/round8_bridge/claims.tsv",
    "experiments/round8_certcheck/claims.tsv",
    "experiments/round9_renorm_model/claims.tsv",
    "experiments/round9_renorm_compose/claims.tsv",
    "experiments/round9_renorm_additive/claims.tsv",
    "experiments/round9_renorm_nonlinear/claims.tsv",
    "experiments/round9_renorm_frame/claims.tsv",
    "experiments/round9_object_theory/claims.tsv",
    "experiments/round9_object_rule110/claims.tsv",
    "experiments/round9_object_rule184/claims.tsv",
    "sources/round9_claims.tsv",
    "proofs/lean/round9/claims.tsv",
    "experiments/round9_renorm_bench/claims.tsv",
    "experiments/round9_renorm_spec_adv/claims.tsv",
    "experiments/round9_renorm_horizon/claims.tsv",
    "experiments/round9_renorm_natural_boundaries/claims.tsv",
    "experiments/round9_renorm_selfsimilar/claims.tsv",
    "experiments/round9_object_rule54/claims.tsv",
    "experiments/round9_object_intervention/claims.tsv",
    "experiments/round9_renorm_geometry/claims.tsv",
    "experiments/round9_renorm_adv/claims.tsv",
    "experiments/round9_object_adv/claims.tsv",
    "experiments/round10_qca_model/claims.tsv",
    "experiments/round10_qca_nosignal/claims.tsv",
    "experiments/round10_sr_discrete_boost/claims.tsv",
    "experiments/round10_sr_continuum_limit/claims.tsv",
    "experiments/round10_qca_dirac/claims.tsv",
    "experiments/round10_qca_doubling/claims.tsv",
    "experiments/round10_qm_hilbert_born/claims.tsv",
    "experiments/round10_qm_stabilizer_clifford/claims.tsv",
    "experiments/round10_qca_entanglement_geometry/claims.tsv",
    "experiments/round10_relativistic_objects/claims.tsv",
    "sources/round10_claims.tsv",
    "proofs/lean/round10/claims.tsv",
    "experiments/round10_qca_bench/claims.tsv",
    "experiments/round10_sr_adv/claims.tsv",
    "experiments/round10_qm_adv/claims.tsv",
    "experiments/round10_spec_adv/claims.tsv",
    "experiments/round11_vacuum_discovery/claims.tsv",
    "experiments/round11_object_discovery/claims.tsv",
    "experiments/round11_rule110_catalog/claims.tsv",
    "experiments/round11_collisions/claims.tsv",
    "experiments/round11_conserved/claims.tsv",
    "experiments/round11_simulator/claims.tsv",
    "experiments/round11_rule110_long/claims.tsv",
    "experiments/round11_intrinsic_boundaries/claims.tsv",
    "sources/round11_claims.tsv",
    "proofs/lean/round11/claims.tsv",
    "experiments/round11_bench/claims.tsv",
    "experiments/round11_adv/claims.tsv",
    "experiments/round11_sim_intrinsic_adv/claims.tsv",
    "experiments/round11_spec_adv/claims.tsv",
    "experiments/round12_closure_model/claims.tsv",
    "experiments/round12_rule110_closure/claims.tsv",
    "experiments/round12_panel_closure/claims.tsv",
    "experiments/round12_sustained/claims.tsv",
    "experiments/round12_conserved_bridge/claims.tsv",
    "experiments/round12_cybernetic/claims.tsv",
    "experiments/round12_hierarchy/claims.tsv",
    "sources/round12_claims.tsv",
    "proofs/lean/round12/claims.tsv",
    "experiments/round12_bench/claims.tsv",
    "experiments/round12_adv/claims.tsv",
    "experiments/round12_spec_adv/claims.tsv",
]


def canonical_status(raw: str) -> str:
    """Map ledger-specific status phrasing to the five required labels."""
    low = raw.strip().lower()
    if "refuted" in low:
        return "refuted"
    if (
        "missing evidence" in low
        or "preprint claim" in low
        or "preprint source" in low
        or "reported" in low
        or "interpretation" in low
        or "conjecture" in low
        or low.startswith("conditional")
        or low.startswith("researcher inference")
    ):
        return "conjectural"
    if "conjectural" in low or "coverage-limited negative" in low:
        return "conjectural"
    if "numerically supported" in low:
        return "numerically supported"
    if "independently reproduced" in low:
        return "independently reproduced"
    if low.startswith("proved") or low.startswith("derived") or low.startswith("formalization") or low.startswith("standard") or low.startswith("exact"):
        return "proved"
    raise SystemExit(f"unclassified claim status: {raw!r}")


def main() -> None:
    rows: list[dict[str, str]] = []
    seen: dict[str, str] = {}
    missing: list[str] = []
    for rel in LEDGERS:
        path = ROOT / rel
        if not path.exists():
            missing.append(rel)
            continue
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            if reader.fieldnames != COLUMNS:
                raise SystemExit(f"bad header in {rel}: {reader.fieldnames}")
            for row in reader:
                cid = row["id"].strip()
                if not cid:
                    continue
                cid = ID_PREFIX.get(rel, "") + cid
                if cid in seen:
                    raise SystemExit(f"duplicate claim id {cid!r} in {rel} and {seen[cid]}")
                seen[cid] = rel
                row["id"] = cid
                row["status"] = canonical_status(row.get("status") or "")
                rows.append({col: (row.get(col) or "").strip() for col in COLUMNS})
    out = ROOT / "claims.tsv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out} with {len(rows)} claims")
    for rel in missing:
        print(f"missing ledger (skipped): {rel}")


if __name__ == "__main__":
    main()
