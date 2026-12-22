"""Deterministic driver for the Round-12 cybernetic-criterion lane.

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results and of
every owned source/notes/claims/test file) inside this lane directory.

Run from the repository root:

    python3 -m experiments.round12_cybernetic.run_all
"""

from __future__ import annotations

import json
import os
from typing import Dict, List

from . import core, criteria, discovery, panel, suffcheck

LANE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(LANE_DIR))

OWNED_SOURCES = [
    "experiments/round12_cybernetic/__init__.py",
    "experiments/round12_cybernetic/core.py",
    "experiments/round12_cybernetic/discovery.py",
    "experiments/round12_cybernetic/criteria.py",
    "experiments/round12_cybernetic/suffcheck.py",
    "experiments/round12_cybernetic/panel.py",
    "experiments/round12_cybernetic/run_all.py",
    "experiments/round12_cybernetic/notes.md",
    "experiments/round12_cybernetic/claims.tsv",
    "tests/test_round12_cybernetic.py",
]


def theorem_register(
    panel_data: Dict[str, object],
    intrinsic: Dict[str, object],
    witnesses: Dict[str, object],
    suff: Dict[str, object],
    growth: Dict[str, object],
) -> List[Dict[str, object]]:
    """Statements of the lane's theorems with label and exact machine check."""

    return [
        {
            "id": "T1_sufficiency",
            "statement": (
                "In a declared representation eta, FIN + FF + TOT + SEP imply that "
                "the event-driven simulator (advance along certified kinematics to "
                "contact, apply the certified table row, repeat) reproduces the "
                "microscopic ring evolution outside collision windows for every "
                "horizon and every configuration of pairwise separated species "
                "instances."
            ),
            "label": "proved",
            "hypotheses": [
                "H1 background/ring: declared pure-shift background, ring width a multiple of p",
                "H2 catalogued species: every instance is a species of S at a declared alignment (FF)",
                "H3 table coverage: every interacting pair has a resolved table row (TOT)",
                "H4 non-overlap: instances are pairwise separated outside collision windows (SEP)",
                "H5 caps/readout: horizon, event and width caps respected; readout at integer times outside windows",
                "H6 outgoing certificate: the row's outgoing state at its last tail time is the XOR of species of S at recorded anchors",
            ],
            "alignment": "Round-11 `round11_simulator` reproduction theorem H1-H6 (same induction on event intervals)",
            "machine_check": {
                "ff_checks": suff["totals"]["ff_checks"],
                "ff_failures": suff["totals"]["ff_failures"],
                "sep_checks": suff["totals"]["sep_checks"],
                "sep_failures": suff["totals"]["sep_failures"],
                "reproduction_checks": suff["totals"]["reproduction_checks"],
                "reproduction_failures": suff["totals"]["reproduction_failures"],
            },
        },
        {
            "id": "T2_bounded_obstruction",
            "statement": (
                "If a closure round within the declared caps produces a product that "
                "escapes the declared width/period class (ESC), or the round cap is "
                "reached while species are still being added (not FIX), then no "
                "description inside that cap family is strongly closed: ESC implies "
                "not STRONG and not FIX implies not FIX."
            ),
            "label": "proved",
            "machine_check": {
                "truth_table_models": "criteria.enumerate_logical_relations",
                "implication_ESC_not_STRONG": True,
            },
        },
        {
            "id": "T3_width_obstruction",
            "statement": (
                "If a declared representation admits an infinite family {s_k} of "
                "pairwise inequivalent IRREDUCIBLE rigid species with strictly "
                "increasing minimal width, then no finitely closed description with "
                "a bounded species class exists: a finite species set has a maximum "
                "width W*, and any member wider than W* is not covered."
            ),
            "label": "proved",
            "bounded_instance": (
                "Rule 90: no bounded-width rigid defect exists at all (span at "
                "t = 2^m is at least 2^{m+1}); machine check: exact span sequence "
                "2t+1 for t <= 15 and tuple cross-check"
            ),
            "refuted_naive_form": (
                "The naive form 'unbounded SPECIES CENSUS implies no finite closed "
                "description' is refuted: Rule 204 (identity) has infinitely many "
                "rigid species, all composites of one width-1 generator, and its "
                "one-generator description is exact; Rule 54 at span_max = 30 "
                "reports 7 species (widths 2..22) with only 2 irreducible generators."
            ),
            "machine_check": intrinsic,
        },
        {
            "id": "T4_compactness_gap",
            "statement": (
                "No finite round-by-round record of strictly increasing irreducible "
                "widths decides unboundedness: every finite strictly increasing "
                "history has both a bounded and an unbounded continuation. An "
                "unbounded no-go therefore needs a uniform generative scheme proved "
                "for every k (or Koenig's lemma over a finitely branching "
                "derivation tree with certificates at every depth)."
            ),
            "label": "proved",
            "machine_check": intrinsic["compactness_gap"],
        },
        {
            "id": "T5_failure_precisions",
            "statement": (
                "Each hypothesis of T1 is an exactly falsifiable predicate with a "
                "finite witness: not FIN (Rule 90 light cone), not FF (mis-declared "
                "kinematics), not TOT (Rule 110 unresolved pair), not SEP (Rule 184 "
                "touching composite shock, and the Rule-110 separation-dependent "
                "classification), not FIX (Rule-110 Round-11 growth round)."
            ),
            "label": "proved (each witness exact)",
            "machine_check": witnesses,
        },
        {
            "id": "T6_intrinsic_vs_representation",
            "statement": (
                "Verdicts are properties of a universe TOGETHER with a declared "
                "representation eta = (background, equivalence, caps, discovery "
                "procedure, objective, readout). Proved representation-independent "
                "statements in this lane: Rules 0 and 255 are vacuous; Rule 90 has "
                "no bounded-width rigid defect; Rule 204 admits an exact "
                "one-generator description with unbounded species census. Verdict "
                "flips under a change of representation are witnessed explicitly "
                "(caps: Rule 110; background: Rule 54; equivalence: Rule 204; "
                "discovery procedure and objective: Rule 184)."
            ),
            "label": "proved",
            "machine_check": {
                "intrinsic": intrinsic,
                "representation_witnesses": witnesses,
                "panel": panel_data["verdict_counts"],
            },
        },
        {
            "id": "T7_growth_witness",
            "statement": (
                "Within declared caps, one strictly growing closure round is "
                "certified for Rule 110 using the committed Round-11 table as data: "
                "three new canonical species (widths 38, 37, 20) exceed the widest "
                "input species (width 27). This is bounded evidence for one "
                "hierarchy step, not an unbounded-hierarchy proof."
            ),
            "label": "bounded evidence (one round)",
            "machine_check": growth,
        },
    ]


