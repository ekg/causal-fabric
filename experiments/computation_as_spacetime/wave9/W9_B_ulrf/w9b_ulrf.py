#!/usr/bin/env python3
"""W9-B lab: finite checks for the W9-B ULRF boundary and finite-table record.

Supports notes/computation_as_spacetime/wave9/W9-B_ulrf_positive_or_boundary.md.

Deterministic, Python 3 standard library only.  Finite combinatorial /
syntactic checks for:

  1. E2  -- an explicit 15-rule finite branch-deterministic semi-Thue ULRF
           (BDPT) whose branch language is
             B(E2) = {0^omega} U {3^omega} U {0^n 1^n 2^n 3^omega : n >= 1}.
           B(E2) is proved symbolically in the note NOT to be omega-context-free;
           the lab checks finite prefixes of the branch tree, dead ends,
           determinism/phase-termination on reachable finite words, lassos and
           type codes.
  2. VASS -- a small serialized Petri-net / vector-addition system whose
           infinite firing sequences illustrate the WQO/Dickson boundary
           (monotonicity + a repeated transition block), and whose
           complete-return language intersected with a^* b^* c^* is
           {a^n b^n c^n} (finite windows only in the lab).
  3. TM->semi-Thue compilation sample (W7-A A3 architecture): finite step
           correspondence on a tiny deterministic TM.

The lab does NOT compute Kolmogorov complexity, randomness, contexts-freeness,
noncomputability or any infinite-branch limit.  All infinite claims are hand
proofs in the note with primary sources.
"""

import hashlib
import json
import os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES_DIR = os.path.join(HERE, "tables")
RESULTS_PATH = os.path.join(HERE, "results.json")
E2_TABLE_PATH = os.path.join(TABLES_DIR, "E2_ulrf.json")
VASS_TABLE_PATH = os.path.join(TABLES_DIR, "VASS_example.json")

DEPTH = 6
MAX_DET_STEPS = 80

# ---------------------------------------------------------------------------
# 1. E2 table
# ---------------------------------------------------------------------------

E2_ALPHABET = [
    "0", "1", "2", "3", "|", "A", "B", "$",
    "Q0", "Q1", "Q2", "Q3", "Q0i", "Q1d", "Q1e",
]
E2_SEED = ["|", "Q0", "$"]
E2_RECORD_SYMBOLS = ["0", "1", "2", "3"]
E2_BRANCH_PHASES = ["Q0", "Q1", "Q2", "Q3"]

# (id, lhs, rhs, branch, label)
E2_RULES = [
    ("B0", ["|", "Q0"], ["0", "|", "Q0i"], True, "0"),
    ("B1", ["|", "Q0", "A"], ["1", "|", "Q1d"], True, "1"),
    ("B2", ["|", "Q0", "$"], ["3", "|", "Q3", "$"], True, "3"),
    ("B3", ["|", "Q1", "A"], ["1", "|", "Q1d"], True, "1"),
    ("B4", ["|", "Q1", "B"], ["2", "|", "Q2"], True, "2"),
    ("B5", ["|", "Q2", "B"], ["2", "|", "Q2"], True, "2"),
    ("B6", ["|", "Q2", "$"], ["3", "|", "Q3", "$"], True, "3"),
    ("B7", ["|", "Q3"], ["3", "|", "Q3"], True, "3"),
    ("D1", ["Q0i"], ["Q0", "A"], False, None),
    ("D2", ["Q1d", "A"], ["A", "Q1d"], False, None),
    ("D3", ["Q1d", "B"], ["B", "Q1d"], False, None),
    ("D4", ["Q1d", "$"], ["B", "Q1e", "$"], False, None),
    ("D5", ["A", "Q1e"], ["Q1e", "A"], False, None),
    ("D6", ["B", "Q1e"], ["Q1e", "B"], False, None),
    ("D7", ["|", "Q1e"], ["|", "Q1"], False, None),
]


def matches(word, lhs):
    n = len(lhs)
    return [j for j in range(len(word) - n + 1) if word[j:j + n] == lhs]


def applicable(word, rules):
    out = []
    for ri, r in enumerate(rules):
        for j in matches(word, r["lhs"]):
            out.append((ri, j))
    return out


def apply_rule(word, ri, site, rules):
    r = rules[ri]
    return word[:site] + list(r["rhs"]) + word[site + len(r["lhs"]):]


