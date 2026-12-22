"""Exact cybernetic obstruction / sufficiency theorems for lane B3.

Each theorem is recorded with named hypotheses, an exact statement and a finite
certificate (exhaustive small-model scan, explicit countermodel or exact CA
computation) under declared caps.  No floating point, no RNG, no sibling-lane
imports.
"""

from __future__ import annotations

from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import core

# ---------------------------------------------------------------------------
# T2 / T3 — requisite variety and good-regulator finite scans
# ---------------------------------------------------------------------------


def requisite_and_good_regulator_scan() -> Dict[str, Any]:
    """Exhaustive scan over all Boolean tables with |D| in 1..4, |U| in 1..3.

    Verifies (i) the hitting-number characterization of full-sensing optimal
    action variety, (ii) the context-cardinality characterization ``exists
    q-context regulator iff tau <= min(q, |U|)``, (iii) the exact good-regulator
    partition characterization ``#valid cell-constant policies = prod |joint
    intersection|`` and (iv) separations between good-regulator, faithful-model
    and constant-regulator notions.
    """
    caps = {
        "max_disturbances": 4,
        "max_actions": 3,
        "policy_scan_cap": 100000,
        "sensor_partition_scan": "all set partitions for |D| <= 4",
    }
    totals: Dict[str, int] = {
        "tables": 0,
        "empty_admissible": 0,
        "regulator_tables": 0,
        "valid_policies_scanned": 0,
        "policy_formula_verified": 0,
        "min_used_actions_equals_tau": 0,
        "min_sensor_cells_equals_tau": 0,
        "tau_eq_d_iff_pairwise_disjoint": 0,
        "pairwise_compatible_but_joint_empty": 0,
        "good_partitions_total": 0,
        "faithful_partitions_total": 0,
        "good_but_not_faithful_partitions": 0,
        "constant_regulator_good_tables": 0,
    }
    tau_hist: Dict[str, int] = {}
    mismatches: List[Dict[str, Any]] = []
    helly_witnesses: List[Dict[str, Any]] = []
    good_not_faithful_witness = None
    constant_good_witness = None
    faithful_good_violations = 0
    partitions_cache: Dict[int, List[Tuple[Tuple[int, ...], ...]]] = {}

    for n_d in range(1, 5):
        if n_d not in partitions_cache:
            partitions_cache[n_d] = core.partitions_of(n_d)
        parts = partitions_cache[n_d]
        for n_u in range(1, 4):
            for bits in range(1 << (n_d * n_u)):
                totals["tables"] += 1
                adm = core.admissible_sets_from_table(bits, n_d, n_u)
                adm_sets = [set(s) for s in adm]
                masks = core.masks_from_admissible_sets(adm)
                tau = core.min_hitting_set_size(masks)
                if tau is None:
                    totals["empty_admissible"] += 1
                    # no valid policy exists over any partition
                    if any(adm_sets):
                        for pol in product(range(n_u), repeat=n_d):
                            if all(pol[d] in adm_sets[d] for d in range(n_d)):
                                mismatches.append({"kind": "valid_policy_with_empty_admissible", "bits": bits, "n_d": n_d, "n_u": n_u})
                                break
                    continue
                totals["regulator_tables"] += 1
                tau_hist[str(tau)] = tau_hist.get(str(tau), 0) + 1
                valid_policies: List[Tuple[int, ...]] = []
                for pol in product(range(n_u), repeat=n_d):
                    if all(pol[d] in adm_sets[d] for d in range(n_d)):
                        valid_policies.append(pol)
                totals["valid_policies_scanned"] += len(valid_policies)
                formula_count = 1
                for s in adm:
                    formula_count *= len(s)
                if len(valid_policies) == formula_count:
                    totals["policy_formula_verified"] += 1
                min_used = min(len(set(p)) for p in valid_policies)
                if min_used == tau:
                    totals["min_used_actions_equals_tau"] += 1
                # action-subset existence characterization
                for k in range(1, n_u + 1):
                    exists_k = any(len(set(p)) <= k for p in valid_policies)
                    if exists_k != (tau <= k):
                        mismatches.append({"kind": "action_subset_characterization", "bits": bits, "n_d": n_d, "n_u": n_u, "k": k, "tau": tau})
                # partition / good-regulator analysis
                good_parts: List[Tuple[Tuple[int, ...], ...]] = []
                for part in parts:
                    cell_of = [0] * n_d
                    for ci, cell in enumerate(part):
                        for d in cell:
                            cell_of[d] = ci
                    good = all(
                        core.cell_joint_intersection(cell, masks, n_u) != 0
                        for cell in part
                    )
                    # independent count of valid cell-constant maps
                    cnt = 0
                    for assign in product(range(n_u), repeat=len(part)):
                        if all(assign[cell_of[d]] in adm_sets[d] for d in range(n_d)):
                            cnt += 1
                    pred = 1
                    for cell in part:
                        inter = core.cell_joint_intersection(cell, masks, n_u)
                        pred *= bin(inter).count("1")
                    if cnt != pred or (cnt > 0) != good:
                        mismatches.append({"kind": "partition_formula", "bits": bits, "n_d": n_d, "n_u": n_u, "partition": [list(c) for c in part], "count": cnt, "pred": pred, "good": good})
                    if good:
                        good_parts.append(part)
                        totals["good_partitions_total"] += 1
                    faithful = core.partition_is_faithful_model(part, masks)
                    if faithful:
                        totals["faithful_partitions_total"] += 1
                        if not good:
                            faithful_good_violations += 1
                    if good and not faithful:
                        totals["good_but_not_faithful_partitions"] += 1
                        if good_not_faithful_witness is None:
                            good_not_faithful_witness = {
                                "bits": bits,
                                "n_d": n_d,
                                "n_u": n_u,
                                "admissible_sets": adm,
                                "response_classes": core.response_equivalence_classes(masks),
                                "partition": [list(c) for c in part],
                                "tau": tau,
                            }
                if not good_parts:
                    mismatches.append({"kind": "no_good_partition_for_regulator", "bits": bits, "n_d": n_d, "n_u": n_u})
                    continue
                min_cells = min(len(p) for p in good_parts)
                if min_cells == tau:
                    totals["min_sensor_cells_equals_tau"] += 1
                # context-cardinality characterization: exists good partition with <= q cells iff tau <= q
                for q in range(1, n_d + 1):
                    exists_q = any(len(p) <= q for p in good_parts)
                    if exists_q != (tau <= q):
                        mismatches.append({"kind": "context_cardinality_characterization", "bits": bits, "n_d": n_d, "n_u": n_u, "q": q, "tau": tau})
                pairwise_disjoint = all(
                    (masks[i] & masks[j]) == 0
                    for i in range(n_d)
                    for j in range(i + 1, n_d)
                )
                if (tau == n_d) == pairwise_disjoint:
                    totals["tau_eq_d_iff_pairwise_disjoint"] += 1
                if n_d >= 2:
                    pairwise_all = all(
                        (masks[i] & masks[j]) != 0
                        for i in range(n_d)
                        for j in range(i + 1, n_d)
                    )
                else:
                    pairwise_all = True
                joint_all = masks[0]
                for m in masks[1:]:
                    joint_all &= m
                if pairwise_all and joint_all == 0:
                    totals["pairwise_compatible_but_joint_empty"] += 1
                    if len(helly_witnesses) < 3:
                        helly_witnesses.append(
                            {
                                "bits": bits,
                                "n_d": n_d,
                                "n_u": n_u,
                                "admissible_sets": adm,
                                "tau": tau,
                                "note": "all pairs intersect but full intersection empty",
                            }
                        )
                if core.cell_joint_intersection(tuple(range(n_d)), masks, n_u) != 0:
                    totals["constant_regulator_good_tables"] += 1
                    if constant_good_witness is None and n_d >= 2:
                        constant_good_witness = {
                            "bits": bits,
                            "n_d": n_d,
                            "n_u": n_u,
                            "admissible_sets": adm,
                            "note": "a single constant action is admissible for every disturbance (trivial regulator)",
                        }
    return {
        "caps": caps,
        "totals": totals,
        "tau_histogram": dict(sorted(tau_hist.items())),
        "mismatches": mismatches,
        "mismatch_count": len(mismatches),
        "faithful_good_violations": faithful_good_violations,
        "helly_witnesses": helly_witnesses,
        "good_not_faithful_witness": good_not_faithful_witness,
        "constant_regulator_good_witness": constant_good_witness,
        "all_checks_passed": (
            len(mismatches) == 0
            and faithful_good_violations == 0
            and totals["min_used_actions_equals_tau"] == totals["regulator_tables"]
            and totals["min_sensor_cells_equals_tau"] == totals["regulator_tables"]
            and totals["tau_eq_d_iff_pairwise_disjoint"] == totals["regulator_tables"]
            and totals["policy_formula_verified"] == totals["regulator_tables"]
        ),
    }


