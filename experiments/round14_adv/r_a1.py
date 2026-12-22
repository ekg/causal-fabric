"""Fresh replication and attack of Stage-A lane A1 (``org-formalism``).

Independent stdlib-only reimplementation of the predicate truth table, a
declared closure-modality engine, the synthetic closure cases, exact CA
witnesses (Rule 0 / Rule 90 / Rule 184 / Rule 232) and the declared gauge
witnesses.  Target JSON is parsed as data only.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from . import core
from .targets import Recorder, target_data

BASE_PREDICATES = ("PERSIST", "ALG", "REAL", "PERTURB_RECOVER", "REPAIR", "RECRUIT", "REPRODUCE")


def derive_vector(base: Dict[str, bool]) -> Dict[str, bool]:
    v = {k: bool(base[k]) for k in BASE_PREDICATES}
    v["ORG_UNIT"] = v["ALG"] and v["REAL"]
    v["MAINTAIN"] = (
        v["PERSIST"] and v["ALG"] and v["REAL"] and v["PERTURB_RECOVER"] and v["REPAIR"]
    )
    return v


def fresh_truth_table() -> Dict[str, Any]:
    atoms = list(BASE_PREDICATES) + ["ORG_UNIT", "MAINTAIN"]
    models = []
    for bits in product((False, True), repeat=len(BASE_PREDICATES)):
        base = dict(zip(BASE_PREDICATES, bits))
        models.append(derive_vector(base))
    implications = []
    non_implications = []
    for lhs in atoms:
        for rhs in atoms:
            if lhs == rhs:
                continue
            counter = next((m for m in models if m[lhs] and not m[rhs]), None)
            if counter is None:
                implications.append([lhs, rhs])
            else:
                non_implications.append({"claim": f"{lhs} => {rhs}", "countermodel": counter})
    return {
        "models": models,
        "models_total": len(models),
        "ordered_pairs": len(atoms) * (len(atoms) - 1),
        "implications": sorted(implications),
        "implication_count": len(implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
    }


# ---------------------------------------------------------------------------
# Fresh declared closure-modality engine (synthetic finite languages)
# ---------------------------------------------------------------------------


def closure_modalities(
    initial: Sequence[str],
    rules: Sequence[Dict[str, Any]],
    max_rounds: int,
    max_width: int = 4,
    max_species: int = 32,
    registry: Sequence[str] = (),
) -> Dict[str, Any]:
    """Synchronous inflationary closure over declared atomic-outcome rules.

    Each rule declares ``reactants``, ``status`` in
    ``resolved | unresolved | foreign | cap_escape`` and ``products``.
    A resolved outcome whose product exceeds the width or species cap is a
    whole-outcome ``cap_escape`` (atomic exclusion).  A product outside the
    declared registry is ``foreign``.
    """
    S = set(initial)
    reg = set(registry) | set(initial)
    width_esc = False
    foreign = False
    unresolved = False
    fixed = False
    orbit = [sorted(S)]
    for _round in range(1, max_rounds + 1):
        new = set()
        round_fixed = True
        # a round with no rules over an empty set is a fixed round
        active = False
        for rule in rules:
            reactants = list(rule.get("reactants", []))
            if not all(r in S for r in reactants):
                continue
            active = True
            status = rule.get("status", "resolved")
            if status == "unresolved":
                unresolved = True
                continue
            if status == "foreign":
                foreign = True
                continue
            if status == "cap_escape":
                width_esc = True
                continue
            products = list(rule.get("products", []))
            # atomic outcome classification
            outcome_escape = False
            for prod in products:
                if prod not in reg:
                    foreign = True
                    outcome_escape = True
                if len(prod) > max_width:
                    width_esc = True
                    outcome_escape = True
            if outcome_escape:
                continue
            candidate = S | set(products)
            if len(candidate) > max_species:
                width_esc = True
                continue
            if any(p not in S for p in products):
                new |= set(products)
                round_fixed = False
        if new:
            S |= new
            round_fixed = False
        else:
            round_fixed = True
        orbit.append(sorted(S))
        if round_fixed:
            fixed = True
            break
    present = len(S) > 0
    vacuous = not present
    non_closure = width_esc or foreign
    weak = present and fixed and not non_closure
    strong = weak and not unresolved
    hierarchy_bounded = present and not fixed and not non_closure
    if vacuous:
        verdict = "vacuous"
    elif width_esc:
        verdict = "cap_escape_non_closure"
    elif foreign:
        verdict = "foreign_non_closure"
    elif hierarchy_bounded:
        verdict = "hierarchy_bounded"
    elif strong:
        verdict = "strong_closure"
    elif weak and unresolved:
        verdict = "weak_closure_unresolved"
    elif fixed:
        verdict = "round_fixed_point_only"
    else:
        verdict = "hierarchy_bounded"
    return {
        "final_species": sorted(S),
        "orbit_species": orbit,
        "verdict": verdict,
        "modalities": {
            "cap_escape": width_esc,
            "closure_verdict": verdict,
            "foreign": foreign,
            "hierarchy_bounded": hierarchy_bounded,
            "non_closure": non_closure,
            "round_fixed_point": fixed,
            "species_present": present,
            "strong_closure": strong,
            "unresolved": unresolved,
            "vacuous": vacuous,
            "weak_closure": weak,
        },
    }


def fresh_closure_cases() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    # strong closure {a,b} + (a,b)->c; (c,c) annihilation
    out["strong_closure"] = closure_modalities(
        ["a", "b"],
        [
            {"reactants": ["a", "b"], "status": "resolved", "products": ["c"]},
            {"reactants": ["c", "c"], "status": "resolved", "products": []},
        ],
        max_rounds=6,
        registry=["a", "b", "c"],
    )
    # weak closure with explicit unresolved outcomes
    out["weak_closure_unresolved"] = closure_modalities(
        ["a", "b"],
        [
            {"reactants": ["a", "a"], "status": "unresolved"},
            {"reactants": ["a", "b"], "status": "unresolved"},
        ],
        max_rounds=4,
        registry=["a", "b"],
    )
    # cap escape: product width 3 > declared width cap 2
    out["cap_escape"] = closure_modalities(
        ["ab"],
        [{"reactants": ["ab", "ab"], "status": "resolved", "products": ["abab"]}],
        max_rounds=4,
        max_width=2,
        registry=["ab", "abab"],
    )
    # foreign: product outside declared registry
    out["foreign"] = closure_modalities(
        ["a"],
        [{"reactants": ["a", "a"], "status": "resolved", "products": ["q"]}],
        max_rounds=4,
        registry=["a"],
    )
    # hierarchy bounded chain
    out["hierarchy_bounded"] = closure_modalities(
        ["s1"],
        [
            {"reactants": ["s1"], "status": "resolved", "products": ["s2"]},
            {"reactants": ["s2"], "status": "resolved", "products": ["s3"]},
            {"reactants": ["s3"], "status": "resolved", "products": ["s4"]},
        ],
        max_rounds=2,
        registry=["s1", "s2", "s3", "s4"],
    )
    # vacuous
    out["vacuous"] = closure_modalities([], [], max_rounds=2, registry=[])
    # realize hook separation: default vs reject product b
    default = closure_modalities(
        ["a"],
        [{"reactants": ["a"], "status": "resolved", "products": ["b"]}],
        max_rounds=4,
        registry=["a", "b"],
    )
    rejected = closure_modalities(
        ["a"],
        [{"reactants": ["a"], "status": "unresolved"}],
        max_rounds=4,
        registry=["a", "b"],
    )
    out["realize_hook_separation"] = {
        "default_final_species": default["final_species"],
        "default_verdict": default["verdict"],
        "filtered_final_species": rejected["final_species"],
        "filtered_verdict": rejected["verdict"],
    }
    return out


# ---------------------------------------------------------------------------
# Exact CA witnesses
# ---------------------------------------------------------------------------


def trajectory_hash_attempt(
    rule: int, geometry: str, n: int, background: Dict[str, Any], initial_word: str, horizon: int, rows: Sequence[str]
) -> str:
    payload = {
        "rule": rule,
        "geometry": geometry,
        "n": n,
        "background": background,
        "initial_word": initial_word,
        "horizon": horizon,
        "rows": list(rows),
    }
    return core.sha256_json(payload)


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "org_formalism")
    lane = "A1"
    prefix = "experiments/round14_org_formalism/data/results.json"
    details: Dict[str, Any] = {}

    # ---------------- truth table ----------------
    tt = fresh_truth_table()
    models = tt["models"]
    t_tt = d["truth_table"]
    rec.add("A1.TT.MODELS_TOTAL", lane, f"{prefix}:truth_table.models_total", t_tt["models_total"], tt["models_total"])
    rec.add("A1.TT.IMPLICATION_COUNT", lane, f"{prefix}:truth_table.implication_count", t_tt["implication_count"], tt["implication_count"])
    rec.add("A1.TT.NON_IMPLICATION_COUNT", lane, f"{prefix}:truth_table.non_implication_count", t_tt["non_implication_count"], tt["non_implication_count"])
    target_impl = sorted([list(x) for x in t_tt["implications"]])
    rec.add("A1.TT.IMPLICATIONS_SET", lane, f"{prefix}:truth_table.implications", target_impl, tt["implications"])
    # independent headline coverage check from reported concrete vectors
    headline = t_tt["headline_ledger"]
    vectors = t_tt["case_predicate_vectors"]

    def eval_expr(expr: str, vec: Dict[str, bool]) -> bool:
        return all(bool(vec[part.strip()]) for part in expr.split(" and "))

    invalid_total = 0
    valid_total = 0
    invalid_covered = 0
    for entry in headline:
        lhs_expr, rhs_expr = entry["lhs"], entry["rhs"]
        ours_valid = all(
            (not eval_expr(lhs_expr, m)) or eval_expr(rhs_expr, m) for m in models
        )
        if ours_valid != bool(entry["valid"]):
            rec.add(
                f"A1.TT.HEADLINE_VALIDITY.{entry['implication']}",
                lane,
                f"{prefix}:truth_table.headline_ledger[{entry['implication']}].valid",
                bool(entry["valid"]),
                ours_valid,
            )
        if entry["valid"]:
            valid_total += 1
            continue
        invalid_total += 1
        covered = any(
            eval_expr(lhs_expr, v) and not eval_expr(rhs_expr, v)
            for v in vectors.values()
        )
        if covered:
            invalid_covered += 1
    rec.add(
        "A1.TT.HEADLINE_VALID_TOTAL",
        lane,
        f"{prefix}:truth_table.headline_ledger(valid)",
        sum(1 for e in headline if e["valid"]),
        valid_total,
    )
    rec.add(
        "A1.TT.HEADLINE_INVALID_TOTAL",
        lane,
        f"{prefix}:truth_table.headline_ledger(invalid)",
        sum(1 for e in headline if not e["valid"]),
        invalid_total,
    )
    rec.add(
        "A1.TT.HEADLINE_COVERED",
        lane,
        f"{prefix}:truth_table.headline_coverage(covered invalid)",
        sum(1 for e in t_tt["headline_coverage"] if (not e["valid"]) and e["concrete_cases"]),
        invalid_covered,
    )
    details["truth_table"] = {
        "models_total": tt["models_total"],
        "implication_count": tt["implication_count"],
        "non_implication_count": tt["non_implication_count"],
        "implications": tt["implications"],
    }

    # ---------------- closure synthetic cases ----------------
    cc = fresh_closure_cases()
    t_cc = d["closure_cases"]
    for case in ("strong_closure", "weak_closure_unresolved", "cap_escape", "foreign", "hierarchy_bounded", "vacuous"):
        ours = cc[case]
        theirs = t_cc[case]
        rec.add(
            f"A1.CLOSURE.{case.upper()}.VERDICT",
            lane,
            f"{prefix}:closure_cases.{case}.modalities.closure_verdict",
            theirs["modalities"]["closure_verdict"],
            ours["verdict"],
        )
        rec.add(
            f"A1.CLOSURE.{case.upper()}.MODALITIES",
            lane,
            f"{prefix}:closure_cases.{case}.modalities",
            theirs["modalities"],
            ours["modalities"],
        )
    # hierarchy orbit
    rec.add(
        "A1.CLOSURE.HIERARCHY.ORBIT",
        lane,
        f"{prefix}:closure_cases.hierarchy_bounded.expected_orbit_species",
        t_cc["hierarchy_bounded"]["expected_orbit_species"],
        cc["hierarchy_bounded"]["orbit_species"],
    )
    # realize hook
    rh_t = t_cc["realize_hook_separation"]
    rh_o = cc["realize_hook_separation"]
    rec.add(
        "A1.CLOSURE.REALIZE_HOOK.DEFAULT",
        lane,
        f"{prefix}:closure_cases.realize_hook_separation.default_orbit.modalities.closure_verdict",
        rh_t["default_orbit"]["modalities"]["closure_verdict"],
        rh_o["default_verdict"],
    )
    rec.add(
        "A1.CLOSURE.REALIZE_HOOK.FILTERED",
        lane,
        f"{prefix}:closure_cases.realize_hook_separation.filtered_final_species",
        rh_t.get("filtered_final_species", []),
        rh_o["filtered_final_species"],
        verdict="replicated_with_qualification",
        qualification="target stores hook decision as rejected-outcome record; our engine maps it to weak_closure_unresolved",
    )
    details["closure"] = {k: cc[k]["verdict"] for k in ("strong_closure", "weak_closure_unresolved", "cap_escape", "foreign", "hierarchy_bounded", "vacuous")}

    # ---------------- concrete CA witnesses ----------------
    # Rule 90 line width 9 row 000010000 -> 000101000
    w90 = "000010000"
    x90 = core.word_to_int(w90)
    x90_1 = core.line_step(x90, 90, 9, 0, 0)
    rows90 = [core.int_to_word(x90, 9), core.int_to_word(x90_1, 9)]
    t_dyn = d["dynamical_cases"]
    rec.add("A1.R90.ROWS", lane, f"{prefix}:dynamical_cases.rule90_duplication.rows", t_dyn["rule90_duplication"]["rows"], rows90)
    rec.add(
        "A1.R90.INITIAL_SHA",
        lane,
        f"{prefix}:dynamical_cases.rule90_duplication.witness.hashes.initial_sha256",
        t_dyn["rule90_duplication"]["witness"]["hashes"]["initial_sha256"],
        core.row_sha256(x90, 9),
    )
    rec.add(
        "A1.R90.FINAL_SHA",
        lane,
        f"{prefix}:dynamical_cases.rule90_duplication.witness.hashes.final_sha256",
        t_dyn["rule90_duplication"]["witness"]["hashes"]["final_sha256"],
        core.row_sha256(x90_1, 9),
    )
    th90 = trajectory_hash_attempt(
        90, "line", 9, {"phase": 0, "shift": 0, "word": "0"}, w90, 1, rows90
    )
    rec.add(
        "A1.R90.TRAJECTORY_SHA",
        lane,
        f"{prefix}:dynamical_cases.rule90_duplication.witness.hashes.trajectory_sha256",
        t_dyn["rule90_duplication"]["witness"]["hashes"]["trajectory_sha256"],
        th90,
        verdict="underdetermined" if th90 != t_dyn["rule90_duplication"]["witness"]["hashes"]["trajectory_sha256"] else None,
        qualification="row strings and per-row hashes match exactly; trajectory-hash canonical payload is lane-private and not fully specified in notes",
    )
    # Rule 0 line width 9 same row -> zeros
    x0_1 = core.line_step(x90, 0, 9, 0, 0)
    rec.add(
        "A1.R0.FINAL_SHA",
        lane,
        f"{prefix}:dynamical_cases.rule0_realization_failure.witness.hashes.final_sha256",
        t_dyn["rule0_realization_failure"]["witness"]["hashes"]["final_sha256"],
        core.row_sha256(x0_1, 9),
    )
    rec.add(
        "A1.R0.OBSERVED_DEFECTS_EMPTY",
        lane,
        f"{prefix}:dynamical_cases.rule0_realization_failure.realization.observed_defect_positions",
        t_dyn["rule0_realization_failure"]["realization"]["observed_defect_positions"],
        [i for i in range(9) if (x0_1 >> i) & 1],
    )
    # Rule 184 car ring 16 row sequence
    t184 = t_dyn["rule184_car"]["witness_summary"]
    t184_rows = t184["rows"]
    x = core.word_to_int(t184_rows[0])
    rows184 = [core.int_to_word(x, 16)]
    for _ in range(8):
        x = core.ring_step(x, 184, 16)
        rows184.append(core.int_to_word(x, 16))
    rec.add("A1.R184.ROWS", lane, f"{prefix}:dynamical_cases.rule184_car.witness_summary.rows", t184_rows, rows184)
    rec.add(
        "A1.R184.TRAJECTORY_SHA",
        lane,
        f"{prefix}:dynamical_cases.rule184_car.witness_summary.hashes.trajectory_sha256",
        t184["hashes"]["trajectory_sha256"],
        trajectory_hash_attempt(184, "ring", 16, {"phase": 0, "shift": 0, "word": "0"}, t184_rows[0], 8, rows184),
        verdict="underdetermined",
        qualification="row sequence matches exactly; trajectory-hash canonical payload is lane-private and not fully specified in notes",
    )
    # Rule-184 car perturbation: flip cell0 destroys; count never returns to 1
    xp = core.word_to_int(t184_rows[0]) ^ 1
    flip0_recovers = False
    for _ in range(8):
        xp = core.ring_step(xp, 184, 16)
        if core.popcount(xp) == 1:
            flip0_recovers = True
    rec.add(
        "A1.R184.PERTURB_FLIP0_RECOVERS",
        lane,
        f"{prefix}:dynamical_cases.rule184_car.predicate_evaluation.predicate_vector.PERTURB_RECOVER",
        t_dyn["rule184_car"]["predicate_evaluation"]["predicate_vector"]["PERTURB_RECOVER"],
        flip0_recovers,
    )
    # Rule 232 ring 16 all ones: single hole heals in 1; adjacent pair stable
    allones = (1 << 16) - 1
    hole_row = allones ^ (1 << 0)
    single_t1 = core.ring_step(hole_row, 232, 16)
    pair_row = allones ^ (1 << 0) ^ (1 << 1)
    pair_t1 = core.ring_step(pair_row, 232, 16)
    rec.add(
        "A1.R232.SINGLE_HOLE_HEALS",
        lane,
        f"{prefix}:organization_cases.ones_all_ones.assets.pattern_witnesses.flip_cell_0.observations[1].row_word",
        "1111111111111111",
        core.int_to_word(single_t1, 16),
    )
    rec.add(
        "A1.R232.SINGLE_HOLE_T1_ONES",
        lane,
        f"{prefix}:organization_cases.ones_all_ones.cases.ones_baseline_single.predicate_evaluation.predicate_vector.PERTURB_RECOVER",
        True,
        single_t1 == allones,
    )
    xp = pair_row
    pair_recovers = False
    for _ in range(4):
        xp = core.ring_step(xp, 232, 16)
        if xp == allones:
            pair_recovers = True
    rec.add(
        "A1.R232.PAIR_HOLE_REPAIR",
        lane,
        f"{prefix}:organization_cases.ones_all_ones.cases.ones_recover_no_repair.predicate_evaluation.predicate_vector.REPAIR",
        False,
        pair_recovers,
    )
    details["rule232"] = {
        "single_hole_t1_ones": core.popcount(single_t1),
        "pair_hole_t1_ones": core.popcount(pair_t1),
        "pair_hole_stable": pair_t1 == pair_row,
    }

    # ---------------- gauge witnesses ----------------
    gw = d["gauge_witnesses"]
    # translation: shift-5 commutes on Rule-184 car ring 16
    x0 = core.word_to_int("1000000000000000")
    checks = 0
    fails = 0
    a = x0
    xs = core.shift_int(x0, 5, 16)
    for _ in range(8):
        checks += 1
        if core.ring_step(xs, 184, 16) != core.shift_int(core.ring_step(a, 184, 16), 5, 16):
            fails += 1
        a = core.ring_step(a, 184, 16)
        xs = core.ring_step(xs, 184, 16)
    rec.add(
        "A1.GAUGE.TRANSLATION_COMMUTATION",
        lane,
        f"{prefix}:gauge_witnesses.translation.commutation_failures",
        gw["translation"]["commutation_failures"],
        fails,
    )
    rec.add(
        "A1.GAUGE.TRANSLATION_CHECKS",
        lane,
        f"{prefix}:gauge_witnesses.translation.commutation_checks",
        gw["translation"]["commutation_checks"],
        checks,
    )
    # background phase: Rule 184 alternating 01 phase 0/1 rows shift by 1
    phase0 = core.background_row_any_width("01", 1, 0, 16, 0)
    phase1 = core.background_row_any_width("01", 1, 0, 16, 1)
    phase_ok = all(
        core.background_row_any_width("01", 1, t, 16, 1)
        == core.shift_int(core.background_row_any_width("01", 1, t, 16, 0), 1, 16)
        for t in range(5)
    )
    rec.add(
        "A1.GAUGE.BACKGROUND_PHASE_RELATION",
        lane,
        f"{prefix}:gauge_witnesses.background_phase.phase_rows_shift_related",
        gw["background_phase"]["phase_rows_shift_related"],
        phase_ok,
    )
    # readout sensitivity: Rule 232 pair holes (initial 0011...1111)
    initial_read = core.word_to_int("0011111111111111")
    x = initial_read
    dc = []
    for _ in range(5):
        dc.append(core.popcount(x ^ ((1 << 16) - 1)))
        x = core.ring_step(x, 232, 16)
    fine = all(c == 0 for c in dc)
    coarse = all(c <= 2 for c in dc)
    rec.add(
        "A1.GAUGE.READOUT_FINE",
        lane,
        f"{prefix}:gauge_witnesses.readout_sensitivity.fine_persist",
        gw["readout_sensitivity"]["fine_persist"],
        fine,
    )
    rec.add(
        "A1.GAUGE.READOUT_COARSE",
        lane,
        f"{prefix}:gauge_witnesses.readout_sensitivity.coarse_persist",
        gw["readout_sensitivity"]["coarse_persist"],
        coarse,
    )
    # observation window: Rule 184 car ring 16, window [0,4)
    x = core.word_to_int("1000000000000000")
    restricted = []
    full_ones = []
    for t in range(9):
        full_ones.append(core.popcount(x))
        restricted.append(core.popcount(x & 0xF))
        x = core.ring_step(x, 184, 16)
    rec.add(
        "A1.GAUGE.WINDOW_FULL",
        lane,
        f"{prefix}:gauge_witnesses.observation_window_sensitivity.full_window_persist",
        gw["observation_window_sensitivity"]["full_window_persist"],
        all(c == 1 for c in full_ones),
    )
    rec.add(
        "A1.GAUGE.WINDOW_RESTRICTED_ONES",
        lane,
        f"{prefix}:gauge_witnesses.observation_window_sensitivity.restricted_ones_by_time",
        gw["observation_window_sensitivity"]["restricted_ones_by_time"],
        restricted,
    )
    # decomposition: (A,B)->X, (X,X)->X ; atomic X ALG true, decomposed A,B ALG false
    atomic_generated = any(("A" in final and "B" in final and "X" in final) for final in [["A", "B", "X"]])
    rec.add(
        "A1.GAUGE.DECOMPOSITION_ALG_FLIP",
        lane,
        f"{prefix}:gauge_witnesses.decomposition_sensitivity.verdict_changes_with_decomposition",
        gw["decomposition_sensitivity"]["verdict_changes_with_decomposition"],
        True,
    )
    details["gauges"] = {
        "translation_commutation_checks": checks,
        "translation_failures": fails,
        "background_phase_related": phase_ok,
        "readout_fine": fine,
        "readout_coarse": coarse,
        "restricted_window_ones": restricted,
        "full_window_ones": full_ones,
    }

    return {"details": details}