def classify(word, rules):
    """Return ('branch', [(ri,site,label)]) / ('det',(ri,site)) / ('dead',[]) etc."""
    apps = applicable(word, rules)
    if not apps:
        return ("dead", [])
    branch = [(ri, j, rules[ri]["label"]) for (ri, j) in apps if rules[ri]["branch"]]
    det = [(ri, j) for (ri, j) in apps if not rules[ri]["branch"]]
    if branch and det:
        return ("mixed", apps)
    if branch:
        labels = [lab for (_ri, _j, lab) in branch]
        if len(labels) != len(set(labels)):
            return ("dup-label", branch)
        return ("branch", branch)
    if len(det) == 1:
        return ("det", det[0])
    return ("nondet-det", det)


def deterministic_to_phase(word, rules, max_steps=MAX_DET_STEPS):
    w = list(word)
    steps = 0
    while steps <= max_steps:
        kind, info = classify(w, rules)
        if kind == "branch":
            return ("branch", w, info, steps)
        if kind == "dead":
            return ("dead", w, [], steps)
        if kind != "det":
            return ("error-" + kind, w, info, steps)
        ri, j = info
        w = apply_rule(w, ri, j, rules)
        steps += 1
    return ("cap", w, [], steps)


def record_at_branch(word, phases):
    """The record is the token prefix before the separator '|'."""
    if "|" not in word:
        return None
    i = word.index("|")
    return tuple(word[:i])


def phase_symbol(word, phases):
    for s in word:
        if s in phases:
            return s
    return None


def branch_tree(rules, seed, depth, phases):
    records_by_depth = {d: set() for d in range(depth + 1)}
    dead_ends = []
    frontier = [tuple(seed)]
    records_by_depth[0].add(())
    max_det_seen = 0
    bad_states = []
    phase_records = {}  # record -> (phase, counter word)

    for d in range(depth):
        nxt = []
        for word_t in frontier:
            word = list(word_t)
            kind, info = classify(word, rules)
            if kind != "branch":
                bad_states.append((tuple(word), kind))
                continue
            for (ri, site, label) in info:
                w1 = apply_rule(word, ri, site, rules)
                k2, w2, _i2, steps = deterministic_to_phase(w1, rules)
                max_det_seen = max(max_det_seen, steps)
                if k2 == "dead":
                    dead_ends.append(
                        (record_at_branch(word, phases) + (label,), tuple(w2))
                    )
                elif k2 == "branch":
                    rec = record_at_branch(w2, phases)
                    records_by_depth[d + 1].add(rec)
                    nxt.append(tuple(w2))
                else:
                    bad_states.append((tuple(w2), k2))
        frontier = nxt
    return {
        "records_by_depth": records_by_depth,
        "dead_ends": dead_ends,
        "max_det_seen": max_det_seen,
        "bad_states": bad_states,
    }


def in_pref_B(w):
    """Analytic prefix predicate for B(E2) = {0^w} U {3^w} U {0^n1^n2^n3^w}."""
    n = len(w)
    if all(s == "0" for s in w):
        return True
    if all(s == "3" for s in w):
        return True
    i = 0
    a = 0
    while i < n and w[i] == "0":
        a += 1
        i += 1
    b = 0
    while i < n and w[i] == "1":
        b += 1
        i += 1
    c = 0
    while i < n and w[i] == "2":
        c += 1
        i += 1
    e = 0
    while i < n and w[i] == "3":
        e += 1
        i += 1
    if i != n or a == 0:
        return False
    if c == 0 and e == 0 and 1 <= b <= a:
        return True
    if b == a and 1 <= c <= a and e == 0:
        return True
    if b == a and c == a and e >= 0:
        return True
    return False


def run_branch_labels(labels, rules, seed, phases, cap=MAX_DET_STEPS):
    """Simulate a finite branch-label sequence; returns (status, final_word, record)."""
    w = list(seed)
    kind, info = classify(w, rules)
    if kind != "branch":
        return ("bad-seed", w, None)
    for lab in labels:
        choices = [(ri, site) for (ri, site, l) in info if l == lab]
        if not choices:
            return ("invalid", w, record_at_branch(w, phases))
        ri, site = choices[0]
        w = apply_rule(w, ri, site, rules)
        k2, w2, i2, _steps = deterministic_to_phase(w, rules)
        if k2 != "branch":
            return (k2, w2, record_at_branch(w2, phases))
        w = w2
        kind, info = classify(w, rules)
    return ("branch", w, record_at_branch(w, phases))


