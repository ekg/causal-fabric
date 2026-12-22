"""Exact finite-horizon causal-state benchmark for an open rectangle.

Task convention (state after update)
------------------------------------
At each step t = 0..h-1 the block starts in state x^t, reads the two external
neighbour bits b_t=(L_t,R_t) (encoded as an int b=2*L+R), updates
synchronously to x^(t+1), and emits the two endpoint bits of x^(t+1):
    o_t = (x^(t+1)_0, x^(t+1)_{w-1}).
Thus the output of h steps is a sequence of h endpoint pairs, emitted after
each update.  If ``final_interior=True``, the final full state x^h is also
returned as terminal output; if False it is not returned.

Reachable sets
--------------
``init_mode="zero"`` starts only from x^0=0^w.  ``init_mode="all"`` starts
from every x^0 in {0,1}^w.  At each layer only states reachable from the
allowed initial set under the allowed input alphabet are retained.

Equivalence and quotient
------------------------
For a fixed horizon h and layer t, the residual function of state x in S_t
maps every future boundary input word b_t..b_{h-1} to the future output word
(o_t,..,o_{h-1}) and, if required, the final interior x^h.  Starting at the
terminal layer with the terminal output partition (full state if
final_interior else one class), signatures are computed backwards:

    sig_t(x) = ( (o_t(x,b), sig_{t+1}(F(x,b))) for b in alphabet ).

States in S_t with equal sig_t are exactly behaviourally equivalent on all
future boundary streams of this horizon.  The quotient machine has these
classes as layer states with four deterministic labelled transitions.  With
a free clock and layer-specific transitions, the exact worst-case persistent
bit cost is ceil(log2(max_t C_t)), where C_t is the class count at layer t.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .rules import bit, endpoints, linear_affine_form, step

DEFAULT_ALPHABET = (0, 1, 2, 3)  # b = 2*L + R


def decode_pair(code: int) -> Tuple[int, int]:
    return (code >> 1) & 1, code & 1


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    return (n - 1).bit_length()


def reachable_layers(
    rule: int,
    w: int,
    h: int,
    init_mode: str = "zero",
    input_alphabet: Sequence[int] = DEFAULT_ALPHABET,
) -> Tuple[List[set], List[Dict[int, Dict[int, Tuple[int, int]]]]]:
    """Reachable state sets S_0..S_h and transition maps for layers 0..h-1.

    transitions[t][x][b] = (x_next, output_pair_code).
    """
    alphabet = tuple(int(b) for b in input_alphabet)
    if not alphabet:
        raise ValueError("input alphabet must be nonempty")
    if init_mode == "zero":
        S0 = {0}
    elif init_mode == "all":
        S0 = set(range(1 << w))
    else:
        raise ValueError("init_mode must be 'zero' or 'all'")
    S: List[set] = [set() for _ in range(h + 1)]
    S[0] = set(S0)
    trans: List[Dict[int, Dict[int, Tuple[int, int]]]] = [{} for _ in range(h)]
    for t in range(h):
        for x in sorted(S[t]):
            row: Dict[int, Tuple[int, int]] = {}
            for b in alphabet:
                xn, outp = step(rule, w, x, b)
                outcode = (outp[0] << 1) | outp[1]
                row[b] = (xn, outcode)
                S[t + 1].add(xn)
            trans[t][x] = row
    return S, trans


def build_quotient(
    rule: int,
    w: int,
    h: int,
    init_mode: str = "zero",
    final_interior: bool = False,
    input_alphabet: Sequence[int] = DEFAULT_ALPHABET,
) -> dict:
    """Compute reachable sets, exact backward signatures, classes and machine."""
    alphabet = tuple(int(b) for b in input_alphabet)
    S, trans = reachable_layers(rule, w, h, init_mode, alphabet)
    if any(len(s) == 0 for s in S):
        raise ValueError("empty reachable layer")

    class_of: List[Dict[int, int]] = [{} for _ in range(h + 1)]
    signatures: List[List[tuple]] = [[] for _ in range(h + 1)]
    classes_states: List[List[List[int]]] = [[] for _ in range(h + 1)]
    transitions: List[List[Dict[int, Tuple[int, int]]]] = [
        [] for _ in range(h)
    ]
    terminal_payloads: List[Optional[int]] = []

    # Terminal layer.
    if final_interior:
        payloads = sorted(S[h])
        terminal_payloads = list(payloads)
        for cid, x in enumerate(payloads):
            class_of[h][x] = cid
        classes_states[h] = [[x] for x in payloads]
        # Terminal signature is the final full state itself (used only for
        # diagnostics; transitions are not defined past layer h).
        signatures[h] = [(x,) for x in payloads]
    else:
        terminal_payloads = [None]
        for x in sorted(S[h]):
            class_of[h][x] = 0
        classes_states[h] = [sorted(S[h])]
        signatures[h] = [()]

    # Backward refinement.
    for t in range(h - 1, -1, -1):
        groups: Dict[tuple, List[int]] = {}
        for x in sorted(S[t]):
            row = trans[t][x]
            sig = tuple(
                (row[b][1], class_of[t + 1][row[b][0]]) for b in alphabet
            )
            groups.setdefault(sig, []).append(x)
        unique_sigs = sorted(groups.keys())
        sig_to_id = {sig: cid for cid, sig in enumerate(unique_sigs)}
        signatures[t] = list(unique_sigs)
        classes_states[t] = [groups[sig] for sig in unique_sigs]
        for sig, cid in sig_to_id.items():
            for x in groups[sig]:
                class_of[t][x] = cid
        trans_layer: List[Dict[int, Tuple[int, int]]] = []
        for sig in unique_sigs:
            row_cls: Dict[int, Tuple[int, int]] = {}
            for k, b in enumerate(alphabet):
                outcode, next_cls = sig[k]
                row_cls[b] = (outcode, next_cls)
            trans_layer.append(row_cls)
        transitions[t] = trans_layer

    class_counts = [len(cs) for cs in classes_states]
    max_classes = max(class_counts)
    layer_bits = [ceil_log2(c) for c in class_counts]
    reachable_counts = [len(s) for s in S]
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "init_mode": init_mode,
        "final_interior": final_interior,
        "input_alphabet": list(alphabet),
        "reachable_sets": S,
        "transitions_by_state": trans,
        "class_of": class_of,
        "classes": classes_states,
        "signatures": signatures,
        "transition_table": transitions,
        "terminal_payloads": terminal_payloads,
        "reachable_counts": reachable_counts,
        "class_counts": class_counts,
        "layer_bits": layer_bits,
        "max_class_count": max_classes,
        "persistent_bits": ceil_log2(max_classes),
    }


def residual_output(
    rule: int,
    w: int,
    x: int,
    suffix: Sequence[int],
    final_interior: bool,
) -> Tuple[tuple, Optional[int]]:
    """Direct simulation of a future input suffix from state x."""
    outs: List[int] = []
    cur = x
    for b in suffix:
        cur, outp = step(rule, w, cur, b)
        outs.append((outp[0] << 1) | outp[1])
    return tuple(outs), (cur if final_interior else None)


def quotient_rollout(
    quot: dict, t: int, class_id: int, suffix: Sequence[int]
) -> Tuple[tuple, Optional[int]]:
    """Roll out the quotient machine from a layer-t class on an input suffix."""
    outs: List[int] = []
    c = class_id
    for k, b in enumerate(suffix):
        outcode, c = quot["transition_table"][t + k][c][b]
        outs.append(outcode)
    payload = None
    if t + len(suffix) == quot["h"]:
        payload = quot["terminal_payloads"][c]
    return tuple(outs), payload


def find_distinguishing_suffix(
    rule: int,
    w: int,
    h: int,
    t: int,
    x1: int,
    x2: int,
    final_interior: bool,
    input_alphabet: Sequence[int] = DEFAULT_ALPHABET,
) -> Optional[Tuple[int, ...]]:
    """Lexicographically first full remaining suffix separating x1 and x2.

    Returns None if x1 and x2 are equivalent for the task.  The suffix has
    length h-t and is a tuple of boundary input codes b=2*L+R.
    """
    rem = h - t
    alphabet = tuple(int(b) for b in input_alphabet)
    for suffix in product(alphabet, repeat=rem):
        o1, f1 = residual_output(rule, w, x1, suffix, final_interior)
        o2, f2 = residual_output(rule, w, x2, suffix, final_interior)
        if o1 != o2 or f1 != f2:
            return suffix
    return None


def all_distinguishing_suffixes(
    quot: dict, t: int, c1: int, c2: int
) -> List[Tuple[int, ...]]:
    """All full remaining suffixes separating two classes at layer t."""
    rule, w, h = quot["rule"], quot["w"], quot["h"]
    final_interior = quot["final_interior"]
    alphabet = tuple(quot["input_alphabet"])
    x1 = quot["classes"][t][c1][0]
    x2 = quot["classes"][t][c2][0]
    out: List[Tuple[int, ...]] = []
    for suffix in product(alphabet, repeat=h - t):
        o1, f1 = residual_output(rule, w, x1, suffix, final_interior)
        o2, f2 = residual_output(rule, w, x2, suffix, final_interior)
        if o1 != o2 or f1 != f2:
            out.append(suffix)
    return out


def verify_quotient(quot: dict, exhaustive: bool = True) -> dict:
    """Check signatures, classes, transitions and distinguishing suffixes."""
    rule, w, h = quot["rule"], quot["w"], quot["h"]
    final_interior = quot["final_interior"]
    alphabet = tuple(quot["input_alphabet"])
    errors: List[str] = []
    # 1. Class membership consistency and transition well-definedness.
    for t in range(h + 1):
        S = quot["reachable_sets"][t]
        class_of = quot["class_of"][t]
        if set(class_of) != set(S):
            errors.append(f"layer {t}: class_of keys mismatch")
        for cid, states in enumerate(quot["classes"][t]):
            for x in states:
                if class_of.get(x) != cid:
                    errors.append(f"layer {t}: state {x} class mismatch")
        if t < h:
            for cid, states in enumerate(quot["classes"][t]):
                for x in states:
                    for b in alphabet:
                        out_direct = quot["transitions_by_state"][t][x][b]
                        out_tab = quot["transition_table"][t][cid][b]
                        xn, oc = out_direct
                        if (oc, quot["class_of"][t + 1][xn]) != out_tab:
                            errors.append(
                                f"layer {t} class {cid} state {x} input {b} bad transition"
                            )
    # 2. Rollout agreement and equivalence / distinguishing suffixes.
    for t in range(h + 1):
        rem = h - t
        suffixes = list(product(alphabet, repeat=rem))
        if not exhaustive and len(suffixes) > 256:
            suffixes = suffixes[:256]
        for cid, states in enumerate(quot["classes"][t]):
            for x in states:
                for suffix in suffixes:
                    o_dir, f_dir = residual_output(rule, w, x, suffix, final_interior)
                    o_quot, f_quot = quotient_rollout(quot, t, cid, suffix)
                    if o_dir != o_quot or f_dir != f_quot:
                        errors.append(
                            f"rollout mismatch t={t} state={x} suffix={suffix}"
                        )
                        break
        if exhaustive:
            # Every pair of distinct classes must have a distinguishing suffix.
            for c1 in range(len(quot["classes"][t])):
                for c2 in range(c1 + 1, len(quot["classes"][t])):
                    x1 = quot["classes"][t][c1][0]
                    x2 = quot["classes"][t][c2][0]
                    if find_distinguishing_suffix(
                        rule, w, h, t, x1, x2, final_interior, alphabet
                    ) is None:
                        errors.append(
                            f"classes {c1},{c2} at layer {t} not distinguished"
                        )
    return {"ok": not errors, "errors": errors[:20]}


# ---------------------------------------------------------------------------
# Baselines for the memory benchmark
# ---------------------------------------------------------------------------


def baseline_retain_all(
    rule: int,
    w: int,
    h: int,
    init_mode: str = "zero",
    final_interior: bool = False,
    input_alphabet: Sequence[int] = DEFAULT_ALPHABET,
) -> dict:
    """Full-state retention baseline: w persistent bits and full transition table."""
    alphabet = tuple(int(b) for b in input_alphabet)
    S, _ = reachable_layers(rule, w, h, init_mode, alphabet)
    full_table_entries = (1 << w) * len(alphabet)
    reachable_layer_entries = sum(len(S[t]) for t in range(h)) * len(alphabet)
    # Full state table stores next state (w bits) + output pair (2 bits).
    bits_per_entry = w + 2
    return {
        "persistent_bits": w,
        "optimistic_reachable_state_bits": [
            ceil_log2(len(s)) for s in S
        ],
        "full_transition_table_entries": full_table_entries,
        "full_transition_table_bits": full_table_entries * bits_per_entry,
        "layer_reachable_table_entries": reachable_layer_entries,
        "layer_reachable_table_bits": reachable_layer_entries * bits_per_entry,
        "build_rule_evaluations": full_table_entries * w,
        "runtime_on_the_fly_cell_evaluations_per_step": w,
        "runtime_table_lookup_ops_per_step": 1,
        "reachable_counts": [len(s) for s in S],
    }


def _gf2_basis(vectors: Iterable[int]) -> List[int]:
    basis: Dict[int, int] = {}
    for v in vectors:
        x = int(v)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return [basis[k] for k in sorted(basis, reverse=True)]


def _apply_linear_rows(A_rows: Sequence[int], x: int) -> int:
    y = 0
    for i, row in enumerate(A_rows):
        if ((row & x).bit_count() & 1):
            y |= 1 << i
    return y


def _linear_model(rule: int, w: int) -> dict:
    """Linear part of an affine rule: (A_rows, B_L, B_R)."""
    form = linear_affine_form(rule)
    if form is None:
        return {}
    a, b, c, _d = form
    # Linear part of one update with boundary bits; constant term omitted.
    def lin_update(x: int, inp: int) -> int:
        L = (inp >> 1) & 1
        R = inp & 1
        y = 0
        for i in range(w):
            left = L if i == 0 else bit(x, i - 1)
            centre = bit(x, i)
            right = R if i == w - 1 else bit(x, i + 1)
            val = (a & left) ^ (b & centre) ^ (c & right)
            y |= val << i
        return y
    A_cols = [lin_update(1 << j, 0) for j in range(w)]
    A_rows = []
    for i in range(w):
        mask = 0
        for j in range(w):
            if (A_cols[j] >> i) & 1:
                mask |= 1 << j
        A_rows.append(mask)
    BL = lin_update(0, 2)  # L=1, R=0
    BR = lin_update(0, 1)  # L=0, R=1
    return {"A_rows": A_rows, "BL": BL, "BR": BR, "form": form}


def _linear_apply_power(A_rows: Sequence[int], k: int, x: int) -> int:
    y = x
    for _ in range(k):
        y = _apply_linear_rows(A_rows, y)
    return y


def linear_observability(
    rule: int,
    w: int,
    h: int,
    t: int,
    init_mode: str = "zero",
    final_interior: bool = False,
) -> Optional[dict]:
    """GF(2) linear observability rank at layer t for an affine rule.

    Returns None for non-affine rules.  The full observability row matrix
    consists of endpoint rows after 1..h-t updates (C A^k), plus all rows of
    A^(h-t) when the final interior is returned.  Its rank restricted to the
    reachable difference subspace at layer t gives the number of independent
    linear residual bits.  For affine rules these residual functions are
    affine, so 2^rank equals the exact number of residual classes restricted
    to the reachable layer.
    """
    model = _linear_model(rule, w)
    if not model:
        return None
    A_rows = model["A_rows"]
    BL, BR = model["BL"], model["BR"]
    # Observability rows: coordinate rows of A^k for endpoints, k=1..h-t.
    rows: List[int] = []
    endpoint_indices = (0, w - 1)
    for k in range(1, h - t + 1):
        # Rows of A^k restricted to endpoint coordinates.
        power_cols = [_linear_apply_power(A_rows, k, 1 << j) for j in range(w)]
        for i in endpoint_indices:
            mask = 0
            for j in range(w):
                if (power_cols[j] >> i) & 1:
                    mask |= 1 << j
            rows.append(mask)
    if final_interior:
        k = h - t
        power_cols = [_linear_apply_power(A_rows, k, 1 << j) for j in range(w)]
        for i in range(w):
            mask = 0
            for j in range(w):
                if (power_cols[j] >> i) & 1:
                    mask |= 1 << j
            rows.append(mask)
    # Reachable difference subspace D_t.
    gens: List[int] = []
    for k in range(t):
        gens.append(_linear_apply_power(A_rows, k, BL))
        gens.append(_linear_apply_power(A_rows, k, BR))
    if init_mode == "all":
        for j in range(w):
            gens.append(_linear_apply_power(A_rows, t, 1 << j))
    basis = _gf2_basis(gens)
    d = len(basis)
    # Restrict each observability row to D_t coordinates.
    restricted_rows: List[int] = []
    for r in rows:
        coords = 0
        for idx, v in enumerate(basis):
            if ((r & v).bit_count() & 1):
                coords |= 1 << idx
        restricted_rows.append(coords)
    # GF(2) rank of restricted_rows.
    rr = 0
    bdict: Dict[int, int] = {}
    for rv in restricted_rows:
        x = rv
        while x:
            p = x.bit_length() - 1
            if p in bdict:
                x ^= bdict[p]
            else:
                bdict[p] = x
                rr += 1
                break
    full_rank = 0
    fdict: Dict[int, int] = {}
    for rv in rows:
        x = rv
        while x:
            p = x.bit_length() - 1
            if p in fdict:
                x ^= fdict[p]
            else:
                fdict[p] = x
                full_rank += 1
                break
    return {
        "reachable_difference_dim": d,
        "reachable_linear_rank": rr,
        "full_linear_rank": full_rank,
        "linear_persistent_bits_at_layer": rr if rr else 0,
        "expected_class_count_at_layer": 1 << rr,
    }


def linear_observability_profile(
    rule: int,
    w: int,
    h: int,
    init_mode: str = "zero",
    final_interior: bool = False,
) -> Optional[dict]:
    """Layer-by-layer linear observability comparison (None if nonlinear)."""
    layers = []
    for t in range(h + 1):
        info = linear_observability(rule, w, h, t, init_mode, final_interior)
        if info is None:
            return None
        layers.append(info)
    return {
        "layers": layers,
        "max_reachable_linear_rank": max(
            x["reachable_linear_rank"] for x in layers
        ),
        "persistent_bits_linear": max(
            x["reachable_linear_rank"] for x in layers
        ),
    }


# ---------------------------------------------------------------------------
# Ordinary time-cut flattening rank baseline
# ---------------------------------------------------------------------------


def time_cut_ports(w: int, h: int, t: int) -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]]]:
    """Boundary port partition across the temporal cut just before time t.

    Past side: I plus L,R,LT,RT for times 0..t-1.
    Future side: L,R,LT,RT for times t..h-1 plus F.
    """
    if not (0 <= t <= h):
        raise ValueError("cut t must be in 0..h")
    past: List[Tuple[str, int]] = [("I", i) for i in range(w)]
    for s in range(t):
        for g in ("L", "R", "LT", "RT"):
            past.append((g, s))
    future: List[Tuple[str, int]] = []
    for s in range(t, h):
        for g in ("L", "R", "LT", "RT"):
            future.append((g, s))
    for i in range(w):
        future.append(("F", i))
    return past, future


def time_cut_flattening_rank(
    block, t: int, check_fraction: bool = True
) -> Dict[str, int]:
    """Exact rank of the boundary tensor flattening across a temporal cut."""
    from .rectangle import entry_port_bits, indicator_matrix
    from .linalg import gf2_rank, rank_mod_prime, rational_rank, fraction_rank

    past, future = time_cut_ports(block.w, block.h, t)
    entries = [
        entry_port_bits(inp, out, block.w, block.h)
        for inp, out in block.relation.items()
    ]
    mat = indicator_matrix(entries, past, future)
    q_rank = rational_rank(mat)
    out = {
        "t": t,
        "matrix_shape": [len(mat), len(mat[0]) if mat else 0],
        "rational_rank": q_rank,
        "gf2_rank": gf2_rank(mat),
        "rank_mod_1000003": rank_mod_prime(mat, 1000003),
        "bit_proxy_ceil_log2_rank": ceil_log2(max(1, q_rank)),
    }
    if check_fraction and len(mat) * (len(mat[0]) if mat else 0) <= 4096:
        out["fraction_rank"] = fraction_rank(mat)
    return out


def time_cut_rank_profile(block, check_fraction: bool = True) -> List[Dict[str, int]]:
    return [
        time_cut_flattening_rank(block, t, check_fraction=check_fraction)
        for t in range(block.h + 1)
    ]


# ---------------------------------------------------------------------------
# Boundary-query caching baseline
# ---------------------------------------------------------------------------


def boundary_query_cache_metrics(
    rule: int,
    w: int,
    h: int,
    init_mode: str = "zero",
    final_interior: bool = False,
    input_alphabet: Sequence[int] = DEFAULT_ALPHABET,
    workload: str = "exhaustive_once",
) -> dict:
    """Metrics for a boundary-query cache baseline.

    A query is (initial state, boundary input word of length h); the cached
    value is the exact output word (h endpoint pairs) plus the final interior
    when final_interior=True.  Key and value bit costs are counted separately
    from simulation work.  ``workload``:
      - "exhaustive_once": every possible query once;
      - "exhaustive_twice": every possible query twice in the same order;
      - "single_repeated": one fixed query repeated 4^h times.
    """
    alphabet = tuple(int(b) for b in input_alphabet)
    if init_mode == "zero":
        initial_states = [0]
    elif init_mode == "all":
        initial_states = list(range(1 << w))
    else:
        raise ValueError("init_mode must be 'zero' or 'all'")
    streams = list(product(alphabet, repeat=h))
    all_queries = [(x0, stream) for x0 in initial_states for stream in streams]
    if workload == "exhaustive_once":
        queries = all_queries
    elif workload == "exhaustive_twice":
        queries = all_queries + all_queries
    elif workload == "single_repeated":
        queries = [all_queries[0]] * len(all_queries)
    else:
        raise ValueError("unknown workload")
    key_bits = (w if init_mode == "all" else 0) + 2 * h
    value_bits = 2 * h + (w if final_interior else 0)
    cache: Dict[Tuple[int, Tuple[int, ...]], tuple] = {}
    hits = 0
    misses = 0
    for q in queries:
        if q in cache:
            hits += 1
        else:
            misses += 1
            x0, stream = q
            cur = x0
            outs = []
            for b in stream:
                cur, outp = step(rule, w, cur, b)
                outs.append((outp[0] << 1) | outp[1])
            cache[q] = (tuple(outs), cur if final_interior else None)
    entries = len(cache)
    return {
        "workload": workload,
        "query_count": len(queries),
        "cache_entries": entries,
        "hits": hits,
        "misses": misses,
        "key_bits_per_entry": key_bits,
        "value_bits_per_entry": value_bits,
        "cache_storage_bits": entries * (key_bits + value_bits),
        "cache_storage_bits_keys": entries * key_bits,
        "cache_storage_bits_values": entries * value_bits,
        "lookup_ops": len(queries),
        "miss_simulation_cell_evaluations": misses * h * w,
        "max_possible_distinct_queries": len(initial_states) * len(streams),
    }


def quotient_machine_dump(
    quot: dict, compute_distinguishing: bool = True
) -> dict:
    """JSON-friendly quotient machine description with transitions/suffixes."""
    h = quot["h"]
    alphabet = tuple(quot["input_alphabet"])
    layers = []
    for t in range(h + 1):
        states = sorted(quot["reachable_sets"][t])
        classes = []
        for cid, members in enumerate(quot["classes"][t]):
            entry = {
                "class_id": cid,
                "members": list(members),
                "representative": members[0],
            }
            if t < h:
                entry["transitions"] = [
                    {
                        "input_code": b,
                        "input_pair": list(decode_pair(b)),
                        "output_pair": list(decode_pair(quot["transition_table"][t][cid][b][0])),
                        "next_class": quot["transition_table"][t][cid][b][1],
                    }
                    for b in alphabet
                ]
            else:
                entry["terminal_payload"] = quot["terminal_payloads"][cid]
            classes.append(entry)
        layer = {
            "t": t,
            "reachable_states": states,
            "class_count": quot["class_counts"][t],
            "bits": quot["layer_bits"][t],
            "classes": classes,
        }
        if compute_distinguishing and t < h:
            dist = []
            for c1 in range(len(quot["classes"][t])):
                for c2 in range(c1 + 1, len(quot["classes"][t])):
                    x1 = quot["classes"][t][c1][0]
                    x2 = quot["classes"][t][c2][0]
                    suf = find_distinguishing_suffix(
                        quot["rule"],
                        quot["w"],
                        h,
                        t,
                        x1,
                        x2,
                        quot["final_interior"],
                        alphabet,
                    )
                    dist.append(
                        {
                            "classes": [c1, c2],
                            "suffix_codes": list(suf) if suf is not None else None,
                            "suffix_pairs": [
                                list(decode_pair(b)) for b in (suf or ())
                            ],
                        }
                    )
            layer["distinguishing_suffixes"] = dist
        layers.append(layer)
    return {
        "rule": quot["rule"],
        "w": quot["w"],
        "h": quot["h"],
        "init_mode": quot["init_mode"],
        "final_interior": quot["final_interior"],
        "input_alphabet": list(alphabet),
        "reachable_counts": quot["reachable_counts"],
        "class_counts": quot["class_counts"],
        "layer_bits": quot["layer_bits"],
        "max_class_count": quot["max_class_count"],
        "persistent_bits": quot["persistent_bits"],
        "layers": layers,
    }


def quotient_storage_metrics(quot: dict) -> dict:
    """Transition-table storage and runtime counts for the exact quotient.

    State storage is ``quot['persistent_bits']`` (free clock, layer-specific
    transitions).  Transition-table storage is counted per layer: each of
    the four input entries stores the next class index (ceil(log2 C_{t+1})
    bits) and the two endpoint output bits.  Runtime is separated from
    preprocessing/build cost.
    """
    h = quot["h"]
    alphabet = tuple(quot["input_alphabet"])
    layer_entries = []
    layer_bits = []
    total_entries = 0
    total_bits = 0
    for t in range(h):
        entries_t = quot["class_counts"][t] * len(alphabet)
        next_width = ceil_log2(quot["class_counts"][t + 1])
        bits_t = entries_t * (next_width + 2)
        layer_entries.append(entries_t)
        layer_bits.append(bits_t)
        total_entries += entries_t
        total_bits += bits_t
    state_input_pairs = sum(
        quot["reachable_counts"][t] * len(alphabet) for t in range(h)
    )
    return {
        "persistent_bits": quot["persistent_bits"],
        "layer_transition_entries": layer_entries,
        "layer_transition_bits": layer_bits,
        "transition_table_entries": total_entries,
        "transition_table_bits": total_bits,
        "build_state_input_pairs": state_input_pairs,
        "build_rule_cell_evaluations": state_input_pairs * quot["w"],
        "runtime_table_lookup_ops_per_step": 1,
        "runtime_endpoint_bits_emitted_per_step": 2,
        "runtime_rule_cell_evaluations_per_step": 0,
        "free_clock_assumption": True,
    }
