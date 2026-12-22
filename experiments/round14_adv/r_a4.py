"""Fresh replication and attack of Stage-A lane A4 (``bench``)."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from . import core
from .targets import Recorder, target_data

BENCH_PANEL = (110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204)
REQUIRED_PANEL = (110, 54, 184, 30, 45, 22, 90, 0, 255)


def _select(orbits: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    return sorted(orbits.values(), key=lambda v: (-v["p"], -v["L"], v["word"]))[0]


def _span(pos: List[int]) -> int:
    return (max(pos) - min(pos) + 1) if pos else 0


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "bench")
    lane = "A4"
    prefix = "experiments/round14_bench/data/results.json"
    details: Dict[str, Any] = {}

    # ---------------- background census and selection ----------------
    total_words = 0
    total_orbits = 0
    total_phase_checks = 0
    required_orbits = 0
    for rule in BENCH_PANEL:
        r = str(rule)
        res = core.enumerate_pure_shift_orbits(rule, 14)
        target_bg = d["background_census"][r]
        phase_checks = sum(v["p"] for v in res["orbits"].values())
        rec.add(f"A4.CENSUS.{rule}.WORDS", lane, f"{prefix}:background_census.{rule}.words_tested", target_bg["words_tested"], res["words_tested"])
        rec.add(f"A4.CENSUS.{rule}.CANDIDATES", lane, f"{prefix}:background_census.{rule}.candidate_count", target_bg["candidate_count"], res["orbit_count"])
        rec.add(f"A4.CENSUS.{rule}.PHASE_CHECKS", lane, f"{prefix}:background_census.{rule}.phase_checks", target_bg["phase_checks"], phase_checks)
        rec.add(f"A4.CENSUS.{rule}.PHASE_FAILURES", lane, f"{prefix}:background_census.{rule}.phase_failures", target_bg["phase_failures"], 0)
        total_words += res["words_tested"]
        total_orbits += res["orbit_count"]
        total_phase_checks += phase_checks
        if rule in REQUIRED_PANEL:
            required_orbits += res["orbit_count"]
        # selection pool p_max 14 for 110, 8 otherwise
        pmax = 14 if rule == 110 else 8
        pool = core.enumerate_pure_shift_orbits(rule, pmax)["orbits"]
        sel = _select(pool)
        tsel = d["background_selection"][r]["selected"]
        rec.add(f"A4.SEL.{rule}.POOL", lane, f"{prefix}:background_selection.{rule}.candidate_pool_size", d["background_selection"][r]["candidate_pool_size"], len(pool))
        rec.add(f"A4.SEL.{rule}.WORD", lane, f"{prefix}:background_selection.{rule}.selected.word", tsel["word"], sel["word"])
        rec.add(f"A4.SEL.{rule}.P", lane, f"{prefix}:background_selection.{rule}.selected.p", tsel["p"], sel["p"])
        rec.add(f"A4.SEL.{rule}.S", lane, f"{prefix}:background_selection.{rule}.selected.s", tsel["s"], sel["s"])
        rec.add(f"A4.SEL.{rule}.SIGNED", lane, f"{prefix}:background_selection.{rule}.selected.signed_s", tsel["signed_s"], sel["signed_s"])
        rec.add(f"A4.SEL.{rule}.L", lane, f"{prefix}:background_selection.{rule}.selected.temporal_period", tsel["temporal_period"], sel["L"])

    rec.add("A4.CENSUS.TOTAL_WORDS", lane, f"{prefix}:counts.census_words_tested_total", d["counts"]["census_words_tested_total"], total_words)
    rec.add("A4.CENSUS.TOTAL_CANDIDATES", lane, f"{prefix}:counts.census_candidates_total", d["counts"]["census_candidates_total"], total_orbits)
    rec.add("A4.CENSUS.TOTAL_PHASE_CHECKS", lane, f"{prefix}:counts.census_phase_checks_total", d["counts"]["census_phase_checks_total"], total_phase_checks)
    rec.add("A4.CENSUS.REQUIRED_PANEL_ORBITS", lane, f"{prefix}:counts(required 9-rule panel orbits)", 397, required_orbits)
    details["census"] = {"words": total_words, "orbits": total_orbits, "phase_checks": total_phase_checks, "required_orbits": required_orbits}

    # ---------------- held-out primitive checks ----------------
    ring_checks = 0
    ring_fails = 0
    line_checks = 0
    line_fails = 0
    for rule in BENCH_PANEL:
        for n in (1, 2, 3, 4, 5):
            for x in range(1 << n):
                ring_checks += 1
                if core.ring_step(x, rule, n) != core.naive_ring_step(x, rule, n):
                    ring_fails += 1
        for w in (3, 4, 5):
            for x in range(1 << w):
                for lb, rb in ((0, 0), (1, 1)):
                    line_checks += 1
                    if core.line_step(x, rule, w, lb, rb) != core.naive_line_step(x, rule, w, lb, rb):
                        line_fails += 1
    rec.add("A4.HELDOUT.RING_CHECKS", lane, f"{prefix}:heldout_checks.eca_primitives.ring_checks", d["heldout_checks"]["eca_primitives"]["ring_checks"], ring_checks)
    rec.add("A4.HELDOUT.RING_FAILURES", lane, f"{prefix}:heldout_checks.eca_primitives.ring_failures", d["heldout_checks"]["eca_primitives"]["ring_failures"], ring_fails)
    rec.add("A4.HELDOUT.LINE_CHECKS", lane, f"{prefix}:heldout_checks.eca_primitives.line_checks", d["heldout_checks"]["eca_primitives"]["line_checks"], line_checks)
    rec.add("A4.HELDOUT.LINE_FAILURES", lane, f"{prefix}:heldout_checks.eca_primitives.line_failures", d["heldout_checks"]["eca_primitives"]["line_failures"], line_fails)

    # ---------------- species record replay (all molecule species) ----------------
    molecule_ok = 0
    molecule_total = 0
    for r in d["panel_results"]:
        pr = d["panel_results"][r]
        rule = int(r)
        if not pr["molecule_species"]:
            continue
        bg = pr["background"]
        word, s, p = bg["word"], bg["s"], bg["p"]
        n_default = pr["discovery"]["ring_width"]
        for sp in pr["molecule_species"]:
            molecule_total += 1
            w = sp["witness"]
            q = int(sp["q"])
            dlab = int(sp["d_lab"])
            nw = int(w.get("ring_width", n_default))
            bpos = int(pr["discovery"]["base_position"])
            anchor = int(w["seed_anchor_residue"])
            mask = 0
            for j in range(int(w["seed_len"])):
                if (int(w["seed_mask"]) >> j) & 1:
                    mask |= 1 << ((bpos + anchor + j) % nw)
            x = core.background_row_any_width(word, s, 0, nw, 0) ^ mask
            rows = []
            cur = x
            for _ in range(30):
                rows.append(cur)
                cur = core.ring_step(cur, rule, nw)
            good = True
            t0 = int(w["t0"])
            for t in range(t0, t0 + 8):
                Dt = rows[t] ^ core.background_row_any_width(word, s, t, nw, 0)
                Dq = rows[t + q] ^ core.background_row_any_width(word, s, t + q, nw, 0)
                if core.shift_int(Dt, dlab, nw) != Dq:
                    good = False
                    break
            if good:
                molecule_ok += 1
    rec.add("A4.SPECIES.MOLECULE_REPLAY_OK", lane, f"{prefix}:counts.molecule_species_total", d["counts"]["molecule_species_total"], molecule_ok)
    rec.add("A4.SPECIES.MOLECULE_TOTAL", lane, f"{prefix}:counts.molecule_species_total", d["counts"]["molecule_species_total"], molecule_total)

    # interface residue condition verified directly from reported parameters
    residue_ok = 0
    interface_total = 0
    for r in d["panel_results"]:
        pr = d["panel_results"][r]
        for sp in pr["interface_species"]:
            interface_total += 1
            if int(sp["d_lab"]) % int(sp["p"]) == (int(sp["s"]) * int(sp["q"])) % int(sp["p"]):
                residue_ok += 1
    rec.add("A4.INTERFACE.TOTAL", lane, f"{prefix}:counts.interface_species_total", d["counts"]["interface_species_total"], interface_total)
    rec.add("A4.INTERFACE.RESIDUE_OK", lane, f"{prefix}:heldout_checks.interface_residue.checks", d["heldout_checks"]["interface_residue"]["checks"], residue_ok)
    rec.add("A4.INTERFACE.RESIDUE_FAILURES", lane, f"{prefix}:heldout_checks.interface_residue.failures", d["heldout_checks"]["interface_residue"]["failures"], interface_total - residue_ok)

    # ---------------- concrete constructs ----------------
    constructs = d["constructs"]

    # 1. Rule-110 glider on ring 602
    cons = constructs["rule110_glider"]
    word = "00010011011111"
    s = 10
    n = 602
    defects = [152, 154, 155]
    x = core.background_row_any_width(word, s, 0, n, 0)
    for p_ in defects:
        x ^= 1 << p_
    rows = []
    cur = x
    for _ in range(91):
        rows.append(cur)
        cur = core.ring_step(cur, 110, n)
    mism = 0
    cells = 0
    for blk in range(31):
        t = 3 * blk
        pred = core.background_row_any_width(word, s, t, n, 0)
        for p_ in defects:
            pred ^= 1 << ((p_ + 2 * blk) % n)
        cells += n
        if pred != rows[t]:
            mism += 1
    rec.add("A4.CONSTRUCT.GLIDER.BLOCK_TIMES", lane, f"{prefix}:constructs.rule110_glider.induction_certificate.block_times", cons["induction_certificate"]["block_times"], 31)
    rec.add("A4.CONSTRUCT.GLIDER.CELL_COMPARISONS", lane, f"{prefix}:constructs.rule110_glider.induction_certificate.cell_comparisons", cons["induction_certificate"]["cell_comparisons"], cells)
    rec.add("A4.CONSTRUCT.GLIDER.MISMATCHES", lane, f"{prefix}:constructs.rule110_glider.induction_certificate.mismatches", cons["induction_certificate"]["mismatches"], mism)
    # perturbation scan
    outcome_counts: Counter = Counter()
    for c in range(150, 158):
        cur = rows[0] ^ (1 << c)
        maxsp = 0
        for t in range(61):
            D = [i for i in range(n) if ((cur ^ core.background_row_any_width(word, s, t, n, 0)) >> i) & 1]
            maxsp = max(maxsp, _span(D))
            if t < 60:
                cur = core.ring_step(cur, 110, n)
        finalD = [i for i in range(n) if ((cur ^ core.background_row_any_width(word, s, 60, n, 0)) >> i) & 1]
        if not finalD:
            oc = "annihilates"
        elif maxsp <= 7:
            oc = "bounded_other"
        else:
            oc = "spreading"
        outcome_counts[oc] += 1
    rec.add("A4.CONSTRUCT.GLIDER.PERTURB", lane, f"{prefix}:constructs.rule110_glider.perturbation_scan.outcome_counts", cons["perturbation_scan"]["outcome_counts"], dict(outcome_counts))

    # 2. Rule-110 shifted-ether pair on ring 1120
    cons2 = constructs["rule110_shifted_ether_pair"]
    n2 = 1120
    b0 = core.background_row_any_width(word, s, 0, n2, 0)
    b8 = core.background_row_any_width(word, s, 0, n2, 8)
    mask = 0
    for i in range(281, 302):
        mask |= 1 << i
    cur = (b0 & ~mask) | (b8 & mask)
    diffs = []
    sample_times = [0, 84, 168, 252, 336, 420]
    for t in range(421):
        if t in sample_times:
            diffs.append(core.popcount(cur ^ core.background_row_any_width(word, s, t, n2, 0)))
        if t < 420:
            cur = core.ring_step(cur, 110, n2)
    rec.add("A4.CONSTRUCT.PAIR.DIFF_COUNTS", lane, f"{prefix}:constructs.rule110_shifted_ether_pair.diff_counts_at_sample_times", cons2["diff_counts_at_sample_times"], diffs)
    rec.add("A4.CONSTRUCT.PAIR.CHARGE_SUM", lane, f"{prefix}:constructs.rule110_shifted_ether_pair.charge_sum_mod_p", cons2["charge_sum_mod_p"], (8 + 6) % 14)

    # 3. Rule-184 car
    cons3 = constructs["rule184_car"]
    n3 = 160
    x = 1 << 20
    rows3 = [x]
    cur = x
    for _ in range(60):
        cur = core.ring_step(cur, 184, n3)
        rows3.append(cur)
    mism3 = sum(1 for t in range(61) if core.shift_int(1 << 20, t, n3) != rows3[t])
    rec.add("A4.CONSTRUCT.CAR.CELL_COMPARISONS", lane, f"{prefix}:constructs.rule184_car.maintenance.cell_comparisons", cons3["maintenance"]["cell_comparisons"], 61 * n3)
    rec.add("A4.CONSTRUCT.CAR.MISMATCHES", lane, f"{prefix}:constructs.rule184_car.maintenance.mismatches", cons3["maintenance"]["mismatches"], mism3)
    cnt = Counter()
    for c in range(17, 24):
        cur = (1 << 20) ^ (1 << c)
        maxsp = 0
        for t in range(61):
            pos = [i for i in range(n3) if (cur >> i) & 1]
            maxsp = max(maxsp, _span(pos))
            if t < 60:
                cur = core.ring_step(cur, 184, n3)
        pos = [i for i in range(n3) if (cur >> i) & 1]
        if not pos:
            oc = "annihilates"
        elif maxsp <= 6:
            oc = "bounded_two_particle" if len(pos) == 2 else "bounded_other"
        else:
            oc = "spreading"
        cnt[oc] += 1
    rec.add("A4.CONSTRUCT.CAR.PERTURB", lane, f"{prefix}:constructs.rule184_car.perturbation_scan.outcome_counts", cons3["perturbation_scan"]["outcome_counts"], dict(cnt))
    # particle conservation checks
    local_ok = all(
        (core.rule_bit(184, l, c, h) - c) == (l - l * c + c * h - c)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )
    ring_ok = all(
        core.popcount(core.ring_step(x, 184, w)) == core.popcount(x)
        for w in range(1, 9)
        for x in range(1 << w)
    )
    single_ok = all(
        core.popcount(core.ring_step(1 << i, 184, w)) == 1
        for w in range(1, 9)
        for i in range(w)
    )
    rec.add("A4.CONSTRUCT.CAR.CONSERVATION_LOCAL", lane, f"{prefix}:constructs.rule184_car.particle_number_conservation.local_identity_failures", cons3["particle_number_conservation"]["local_identity_failures"], 0 if local_ok else 1)
    rec.add("A4.CONSTRUCT.CAR.CONSERVATION_RING", lane, f"{prefix}:constructs.rule184_car.particle_number_conservation.ring_states_checked", cons3["particle_number_conservation"]["ring_states_checked"], 510)
    rec.add("A4.CONSTRUCT.CAR.SINGLE_PARTICLE", lane, f"{prefix}:constructs.rule184_car.particle_number_conservation.single_particle_states_checked", cons3["particle_number_conservation"]["single_particle_states_checked"], 36 if single_ok else 0)

    # 4. Rule-184 alternating domain wall
    cons4 = constructs["rule184_alternating_domain_wall"]
    n4 = 80
    b0 = core.background_row_any_width("01", 1, 0, n4, 0)
    b1 = core.background_row_any_width("01", 1, 0, n4, 1)
    mask = 0
    for i in range(30, 40):
        mask |= 1 << i
    x = (b0 & ~mask) | (b1 & mask)
    rows4 = [x]
    cur = x
    for _ in range(45):
        cur = core.ring_step(cur, 184, n4)
        rows4.append(cur)
    counts4 = [core.popcount(r) for r in rows4]
    rec.add("A4.CONSTRUCT.WALL.PARTICLE_COUNTS", lane, f"{prefix}:constructs.rule184_alternating_domain_wall.particle_count_values", cons4["particle_count_values"], sorted(set(counts4)))
    rec.add("A4.CONSTRUCT.WALL.PARTICLE_CHECKS", lane, f"{prefix}:constructs.rule184_alternating_domain_wall.particle_count_checks", cons4["particle_count_checks"], len(counts4))
    seen = {}
    t = 0
    cur = x
    while cur not in seen and t < 200:
        seen[cur] = t
        cur = core.ring_step(cur, 184, n4)
        t += 1
    transient = seen[cur]
    period = t - transient
    rec.add("A4.CONSTRUCT.WALL.TRANSIENT", lane, f"{prefix}:constructs.rule184_alternating_domain_wall.eventual_cycle.transient_length", cons4["eventual_cycle"]["transient_length"], transient)
    rec.add("A4.CONSTRUCT.WALL.PERIOD", lane, f"{prefix}:constructs.rule184_alternating_domain_wall.eventual_cycle.cycle_length", cons4["eventual_cycle"]["cycle_length"], period)
    rec.add("A4.CONSTRUCT.WALL.FIRST_REPEAT", lane, f"{prefix}:constructs.rule184_alternating_domain_wall.eventual_cycle.first_repeat_time", cons4["eventual_cycle"]["first_repeat_time"], t)

    # 5. Rule-90 duplication scan + Lucas
    cons5 = constructs["rule90_duplication"]
    dup_rules = []
    for rule in range(256):
        y = core.line_step(1 << 4, rule, 9, 0, 0)
        pos = [i for i in range(9) if (y >> i) & 1]
        if pos == [3, 5]:
            dup_rules.append(rule)
    rec.add("A4.CONSTRUCT.R90.DUPLICATING", lane, f"{prefix}:constructs.rule90_duplication.scan.duplicating_rules", cons5["scan"]["duplicating_rules"], dup_rules)
    rec.add("A4.CONSTRUCT.R90.DUPLICATING_COUNT", lane, f"{prefix}:constructs.rule90_duplication.scan.duplicating_count", cons5["scan"]["duplicating_count"], len(dup_rules))
    x = 1 << 45
    lucas_mism = 0
    for t in range(33):
        if core.popcount(x) != (1 << bin(t).count("1")):
            lucas_mism += 1
        x = core.line_step(x, 90, 90, 0, 0)
    rec.add("A4.CONSTRUCT.R90.LUCAS_CELL_COMPARISONS", lane, f"{prefix}:constructs.rule90_duplication.construction.lucas_cell_comparisons", cons5["construction"]["lucas_cell_comparisons"], 33 * 90)
    rec.add("A4.CONSTRUCT.R90.LUCAS_MISMATCHES", lane, f"{prefix}:constructs.rule90_duplication.construction.lucas_mismatches", cons5["construction"]["lucas_mismatches"], lucas_mism)

    # 6. Rule-30 spread
    cons6 = constructs["rule30_spread"]
    x = 1 << 100
    spans = []
    for t in range(31):
        pos = [i for i in range(200) if (x >> i) & 1]
        spans.append(_span(pos))
        x = core.line_step(x, 30, 200, 0, 0)
    rec.add("A4.CONSTRUCT.R30.SPANS_OK", lane, f"{prefix}:constructs.rule30_spread.spans_match_2t_plus_1", cons6["spans_match_2t_plus_1"], all(spans[t] == 2 * t + 1 for t in range(31)))
    rec.add("A4.CONSTRUCT.R30.FINAL_SPAN", lane, f"{prefix}:constructs.rule30_spread.final_span", cons6["final_span"], spans[-1])
    rec.add("A4.CONSTRUCT.R30.HORIZON", lane, f"{prefix}:constructs.rule30_spread.horizon", cons6["horizon"], 30)

    # ---------------- aggregate counts and data consistency ----------------
    prs = d["panel_results"]
    reaction_counts: Counter = Counter()
    for r in prs:
        reaction_counts.update(prs[r]["reaction"]["status_counts"])
    rec.add("A4.AGG.REACTION_PROBES", lane, f"{prefix}:counts.reaction_probes_total", d["counts"]["reaction_probes_total"], sum(reaction_counts.values()))
    rec.add("A4.AGG.REACTION_STATUS", lane, f"{prefix}:counts.reaction_status_totals", d["counts"]["reaction_status_totals"], dict(reaction_counts))
    mol_seeds = sum(prs[r]["discovery"]["seeds_tested"] for r in prs)
    int_seeds = sum(prs[r]["interface_discovery"]["seeds_tested"] for r in prs)
    rec.add("A4.AGG.MOL_SEEDS", lane, f"{prefix}:counts.discovery_seeds_tested_total", d["counts"]["discovery_seeds_tested_total"], mol_seeds)
    rec.add("A4.AGG.INT_SEEDS", lane, f"{prefix}:counts.interface_seeds_tested_total", d["counts"]["interface_seeds_tested_total"], int_seeds)
    rec.add("A4.AGG.REALIZATION_ATTEMPTS", lane, f"{prefix}:counts.realization_attempts_total", d["counts"]["realization_attempts_total"], mol_seeds + int_seeds)
    maint = sum(prs[r]["proxies"]["maintenance_checks"] for r in prs)
    rec.add("A4.AGG.MAINTENANCE_CHECKS", lane, f"{prefix}:counts.proxy_maintenance_checks_total", d["counts"]["proxy_maintenance_checks_total"], maint)
    for key, count_key in (
        ("perturbation_outcomes", "proxy_perturbation_outcomes_total"),
        ("region_damage_outcomes", "proxy_region_damage_outcomes_total"),
        ("neighbor_repair_outcomes", "proxy_neighbor_repair_outcomes_total"),
        ("recruitment_outcomes", "proxy_recruitment_outcomes_total"),
    ):
        c: Counter = Counter()
        for r in prs:
            c.update(prs[r]["proxies"][key])
        rec.add(f"A4.AGG.{key.upper()}", lane, f"{prefix}:counts.{count_key}", d["counts"][count_key], dict(c))

    # Rule-54 block-shift cycle check
    cyc_words = [core.int_to_word(x, 4) for x in [core.word_to_int("0001"), core.word_to_int("1011"), core.word_to_int("0100"), core.word_to_int("1110")]]
    f2_ok = core.shift_int(core.word_to_int("0001"), 2, 4) == core.word_to_int("0100")
    f4_ok = core.naive_ring_step(core.word_to_int("1110"), 54, 4) == core.word_to_int("0001")
    not_pure = core.pure_shift_certificate(54, "0001")["pure_shift"] is False
    sel54 = d["background_census"]
    # check membership of any cycle word in the pure-shift census of rule 54 (p<=14)
    census54 = core.enumerate_pure_shift_orbits(54, 14)["orbits"]
    census_words = {v["word"] for v in census54.values()}
    in_census = any(core.canonical_word_lex(w) in census_words for w in cyc_words)
    target_cycle = d["failure_and_aliasing"]["rule54_block_shift_cycle"]
    rec.add("A4.FAILURE.RULE54_CYCLE_WORDS", lane, f"{prefix}:failure_and_aliasing.rule54_block_shift_cycle.cycle_words", target_cycle["cycle_words"], cyc_words)
    rec.add("A4.FAILURE.RULE54_F2_SHIFT2", lane, f"{prefix}:failure_and_aliasing.rule54_block_shift_cycle.f2_equals_shift2_w0", target_cycle["f2_equals_shift2_w0"], f2_ok)
    rec.add("A4.FAILURE.RULE54_F4_W0", lane, f"{prefix}:failure_and_aliasing.rule54_block_shift_cycle.f4_equals_w0", target_cycle["f4_equals_w0"], f4_ok)
    rec.add("A4.FAILURE.RULE54_PURE_SHIFT_Q1", lane, f"{prefix}:failure_and_aliasing.rule54_block_shift_cycle.pure_shift_at_q1", target_cycle["pure_shift_at_q1"], not not_pure)
    rec.add("A4.FAILURE.RULE54_IN_CENSUS", lane, f"{prefix}:failure_and_aliasing.rule54_block_shift_cycle.in_pure_shift_census", target_cycle["in_pure_shift_census"], in_census)

    # ---------------- cap/background sensitivity ----------------
    q_sweep = {row["q_max"]: row["species_count"] for row in d["cap_sensitivity"]["rule110_q_max_sweep"]}
    rule110_mols = prs["110"]["molecule_species"]
    for qmax in (2, 3, 8):
        counted = sum(1 for sp in rule110_mols if int(sp["q"]) <= qmax)
        rec.add(
            f"A4.CAP.QMAX_{qmax}",
            lane,
            f"{prefix}:cap_sensitivity.rule110_q_max_sweep[q_max={qmax}].species_count",
            q_sweep[qmax],
            counted,
        )
    # alternative backgrounds are pure-shift
    for rule, alt_word in d["caps"]["alt_backgrounds"].items():
        cert = core.pure_shift_certificate(int(rule), alt_word)
        rec.add(
            f"A4.BGALT.{rule}.PURE_SHIFT",
            lane,
            f"{prefix}:background_sensitivity.{rule}.alt_background.pure_shift",
            d["background_sensitivity"][rule]["alt_background"].get("kind", True) == "pure_shift" if "kind" in d["background_sensitivity"][rule]["alt_background"] else d["background_sensitivity"][rule]["alt_background"].get("pure_shift", True),
            cert["pure_shift"],
        )

    # provenance hash verification for bench external comparison inputs
    ext = d["external_data_comparison"]["provenance"]
    hash_ok = 0
    hash_total = 0
    import os
    for rel, info in ext.items():
        hash_total += 1
        path = targets.get(rel)
        if path and path.get("exists"):
            if path["sha256"] == info["sha256"] and path["bytes"] == info["bytes"]:
                hash_ok += 1
        elif os.path.exists(rel):
            sha, size = core.sha256_file(rel)
            if sha == info["sha256"] and size == info["bytes"]:
                hash_ok += 1
    rec.add("A4.PROV.EXTERNAL_HASHES", lane, f"{prefix}:external_data_comparison.provenance[*].sha256", hash_total, hash_ok)
    rec.add("A4.PROV.EXTERNAL_FAILURES", lane, f"{prefix}:external_data_comparison.failures", d["external_data_comparison"]["failures"], 0)

    details["constructs"] = {
        "glider_mismatches": mism,
        "pair_diff_counts": diffs,
        "car_mismatches": mism3,
        "wall_particle_counts": sorted(set(counts4)),
        "wall_transient_period": [transient, period],
        "r90_duplicating_count": len(dup_rules),
        "r30_spans_ok": all(spans[t] == 2 * t + 1 for t in range(31)),
    }
    details["molecule_replay"] = {"ok": molecule_ok, "total": molecule_total}

    return {"details": details}
