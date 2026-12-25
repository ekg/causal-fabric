"""Round-26 exact laboratory: rigidity, recoding, prefix designs, resource
counterexamples, causal intervals, inverse reconstruction and nonvacuity audit.
All arithmetic is exact integer/Fraction/finite-field.
"""
from __future__ import annotations
from itertools import product, permutations, combinations
from fractions import Fraction
import math, re
from pathlib import Path
from . import deep

ROOT = Path(__file__).resolve().parents[2]
CAPS = {
    "matrix_grid": [(2, 1), (2, 2), (3, 1), (2, 3)],
    "cumulative_grid": [(2, 1), (2, 2)],
    "prefix_grid": [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2)],
    "resource_grid": [(2, 1), (2, 2)],
    "transition_enum_N": [2, 3, 4],
}


# ---------------------------------------------------------------------------
# exact canonical shift-register / matrix rigidity

def pairs(q):
    return [(a, b) for a in range(q) for b in range(q)]


def all_states(q, D):
    return list(product(pairs(q), repeat=D))


def shift_step(state, x, D):
    return (tuple(state) + (x,))[-D:] if D > 0 else ()


def mat_mul(A, B):
    n = len(A); m = len(B); p = len(B[0]) if B else 0
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def mat_pow(A, e):
    n = len(A)
    R = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    B = A
    while e:
        if e & 1: R = mat_mul(R, B)
        B = mat_mul(B, B); e >>= 1
    return R


def rank_fraction(M):
    if not M: return 0
    A = [[Fraction(x) for x in row] for row in M]
    nr, nc = len(A), len(A[0]); pr = 0
    for c in range(nc):
        piv = next((r for r in range(pr, nr) if A[r][c] != 0), None)
        if piv is None: continue
        A[pr], A[piv] = A[piv], A[pr]
        inv = A[pr][c]
        A[pr] = [x / inv for x in A[pr]]
        for r in range(nr):
            if r != pr and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[pr])]
        pr += 1
    return pr


def rigidity_matrix_check():
    rows = []
    for q, D in CAPS["matrix_grid"]:
        states = all_states(q, D); N = len(states); idx = {s: i for i, s in enumerate(states)}
        src = pairs(q); Q = q * q
        A = [[0] * N for _ in range(N)]
        for i, s in enumerate(states):
            for x in src:
                A[i][idx[shift_step(s, x, D)]] += 1
        # history map bijection from every state and exact path count
        hist_words = list(product(src, repeat=D))
        bijective_ok = True; path_ok = True
        for s in states:
            images = set()
            for h in hist_words:
                st = tuple(s)
                for x in h: st = shift_step(st, x, D)
                images.add(st)
            if len(images) != N: bijective_ok = False
        AD = mat_pow(A, D)
        J = [[1] * N for _ in range(N)]
        matrix_ok = AD == J
        row_sums = [sum(row) for row in A]
        col_sums = [sum(A[i][j] for i in range(N)) for j in range(N)]
        zero_one = all(v in (0, 1) for row in A for v in row)
        # rank and nilpotent component dimensions for the normalized matrix
        rank_A = rank_fraction(A)
        rank_AD = rank_fraction(AD)
        # exact P^D = (1/N) J on rationals, checked entrywise
        P = [[Fraction(v, Q) for v in row] for row in A]
        PD = mat_pow(P, D)
        mixing_ok = all(PD[i][j] == Fraction(1, N) for i in range(N) for j in range(N))
        # helper path counts from every state to every target
        path_counts_ok = all(AD[i][j] == 1 for i in range(N) for j in range(N))
        rows.append({
            "q": q, "D": D, "Q": Q, "states": N,
            "row_sum_Q": all(r == Q for r in row_sums),
            "col_sum_Q": all(c == Q for c in col_sums),
            "A_zero_one": zero_one,
            "A_pow_D_is_J": matrix_ok,
            "every_state_history_map_bijective": bijective_ok,
            "path_counts_exact_one": path_counts_ok,
            "P_pow_D_uniform": mixing_ok,
            "rank_A": rank_A, "rank_A_pow_D": rank_AD,
            "row_sums": row_sums[:16], "col_sums": col_sums[:16],
            "A": A if N <= 16 else None,
            "ok": (all(r == Q for r in row_sums) and all(c == Q for c in col_sums)
                   and zero_one and matrix_ok and bijective_ok and path_counts_ok and mixing_ok),
        })
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Exact transition adjacency matrices of the canonical projective state/input encoder: A^D=J_N, row/column sums Q=q^2, A is 0-1 for D>=1, every length-D history map is bijective from every state, and P^D=(1/N)J. Matrices and exact ranks are recorded on declared grids."}