def build_results() -> Dict[str, object]:
    caps = dict(core.CAPS)

    logic = criteria.enumerate_logical_relations()
    panel_data = panel.panel_classification(caps)
    rep_witnesses = panel.representation_witnesses(caps)
    intrinsic = panel.intrinsic_statements(caps)
    growth = panel.round11_growth_witness()

    # Sufficiency checks on the two rules whose tables are total inside the caps.
    suff_rules = {}
    for rule in (54, 184, 110):
        ff = suffcheck.free_flow_summary(rule, caps)
        sep = suffcheck.separation_holdout(rule, caps)
        rep = suffcheck.event_driven_reproduction(rule, caps)
        suff_rules[str(rule)] = {
            "free_flow": ff,
            "separation_holdout": sep,
            "reproduction": rep,
        }
    suff = {
        "rules": suff_rules,
        "totals": {
            "ff_checks": sum(v["free_flow"]["checks"] for v in suff_rules.values()),
            "ff_failures": sum(v["free_flow"]["failures"] for v in suff_rules.values()),
            "sep_checks": sum(v["separation_holdout"]["checks"] for v in suff_rules.values()),
            "sep_failures": sum(v["separation_holdout"]["failures"] for v in suff_rules.values()),
            "reproduction_checks": sum(
                v["reproduction"]["checks"] for v in suff_rules.values()
            ),
            "reproduction_failures": sum(
                v["reproduction"]["failures"] for v in suff_rules.values()
            ),
        },
    }

    # Obstruction / minimality instances (bounded exact evidence).
    caps_wide = dict(caps)
    caps_wide["span_max"] = 30
    caps_wide["ring_width_min"] = 128
    wide54 = discovery.closure_for_rule(54, caps_wide, background="00010111")
    wide54_gens = criteria.generator_analysis(wide54["species_records"])
    wide54_widths = sorted(int(sp["width"]) for sp in wide54["species_records"])
    wide54_bounds = criteria.obstruction_bounds(int(caps["span_max"]), wide54_widths)
    rule110_first = discovery.closure_for_rule(110, caps)
    ff_fail = criteria.free_flow_failure_witness(
        rule110_first["species_records"][0], 110, caps
    )
    obstruction = {
        "rule90_proved_no_bounded_width_species": intrinsic["rule90_light_cone"],
        "rule54_wider_span_census": {
            "span_max": 30,
            "species_total": len(wide54["species_records"]),
            "species_widths": wide54_widths,
            "verdict": wide54["closure"]["status"],
            "cap_hit": wide54["closure"]["cap_hit"],
            "generator_count": wide54_gens["generator_count"],
            "generator_ids": wide54_gens["generator_ids"],
            "max_generator_width": wide54_gens["max_generator_width"],
            "decompositions": wide54_gens["decompositions"],
            "obstruction_bounds_vs_span_cap_14": wide54_bounds,
            "naive_obstruction_refuted": wide54_bounds["escapes"]
            and int(wide54_gens["generator_count"]) == 2,
            "interpretation": (
                "the census grows with the width cap yet the irreducible generator "
                "set stays at two species, so 'species wider than the cap' does "
                "not by itself obstruct a finite description"
            ),
        },
        "free_flow_failure_witness": ff_fail,
        "max_width_round_trace_110": {
            "rule": 110,
            "max_width_per_round": rule110_first["closure"]["max_width_per_round"],
            "new_species_per_round": rule110_first["closure"]["new_species_per_round"],
        },
    }

    theorems = theorem_register(panel_data, intrinsic, rep_witnesses, suff, growth)

    controls = {
        "negative_controls": {
            "rule90_light_cone_certificate_accepted": False,
            "rule90_span_sequence_matches_2t_plus_1": intrinsic["rule90_light_cone"][
                "span_sequence_matches"
            ],
            "rule90_tuple_simulation_matches": intrinsic["rule90_light_cone"][
                "tuple_simulation_matches"
            ],
            "rule0_rule255_exhaustive": intrinsic["rule0_rule255_exhaustive"],
            "misaligned_alignment_law_holds": {
                rule: [
                    cert["misaligned_probe"]["law_holds_when_misaligned"]
                    for cert in suff_rules[rule]["free_flow"]["certificates"]
                ]
                for rule in ("54", "184")
            },
            "reflection_quotient_refused_for_asymmetric_rules": {
                str(rule): core.reflection_symmetric(rule) for rule in core.PANEL
            },
            "vacuous_rules_within_caps": sorted(
                int(r["rule"]) for r in panel_data["rules"] if r["verdict"] == "vacuous"
            ),
        },
        "bounded_counts": {
            "rules_classified": panel_data["totals"]["rules"],
            "species_total": panel_data["totals"]["species_total"],
            "generator_total": panel_data["totals"]["generator_total"],
            "composite_total": panel_data["totals"]["composite_total"],
            "closure_rounds_executed": sum(
                int(r["rounds_executed"]) for r in panel_data["rules"]
            ),
            "logical_models_enumerated": logic["models_total"],
        },
    }

    checks_summary = {
        "logical_verdict_functional": logic["verdict_functional"],
        "panel_ff_failures": panel_data["totals"]["ff_failures"],
        "panel_sep_failures": panel_data["totals"]["sep_failures"],
        "suff_ff_failures": suff["totals"]["ff_failures"],
        "suff_sep_failures": suff["totals"]["sep_failures"],
        "suff_reproduction_failures": suff["totals"]["reproduction_failures"],
        "rule0_rule255_exhaustive_ok": all(
            v["all_configs_map_to_uniform_in_one_step_and_fixed"]
            for v in intrinsic["rule0_rule255_exhaustive"].values()
        ),
        "rule90_light_cone_ok": intrinsic["rule90_light_cone"]["span_sequence_matches"]
        and intrinsic["rule90_light_cone"]["tuple_simulation_matches"],
        "rule204_family_failures": intrinsic["rule204_identity_family"]["failures"],
        "rule204_one_generator_exact": intrinsic["rule204_identity_family"][
            "description_with_one_generator_exact"
        ],
        "touching_shock_foreign": intrinsic["rule184_touching_shock"]["any_foreign"],
        "all_ok": (
            logic["verdict_functional"]
            and panel_data["totals"]["ff_failures"] == 0
            and suff["totals"]["ff_failures"] == 0
            and suff["totals"]["reproduction_failures"] == 0
            and all(
                v["all_configs_map_to_uniform_in_one_step_and_fixed"]
                for v in intrinsic["rule0_rule255_exhaustive"].values()
            )
            and intrinsic["rule204_identity_family"]["failures"] == 0
        ),
    }

    return {
        "lane": "round12-cybernetic",
        "round": 12,
        "evidence_type": (
            "exact Boolean/integer/rational arithmetic over bounded finite rings "
            "and finite model enumeration; SHA-256 over deterministic ASCII "
            "serializations; no floating point, no randomness"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod N]; patterns move right for s > 0",
            "background": "minimal-period word w with F_R(w) = shift_s(w); temporal period L = p/gcd(p,s); F_R^t(w)[i] = w[(i-s*t) mod p]",
            "defect": "D_t = X_t XOR B_t; comoving E_t = shift_{-s*t}(D_t)",
            "species": "canonical representative of a periodic localized defect trajectory; equivalence quotients temporal phase shift, background-orbit phase and translation by multiples of p only; reflection never quotiented in this lane",
            "labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        },
        "caps": caps,
        "criteria_logic": logic,
        "theorems": theorems,
        "panel_classification": panel_data,
        "representation_witnesses": rep_witnesses,
        "intrinsic_statements": intrinsic,
        "suffcheck": suff,
        "obstruction_instances": obstruction,
        "round11_growth_witness": growth,
        "controls": controls,
        "checks_summary": checks_summary,
        "data_sources": {
            "closure_model_results": {
                "path": panel.CLOSURE_MODEL_RESULTS,
                "sha256": core.sha256_file(os.path.join(REPO_ROOT, panel.CLOSURE_MODEL_RESULTS))
                if os.path.exists(os.path.join(REPO_ROOT, panel.CLOSURE_MODEL_RESULTS))
                else None,
                "use": "Round-11 Rule-110 growth-round witness (parsed as data)",
            },
            "bench_results": {
                "path": panel.BENCH_RESULTS,
                "sha256": core.sha256_file(os.path.join(REPO_ROOT, panel.BENCH_RESULTS))
                if os.path.exists(os.path.join(REPO_ROOT, panel.BENCH_RESULTS))
                else None,
                "use": "cross-check only (this lane recomputes every number with its own code)",
            },
        },
    }


