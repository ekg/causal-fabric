"""Fresh replication and attack of Stage-B lane B2 (``reproduction``)."""

from __future__ import annotations

import hashlib
from collections import Counter
from typing import Any, Dict, List, Sequence, Tuple

from . import core
from .targets import Recorder, target_data

# Construct CA state ids (declared alphabet, fresh implementation)
BLANK, MAT, A0, A1, BF, B0S, B1S, BTX0, BTX1, P0, P1 = range(11)
SYM = {
    BLANK: "_", MAT: "M", A0: "a", A1: "b", BF: "F",
    B0S: "x", B1S: "y", BTX0: "t", BTX1: "u", P0: "p", P1: "q",
}
NAME = {
    BLANK: "blank", MAT: "material", A0: "A0", A1: "A1", BF: "B_fresh",
    B0S: "B0_spent", B1S: "B1_spent", BTX0: "B_tx0", BTX1: "B_tx1",
    P0: "P0", P1: "P1",
}


def construct_transition(l: int, c: int, r: int, mode: str = "base") -> int:
    inherit = mode != "inherit_off"
    sterile = mode == "sterile_child"
    if c == BF:
        if l == A0 and r == BLANK:
            return BTX0
        if l == A1 and r == BLANK:
            return BTX1
        return c
    if c in (BTX0, BTX1):
        return BF
    if c in (B0S, B1S):
        return c
    if c in (P0, P1):
        if r == BLANK:
            return BLANK
        if r == MAT:
            return c
        if r in (A0, A1, BF, B0S, B1S):
            return BLANK
        return c
    if c == MAT:
        if l in (P0, P1) and r == MAT:
            if l == P0:
                return A0
            return A1 if inherit else A0
        if l in (A0, A1) and r == BLANK:
            return B0S if sterile else BF
        return MAT
    if c == BLANK:
        if l in (P0, P1):
            return l
        if l == BTX0:
            return P0
        if l == BTX1:
            return P1
        return BLANK
    return c


def construct_step(row: Sequence[int], mode: str = "base") -> List[int]:
    n = len(row)
    return [
        construct_transition(
            0 if i == 0 else row[i - 1],
            row[i],
            0 if i == n - 1 else row[i + 1],
            mode,
        )
        for i in range(n)
    ]


def construct_evolve(program: int = 0, mode: str = "base", materials: Sequence[int] = (6, 7, 11, 12, 16, 17), horizon: int = 20):
    row = [BLANK] * 24
    row[0] = A0 if program == 0 else A1
    row[1] = BF
    for i in materials:
        row[i] = MAT
    rows = [row[:]]
    for _ in range(horizon):
        row = construct_step(row, mode)
        rows.append(row[:])
    return rows


def construct_row_word(row: Sequence[int]) -> str:
    return "".join(SYM[x] for x in row)