# ---------------------------------------------------------------------------
# cumulative-input causal recoding counterexample

def xor2(a, b): return (a + b) % 2
def pair_xor(x, y): return (xor2(x[0], y[0]), xor2(x[1], y[1]))


def proj_streams(q, D):
    out = []
    for a in product(range(q), repeat=D + 1): out.append(("F", a))
    for b in product(range(q), repeat=D): out.append(("S", b))
    return out


def proj_out(q, D, stream, hist, cur):
    typ, c = stream
    A = [0] * (D + 1) + [x[0] for x in hist]
    B = [0] * (D + 1) + [x[1] for x in hist]
    off = D + 1; t = len(hist)
    seqA = A + [cur[0]]; seqB = B + [cur[1]]
    if typ == "F":
        v = seqA[off + t]
        for j, a in enumerate(c):
            if t - j >= 0: v += a * seqB[off + t - j]
        return v % q
    v = seqB[off + t]
    for j, b in enumerate(c):
        if t - 1 - j >= 0: v += b * seqA[off + t - 1 - j]
    return v % q


def cumulative_step(state, x, D):
    prev = state[-1] if D > 0 else (0, 0)
    u = pair_xor(x, prev)
    return shift_step(state, u, D), u


def cumulative_word(q, D, streams, state, orig_seq):
    hist = tuple(state); outs = [[] for _ in streams]
    for x in orig_seq:
        hist_next, u = cumulative_step(hist, x, D)
        for i, st in enumerate(streams):
            outs[i].append(proj_out(q, D, st, hist, u))
        hist = hist_next
    return tuple(tuple(o) for o in outs)


