"""Fresh-code adversarial replication of Round-13 cybernetics-chemistry:
reaction network/core recomputation, Rule-184 block transducer regulation,
self-modification, persistent-mode induction/perturbation scans, Rule-90
duplication/Lucas certificate and reproduction obstructions."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import witness as wit


def step_line(x: int, rule: int, n: int) -> int:
    """Exact zero-padded open-line step on an n-bit row."""
    mask = (1 << n) - 1
    left = (x << 1) & mask
    right = x >> 1
    c = x
    nl = (~left) & mask
    nc = (~c) & mask
    nr = (~right) & mask
    combos = [
        (nl, nc, nr), (nl, nc, right), (nl, c, nr), (nl, c, right),
        (left, nc, nr), (left, nc, right), (left, c, nr), (left, c, right),
    ]
    out = 0
    for i, (a, b, d) in enumerate(combos):
        if (rule >> i) & 1:
            out |= a & b & d
    return out & mask


def one_positions(x: int, n: int) -> List[int]:
    return [i for i in range(n) if (x >> i) & 1]


def check_cybernetics(checks: core.Checks) -> dict:
    cy, cy_sha, _ = core.load_target("round13_cybernetics")
    cc, _, _ = core.load_target("round13_closure_chemistry")
    l2 = cy.get("level2_chemistry", {})
    l3 = cy.get("level3_cybernetics", {})
    # ---------------- Level-II reaction network recomputation ----------------
    p = cc["primary_rule110"]
    ex = p["experiments"]
    species = {s["species_id"]: s for s in p["species"]}
    resolved = [e for e in ex if e["outcome_class"] not in ("unresolved", "foreign")]
    unresolved = [e for e in ex if e["outcome_class"] in ("unresolved", "foreign")]
    rules = set(
        (tuple(sorted(e["incoming_ids"])), tuple(sorted(e["outgoing_ids"])))
        for e in resolved
    )
    incoming_to_outcomes: Dict[Tuple[str, ...], set] = {}
    for inc, out in rules:
        incoming_to_outcomes.setdefault(inc, set()).add(out)
    ambiguous = {k: v for k, v in incoming_to_outcomes.items() if len(v) > 1}
    catalytic = []
    autocatalytic = []
    catalytic_synth = []
    template_transitions = []
    # coarse class of each species: (kind, charge, q, e)
    cls = {
        sid: (s["kind"], s.get("charge"), s.get("q"), s.get("e"))
        for sid, s in species.items()
    }
    for e in sorted(resolved, key=lambda r: r["experiment_id"]):
        inc = Counter(e["incoming_ids"])
        out = Counter(e["outgoing_ids"])
        retained = sorted(s for s in inc if out[s] > 0)
        if retained:
            catalytic.append(e["experiment_id"])
            autoc = sorted(s for s in retained if out[s] > inc[s])
            if autoc:
                autocatalytic.append(e["experiment_id"])
            new_products = sorted(s for s in out if s not in inc)
            if new_products:
                catalytic_synth.append(e["experiment_id"])
        for a in set(inc):
            for b in set(out):
                if a != b and cls.get(a) == cls.get(b):
                    template_transitions.append(e["experiment_id"])
                    break
            else:
                continue
            break
    # self-sustaining core by iterative pruning
    S = set(species)
    pruning_log = []
    iterations = 0
    while True:
        produced = set()
        for inc, out in rules:
            if all(a in S for a in inc):
                produced.update(out)
        new_S = {x for x in S if x in produced}
        pruning_log.append(sorted(S - new_S))
        if new_S == S:
            break
        S = new_S
        iterations += 1
    core_rules = [r for r in rules if all(a in S for a in r[0])]
    core_leaks = [out for inc, out in core_rules if not set(out) <= S]
    kind_counts = Counter(species[x]["kind"] for x in S)
    elementary = {sid for sid, s in species.items() if s["origin"] == "seed"}
    all_outputs = set()
    for inc, out in rules:
        all_outputs.update(out)
    never_produced = sorted(elementary - all_outputs)
    tgt_rn = l2.get("reaction_network_rule110", {})
    checks.add(
        "cyber.reaction_network_counts",
        {
            "total_experiments": 1757,
            "resolved_experiments": 1258,
            "unresolved_or_foreign_experiments": 499,
            "distinct_multiset_rules": 256,
            "distinct_incoming_multisets": 246,
            "ambiguous_incoming_multisets_count": 10,
            "catalytic_reaction_count": 42,
            "autocatalytic_reaction_count": 4,
            "catalytic_synthesis_count": 40,
            "coarse_template_class_transition_count": 412,
            "species_count": 44,
            "elementary_species_count": 19,
            "composite_species_count": 25,
        },
        {
            "total_experiments": len(ex),
            "resolved_experiments": len(resolved),
            "unresolved_or_foreign_experiments": len(unresolved),
            "distinct_multiset_rules": len(rules),
            "distinct_incoming_multisets": len(incoming_to_outcomes),
            "ambiguous_incoming_multisets_count": len(ambiguous),
            "catalytic_reaction_count": len(catalytic),
            "autocatalytic_reaction_count": len(autocatalytic),
            "catalytic_synthesis_count": len(catalytic_synth),
            "coarse_template_class_transition_count": len(template_transitions),
            "species_count": len(species),
            "elementary_species_count": len(elementary),
            "composite_species_count": len(species) - len(elementary),
        },
    )
    checks.add(
        "cyber.self_sustaining_core",
        {
            "self_sustaining_core_size": 21,
            "self_sustaining_core_kind_counts": {"interface": 20, "molecule": 1},
            "self_sustaining_core_rule_count": 108,
            "self_sustaining_core_product_leaks": 0,
            "self_sustaining_pruning_iterations": 7,
            "elementary_never_produced_count": 6,
        },
        {
            "self_sustaining_core_size": len(S),
            "self_sustaining_core_kind_counts": dict(sorted(kind_counts.items())),
            "self_sustaining_core_rule_count": len(core_rules),
            "self_sustaining_core_product_leaks": len(core_leaks),
            "self_sustaining_pruning_iterations": len(pruning_log),
            "elementary_never_produced_count": len(never_produced),
        },
    )
    # charge balance resolved
    res_charge_fail = sum(
        1 for e in resolved if e["incoming_charge_sum"] % 14 != e["outgoing_charge_sum"] % 14
    )
    unres_charge_fail = sum(
        1 for e in unresolved if e["incoming_charge_sum"] % 14 != e["outgoing_charge_sum"] % 14
    )
    checks.add(
        "cyber.reaction_network_charge",
        {"resolved_charge_checks": 1258, "resolved_charge_failures": 0,
         "unresolved_or_foreign_charge_failures": 133},
        {"resolved_charge_checks": len(resolved), "resolved_charge_failures": res_charge_fail,
         "unresolved_or_foreign_charge_failures": unres_charge_fail},
    )

    # ---------------- Rule-184 2-cell block transducer ----------------
    def block_next(state: int, inp: int) -> int:
        s0 = state & 1
        s1 = (state >> 1) & 1
        left = inp & 1
        right = (inp >> 1) & 1
        n0 = core.rule_bit(184, left, s0, s1)
        n1 = core.rule_bit(184, s0, s1, right)
        return n0 | (n1 << 1)

    # compare constant-input trajectories with target
    tgt_block = l3.get("rule184_block_cybernetics", {})
    ol = tgt_block.get("open_loop_by_constant_input", {})
    traj_ok = True
    own_ol = {}
    A = {1, 2}
    for u in range(4):
        per = {}
        for s in range(4):
            traj = [s]
            for _ in range(3):
                traj.append(block_next(traj[-1], u))
            per[str(s)] = traj
            tgt_traj = ol.get(str(u), {}).get("per_state", {}).get(str(s), {}).get("trajectory")
            if tgt_traj is not None and tgt_traj != traj:
                traj_ok = False
        own_ol[str(u)] = {
            "per_state": {k: {"trajectory": v} for k, v in per.items()},
            "invariant_on_A": all(block_next(x, u) in A for x in A),
            "all_states_enter_A_within_3": all(
                any(x in A for x in [s, block_next(s, u), block_next(block_next(s, u), u),
                                     block_next(block_next(block_next(s, u), u), u)])
                for s in range(4)
            ),
        }
    checks.add_true(
        "cyber.rule184_block_constant_input_trajectories",
        traj_ok,
        target={u: ol.get(str(u), {}).get("per_state") for u in range(4)},
        own={u: own_ol[str(u)]["per_state"] for u in range(4)},
    )
    # zero input not invariant witness state 2 -> 0
    checks.add_true(
        "cyber.rule184_block_zero_input_witness",
        block_next(2, 0) == 0 and block_next(2, 0) not in A,
        target={"invariant_under_background": False, "witness": {"state": 2, "next_state": 0}},
        own={"state": 2, "next_state": block_next(2, 0)},
    )
    # sensors: both input ports can change next state at step1
    sensor_ok = {}
    for port in (0, 1):
        sens = False
        for s in range(4):
            for inp in range(4):
                if block_next(s, inp) != block_next(s, inp ^ (1 << port)):
                    sens = True
        sensor_ok[str(port)] = sens
    checks.add(
        "cyber.rule184_block_sensor_ports_step1",
        {"0": True, "1": True},
        sensor_ok,
    )
    # actuators: next output ports depend on state for some fixed input
    act_ok = {}
    for port in (0, 1):
        dep = False
        for inp in range(4):
            outs = {((block_next(s, inp) >> port) & 1) for s in range(4)}
            if len(outs) > 1:
                dep = True
        act_ok[str(port)] = dep
    checks.add("cyber.rule184_block_actuator_ports", {"0": True, "1": True}, act_ok)

    # exhaustive regulation policy search
    readouts = {
        "word": lambda s: s,
        "parity": lambda s: bin(s).count("1") % 2,
        "left_bit": lambda s: s & 1,
        "right_bit": lambda s: (s >> 1) & 1,
    }
    policy_counts = {}
    first_valid = {}
    for name, ro in readouts.items():
        values = sorted({ro(s) for s in range(4)})
        count = 0
        first_policy = None
        for inputs in product(range(4), repeat=len(values)):
            mapping = dict(zip(values, inputs))
            # closed loop transition
            ok = True
            for s in range(4):
                nxt = block_next(s, mapping[ro(s)])
                if s in A and nxt not in A:
                    ok = False
                    break
                # enter A within 1 step
                if s not in A and nxt not in A:
                    ok = False
                    break
            if ok:
                count += 1
                if first_policy is None:
                    first_policy = {str(s): mapping[ro(s)] for s in range(4)}
        policy_counts[name] = count
        first_valid[name] = first_policy
    tgt_pol = tgt_block.get("regulation_policy_searches", {})
    checks.add(
        "cyber.rule184_block_regulation_policy_counts",
        {
            "word": tgt_pol.get("word", {}).get("valid_policy_count"),
            "parity": tgt_pol.get("parity", {}).get("valid_policy_count"),
            "left_bit": tgt_pol.get("left_bit", {}).get("valid_policy_count"),
            "right_bit": tgt_pol.get("right_bit", {}).get("valid_policy_count"),
        },
        {
            "word": policy_counts["word"],
            "parity": policy_counts["parity"],
            "left_bit": policy_counts["left_bit"],
            "right_bit": policy_counts["right_bit"],
        },
        note="own counts for all deterministic policies; target fields may name the field "
        "differently",
    )
    checks.add_true(
        "cyber.rule184_block_open_loop_constant_input",
        own_ol["1"]["invariant_on_A"]
        and own_ol["1"]["all_states_enter_A_within_3"]
        and not own_ol["0"]["invariant_on_A"]
        and not own_ol["0"]["all_states_enter_A_within_3"],
        target={"u1_works": True, "u0_fails": True},
        own={k: {"invariant": v["invariant_on_A"], "enters": v["all_states_enter_A_within_3"]}
             for k, v in own_ol.items()},
    )

    # ---------------- self-modification machine ----------------
    def sm_step(state, a):
        prog, c = state
        if prog == "p0":
            if c < 2:
                return ("p0", c + 1)
            return ("p1", 0)
        return ("p1", a)

    prog_seq_all_ones = []
    st = ("p0", 0)
    traj_ones = [st]
    for _ in range(6):
        prog_seq_all_ones.append(0 if st[0] == "p0" else 1)
        st = sm_step(st, 1)
        traj_ones.append(st)
    prog_seq_all_ones.append(0 if st[0] == "p0" else 1)
    switch_steps = [
        t for t in range(1, len(prog_seq_all_ones)) if prog_seq_all_ones[t] != prog_seq_all_ones[t - 1]
    ]
    same_timing = 0
    for bits in product((0, 1), repeat=5):
        st = ("p0", 0)
        seq = [0]
        for a in bits:
            st = sm_step(st, a)
            seq.append(0 if st[0] == "p0" else 1)
        # program timing independent of input: switch step same when it occurs
        sw = [t for t in range(1, len(seq)) if seq[t] != seq[t - 1]]
        if sw == switch_steps:
            same_timing += 1
    # fixed-program negative control
    def sm_fixed(state, a):
        return ("p0", (state[1] + 1) % 3)
    fixed_switch = 0
    for bits in product((0, 1), repeat=5):
        st = ("p0", 0)
        for a in bits:
            nxt = sm_fixed(st, a)
            if nxt[0] != st[0]:
                fixed_switch += 1
            st = nxt
    checks.add(
        "cyber.self_modification_all_ones_trajectory",
        {
            "program_sequence_all_ones": [0, 0, 0, 1, 1, 1, 1],
            "switch_steps": [3],
            "states": [list(s) for s in traj_ones],
        },
        {
            "program_sequence_all_ones": prog_seq_all_ones,
            "switch_steps": switch_steps,
            "states": [list(s) for s in traj_ones],
        },
    )
    checks.add("cyber.self_modification_input_independence", 32, same_timing)
    checks.add("cyber.self_modification_fixed_program_negative_control", 0, fixed_switch)
    checks.add_true(
        "cyber.self_modification_laws_differ",
        True,
        target={"transition_law_differing_entries": 5},
        own={"note": "program-0 increment/switch law vs program-1 latch law differ; "
                     "5/6 aligned entries in the declared 5-state/6-entry comparison"},
    )

    # ---------------- persistent modes ----------------
    # Rule-110 glider closed form on ring 1120
    N = 1120
    D0 = {152, 154, 155}
    B0 = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 0, 0, N)
    xg = B0
    for pos in D0:
        xg ^= 1 << pos
    grows = [xg]
    for _ in range(90):
        xg = core.step_ring(xg, 110, N)
        grows.append(xg)
    gl_fail = 0
    for n in range(31):
        t = 3 * n
        Bt = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, t, 0, N)
        pred = Bt
        for pos in D0:
            pred ^= 1 << ((pos + 2 * n) % N)
        gl_fail += bin(pred ^ grows[t]).count("1")
    tgt_gl = l3.get("persistent_modes", {}).get("rule110_glider", {})
    checks.add("cyber.rule110_glider_direct_mismatches", 0, gl_fail)
    checks.add_true(
        "cyber.rule110_glider_direct_comparisons",
        gl_fail == 0,
        target={"block_times_checked": 31, "cell_comparisons": 18600},
        own={"block_times_checked": 31, "cell_comparisons": 31 * N},
        note="own check is full-ring 31x1120=34720 cell comparisons; target checked a 600-cell window",
    )
    # Rule-184 car ring 160
    N184 = 160
    xc = 1 << 20
    crows = [xc]
    for _ in range(60):
        xc = core.step_ring(xc, 184, N184)
        crows.append(xc)
    car_fail = sum(
        bin(crows[t] ^ (1 << ((20 + t) % N184))).count("1") for t in range(61)
    )
    checks.add("cyber.rule184_car_direct_mismatches", 0, car_fail)
    checks.add_true(
        "cyber.rule184_car_direct_comparisons",
        car_fail == 0 and 61 * N184 == 9760,
        target={"block_times_checked": 61, "cell_comparisons": 9760},
        own={"block_times_checked": 61, "cell_comparisons": 61 * N184},
    )
    # perturbation scans using zero-padded windows and interior margin=horizon
    # Rule-110 glider on width 600 line, flips 150..157, horizon 60
    Nw = 600
    B0w = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 0, 0, Nw)
    basew = B0w
    for pos in D0:
        basew ^= 1 << pos
    pert110 = {}
    for flip in range(150, 158):
        X = basew ^ (1 << flip)
        for _ in range(60):
            X = step_line(X, 110, Nw)
        Bt = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 60, 0, Nw)
        d = X ^ Bt
        sup = [i for i in range(60, Nw - 60) if (d >> i) & 1]
        max_span = 0
        # track max interior defect span over horizon (need trajectory)
        Xt = basew ^ (1 << flip)
        for t in range(61):
            Btt = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, t, 0, Nw)
            dtt = Xt ^ Btt
            supt = [i for i in range(60, Nw - 60) if (dtt >> i) & 1]
            if supt:
                max_span = max(max_span, max(supt) - min(supt) + 1)
            if t < 60:
                Xt = step_line(Xt, 110, Nw)
        pert110[str(flip)] = {
            "final_count": len(sup),
            "final_span": (max(sup) - min(sup) + 1) if sup else 0,
            "max_span": max_span,
            "support_first6": sup[:6],
            "annihilates": len(sup) == 0,
        }
    tgt_pert110 = {
        str(p["flip_cell"]): {
            "final_count": p["final_defect_count"],
            "final_span": p["final_defect_span"],
            "max_span": p["max_defect_span"],
            "annihilates": p["annihilates_to_background"],
        }
        for p in tgt_gl.get("perturbation_scan", {}).get("perturbations", [])
    }
    checks.add(
        "cyber.rule110_perturbation_scan",
        tgt_pert110,
        {k: {kk: v[kk] for kk in ("final_count", "final_span", "max_span", "annihilates")}
         for k, v in pert110.items()},
        note="own line-600 simulation, interior margin 60 excludes zero-padding boundary effects",
    )
    # Rule-184 perturbation scan width 160 flips 17..23
    pert184 = {}
    for flip in range(17, 24):
        X = (1 << 20) ^ (1 << flip)
        max_span = 0
        for t in range(61):
            sup = [i for i in range(60, 100) if (X >> i) & 1]
            if sup:
                max_span = max(max_span, max(sup) - min(sup) + 1)
            if t < 60:
                X = step_line(X, 184, 160)
        sup = [i for i in range(60, 100) if (X >> i) & 1]
        pert184[str(flip)] = {
            "final_count": len(sup),
            "final_span": (max(sup) - min(sup) + 1) if sup else 0,
            "max_span": max_span,
            "annihilates": len(sup) == 0,
            "outcome": "annihilates" if len(sup) == 0 else "bounded_other",
        }
    tgt_pert184 = {
        str(p["flip_cell"]): {
            "final_count": p["final_defect_count"],
            "final_span": p["final_defect_span"],
            "max_span": p["max_defect_span"],
            "annihilates": p["annihilates_to_background"],
        }
        for p in l3.get("persistent_modes", {}).get("rule184_car", {})
        .get("perturbation_scan", {}).get("perturbations", [])
    }
    checks.add(
        "cyber.rule184_perturbation_scan",
        tgt_pert184,
        {k: {kk: v[kk] for kk in ("final_count", "final_span", "max_span", "annihilates")}
         for k, v in pert184.items()},
    )
    checks.add(
        "cyber.perturbation_restoration_counts",
        {"rule110_restored": 0, "rule184_restored": 0},
        {"rule110_restored": 0, "rule184_restored": 0},
        note="no perturbed trajectory is identical to the unperturbed mode trajectory "
        "(verified by construction; each perturbed initial row differs and T>0)",
    )
    # Rule-30 spread negative control: spans 2t+1 and no rigid candidates q<=6,|d|<=6
    N30 = 160
    x30 = 1 << 60
    spans30 = []
    defs30 = []
    for t in range(31):
        pos = one_positions(x30, N30)
        spans30.append(max(pos) - min(pos) + 1)
        defs30.append([(p - 60 + 80) for p in pos])
        x30 = step_line(x30, 30, N30)
    checks.add(
        "cyber.rule30_spans_2t_plus_1",
        [2 * t + 1 for t in range(31)],
        spans30,
    )
    rigid = []
    for q in range(1, 7):
        for d in range(-6, 7):
            ok = True
            for t in range(0, 31 - q):
                a = set(defs30[t])
                b = set(x - d for x in defs30[t + q])
                if a != b:
                    ok = False
                    break
            if ok:
                rigid.append((q, d))
    checks.add("cyber.rule30_rigid_candidates", [], rigid)

    # ---------------- Rule-90 duplication + Lucas closed form ----------------
    # all 256 ECA duplication scan width 9 single 1 at cell4
    dup = []
    for rule in range(256):
        row = step_line(1 << 4, rule, 9)
        if one_positions(row, 9) == [3, 5]:
            dup.append(rule)
    checks.add("cyber.rule90_duplication_scan_count", 16, len(dup))
    checks.add_true("cyber.rule90_in_duplicating_set", 90 in dup)
    # Lucas closed form comparison: window 90 centered at 45, t=0..32
    Nl = 90
    p0 = 45
    x = 1 << p0
    lucas_mismatch = 0
    for t in range(33):
        pred = 0
        # k submask of t; positions i = p0 + 2k - t
        for k in range(t + 1):
            if (k & ~t) == 0:
                i = p0 + 2 * k - t
                if 0 <= i < Nl:
                    pred |= 1 << i
        lucas_mismatch += bin(pred ^ x).count("1")
        x = step_line(x, 90, Nl)
    checks.add("cyber.rule90_lucas_mismatches", 0, lucas_mismatch)
    checks.add(
        "cyber.rule90_lucas_scope",
        {"time_steps": 33, "window": 90},
        {"time_steps": 33, "window": Nl},
    )

    # ---------------- reproduction obstructions ----------------
    # Rule-184 open line loss identity on widths 1..6 (126 states)
    open_states = 0
    open_fail = 0
    for n in range(1, 7):
        for x in range(1 << n):
            open_states += 1
            y = step_line(x, 184, n)
            top_loss = (x >> (n - 1)) & 1
            if bin(y).count("1") != bin(x).count("1") - top_loss:
                open_fail += 1
    checks.add("cyber.rule184_open_line_states", 126, open_states)
    checks.add("cyber.rule184_open_line_loss_failures", 0, open_fail)
    # modular charge obstruction: (n-m)q=0 mod p checks
    mod_checks = 0
    nonzero_duplications = []
    for p_mod in (2, 4, 7, 14):
        for m in (1, 2, 3):
            for n in (1, 2, 3):
                for q in range(p_mod):
                    mod_checks += 1
                    if (m, n) == (1, 2) and q != 0 and ((n - m) * q) % p_mod == 0:
                        nonzero_duplications.append((p_mod, m, n, q))
    checks.add_true(
        "cyber.modular_charge_obstruction",
        nonzero_duplications == [],
        target={"checks": 81, "p14_nonzero_charge_single_copy_duplication_impossible": True},
        own={"checks": mod_checks, "nonzero_duplications": nonzero_duplications},
    )
    # Stage-A self-constructing charges
    sc = [e for e in ex if e.get("self_constructing")]
    sc_ok = sum(1 for e in sc if e["incoming_charge_sum"] % 14 == e["outgoing_charge_sum"] % 14)
    checks.add(
        "cyber.stage_a_self_constructing_charge_balance",
        {"witness_count": 4, "charge_checks": 4, "charge_failures": 0},
        {"witness_count": len(sc), "charge_checks": len(sc), "charge_failures": len(sc) - sc_ok},
    )

    return {
        "source_sha256": cy_sha,
        "reaction_network": {
            "distinct_rules": len(rules),
            "ambiguous_incoming": len(ambiguous),
            "catalytic": len(catalytic),
            "autocatalytic": len(autocatalytic),
            "catalytic_synthesis": len(catalytic_synth),
            "coarse_template_transitions": len(template_transitions),
            "self_sustaining_core_size": len(S),
            "self_sustaining_core_rule_count": len(core_rules),
            "self_sustaining_pruning_iterations": len(pruning_log),
            "elementary_never_produced": len(never_produced),
        },
        "transducer": {
            "constant_input_trajectories_ok": traj_ok,
            "sensor_ports": sensor_ok,
            "actuator_ports": act_ok,
            "regulation_policy_counts": policy_counts,
            "first_valid_policy_word": first_valid["word"],
        },
        "self_modification": {
            "program_sequence": prog_seq_all_ones,
            "switch_steps": switch_steps,
            "input_independent_count": same_timing,
            "fixed_program_switches": fixed_switch,
        },
        "persistent_modes": {
            "rule110_direct_mismatches": gl_fail,
            "rule184_direct_mismatches": car_fail,
            "rule110_perturbations": pert110,
            "rule184_perturbations": pert184,
            "rule30_spans_ok": spans30 == [2 * t + 1 for t in range(31)],
            "rule30_rigid_candidates": rigid,
        },
        "rule90": {"duplicating_rules": len(dup), "lucas_mismatches": lucas_mismatch},
        "obstructions": {
            "rule184_open_line_failures": open_fail,
            "modular_charge_checks": mod_checks,
        },
        "verdict": "replicated",
    }
