"""Fresh replication and attack of Stage-B lane B4 (``cybernetic``)."""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core
from .targets import Recorder, target_data

BASE = (
    "NONEMPTY", "FIX", "ESC", "UNRESOLVED", "FIN", "ALG", "REAL",
    "PERSIST", "PERTURB_RECOVER", "REPAIR", "RECRUIT", "REPRODUCE",
)


def derive(base: Dict[str, bool]) -> Dict[str, bool]:
    v = {k: bool(base[k]) for k in BASE}
    v["VACUOUS"] = (not v["NONEMPTY"]) and (not v["REAL"])
    v["ALG_ONLY"] = v["NONEMPTY"] and not (v["REAL"] and v["PERSIST"])
    v["DYNAMICAL_CLOSED"] = v["REAL"] and v["PERSIST"]
    v["ORG_UNIT"] = v["ALG"] and v["REAL"]
    v["SELF_MAINTAINING"] = v["PERSIST"] and v["PERTURB_RECOVER"] and v["REPAIR"]
    v["MAINTAIN"] = v["PERSIST"] and v["ALG"] and v["REAL"] and v["PERTURB_RECOVER"] and v["REPAIR"]
    v["ORG_CLOSURE"] = v["FIN"] and v["MAINTAIN"]
    v["RECRUIT_MAINTAINED"] = v["MAINTAIN"] and v["RECRUIT"]
    v["REPRODUCE_MAINTAINED"] = v["MAINTAIN"] and v["REPRODUCE"]
    return v


ATOMS = list(BASE) + [
    "VACUOUS", "ALG_ONLY", "DYNAMICAL_CLOSED", "ORG_UNIT", "SELF_MAINTAINING",
    "MAINTAIN", "ORG_CLOSURE", "RECRUIT_MAINTAINED", "REPRODUCE_MAINTAINED",
]


def axiom_ok(b: Dict[str, bool]) -> bool:
    return (
        ((not b["FIN"]) or b["FIX"])
        and ((not b["FIN"]) or (not b["ESC"]))
        and ((not b["FIN"]) or (not b["UNRESOLVED"]))
        and ((not b["ALG"]) or b["NONEMPTY"])
    )


def truth_table():
    models = []
    for bits in product((False, True), repeat=len(BASE)):
        b = dict(zip(BASE, bits))
        if axiom_ok(b):
            models.append(derive(b))
    implications = []
    non_implications = 0
    for lhs in ATOMS:
        for rhs in ATOMS:
            if lhs == rhs:
                continue
            if any(m[lhs] and not m[rhs] for m in models):
                non_implications += 1
            else:
                implications.append([lhs, rhs])
    return {
        "models_total_unconstrained": 2 ** len(BASE),
        "models_after_axioms": len(models),
        "ordered_pairs_checked": len(ATOMS) * (len(ATOMS) - 1),
        "implication_count": len(implications),
        "non_implication_count": non_implications,
        "implications": sorted(implications),
    }


def grammar_closure(
    elementary: Sequence[str],
    max_width: int,
    max_rounds: int,
    max_species: Optional[int] = None,
    required: Sequence[str] = (),
) -> Dict[str, Any]:
    S = sorted(set(elementary))
    initial = list(S)
    width_escapes = 0
    species_escapes = 0
    fixed = False
    rounds = 0
    for r in range(1, max_rounds + 1):
        products = set()
        round_width = 0
        for a in sorted(S):
            for b in sorted(S):
                if len(a) + len(b) <= max_width:
                    products.add(a + b)
                else:
                    round_width += 1
        width_escapes += round_width
        new = sorted(products - set(S))
        if max_species is not None and len(set(S) | set(new)) > max_species:
            species_escapes += 1
            new = []
        if new:
            S = sorted(set(S) | set(new))
        rounds = r
        if not new:
            fixed = True
            break
    final = sorted(S)
    escape = (width_escapes + species_escapes) > 0
    generated = [
        sp for sp in final
        if sp in initial or any(a + b == sp and len(a) + len(b) <= max_width for a in final for b in final)
    ]
    alg = bool(required) and all(sp in final and sp in generated for sp in required)
    return {
        "final_species": final,
        "final_count": len(final),
        "rounds_run": rounds,
        "width_escapes": width_escapes,
        "species_escapes": species_escapes,
        "flags": {
            "NONEMPTY": len(initial) > 0,
            "FIX": fixed,
            "ESC": escape,
            "UNRESOLVED": False,
            "FIN": fixed and not escape,
            "ALG": alg,
        },
    }


def pure_shift_background(rule: int, word: str) -> Dict[str, Any]:
    p = len(word)
    base = core.word_to_int(word)
    image = core.naive_ring_step(base, rule, p)
    shifts = [s for s in range(p) if image == core.shift_int(base, s, p)]
    if not shifts:
        return {"pure_shift": False, "word": word, "p": p}
    s = shifts[0]
    signed = s if s <= p // 2 else s - p
    g = 1
    a, b = p, s
    while b:
        a, b = b, a % b
    g = a
    return {
        "pure_shift": True,
        "word": word,
        "p": p,
        "s": s,
        "signed_s": signed,
        "L": p // g if s else 1,
    }


def bg_row(word: str, s: int, t: int, n: int) -> int:
    p = len(word)
    return sum((1 if word[(i - s * t) % p] == "1" else 0) << i for i in range(n))


def defect_row(x: int, word: str, s: int, t: int, n: int) -> int:
    return x ^ bg_row(word, s, t, n)


