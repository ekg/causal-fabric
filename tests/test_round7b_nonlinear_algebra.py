"""Bounded exact tests for Round-7B lane 4 (nonlinear CA structural algebra)."""

from __future__ import annotations

import json
import random
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_nonlinear_algebra import algebra, query
from experiments.round7b_nonlinear_algebra import run_all
from experiments.round7b_nonlinear_algebra.slp import (
    SLP,
    complement_slp,
    cyclic_ones,
    cyclic_parity_agg,
    cyclic_pieces,
    cyclic_raw_agg,
    find_first_pair_cyclic,
    find_last_pair_cyclic,
    from_bits,
    from_pattern,
    random_access,
    reverse_slp,
    row_has_pair,
    row_length,
)

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7b_nonlinear_algebra"
D = algebra.classify_all()


def _brute_state(rule: int, x: int, N: int) -> int:
    tab = algebra.truth_table(rule)
    y = 0
    for j in range(N):
        l = (x >> ((j - 1) % N)) & 1
        c = (x >> j) & 1
        h = (x >> ((j + 1) % N)) & 1
        if tab[(l << 2) | (c << 1) | h]:
            y |= 1 << j
    return y


def _brute_cell(rule: int, x: int, N: int, i: int, T: int) -> int:
    y = x
    for _ in range(T):
        y = _brute_state(rule, y, N)
    return (y >> i) & 1


def _brute_row_cell(row, rule, i, T):
    y = list(row)
    N = len(y)
    for _ in range(T):
        y = [
            algebra.rule_value(rule, y[(j - 1) % N], y[j], y[(j + 1) % N])
            for j in range(N)
        ]
    return y[i]


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def test_classification_counts_and_lists():
    assert D["affine"] == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165,
                           170, 195, 204, 240, 255]
    assert len(D["nonlinear"]) == 240
    assert {k: len(v) for k, v in D["degree_counts"].items()} == {
        0: 2, 1: 14, 2: 112, 3: 128
    }
    assert len(D["monotone"]) == 20
    assert len(D["antitone"]) == 20
    assert set(D["monotone"]) & set(D["antitone"]) == {0, 255}
    assert D["pure_range"] == {128, 136, 160, 170, 192, 204, 238, 240,
                               250, 252, 254}
    assert sorted(D["pure_range"] & set(D["nonlinear"])) == [
        128, 136, 160, 192, 238, 250, 252, 254
    ]
    assert D["left_permutive"] == [15, 30, 45, 60, 75, 90, 105, 120, 135,
                                   150, 165, 180, 195, 210, 225, 240]
    assert D["right_permutive"] == [85, 86, 89, 90, 101, 102, 105, 106, 149,
                                    150, 153, 154, 165, 166, 169, 170]
    assert D["bipermutive"] == [90, 105, 150, 165]
    assert set(D["bipermutive"]) <= set(D["affine"])
    assert all(algebra.affine_params(r) is not None for r in D["bipermutive"])
    assert len(D["block_affine"]) == 16
    assert D["block_affine"] == D["affine"]
    assert D["block_permutive"] == [51, 60, 90, 102, 153, 165, 195, 204]
    assert set(D["block_permutive"]) <= set(D["affine"])


def test_affine_local_equivalence_and_orbits():
    # ANF degree invariant under the 32-element local-negation/reflection group.
    for r in range(256):
        deg = algebra.anf_degree(r)
        for in_mask in range(8):
            for out_neg in (False, True):
                for refl in (False, True):
                    q = algebra.local_negation_transform(r, in_mask, out_neg, refl)
                    assert algebra.anf_degree(q) == deg
    npn = {algebra.npn_orbit(r) for r in range(256)}
    assert len(npn) == 22
    assert set().union(*npn) == set(range(256))
    assert sum(len(o) for o in npn) == 256
    for o in npn:
        assert 32 % len(o) == 0
    cr = {algebra.cr_orbit(r) for r in range(256)}
    assert len(cr) == 88
    assert set().union(*cr) == set(range(256))
    assert sum(len(o) for o in cr) == 256
    for o in cr:
        assert 4 % len(o) == 0
    # formula expression strings reproduce the truth tables exactly
    for r in range(256):
        assert algebra.eval_formula_string(D["formula_exprs"][r]) == r


