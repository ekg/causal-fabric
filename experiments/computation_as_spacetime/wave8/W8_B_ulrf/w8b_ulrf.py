#!/usr/bin/env python3
"""W8-B lab: finite checks for the context-free / one-stack ULRF boundary.

Supports notes/computation_as_spacetime/wave8/W8-B_ulrf_positive_or_obstruction.md.

Deterministic, Python 3 standard library only.  Checks finite combinatorial /
syntactic facts about an explicit serialized finite local-rule table (E1) and
finite prefixes of its branch tree.  It does NOT compute Kolmogorov
complexity, noncomputability, or any infinite-branch limit; those claims in
the note are hand proofs with primary sources.

Sections in results.json:
  1. E1 table           explicit finite ULRF table + seed, serialized to JSON
  2. E1 finite tree     branch-phase records / dead ends up to depth D
  3. E1 analysis        comparison with analytic Pref(L), type codes, lassos
  4. E1 context-free    finite CFG-decomposition checks for U={0^n1^n}, V={2}
  5. sanity             rule-table syntax, determinism, uniqueness of phases
"""

import hashlib
import json
import os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES_DIR = os.path.join(HERE, "tables")
RESULTS_PATH = os.path.join(HERE, "results.json")
E1_TABLE_PATH = os.path.join(TABLES_DIR, "E1_ulrf.json")

DEPTH = 6
MAX_DET_STEPS = 8

# Alphabet: record symbols 0,1,2; unary counter A; end marker $; phase symbols
# Q0 (counting 0s), Q1 (matching 1s), Q2 (tail 2s); deterministic intermediates.
E1_ALPHABET = [
    "0", "1", "2", "A", "$",
    "Q0", "Q1", "Q2",
    "Q0i", "Q0d", "Q0z", "Q1d", "Q1z",
]
E1_SEED = ["Q0", "$"]

# (id, lhs, rhs, branch, label)
E1_RULES = [
    ("B0", ["Q0"], ["0", "Q0i"], True, "0"),
    ("B1", ["Q0"], ["1", "Q0d"], True, "1"),
    ("B2", ["Q0"], ["2", "Q0z"], True, "2"),
    ("B3", ["Q1"], ["1", "Q1d"], True, "1"),
    ("B4", ["Q1"], ["2", "Q1z"], True, "2"),
    ("B5", ["Q2"], ["2", "Q2"], True, "2"),
    ("D1", ["Q0i"], ["Q0", "A"], False, None),
    ("D2", ["Q0d", "A"], ["Q1"], False, None),
    ("D3", ["Q0z", "$"], ["Q2", "$"], False, None),
    ("D4", ["Q1d", "A"], ["Q1"], False, None),
    ("D5", ["Q1z", "$"], ["Q2", "$"], False, None),
]

RECORD_SYMBOLS = ("0", "1", "2")
BRANCH_PHASES = ("Q0", "Q1", "Q2")


def matches(word, lhs):
    """All start positions where lhs occurs in word (word is a list of tokens)."""
    out = []
    n = len(lhs)
    for j in range(len(word) - n + 1):
        if word[j:j + n] == lhs:
            out.append(j)
    return out


def applicable(word, rules):
    """All (rule_index, site) applicable one-step rewrites."""
    out = []
    for ri, r in enumerate(rules):
        for j in matches(word, r["lhs"]):
            out.append((ri, j))
    return out


def apply_rule(word, ri, site, rules):
    r = rules[ri]
    return word[:site] + list(r["rhs"]) + word[site + len(r["lhs"]):]


def classify(word, rules):
    """Return ('branch', [(rule_idx, site, label)]) / ('det', (ri,site)) / ('dead', [])."""
    apps = applicable(word, rules)
    if not apps:
        return ("dead", [])
    branch = [(ri, j, rules[ri]["label"]) for (ri, j) in apps if rules[ri]["branch"]]
    det = [(ri, j) for (ri, j) in apps if not rules[ri]["branch"]]
    if branch and det:
        return ("mixed", apps)
    if branch:
        # at most one occurrence per label
        labels = [lab for (_ri, _j, lab) in branch]
        if len(labels) != len(set(labels)):
            return ("dup-label", branch)
        return ("branch", branch)
    if len(det) == 1:
        return ("det", det[0])
    return ("nondet-det", det)


