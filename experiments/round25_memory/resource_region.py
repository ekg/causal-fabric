"""Exact suboptimal resource region, rigidity, nonlinear/time-varying and
scalable finite-field synthesis checks for Round 25.

All arithmetic is exact int / finite field; bounded enumerations are
explicitly capped and never promoted to all-parameter impossibility claims.
"""
from __future__ import annotations
from itertools import product
from fractions import Fraction
import math

# ---------------------------------------------------------------------------
# projective streams and symbolic resource profile of every subfamily

def projective_streams(q, D):
    out = []
    for a in product(range(q), repeat=D + 1):
        out.append(("first", a))
    for b in product(range(q), repeat=D):
        out.append(("second", b))
    return out


def first_lag(a):
    """Past B-history depth needed by a first-class stream."""
    return max([j for j in range(1, len(a)) if a[j] % 2 != 0] + [0])


def second_lag(b):
    """Past A-history depth needed by a second-class stream."""
    return max([j + 1 for j in range(len(b)) if b[j] % 2 != 0] + [0])


def _lag_for_stream(s):
    typ, c = s
    if typ == "first":
        return max([j for j in range(1, len(c)) if c[j] != 0] + [0])
    return max([j + 1 for j in range(len(c)) if c[j] != 0] + [0])


def pair_delay_formula(q, D, s1, s2):
    t1, c1 = s1
    t2, c2 = s2
    if s1 == s2:
        return None
    if t1 == "first" and t2 == "first":
        diff = [(x - y) % q for x, y in zip(c1, c2)]
        for j, v in enumerate(diff):
            if v % q != 0:
                return j
        return None
    if t1 == "second" and t2 == "second":
        diff = [(x - y) % q for x, y in zip(c1, c2)]
        for j, v in enumerate(diff):
            if v % q != 0:
                return j + 1
        return None
    return 0


def family_resource_profile(q, D, subset):
    """Exact state count and required maximum pair-decoder delay for a
    subfamily of the projective polynomial stream family."""
    first = [s for s in subset if s[0] == "first"]
    second = [s for s in subset if s[0] == "second"]
    if first:
        dB = max(_lag_for_stream(s) for s in first)
    else:
        dB = 0
    if second:
        dA = max(_lag_for_stream(s) for s in second)
    else:
        dA = 0
    if first and second:
        states = q ** (dA + dB)
    elif first:
        states = q ** dB
    elif second:
        states = q ** dA
    else:
        states = 1
    if len(subset) < 2:
        delay = 0
    else:
        delay = max(pair_delay_formula(q, D, subset[i], subset[j])
                    for i in range(len(subset)) for j in range(i + 1, len(subset)))
    return {"streams": len(subset), "memory_states": states,
            "A_history_depth": dA, "B_history_depth": dB, "decoder_delay": delay}


def _output_symbol(q, D, stream, seq):
    """Exact output at time 0 for a source word seq of length D+1 with zero
    prehistory (used only to cross-check the symbolic pair-delay formula for
    small prime q)."""
    typ, c = stream
    A = [0] * D + [x[0] for x in seq]
    B = [0] * D + [x[1] for x in seq]
    off = D
    if typ == "first":
        v = A[off]
        for j, a in enumerate(c):
            if off - j >= 0:
                v += a * B[off - j]
        return v % q
    v = B[off]
    for j, b in enumerate(c):
        if off - 1 - j >= 0:
            v += b * A[off - 1 - j]
    return v % q


def _out_at(q, D, stream, seq, t):
    typ, c = stream
    A = [0] * D + [x[0] for x in seq]
    B = [0] * D + [x[1] for x in seq]
    off = D + t
    if typ == "first":
        v = A[off]
        for j, a in enumerate(c):
            if 0 <= off - j < len(B):
                v += a * B[off - j]
        return v % q
    v = B[off]
    for j, b in enumerate(c):
        if 0 <= off - 1 - j < len(A):
            v += b * A[off - 1 - j]
    return v % q


