"""Track B: bounded exact benchmark for Rule-110 gadget/simulation candidates.

There is no verified Rule-110 universal gadget library in this lane.  The
benchmark therefore evaluates concrete bounded candidates:

  * expanded ring brute force (baseline),
  * SLP causal-cone query (oracle for SLP rows),
  * periodic-block collapse with/without a finite seed,
  * bounded gadget-window simulation (exact cone radius vs truncated radius),
  * aligned block-codebook search for induced macro CA rules,
  * small periodic-background/ether search.

All sizes are bounded and exhaustive over the declared finite domains.  Failure
of a bounded candidate is not evidence that the H1/H110-ring simulation lift is
false.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import additive
from .core import (
    CandidateRejected,
    ResourceLimitError,
    SLP,
    anf_gate_ops,
    ceil_log2,
    rule_bit,
    step_ring,
    total_ops,
    zero_counters,
)

RULE110 = 110


# ---------------------------------------------------------------------------
# Explicit-row ring baseline and small helpers
# ---------------------------------------------------------------------------


def expanded_ring_row(
    row: Sequence[int], rule: int, T: int, target: int
) -> Dict[str, Any]:
    """Exact explicit-row ring simulation with declared counters."""
    if T < 0:
        raise ValueError("negative time")
    N = len(row)
    if N == 0:
        raise ValueError("empty row")
    current = [int(b) & 1 for b in row]
    for _ in range(T):
        current = list(step_ring(current, rule))
    output = int(current[target % N])
    gate = anf_gate_ops(rule)
    rule_evals = N * T
    counters = zero_counters()
    counters["rule_evals"] = rule_evals
    counters["bit_ops"] = N + 1 + rule_evals * (4 + gate)
    counters["index_ops"] = rule_evals
    return {
        "algorithm": "expanded_ring_row",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": 2 * N,
        "width": N,
        "steps": T,
    }


def r110_slp_cone(slp: SLP, T: int, target: int, model: str = "ring") -> Dict[str, Any]:
    return additive.cone_candidate(slp, RULE110, T, target, model=model)


def r110_expanded_slp(
    slp: SLP, T: int, target: int, model: str = "ring"
) -> Dict[str, Any]:
    return additive.expanded_baseline(slp, RULE110, T, target, model=model)


# ---------------------------------------------------------------------------
# Periodic-block collapse
# ---------------------------------------------------------------------------


def periodic_block_verify(
    pattern: Sequence[int], repeats: int, T: int, rule: int = RULE110
) -> Dict[str, Any]:
    """Check whether a repetition of ``pattern`` evolves as the small p-ring.

    Exact theorem for any radius-one CA and any ring multiple of p; the finite
    check here supplies exact costs for the declared instance.
    """
    if repeats <= 0 or not pattern:
        raise ValueError("pattern and repeats must be positive")
    p = len(pattern)
    N = p * repeats
    wide_row = tuple(int(b) & 1 for b in pattern) * repeats
    wide = expanded_ring_row(wide_row, rule, T, 0)
    small = expanded_ring_row(tuple(int(b) & 1 for b in pattern), rule, T, 0)
    # Compare every cell exactly; recompute rows once without duplicating counters.
    wide_cur = list(wide_row)
    small_cur = [int(b) & 1 for b in pattern]
    for _ in range(T):
        wide_cur = list(step_ring(wide_cur, rule))
        small_cur = list(step_ring(small_cur, rule))
    matches = all(wide_cur[i] == small_cur[i % p] for i in range(N))
    gate = anf_gate_ops(rule)
    block_rule_evals = p * T
    block_counters = zero_counters()
    block_counters["rule_evals"] = block_rule_evals
    block_counters["bit_ops"] = p + 1 + block_rule_evals * (4 + gate)
    block_counters["index_ops"] = block_rule_evals
    return {
        "pattern": list(pattern),
        "period": p,
        "repeats": repeats,
        "N": N,
        "T": T,
        "matches": matches,
        "wide_row_output": int(wide_cur[0]),
        "small_ring_output": int(small_cur[0]),
        "wide_rule_evals": N * T,
        "block_rule_evals": block_rule_evals,
        "block_total_ops": total_ops(block_counters),
        "block_memory_bits": 2 * p,
        "wide_memory_bits": 2 * N,
        "ratio_block_to_wide_ops": {
            "numerator": block_rule_evals,
            "denominator": N * T if N * T else 1,
        }
        if N * T
        else None,
    }


def seed_plus_background_row(
    background: Sequence[int], N: int, seed_pos: int, seed_bits: Sequence[int]
) -> Tuple[int, ...]:
    if not background or len(background) <= 0:
        raise ValueError("empty background")
    if not (0 < N and N % len(background) == 0):
        raise ValueError("N must be a positive multiple of background period")
    row = list(background) * (N // len(background))
    for offset, bit in enumerate(seed_bits):
        idx = (seed_pos + offset) % N
        row[idx] = int(bit) & 1
    return tuple(row)


def background_only_candidate(
    background: Sequence[int], N: int, T: int, target: int, rule: int = RULE110
) -> Dict[str, Any]:
    """Predict a seed+background row using only the p-periodic background."""
    p = len(background)
    if N % p != 0:
        raise CandidateRejected("period_not_divisor", f"N={N} p={p}")
    small = tuple(int(b) & 1 for b in background)
    for _ in range(T):
        small = step_ring(small, rule)
    output = int(small[target % p])
    counters = zero_counters()
    counters["rule_evals"] = p * T
    counters["bit_ops"] = p * T * (4 + anf_gate_ops(rule)) + p
    counters["index_ops"] = p * T
    return {
        "algorithm": "background_only_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": 2 * p,
        "background_period": p,
    }


# ---------------------------------------------------------------------------
# Bounded gadget-window simulation
# ---------------------------------------------------------------------------


def gadget_window_candidate(
    row: Sequence[int],
    T: int,
    target: int,
    W: int,
    rule: int = RULE110,
    boundary_mode: str = "zero",
    background: Optional[Sequence[int]] = None,
    model: str = "ring",
) -> Dict[str, Any]:
    """Simulate only a radius-W window around the target.

    On a ring (or zero-padded infinite line), W = T is exact because the
    radius-one causal cone at time T lies inside distance T.  W < T can fail
    when omitted initial cells influence the target; it can still match on
    degenerate/periodic rows, which is a false-positive mechanism.

    ``boundary_mode``:
      * ``zero``       - cells outside the window are fixed to zero;
      * ``background`` - cells outside the window follow ``background``
                         (periodic extension), default background zeros.
    """
    if T < 0 or W < 0:
        raise ValueError("nonnegative T and W required")
    if boundary_mode not in ("zero", "background"):
        raise ValueError("unknown boundary_mode")
    N = len(row)
    if N == 0:
        raise ValueError("empty row")
    if model not in ("ring", "infinite"):
        raise CandidateRejected("unsupported_model", model)
    gate = anf_gate_ops(rule)

    if model == "ring":
        positions = [(target + d) % N for d in range(-W, W + 1)]
        if len(set(positions)) < len(positions) or W >= N:
            # Window covers duplicated ring positions: exact fallback is full ring.
            current = [int(row[p]) for p in range(N)]
            for _ in range(T):
                current = list(step_ring(current, rule))
            output = int(current[target % N])
            eff_width = N
        else:
            eff_width = len(positions)
            window_pos = positions
            local_index = {p: i for i, p in enumerate(window_pos)}
            cur: List[int] = [int(row[p]) for p in window_pos]
            bg = tuple(int(b) & 1 for b in background) if background else None
            for _ in range(T):
                nxt = [0] * eff_width
                for i, p in enumerate(window_pos):
                    if i == 0:
                        if bg is not None and boundary_mode == "background":
                            left = bg[(p - 1) % len(bg)]
                        else:
                            left = 0
                    else:
                        left = cur[i - 1]
                    if i == eff_width - 1:
                        if bg is not None and boundary_mode == "background":
                            right = bg[(p + 1) % len(bg)]
                        else:
                            right = 0
                    else:
                        right = cur[i + 1]
                    nxt[i] = rule_bit(rule, left, cur[i], right)
                cur = nxt
            output = int(cur[local_index[target % N]])
    else:
        # Infinite line with initial support [0, N); window is centered at target.
        lo = target - W
        hi = target + W
        eff_width = 2 * W + 1
        bg = tuple(int(b) & 1 for b in background) if background else None

        def init_at(p: int) -> int:
            if 0 <= p < N:
                return int(row[p])
            if bg is not None and boundary_mode == "background":
                return bg[p % len(bg)]
            return 0

        cur = [init_at(p) for p in range(lo, hi + 1)]
        for _ in range(T):
            nxt = [0] * eff_width
            for i in range(eff_width):
                p = lo + i
                left = cur[i - 1] if i > 0 else init_at(p - 1)
                right = cur[i + 1] if i + 1 < eff_width else init_at(p + 1)
                nxt[i] = rule_bit(rule, left, cur[i], right)
            cur = nxt
        output = int(cur[W])

    rule_evals = eff_width * T
    counters = zero_counters()
    counters["rule_evals"] = rule_evals
    counters["bit_ops"] = eff_width + 1 + rule_evals * (4 + gate)
    counters["index_ops"] = rule_evals
    return {
        "algorithm": "gadget_window_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": 2 * eff_width + (len(background) if background else 0),
        "window_radius": W,
        "effective_width": eff_width,
        "boundary_mode": boundary_mode,
        "steps": T,
    }


# ---------------------------------------------------------------------------
# Aligned block-codebook search for induced macro CA rules
# ---------------------------------------------------------------------------


def _decode_block(value: int, L: int) -> Tuple[int, ...]:
    """Bit j of value is left-to-right cell j of the block."""
    return tuple((value >> j) & 1 for j in range(L))


def _encode_block(bits: Sequence[int]) -> int:
    value = 0
    for j, bit in enumerate(bits):
        value |= (int(bit) & 1) << j
    return value


def block_step_map(rule: int, L: int) -> Tuple[Dict[Tuple[int, int, int], int], int]:
    """Map every triple of L-bit blocks to the central block after L steps.

    Returns ``(g, rule_evals)`` where g[(a,b,c)] = central block (bit 0 is the
    leftmost cell) after L synchronous steps on the 3L-cell periodic word abc.
    The central block's causal cone stays strictly inside the 3L cells, so a
    3L ring simulation is exact for the central block.
    """
    total_blocks = 1 << L
    g: Dict[Tuple[int, int, int], int] = {}
    evals = 0
    for a in range(total_blocks):
        abits = _decode_block(a, L)
        for b in range(total_blocks):
            bbits = _decode_block(b, L)
            for c in range(total_blocks):
                cbits = _decode_block(c, L)
                word = list(abits + bbits + cbits)
                for _ in range(L):
                    word = list(step_ring(word, rule))
                    evals += 3 * L
                central = word[L : 2 * L]
                g[(a, b, c)] = _encode_block(central)
    return g, evals


def block_step_map_one(rule: int, L: int) -> Tuple[Dict[Tuple[int, int, int], int], int]:
    """Broken one-step block map used to expose a false-positive screen."""
    total_blocks = 1 << L
    g: Dict[Tuple[int, int, int], int] = {}
    evals = 0
    for a in range(total_blocks):
        abits = _decode_block(a, L)
        for b in range(total_blocks):
            bbits = _decode_block(b, L)
            for c in range(total_blocks):
                cbits = _decode_block(c, L)
                word = list(abits + bbits + cbits)
                word = list(step_ring(word, rule))
                evals += 3 * L
                central = word[L : 2 * L]
                g[(a, b, c)] = _encode_block(central)
    return g, evals


def _subset_is_closed(g: Dict[Tuple[int, int, int], int], subset: Sequence[int]) -> Tuple[bool, int]:
    checked = 0
    member = set(subset)
    for a in subset:
        for b in subset:
            for c in subset:
                checked += 1
                if g[(a, b, c)] not in member:
                    return False, checked
    return True, checked


def _macro_rule_properties(
    subset: Sequence[int], g: Dict[Tuple[int, int, int], int]
) -> Dict[str, Any]:
    q = len(subset)
    index = {block: i for i, block in enumerate(subset)}
    table = []
    for a in subset:
        for b in subset:
            for c in subset:
                table.append(index[g[(a, b, c)]])
    constant = len(set(table)) == 1
    left_perm = True
    centre_perm = True
    right_perm = True
    for b in range(q):
        for c in range(q):
            if len({table[(a * q + b) * q + c] for a in range(q)}) != q:
                left_perm = False
    for a in range(q):
        for c in range(q):
            if len({table[(a * q + b) * q + c] for b in range(q)}) != q:
                centre_perm = False
    for a in range(q):
        for b in range(q):
            if len({table[(a * q + b) * q + c] for c in range(q)}) != q:
                right_perm = False
    affine_q2 = None
    if q == 2:
        affine = True
        e = table[0]
        A = table[4] ^ e
        B = table[2] ^ e
        C = table[1] ^ e
        for mask in range(8):
            a = (mask >> 2) & 1
            b = (mask >> 1) & 1
            c = mask & 1
            if table[mask] != ((A * a) ^ (B * b) ^ (C * c) ^ e):
                affine = False
                break
        affine_q2 = affine
    return {
        "q": q,
        "table": table,
        "constant": constant,
        "left_permutive": left_perm,
        "centre_permutive": centre_perm,
        "right_permutive": right_perm,
        "affine_q2": affine_q2,
        "nontrivial": not constant
        and (left_perm or centre_perm or right_perm or len(set(table)) > 1),
    }


def _verify_macro_ring(
    subset: Sequence[int],
    table: Sequence[int],
    g: Dict[Tuple[int, int, int], int],
    L: int,
    macro_width: int,
    macro_steps: int,
    rule: int = RULE110,
) -> Tuple[int, int, int]:
    """Compare macro CA evolution to F_rule^{macro_steps*L} on block rows.

    Returns (cells_checked, mismatches, rule_evals).
    """
    q = len(subset)
    if q ** macro_width > 1024:
        return 0, 0, 0
    checks = 0
    mismatches = 0
    evals = 0
    for macro_word in product(range(q), repeat=macro_width):
        bit_row: List[int] = []
        for sym in macro_word:
            bit_row.extend(_decode_block(subset[sym], L))
        macro = list(macro_word)
        data = list(bit_row)
        for _ in range(macro_steps):
            for _ in range(L):
                data = list(step_ring(data, rule))
                evals += len(data)
            macro = [
                table[
                    (macro[(i - 1) % macro_width] * q + macro[i]) * q
                    + macro[(i + 1) % macro_width]
                ]
                for i in range(macro_width)
            ]
        for i, sym in enumerate(macro):
            expected = _decode_block(subset[sym], L)
            got = data[i * L : (i + 1) * L]
            checks += L
            if tuple(got) != expected:
                mismatches += 1
    return checks, mismatches, evals


def search_block_codebooks(
    L: int,
    rule: int = RULE110,
    max_subset_size: Optional[int] = None,
    verify_macro_widths: Sequence[int] = (3, 4),
    macro_steps: int = 2,
    max_recorded: int = 12,
) -> Dict[str, Any]:
    """Bounded exhaustive search over aligned block codebooks C subset blocks(L).

    C is closed iff g(C^3) subset C, where g is the central-block map after L
    Rule-110 steps.  Closed C induce a radius-one q=|C| macro CA by definition
    (well-defined on C^3); we verify that macro evolution matches F_rule^{s*L}
    on encoded macro rings.  ``max_subset_size`` bounds the search; when None
    all subsets of size >=2 are enumerated (feasible for L <= 3).
    """
    total_blocks = 1 << L
    g, precompute_evals = block_step_map(rule, L)
    max_size = total_blocks if max_subset_size is None else min(
        max_subset_size, total_blocks
    )
    subsets_checked = 0
    closure_failures = 0
    closed: List[Dict[str, Any]] = []
    trilpe_checks = 0
    for size in range(2, max_size + 1):
        for subset in __import__("itertools").combinations(range(total_blocks), size):
            subsets_checked += 1
            ok, checked = _subset_is_closed(g, subset)
            trilpe_checks += checked
            if not ok:
                closure_failures += 1
                continue
            props = _macro_rule_properties(subset, g)
            macro_checks = 0
            macro_mismatches = 0
            verify_evals = 0
            for mw in verify_macro_widths:
                cks, mm, ev = _verify_macro_ring(
                    subset, props["table"], g, L, mw, macro_steps, rule=rule
                )
                macro_checks += cks
                macro_mismatches += mm
                verify_evals += ev
            record = {
                "L": L,
                "subset": list(subset),
                "q": props["q"],
                "proper": size < total_blocks,
                "constant": props["constant"],
                "left_permutive": props["left_permutive"],
                "centre_permutive": props["centre_permutive"],
                "right_permutive": props["right_permutive"],
                "affine_q2": props["affine_q2"],
                "nontrivial": props["nontrivial"],
                "table_sha256": __import__("hashlib").sha256(
                    bytes(props["table"])
                ).hexdigest(),
                "macro_checks": macro_checks,
                "macro_mismatches": macro_mismatches,
                "macro_rule_evals": verify_evals,
            }
            if size < total_blocks or props["q"] <= 3:
                record["table"] = props["table"]
            closed.append(record)
    nontrivial_closed = [r for r in closed if r["nontrivial"]]
    proper_nontrivial = [r for r in nontrivial_closed if r["proper"]]
    return {
        "rule": rule,
        "L": L,
        "total_blocks": total_blocks,
        "max_subset_size": max_size,
        "subsets_checked": subsets_checked,
        "closure_failures": closure_failures,
        "triple_checks": trilpe_checks,
        "precompute_rule_evals": precompute_evals,
        "closed_subset_count": len(closed),
        "closed_nontrivial_count": len(nontrivial_closed),
        "closed_proper_nontrivial_count": len(proper_nontrivial),
        "macro_mismatch_count": sum(r["macro_mismatches"] for r in closed),
        "macro_rule_evals": sum(r["macro_rule_evals"] for r in closed),
        "closed_subsets": closed[:max_recorded],
        "proper_nontrivial_subsets": proper_nontrivial[:max_recorded],
        "closed_subsets_truncated": len(closed) > max_recorded,
    }


def block_partial_screen_false_positives(
    L: int, max_subset_size: Optional[int] = None
) -> Dict[str, Any]:
    """False-positive screen that validates a codebook on constant triples only.

    It checks ``g(b,b,b) in C`` for every b in C and one fixed mixed triple,
    then declares the codebook closed.  This models checking a gadget on a
    periodic background (or a single configuration) only; we count codebooks
    that pass this screen but fail the exhaustive ``g(C^3) subset C`` test.
    """
    total_blocks = 1 << L
    g, _ = block_step_map(RULE110, L)
    max_size = total_blocks if max_subset_size is None else min(
        max_subset_size, total_blocks
    )
    checked = 0
    passed = 0
    false_positives = 0
    witness: Optional[Dict[str, Any]] = None
    for size in range(2, max_size + 1):
        for subset in __import__("itertools").combinations(range(total_blocks), size):
            checked += 1
            member = set(subset)
            screen_ok = all(g[(b, b, b)] in member for b in subset)
            if screen_ok and size >= 2:
                a, b, c = subset[0], subset[-1], subset[size // 2]
                screen_ok = g[(a, b, c)] in member
            if not screen_ok:
                continue
            passed += 1
            ok_full, _ = _subset_is_closed(g, subset)
            if not ok_full:
                false_positives += 1
                if witness is None:
                    witness = {"L": L, "subset": list(subset), "q": size}
    return {
        "L": L,
        "subsets_checked": checked,
        "screen_passed_subsets": passed,
        "false_positives_under_full_closure": false_positives,
        "witness": witness,
    }


def block_one_step_screen_false_positives(
    L: int, max_subset_size: Optional[int] = None
) -> Dict[str, Any]:
    """Count codebooks closed under the broken one-step block map but not F^L."""
    total_blocks = 1 << L
    gL, _ = block_step_map(RULE110, L)
    g1, _ = block_step_map_one(RULE110, L)
    max_size = total_blocks if max_subset_size is None else min(
        max_subset_size, total_blocks
    )
    checked = 0
    one_step_closed = 0
    false_positives = 0
    witness: Optional[Dict[str, Any]] = None
    for size in range(2, max_size + 1):
        for subset in __import__("itertools").combinations(range(total_blocks), size):
            checked += 1
            ok1, _ = _subset_is_closed(g1, subset)
            if not ok1:
                continue
            one_step_closed += 1
            okL, _ = _subset_is_closed(gL, subset)
            if not okL:
                false_positives += 1
                if witness is None:
                    witness = {"L": L, "subset": list(subset), "q": size}
    return {
        "L": L,
        "subsets_checked": checked,
        "one_step_closed_subsets": one_step_closed,
        "false_positives_under_L_step_dynamics": false_positives,
        "witness": witness,
    }


# ---------------------------------------------------------------------------
# Small periodic-background / ether search
# ---------------------------------------------------------------------------


def search_periodic_backgrounds(
    rule: int = RULE110, max_p: int = 6, max_t: int = 6
) -> Dict[str, Any]:
    """Find small patterns whose p-ring orbit returns to itself by time max_t."""
    found: List[Dict[str, Any]] = []
    patterns_checked = 0
    rule_evals = 0
    for p in range(1, max_p + 1):
        for bits in product((0, 1), repeat=p):
            patterns_checked += 1
            cur = list(bits)
            hit = None
            for t in range(1, max_t + 1):
                cur = list(step_ring(cur, rule))
                rule_evals += p
                if tuple(cur) == tuple(bits):
                    hit = t
                    break
            if hit is not None and any(bits):
                found.append({"pattern": list(bits), "period": p, "time_period": hit})
    return {
        "rule": rule,
        "max_p": max_p,
        "max_t": max_t,
        "patterns_checked": patterns_checked,
        "rule_evals": rule_evals,
        "nonzero_periodic_count": len(found),
        "backgrounds": found,
    }