def test_formula_dp():
    costs = D["formula_costs"]
    assert len(costs) == 256
    dist = {}
    for r, c in costs.items():
        dist[c] = dist.get(c, 0) + 1
    assert dist == {0: 8, 1: 24, 2: 64, 3: 30, 4: 80, 5: 32, 7: 16, 9: 2}
    assert {r for r, c in costs.items() if c == 9} == {105, 150}
    assert costs[22] == 7
    assert costs[30] == 5
    assert costs[110] == 4
    # Literal/constant leaves are free; direct constructions confirm upper bounds.
    # truth-table bit masks indexed by (l<<2)|(c<<1)|h
    l, c, h = 0b11110000, 0b11001100, 0b10101010
    assert algebra.eval_formula_string("((l&c)|h)") == (l & c) | h
    assert algebra.eval_formula_string("(~l|h)") == ((~l) & 0xFF) | h


def test_full_shift_certificates():
    expected_eventual = {
        (0, 1): [204],
        (0, 2): [51],
        (1, 1): [0, 4, 12, 68, 76, 200, 205, 207, 221, 223, 236, 255],
        (1, 2): [1, 5, 29, 71, 95, 127],
        (2, 1): [8, 36, 64, 72, 219, 237, 239, 253],
        (2, 2): [19, 55, 108, 201],
    }
    got = {}
    for r in range(256):
        cert = D["eventual"][r]
        if cert is not None:
            got.setdefault(cert, []).append(r)
    assert got == expected_eventual
    assert len(D["eventual_set"]) == 32
    assert [r for r in D["eventual_set"] if r in set(D["nonlinear"])] == sorted(
        set(D["eventual_set"]) & set(D["nonlinear"])
    )
    assert len(set(D["eventual_set"]) & set(D["nonlinear"])) == 28
    # Direct local-rule identity checks for all listed certificates.
    for cert, rules in expected_eventual.items():
        t0, p = cert
        for r in rules:
            R = algebra.local_rule_tables(r, t0 + p)
            assert algebra.identity_holds(R, t0, p)
    assert D["nilpotent"][0] == (1, 0)
    assert D["nilpotent"][8] == (2, 0)
    assert D["nilpotent"][64] == (2, 0)
    assert D["nilpotent"][239] == (2, 1)
    assert D["nilpotent"][253] == (2, 1)
    assert D["nilpotent"][255] == (1, 1)
    assert D["nilpotent_set"] == [0, 8, 64, 239, 253, 255]
    assert D["idempotent"] == [0, 4, 12, 68, 76, 200, 204, 205, 207, 221,
                                223, 236, 255]
    assert D["finite_order_set"] == [51, 204]
    assert D["order"][51] == 2 and D["order"][204] == 1
    assert len(D["shiftidem_set"]) == 35
    assert set(D["shiftidem_set"]) & set(D["nonlinear"]) == {
        r for r in D["shiftidem_set"] if r in set(D["nonlinear"])
    }
    assert len(set(D["shiftidem_set"]) & set(D["nonlinear"])) == 30