BIN4 = {"0": "00", "1": "01", "2": "10", "3": "11"}


def encode_record(w):
    return "".join(BIN4[s] for s in w)


def type_code(w):
    b = encode_record(w)
    return "1" * len(b) + "0" + b


# ---------------------------------------------------------------------------
# 2. VASS / Petri-net example
# ---------------------------------------------------------------------------

VASS = {
    "name": "VASS_abc_block_return",
    "description": (
        "3-place Petri/VASS: place q is a persistent control token; A and B "
        "are nonnegative counters. Transitions a:A+=1, b:A-=1,B+=1, c:B-=1. "
        "Firing is monotone in the marking and N^3 is wqo (Dickson); "
        "complete-return words in a^*b^*c^* are {a^n b^n c^n}."
    ),
    "places": ["q", "A", "B"],
    "initial_marking": [1, 0, 0],
    "transitions": [
        {"id": "a", "label": "a", "pre": [1, 0, 0], "post": [1, 1, 0]},
        {"id": "b", "label": "b", "pre": [1, 1, 0], "post": [1, 0, 1]},
        {"id": "c", "label": "c", "pre": [1, 0, 1], "post": [1, 0, 0]},
    ],
}


def enabled(m, t):
    return all(m[i] >= t["pre"][i] for i in range(len(m)))


def fire(m, t):
    assert enabled(m, t)
    return tuple(m[i] - t["pre"][i] + t["post"][i] for i in range(len(m)))


def simulate_vass(word, start):
    m = tuple(start)
    marks = [m]
    for lab in word:
        ts = [t for t in VASS["transitions"] if t["label"] == lab]
        assert len(ts) == 1
        t = ts[0]
        if not enabled(m, t):
            return None, marks
        m = fire(m, t)
        marks.append(m)
    return m, marks


def vass_checks():
    m0 = tuple(VASS["initial_marking"])
    transitions = VASS["transitions"]
    n_places = len(VASS["places"])

    # Monotonicity on a bounded grid: m <= m' and t enabled at m
    # => t enabled at m' and fire(m,t) <= fire(m',t).
    mono_checks = 0
    mono_ok = True
    rng = range(4)
    from itertools import product
    vectors = list(product(rng, repeat=n_places))
    for m in vectors:
        for mp in vectors:
            if not all(m[i] <= mp[i] for i in range(n_places)):
                continue
            for t in transitions:
                if not enabled(m, t):
                    continue
                mono_checks += 1
                if not enabled(mp, t):
                    mono_ok = False
                    continue
                fm = fire(m, t)
                fmp = fire(mp, t)
                if not all(fm[i] <= fmp[i] for i in range(n_places)):
                    mono_ok = False

    # Infinite block sequence a^1b^1c^1 a^2b^2c^2 ... (prefix up to 10 blocks).
    word = []
    for k in range(1, 11):
        word += list("a" * k + "b" * k + "c" * k)
    end_m, marks = simulate_vass(word, m0)
    block_ok = end_m == m0
    boundary_marks = [m0]
    pos = 0
    for k in range(1, 11):
        pos += 3 * k
        boundary_marks.append(marks[pos])
    boundaries_equal_m0 = all(m == m0 for m in boundary_marks)

    # First Dickson pair on the boundary marking sequence: i < j with m_i <= m_j.
    dickson_pair = None
    for i in range(len(boundary_marks)):
        for j in range(i + 1, len(boundary_marks)):
            if all(boundary_marks[i][p] <= boundary_marks[j][p] for p in range(n_places)):
                dickson_pair = (i, j)
                break
        if dickson_pair is not None:
            break
    i, j = dickson_pair
    # Block between boundary positions i and j in the original transition word.
    # Boundary positions correspond to prefix lengths:
    # len of blocks 1..i = sum_{k=1}^i 3k = 3i(i+1)/2.
    def boundary_pos(idx):
        return 3 * idx * (idx + 1) // 2
    block = word[boundary_pos(i):boundary_pos(j)]
    # Replay this block from boundary marking j for many repetitions.
    m = boundary_marks[j]
    replay_ok = True
    replay_markings = []
    for _ in range(50):
        for lab in block:
            t = [x for x in transitions if x["label"] == lab][0]
            if not enabled(m, t):
                replay_ok = False
                break
            m = fire(m, t)
        if not replay_ok:
            break
        replay_markings.append(m)
    # Also replay a single 'a' from the marking after one 'a' (growing counter).
    m_after_a, _ = simulate_vass("a", m0)
    m = m_after_a
    a_replay_ok = True
    for _ in range(30):
        t = transitions[0]
        if not enabled(m, t):
            a_replay_ok = False
            break
        m = fire(m, t)
    # The repeated block in the first boundary pair (0,1) is 'abc'; check the
    # periodization is a valid infinite firing sequence and its marking after
    # each block is m0.
    period_valid = replay_ok and all(rm == m0 for rm in replay_markings)

    # Finite window for the non-CFL complete-return lemma:
    # complete-return words in a^*b^*c^* of length 3n equal {a^n b^n c^n}.
    from itertools import product as iprod
    match_all = True
    windows = {}
    for n in range(1, 4):
        matched = 0
        total_complete = 0
        for tup in iprod("abc", repeat=3 * n):
            w = "".join(tup)
            end, _m = simulate_vass(w, m0)
            if end == m0:
                total_complete += 1
                if w == "a" * n + "b" * n + "c" * n:
                    matched += 1
        expected_complete = 1  # among ordered a*b*c* only a^n b^n c^n
        windows[str(n)] = {
            "total_returning_words": total_complete,
            "ordered_returning_words": matched,
            "expected_ordered": expected_complete,
        }
        if matched != expected_complete:
            match_all = False

    return {
        "monotonicity_checks": mono_checks,
        "monotonicity_ok": mono_ok,
        "block_prefix_returns_to_m0": block_ok,
        "boundary_markings_all_m0": boundaries_equal_m0,
        "dickson_pair": list(dickson_pair),
        "dickson_block_labels": block,
        "dickson_block_length": len(block),
        "replay_50_blocks_ok": replay_ok,
        "period_valid": period_valid,
        "single_a_replay_ok": a_replay_ok,
        "finite_return_windows": windows,
        "ordered_return_window_ok": match_all,
    }