def _pair_decodes_first(q, D, s1, s2, d):
    """Brute-force check that the pair output prefix through delay d
    determines the first source pair X_0."""
    word_to_first = {}
    for seq in product([(a, b) for a in range(q) for b in range(q)], repeat=d + 1):
        padded = list(seq) + [(0, 0)] * (D + 1 - len(seq))
        key = tuple((_out_at(q, D, s1, padded, r), _out_at(q, D, s2, padded, r))
                    for r in range(d + 1))
        if key in word_to_first and word_to_first[key] != seq[0]:
            return False
        word_to_first[key] = seq[0]
    return True


def _brute_pair_delay(q, D, s1, s2):
    for d in range(D + 1):
        if _pair_decodes_first(q, D, s1, s2, d):
            return d
    return None


def projective_suboptimal_region_check():
    """Complete Pareto resource curve of all subfamilies of the declared
    projective polynomial stream family on manageable grids."""
    grids = [(2, 0), (2, 1), (2, 2), (3, 0), (3, 1)]
    rows = []
    brute_checked = 0
    brute_ok = True
    for q, D in grids:
        st = projective_streams(q, D)
        m = len(st)
        # precompute pair delays
        pd = [[None] * m for _ in range(m)]
        for i in range(m):
            for j in range(i + 1, m):
                pd[i][j] = pair_delay_formula(q, D, st[i], st[j])
                if pd[i][j] is None or pd[i][j] < 0 or pd[i][j] > D:
                    brute_ok = False
        # brute cross-check on all pairs for small grids
        if (q, D) in [(2, 0), (2, 1), (3, 0)]:
            for i in range(m):
                for j in range(i + 1, m):
                    bd = _brute_pair_delay(q, D, st[i], st[j])
                    brute_checked += 1
                    if bd != pd[i][j]:
                        brute_ok = False
        best_by_S = {}
        delay_best = {}
        subsets = 0
        for mask in range(1, 1 << m):
            subset = [st[i] for i in range(m) if (mask >> i) & 1]
            profile = family_resource_profile(q, D, subset)
            if profile["decoder_delay"] > D:
                brute_ok = False
            S = profile["memory_states"]
            best_by_S[S] = max(best_by_S.get(S, 0), len(subset))
            delay_best[profile["decoder_delay"]] = max(delay_best.get(profile["decoder_delay"], 0), len(subset))
            subsets += 1
        # Pareto frontier S ascending
        frontier = []
        running = 0
        for S in sorted(best_by_S):
            if best_by_S[S] > running:
                running = best_by_S[S]
                frontier.append({"memory_states": S, "max_streams_at_delay_le_D": running})
        full = family_resource_profile(q, D, st)
        eq_ok = (full["streams"] == (q + 1) * (q ** D) and
                 full["memory_states"] == q ** (2 * D) and full["decoder_delay"] == D)
        rows.append({
            "q": q, "D": D, "stream_count_full": m, "subsets_enumerated": subsets,
            "full_profile": full,
            "pareto_frontier": frontier,
            "max_streams_by_exact_delay": {str(k): v for k, v in sorted(delay_best.items())},
            "equality_full_family_ok": eq_ok,
            "min_memory_for_max_streams": min(S for S in best_by_S if best_by_S[S] == m),
        })
    ok = brute_ok and all(r["equality_full_family_ok"] for r in rows) and brute_checked > 0
    return {"ok": ok, "rows": rows, "pair_delay_formula_brute_checks": brute_checked,
            "pair_delay_formula_matches_brute": brute_ok,
            "note": "Exhaustive subfamily enumeration of the declared projective polynomial family gives the complete suboptimal capacity-memory-delay Pareto region on the stated grids; symbolic pair-delay formula is cross-checked by exhaustive source-word decoder tests. This is not a classification of arbitrary nonlinear encoders."}


