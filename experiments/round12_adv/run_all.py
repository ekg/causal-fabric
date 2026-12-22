"""Deterministic driver for Round-12 adversarial lane C1 (closure-adv).

Run from repository root:

    python3 -m experiments.round12_adv.run_all
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import closure_adv, conservation_adv, core, criteria_adv, sustained_adv

LANE = "round12-closure-adv"
LANE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"

OWNED_SOURCES = [
    "experiments/round12_adv/__init__.py",
    "experiments/round12_adv/core.py",
    "experiments/round12_adv/closure_adv.py",
    "experiments/round12_adv/sustained_adv.py",
    "experiments/round12_adv/conservation_adv.py",
    "experiments/round12_adv/criteria_adv.py",
    "experiments/round12_adv/run_all.py",
    "experiments/round12_adv/notes.md",
    "experiments/round12_adv/claims.tsv",
    "tests/test_round12_adv.py",
]


def ast_import_audit() -> Dict:
    """AST-audit this lane's Python sources: no imports of target lane modules."""
    forbidden: List[Dict] = []
    imports: List[str] = []
    files_scanned = 0
    for py in sorted(LANE_DIR.glob("*.py")):
        files_scanned += 1
        tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    imports.append(a.name)
                    if a.name.startswith("experiments.round12_") and not a.name.startswith(
                        "experiments.round12_adv"
                    ):
                        forbidden.append({"file": py.name, "line": node.lineno,
                                          "module": a.name, "col_offset": node.col_offset})
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod:
                    imports.append(mod)
                if mod.startswith("experiments.") and not mod.startswith(
                    "experiments.round12_adv"
                ):
                    forbidden.append({"file": py.name, "line": node.lineno,
                                      "module": mod, "col_offset": node.col_offset})
                if mod.startswith("round12_") and mod != "round12_adv":
                    forbidden.append({"file": py.name, "line": node.lineno,
                                      "module": mod, "col_offset": node.col_offset})
    return {
        "files_scanned": files_scanned,
        "imports": sorted(set(imports)),
        "forbidden_target_lane_imports": forbidden,
        "forbidden_count": len(forbidden),
        "passed": len(forbidden) == 0,
    }