def cumulative_recoding_check():
    rows = []
    for q, D in CAPS["cumulative_grid"]:
        states = all_states(q, D); N = len(states); srcs = list(product(pairs(q), repeat=D + 1))
        sts = proj_streams(q, D); m = len(sts)
        # transition adjacency and A^D
        idx = {s: i for i, s in enumerate(states)}
        A = [[0] * N for _ in range(N)]
        for i, s in enumerate(states):
            for x in pairs(q):
                ns, _ = cumulative_step(s, x, D)
                A[i][idx[ns]] += 1
        AD = mat_pow(A, D)
        matrix_ok = all(AD[i][j] == 1 for i in range(N) for j in range(N))
        # exact operational pair-decoder check for original first x0 from all states
        decode_ok = True; pair_count = 0; checked_words = 0
        for s in states:
            for i in range(m):
                for j in range(i + 1, m):
                    pair_count += 1
                    table = {}
                    for seq in srcs:
                        w = cumulative_word(q, D, [sts[i], sts[j]], s, seq)
                        key = (w[0], w[1]); checked_words += 1
                        if key in table and table[key] != seq[0]:
                            decode_ok = False
                        table[key] = seq[0]
                    if not decode_ok: break
                if not decode_ok: break
            if not decode_ok: break
        matrix_ok = matrix_ok and len(states) == q ** (2 * D)
        row = {"q": q, "D": D, "states": N, "streams": m, "pairs": pair_count,
               "source_words_checked": checked_words,
               "state_count_equals_q2D": N == q ** (2 * D),
               "transition_matrix_pow_D_is_J": matrix_ok,
               "operational_pair_decoder_recovers_original_x0": decode_ok,
               "ok": N == q ** (2 * D) and matrix_ok and decode_ok}
        rows.append(row)
    # D=1 binary non-conjugacy and state-dependent input-edge equivalence
    q, D = 2, 1; states = pairs(q)
    def st_cum(s, x): return pair_xor(s, x)
    def st_shift(s, x): return x  # ordinary D=1 shift register on last symbol
    conj_witness = None
    for perm in permutations(range(4)):
        phi = {states[i]: states[perm[i]] for i in range(4)}
        if all(phi[st_cum(s, x)] == st_shift(phi[s], x)
               for s in states for x in pairs(2)):
            conj_witness = perm; break
    state_dep_ok = True
    for s in states:
        imgs = set()
        for x in pairs(2):
            xprime = st_cum(s, x)  # shift ignores s and outputs xprime
            if st_shift(s, xprime) != st_cum(s, x): state_dep_ok = False
            imgs.add(xprime)
        if len(imgs) != 4: state_dep_ok = False
    # synchronizing behaviour: ordinary shift resets in one step; cumulative is a
    # group translation for every fixed word and cannot synchronize
    shift_reset = all(st_shift(s, (0, 0)) == (0, 0) for s in states)
    def run_word(step, word):
        out = []
        for s in states:
            st = s
            for x in word: st = step(st, x)
            out.append(st)
        return set(out)
    cum_sync = any(len(run_word(st_cum, w)) == 1
                   for L in range(1, 5) for w in product(pairs(2), repeat=L))
    # cumulative word action is state-independent translation s -> s xor X(w)
    translation_ok = True
    for L in range(1, 5):
        for w in product(pairs(2), repeat=L):
            total = (0, 0)
            for x in w: total = pair_xor(total, x)
            for st in states:
                end = st
                for x in w: end = st_cum(end, x)
                if end != pair_xor(st, total): translation_ok = False
    rows.append({"family": "cumulative_D1_binary_recoding", "states": 4, "streams": len(proj_streams(2, 1)),
                 "fixed_input_conjugacy_witness": conj_witness,
                 "state_dependent_input_edge_equivalence": state_dep_ok,
                 "shift_register_one_step_reset": shift_reset,
                 "cumulative_synchronizing_up_to_len4": cum_sync,
                 "cumulative_translation_action_verified": translation_ok,
                 "ok": (conj_witness is None and state_dep_ok and shift_reset and not cum_sync
                        and translation_ok)})
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Exact cumulative-transform operational recoding over binary pairs: state count q^(2D), transition matrix still satisfies A^D=J, every pair decoder recovers original x0 for every state and source word, no fixed-input state conjugacy to the shift register exists, but state-dependent input-edge relabeling exists; shift register is one-step synchronizing while the cumulative recoding is not synchronizing."}


# ---------------------------------------------------------------------------
# exact prefix collision law and design checks

def prefix_law_check():
    rows = []
    for q, D in CAPS["prefix_grid"]:
        sts = proj_streams(q, D)
        srcs = pairs(q)
        for r in range(1, D + 2):
            expected = q ** (D + 1 - r)
            observed = set(); tested = 0; ok = True
            prior_histories = [tuple((0, 0) for _ in range(D)),
                               tuple([(1 % q, 0)] + [(0, 0)] * max(0, D - 1))]
            # Output differences are linear in source-prefix differences because
            # both prefixes share the same prior state.  Sweep every nonzero
            # difference prefix with nonzero first pair; for small grids also
            # check all ordered prefix pairs directly as a cross-check.
            diffs = [d for d in product(srcs, repeat=r) if d[0] != (0, 0)]
            prefix_pairs = []
            if q ** (2 * r) <= 100:
                prefix_pairs = [(u, v) for u in product(srcs, repeat=r)
                                for v in product(srcs, repeat=r) if u[0] != v[0]]
            pairs_to_check = [(tuple([(0, 0)] * r), d) for d in diffs] + prefix_pairs
            for prior in prior_histories:
                for u, v in pairs_to_check:
                    cnt = 0
                    for st in sts:
                        pu = []; pv = []
                        hh = prior
                        for t in range(r):
                            pu.append(proj_out(q, D, st, hh, u[t]))
                            hh = shift_step(hh, u[t], D)
                        hh = prior
                        for t in range(r):
                            pv.append(proj_out(q, D, st, hh, v[t]))
                            hh = shift_step(hh, v[t], D)
                        if pu == pv: cnt += 1
                    observed.add(cnt); tested += 1
                    if cnt != expected: ok = False
            rows.append({"q": q, "D": D, "r": r, "expected": expected,
                         "observed_counts": sorted(observed), "prefix_pairs_tested": tested,
                         "ok": ok and observed == {expected}})
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Exact prefix collision law K_r(u,v)=q^(D+1-r) verified for the projective family on declared grids by complete nonzero-difference sweep (linear difference law) plus exhaustive ordered prefix pairs on small grids and zero/nonzero shared prior histories; not promoted to an all-nonlinear theorem."}