def test_shift_structures_and_decimation():
    assert sorted(D["easy_partition"]["shift_square_to_eventual"]) == [3, 17, 63, 119]
    fs = dict(D["shift_square"])
    assert (-1, 236) in fs[3]
    assert (1, 236) in fs[17]
    assert (-1, 200) in fs[63]
    assert (1, 200) in fs[119]
    # exact decimation counts
    d_counts = {2: 0, 3: 0, 4: 0}
    for r in range(256):
        for d, g in D["decimation"][r]:
            d_counts[d] += 1
    assert d_counts == {2: 28, 3: 12, 4: 20}
    dec2_nonlin = {r: dict(D["decimation"][r])[2] for r in D["nonlinear"]
                   if any(d == 2 for d, _ in D["decimation"][r])}
    expected = {5: 236, 10: 34, 80: 48, 95: 200, 160: 128, 175: 187,
                245: 243, 250: 254}
    for r, g in expected.items():
        assert dec2_nonlin[r] == g
    # every nonlinear decimator is already in the covered nonlinear set
    for r in range(256):
        if r in set(D["nonlinear"]) and D["decimation"][r]:
            assert r in set(D["covered_nonlinear"])


def test_decimation_and_coverage():
    parts = D["easy_partition"]
    assert {k: len(v) for k, v in parts.items()} == {
        "eventual_periodic": 28,
        "pure_range": 8,
        "shift_idempotent_extra": 20,
        "shift_square_to_eventual": 4,
        "special_monotone_majority": 6,
    }
    union = set()
    for vals in parts.values():
        s = set(vals)
        assert not (union & s)
        union |= s
    assert union == set(D["covered_nonlinear"])
    assert len(union) == 66
    assert len(D["uncovered_nonlinear"]) == 174
    assert set(D["uncovered_nonlinear"]) == set(range(256)) - set(D["affine"]) - union
    assert set(D["monotone"]) <= (set(D["affine"]) | union)
    two_var_nonlin = {
        r for r in D["nonlinear"] if len(algebra.essential_variables(r)) <= 2
    }
    assert len(two_var_nonlin) == 24
    assert two_var_nonlin <= union
    # Query dispatch categories are exactly the covered partition.
    for cat, rules in parts.items():
        for r in rules:
            cls = query.query_class(r)
            assert cls is not None
            if cat == "eventual_periodic":
                assert cls[0] == "eventual"
            elif cat == "pure_range":
                assert cls[0] == "pure_range"
            elif cat == "shift_idempotent_extra":
                assert cls[0] == "shift_idempotent"
            elif cat == "shift_square_to_eventual":
                assert cls[0] == "shift_square"
            else:
                assert cls[0] in ("majority", "rule23", "oriented")
    for r in D["uncovered_nonlinear"]:
        assert query.query_class(r) is None
        slp = from_bits([0, 1, 0])
        try:
            query.query_cell(slp, r, 0, 1)
        except ValueError:
            pass
        else:
            raise AssertionError("uncovered rule did not raise: %d" % r)


def test_permutive_obstruction():
    nonlinear = set(D["nonlinear"])
    lp_nl = sorted(set(D["left_permutive"]) & nonlinear)
    rp_nl = sorted(set(D["right_permutive"]) & nonlinear)
    assert lp_nl == [30, 45, 75, 120, 135, 180, 210, 225]
    assert rp_nl == [86, 89, 101, 106, 149, 154, 166, 169]
    assert len(set(D["bipermutive"]) & nonlinear) == 0
    covered = set(D["covered_nonlinear"])
    assert not ((set(lp_nl) | set(rp_nl)) & covered)


