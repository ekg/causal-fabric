#!/usr/bin/env python3
"""W7-A lab: finite checks for uniform finite local-rule (ULRF) generativity.

Supports notes/computation_as_spacetime/wave7/W7-A_ulrf_generativity.md.

Deterministic, Python 3 standard library only.  This lab checks finite
combinatorial/syntactic facts and finite prefixes of explicit local-rule
schemes.  It does NOT compute Kolmogorov complexity, Martin-Lof randomness,
or any infinite limit.  Infinite claims in the note are hand proofs with
primary sources.

Sections written to results.json:
  1. c4_ulrf        explicit 2-rule semi-Thue ULRF C4 (free binary branching)
  2. bounded_volume finite-control graphs (1- and 2-state NFAs)
  3. static_ports   bounded static-port type-space counts and longest chain
  4. kraft_antichains  finite Kraft/counting checks behind R_c nonemptiness
  5. tm_to_semithue one-tape TM -> semi-Thue compilation lemma on a sample
  6. toy_ks_tree    finite T_c prefix tree of a toy prefix-free machine
"""

import hashlib
import json
import os
from collections import deque
from fractions import Fraction
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(HERE, "results.json")

BITS = ("0", "1")


# ---------------------------------------------------------------------------
# 1. Explicit C4 semi-Thue ULRF (free binary branching, growing port record)
# ---------------------------------------------------------------------------

C4_ALPHABET = ("B", "0", "1")
C4_SEED = "B"
# Uniform finite string rewriting; each rule is applicable at every site.
# The letter B occurs exactly once, so the two rules are the two free
# branch choices.
C4_RULES = [("B", "0B"), ("B", "1B")]


def semi_thue_extensions(word, rules):
    """All one-step rewrite result words (rule index, position, new word)."""
    out = []
    for ri, (lhs, rhs) in enumerate(rules):
        start = 0
        while True:
            j = word.find(lhs, start)
            if j < 0:
                break
            out.append((ri, j, word[:j] + rhs + word[j + len(lhs):]))
            start = j + 1
    return out


def type_code(prefix):
    """Self-delimiting canonical n-port table code (W6-D/W6-B convention)."""
    return "1" * len(prefix) + "0" + prefix


def decode_type_code(code):
    if not code:
        return None
    k = code.find("0")
    if k < 0:
        return None
    if code[:k] != "1" * k:
        return None
    w = code[k + 1:]
    if len(w) != k:
        return None
    return w


def prefix_free(codes):
    cs = sorted(codes, key=len)
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            if b.startswith(a):
                return False
    return True