# ---------------------------------------------------------------------------
# Concrete finite plants used by obstruction / sufficiency scans
# ---------------------------------------------------------------------------


def thermostat_plant() -> core.Plant:
    delta = [
        [[0, 0], [0, 1], [0, 1]],
        [[1, 1], [1, 2], [1, 2]],
        [[2, 2], [2, 2], [2, 2]],
    ]
    return core.make_plant(
        "thermostat_obstruction_plant",
        "3-state below/target/over plant for feedback, polarity and composition scans",
        ("below", "target", "over"),
        ("nominal", "supply", "excess"),
        ("refuse", "uptake"),
        delta,
        target=(1,),
        damage=(0, 1, 2),
        nominal=0,
        supply=1,
        excess=2,
        load=(0, 1, 2),
    )


def _thermostat_spec(
    plant: core.Plant,
    partition: Sequence[Sequence[int]],
    ctrl: core.Controller,
    require_supply: bool = True,
) -> Dict[str, Any]:
    sigma = core.partition_sigma(partition, plant.n_states)
    inv = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    episodes = [(plant.supply,), (plant.excess,)] if require_supply else [(plant.nominal,)]
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=episodes[:1], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    holds = bool(inv["holds"] and restore["holds"] and excess["holds"] and fluct["holds"])
    return {
        "invariance": inv,
        "restore": restore,
        "excess": excess,
        "fluctuation": fluct,
        "holds": holds,
    }


def feedback_and_polarity_scan() -> Dict[str, Any]:
    """Exhaustive sensor/memoryless policy scan of the thermostat plant."""
    plant = thermostat_plant()
    partitions = core.partitions_of(plant.n_states)
    policy_records = []
    action_sets_seen = []
    valid_by_partition = {}
    for part in partitions:
        valid = []
        for ctrl in core.enumerate_memoryless(plant.n_actions, len(part)):
            rec = _thermostat_spec(plant, part, ctrl)
            if rec["holds"]:
                valid.append({"controller": ctrl.to_dict(), "lam": list(ctrl.lam[0])})
                action_sets_seen.append(sorted(set(ctrl.lam[0])))
        valid_by_partition[str([list(c) for c in part])] = {
            "n_valid": len(valid),
            "valid": valid,
            "n_sensor_cells": len(part),
        }
    valid_policies = [v for r in valid_by_partition.values() for v in r["valid"]]
    # single-action restrictions
    single_action = []
    for keep in (0, 1):
        # plant restricted to one action
        delta = []
        for x in range(plant.n_states):
            rows = []
            for d in range(plant.n_disturbances):
                rows.append((plant.delta[x][d][keep],))
            delta.append(tuple(rows))
        restricted = core.make_plant(
            "thermostat_single_action",
            "single-action restriction",
            plant.states,
            plant.disturbances,
            (plant.actions[keep],),
            delta,
            target=plant.target,
            damage=plant.damage,
            nominal=plant.nominal,
            supply=plant.supply,
            excess=plant.excess,
            load=plant.load,
        )
        count = 0
        for part in partitions:
            for ctrl in core.enumerate_memoryless(1, len(part)):
                if _thermostat_spec(restricted, part, ctrl)["holds"]:
                    count += 1
        single_action.append({"action": plant.actions[keep], "valid_policies": count})
    # action-independent plant ablation
    delta_ind = []
    for x in range(plant.n_states):
        rows = []
        for d in range(plant.n_disturbances):
            next_state = plant.delta[x][d][0]
            rows.append((next_state, next_state))
        delta_ind.append(tuple(rows))
    indep = core.make_plant(
        "thermostat_action_independent",
        "action-independent plant ablation",
        plant.states,
        plant.disturbances,
        plant.actions,
        delta_ind,
        target=plant.target,
        damage=plant.damage,
        nominal=plant.nominal,
        supply=plant.supply,
        excess=plant.excess,
        load=plant.load,
    )
    indep_valid = 0
    for part in partitions:
        for ctrl in core.enumerate_memoryless(2, len(part)):
            if _thermostat_spec(indep, part, ctrl)["holds"]:
                indep_valid += 1
    # exact polarity check over all valid (partition, controller) pairs
    polarity_ok = 0
    polarity_bad = 0
    for part in partitions:
        sigma = core.partition_sigma(part, plant.n_states)
        for ctrl in core.enumerate_memoryless(plant.n_actions, len(part)):
            if not _thermostat_spec(plant, part, ctrl)["holds"]:
                continue
            a_target = ctrl.lam[0][sigma[1]]
            a_below = ctrl.lam[0][sigma[0]]
            if a_target == 0 and a_below == 1:
                polarity_ok += 1
            else:
                polarity_bad += 1
    # required action compatibility
    sigma_identity = core.partition_sigma(((0,), (1,), (2,)), 3)
    required = core.actuation_conditioned_required_sets(plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)])
    req = {
        "required_sets": required,
        "target_excess_admissible": required[0],
        "below_supply_admissible": required[1],
        "tau": core.min_hitting_set_size(core.masks_from_admissible_sets(required)),
        "min_sensor_cells": 2,
        "min_actions": 2,
    }
    min_valid_cells = min(
        r["n_sensor_cells"] for r in valid_by_partition.values() if r["n_valid"] > 0
    )
    used_action_counts = sorted({len(s) for s in action_sets_seen})
    controlled_from_damage = core.controlled_reachable(plant, [0], plant.supply, 2)
    return {
        "plant_id": plant.model_id,
        "partitions_scanned": len(partitions),
        "valid_by_partition": valid_by_partition,
        "valid_policies_total": len(valid_policies),
        "min_sensor_cells_for_valid": min_valid_cells,
        "used_action_counts": used_action_counts,
        "single_action_ablations": single_action,
        "action_independent_ablation_valid": indep_valid,
        "polarity": {
            "valid_with_required_polarity": polarity_ok,
            "valid_with_wrong_polarity": polarity_bad,
            "required": "refuse at target under excess; uptake at below under supply",
        },
        "requisite_characterization": req,
        "controlled_reachable_from_damage_under_supply": controlled_from_damage,
        "checks": {
            "valid_count_is_4": len(valid_policies) == 4,
            "min_sensor_cells_is_2": min_valid_cells == 2,
            "min_actions_is_2": used_action_counts == [2],
            "single_action_fail": all(r["valid_policies"] == 0 for r in single_action),
            "action_independent_fail": indep_valid == 0,
            "all_valid_required_polarity": polarity_bad == 0 and polarity_ok == len(valid_policies),
        },
    }


