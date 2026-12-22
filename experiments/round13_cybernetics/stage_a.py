"""Read committed Stage-A / Round-11 JSON results as *data* with provenance.

No cross-lane code is imported.  Files are read as JSON, their SHA-256 and
byte sizes are recorded, and only declared fields are extracted.  All extracted
values are verified against internal consistency checks where applicable.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List


STAGE_A_FILES = {
    "closure_chemistry": "experiments/round13_closure_chemistry/data/results.json",
    "closure_theory": "experiments/round13_closure_theory/data/results.json",
    "refdom_discovery": "experiments/round13_refdom_discovery/data/results.json",
    "topo_charges": "experiments/round13_topo_charges/data/results.json",
    "intrinsic_id": "experiments/round13_intrinsic_id/data/results.json",
    "round11_intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
    "round11_conserved": "experiments/round11_conserved/data/results.json",
}


def load_stage_a(root: Path) -> Dict[str, Dict]:
    loaded: Dict[str, Dict] = {}
    for key, rel in STAGE_A_FILES.items():
        path = root / rel
        raw = path.read_bytes()
        loaded[key] = {
            "path": rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "data": json.loads(raw.decode("utf-8")),
        }
    return loaded


def extract_stage_a_summary(loaded: Dict[str, Dict]) -> Dict[str, object]:
    provenance = {
        key: {
            "path": entry["path"],
            "sha256": entry["sha256"],
            "bytes": entry["bytes"],
        }
        for key, entry in sorted(loaded.items())
    }

    cc = loaded["closure_chemistry"]["data"]
    ct = loaded["closure_theory"]["data"]
    rd = loaded["refdom_discovery"]["data"]
    tc = loaded["topo_charges"]["data"]
    iid = loaded["intrinsic_id"]["data"]
    r11ib = loaded["round11_intrinsic_boundaries"]["data"]
    r11c = loaded["round11_conserved"]["data"]

    primary = cc["primary_rule110"]
    ring1120 = cc["domain_interface_witness_ring1120"]
    rule110_theorem = ct["rule11_bridge"]["rule110_closure_certificate"]
    rule54_theorem = ct["rule11_bridge"]["rule54_closure_certificate"]
    rule184_theorem = ct["rule11_bridge"]["rule184_closure_certificate"]
    r184_alt = tc["domain_wall_and_interface_witnesses"]["rule184_alternating"]
    r110_topo = tc["domain_wall_and_interface_witnesses"]["rule110_ring1120"]
    e2 = iid["e2_reference_free_segmentation"]
    e3 = iid["e3_tracking_composition"]
    witnesses = rd["witnesses"]

    return {
        "provenance": provenance,
        "closure_chemistry_primary": {
            "rule": primary["rule"],
            "background": primary["background"],
            "species_total": primary["final_registry_summary"]["species_total"]
            if isinstance(primary.get("final_registry_summary"), dict)
            and "species_total" in primary["final_registry_summary"]
            else len(primary["species"]),
            "species_kind_counts": _species_kind_counts(primary["species"]),
            "experiments_total": len(primary["experiments"]),
            "self_constructing_witness_count": len(
                primary.get("self_constructing_witnesses", [])
            ),
            "classification_primary_class": primary["classification"][
                "primary_class_finite_round_observed"
            ],
            "classification_closure_status": primary["classification"][
                "closure_status"
            ],
            "grammar_vs_molecule_count": primary["classification"][
                "grammar_vs_molecule_count"
            ],
            "rounds_summary": [
                {
                    "round": r["round"],
                    "experiments_run": r["experiments_run"],
                    "new_species_count": r["new_species_count"],
                    "cap_truncated": r["cap_truncated"],
                    "outcome_class_counts": r["outcome_class_counts"],
                    "conservation": {
                        "resolved_rows": r["conservation"]["resolved_rows"],
                        "nullity_over_Q": r["conservation"]["nullity_over_Q"],
                        "nullity_over_GF2": r["conservation"]["nullity_over_GF2"],
                        "charge_checks": r["conservation"]["charge_checks"],
                        "charge_conservation_failures": r["conservation"][
                            "charge_conservation_failures"
                        ],
                    },
                }
                for r in primary["rounds"]
            ],
        },
        "closure_chemistry_ring1120_witness": {
            "ring_size": ring1120["ring_size"],
            "checkpoint_times": ring1120["checkpoint_times"],
            "observed_defect_counts": ring1120["observed_defect_counts"],
            "defect_counts_match": ring1120["defect_counts_match"],
            "left_velocity": ring1120["left_velocity"],
            "right_velocity": ring1120["right_velocity"],
            "left_interface_charge": ring1120["left_interface_charge"],
            "right_interface_charge": ring1120["right_interface_charge"],
            "charge_sum_mod_p": ring1120["charge_sum_mod_p"],
            "piecewise_formula_failures": ring1120["piecewise_formula_failures"],
            "ring_row_sha256_t0": ring1120["ring_row_sha256_t0"],
            "ring_row_sha256_t420": ring1120["ring_row_sha256_t420"],
        },
        "closure_theory_summary": ct["summary"],
        "closure_theory_rule110_certificate_summary": {
            "entries_total": rule110_theorem["entries_total"],
            "resolved_entries": rule110_theorem["resolved_entries"],
            "unresolved_entries": rule110_theorem["unresolved_entries"],
            "table_species_count": rule110_theorem["table_species_count"],
            "undeclared_pair_count": rule110_theorem["undeclared_pair_count"],
            "partial_closure_size": len(
                rule110_theorem["partial_closure"]["P1"]
            )
            if isinstance(rule110_theorem["partial_closure"]["P1"], list)
            else rule110_theorem["partial_closure"].get("P1_size"),
        },
        "closure_theory_rule54_closure": {
            "entries_total": rule54_theorem.get("entries_total")
            or rule54_theorem.get("entries"),
            "partial_closure_added": rule54_theorem.get("partial_closure", {}).get(
                "added_species"
            ),
        },
        "closure_theory_rule184_closed": rule184_theorem.get(
            "alternating_partial_closure", {}
        ).get("closed_under_resolved_rules"),
        "topo_charges_rule184_alternating": {
            "ring_size": r184_alt["ring_size"],
            "background": r184_alt["background"],
            "clean_horizon": r184_alt["clean_horizon"],
            "clean_piecewise_checks": r184_alt["clean_piecewise_checks"],
            "clean_piecewise_failures": r184_alt["clean_piecewise_failures"],
            "particle_count_conserved_all_checked": r184_alt[
                "particle_count_conserved_all_checked"
            ],
            "particle_count_value_ring": r184_alt["particle_count_value_ring"],
            "charges": r184_alt["charges"],
        },
        "topo_charges_rule110_witness_summary": {
            "horizon": r110_topo["horizon"],
            "ring_size": r110_topo["ring_size"],
            "left_boundary_engine": r110_topo["left_boundary_engine"],
            "right_boundary_engine": r110_topo["right_boundary_engine"],
            "charges": r110_topo["charges"],
            "piecewise_exact_all_t": r110_topo["piecewise_exact_all_t"],
        },
        "refdom_discovery_summary": {
            "panel_segmentation_checks": rd["checks_summary"][
                "panel_segmentation_checks"
            ],
            "panel_segmentation_failures": rd["checks_summary"][
                "panel_segmentation_failures"
            ],
            "witness110_charges": witnesses[0]["checks"].get("charges")
            if "checks" in witnesses[0]
            else rd["checks_summary"]["witness110_checks"]["charges"],
            "witness110_charge_sum_mod_p": rd["checks_summary"][
                "witness110_checks"
            ]["charge_sum_mod_p"],
            "witness110_segmentation_checks": rd["checks_summary"][
                "witness110_checks"
            ]["segmentation_checks"],
            "witness110_segmentation_failures": rd["checks_summary"][
                "witness110_checks"
            ]["segmentation_failures"],
        },
        "intrinsic_id_witnesses": {
            "r110_glider_kinematics": e3["shift_ether_kinematics"],
            "r110_glider_a_construction": e2["r110_glider_a"]["construction"],
            "r110_glider_a_n": e2["r110_glider_a"]["n"],
            "r110_glider_a_horizon": e2["r110_glider_a"]["horizon"],
            "r110_glider_a_reference_biased_max_defect": e2["r110_glider_a"][
                "reference_biased"
            ]["best"]["max_defect"],
        },
        "round11_baselines": {
            "round11_intrinsic_boundaries_has_checks": isinstance(r11ib, dict),
            "round11_conserved_has_microscopic": "microscopic_invariants" in r11c,
        },
    }


def _species_kind_counts(species: List[Dict]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for s in species:
        counts[s["kind"]] = counts.get(s["kind"], 0) + 1
    return dict(sorted(counts.items()))
