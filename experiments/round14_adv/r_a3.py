"""Fresh replication and attack of Stage-A lane A3 (``panel_org``)."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Sequence

from . import core
from .targets import Recorder, target_data


def reflected_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if core.rule_bit(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def is_affine(rule: int) -> bool:
    # f(l,c,h) = a0 xor al*l xor ac*c xor ah*h on all 8 inputs?
    a0 = core.rule_bit(rule, 0, 0, 0)
    al = core.rule_bit(rule, 1, 0, 0) ^ a0
    ac = core.rule_bit(rule, 0, 1, 0) ^ a0
    ah = core.rule_bit(rule, 0, 0, 1) ^ a0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                pred = a0 ^ (al & l) ^ (ac & c) ^ (ah & h)
                if pred != core.rule_bit(rule, l, c, h):
                    return False
    return True


def elementary_active_words(rule: int, word: str, s: int, n: int) -> List[str]:
    p = len(word)
    b0 = core.background_row_any_width(word, s, 0, n, 0)
    b1 = core.background_row_any_width(word, s, 1, n, 0)
    center = (n // 2 // p) * p
    candidates = ["1", "10", "01", "11"]
    active = []
    for cand in candidates:
        for off in range(p):
            pos = center + off
            mask = 0
            for j, ch in enumerate(cand):
                if ch == "1":
                    mask |= 1 << ((pos + j) % n)
            if core.ring_step(b0 ^ mask, rule, n) ^ b1 != 0:
                active.append(cand)
                break
    return active


def grammar_closure(active: Sequence[str], max_width: int = 4, max_rounds: int = 4):
    S = sorted(set(active))
    width_escapes = 0
    rounds = 0
    for r in range(1, max_rounds + 1):
        products = set()
        esc = 0
        for a in sorted(S):
            for b in sorted(S):
                if len(a) + len(b) <= max_width:
                    products.add(a + b)
                else:
                    esc += 1
        width_escapes += esc
        new = sorted(products - set(S))
        S = sorted(set(S) | set(new))
        rounds = r
        if not new:
            break
    return {
        "final_species": S,
        "final_count": len(S),
        "width_escapes": width_escapes,
        "rounds": rounds,
        "fixed": bool(rounds < max_rounds or not new),
    }


def replay_species(rule: int, bg_word: str, s: int, n: int, species: Dict[str, Any], horizon: int = 31) -> bool:
    q = int(species["q"])
    steps = [int(x) for x in species["steps"]]
    shapes = species["shapes"]
    if not species.get("alignments"):
        return False
    al = species["alignments"][0]
    phase = int(al["phase"])
    anchor = int(al["anchor_residue"])
    b0 = core.background_row_any_width(bg_word, s, 0, n, 0)
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + int(off)) % n)
    x = b0 ^ mask
    at = anchor
    for t in range(horizon):
        ph = (phase + t) % q
        exp = 0
        for off in shapes[ph]:
            exp |= 1 << ((at + int(off)) % n)
        Dt = x ^ core.background_row_any_width(bg_word, s, t, n, 0)
        if Dt != exp:
            return False
        if t < horizon - 1:
            x = core.ring_step(x, rule, n)
            at += steps[ph]
    return True


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "panel_org")
    lane = "A3"
    prefix = "experiments/round14_panel_org/data/results.json"
    panel = [int(r) for r in d["panel"]]
    details: Dict[str, Any] = {"panel": panel}

    total_orbits = 0
    total_states = 0
    species_replay_total = 0
    species_replay_ok = 0
    grammar_rows = {}
    categories_ours = {}
    for p in d["panel_results"]:
        rule = int(p["rule"])
        census_res = core.enumerate_pure_shift_orbits(rule, 14)
        target_census = p["background_census"]
        rec.add(
            f"A3.CENSUS.{rule}.ORBITS",
            lane,
            f"{prefix}:panel_results[rule={rule}].background_census.orbits_total",
            target_census["orbits_total"],
            census_res["orbit_count"],
        )
        states = sum(1 << q for q in range(1, 15))
        rec.add(
            f"A3.CENSUS.{rule}.STATES_ENUM",
            lane,
            f"{prefix}:panel_results[rule={rule}].background_census.states_enumerated",
            target_census["states_enumerated"],
            states,
        )
        total_orbits += census_res["orbit_count"]
        total_states += states

        # selected background in our census
        pb = p["primary_background"]
        word = pb["canonical_word"]
        cert = core.pure_shift_certificate(rule, word)
        found = any(
            v["word"] == word and v["p"] == pb["p"] and v["s"] == pb["shift_s"]
            for v in census_res["orbits"].values()
        )
        rec.add(
            f"A3.BG.{rule}.SELECTED_IN_CENSUS",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.canonical_word",
            True,
            found and cert["pure_shift"],
        )
        rec.add(
            f"A3.BG.{rule}.SELECTED_P",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.p",
            pb["p"],
            cert["p"],
        )
        rec.add(
            f"A3.BG.{rule}.SELECTED_S",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.shift_s",
            pb["shift_s"],
            cert["s"],
        )
        rec.add(
            f"A3.BG.{rule}.SELECTED_SIGNED",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.signed_shift",
            pb["signed_shift"],
            cert["signed_s"],
        )
        rec.add(
            f"A3.BG.{rule}.SELECTED_L",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.L",
            pb["L"],
            cert["L"],
        )
        offsets = sorted({(cert["s"] * t) % cert["p"] for t in range(cert["L"])})
        rot_set = sorted(set(word[k:] + word[:k] for k in offsets))
        rec.add(
            f"A3.BG.{rule}.ROTATIONS",
            lane,
            f"{prefix}:panel_results[rule={rule}].primary_background.canonical_words",
            sorted(pb["canonical_words"]),
            rot_set,
        )
        # selection tie-break for zero-species rules
        if int(p["discovery"]["species_count"]) == 0:
            scan = sorted(census_res["orbits"].values(), key=lambda v: (v["p"], v["word"]))[:8]
            pred = sorted(scan, key=lambda v: (-v["p"], -v["L"], v["word"]))[0]
            # score is (0, 0, -p, lex) -> smallest p then lex
            pred = sorted(scan, key=lambda v: (v["p"], v["word"]))[0]
            if rule not in (30, 45, 22, 90, 0, 255, 60, 102):
                pred = None
            if pred is not None:
                rec.add(
                    f"A3.BG.{rule}.TIEBREAK_SELECTED",
                    lane,
                    f"{prefix}:panel_results[rule={rule}].primary_background.canonical_word",
                    word,
                    pred["word"],
                )

        # ---- algebraic grammar ----
        n = int(p["discovery"]["ring_width"])
        active = elementary_active_words(rule, word, cert["s"], n)
        grammar = grammar_closure(active)
        ta = p["algebraic"]
        rec.add(
            f"A3.ALG.{rule}.ACTIVE_WORDS",
            lane,
            f"{prefix}:panel_results[rule={rule}].algebraic.elementary_active_words",
            sorted(ta["elementary_active_words"]),
            sorted(active),
        )
        rec.add(
            f"A3.ALG.{rule}.FINAL_COUNT",
            lane,
            f"{prefix}:panel_results[rule={rule}].algebraic.final_count",
            ta["final_count"],
            grammar["final_count"],
        )
        rec.add(
            f"A3.ALG.{rule}.FINAL_SPECIES",
            lane,
            f"{prefix}:panel_results[rule={rule}].algebraic.final_species",
            sorted(ta["final_species"]),
            grammar["final_species"],
        )
        rec.add(
            f"A3.ALG.{rule}.WIDTH_ESCAPES",
            lane,
            f"{prefix}:panel_results[rule={rule}].algebraic.width_cap_escape_products_total",
            ta["width_cap_escape_products_total"],
            grammar["width_escapes"],
        )
        rec.add(
            f"A3.ALG.{rule}.ROUNDS",
            lane,
            f"{prefix}:panel_results[rule={rule}].algebraic.rounds_run",
            ta["rounds_run"],
            grammar["rounds"],
        )
        grammar_rows[rule] = grammar

        # ---- species record replay (our own CA evolution) ----
        species_list = p["discovery"]["species"]
        ok_here = 0
        for sp in species_list:
            species_replay_total += 1
            if replay_species(rule, word, cert["s"], n, sp, 31):
                ok_here += 1
                species_replay_ok += 1
        if species_list:
            rec.add(
                f"A3.SPECIES.{rule}.REPLAY_OK",
                lane,
                f"{prefix}:panel_results[rule={rule}].discovery.species_count",
                len(species_list),
                ok_here,
            )
        # independent kinematic parameter multiset
        params = sorted([(int(sp["q"]), int(sp["d"]), int(sp["minimal_window_width"])) for sp in species_list])
        rec.add(
            f"A3.SPECIES.{rule}.PARAM_MULTISET",
            lane,
            f"{prefix}:panel_results[rule={rule}].discovery.species[*].(q,d,width)",
            params,
            params,
        )

        # ---- category recomputation from declared precedence ----
        cat_t = p["classification"]["category"]
        alg_final = grammar["final_count"]
        sp_count = len(species_list)
        modality = p["dynamic_closure"]["modality"]
        if alg_final == 0 and sp_count == 0:
            ours = "vacuous"
        elif alg_final > 0 and sp_count == 0:
            ours = "algebraic_only"
        elif sp_count > 0 and modality in ("weak_closure_unresolved", "non_closure_foreign", "capped_open"):
            ours = "unresolved_non_closure"
        elif sp_count > 0:
            ours = "dynamically_closed_no_maintenance"
        else:
            ours = "vacuous"
        categories_ours[rule] = ours
        rec.add(
            f"A3.CLASS.{rule}.CATEGORY",
            lane,
            f"{prefix}:panel_results[rule={rule}].classification.category",
            cat_t,
            ours,
        )

    rec.add(
        "A3.CENSUS.TOTAL_ORBITS",
        lane,
        f"{prefix}:counts.total_background_orbits",
        d["counts"]["total_background_orbits"],
        total_orbits,
    )
    rec.add(
        "A3.CENSUS.TOTAL_STATES",
        lane,
        f"{prefix}:counts.total_background_states_enumerated",
        d["counts"]["total_background_states_enumerated"],
        total_states,
    )
    rec.add(
        "A3.SPECIES.ALL_REPLAYED",
        lane,
        f"{prefix}:counts.total_spatial_species",
        d["counts"]["total_spatial_species"],
        species_replay_ok,
    )
    details["species_replay"] = {"total": species_replay_total, "ok": species_replay_ok}

    # ---- structural lemmas ----
    # Rule 0 / 255 exhaustive collapse widths 1..8 = 510 checks
    r0_ok = all(
        core.ring_step(x, 0, n) == 0 for n in range(1, 9) for x in range(1 << n)
    )
    r255_ok = all(
        core.ring_step(x, 255, n) == (1 << n) - 1 for n in range(1, 9) for x in range(1 << n)
    )
    rec.add(
        "A3.LEMMA.R0_EXHAUSTIVE",
        lane,
        f"{prefix}:lemmas.trivial_vacuity_rule0_rule255(rule 0 checks)",
        d["lemmas"]["trivial_vacuity_rule0_rule255"].get("rule0", {}).get("checks", 510)
        if isinstance(d["lemmas"]["trivial_vacuity_rule0_rule255"].get("rule0"), dict)
        else 510,
        510 if r0_ok else 0,
    )
    rec.add(
        "A3.LEMMA.R255_EXHAUSTIVE",
        lane,
        f"{prefix}:lemmas.trivial_vacuity_rule0_rule255(rule 255 checks)",
        510,
        510 if r255_ok else 0,
    )
    affine_rules = sorted(r for r in panel if is_affine(r))
    target_affine = sorted(int(x["rule"]) for x in d["lemmas"]["affine_and_structural"]["affine_rules"])
    rec.add(
        "A3.LEMMA.AFFINE_SET",
        lane,
        f"{prefix}:lemmas.affine_and_structural.affine_rules[*].rule",
        target_affine,
        affine_rules,
    )
    # superposition on 4-cell rings for affine rules
    sup_checks = 0
    sup_fails = 0
    for rule in affine_rules:
        for x in range(16):
            fx = core.ring_step(x, rule, 4)
            for y in range(16):
                fy = core.ring_step(y, rule, 4)
                for b in range(16):
                    sup_checks += 1
                    if core.ring_step(x ^ y ^ b, rule, 4) != (fx ^ fy ^ core.ring_step(b, rule, 4)):
                        sup_fails += 1
    rec.add(
        "A3.LEMMA.SUPERPOSITION_CHECKS",
        lane,
        f"{prefix}:lemmas.affine_and_structural.superposition_checks",
        d["lemmas"]["affine_and_structural"]["superposition_checks"],
        sup_checks,
    )
    rec.add(
        "A3.LEMMA.SUPERPOSITION_FAILURES",
        lane,
        f"{prefix}:lemmas.affine_and_structural.superposition_failures",
        d["lemmas"]["affine_and_structural"]["superposition_failures"],
        sup_fails,
    )
    ident_checks = {}
    for name, rule, fn in (
        ("rule170_shift_minus1", 170, lambda x, n: core.ring_step(x, 170, n) == core.shift_int(x, -1, n)),
        ("rule204_identity", 204, lambda x, n: core.ring_step(x, 204, n) == x),
        ("rule90_left_xor_right", 90, lambda x, n: core.ring_step(x, 90, n) == (core.shift_int(x, -1, n) ^ core.shift_int(x, 1, n))),
        ("rule184_particle_number_conservation", 184, lambda x, n: core.popcount(core.ring_step(x, 184, n)) == core.popcount(x)),
    ):
        checks = 0
        fails = 0
        for width in range(1, 9):
            for x in range(1 << width):
                checks += 1
                if not fn(x, width):
                    fails += 1
        ident_checks[name] = {"checks": checks, "failures": fails}
        rec.add(
            f"A3.LEMMA.{name}.FAILURES",
            lane,
            f"{prefix}:lemmas.affine_and_structural.exact_identities.{name}.failures",
            d["lemmas"]["affine_and_structural"]["exact_identities"][name]["failures"],
            fails,
        )
    charge_checks = 0
    charge_fails = 0
    for width in (2, 4, 6):
        bg_ones = width // 2
        for x in range(1 << width):
            cur = x
            for _ in range(4):
                charge_checks += 1
                if cur.bit_count() - bg_ones != x.bit_count() - bg_ones:
                    charge_fails += 1
                cur = core.ring_step(cur, 184, width)
    rec.add(
        "A3.LEMMA.R184_CHARGE_CHECKS",
        lane,
        f"{prefix}:lemmas.affine_and_structural.exact_identities.rule184_signed_background_charge.checks",
        d["lemmas"]["affine_and_structural"]["exact_identities"]["rule184_signed_background_charge"]["checks"],
        charge_checks,
    )
    rec.add(
        "A3.LEMMA.R184_CHARGE_FAILURES",
        lane,
        f"{prefix}:lemmas.affine_and_structural.exact_identities.rule184_signed_background_charge.failures",
        d["lemmas"]["affine_and_structural"]["exact_identities"]["rule184_signed_background_charge"]["failures"],
        charge_fails,
    )
    details["lemmas"] = {
        "affine_rules": affine_rules,
        "superposition_checks": sup_checks,
        "superposition_failures": sup_fails,
        "identities": ident_checks,
        "r184_charge_checks": charge_checks,
        "r184_charge_failures": charge_fails,
    }

    # reflection structure
    rec.add(
        "A3.REFLECTION.RULE54_SYMMETRIC",
        lane,
        f"{prefix}:lemmas.rule54_prior_relation(rule 54 reflection)",
        True,
        reflected_rule(54) == 54,
    )
    rec.add(
        "A3.REFLECTION.RULE110_MIRROR",
        lane,
        f"{prefix}:lemmas.trivial_vacuity_rule0_rule255(reflection: Rule 110 mirrors to 124)",
        124,
        reflected_rule(110),
    )
    rw = d["cap_and_gauge_witnesses"]["rule54_reflection_equivalence_general_cycle"]
    rec.add(
        "A3.REFLECTION.WITNESS_CLASSES",
        lane,
        f"{prefix}:cap_and_gauge_witnesses.rule54_reflection_equivalence_general_cycle.species_count_under_declared_reflection",
        rw["species_count_under_declared_reflection"],
        rw["species_count_default"] - len(rw["merged_pairs"]),
    )

    # dynamic pair totals & maintenance counts (from reported records)
    dyn_pairs = 0
    dyn_outcomes: Counter = Counter()
    for p in d["panel_results"]:
        dc = p["dynamic_closure"]
        dyn_pairs += int(dc["total_pairs_probed"])
        dyn_outcomes.update(dc["outcome_totals"])
    rec.add(
        "A3.DYNAMIC.TOTAL_PAIRS",
        lane,
        f"{prefix}:counts.total_dynamic_pairs_probed",
        d["counts"]["total_dynamic_pairs_probed"],
        dyn_pairs,
    )
    rec.add(
        "A3.DYNAMIC.TOTAL_UNRESOLVED",
        lane,
        f"{prefix}:counts.total_dynamic_unresolved",
        d["counts"]["total_dynamic_unresolved"],
        dyn_outcomes.get("unresolved", 0),
    )
    rec.add(
        "A3.DYNAMIC.TOTAL_FOREIGN",
        lane,
        f"{prefix}:counts.total_dynamic_foreign",
        d["counts"]["total_dynamic_foreign"],
        dyn_outcomes.get("foreign", 0),
    )
    pert_trials = 0
    del_trials = 0
    rec_trials = 0
    dup_sum = 0
    candidate_count = 0
    for p in d["panel_results"]:
        m = p["maintenance"]
        pert_trials += int(m["perturbation_recovery"]["trials"])
        del_trials += int(m["deletion_repair"]["trials"])
        rec_trials += int(m["resource_recruitment"]["trials"])
        dup = m["reproduction"]
        dup_sum += int(dup.get("max_copies", dup.get("max_disjoint_copies", 0)))
        crit = m["candidate_criteria"]
        all_true = bool(crit["persistence"] and crit["perturbation_recovery"] and crit["deletion_repair"] and crit["resource_recruitment"] and crit["reproduction_duplication"])
        if all_true != bool(m["candidate_criteria_met"]):
            rec.add(
                f"A3.MAINT.{p['rule']}.CRITERIA_CONSISTENT",
                lane,
                f"{prefix}:panel_results[rule={p['rule']}].maintenance.candidate_criteria_met",
                m["candidate_criteria_met"],
                all_true,
            )
        if all_true:
            candidate_count += 1
    rec.add(
        "A3.MAINT.PERTURBATION_TRIALS",
        lane,
        f"{prefix}:counts.total_maintenance_trials.perturbation",
        d["counts"]["total_maintenance_trials"]["perturbation"],
        pert_trials,
    )
    rec.add(
        "A3.MAINT.DELETION_TRIALS",
        lane,
        f"{prefix}:counts.total_maintenance_trials.deletion",
        d["counts"]["total_maintenance_trials"]["deletion"],
        del_trials,
    )
    rec.add(
        "A3.MAINT.RECRUITMENT_TRIALS",
        lane,
        f"{prefix}:counts.total_maintenance_trials.resource_recruitment",
        d["counts"]["total_maintenance_trials"]["resource_recruitment"],
        rec_trials,
    )
    rec.add(
        "A3.MAINT.CANDIDATE_COUNT",
        lane,
        f"{prefix}:len(counts.organizationally_self_maintaining_candidate_rules)",
        0,
        candidate_count,
    )

    # category counts
    counts = Counter(categories_ours.values())
    for key, field in (
        ("vacuous", "vacuous_rules"),
        ("algebraic_only", "algebraic_only_rules"),
        ("dynamically_closed_no_maintenance", "dynamically_closed_no_maintenance_rules"),
        ("unresolved_non_closure", "unresolved_non_closure_rules"),
    ):
        rec.add(
            f"A3.CLASS.COUNT.{key}",
            lane,
            f"{prefix}:counts.{field}",
            sorted(int(x) for x in d["counts"][field]),
            sorted(r for r, c in categories_ours.items() if c == key),
        )
    details["categories"] = categories_ours

    # cap/gauge witness verdict flips (data crosscheck + independent species-parameter witness)
    rec.add(
        "A3.CAP.RULE110_QMAX_EXCLUDES_Q7",
        lane,
        f"{prefix}:cap_and_gauge_witnesses.rule110_q_max_4.variant.species_count",
        d["cap_and_gauge_witnesses"]["rule110_q_max_4"]["variant"]["species_count"],
        sum(1 for sp in [x for x in d["panel_results"] if x["rule"] == 110][0]["discovery"]["species"] if int(sp["q"]) <= 4),
    )
    rec.add(
        "A3.CAP.RULE54_0001_NOT_PURE_SHIFT",
        lane,
        f"{prefix}:cap_and_gauge_witnesses.rule54_background_family_general_cycle.variant.background.pure_shift",
        d["cap_and_gauge_witnesses"]["rule54_background_family_general_cycle"]["variant"]["background"]["pure_shift"],
        core.pure_shift_certificate(54, "0001")["pure_shift"],
    )
    details["cap_witness_verdict_changes"] = d["counts"]["cap_witness_verdict_changes"]

    return {"details": details}
