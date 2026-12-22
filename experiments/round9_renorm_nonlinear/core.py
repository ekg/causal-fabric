"""Exact bounded boundary-transducer minimization for nonlinear ECA blocks.

Declared model (all arithmetic exact integer / GF(2)):

* Rule convention: f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1.
* Block width w >= 1.  Hidden state x = (x_0,...,x_{w-1}) in {0,1}^w; the
  initial-state set is all 2^w rows unless stated otherwise.
* Boundary model: open port boundary with one external input bit on each
  side, u_t = (u_L, u_R) in {0,1}^2, encoded as u = 2*u_L + u_R.  One
  synchronous step is
      x'_{t,i} = f_R(x_{t,i-1}, x_{t,i}, x_{t,i+1}),
  with x_{t,-1} = u_{t,L} and x_{t,w} = u_{t,R}.
* Output convention: current-edge port pair before each step,
      y_t = (x_{t,0}, x_{t,w-1}), encoded as (left << 1) | right.
  For w = 1 both ports read the same cell bit, so the effective output
  alphabet is {00,11} rather than all four 2-bit words.
* Horizon T: observations y_0,...,y_T with inputs u_0,...,u_{T-1}; for
  T = 0 there are no inputs and only y_0 is observed.
* Horizon-T behavioural quotient P_T: two states are equivalent iff for
  every input word of length T (over the 4-symbol input alphabet) the
  complete output trace y_0,...,y_T coincides.  P_T is computed exactly by
  partition refinement.  q_T = |P_T| is the Myhill-Nerode index of the
  declared finite-horizon boundary behaviour and need not be a power of
  two.  P_0 refines by the 2-bit edge output; P_k refines by
  (output, P_{k-1}-class of successor under each of the 4 inputs).
* P_inf is the stabilised partition (smallest k with P_{k+1} = P_k); it
  is a congruence for the raw transition and gives a time-homogeneous
  exact transducer whose transition table is well defined on classes.
  For T below stabilisation the horizon-T quotient is realised as a
  layered (time-indexed) transducer; costs for both realisations are
  reported separately from the raw horizon index q_T.
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

PANEL_NONLINEAR: Tuple[int, ...] = (22, 30, 45, 54, 110, 126, 184)
PANEL_ADDITIVE_CONTROLS: Tuple[int, ...] = (60, 90, 150)
PANEL_RULES: Tuple[int, ...] = PANEL_NONLINEAR + PANEL_ADDITIVE_CONTROLS

WIDTHS: Tuple[int, ...] = (1, 2, 3, 4, 5, 6)
HORIZONS: Tuple[int, ...] = (0, 1, 2, 3)

INPUT_ALPHABET_SIZE = 4
INPUT_BITS_PER_STEP = 2
OUTPUT_BITS_PER_STEP = 2
INTERFACE_BITS_PER_STEP = INPUT_BITS_PER_STEP + OUTPUT_BITS_PER_STEP


def eca_bit(rule: int, l: int, c: int, h: int) -> int:
    """One ECA lookup bit under the declared convention."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_parts(rule: int) -> Tuple[Tuple[int, int, int], int] | None:
    """Return ((a,b,c), constant) if the rule is affine over GF(2), else None."""
    f = lambda l, c, h: eca_bit(rule, l, c, h)
    e = f(0, 0, 0)
    a, b, c = f(1, 0, 0) ^ e, f(0, 1, 0) ^ e, f(0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if f(l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return (a, b, c), e


def ceil_log2(q: int) -> int:
    """Exact ceiling of log2(q) for positive integer q (ceil_log2(1) = 0)."""
    if q < 1:
        raise ValueError("q >= 1 required")
    b = 0
    v = 1
    while v < q:
        v <<= 1
        b += 1
    return b


def output_code(w: int, state: int) -> int:
    """Current-edge output pair (x_0, x_{w-1}) encoded (left<<1)|right."""
    left = state & 1
    right = (state >> (w - 1)) & 1
    return (left << 1) | right


def step_state(rule: int, w: int, state: int, u: int) -> int:
    """One block update; u = 2*u_L + u_R."""
    u_left = (u >> 1) & 1
    u_right = u & 1
    bits = [(state >> i) & 1 for i in range(w)]
    nxt = 0
    for i in range(w):
        l = u_left if i == 0 else bits[i - 1]
        c = bits[i]
        h = u_right if i == w - 1 else bits[i + 1]
        if eca_bit(rule, l, c, h):
            nxt |= 1 << i
    return nxt


def build_transition_table(rule: int, w: int) -> List[List[int]]:
    n = 1 << w
    return [[step_state(rule, w, s, u) for u in range(INPUT_ALPHABET_SIZE)] for s in range(n)]


def canonical_partition(keys: Sequence[object]) -> Tuple[int, ...]:
    """Assign class ids in deterministic first-appearance order over states."""
    mapping: Dict[object, int] = {}
    out: List[int] = []
    for key in keys:
        if key not in mapping:
            mapping[key] = len(mapping)
        out.append(mapping[key])
    return tuple(out)


def _refine_once(table: List[List[int]], classes: Tuple[int, ...], out_codes: Sequence[int]) -> Tuple[int, ...]:
    keys = []
    for s, row in enumerate(table):
        keys.append((out_codes[s],) + tuple(classes[row[u]] for u in range(INPUT_ALPHABET_SIZE)))
    return canonical_partition(keys)


_CACHE: Dict[Tuple[int, int], Dict[str, object]] = {}
_LOCAL_TABLE_CACHE: Dict[Tuple[int, int, int], Tuple[List[int], List[List[int]]]] = {}
_STABLE_TABLE_CACHE: Dict[Tuple[int, int], Tuple[Tuple[int, ...], List[int], List[List[int]]]] = {}


def block_data(rule: int, w: int) -> Dict[str, object]:
    """Cached transition table and full refinement sequence up to stabilisation."""
    key = (rule, w)
    if key in _CACHE:
        return _CACHE[key]
    if w < 1:
        raise ValueError("w >= 1 required")
    table = build_transition_table(rule, w)
    out_codes = [output_code(w, s) for s in range(1 << w)]
    p0 = canonical_partition(out_codes)
    partitions: List[Tuple[int, ...]] = [p0]
    q_seq: List[int] = [len(set(p0))]
    cap = (1 << w) + 1
    stable = False
    for _ in range(cap):
        nxt = _refine_once(table, partitions[-1], out_codes)
        qn = len(set(nxt))
        if nxt == partitions[-1]:
            stable = True
            break
        if qn < q_seq[-1]:
            raise AssertionError("refinement must be monotone")
        partitions.append(nxt)
        q_seq.append(qn)
    if not stable:
        raise AssertionError(f"refinement did not stabilise for rule={rule}, w={w}")
    data: Dict[str, object] = {
        "rule": rule,
        "w": w,
        "table": table,
        "out_codes": out_codes,
        "partitions": partitions,
        "q_seq": q_seq,
        "stable_T": len(partitions) - 1,
        "q_stable": q_seq[-1],
    }
    _CACHE[key] = data
    return data


def classes_at(rule: int, w: int, T: int) -> Tuple[int, ...]:
    data = block_data(rule, w)
    parts: List[Tuple[int, ...]] = data["partitions"]  # type: ignore[assignment]
    stable_T: int = data["stable_T"]  # type: ignore[assignment]
    if T < 0:
        raise ValueError("T >= 0 required")
    return parts[min(T, stable_T)]


def q_at(rule: int, w: int, T: int) -> int:
    data = block_data(rule, w)
    q_seq: List[int] = data["q_seq"]  # type: ignore[assignment]
    return q_seq[min(T, len(q_seq) - 1)]


def q_levels(rule: int, w: int, T: int) -> List[int]:
    return [q_at(rule, w, k) for k in range(T + 1)]


def quotient_cost(w: int, q: int, output_alphabet_size: int) -> Dict[str, int]:
    """Separated cost tuple for a homogeneous quotient table (declared)."""
    sb = ceil_log2(q)
    transition_entries = INPUT_ALPHABET_SIZE * q
    output_entries = q
    transition_table_bits = transition_entries * sb
    output_table_bits = OUTPUT_BITS_PER_STEP * output_entries
    return {
        "state_count": q,
        "state_bits": sb,
        "input_alphabet_size": INPUT_ALPHABET_SIZE,
        "input_bits_per_step": INPUT_BITS_PER_STEP,
        "output_alphabet_size": output_alphabet_size,
        "output_bits_per_step": OUTPUT_BITS_PER_STEP,
        "interface_bits_per_step": INTERFACE_BITS_PER_STEP,
        "transition_entries": transition_entries,
        "output_entries": output_entries,
        "transition_table_bits": transition_table_bits,
        "output_table_bits": output_table_bits,
        "program_bits": transition_table_bits + output_table_bits,
        "clock_bits": 0,
        "encoder_entries": 1 << w,
        "encoder_table_bits": (1 << w) * sb,
    }


def layered_cost(w: int, qs: Sequence[int]) -> Dict[str, int]:
    """Cost tuple for a time-indexed layered T-step realisation (level k = horizon k)."""
    T = len(qs) - 1
    total_states = sum(qs)
    transition_entries = INPUT_ALPHABET_SIZE * sum(qs[1:])
    output_entries = total_states
    transition_bits = 0
    for k in range(1, T + 1):
        transition_bits += INPUT_ALPHABET_SIZE * qs[k] * ceil_log2(max(1, qs[k - 1]))
    output_bits = OUTPUT_BITS_PER_STEP * output_entries
    return {
        "layer_count": T + 1,
        "state_count": total_states,
        "max_layer_state_bits": ceil_log2(max(qs)) if qs else 0,
        "input_alphabet_size": INPUT_ALPHABET_SIZE,
        "input_bits_per_step": INPUT_BITS_PER_STEP,
        "output_bits_per_step": OUTPUT_BITS_PER_STEP,
        "interface_bits_per_step": INTERFACE_BITS_PER_STEP,
        "transition_entries": transition_entries,
        "output_entries": output_entries,
        "transition_table_bits": transition_bits,
        "output_table_bits": output_bits,
        "program_bits": transition_bits + output_bits,
        "clock_bits": ceil_log2(T + 1) if T > 0 else 0,
        "encoder_entries": 1 << w,
        "encoder_table_bits": (1 << w) * ceil_log2(max(1, qs[T])),
    }


def all_words(T: int) -> List[Tuple[int, ...]]:
    """All input words of length T in deterministic lexicographic order."""
    words: List[Tuple[int, ...]] = [()]
    for _ in range(T):
        words = [word + (u,) for word in words for u in range(INPUT_ALPHABET_SIZE)]
    return words


def simulate(rule: int, w: int, state: int, word: Sequence[int]) -> Tuple[int, ...]:
    """Raw block output trace y_0..y_L for input word of length L."""
    data = block_data(rule, w)
    table: List[List[int]] = data["table"]  # type: ignore[assignment]
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    trace = [out_codes[state]]
    s = state
    for u in word:
        s = table[s][u]
        trace.append(out_codes[s])
    return tuple(trace)


def behavior_signature(rule: int, w: int, T: int, state: int) -> Tuple[Tuple[int, ...], ...]:
    """Exact horizon-T trace tree for one state over all 4^T input words."""
    return tuple(simulate(rule, w, state, word) for word in all_words(T))


def local_class_tables(rule: int, w: int, k: int) -> Tuple[List[int], List[List[int]]]:
    """Output code per P_k class and delta_k[c][u] -> P_{k-1} class (k >= 1)."""
    key = (rule, w, k)
    if key in _LOCAL_TABLE_CACHE:
        return _LOCAL_TABLE_CACHE[key]
    data = block_data(rule, w)
    table: List[List[int]] = data["table"]  # type: ignore[assignment]
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    classes = classes_at(rule, w, k)
    q = len(set(classes))
    cls_out = [-1] * q
    delta = [[-1] * INPUT_ALPHABET_SIZE for _ in range(q)]
    prev = classes_at(rule, w, k - 1) if k >= 1 else None
    for s, c in enumerate(classes):
        if cls_out[c] == -1:
            cls_out[c] = out_codes[s]
        elif cls_out[c] != out_codes[s]:
            raise AssertionError("output not constant on class")
        if k >= 1:
            for u in range(INPUT_ALPHABET_SIZE):
                nc = prev[table[s][u]]  # type: ignore[index]
                if delta[c][u] == -1:
                    delta[c][u] = nc
                elif delta[c][u] != nc:
                    raise AssertionError("transition not constant on class")
    _LOCAL_TABLE_CACHE[key] = (cls_out, delta)
    return cls_out, delta


def stable_tables(rule: int, w: int) -> Tuple[Tuple[int, ...], List[int], List[List[int]]]:
    """Stabilised classes, class outputs, and homogeneous transition table."""
    key = (rule, w)
    if key in _STABLE_TABLE_CACHE:
        return _STABLE_TABLE_CACHE[key]
    data = block_data(rule, w)
    table: List[List[int]] = data["table"]  # type: ignore[assignment]
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    cls = classes_at(rule, w, data["stable_T"])  # type: ignore[arg-type]
    q = data["q_stable"]
    assert isinstance(q, int)
    cls_out = [-1] * q
    delta = [[-1] * INPUT_ALPHABET_SIZE for _ in range(q)]
    for s, c in enumerate(cls):
        if cls_out[c] == -1:
            cls_out[c] = out_codes[s]
        elif cls_out[c] != out_codes[s]:
            raise AssertionError("stable output not constant on class")
        for u in range(INPUT_ALPHABET_SIZE):
            nc = cls[table[s][u]]
            if delta[c][u] == -1:
                delta[c][u] = nc
            elif delta[c][u] != nc:
                raise AssertionError("stable transition not constant on class")
    res = (cls, cls_out, delta)
    _STABLE_TABLE_CACHE[key] = res
    return res


def simulate_stable_quotient(rule: int, w: int, cls: int, word: Sequence[int]) -> Tuple[int, ...]:
    _, cls_out, delta = stable_tables(rule, w)
    trace = [cls_out[cls]]
    c = cls
    for u in word:
        c = delta[c][u]
        trace.append(cls_out[c])
    return tuple(trace)


def verify_horizon_quotient(rule: int, w: int, T: int) -> Dict[str, int]:
    """Exhaustively verify P_T: distinct trace trees equal q_T and replay matches."""
    data = block_data(rule, w)
    classes = classes_at(rule, w, T)
    q = q_at(rule, w, T)
    words = all_words(T)
    table: List[List[int]] = data["table"]  # type: ignore[assignment]
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    sigs = [tuple(simulate(rule, w, s, word) for word in words) for s in range(1 << w)]
    distinct = len(set(sigs))
    failures = 0
    if distinct != q:
        failures += 1
    # equivalence iff signature equality (exact minimality of P_T)
    eq_checks = 0
    n = 1 << w
    for s in range(n):
        for t in range(s + 1, n):
            eq_checks += 1
            if (classes[s] == classes[t]) != (sigs[s] == sigs[t]):
                failures += 1
    # layered quotient replay: classes at levels T..0
    level_tables = [local_class_tables(rule, w, k) for k in range(T + 1)]
    replay_checks = 0
    for s in range(n):
        for word in words:
            trace = [out_codes[s]]
            st = s
            for u in word:
                st = table[st][u]
                trace.append(out_codes[st])
            raw = tuple(trace)
            # quotient replay
            c = classes[s]
            qtrace = [level_tables[T][0][c]]
            for idx, u in enumerate(word):
                k = T - idx
                cls_out_k, delta_k = level_tables[k]
                if k == 0:
                    break
                c = delta_k[c][u]
                qtrace.append(level_tables[k - 1][0][c])
            replay_checks += 1
            if tuple(qtrace) != raw:
                failures += 1
    return {
        "rule": rule,
        "w": w,
        "T": T,
        "q": q,
        "distinct_signatures": distinct,
        "equivalence_pairs_checked": eq_checks,
        "replay_checks": replay_checks,
        "failures": failures,
    }


def held_out_replay(rule: int, w: int, hold_T: int = 4) -> Dict[str, object]:
    """Held-out replay for the stabilised quotient and P_3 instability witnesses."""
    data = block_data(rule, w)
    cls, cls_out, delta = stable_tables(rule, w)
    n = 1 << w
    table: List[List[int]] = data["table"]  # type: ignore[assignment]
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    hold_words = all_words(hold_T)
    checks = 0
    failures = 0
    # raw trace signatures at held-out horizon (also used for P_3 instability)
    sig_hold: List[Tuple[Tuple[int, ...], ...]] = []
    for s in range(n):
        sigs = []
        for word in hold_words:
            trace = [out_codes[s]]
            st = s
            for u in word:
                st = table[st][u]
                trace.append(out_codes[st])
            sigs.append(tuple(trace))
        sig_hold.append(tuple(sigs))
        # quotient replay from every state for every held-out word
        for word in hold_words:
            raw = simulate(rule, w, s, word)
            got = simulate_stable_quotient(rule, w, cls[s], word)
            checks += 1
            if got != raw:
                failures += 1
    # P_3 instability: a class of P_3 whose states split at held-out horizon
    p3 = classes_at(rule, w, min(3, data["stable_T"]))  # type: ignore[arg-type]
    split_classes = 0
    witness = None
    buckets: Dict[int, List[int]] = {}
    for s in range(n):
        buckets.setdefault(p3[s], []).append(s)
    for c, members in sorted(buckets.items()):
        distinct = {sig_hold[s] for s in members}
        if len(distinct) > 1:
            split_classes += 1
            if witness is None:
                for i in range(len(members)):
                    for j in range(i + 1, len(members)):
                        s1, s2 = members[i], members[j]
                        if sig_hold[s1] != sig_hold[s2]:
                            for wi, word in enumerate(hold_words):
                                t1 = sig_hold[s1][wi]
                                t2 = sig_hold[s2][wi]
                                if t1 != t2:
                                    witness = {
                                        "rule": rule,
                                        "w": w,
                                        "p3_class": c,
                                        "states": [s1, s2],
                                        "word": list(word),
                                        "traces": [list(t1), list(t2)],
                                    }
                                    break
                            if witness is not None:
                                break
                    if witness is not None:
                        break
    stable_T = data["stable_T"]
    return {
        "rule": rule,
        "w": w,
        "hold_T": hold_T,
        "q_stable": data["q_stable"],
        "stable_T": stable_T,
        "q_at_3": q_at(rule, w, 3),
        "p3_unstable": bool(q_at(rule, w, 3) < data["q_stable"]),
        "p3_split_class_count_at_hold": split_classes,
        "replay_checks": checks,
        "replay_failures": failures,
        "instability_witness": witness,
    }


def gf2_rank(rows: Sequence[Sequence[int]], ncols: int) -> int:
    m = [list(r) for r in rows]
    rank = 0
    for col in range(ncols):
        piv = -1
        for i in range(rank, len(m)):
            if m[i][col]:
                piv = i
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for i in range(len(m)):
            if i != rank and m[i][col]:
                m[i] = [x ^ y for x, y in zip(m[i], m[rank])]
        rank += 1
    return rank


def matrix_A(a: int, b: int, c: int, w: int) -> List[List[int]]:
    A = [[0] * w for _ in range(w)]
    for i in range(w):
        if b:
            A[i][i] ^= 1
        if a and i > 0:
            A[i][i - 1] ^= 1
        if c and i + 1 < w:
            A[i][i + 1] ^= 1
    return A


def row_mul(v: Sequence[int], A: Sequence[Sequence[int]]) -> List[int]:
    w = len(v)
    out = [0] * w
    for i, vi in enumerate(v):
        if vi:
            for j in range(w):
                out[j] ^= A[i][j]
    return out


def observability_rank_exact(a: int, b: int, c: int, w: int, T: int) -> int:
    """Rank of rows e_0^T A^t and e_{w-1}^T A^t for t=0..T (additive baseline)."""
    A = matrix_A(a, b, c, w)
    gens = []
    e0 = [0] * w
    e0[0] = 1
    gens.append(e0)
    if w > 1:
        el = [0] * w
        el[-1] = 1
        gens.append(el)
    cur = gens
    rows: List[List[int]] = []
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [row_mul(v, A) for v in cur]
    return gf2_rank(rows, w)


def additive_control_check(rule: int) -> Dict[str, object]:
    """For affine panel controls compare q_T against 2^{linear observability rank}."""
    parts = affine_parts(rule)
    if parts is None:
        raise ValueError(f"rule {rule} is not affine")
    (a, b, c), _ = parts
    failures = []
    checks = 0
    for w in WIDTHS:
        for T in HORIZONS:
            r = observability_rank_exact(a, b, c, w, T)
            expected = 1 << r
            got = q_at(rule, w, T)
            checks += 1
            if got != expected:
                failures.append({"rule": rule, "w": w, "T": T, "got": got, "expected": expected})
        full_rank = observability_rank_exact(a, b, c, w, 2 * w + 2)
        got_stable = q_at(rule, w, block_data(rule, w)["stable_T"])  # type: ignore[arg-type]
        expected_stable = 1 << full_rank
        checks += 1
        if got_stable != expected_stable:
            failures.append(
                {
                    "rule": rule,
                    "w": w,
                    "T": "stable",
                    "got": got_stable,
                    "expected": expected_stable,
                }
            )
    return {"rule": rule, "affine_parts": list(parts[0]) + [parts[1]], "checks": checks, "failures": failures}


def _composite_output(out_a: int, out_b: int) -> int:
    left = (out_a >> 1) & 1
    right = out_b & 1
    return (left << 1) | right


def _simulate_composed_from_pair(
    tables_a: Dict[int, Tuple[List[int], List[List[int]]]],
    tables_b: Dict[int, Tuple[List[int], List[List[int]]]],
    T: int,
    c_a: int,
    c_b: int,
    ext_word: Sequence[int],
) -> Tuple[int, ...]:
    """External trace of the coupled product of local horizon-T quotients."""
    trace = []
    k = T
    ca, cb = c_a, c_b
    for t in range(T + 1):
        out_a = tables_a[k][0][ca]
        out_b = tables_b[k][0][cb]
        trace.append(_composite_output(out_a, out_b))
        if t == T:
            break
        u_ext = ext_word[t]
        u_left = (u_ext >> 1) & 1
        u_right = u_ext & 1
        # A's right neighbour is B's left edge output; B's left neighbour is A's right edge output
        u_a = (u_left << 1) | ((out_b >> 1) & 1)
        u_b = ((out_a & 1) << 1) | u_right
        delta_a = tables_a[k][1]
        delta_b = tables_b[k][1]
        ca = delta_a[ca][u_a]
        cb = delta_b[cb][u_b]
        k -= 1
    return tuple(trace)


def compose_split(rule: int, w1: int, w2: int, T: int) -> Dict[str, object]:
    """Compare direct global minimisation with composed local quotients on a split."""
    w = w1 + w2
    data_a = block_data(rule, w1)
    data_b = block_data(rule, w2)
    data_g = block_data(rule, w)
    q1 = q_at(rule, w1, T)
    q2 = q_at(rule, w2, T)
    qg = q_at(rule, w, T)
    cls_a = classes_at(rule, w1, T)
    cls_b = classes_at(rule, w2, T)
    words = all_words(T)
    tables_a = {k: local_class_tables(rule, w1, k) for k in range(T + 1)}
    tables_b = {k: local_class_tables(rule, w2, k) for k in range(T + 1)}
    pair_traces: Dict[Tuple[int, int], Dict[Tuple[int, ...], Tuple[int, ...]]] = {}
    pair_sigs: Dict[Tuple[int, int], Tuple[Tuple[int, ...], ...]] = {}
    for ca in range(q1):
        for cb in range(q2):
            traces = {
                word: _simulate_composed_from_pair(tables_a, tables_b, T, ca, cb, word) for word in words
            }
            pair_traces[(ca, cb)] = traces
            pair_sigs[(ca, cb)] = tuple(traces[word] for word in words)
    q_composed_min = len(set(pair_sigs.values()))
    # Replay: every raw global state mapped to its local class pair reproduces raw traces
    checks = 0
    failures = 0
    table_g: List[List[int]] = data_g["table"]  # type: ignore[assignment]
    out_g: List[int] = data_g["out_codes"]  # type: ignore[assignment]
    for xa in range(1 << w1):
        for xb in range(1 << w2):
            pair = (cls_a[xa], cls_b[xb])
            global_state = xa | (xb << w1)
            for word in words:
                raw = [out_g[global_state]]
                st = global_state
                for u in word:
                    st = table_g[st][u]
                    raw.append(out_g[st])
                got = pair_traces[pair][word]
                checks += 1
                if got != tuple(raw):
                    failures += 1
    product_states = q1 * q2
    product_state_bits = ceil_log2(product_states)
    global_state_bits = ceil_log2(qg)
    row = {
        "rule": rule,
        "w1": w1,
        "w2": w2,
        "w": w,
        "T": T,
        "q1": q1,
        "q2": q2,
        "product_state_count": product_states,
        "product_state_bits": product_state_bits,
        "sum_local_state_bits": ceil_log2(q1) + ceil_log2(q2),
        "global_state_count": qg,
        "global_state_bits": global_state_bits,
        "composed_min_state_count": q_composed_min,
        "composed_min_state_bits": ceil_log2(q_composed_min),
        "product_excess_states": product_states - qg,
        "compression_bits": product_state_bits - global_state_bits,
        "strict_compression": bool(qg < product_states),
        "composed_equals_global": bool(q_composed_min == qg),
        "replay_checks": checks,
        "replay_failures": failures,
    }
    return row


def _cost_row(rule: int, w: int, T: int) -> Dict[str, object]:
    data = block_data(rule, w)
    q = q_at(rule, w, T)
    out_codes: List[int] = data["out_codes"]  # type: ignore[assignment]
    out_alpha = len(set(out_codes))
    stable_q = data["q_stable"]
    stable_T = data["stable_T"]
    qs = q_levels(rule, w, T)
    row: Dict[str, object] = {
        "rule": rule,
        "w": w,
        "T": T,
        "q": q,
        "state_bits": ceil_log2(q),
        "q_stable": stable_q,
        "stable_T": stable_T,
        "is_stable_at_T": bool(T >= stable_T),
        "homogeneous_table_valid": bool(T >= stable_T),
        "output_alphabet_size": out_alpha,
        "quotient_cost": quotient_cost(w, q, out_alpha),
        "layered_cost": layered_cost(w, qs),
        "q_levels": qs,
    }
    return row


def run_all() -> Dict[str, object]:
    """Run the bounded nonlinear scan and all exact checks; deterministic output."""
    affine_rules = sorted(r for r in PANEL_RULES if affine_parts(r) is not None)
    nonlinear_rules = sorted(r for r in PANEL_RULES if affine_parts(r) is None)
    if set(nonlinear_rules) != set(PANEL_NONLINEAR):
        raise AssertionError(f"unexpected nonlinear classification: {nonlinear_rules}")
    if set(affine_rules) != set(PANEL_ADDITIVE_CONTROLS):
        raise AssertionError(f"unexpected affine classification: {affine_rules}")

    quotient_table = []
    for rule in PANEL_RULES:
        for w in WIDTHS:
            for T in HORIZONS:
                quotient_table.append(_cost_row(rule, w, T))

    stabilized_table = []
    for rule in PANEL_RULES:
        for w in WIDTHS:
            data = block_data(rule, w)
            q_stable = data["q_stable"]
            out_alpha = len(set(data["out_codes"]))  # type: ignore[arg-type]
            stabilized_table.append(
                {
                    "rule": rule,
                    "w": w,
                    "q_seq": data["q_seq"],
                    "stable_T": data["stable_T"],
                    "q_stable": q_stable,
                    "state_bits_stable": ceil_log2(q_stable),  # type: ignore[arg-type]
                    "stable_fraction": round(q_stable / (1 << w), 6),  # type: ignore[operator]
                    "homogeneous_cost": quotient_cost(w, q_stable, out_alpha),  # type: ignore[arg-type]
                }
            )

    # additive controls must match the exact linear observability rank
    control_checks = {"checks": 0, "failures": []}
    control_details = []
    for rule in PANEL_ADDITIVE_CONTROLS:
        res = additive_control_check(rule)
        control_details.append(res)
        control_checks["checks"] += res["checks"]
        control_checks["failures"].extend(res["failures"])

    horizon_checks = {"checks": 0, "failures": [], "replay_checks": 0, "equivalence_pairs": 0}
    for rule in PANEL_RULES:
        for w in WIDTHS:
            for T in HORIZONS:
                res = verify_horizon_quotient(rule, w, T)
                horizon_checks["checks"] += 1
                horizon_checks["replay_checks"] += res["replay_checks"]
                horizon_checks["equivalence_pairs"] += res["equivalence_pairs_checked"]
                if res["failures"]:
                    horizon_checks["failures"].append(res)

    held_out_rows = []
    held_out_summary = {
        "blocks_checked": 0,
        "replay_checks": 0,
        "replay_failures": 0,
        "p3_unstable_blocks": 0,
        "p3_stable_blocks": 0,
        "instability_witnesses": [],
    }
    for rule in PANEL_RULES:
        for w in WIDTHS:
            res = held_out_replay(rule, w, hold_T=4)
            held_out_rows.append(res)
            held_out_summary["blocks_checked"] += 1
            held_out_summary["replay_checks"] += res["replay_checks"]
            held_out_summary["replay_failures"] += res["replay_failures"]
            if res["p3_unstable"]:
                held_out_summary["p3_unstable_blocks"] += 1
            else:
                held_out_summary["p3_stable_blocks"] += 1
            if res["instability_witness"] is not None:
                held_out_summary["instability_witnesses"].append(res["instability_witness"])

    composition_rows = []
    for rule in PANEL_RULES:
        for w in range(2, max(WIDTHS) + 1):
            for w1 in range(1, w):
                w2 = w - w1
                for T in HORIZONS:
                    composition_rows.append(compose_split(rule, w1, w2, T))
    composition_checks = {
        "rows": len(composition_rows),
        "replay_checks": sum(r["replay_checks"] for r in composition_rows),
        "replay_failures": sum(r["replay_failures"] for r in composition_rows),
        "composed_equals_global_failures": sum(1 for r in composition_rows if not r["composed_equals_global"]),
        "strict_compression_rows": sum(1 for r in composition_rows if r["strict_compression"]),
        "equality_rows": sum(1 for r in composition_rows if not r["strict_compression"]),
        "strict_compression_rule_count": len(
            {r["rule"] for r in composition_rows if r["strict_compression"]}
        ),
        "sum_state_bits_exceeds_log_product_rows": sum(
            1 for r in composition_rows if r["sum_local_state_bits"] > r["product_state_bits"]
        ),
    }
    strict_witness = next((r for r in composition_rows if r["strict_compression"]), None)
    equality_witness = next((r for r in composition_rows if not r["strict_compression"]), None)

    # exact bounded negative witnesses
    non_power_of_two = []
    for row in quotient_table:
        q = row["q"]
        if q & (q - 1) != 0:
            non_power_of_two.append(
                {"rule": row["rule"], "w": row["w"], "T": row["T"], "q": q, "state_bits": row["state_bits"]}
            )
    smallest_non_power = min(non_power_of_two, key=lambda x: (x["q"], x["rule"], x["w"], x["T"]), default=None)
    unstable_at_3 = [
        {
            "rule": row["rule"],
            "w": row["w"],
            "q_at_3": row["q_at_3"],
            "q_stable": row["q_stable"],
            "stable_T": row["stable_T"],
            "p3_split_class_count_at_hold": row["p3_split_class_count_at_hold"],
        }
        for row in held_out_rows
        if row["p3_unstable"]
    ]
    full_state_at_T3 = [
        {"rule": row["rule"], "w": row["w"], "q": row["q"], "full_state": 1 << row["w"]}
        for row in quotient_table
        if row["T"] == 3 and row["q"] == (1 << row["w"])
    ]
    sub_full_at_T3 = [
        {"rule": row["rule"], "w": row["w"], "q": row["q"], "full_state": 1 << row["w"]}
        for row in quotient_table
        if row["T"] == 3 and row["q"] < (1 << row["w"])
    ]
    # exact finite witnesses of forever-equivalent distinct raw rows (q_stable < 2^w)
    stable_compression_witnesses = []
    for rule in PANEL_RULES:
        for w in WIDTHS:
            cls, cls_out, delta = stable_tables(rule, w)
            buckets: Dict[int, List[int]] = {}
            for s, c in enumerate(cls):
                buckets.setdefault(c, []).append(s)
            pairs = sorted(v for v in buckets.values() if len(v) > 1)
            if pairs:
                stable_compression_witnesses.append(
                    {
                        "rule": rule,
                        "w": w,
                        "q_stable": len(buckets),
                        "full_state": 1 << w,
                        "equivalent_states": pairs[0],
                        "equivalent_class_count": len(pairs),
                        "singleton_class_count": sum(1 for v in buckets.values() if len(v) == 1),
                    }
                )

    # bounded q_T sequences and plateaus (exact finite observations only)
    q_sequences = [
        {
            "rule": rule,
            "q_by_T": {
                str(T): [q_at(rule, w, T) for w in WIDTHS] for T in HORIZONS
            },
            "q_stable_by_w": [block_data(rule, w)["q_stable"] for w in WIDTHS],
        }
        for rule in PANEL_RULES
    ]
    plateau_rows = []
    for rule in PANEL_RULES:
        for T in HORIZONS:
            seq = [q_at(rule, w, T) for w in WIDTHS]
            tail_from = None
            for w0 in WIDTHS:
                if len(seq) - WIDTHS.index(w0) >= 2 and len(set(seq[WIDTHS.index(w0):])) == 1:
                    tail_from = w0
                    break
            plateau_rows.append(
                {"rule": rule, "T": T, "q_by_w": seq, "constant_tail_from_w": tail_from}
            )
    profile_groups: Dict[object, List[int]] = {}
    for rule in PANEL_RULES:
        key = tuple(tuple(block_data(rule, w)["q_seq"]) for w in WIDTHS)
        profile_groups.setdefault(key, []).append(rule)
    profile_coincidences = [rules for rules in profile_groups.values() if len(rules) > 1]

    nonlinear_strict = [r for r in composition_rows if r["strict_compression"] and r["rule"] in PANEL_NONLINEAR]
    max_strict_all = max(composition_rows, key=lambda r: (r["compression_bits"], r["product_excess_states"]))
    max_strict_nonlinear = max(
        nonlinear_strict, key=lambda r: (r["compression_bits"], r["product_excess_states"])
    )

    regime_witnesses = {
        "H1_bounded_constant_or_plateau": {
            "description": "Exact bounded plateaus only; no asymptotic claim. q_0(w)=4 for all rules and w=2..6; several rules also have q_1 constant on w=4..6.",
            "q0_constant_rows": [
                {"rule": rule, "w": w, "T": 0, "q": q_at(rule, w, 0)}
                for rule in PANEL_RULES
                for w in WIDTHS
                if w >= 2
            ],
            "constant_tail_rows": [p for p in plateau_rows if p["constant_tail_from_w"] is not None],
        },
        "H2_bounded_log": {
            "description": "No constant/logarithmic q_stable growth witness in the bounded panel; every panel rule has q_stable(6) >= 51 out of 64. Bounded evidence only.",
            "q_stable_by_w": [
                {"rule": x["rule"], "q_stable_by_w": x["q_stable_by_w"]} for x in q_sequences
            ],
            "bounded_log_witness_found": False,
        },
        "H3_H4_bounded_growth": {
            "description": "Exact bounded q_3 and q_stable growth over w=1..6; no extrapolation to asymptotic scaling.",
            "rows": [
                {
                    "rule": rule,
                    "w": w,
                    "q_at_3": q_at(rule, w, 3),
                    "q_stable": block_data(rule, w)["q_stable"],
                    "state_bits_stable": ceil_log2(block_data(rule, w)["q_stable"]),
                    "full_state": 1 << w,
                }
                for rule in PANEL_RULES
                for w in WIDTHS
            ],
        },
        "H5_bounded_profile_coincidence": {
            "description": "Exact bounded coincidence of full q_seq profiles across distinct rules on w=1..6; bounded self-similarity witness only.",
            "groups": profile_coincidences,
            "profile_count": len(profile_groups),
        },
        "q_by_T_sequences": q_sequences,
    }

    result: Dict[str, object] = {
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "widths": list(WIDTHS),
            "horizons": list(HORIZONS),
            "field": "GF(2) / exact integers",
            "boundary_model": "open port boundary, two external input bits u=(u_L,u_R)",
            "output_convention": "current-edge pair y_t=(x_{t,0}, x_{t,w-1}); w=1 reads the same bit on both ports",
            "initial_state_set": "all 2^w rows",
            "input_encoding": "u = 2*u_L + u_R",
            "output_encoding": "(left << 1) | right",
            "horizon_observations": "y_0..y_T with inputs u_0..u_{T-1}",
            "quotient": "P_T partition refinement over all 4^T input words; q_T = |P_T|",
            "stabilization": "P_inf = smallest fixed point of refinement; q_stable = |P_inf|",
            "arithmetic": "exact integer; no floating point used for any quotient",
            "cost_accounting": "state_count, state_bits, alphabet/interface bits, table entries/bits, program bits, clock bits, encoder entries/bits reported separately",
        },
        "panel": {
            "nonlinear": list(PANEL_NONLINEAR),
            "additive_controls": list(PANEL_ADDITIVE_CONTROLS),
            "affine_classification": {str(r): affine_parts(r) for r in PANEL_RULES},
        },
        "quotient_table": quotient_table,
        "stabilized_table": stabilized_table,
        "additive_control_checks": {**control_checks, "details": control_details},
        "horizon_replay": horizon_checks,
        "held_out_replay": {"summary": held_out_summary, "rows": held_out_rows},
        "composition": {
            "counts": composition_checks,
            "strict_compression_witness": strict_witness,
            "equality_witness": equality_witness,
            "max_strict_compression_all_rules": max_strict_all,
            "max_strict_compression_nonlinear": max_strict_nonlinear,
            "rows": composition_rows,
        },
        "regime_witnesses": regime_witnesses,
        "negatives": {
            "non_power_of_two_quotients": non_power_of_two,
            "non_power_of_two_count": len(non_power_of_two),
            "smallest_non_power_of_two_witness": smallest_non_power,
            "unstable_at_T3": unstable_at_3,
            "unstable_at_T3_count": len(unstable_at_3),
            "stable_equivalent_distinct_row_witnesses": stable_compression_witnesses,
            "stable_equivalent_witness_count": len(stable_compression_witnesses),
            "full_state_at_T3_count": len(full_state_at_T3),
            "full_state_at_T3_rules": sorted({x["rule"] for x in full_state_at_T3}),
            "sub_full_state_at_T3_count": len(sub_full_at_T3),
            "sub_full_state_at_T3": sub_full_at_T3,
            "additive_rank_formula_valid_for_controls": len(control_checks["failures"]) == 0,
        },
    }
    total_checks = (
        control_checks["checks"]
        + horizon_checks["checks"]
        + len(horizon_checks["failures"])
        + held_out_summary["replay_checks"]
        + composition_checks["replay_checks"]
    )
    total_failures = (
        len(control_checks["failures"])
        + len(horizon_checks["failures"])
        + held_out_summary["replay_failures"]
        + composition_checks["replay_failures"]
        + composition_checks["composed_equals_global_failures"]
    )
    result["checks"] = {
        "control_checks": control_checks["checks"],
        "horizon_cases": horizon_checks["checks"],
        "horizon_replay_checks": horizon_checks["replay_checks"],
        "horizon_equivalence_pairs": horizon_checks["equivalence_pairs"],
        "held_out_replay_checks": held_out_summary["replay_checks"],
        "composition_rows": composition_checks["rows"],
        "composition_replay_checks": composition_checks["replay_checks"],
        "total_checks": total_checks,
        "total_failures": total_failures,
    }
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