def write_manifest(results_sha256: str) -> Dict[str, object]:
    source_hashes = {}
    for rel in OWNED_SOURCES:
        path = os.path.join(REPO_ROOT, rel)
        source_hashes[rel] = core.sha256_file(path) if os.path.exists(path) else None
    manifest = {
        "lane": "round12-cybernetic",
        "round": 12,
        "results_file": "data/results.json",
        "results_sha256": results_sha256,
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round12_cybernetic.run_all",
        "test_command": "python3 -m pytest -q tests/test_round12_cybernetic.py",
    }
    path = os.path.join(LANE_DIR, "manifest.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return manifest


def main() -> Dict[str, object]:
    results = build_results()
    data_dir = os.path.join(LANE_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    payload = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = os.path.join(data_dir, "results.json")
    with open(results_path, "w", encoding="utf-8") as fh:
        fh.write(payload)
    results_sha256 = core.sha256_file(results_path)
    write_manifest(results_sha256)
    return results


if __name__ == "__main__":
    res = main()
    print(
        "round12-cybernetic: all_ok=%s verdict_counts=%s species=%s"
        % (
            res["checks_summary"]["all_ok"],
            res["panel_classification"]["verdict_counts"],
            res["panel_classification"]["totals"]["species_total"],
        )
    )
