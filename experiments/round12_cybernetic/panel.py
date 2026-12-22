"""Panel classification and representation-dependence witnesses.

Applies the closure criteria to the declared ECA panel
(``110, 54, 184, 30, 45, 22, 90, 0, 255``) plus the identity-rule witness
(``204``), separates intrinsic (symmetry-invariant / proved) statements from
representation-dependent ones (caps, background, discovery procedure,
equivalence relation, objective), and records an explicit witness for every
dependence claimed.

All evidence is exact Boolean/integer rational arithmetic bounded by the caps
in ``core.CAPS``; no floating point, no randomness.
"""

from __future__ import annotations

import json
import os
from typing import Dict, List, Optional, Sequence

from . import core, criteria, discovery, suffcheck

CLOSURE_MODEL_RESULTS = "experiments/round12_closure_model/data/results.json"
BENCH_RESULTS = "experiments/round12_bench/data/results.json"


def classify_rule(
    rule: int, caps: Dict[str, object], background: Optional[str] = None
) -> Dict[str, object]:
    """Exact verdict + predicate vector + generator analysis for one rule."""

    result = discovery.closure_for_rule(rule, caps, background=background)
    species = result["species_records"]
    closure = result["closure"]
    species_present = len(species) > 0
    ff_checks = 0
    ff_failures = 0
    for sp in species:
        cert = criteria.free_flow_certificate(sp, rule, caps)
        ff_checks += int(cert["checks"])
        ff_failures += int(cert["failures"])
    if species_present:
        sep = suffcheck.separation_holdout(rule, caps, ground=background)
        sep_checks = int(sep["checks"])
        sep_failures = int(sep["failures"])
    else:
        sep_checks = 0
        sep_failures = 0
    gens = criteria.generator_analysis(species)
    predicates = {
        "FIN": bool(species) and not bool(closure["cap_hit"]),
        "FF": ff_failures == 0,
        "TOT": int(closure["unresolved_total_final"]) == 0
        and int(closure["foreign_total_final"]) == 0,
        "SEP": sep_failures == 0,
        "FIX": bool(closure["fixed_point_reached"]),
        "ESC": bool(closure["cap_hit"]) or int(closure["foreign_total_final"]) > 0,
    }
    verdict = criteria.evaluate_verdict(predicates, species_present)
    return {
        "rule": rule,
        "background": result["primary_background"]["word"]
        if result["primary_background"]
        else None,
        "background_p": result["primary_background"]["p"]
        if result["primary_background"]
        else None,
        "background_s": result["primary_background"]["s"]
        if result["primary_background"]
        else None,
        "verdict": verdict,
        "predicates": predicates,
        "species_total": len(species),
        "species_ids": [str(sp["id"]) for sp in species],
        "species_widths": [int(sp["width"]) for sp in species],
        "generator_count": int(gens["generator_count"]),
        "generator_ids": gens["generator_ids"],
        "composite_count": int(gens["composite_count"]),
        "max_generator_width": int(gens["max_generator_width"]),
        "generations": int(gens["species_total"]),
        "decompositions": gens["decompositions"],
        "ff_checks": ff_checks,
        "ff_failures": ff_failures,
        "sep_checks": sep_checks,
        "sep_failures": sep_failures,
        "rounds_executed": int(closure["rounds_executed"]),
        "collision_status_counts": (
            result["rounds"][-1]["collision_status_counts"] if result["rounds"] else {}
        ),
        "new_species_per_round": closure["new_species_per_round"],
        "max_width_per_round": closure["max_width_per_round"],
        "costs": result["costs"],
        "record_sha256": discovery.rule_closure_sha256(result),
    }