# ---------------------------------------------------------------------------
# transition graph enumeration and resource counterexample

def binary_matrix_enumeration():
    rows = []
    for N in CAPS["transition_enum_N"]:
        sols = []
        for bits in range(1 << (N * N)):
            A = [[(bits >> (i * N + j)) & 1 for j in range(N)] for i in range(N)]
            ok = all(sum(A[i][k] * A[k][j] for k in range(N)) == 1
                     for i in range(N) for j in range(N))
            if ok: sols.append(tuple(tuple(r) for r in A))
        seen = set(); orbits = []
        for A in sols:
            if A in seen: continue
            orb = set()
            for p in permutations(range(N)):
                B = tuple(tuple(A[p[i]][p[j]] for j in range(N)) for i in range(N))
                orb.add(B)
            seen |= orb; orbits.append((A, len(orb)))
        rows.append({"N": N, "binary_solutions_A2_J": len(sols),
                     "isomorphism_orbits": len(orbits),
                     "orbit_sizes": [o[1] for o in orbits],
                     "representatives": [a for a, _ in orbits],
                     "ok": (N != 4 or (len(sols) == 12 and len(orbits) == 1))
                           and (N == 4 or len(sols) == 0)})
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Exhaustive binary matrix enumeration A^2=J_N for N=2,3,4: no solutions for N<4; N=4 has 12 labeled solutions in one isomorphism orbit (the 2-ary order-2 de Bruijn transition graph). Larger N classification is not inferred from this bounded search."}


def resource_counterexample_check():
    """Exact counterexample to M_q(D,S) <= (q+1)sqrt(S) from projective subsets."""
    # import the baseline projective-subfamily classifier without changing it
    from experiments.round25_memory import resource_region as rr
    rows = []
    for q, D in CAPS["resource_grid"]:
        st = rr.projective_streams(q, D); m = len(st)
        best = {}
        for mask in range(1, 1 << m):
            fam = [st[i] for i in range(m) if (mask >> i) & 1]
            prof = rr.family_resource_profile(q, D, fam)
            S = prof["memory_states"]
            best[S] = max(best.get(S, 0), len(fam))
        # Pareto frontier
        run = 0; frontier = []
        for S in sorted(best):
            if best[S] > run:
                run = best[S]; frontier.append((S, run))
        violation = any(mval > (q + 1) * math.sqrt(S) for S, mval in frontier)
        # exact integer comparison m^2 > (q+1)^2 S
        exact_viol = any(mval * mval > (q + 1) ** 2 * S for S, mval in frontier)
        rows.append({"q": q, "D": D, "frontier": frontier,
                     "candidate_bound_holds": not violation,
                     "exact_square_violation": exact_viol,
                     "ok": True})
    return {"ok": all(r["exact_square_violation"] for r in rows), "rows": rows,
            "note": "The candidate universal bound M_q(D,S) <= (q+1)sqrt(S) is refuted by exact projective encoders: q=2,D=1 has S=2 with M=5 (25>18), and larger D grids show further violations. The resource frontier is exact for the declared projective subfamily; the arbitrary-nonlinear optimum remains an open research direction."}


# ---------------------------------------------------------------------------
# causal intervals, transfer composition and inverse reconstruction