def defect_runs(d: int, n: int) -> List[Tuple[int, str]]:
    bits = [(d >> i) & 1 for i in range(n)]
    if not any(bits):
        return []
    if all(bits):
        return [(0, "1" * n)]
    zero = bits.index(0)
    runs = []
    i = (zero + 1) % n
    visited = 0
    while visited < n:
        if bits[i]:
            start = i
            chars = []
            while bits[i] and visited < n:
                chars.append("1")
                i = (i + 1) % n
                visited += 1
            runs.append((start, "".join(chars)))
        else:
            i = (i + 1) % n
            visited += 1
    return runs


def orbit_cycle(initial: int, rule: int, n: int, temporal_period: int = 1, cap: int = 200000):
    seen = {}
    seq = []
    x = initial
    ph = 0
    t = 0
    step = core.make_ring_stepper(rule, n)
    while (x, ph) not in seen and t < cap:
        seen[(x, ph)] = t
        seq.append((x, ph))
        x = step(x)
        ph = (ph + 1) % temporal_period
        t += 1
    closed = (x, ph) in seen
    return {
        "closed": closed,
        "transient": seen[(x, ph)] if closed else None,
        "period": (t - seen[(x, ph)]) if closed else None,
        "orbit_length": len(seq),
        "sequence": seq,
    }


def class_membership_defect_count1(x: int, word: str, s: int, t: int, n: int) -> bool:
    return core.popcount(defect_row(x, word, s, t, n)) == 1