def panel_classification(caps: Dict[str, object]) -> Dict[str, object]:
    """Classification of the declared panel plus the identity-rule witness."""

    rows = []
    for rule in core.PANEL:
        rows.append(classify_rule(rule, caps))
    for rule in core.EXTRA_WITNESS_RULES:
        rows.append(classify_rule(rule, caps, background="0"))
    verdict_counts: Dict[str, int] = {}
    for row in rows:
        verdict_counts[row["verdict"]] = verdict_counts.get(row["verdict"], 0) + 1
    return {
        "panel": list(core.PANEL),
        "extra_witness_rules": list(core.EXTRA_WITNESS_RULES),
        "rules": rows,
        "verdict_counts": dict(sorted(verdict_counts.items())),
        "totals": {
            "rules": len(rows),
            "species_total": sum(r["species_total"] for r in rows),
            "generator_total": sum(r["generator_count"] for r in rows),
            "composite_total": sum(r["composite_count"] for r in rows),
            "ff_checks": sum(r["ff_checks"] for r in rows),
            "ff_failures": sum(r["ff_failures"] for r in rows),
            "sep_checks": sum(r["sep_checks"] for r in rows),
            "sep_failures": sum(r["sep_failures"] for r in rows),
        },
    }


def representation_witnesses(caps: Dict[str, object]) -> Dict[str, object]:
    """Explicit witnesses that a change of representation or cap flips a verdict."""

    witnesses: Dict[str, object] = {}

    # W1: collision-horizon cap flip on Rule 110 (weak -> strong).
    caps_h = dict(caps)
    caps_h["collision_horizon"] = 16
    w1_strong = classify_rule(110, caps_h)
    caps_q = dict(caps)
    caps_q["q_max"] = 2
    w1_vac = classify_rule(110, caps_q)
    base110 = classify_rule(110, caps)
    witnesses["w1_cap_flip_rule110"] = {
        "declared_caps": {
            "collision_horizon": caps["collision_horizon"],
            "q_max": caps["q_max"],
            "verdict": base110["verdict"],
            "collision_status_counts": base110["collision_status_counts"],
        },
        "collision_horizon_16": {
            "collision_horizon": 16,
            "verdict": w1_strong["verdict"],
            "species_total": w1_strong["species_total"],
            "collision_status_counts": w1_strong["collision_status_counts"],
        },
        "q_max_2": {
            "q_max": 2,
            "verdict": w1_vac["verdict"],
            "species_total": w1_vac["species_total"],
        },
        "verdict_flipped": base110["verdict"] != w1_strong["verdict"]
        and base110["verdict"] != w1_vac["verdict"],
        "mechanism": (
            "the declared horizon decides whether the one genuine interaction is "
            "observed at all; the period cap decides whether either species is "
            "discovered"
        ),
    }

    # W2: background flip on Rule 54 (vacuous on the all-zero / block-shift
    # background, strong closure on the period-8 ether).
    w2_zero = classify_rule(54, caps, background="0")
    w2_block = classify_rule(54, caps, background="0011")
    w2_ether = classify_rule(54, caps, background="00010111")
    witnesses["w2_background_flip_rule54"] = {
        "background_0": {"verdict": w2_zero["verdict"], "species_total": w2_zero["species_total"]},
        "background_0011": {"verdict": w2_block["verdict"], "species_total": w2_block["species_total"]},
        "background_00010111": {
            "verdict": w2_ether["verdict"],
            "species_total": w2_ether["species_total"],
            "generator_count": w2_ether["generator_count"],
        },
        "verdict_flipped": w2_zero["verdict"] != w2_ether["verdict"],
        "mechanism": (
            "the same rule is a no-subsystem universe relative to the uniform "
            "background and a strongly closed particle universe relative to its "
            "period-8 ether; the background is part of the declared representation"
        ),
    }

    # W3: discovery-procedure flip on Rule 184 (seed length 1 vs 4).
    caps_seed1 = dict(caps)
    caps_seed1["seed_len_max"] = 1
    w3_seed1 = classify_rule(184, caps_seed1)
    w3_seed4 = classify_rule(184, caps)
    witnesses["w3_discovery_procedure_rule184"] = {
        "seed_len_max_1": {
            "verdict": w3_seed1["verdict"],
            "species_total": w3_seed1["species_total"],
            "generator_count": w3_seed1["generator_count"],
            "species_ids": w3_seed1["species_ids"],
        },
        "seed_len_max_4": {
            "verdict": w3_seed4["verdict"],
            "species_total": w3_seed4["species_total"],
            "generator_count": w3_seed4["generator_count"],
            "species_ids": w3_seed4["species_ids"],
        },
        "species_set_changed": w3_seed1["species_ids"] != w3_seed4["species_ids"],
        "verdict_changed": w3_seed1["verdict"] != w3_seed4["verdict"],
        "mechanism": (
            "the seed-length cap decides which composites are reported as "
            "species; the discovered set is representation-dependent while the "
            "verdict here is invariant"
        ),
    }

    # W4: equivalence-relation flip on the identity rule 204 (reflection).
    refl = reflection_species_merges(204, caps, background="0")
    witnesses["w4_equivalence_reflection_rule204"] = refl

    # W5: objective flip for the primary-background selection of Rule 184.
    disc = discovery.discover(184, caps)
    scan = {row["word"]: row for row in disc["background_scan"]}
    witnesses["w5_objective_background_selection_rule184"] = {
        "declared_objective": "(velocity_class_count, species_count, -p)",
        "selected_background": disc["primary_background"]["word"],
        "selected_species_count": scan[disc["primary_background"]["word"]]["species_count"],
        "rows": [
            {
                "word": row["word"],
                "p": row["p"],
                "velocity_class_count": row["velocity_class_count"],
                "species_count": row["species_count"],
            }
            for row in disc["background_scan"][:5]
        ],
        "mechanism": (
            "the declared objective selects the alternating background (2 "
            "velocity classes, 6 species) even though 001/0001/0111 admit more "
            "species (11/17) with a single velocity class; ranking rules by "
            "species count alone would select a different universe"
        ),
    }
    return witnesses