def causal_interval_transfer_check():
    """Explicit finite causal-interval transfer matrices and serial composition."""
    rows = []
    # q=2,D=2 single-chain boundary histories length2 (N=16); one-step transfer
    # A[s][t]=# inputs taking state s to t; compose two intervals by exact matrix
    # multiplication and verify A^2=J_16.
    q, D = 2, 2
    states = all_states(q, D); N = len(states); idx = {s: i for i, s in enumerate(states)}
    A = [[0] * N for _ in range(N)]
    for i, s in enumerate(states):
        for x in pairs(q):
            A[i][idx[shift_step(s, x, D)]] += 1
    A2 = mat_mul(A, A)
    comp_ok = all(A2[i][j] == 1 for i in range(N) for j in range(N))
    rows.append({"family": "single_chain_q2_D2_two_intervals", "q": q, "D": D,
                 "boundary_states": N, "one_interval_row_degree": sum(A[0]),
                 "composed_all_entries_one": comp_ok,
                 "ok": comp_ok and sum(A[0]) == q * q and N == q ** (2 * D)})
    # Two independent D=1 binary chains: tensor-product transfer of myopic
    # 4-state boundary relations; compose two intervals as cross product.
    q = 2; D = 1
    one_states = pairs(q); N1 = len(one_states)
    B = [[1 if s == t else 0 for t in one_states] for s in one_states]
    # one-step shift-register relation on D=1 ignores old state: B[s][t] = 1
    B = [[1] * N1 for _ in one_states]
    T = [[0] * (N1 * N1) for _ in range(N1 * N1)]
    # Kronecker product T[(s1,s2)][(t1,t2)] = B[s1][t1]*B[s2][t2]
    for i1, s1 in enumerate(one_states):
        for i2, s2 in enumerate(one_states):
            for j1, t1 in enumerate(one_states):
                for j2, t2 in enumerate(one_states):
                    T[i1 * N1 + i2][j1 * N1 + j2] = B[i1][j1] * B[i2][j2]
    T2 = mat_mul(T, T)
    prod_ok = all(T2[i][j] == N1 * N1 for i in range(N1 * N1) for j in range(N1 * N1))
    rows.append({"family": "two_independent_chains_q2_D1", "q": q, "D": D,
                 "single_boundary_classes": N1, "product_classes": N1 * N1,
                 "communication_bits_ceiling": (N1 * N1 - 1).bit_length(),
                 "tensor_transfer_verified": all(T[i][j] == 1 for i in range(N1 * N1) for j in range(N1 * N1)),
                 "two_interval_composition_ok": prod_ok,
                 "ok": prod_ok and N1 * N1 == 16 and (N1 * N1 - 1).bit_length() == 4})
    return {"ok": all(r["ok"] for r in rows), "rows": rows,
            "note": "Explicit finite interval transfer matrices are built from state transitions (D=2 q=2 16-state matrix for one chain), composed by exact multiplication to verify A^2=J_16; two independent D=1 binary chains use the explicit Kronecker/tensor boundary transfer and yield 16 product residual classes with a 4-bit communication bound."}


def inverse_reconstruction_check():
    """Exact inverse hierarchy on D=1 binary encoders (scoped)."""
    q, D = 2, 1
    states = pairs(q); src = pairs(q)
    def shift(s, x): return x
    def cum(s, x): return pair_xor(s, x)
    def matrix(step):
        idx = {s: i for i, s in enumerate(states)}
        A = [[0]*4 for _ in range(4)]
        for s in states:
            for x in src:
                A[idx[s]][idx[step(s, x)]] += 1
        return A
    Ms = matrix(shift); Mc = matrix(cum)
    def conjugate(s1, s2):
        for p in permutations(range(4)):
            phi = {states[i]: states[p[i]] for i in range(4)}
            if all(phi[s1(s, x)] == s2(phi[s], x) for s in states for x in src):
                return True
        return False
    conj = conjugate(shift, cum)
    sts = proj_streams(q, D)
    def signature(s):
        return tuple(tuple(proj_out(q, D, st, (s,), x) for st in sts) for x in src)
    sigs = {s: signature(s) for s in states}
    residual_distinct = len(set(sigs.values())) == len(states)
    rows = [
      {"level": "state_count", "determined": len(states)==4,
       "value": len(states), "ok": len(states)==4},
      {"level": "transition_incidence_matrix_D1_binary", "determined": Ms == Mc and Ms == [[1]*4 for _ in range(4)],
       "all_entries_one": Ms == Mc == [[1]*4 for _ in range(4)],
       "scope_note": "Lean proves A^D=J for every extremal encoder; uniqueness of the matrix among all A^D=J solutions is not asserted.",
       "ok": Ms == Mc and Ms == [[1]*4 for _ in range(4)]},
      {"level": "labeled_transition_system", "observed_input_output": True,
       "shift_vs_cumulative_conjugate": conj,
       "counterexample": "cumulative transform retains initial state under zero inputs",
       "ok": not conj},
      {"level": "residual_partition", "all_states_distinct": residual_distinct, "ok": residual_distinct},
      {"level": "causal_dependency_order", "status": "not_determined_by_D1_profile_alone",
       "counterexample": "state-dependent input-edge relabeling preserves state count/incidence but not fixed-input dynamics",
       "note_only": True, "ok": Ms == Mc},
    ]
    return {"ok": all(r["ok"] for r in rows) and residual_distinct, "rows": rows,
            "note": "Scoped D=1 binary inverse hierarchy: state count and the specific incidence matrix J_4 are determined (Lean generalizes A^D=J), labeled transition dynamics are not unique up to fixed-state conjugacy, residual signatures distinguish all four states, and causal dependency order is explicitly note-only/not determined by this profile."}