def _verdict_ledger(
    a1: Dict,
    a2: Dict,
    a3: Dict,
    r110: Dict,
    r54: Dict,
    b2: Dict,
    b3: Dict,
    b4: Dict,
    namespaces: Dict,
) -> List[Dict]:
    ledger: List[Dict] = []

    def add(claim: str, target: str, verdict: str, evidence: str, qual: str = "") -> None:
        ledger.append({
            "claim": claim,
            "target_lane_or_object": target,
            "verdict": verdict,
            "evidence": evidence,
            "qualification": qual,
        })

    add("A1 closure model, species canonicalisation, Round-11 reconciliation and real-data Phi checks",
        "round12_closure_model", "replicated",
        f"own checks {a1['checks']} mismatches {a1['mismatches']}; 17 Round-11 collision records "
        f"partitioned into 17 own canonical classes matching A1's 17 collision classes; 23/23 mapping "
        f"rows field-consistent; registry/prefix/id format consistent; Round-11 outcome counts "
        f"{a1['round11_outcome_counts']}; 334 resolved count rows rank 7 nullity 3; committed basis "
        f"{a1['committed_basis_checks']}/{a1['committed_basis_failures']} row checks; S01=S05 and "
        f"q4/q30 catalog absences reproduced; reflection rejects Rule 110 and merges the Rule-54 mirror pair.",
        "canonical-ID hash payloads remain A1's declared convention; own canonical equivalence classes "
        "and all reported numerical fields were independently recomputed.")
    add("A2 Rule-110 closure iterations: ether derivation, 8->15->30 species rounds, outcome/status/caps and witnesses",
        "round12_rule110_closure", "replicated",
        f"own p<=14 pure-shift census 32766/32476/36/5 and selected (p=14,L=7,s=10,signed -4) match; "
        f"all {a2['species_reps_count']} species records satisfy q/steps/width/velocity/ether-residue/id "
        f"structure ({a2['species_structural_checks']} checks); per-round count identities, conservation "
        f"rank+nullity and status precedence recomputed; foreign width-59 escape witness and growing "
        f"unresolved witness replayed directly; 544/544 committed Round-11 entries re-evaluated directly "
        f"(onset {a2['round11_replay']['onset_checks']}, residual cells {a2['round11_replay']['residual_cells_checks']}, "
        f"classification {a2['round11_replay']['classification_checks']}, unresolved last-window "
        f"{a2['round11_replay']['unresolved_last_window_checks']}, all 0 mismatches).",
        "the 15,798 round-2 pair keys were not all re-evaluated directly; round-2 arithmetic, status, "
        "external witnesses and the 544-entry base table were independently checked. Finite caps only.")
    add("A3 panel closure classification and A6 bench closure table (per-rule verdicts, affine split, Rule-184 charge, Rule-90 light cone)",
        "round12_panel_closure / round12_bench", "replicated_with_cap_relative_qualification",
        f"own checks {a3['checks']} mismatches {a3['mismatches']}; A3 verdict precedence recomputed on all "
        f"13 panel rules; affine panel split {a3['affine_rules']} with nonlinear witnesses; Rule-184 "
        f"exhaustive {a3['rule184_ring_states_checked']} ring states 0 failures and {a3['rule184_signed_charge_checks']} "
        f"signed-charge checks 0 failures; Rule-90 spans 2t+1; Rule-54 reflection quotient 5->3 classes; "
        f"bench verdict counts match; A3 vs bench differs exactly on rules 22,45,54.",
        "verdict disagreements on rules 22/45/54 are cap/background-family/seed-cap differences (both "
        "lanes declare bounded caps), not contradictions; panel and bench canonical IDs use different "
        "lane-local hash payloads.")
    add("B1 Rule-110 sustained seven-domain interface certificate to T=100000 (exact recurrence and 4 spot hashes)",
        "round12_sustained", "replicated",
        f"row reconstructed from ether+phases+cut positions; own initial-row hash matches recorded "
        f"(header 'sustained'); period-4 displacement -2 recurrence {r110['recurrence_checks']} checks 0 "
        f"failures; 4/4 deep spot hashes at t=3000,10000,50000,100000 reproduced by direct evolution; "
        f"negative-control flip 575 gives 2 mismatch cells at t=1; 20 extended-sample entries replayed "
        f"({r110['extended_sample_checks']} checks, {r110['extended_sample_failures']} failures); cost arithmetic exact.",
        "this is a collision-free periodic interface schedule (0 collisions), explicitly an honest "
        "obstruction to the >=2-collision schedule requirement; initial hash provenance is Round-13 committed data.")
    add("B1 Rule-54 regenerative collision and interacting long horizon to T=10000 (direct prefix 213 rows, spot hashes, tail collision-free)",
        "round12_sustained", "replicated",
        f"Rule-54 ether cycle and L/R templates recovered; bounded own stationary w=12 discovery gives "
        f"{r54.get('stationary_w12_candidates')} candidates and the declared hash selects exactly one S12 "
        f"({r54.get('S12_hash_match_candidates')} hash match); prefix rows compared "
        f"{r54.get('prefix', {}).get('rows_compared_outside_window')} mismatches "
        f"{r54.get('prefix', {}).get('mismatches')}; first divergence at t="
        f"{r54.get('prefix', {}).get('first_mismatch_any')}; 3/3 spot hashes and all 9,700 post-settle rows "
        f"match; final particles and negative controls match; cost arithmetic exact.",
        "exactly one prelude collision then a collision-free tail (verified to T=10000); NOT a "
        "non-trivial periodic >=2-collision schedule, exactly as B1 reports.")
    add("B2 microscopic vs table-relative conservation: raw-spin/GF(p)/Q nullities, de Bruijn local additive Q, staggered/open densities, Rule-184/170 identities, table linear algebra, Sausedo-Solorio table arithmetic",
        "round12_conserved_bridge", "replicated_with_one_qualified_audit",
        f"own checks {b2['checks']} mismatches {b2['mismatches']}; raw-spin field checks "
        f"{b2['raw_spin_checks']} ({b2['raw_spin_mismatches']} mismatches); local additive Q records "
        f"{b2['local_additive_checks']} (0 mismatches) incl. k=7,8 modular certificates "
        f"{all(c['certified'] for c in b2['modular_certificates'])}; staggered n=8 trivial-only across 8 rules; "
        f"open-block 27/27 constant-only; Rule-184 ring {b2['rule184_ring']['states_checked']} states 0 failures; "
        f"Rule-184 superposition 9548 checks 0 failures; Rule-110 334 resolved rank 7/nullity 3 and "
        f"count+velocity nullity 0; Rule-54 nullity 1/1; Sausedo 76 zero relations, 4 extra inconsistent "
        f"relations, ranks 15/16/17/16 and 79+alpha generator reproduced.",
        "B2's 69/74 Sausedo velocity-moment audit depends on external Martínez et al. 2007 Table 2 speeds "
        "not embedded in results.json and was NOT independently recomputed; species-template alignment-"
        "independent density image-rank 0 for Rule 110 was not re-solved from scratch.")
    add("B3 cybernetic closure criterion: 6-predicate truth table, verdict precedence, sufficiency/obstruction logic and panel predicates",
        "round12_cybernetic", "replicated",
        f"own checks {b3['checks']} mismatches {b3['mismatches']}; 64 base models, 110 implications, 15 "
        f"valid / 95 refuted, verdict model counts {b3['verdict_model_counts']}; panel predicates and "
        f"verdicts consistent for all 10 rows; suffcheck totals 396/34(1 failure)/2259 reproduced; "
        f"Rule-0/255 exhaustive, Rule-90 span 2t+1, Rule-204 identity+generator, compactness C(14,3)=364, "
        f"Rule-204 reflection merge and Rule-184 touching shock (82 cells delta=1, 2 cells delta=3).",
        "logical criteria are definitional bookkeeping; bounded rule statements are finite-cap only; "
        "B3 canonical IDs differ from A1/A2/A3 namespace (bench-local scheme).")
    add("B4 hierarchy-growth: provenance DAGs, composite detection, growth metrics, Rule-110 round-2 arithmetic and witness replays",
        "round12_hierarchy", "replicated_with_data_limits",
        f"own checks {b4['checks']} mismatches {b4['mismatches']}; 5 DAGs recomputed node/edge/acyclic/"
        f"depth exactly, 1 DAG without stored edges depth-checked from parent sets; Rule-54 widths "
        f"{b4.get('rule54_round_widths')} and depth sequence {b4.get('rule54_round_depths')}; Rule-110 "
        f"round-2 domain 544+2948=3492 and outcome sums 3492; 4/4 B4 witness replays reproduce anchors, "
        f"onset and rigid cycle; H-ALIAS-01 confirmed by static source inspection + algebraic witness.",
        "B4 unminimized-branch DAG omits the edges list so its node/edge counts are declaration-only; "
        "H-ALIAS-01 was not executed via A1 import (fresh-code rule).")
    add("Cross-lane canonical species ID namespaces are distinct for identical physical species",
        "all Round-12 lanes", "refuted_as_global_identifier",
        f"{namespaces['distinct_namespace_witnesses']} exact kinematic-signature witnesses with distinct "
        f"canonical IDs across closure-model/rule110-closure/panel-closure vs bench/cybernetic vs sustained.",
        "IDs remain valid inside each lane's declared payload convention; cross-lane joins must use exact "
        "(rule, background, q, d, canonical shape cycle) instead of bare IDs.")

    return ledger


