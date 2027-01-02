#!/usr/bin/env python3
"""W6-C -- Uniform-rule asymptotic geometry, binary erasure regimes and
repeated-fault hardening.

Wave-6, Computation as Spacetime.  Stdlib only, deterministic, exact integer /
Fraction arithmetic; running this file regenerates results.json beside it.

What is computed:
  (A) Exact binary erasure redundancy regimes for small/structured parameters:
      * construction and verification of shortened Hamming / extended Hamming
        codes giving exact integer-bit redundancy for f=2 and f=3;
      * explicit verification of the Z4 octacode -> Nordstrom-Robinson
        (16,256,6) code, its punctured (15,256,5) and shortened (14,64,6)
        codes; exact Hamming-bound checks showing r_nonlin(8,4)=7 and
        r_nonlin(8,5)=8;
      * integer Hamming / Gilbert-Varshamov / BCH+parity bounds for small n,f.
  (B) Repeated/adaptive per-epoch fault games on finite block gadgets:
      * exact reachability (BFS) for the T13-C/R14 rule f_rep on paths, cycles,
        stars and complete graphs for f=1,2,3 (extinction depth or survival);
      * exact one-step closure of the hardened threshold-2 rule h on K_{f+2}
        blocks with 0..f+2 inert connectors attached to distinct block vertices,
        for f=1,2,3.
  (C) Matched carrier blow-ups for f=3 (K5 blocks, Delta=5, rule h):
      * path / cycle / torus C4xC4 / heap binary tree / random 4-regular base
        skeletons on n=16 blocks; exact base metrics, blow-up constraints,
        diameter/ball volumes/anchor eccentricity, greedy doubling proxies, and
        a 12-epoch repeated adaptive-style attack campaign.

Finite claims are exact for the stated finite graphs/gadgets only; asymptotic
statements are proved analytically in the companion note and are NOT inferred
from finite windows.  No physical / quantum-gravity / curvature claim; low
diameter is not dimension; supplied graph metric is not derived from the rule.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
from collections import deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"

# Alphabet for the uniform rules
BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3
SYMBOLS = {0: "blank", 1: "inert", 2: "0", 3: "1"}
B = 2                      # bits per event (alphabet size 4)
DELTA_H = 5                # max degree for the hardened K5-block construction
F_HARD = 3                 # per-epoch repeated-fault budget used in carriers
BLOCK_SIZE = 5             # K5
N_BLOCKS = 16


# ---------------------------------------------------------------------------
# Small exact helpers
# ---------------------------------------------------------------------------

def ceil_log2(x: int) -> int:
    """Smallest k with 2^k >= x, for integer x >= 1."""
    if x <= 1:
        return 0
    return (x - 1).bit_length()


def v2_ball(m: int, t: int) -> int:
    """Binary Hamming ball volume sum_{i=0}^t C(m,i), exact integer."""
    if t < 0:
        return 0
    if t >= m:
        return 1 << m
    return sum(math.comb(m, i) for i in range(t + 1))


def gf2_rank(columns) -> int:
    """Rank over GF(2) of a list of integer column vectors."""
    basis = {}
    for col in columns:
        x = col
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


# ---------------------------------------------------------------------------
# (A) Binary erasure coding regimes -- exact constructions and integer bounds
# ---------------------------------------------------------------------------

def shortened_hamming_check(m: int) -> dict:
    """Parity-check columns 1..m of r-bit vectors, r=ceil(log2(m+1)).
    Nonzero distinct columns => minimum distance >= 3; rank r => redundancy r.
    """
    r = ceil_log2(m + 1)
    cols = list(range(1, m + 1))
    nonzero_distinct = all(c != 0 for c in cols) and len(set(cols)) == m
    rank = gf2_rank(cols)
    return {
        "m": m,
        "r": r,
        "dimension": m - rank,
        "size_power_of_two": m - rank,
        "rank": rank,
        "columns_nonzero_distinct": nonzero_distinct,
        "distance_at_least_3": nonzero_distinct,
        "matches_floor_log2_formula": (m - rank) == (m - ceil_log2(m + 1)),
        "columns": cols,
    }


def extended_hamming_size_check(m: int) -> dict:
    """Length m, distance >=4: parity extension of length m-1 Hamming code.
    Uses A_2(m,4)=A_2(m-1,3), proved in the note; here checks the code
    parameters implied by the construction.
    """
    L = m - 1
    r = ceil_log2(L + 1)          # = ceil(log2 m)
    rank = gf2_rank(list(range(1, L + 1)))
    dim = L - rank
    return {
        "m": m,
        "parity_extended_from_length": L,
        "redundancy_r": r,
        "dimension": dim,
        "size_power_of_two": dim,
        "matches_formula_m_minus_1_minus_ceil_log2_m": dim == m - 1 - ceil_log2(m),
    }


def enumerate_hamming_7_4_3():
    """Exhaustively enumerate the [7,4,3] Hamming code and its [8,4,4]
    parity extension, checking sizes and minimum distances exactly."""
    # parity check columns 1..7 in 3 bits
    cols = list(range(1, 8))

    def syndrome(v):
        s = 0
        for i in range(7):
            if (v >> i) & 1:
                s ^= cols[i]
        return s

    words = [v for v in range(1 << 7) if syndrome(v) == 0]
    min_d = min((x ^ y).bit_count() for x, y in itertools.combinations(words, 2))
    ext = [v | ((v.bit_count() & 1) << 7) for v in words]
    min_d_ext = min((x ^ y).bit_count() for x, y in itertools.combinations(ext, 2))
    return {
        "hamming_7_4_3_size": len(words),
        "hamming_7_4_3_min_distance": min_d,
        "extended_8_4_4_size": len(ext),
        "extended_8_4_4_min_distance": min_d_ext,
    }


def octacode_gray_words():
    """Octacode over Z4 (generator matrix from Error Correction Zoo Octacode)
    and its binary Gray-map image (Nordstrom-Robinson (16,256,6))."""
    G = [
        [1, 1, 2, 1, 3, 0, 0, 0],
        [1, 0, 1, 2, 1, 3, 0, 0],
        [1, 0, 0, 1, 2, 1, 3, 0],
        [1, 0, 0, 0, 1, 2, 1, 3],
    ]
    phi = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}

    def bin_to_int(bits):
        w = 0
        for bit in bits:
            w = (w << 1) | bit
        return w

    words_int = []
    words_tuple = []
    for coeffs in itertools.product(range(4), repeat=4):
        z = [0] * 8
        for c, row in zip(coeffs, G):
            for j in range(8):
                z[j] = (z[j] + c * row[j]) % 4
        bits = []
        for val in z:
            a, b = phi[val % 4]
            bits.extend((a, b))
        words_tuple.append(tuple(bits))
        words_int.append(bin_to_int(bits))
    return words_int, words_tuple


def code_min_distance(words_int):
    mind = None
    for x, y in itertools.combinations(words_int, 2):
        d = (x ^ y).bit_count()
        if mind is None or d < mind:
            mind = d
    return mind


def coding_section() -> dict:
    # -- Hamming / extended Hamming parameter checks ------------------------
    short_checks = [shortened_hamming_check(m) for m in range(1, 17)]
    all_short_ok = all(
        c["columns_nonzero_distinct"] and c["distance_at_least_3"]
        and c["matches_floor_log2_formula"] and c["rank"] == c["r"]
        for c in short_checks
    )
    ext_checks = [extended_hamming_size_check(m) for m in range(2, 17)]
    all_ext_ok = all(c["matches_formula_m_minus_1_minus_ceil_log2_m"] for c in ext_checks)
    hamming_enum = enumerate_hamming_7_4_3()

    # -- Octacode -> Nordstrom-Robinson ------------------------------------
    nr_int, nr_tuple = octacode_gray_words()
    nr_set = set(nr_int)
    nr_unique = len(nr_set)
    nr_d = code_min_distance(nr_int)
    # nonlinear witness: find a pair whose XOR is absent
    nonlinear_witness = None
    for i in range(nr_unique):
        for j in range(i + 1, nr_unique):
            x, y = nr_int[i], nr_int[j]
            z = x ^ y
            if z not in nr_set:
                nonlinear_witness = {
                    "x": format(x, "016b"),
                    "y": format(y, "016b"),
                    "x_xor_y": format(z, "016b"),
                    "xor_in_code": False,
                }
                break
        if nonlinear_witness is not None:
            break
    # punctured length 15: delete first coordinate
    punct_int = []
    for w in nr_tuple:
        val = 0
        for b in w[1:]:
            val = (val << 1) | b
        punct_int.append(val)
    punct_d = code_min_distance(punct_int)
    punct_unique = len(set(punct_int))
    # shortened once: coord 0 == 0, delete coord 0 -> (15,128,6)
    short1 = []
    for w in nr_tuple:
        if w[0] == 0:
            val = 0
            for b in w[1:]:
                val = (val << 1) | b
            short1.append(val)
    short1_d = code_min_distance(short1)
    # shortened twice: coords 0,1 == 0, delete both -> (14,64,6)
    short2 = []
    for w in nr_tuple:
        if w[0] == 0 and w[1] == 0:
            val = 0
            for b in w[2:]:
                val = (val << 1) | b
            short2.append(val)
    short2_d = code_min_distance(short2)

    # -- Hamming-bound exclusions for the finite r_nonlin exact values ------
    # f=4 (d=5): Hamming bound radius 2 for every m<=14.
    hamming_f4_max = {"m": None, "max_codewords_bound": 0}
    for m in range(1, 15):
        bound = (1 << m) // v2_ball(m, 2)
        if bound > hamming_f4_max["max_codewords_bound"]:
            hamming_f4_max = {"m": m, "max_codewords_bound": bound}
    # f=5 (d=6): parity relation A_2(m,6)=A_2(m-1,5); for m<=15 the
    # length-(m-1) radius-2 Hamming bound is at most the m=14 d=5 value.
    hamming_f5_max = {"m": None, "max_codewords_bound": 0}
    for m in range(2, 16):
        length = m - 1
        bound = (1 << length) // v2_ball(length, 2)
        if bound > hamming_f5_max["max_codewords_bound"]:
            hamming_f5_max = {"m": m, "max_codewords_bound": bound}
    finite_regime = {
        "f": 4, "n_bits": 8,
        "nonlinear_min_m": 15, "nonlinear_redundancy": 7,
        "witness": "punctured Nordstrom-Robinson (15,256,5)",
        "hamming_bound_blocks_m_le_14": hamming_f4_max,
        "linear_redundancy_cited": 8,
        "linear_citation": "codetables.de queries [15,8] max d=4, [16,8] exact d=5",
    }
    finite_regime_f5 = {
        "f": 5, "n_bits": 8,
        "nonlinear_min_m": 16, "nonlinear_redundancy": 8,
        "witness": "Nordstrom-Robinson (16,256,6)",
        "hamming_bound_blocks_m_le_15_via_parity": hamming_f5_max,
        "linear_redundancy_cited": 9,
        "linear_citation": "codetables.de queries [16,8] max d=5, [17,8] exact d=6",
    }

    # -- exact f=1,2,3 redundancy formulas ----------------------------------
    def exact_f2(n):
        r = 0
        while n > (1 << r) - 1 - r:
            r += 1
        return r

    def exact_f3(n):
        return 1 + exact_f2(n)

    exact_rows = []
    checks_exact = True
    for n in range(1, 65):
        r2 = exact_f2(n)
        r3 = exact_f3(n)
        # independently check the equivalent inequalities
        ok2 = (n <= (1 << r2) - 1 - r2) and all(n > (1 << r) - 1 - r for r in range(r2))
        ok3 = (n <= (1 << (r3 - 1)) - r3) and all(
            n > (1 << (r - 1)) - r for r in range(1, r3)
        )
        if not (ok2 and ok3):
            checks_exact = False
        if n in (1, 2, 3, 4, 8, 16, 32, 64):
            exact_rows.append({"n": n, "r_f2_exact": r2, "r_f3_exact": r3})

    # -- integer lower/upper bounds table for n in {8,16,32,64}, f=1..6 ----
    def r_hamming_lower(n, f):
        t = f // 2
        if t == 0:
            return 0
        r = 0
        while v2_ball(n + r, t) > (1 << r):
            r += 1
        return r

    def r_gv_upper(n, f):
        r = 0
        while v2_ball(n + r, f) > (1 << r):
            r += 1
        return r

    def bch_even_upper(n, t):
        if t == 0:
            return 0, None
        k = max(3, ceil_log2(n + 1))
        while True:
            if t < (1 << (k - 1)) and (1 << k) - 1 >= n + k * t:
                return k * t, k
            k += 1

    def r_bch_parity_upper(n, f):
        if f == 0:
            return 0
        if f == 1:
            return 1
        if f % 2 == 0:
            r, _ = bch_even_upper(n, f // 2)
            return r
        r, _ = bch_even_upper(n, (f - 1) // 2)
        return 1 + r

    bound_rows = []
    bound_rows_ok = True
    for n in (8, 16, 32, 64):
        for f in range(1, 7):
            lower_ham = r_hamming_lower(n, f)
            lower = max(f, lower_ham)
            upper_bch = r_bch_parity_upper(n, f)
            upper_gv = r_gv_upper(n, f)
            upper = min(upper_bch, upper_gv)
            exact = None
            if f == 1:
                exact = 1
            elif f == 2:
                exact = exact_f2(n)
            elif f == 3:
                exact = exact_f3(n)
            consistent = lower <= upper if exact is None else (lower <= exact <= upper)
            if not consistent:
                bound_rows_ok = False
            bound_rows.append({
                "n": n, "f": f,
                "singleton_lower": f,
                "hamming_lower": lower_ham,
                "max_lower": lower,
                "bch_parity_upper": upper_bch,
                "gv_upper": upper_gv,
                "best_upper": upper,
                "exact": exact,
                "consistent": consistent,
            })

    # -- raw size nonlinear-vs-linear examples without integer-bit gain -----
    # A_2(9,4)=20 (Brouwer table), linear max 16; floor log2 both = 4.
    raw_size_examples = {
        "A2_9_4_exact": 20,
        "linear_max_9_4": 16,
        "floor_log2_both": 4,
        "A2_8_3_equals_A2_9_4_by_parity": 20,
        "source": "Brouwer general binary code table (aeb.win.tue.nl/codes/binary-1.html)",
    }

    return {
        "shortened_hamming_checks": short_checks,
        "all_shortened_hamming_ok": all_short_ok,
        "extended_hamming_checks": ext_checks,
        "all_extended_hamming_ok": all_ext_ok,
        "hamming_7_4_3_enumeration": hamming_enum,
        "nordstrom_robinson_from_octacode": {
            "size": nr_unique,
            "min_distance": nr_d,
            "nonlinear_witness": nonlinear_witness,
            "punctured_15_256_5": {"size": punct_unique, "min_distance": punct_d},
            "shortened_15_128_6": {"size": len(set(short1)), "min_distance": short1_d},
            "shortened_14_64_6": {"size": len(set(short2)), "min_distance": short2_d},
        },
        "finite_nonlinear_bit_advantage": [finite_regime, finite_regime_f5],
        "exact_f2_f3_rows": exact_rows,
        "exact_formula_checks_all_ok": checks_exact,
        "bound_table": bound_rows,
        "bound_table_consistent": bound_rows_ok,
        "raw_size_examples": raw_size_examples,
    }


# ---------------------------------------------------------------------------
# (B) The two uniform rules and repeated-fault state-space analysis
# ---------------------------------------------------------------------------

def rule_frep(self_state: int, nbs) -> int:
    """T13-C/R14 corrected rule f_rep:
    bits persist; pre-existing INERT never copies; a blank copies majority of
    bit-valued neighbours (ties -> 0), and a blank with no bit neighbour stays
    blank."""
    if self_state in (BIT0, BIT1):
        return self_state
    if self_state == INERT:
        return INERT
    zeros = sum(1 for s in nbs if s == BIT0)
    ones = sum(1 for s in nbs if s == BIT1)
    if zeros + ones == 0:
        return BLANK
    return BIT1 if ones > zeros else BIT0


def rule_h(self_state: int, nbs) -> int:
    """Hardened threshold-2 rule h (independent of f):
    bits persist; INERT never copies; a blank with >=2 bit-valued neighbours
    copies their majority (ties -> 0), otherwise becomes INERT.  The threshold
    2 prevents a single block bit from creating permanent carrier bits in
    inert connector cells."""
    if self_state in (BIT0, BIT1):
        return self_state
    if self_state == INERT:
        return INERT
    zeros = sum(1 for s in nbs if s == BIT0)
    ones = sum(1 for s in nbs if s == BIT1)
    if zeros + ones >= 2:
        return BIT1 if ones > zeros else BIT0
    return INERT


def rule_truth_and_symmetry(rule, delta: int, name: str) -> dict:
    rows = []
    table = {}
    for self_state in range(4):
        for nb in itertools.product(range(4), repeat=delta):
            out = rule(self_state, nb)
            table[(self_state, nb)] = out
            rows.append(f"{self_state}|{','.join(map(str, nb))}={out}")
    perms = list(itertools.permutations(range(delta)))
    symmetric = True
    for self_state in range(4):
        for nb in itertools.product(range(4), repeat=delta):
            out = table[(self_state, nb)]
            for perm in perms:
                p = tuple(nb[i] for i in perm)
                if table[(self_state, p)] != out:
                    symmetric = False
                    break
            if not symmetric:
                break
        if not symmetric:
            break
    bits_persist = all(
        rule(b, nb) == b for b in (BIT0, BIT1)
        for nb in itertools.product(range(4), repeat=delta)
    )
    inert_never_copies = all(
        rule(INERT, nb) == INERT
        for nb in itertools.product(range(4), repeat=delta)
    )
    h = hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()
    return {
        "name": name,
        "alphabet_size": 4,
        "bits_per_event": B,
        "arity": delta + 1,
        "truth_table_entries": len(table),
        "truth_table_sha256": h,
        "symmetric_in_neighbour_slots": symmetric,
        "bits_persist_lemma": bits_persist,
        "inert_never_copies_lemma": inert_never_copies,
    }


def make_adj(m: int, edges) -> list:
    adj = [set() for _ in range(m)]
    for a, b in edges:
        if a == b:
            raise ValueError("self loop")
        adj[a].add(b)
        adj[b].add(a)
    return [sorted(s) for s in adj]


def path_graph(m):
    return make_adj(m, [(i, i + 1) for i in range(m - 1)])


def cycle_graph(m):
    return make_adj(m, [(i, (i + 1) % m) for i in range(m)])


def star_graph(m):
    return make_adj(m, [(0, i) for i in range(1, m)])


def complete_graph(m):
    return make_adj(m, [(i, j) for i in range(m) for j in range(i + 1, m)])


def apply_step(state, deleted, adj, rule):
    """Delete events in `deleted` (state -> BLANK at this layer), then update
    synchronously with `rule` on the closed neighbourhood."""
    s = list(state)
    for i in deleted:
        s[i] = BLANK
    return tuple(rule(s[i], [s[j] for j in adj[i]]) for i in range(len(s)))


def deletion_actions(m: int, f: int):
    acts = []
    for k in range(0, min(f, m) + 1):
        acts.extend(itertools.combinations(range(m), k))
    return acts


def analyze_gadget(adj, f: int, rule, name: str, max_states: int = 200000):
    """Exact BFS over pre-attack layer states.  A state dies when it has no
    bit-valued cell (for f_rep blank with no bit stays blank; for a block with
    no bits the all-blank state is absorbing).  Returns shortest extinction
    depth (or None if no extinction state is reachable) and reachable count."""
    m = len(adj)
    start = tuple([BIT1] * m)
    actions = deletion_actions(m, f)
    # If start itself has no bits, depth 0.
    if all(v not in (BIT0, BIT1) for v in start):
        return {"gadget": name, "m": m, "f": f, "extinction_depth": 0,
                "reachable_states": 1, "truncated": False, "witness": []}
    seen = {start: 0}
    parent = {start: None}
    dq = deque([start])
    while dq:
        st = dq.popleft()
        d = seen[st]
        for D in actions:
            ns = apply_step(st, D, adj, rule)
            if all(v not in (BIT0, BIT1) for v in ns):
                # reconstruct
                seq = []
                cur = st
                while parent[cur] is not None:
                    prev, act = parent[cur]
                    seq.append((list(act), list(cur)))
                    cur = prev
                seq.reverse()
                seq.append((list(D), list(st)))
                return {
                    "gadget": name, "m": m, "f": f,
                    "extinction_depth": d + 1,
                    "reachable_states": len(seen),
                    "truncated": False,
                    "witness_attacks": [s[0] for s in seq],
                    "witness_pre_attack_states": [s[1] for s in seq],
                    "all_blank_state": list(ns),
                }
            if ns not in seen:
                if len(seen) >= max_states:
                    return {
                        "gadget": name, "m": m, "f": f,
                        "extinction_depth": None,
                        "reachable_states": len(seen),
                        "truncated": True,
                        "witness_attacks": [],
                    }
                seen[ns] = d + 1
                parent[ns] = (st, D)
                dq.append(ns)
    return {
        "gadget": name, "m": m, "f": f,
        "extinction_depth": None,
        "reachable_states": len(seen),
        "truncated": False,
        "witness_attacks": [],
    }


def hardened_block_check(f: int, n_connectors: int) -> dict:
    """One-step closure of rule h on a K_{f+2} block with n_connectors inert
    vertices attached to distinct block vertices (each connector has at most
    one block neighbour).  Checks every deletion set of size <= f from the
    pristine state (block uniform bit1, connectors INERT) returns pristine."""
    k = f + 2
    m = k + n_connectors
    edges = [(i, j) for i in range(k) for j in range(i + 1, k)]
    for idx in range(n_connectors):
        edges.append((idx, k + idx))
    adj = make_adj(m, edges)
    start = tuple([BIT1] * k + [INERT] * n_connectors)
    actions = deletion_actions(m, f)
    bad = 0
    example_bad = None
    for D in actions:
        ns = apply_step(start, D, adj, rule_h)
        if ns != start:
            bad += 1
            if example_bad is None:
                example_bad = {"deleted": list(D), "next": list(ns)}
    return {
        "f": f,
        "block": f"K_{k}",
        "n_connectors": n_connectors,
        "vertices": m,
        "deletion_actions_checked": len(actions),
        "bad_transitions": bad,
        "example_bad": example_bad,
        "pristine_one_step_closed": bad == 0,
        "max_degree": max(len(a) for a in adj),
    }


def repeated_fault_section() -> dict:
    gadgets = [
        ("P4", path_graph(4)),
        ("P5", path_graph(5)),
        ("P6", path_graph(6)),
        ("C4", cycle_graph(4)),
        ("C5", cycle_graph(5)),
        ("C6", cycle_graph(6)),
        ("C7", cycle_graph(7)),
        ("Star5", star_graph(5)),
        ("K4", complete_graph(4)),
        ("K5", complete_graph(5)),
    ]
    frep_results = []
    for name, adj in gadgets:
        for f in (1, 2, 3):
            res = analyze_gadget(adj, f, rule_frep, name)
            res["rule"] = "f_rep"
            frep_results.append(res)
    hardened_results = []
    for f in (1, 2, 3):
        for n_conn in range(0, f + 3):
            hardened_results.append(hardened_block_check(f, n_conn))

    # Compact summary maps for convenience
    frep_summary = {}
    for r in frep_results:
        frep_summary.setdefault(r["gadget"], {})[str(r["f"])] = r["extinction_depth"]
    hardened_summary = {}
    for r in hardened_results:
        hardened_summary.setdefault(str(r["f"]), {})[str(r["n_connectors"])] = r["bad_transitions"]

    return {
        "frep_results": frep_results,
        "frep_extinction_depth_summary": frep_summary,
        "hardened_one_step_closure": hardened_results,
        "hardened_bad_transition_summary": hardened_summary,
        "all_hardened_closed": all(r["pristine_one_step_closed"] for r in hardened_results),
    }


# ---------------------------------------------------------------------------
# (C) Matched carrier blow-ups and metrics
# ---------------------------------------------------------------------------

def torus_graph(L: int):
    return make_adj(L * L, [
        (r * L + c, ((r + dr) % L) * L + (c + dc) % L)
        for r in range(L) for c in range(L)
        for dr, dc in ((1, 0), (0, 1))
        if (r * L + c) != (((r + dr) % L) * L + (c + dc) % L)
    ])


def heap_tree_graph(n: int):
    return make_adj(n, [(i, (i - 1) // 2) for i in range(1, n)])


def random_regular_graph(n: int, d: int, seed_start: int):
    """Deterministic rejection-sampling configuration model; returns adj,seed."""
    for s in range(seed_start, seed_start + 5000):
        rng = random.Random(s)
        stubs = [v for v in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b:
                ok = False
                break
            e = (min(a, b), max(a, b))
            if e in edges:
                ok = False
                break
            edges.add(e)
        if not ok:
            continue
        adj = make_adj(n, sorted(edges))
        if any(len(x) != d for x in adj):
            continue
        # connectivity
        seen = {0}
        dq = deque([0])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    dq.append(v)
        if len(seen) == n:
            return adj, s
    raise RuntimeError("no random regular graph found")


def edges_from_adj(adj):
    return sorted({(min(u, v), max(u, v))
                   for u in range(len(adj)) for v in adj[u] if u != v})


def blowup_carrier(base_adj, block_size: int = BLOCK_SIZE):
    """Replace each base vertex by K_block_size; replace each base edge by a
    length-3 path through two inert connector vertices, using a distinct block
    vertex (port) for every incident base edge."""
    n = len(base_adj)
    k = block_size
    adj = []
    blocks = []
    for _ in range(n):
        verts = list(range(len(adj), len(adj) + k))
        for _v in verts:
            adj.append([])
        for a in range(k):
            for b in range(a + 1, k):
                adj[verts[a]].append(verts[b])
                adj[verts[b]].append(verts[a])
        blocks.append(verts)
    used = [0] * n
    connectors = []
    base_edges = edges_from_adj(base_adj)
    if any(len(base_adj[i]) > k for i in range(n)):
        raise ValueError("base degree exceeds block size")
    for i, j in base_edges:
        if used[i] >= k or used[j] >= k:
            raise ValueError("port budget exceeded")
        pi = blocks[i][used[i]]
        pj = blocks[j][used[j]]
        used[i] += 1
        used[j] += 1
        w1 = len(adj)
        adj.append([])
        w2 = len(adj)
        adj.append([])
        connectors.extend([w1, w2])
        for a, b in ((pi, w1), (w1, w2), (w2, pj)):
            adj[a].append(b)
            adj[b].append(a)
    adj = [sorted(set(x)) for x in adj]
    return adj, blocks, connectors


def bfs_distances(adj, s: int):
    d = [-1] * len(adj)
    d[s] = 0
    dq = deque([s])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                dq.append(v)
    return d


def all_pairs_distances(adj):
    return [bfs_distances(adj, s) for s in range(len(adj))]


def graph_diameter(adj):
    return max(max(row) for row in all_pairs_distances(adj))


def ball_sizes_mean(adj, r: int) -> Fraction:
    D = all_pairs_distances(adj)
    total = sum(sum(1 for x in row if x <= r) for row in D)
    return Fraction(total, len(adj))


def balanced_separator_exact_small(adj, beta=(2, 3), max_k=6):
    """Exact minimum balanced vertex separator for small n (searches k<=max_k)."""
    n = len(adj)

    def components_ok(removed):
        seen = set(removed)
        for s in range(n):
            if s in seen:
                continue
            seen.add(s)
            dq = deque([s])
            sz = 0
            while dq:
                u = dq.popleft()
                sz += 1
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        dq.append(v)
            if sz * beta[1] > beta[0] * n:
                return False
        return True

    for k in range(0, min(max_k, n) + 1):
        for rem in itertools.combinations(range(n), k):
            if components_ok(set(rem)):
                return {"found": True, "min_k": k, "witness": list(rem),
                        "search_complete_up_to": max_k, "exact": True}
    return {"found": False, "min_k_gt": max_k, "witness": None,
            "search_complete_up_to": max_k, "exact": False}


def exact_doubling_s1_small(adj):
    """Exact doubling number at scale 1: max over centers x of the minimum
    number of radius-1 balls covering B(x,2).  Exact for n<=16 by subset search."""
    n = len(adj)
    D = all_pairs_distances(adj)
    ball_masks = []
    for c in range(n):
        mask = 0
        for v in range(n):
            if D[c][v] <= 1:
                mask |= 1 << v
        ball_masks.append(mask)
    worst = 0
    worst_center = None
    for x in range(n):
        target = 0
        for v in range(n):
            if D[x][v] <= 2:
                target |= 1 << v
        found = None
        for k in range(1, n + 1):
            for comb_ in itertools.combinations(range(n), k):
                m = 0
                for c in comb_:
                    m |= ball_masks[c]
                if (m & target) == target:
                    found = k
                    break
            if found is not None:
                break
        if found is None:
            found = n
        if found > worst:
            worst = found
            worst_center = x
    return {"exact_doubling_s1": worst, "worst_center": worst_center}


def greedy_doubling_bounds(adj):
    """Greedy upper and greedy-packing lower on the scale-1 doubling number
    (cover B(x,2) by radius-1 balls); maximum over centers x.  Upper/lower are
    bounds, not exact, for the larger blow-up graphs."""
    n = len(adj)
    D = all_pairs_distances(adj)
    ball_masks = []
    for c in range(n):
        mask = 0
        for v in range(n):
            if D[c][v] <= 1:
                mask |= 1 << v
        ball_masks.append(mask)
    worst_upper = 0
    worst_lower = 0
    for x in range(n):
        target = 0
        target_vertices = []
        for v in range(n):
            if D[x][v] <= 2:
                target |= 1 << v
                target_vertices.append(v)
        # greedy set cover upper bound
        uncovered = target
        cnt = 0
        while uncovered:
            best_gain = 0
            best_c = None
            for c in range(n):
                gain = (ball_masks[c] & uncovered).bit_count()
                if gain > best_gain:
                    best_gain = gain
                    best_c = c
            if best_gain == 0:
                break
            uncovered &= ~ball_masks[best_c]
            cnt += 1
        worst_upper = max(worst_upper, cnt)
        # greedy packing lower bound: points pairwise distance > 2
        rem = set(target_vertices)
        pack = 0
        while rem:
            v = min(rem)
            pack += 1
            rem = {u for u in rem if D[v][u] > 2}
        worst_lower = max(worst_lower, pack)
    return {"doubling_greedy_upper": worst_upper,
            "doubling_packing_lower": worst_lower}


def verify_blowup(adj, blocks, connectors):
    k = len(blocks[0])
    n = len(blocks)
    block_set = set()
    for b in blocks:
        block_set.update(b)
    connector_set = set(connectors)
    max_degree = max(len(a) for a in adj)
    # each block is complete
    block_complete = all(
        all(v in adj[u] for v in blocks[i] if v != u)
        for i in range(n) for u in blocks[i]
    )
    # external degree of block vertices <= 1; connector block-neighbour <=1
    block_ext_ok = True
    for b in blocks:
        for v in b:
            ext = [u for u in adj[v] if u not in block_set]
            if len(ext) > 1:
                block_ext_ok = False
    connector_ok = True
    for w in connectors:
        nb_block = [u for u in adj[w] if u in block_set]
        if len(nb_block) > 1:
            connector_ok = False
    # blocks pairwise distance >= 3
    min_block_distance = 10 ** 9
    for i in range(n):
        # multi-source BFS from all vertices of block i
        d = [-1] * len(adj)
        dq = deque()
        for v in blocks[i]:
            d[v] = 0
            dq.append(v)
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if d[v] < 0:
                    d[v] = d[u] + 1
                    dq.append(v)
        for j in range(i + 1, n):
            md = min(d[v] for v in blocks[j])
            if md < min_block_distance:
                min_block_distance = md
    # connected
    seen = {0}
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                dq.append(v)
    return {
        "block_size": k,
        "n_blocks": n,
        "N": len(adj),
        "edges": len(edges_from_adj(adj)),
        "max_degree": max_degree,
        "block_is_complete_K": block_complete,
        "block_vertex_external_degree_le_1": block_ext_ok,
        "connector_adjacent_to_at_most_one_block_vertex": connector_ok,
        "min_block_distance": min_block_distance,
        "blocks_pairwise_distance_ge_3": min_block_distance >= 3,
        "connected": len(seen) == len(adj),
    }


def simulate_repeated_campaign(adj, blocks, connectors, f: int, T: int):
    """Deterministic repeated per-epoch deletion campaign with budget f.
    State convention: at each epoch delete <=f events (set to BLANK), update by
    rule_h; verify (i) at the attacked layer each block still has >=2 correct
    bit cells and no wrong bit, (ii) after update every block is uniform and
    every connector is INERT."""
    n = len(blocks)
    bits = [i % 2 for i in range(n)]  # alternating 0/1 record
    state = [INERT] * len(adj)
    for i, b in enumerate(blocks):
        for v in b:
            state[v] = BIT0 if bits[i] == 0 else BIT1
    b0 = tuple(state)
    attacks_used = []
    epoch_log = []
    ok_all = True
    for t in range(T):
        # build attack set
        attack = []
        target_block = t % n
        variant = t % 4
        if variant == 0:
            attack = list(blocks[target_block][:min(f, len(blocks[target_block]))])
        elif variant == 1:
            attack = list(blocks[(target_block + 1) % n][:max(0, f - 1)])
            # add external neighbours (connectors) of the block if available
            ext = sorted({u for v in blocks[(target_block + 1) % n]
                          for u in adj[v] if u not in set(blocks[(target_block + 1) % n])})
            if ext and len(attack) < f:
                attack.append(ext[0])
        elif variant == 2:
            attack = list(connectors[:min(f, len(connectors))])
        else:
            for off in range(3):
                b = blocks[(target_block + off) % n]
                attack.append(b[0])
            attack = attack[:f]
        attack = sorted(set(attack))[:f]
        attacks_used.append(attack)
        # attacked layer: check decode from surviving block cells
        attacked_state = list(state)
        for v in attack:
            attacked_state[v] = BLANK
        decoded_ok = True
        for i, b in enumerate(blocks):
            vals = [attacked_state[v] for v in b if attacked_state[v] in (BIT0, BIT1)]
            want = BIT0 if bits[i] == 0 else BIT1
            if len(vals) < 2 or any(x != want for x in vals):
                decoded_ok = False
        # update
        state = [rule_h(attacked_state[i], [attacked_state[j] for j in adj[i]])
                 for i in range(len(adj))]
        # pristine check
        restored = (tuple(state) == b0)
        epoch_log.append({"epoch": t, "attack": attack, "decoded_at_attack_layer": decoded_ok,
                          "restored_pristine_after_update": restored})
        if not (decoded_ok and restored):
            ok_all = False
    return {
        "T_epochs": T,
        "f": f,
        "bits": bits,
        "attacks": attacks_used,
        "all_epochs_ok": ok_all,
        "epoch_log": epoch_log,
    }


def carrier_section() -> dict:
    base_families = {
        "path16": path_graph(16),
        "cycle16": cycle_graph(16),
        "torus4x4": torus_graph(4),
        "heap_tree16": heap_tree_graph(16),
    }
    rand_adj, rand_seed = random_regular_graph(16, 4, 20260101)
    base_families["random4_16"] = rand_adj

    carriers = {}
    for name, base in base_families.items():
        base_edges = edges_from_adj(base)
        base_metrics = {
            "N": len(base),
            "edges": len(base_edges),
            "degrees_sorted": sorted(len(x) for x in base),
            "diameter": graph_diameter(base),
            "mean_ball_r1": str(ball_sizes_mean(base, 1)),
            "mean_ball_r2": str(ball_sizes_mean(base, 2)),
            "balanced_separator_beta_2_3": balanced_separator_exact_small(base),
            "doubling_s1": exact_doubling_s1_small(base),
            "edges_list": [list(e) for e in base_edges],
        }
        if name == "random4_16":
            base_metrics["deterministic_seed"] = rand_seed
            base_metrics["adjacency_sha256"] = hashlib.sha256(
                json.dumps(base_edges).encode()).hexdigest()

        adj, blocks, connectors = blowup_carrier(base, BLOCK_SIZE)
        constraints = verify_blowup(adj, blocks, connectors)
        D = all_pairs_distances(adj)
        N = len(adj)
        diam = max(max(row) for row in D)
        anchor = blocks[0][0]
        ecc_anchor = max(D[anchor])
        ecc_anchor_to_blocks = max(
            max(D[anchor][v] for v in b) for b in blocks
        )
        mean1 = ball_sizes_mean(adj, 1)
        mean2 = ball_sizes_mean(adj, 2)
        doubl = greedy_doubling_bounds(adj)
        campaign = simulate_repeated_campaign(adj, blocks, connectors, F_HARD, 12)

        # T13-B1/B2 necessary checks at n=N_BLOCKS, f=F_HARD
        n_bits = len(blocks)
        r_need = 0
        # exact r_2(n,3) formula: 1 + min r with n <= 2^r -1 - r
        tmp = 0
        while n_bits > (1 << tmp) - 1 - tmp:
            tmp += 1
        r_need = 1 + tmp
        m_singleton_required = n_bits + r_need
        degree_bound_radius = 0
        while (DELTA_H + 1) ** degree_bound_radius < m_singleton_required:
            degree_bound_radius += 1

        carriers[name] = {
            "base_metrics": base_metrics,
            "blowup_constraints": constraints,
            "blowup_metrics": {
                "N": N,
                "diameter": diam,
                "mean_ball_r1": str(mean1),
                "mean_ball_r2": str(mean2),
                "anchor_vertex": anchor,
                "anchor_eccentricity_all_vertices": ecc_anchor,
                "anchor_eccentricity_to_all_blocks": ecc_anchor_to_blocks,
                "greedy_doubling_bounds": doubl,
            },
            "t13_b_necessary_checks": {
                "n_bits": n_bits,
                "f": F_HARD,
                "r2_exact_f3": r_need,
                "required_cone_size_lower_bound": m_singleton_required,
                "available_N": N,
                "cone_lower_bound_satisfied": N >= m_singleton_required,
                "degree_radius_lower_bound": degree_bound_radius,
                "anchor_eccentricity_ge_degree_bound":
                    ecc_anchor_to_blocks >= degree_bound_radius,
            },
            "repeated_campaign": {
                "all_epochs_ok": campaign["all_epochs_ok"],
                "T_epochs": campaign["T_epochs"],
                "f": campaign["f"],
                "attacks": campaign["attacks"],
            },
            "blowup_edges_list": [list(e) for e in edges_from_adj(adj)],
            "blowup_blocks": blocks,
            "blowup_connectors_count": len(connectors),
        }

    # summary table numeric (Fraction strings already)
    summary = {}
    for name, c in carriers.items():
        bm = c["base_metrics"]
        bl = c["blowup_metrics"]
        summary[name] = {
            "base_N": bm["N"], "base_diameter": bm["diameter"],
            "base_separator_min_k": bm["balanced_separator_beta_2_3"].get("min_k"),
            "base_doubling_s1_exact": bm["doubling_s1"]["exact_doubling_s1"],
            "blowup_N": bl["N"], "blowup_diameter": bl["diameter"],
            "blowup_mean_ball_r2": bl["mean_ball_r2"],
            "anchor_eccentricity_to_blocks": bl["anchor_eccentricity_to_all_blocks"],
            "doubling_greedy_upper": bl["greedy_doubling_bounds"]["doubling_greedy_upper"],
            "doubling_packing_lower": bl["greedy_doubling_bounds"]["doubling_packing_lower"],
            "campaign_ok": c["repeated_campaign"]["all_epochs_ok"],
            "constraints_ok": all(v for k, v in c["blowup_constraints"].items()
                                  if isinstance(v, bool)),
        }
    return {"carriers": carriers, "summary": summary}


# ---------------------------------------------------------------------------
# Independent checks recorded in results.json
# ---------------------------------------------------------------------------

def run_independent_checks(coding, repeated, carriers) -> dict:
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})

    # coding checks
    add("shortened_hamming_parameters_all_ok", coding["all_shortened_hamming_ok"])
    add("extended_hamming_parameters_all_ok", coding["all_extended_hamming_ok"])
    he = coding["hamming_7_4_3_enumeration"]
    add("hamming_7_4_3_enumeration_exact",
        he["hamming_7_4_3_size"] == 16 and he["hamming_7_4_3_min_distance"] == 3
        and he["extended_8_4_4_size"] == 16 and he["extended_8_4_4_min_distance"] == 4)
    nr = coding["nordstrom_robinson_from_octacode"]
    add("nordstrom_robinson_size_256_distance_6",
        nr["size"] == 256 and nr["min_distance"] == 6)
    add("nordstrom_robinson_nonlinear_witness_present",
        nr["nonlinear_witness"] is not None and not nr["nonlinear_witness"]["xor_in_code"])
    add("punctured_nr_15_256_5",
        nr["punctured_15_256_5"]["size"] == 256
        and nr["punctured_15_256_5"]["min_distance"] == 5)
    add("shortened_nr_14_64_6",
        nr["shortened_14_64_6"]["size"] == 64
        and nr["shortened_14_64_6"]["min_distance"] == 6)
    add("hamming_bound_excludes_256_at_f4_m_le_14",
        coding["finite_nonlinear_bit_advantage"][0]
        ["hamming_bound_blocks_m_le_14"]["max_codewords_bound"] < 256)
    add("hamming_bound_excludes_256_at_f5_m_le_15",
        coding["finite_nonlinear_bit_advantage"][1]
        ["hamming_bound_blocks_m_le_15_via_parity"]["max_codewords_bound"] < 256)
    add("exact_f2_f3_formula_checks_1_to_64",
        coding["exact_formula_checks_all_ok"])
    add("bound_table_lower_le_upper_all_rows",
        coding["bound_table_consistent"])

    # repeated fault checks
    fs = repeated["frep_extinction_depth_summary"]
    add("frep_P4_f3_extinct_depth_2", fs["P4"]["3"] == 2)
    add("frep_P4_f2_extinct_depth_3", fs["P4"]["2"] == 3)
    add("frep_path_f1_survives_f2_extinct",
        fs["P4"]["1"] is None and fs["P5"]["1"] is None
        and fs["P6"]["1"] is None
        and fs["P4"]["2"] == 3 and fs["P5"]["2"] == 4 and fs["P6"]["2"] == 5)
    add("frep_cycle_f2_survives_f3_extinct",
        all(fs[g]["2"] is None for g in ("C4", "C5", "C6", "C7"))
        and fs["C4"]["3"] == 2 and fs["C5"]["3"] == 3
        and fs["C6"]["3"] == 4 and fs["C7"]["3"] == 5)
    add("frep_star5_f1_survives_f2_extinct",
        fs["Star5"]["1"] is None and fs["Star5"]["2"] == 4)
    add("frep_K4_f3_survives", fs["K4"]["3"] is None)
    add("hardened_h_one_step_closed_all_cases", repeated["all_hardened_closed"])
    add("hardened_bad_transition_summary_all_zero",
        all(v == 0 for d in repeated["hardened_bad_transition_summary"].values()
            for v in d.values()))

    # carrier checks
    for name, c in carriers["carriers"].items():
        con = c["blowup_constraints"]
        add(f"carrier_{name}_blowup_constraints",
            con["block_is_complete_K"]
            and con["block_vertex_external_degree_le_1"]
            and con["connector_adjacent_to_at_most_one_block_vertex"]
            and con["blocks_pairwise_distance_ge_3"]
            and con["connected"]
            and con["max_degree"] <= DELTA_H)
        add(f"carrier_{name}_repeated_campaign_all_epochs",
            c["repeated_campaign"]["all_epochs_ok"])
        add(f"carrier_{name}_t13_b_checks",
            c["t13_b_necessary_checks"]["cone_lower_bound_satisfied"]
            and c["t13_b_necessary_checks"]["anchor_eccentricity_ge_degree_bound"])
    return {"checks": checks, "all_passed": all(x["passed"] for x in checks)}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    rule_frep_meta = rule_truth_and_symmetry(rule_frep, 4, "f_rep_T13C_R14_corrected")
    rule_h_meta = rule_truth_and_symmetry(rule_h, DELTA_H, "h_threshold2_persistent_bits")

    coding = coding_section()
    repeated = repeated_fault_section()
    carriers = carrier_section()
    checks = run_independent_checks(coding, repeated, carriers)

    results = {
        "experiment": "W6C_uniform_geometry",
        "wave": "wave6",
        "literature": {
            "status": "Primary technical sources read/verified in companion note; "
                      "exact locators recorded there.",
            "note": "No results below depend on unverified claims: coding "
                    "constructions and bounds are exact or proved; finite claims "
                    "are exact finite computations.",
        },
        "budget": {
            "alphabet_size": 4,
            "bits_per_event_b": B,
            "frep_max_degree_tested": 4,
            "hardened_max_degree_Delta": DELTA_H,
            "hardened_block": "K5",
            "hardened_fault_budget_f": F_HARD,
            "n_blocks_carriers": N_BLOCKS,
        },
        "rules": {"f_rep": rule_frep_meta, "h": rule_h_meta},
        "coding": coding,
        "repeated_faults": repeated,
        "carriers": carriers,
        "independent_checks": checks,
        "scope": (
            "Finite exact computations on declared small graphs/gadgets plus "
            "self-contained coding constructions. Asymptotic statements are in "
            "the note, not inferred from these finite windows. The graph metric "
            "is supplied, not derived from the rule. No physical, curvature, "
            "dimension, quantum-gravity or novelty claim; low diameter is not "
            "dimension."
        ),
        "no_commit": True,
    }
    # strip internal None placeholder already overwritten; ensure deterministic
    RESULTS_PATH.write_text(json.dumps(results, sort_keys=True, indent=1) + "\n",
                            encoding="utf-8")
    print("wrote", RESULTS_PATH)
    print("independent checks:", len(checks["checks"]),
          "all_passed=", checks["all_passed"])
    bad = [c["name"] for c in checks["checks"] if not c["passed"]]
    if bad:
        print("FAILED:", bad)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