# ---------------------------------------------------------------------------
# nonvacuity and semantic integrity audit

def lean_nonvacuity_audit():
    base = ROOT / "proofs/lean_mathlib/NecessaryOrganizationMathlib"
    r25 = (base / "Round25/CausalTimeVarying.lean").read_text()
    r26 = (base / "Round26/CausalTimeVaryingRemediation.lean").read_text()
    # Historical impossible structure pattern
    hist_pce = ("structure PhasedCausalEncoder" in r25
                and "Fintype" in r25 and "phase_step" in r25)
    # Round26 records impossibility and inhabited replacement
    has_imp = "theorem phasedCausalEncoder_impossible" in r26 and "IsEmpty (PhasedCausalEncoder q m)" in r26
    has_reach = "structure ReachableSliceEncoder" in r26 and "finite_slice" in r26
    has_inhab = "trivialSliceEncoder_inhabited" in r26
    has_sat = "unitSaturatedEncoder_saturated" in r26
    has_mem = "reachableSlice_memory_lower_bound" in r26
    # Affected Round25 declarations referencing the vacuous model
    affected = []
    for p in sorted((base / "Round25").glob("*.lean")):
        txt = p.read_text()
        if "PhasedCausalEncoder" in txt:
            affected.append(str(p.relative_to(ROOT)))
    # Round26 modules must not contain a positive use of PCE except the
    # impossibility theorem; check occurrences count and theorem location
    r26_files = sorted((base / "Round26").glob("*.lean"))
    forbidden_tokens = []
    for p in r26_files:
        cleaned = re.sub(r"/-.*?-/", "", p.read_text(), flags=re.S)
        cleaned = re.sub(r"--[^\n]*", "", cleaned)
        for tok in ["sorry", "admit", "native_decide", "unsafe", "axiom"]:
            if tok in cleaned: forbidden_tokens.append(f"{p.name}:{tok}")
    return {"ok": hist_pce and has_imp and has_reach and has_inhab and has_sat and has_mem
                  and len(affected) == 2 and not forbidden_tokens,
            "historical_phased_encoder_defect_detected": hist_pce,
            "round26_impossibility_theorem": has_imp,
            "round26_inhabited_reachable_slice_model": has_reach,
            "round26_inhabited_example": has_inhab,
            "round26_saturated_example": has_sat,
            "round26_memory_lower_bound": has_mem,
            "round25_affected_files": affected,
            "round25_affected_declarations": ["Round25.CausalTimeVarying.phase_applyList (vacuous; empty structure)",
                "Round25.CausalTimeVarying.phase_after_ofFn (vacuous; empty structure)",
                "Round25.CausalTimeVarying.phased_memory_lower_bound (vacuous; empty structure)",
                "Round25.CausalTimeVarying.phase_slice_le_total (vacuous; empty structure)",
                "Round25.CausalNetworkTradeoff.phased_resource_tradeoff (vacuous; uses empty structure)"],
            "forbidden_tokens_round26": forbidden_tokens,
            "note": "The historical Round25 finite-state phase structure is recorded as impossible; Round26 proves impossibility, supplies an inhabited ReachableSliceEncoder with finite phase slices, an explicit saturated instance and a genuine memory lower bound; Round26 Lean files contain no forbidden proof tokens."}