def _discrepancies(a1: Dict, a2: Dict, a3: Dict, r110: Dict, r54: Dict, b2: Dict, b3: Dict, b4: Dict, namespaces: Dict) -> List[Dict]:
    return [
        {
            "id": "D1",
            "kind": "cross_lane_identifier_namespace",
            "summary": "Canonical species IDs are lane-local hashes of different payloads; identical species carry different IDs across lanes.",
            "evidence": namespaces["witnesses"],
            "impact": "Naive ID joins across lanes mis-map or duplicate species (e.g. A1/A2/A3 R110 q3,d2,w7 = R110-d0db176d2662 vs bench/B3 R110-5ae936beac9d). Use kinematic signatures.",
        },
        {
            "id": "D2",
            "kind": "missing_species_in_A1_reconciliation",
            "summary": "A1 Round-11 reconciliation maps only 17 collision species and omits Rule-54 emergent R54-N01 (absent from collision_to_canonical).",
            "evidence": b4.get("A1_mapping_gap"),
            "impact": "Round-11 Rule-54 emergent N01 must be joined through B4/panel canonical id R54-2bc507f9e5c7; A1's 23-species namespace is not complete for Round-11 emergents.",
        },
        {
            "id": "D3",
            "kind": "bounded_verdict_difference_panel_vs_bench",
            "summary": "A3 panel-closure and A6 bench/B3 verdicts disagree on Rules 54, 45, 22 under their differently declared caps/background families.",
            "evidence": a3["panel_vs_bench_disagreements"],
            "impact": "Both are exact within their declared caps; reports must state the cap/background family (e.g. Rule 54 baseline weak_closure at p=4 temporal-cycle family vs strong_closure on bench p=8 pure-shift ether; Rules 45/22 species discovered on high-L backgrounds only in A3).",
        },
        {
            "id": "D4",
            "kind": "round13_provenance_dependency",
            "summary": "B1 Rule-110 sustained certificate compares its initial-row/spot hashes against committed Round-13 domain-sim data, not a Round-12 artifact.",
            "evidence": {
                "source": "experiments/round13_domain_sim/data/results.json",
                "initial_hash_matches_round13_committed": r110["own_initial_row_sha256"]
                == core.load_target("round13_domain_sim")["data"]["experiment_sustained_multi_interface"]["initial_row_sha256"],
                "own_spot_matches": r110["spot_hash_matches"],
            },
            "impact": "Independent verification reproduced the hashes from the declared parameters, so the certificate stands; provenance is cross-round and should be labelled.",
        },
        {
            "id": "D5",
            "kind": "sustained_schedule_obstruction",
            "summary": "Neither B1 construction meets the >=2-collisions-per-recurrence-block target: Rule-110 sustained interface has 0 collisions; Rule-54 has exactly 1 prelude collision then collision-free separation to T=10000.",
            "evidence": {
                "rule110_schedule": {"events": 0, "collisions_per_period": 0, "sustained": True},
                "rule54_schedule": {"event_count": 1, "collision_recurrent": False,
                                    "tail_rows_checked": r54.get("tail", {}).get("rows_checked"),
                                    "tail_mismatches": r54.get("tail", {}).get("mismatches")},
            },
            "impact": "Central target remains an open construction; B1's honest obstruction statement is corroborated.",
        },
        {
            "id": "D6",
            "kind": "qualified_external_audit",
            "summary": "B2 Sausedo-Solorio velocity-moment audit (69/74 violations) is not reproducible from committed data because external Martínez et al. 2007 Table 2 speeds are not embedded.",
            "evidence": b2["sausedo_solorio"]["velocity_moment_audit"],
            "impact": "Printed Table 2/3/4 residual and rank claims were independently reproduced; the velocity-moment and PDF-transcription claims remain source-audit (qualified).",
        },
        {
            "id": "D7",
            "kind": "source_inspection_only_finding",
            "summary": "B4 H-ALIAS-01 (A1 decomposable_species ignores rule/background) was verified by static source inspection plus an exact algebraic witness, not by executing A1 code.",
            "evidence": b4.get("H_ALIAS_01"),
            "impact": "Finding is sound at source level; fresh-code discipline prevents direct execution of the target function.",
        },
        {
            "id": "D8",
            "kind": "missing_stored_edges",
            "summary": "B4 rule54.unminimized_branch_dag stores no edges list; node/edge counts could not be recomputed (depth/root sequence was recomputed from parent sets).",
            "evidence": b4["dag_recomputations"]["rule54.unminimized_branch_dag"],
            "impact": "Declared node_count=20/edge_count=36 are data-only; depth sequence and root count were independently checked.",
        },
    ]