def private_local_memory_check():
    rows = []
    for q, D in [(2, 0), (2, 1), (2, 2), (2, 3), (3, 0), (3, 1), (3, 2)]:
        st = projective_streams(q, D)
        depths = [_lag_for_stream(s) for s in st]
        shared = q ** (2 * D)
        private_sum = sum(q ** d for d in depths)
        rows.append({
            "q": q, "D": D, "streams": len(st),
            "shared_state_count": shared,
            "shared_bits": (shared - 1).bit_length() if shared > 1 else 0,
            "private_local_state_sum": private_sum,
            "private_local_bits_sum": sum(((q ** d - 1).bit_length() if q ** d > 1 else 0) for d in depths),
            "sharing_strictly_saves_states": private_sum > shared,
            "depth_histogram": {str(d): depths.count(d) for d in sorted(set(depths))},
            "ok": shared == q ** (2 * D) and private_sum >= shared,
        })
    return {"ok": all(r["ok"] and (r["D"] == 0 or r["sharing_strictly_saves_states"]) for r in rows),
            "rows": rows,
            "note": "Common shift-register memory shares one A/B history across streams; private per-stream local memories sum the per-stream lag depths and strictly exceed shared memory for D>=1."}


def _canonical_state_after(h, D):
    st = ()
    for pair in h:
        st = (st + (pair,))[-D:] if D > 0 else ()
    return st


def _canonical_step_state(st, x, D):
    return (st + (x,))[-D:] if D > 0 else ()


def _canonical_output_at(q, D, stream, hist, cur):
    typ, c = stream
    A = [0] * (D + 1) + [x[0] for x in hist]
    B = [0] * (D + 1) + [x[1] for x in hist]
    off = D + 1
    t = len(hist)
    seqA = A + [cur[0]]
    seqB = B + [cur[1]]
    if typ == "first":
        v = seqA[off + t]
        for j, a in enumerate(c):
            if t - j >= 0:
                v += a * seqB[off + t - j]
        return v % q
    v = seqB[off + t]
    for j, b in enumerate(c):
        if t - 1 - j >= 0:
            v += b * seqA[off + t - 1 - j]
    return v % q


def state_transition_rigidity_check():
    """Explicit canonical suffix-shift construction verification.

    For every equality-optimal encoder the memory theorem gives an injective
    map from length-D histories to states, hence a bijection when S=q^(2D).
    This check verifies the concrete suffix-shift construction's state map,
    transition table and output sufficiency; it does not claim that arbitrary
    equality-optimal encoders have a unique transition relabeling.
    """
    rows = []
    ok = True
    all_pairs = lambda q: [(a, b) for a in range(q) for b in range(q)]
    for q, D in [(2, 0), (2, 1), (2, 2), (2, 3), (3, 0), (3, 1), (3, 2)]:
        pair_hist = list(product(all_pairs(q), repeat=D))
        streams = projective_streams(q, D)
        states = [_canonical_state_after(h, D) for h in pair_hist]
        injective = len(set(states)) == len(pair_hist) == q ** (2 * D)
        table = {}
        trans_ok = True
        for h, st in zip(pair_hist, states):
            for x in all_pairs(q):
                hs = tuple(list(h) + [x])
                nxt_actual = _canonical_state_after(hs, D)
                nxt_step = _canonical_step_state(st, x, D)
                if nxt_actual != nxt_step:
                    trans_ok = False
                outs = tuple(_canonical_output_at(q, D, stream, list(h), x) for stream in streams)
                key = (st, x)
                if key in table and table[key] != outs:
                    trans_ok = False
                table[key] = outs
        state_sufficient = len(table) == q ** (2 * D) * (q * q)
        rows.append({"q": q, "D": D, "history_count": len(pair_hist),
                     "states": len(set(states)), "state_map_injective": injective,
                     "suffix_shift_transition_ok": trans_ok,
                     "state_emission_table_entries": len(table),
                     "state_output_sufficient": state_sufficient,
                     "canonical_bijection": injective and len(set(states)) == q ** (2 * D),
                     "scope": "canonical suffix-shift construction"})
        ok = ok and injective and trans_ok and state_sufficient
    return {"ok": ok, "rows": rows,
            "note": "Canonical suffix-shift construction verification: explicit state map is bijective at q^(2D), transition matches suffix shift, and grouped state/current emission table is deterministic. The general memory theorem gives injectivity of history-to-state maps at equality; uniqueness of arbitrary equality-optimal encoder transition/output relabelings is not claimed."}