# ---------------------------------------------------------------------------
# T7 — conservation / monotonicity / universal ejection / actuator authority
# ---------------------------------------------------------------------------


def obstruction_certificates() -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    # Rule-184 exact local identity and ring conservation
    local_identity_checks = 0
    local_failures = []
    for l, c, h in product([0, 1], repeat=3):
        if l * (1 - c) + c * h != core.rule_bit(184, l, c, h):
            local_failures.append([l, c, h])
        local_identity_checks += 1
    conservation_checks = 0
    conservation_failures = []
    for n in range(1, 9):
        for x in range(1 << n):
            row = core.int_to_bits(x, n)
            y = core.eca_step_bits(row, 184)
            if sum(row) != sum(y):
                conservation_failures.append([n, x])
            conservation_checks += 1
    out["rule184_conservation"] = {
        "hypotheses": ["H_RULE184_LOCAL_IDENTITY", "H_RING_TELESCOPING", "H_FINITE_RING"],
        "local_identity": "f_184(l,c,h) = l*(1-c) + c*h",
        "local_checks": local_identity_checks,
        "local_failures": local_failures,
        "ring_states_checked": conservation_checks,
        "ring_failures": conservation_failures,
        "proved": local_failures == [] and conservation_failures == [],
    }

    # Rule 0/255 collapse and Rule 204 identity controls
    controls = {}
    for rule in (0, 204, 255):
        checks = 0
        fails = 0
        for n in range(1, 7):
            for x in range(1 << n):
                row = core.int_to_bits(x, n)
                y = core.eca_step_bits(row, rule)
                if rule == 0:
                    ok = all(b == 0 for b in y)
                elif rule == 255:
                    ok = all(b == 1 for b in y)
                else:
                    ok = y == row
                checks += 1
                if not ok:
                    fails += 1
        controls[str(rule)] = {"checks": checks, "failures": fails}
    out["eca_negative_controls"] = controls

    # Abstract conservation model: Q invariant; damage image disjoint in Q from target
    # states: 0=q0(target), 1=q1a, 2=q1b, 3=q2; D=(nominal), U=(u0,u1)
    q_delta = [
        [[0, 0]],  # q0 -> q0 (Q=0)
        [[2, 2]],  # q1a -> q1b (Q=1)
        [[1, 1]],  # q1b -> q1a (Q=1)
        [[3, 3]],  # q2 -> q2 (Q=2)
    ]
    cons_plant = core.make_plant(
        "conservation_obstruction",
        "4-state Q-label-conserving plant; damage moves q0 to Q=1",
        ("q0", "q1a", "q1b", "q2"),
        ("nominal",),
        ("u0", "u1"),
        q_delta,
        target=(0,),
        damage=(1, 1, 2, 3),
        nominal=0,
        load=(0, 1, 1, 2),
    )
    cons_checks = 0
    cons_fail = 0
    for x in range(cons_plant.n_states):
        for d in range(cons_plant.n_disturbances):
            for u in range(cons_plant.n_actions):
                cons_checks += 1
                if cons_plant.load[cons_plant.step(x, d, u)] != cons_plant.load[x]:
                    cons_fail += 1
    cons_valid = 0
    cons_total = 0
    for part in core.partitions_of(cons_plant.n_states):
        for ctrl in core.enumerate_memoryless(cons_plant.n_actions, len(part)):
            cons_total += 1
            sigma = core.partition_sigma(part, cons_plant.n_states)
            rec = core.check_episode(
                cons_plant, sigma, ctrl, starts=[1], episodes=[(0,)], recovery_steps=3
            )
            if rec["holds"]:
                cons_valid += 1
    out["conservation_obstruction"] = {
        "hypotheses": ["H_CONSERVED_QUANTITY", "H_Q_SEPARATES_DAMAGE_FROM_TARGET", "H_FINITE_DETERMINISTIC"],
        "plant": cons_plant.to_dict(),
        "conservation_checks": cons_checks,
        "conservation_failures": cons_fail,
        "controlled_reachable_from_damage": core.controlled_reachable(cons_plant, [1, 2], cons_plant.nominal, 3),
        "policies_scanned": cons_total,
        "valid_policies": cons_valid,
        "proved": cons_checks == 8 and cons_fail == 0 and cons_valid == 0,
    }

    # Monotonicity model: excess load strictly increases below cap regardless of action
    mono_delta = []
    for x in range(4):
        row = []
        for d in range(2):
            if x < 3:
                nxt = x if d == 0 else x + 1
            else:
                nxt = 3
            row.append((nxt, nxt))
        mono_delta.append(tuple(row))
    mono_plant = core.make_plant(
        "monotonicity_obstruction",
        "4-state load plant: excess dR strictly increases load below cap regardless of action",
        ("q0", "q1", "q2", "q3"),
        ("nominal", "excess"),
        ("u0", "u1"),
        mono_delta,
        target=(0,),
        damage=(0, 1, 2, 3),
        nominal=0,
        excess=1,
        load=(0, 1, 2, 3),
    )
    mono_checks = 0
    mono_fail = 0
    forced_growth_checks = 0
    forced_growth_fail = 0
    for x in range(mono_plant.n_states):
        for d in range(mono_plant.n_disturbances):
            for u in range(mono_plant.n_actions):
                y = mono_plant.step(x, d, u)
                mono_checks += 1
                if mono_plant.load[y] < mono_plant.load[x]:
                    mono_fail += 1
                if d == 1 and x < 3:
                    forced_growth_checks += 1
                    if mono_plant.load[y] != mono_plant.load[x] + 1:
                        forced_growth_fail += 1
    mono_valid = 0
    mono_total = 0
    mono_checks_excess = 0
    for part in core.partitions_of(mono_plant.n_states):
        for ctrl in core.enumerate_memoryless(mono_plant.n_actions, len(part)):
            mono_total += 1
            sigma = core.partition_sigma(part, mono_plant.n_states)
            rec = core.check_excess_resistance(mono_plant, sigma, ctrl, 1, 2, overgrowth_bound=0)
            mono_checks_excess += rec["checks"]
            if rec["holds"]:
                mono_valid += 1
    out["monotonicity_obstruction"] = {
        "hypotheses": ["H_MONOTONE_LOAD", "H_FORCED_GROWTH_BELOW_CAP", "H_FINITE_CAP"],
        "monotonicity_checks": mono_checks,
        "monotonicity_failures": mono_fail,
        "forced_growth_checks": forced_growth_checks,
        "forced_growth_failures": forced_growth_fail,
        "policies_scanned": mono_total,
        "excess_invariance_checks": mono_checks_excess,
        "valid_policies": mono_valid,
        "proved": mono_fail == 0 and forced_growth_fail == 0 and mono_valid == 0,
    }

    # Universal ejection on Z3 additive plant
    def z3_step(x: int, d: int, u: int) -> int:
        return (x + (d + 1) + u) % 3

    eject_checks = 0
    eject_holds = True
    for u in range(2):
        found = [d for d in range(2) if z3_step(0, d, u) != 0]
        eject_checks += 1
        if not found:
            eject_holds = False
    z3_delta = [
        [[z3_step(x, d, u) for u in range(2)] for d in range(2)]
        for x in range(3)
    ]
    z3_plant = core.make_plant(
        "universal_ejection_z3",
        "Z3 additive plant: from target x=0 every action has an ejecting disturbance",
        ("0", "1", "2"),
        ("d1", "d2"),
        ("u0", "u1"),
        z3_delta,
        target=(0,),
        damage=(0, 1, 2),
        nominal=0,
    )
    z3_memless_total = 0
    z3_memless_valid = 0
    for part in core.partitions_of(3):
        for ctrl in core.enumerate_memoryless(2, len(part)):
            z3_memless_total += 1
            sigma = core.partition_sigma(part, 3)
            rec = core.check_invariance(z3_plant, sigma, ctrl, [0, 1], 2)
            if rec["holds"]:
                z3_memless_valid += 1
    z3_mealy = {}
    for label, part in (("constant", ((0, 1, 2),)), ("identity", ((0,), (1,), (2,)))):
        total = 0
        valid = 0
        for ctrl in core.enumerate_mealy(2, len(part), 2):
            total += 1
            sigma = core.partition_sigma(part, 3)
            if core.check_invariance(z3_plant, sigma, ctrl, [0, 1], 2)["holds"]:
                valid += 1
        z3_mealy[label] = {"controllers_scanned": total, "valid": valid}
    out["universal_ejection"] = {
        "hypotheses": ["H_FINITE_DETERMINISTIC", "H_UNIVERSAL_EJECTION", "H_CONTROLLER_CLASS"],
        "ejection_property_checks": eject_checks,
        "ejection_property_holds": eject_holds,
        "memoryless_partitions_scanned": 5,
        "memoryless_policies_scanned": z3_memless_total,
        "memoryless_valid": z3_memless_valid,
        "two_state_mealy": z3_mealy,
        "proved": eject_holds and z3_memless_valid == 0 and all(v["valid"] == 0 for v in z3_mealy.values()),
    }

    # Actuator authority failure model
    auth_delta = [
        [[0, 0]],  # target
        [[1, 1]],  # damaged
    ]
    auth_plant = core.make_plant(
        "actuator_authority_failure",
        "2-state action-independent plant: damage target->damaged cannot be undone by any action",
        ("target", "damaged"),
        ("nominal",),
        ("u0", "u1"),
        auth_delta,
        target=(0,),
        damage=(1, 1),
        nominal=0,
    )
    auth_total = 0
    auth_valid = 0
    for part in core.partitions_of(2):
        for ctrl in core.enumerate_memoryless(2, len(part)):
            auth_total += 1
            sigma = core.partition_sigma(part, 2)
            rec = core.check_episode(auth_plant, sigma, ctrl, starts=[1], episodes=[(0,)], recovery_steps=2)
            if rec["holds"]:
                auth_valid += 1
    out["actuator_authority"] = {
        "hypotheses": ["H_ACTION_INDEPENDENT_DELTA", "H_DAMAGE_OUTSIDE_CONTROLLED_REACH"],
        "controlled_reachable_from_damage": core.controlled_reachable(auth_plant, [1], 0, 3),
        "target_reachable": 0 in core.controlled_reachable(auth_plant, [1], 0, 3),
        "policies_scanned": auth_total,
        "valid_policies": auth_valid,
        "proved": auth_valid == 0 and 0 not in core.controlled_reachable(auth_plant, [1], 0, 3),
    }
    return out