def reflection_species_merges(
    rule: int, caps: Dict[str, object], background: Optional[str] = None
) -> Dict[str, object]:
    """Exact species-count change when left/right reflection is quotiented out.

    Reflection is quotiented only when the rule is reflection symmetric
    (``core.reflection_symmetric``).  For the identity rule 204 every species is
    a static rigid defect patch, so reflection acts on the canonical patch as
    ``S -> {max(S) - o}``; the induced equivalence classes are counted exactly.
    """

    symmetric = core.reflection_symmetric(rule)
    result = discovery.closure_for_rule(rule, caps, background=background)
    species = result["species_records"]
    patches = [
        {
            "id": str(sp["id"]),
            "patch0": [int(v) for v in sp["patch0"]],
            "mirror_patch0": mirrored_patch([int(v) for v in sp["patch0"]]),
        }
        for sp in species
    ]
    out: Dict[str, object] = {
        "rule": rule,
        "background": background,
        "rule_reflection_symmetric": symmetric,
        "reflection_quotient_declared": bool(symmetric),
        "species_total": len(species),
        "species_patches": patches,
        "verdict_changed": False,
    }
    if not symmetric:
        out["merged_classes"] = len(species)
        out["species_count_changed"] = False
        out["mechanism"] = (
            "reflection is not a symmetry of this rule; no reflection quotient "
            "is admitted (Round-11 Rule-110 refutation preserved)"
        )
        return out
    classes: Dict[str, List[str]] = {}
    for item in patches:
        key = min(tuple(item["patch0"]), tuple(item["mirror_patch0"]))
        classes.setdefault(",".join(str(v) for v in key), []).append(str(item["id"]))
    out["merged_classes"] = len(classes)
    out["species_count_changed"] = len(classes) != len(species)
    out["merged_pairs_or_groups"] = {
        k: sorted(v) for k, v in sorted(classes.items()) if len(v) > 1
    }
    out["mechanism"] = (
        "declaring reflection inside the species equivalence merges mirror pairs; "
        "the species set and canonical ids change while the closure verdict in "
        "this instance does not"
    )
    return out


def mirrored_patch(patch: Sequence[int]) -> List[int]:
    span = max(int(v) for v in patch)
    return sorted(span - int(v) for v in patch)