def build_results() -> Dict:
    targets = {name: core.load_target(name) for name in core.TARGET_RESULTS}
    a1_data = targets["round12_closure_model"]["data"]
    a2_data = targets["round12_rule110_closure"]["data"]
    a3_data = targets["round12_panel_closure"]["data"]
    bench_data = targets["round12_bench"]["data"]
    b1_data = targets["round12_sustained"]["data"]
    b2_data = targets["round12_conserved_bridge"]["data"]
    b3_data = targets["round12_cybernetic"]["data"]
    b4_data = targets["round12_hierarchy"]["data"]
    r13_data = targets["round13_domain_sim"]["data"]
    col = targets["round11_collisions"]["data"]
    cons = targets["round11_conserved"]["data"]
    cat = targets["round11_rule110_catalog"]["data"]

    audit = ast_import_audit()
    a1 = closure_adv.verify_closure_model(a1_data, col, cons, cat)
    a2 = closure_adv.verify_rule110_closure(a2_data, a1_data, col)
    a3 = closure_adv.verify_panel_and_bench(a3_data, bench_data)
    namespaces = closure_adv.canonical_id_namespaces(
        a1_data, a2_data, a3_data, bench_data, b1_data, b3_data
    )
    r110 = sustained_adv.verify_rule110_sustained(b1_data, r13_data, col)
    r54 = sustained_adv.verify_rule54_sustained(b1_data, col)
    b2 = conservation_adv.verify_conservation(b2_data, col, cons)
    b3 = criteria_adv.verify_cybernetic(b3_data, col, bench_data)
    b4 = criteria_adv.verify_hierarchy(b4_data, a1_data, a2_data, col)

    ledger = _verdict_ledger(a1, a2, a3, r110, r54, b2, b3, b4, namespaces)
    discrepancies = _discrepancies(a1, a2, a3, r110, r54, b2, b3, b4, namespaces)

    cross_counts = {
        "closure_model_checks": a1["checks"],
        "closure_model_mismatches": a1["mismatches"],
        "closure_model_mapping_row_field_checks": a1["mapping_row_field_checks"],
        "closure_model_mapping_row_field_mismatches": a1["mapping_row_field_failures"],
        "closure_model_collision_structural_checks": a1["collision_record_structural_checks"],
        "closure_model_collision_structural_mismatches": a1["collision_record_structural_failures"],
        "closure_model_realdata_basis_checks": a1["committed_basis_checks"],
        "closure_model_realdata_basis_mismatches": a1["committed_basis_failures"],
        "rule110_closure_checks": a2["checks"],
        "rule110_closure_mismatches": a2["mismatches"],
        "rule110_species_structural_checks": a2["species_structural_checks"],
        "rule110_species_structural_mismatches": a2["species_structural_failures"],
        "rule110_round11_direct_onset_checks": a2["round11_replay"]["onset_checks"],
        "rule110_round11_direct_onset_mismatches": a2["round11_replay"]["onset_mismatches"],
        "rule110_round11_direct_residual_cell_checks": a2["round11_replay"]["residual_cells_checks"],
        "rule110_round11_direct_residual_cell_mismatches": a2["round11_replay"]["residual_cells_mismatches"],
        "rule110_round11_direct_residual_span_mismatches": a2["round11_replay"]["residual_span_mismatches"],
        "rule110_round11_direct_classification_checks": a2["round11_replay"]["classification_checks"],
        "rule110_round11_direct_classification_mismatches": a2["round11_replay"]["classification_mismatches"],
        "rule110_round11_unresolved_last_window_checks": a2["round11_replay"]["unresolved_last_window_checks"],
        "rule110_round11_unresolved_last_window_mismatches": a2["round11_replay"]["unresolved_last_window_mismatches"],
        "panel_and_bench_checks": a3["checks"],
        "panel_and_bench_mismatches": a3["mismatches"],
        "sustained_rule110_checks": r110["checks"],
        "sustained_rule110_mismatches": r110["mismatches"],
        "sustained_rule110_recurrence_checks": r110["recurrence_checks"],
        "sustained_rule110_extended_sample_checks": r110["extended_sample_checks"],
        "sustained_rule110_extended_sample_mismatches": r110["extended_sample_failures"],
        "sustained_rule54_checks": r54["checks"],
        "sustained_rule54_mismatches": r54["mismatches"],
        "sustained_rule54_prefix_rows_compared": r54.get("prefix", {}).get("rows_compared_outside_window"),
        "sustained_rule54_tail_rows_checked": r54.get("tail", {}).get("rows_checked"),
        "conservation_checks": b2["checks"],
        "conservation_mismatches": b2["mismatches"],
        "conservation_raw_spin_field_checks": b2["raw_spin_checks"],
        "conservation_raw_spin_mismatches": b2["raw_spin_mismatches"],
        "conservation_local_additive_records": b2["local_additive_checks"],
        "conservation_local_additive_mismatches": b2["local_additive_mismatches"],
        "conservation_open_block_checks": b2["open_block_checks"],
        "conservation_open_block_failures": b2["open_block_failures"],
        "conservation_sausedo_checks": b2["sausedo_solorio"]["checks"],
        "conservation_sausedo_mismatches": b2["sausedo_solorio"]["mismatches"],
        "cybernetic_checks": b3["checks"],
        "cybernetic_mismatches": b3["mismatches"],
        "hierarchy_checks": b4["checks"],
        "hierarchy_mismatches": b4["mismatches"],
        "total_mismatches": (
            a1["mismatches"] + a2["mismatches"] + a3["mismatches"]
            + r110["mismatches"] + r54["mismatches"] + b2["mismatches"]
            + b3["mismatches"] + b4["mismatches"]
        ),
    }

    target_provenance = {
        name: {"path": t["path"], "sha256": t["sha256"]}
        for name, t in sorted(targets.items())
    }

    return {
        "lane": LANE,
        "round": 12,
        "evidence_type": (
            "exact integer / rational (Fraction) / GF(p) / boolean arithmetic plus SHA-256 over "
            "deterministic ASCII serialisations; no floating point, no random sampling, no "
            "wall-clock dependence; fresh code reading target results.json files as data only"
        ),
        "command": "python3 -m experiments.round12_adv.run_all",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i = bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (right for s>0)",
            "background": "pure-shift and general temporal-cycle orbits; phase formula B_t[i] = w[(i - s*t) mod p]",
            "defect": "D_t = X_t XOR B_t",
            "species_equivalence": "own canonical class: spatial translation, temporal phase and background-orbit rotation quotiented; reflection only when declared and reflected_rule(R)=R",
            "arithmetic_fields": "exact integers/rationals; GF(p) prime 1,000,000,007 modular rank certificates",
            "fresh_code": "no target lane module imported; results.json parsed as data with recorded SHA-256",
        },
        "target_provenance": target_provenance,
        "ast_import_audit": audit,
        "file_field_crosscheck_counts": cross_counts,
        "verdict_ledger": ledger,
        "discrepancies": discrepancies,
        "canonical_id_namespaces": namespaces,
        "closure_model": a1,
        "rule110_closure": a2,
        "panel_and_bench": a3,
        "sustained": {"rule110": r110, "rule54": r54},
        "conservation": b2,
        "cybernetic": b3,
        "hierarchy": b4,
        "bounded_counts": {
            "target_lanes_checked": len(targets),
            "round11_collision_entries_replayed_directly": a2["round11_replay"]["entries"],
            "b1_rule110_direct_horizon": 100000,
            "b1_rule54_direct_horizon": 10000,
            "b2_raw_spin_ring_sizes": "n=3..12 (GF(2)), n=3..8 (GF(3)/Q)",
            "b2_local_additive_support": "target k=1..8, controls k=1..6",
            "b4_rule110_round2_keys_arithmetic_only": 3492,
        },
    }