def test_ring_finite_examples():
    # exact full-shift eventual identities hold on finite rings N=3,4
    for r in D["eventual_set"]:
        t0, p = D["eventual"][r]
        for N in (3, 4):
            F = algebra.ring_step_map(r, N)
            for x in range(1 << N):
                y = x
                for _ in range(t0):
                    y = F[y]
                z = y
                for _ in range(p):
                    z = F[z]
                assert z == y
    for r in D["nilpotent_set"]:
        t, val = D["nilpotent"][r]
        for N in (3, 4):
            F = algebra.ring_step_map(r, N)
            target = ((1 << N) - 1) if val == 1 else 0
            for x in range(1 << N):
                y = x
                for _ in range(t):
                    y = F[y]
                assert y == target
    # Rule 45 permutive, bijective on odd N=3,5,7 but not even N=4,6,8.
    for N in (3, 5, 7):
        st = algebra.ring_stats(45, N)
        assert st["bijective"] == 1
        assert st["image_size"] == (1 << N)
    for N in (4, 6, 8):
        st = algebra.ring_stats(45, N)
        assert st["bijective"] == 0
        assert st["image_size"] < (1 << N)
    assert [algebra.ring_stats(30, N)["image_size"] for N in range(3, 9)] == [
        5, 11, 26, 52, 106, 223
    ]
    assert [algebra.ring_stats(86, N)["image_size"] for N in range(3, 9)] == [
        5, 11, 26, 52, 106, 223
    ]
    assert algebra.ring_stats(30, 7)["max_cycle"] == 63
    assert algebra.ring_stats(30, 7)["order"] == 252
    # exact N=3..8 bijectivity counts match data/results.json
    res = json.loads((LANE / "data/results.json").read_text())
    assert {k: len(v) for k, v in res["ring_bijective_rules"].items()} == {
        "3": 36, "4": 8, "5": 16, "6": 6, "7": 16, "8": 8
    }


# ---------------------------------------------------------------------------
# Block CA
# ---------------------------------------------------------------------------

def test_block_ca_checks():
    import itertools
    # S4 = AGL(2,2)
    count = 0
    for p in itertools.permutations(range(4)):
        tab = list(p)
        if algebra.is_affine_vector_map(tab, 2, 2):
            count += 1
    assert count == 24
    hits = algebra.s4_block_affine_conjugacy_hits()
    assert set(hits) == set(D["affine"])
    assert all(v == 24 for v in hits.values())
    # Every nonlinear ECA rule has non-affine and non-permutive 2-block rule.
    nonlinear = set(D["nonlinear"])
    for r in range(256):
        assert algebra.block2_is_affine(r) == (r in set(D["affine"]))
        if r in nonlinear:
            assert not any(algebra.block2_permutivity(r).values())
    # Explicit nonlinear right-block-permutive block rule.
    tab = algebra.nonlinear_permutive_block_table()
    assert algebra.is_affine_vector_map(tab, 6, 2) is False
    for L in range(4):
        for C in range(4):
            assert len({tab[(L << 4) | (C << 2) | R] for R in range(4)}) == 4
    expected = {
        2: (12, 16),
        3: (10, 64),
        4: (176, 256),
        5: (832, 1024),
    }
    for M, (img, total) in expected.items():
        st = algebra.block_ring_stats(tab, M)
        assert st["image_size"] == img
        assert st["state_count"] == total
        assert st["bijective"] == 0


# ---------------------------------------------------------------------------
# SLP operations
# ---------------------------------------------------------------------------

def _brute_pairs(bits, pred, start, length):
    n = len(bits)
    cells = [bits[(start + k) % n] for k in range(length)]
    pairs = []
    for k in range(length - 1):
        a, b = cells[k], cells[k + 1]
        ok = (a == b == 1) if pred == "11" else ((a == b == 0) if pred == "00" else a == b)
        if ok:
            pairs.append(start + k)
    return pairs