# ---------------------------------------------------------------------------
# 3. TM -> semi-Thue compilation sample (W7-A A3 architecture)
# ---------------------------------------------------------------------------

TM_TAPE = ["0", "1", "_"]
TM_STATES = ["q0", "q1"]
TM_HALT = "H"
# (state, read) -> (next_state, write, direction)
TM_DELTA = {
    ("q0", "0"): ("q1", "1", "R"),
    ("q0", "1"): ("q1", "0", "R"),
    ("q0", "_"): (TM_HALT, "0", "R"),
    ("q1", "0"): ("q1", "1", "R"),
    ("q1", "1"): ("q0", "0", "L"),
    ("q1", "_"): (TM_HALT, "1", "R"),
}
TM_INITIAL = ["$", "(q0,0)", "1", "0", "$"]


def head(state, sym):
    return "(" + state + "," + sym + ")"


def compile_tm_sample():
    """Compile the sample TM to a finite semi-Thue system (W7-A A3 rules)."""
    rules = []
    for (q, a), (q2, b, d) in sorted(TM_DELTA.items()):
        h = head(q, a)
        for c in TM_TAPE:
            if d == "R":
                rules.append({"lhs": [h, c], "rhs": [b, head(q2, c)]})
            else:
                rules.append({"lhs": [c, h], "rhs": [head(q2, c), b]})
        if d == "R":
            rules.append({"lhs": [h, "$"], "rhs": [b, head(q2, "_"), "$"]})
        else:
            rules.append({"lhs": ["$", h], "rhs": ["$", head(q2, "_"), b]})
    return rules


def tm_step(word):
    """One deterministic TM step on a configuration word; returns None if halted."""
    # find unique head token
    heads = [(i, s) for i, s in enumerate(word) if s.startswith("(") and s.endswith(")")]
    assert len(heads) == 1, word
    hpos, hsym = heads[0]
    q, a = hsym[1:-1].split(",")
    if q == TM_HALT or (q, a) not in TM_DELTA:
        return None
    q2, b, d = TM_DELTA[(q, a)]
    if d == "R":
        if word[hpos + 1] == "$":
            return word[:hpos] + [b, head(q2, "_"), "$"]
        c = word[hpos + 1]
        return word[:hpos] + [b, head(q2, c)] + word[hpos + 2:]
    else:
        if word[hpos - 1] == "$":
            return word[:hpos - 1] + ["$", head(q2, "_"), b] + word[hpos + 1:]
        c = word[hpos - 1]
        return word[:hpos - 1] + [head(q2, c), b] + word[hpos + 1:]