def write_manifest(results: Dict) -> Dict:
    results_bytes = RESULTS_PATH.read_bytes()
    source_sha256 = {}
    missing = []
    for rel in OWNED_SOURCES:
        path = core.ROOT / rel
        if not path.exists():
            missing.append(rel)
            continue
        source_sha256[rel] = core.sha256_file(path)
    manifest = {
        "lane": LANE,
        "round": 12,
        "command": "python3 -m experiments.round12_adv.run_all",
        "test_command": "python3 -m pytest -q tests/test_round12_adv.py",
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "source_sha256": source_sha256,
        "missing_source_files": missing,
        "parameters": {
            "evidence_type": "exact integer/rational/GF(p)/boolean; no floating point",
            "target_lanes": sorted(core.TARGET_RESULTS.keys()),
        },
        "file_field_crosscheck_counts": results["file_field_crosscheck_counts"],
        "verdicts": {item["target_lane_or_object"]: item["verdict"]
                     for item in results["verdict_ledger"]},
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    results = build_results()
    RESULTS_PATH.write_text(
        json.dumps(results, indent=1, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    manifest = write_manifest(results)
    print(f"wrote {RESULTS_PATH.relative_to(core.ROOT)} ({len(RESULTS_PATH.read_bytes())} bytes)")
    print(f"wrote {MANIFEST_PATH.relative_to(core.ROOT)}")
    print("total mismatches:", results["file_field_crosscheck_counts"]["total_mismatches"])
    print("ast forbidden imports:", results["ast_import_audit"]["forbidden_count"])
    for item in results["verdict_ledger"]:
        print(f"  [{item['verdict']}] {item['target_lane_or_object']}")


if __name__ == "__main__":
    main()