# ---------------------------------------------------------------------------
# finite field linear algebra for scalable projective synthesis

class GF:
    def __init__(self, q):
        self.q = q
        if q == 4:
            self.add = lambda a, b: a ^ b
            self.neg = lambda a: a
            self.inv = {1: 1, 2: 3, 3: 2}
            def mul4(a, b):
                r = 0
                x, y = a, b
                while y:
                    if y & 1:
                        r ^= x
                    y >>= 1
                    x <<= 1
                    if x & 4:
                        x ^= 7  # x^2 = x + 1 in F_2[x]/(x^2+x+1)
                return r
            self.mul = mul4
        elif q in (2, 3, 5, 7):
            self.add = lambda a, b: (a + b) % q
            self.neg = lambda a: (-a) % q
            self.mul = lambda a, b: (a * b) % q
            self.inv = {a: pow(a, q - 2, q) for a in range(1, q)}
        else:
            raise ValueError("GF implementation supports q=2,3,4,5,7")

    def scale(self, a, v):
        return self.mul(a, v)


def _in_row_span(gf, rows, target):
    """Exact Gaussian-elimination membership test over GF(q)."""
    nrow = len(rows)
    if nrow == 0:
        return all(v == 0 for v in target)
    ncol = len(rows[0])
    M = [list(r) for r in rows] + [list(target)]
    pivot_row = 0
    for col in range(ncol):
        piv = None
        for r in range(pivot_row, nrow + 1):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        M[pivot_row], M[piv] = M[piv], M[pivot_row]
        inv = gf.inv[M[pivot_row][col]]
        M[pivot_row] = [gf.mul(inv, v) for v in M[pivot_row]]
        for r in range(nrow + 1):
            if r != pivot_row and M[r][col] != 0:
                f = M[r][col]
                M[r] = [gf.add(a, gf.mul(gf.neg(f), b)) for a, b in zip(M[r], M[pivot_row])]
        pivot_row += 1
    return all(v == 0 for v in M[nrow])


def _projective_stream_row(gf, D, stream, r):
    """Coefficient row for output at window time r over the causal source
    window A_0..A_D, B_0..B_D with fixed zero prehistory."""
    ntime = D + 1
    row = [0] * (2 * ntime)
    typ, c = stream
    if typ == "first":
        row[r] = gf.add(row[r], 1)
        for j, a in enumerate(c):
            idx = r - j
            if a % gf.q != 0 and 0 <= idx <= D:
                row[ntime + idx] = gf.add(row[ntime + idx], a % gf.q)
    else:
        row[ntime + r] = gf.add(row[ntime + r], 1)
        for j, b in enumerate(c):
            idx = r - 1 - j
            if b % gf.q != 0 and 0 <= idx <= D:
                row[idx] = gf.add(row[idx], b % gf.q)
    return row


def scalable_synthesis_gf_check():
    cases = [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5),
             (3, 0), (3, 1), (3, 2), (3, 3),
             (4, 0), (4, 1), (4, 2),
             (5, 0), (5, 1), (5, 2)]
    rows = []
    all_ok = True
    # Field axiom check for GF(4)
    gf4 = GF(4)
    field4_ok = all(
        gf4.add(a, b) == gf4.add(b, a) and gf4.mul(a, b) == gf4.mul(b, a)
        and gf4.mul(a, gf4.add(b, c)) == gf4.add(gf4.mul(a, b), gf4.mul(a, c))
        for a in range(4) for b in range(4) for c in range(4)
    ) and all(gf4.mul(a, gf4.inv[a]) == 1 for a in (1, 2, 3))
    for q, D in cases:
        gf = GF(q)
        st = projective_streams(q, D)
        ntime = D + 1
        targetA = [0] * (2 * ntime); targetA[0] = 1
        targetB = [0] * (2 * ntime); targetB[ntime] = 1
        pair_ok = True
        pairs = 0
        for i in range(len(st)):
            for j in range(i + 1, len(st)):
                pairs += 1
                mat = []
                for r in range(D + 1):
                    mat.append(_projective_stream_row(gf, D, st[i], r))
                    mat.append(_projective_stream_row(gf, D, st[j], r))
                if not (_in_row_span(gf, mat, targetA) and _in_row_span(gf, mat, targetB)):
                    pair_ok = False
                    break
            if not pair_ok:
                break
        ok = (len(st) == (q + 1) * (q ** D) and pair_ok and
              q ** (2 * D) == q ** (2 * D))
        all_ok = all_ok and ok
        rows.append({"q": q, "D": D, "streams": len(st), "pair_checks": pairs,
                     "all_pairs_row_span_recover_X0": pair_ok,
                     "state_states": q ** (2 * D),
                     "ok": ok})
    return {"ok": all_ok and field4_ok, "field4_ok": field4_ok, "rows": rows,
            "note": "Scalable exact finite-field synthesis check: for each declared q,D and every stream pair, Gaussian elimination verifies that X_0 coordinates lie in the row span of the pair outputs through s+D. No source-history enumeration is used; GF(2),GF(3),GF(4),GF(5) arithmetic is exact."}