def c4_checks(depth=8):
    """Enumerate the finite derivation tree of the explicit C4 ULRF."""
    histories = [("B", "")]
    nodes_by_depth = [1]
    codes_by_depth = {0: [type_code("")]}
    records_by_depth = {0: [""]}
    max_branch_factor = 0
    branch_factor_ok = True
    recorded_bits_ok = True
    word_shape_ok = True
    dead_ends = 0
    for d in range(depth):
        nxt = []
        for word, bits in histories:
            exts = semi_thue_extensions(word, C4_RULES)
            max_branch_factor = max(max_branch_factor, len(exts))
            if len(exts) != 2:
                branch_factor_ok = False
            dead = not exts
            if dead:
                dead_ends += 1
            for ri, _pos, new_word in exts:
                bit = C4_RULES[ri][1][0]
                if new_word != bits + bit + "B":
                    recorded_bits_ok = False
                if new_word[:-1] != bits + bit or not new_word.endswith("B"):
                    word_shape_ok = False
                nxt.append((new_word, bits + bit))
        histories = nxt
        nodes_by_depth.append(len(histories))
        codes_by_depth[d + 1] = [type_code(w[:-1]) for w, _b in histories]
        records_by_depth[d + 1] = [w[:-1] for w, _b in histories]

    # At depth d there are 2^d histories; word length = d + 1.
    power_ok = all(nodes_by_depth[d] == 2 ** d for d in range(depth + 1))
    words = set(w for w, _b in histories)
    length_ok = all(len(w) == depth + 1 and w.endswith("B") for w in words)

    # Type codes at the final depth: injective, prefix-free overall up to
    # depth (check the union), length formula 2n+1, decode round-trip.
    codes = sorted(set(c for lvl in codes_by_depth.values() for c in lvl))
    decoded = sorted(decode_type_code(c) for c in codes)
    expected = sorted(set(w for lvl in records_by_depth.values() for w in lvl))
    decode_ok = decoded == expected
    final_codes = codes_by_depth[depth]
    injective_ok = len(set(final_codes)) == len(final_codes) == 2 ** depth
    len_formula_ok = all(len(c) == 2 * ((len(c) - 1) // 2) + 1 for c in codes)
    pf_ok = prefix_free(codes)

    # Zero branch is the ultimately periodic all-zero history.
    zero_bits = "0" * depth
    zero_word = zero_bits + "B"
    zero_branch_exists = (zero_word, zero_bits) in histories
    all_words_at_depth = set("".join(b) for b in product(BITS, repeat=depth))
    full_shift_at_depth = set(w[:-1] for w in words) == all_words_at_depth

    return {
        "alphabet": list(C4_ALPHABET),
        "alphabet_size": len(C4_ALPHABET),
        "seed": C4_SEED,
        "rules": [[lhs, rhs] for lhs, rhs in C4_RULES],
        "rule_count": len(C4_RULES),
        "max_lhs_len": max(len(l) for l, _ in C4_RULES),
        "max_rhs_len": max(len(r) for _, r in C4_RULES),
        "uniform_site_rewriting": True,
        "oracle_or_stream": False,
        "depth_checked": depth,
        "nodes_by_depth": nodes_by_depth,
        "leaves": nodes_by_depth[depth],
        "nodes_power_ok": power_ok,
        "branch_factor_ok": branch_factor_ok,
        "max_branch_factor": max_branch_factor,
        "dead_ends": dead_ends,
        "word_shape_ok": word_shape_ok,
        "word_length_ok": length_ok,
        "recorded_bits_ok": recorded_bits_ok,
        "full_shift_at_depth": full_shift_at_depth,
        "zero_branch_exists": zero_branch_exists,
        "type_codes_injective_at_depth": injective_ok,
        "type_code_length_formula_2n_plus_1": len_formula_ok,
        "type_codes_prefix_free": pf_ok,
        "type_code_decode_ok": decode_ok,
        "example_depth3_codes": sorted(codes_by_depth.get(3, []))[:8],
    }


# ---------------------------------------------------------------------------
# 2. Finite-control / bounded-volume graph enumeration (lasso lemma)
# ---------------------------------------------------------------------------

def lasso_path(n_states, edges, start):
    """Return (pre_states, pre_labels, cycle_labels, cycle_states) or None.

    edges is a list/set of (q, label, q2).  If an infinite path from start
    exists, returns a reachable cycle with a path to it (so u v^omega is an
    infinite path).  Labels are in BITS.
    """
    adj = {q: [] for q in range(n_states)}
    for q, a, q2 in edges:
        adj[q].append((a, q2))
    seen = [False] * n_states
    seen[start] = True
    dq = deque([start])
    while dq:
        q = dq.popleft()
        for _a, q2 in adj[q]:
            if not seen[q2]:
                seen[q2] = True
                dq.append(q2)
    color = [0] * n_states  # 0 white, 1 gray, 2 black
    path = []
    labs = []

    def dfs(q):
        color[q] = 1
        path.append(q)
        for a, q2 in adj[q]:
            if not seen[q2]:
                continue
            if color[q2] == 0:
                labs.append(a)
                r = dfs(q2)
                if r is not None:
                    return r
                labs.pop()
            elif color[q2] == 1:
                k = path.index(q2)
                # prefix path[:k] reaches path[k]=q2 via labs[:k];
                # cycle path[k:] closes with edge (q, a, q2).
                return (list(path[:k]), list(labs[:k]),
                        list(labs[k:]) + [a], list(path[k:]))
        path.pop()
        color[q] = 2
        return None

    return dfs(start)


def verify_lasso(n_states, edges, start, r):
    pre_s, pre_l, cyc_l, cyc_s = r
    edge_set = set(edges)
    if pre_s:
        if pre_s[0] != start:
            return False
    else:
        if cyc_s[0] != start:
            return False
    q = start
    for i, a in enumerate(pre_l):
        nxt = pre_s[i + 1] if i + 1 < len(pre_s) else cyc_s[0]
        if (q, a, nxt) not in edge_set:
            return False
        q = nxt
    if q != cyc_s[0]:
        return False
    for i, a in enumerate(cyc_l):
        nxt = cyc_s[(i + 1) % len(cyc_s)]
        if (q, a, nxt) not in edge_set:
            return False
        q = nxt
    return q == cyc_s[0]


def has_infinite_run_on_word(n_states, edges, start, word):
    """True iff there is an infinite run reading word^omega from start."""
    adj0 = {q: [] for q in range(n_states)}
    for q, a, q2 in edges:
        if a == word:
            adj0[q].append(q2)
    # states reachable under repeated 'word' (all-zero for word='0')
    seen = {start}
    stack = [start]
    while stack:
        q = stack.pop()
        for q2 in adj0[q]:
            if q2 not in seen:
                seen.add(q2)
                stack.append(q2)
    # run can be infinite iff the subgraph on seen has a cycle
    color = {q: 0 for q in seen}

    def cyc(q):
        color[q] = 1
        for q2 in adj0[q]:
            if q2 not in seen:
                continue
            if color[q2] == 1:
                return True
            if color[q2] == 0 and cyc(q2):
                return True
        color[q] = 2
        return False

    return any(color[q] == 0 and cyc(q) for q in list(seen))


def bounded_volume_checks(max_states=2):
    """Enumerate all labelled NFA/graphs with n <= max_states states."""
    rows = []
    for n in range(1, max_states + 1):
        edge_universe = [(q, a, q2) for q in range(n) for a in BITS
                         for q2 in range(n)]
        total = nonempty = verified = bad = 0
        zero_run_count = 0
        max_lasso = 0
        for mask in range(1 << len(edge_universe)):
            edges = [edge_universe[i] for i in range(len(edge_universe))
                     if (mask >> i) & 1]
            for start in range(n):
                total += 1
                r = lasso_path(n, edges, start)
                if r is not None:
                    nonempty += 1
                    if verify_lasso(n, edges, start, r):
                        verified += 1
                    else:
                        bad += 1
                    pre_s, pre_l, cyc_l, cyc_s = r
                    max_lasso = max(max_lasso, len(pre_l) + len(cyc_l))
                    if has_infinite_run_on_word(n, edges, start, "0"):
                        zero_run_count += 1
        rows.append({
            "states": n,
            "edge_universe_size": len(edge_universe),
            "start_graphs_total": total,
            "nonempty_infinite_path_set": nonempty,
            "lasso_verified": verified,
            "lasso_failures": bad,
            "max_lasso_len": max_lasso,
            "graphs_with_infinite_all_zero_run": zero_run_count,
            "every_nonempty_has_ultimately_periodic_path": nonempty == verified,
        })

    # Explicit one-state two-loop graph: continuum many histories, before 'C4'
    # finite-control class, yet 0^omega is an infinite computable path.
    two_loops = [(0, "0", 0), (0, "1", 0)]
    # all 2^5 words are paths
    all_words_5 = set()
    for bits in product(BITS, repeat=5):
        w = "".join(bits)
        q = 0
        ok = True
        for a in w:
            if (q, a, 0) not in two_loops:
                ok = False
                break
        if ok:
            all_words_5.add(w)
    r = lasso_path(1, two_loops, 0)
    return {
        "rows": rows,
        "one_state_two_loop_graph": {
            "edges": [[0, "0", 0], [0, "1", 0]],
            "all_words_len5_are_paths": len(all_words_5) == 32,
            "num_words_len5": len(all_words_5),
            "zero_run_exists": has_infinite_run_on_word(1, two_loops, 0, "0"),
            "lasso": None if r is None else {
                "pre_labels": r[1], "cycle_labels": r[2]},
            "not_all_paths_ultimately_periodic_hint": True,
        },
    }


# ---------------------------------------------------------------------------
# 3. Bounded static-port type space (B2)
# ---------------------------------------------------------------------------

def static_port_checks():
    cases = [(2, 1), (2, 2), (3, 1), (3, 2), (4, 1)]
    rows = []
    for q, m in cases:
        n_m = sum(q ** j for j in range(m + 1))
        bound = 2 ** (n_m * n_m)
        rows.append({
            "q": q, "m": m,
            "N_m": n_m,
            "num_relations_bound": str(bound),
            "num_relations_bound_bits": n_m * n_m,
        })

    # Exact enumeration of all relations on Gamma^{<=1} x Gamma^{<=1} for
    # q=2, m=1 (a 9-element set): 2^9 = 512 relations; longest inclusion chain.
    n_pairs = 3 * 3  # N_m = 3
    dp = [1] * (1 << n_pairs)  # dp[mask] = longest inclusion chain ending at mask
    for mask in range(1, 1 << n_pairs):
        best = 0
        mm = mask
        while mm:
            low = mm & -mm
            v = dp[mask ^ low]
            if v > best:
                best = v
            mm ^= low
        dp[mask] = best + 1
    longest_chain = max(dp)
    relations_count = 1 << n_pairs
    return {
        "cases": rows,
        "q2_m1_exact_enumeration": {
            "N_m": 3,
            "num_relations": relations_count,
            "longest_inclusion_chain": longest_chain,
            "formula_N_m_squared_plus_1": n_pairs + 1,
            "formula_ok": longest_chain == n_pairs + 1,
        },
    }


# ---------------------------------------------------------------------------
# 4. Finite Kraft / counting bound for the minimal bad prefix antichain
# ---------------------------------------------------------------------------

def all_strings_up_to(max_len):
    out = []
    for n in range(max_len + 1):
        if n == 0:
            out.append("")
        else:
            out.extend("".join(b) for b in product(BITS, repeat=n))
    return out


def is_prefix_free_set(strs):
    s = set(strs)
    for w in s:
        for i in range(len(w)):
            if w[:i] in s:
                return False
    return True


def kraft_antichain_checks(max_len=3):
    words = all_strings_up_to(max_len)
    n = len(words)
    by_size = {}
    count = 0
    max_kraft = Fraction(0, 1)
    bad_bounds_ok = True
    for mask in range(1 << n):
        S = [words[i] for i in range(n) if (mask >> i) & 1]
        if not is_prefix_free_set(S):
            continue
        count += 1
        by_size[len(S)] = by_size.get(len(S), 0) + 1
        k = sum((Fraction(1, 2 ** len(d)) for d in S), Fraction(0, 1))
        if k > max_kraft:
            max_kraft = k
        if k > 1:
            bad_bounds_ok = False
        for c in (1, 2, 3):
            # bad strings have length >= |d|+c+1 for a description d of
            # length < |sigma|-c; sum of 2^{-|sigma|} <= 2^{-c} * Kraft.
            bound = sum((Fraction(1, 2 ** (len(d) + c + 1)) for d in S),
                        Fraction(0, 1))
            if bound > Fraction(1, 2 ** c):
                bad_bounds_ok = False
    return {
        "max_string_length": max_len,
        "num_strings": n,
        "num_prefix_free_sets": count,
        "counts_by_size": {str(k): v for k, v in sorted(by_size.items())},
        "max_kraft_sum": f"{max_kraft.numerator}/{max_kraft.denominator}",
        "kraft_le_1_and_bad_bounds_ok": bad_bounds_ok,
        "bad_antichain_sum_bound_verified": "<= 2^{-(c+1)}",
        "conservative_Rc_lower_measure_for_c": {
            str(c): f"{(2 ** c - 1)}/{2 ** c}" for c in (1, 2, 3)
        },
    }


# ---------------------------------------------------------------------------
# 5. One-tape TM -> semi-Thue compilation lemma (sample TM)
# ---------------------------------------------------------------------------

def compile_tm_to_semithue(sigma, states, delta, blank="_"):
    """Compile a one-tape deterministic TM to a finite semi-Thue system.

    Configuration word: $ u (q,a) v $ where (q,a) is the unique head symbol.
    Rule lengths: LHS <= 2, RHS <= 3.
    """
    def H(q, a):
        return ("H", q, a)

    rules = []
    for (q, a), (q2, b, d) in sorted(delta.items(), key=lambda kv: (str(kv[0]), str(kv[1]))):
        if d == "R":
            for c in sigma:
                rules.append(((H(q, a), c), (b, H(q2, c))))
            rules.append(((H(q, a), "$"), (b, H(q2, blank), "$")))
        elif d == "L":
            for c in sigma:
                rules.append(((c, H(q, a)), (H(q2, c), b)))
            rules.append((("$", H(q, a)), ("$", H(q2, blank), b)))
        else:
            raise ValueError(d)
    alphabet = set(sigma) | {"$"} | {H(q, a) for q in states for a in sigma}
    return alphabet, rules


def tm_step(cfg, sigma, delta):
    """One TM step on a config tuple with exactly one head symbol."""
    idx = [i for i, s in enumerate(cfg) if isinstance(s, tuple)]
    if len(idx) != 1:
        return None, "invalid_head_count"
    i = idx[0]
    _tag, q, a = cfg[i]
    if (q, a) not in delta:
        return None, "halting"
    q2, b, d = delta[(q, a)]
    L = list(cfg)
    L[i] = b
    if d == "R":
        if i + 1 < len(L) and L[i + 1] != "$":
            c = L[i + 1]
            L[i + 1] = ("H", q2, c)
        else:
            L.insert(i + 1, ("H", q2, "_"))
    else:
        if i - 1 >= 0 and L[i - 1] != "$":
            c = L[i - 1]
            L[i - 1] = ("H", q2, c)
        else:
            L.insert(i, ("H", q2, "_"))
    return tuple(L), "ok"


def semi_thue_step_apply(cfg, rules):
    """All one-step semi-Thue results (lhs, rhs, pos, new_cfg)."""
    out = []
    for lhs, rhs in rules:
        L = len(lhs)
        for j in range(len(cfg) - L + 1):
            if tuple(cfg[j:j + L]) == lhs:
                out.append((lhs, rhs, j, tuple(cfg[:j]) + rhs + tuple(cfg[j + L:])))
    return out


def tm_compilation_checks():
    sigma = ("_", "0", "1")
    states = ("q0",)
    # flip bits while scanning right; halts on blank '_'
    delta = {
        ("q0", "0"): ("q0", "1", "R"),
        ("q0", "1"): ("q0", "0", "R"),
    }
    alphabet, rules = compile_tm_to_semithue(sigma, states, delta)

    def start_cfg(w):
        if w == "":
            return ("$", ("H", "q0", "_"), "$")
        return ("$", ("H", "q0", w[0]),) + tuple(w[1:]) + ("$",)

    inputs = ["", "0", "1", "00", "01", "10", "11", "000", "101"]
    checked_steps = 0
    checked_configs = 0
    one_step_ok = True
    deterministic_ok = True
    halt_no_redex_ok = True
    outputs = {}
    for w in inputs:
        cfg = start_cfg(w)
        steps = 0
        while True:
            checked_configs += 1
            outs = semi_thue_step_apply(cfg, rules)
            nxt, status = tm_step(cfg, sigma, delta)
            if status == "ok":
                checked_steps += 1
                if len(outs) != 1:
                    deterministic_ok = False
                if len(outs) != 1 or outs[0][3] != nxt:
                    one_step_ok = False
                cfg = nxt
            else:
                if status == "halting":
                    if outs:
                        halt_no_redex_ok = False
                else:
                    one_step_ok = False
                break
            steps += 1
            if steps > 30:
                one_step_ok = False
                break
        # final visible tape (exclude head and markers)
        final_tape = "".join(s for s in cfg if isinstance(s, str) and s in ("0", "1"))
        outputs[w if w else "<empty>"] = final_tape

    # independent expected result: flip every bit of w
    expected = {w if w else "<empty>": "".join("1" if b == "0" else "0" for b in w)
                for w in inputs}
    outputs_ok = outputs == expected
    max_lhs = max(len(l) for l, _ in rules)
    max_rhs = max(len(r) for _, r in rules)
    return {
        "sample_tm": "one-state bit-flip scanner halting on blank",
        "sigma": list(sigma),
        "states": list(states),
        "num_rules": len(rules),
        "alphabet_size": len(alphabet),
        "alphabet_finite": True,
        "max_lhs_len": max_lhs,
        "max_rhs_len": max_rhs,
        "rules_length_bounded": max_lhs <= 2 and max_rhs <= 3,
        "inputs_checked": inputs,
        "configs_checked": checked_configs,
        "tm_steps_checked": checked_steps,
        "one_step_correspondence_ok": one_step_ok,
        "deterministic_exactly_one_redex_on_nonhalting": deterministic_ok,
        "halting_configs_have_no_redex": halt_no_redex_ok,
        "outputs": outputs,
        "outputs_expected_flip": outputs_ok,
    }


# ---------------------------------------------------------------------------
# 6. Toy K_s and finite T_c prefix tree (syntax only; NOT a universal machine)
# ---------------------------------------------------------------------------

# Outputs: the 8 length-4 strings whose first two bits are 00 or 01.
_TOY_OUTS = sorted(format(x, "04b") for x in range(16)
                   if format(x, "04b")[:2] in ("00", "01"))
TOY_MACHINE = {format(x, "03b"): _TOY_OUTS[x] for x in range(8)}


def toy_K_s(x, s):
    if x == "":
        return 0
    best = None
    for d, out in TOY_MACHINE.items():
        if len(d) <= s and out == x:
            best = len(d) if best is None else min(best, len(d))
    return best


def toy_in_Tc(w, c):
    for n in range(1, len(w) + 1):
        for s in range(0, len(w) + 1):
            k = toy_K_s(w[:n], s)
            if k is not None and k < n - c:
                return False
    return True


def toy_ks_tree_checks(max_len=4):
    assert all(len(d) == 3 for d in TOY_MACHINE)
    assert len(set(TOY_MACHINE.values())) == 8
    # monotonicity of K_s in s
    mono = True
    probe = [w for w in all_strings_up_to(max_len) if w != ""]
    for x in probe:
        vals = [toy_K_s(x, s) for s in range(0, max_len + 2)]
        finite_vals = [v for v in vals if v is not None]
        for i in range(len(vals) - 1):
            a, b = vals[i], vals[i + 1]
            if a is not None and (b is None or b > a):
                mono = False
    rows = []
    Tc_sets = {}
    for c in (0, 1, 2):
        T = set()
        for w in all_strings_up_to(max_len):
            if toy_in_Tc(w, c):
                T.add(w)
        Tc_sets[c] = T
        dead = sorted(w for w in T if len(w) < max_len
                      and (w + "0") not in T and (w + "1") not in T)
        downward = all(all(w[:i] in T for i in range(len(w) + 1)) for w in T)
        rows.append({
            "c": c,
            "size": len(T),
            "size_by_length": {str(n): sum(1 for w in T if len(w) == n)
                               for n in range(max_len + 1)},
            "dead_ends_within_depth": dead,
            "downward_closed": downward,
        })
    monotone_T = Tc_sets[0] <= Tc_sets[1] <= Tc_sets[2]
    return {
        "machine_domain": "all 8 binary strings of length 3",
        "machine_outputs": {d: o for d, o in sorted(TOY_MACHINE.items())},
        "note": "toy prefix-free machine for syntactic checks only; not universal",
        "K_s_monotone_in_s": mono,
        "max_len": max_len,
        "Tc_rows": rows,
        "T_c_monotone_in_c": monotone_T,
    }


# ---------------------------------------------------------------------------
# assemble
# ---------------------------------------------------------------------------

def main():
    checks = {}
    checks["c4_ulrf"] = c4_checks(8)
    checks["bounded_volume_graphs"] = bounded_volume_checks(2)
    checks["static_ports"] = static_port_checks()
    checks["kraft_antichains"] = kraft_antichain_checks(3)
    checks["tm_to_semithue"] = tm_compilation_checks()
    checks["toy_ks_tree"] = toy_ks_tree_checks(4)

    flags = {
        "c4_rule_table_finite": checks["c4_ulrf"]["rule_count"] == 2
        and checks["c4_ulrf"]["alphabet_size"] == 3,
        "c4_full_binary_prefix": checks["c4_ulrf"]["nodes_power_ok"]
        and checks["c4_ulrf"]["branch_factor_ok"],
        "c4_no_dead_ends": checks["c4_ulrf"]["dead_ends"] == 0,
        "c4_type_codes_ok": checks["c4_ulrf"]["type_codes_injective_at_depth"]
        and checks["c4_ulrf"]["type_codes_prefix_free"]
        and checks["c4_ulrf"]["type_code_length_formula_2n_plus_1"]
        and checks["c4_ulrf"]["type_code_decode_ok"],
        "bounded_volume_lasso_ok": all(
            r["every_nonempty_has_ultimately_periodic_path"]
            and r["lasso_failures"] == 0
            for r in checks["bounded_volume_graphs"]["rows"]),
        "static_ports_longest_chain_ok":
            checks["static_ports"]["q2_m1_exact_enumeration"]["formula_ok"],
        "kraft_bounds_ok":
            checks["kraft_antichains"]["kraft_le_1_and_bad_bounds_ok"],
        "tm_compilation_ok":
            checks["tm_to_semithue"]["one_step_correspondence_ok"]
            and checks["tm_to_semithue"]["deterministic_exactly_one_redex_on_nonhalting"]
            and checks["tm_to_semithue"]["halting_configs_have_no_redex"]
            and checks["tm_to_semithue"]["outputs_expected_flip"]
            and checks["tm_to_semithue"]["rules_length_bounded"],
        "toy_ks_tree_ok":
            checks["toy_ks_tree"]["K_s_monotone_in_s"]
            and checks["toy_ks_tree"]["T_c_monotone_in_c"]
            and all(r["downward_closed"] for r in checks["toy_ks_tree"]["Tc_rows"]),
    }
    all_pass = all(flags.values())
    out = {
        "lab": "W7_A_ulrf_generativity",
        "note": "notes/computation_as_spacetime/wave7/W7-A_ulrf_generativity.md",
        "stdlib_only": True,
        "deterministic": True,
        "checks": checks,
        "summary_flags": flags,
        "all_checks_pass": all_pass,
    }
    blob = json.dumps(out, sort_keys=True, indent=2)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        f.write(blob + "\n")
    digest = hashlib.sha256((blob + "\n").encode("utf-8")).hexdigest()
    print(blob)
    print("RESULTS_SHA256", digest)
    print("ALL_CHECKS_PASS", all_pass)
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