def record_at_branch(word):
    """At a branch phase, the record is the term prefix before the phase symbol."""
    for i, s in enumerate(word):
        if s in BRANCH_PHASES:
            return tuple(word[:i])
    return None


def deterministic_to_phase(word, rules, max_steps=MAX_DET_STEPS):
    """Run deterministic steps from a branch phase until next branch phase/dead end."""
    w = list(word)
    for _ in range(max_steps + 1):
        kind, info = classify(w, rules)
        if kind == "branch":
            return ("branch", w, info)
        if kind == "dead":
            return ("dead", w, [])
        if kind != "det":
            return ("error-" + kind, w, info)
        ri, j = info
        w = apply_rule(w, ri, j, rules)
    return ("cap", w, [])


def branch_tree(rules, seed, depth):
    """Enumerate the branch tree up to `depth` branch steps.

    Returns records_by_depth: depth -> sorted list of reachable branch-phase
    records (tuples), dead_ends: list of (bad_record_tuple, word_at_dead_end),
    and counts.
    """
    records_by_depth = {d: set() for d in range(depth + 1)}
    dead_ends = []
    frontier = [tuple(seed)]
    kind, info = classify(list(seed), rules)
    assert kind == "branch", "seed must be a branch phase"
    records_by_depth[0].add(())

    for d in range(depth):
        nxt = []
        for word_t in frontier:
            word = list(word_t)
            kind, info = classify(word, rules)
            assert kind == "branch"
            for (ri, site, label) in info:
                w1 = apply_rule(word, ri, site, rules)
                k2, w2, i2 = deterministic_to_phase(w1, rules)
                if k2 == "dead":
                    dead_ends.append((tuple([label]) if d == 0 else
                                     record_at_branch(word) + (label,),
                                     tuple(w2)))
                elif k2 == "branch":
                    rec = record_at_branch(w2)
                    records_by_depth[d + 1].add(rec)
                    nxt.append(tuple(w2))
                else:
                    raise AssertionError((k2, w2, i2))
        frontier = nxt
    return records_by_depth, sorted(dead_ends)


def in_pref_L(w):
    """Analytic prefix predicate for L = {0^omega} U {0^n 1^n 2^omega : n>=0}."""
    n = len(w)
    if all(s == "0" for s in w):
        return True
    if all(s == "2" for s in w):
        return True
    # 0^a 1^b (1<=b<=a)
    a = 0
    while a < n and w[a] == "0":
        a += 1
    if a >= 1:
        b = 0
        while a + b < n and w[a + b] == "1":
            b += 1
        if a + b == n and 1 <= b <= a:
            return True
        # 0^a 1^a 2^k with k>=1
        if b == a and a + b < n and all(s == "2" for s in w[a + b:]):
            return True
    return False


def phase_of_prefix(p):
    """Analytic branch phase for p in Pref(L): Q0 (all 0s), Q1 (0^n1^m), Q2 (2s)."""
    if "2" in p:
        return "Q2"
    if "1" in p:
        return "Q1"
    return "Q0"


AVAILABLE = {"Q0": {"0", "1", "2"}, "Q1": {"1", "2"}, "Q2": {"2"}}


def minimal_bad_prefixes(depth):
    """Analytic dead-end branch words up to depth.

    A word w=p+[l] is a dead-end branch word iff p is in Pref(L), l is an
    available branch label at phase(p), and w is not in Pref(L).  Labels not
    available at a phase are not branch rules at all and hence not histories.
    """
    bad = []
    for n in range(1, depth + 1):
        for t in product(RECORD_SYMBOLS, repeat=n):
            w = tuple(t)
            p = w[:-1]
            if not in_pref_L(p) or in_pref_L(w):
                continue
            if w[-1] in AVAILABLE[phase_of_prefix(p)]:
                bad.append(w)
    return sorted(bad)


BIN = {"0": "00", "1": "01", "2": "10"}


def encode_record(w):
    """Fixed injective binary code of a record over {0,1,2}; length 2|w|."""
    return "".join(BIN[s] for s in w)


def type_code(w):
    """Self-delimiting binary type code e(v_w)=1^{2|w|}0 encode(w)."""
    b = encode_record(w)
    return "1" * len(b) + "0" + b