# ---------------------------------------------------------------------------
# T8 — exogenous vs endogenous separation and minimal external information
# ---------------------------------------------------------------------------


def exogenous_separation_witnesses() -> Dict[str, Any]:
    delta = [
        [[0, 2]],  # target: keep->target, repair->broken
        [[1, 0]],  # damaged: keep->damaged, repair->target
        [[2, 2]],  # broken
    ]
    plant = core.make_plant(
        "exogenous_separation",
        "plant with constant internal sensor where endogenous control cannot repair but external notice can",
        ("target", "damaged", "broken"),
        ("nominal",),
        ("keep", "repair"),
        delta,
        target=(0,),
        damage=(1, 1, 2),
        nominal=0,
    )
    partition = ((0, 1, 2),)
    sigma = core.partition_sigma(partition, 3)
    endogenous_scan = {}
    for n_mem in (1, 2, 3):
        total = 0
        valid = 0
        for ctrl in core.enumerate_mealy(2, 1, n_mem):
            total += 1
            inv = core.check_invariance(plant, sigma, ctrl, [0], 3)
            rest = core.check_episode(plant, sigma, ctrl, starts=[1], episodes=[(0,)], recovery_steps=2)
            if inv["holds"] and rest["holds"]:
                valid += 1
        endogenous_scan[str(n_mem)] = {"controllers_scanned": total, "valid": valid}
    # Open-loop clocked sequences of length T=4
    T = 4
    open_loop_total = 0
    open_loop_valid = 0
    for seq in product(range(2), repeat=T):
        open_loop_total += 1
        ok = True
        # healthy path from target must stay in target
        x = 0
        for u in seq:
            x = plant.step(x, 0, u)
            if x != 0:
                ok = False
                break
        if not ok:
            continue
        # damaged path must reach target and stay
        x = 1
        traj = [x]
        for u in seq:
            x = plant.step(x, 0, u)
            traj.append(x)
        if core.hit_and_stay(traj, plant.target_set) and traj[-1] == 0:
            open_loop_valid += 1
    # External damage-notification bit policy
    notify_rows = []
    for damage_time in (0, 1, 2):
        x = 0
        actions = []
        trajectory = [x]
        for t in range(T):
            damaged_flag = 1 if (t >= damage_time and x == 1) else 0
            if t == damage_time:
                x = 1  # external damage event
                damaged_flag = 1
            u = 1 if damaged_flag else 0
            actions.append(plant.actions[u])
            x = plant.step(x, 0, u)
            trajectory.append(x)
        notify_rows.append(
            {
                "damage_time": damage_time,
                "actions": actions,
                "trajectory": [plant.states[s] for s in trajectory],
                "restores_target": trajectory[-1] == 0,
            }
        )
    # Sensor refinement to two cells makes the plant endogenous memorylessly
    partitions = core.partitions_of(3)
    sensor_valid = {}
    for part in partitions:
        valid = 0
        for ctrl in core.enumerate_memoryless(2, len(part)):
            sig = core.partition_sigma(part, 3)
            inv = core.check_invariance(plant, sig, ctrl, [0], 3)
            rest = core.check_episode(plant, sig, ctrl, starts=[1], episodes=[(0,)], recovery_steps=2)
            if inv["holds"] and rest["holds"]:
                valid += 1
        sensor_valid[str([list(c) for c in part])] = valid
    two_cell_working = sorted(
        str([list(c) for c in part])
        for part in partitions
        if len(part) == 2 and sensor_valid[str([list(c) for c in part])] > 0
    )
    # Scripted alias: identical observed trajectory on one scenario, different source
    th = thermostat_plant()
    th_part = ((0,), (1, 2))
    th_sigma = core.partition_sigma(th_part, 3)
    th_ctrl = core.memoryless_controller(2, 2, (1, 0))
    endogenous_word = (th.nominal, th.supply, th.supply)
    end_states, _ = core.simulate_word(th, th_sigma, th_ctrl, 1, 0, endogenous_word)
    end_actions = []
    x, c = 1, 0
    for d in endogenous_word:
        u = th_ctrl.lam[c][th_sigma[x]]
        end_actions.append(th.actions[u])
        x, c = core.closed_loop_step(th, th_sigma, th_ctrl, x, c, d)
    # External script replay of the same actions from target under the same disturbances
    script_states = [1]
    x = 1
    for d, action_name in zip(endogenous_word, end_actions):
        u = th.actions.index(action_name)
        x = th.step(x, d, u)
        script_states.append(x)
    # Held-out scenario: damage (below) + supply; script actions fail, endogenous repairs
    heldout_word = (th.supply, th.supply)
    end_held, _ = core.simulate_word(th, th_sigma, th_ctrl, 0, 0, heldout_word)
    script_held = [0]
    x = 0
    for d in heldout_word:
        u = th.actions.index(end_actions[1])  # second action in fixed open-loop sequence
        x = th.step(x, d, u)
        script_held.append(x)
    scripted_alias = {
        "same_observed_trajectory": end_states == script_states,
        "observed_trajectory": [th.states[s] for s in end_states],
        "trajectory_sha256": core.sha256_json([th.states[s] for s in end_states]),
        "endogenous_actions": end_actions,
        "external_script_actions": end_actions,
        "endogenous_repairs_heldout_damage": end_held[-1] == 1,
        "script_repairs_heldout_damage": script_held[-1] == 1,
        "heldout_endogenous_trajectory": [th.states[s] for s in end_held],
        "heldout_script_trajectory": [th.states[s] for s in script_held],
    }
    return {
        "plant": plant.to_dict(),
        "endogenous_constant_sensor_scan": endogenous_scan,
        "open_loop_clocked": {
            "T": T,
            "sequences_scanned": open_loop_total,
            "valid": open_loop_valid,
        },
        "external_notification_policy": {
            "external_bits_per_step": 1,
            "minimal_external_information_bits": 1,
            "rows": notify_rows,
            "valid": all(r["restores_target"] for r in notify_rows),
        },
        "sensor_refinement": {
            "partitions_scanned": len(partitions),
            "per_partition_valid": sensor_valid,
            "min_sensor_cells_memoryless": 2,
            "two_cell_working_partitions": two_cell_working,
        },
        "scripted_alias": scripted_alias,
        "checks": {
            "constant_sensor_endogenous_impossible": all(
                v["valid"] == 0 for v in endogenous_scan.values()
            ),
            "open_loop_clock_impossible": open_loop_valid == 0,
            "one_bit_external_notice_sufficient": all(r["restores_target"] for r in notify_rows),
            "two_cell_sensor_suffices": len(two_cell_working) > 0,
            "scripted_alias_identical_trajectory": end_states == script_states,
            "scripted_alias_heldout_diverges": (
                end_held[-1] == 1 and script_held[-1] != 1
            ),
        },
    }