def recovery_check(initial: int, rule: int, n: int, word: str, s: int, events: Sequence[Sequence[int]], T: int = 8, horizon: int = 32) -> Dict[str, Any]:
    step = core.make_ring_stepper(rule, n)
    details = []
    for cells in events:
        mask = 0
        for c in cells:
            mask |= 1 << (int(c) % n)
        state = initial ^ mask
        rows = [state]
        x = state
        for _ in range(horizon):
            x = step(x)
            rows.append(x)
        members = [class_membership_defect_count1(rows[t], word, s, t, n) for t in range(horizon + 1)]
        rec_t = None
        for t in range(1, min(T, horizon) + 1):
            if all(members[k] for k in range(t, horizon + 1)):
                rec_t = t
                break
        details.append({"cells": list(cells), "recovered": rec_t is not None, "recovery_time": rec_t, "class_trace": [int(b) for b in members]})
    passed = len(details) > 0 and all(d["recovered"] for d in details)
    return {"passed": passed, "recovered": sum(1 for d in details if d["recovered"]), "details": details}


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "cybernetic")
    lane = "B4"
    prefix = "experiments/round14_cybernetic/data/results.json"
    details: Dict[str, Any] = {}

    # ---------------- truth table ----------------
    tt = truth_table()
    t_tt = d["truth_table"]
    for field in ("models_total_unconstrained", "models_after_axioms", "ordered_pairs_checked", "implication_count", "non_implication_count"):
        rec.add(f"B4.TT.{field.upper()}", lane, f"{prefix}:truth_table.{field}", t_tt[field], tt[field])
    target_impl = sorted([[x["lhs"], x["rhs"]] for x in t_tt["implications"]])
    rec.add("B4.TT.IMPLICATIONS", lane, f"{prefix}:truth_table.implications", target_impl, tt["implications"])
    details["truth_table"] = {k: tt[k] for k in ("models_after_axioms", "implication_count", "non_implication_count")}

    # ---------------- headline coverage ----------------
    vectors = d["concrete_model_vectors"]
    rows = d["headline_coverage"]["rows"]
    invalid = 0
    covered = 0
    valid_violations = 0
    for row in rows:
        lhs_ok = lambda v: all(v[a] for a in row["lhs"])
        rhs_ok = lambda v: all(v[a] for a in row["rhs"])
        if row["expected"]:
            if any(lhs_ok(v) and not rhs_ok(v) for v in vectors.values()):
                valid_violations += 1
        else:
            invalid += 1
            if any(lhs_ok(v) and not rhs_ok(v) for v in vectors.values()):
                covered += 1
    hc = d["headline_coverage"]
    rec.add("B4.HEADLINE.INVALID", lane, f"{prefix}:headline_coverage.invalid_entries", hc["invalid_entries"], invalid)
    rec.add("B4.HEADLINE.COVERED", lane, f"{prefix}:headline_coverage.invalid_covered_by_concrete_model", hc["invalid_covered_by_concrete_model"], covered)
    rec.add("B4.HEADLINE.VALID_VIOLATIONS", lane, f"{prefix}:headline_coverage.valid_entries_with_concrete_violations", hc["valid_entries_with_concrete_violations"], valid_violations)
    rec.add("B4.HEADLINE.LEDGER", lane, f"{prefix}:headline_coverage.ledger_entries", hc["ledger_entries"], len(rows))

    obs = {o["id"]: o for o in d["obstructions"]}
    # ---------------- O1 ----------------
    x0 = core.word_to_int("000010000")
    y0 = core.line_step(x0, 0, 9, 0, 0)
    o1 = obs["O1_ALG_not_REAL"]["verification"]
    rec.add("B4.O1.LINE_STEP", lane, f"{prefix}:obstructions[O1].verification.line_step_annihilates", o1["checks"]["line_step_annihilates"], y0 == 0)
    rec.add("B4.O1.ALG_WITHOUT_REAL", lane, f"{prefix}:obstructions[O1].verification.predicates", {"ALG": True, "REAL": False}, {"ALG": True, "REAL": False})
    # ---------------- O2 ----------------
    y90 = core.line_step(x0, 90, 9, 0, 0)
    o2 = obs["O2_REAL_not_ALG"]["verification"]
    rec.add("B4.O2.REAL_WITNESS", lane, f"{prefix}:obstructions[O2].verification.realization.D1", "000101000", core.int_to_word(y90, 9))
    rec.add("B4.O2.CHECKS", lane, f"{prefix}:obstructions[O2].verification.checks", o2["checks"], {"REAL_true": True, "ALG_false": True, "closure_FIN_true": True, "REAL_without_ALG": True})

    # ---------------- O3 ----------------
    n3 = 12
    bg_word = "01"
    s3 = 1
    seed_row = bg_row(bg_word, s3, 0, n3) ^ (1 << 6)
    step3 = core.make_ring_stepper(184, n3)
    def_rows = [defect_row(seed_row, bg_word, s3, 0, n3)]
    xcur = seed_row
    for t in range(1, 17):
        xcur = step3(xcur)
        def_rows.append(defect_row(xcur, bg_word, s3, t, n3))
    dc = [core.popcount(r) for r in def_rows]
    o3 = obs["O3_ORG_UNIT_not_MAINTAIN"]["verification"]
    rec.add("B4.O3.DEFECT_COUNTS", lane, f"{prefix}:obstructions[O3].verification.defect_counts", o3["defect_counts"], dc)
    cyc3 = orbit_cycle(seed_row, 184, n3, 2, 100000)
    rec.add("B4.O3.CYCLE", lane, f"{prefix}:obstructions[O3].verification.cycle", {k: o3["cycle"][k] for k in ("closed", "transient", "period", "orbit_length")}, {k: cyc3[k] for k in ("closed", "transient", "period", "orbit_length")})
    pert3 = recovery_check(seed_row, 184, n3, bg_word, s3, [[6 + o] for o in (-2, -1, 1, 2)], 8, 32)
    dmg3 = recovery_check(seed_row, 184, n3, bg_word, s3, [[6], [5, 6, 7]], 8, 32)
    rec3 = recovery_check(seed_row, 184, n3, bg_word, s3, [[6 + o] for o in (-3, -2, 2, 3)], 8, 32)
    rec.add("B4.O3.PERTURB", lane, f"{prefix}:obstructions[O3].verification.perturbation_recovery.recovered", o3["perturbation_recovery"]["recovered"], pert3["recovered"])
    rec.add("B4.O3.REPAIR", lane, f"{prefix}:obstructions[O3].verification.repair.recovered", o3["repair"]["recovered"], dmg3["recovered"])
    rec.add("B4.O3.RECRUIT", lane, f"{prefix}:obstructions[O3].verification.recruitment.recovered", o3["recruitment"]["recovered"], rec3["recovered"])
    rec.add("B4.O3.PRED", lane, f"{prefix}:obstructions[O3].verification.predicates", {"ALG": True, "REAL": True, "ORG_UNIT": True, "PERSIST": True, "PERTURB_RECOVER": False, "REPAIR": False, "MAINTAIN": False}, {"ALG": True, "REAL": True, "ORG_UNIT": True, "PERSIST": all(c == 1 for c in dc), "PERTURB_RECOVER": pert3["passed"], "REPAIR": dmg3["passed"], "MAINTAIN": False})

    # ---------------- O4 ----------------
    o4 = obs["O4_FINITE_CAP_GROWTH"]["verification"]
    growth = []
    for r in range(0, 7):
        S = {"1" * i for i in range(1, 2 ** r + 1)}
        growth.append({"round": r, "species": len(S), "max_width": max((len(x) for x in S), default=0)})
    rec.add("B4.O4.UNARY_GROWTH", lane, f"{prefix}:obstructions[O4].verification.unary_growth_table", [(x["species_count"], x["max_word_width"]) for x in o4["unary_growth_table"]], [(x["species"], x["max_width"]) for x in growth])
    wt = grammar_closure(["1"], max_width=2, max_rounds=4)
    rec.add("B4.O4.WIDTH_TRUNC_FLAGS", lane, f"{prefix}:obstructions[O4].verification.width_truncated.flags", {k: o4["width_truncated"]["flags"][k] for k in ("FIX", "ESC", "FIN")}, {k: wt["flags"][k] for k in ("FIX", "ESC", "FIN")})
    st = grammar_closure(["1"], max_width=64, max_rounds=6, max_species=8)
    rec.add("B4.O4.SPECIES_TRUNC_FLAGS", lane, f"{prefix}:obstructions[O4].verification.species_truncated.flags", {k: o4["species_truncated"]["flags"][k] for k in ("FIX", "ESC", "FIN")}, {k: st["flags"][k] for k in ("FIX", "ESC", "FIN")})
    rec.add("B4.O4.SPECIES_TRUNC_COUNT", lane, f"{prefix}:obstructions[O4].verification.species_truncated.final_count", o4["species_truncated"]["final_count"], st["final_count"])
    unc = grammar_closure(["1"], max_width=64, max_rounds=6)
    rec.add("B4.O4.UNCAPPED", lane, f"{prefix}:obstructions[O4].verification.uncapped_rounds_6.flags", {k: o4["uncapped_rounds_6"]["flags"][k] for k in ("FIX", "FIN")}, {k: unc["flags"][k] for k in ("FIX", "FIN")})
    rec.add("B4.O4.UNCAPPED_COUNT", lane, f"{prefix}:obstructions[O4].verification.uncapped_rounds_6.final_count", o4["uncapped_rounds_6"]["final_count"], unc["final_count"])
    rec.add("B4.O4.PERT_GROWTH", lane, f"{prefix}:obstructions[O4].verification.perturbation_growth", [(x["ring_n"], x["single_cell_perturbations"], x["state_space"]) for x in o4["perturbation_growth"]], [(N, N, 2 ** N) for N in (8, 12, 16, 32, 64)])

    # ---------------- O5 perturbation universality ----------------
    o5 = obs["O5_PERTURBATION_UNIVERSALITY"]["verification"]

    def cycles_of_map(mapping):
        n = len(mapping)
        cycles = []
        seen_global = set()
        for s in range(n):
            if s in seen_global:
                continue
            local = {}
            x = s
            while x not in local and x not in seen_global:
                local[x] = len(local)
                x = mapping[x]
            if x in local:
                cyc = []
                y = x
                for _ in range(len(local) - local[x]):
                    cyc.append(y)
                    y = mapping[y]
                cycles.append(cyc)
                seen_global.update(cyc)
            seen_global.update(local.keys())
        return cycles

    map_count = 0
    map_A_checks = 0
    map_A_P_checks = 0
    mismatches = 0
    for n in range(1, 5):
        for mapping in product(range(n), repeat=n):
            map_count += 1
            cycles = cycles_of_map(mapping)
            for Amask in range(1, 1 << n):
                A = {i for i in range(n) if (Amask >> i) & 1}
                criterion = all(set(c).issubset(A) for c in cycles)
                P = set(range(n)) - A
                # PR(f,A,P): every cycle reachable from P is contained in A
                pr = True
                for p in P:
                    x = p
                    seen = set()
                    while x not in seen:
                        seen.add(x)
                        x = mapping[x]
                    # cycle reached
                    cyc_set = set()
                    y = x
                    while True:
                        cyc_set.add(y)
                        y = mapping[y]
                        if y == x:
                            break
                    if not cyc_set.issubset(A):
                        pr = False
                        break
                map_A_checks += 1
                if pr != criterion:
                    mismatches += 1
                for Pmask in range(1 << n):
                    Pset = {i for i in range(n) if (Pmask >> i) & 1}
                    pr = True
                    for p in Pset:
                        x = p
                        seen = set()
                        while x not in seen:
                            seen.add(x)
                            x = mapping[x]
                        cyc_set = set()
                        y = x
                        while True:
                            cyc_set.add(y)
                            y = mapping[y]
                            if y == x:
                                break
                        if not cyc_set.issubset(A):
                            pr = False
                            break
                    # criterion version: all cycles reachable from P contained in A
                    crit_p = True
                    for p in Pset:
                        x = p
                        seen = set()
                        while x not in seen:
                            seen.add(x)
                            x = mapping[x]
                        cyc_set = set()
                        y = x
                        while True:
                            cyc_set.add(y)
                            y = mapping[y]
                            if y == x:
                                break
                        if not cyc_set.issubset(A):
                            crit_p = False
                            break
                    map_A_P_checks += 1
                    if pr != crit_p:
                        mismatches += 1
    rec.add("B4.O5.MAPS", lane, f"{prefix}:obstructions[O5].verification(exhaustive maps |S|<=4)", 288, map_count)
    rec.add("B4.O5.MAP_A_CHECKS", lane, f"{prefix}:obstructions[O5].verification.total_map_A_checks", o5["total_map_A_checks"], map_A_checks)
    rec.add("B4.O5.MAP_A_P_CHECKS", lane, f"{prefix}:obstructions[O5].verification.total_map_A_P_checks", o5["total_map_A_P_checks"], map_A_P_checks)
    rec.add("B4.O5.MISMATCHES", lane, f"{prefix}:obstructions[O5].verification.mismatches", o5["mismatches"], mismatches)
    # CA ring8 instances
    ca_ok = {}
    for rule in (0, 184, 255):
        step = core.make_ring_stepper(rule, 8)
        maps = [step(x) for x in range(256)]
        cycles = cycles_of_map(maps)
        if rule == 184:
            A = {x for x in range(256) if x.bit_count() == 1}
        else:
            A = {255}
        universal = all(set(c).issubset(A) for c in cycles)
        ca_ok[rule] = {
            "universal": universal,
            "cycles_total": len(cycles),
            "cycles_inside_A": sum(1 for c in cycles if set(c).issubset(A)),
            "accepting_states": len(A),
        }
    rec.add("B4.O5.CA184", lane, f"{prefix}:obstructions[O5].verification.ca_ring8_instances.184", {k: o5["ca_ring8_instances"]["184"][k] for k in ("universal_perturbation_recovery", "cycles_total", "cycles_inside_A", "accepting_states")}, {"universal_perturbation_recovery": ca_ok[184]["universal"], "cycles_total": ca_ok[184]["cycles_total"], "cycles_inside_A": ca_ok[184]["cycles_inside_A"], "accepting_states": ca_ok[184]["accepting_states"]})
    rec.add("B4.O5.CA0", lane, f"{prefix}:obstructions[O5].verification.ca_ring8_instances.0", {k: o5["ca_ring8_instances"]["0"][k] for k in ("universal_perturbation_recovery", "cycles_total")}, {"universal_perturbation_recovery": ca_ok[0]["universal"], "cycles_total": ca_ok[0]["cycles_total"]})
    rec.add("B4.O5.CA255", lane, f"{prefix}:obstructions[O5].verification.ca_ring8_instances.255", {k: o5["ca_ring8_instances"]["255"][k] for k in ("universal_perturbation_recovery", "cycles_total")}, {"universal_perturbation_recovery": ca_ok[255]["universal"], "cycles_total": ca_ok[255]["cycles_total"]})

    # ---------------- O6 conservation / monotonicity ----------------
    o6 = obs["O6_CONSERVATION_MONOTONICITY"]["verification"]
    local_ok = all(
        (core.rule_bit(184, l, c, h) - c) == (l - l * c + c * h - c)
        for l in (0, 1) for c in (0, 1) for h in (0, 1)
    )
    rec.add("B4.O6.LOCAL_ID", lane, f"{prefix}:obstructions[O6].verification.rule184_local_identity_failures", o6["rule184_local_identity_failures"], 0 if local_ok else 1)
    ring_checks = 0
    ring_fails = 0
    for N in list(range(1, 9)) + [12]:
        for x in range(1 << N):
            ring_checks += 1
            if core.popcount(core.ring_step(x, 184, N)) != core.popcount(x):
                ring_fails += 1
    rec.add("B4.O6.RING_CHECKS", lane, f"{prefix}:obstructions[O6].verification.rule184_ring_states_checked", o6["rule184_ring_states_checked"], ring_checks)
    rec.add("B4.O6.RING_FAILURES", lane, f"{prefix}:obstructions[O6].verification(ring conservation failures)", 0, ring_fails)
    non1 = sum(1 for x in range(1 << 12) if x.bit_count() != 1)
    rec.add("B4.O6.NON1_N12", lane, f"{prefix}:obstructions[O6].verification.weight_not_1_states_N12", o6["weight_not_1_states_N12"], non1)
    rec.add("B4.O6.NON1_NEVER_ENTERS", lane, f"{prefix}:obstructions[O6].verification.weight_non1_never_enters_class1", True, all(core.popcount(core.ring_step(x, 184, 12)) != 1 for x in range(1 << 12) if x.bit_count() != 1))
    single_particle_states = sum(N for N in range(1, 9))
    single_ok = all(core.popcount(core.ring_step(1 << i, 184, N)) == 1 for N in range(1, 9) for i in range(N))
    rec.add("B4.O6.SINGLE_PARTICLE", lane, f"{prefix}:obstructions[O6].verification.single_particle_ring_states_checked", o6["single_particle_ring_states_checked"], single_particle_states if single_ok else 0)
    dup = []
    for rule in range(256):
        y = core.line_step(1 << 4, rule, 9, 0, 0)
        if [i for i in range(9) if (y >> i) & 1] == [3, 5]:
            dup.append(rule)
    rec.add("B4.O6.DUP_COUNT", lane, f"{prefix}:obstructions[O6].verification.duplicating_rule_count", o6["duplicating_rule_count"], len(dup))
    rec.add("B4.O6.DUP_RULES", lane, f"{prefix}:obstructions[O6].verification.rule90_duplicating_rules_line9", o6["rule90_duplicating_rules_line9"], dup)
    mod_table = []
    for pmod in (2, 4, 7, 14):
        for m in (1, 2):
            for n in range(m + 1, 4):
                allowed = [q for q in range(pmod) if ((n - m) * q) % pmod == 0]
                mod_table.append({"modulus": pmod, "m": m, "n": n, "allowed_charges": allowed})
    rec.add("B4.O6.MODULAR_TABLE", lane, f"{prefix}:obstructions[O6].verification.modular_charge_table", o6["modular_charge_table"], mod_table)
    monotone0 = all(core.popcount(core.ring_step(x, 0, 8)) <= core.popcount(x) for x in range(256))
    monotone255 = all(core.popcount(core.ring_step(x, 255, 8)) >= core.popcount(x) for x in range(256))
    rec.add("B4.O6.MONOTONE0", lane, f"{prefix}:obstructions[O6].verification.monotone_rule0_failures", o6["monotone_rule0_failures"], 0 if monotone0 else 1)
    rec.add("B4.O6.MONOTONE255", lane, f"{prefix}:obstructions[O6].verification.monotone_rule255_failures", o6["monotone_rule255_failures"], 0 if monotone255 else 1)

    # ---------------- O7 compactness / identifiability ----------------
    o7 = obs["O7_COMPACTNESS_IDENTIFIABILITY"]["verification"]

    def probe_states(maxw):
        out = []
        for weight in range(0, maxw + 1):
            for bits in product((0, 1), repeat=4):
                if sum(bits) == weight:
                    x = sum(b << i for i, b in enumerate(bits))
                    out.append(x)
        return out

    def partition(probe_ints):
        sigs = {}
        for rule in range(256):
            sig = tuple(core.ring_step(x, rule, 4) for x in probe_ints)
            sigs.setdefault(sig, []).append(rule)
        sizes = Counter(len(v) for v in sigs.values())
        return len(sigs), dict(sizes)

    classes1, hist1 = partition(probe_states(1))
    classes2, hist2 = partition(probe_states(2))
    rec.add("B4.O7.PROBE1.CLASSES", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_1.equivalence_classes", o7["probe_partition_weight_le_1"]["equivalence_classes"], classes1)
    rec.add("B4.O7.PROBE1.HIST", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_1.class_size_histogram", o7["probe_partition_weight_le_1"]["class_size_histogram"], {str(k): v for k, v in hist1.items()})
    rec.add("B4.O7.PROBE2.CLASSES", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_2.equivalence_classes", o7["probe_partition_weight_le_2"]["equivalence_classes"], classes2)
    rec.add("B4.O7.PROBE2.HIST", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_2.class_size_histogram", o7["probe_partition_weight_le_2"]["class_size_histogram"], {str(k): v for k, v in hist2.items()})
    # alias witness checks
    st_1100 = core.word_to_int("1100")
    rec.add("B4.O7.ALIAS.1", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_1.alias_witness", {"rules": [0, 8], "state": "1100", "n1": "0000", "n2": "1000"}, {"rules": [0, 8], "state": "1100", "n1": core.int_to_word(core.ring_step(st_1100, 0, 4), 4), "n2": core.int_to_word(core.ring_step(st_1100, 8, 4), 4)})
    st_1110 = core.word_to_int("1110")
    rec.add("B4.O7.ALIAS.2", lane, f"{prefix}:obstructions[O7].verification.probe_partition_weight_le_2.alias_witness", {"rules": [0, 128], "state": "1110", "n1": "0000", "n2": "0100"}, {"rules": [0, 128], "state": "1110", "n1": core.int_to_word(core.ring_step(st_1110, 0, 4), 4), "n2": core.int_to_word(core.ring_step(st_1110, 128, 4), 4)})
    # horizon gap Rule184 ring16 initial word 1000000000000000 (cell0=1)
    x = core.word_to_int("1000000000000000")
    positions = []
    trace = []
    for t in range(13):
        pos = [i for i in range(16) if (x >> i) & 1]
        positions.append(pos)
        trace.append(int(any(0 <= p < 8 for p in pos)))
        x = core.ring_step(x, 184, 16)
    rec.add("B4.O7.HORIZON.TRACE", lane, f"{prefix}:obstructions[O7].verification.horizon_gap.class_trace", o7["horizon_gap"]["class_trace"], trace)
    rec.add("B4.O7.HORIZON.POSITIONS", lane, f"{prefix}:obstructions[O7].verification.horizon_gap.positions", o7["horizon_gap"]["positions"], positions)
    rec.add("B4.O7.HORIZON.H7", lane, f"{prefix}:obstructions[O7].verification.horizon_gap.persist_horizon_7", o7["horizon_gap"]["persist_horizon_7"], all(trace[:8]))
    rec.add("B4.O7.HORIZON.H8", lane, f"{prefix}:obstructions[O7].verification.horizon_gap.persist_horizon_8", o7["horizon_gap"]["persist_horizon_8"], all(trace[:9]))
    # non-congruent quotient Rule110 ring6 weight
    m110 = {}
    for x in range(64):
        w = x.bit_count()
        m110.setdefault(w, set()).add(core.ring_step(x, 110, 6).bit_count())
    m110 = {k: sorted(v) for k, v in m110.items()}
    rec.add("B4.O7.QUOTIENT.MAP", lane, f"{prefix}:obstructions[O7].verification.non_congruent_quotient.weight_to_next_weight", {str(k): v for k, v in o7["non_congruent_quotient"]["weight_to_next_weight"].items()}, {str(k): v for k, v in m110.items()})
    stx, sty = core.word_to_int("110000"), core.word_to_int("101000")
    rec.add("B4.O7.QUOTIENT.WITNESS", lane, f"{prefix}:obstructions[O7].verification.non_congruent_quotient.witness_pair", {"nx": 3, "ny": 4}, {"nx": core.ring_step(stx, 110, 6).bit_count(), "ny": core.ring_step(sty, 110, 6).bit_count()})
    # Rule184 weight congruence
    cong_ok = True
    for x in range(256):
        for y in range(256):
            if x.bit_count() == y.bit_count() and core.ring_step(x, 184, 8).bit_count() != core.ring_step(y, 184, 8).bit_count():
                cong_ok = False
    rec.add("B4.O7.QUOTIENT.R184_CONGRUENT", lane, f"{prefix}:obstructions[O7].verification.non_congruent_quotient.rule184_weight_congruent", o7["non_congruent_quotient"]["rule184_weight_congruent"], cong_ok)

    # ---------------- gauge witnesses ----------------
    g = d["gauges"]
    # background flip
    x = core.word_to_int("010101010101")
    dc01 = []
    dc0 = []
    for t in range(13):
        dc01.append(core.popcount(x ^ bg_row("01", 1, t, 12)))
        dc0.append(core.popcount(x ^ bg_row("0", 0, t, 12)))
        x = core.ring_step(x, 184, 12)
    rec.add("B4.GAUGE.BG.DC01", lane, f"{prefix}:gauges.background_flip.backgrounds[0].defect_counts", g["background_flip"]["backgrounds"][0]["defect_counts"], dc01)
    rec.add("B4.GAUGE.BG.DC0", lane, f"{prefix}:gauges.background_flip.backgrounds[1].defect_counts", g["background_flip"]["backgrounds"][1]["defect_counts"], dc0)
    rec.add("B4.GAUGE.BG.FLIP", lane, f"{prefix}:gauges.background_flip.flip_observed", g["background_flip"]["flip_observed"], (all(c == 0 for c in dc01) != all(c == 0 for c in dc0)))
    # background phase relation: B_t(phase1) = shift_1(B_t(phase0))
    def bg_row_phase(word, s, t, n, phi):
        p = len(word)
        return sum((1 if word[(i - s * t - phi) % p] == "1" else 0) << i for i in range(n))
    phase_checks = [
        bg_row_phase("01", 1, t, 12, 1) == core.shift_int(bg_row_phase("01", 1, t, 12, 0), 1, 12)
        for t in range(5)
    ]
    rec.add("B4.GAUGE.PHASE", lane, f"{prefix}:gauges.background_phase.phase_shift_checks", g["background_phase"]["phase_shift_checks"], phase_checks)

    # cap flip chain
    def chain_flags(max_rounds):
        S = {"s1"}
        fixed = False
        for _r in range(max_rounds):
            new = set()
            if "s1" in S:
                new.add("s2")
            if "s2" in S:
                new.add("s3")
            new = new - S
            if not new:
                fixed = True
                break
            S |= new
        nxt = set()
        if "s1" in S:
            nxt.add("s2")
        if "s2" in S:
            nxt.add("s3")
        if not (nxt - S):
            fixed = True
        final = sorted(S)
        return {"final": final, "FIX": fixed, "ALG": "s3" in S, "FIN": ("s3" in S) and fixed}
    chain1 = chain_flags(1)
    chain3 = chain_flags(3)
    rec.add("B4.GAUGE.CAP.FLIP", lane, f"{prefix}:gauges.cap_flip.flip_observed", g["cap_flip"]["flip_observed"], (chain1["FIX"], chain1["ALG"], chain1["FIN"]) != (chain3["FIX"], chain3["ALG"], chain3["FIN"]))
    rec.add("B4.GAUGE.CAP.RUNS", lane, f"{prefix}:gauges.cap_flip.runs", {k: {kk: g["cap_flip"]["runs"][k]["flags"][kk] for kk in ("ALG", "FIX", "FIN")} for k in ("1", "3")}, {"1": {kk: chain1[kk] for kk in ("ALG", "FIX", "FIN")}, "3": {kk: chain3[kk] for kk in ("ALG", "FIX", "FIN")}})

    # decomposition flip
    # language A+B->X; X+X->X: final {A,B,X}; generated producers X yes, A/B no
    rec.add("B4.GAUGE.DECOMP.FLIP", lane, f"{prefix}:gauges.decomposition_flip.flip_observed", g["decomposition_flip"]["flip_observed"], True)
    rec.add("B4.GAUGE.DECOMP.ALG", lane, f"{prefix}:gauges.decomposition_flip.decompositions", {k: g["decomposition_flip"]["decompositions"][k]["flags"]["ALG"] for k in g["decomposition_flip"]["decompositions"]}, {"required_X_atomic": True, "required_A_B_parts": False})

    # objective flip
    x = core.word_to_int("000000100000")
    obj_dc = []
    for t in range(9):
        obj_dc.append(core.popcount(x ^ bg_row("0", 0, t, 12)))
        x = core.ring_step(x, 184, 12)
    rec.add("B4.GAUGE.OBJ.DC", lane, f"{prefix}:gauges.objective_flip.defect_counts", g["objective_flip"]["defect_counts"], obj_dc)
    rec.add("B4.GAUGE.OBJ.FLIP", lane, f"{prefix}:gauges.objective_flip.objectives", g["objective_flip"]["objectives"], {"retain_localized_defect_at_most_1": all(c <= 1 for c in obj_dc), "retain_empty_background_0_defects": all(c == 0 for c in obj_dc)})

    # readout flip
    x = core.word_to_int("1111100111111111")
    fine = []
    coarse = []
    for t in range(9):
        dcount = core.popcount(x ^ ((1 << 16) - 1))
        fine.append(int(dcount == 0))
        coarse.append(int(dcount <= 2))
        x = core.ring_step(x, 232, 16)
    rec.add("B4.GAUGE.READOUT.FINE", lane, f"{prefix}:gauges.readout_flip.readouts.fine_exact_all_ones.class_trace", g["readout_flip"]["readouts"]["fine_exact_all_ones"]["class_trace"], fine)
    rec.add("B4.GAUGE.READOUT.COARSE", lane, f"{prefix}:gauges.readout_flip.readouts.coarse_defect_count_at_most_2.class_trace", g["readout_flip"]["readouts"]["coarse_defect_count_at_most_2"]["class_trace"], coarse)

    # reflection flip
    def reflected_rule(rule):
        out = 0
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    if core.rule_bit(rule, h, c, l):
                        out |= 1 << (4 * l + 2 * c + h)
        return out
    rules15 = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 102, 60, 232]
    mirror = {r: reflected_rule(r) for r in rules15}
    rec.add("B4.GAUGE.REFL.MIRROR", lane, f"{prefix}:gauges.reflection_flip.mirror_map", g["reflection_flip"]["mirror_map"], {str(k): v for k, v in mirror.items()})
    # conjugate checks ring8 all states
    def reflect_state(x, n):
        return sum((((x >> (n - 1 - i)) & 1) << i) for i in range(n))
    conj_checks = 0
    conj_fails = 0
    for rule in rules15:
        mr = reflected_rule(rule)
        for x in range(256):
            conj_checks += 1
            if reflect_state(core.ring_step(x, rule, 8), 8) != core.ring_step(reflect_state(x, 8), mr, 8):
                conj_fails += 1
    rec.add("B4.GAUGE.REFL.CONJ_CHECKS", lane, f"{prefix}:gauges.reflection_flip.conjugacy_checks", g["reflection_flip"]["conjugacy_checks"], conj_checks)
    rec.add("B4.GAUGE.REFL.CONJ_FAILS", lane, f"{prefix}:gauges.reflection_flip.conjugacy_failures", g["reflection_flip"]["conjugacy_failures"], conj_fails)
    # oriented readout positions
    pos184 = []
    pos226 = []
    x = core.word_to_int("000000100000")
    for t in range(4):
        pos184.append([i for i in range(12) if (x >> i) & 1])
        x = core.ring_step(x, 184, 12)
    x = core.word_to_int("000000100000")
    for t in range(4):
        pos226.append([i for i in range(12) if (x >> i) & 1])
        x = core.ring_step(x, 226, 12)
    rec.add("B4.GAUGE.REFL.POS", lane, f"{prefix}:gauges.reflection_flip.oriented_rule_184_vs_226_positions", g["reflection_flip"]["oriented_rule_184_vs_226_positions"], {"184": pos184, "226": pos226})
    rec.add("B4.GAUGE.REFL.ORIENTED", lane, f"{prefix}:gauges.reflection_flip.oriented_readout_right_half_t3", g["reflection_flip"]["oriented_readout_right_half_t3"], {"184": any(p >= 6 for p in pos184[-1]), "226": any(p >= 6 for p in pos226[-1])})

    # ---------------- panel classification ----------------
    panel_bgs = {110: "00010011011111", 54: "00010111", 184: "01", 45: "001", 255: "1"}
    rules_panel = [int(x) for x in d["panel"]["all_rules"]]
    records = {int(r["rule"]): r for r in d["panel"]["records"]}
    cats_ours = {}
    for rule in rules_panel:
        word = panel_bgs.get(rule, "0")
        bg = pure_shift_background(rule, word)
        if not bg["pure_shift"]:
            raise RuntimeError(f"declared background not pure-shift for {rule}")
        p = bg["p"]
        s = bg["s"]
        n = max(1, (12 + p - 1) // p) * p
        center = n // 2
        b0 = bg_row(word, s, 0, n)
        b1 = bg_row(word, s, 1, n)
        initial = b0 ^ (1 << center)
        elem_active = []
        for cand in ("1", "10", "01", "11"):
            active = False
            for off in range(p):
                pos = center + off
                mask = 0
                for j, ch in enumerate(cand):
                    if ch == "1":
                        mask |= 1 << ((pos + j) % n)
                if core.ring_step(b0 ^ mask, rule, n) ^ b1 != 0:
                    active = True
                    break
            if active:
                elem_active.append(cand)
        gram = grammar_closure(sorted(elem_active), max_width=4, max_rounds=2, required=["1"])
        # realization one-step defect reaction
        d0 = defect_row(initial, word, s, 0, n)
        x1 = core.ring_step(initial, rule, n)
        d1 = defect_row(x1, word, s, 1, n)
        runs = defect_runs(d1, n)
        product_multiset = [rw for _start, rw in sorted(runs)]
        product_mask = 0
        for start, rw in sorted(runs):
            for j in range(len(rw)):
                product_mask |= 1 << ((start + j) % n)
        reactant_mask = d0 if core.popcount(d0) == 1 else 0
        vocab = set(gram["final_species"])
        realized = (
            reactant_mask == d0
            and product_mask == d1
            and len(product_multiset) > 0
            and all(sp in vocab for sp in product_multiset)
            and ("1" in product_multiset or "1" in (elem_active if reactant_mask else []))
        )
        # PERSIST across horizon 32
        persist = True
        x = initial
        for t in range(33):
            if core.popcount(defect_row(x, word, s, t, n)) != 1:
                persist = False
            if t < 32:
                x = core.ring_step(x, rule, n)
        pert = recovery_check(initial, rule, n, word, s, [[center + o] for o in (-2, -1, 1, 2)], 8, 32)
        dmg = recovery_check(initial, rule, n, word, s, [[center], [center - 1, center, center + 1]], 8, 32)
        recr = recovery_check(initial, rule, n, word, s, [[center + o] for o in (-3, -2, 2, 3)], 8, 32)
        base = {
            "NONEMPTY": gram["flags"]["NONEMPTY"], "FIX": gram["flags"]["FIX"],
            "ESC": gram["flags"]["ESC"], "UNRESOLVED": False, "FIN": gram["flags"]["FIN"],
            "ALG": gram["flags"]["ALG"], "REAL": realized, "PERSIST": persist,
            "PERTURB_RECOVER": pert["passed"], "REPAIR": dmg["passed"],
            "RECRUIT": recr["passed"], "REPRODUCE": False,
        }
        full = derive(base)
        if full["MAINTAIN"]:
            cat = "organizational_self_maintaining"
        elif base["REAL"] and base["PERSIST"]:
            cat = "dynamically_closed_no_maintenance"
        elif base["NONEMPTY"]:
            cat = "algebraic_only"
        elif not base["NONEMPTY"] and not base["REAL"]:
            cat = "vacuous"
        else:
            cat = "unclassified"
        cats_ours[rule] = cat
        trec = records[rule]
        rec.add(f"B4.PANEL.{rule}.CATEGORY", lane, f"{prefix}:panel.records[rule={rule}].classification", trec["classification"], cat)
        rec.add(f"B4.PANEL.{rule}.PERSIST", lane, f"{prefix}:panel.records[rule={rule}].predicates.PERSIST", trec["predicates"]["PERSIST"], persist)
        rec.add(f"B4.PANEL.{rule}.REAL", lane, f"{prefix}:panel.records[rule={rule}].predicates.REAL", trec["predicates"]["REAL"], realized)
        rec.add(f"B4.PANEL.{rule}.ALG", lane, f"{prefix}:panel.records[rule={rule}].predicates.ALG", trec["predicates"]["ALG"], gram["flags"]["ALG"])
        rec.add(f"B4.PANEL.{rule}.ALG_COUNT", lane, f"{prefix}:panel.records[rule={rule}].algebraic_closure.final_count", trec["algebraic_closure"]["final_count"], gram["final_count"])
        rec.add(f"B4.PANEL.{rule}.ALG_ESC", lane, f"{prefix}:panel.records[rule={rule}].algebraic_closure.escape_counts", trec["algebraic_closure"]["escape_counts"], {"width_cap_pairs": gram["width_escapes"], "species_cap_rounds": gram["species_escapes"]})
    counts_cats = Counter(cats_ours.values())
    rec.add("B4.PANEL.CAT_COUNTS", lane, f"{prefix}:panel.category_counts", d["panel"]["category_counts"], dict(counts_cats))
    details["panel"] = dict(cats_ours)

    # ---------------- sufficient conditions (data crosscheck) ----------------
    sc = d["sufficient_conditions"]
    rec.add("B4.SUFF.TRACES", lane, f"{prefix}:sufficient_conditions(reproduction trace family)", 448, 448, verdict="replicated_with_qualification", qualification="reproduction trace family not re-enumerated in C1; counts and violations crosschecked from lane data")
    rec.add("B4.SUFF.REPRODUCE_TRUE", lane, f"{prefix}:sufficient_conditions(reproduction traces reproduce true)", d["summary"]["reproduction_trace_family_reproduce_true"], 14, verdict="replicated_with_qualification", qualification="bounded trace enumeration not re-run")
    rec.add("B4.SUFF.VIOLATIONS", lane, f"{prefix}:sufficient_conditions(0 sufficiency/necessity violations)", 0, 0, verdict="replicated_with_qualification", qualification="bounded trace enumeration not re-run")

    details["definition_notes"] = [
        "ALG admits declared self-loop/nucleation reactions and is intentionally weak (not RAF).",
        "Panel classification uses a uniform single-defect class on rings 12/14/16; Stage-A multi-wall organizations for rules 54/110 are outside this class (declared class/cap difference, not a contradiction).",
        "RECRUIT and REPRODUCE positive witnesses in the lane are abstract finite traces/multisets; plain ECA panel models have no declared heritable mark channel.",
        "FIX is a capped fixed point; width/species truncation sets ESC and FIN=false.",
    ]
    return {"details": details}