def test_slp_operations_match_brute_force():
    random.seed(12345)
    for trial in range(80):
        N = random.randint(3, 18)
        bits = [random.randint(0, 1) for _ in range(N)]
        slp = from_bits(bits)
        g = len(slp.nodes)
        # random access
        for i in random.sample(range(N), min(N, 5)):
            assert random_access(slp, i) == bits[i]
            assert random_access(slp, i - N) == bits[i]
        # reverse / complement transformations
        rev = reverse_slp(slp)
        comp = complement_slp(slp)
        for i in range(N):
            assert random_access(rev, i) == bits[N - 1 - i]
            assert random_access(comp, i) == 1 - bits[i]
        # raw / parity aggregates and ones on cyclic intervals
        for _ in range(5):
            start = random.randint(-2 * N, 2 * N)
            length = random.randint(1, min(2 * N, 20))
            cells = [bits[(start + k) % N] for k in range(length)]
            raw_or, vis_or = cyclic_raw_agg(slp, start, length, "OR")
            raw_and, vis_and = cyclic_raw_agg(slp, start, length, "AND")
            assert raw_or == int(any(cells))
            assert raw_and == int(all(cells))
            assert vis_or <= 8 * g + 8 and vis_and <= 8 * g + 8
            ones, _ = cyclic_ones(slp, start, length)
            assert ones == sum(cells)
            for parity in (0, 1):
                po, _ = cyclic_parity_agg(slp, start, length, parity, "OR")
                pa, _ = cyclic_parity_agg(slp, start, length, parity, "AND")
                selected = [
                    bits[p % N] for p in range(start, start + length)
                    if (p & 1) == parity
                ]
                assert po == int(any(selected)) if selected else po == 0
                assert pa == int(all(selected)) if selected else pa == 1
            for pred in ("11", "00", "equal"):
                pairs = _brute_pairs(bits, pred, start, length)
                last, _ = find_last_pair_cyclic(slp, start, length, pred)
                first, _ = find_first_pair_cyclic(slp, start, length, pred)
                assert last == (max(pairs) if pairs else None)
                assert first == (min(pairs) if pairs else None)
        assert row_has_pair(slp, "11") == (len(_brute_pairs(bits, "11", 0, N + 1)) > 0)
        assert row_has_pair(slp, "equal") == (
            len(_brute_pairs(bits, "equal", 0, N + 1)) > 0
        )
    # compressed repeated pattern: visits stay bounded in g, not N
    slp = from_pattern([1, 0, 0, 1, 1, 0, 1], 16)
    assert row_length(slp) == 112
    g = len(slp.nodes)
    visit_reports = []
    for _ in range(20):
        start = random.randint(-500, 500)
        length = random.randint(1, 60)
        _, v = cyclic_raw_agg(slp, start, length, "OR")
        visit_reports.append(v)
        _, v2 = cyclic_ones(slp, start, length)
        visit_reports.append(v2)
    assert max(visit_reports) <= 8 * g + 8


# ---------------------------------------------------------------------------
# Query algorithms
# ---------------------------------------------------------------------------

def test_pure_range_formula_and_queries():
    for r in sorted(D["pure_range"] & set(D["nonlinear"])):
        spec = algebra.pure_range_offsets(r)
        assert spec is not None
        for N in (3, 4, 5):
            xs = range(1 << N) if N <= 4 else [0, 5, 13, 21, 31]
            for x in xs:
                slp = from_bits([(x >> k) & 1 for k in range(N)])
                for T in range(0, 6):
                    for i in range(N):
                        assert query.query_cell(slp, r, i, T) == _brute_cell(r, x, N, i, T)


def _local_majority_formula(w, t):
    # window w length 2t+1 MSB=offset -t; centre index t
    L = 2 * t + 1
    xs = [(w >> (L - 1 - k)) & 1 for k in range(L)]
    best = None
    for q in range(L - 1):
        if xs[q] == xs[q + 1]:
            d = min(abs(t - q), abs(t - (q + 1)))
            if best is None or d < best[0]:
                best = (d, xs[q])
    if best is not None:
        return best[1]
    return xs[t] ^ (t & 1)


def _local_rule234_formula(w, t):
    # original-coordinate formula derived from moving frame j=i+t
    L = 2 * t + 1
    xs = {off: (w >> (t - off)) & 1 for off in range(-t, t + 1)}
    j = t
    if xs[j]:
        return 1
    best_q = None
    for q in range(j - 2, -t - 1, -1):  # q >= -t; pair (q,q+1) in window
        if xs[q] == 1 and xs[q + 1] == 1:
            best_q = q
            break
    if best_q is None:
        return 0
    zeros = sum(1 for off in range(best_q + 2, j + 1) if xs[off] == 0)
    return 1 if zeros <= t else 0