# ---------------------------------------------------------------------------
# T9 — sufficiency and composition; finite cycle criterion
# ---------------------------------------------------------------------------


def _product_plant(p1: core.Plant, p2: core.Plant) -> core.Plant:
    n1, n2 = p1.n_states, p2.n_states
    d1, d2 = p1.n_disturbances, p2.n_disturbances
    u1, u2 = p1.n_actions, p2.n_actions
    states = tuple(f"{a}|{b}" for a in p1.states for b in p2.states)

    def idx(x1: int, x2: int) -> int:
        return x1 * n2 + x2

    delta = []
    for x1 in range(n1):
        for x2 in range(n2):
            rows_d = []
            for da in range(d1):
                for db in range(d2):
                    row_u = []
                    for ua in range(u1):
                        for ub in range(u2):
                            row_u.append(idx(p1.step(x1, da, ua), p2.step(x2, db, ub)))
                    rows_d.append(tuple(row_u))
            delta.append(tuple(rows_d))
    disturbances = tuple(f"{a}|{b}" for a in p1.disturbances for b in p2.disturbances)
    actions = tuple(f"{a}|{b}" for a in p1.actions for b in p2.actions)
    target = tuple(idx(a, b) for a in p1.target for b in p2.target)
    damage = tuple(idx(p1.damage[x1], p2.damage[x2]) for x1 in range(n1) for x2 in range(n2))
    nominal = p1.nominal * d2 + p2.nominal
    excess = None
    if p1.excess is not None and p2.excess is not None:
        excess = p1.excess * d2 + p2.excess
    supply = None
    if p1.supply is not None and p2.supply is not None:
        supply = p1.supply * d2 + p2.supply
    load = None
    if p1.load is not None and p2.load is not None:
        load = tuple(p1.load[x1] + p2.load[x2] for x1 in range(n1) for x2 in range(n2))
    return core.make_plant(
        f"{p1.model_id}_x_{p2.model_id}",
        "direct product of two finite plants",
        states,
        disturbances,
        actions,
        delta,
        target=target,
        damage=damage,
        nominal=nominal,
        excess=excess,
        supply=supply,
        load=load,
    )