def st_apply_word(word, rules):
    """Semi-Thue: return list of (rule, site, newword) one-step rewrites."""
    out = []
    for ri, r in enumerate(rules):
        for s in matches(word, r["lhs"]):
            out.append((ri, s, word[:s] + list(r["rhs"]) + word[s + len(r["lhs"]):]))
    return out


def tm_compilation_checks():
    rules = compile_tm_sample()
    w_tm = list(TM_INITIAL)
    w_st = list(TM_INITIAL)
    steps = 0
    step_ok = True
    max_rhs_len = max(len(r["rhs"]) for r in rules)
    max_lhs_len = max(len(r["lhs"]) for r in rules)
    rule_count = len(rules)
    while True:
        if w_tm == w_st and w_tm:
            pass
        tm_next = tm_step(w_tm)
        st_choices = st_apply_word(w_st, rules)
        if tm_next is None:
            # halting: exactly zero semi-Thue rewrites applicable
            if st_choices:
                step_ok = False
            break
        if len(st_choices) != 1:
            step_ok = False
            break
        ri, site, w_applied = st_choices[0]
        if w_applied != tm_next:
            step_ok = False
            break
        if steps > 20:
            step_ok = False
            break
        w_tm = tm_next
        w_st = w_applied
        steps += 1
    return {
        "rule_count": rule_count,
        "max_lhs_len": max_lhs_len,
        "max_rhs_len": max_rhs_len,
        "tm_steps": steps,
        "step_correspondence_ok": step_ok and steps == 6,
        "final_word": w_tm,
        "halted": tm_step(w_tm) is None,
        "rules_sample": rules[:6],
    }


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    os.makedirs(TABLES_DIR, exist_ok=True)

    # Serialize E2.
    e2_table = {
        "name": "E2_beyond_omega_cfl_nonregular",
        "description": (
            "Finite branch-deterministic phase-terminating semi-Thue ULRF with a "
            "moving-head two-counter verifier; infinite branch language "
            "B(E2) = {0^omega} U {3^omega} U {0^n 1^n 2^n 3^omega : n >= 1}, "
            "which is not omega-context-free (Cohen-Gold). All branches are "
            "ultimately periodic/computable: a negative boundary table only."
        ),
        "alphabet": E2_ALPHABET,
        "seed": E2_SEED,
        "rules": [
            {"id": rid, "lhs": lhs, "rhs": rhs, "branch": branch, "label": label}
            for (rid, lhs, rhs, branch, label) in E2_RULES
        ],
        "branch_phase_symbols": E2_BRANCH_PHASES,
        "record_symbols": E2_RECORD_SYMBOLS,
        "type_map": {
            "kind": "growing_interface_record_prefix",
            "record_symbols": E2_RECORD_SYMBOLS,
            "code": "e(v_w)=1^{2|w|}0 encode(w); 0->00,1->01,2->10,3->11",
        },
    }
    e2_json = json.dumps(e2_table, sort_keys=True, indent=2) + "\n"
    with open(E2_TABLE_PATH, "w", encoding="utf-8") as f:
        f.write(e2_json)
    e2_sha = hashlib.sha256(e2_json.encode("utf-8")).hexdigest()

    vass_json = json.dumps(VASS, sort_keys=True, indent=2) + "\n"
    with open(VASS_TABLE_PATH, "w", encoding="utf-8") as f:
        f.write(vass_json)
    vass_sha = hashlib.sha256(vass_json.encode("utf-8")).hexdigest()

    rules = e2_table["rules"]

    # Syntax checks.
    rule_ids = [r["id"] for r in rules]
    branch_labels = [r["label"] for r in rules if r["branch"]]
    per_phase_ok = True
    for ph in E2_BRANCH_PHASES:
        # rules that *mention* the phase symbol in their lhs and are branch rules
        rr = [r for r in rules if r["branch"] and ph in r["lhs"]]
        labs = [r["label"] for r in rr]
        if len(labs) != len(set(labs)):
            per_phase_ok = False
    checks = {
        "alphabet_size": len(E2_ALPHABET),
        "alphabet_unique": len(E2_ALPHABET) == len(set(E2_ALPHABET)),
        "rule_count": len(rules),
        "branch_rule_count": sum(1 for r in rules if r["branch"]),
        "deterministic_rule_count": sum(1 for r in rules if not r["branch"]),
        "rule_ids_unique": len(rule_ids) == len(set(rule_ids)),
        "branch_labels_unique_global": len(branch_labels) == len(set(branch_labels)),
        "branch_labels_unique_per_phase": per_phase_ok,
        "max_lhs_len": max(len(r["lhs"]) for r in rules),
        "max_rhs_len": max(len(r["rhs"]) for r in rules),
        "seed_symbols_in_alphabet": all(s in E2_ALPHABET for s in E2_SEED),
        "rules_symbols_in_alphabet": all(
            all(s in E2_ALPHABET for s in r["lhs"] + r["rhs"]) for r in rules
        ),
        "E2_table_sha256": e2_sha,
        "VASS_table_sha256": vass_sha,
    }

    # E2 finite branch tree.
    bt = branch_tree(rules, E2_SEED, DEPTH, E2_BRANCH_PHASES)
    analytic = {
        d: sorted(
            w for w in product(E2_RECORD_SYMBOLS, repeat=d)
            if in_pref_B(w)
        )
        for d in range(DEPTH + 1)
    }
    records_ok = all(
        sorted(bt["records_by_depth"][d]) == analytic[d] for d in range(DEPTH + 1)
    )
    checks.update({
        "depth": DEPTH,
        "max_det_steps_cap": MAX_DET_STEPS,
        "records_at_depth": {str(d): len(bt["records_by_depth"][d]) for d in range(DEPTH + 1)},
        "records_match_analytic_prefix": records_ok,
        "dead_ends_reachable_count": len(bt["dead_ends"]),
        "max_deterministic_steps_seen": bt["max_det_seen"],
        "bad_states_seen": len(bt["bad_states"]),
    })

    # Type codes over all records up to DEPTH.
    all_records = []
    for d in range(DEPTH + 1):
        all_records.extend(sorted(bt["records_by_depth"][d]))
    codes = {w: type_code(w) for w in all_records}
    for w, c in codes.items():
        assert len(c) == 4 * len(w) + 1
        assert all(ch in "01" for ch in c)
        k = c.find("0")
        assert k == 2 * len(w) and c[k + 1:] == encode_record(w)
    codes_injective = len(set(codes.values())) == len(codes)
    codes_prefix_free = True
    cset = set(codes.values())
    for c in cset:
        for i in range(1, len(c)):
            if c[:i] in cset:
                codes_prefix_free = False
    checks.update({
        "type_codes_injective_depths_0_D": codes_injective,
        "type_codes_prefix_free_depths_0_D": codes_prefix_free,
        "type_code_length_formula_4n_plus_1": True,
    })

    # Lasso / sample simulations.
    lasso_samples = {
        "zero_branch_0^omega": (["0"] * 12, "0" * 12),
        "three_branch_3^omega": (["3"] * 12, "3" * 12),
        "zero2_one2_two2_three_omega": (
            ["0", "0", "1", "1", "2", "2"] + ["3"] * 6,
            "001122" + "3" * 6,
        ),
        "n1_branch_0123_omega": (
            ["0", "1", "2"] + ["3"] * 9,
            "012" + "3" * 9,
        ),
    }
    lasso_summary = {}
    for name, (labels, expected_record) in lasso_samples.items():
        status, w, rec = run_branch_labels(labels, rules, E2_SEED, E2_BRANCH_PHASES)
        lasso_summary[name] = {
            "status": status,
            "record": "".join(rec) if rec is not None else None,
            "matches_expected": status == "branch" and "".join(rec) == expected_record,
        }
    checks["lasso_samples"] = lasso_summary

    # Invalid extensions (not branch-tree nodes).
    invalid_cases = {
        "read_1_after_n_ones": ["0", "0", "1", "1", "1"],
        "read_2_before_all_ones": ["0", "0", "1", "2"],
        "read_2_after_all_twos": ["0", "1", "2", "2"],
        "read_3_before_all_twos": ["0", "0", "1", "1", "2", "3"],
        "read_0_after_switch": ["0", "1", "0"],
        "read_3_after_zeros": ["0", "0", "3"],
    }
    invalid_summary = {}
    for name, labels in invalid_cases.items():
        status, w, rec = run_branch_labels(labels, rules, E2_SEED, E2_BRANCH_PHASES)
        invalid_summary[name] = {"status": status, "invalid": status != "branch"}
    checks["invalid_extensions"] = invalid_summary
    checks["invalid_extensions_all_invalid"] = all(
        v["invalid"] for v in invalid_summary.values()
    )

    # VASS / WQO checks.
    vc = vass_checks()
    checks.update({
        "vass_monotonicity_checks": vc["monotonicity_checks"],
        "vass_monotonicity_ok": vc["monotonicity_ok"],
        "vass_block_prefix_returns": vc["block_prefix_returns_to_m0"],
        "vass_boundary_markings_all_m0": vc["boundary_markings_all_m0"],
        "vass_dickson_pair": vc["dickson_pair"],
        "vass_dickson_block_labels": vc["dickson_block_labels"],
        "vass_replay_50_blocks_ok": vc["replay_50_blocks_ok"],
        "vass_period_valid": vc["period_valid"],
        "vass_single_a_replay_ok": vc["single_a_replay_ok"],
        "vass_ordered_return_windows_ok": vc["ordered_return_window_ok"],
        "vass_finite_return_windows": vc["finite_return_windows"],
    })

    # TM compilation sample.
    tc = tm_compilation_checks()
    checks.update({
        "tm_rule_count": tc["rule_count"],
        "tm_max_lhs_len": tc["max_lhs_len"],
        "tm_max_rhs_len": tc["max_rhs_len"],
        "tm_steps_simulated": tc["tm_steps"],
        "tm_step_correspondence_ok": tc["step_correspondence_ok"],
        "tm_halted": tc["halted"],
        "tm_final_word": tc["final_word"],
    })

    bool_keys = [
        "alphabet_unique", "rule_ids_unique", "branch_labels_unique_per_phase",
        "seed_symbols_in_alphabet", "rules_symbols_in_alphabet",
        "records_match_analytic_prefix", "type_codes_injective_depths_0_D",
        "type_codes_prefix_free_depths_0_D", "invalid_extensions_all_invalid",
        "vass_monotonicity_ok", "vass_block_prefix_returns",
        "vass_boundary_markings_all_m0", "vass_replay_50_blocks_ok",
        "vass_period_valid", "vass_single_a_replay_ok",
        "vass_ordered_return_windows_ok",
        "tm_step_correspondence_ok", "tm_halted",
    ]
    # Lasso samples must all match.
    bool_keys += [
        "lasso_samples_all_match"
    ]
    checks["lasso_samples_all_match"] = all(
        v["matches_expected"] for v in lasso_summary.values()
    )
    # The zero-dead-end observation is a diagnostic, not a pass/fail condition.
    checks["dead_ends_zero"] = len(bt["dead_ends"]) == 0
    checks["bad_states_zero"] = len(bt["bad_states"]) == 0

    all_pass = all(bool(checks[k]) for k in bool_keys)
    checks["ALL_CHECKS_PASS"] = all_pass

    results = {
        "lab": "W9_B_ulrf",
        "tables": {
            "E2": "tables/E2_ulrf.json",
            "VASS": "tables/VASS_example.json",
        },
        "checks": checks,
    }
    out_json = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        f.write(out_json)
    results_sha = hashlib.sha256(out_json.encode("utf-8")).hexdigest()

    print("ALL_CHECKS_PASS:", all_pass)
    print("E2_TABLE_SHA256:", e2_sha)
    print("VASS_TABLE_SHA256:", vass_sha)
    print("RESULTS_SHA256:", results_sha)
    print("records_by_depth:", checks["records_at_depth"])
    print("dead_ends:", checks["dead_ends_reachable_count"])
    print("max_det_steps_seen:", checks["max_deterministic_steps_seen"])
    print("vass_monotonicity_checks:", checks["vass_monotonicity_checks"])
    print("tm_steps:", checks["tm_steps_simulated"], "tm_rules:", checks["tm_rule_count"])
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
