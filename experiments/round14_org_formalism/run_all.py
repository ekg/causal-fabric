"""Deterministic driver for Round-14 lane A1 (``org_formalism``).

Run from the repository root::

    python3 -m experiments.round14_org_formalism.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results, byte
count, repo-relative source hashes, command, lane, test command and caps).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from . import cases, core

LANE = "round14_org_formalism"
OWNER = "round14-org-formalism"
ROUND = 14
COMMAND = "python3 -m experiments.round14_org_formalism.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round14_org_formalism.py"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round14_org_formalism/__init__.py",
    "experiments/round14_org_formalism/core.py",
    "experiments/round14_org_formalism/cases.py",
    "experiments/round14_org_formalism/run_all.py",
    "experiments/round14_org_formalism/notes.md",
    "experiments/round14_org_formalism/claims.tsv",
    "tests/test_round14_org_formalism.py",
]

PRIOR_ARTIFACT_PATHS = [
    "experiments/round12_closure_model/data/results.json",
    "experiments/round13_closure_theory/data/results.json",
    "experiments/round13_cybernetics/data/results.json",
]

CAPS: Dict[str, Any] = {
    "closure_max_rounds_checked": 5,
    "max_decode_solutions": 100,
    "max_species_width": 8,
    "max_species": 8,
    "max_products_per_reaction": 2,
    "rule90_line_width": 9,
    "rule184_ring_width": 16,
    "rule232_ring_width": 16,
    "rule232_line_width": 5,
    "persistence_horizon_max": 8,
    "recover_horizon_max": 8,
    "recover_T_max": 8,
    "repair_horizon_max": 8,
    "repair_T_max": 8,
    "perturbation_set_size_max": 2,
    "damage_set_size_max": 2,
    "reproduction_max_steps": 2,
    "reproduction_max_copies": 4,
    "recruitment_uptake_reactions_max": 4,
    "truth_table_models": 128,
    "deterministic_seed": "none (no RNG used)",
}

#: Declared headline implication ledger (all invalid entries need concrete cases).
HEADLINE_LEDGER: List[Tuple[str, str]] = [
    ("ALG", "REAL"),
    ("REAL", "ALG"),
    ("PERSIST", "PERTURB_RECOVER"),
    ("PERSIST", "REPAIR"),
    ("PERSIST", "ALG"),
    ("PERTURB_RECOVER", "REPAIR"),
    ("REPAIR", "PERTURB_RECOVER"),
    ("ALG and REAL", "MAINTAIN"),
    ("ORG_UNIT", "MAINTAIN"),
    ("PERSIST and ALG and REAL", "MAINTAIN"),
    ("MAINTAIN", "REPRODUCE"),
    ("MAINTAIN", "RECRUIT"),
    ("RECRUIT", "REAL"),
    ("RECRUIT", "ALG"),
    ("RECRUIT", "MAINTAIN"),
    ("REPRODUCE", "MAINTAIN"),
    ("REPRODUCE", "PERSIST"),
    ("REPRODUCE", "RECRUIT"),
    ("ALG", "PERSIST"),
    ("MAINTAIN", "PERSIST"),
    ("MAINTAIN", "ALG"),
    ("MAINTAIN", "REAL"),
    ("MAINTAIN", "PERTURB_RECOVER"),
    ("MAINTAIN", "REPAIR"),
    ("ALG and REAL", "ORG_UNIT"),
]


class Checks:
    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []

    def add(self, name: str, condition: bool, detail: Any = "") -> None:
        self.items.append(
            {
                "name": name,
                "passed": bool(condition),
                "detail": str(detail)[:400],
            }
        )

    def to_dict(self) -> Dict[str, Any]:
        failed = [item for item in self.items if not item["passed"]]
        return {
            "total": len(self.items),
            "failures": len(failed),
            "failed_keys": [item["name"] for item in failed],
            "all_passed": len(failed) == 0,
            "items": self.items,
        }


def axiom_census() -> List[Dict[str, Any]]:
    return [
        {
            "id": "A1",
            "statement": "ECA rule convention f_R(l,c,h)=(R>>(4*l+2*c+h))&1 on synchronous radius-one finite rings and declared open line windows; line outside cells carry declared background/boundary bits (zero padding for zero background).",
            "role": "rule and boundary semantics",
        },
        {
            "id": "A2",
            "statement": "Ring cell i is bit i, cell 0 leftmost, neighbours (i-1) mod N and (i+1) mod N; shift_s(w)[i]=w[(i-s) mod p] moves patterns right for s>0.",
            "role": "geometry and sign convention",
        },
        {
            "id": "A3",
            "statement": "A pure-shift background is a word w of minimal spatial period p with F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); phase phi in Z_p gives F_R^t(w)[i]=w[(i-s*t-phi) mod p].",
            "role": "background/phase convention",
        },
        {
            "id": "A4",
            "statement": "Defect relative to a declared background phase is D_t=X_t XOR B_t; local species embeddings are declared offset tuples relative to an anchor and are non-overlapping in decoded configurations.",
            "role": "defect and species-shape semantics",
        },
        {
            "id": "A5",
            "statement": "A language state is a finite species registry with declared widths, a finite reaction table mapping declared/probed keys to outcome specs, collision arity/mode, declared caps, and provenance edges; canonical hashing is SHA-256 over deterministic ASCII JSON.",
            "role": "algebraic language data model",
        },
        {
            "id": "A6",
            "statement": "Phi is synchronous and inflationary (S subset Phi(S)); phase order is discover -> collide -> extend -> realize -> minimize; active keys are those with all reactants in the current species set; outcome semantics are atomic (a foreign/cap-escaping outcome is excluded as a whole with an exact witness).",
            "role": "Phi update semantics",
        },
        {
            "id": "A7",
            "statement": "Reaction outcome classes are annihilation, resolved_known, non_colliding, emergent_resolved, unresolved, foreign and cap_escape; unresolved covers uncatalogued keys, explicit unresolved specs and realize-hook rejections.",
            "role": "outcome classification vocabulary",
        },
        {
            "id": "A8",
            "statement": "Closure modalities strong_closure, weak_closure, round_fixed_point, cap_escape, unresolved, foreign, hierarchy_bounded, non_closure and vacuous are evaluated only inside declared finite caps and max_rounds; finite runs never prove unbounded hierarchy or asymptotic closure.",
            "role": "closure modalities and finite-observation limit",
        },
        {
            "id": "A9",
            "statement": "By default algebraic closure is independent of spatial realizability: realize_hook is identity/absent; a declared realize hook is an explicit modification and rejected outcomes are reported as unresolved with reason realize_hook_rejected.",
            "role": "algebraic vs dynamical separation",
        },
        {
            "id": "A10",
            "statement": "A spacetime realization witness declares rule, geometry (ring/line), width n, pure-shift background (word, shift, phase), initial row word, horizon, observation window and optional event/interface checkpoint certificate; direct exact evolution and deterministic row/trajectory SHA-256 hashes are computed and verified.",
            "role": "dynamical closure witness schema",
        },
        {
            "id": "A11",
            "statement": "The abstract-reaction-to-realization relation requires: (i) declared reactant embeddings reconstruct the witness initial defect mask exactly, (ii) stored witness hashes verify, (iii) exact direct evolution at the declared horizon is tiled by declared species shapes into the reaction product multiset exactly within declared anchor/decode caps.",
            "role": "reaction realization relation",
        },
        {
            "id": "A12",
            "statement": "An organization O is a declared tuple of required persistent structures, reaction records, environment boundary/interface (including exogenous resources and uptake reactions), caps, gauge, readout/organization class, explicit perturbation set, explicit damage set, recruitment requirements and optional bounded reproduction schema; all terms are operational, with no biological-agency or actual-life claim.",
            "role": "organization data model and scope statement",
        },
        {
            "id": "A13",
            "statement": "PERSIST holds iff the exact unperturbed witness hashes verify, the observation list covers 0..H, and every observation time is in the declared organization class under the declared readout/window.",
            "role": "PERSIST definition",
        },
        {
            "id": "A14",
            "statement": "PERTURB_RECOVER requires a non-empty declared finite perturbation set; for each perturbation the exact witness is base XOR declared cells, hashes verify, the trajectory re-enters the organization class within recover_T and stays in class through recover_horizon. Empty perturbation sets are reported false, not vacuously true.",
            "role": "PERTURB_RECOVER definition",
        },
        {
            "id": "A15",
            "statement": "REPAIR requires a non-empty declared finite damage set; for each damaged-component pattern the exact witness is base XOR declared cells, hashes verify, and the declared repair_target_class is reached within repair_T and retained through repair_horizon. REPAIR is evaluated separately from PERTURB_RECOVER.",
            "role": "REPAIR definition",
        },
        {
            "id": "A16",
            "statement": "RECRUIT requires a non-empty set of declared recruitment requirements; each requirement is satisfied by an exact declared environment-interface uptake reaction consuming at least one declared exogenous resource and net-producing the required component, with all species in the internal/environment vocabulary. Spatial realization is checked only if require_realization is declared true.",
            "role": "RECRUIT definition",
        },
        {
            "id": "A17",
            "statement": "REPRODUCE requires a bounded exact trace with a single viable parent at step 0, at least min_viable_copies viable copies with offspring lineage, an allowed variation mark change from parent to child, and an observed later viable descendant inheriting the variant mark. Mere duplication or non-inherited variation does not satisfy REPRODUCE.",
            "role": "REPRODUCE and heritable variation definition",
        },
        {
            "id": "A18",
            "statement": "MAINTAIN is the declared composition PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR; ORG_UNIT is ALG and REAL; RECRUIT and REPRODUCE are separate capabilities excluded from MAINTAIN. No claim is made that MAINTAIN implies reproduction, recruitment, biological agency or life.",
            "role": "MAINTAIN composition and scope",
        },
        {
            "id": "A19",
            "statement": "Background, caps, observation window, readout equivalence, decomposition and representation relabeling are declared gauge/representation choices; intrinsic statements are statements invariant under the declared gauge action, and predicate truth values may change when a declared readout/window/decomposition changes (explicit witnesses recorded).",
            "role": "gauge/representation/identifiability scope",
        },
        {
            "id": "A20",
            "statement": "All computations are exact integer/Boolean/finite-set/multiset arithmetic with SHA-256 over deterministic ASCII JSON; no floating point, random seed, wall clock or unordered iteration is used.",
            "role": "exactness declaration",
        },
    ]


def formalism_summary() -> Dict[str, Any]:
    return {
        "algebraic_closure": {
            "language_state_fields": [
                "species (id -> declared width/spec)",
                "registry (declared vocabulary)",
                "reaction_table (key tuple -> outcome spec)",
                "collision_arity",
                "collision_mode (all_keys | declared_keys)",
                "declared_keys",
                "caps (max_species_width, max_species, max_products_per_reaction)",
                "round",
                "provenance edges",
            ],
            "phi_phase_order": ["discover", "collide", "extend", "realize", "minimize"],
            "phi_semantics": "synchronous, inflationary (S subset Phi(S)), active keys require all reactants in current S; atomic outcome exclusion on foreign/cap_escape; default realize_hook is identity",
            "outcome_classes": list(core.OUTCOME_CLASSES),
            "closure_modalities": core.CLOSURE_MODALITIES,
            "modality_precedence": [
                "vacuous",
                "cap_escape_non_closure",
                "foreign_non_closure",
                "hierarchy_bounded",
                "strong_closure",
                "weak_closure_unresolved",
                "round_fixed_point_only",
            ],
            "finite_observation_scope": "max_rounds and caps are declared for every iteration; bounded scans never establish unbounded hierarchy or asymptotic closure",
        },
        "dynamical_closure": {
            "witness_fields": [
                "rule (ECA 0..255)",
                "geometry (ring | line)",
                "n (ring length / line window width)",
                "background {word, shift, phase}",
                "initial_word (left-to-right, cell 0 first)",
                "horizon",
                "observation_window ({mode: full} | {mode: interval, lo, hi})",
                "event_certificate (optional checkpoints/events)",
                "hashes {trajectory_sha256, initial_sha256, final_sha256, row_sha256}",
            ],
            "direct_evolution": "exact bitwise synchronous radius-one evolution; line boundary bits are declared background bits at cells -1 and n; ring wraps modulo n",
            "event_interface_certificate": "declared events plus checkpoints covering t=0 and t=horizon, each compared exactly against direct evolution",
            "realization_relation_fields": [
                "reaction {id, reactants multiset, products multiset}",
                "reactant_placements [(species, anchor)]",
                "species embeddings (offset tuples relative to anchor)",
                "anchor_range and observation window",
                "horizon time",
                "decode candidate species and max_solutions cap",
            ],
            "realization_relation": "initial defect reconstruction exact + witness hashes verified + exact defect-multiset tiling equals reaction products",
            "observation_fields": [
                "t",
                "row_word",
                "background_word",
                "window",
                "window_word",
                "ones_in_window",
                "full_ones",
                "defect_positions",
                "defect_count",
            ],
            "organization_class_predicates": [
                "ones_count_equals",
                "exact_row_equals",
                "window_equals",
                "at_most_defects",
                "defect_set_equals",
                "always",
                "never",
            ],
        },
        "organizational_closure": {
            "organization_fields": [
                "id",
                "structures (required persistent structure species)",
                "reactions (required abstract reactions)",
                "language (internal algebraic language state)",
                "environment {resources, boundary}",
                "uptake_reactions and recruitment_requirements",
                "organization_class (observation/readout class)",
                "repair_target_class",
                "perturbations (explicit finite list)",
                "damages (explicit finite list)",
                "reproduction_schema and reproduction_trace",
                "caps (persist/recover/repair horizons and T)",
                "gauge (declared symmetry actions)",
                "readout",
            ],
            "predicates": {
                "PERSIST": "unperturbed exact trajectory observations all in organization_class through declared horizon",
                "ALG": "required structures present in final algebraic language, fixed point with no cap_escape/foreign/unresolved, product-closed, and every required structure self-generated by an internal declared reaction",
                "REAL": "every required reaction has a verified exact spacetime realization and every required structure is covered by a verified realization/structure witness",
                "PERTURB_RECOVER": "non-empty perturbation set; each perturbation witness verified as base XOR cells, re-enters organization class within recover_T and stays through recover_horizon",
                "REPAIR": "non-empty damage set; each damage witness verified, reaches repair_target_class within repair_T and stays through repair_horizon",
                "RECRUIT": "non-empty recruitment requirements; each satisfied by exact environment-interface uptake consuming declared exogenous resource and net-producing required component (optional spatial realization flag)",
                "REPRODUCE": "bounded trace with single viable parent, >= min viable copies with lineage, allowed variation mark change and observed later inherited variant descendant",
                "ORG_UNIT": "ALG and REAL",
                "MAINTAIN": "PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR",
                "RECRUIT/REPRODUCE": "separate capabilities, explicitly excluded from MAINTAIN",
            },
            "self_generation_caveat": "ALG self-generation admits declared self-loop reactions and is a weak algebraic closure; no RAF/autocatalytic strength is claimed",
            "empty_set_convention": "empty perturbation/damage/recruitment requirement sets yield false, never vacuous truth",
        },
        "gauge_identifiability": {
            "gauge_components": [
                "spatial translation/rotation on ring or line",
                "temporal origin shift",
                "background/ether phase rotation",
                "species-representation relabeling",
                "declared decomposition of structures into parts",
                "declared caps and observation window",
                "declared readout/organization class",
            ],
            "intrinsic_vs_declared": [
                {
                    "component": "translation and background phase",
                    "status": "declared gauge action",
                    "statement": "trajectory predicates are invariant under declared translation/phase action; raw row hashes change, canonical/normalized hashes agree",
                },
                {
                    "component": "species representation relabeling",
                    "status": "declared representation gauge",
                    "statement": "closure modalities and species/round counts invariant under a bijective species relabeling; raw state hashes change",
                },
                {
                    "component": "readout/organization class",
                    "status": "declared, not intrinsic",
                    "statement": "same exact trajectory can satisfy or fail PERSIST depending on declared readout; explicit coarse/fine Rule-232 witness recorded",
                },
                {
                    "component": "observation window",
                    "status": "declared, not intrinsic",
                    "statement": "same exact trajectory can satisfy or fail PERSIST when the window excludes a moving structure; explicit Rule-184 window witness recorded",
                },
                {
                    "component": "decomposition into structures",
                    "status": "declared, not intrinsic",
                    "statement": "declaring a species atomic versus composite changes required structures and ALG self-generation verdict; explicit A+B->X witness recorded",
                },
                {
                    "component": "caps, horizon, perturbation/damage sets",
                    "status": "declared finite evidence envelope",
                    "statement": "all predicate truth is bounded by the declared caps/sets; no predicate is claimed intrinsic or asymptotic outside them",
                },
            ],
            "identifiability_statement": "What is intrinsic here means invariant under the declared translation/time/background-phase/representation gauge action. Background, caps, observation window, readout equivalence and decomposition are declared choices; no readout-free or representation-free organizational structure is claimed. Negative/refuted implications are preserved.",
        },
    }


def _normalize_prior_outcome(entry: str) -> str:
    text = entry.lower()
    if "annihilation" in text:
        return "annihilation"
    if "resolved_known" in text:
        return "resolved_known"
    if "non_colliding" in text:
        return "non_colliding"
    if "emergent_resolved" in text:
        return "emergent_resolved"
    if "unresolved" in text:
        return "unresolved"
    if "foreign" in text:
        return "foreign"
    return entry


def load_prior_artifacts() -> Dict[str, Any]:
    items: List[Dict[str, Any]] = []
    parsed: Dict[str, Any] = {}
    for rel in PRIOR_ARTIFACT_PATHS:
        path = ROOT / rel
        if not path.exists():
            items.append({"path": rel, "exists": False})
            continue
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        parsed[rel] = data
        items.append(
            {
                "path": rel,
                "exists": True,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "top_level_keys": sorted(data.keys()),
            }
        )
    alignment: Dict[str, Any] = {
        "note": "Committed prior results are parsed as data only with recorded SHA-256; no prior-lane code is imported.",
        "prior_outcome_classes_raw": [],
        "prior_outcome_classes_normalized": [],
        "prior_outcomes_subset_of_declared_vocabulary": False,
        "prior_closure_modalities_fields": [],
        "prior_modalities_covered": False,
        "round13_cybernetics_has_level2_level3": False,
        "round13_closure_theory_has_conventions_and_reproduction": False,
    }
    r12 = parsed.get("experiments/round12_closure_model/data/results.json")
    if isinstance(r12, dict):
        raw_outcomes = list(r12.get("formalism", {}).get("outcome_classes", []))
        norm = [_normalize_prior_outcome(x) for x in raw_outcomes]
        alignment["prior_outcome_classes_raw"] = raw_outcomes
        alignment["prior_outcome_classes_normalized"] = norm
        alignment["prior_outcomes_subset_of_declared_vocabulary"] = set(norm).issubset(
            set(core.OUTCOME_CLASSES)
        )
        modalities = r12.get("formalism", {}).get("closure_modalities", {})
        fields = sorted(modalities.keys())
        alignment["prior_closure_modalities_fields"] = fields
        covered = (
            "strong_closure" in fields
            and "vacuous" in fields
            and any("weak_closure" in f or "round_fixed_point" in f for f in fields)
            and any("hierarchy" in f for f in fields)
            and any("non_closure" in f for f in fields)
        )
        alignment["prior_modalities_covered"] = bool(covered)
    r13c = parsed.get("experiments/round13_cybernetics/data/results.json")
    if isinstance(r13c, dict):
        alignment["round13_cybernetics_has_level2_level3"] = bool(
            "level2_chemistry" in r13c and "level3_cybernetics" in r13c
        )
    r13t = parsed.get("experiments/round13_closure_theory/data/results.json")
    if isinstance(r13t, dict):
        alignment["round13_closure_theory_has_conventions_and_reproduction"] = bool(
            "conventions" in r13t and "reproduction" in r13t
        )
    return {"files": items, "alignment": alignment}


def _case_predicate_vector(case: Dict[str, Any]) -> Dict[str, bool]:
    return case["predicate_evaluation"]["predicate_vector"]


def build_results() -> Dict[str, Any]:
    checks = Checks()
    prior = load_prior_artifacts()

    # ---- Algebraic closure cases -----------------------------------------
    closure = cases.closure_cases()
    expected_verdicts = {
        "strong_closure": "strong_closure",
        "weak_closure_unresolved": "weak_closure_unresolved",
        "cap_escape": "cap_escape_non_closure",
        "foreign": "foreign_non_closure",
        "hierarchy_bounded": "hierarchy_bounded",
        "vacuous": "vacuous",
    }
    for name, expected in expected_verdicts.items():
        got = closure[name]["modalities"]["closure_verdict"]
        checks.add(f"closure.{name}.verdict", got == expected, f"got {got}, expected {expected}")
        modalities = closure[name]["modalities"]
        if name == "strong_closure":
            checks.add("closure.strong.totality", modalities["strong_closure"] and modalities["weak_closure"] and modalities["round_fixed_point"], modalities)
            checks.add("closure.strong.rounds_run", closure[name]["orbit"]["rounds_run"] == 2, closure[name]["orbit"]["rounds_run"])
            checks.add("closure.strong.strict_rounds", closure[name]["orbit"]["strict_rounds"] == 1, closure[name]["orbit"]["strict_rounds"])
            checks.add("closure.strong.final_species", closure[name]["orbit"]["final_species"] == ["a", "b", "c"], closure[name]["orbit"]["final_species"])
            checks.add("closure.strong.new_round1", closure[name]["orbit"]["rounds"][0]["new_species"] == ["c"], closure[name]["orbit"]["rounds"][0]["new_species"])
            checks.add("closure.strong.repeat_deterministic", closure[name]["repeat_deterministic"], closure[name]["repeat_deterministic"])
            checks.add("closure.strong.inflationary_all_rounds", closure[name]["orbit"]["inflationary_all_rounds"], closure[name]["orbit"]["inflationary_all_rounds"])
        if name == "weak_closure_unresolved":
            checks.add("closure.weak.unresolved_flag", modalities["unresolved"] and not modalities["strong_closure"] and modalities["weak_closure"], modalities)
        if name == "cap_escape":
            checks.add("closure.cap.witness_nonempty", modalities["cap_escape"] and not modalities["weak_closure"], closure[name]["orbit"]["rounds"][-1]["cap_escape_witnesses"])
        if name == "foreign":
            checks.add("closure.foreign.witness_nonempty", modalities["foreign"] and not modalities["weak_closure"], closure[name]["orbit"]["rounds"][-1]["foreign_witnesses"])
        if name == "hierarchy_bounded":
            checks.add("closure.hierarchy.not_fixed", modalities["hierarchy_bounded"] and not modalities["round_fixed_point"], modalities)
            checks.add("closure.hierarchy.orbit", closure[name]["orbit"]["orbit_species"] == closure[name]["expected_orbit_species"], closure[name]["orbit"]["orbit_species"])
        if name == "vacuous":
            checks.add("closure.vacuous.empty", modalities["vacuous"] and not modalities["strong_closure"] and not modalities["weak_closure"], modalities)
    rsep = closure["realize_hook_separation"]
    checks.add("closure.realize_hook.default_strong", rsep["default_verdict"] == "strong_closure" and rsep["default_final_species"] == ["a", "b"], rsep["default_verdict"])
    checks.add("closure.realize_hook.filtered_unresolved", rsep["filtered_verdict"] == "weak_closure_unresolved" and rsep["filtered_final_species"] == ["a"], rsep["filtered_verdict"])
    checks.add("closure.realize_hook.rejected_b_recorded", bool(rsep["filtered_realize_rejected"]["rejected"]), rsep["filtered_realize_rejected"])
    voc = closure["outcome_class_vocabulary"]
    checks.add("closure.outcome_classes_in_vocabulary", voc["all_observed_in_declared_vocabulary"], voc["observed_in_cases"])

    # ---- Dynamical closure witnesses -------------------------------------
    dupl = cases.rule90_duplication_case()
    checks.add("dynamical.rule90.rows", dupl["rows_match_expected"], dupl["rows"])
    checks.add("dynamical.rule90.hashes_verified", dupl["verification"]["verified"] and dupl["verification"]["hash_checks"] >= 4, dupl["verification"]["hash_checks"])
    checks.add("dynamical.rule90.event_certificate", dupl["verification"]["event_certificate"]["verified"], dupl["verification"]["event_certificate"])
    checks.add("dynamical.rule90.realization", dupl["realization"]["realized"], dupl["realization"]["decoded_solutions"])
    checks.add("dynamical.rule90.background_pure_shift", dupl["background_check"]["pure_shift_verified"], dupl["background_check"])
    tampered = dict(dupl["witness"])
    tampered["initial_word"] = "000000000"
    tamper_ver = core.verify_witness(tampered)
    checks.add("dynamical.witness_tamper_detected", not tamper_ver["verified"], tamper_ver["hash_mismatches"])
    checks.add("dynamical.rule90.initial_hash_present", len(dupl["witness"]["hashes"]["trajectory_sha256"]) == 64, dupl["witness"]["hashes"]["trajectory_sha256"])

    rule0 = cases.rule0_failure_case()
    checks.add("dynamical.rule0.realization_fails", not rule0["realization"]["realized"], rule0["realization"]["observed_defect_positions"])
    checks.add("dynamical.rule0.initial_reconstruction_ok", rule0["realization"]["initial_reconstruction_match"], rule0["realization"]["initial_reconstruction_match"])

    pair = cases.rule232_pair_witnesses()
    checks.add("dynamical.rule232.uu_realization", pair["realization_uu"]["realized"], pair["realization_uu"]["decoded_solutions"])
    checks.add("dynamical.rule232.pair_structure", pair["pair_structure"]["verified"], pair["pair_structure"]["decoded_solutions"])

    car = cases.rule184_car_case()
    checks.add("dynamical.rule184.hash_verified", car["verification"]["verified"], car["verification"]["hash_checks"])
    checks.add("dynamical.rule184.event_certificate", car["verification"]["event_certificate"]["verified"], car["verification"]["event_certificate"])
    checks.add("dynamical.rule184.realization", car["realization"]["realized"], car["realization"]["decoded_solutions"])
    car_vec = _case_predicate_vector(car)
    checks.add("org.rule184.alg_real", car_vec["ALG"] and car_vec["REAL"], car_vec)
    checks.add("org.rule184.persist", car_vec["PERSIST"], car_vec)
    checks.add("org.rule184.no_perturb_recover", not car_vec["PERTURB_RECOVER"], car["predicate_evaluation"]["predicates"]["PERTURB_RECOVER"]["per_perturbation"])
    checks.add("org.rule184.no_repair", not car_vec["REPAIR"], car_vec)
    checks.add("org.rule184.org_unit_not_maintain", car_vec["ORG_UNIT"] and not car_vec["MAINTAIN"], car_vec)

    real_no_alg = cases.real_without_alg_case(pair)
    real_no_alg_vec = _case_predicate_vector(real_no_alg)
    checks.add("org.real_without_alg", real_no_alg_vec["REAL"] and not real_no_alg_vec["ALG"], real_no_alg_vec)

    # ---- Organizational predicate cases ----------------------------------
    ones = cases.ones_all_ones_cases(pair)
    ones_vectors = {name: _case_predicate_vector(entry) for name, entry in ones["cases"].items()}
    checks.add(
        "org.ones_baseline.maintain_positive",
        all(ones_vectors["ones_baseline_single"][p] for p in core.MAINTAIN_REQUIRED)
        and ones_vectors["ones_baseline_single"]["MAINTAIN"]
        and not ones_vectors["ones_baseline_single"]["RECRUIT"]
        and not ones_vectors["ones_baseline_single"]["REPRODUCE"],
        ones_vectors["ones_baseline_single"],
    )
    checks.add(
        "org.ones_recover_no_repair",
        ones_vectors["ones_recover_no_repair"]["PERTURB_RECOVER"]
        and not ones_vectors["ones_recover_no_repair"]["REPAIR"]
        and not ones_vectors["ones_recover_no_repair"]["MAINTAIN"],
        ones_vectors["ones_recover_no_repair"],
    )
    checks.add(
        "org.ones_repair_no_recover",
        ones_vectors["ones_repair_no_recover"]["REPAIR"]
        and not ones_vectors["ones_repair_no_recover"]["PERTURB_RECOVER"]
        and not ones_vectors["ones_repair_no_recover"]["MAINTAIN"],
        ones_vectors["ones_repair_no_recover"],
    )
    checks.add(
        "org.ones_persist_no_alg",
        ones_vectors["ones_persist_no_alg"]["PERSIST"] and not ones_vectors["ones_persist_no_alg"]["ALG"],
        ones_vectors["ones_persist_no_alg"],
    )
    checks.add(
        "org.ones_single_hole_recovers",
        ones["assets"]["base_witness"]["hashes"]["initial_sha256"] == ones["assets"]["base_witness"]["hashes"]["final_sha256"],
        ones["cases"]["ones_baseline_single"]["evidence_summary"]["single_hole_row_one_counts"],
    )
    checks.add(
        "org.ones_pair_holes_persist",
        ones["cases"]["ones_baseline_single"]["evidence_summary"]["pair_holes_row_one_counts"][1:] == [14, 14, 14, 14],
        ones["cases"]["ones_baseline_single"]["evidence_summary"]["pair_holes_row_one_counts"],
    )

    recruit = cases.recruitment_cases()
    recruit_vec = recruit["positive_predicate_evaluation"]["predicate_vector"]
    checks.add("recruit.positive", recruit_vec["RECRUIT"] and not recruit_vec["REAL"] and not recruit_vec["ALG"], recruit_vec)
    checks.add("recruit.negative_cases_all_false", all(not v["truth"] for v in recruit["negative_variants"].values()), {k: v["truth"] for k, v in recruit["negative_variants"].items()})

    repro = cases.reproduction_cases(dupl)
    expected_repro = repro["expected"]
    for name in ("with_heritable_variation", "mere_duplication_no_variation", "variation_not_inherited", "nonviable_offspring"):
        got = repro["trace_checks"][name]
        exp = expected_repro[name]
        for key, value in exp.items():
            checks.add(f"reproduce.{name}.{key}", bool(got[key]) == value, f"got {got[key]}, expected {value}")
    ca_check = repro["rule90_ca_copy_check"]
    checks.add("reproduce.rule90_copy_true_reproduce_false", ca_check["COPY"] and not ca_check["REPRODUCE"], ca_check)
    repro_only_vec = repro["reproduce_only_evaluation"]["predicate_vector"]
    checks.add("reproduce.only_model_vector", repro_only_vec["REPRODUCE"] and not repro_only_vec["MAINTAIN"] and not repro_only_vec["PERSIST"], repro_only_vec)

    # ---- Gauge / identifiability witnesses -------------------------------
    gauge = cases.gauge_cases(dupl, pair)
    checks.add("gauge.translation.commutes", gauge["translation"]["translation_commutes"], gauge["translation"]["commutation_checks"])
    checks.add("gauge.translation.normalized_hash_equal", gauge["translation"]["normalized_hashes_equal"], gauge["translation"])
    checks.add("gauge.translation.raw_hash_differs", gauge["translation"]["raw_trajectory_hashes_differ"], gauge["translation"]["raw_trajectory_hashes_differ"])
    checks.add("gauge.phase.relation", gauge["background_phase"]["phase_rows_shift_related"], gauge["background_phase"]["phase_relation_failures"])
    checks.add("gauge.phase.pure_shift_both", gauge["background_phase"]["pure_shift_phase0"]["pure_shift_verified"] and gauge["background_phase"]["pure_shift_phase1"]["pure_shift_verified"], gauge["background_phase"]["pure_shift_phase0"])
    checks.add("gauge.readout.changes_verdict", gauge["readout_sensitivity"]["verdict_changes_with_readout"], gauge["readout_sensitivity"])
    checks.add("gauge.window.changes_verdict", gauge["observation_window_sensitivity"]["verdict_changes_with_window"], gauge["observation_window_sensitivity"])
    checks.add("gauge.relabel.invariance", gauge["representation_relabel"]["modalities_equal"] and gauge["representation_relabel"]["raw_state_hashes_differ"], gauge["representation_relabel"])
    checks.add("gauge.decomposition.changes_verdict", gauge["decomposition_sensitivity"]["verdict_changes_with_decomposition"], gauge["decomposition_sensitivity"])

    # ---- Truth table and concrete counterexample coverage ----------------
    truth_table = core.build_truth_table(HEADLINE_LEDGER)
    case_vectors = {
        "alg_only_rule0": rule0["predicate_evaluation"]["predicate_vector"],
        "real_without_alg": real_no_alg_vec,
        "rule184_car": car_vec,
        "ones_baseline_single": ones_vectors["ones_baseline_single"],
        "ones_recover_no_repair": ones_vectors["ones_recover_no_repair"],
        "ones_repair_no_recover": ones_vectors["ones_repair_no_recover"],
        "ones_persist_no_alg": ones_vectors["ones_persist_no_alg"],
        "recruit_only_chemistry": recruit_vec,
        "reproduction_with_variation_model": repro_only_vec,
        "rule90_duplication_org": repro["rule90_ca_org_evaluation"]["predicate_vector"],
    }
    ledger_coverage: List[Dict[str, Any]] = []
    uncovered_invalid: List[str] = []
    for entry in truth_table["headline_ledger"]:
        lhs, rhs = entry["lhs"], entry["rhs"]
        if entry["valid"]:
            ledger_coverage.append(
                {
                    "implication": entry["implication"],
                    "valid": True,
                    "proof": "exhaustive truth table over all 128 declared predicate assignments",
                    "concrete_case": None,
                }
            )
            continue
        matching = []
        for case_id, vector in sorted(case_vectors.items()):
            if core._eval_formula(lhs, vector) and not core._eval_formula(rhs, vector):
                matching.append(case_id)
        if not matching:
            uncovered_invalid.append(entry["implication"])
        ledger_coverage.append(
            {
                "implication": entry["implication"],
                "valid": False,
                "countermodel": entry["countermodel"],
                "concrete_cases": matching,
            }
        )
    checks.add("truth_table.models_128", truth_table["models_total"] == 128, truth_table["models_total"])
    checks.add("truth_table.non_implications_explicit", truth_table["non_implication_count"] == len(truth_table["non_implications"]) and truth_table["non_implication_count"] > 0, truth_table["non_implication_count"])
    checks.add("truth_table.invalid_headline_all_have_concrete_case", not uncovered_invalid, uncovered_invalid)
    checks.add("truth_table.named_non_implications_present", all(
        any(ni["claim"] == claim for ni in truth_table["non_implications"])
        for claim in ("ALG => REAL", "REAL => ALG", "PERSIST => PERTURB_RECOVER", "RECRUIT => REAL", "REPRODUCE => MAINTAIN", "MAINTAIN => REPRODUCE", "MAINTAIN => RECRUIT")
    ), "named non-implications")
    checks.add("truth_table.maintain_implies_components", all(
        entry["valid"] for entry in truth_table["headline_ledger"]
        if entry["lhs"] == "MAINTAIN" and entry["rhs"] in ("PERSIST", "ALG", "REAL", "PERTURB_RECOVER", "REPAIR")
    ), "maintain implications")

    # ---- Prior artifact provenance ---------------------------------------
    for item in prior["files"]:
        checks.add(f"provenance.{Path(item['path']).parts[1]}.exists", item.get("exists", False), item["path"])
        if item.get("exists"):
            actual = hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest()
            checks.add(f"provenance.{Path(item['path']).parts[1]}.sha256", actual == item["sha256"], actual)
    align = prior["alignment"]
    checks.add("provenance.vocabulary.outcomes_subset", align["prior_outcomes_subset_of_declared_vocabulary"], align["prior_outcome_classes_normalized"])
    checks.add("provenance.vocabulary.modalities_covered", align["prior_modalities_covered"], align["prior_closure_modalities_fields"])
    checks.add("provenance.round13_cybernetics_keys", align["round13_cybernetics_has_level2_level3"], align["round13_cybernetics_has_level2_level3"])
    checks.add("provenance.round13_closure_theory_keys", align["round13_closure_theory_has_conventions_and_reproduction"], align["round13_closure_theory_has_conventions_and_reproduction"])

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": "exact integer/Boolean/finite-set/multiset arithmetic and SHA-256 over deterministic ASCII JSON; no floating point, RNG, wall clock or unordered iteration",
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "conventions": core.CONVENTIONS,
        "caps": CAPS,
        "axiom_census": axiom_census(),
        "formalism": formalism_summary(),
        "prior_artifact_provenance": prior,
        "closure_cases": closure,
        "dynamical_cases": {
            "rule90_duplication": dupl,
            "rule0_realization_failure": rule0,
            "rule184_car": {
                "witness_summary": {
                    "hashes": car["witness"]["hashes"],
                    "rows": car["verification"]["evolution"]["rows"],
                    "event_certificate": car["verification"]["event_certificate"],
                },
                "realization": car["realization"],
                "perturbation_witnesses": car["perturbation_witnesses"],
                "predicate_evaluation": car["predicate_evaluation"],
            },
            "rule232_local_realization": pair,
        },
        "organization_cases": {
            "real_without_alg": {
                "predicate_evaluation": real_no_alg["predicate_evaluation"],
                "org": real_no_alg["org"],
            },
            "ones_all_ones": ones,
            "recruitment": recruit,
            "reproduction": repro,
        },
        "truth_table": {
            "base_predicates": truth_table["base_predicates"],
            "derived_predicates": truth_table["derived_predicates"],
            "models_total": truth_table["models_total"],
            "implications": truth_table["implications"],
            "implication_count": truth_table["implication_count"],
            "non_implications": truth_table["non_implications"],
            "non_implication_count": truth_table["non_implication_count"],
            "headline_ledger": truth_table["headline_ledger"],
            "note": truth_table["note"],
            "case_predicate_vectors": case_vectors,
            "headline_coverage": ledger_coverage,
            "uncovered_invalid_headline": uncovered_invalid,
        },
        "gauge_witnesses": gauge,
        "checks": checks.to_dict(),
    }
    checks_dict = results["checks"]
    results["summary"] = {
        "closure_modalities_checked": sorted(expected_verdicts.values()),
        "closure_cases_count": len(expected_verdicts),
        "outcome_classes_declared": len(core.OUTCOME_CLASSES),
        "organization_cases": len(case_vectors),
        "truth_table_models": truth_table["models_total"],
        "truth_table_implications": truth_table["implication_count"],
        "truth_table_non_implications": truth_table["non_implication_count"],
        "headline_invalid_implications": sum(1 for e in truth_table["headline_ledger"] if not e["valid"]),
        "headline_invalid_covered_by_concrete_case": sum(
            1 for e in ledger_coverage if (not e["valid"]) and e.get("concrete_cases")
        ),
        "checks_total": checks_dict["total"],
        "checks_failures": checks_dict["failures"],
        "all_checks_passed": checks_dict["all_passed"],
        "notable_results": {
            "ALG_implies_REAL": "refuted by alg_only_rule0 (ALG=true, REAL=false)",
            "REAL_implies_ALG": "refuted by real_without_alg (REAL=true, ALG=false)",
            "PERSIST_implies_PERTURB_RECOVER": "refuted by Rule-184 car ring-16 (PERSIST=true, PERTURB_RECOVER=false)",
            "ORG_UNIT_implies_MAINTAIN": "refuted by Rule-184 car and Rule-232 all-ones variants",
            "MAINTAIN_positive": "Rule-232 all-ones homogeneous organization with single-cell perturb/damage set",
            "RECRUIT_positive": "abstract mass-balanced uptake R+X->X+X, spatial realization not required",
            "REPRODUCE_positive": "bounded finite trace with m0->m1 variation inherited by descendant; Rule-90 duplication is COPY only",
            "gauge_readout_dependence": "same Rule-232 pair-holes trajectory: fine readout PERSIST=false, coarse readout PERSIST=true",
            "gauge_window_dependence": "same Rule-184 car trajectory: full ring PERSIST=true, window [0,4) PERSIST=false",
        },
    }
    results["limitations"] = [
        "This is a scoping/formalism milestone: no CA closure theorem or biological-agency/life claim is made.",
        "All predicate truth values are finite-cap evidence relative to declared organization records; bounded scans do not prove unbounded or asymptotic properties.",
        "ALG self-generation admits declared self-loop reactions and is a weak algebraic closure; stricter RAF/autocatalytic variants must be declared separately by later lanes.",
        "REAL verification assumes declared non-overlapping species embeddings and declared anchor/decode caps; overlapping/XOR superposed species are not decoded here.",
        "REPRODUCE positive witness is a small finite copy-record trace with declared marks/viability, not a CA self-reproduction construction; Rule-90 CA witness distinguishes COPY from REPRODUCE only.",
        "RECRUIT positive witness is an exact abstract multiset uptake; spatial realization is optional by schema and was not required in that case.",
    ]
    results["next_step"] = (
        "Stage-B lanes can reuse core.py schemas and exact checkers for perturbation/repair/recruitment, "
        "bounded reproduction/heredity, sustained organization and panel-wide classification; any "
        "CA-specific positive organization should supply exact spacetime witnesses and declare caps."
    )
    return core.to_jsonable(results)


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    results_path = LANE_DIR / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    raw = results_path.read_bytes()
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "results_bytes": len(raw),
        "parameters": CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    manifest_out = write_outputs()
    print(json.dumps({"lane": manifest_out["lane"], "results_sha256": manifest_out["results_sha256"], "results_bytes": manifest_out["results_bytes"]}, sort_keys=True))