def cfg_0n1n_member(w):
    """Membership in {0^n 1^n : n>=0} by direct count (CFG S -> 0 S 1 | eps)."""
    n = len(w)
    if n % 2:
        return False
    k = n // 2
    return w == "0" * k + "1" * k


def main():
    os.makedirs(TABLES_DIR, exist_ok=True)

    rules = [
        {"id": rid, "lhs": lhs, "rhs": rhs, "branch": branch, "label": label}
        for (rid, lhs, rhs, branch, label) in E1_RULES
    ]

    # 1. Serialize the finite table + seed.
    table = {
        "name": "E1_ctxfree_nonregular",
        "description": (
            "Finite branch-deterministic semi-Thue ULRF with a one-counter "
            "verifier; infinite branch language "
            "L = {0^omega} U {0^n 1^n 2^omega : n >= 0}, which is "
            "omega-context-free (Cohen-Gold) and not omega-regular."
        ),
        "alphabet": E1_ALPHABET,
        "seed": E1_SEED,
        "rules": rules,
        "branch_phase_symbols": list(BRANCH_PHASES),
        "record_symbols": list(RECORD_SYMBOLS),
        "type_map": {
            "kind": "growing_interface_record_prefix",
            "record_symbols": list(RECORD_SYMBOLS),
            "code": "e(v_w)=1^{2|w|}0 encode(w); 0->00,1->01,2->10",
        },
    }
    table_json = json.dumps(table, sort_keys=True, indent=2) + "\n"
    with open(E1_TABLE_PATH, "w", encoding="utf-8") as f:
        f.write(table_json)
    table_sha = hashlib.sha256(table_json.encode("utf-8")).hexdigest()

    # 2. Syntax checks.
    rule_ids = [r["id"] for r in rules]
    branch_labels = [r["label"] for r in rules if r["branch"]]
    checks = {
        "alphabet_size": len(E1_ALPHABET),
        "alphabet_unique": len(E1_ALPHABET) == len(set(E1_ALPHABET)),
        "rule_count": len(rules),
        "branch_rule_count": sum(1 for r in rules if r["branch"]),
        "deterministic_rule_count": sum(1 for r in rules if not r["branch"]),
        "rule_ids_unique": len(rule_ids) == len(set(rule_ids)),
        "branch_labels_unique_global": len(branch_labels) == len(set(branch_labels)),
        "branch_labels_unique_per_phase": all(
            len([r["label"] for r in rules if r["branch"] and r["lhs"] == [ph]]) ==
            len(set(r["label"] for r in rules if r["branch"] and r["lhs"] == [ph]))
            for ph in BRANCH_PHASES
        ),
        "max_lhs_len": max(len(r["lhs"]) for r in rules),
        "max_rhs_len": max(len(r["rhs"]) for r in rules),
        "seed_symbols_in_alphabet": all(s in E1_ALPHABET for s in E1_SEED),
        "rules_symbols_in_alphabet": all(
            all(s in E1_ALPHABET for s in r["lhs"] + r["rhs"]) for r in rules
        ),
        "table_sha256": table_sha,
    }

    # 3. Finite branch tree.
    records_by_depth, dead_ends = branch_tree(rules, E1_SEED, DEPTH)
    analytic_by_depth = {
        d: sorted(w for w in product(RECORD_SYMBOLS, repeat=d) if in_pref_L(w))
        for d in range(DEPTH + 1)
    }
    for d in range(DEPTH + 1):
        assert sorted(records_by_depth[d]) == analytic_by_depth[d], d

    expected_bad = minimal_bad_prefixes(DEPTH)
    observed_bad = sorted({bad for bad, _w in dead_ends})
    # Phase-rule dead ends are a subset of minimal bad words; check exact
    # equality for lengths <= DEPTH where the bad symbol has an actual rule.
    checks.update({
        "depth": DEPTH,
        "max_det_steps": MAX_DET_STEPS,
        "records_at_depth": {str(d): len(records_by_depth[d]) for d in range(DEPTH + 1)},
        "dead_ends_observed_count": len(dead_ends),
        "dead_ends_distinct_bad_records": len(observed_bad),
        "minimal_bad_words_analytic": len(expected_bad),
        "observed_bad_matches_analytic": observed_bad == expected_bad,
        "dead_end_words_sample": [list(w) for (_b, w) in dead_ends[:8]],
    })

    # 4. Type codes / computable-branch lasso checks.
    codes = {}
    for w in analytic_by_depth[DEPTH]:
        c = type_code(w)
        assert len(c) == 4 * DEPTH + 1
        assert all(ch in "01" for ch in c)
        assert c == "1" * (2 * DEPTH) + "0" + encode_record(w)
        k = c.find("0")
        assert k == 2 * DEPTH and len(c) - k - 1 == 2 * DEPTH and c[k + 1:] == encode_record(w)
        codes[w] = c
    codes_injective = len(set(codes.values())) == len(codes)
    prefix_free = True
    cset = set(codes.values())
    for c in cset:
        for i in range(len(c)):
            if c[:i] in cset:
                prefix_free = False
    checks.update({
        "type_codes_at_depth_unique": codes_injective,
        "type_codes_prefix_free_at_depth": prefix_free,
        "type_code_length": 4 * DEPTH + 1,
    })

    # Sample ultimately periodic branches: verify deterministic path exists.
    # Represent a branch label sequence and simulate from seed.
    def run_branch_labels(labels):
        w = list(E1_SEED)
        for lab in labels:
            kind, info = classify(w, rules)
            assert kind == "branch"
            choices = [x for x in info if x[2] == lab]
            if not choices:
                return ("invalid", w)
            ri, site, _ = choices[0]
            w = apply_rule(w, ri, site, rules)
            k2, w2, _ = deterministic_to_phase(w, rules)
            if k2 == "dead":
                return ("dead", w2)
            if k2 != "branch":
                return ("error", w2)
            w = w2
        return ("branch", w)

    lasso_samples = {
        "zero_branch_0^omega": run_branch_labels(["0"] * 12),
        "two_branch_2^omega": run_branch_labels(["2"] * 12),
        "zero_one_two_n2": run_branch_labels(["0", "0", "1", "1", "2", "2"]),
    }
    lasso_summary = {}
    for name, (k, w) in lasso_samples.items():
        rec = record_at_branch(w) if k == "branch" else None
        lasso_summary[name] = {
            "status": k,
            "record": list(rec) if rec is not None else None,
        }
    checks["lasso_samples"] = lasso_summary

    # 5. CFG decomposition finite check: 0^n1^n in U, 2 in V.
    cfg_ok = all(cfg_0n1n_member("0" * n + "1" * n) for n in range(DEPTH + 1))
    cfg_bad = all(
        not cfg_0n1n_member("0" * a + "1" * b)
        for a in range(DEPTH + 1) for b in range(DEPTH + 1) if a != b
    )
    checks.update({
        "cfg_0n1n_membership_ok": cfg_ok,
        "cfg_0n1n_nonmembership_ok": cfg_bad,
        "decomposition": "L = {0^omega} U {0^n1^n : n>=0}.{2}^omega; U CFL by S->0S1|eps, V={2}",
    })

    # 6. All checks boolean.
    bool_keys = [
        "alphabet_unique", "rule_ids_unique", "branch_labels_unique_per_phase",
        "seed_symbols_in_alphabet", "rules_symbols_in_alphabet",
        "observed_bad_matches_analytic", "type_codes_at_depth_unique",
        "type_codes_prefix_free_at_depth", "cfg_0n1n_membership_ok",
        "cfg_0n1n_nonmembership_ok",
    ]
    all_pass = all(bool(checks[k]) for k in bool_keys)
    checks["ALL_CHECKS_PASS"] = all_pass

    results = {
        "lab": "W8_B_ulrf",
        "table_path": "tables/E1_ulrf.json",
        "checks": checks,
    }
    out_json = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        f.write(out_json)
    results_sha = hashlib.sha256(out_json.encode("utf-8")).hexdigest()

    print("ALL_CHECKS_PASS:", all_pass)
    print("TABLE_SHA256:", table_sha)
    print("RESULTS_SHA256:", results_sha)
    print("records_by_depth:", {d: len(records_by_depth[d]) for d in range(DEPTH + 1)})
    print("dead_ends:", len(dead_ends), "distinct bad records:", len(observed_bad))
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