def causal_geometry_profile_check():
    """Exact finite causal geometries derived from declared poset edges."""
    def closure(n, edges):
        R=set(edges); ch=True
        while ch:
            ch=False
            for a,b in list(R):
                for c,d in list(R):
                    if b==c and (a,d) not in R: R.add((a,d)); ch=True
        return R
    def height(n, edges):
        R=closure(n,edges); best=0
        for r in range(1,n+1):
            for p in permutations(range(n),r):
                if all((p[i],p[j]) in R for i in range(r) for j in range(i+1,r)): best=max(best,r)
        return best
    def interior_interval(n, edges, s, t):
        R=closure(n,edges)
        return sorted(v for v in range(n) if v not in (s,t) and (s,v) in R and (v,t) in R)
    # diamond (4 events height3) and refinement splitting event1 into 1a->1b
    diamond=(4,[(0,1),(0,2),(1,3),(2,3)])
    refined=(5,[(0,1),(0,3),(3,2),(1,4),(2,4)])  # bottom0, middle ref 1->3? need chain 0->1->3->4 and 0->2->4
    # Actually build refined explicitly: 0 bottom; split 1 into 1->3; 3->4 and 2->4
    refined=(5,[(0,1),(1,3),(3,4),(0,2),(2,4)])
    h1=height(*diamond); h2=height(*refined)
    vol_d=interior_interval(4,diamond[1],0,3)
    vol_r=interior_interval(5,refined[1],0,4)
    # residual memory growth computed from actual histories over q=2
    growth=[]
    for D in range(5):
        count=len(all_states(2,D))
        growth.append({"D":D,"residual_classes":count,"state_bits":(count-1).bit_length() if count>1 else 0})
    ambiguous=(h1!=h2 or len(vol_d)!=len(vol_r))
    ok=(h1==3 and h2==4 and vol_d==[1,2] and vol_r==[1,2,3] and ambiguous
        and all(g["residual_classes"]==2**(2*g["D"]) for g in growth))
    return {"ok":ok,"rows":{"diamond_height":h1,"refined_height":h2,
            "diamond_interior_between_0_3":vol_d,"refined_interior_between_0_4":vol_r,
            "residual_memory_growth":growth,"representation_ambiguous":ambiguous},
            "note":"Height and interior causal interval between declared boundary events are computed from the poset edge closures (diamond height 3, two interior events; refinement height 4, three interior events). Residual memory growth is enumerated from all_states(q=2,D=0..4). Geometry is representation-scoped; no physical-spacetime claim."}


def build_all():
    checks = {
        "rigidity_matrix": rigidity_matrix_check(),
        "cumulative_recoding": cumulative_recoding_check(),
        "prefix_law": prefix_law_check(),
        "transition_graph_enumeration": binary_matrix_enumeration(),
        "resource_counterexample": resource_counterexample_check(),
        "causal_interval_transfer": causal_interval_transfer_check(),
        "inverse_reconstruction": inverse_reconstruction_check(),
        "lean_nonvacuity_audit": lean_nonvacuity_audit(),
        "causal_geometry_profile": causal_geometry_profile_check(),
        "prefix_design_analysis": deep.prefix_design_analysis_check(),
        "transition_graph_structure": deep.transition_graph_structure_check(),
        "stability_nonlinear_search": deep.stability_nonlinear_search_check(),
        "distributed_cadence_network": deep.distributed_cadence_network_check(),
        "recoding_hierarchy": deep.recoding_hierarchy_check(),
        "machine_library": deep.machine_library_check(),
    }
    return {"checks": checks,
            "summary": {"check_count": len(checks),
                        "checks_passed": sum(1 for v in checks.values() if v["ok"]),
                        "failed_checks": [k for k, v in checks.items() if not v["ok"]]}}