def test_majority_and_oriented_window_formulas():
    for t in range(1, 6):
        R232 = algebra.local_rule_table(232, t)
        R234 = algebra.local_rule_table(234, t)
        L = 2 * t + 1
        for w in range(1 << L):
            assert R232[w] == _local_majority_formula(w, t)
            assert R234[w] == _local_rule234_formula(w, t)


def test_query_algorithms_against_brute_force():
    # Bounded exhaustive/sampled checks over all 66 covered nonlinear rules.
    random.seed(2024)
    checks = 0
    for r in D["covered_nonlinear"]:
        for N in (3, 4, 5):
            if N == 3:
                xs = list(range(1 << N))
            elif N == 4:
                xs = list(range(0, 1 << N, 2))
            else:
                xs = [random.randrange(1 << N) for _ in range(6)]
            for x in xs:
                slp = from_bits([(x >> k) & 1 for k in range(N)])
                states = [x]
                for _ in range(4):
                    states.append(_brute_state(r, states[-1], N))
                for T in range(5):
                    for i in range(N):
                        checks += 1
                        assert query.query_cell(slp, r, i, T) == ((states[T] >> i) & 1)
    assert checks >= 28000
    # compressed SLP checks (N=56, g small), T larger than N
    pattern = [1, 0, 0, 1, 1, 0, 1]
    slp = from_pattern(pattern, 8)
    row = pattern * 8
    N = len(row)
    for r in [232, 23, 234, 248, 168, 224, 128, 238, 2, 10, 3, 4, 8, 36, 55, 1]:
        if query.query_class(r) is None:
            continue
        for T in (0, 13, 57):
            for i in (0, 7, 31, 55):
                assert query.query_cell(slp, r, i, T) == _brute_row_cell(row, r, i, T)
    # huge T consistency checks
    Tbig = 10 ** 12
    # pure range AND/OR over all cells / parity classes
    bits = row
    for r in [128, 254]:
        op = algebra.pure_range_offsets(r)[0]
        expect = int(any(bits)) if op == "OR" else int(all(bits))
        for i in (0, 7):
            assert query.query_cell(slp, r, i, Tbig) == expect
    # pure D={-1,1} parity class for even N
    for r in [160, 250]:
        op = algebra.pure_range_offsets(r)[0]
        for i in (0, 7):
            parity = (i - Tbig) & 1
            selected = [bits[k] for k in range(N) if k % 2 == parity]
            expect = int(any(selected)) if op == "OR" else int(all(selected))
            assert query.query_cell(slp, r, i, Tbig) == expect
    # majority huge T: nearest equal pair in cyclic row
    for i in (0, 7, 31):
        best = None
        for q in range(N):
            if bits[q] == bits[(q + 1) % N]:
                # cyclic distance from i to pair interval [q,q+1]
                d = min(
                    abs((i - q + N // 2) % N - N // 2),
                    abs((i - ((q + 1) % N) + N // 2) % N - N // 2),
                )
                if best is None or d < best[0]:
                    best = (d, bits[q])
        assert best is not None
        assert query.query_cell(slp, 232, i, Tbig) == best[1]
        assert query.query_cell(slp, 23, i, Tbig) == (best[1] ^ (Tbig & 1))
    # Rule 234/248 grow ones from a '11' seed; 168/224 (bit-flip conjugates)
    # grow zeros from a '00' seed. The row has both pairs, so huge T is
    # all-ones for 234/248 and all-zeros for 168/224.
    for r, expected_val in ((234, 1), (248, 1), (168, 0), (224, 0)):
        for i in (0, 7, 31):
            assert query.query_cell(slp, r, i, Tbig) == expected_val
    # shift-idempotent huge T direct formula, rule 10
    for i in (0, 7, 31):
        j = i + Tbig
        assert query.query_cell(slp, 10, i, Tbig) == (
            bits[j % N] & (1 - bits[(j - 2) % N])
        )
    # shift-square periodicity: rule 3 s=-1,g=236 t0=p=1 => period 2*N in T
    for i in (0, 7, 31):
        for T0 in (Tbig, Tbig + 1):
            a = query.query_cell(slp, 3, i, T0)
            b = query.query_cell(slp, 3, i, T0 + 2 * N)
            assert a == b


def test_antitone_open_orbit_and_rule30_obstruction():
    nonlinear = set(D["nonlinear"])
    covered = set(D["covered_nonlinear"])
    assert sorted((set(D["antitone"]) & nonlinear) - covered) == [7, 21, 31, 87]
    for r in [7, 21, 31, 87]:
        assert algebra.conjugate_bitflip(r) in {7, 21, 31, 87}
        assert algebra.reflect_rule(r) in {7, 21, 31, 87}
        assert algebra.eventual_period_certificate(r, 6) is None
        assert algebra.shift_idempotent_shifts(r) == ()
        assert algebra.shift_square_factors(r) == ()
        assert algebra.decimation_factors(r, 4) == ()
        assert algebra.block2_is_affine(r) is False
        assert not any(algebra.block2_permutivity(r).values())
    # Rule 30 witness table for every t0+p <= 6
    R = algebra.local_rule_tables(30, 6)
    count = 0
    for total in range(1, 7):
        for t0 in range(0, total):
            p = total - t0
            assert not algebra.identity_holds(R, t0, p)
            count += 1
    assert count == 21
    for r in [30, 110, 22]:
        assert r in nonlinear and r not in covered
        assert algebra.eventual_period_certificate(r, 6) is None
        assert algebra.shift_idempotent_shifts(r) == ()
        assert algebra.shift_square_factors(r) == ()
        assert algebra.decimation_factors(r, 4) == ()
        assert algebra.block2_is_affine(r) is False
        assert not any(algebra.block2_permutivity(r).values())
    assert D["formula_costs"][30] == 5
    assert D["formula_costs"][110] == 4
    assert D["formula_costs"][22] == 7


def test_counterexamples_and_validation_summary():
    # majority^2 versus 5-window majority
    R2 = algebra.local_rule_table(232, 2)
    mism = [
        w for w in range(32)
        if R2[w] != (1 if w.bit_count() >= 3 else 0)
    ]
    assert mism == [6, 12, 19, 25]
    assert [(R2[w], 1 if w.bit_count() >= 3 else 0) for w in mism] == [
        (1, 0), (1, 0), (0, 1), (0, 1)
    ]
    # formula size does not imply query-easy
    costs = D["formula_costs"]
    unc = set(D["uncovered_nonlinear"])
    assert len([r for r in unc if costs[r] == 2]) == 32
    assert 110 in unc and costs[110] == 4
    assert 30 in unc and costs[30] == 5
    assert any(costs[r] == 5 for r in D["covered_nonlinear"])
    # bounded query validation helper
    res = run_all.validate_queries()
    assert res["checks"] == 8112
    assert res["failures"] == 0
    assert res["covered_rules"] == 66
    # data/results.json is consistent with computed classification counts
    saved = json.loads((LANE / "data/results.json").read_text())
    assert saved["counts"]["covered_nonlinear"] == 66
    assert saved["counts"]["uncovered_nonlinear"] == 174
    assert saved["easy_partition_sizes"] == {
        "eventual_periodic": 28,
        "pure_range": 8,
        "shift_idempotent_extra": 20,
        "shift_square_to_eventual": 4,
        "special_monotone_majority": 6,
    }
    assert saved["uncovered_antitone_nonlinear_rules"] == [7, 21, 31, 87]
    assert saved["query_validation"]["failures"] == 0