def round11_growth_witness() -> Dict[str, object]:
    """Bounded growth witness from the committed Round-11 Rule-110 closure data.

    The Round-11 Rule-110 table is parsed as *data* (file hash recorded): its
    single ``Phi`` round adds three canonical species that are absent from the
    input species set, and the widest new species is wider than the widest input
    species.  This is one growth round -- bounded evidence for a hierarchy step,
    not an unbounded-hierarchy proof.
    """

    if not os.path.exists(CLOSURE_MODEL_RESULTS):
        return {"available": False, "path": CLOSURE_MODEL_RESULTS}
    sha = core.sha256_file(CLOSURE_MODEL_RESULTS)
    with open(CLOSURE_MODEL_RESULTS, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    real = data["round11_real_data"]
    state = real["phi_state"]
    initial_ids = set(real["input_state"]["species_ids"])
    species = {str(sp["canonical_id"]): sp for sp in state["species"]}
    initial = [species[sid] for sid in sorted(initial_ids)]
    new_ids = sorted(state["new_species_ids"])
    new = [species[sid] for sid in new_ids]
    initial_max_width = max(int(sp["width"]) for sp in initial)
    new_max_width = max(int(sp["width"]) for sp in new)
    return {
        "available": True,
        "path": CLOSURE_MODEL_RESULTS,
        "source_sha256": sha,
        "rule": 110,
        "caps": real["caps"],
        "input_species_count": len(initial),
        "input_species_widths": sorted(int(sp["width"]) for sp in initial),
        "input_max_width": initial_max_width,
        "new_species_count": len(new),
        "new_species": [
            {"id": str(sp["canonical_id"]), "q": int(sp["q"]), "d": int(sp["d"]),
             "width": int(sp["width"])}
            for sp in new
        ],
        "new_max_width": new_max_width,
        "outcome_counts": state["outcome_counts"],
        "committed_outcome_counts": state["committed_outcome_counts"],
        "growth_round_observed": len(new) > 0,
        "strict_width_increase": new_max_width > initial_max_width,
        "new_species_survive_second_round": False,
        "bounded_rounds": 1,
        "label": (
            "bounded evidence: one growth round with strictly increasing "
            "irreducible width; no unbounded-hierarchy claim"
        ),
    }


def intrinsic_statements(caps: Dict[str, object]) -> Dict[str, object]:
    """Proved (representation-independent) statements and their exact checks."""

    # Rule 0 and Rule 255: exhaustive proof replay on the declared ring.
    exhaust = {}
    for rule in (0, 255):
        n = 8
        all_clear = True
        for x in range(1 << n):
            y = core.ring_step(x, rule, n)
            expected = 0 if rule == 0 else (1 << n) - 1
            if y != expected:
                all_clear = False
                break
            if core.ring_step(y, rule, n) != y:
                all_clear = False
                break
        exhaust[str(rule)] = {
            "ring_width": n,
            "configs_checked": 1 << n,
            "all_configs_map_to_uniform_in_one_step_and_fixed": all_clear,
        }
    return {
        "rule0_rule255_exhaustive": exhaust,
        "rule0_rule255_argument": (
            "F_0(w)=0 and F_255(w)=1 for every word, so every pure-shift background "
            "is uniform and every defect vanishes after one step; no persistent "
            "localized subsystem exists at any cap (proved vacuous)"
        ),
        "rule90_light_cone": criteria.rule90_light_cone(),
        "rule90_argument": (
            "Rule 90 is additive over GF(2) with A = S_{-1} + S_{+1}; A^{2^m} = "
            "S_{-2^m} + S_{+2^m}, so any non-zero finite defect has width >= "
            "2^{m+1} at t = 2^m for large m: no bounded-width rigid defect "
            "exists relative to the uniform background (proved)"
        ),
        "rule204_identity_family": criteria.rule204_identity_family(),
        "rule184_touching_shock": criteria.rule184_touching_shock_witness(caps),
        "compactness_gap": criteria.compactness_gap(K=3, W=14),
    }