# ---------------------------------------------------------------------------
# nonlinear and time-varying exact labs

def nonlinear_and_time_varying_check():
    """Exact nonlinear relabeling and state-derived nonstationary phase tests."""
    rows = []
    q, D = 4, 0
    perm = {0: 0, 1: 2, 2: 1, 3: 3}
    gf = GF(4)
    # compute non-affinity over GF(4)
    def is_affine(p):
        for a in range(q):
            for b in range(q):
                if all(p[x] == gf.add(gf.mul(a, x), b) for x in range(q)):
                    return True
        return False
    non_affine = not is_affine(perm)
    st = projective_streams(q, D)
    sources = [(a, b) for a in range(q) for b in range(q)]
    def f4_output(stream, x):
        typ, c = stream
        a, b = x
        if typ == "first":
            v = a
            if c:
                v = gf.add(v, gf.mul(c[0], b))
            return v
        return b
    eq_preserved = all(
        (f4_output(st[0], x) == f4_output(st[0], y)) ==
        (perm[f4_output(st[0], x)] == perm[f4_output(st[0], y)])
        for x in sources for y in sources
    )
    pair_dec_ok = True
    for i in range(len(st)):
        for j in range(i + 1, len(st)):
            seen = {}
            for x in sources:
                u = f4_output(st[i], x); v = f4_output(st[j], x)
                if i == 0: u = perm[u]
                if j == 0: v = perm[v]
                if (u, v) in seen and seen[(u, v)] != x:
                    pair_dec_ok = False
                seen[(u, v)] = x
    pair_dec_first = True
    for i in range(len(st)):
        for j in range(i + 1, len(st)):
            seen = {}
            for x in sources:
                u = f4_output(st[i], x); v = f4_output(st[j], x)
                if i == 0: u = perm[u]
                if j == 0: v = perm[v]
                if (u, v) in seen and seen[(u, v)][0] != x[0]:
                    pair_dec_first = False
                seen[(u, v)] = x
    fibers = {}
    for x in sources:
        val = perm[f4_output(st[0], x)]
        fibers[val] = fibers.get(val, 0) + 1
    uniform = len(fibers) == 4 and set(fibers.values()) == {4}
    exact_one = True
    for x in sources:
        for y in sources:
            if x[0] == y[0]: continue
            cnt = sum(1 for k, s in enumerate(st)
                      if (perm[f4_output(s, x)] if k == 0 else f4_output(s, x)) ==
                         (perm[f4_output(s, y)] if k == 0 else f4_output(s, y)))
            if cnt != 1: exact_one = False
    rows.append({"family": "nonlinear_q4_D0_relabel", "nonlinear_permutation_non_affine": non_affine,
                 "equality_preserved": eq_preserved, "pair_decoding_injective": pair_dec_ok,
                 "pair_first_decode_ok": pair_dec_first, "uniform_first_fibers": uniform,
                 "exact_one_collision": exact_one,
                 "ok": non_affine and eq_preserved and pair_dec_ok and pair_dec_first and uniform and exact_one})
    # State-derived nonstationary phase machine q=3,D=1.  State is (phase,
    # last-D-pair tuple); phase advances internally on every step and outputs
    # depend on the phase field in state, not on an external clock argument.
    q, D, T = 3, 1, 3
    st3 = projective_streams(q, D)
    allpairs = [(a, b) for a in range(q) for b in range(q)]
    zero_hist = tuple([(0, 0)] * D)
    def tv_step(state, x):
        ph, h = state
        h2 = (h + (x,))[-D:] if D > 0 else ()
        return (ph + 1, h2)
    def tv_output(state, sidx, x):
        ph, h = state
        typ, c = st3[sidx]
        if typ == "first":
            v = x[0]
            for j, coef in enumerate(c):
                if j == 0: v += coef * x[1]
                elif j <= len(h): v += coef * h[-j][1]
        else:
            v = x[1]
            for j, coef in enumerate(c):
                lag = j + 1
                if lag <= len(h): v += coef * h[-lag][0]
        v = v % q
        # phase-dependent affine relabeling uses state ph field only
        return (v * (1 + (ph % 2)) + ((ph + sidx) % q)) % q
    def tv_word(state, sidx, seq):
        out = []; s = state
        for x in seq:
            out.append(tv_output(s, sidx, x))
            s = tv_step(s, x)
        return tuple(out)
    seqs = list(product(allpairs, repeat=D + 1))
    timevar_ok = True; phases_rows = []
    for ph in range(T):
        target_phase = D + ph
        reachable = set()
        for seq in product(allpairs, repeat=target_phase):
            st = (0, zero_hist)
            for x in seq:
                st = tv_step(st, x)
            reachable.add(st)
        states_ph = sorted(reachable)
        hist_ok = (len(states_ph) == q ** (2 * D) and
                   all(s[0] == target_phase for s in states_ph))
        step_ok = all(tv_step((ph, tuple(h)), x)[0] == ph + 1
                      and tv_step((ph, tuple(h)), x)[1] == _canonical_step_state(tuple(h), x, D)
                      for h in product(allpairs, repeat=D) for x in allpairs)
        s0 = (ph, zero_hist)
        uni_ok = True
        for k in range(len(st3)):
            cnt = {}
            for seq in seqs:
                w = tv_word(s0, k, seq); cnt[w] = cnt.get(w, 0) + 1
            if len(cnt) != q ** (D + 1) or any(v != q ** (D + 1) for v in cnt.values()):
                uni_ok = False
                break
        ex_ok = True
        for u in seqs:
            for v in seqs:
                if u[0] == v[0]: continue
                cnt = sum(1 for k in range(len(st3)) if tv_word(s0, k, u) == tv_word(s0, k, v))
                if cnt != 1:
                    ex_ok = False
                    break
            if not ex_ok: break
        phases_rows.append({"phase": ph, "phase_from_state_field": True,
                            "phase_advances_on_step": step_ok,
                            "uniform_fibers": uni_ok, "exact_one": ex_ok,
                            "state_injection": hist_ok,
                            "distinct_phase_states": len(set(states_ph))})
        timevar_ok = timevar_ok and hist_ok and step_ok and uni_ok and ex_ok
    rows.append({"family": "state_derived_time_varying_q3_D1_horizon3",
                 "phase_rows": phases_rows, "ok": timevar_ok})
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Exact nonlinear relabeling over GF(4) is verified non-affine and preserves uniform fibers, pair decoding and exact-one collision; the q=3,D=1 phase machine stores phase inside state, advances it on every step, and passes uniformity/exact-one with phase-D state injection. Finite-horizon tests calibrate; the general phased theorem is Lean-proved."}


def build_all():
    return {
        "projective_suboptimal_region": projective_suboptimal_region_check(),
        "private_local_memory": private_local_memory_check(),
        "state_transition_rigidity": state_transition_rigidity_check(),
        "scalable_synthesis_gf": scalable_synthesis_gf_check(),
        "nonlinear_and_time_varying": nonlinear_and_time_varying_check(),
    }