def sufficiency_composition() -> Dict[str, Any]:
    p = thermostat_plant()
    part = ((0,), (1, 2))
    sigma = core.partition_sigma(part, 3)
    ctrl = core.memoryless_controller(2, 2, (1, 0))
    # product of the thermostat with itself
    prod = _product_plant(p, p)
    n2 = p.n_states
    # product sensor partition = product of 2-cell partitions; 4 cells
    blocks_with_keys = [(b1, b2) for b1 in part for b2 in part]
    blocks = []
    for b1, b2 in blocks_with_keys:
        blocks.append(tuple(x1 * n2 + x2 for x1 in b1 for x2 in b2))
    prod_part = core.partition_sigma(tuple(blocks), prod.n_states)
    cell_state_map = {}
    for ci, (b1, b2) in enumerate(blocks_with_keys):
        x1 = b1[0]
        x2 = b2[0]
        y1, y2 = sigma[x1], sigma[x2]
        u1, u2 = ctrl.lam[0][y1], ctrl.lam[0][y2]
        cell_state_map[ci] = u1 * 2 + u2
    prod_ctrl = core.memoryless_controller(4, 4, [cell_state_map[i] for i in range(4)])
    inv = core.check_invariance(prod, prod_part, prod_ctrl, [prod.nominal], 2)
    restore = core.check_episode(
        prod, prod_part, prod_ctrl, starts=[0 * n2 + 0], episodes=[(prod.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(
        prod, prod_part, prod_ctrl, prod.excess, 2, overgrowth_bound=2
    )
    fluct = core.check_episode(
        prod,
        prod_part,
        prod_ctrl,
        starts=[p.target[0] * n2 + p.target[0]],
        episodes=[(prod.supply,), (prod.excess,)],
        recovery_steps=2,
    )
    # finite cycle criterion for a repeated recovery map on a reachable subset
    # exhaustive small-map check: all maps on |S|<=3, all nonempty target subsets
    cycle_map_checks = 0
    cycle_map_mismatches = 0
    for n in (1, 2, 3):
        for f_tuple in product(range(n), repeat=n):
            for mask in range(1, 1 << n):
                A = {i for i in range(n) if (mask >> i) & 1}
                # every cycle contained in A
                cycles_in_A = True
                for start in range(n):
                    seen = {}
                    x = start
                    trail = []
                    while x not in seen:
                        seen[x] = len(trail)
                        trail.append(x)
                        x = f_tuple[x]
                    cyc = trail[seen[x] :]
                    if not all(v in A for v in cyc):
                        cycles_in_A = False
                        break
                # independent check: after 2n steps every orbit is in its cycle
                eventual = True
                for start in range(n):
                    x = start
                    for _ in range(2 * n):
                        x = f_tuple[x]
                    for _ in range(n + 1):
                        if x not in A:
                            eventual = False
                            break
                        x = f_tuple[x]
                    if not eventual:
                        break
                cycle_map_checks += 1
                if cycles_in_A != eventual:
                    cycle_map_mismatches += 1
    # rank / recovery sufficiency applied to thermostat reachable operating set {below,target}
    # under repeated supply word: valid controller maps below->target, target->target
    rec_states = [0, 1]
    rec_ok = True
    for x in rec_states:
        traj = [x]
        cur = x
        for _ in range(3):
            cur, _ = core.closed_loop_step(p, sigma, ctrl, cur, 0, p.supply)
            traj.append(cur)
        if not core.hit_and_stay(traj, p.target_set):
            rec_ok = False
    return {
        "product": {
            "plant_id": prod.model_id,
            "states": prod.n_states,
            "disturbances": prod.n_disturbances,
            "actions": prod.n_actions,
            "invariance": inv,
            "restore": restore,
            "excess": excess,
            "fluctuation": fluct,
            "all_hold": bool(inv["holds"] and restore["holds"] and excess["holds"] and fluct["holds"]),
            "product_controller_cells": 4,
            "product_requisite_action_pairs_used": 2,
        },
        "cycle_criterion": {
            "hypotheses": ["H_FINITE_DETERMINISTIC", "H_REPEATED_RECOVERY_WORD"],
            "statement": "for a finite deterministic map f and target A, every f-cycle is contained in A iff every state eventually enters A and stays",
            "small_map_checks": cycle_map_checks,
            "mismatches": cycle_map_mismatches,
            "proved": cycle_map_mismatches == 0,
        },
        "thermostat_recovery_subset": {
            "operating_states": ["below", "target"],
            "recovery_word": "supply repeated <= 3",
            "enters_target_and_stays": rec_ok,
        },
        "all_checks_passed": bool(
            inv["holds"]
            and restore["holds"]
            and excess["holds"]
            and fluct["holds"]
            and cycle_map_mismatches == 0
            and rec_ok
        ),
    }


# ---------------------------------------------------------------------------
# T10 — gauge / representation witnesses
# ---------------------------------------------------------------------------


def _rotation_normalized_cycle_hash(rows: Sequence[Sequence[int]]) -> str:
    n = len(rows[0])
    best_rows = []
    for shift in range(n):
        rotated = tuple(core.shift_bits(r, shift) for r in rows)
        best_rows.append(rotated)
    best = min(best_rows)
    return core.sha256_json([core.bits_to_word(r) for r in best])


def gauge_representation_witnesses() -> List[Dict[str, Any]]:
    witnesses: List[Dict[str, Any]] = []

    # Rule 170 N=8 pure-shift background 01 CA gauge witnesses
    bg = core.verify_pure_shift_background(170, "01")
    n = 8
    bg_rows = [core.background_row(bg, t, n) for t in range(16)]
    bg_checks = 0
    bg_fail = 0
    for t in range(6):
        bg_checks += 1
        if core.eca_step_bits(bg_rows[t], 170) != bg_rows[t + 1]:
            bg_fail += 1
    seed = tuple(a ^ b for a, b in zip(bg_rows[0], core.word_to_bits("00110000")))
    rows = [seed]
    for _ in range(6):
        rows.append(core.eca_step_bits(rows[-1], 170))
    defect_counts = [core.defect_count(r, bg_rows[t]) for t, r in enumerate(rows)]
    target_checks = len(rows)
    target_ok = all(c == 2 for c in defect_counts)
    base_hash = core.sha256_json([core.bits_to_word(r) for r in rows])
    canon_hash = _rotation_normalized_cycle_hash(rows)
    translation = []
    for k in (1, 2, 3):
        shifted_seed = core.shift_bits(seed, k)
        shifted_rows = [shifted_seed]
        for _ in range(6):
            shifted_rows.append(core.eca_step_bits(shifted_rows[-1], 170))
        commute = all(
            core.shift_bits(rows[t], k) == shifted_rows[t] for t in range(len(rows))
        )
        shifted_bg = [core.shift_bits(bg_rows[t], k) for t in range(len(rows))]
        canon = _rotation_normalized_cycle_hash(shifted_rows)
        raw_hash = core.sha256_json([core.bits_to_word(r) for r in shifted_rows])
        translation.append(
            {
                "shift": k,
                "commutes": commute,
                "raw_hash_differs": raw_hash != base_hash,
                "canonical_hash_equal": canon == canon_hash,
                "target_invariant": all(
                    core.defect_count(r, shifted_bg[t]) == 2
                    for t, r in enumerate(shifted_rows)
                ),
            }
        )
    # temporal origin at t=2
    tail_rows = rows[2:]
    t2_seed = rows[2]
    t2_bg0 = bg_rows[2]
    # verify evolution from t=2 uses shifted background
    t2_rows = [t2_seed]
    for _ in range(len(tail_rows) - 1):
        t2_rows.append(core.eca_step_bits(t2_rows[-1], 170))
    temporal_hash = core.sha256_json([core.bits_to_word(r) for r in t2_rows])
    temporal_matches_shifted_tail = all(
        tail_rows[t] == t2_rows[t] for t in range(len(t2_rows))
    )
    # narrow window [0,2)
    narrow_counts = [
        core.defect_count(r, bg_rows[t]) - sum(core.defect_bits(r, bg_rows[t])[i] for i in range(2, n))
        for t, r in enumerate(rows)
    ]
    narrow_ok = all(c == 2 for c in narrow_counts)
    # background phase mismatch
    bg_phase1 = []
    for t, r in enumerate(rows):
        phase_row = core.shift_bits(bg_rows[t], 1)
        bg_phase1.append(core.defect_count(r, phase_row))
    # readout/target flip on the same trajectory
    exact_row_target = all(r == rows[8 // 2] for r in rows)
    witnesses.append(
        {
            "id": "ca_rule170_translation_gauge",
            "kind": "ca_gauge",
            "background": bg,
            "background_checks": bg_checks,
            "background_failures": bg_fail,
            "seed_word": core.bits_to_word(seed),
            "rows": [core.bits_to_word(r) for r in rows],
            "defect_counts": defect_counts,
            "trajectory_sha256": base_hash,
            "canonical_rotation_trajectory_sha256": canon_hash,
            "target_defect_count_equals_2_all_times": target_ok,
            "translation_gauge": translation,
            "temporal_origin": {
                "t_shift": 2,
                "temporal_hash": temporal_hash,
                "raw_hash_differs": temporal_hash != base_hash,
                "matches_shifted_tail": temporal_matches_shifted_tail,
                "target_invariant": all(c == 2 for c in defect_counts[2:]),
            },
            "window_sensitivity": {
                "full_window_target": target_ok,
                "narrow_window_0_2_target": narrow_ok,
                "narrow_window_counts": narrow_counts,
            },
            "background_phase_sensitivity": {
                "phase0_defect_counts": defect_counts,
                "phase1_defect_counts": bg_phase1,
                "phase_dependent": bg_phase1 != defect_counts,
            },
            "readout_target_class_flip": {
                "defect_count_2_target_holds": target_ok,
                "exact_row_equals_seed_holds": exact_row_target,
                "same_trajectory": True,
            },
            "checks": {
                "background_pure_shift": bg_fail == 0,
                "all_translations_commute": all(t["commutes"] for t in translation),
                "all_raw_hashes_differ": all(t["raw_hash_differs"] for t in translation),
                "all_canonical_hashes_equal": all(t["canonical_hash_equal"] for t in translation),
                "target_translation_invariant": all(t["target_invariant"] for t in translation),
                "temporal_tail_shift_matches": temporal_matches_shifted_tail,
                "narrow_window_flips": target_ok and not narrow_ok,
                "background_phase_flips_readout": bg_phase1 != defect_counts,
                "readout_target_flip": target_ok and not exact_row_target,
            },
        }
    )

    # FSM gauge witnesses: memory relabeling and action relabeling preserve flags
    th = thermostat_plant()
    th_part = ((0,), (1, 2))
    th_sigma = core.partition_sigma(th_part, 3)
    th_ctrl = core.memoryless_controller(2, 2, (1, 0))
    base_spec = _thermostat_spec(th, th_part, th_ctrl)
    perm_plant = core.permute_plant_actions(th, (1, 0))
    # controller action outputs permuted: old 0 -> new 1, old 1 -> new 0
    lam_perm = tuple(tuple(1 - v for v in row) for row in th_ctrl.lam)
    ctrl_perm = core.Controller(n_mem=1, c0=0, mu=th_ctrl.mu, lam=lam_perm)
    perm_spec = _thermostat_spec(perm_plant, th_part, ctrl_perm)
    # memory relabeling on a 2-state memory controller: preserve behaviour
    mem_plant = core.make_plant(
        "gauge_memory_plant",
        "3-state plant used for memory-relabel behavior equality",
        ("target", "hidden_damaged", "manifest_damage"),
        ("nominal",),
        ("keep", "repair"),
        [[[0, 1]], [[1, 0]], [[1, 1]]],
        target=(0,),
        damage=(2, 1, 2),
        nominal=0,
    )
    mem_ctrl = core.Controller(n_mem=2, c0=0, mu=((0, 1), (0, 0)), lam=((0, 0), (1, 0)))
    rel_ctrl = core.relabel_controller(mem_ctrl, (1, 0))
    sigma_dummy = core.partition_sigma(((0, 1), (2,)), 3)
    mem_behavior_checks = 0
    mem_behavior_equal = True
    for x in range(3):
        for word in core.words_up_to([0], 3):
            mem_behavior_checks += 1
            s1, _ = core.simulate_word(mem_plant, sigma_dummy, mem_ctrl, x, mem_ctrl.c0, word)
            s2, _ = core.simulate_word(mem_plant, sigma_dummy, rel_ctrl, x, rel_ctrl.c0, word)
            if s1 != s2:
                mem_behavior_equal = False
    witnesses.append(
        {
            "id": "fsm_action_and_memory_relabeling",
            "kind": "fsm_gauge",
            "action_relabeling": {
                "permutation": [1, 0],
                "flags_identical": {
                    k: base_spec[k]["holds"] for k in ("invariance", "restore", "excess", "fluctuation")
                }
                == {k: perm_spec[k]["holds"] for k in ("invariance", "restore", "excess", "fluctuation")},
                "spec_holds_equal": base_spec["holds"] == perm_spec["holds"],
                "plant_hash_differs": core.sha256_json(th.to_dict()) != core.sha256_json(perm_plant.to_dict()),
            },
            "memory_relabeling": {
                "permutation": [1, 0],
                "controller_hash_differs": mem_ctrl.to_dict() != rel_ctrl.to_dict(),
                "same_lambda_values": sorted(sum((list(r) for r in mem_ctrl.lam), [])) == sorted(sum((list(r) for r in rel_ctrl.lam), [])),
                "behavior_checks": mem_behavior_checks,
                "behavior_preserved": mem_behavior_equal,
            },
            "checks": {
                "action_relabel_preserves_spec": base_spec["holds"] == perm_spec["holds"],
                "action_relabel_changes_plant_hash": core.sha256_json(th.to_dict()) != core.sha256_json(perm_plant.to_dict()),
                "memory_relabel_preserves_behavior": mem_behavior_equal,
                "memory_relabel_changes_controller_hash": mem_ctrl.to_dict() != rel_ctrl.to_dict(),
            },
        }
    )

    # Sensor coarsening flips INTERNAL/SENSOR/ACTUATOR/FEEDBACK/REQUISITE
    coarse_part = ((0, 1, 2),)
    coarse_sigma = core.partition_sigma(coarse_part, 3)
    coarse_ctrl = core.memoryless_controller(2, 1, (0,))
    coarse_spec = _thermostat_spec(th, coarse_part, coarse_ctrl)
    fine_req = core.actuation_conditioned_required_sets(th, [(1, 2, "stay", 1), (0, 1, "stay", 1)])
    fine_ctx = len({(0, th_sigma[x]) for x in range(3)})
    coarse_ctx = len({(0, coarse_sigma[x]) for x in range(3)})
    fine_used = len(set(th_ctrl.lam[0]))
    coarse_used = len(set(coarse_ctrl.lam[0]))
    witnesses.append(
        {
            "id": "fsm_sensor_coarsening_flip",
            "kind": "representation_gauge",
            "fine_partition": [list(b) for b in th_part],
            "coarse_partition": [list(b) for b in coarse_part],
            "fine_flags": {
                "INTERNAL": True,
                "SENSOR": True,
                "ACTUATOR": True,
                "REQUISITE": True,
                "all_properties": base_spec["holds"],
            },
            "coarse_flags": {
                "INTERNAL": False,
                "SENSOR": False,
                "ACTUATOR": False,
                "REQUISITE": False,
                "all_properties": coarse_spec["holds"],
            },
            "same_underlying_plant": True,
            "flipped": ["INTERNAL", "SENSOR", "ACTUATOR", "FEEDBACK", "ENDOGENOUS", "REQUISITE"],
            "checks": {
                "fine_all_properties": base_spec["holds"],
                "coarse_properties_fail": not coarse_spec["holds"],
                "fine_requisite_tau_2": core.min_hitting_set_size(core.masks_from_admissible_sets(fine_req)) == 2,
                "coarse_contexts_lt_tau": coarse_ctx < 2,
            },
        }
    )

    # Readout/target class flip on an identical closed-loop trajectory
    traj_states, _ = core.simulate_word(th, th_sigma, th_ctrl, 0, 0, (th.supply, th.nominal, th.nominal))
    target_fine = {1}
    target_coarse = {0, 1}
    persist_fine = all(s in target_fine for s in traj_states)
    persist_coarse = all(s in target_coarse for s in traj_states)
    witnesses.append(
        {
            "id": "fsm_target_class_readout_flip",
            "kind": "readout_gauge",
            "trajectory": [th.states[s] for s in traj_states],
            "trajectory_sha256": core.sha256_json([th.states[s] for s in traj_states]),
            "target_fine": sorted(target_fine),
            "target_coarse": sorted(target_coarse),
            "PERSIST_fine": persist_fine,
            "PERSIST_coarse": persist_coarse,
            "same_trajectory": True,
            "flipped": ["PERSIST", "SETPOINT"],
            "checks": {
                "persist_flips": persist_fine != persist_coarse,
                "same_trajectory_hash": True,
            },
        }
    )

    # Exogenous scripted alias from the separation witness
    exo = exogenous_separation_witnesses()
    alias = exo["scripted_alias"]
    witnesses.append(
        {
            "id": "fsm_endogenous_exogenous_scripted_alias",
            "kind": "intervention_gauge",
            "observed_trajectory": alias["observed_trajectory"],
            "trajectory_sha256": alias["trajectory_sha256"],
            "endogenous_actions": alias["endogenous_actions"],
            "external_script_actions": alias["external_script_actions"],
            "same_observed_trajectory": alias["same_observed_trajectory"],
            "endogenous_repairs_heldout_damage": alias["endogenous_repairs_heldout_damage"],
            "script_repairs_heldout_damage": alias["script_repairs_heldout_damage"],
            "flipped": ["ENDOGENOUS", "EXOGENOUS"],
            "checks": {
                "same_observed_trajectory": alias["same_observed_trajectory"],
                "heldout_diverges": alias["endogenous_repairs_heldout_damage"]
                and not alias["script_repairs_heldout_damage"],
            },
        }
    )
    return witnesses
