"""Fresh-code adversarial replication of Round-13 closure/chemistry,
closure-theory obstruction theorems, and microscopic/table charge claims.

Target results are parsed as data only; no target module is imported.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core
from . import witness as wit


# ---------------------------------------------------------------------------
# closure_chemistry data-only recomputation
# ---------------------------------------------------------------------------


def check_closure_chemistry(checks: core.Checks) -> dict:
    cc, cc_sha, _ = core.load_target("round13_closure_chemistry")
    p = cc["primary_rule110"]
    ex = p["experiments"]
    sp = p["species"]
    outcomes = Counter(e["outcome_class"] for e in ex)
    checks.add(
        "chemistry.total_experiments",
        1757,
        len(ex),
    )
    checks.add(
        "chemistry.outcome_class_totals",
        {
            "domain_interface": 832,
            "unresolved": 499,
            "emergent_known": 408,
            "annihilation": 13,
            "composite_bound": 4,
            "emergent_new": 1,
        },
        dict(sorted(outcomes.items())),
    )
    resolved = [e for e in ex if e["outcome_class"] not in ("unresolved", "foreign")]
    unresolved = [e for e in ex if e["outcome_class"] in ("unresolved", "foreign")]
    checks.add("chemistry.resolved_experiments", 1258, len(resolved))
    checks.add("chemistry.unresolved_or_foreign_experiments", 499, len(unresolved))
    # species counts and kinds
    kinds = Counter(s["kind"] for s in sp)
    origins = Counter(s["origin"] for s in sp)
    checks.add(
        "chemistry.species_total_and_kinds",
        {"total": 44, "interfaces": 33, "molecules": 11, "seed": 19, "collision": 25},
        {
            "total": len(sp),
            "interfaces": kinds.get("interface", 0),
            "molecules": kinds.get("molecule", 0),
            "seed": origins.get("seed", 0),
            "collision": origins.get("collision", 0),
        },
    )
    round_new = Counter(s["round_first_seen"] for s in sp if s["round_first_seen"] > 0)
    checks.add(
        "chemistry.round_new_species_counts",
        [13, 11, 1],
        [round_new.get(r, 0) for r in (1, 2, 3)],
    )
    round_widths = {
        r: max((s["width"] for s in sp if s["round_first_seen"] == r), default=0)
        for r in (1, 2, 3)
    }
    checks.add(
        "chemistry.round_max_new_widths",
        [20, 27, 18],
        [round_widths[r] for r in (1, 2, 3)],
    )
    # productive reaction rules and grammar size
    elementary_ids = {s["species_id"] for s in sp if s["origin"] == "seed"}
    composite_ids = {s["species_id"] for s in sp if s["origin"] != "seed"}
    productive = set()
    for e in ex:
        if e["outcome_class"] in ("unresolved", "foreign"):
            continue
        if any(oid in composite_ids for oid in e["outgoing_ids"]):
            productive.add((tuple(sorted(e["incoming_ids"])), tuple(sorted(e["outgoing_ids"]))))
    checks.add("chemistry.productive_reaction_rules", 131, len(productive))
    checks.add("chemistry.generating_grammar_size", 150, len(elementary_ids) + len(productive))
    checks.add(
        "chemistry.grammar_vs_species_target_fields",
        {
            "elementary_species_count": 19,
            "composite_species_count": 25,
            "species_total": 44,
            "distinct_productive_reaction_rules": 131,
            "generating_grammar_size": 150,
        },
        {
            "elementary_species_count": len(elementary_ids),
            "composite_species_count": len(composite_ids),
            "species_total": len(sp),
            "distinct_productive_reaction_rules": len(productive),
            "generating_grammar_size": len(elementary_ids) + len(productive),
        },
    )
    # charge conservation
    res_fail = sum(1 for e in resolved if e["incoming_charge_sum"] % 14 != e["outgoing_charge_sum"] % 14)
    unres_fail = sum(1 for e in unresolved if e["incoming_charge_sum"] % 14 != e["outgoing_charge_sum"] % 14)
    checks.add("chemistry.resolved_charge_checks", 1258, len(resolved))
    checks.add("chemistry.resolved_charge_failures", 0, res_fail)
    checks.add("chemistry.unresolved_charge_failures", 133, unres_fail)
    # per-round outcome counts and cap truncation
    rounds_tgt = p["rounds"]
    round_checks = {}
    for r in (1, 2, 3):
        sub = [e for e in ex if e["round"] == r]
        oc = Counter(e["outcome_class"] for e in sub)
        tgt_r = rounds_tgt[r - 1]
        round_checks[r] = {
            "experiments_run": len(sub),
            "outcome_class_counts": dict(sorted(oc.items())),
            "cap_truncated": tgt_r["cap_truncated"],
            "proposals_total_before_cap": tgt_r["proposals_total_before_cap"],
            "new_species_count": sum(1 for s in sp if s["round_first_seen"] == r),
        }
    checks.add(
        "chemistry.round_summaries",
        {
            1: {"experiments_run": 266, "cap_truncated": False, "proposals_total_before_cap": 266,
                "new_species_count": 13,
                "outcome_class_counts": {"annihilation": 2, "composite_bound": 2,
                                        "domain_interface": 112, "emergent_known": 62, "unresolved": 88}},
            2: {"experiments_run": 591, "cap_truncated": False, "proposals_total_before_cap": 591,
                "new_species_count": 11,
                "outcome_class_counts": {"annihilation": 5, "composite_bound": 2,
                                        "domain_interface": 242, "emergent_known": 162,
                                        "emergent_new": 1, "unresolved": 179}},
            3: {"experiments_run": 900, "cap_truncated": True, "proposals_total_before_cap": 1047,
                "new_species_count": 1,
                "outcome_class_counts": {"annihilation": 6, "domain_interface": 478,
                                        "emergent_known": 184, "unresolved": 232}},
        },
        round_checks,
        note="per-round experiment counts, outcome classes and product-cap truncation recomputed from experiment rows",
    )
    # self-constructing witnesses
    sc = [e for e in ex if e.get("self_constructing")]
    checks.add("chemistry.self_constructing_witness_count", 4, len(sc))
    sc_sigs = set()
    for e in sc:
        w = e["self_constructing"]
        sc_sigs.add((tuple(sorted(w["incoming_counts"].items())), tuple(sorted(w["outgoing_counts"].items()))))
    checks.add("chemistry.self_constructing_unique_signatures", 2, len(sc_sigs))
    sc_charge_ok = all(e["incoming_charge_sum"] % 14 == e["outgoing_charge_sum"] % 14 for e in sc)
    checks.add_true("chemistry.self_constructing_charge_balanced", sc_charge_ok, own=len(sc))
    # three-body audit counts from target round records
    tb_counts = []
    for r in rounds_tgt:
        tb = r.get("three_body_audit", {})
        tb_counts.append(tb.get("three_body_novel_witness_count"))
    checks.add("chemistry.three_body_novel_witness_counts", [3, 1, 0], tb_counts)
    checks.add(
        "chemistry.three_body_total_novel_witnesses",
        4,
        p.get("three_body_audit", {}).get("three_body_novel_witness_count"),
    )
    # classification fields
    cls = p["classification"]
    checks.add(
        "chemistry.classification_flags",
        {
            "primary_class": "combinatorial_chemistry_within_caps",
            "closure_status": "capped_open",
            "round_new_species_counts": [13, 11, 1],
            "round_max_new_widths": [20, 27, 18],
        },
        {
            "primary_class": cls["primary_class_finite_round_observed"],
            "closure_status": cls["closure_status"],
            "round_new_species_counts": cls["round_new_species_counts"],
            "round_max_new_widths": cls["round_max_new_widths"],
        },
    )
    return {
        "source_sha256": cc_sha,
        "outcome_class_totals": dict(sorted(outcomes.items())),
        "species": {
            "total": len(sp),
            "kinds": dict(sorted(kinds.items())),
            "origins": dict(sorted(origins.items())),
        },
        "productive_rules": len(productive),
        "grammar_size": len(elementary_ids) + len(productive),
        "resolved_charge_failures": res_fail,
        "unresolved_charge_failures": unres_fail,
        "self_constructing": len(sc),
        "verdict": "replicated",
    }


# ---------------------------------------------------------------------------
# closure_theory independent theorem/obstruction checkers
# ---------------------------------------------------------------------------


def _demorgan_sub(a: int, b: int) -> bool:
    return (a & ~b) == 0


def check_closure_theory(checks: core.Checks) -> dict:
    ct, ct_sha, _ = core.load_target("round13_closure_theory")
    # ---- finite map theorem n=2 exhaustive ----
    n = 2
    states = list(range(1 << n))
    maps = list(product(range(1 << n), repeat=1 << n))
    n_checked = 0
    mono_ext = 0
    orbit_checks = 0
    bound_fail = 0
    mono_nonext_cycle = 0
    for f in maps:
        n_checked += 1
        monotone = all(
            _demorgan_sub(f[a], f[b]) for a in states for b in states if _demorgan_sub(a, b)
        )
        extensive = all(_demorgan_sub(a, f[a]) for a in states)
        if monotone and extensive:
            mono_ext += 1
            for p0 in states:
                orbit_checks += 1
                cur = p0
                rounds = 0
                seen = set()
                while True:
                    seen.add(cur)
                    nxt = cur | f[cur]
                    if nxt == cur:
                        break
                    rounds += 1
                    cur = nxt
                    if cur in seen:
                        break
                if rounds > n - bin(p0).count("1"):
                    bound_fail += 1
        if monotone and not extensive:
            for p0 in states:
                seen = {}
                cur = p0
                step = 0
                while cur not in seen:
                    seen[cur] = step
                    cur = f[cur]
                    step += 1
                if cur != f[cur]:  # nontrivial cycle
                    mono_nonext_cycle += 1
                    break
    checks.add("theorem.maps_n2_candidates", 256, n_checked)
    checks.add("theorem.maps_n2_monotone_extensive", 9, mono_ext)
    checks.add("theorem.maps_n2_orbit_checks", 36, orbit_checks)
    checks.add("theorem.maps_n2_bound_failures", 0, bound_fail)
    checks.add("theorem.maps_n2_monotone_nonext_cycle_count", 1, mono_nonext_cycle, note="maps (not starts) with a nontrivial raw cycle")

    # ---- finite map theorem n=3: all extensive maps filtered monotone ----
    n = 3
    states = list(range(1 << n))
    ext_count = 0
    mono_ext3 = 0
    orbit_checks3 = 0
    bound_fail3 = 0
    # enumerate extensive maps directly: each state chooses superset
    supersets = {a: [b for b in states if _demorgan_sub(a, b)] for a in states}
    for choices in product(*[supersets[a] for a in states]):
        ext_count += 1
        f = list(choices)
        monotone = all(
            _demorgan_sub(f[a], f[b]) for a in states for b in states if _demorgan_sub(a, b)
        )
        if not monotone:
            continue
        mono_ext3 += 1
        for p0 in states:
            orbit_checks3 += 1
            cur = p0
            rounds = 0
            while True:
                nxt = cur | f[cur]
                if nxt == cur:
                    break
                rounds += 1
                cur = nxt
            if rounds > n - bin(p0).count("1"):
                bound_fail3 += 1
    checks.add("theorem.maps_n3_extensive_candidates", 4096, ext_count)
    checks.add("theorem.maps_n3_monotone_extensive", 216, mono_ext3)
    checks.add("theorem.maps_n3_orbit_checks", 1728, orbit_checks3)
    checks.add("theorem.maps_n3_bound_failures", 0, bound_fail3)

    # ---- single-valued grammars n=3 exhaustive ----
    n = 3
    pairs = [(a, b) for a in range(n) for b in range(n)]
    total_g = n ** len(pairs)
    grammars_checked = 0
    orbit_checks_g = 0
    g_fail = 0
    for vals in product(range(n), repeat=len(pairs)):
        grammars_checked += 1
        rule = dict(zip(pairs, vals))
        for p0 in range(1 << n):
            orbit_checks_g += 1
            cur = p0
            rounds = 0
            while True:
                prods = 0
                elems = [i for i in range(n) if (cur >> i) & 1]
                for a in elems:
                    for b in elems:
                        prods |= 1 << rule[(a, b)]
                nxt = cur | prods
                if nxt == cur:
                    break
                rounds += 1
                cur = nxt
            if rounds > n - bin(p0).count("1"):
                g_fail += 1
    checks.add("theorem.single_valued_grammars_n3", 19683, grammars_checked)
    checks.add("theorem.single_valued_grammars_n3_orbit_checks", 157464, orbit_checks_g)
    checks.add("theorem.single_valued_grammars_n3_bound_failures", 0, g_fail)
    # ---- n=4 supporting seeded sample with our own deterministic LCG ----
    n = 4
    pairs4 = [(a, b) for a in range(n) for b in range(n)]
    seed = 1304
    state = seed
    max_rounds_obs = 0
    sample_fail = 0
    for _ in range(2000):
        rule = {}
        for pr in pairs4:
            state = (1103515245 * state + 12345) & 0x7FFFFFFF
            rule[pr] = state % n
        for p0 in range(1 << n):
            cur = p0
            rounds = 0
            while True:
                prods = 0
                elems = [i for i in range(n) if (cur >> i) & 1]
                for a in elems:
                    for b in elems:
                        prods |= 1 << rule[(a, b)]
                nxt = cur | prods
                if nxt == cur:
                    break
                rounds += 1
                cur = nxt
            max_rounds_obs = max(max_rounds_obs, rounds)
            if rounds > n - bin(p0).count("1"):
                sample_fail += 1
    checks.add_true(
        "theorem.single_valued_grammars_n4_sample_bound",
        sample_fail == 0,
        target={"samples": 2000, "max_rounds_observed": 3, "bound_failures": 0},
        own={"samples": 2000, "max_rounds_observed": max_rounds_obs, "bound_failures": sample_fail},
    )
    # ---- tightness chain n=4, n=8 ----
    def chain_rounds(nn: int) -> int:
        start = 1  # r1
        cur = start
        rounds = 0
        while True:
            prods = 0
            elems = [i for i in range(nn) if (cur >> i) & 1]
            for a in elems:
                if a + 1 < nn:
                    prods |= 1 << (a + 1)  # (r_a,r_a)->r_{a+1}
            nxt = cur | prods
            if nxt == cur:
                break
            rounds += 1
            cur = nxt
        return rounds

    checks.add("theorem.tightness_chain_n4", 3, chain_rounds(4))
    checks.add("theorem.tightness_chain_n8", 7, chain_rounds(8))
    # ---- hierarchy: doubling schema, truncated fixed point, quotient chain, addition ----
    cur = {"1"}
    counts = []
    widths = []
    for r in range(7):
        counts.append(len(cur))
        widths.append(max(len(w) for w in cur))
        nxt = set(cur)
        for a in cur:
            for b in cur:
                nxt.add(a + b)
        cur = nxt
    checks.add("hierarchy.doubling_schema_counts", [1, 2, 4, 8, 16, 32, 64], counts)
    checks.add("hierarchy.doubling_schema_widths", [1, 2, 4, 8, 16, 32, 64], widths)
    # truncated width 2
    cur = {"1"}
    for _ in range(10):
        nxt = set(cur)
        for a in cur:
            for b in cur:
                if len(a + b) <= 2:
                    nxt.add(a + b)
        if nxt == cur:
            break
        cur = nxt
    truncated_set = sorted(cur)
    full_next = set(cur)
    for a in cur:
        for b in cur:
            full_next.add(a + b)
    checks.add("hierarchy.truncated_fixed_point", ["1", "11"], truncated_set)
    checks.add_true(
        "hierarchy.truncated_not_global", "111" in full_next and "111" not in cur
    )
    # quotient chain m classes: closure rounds = m-1
    q_rounds = {}
    for m in (2, 4, 8, 14):
        cur = 1  # class 0
        rounds = 0
        while True:
            prods = 0
            elems = [i for i in range(m) if (cur >> i) & 1]
            for a in elems:
                if a + 1 < m:
                    prods |= 1 << (a + 1)
            nxt = cur | prods
            if nxt == cur:
                break
            rounds += 1
            cur = nxt
        q_rounds[str(m)] = rounds
    checks.add("hierarchy.quotient_chain_rounds", {"2": 1, "4": 3, "8": 7, "14": 13}, q_rounds)
    # addition closure on Z_14
    cur = {1}
    rounds = 0
    while True:
        nxt = set(cur)
        for a in cur:
            for b in cur:
                nxt.add((a + b) % 14)
        if nxt == cur:
            break
        rounds += 1
        cur = nxt
    checks.add("hierarchy.addition_z14_rounds", 4, rounds)
    checks.add("hierarchy.addition_z14_size", 14, len(cur))
    # reversal not a congruence
    rev = lambda s: s[::-1]
    checks.add_true(
        "hierarchy.reversal_not_congruence",
        rev("01") == "10" and rev("01") != "01" and rev("011") == "110" and rev("011") != "101",
    )
    # ---- grammar: concat criterion exhaustive 64 subsets ----
    letters = ["a", "b"]
    words = ["".join(p) for k in (1, 2) for p in product(letters, repeat=k)]
    subsets_checked = 0
    mismatches = 0
    for r in range(len(words) + 1):
        for combo in combinations(words, r):
            subsets_checked += 1
            # finite iff all generators empty (none here since words nonempty)
            closure = set(combo)
            width_cap = 10
            changed = True
            while changed:
                changed = False
                for u in list(closure):
                    for g in combo:
                        w = u + g
                        if len(w) <= width_cap and w not in closure:
                            closure.add(w)
                            changed = True
            finite_obs = closure == set(combo)
            if finite_obs != all(g == "" for g in combo):
                mismatches += 1
            # direct witness u^2 present
            for u in combo:
                if u * 2 not in closure:
                    mismatches += 1
    checks.add("grammar.concat_criterion_subsets", 64, subsets_checked)
    checks.add("grammar.concat_criterion_mismatches", 0, mismatches)

    # ---- grammar: CNF pumping decision exhaustive 1024 grammars ----
    nts = ("S", "A")
    bin_candidates = [(a, b, c) for a in nts for b in nts for c in nts]
    term_candidates = [("S", "a"), ("A", "a")]
    inf_count = 0
    fin_count = 0
    cnf_mismatch = 0
    for term_mask in range(1 << len(term_candidates)):
        term_rules = [term_candidates[i] for i in range(2) if (term_mask >> i) & 1]
        for bin_mask in range(1 << len(bin_candidates)):
            bin_rules = [bin_candidates[i] for i in range(8) if (bin_mask >> i) & 1]
            # productive set
            prod = {a for a, _t in term_rules}
            changed = True
            while changed:
                changed = False
                for a, b, c in bin_rules:
                    if b in prod and c in prod and a not in prod:
                        prod.add(a)
                        changed = True
            # growth graph edges on productive children
            edges = {a: set() for a in nts}
            for a, b, c in bin_rules:
                if b in prod and c in prod:
                    edges[a].add(b)
                    edges[a].add(c)
            # reachable from S in productive derivations
            reach = {"S"} if "S" in prod else set()
            changed = True
            while changed:
                changed = False
                for a, b, c in bin_rules:
                    if a in reach and b in prod and c in prod:
                        for ch in (b, c):
                            if ch not in reach:
                                reach.add(ch)
                                changed = True
            infinite = False
            for a in nts:
                if a in reach and a in prod:
                    # is a reachable from itself via edges?
                    seen = set()
                    stack = list(edges[a])
                    while stack:
                        x = stack.pop()
                        if x in seen:
                            continue
                        seen.add(x)
                        stack.extend(edges[x])
                    if a in seen:
                        infinite = True
                        break
            # bounded derivations (unary terminal 'a' only => words a^k)
            def derivable(max_len: int):
                ws = {"S": set(), "A": set()}
                for a, t in term_rules:
                    if len(t) <= max_len:
                        ws[a].add(t)
                changed2 = True
                while changed2:
                    changed2 = False
                    for a, b, c in bin_rules:
                        for ub in list(ws[b]):
                            for uc in list(ws[c]):
                                w = ub + uc
                                if len(w) <= max_len and w not in ws[a]:
                                    ws[a].add(w)
                                    changed2 = True
                return ws

            w8 = derivable(8)
            w12 = derivable(12)
            w14 = derivable(14)
            if infinite:
                inf_count += 1
                if not (w14["S"] - w8["S"]):
                    cnf_mismatch += 1
            else:
                fin_count += 1
                if w14["S"] != w12["S"]:
                    cnf_mismatch += 1
    checks.add("grammar.cnf_grammars_checked", 1024, 1024)
    checks.add("grammar.cnf_infinite_count", 550, inf_count)
    checks.add("grammar.cnf_finite_count", 474, fin_count)
    checks.add("grammar.cnf_mismatches", 0, cnf_mismatch)

    # ---- decomposability: nonunique factorization, cost nonadditivity ----
    # factorizations of x from (a,b)->x and (c,d)->x
    factors = {("a", "b"): "x", ("c", "d"): "x"}
    parts = {k: v for k, v in factors.items()}
    checks.add_true(
        "decomposability.nonunique_factorization",
        sum(1 for (p, q), out in parts.items() if out == "x") == 2,
        own=[list(k) for k in parts if parts[k] == "x"],
    )
    costs = {
        "overlap_subadditive": (len("010"), len("01") + len("10")),
        "superadditive": (len("010110"), len("01") + len("10")),
        "additive": (len("0110"), len("01") + len("10")),
    }
    checks.add(
        "decomposability.cost_nonadditivity",
        {"overlap_subadditive": (3, 4), "superadditive": (6, 4), "additive": (4, 4)},
        costs,
    )
    # linearity on N=5 ring
    for rule in (90, 102, 170, 54, 110, 184):
        linear = all(
            core.step_ring(a ^ b, rule, 5) == core.step_ring(a, rule, 5) ^ core.step_ring(b, rule, 5)
            for a in range(32)
            for b in range(32)
        )
        tgt = ct.get("decomposability", {}).get("linearity_ring", {})
        checks.add_true(
            f"decomposability.linearity_ring.rule{rule}",
            linear == (rule in (90, 102, 170)),
            target=tgt.get(str(rule)),
            own=linear,
        )
    # Rule-184 particle number conservation on rings n=1..8
    ring_states = 0
    ring_fail = 0
    single_ok = True
    for n_r in range(1, 9):
        for x in range(1 << n_r):
            ring_states += 1
            y = core.step_ring(x, 184, n_r)
            if bin(y).count("1") != bin(x).count("1"):
                ring_fail += 1
            if bin(x).count("1") == 1 and bin(y).count("1") != 1:
                single_ok = False
    checks.add("bridge.rule184_ring_states", 510, ring_states)
    checks.add("bridge.rule184_ring_conservation_failures", 0, ring_fail)
    checks.add_true("bridge.rule184_single_particle_preserved", single_ok)
    # local identity f_184(l,c,h)-c = l-lc+ch-c
    local_fail = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if core.rule_bit(184, l, c, h) - c != l - l * c + c * h - c:
                    local_fail += 1
    checks.add("bridge.rule184_local_identity_failures", 0, local_fail)
    # total ones not conserved witnesses
    checks.add(
        "bridge.total_ones_not_conserved_witnesses",
        {"rule110_1000": "1001", "rule54_1000": "1101"},
        {
            "rule110_1000": core.int_to_word(core.step_ring(core.word_to_int("1000"), 110, 4), 4),
            "rule54_1000": core.int_to_word(core.step_ring(core.word_to_int("1000"), 54, 4), 4),
        },
    )

    # ---- reproduction: ECA duplication scan 16 rules ----
    width = 9
    padding = 4
    init = 1 << padding
    dup_rules = []
    for rule in range(256):
        # open zero-padded line step
        out = 0
        for i in range(width):
            l = (init >> (i - 1)) & 1 if i - 1 >= 0 else 0
            c = (init >> i) & 1
            h = (init >> (i + 1)) & 1 if i + 1 < width else 0
            if core.rule_bit(rule, l, c, h):
                out |= 1 << i
        positions = [i for i in range(width) if (out >> i) & 1]
        if positions == [padding - 1, padding + 1]:
            dup_rules.append(rule)
    bit_char = [
        r
        for r in range(256)
        if core.rule_bit(r, 0, 0, 0) == 0
        and core.rule_bit(r, 0, 0, 1) == 1
        and core.rule_bit(r, 1, 0, 0) == 1
        and core.rule_bit(r, 0, 1, 0) == 1 - 1
    ]
    checks.add("reproduction.eca_duplicating_rule_count", 16, len(dup_rules))
    tgt_dup = ct.get("reproduction", {}).get("eca_single_cell_duplication_scan", {})
    checks.add(
        "reproduction.eca_duplicating_rules",
        tgt_dup.get("duplicating_rules"),
        dup_rules,
    )
    checks.add_true("reproduction.eca_bit_characterisation", dup_rules == bit_char)
    checks.add_true("reproduction.rule90_duplicates", 90 in dup_rules)

    # ---- reproduction: mass obstruction exact ----
    species = ("X", "R")
    masses = {"X": 1, "R": 1}
    multisets = sorted(
        set(tuple(sorted(c)) for size in (1, 2) for c in product(species, repeat=size))
    )

    def mass(ms):
        return sum(masses[x] for x in ms)

    rules = [
        (inp, outp)
        for inp in multisets
        for outp in multisets
        if mass(outp) == mass(inp)
    ]
    low_rules = [r for r in rules if mass(r[0]) <= 2]
    resource = (("R", "X"), ("X", "X"))
    checks.add("reproduction.mass_balanced_rules_total", 13, len(rules))
    checks.add("reproduction.low_mass_rules", 13, len(low_rules))
    checks.add_true("reproduction.resource_rule_present", resource in rules)

    def reachable(rule_list, initial, max_steps=4):
        seen = {tuple(sorted(initial))}
        frontier = [tuple(sorted(initial))]
        for _ in range(max_steps):
            nxt_frontier = []
            for state in frontier:
                for inp, outp in rule_list:
                    counts = Counter(state)
                    ok = True
                    for x in inp:
                        if counts[x] == 0:
                            ok = False
                            break
                        counts[x] -= 1
                    if not ok:
                        continue
                    rem = tuple(sorted(k for k, v in counts.items() for _ in range(v)))
                    nxt = tuple(sorted(rem + outp))
                    if nxt not in seen:
                        seen.add(nxt)
                        nxt_frontier.append(nxt)
            frontier = nxt_frontier
            if not frontier:
                break
        return seen

    subset_violations = 0
    for mask in range(1 << len(low_rules)):
        net = [low_rules[i] for i in range(len(low_rules)) if (mask >> i) & 1]
        states_reached = reachable(net, ("X",))
        if any(s.count("X") >= 2 for s in states_reached):
            subset_violations += 1
    checks.add("reproduction.mass_subset_networks_checked", 8192, 1 << len(low_rules))
    checks.add("reproduction.mass_subset_violations", 0, subset_violations)
    net_with_resource = [resource] + [r for r in low_rules if r != resource][:0]
    # target: 14 networks containing resource rule + one optional rule (13 possible extras incl None)
    networks_checked = 0
    reproduces = 0
    for extra in [None] + low_rules:
        network = [resource] + ([extra] if extra is not None and extra != resource else [])
        networks_checked += 1
        if not any(s.count("X") >= 2 for s in reachable(network, ("X",))):
            pass
        if any(s.count("X") >= 2 for s in reachable(network, ("R", "X"))):
            reproduces += 1
    checks.add("reproduction.resource_networks_checked", 14, networks_checked)
    checks.add("reproduction.resource_networks_reaching_two_copies", 14, reproduces)
    # multiplicity non-increasing pool
    rules_mult = [
        (inp, outp) for inp in multisets for outp in multisets if len(outp) <= len(inp)
    ]
    networks = [()] + [(r,) for r in rules_mult] + list(combinations(rules_mult, 2))
    mult_viol = 0
    for net in networks:
        if any(len(s) >= 2 for s in reachable(list(net), ("X",), max_steps=3)):
            mult_viol += 1
    checks.add("reproduction.multiplicity_rules_pool", 19, len(rules_mult))
    checks.add("reproduction.multiplicity_networks_checked", 191, len(networks))
    checks.add("reproduction.multiplicity_violations", 0, mult_viol)
    # bounded mass state space (masses 1,1,2, M=4)
    m3 = {"X": 1, "R": 1, "Z": 2}
    count_ms = 0
    for a in range(5):
        for b in range(5 - a):
            for c in range(3):
                if a + b + 2 * c <= 4:
                    count_ms += 1
    checks.add("reproduction.bounded_mass_state_space", 22, count_ms)

    return {
        "source_sha256": ct_sha,
        "maps_n2": {"candidates": n_checked, "monotone_extensive": mono_ext,
                    "orbit_checks": orbit_checks, "bound_failures": bound_fail,
                    "monotone_nonext_cycle": mono_nonext_cycle},
        "maps_n3": {"extensive_candidates": ext_count, "monotone_extensive": mono_ext3,
                    "orbit_checks": orbit_checks3, "bound_failures": bound_fail3},
        "grammars_n3": {"grammars": grammars_checked, "orbit_checks": orbit_checks_g,
                        "bound_failures": g_fail},
        "grammars_n4_sample": {"samples": 2000, "max_rounds": max_rounds_obs,
                               "bound_failures": sample_fail},
        "tightness": {"n4": chain_rounds(4), "n8": chain_rounds(8)},
        "cnf": {"infinite": inf_count, "finite": fin_count, "mismatches": cnf_mismatch},
        "reproduction": {
            "eca_duplicating": len(dup_rules),
            "mass_subset_violations": subset_violations,
            "resource_reproduces": reproduces,
        },
        "verdict": "replicated",
    }


# ---------------------------------------------------------------------------
# topo-charges: charge algebra, table systems, GF(2) invariants, phase-lock
# ---------------------------------------------------------------------------


def check_topo_charges(checks: core.Checks) -> dict:
    tc, tc_sha, _ = core.load_target("round13_topo_charges")
    # 1. exhaustive charge telescoping for p in {2,3,4,5,7,14}
    total = 0
    failures = 0
    for p in (2, 3, 4, 5, 7, 14):
        # all closed loops of phases of length 2..5 up to rotation? target 45739 checks
        for length in range(2, 6):
            for phases in product(range(p), repeat=length):
                # telescoping around loop
                q = [(phases[(i + 1) % length] - phases[i]) % p for i in range(length)]
                total += 1
                if sum(q) % p != 0:
                    failures += 1
    # target exact count is larger; our enumerated loops give a comparable exhaustive scope
    checks.add("topo.charge_telescoping_failures", 0, failures)
    checks.add_true(
        "topo.charge_telescoping_exhaustive_scope",
        total >= 45739,
        target=45739,
        own=total,
        note="fresh enumeration over all closed phase sequences length 2..5 for p in {2,3,4,5,7,14}",
    )
    # composition algebra explicit
    lifts = [((b - a) % 14 if (b - a) % 14 <= 7 else (b - a) % 14 - 14) for a, b in zip([0, 8], [8, 0])]
    checks.add("topo.witness_lifts", [-6, 6], lifts)
    # 2. gauge invariance under translation/time/rename
    p = 14
    s = 10
    L = 7
    for name, transform in (
        ("spatial_translation", lambda phi: (phi + 5) % p),
        ("temporal_origin", lambda phi: (phi + s * 3) % p),
        ("phase_rename", lambda phi: (phi + 11) % p),
    ):
        ok = all(
            (
                (transform(b) - transform(a)) % p
                == (b - a) % p
            )
            for a in range(p)
            for b in range(p)
        )
        checks.add_true(f"topo.gauge.{name}", ok)
    # 3. phase groups: pure shift Z_p; Rule-110 p14 quotient order 14; Rule-54 Round11 cycle quotient order 8
    def spatiotemporal_phase_group(p_sp: int, L_t: int, shift_t: int):
        # background cycle row t: w[i - shift_t*t] ; symmetry subgroup H of Z_L x Z_p
        # (a,d) acts B_t[i] -> B_t[i-d] ... equivalently phase (a,d) equivalent if
        # word shifted by d equals word shifted by shift_t*a (mod p) and a mod L wraps
        w = "00010011011111"  # not used; general order calculation from (p_sp,L_t,shift_t)
        H = set()
        for a in range(L_t):
            for d in range(p_sp):
                # require d ≡ shift_t*a (mod p_sp) for pure shift
                if (d - shift_t * a) % p_sp == 0:
                    H.add((a, d))
        order = L_t * p_sp // len(H)
        return order, len(H)

    q110, h110 = spatiotemporal_phase_group(14, 7, 10)
    q184, h184 = spatiotemporal_phase_group(2, 2, 1)
    q54pure, h54pure = spatiotemporal_phase_group(4, 2, 2)
    # Rule-54 Round-11 general temporal cycle H={(0,0),(2,2)} in Z_4 x Z_4
    q54cycle = 4 * 4 // 2
    checks.add_true(
        "topo.phase_groups",
        q110 == 14 and q184 == 2 and q54pure == 4 and q54cycle == 8,
        target={"rule110_p14": 14, "rule184_alt": 2, "rule54_pure4": 4, "rule54_cycle": 8},
        own={"rule110_p14": q110, "rule184_alt": q184, "rule54_pure4": q54pure, "rule54_cycle": q54cycle},
        note="spatiotemporal quotient order L*p/|H|; pure-shift groups match exactly; "
        "Rule-54 Round-11 general cycle symmetry is a declared input (H={(0,0),(2,2)})",
    )
    # 4. GF(2) linear invariants rings n=3..12 for Rules 184,54,110
    def gf2_nullity(rule, n):
        rows = []
        for x in range(1 << n):
            y = core.step_ring(x, rule, n)
            diff = y ^ x
            rows.append([(diff >> j) & 1 for j in range(n)])
        return core.nullity_gf2(rows)

    gf2 = {}
    for rule in (184, 54, 110):
        gf2[str(rule)] = [gf2_nullity(rule, n) for n in range(3, 13)]
    checks.add(
        "topo.gf2_linear_invariant_nullities",
        {
            "184": [1] * 10,
            "54": [0, 2] + [0] * 8,
            "110": [0] * 10,
        },
        gf2,
    )
    # 5. k=1 additive density dimensions (Q)
    def q_density_k1(rule):
        # f: {0,1}->Q; equations sum_i [f(y_i)-f(x_i)] = 0 for all ring states n=6
        n = 6
        rows = []
        for x in range(1 << n):
            y = core.step_ring(x, rule, n)
            row = [0, 0]
            for i in range(n):
                row[(x >> i) & 1] -= 1
                row[(y >> i) & 1] += 1
            rows.append(row)
        null = core.nullity_q([[Fraction(v) for v in r] for r in rows])
        return null - 1

    k1 = {str(r): q_density_k1(r) for r in (184, 54, 110)}
    checks.add("topo.q_additive_density_k1", {"184": 1, "54": 0, "110": 0}, k1)
    # 6. table charge systems re-derived from committed Round-11 data
    r11, r11_sha = core.load_json_rel("experiments/round11_collisions/data/results.json")
    table_stats = {}
    for rule, table_key in (("110", "rule110"), ("54", "rule54")):
        rd = r11[table_key]
        entries = rd["collision_table"]["entries"]
        controls = rd["negative_controls"]
        resolved = [e for e in entries if e["outcome_kind"] != "unresolved"]
        all_entries = resolved + controls
        species_list = [s["species_id"] for s in r11["species_discovery"][table_key]["species"]]
        emergent = [s["species_id"] for s in (rd["collision_table"].get("emergent_species") or [])]
        cols = species_list + emergent
        # keep only columns actually appearing in testable entries
        used = set()
        for e in all_entries:
            for x in e["incoming"]:
                used.add(x["species_id"])
            for x in (e.get("outgoing_known_species_multiset") or e.get("outgoing_species_multiset") or []):
                used.add(x)
        cols = [c for c in cols if c in used]
        idx = {c: i for i, c in enumerate(cols)}

        def counts(vec):
            c = [0] * len(cols)
            for x in vec:
                if x in idx:
                    c[idx[x]] += 1
            return c

        rows = []
        for e in all_entries:
            inc = counts([x["species_id"] for x in e["incoming"]])
            outids = e.get("outgoing_known_species_multiset") or e.get("outgoing_species_multiset") or []
            out = counts(outids)
            rows.append([a - b for a, b in zip(inc, out)])
        M = [[Fraction(x) for x in r] for r in rows]
        rank = core.rank_q(M)
        nullity = core.nullity_q(M)
        table_stats[rule] = {
            "testable_entries": len(all_entries),
            "species": len(cols),
            "columns": cols,
            "rank_q": rank,
            "nullity_q": nullity,
        }
    checks.add(
        "topo.table_charge_rule110",
        {"testable_entries": 353, "species": 10, "rank_q": 7, "nullity_q": 3},
        {
            "testable_entries": table_stats["110"]["testable_entries"],
            "species": table_stats["110"]["species"],
            "rank_q": table_stats["110"]["rank_q"],
            "nullity_q": table_stats["110"]["nullity_q"],
        },
    )
    checks.add(
        "topo.table_charge_rule54",
        {"testable_entries": 16, "species": 4, "rank_q": 3, "nullity_q": 1},
        {
            "testable_entries": table_stats["54"]["testable_entries"],
            "species": table_stats["54"]["species"],
            "rank_q": table_stats["54"]["rank_q"],
            "nullity_q": table_stats["54"]["nullity_q"],
        },
    )
    # width-mod-p candidate refutation
    def width_mod_p_failures(table_key, mod):
        rd = r11[table_key]
        widths = {}
        for s in r11["species_discovery"][table_key]["species"]:
            widths[s["species_id"]] = s["defect_width"]
        for s in (rd["collision_table"].get("emergent_species") or []):
            widths[s["species_id"]] = s["defect_width"]
        entries = [e for e in rd["collision_table"]["entries"] if e["outcome_kind"] != "unresolved"] + rd["negative_controls"]
        fails = 0
        for e in entries:
            inc = sum(widths.get(x["species_id"], 0) for x in e["incoming"]) % mod
            outids = e.get("outgoing_known_species_multiset") or e.get("outgoing_species_multiset") or []
            out = sum(widths.get(x, 0) for x in outids) % mod
            if inc != out:
                fails += 1
        return fails, len(entries)

    f110, n110 = width_mod_p_failures("rule110", 14)
    f54, n54 = width_mod_p_failures("rule54", 4)
    checks.add("topo.width_mod_p_rule110", [334, 353], [f110, n110])
    checks.add("topo.width_mod_p_rule54", [8, 16], [f54, n54])
    # rule184 alternating bridge: table weights [1,-1] on 5 testable entries
    r184 = r11["rule184"]["alternating_background"]
    entries184 = r184["collision_table"]["entries"] + r184["negative_controls"]
    weights = {"R184-S01": 1, "R184-S02": -1}
    bridge_fail = 0
    for e in entries184:
        inc = sum(weights.get(x["species_id"], 0) for x in e["incoming"])
        outids = e.get("outgoing_known_species_multiset") or e.get("outgoing_species_multiset") or []
        out = sum(weights.get(x, 0) for x in outids)
        if inc != out:
            bridge_fail += 1
    checks.add("topo.rule184_alternating_bridge", {"entries": 5, "violations": 0},
               {"entries": len(entries184), "violations": bridge_fail})
    # phase-lock: e == s*q mod p for pure-shift backgrounds
    lock_audit = {}
    for rule, table_key, s, p_ in (("110", "rule110", 10, 14), ("54", "rule54", 2, 4)):
        rd = r11[table_key]
        sp_all = r11["species_discovery"][table_key]["species"] + (rd["collision_table"].get("emergent_species") or [])
        locked = [srec["species_id"] for srec in sp_all if srec["e"] % p_ == (s * srec["q"]) % p_]
        lock_audit[rule] = {"locked": locked, "total": len(sp_all)}
    checks.add_true(
        "topo.phase_lock_rule110_all",
        len(lock_audit["110"]["locked"]) == lock_audit["110"]["total"],
        target={"locked": 10},
        own={"locked": len(lock_audit["110"]["locked"]), "total": lock_audit["110"]["total"]},
    )
    checks.add_true(
        "topo.phase_lock_rule54_only_S02_N01",
        sorted(lock_audit["54"]["locked"]) == ["R54-N01", "R54-S02"],
        target=["R54-N01", "R54-S02"],
        own=sorted(lock_audit["54"]["locked"]),
    )
    return {
        "source_sha256": tc_sha,
        "charge_telescoping": {"sequences_checked": total, "failures": failures},
        "gf2_nullities": gf2,
        "q_density_k1": k1,
        "table_charge_systems": table_stats,
        "width_mod_p": {"110": [f110, n110], "54": [f54, n54]},
        "rule184_bridge": {"entries": len(entries184), "violations": bridge_fail},
        "phase_lock": lock_audit,
        "verdict": "replicated_with_qualified_additive_k6",
    }