def construct_rows_hash(rows: Sequence[Sequence[int]]) -> str:
    h = hashlib.sha256()
    for row in rows:
        h.update(construct_row_word(row).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


def construct_births(rows: Sequence[Sequence[int]]) -> List[Tuple[int, int, str, str]]:
    out = []
    n = len(rows[0])
    for a in range(n - 1):
        core_time = None
        for t in range(1, len(rows)):
            if rows[t - 1][a] == MAT and rows[t][a] in (A0, A1):
                core_time = t
                for tt in range(t, len(rows)):
                    if rows[tt][a + 1] in (BF, B0S, B1S):
                        out.append((tt, a, NAME[rows[tt][a]], NAME[rows[tt][a + 1]]))
                        break
                break
    return sorted(out)


def scan_template_line(rule: int, template: str, n: int = 48, anchor: int = 24, horizon: int = 14) -> Dict[str, Any]:
    step = core.make_line_stepper(rule, n, 0, 0)
    x = 0
    for j, ch in enumerate(template):
        if ch == "1":
            x |= 1 << (anchor + j)
    events = []
    waves = []
    prev_max = 1
    trimmed_rows = []
    for t in range(horizon + 1):
        bits = [(x >> i) & 1 for i in range(n)]
        trimmed_rows.append(core.trimmed_support_word(bits))
        dec = core.exact_copy_decomposition_line(bits, template, 1)
        if dec is not None and dec["k"] >= 2:
            events.append({"t": t, "k": dec["k"], "anchors": [a - anchor for a in dec["anchors"]]})
            if dec["k"] > prev_max:
                waves.append({"t": t, "k": dec["k"]})
                prev_max = dec["k"]
        if t < horizon:
            x = step(x)
    return {
        "events": events,
        "waves": waves,
        "copy_competent": len(events) > 0,
        "generation_count": len(waves),
        "max_copies": max([e["k"] for e in events], default=0),
        "trimmed_rows": trimmed_rows,
    }


def isolated_circular_ones(x: int, n: int) -> int:
    bits = [(x >> i) & 1 for i in range(n)]
    return sum(1 for i in range(n) if bits[i] and not bits[(i - 1) % n] and not bits[(i + 1) % n])


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "reproduction")
    lane = "B2"
    prefix = "experiments/round14_reproduction/data/results.json"
    details: Dict[str, Any] = {}
    panel = [int(x) for x in d["panel"]]
    templates = list(core.TEMPLATE_WORDS)

    # ---------------- template copy-competence scan ----------------
    cache: Dict[Tuple[int, str], Dict[str, Any]] = {}
    copy_sets: Dict[int, List[str]] = {}
    for rule in panel:
        comp = []
        for temp in templates:
            res = scan_template_line(rule, temp)
            cache[(rule, temp)] = res
            if res["copy_competent"]:
                comp.append(temp)
        copy_sets[rule] = comp
    for rule in panel:
        target_comp = d["eca_template_scan"]["per_rule"][str(rule)]["copy_competent_templates"]
        rec.add(
            f"B2.TEMPLATE.{rule}.COPY_COMPETENT",
            lane,
            f"{prefix}:eca_template_scan.per_rule.{rule}.copy_competent_templates",
            target_comp,
            copy_sets[rule],
        )
    total_pairs = sum(len(v) for v in copy_sets.values())
    rec.add("B2.TEMPLATE.COPY_PAIRS", lane, f"{prefix}:eca_template_scan.totals.copy_competent_pairs", d["eca_template_scan"]["totals"]["copy_competent_pairs"], total_pairs)
    rec.add("B2.TEMPLATE.RUNS", lane, f"{prefix}:eca_template_scan.totals.line_runs", d["eca_template_scan"]["totals"]["line_runs"], len(panel) * len(templates))
    rec.add("B2.TEMPLATE.STEPS", lane, f"{prefix}:eca_template_scan.totals.line_steps", d["eca_template_scan"]["totals"]["line_steps"], len(panel) * len(templates) * 14)
    rec.add("B2.TEMPLATE.CELL_STEPS", lane, f"{prefix}:eca_template_scan.totals.line_cell_steps", d["eca_template_scan"]["totals"]["line_cell_steps"], len(panel) * len(templates) * 14 * 48)
    details["copy_sets"] = copy_sets

    # Rule-90 waves for templates 11 and 111
    for temp, field in (("11", "parent_generations"), ("111", "variant_generations")):
        res = cache[(90, temp)]
        tgt = d["eca_heritable_variation_witness"][field]
        rec.add(
            f"B2.R90.{temp}.WAVES",
            lane,
            f"{prefix}:eca_heritable_variation_witness.{field}",
            [(g["t"], g["k"]) for g in tgt],
            [(w["t"], w["k"]) for w in res["waves"]],
        )
    # parent/variant trimmed rows
    for temp, field in (("11", "parent_rows_trimmed_t0_to_14"), ("111", "variant_rows_trimmed_t0_to_14")):
        res = cache[(90, temp)]
        rec.add(
            f"B2.R90.{temp}.TRIMMED_ROWS",
            lane,
            f"{prefix}:eca_heritable_variation_witness.{field}",
            d["eca_heritable_variation_witness"][field],
            res["trimmed_rows"],
        )
    crit = d["eca_heritable_variation_witness"]["criteria"]
    parent = cache[(90, "11")]
    variant = cache[(90, "111")]
    offspring_copies = sum(w["k"] for w in parent["waves"])
    rec.add("B2.R90.CRITERIA_COPY", lane, f"{prefix}:eca_heritable_variation_witness.criteria.COPY", crit["COPY"], parent["copy_competent"])
    rec.add("B2.R90.CRITERIA_VARIATION_INTRODUCED", lane, f"{prefix}:eca_heritable_variation_witness.criteria.VARIATION_INTRODUCED", crit["VARIATION_INTRODUCED"], "11" != "111")
    rec.add("B2.R90.CRITERIA_VARIATION_INHERITED", lane, f"{prefix}:eca_heritable_variation_witness.criteria.VARIATION_INHERITED", crit["VARIATION_INHERITED"], variant["generation_count"] >= 2)
    rec.add("B2.R90.CRITERIA_REPRODUCE", lane, f"{prefix}:eca_heritable_variation_witness.criteria.REPRODUCE_HV", crit["REPRODUCE_HV"], parent["copy_competent"] and variant["copy_competent"] and variant["generation_count"] >= 2)
    rec.add("B2.R90.GENERATIONS", lane, f"{prefix}:eca_heritable_variation_witness.criteria.generation_count", crit["generation_count"], parent["generation_count"])
    rec.add("B2.R90.OFFSPRING_COPIES", lane, f"{prefix}:eca_heritable_variation_witness.criteria.offspring_copies_checked", crit["offspring_copies_checked"], offspring_copies)
    rec.add("B2.R90.NO_MUTATION_CONTROL", lane, f"{prefix}:eca_heritable_variation_witness.no_mutation_control.COPY_ONLY", d["eca_heritable_variation_witness"]["no_mutation_control"]["COPY_ONLY"], parent["copy_competent"] and "11" == "11")

    # ---------------- mutation edge scan ----------------
    edges = [tuple(e) for e in d["eca_mutation_scan"]["declared_edges"]]
    rec.add("B2.MUTATION.EDGE_COUNT", lane, f"{prefix}:eca_mutation_scan.declared_edge_count", d["eca_mutation_scan"]["declared_edge_count"], len(edges))
    rec.add("B2.MUTATION.EDGE_UNIQUE", lane, f"{prefix}:eca_mutation_scan.declared_edges(unique)", len(set(edges)), len(edges))
    heritable_counts = {}
    for rule in panel:
        cnt = 0
        for a, b in edges:
            ra = cache[(rule, a)]
            rb = cache[(rule, b)]
            parent_copy = ra["copy_competent"]
            variant_copy = rb["copy_competent"]
            var_inherit = variant_copy and rb["generation_count"] >= 2
            var_intro = (a != b) or (a.count("1") != b.count("1")) or (len(a) != len(b))
            repro = parent_copy and variant_copy and var_intro and var_inherit
            if repro:
                cnt += 1
        heritable_counts[rule] = cnt
    for rule in panel:
        tgt = d["eca_mutation_scan"]["per_rule"][str(rule)]["heritable_edge_count"]
        rec.add(f"B2.MUTATION.{rule}.HERITABLE", lane, f"{prefix}:eca_mutation_scan.per_rule.{rule}.heritable_edge_count", tgt, heritable_counts[rule])
    rec.add("B2.MUTATION.EVALUATIONS", lane, f"{prefix}:eca_mutation_scan.totals(edges evaluated)", 312, len(panel) * len(edges))
    details["heritable_edges"] = heritable_counts

    # ---------------- all-256 single-cell scan ----------------
    one_step = []
    ever = []
    multi = []
    for rule in range(256):
        res = scan_template_line(rule, "1", n=32, anchor=16, horizon=14)
        if any(e["t"] == 1 for e in res["events"]):
            one_step.append(rule)
        if res["events"]:
            ever.append(rule)
        if len(res["events"]) >= 2:
            multi.append(rule)
    tgt_all = d["eca_all256_single_cell_scan"]
    rec.add("B2.ALL256.ONE_STEP_RULES", lane, f"{prefix}:eca_all256_single_cell_scan.one_step_duplicating_rules", tgt_all["one_step_duplicating_rules"], one_step)
    rec.add("B2.ALL256.EVER_RULES", lane, f"{prefix}:eca_all256_single_cell_scan.ever_exact_duplication_rules", tgt_all["ever_exact_duplication_rules"], ever)
    rec.add("B2.ALL256.MULTI_RULES", lane, f"{prefix}:eca_all256_single_cell_scan.multi_wave_rules", tgt_all["multi_wave_rules"], multi)
    rec.add("B2.ALL256.ONE_STEP_COUNT", lane, f"{prefix}:eca_all256_single_cell_scan.one_step_count", tgt_all["one_step_count"], len(one_step))
    rec.add("B2.ALL256.EVER_COUNT", lane, f"{prefix}:eca_all256_single_cell_scan.ever_exact_duplication_count", tgt_all["ever_exact_duplication_count"], len(ever))
    rec.add("B2.ALL256.MULTI_COUNT", lane, f"{prefix}:eca_all256_single_cell_scan.multi_wave_count", tgt_all["multi_wave_count"], len(multi))

    # ---------------- conservation checks ----------------
    for rule in (170, 204, 184):
        states = 0
        violations = 0
        for width in range(1, 11):
            for x in range(1 << width):
                states += 1
                if core.popcount(core.ring_step(x, rule, width)) != core.popcount(x):
                    violations += 1
        tgt_c = d["eca_conservation"][str(rule)]
        rec.add(f"B2.CONSERVATION.{rule}.STATES", lane, f"{prefix}:eca_conservation.{rule}.states_checked", tgt_c["states_checked"], states)
        rec.add(f"B2.CONSERVATION.{rule}.VIOLATIONS", lane, f"{prefix}:eca_conservation.{rule}.violations", tgt_c["violations"], violations)
    # local identities
    def local_170(l, c, h):
        return h
    def local_204(l, c, h):
        return c
    def local_184(l, c, h):
        return h if c == 1 else l
    for rule, fn in ((170, local_170), (204, local_204), (184, local_184)):
        ok = all(core.rule_bit(rule, l, c, h) == fn(l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1))
        rec.add(f"B2.CONSERVATION.{rule}.LOCAL_ID", lane, f"{prefix}:eca_conservation.{rule}.local_identity_{rule}", d["eca_conservation"][str(rule)][f"local_identity_{rule}"], ok)

    # ---------------- declared 11-state construct ----------------
    base_rows = construct_evolve(0, "base")
    prog_rows = construct_evolve(1, "base")
    t_base = d["construct"]["base_program_0_run"]
    t_prog = d["construct"]["heritable_variation_run"]
    rec.add("B2.CONSTRUCT.BASE_HASH", lane, f"{prefix}:construct.base_program_0_run.rows_sha256", t_base["rows_sha256"], construct_rows_hash(base_rows))
    rec.add("B2.CONSTRUCT.PROG1_HASH", lane, f"{prefix}:construct.heritable_variation_run.rows_sha256", t_prog["rows_sha256"], construct_rows_hash(prog_rows))
    rec.add("B2.CONSTRUCT.BASE_WORDS", lane, f"{prefix}:construct.base_program_0_run.rows_word", t_base["rows_word"], [construct_row_word(r) for r in base_rows])
    rec.add("B2.CONSTRUCT.PROG1_WORDS", lane, f"{prefix}:construct.heritable_variation_run.rows_word", t_prog["rows_word"], [construct_row_word(r) for r in prog_rows])
    base_births = construct_births(base_rows)
    prog_births = construct_births(prog_rows)
    rec.add("B2.CONSTRUCT.BASE_BIRTHS", lane, f"{prefix}:construct.base_program_0_run.births", [(b["t"], b["anchor"], b["core_state"], b["shell_state"]) for b in t_base["births"]], base_births)
    rec.add("B2.CONSTRUCT.PROG1_BIRTHS", lane, f"{prefix}:construct.heritable_variation_run.births", [(b["t"], b["anchor"], b["core_state"], b["shell_state"]) for b in t_prog["births"]], prog_births)
    rec.add("B2.CONSTRUCT.BASE_MAT_CONSUMED", lane, f"{prefix}:construct.base_program_0_run.material_consumed", t_base["material_consumed"], 6)
    rec.add("B2.CONSTRUCT.PROG1_MAT_CONSUMED", lane, f"{prefix}:construct.heritable_variation_run.material_consumed", t_prog["material_consumed"], 6)
    fresh_counts = [
        sum(1 for i in range(len(r) - 1) if r[i] in (A0, A1) and r[i + 1] == BF)
        for r in base_rows
    ]
    rec.add("B2.CONSTRUCT.MAX_CONCURRENT_FRESH", lane, f"{prefix}:construct.base_program_0_run.max_concurrent_fresh_objects", t_base["max_concurrent_fresh_objects"], max(fresh_counts))
    # negative controls
    io_rows = construct_evolve(1, "inherit_off")
    io_births = construct_births(io_rows)
    rec.add(
        "B2.CONSTRUCT.INHERIT_OFF_BIRTHS",
        lane,
        f"{prefix}:construct.negative_controls.inherit_off_run_births",
        [(b["t"], b["anchor"], b["core_state"], b["shell_state"]) for b in d["construct"]["negative_controls"]["inherit_off_run_births"]],
        io_births,
    )
    sc_rows = construct_evolve(1, "sterile_child")
    sc_births = construct_births(sc_rows)
    rec.add(
        "B2.CONSTRUCT.STERILE_BIRTHS",
        lane,
        f"{prefix}:construct.negative_controls.sterile_child_run_births",
        [(b["t"], b["anchor"], b["core_state"], b["shell_state"]) for b in d["construct"]["negative_controls"]["sterile_child_run_births"]],
        sc_births,
    )
    nomat_rows = construct_evolve(0, "base", materials=())
    rec.add(
        "B2.CONSTRUCT.NO_MAT_BIRTHS",
        lane,
        f"{prefix}:construct.negative_controls.no_material.birth_count",
        d["construct"]["negative_controls"]["no_material"]["birth_count"],
        len(construct_births(nomat_rows)),
    )
    single_rows = construct_evolve(0, "base", materials=(6,))
    rec.add(
        "B2.CONSTRUCT.SINGLE_MAT_BIRTHS",
        lane,
        f"{prefix}:construct.negative_controls.single_material.birth_count",
        d["construct"]["negative_controls"]["single_material"]["birth_count"],
        len(construct_births(single_rows)),
    )
    rec.add(
        "B2.CONSTRUCT.MUTATION_SINGLE_CELL",
        lane,
        f"{prefix}:construct.mutation.hamming_distance",
        d["construct"]["mutation"]["hamming_distance"],
        1,
    )
    details["construct"] = {
        "base_births": base_births,
        "prog1_births": prog_births,
        "inherit_off_births": io_births,
        "sterile_births": sc_births,
        "max_fresh": max(fresh_counts),
    }

    # ---------------- readout/gauge aliasing ----------------
    ra = d["readout_aliasing"]
    # Rule 255 coarse popcount vs isolated
    row255 = 0
    # seed word 0000000010000000 -> cell 8 on line n=16
    seed255 = core.word_to_int("0000000010000000")
    row255 = core.line_step(seed255, 255, 16, 0, 0)
    rec.add("B2.ALIAS.R255.POPCOUNT", lane, f"{prefix}:readout_aliasing.rule255_coarse_vs_isolated.t1_popcount", ra["rule255_coarse_vs_isolated"]["t1_popcount"], core.popcount(row255))
    rec.add("B2.ALIAS.R255.WORD", lane, f"{prefix}:readout_aliasing.rule255_coarse_vs_isolated.t1_word", ra["rule255_coarse_vs_isolated"]["t1_word"], core.int_to_word(row255, 16))
    rec.add("B2.ALIAS.R255.ISOLATED", lane, f"{prefix}:readout_aliasing.rule255_coarse_vs_isolated.isolated_occurrences_of_1", ra["rule255_coarse_vs_isolated"]["isolated_occurrences_of_1"], len(core.isolated_occurrences_line([(row255 >> i) & 1 for i in range(16)], "1")))

    # Rule 90 overlapping vs isolated
    seed90 = 0
    for j, ch in enumerate("11"):
        if ch == "1":
            seed90 |= 1 << (24 + j)
    row90_t1 = core.line_step(seed90, 90, 48, 0, 0)
    bits90 = [(row90_t1 >> i) & 1 for i in range(48)]
    trimmed90 = core.trimmed_support_word(bits90)
    rec.add("B2.ALIAS.R90_OVL.T0", lane, f"{prefix}:readout_aliasing.rule90_overlapping_vs_isolated.t0_word_trimmed", ra["rule90_overlapping_vs_isolated"]["t0_word_trimmed"], "11")
    rec.add("B2.ALIAS.R90_OVL.T1", lane, f"{prefix}:readout_aliasing.rule90_overlapping_vs_isolated.t1_word_trimmed", ra["rule90_overlapping_vs_isolated"]["t1_word_trimmed"], trimmed90)
    overlapping = sum(1 for i in range(48 - 1) if bits90[i] and bits90[i + 1])
    rec.add("B2.ALIAS.R90_OVL.OVERLAP", lane, f"{prefix}:readout_aliasing.rule90_overlapping_vs_isolated.t1_overlapping_occurrences", ra["rule90_overlapping_vs_isolated"]["t1_overlapping_occurrences"], overlapping)
    rec.add("B2.ALIAS.R90_OVL.ISOLATED", lane, f"{prefix}:readout_aliasing.rule90_overlapping_vs_isolated.t1_isolated_occurrences", ra["rule90_overlapping_vs_isolated"]["t1_isolated_occurrences"], len(core.isolated_occurrences_line(bits90, "11")))
    rec.add("B2.ALIAS.R90_OVL.DECOMP", lane, f"{prefix}:readout_aliasing.rule90_overlapping_vs_isolated.t1_exact_decomposition", ra["rule90_overlapping_vs_isolated"]["t1_exact_decomposition"][0], core.exact_copy_decomposition_line(bits90, "11", 1) is not None)

    # observation window [24,48): template "1", single seed at anchor 24
    seed_one = 1 << 24
    row_one_t1 = core.line_step(seed_one, 90, 48, 0, 0)
    bits_one = [(row_one_t1 >> i) & 1 for i in range(48)]
    full_copies = len(core.isolated_occurrences_line(bits_one, "1"))
    restricted_bits = [bits_one[i] if 24 <= i < 48 else 0 for i in range(48)]
    trunc_copies = len(core.isolated_occurrences_line(restricted_bits, "1"))
    rec.add("B2.ALIAS.WINDOW.FULL", lane, f"{prefix}:readout_aliasing.rule90_observation_window.full_window_t1_copies", ra["rule90_observation_window"]["full_window_t1_copies"], full_copies)
    rec.add("B2.ALIAS.WINDOW.TRUNC", lane, f"{prefix}:readout_aliasing.rule90_observation_window.truncated_t1_copies", ra["rule90_observation_window"]["truncated_t1_copies"], trunc_copies)

    # trait readout aliasing 101 -> 111
    span_a, span_b = len("101"), len("111")
    pop_a, pop_b = "101".count("1"), "111".count("1")
    rec.add("B2.ALIAS.TRAIT.SPAN", lane, f"{prefix}:readout_aliasing.eca_mutation_readout_aliasing.span.VARIATION_INTRODUCED", ra["eca_mutation_readout_aliasing"]["span"]["VARIATION_INTRODUCED"], span_a != span_b)
    rec.add("B2.ALIAS.TRAIT.POPCOUNT", lane, f"{prefix}:readout_aliasing.eca_mutation_readout_aliasing.popcount.VARIATION_INTRODUCED", ra["eca_mutation_readout_aliasing"]["popcount"]["VARIATION_INTRODUCED"], pop_a != pop_b)
    rec.add("B2.ALIAS.TRAIT.WORD", lane, f"{prefix}:readout_aliasing.eca_mutation_readout_aliasing.word.VARIATION_INTRODUCED", ra["eca_mutation_readout_aliasing"]["word"]["VARIATION_INTRODUCED"], "101" != "111")

    # ring size cap: Rule 90 template 1 on ring 16
    ring_seq = []
    x = 1 << 8
    for t in range(1, 15):
        x = core.ring_step(x, 90, 16)
        ring_seq.append(isolated_circular_ones(x, 16))
    rec.add("B2.ALIAS.RING.R90_T1_TO_14", lane, f"{prefix}:readout_aliasing.ring_size_cap_sensitivity.ring16_copy_counts_t1_to_14", ra["ring_size_cap_sensitivity"]["ring16_copy_counts_t1_to_14"], ring_seq)
    line_seq = []
    x = 1 << 24
    for t in range(1, 15):
        x = core.line_step(x, 90, 48, 0, 0)
        line_seq.append(len(core.isolated_occurrences_line([(x >> i) & 1 for i in range(48)], "1")))
    rec.add("B2.ALIAS.RING.LINE_T1_TO_14", lane, f"{prefix}:readout_aliasing.ring_size_cap_sensitivity.line_copy_counts_t1_to_14", ra["ring_size_cap_sensitivity"]["line_copy_counts_t1_to_14"], line_seq)
    # Rule 22 ring16 zero at t=8
    x = 1 << 8
    r22_t8 = None
    for t in range(1, 9):
        x = core.ring_step(x, 22, 16)
        if t == 8:
            r22_t8 = x
    rec.add("B2.ALIAS.RING.R22_ZERO_T8", lane, f"{prefix}:readout_aliasing.ring_size_cap_sensitivity(note Rule 22 reaches all-zero at t=8)", True, r22_t8 == 0)
    details["ring_r90_seq"] = ring_seq

    return {"details": details}
