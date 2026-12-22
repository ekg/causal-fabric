"""Deterministic driver for Round-14 lane B2 (``round14_reproduction``).

Runs the exact bounded reproduction/heredity search and constructions in
``core.py``, records Stage-A provenance hashes (parsed as data only), writes
``data/results.json`` and ``manifest.json``.

Run from repository root:

    python3 -m experiments.round14_reproduction.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
LANE = core.LANE
OWNER = core.OWNER
ROUND = core.ROUND
COMMAND = "python3 -m experiments.round14_reproduction.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round14_reproduction.py"

SOURCE_FILES = [
    "experiments/round14_reproduction/__init__.py",
    "experiments/round14_reproduction/core.py",
    "experiments/round14_reproduction/run_all.py",
    "experiments/round14_reproduction/notes.md",
    "experiments/round14_reproduction/claims.tsv",
    "tests/test_round14_reproduction.py",
]

STAGE_A_FILES = {
    "round14_org_formalism": "experiments/round14_org_formalism/data/results.json",
    "round14_org_discovery": "experiments/round14_org_discovery/data/results.json",
    "round14_panel_org": "experiments/round14_panel_org/data/results.json",
    "round14_bench": "experiments/round14_bench/data/results.json",
    "round14_competitive_org": "experiments/round14_competitive_org/data/results.json",
}

PRIOR_FILES = {
    "round13_closure_theory": "experiments/round13_closure_theory/data/results.json",
    "round12_cybernetic": "experiments/round12_cybernetic/data/results.json",
}

CAPS: Dict[str, Any] = {
    "panel_rules": list(core.PANEL),
    "templates": list(core.TEMPLATES),
    "template_max_span": core.TEMPLATE_MAX_SPAN,
    "mutation_relation": "single-cell toggle on the template support (add/remove/toggle one offset in [-1, span]); translation canonicalized; span <= 4",
    "mutation_max_span": core.MUTATION_MAX_SPAN,
    "gap_min": core.GAP_MIN,
    "line_n": core.LINE_N,
    "line_seed_anchor": core.LINE_SEED_ANCHOR,
    "line_horizon": core.HORIZON,
    "all256_line_n": core.ALL256_LINE_N,
    "all256_seed_anchor": core.ALL256_SEED_ANCHOR,
    "all256_horizon": core.ALL256_HORIZON,
    "ring_n": core.RING_N,
    "ring_horizon": core.RING_HORIZON,
    "conservation_ring_n_max": core.CONSERVATION_RING_N_MAX,
    "construct_n": core.CONSTRUCT_N,
    "construct_horizon": core.CONSTRUCT_HORIZON,
    "construct_mat_pairs": list(core.CONSTRUCT_MAT_PAIRS),
    "construct_states": 11,
    "construct_radius": 1,
    "min_generation_waves_required": 1,
    "viability_persistence_pmin": 1,
}

CONVENTIONS: Dict[str, str] = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "line": "cell i is bit i of an integer; cell 0 is leftmost; outside cells carry declared zero background bits",
    "ring": "cell i is bit i of an integer; cell 0 is leftmost; neighbours (i-1) mod N and (i+1) mod N",
    "template": "canonical support word: first and last symbol 1, internal zeros significant, span <= 4",
    "copy": "isolated occurrence of a template word flanked by background 0 on both sides",
    "separation": "two copies are separated iff supports are disjoint with at least gap_min=1 background cell between them",
    "exact_copy_configuration": "support equals the disjoint union of k>=1 separated isolated copies of one template and nothing else",
    "shift": "shift_s(w)[i] = w[(i - s) mod p]; pattern moves right for s > 0",
    "construct_ca": "declared 11-state radius-1 1D CA on an open width-24 line with blank (0) boundary; not an ECA",
    "exactness": "exact integer/Boolean/finite-set arithmetic and SHA-256 over deterministic ASCII; no floating point/RNG/wall clock",
}

DEFINITIONS: Dict[str, str] = {
    "duplication_copying": "from a single isolated parent copy of template T at t=0, the zero-background line trajectory reaches an exact_copy_configuration of the same T with k>=2 copies within horizon H.",
    "generation_wave": "an exact-copy event (t,k) whose k sets a new record maximum over earlier exact-copy events starting from k=1 at t=0; generation_count is the number of such record-maximum waves with k>=2.",
    "viability_reproductive": "a single isolated copy of the template type itself reaches an exact duplication (>=2 exact copies) within horizon H (offspring template is copy-competent).",
    "viability_persistent": "from a single copy of the template, an isolated occurrence of the template is present at every step t=1..p_min (p_min=1 declared; reported separately from reproductive viability).",
    "offspring_viable": "every assessed offspring copy is viable: ECA = variant type is copy-competent (and has a further reproduction wave); construct CA = fresh shell that constructs a further generation in the same trace.",
    "mutation_relation": "declared single-cell toggle on the template support: remove an occupied cell, or add/toggle one offset in [-1, span], then canonicalize by translation; result differs from parent and span <= 4.",
    "observable_trait": "declared exact readout phi(T) in {word, span, popcount} evaluated from the copy bits; variation counts only when phi(T) != phi(T').",
    "variation_introduced": "an allowed declared mutation T -> T' changes the declared observable trait (phi(T) != phi(T')).",
    "variation_inherited": "the variant run from a single T' copy reaches >=2 exact-copy waves of T' within H (one further reproduction wave beyond the first multi-copy wave), and all examined offspring copies measure phi(T').",
    "reproduce_with_heritable_variation": "SINGLE_PARENT and COPY and OFFSPRING_VIABLE and VARIATION_INTRODUCED and VARIATION_INHERITED, all within declared caps with exact direct simulation; in the construct CA additionally SELF_CONSTRUCTION_CLASS and MULTIPLE_VIABLE_COPIES are required.",
    "copy_only": "COPY and SINGLE_PARENT and not VARIATION_INTRODUCED: pure duplication/copying with no heritable variation declared or measured.",
    "copying_class": "offspring pattern is realized by CA propagation of the template on the declared background (ECA additive/splitting/copying); no separate environmental material species is consumed.",
    "self_construction_class": "offspring object is assembled from declared environmental material monomers (2 MAT cells per child in this construct), verified by exact provenance tags showing offspring cells derive from material cells rather than parent cells.",
    "cost_coordinates": "reported separately: configurations/rows generated, line/ring cell-steps (n*steps), template-occurrence scan cells, mutation-edge evaluations, offspring/copy checks, material monomers consumed, generations; no scalar complexity ranking.",
    "boundedness": "every search has declared finite caps (panel, templates, line/ring width, horizon, construct width/horizon); bounded scans never prove unbounded or asymptotic claims.",
}


# ---------------------------------------------------------------------------
# Provenance helpers
# ---------------------------------------------------------------------------


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _record_file(rel: str) -> Dict[str, Any]:
    path = ROOT / rel
    raw = path.read_bytes()
    return {
        "path": rel,
        "bytes": len(raw),
        "sha256": _sha256_bytes(raw),
        "data": json.loads(raw.decode("utf-8")),
    }


def load_stage_a_provenance() -> Dict[str, Any]:
    """Read merged Stage-A lane results as data and record hashes/consistency."""
    recs: Dict[str, Any] = {}
    loaded: Dict[str, Any] = {}
    for lane, rel in STAGE_A_FILES.items():
        rec = _record_file(rel)
        data = rec.pop("data")
        loaded[lane] = data
        recs[lane] = rec

    formalism = loaded["round14_org_formalism"]
    discovery = loaded["round14_org_discovery"]
    panel_org = loaded["round14_panel_org"]
    bench = loaded["round14_bench"]
    competitive = loaded["round14_competitive_org"]

    axiom_census = formalism.get("axiom_census", [])
    reproduce_axioms = [
        a
        for a in axiom_census
        if "reproduc" in str(a.get("role", "")).lower()
        and "herit" in str(a.get("statement", "")).lower()
    ]
    extracted = {
        "org_formalism": {
            "summary": formalism.get("summary", {}),
            "formalism_keys": sorted(formalism.get("formalism", {}).keys()),
            "predicate_names": formalism.get("formalism", {})
            .get("organizational_closure", {})
            .get("predicates", []),
            "reproduction_definition": (
                reproduce_axioms[0] if reproduce_axioms else {}
            ),
        },
        "org_discovery": {
            "summary": discovery.get("summary", {}),
            "negative_controls": discovery.get("summary", {}).get(
                "negative_controls", {}
            ),
        },
        "panel_org": {
            "panel": panel_org.get("panel", []),
            "counts": panel_org.get("counts", {}),
            "checks_summary": panel_org.get("checks_summary", {}),
        },
        "bench": {
            "panel": bench.get("panel", {}),
            "counts": bench.get("counts", {}),
            "checks_summary": bench.get("checks_summary", {}),
        },
        "competitive_org": {
            "summary": competitive.get("summary", {}),
            "reproduction_obstruction": competitive.get(
                "reproduction_obstruction", {}
            ),
            "negative_controls_keys": sorted(
                competitive.get("negative_controls", {}).keys()
            ),
        },
    }

    con = extracted["competitive_org"]["reproduction_obstruction"]
    self_repro = con.get("bounded_self_reproduction_search", {})
    consistency = {
        "panel_org_panel_matches_lane_panel": list(
            panel_org.get("panel", [])
        )
        == list(core.PANEL),
        "bench_required_panel_subset_of_lane_panel": set(
            bench.get("panel", {}).get("required", [])
        ).issubset(set(core.PANEL)),
        "formalism_reproduce_requires_heredity": bool(
            reproduce_axioms
            and "heritable"
            in (
                str(reproduce_axioms[0].get("role", ""))
                + " "
                + str(reproduce_axioms[0].get("statement", ""))
            ).lower()
        ),
        "competitive_org_self_produced_heritable_variation_found": self_repro.get(
            "self_produced_heritable_variation_found", None
        ),
        "competitive_org_two_copy_organization_found": self_repro.get(
            "two_copy_organization_found", None
        ),
        "discovery_negative_controls": discovery.get("summary", {}).get(
            "negative_controls", {}
        ),
        "competitive_org_rule0_rule255_controls": sorted(
            competitive.get("negative_controls", {}).keys()
        ),
        "panel_org_vacuous_rules": panel_org.get("counts", {}).get(
            "vacuous_rules", []
        ),
        "panel_org_organizationally_self_maintaining_candidate_rules": panel_org.get(
            "counts", {}
        ).get("organizationally_self_maintaining_candidate_rules", []),
    }
    return {
        "stage_a_files": recs,
        "extracted": extracted,
        "consistency": consistency,
    }


def load_prior_provenance(our_one_step: List[int]) -> Dict[str, Any]:
    """Read prior committed artifacts as data and record hashes/cross-checks."""
    recs: Dict[str, Any] = {}
    loaded: Dict[str, Any] = {}
    for name, rel in PRIOR_FILES.items():
        rec = _record_file(rel)
        data = rec.pop("data")
        loaded[name] = data
        recs[name] = rec
    r13 = loaded["round13_closure_theory"]
    r13_scan = r13.get("reproduction", {}).get(
        "eca_single_cell_duplication_scan", {}
    )
    r13_one_step = r13_scan.get("duplicating_rules", [])
    r12 = loaded["round12_cybernetic"]
    return {
        "prior_files": recs,
        "round13_closure_theory": {
            "one_step_duplicating_rules": r13_one_step,
            "one_step_count": len(r13_one_step),
            "matches_lane_one_step_scan": sorted(r13_one_step) == sorted(our_one_step),
            "eca_duplication_window_width": r13_scan.get("window_width"),
            "eca_duplication_rules_scanned": r13_scan.get("rules_scanned"),
        },
        "round12_cybernetic": {
            "keys": sorted(r12.keys()),
            "has_reproduction_keys": sorted(
                k for k in r12.keys() if "reprod" in k.lower()
            ),
        },
    }


# ---------------------------------------------------------------------------
# Checks harness
# ---------------------------------------------------------------------------


class Checks:
    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []

    def add(self, name: str, ok: bool, detail: Any = None) -> None:
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})

    def summary(self) -> Dict[str, Any]:
        failed = [c for c in self.items if not c["ok"]]
        return {
            "total": len(self.items),
            "passed": len(self.items) - len(failed),
            "failed": len(failed),
            "failures": failed,
            "all_passed": not failed,
        }


# ---------------------------------------------------------------------------
# Main results assembly
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, Any]:
    checks = Checks()

    # --- Stage-A / prior provenance -------------------------------------
    stage_a = load_stage_a_provenance()

    # --- ECA template scan ----------------------------------------------
    line_scan = core.scan_panel_templates()
    mutation_scan = core.scan_mutation_edges()
    all256 = core.scan_all256_single_cell()
    ring_scan = core.scan_ring_panel()

    # --- Conservation obstructions --------------------------------------
    conservation = {
        str(rule): core.check_rule_mass_conservation(rule)
        for rule in (170, 204, 184)
    }

    # --- All-256 prior cross-check --------------------------------------
    prior = load_prior_provenance(all256["one_step_duplicating_rules"])

    # --- Central ECA construction: Rule-90 copying + heritable variation
    eca_witness_none = core.evaluate_eca_reproduction(90, "11", None)
    eca_witness_hv = core.evaluate_eca_reproduction(90, "11", "111")
    eca_witness_span_alias = core.evaluate_eca_reproduction(
        90, "101", "111", trait="span"
    )
    eca_witness_word = core.evaluate_eca_reproduction(
        90, "101", "111", trait="word"
    )
    eca_witness_30 = core.evaluate_eca_reproduction(30, "11", None)
    eca_nonviable_54 = core.evaluate_eca_reproduction(54, "1", "11")
    eca_nonviable_30 = core.evaluate_eca_reproduction(30, "11", "1")
    eca_nonallowed_54 = core.evaluate_eca_reproduction(54, "1", "111")

    eca_hv = {
        "rule": 90,
        "copying_class": True,
        "parent_template": "11",
        "variant_template": "111",
        "mutation": "single-cell addition (offset 2) on template 11 -> 111",
        "trait_readout": "word (also span 2->3, popcount 2->3)",
        "parent_rows_trimmed_t0_to_14": core.line_trimmed_rows(90, "11"),
        "variant_rows_trimmed_t0_to_14": core.line_trimmed_rows(90, "111"),
        "parent_generations": eca_witness_hv["parent_analysis"]["record_maxima"],
        "variant_generations": eca_witness_hv["variant_analysis"]["record_maxima"],
        "parent_max_copies": eca_witness_hv["parent_analysis"]["max_copies"],
        "variant_max_copies": eca_witness_hv["variant_analysis"]["max_copies"],
        "parent_trajectory_sha256": eca_witness_hv["parent_analysis"]["hashes"][
            "rows_sha256"
        ],
        "variant_trajectory_sha256": eca_witness_hv["variant_analysis"]["hashes"][
            "rows_sha256"
        ],
        "criteria": {
            k: eca_witness_hv[k]
            for k in (
                "SINGLE_PARENT",
                "COPY",
                "OFFSPRING_VIABLE",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "REPRODUCE_HV",
                "COPY_ONLY",
                "classification",
                "generation_count",
                "offspring_copies_checked",
            )
        },
        "no_mutation_control": {
            k: eca_witness_none[k]
            for k in ("COPY", "REPRODUCE_HV", "COPY_ONLY", "classification")
        },
        "reference_to_standard_readout": {
            "trait_word": {
                k: eca_witness_word[k]
                for k in ("trait_parent", "trait_variant", "REPRODUCE_HV")
            },
            "trait_span": {
                k: eca_witness_span_alias[k]
                for k in (
                    "trait_parent",
                    "trait_variant",
                    "VARIATION_INTRODUCED",
                    "REPRODUCE_HV",
                )
            },
        },
        "note": "copying-class bounded construction only: mutation is declared/exogenous (applied to the initial template), Rule 90 linearity makes every finite template copy-competent with no differential viability or selection, and no sum-of-ones conservation holds (non-conservative).",
    }

    eca_negative_controls = {
        "pure_duplication_no_variation_rule90": {
            k: eca_witness_none[k]
            for k in ("COPY", "VARIATION_INTRODUCED", "REPRODUCE_HV", "COPY_ONLY")
        },
        "pure_duplication_no_variation_rule30": {
            k: eca_witness_30[k]
            for k in ("COPY", "VARIATION_INTRODUCED", "REPRODUCE_HV", "COPY_ONLY")
        },
        "nonviable_offspring_rule54_1_to_11": {
            k: eca_nonviable_54[k]
            for k in (
                "mutation_allowed",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "OFFSPRING_VIABLE",
                "REPRODUCE_HV",
            )
        },
        "nonviable_offspring_rule30_11_to_1": {
            k: eca_nonviable_30[k]
            for k in (
                "mutation_allowed",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "OFFSPRING_VIABLE",
                "REPRODUCE_HV",
            )
        },
        "non_allowed_multi_cell_change_rule54_1_to_111": {
            k: eca_nonallowed_54[k]
            for k in (
                "mutation_allowed",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "OFFSPRING_VIABLE",
                "REPRODUCE_HV",
            )
        },
        "type_transduction_rule54_11_to_1": core.eca_type_transduction_witness(),
        "vacuity_controls": core.vacuity_controls(),
    }

    # --- Construct CA ----------------------------------------------------
    construct_base0 = core.evaluate_construct_reproduction(0)
    construct_hv = core.evaluate_construct_reproduction(1)
    construct_inherit_off = core.evaluate_construct_reproduction(
        1, mode="inherit_off"
    )
    construct_sterile = core.evaluate_construct_reproduction(
        1, mode="sterile_child"
    )
    construct_no_material = core.construct_witness(0, mat_pairs=())
    construct_single_material = core.construct_witness(0, materials=(6,))
    construct_mutation = core.construct_mutation_single_cell_check()

    construct_section = {
        "construct": "declared 11-state radius-1 1D self-construction CA (non-ECA)",
        "states": {str(k): v for k, v in core.CB_STATE_NAMES.items()},
        "object": "fresh builder [A_p, B_fresh], p in {0,1} heritable program bit; shell transcribes p and emits pointer P_p; pointers convert two consecutive environmental MAT monomers into a fresh child object",
        "caps": {
            "n": core.CONSTRUCT_N,
            "horizon": core.CONSTRUCT_HORIZON,
            "mat_pairs": list(core.CONSTRUCT_MAT_PAIRS),
            "states": 11,
            "radius": 1,
        },
        "base_program_0": {
            k: construct_base0[k]
            for k in (
                "COPY",
                "MULTIPLE_VIABLE_COPIES",
                "SELF_CONSTRUCTION_CLASS",
                "OFFSPRING_VIABLE",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "REPRODUCE_HV",
                "COPY_ONLY",
                "generation_count",
                "classification",
            )
        },
        "base_program_0_run": construct_base0["run"],
        "heritable_variation_program_1": {
            k: construct_hv[k]
            for k in (
                "COPY",
                "MULTIPLE_VIABLE_COPIES",
                "SELF_CONSTRUCTION_CLASS",
                "OFFSPRING_VIABLE",
                "VARIATION_INTRODUCED",
                "VARIATION_INHERITED",
                "REPRODUCE_HV",
                "COPY_ONLY",
                "generation_count",
                "classification",
                "trait_parent",
                "trait_offspring",
            )
        },
        "heritable_variation_run": construct_hv["run"],
        "mutation": construct_mutation,
        "negative_controls": {
            "inherit_off_program_1": {
                k: construct_inherit_off[k]
                for k in (
                    "COPY",
                    "VARIATION_INTRODUCED",
                    "VARIATION_INHERITED",
                    "OFFSPRING_VIABLE",
                    "REPRODUCE_HV",
                    "classification",
                )
            },
            "inherit_off_run_births": construct_inherit_off["run"]["births"],
            "sterile_child_program_1": {
                k: construct_sterile[k]
                for k in (
                    "COPY",
                    "MULTIPLE_VIABLE_COPIES",
                    "VARIATION_INTRODUCED",
                    "VARIATION_INHERITED",
                    "OFFSPRING_VIABLE",
                    "REPRODUCE_HV",
                    "classification",
                )
            },
            "sterile_child_run_births": construct_sterile["run"]["births"],
            "no_material": {
                "birth_count": construct_no_material["birth_count"],
                "max_concurrent_fresh_objects": construct_no_material[
                    "max_concurrent_fresh_objects"
                ],
                "final_word": construct_no_material["final_word"],
                "rows_sha256": construct_no_material["rows_sha256"],
            },
            "single_material": {
                "birth_count": construct_single_material["birth_count"],
                "max_concurrent_fresh_objects": construct_single_material[
                    "max_concurrent_fresh_objects"
                ],
                "final_word": construct_single_material["final_word"],
                "rows_sha256": construct_single_material["rows_sha256"],
            },
        },
    }

    # --- Readout aliasing / gauge ---------------------------------------
    readout = core.readout_aliasing_witnesses()
    readout["eca_mutation_readout_aliasing"] = core.eca_mutation_readout_aliasing()
    readout["eca_in_situ_mutation"] = core.eca_in_situ_mutation_witness()
    readout["translation_commutation"] = core.translation_commutation_check()

    # --- Cost accounting -------------------------------------------------
    eca_offspring_checks = int(eca_witness_hv["offspring_copies_checked"]) + int(
        eca_witness_word["offspring_copies_checked"]
    )
    construct_offspring_checks = (
        construct_base0["run"]["birth_count"]
        + construct_hv["run"]["birth_count"]
        + construct_inherit_off["run"]["birth_count"]
        + construct_sterile["run"]["birth_count"]
    )
    cost = {
        "eca_template_scan": line_scan["totals"],
        "eca_mutation_scan": mutation_scan["totals"],
        "all256_single_cell_scan": all256["totals"],
        "eca_ring_scan": ring_scan["totals"],
        "conservation_ring_states_checked": sum(
            c["states_checked"] for c in conservation.values()
        ),
        "construct_witness_runs": 6,
        "construct_steps": 6 * core.CONSTRUCT_HORIZON,
        "construct_cell_steps": 6 * core.CONSTRUCT_HORIZON * core.CONSTRUCT_N,
        "construct_provenance_colored_runs": 6,
        "construct_cost_scope": "costs count the 6 stored reported construct trajectories (base0, program1, inherit_off, sterile_child, no_material, single_material); internal baseline/determinism recomputations are excluded",
        "construct_colored_provenance_cell_steps": 6
        * core.CONSTRUCT_HORIZON
        * core.CONSTRUCT_N,
        "construct_material_monomers_consumed": (
            construct_base0["run"]["material_consumed"]
            + construct_hv["run"]["material_consumed"]
            + construct_inherit_off["run"]["material_consumed"]
            + construct_sterile["run"]["material_consumed"]
        ),
        "offspring_copy_checks": {
            "eca_central_witnesses": eca_offspring_checks,
            "construct_births": construct_offspring_checks,
        },
        "template_occurrence_scans": {
            "line_isolated_and_exact_scans": line_scan["totals"][
                "positions_scanned"
            ],
        },
    }

    # --- Checks ----------------------------------------------------------
    checks.add(
        "stage_a.five_files_hashed",
        len(stage_a["stage_a_files"]) == 5
        and all(len(v["sha256"]) == 64 for v in stage_a["stage_a_files"].values()),
        stage_a["stage_a_files"],
    )
    checks.add(
        "stage_a.panel_matches",
        stage_a["consistency"]["panel_org_panel_matches_lane_panel"],
        stage_a["consistency"],
    )
    checks.add(
        "stage_a.formalism_requires_heredity",
        stage_a["consistency"]["formalism_reproduce_requires_heredity"],
        stage_a["extracted"]["org_formalism"]["reproduction_definition"],
    )
    checks.add(
        "stage_a.competitive_org_no_self_produced_heredity",
        stage_a["consistency"][
            "competitive_org_self_produced_heritable_variation_found"
        ]
        is False,
        stage_a["consistency"],
    )
    checks.add(
        "prior.round13_one_step_scan_matches",
        prior["round13_closure_theory"]["matches_lane_one_step_scan"],
        prior["round13_closure_theory"],
    )
    checks.add(
        "all256.one_step_count_16",
        all256["one_step_count"] == 16,
        all256["one_step_duplicating_rules"],
    )
    checks.add(
        "all256.ever_count_56",
        all256["ever_exact_duplication_count"] == 56,
        all256["ever_exact_duplication_count"],
    )
    checks.add(
        "all256.multi_wave_count_46",
        all256["multi_wave_count"] == 46,
        all256["multi_wave_count"],
    )
    checks.add(
        "all256.rule30_not_ever_22_54_ever",
        30 not in all256["ever_exact_duplication_rules"]
        and 22 in all256["ever_exact_duplication_rules"]
        and 54 in all256["ever_exact_duplication_rules"],
        all256["ever_exact_duplication_rules"][:10],
    )

    # Panel scan checks.
    p90 = line_scan["per_rule"]["90"]
    checks.add(
        "panel.rule90_all_8_templates_copy_competent",
        p90["copy_competent_count"] == 8,
        p90["copy_competent_templates"],
    )
    checks.add(
        "panel.rule60_all_8_copy_competent",
        line_scan["per_rule"]["60"]["copy_competent_count"] == 8,
    )
    checks.add(
        "panel.rule102_all_8_copy_competent",
        line_scan["per_rule"]["102"]["copy_competent_count"] == 8,
    )
    checks.add(
        "panel.rule54_copy_competent_1_111",
        line_scan["per_rule"]["54"]["copy_competent_templates"] == ["1", "111"],
    )
    checks.add(
        "panel.rule22_copy_competent_1_111",
        line_scan["per_rule"]["22"]["copy_competent_templates"] == ["1", "111"],
    )
    checks.add(
        "panel.rule30_copy_competent_11_only",
        line_scan["per_rule"]["30"]["copy_competent_templates"] == ["11"],
    )
    for rule in (110, 184, 45, 0, 255, 170, 204):
        checks.add(
            f"panel.rule{rule}_no_copy_competent_template",
            line_scan["per_rule"][str(rule)]["copy_competent_count"] == 0,
            line_scan["per_rule"][str(rule)]["copy_competent_templates"],
        )
    checks.add(
        "panel.all_single_parent_at_t0",
        all(
            line_scan["per_rule"][str(r)]["templates"][w]["single_parent_at_t0"]
            for r in core.PANEL
            for w in core.TEMPLATES
        ),
    )
    checks.add(
        "panel.all_light_cones_inside_window",
        all(
            line_scan["per_rule"][str(r)]["templates"][w][
                "light_cone_inside_window"
            ]
            for r in core.PANEL
            for w in core.TEMPLATES
        ),
    )
    checks.add(
        "panel.totals_line_runs",
        line_scan["totals"]["line_runs"] == 13 * 8
        and line_scan["totals"]["line_cell_steps"] == 13 * 8 * 14 * 48,
        line_scan["totals"],
    )

    # Rule-90 central construction checks.
    a11 = line_scan["per_rule"]["90"]["templates"]["11"]
    a111 = line_scan["per_rule"]["90"]["templates"]["111"]
    checks.add(
        "rule90.11_record_maxima_2_4_8",
        [(e["t"], e["k"]) for e in a11["record_maxima"]]
        == [(2, 2), (6, 4), (14, 8)],
        a11["record_maxima"],
    )
    checks.add(
        "rule90.111_record_maxima_2_4_8",
        [(e["t"], e["k"]) for e in a111["record_maxima"]]
        == [(2, 2), (6, 4), (14, 8)],
        a111["record_maxima"],
    )
    checks.add(
        "rule90.11_anchors_t14_spacing4",
        a11["record_maxima"][-1]["anchors_relative"]
        == [-14, -10, -6, -2, 2, 6, 10, 14],
        a11["record_maxima"][-1],
    )
    checks.add(
        "rule90.11_persists_isolated_p1_false",
        a11["persists_isolated_p1"] is False,
        a11["isolated_counts"][:3],
    )
    checks.add(
        "rule90.template1_persists_isolated_p1_true",
        line_scan["per_rule"]["90"]["templates"]["1"]["persists_isolated_p1"]
        is True,
    )
    checks.add(
        "rule90.11_copy_only_no_mutation",
        eca_witness_none["COPY_ONLY"]
        and eca_witness_none["REPRODUCE_HV"] is False,
        eca_witness_none["classification"],
    )
    checks.add(
        "rule90.11_to_111_reproduce_hv",
        eca_witness_hv["REPRODUCE_HV"]
        and eca_witness_hv["VARIATION_INTRODUCED"]
        and eca_witness_hv["VARIATION_INHERITED"]
        and eca_witness_hv["OFFSPRING_VIABLE"]
        and eca_witness_hv["COPY"]
        and eca_witness_hv["SINGLE_PARENT"],
        eca_hv["criteria"],
    )
    checks.add(
        "rule90.11_to_111_three_generation_waves",
        eca_witness_hv["generation_count"] == 3
        and eca_witness_hv["variant_wave_count"] == 3,
        eca_witness_hv["generation_count"],
    )
    checks.add(
        "rule90.11_to_111_offspring_checks_14",
        eca_witness_hv["offspring_copies_checked"] == 14,
        eca_witness_hv["offspring_copies_checked"],
    )
    checks.add(
        "rule90.101_to_111_word_and_popcount_detect",
        core.evaluate_eca_reproduction(90, "101", "111", trait="word")[
            "REPRODUCE_HV"
        ]
        and core.evaluate_eca_reproduction(90, "101", "111", trait="popcount")[
            "REPRODUCE_HV"
        ],
    )
    checks.add(
        "rule90.101_to_111_span_readout_misses_variation",
        eca_witness_span_alias["VARIATION_INTRODUCED"] is False
        and eca_witness_span_alias["REPRODUCE_HV"] is False,
        eca_witness_span_alias["classification"],
    )
    checks.add(
        "rule90.copies_are_exact_no_debris",
        all(
            ev["row_popcount"] == ev["k"] * 2
            for ev in a11["exact_copy_events"]
        ),
        [(ev["t"], ev["k"], ev["row_popcount"]) for ev in a11["exact_copy_events"]],
    )

    # Rule 54 / 22 / 30 checks.
    a54 = line_scan["per_rule"]["54"]["templates"]["1"]
    checks.add(
        "rule54.template1_linear_waves_2_to_8",
        [e["k"] for e in a54["record_maxima"]] == [2, 3, 4, 5, 6, 7, 8]
        and [e["t"] for e in a54["record_maxima"]] == [2, 4, 6, 8, 10, 12, 14],
        a54["record_maxima"],
    )
    a22 = line_scan["per_rule"]["22"]["templates"]["1"]
    checks.add(
        "rule22.template1_waves_2_4_8",
        [(e["t"], e["k"]) for e in a22["record_maxima"]]
        == [(2, 2), (6, 4), (14, 8)],
        a22["record_maxima"],
    )
    a30 = line_scan["per_rule"]["30"]["templates"]["11"]
    checks.add(
        "rule30.template11_single_wave_t2",
        [(e["t"], e["k"]) for e in a30["record_maxima"]] == [(2, 2)]
        and a30["max_copies"] == 2,
        a30["record_maxima"],
    )
    checks.add(
        "rule54.no_heritable_single_cell_edge",
        mutation_scan["per_rule"]["54"]["heritable_edge_count"] == 0
        and mutation_scan["per_rule"]["54"]["both_copy_edge_count"] == 0,
        mutation_scan["per_rule"]["54"],
    )
    checks.add(
        "rule22.no_heritable_single_cell_edge",
        mutation_scan["per_rule"]["22"]["heritable_edge_count"] == 0,
    )
    checks.add(
        "rule30.no_heritable_single_cell_edge",
        mutation_scan["per_rule"]["30"]["heritable_edge_count"] == 0,
    )
    checks.add(
        "rule90.all_24_mutation_edges_heritable",
        mutation_scan["per_rule"]["90"]["heritable_edge_count"] == 24
        and mutation_scan["per_rule"]["90"]["both_copy_edge_count"] == 24,
        mutation_scan["per_rule"]["90"]["heritable_edge_count"],
    )
    checks.add(
        "rule60.heritable_edges_13",
        mutation_scan["per_rule"]["60"]["heritable_edge_count"] == 13,
        mutation_scan["per_rule"]["60"]["heritable_edge_count"],
    )
    checks.add(
        "rule102.heritable_edges_13",
        mutation_scan["per_rule"]["102"]["heritable_edge_count"] == 13,
    )
    checks.add(
        "mutation.declared_edges_24_evaluations_312",
        mutation_scan["declared_edge_count"] == 24
        and mutation_scan["totals"]["mutation_edge_evaluations"] == 312,
        mutation_scan["totals"],
    )
    checks.add(
        "negative.rule54_1_to_11_nonviable",
        eca_nonviable_54["REPRODUCE_HV"] is False
        and eca_nonviable_54["OFFSPRING_VIABLE"] is False,
    )
    checks.add(
        "negative.rule30_11_to_1_nonviable",
        eca_nonviable_30["REPRODUCE_HV"] is False
        and eca_nonviable_30["OFFSPRING_VIABLE"] is False,
    )
    checks.add(
        "negative.rule54_1_to_111_mutation_not_allowed",
        eca_nonallowed_54["mutation_allowed"] is False
        and eca_nonallowed_54["VARIATION_INTRODUCED"] is False
        and eca_nonallowed_54["REPRODUCE_HV"] is False,
    )
    checks.add(
        "negative.rule54_11_type_transduction",
        eca_negative_controls["type_transduction_rule54_11_to_1"][
            "variation_inherited"
        ]
        is False
        and eca_negative_controls["type_transduction_rule54_11_to_1"][
            "t1_exact_offspring_copies"
        ]
        == 2,
    )
    checks.add(
        "negative.rule0_vacuous",
        eca_negative_controls["vacuity_controls"]["rule0"]["vacuous_no_copy"],
    )
    checks.add(
        "negative.rule255_vacuous",
        eca_negative_controls["vacuity_controls"]["rule255"]["vacuous_no_copy"],
    )
    checks.add(
        "negative.rule30_copy_only",
        eca_negative_controls["vacuity_controls"]["rule30"][
            "template_11_COPY_ONLY"
        ]
        and not eca_negative_controls["vacuity_controls"]["rule30"][
            "template_11_REPRODUCE_HV"
        ],
    )
    checks.add(
        "negative.rule90_no_mutation_copy_only",
        eca_negative_controls["vacuity_controls"]["rule90"][
            "no_mutation_COPY_ONLY"
        ]
        and not eca_negative_controls["vacuity_controls"]["rule90"][
            "no_mutation_REPRODUCE_HV"
        ],
    )

    # Conservation obstruction checks.
    for rule in (170, 204, 184):
        c = conservation[str(rule)]
        checks.add(
            f"conservation.rule{rule}_ones_conserved_all_rings_1_to_10",
            c["conserves_ones"] and c["states_checked"] == 2046,
            c,
        )
    checks.add(
        "conservation.local_identities_exact",
        conservation["184"]["local_identity_184"]
        and conservation["170"]["local_identity_170"]
        and conservation["204"]["local_identity_204"],
    )

    # Ring scan checks.
    checks.add(
        "ring.translation_invariance_all",
        all(
            ring_scan["per_rule"][str(r)]["templates"][w]["translation_invariant"]
            for r in core.PANEL
            for w in core.TEMPLATES
        ),
    )
    checks.add(
        "ring.rule90_template1_zero_row_at_t8",
        8 in ring_scan["per_rule"]["90"]["templates"]["1"]["zero_row_times"],
        ring_scan["per_rule"]["90"]["templates"]["1"]["zero_row_times"],
    )
    checks.add(
        "ring.rule22_template1_zero_row_at_t8",
        8 in ring_scan["per_rule"]["22"]["templates"]["1"]["zero_row_times"],
    )
    checks.add(
        "ring.rule30_1111_artifact_copy_event",
        ring_scan["per_rule"]["30"]["templates"]["1111"]["ring_copy_competent"]
        is True
        and line_scan["per_rule"]["30"]["templates"]["1111"]["copy_competent"]
        is False,
        ring_scan["per_rule"]["30"]["templates"]["1111"]["first_events"],
    )
    checks.add(
        "ring.totals_runs",
        ring_scan["totals"]["ring_runs"] == 13 * 8 * 16,
        ring_scan["totals"],
    )

    # Readout / gauge checks.
    r255 = readout["rule255_coarse_vs_isolated"]
    checks.add(
        "readout.rule255_coarse_alias",
        r255["coarse_readout_counts_copies"] is True
        and r255["isolated_occurrences_of_1"] == 0
        and r255["exact_decomposition_of_1"] == [False, []],
        r255,
    )
    r90ov = readout["rule90_overlapping_vs_isolated"]
    checks.add(
        "readout.rule90_overlapping_vs_isolated",
        r90ov["t1_overlapping_occurrences"] == 3
        and r90ov["t1_isolated_occurrences"] == 0
        and r90ov["t1_exact_decomposition"] == [False, []],
        r90ov,
    )
    win = readout["rule90_observation_window"]
    checks.add(
        "readout.window_truncation_false_negative",
        win["full_window_t1_copies"] == 2 and win["truncated_t1_copies"] == 1,
        win,
    )
    capw = readout["ring_size_cap_sensitivity"]
    checks.add(
        "readout.ring_cap_cancellation",
        capw["line_copy_counts_t1_to_14"][7] == 2
        and capw["ring16_copy_counts_t1_to_14"][7] == 0,
        capw,
    )
    checks.add(
        "readout.eca_mutation_readout_aliasing",
        readout["eca_mutation_readout_aliasing"]["span"]["VARIATION_INTRODUCED"]
        is False
        and readout["eca_mutation_readout_aliasing"]["word"]["REPRODUCE_HV"]
        is True,
        readout["eca_mutation_readout_aliasing"],
    )
    inst = readout["eca_in_situ_mutation"]
    checks.add(
        "readout.in_situ_mutation_interference_observed",
        inst["t2_exact_decomposition_parent_type"] is True
        and inst["mutated_decomposes_as_parent_type_t0"] is False
        and inst["mutated_decomposes_as_parent_type_t2"] is False,
        inst,
    )
    comm = readout["translation_commutation"]
    checks.add(
        "readout.translation_commutes_900_checks",
        comm["translation_commutes"] is True and comm["checks"] == 900,
        comm,
    )

    # Construct CA checks.
    b0 = construct_base0["run"]
    bhv = construct_hv["run"]
    checks.add(
        "construct.base0_three_births_t7_t13_t19",
        b0["birth_times"] == [7, 13, 19]
        and b0["birth_anchors"] == [6, 11, 16]
        and b0["birth_programs"] == [0, 0, 0],
        b0["births"],
    )
    checks.add(
        "construct.base0_material_consumption_6_two_per_offspring",
        b0["material_count_initial"] == 6
        and b0["material_count_final"] == 0
        and b0["material_consumed"] == 6
        and b0["materials_per_offspring"] == 2,
        {
            "initial": b0["material_count_initial"],
            "final": b0["material_count_final"],
            "per": b0["materials_per_offspring"],
        },
    )
    checks.add(
        "construct.base0_provenance_material_origin",
        b0["provenance"]["projection_matches_base"] is True
        and b0["provenance"]["offspring_cells_descend_from_material"] is True
        and b0["provenance"]["offspring_core_tags"] == [1, 1, 1]
        and b0["provenance"]["offspring_shell_tags"] == [1, 1, 1]
        and b0["provenance"]["parent_residue_tags_final"] == [0, 0],
        b0["provenance"],
    )
    checks.add(
        "construct.base0_copy_only_no_variation",
        construct_base0["COPY"]
        and construct_base0["MULTIPLE_VIABLE_COPIES"]
        and construct_base0["SELF_CONSTRUCTION_CLASS"]
        and construct_base0["OFFSPRING_VIABLE"]
        and construct_base0["COPY_ONLY"]
        and not construct_base0["VARIATION_INTRODUCED"]
        and not construct_base0["REPRODUCE_HV"],
        construct_base0["classification"],
    )
    checks.add(
        "construct.hv_program1_reproduce_hv_true",
        construct_hv["REPRODUCE_HV"]
        and construct_hv["COPY"]
        and construct_hv["MULTIPLE_VIABLE_COPIES"]
        and construct_hv["SELF_CONSTRUCTION_CLASS"]
        and construct_hv["OFFSPRING_VIABLE"]
        and construct_hv["VARIATION_INTRODUCED"]
        and construct_hv["VARIATION_INHERITED"]
        and construct_hv["generation_count"] == 3,
        construct_hv["classification"],
    )
    checks.add(
        "construct.program1_births_all_program1",
        bhv["birth_programs"] == [1, 1, 1]
        and bhv["birth_times"] == [7, 13, 19]
        and bhv["birth_anchors"] == [6, 11, 16],
        bhv["births"],
    )
    checks.add(
        "construct.mutation_single_cell_A0_to_A1",
        construct_mutation["single_cell"] is True
        and construct_mutation["positions"] == [0],
        construct_mutation,
    )
    checks.add(
        "construct.inherit_off_variation_not_transmitted",
        construct_inherit_off["VARIATION_INTRODUCED"] is True
        and construct_inherit_off["VARIATION_INHERITED"] is False
        and construct_inherit_off["REPRODUCE_HV"] is False
        and construct_inherit_off["run"]["birth_programs"] == [0, 0, 0],
        construct_inherit_off["classification"],
    )
    checks.add(
        "construct.sterile_child_nonviable",
        construct_sterile["OFFSPRING_VIABLE"] is False
        and construct_sterile["REPRODUCE_HV"] is False
        and construct_sterile["run"]["birth_count"] == 1
        and construct_sterile["run"]["birth_shells"] == ["B0_spent"],
        construct_sterile["classification"],
    )
    checks.add(
        "construct.no_material_no_offspring",
        construct_no_material["birth_count"] == 0
        and construct_no_material["max_concurrent_fresh_objects"] == 1,
        construct_no_material["final_word"],
    )
    checks.add(
        "construct.single_material_stalls_no_offspring",
        construct_single_material["birth_count"] == 0
        and construct_single_material["max_concurrent_fresh_objects"] == 1,
        construct_single_material["final_word"],
    )
    checks.add(
        "construct.base0_max_concurrent_fresh_objects_3",
        b0["max_concurrent_fresh_objects"] == 3,
        b0["max_concurrent_fresh_objects"],
    )
    checks.add(
        "construct.rows_hash_deterministic_shape",
        len(b0["rows_word"]) == core.CONSTRUCT_HORIZON + 1
        and all(len(r) == core.CONSTRUCT_N for r in b0["rows_word"]),
        b0["rows_sha256"],
    )

    # Determinism re-run checks.
    re_line = core.analyze_template_line(90, "11")
    checks.add(
        "determinism.rule90_11_rerun_sha_matches",
        re_line["hashes"]["rows_sha256"] == a11["hashes"]["rows_sha256"],
        re_line["hashes"]["rows_sha256"],
    )
    re_construct = core.construct_witness(1)
    checks.add(
        "determinism.construct_program1_rerun_sha_matches",
        re_construct["rows_sha256"] == bhv["rows_sha256"],
        re_construct["rows_sha256"],
    )
    re_scan = core.analyze_template_line(54, "1")
    checks.add(
        "determinism.rule54_1_rerun_sha_matches",
        re_scan["hashes"]["rows_sha256"] == a54["hashes"]["rows_sha256"],
    )

    check_summary = checks.summary()
    if not check_summary["all_passed"]:
        raise RuntimeError(f"internal checks failed: {check_summary['failures']}")

    counts = {
        "panel_rules": len(core.PANEL),
        "templates": len(core.TEMPLATES),
        "declared_mutation_edges": mutation_scan["declared_edge_count"],
        "rule_template_pairs_line": line_scan["totals"]["line_runs"],
        "copy_competent_pairs_line": line_scan["totals"][
            "copy_competent_pairs"
        ],
        "rule_template_pairs_ring": ring_scan["totals"]["ring_runs"],
        "ring_copy_competent_pairs": ring_scan["totals"][
            "ring_copy_competent_pairs"
        ],
        "mutation_edge_evaluations": mutation_scan["totals"][
            "mutation_edge_evaluations"
        ],
        "reproduce_hv_edges": mutation_scan["totals"]["reproduce_hv_edges"],
        "all256_one_step_duplicating_rules": all256["one_step_count"],
        "all256_ever_exact_duplication_rules": all256[
            "ever_exact_duplication_count"
        ],
        "all256_multi_wave_rules": all256["multi_wave_count"],
        "conservation_ring_states_checked": cost[
            "conservation_ring_states_checked"
        ],
        "construct_births_base0": b0["birth_count"],
        "construct_births_program1": bhv["birth_count"],
        "construct_generations": construct_hv["generation_count"],
        "construct_materials_per_offspring": b0["materials_per_offspring"],
        "checks_total": check_summary["total"],
        "checks_failed": check_summary["failed"],
    }

    summary = {
        "primary_eca_copying_rule": 90,
        "primary_eca_hv_construction": "Rule 90 template 11 -> 111 single-cell addition; exact waves 2,4,8 copies at t=2,6,14 in both lineages; copying-class only (exogenous mutation, no differential viability)",
        "primary_self_construction_construct": "declared 11-state radius-1 CA: program-1 parent builds program-1 children at anchors 6,11,16 times 7,13,19 from 2 MAT monomers each (6 total); offspring cells provenance-tagged material-origin; 3 generations; self-construction-class REPRODUCE_HV true",
        "eca_copy_competent_templates_by_rule": {
            str(r): line_scan["per_rule"][str(r)]["copy_competent_templates"]
            for r in core.PANEL
        },
        "eca_obstruction_rules_no_copy": [
            r
            for r in core.PANEL
            if line_scan["per_rule"][str(r)]["copy_competent_count"] == 0
        ],
        "mutation_heritable_edges_by_rule": {
            str(r): mutation_scan["per_rule"][str(r)]["heritable_edge_count"]
            for r in core.PANEL
        },
        "conservation_obstruction_rules": [170, 204, 184],
        "vacuity_rules": [0, 255],
        "eca_negative_control_entries": len(eca_negative_controls),
        "construct_negative_control_entries": len(construct_section["negative_controls"]),
        "readout_aliasing_entry_count": len(
            [k for k in readout.keys() if k not in ("translation_commutation",)]
        ),
        "checks": check_summary,
    }

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": "exact integer/Boolean/finite-set arithmetic and SHA-256 over deterministic ASCII; direct microscopic CA simulation; no floating point, RNG, wall clock or unordered iteration",
        "status_labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "definitions": DEFINITIONS,
        "panel": list(core.PANEL),
        "templates": list(core.TEMPLATES),
        "stage_a_provenance": stage_a,
        "prior_provenance": prior,
        "eca_template_scan": line_scan,
        "eca_mutation_scan": mutation_scan,
        "eca_all256_single_cell_scan": all256,
        "eca_ring_scan": ring_scan,
        "eca_conservation": conservation,
        "eca_heritable_variation_witness": eca_hv,
        "eca_negative_controls": eca_negative_controls,
        "construct": construct_section,
        "readout_aliasing": readout,
        "cost_accounting": cost,
        "counts": counts,
        "checks": check_summary,
        "summary": summary,
        "limitations": [
            "All results are bounded by the declared caps (13-rule panel, 8 templates span<=4, open line n=48 horizon 14, ring n=16 horizon 14, construct n=24 horizon 20); bounded scans never prove unbounded or asymptotic claims.",
            "The Rule-90 heritable-variation witness is copying-class only: the mutation is declared and applied to the template before evolution (exogenous), not generated endogenously by the organization; Rule-90 linearity makes all 8 templates copy-competent, so there is no differential viability or selection, and no sum-of-ones conservation.",
            "In-situ mutation of one copy inside an additive multi-copy wave produces XOR interference (recorded); isolated-copy/template mutation and translation-gauge continuation are declared protocols, not claimed to be physically free.",
            "The 11-state constructor CA is a declared non-ECA construct within caps, not an elementary CA result and not an actual-life or biological-agency claim; its self-construction is a bounded finite witness, not an unbounded replicator theorem.",
            "ECA zero-background reads for Rules 110/45 are not their working ether backgrounds (Rule 110 period-14 ether lies outside the declared background caps of this lane and was studied in prior rounds); the Rule-110 zero-copy result is a bounded zero-background statement only.",
            "Ring N=16 scans show cap/wrap artifacts (Rule 90/22/60/102 all-zero cancellation, Rule 30 1111 ring-only event); ring and line results are reported separately, not conflated.",
            "Trait readout, template vocabulary, mutation relation, separation gap and observation window are declared gauges; changing them can change COPY/REPRODUCE_HV verdicts (aliasing witnesses recorded).",
        ],
        "next_step": "Expose these exact criteria (COPY / VARIATION_INTRODUCED / VARIATION_INHERITED / OFFSPRING_VIABLE / SELF_CONSTRUCTION_CLASS / REPRODUCE_HV with caps, gauges and costs) to Stage-C adversarial replication and to the parent report, keeping copying-class (Rule 90, 60, 102), splitting-class (Rule 54, 22), isolated-block (Rule 30) and declared self-construction (11-state construct) clearly separated; no unbounded ECA self-reproduction claim is warranted by these bounded scans.",
    }
    return results


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    raw = (json.dumps(results, indent=1, sort_keys=True) + "\n").encode("utf-8")
    results_path.write_bytes(raw)
    sources: Dict[str, str] = {}
    missing: List[str] = []
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            sources[rel] = core.sha256_file(path)
        else:
            missing.append(rel)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": _sha256_bytes(raw),
        "results_bytes": len(raw),
        "source_sha256": sources,
        "missing_source_files": missing,
        "parameters": CAPS,
        "counts": results["counts"],
        "checks_summary": results["checks"],
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {
        "results_sha256": manifest["results_sha256"],
        "results_bytes": len(raw),
        "missing_source_files": missing,
        "checks_total": results["checks"]["total"],
        "checks_failed": results["checks"]["failed"],
    }


if __name__ == "__main__":
    print(json.dumps(write_outputs(), sort_keys=True))
