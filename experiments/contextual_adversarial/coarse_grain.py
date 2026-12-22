"""Independent Rule-90 closed-vs-open coarse-graining checkers (Round 3, lane 7).

Conventions (from context.md / ROUND3_BRIEF.md):
- rule bit f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1;
- ring state integer has cell i in bit i (little-endian);
- open block width 3, horizon 1: internal state x=(x0,x1,x2), boundary
  stream u=(L,R) in {0,1}^2; one synchronous step with external neighbours
  L left of cell 0 and R right of cell 2;
- outputs: full=(tL=x0, tR=x2, final y), traces=(tL,tR), final=y.
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from . import finite_state as fs


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def cell_bits(x: int, n: int = 3) -> Tuple[int, ...]:
    return tuple((x >> i) & 1 for i in range(n))


def bits_to_int(bits: Sequence[int]) -> int:
    return sum((b & 1) << i for i, b in enumerate(bits))


@lru_cache(maxsize=None)
def all_partitions(n: int) -> Tuple[Tuple[int, ...], ...]:
    """All set partitions of {0,...,n-1} as restricted-growth strings."""
    out: List[Tuple[int, ...]] = []
    a = [0] * n

    def rec(i: int, max_label: int) -> None:
        if i == n:
            out.append(tuple(a))
            return
        for value in range(max_label + 1):
            a[i] = value
            rec(i + 1, max(max_label, value + 1))

    rec(1, 1)
    return tuple(out)


def image_size(part: Sequence[int]) -> int:
    return max(part) + 1


def ring_step(rule: int, x: int, n: int = 3) -> int:
    b = cell_bits(x, n)
    out = [
        rule_bit(rule, b[(i - 1) % n], b[i], b[(i + 1) % n]) for i in range(n)
    ]
    return bits_to_int(out)


def ring_map(rule: int, steps: int = 1, n: int = 3) -> Tuple[int, ...]:
    res = []
    for x in range(1 << n):
        y = x
        for _ in range(steps):
            y = ring_step(rule, y, n)
        res.append(y)
    return tuple(res)


def parity3(x: int) -> int:
    b = cell_bits(x, 3)
    return b[0] ^ b[1] ^ b[2]


def site0(x: int) -> int:
    return x & 1


def is_congruence(f_map: Sequence[int], part: Sequence[int]) -> bool:
    seen: Dict[int, int] = {}
    for x, fx in enumerate(f_map):
        c = part[x]
        gc = part[fx]
        if c in seen and seen[c] != gc:
            return False
        seen[c] = gc
    return True


def retains(part: Sequence[int], observable: Sequence[int]) -> bool:
    seen: Dict[int, int] = {}
    for x, o in enumerate(observable):
        c = part[x]
        if c in seen and seen[c] != o:
            return False
        seen[c] = o
    return True


def quotient_maps(f_map: Sequence[int], part: Sequence[int]):
    classes = image_size(part)
    g: List[Optional[int]] = [None] * classes
    h: List[Optional[int]] = [None] * classes
    for x, fx in enumerate(f_map):
        c = part[x]
        if g[c] is None:
            g[c] = part[fx]
        elif g[c] != part[fx]:
            raise ValueError("not a congruence")
    return tuple(g)


def decoder_map(part: Sequence[int], observable: Sequence[int]):
    classes = image_size(part)
    h: List[Optional[int]] = [None] * classes
    for x, o in enumerate(observable):
        c = part[x]
        if h[c] is None:
            h[c] = o
        elif h[c] != o:
            raise ValueError("observable does not factor")
    return tuple(h)


def ring_quotient_counts(rule: int = 90, steps: int = 1, observable: str = "parity"):
    f_map = ring_map(rule, steps, 3)
    obs = (
        tuple(parity3(x) for x in range(8))
        if observable == "parity"
        else tuple(site0(x) for x in range(8))
    )
    counts: Dict[int, int] = {}
    for part in all_partitions(8):
        c = image_size(part)
        if not (2 <= c <= 7):
            continue
        if is_congruence(f_map, part) and retains(part, obs):
            counts[c] = counts.get(c, 0) + 1
    return {
        "rule": rule,
        "steps": steps,
        "observable": observable,
        "counts_by_classes": {str(k): v for k, v in sorted(counts.items())},
        "total_proper_quotients": sum(counts.values()),
        "min_classes": min(counts) if counts else None,
    }


def table_bit_cost(classes: int, n: int = 3, observable_bits: int = 1) -> dict:
    full_states = 1 << n
    cbits = fs.ceil_log2(classes)
    full_table = n * full_states + observable_bits * full_states
    g_bits = cbits * classes
    p_bits = cbits * full_states
    h_bits = observable_bits * classes
    total = g_bits + p_bits + h_bits
    return {
        "classes": classes,
        "class_bits": cbits,
        "full_table_bits": full_table,
        "G_table_bits": g_bits,
        "encoder_P_bits": p_bits,
        "decoder_h_bits": h_bits,
        "quotient_total_bits": total,
        "cheaper_state_bits": cbits < n,
        "cheaper_total_bits": total < full_table,
        "savings_total_bits": full_table - total,
    }


def ring_parity_witness():
    f_map = ring_map(90, 1, 3)
    part = tuple(parity3(x) for x in range(8))
    obs = part
    assert is_congruence(f_map, part)
    assert retains(part, obs)
    g = quotient_maps(f_map, part)
    h = decoder_map(part, obs)
    return {
        "rule": 90,
        "parity_partition": list(part),
        "classes": image_size(part),
        "bits": fs.ceil_log2(image_size(part)),
        "G_on_classes": list(g),
        "h_on_classes": list(h),
        "exact_pointwise_checks": all(
            part[f_map[x]] == g[part[x]] and obs[x] == h[part[x]]
            for x in range(8)
        ),
        "cost_classes_2": table_bit_cost(2),
        "cost_table": [table_bit_cost(c) for c in range(2, 8)],
    }


def ring_initial_set_and_window_attacks():
    f_map = ring_map(90, 1, 3)
    delta = {(s, "step"): f_map[s] for s in range(8)}
    output = {s: parity3(s) for s in range(8)}
    machine = fs.MooreMachine(range(8), ("step",), delta, output, range(8))
    cases = {}
    for name, init in (
        ("all_states", tuple(range(8))),
        ("even_parity_initial", tuple(x for x in range(8) if parity3(x) == 0)),
        ("odd_parity_initial", tuple(x for x in range(8) if parity3(x) == 1)),
        ("single_state_0", (0,)),
        ("single_state_1", (1,)),
    ):
        res = fs.moore_contextual_partition(machine, initial=init)
        cases[name] = {
            "initial_states": list(init),
            "reachable": list(res["reachable"]),
            "classes": res["classes"],
            "bits": res["bits"],
        }
    # Observable only the parity after k>=1 ring steps: always 0 for Rule 90.
    window_cases = {}
    for k in (1, 2):
        out_k = {}
        for s in range(8):
            y = s
            for _ in range(k):
                y = f_map[y]
            out_k[s] = parity3(y)
        m_k = fs.MooreMachine(range(8), ("step",), delta, out_k, range(8))
        res = fs.moore_contextual_partition(m_k)
        window_cases[f"parity_after_{k}_steps"] = {
            "outputs": [out_k[s] for s in range(8)],
            "classes": res["classes"],
            "bits": res["bits"],
        }
    return {
        "initial_set_cases": cases,
        "time_window_cases": window_cases,
        "note": (
            "Restricting the initial set to even parity (reachable invariant "
            "subset) or observing parity only after >=1 step reduces the "
            "closed-ring cost from 1 bit to 0 bits. The 1-bit cost requires "
            "unextended initial parity to be observed."
        ),
    }


# ---------------------------------------------------------------------------
# Open 3-cell block, horizon 1


def open_step(rule: int, x: int, L: int, R: int) -> int:
    b = cell_bits(x, 3)
    y0 = rule_bit(rule, L, b[0], b[1])
    y1 = rule_bit(rule, b[0], b[1], b[2])
    y2 = rule_bit(rule, b[1], b[2], R)
    return bits_to_int((y0, y1, y2))


def open_outputs(rule: int, x: int, L: int, R: int, variant: str):
    b = cell_bits(x, 3)
    y = open_step(rule, x, L, R)
    yb = cell_bits(y, 3)
    if variant == "full":
        return (b[0], b[2], y)
    if variant == "traces":
        return (b[0], b[2])
    if variant == "final":
        return y
    if variant == "final_parity":
        return (yb[0] ^ yb[1] ^ yb[2],)
    if variant == "endpoint_parity":
        return (b[0] ^ b[2],)
    if variant == "final_endpoints":
        return (yb[0], yb[2])
    if variant == "final_middle":
        return (yb[1],)
    if variant == "trace_xor_and_final":
        return (b[0] ^ b[2], y)
    raise ValueError(variant)


INTERFACE_VARIANTS = (
    "full",
    "traces",
    "final",
    "final_parity",
    "endpoint_parity",
    "final_endpoints",
    "final_middle",
    "trace_xor_and_final",
)


@lru_cache(maxsize=None)
def open_quotient_counts(
    rule: int = 90,
    variant: str = "full",
    alphabet_subset: Tuple[int, ...] = (0, 1, 2, 3),
) -> dict:
    counts: Dict[int, int] = {}
    min_partitions: Dict[int, List[Tuple[int, ...]]] = {}
    for part in all_partitions(8):
        c = image_size(part)
        if not (2 <= c <= 7):
            continue
        ok = True
        out_map = {}
        trans = {}
        for x in range(8):
            for u in alphabet_subset:
                L = (u >> 1) & 1
                R = u & 1
                o = open_outputs(rule, x, L, R, variant)
                key = (part[x], u)
                if key in out_map and out_map[key] != o:
                    ok = False
                    break
                out_map[key] = o
                y = open_step(rule, x, L, R)
                if key in trans and trans[key] != part[y]:
                    ok = False
                    break
                trans[key] = part[y]
            if not ok:
                break
        if ok:
            counts[c] = counts.get(c, 0) + 1
            if c <= 2:
                min_partitions.setdefault(c, []).append(part)
    return {
        "rule": rule,
        "variant": variant,
        "alphabet_subset": list(alphabet_subset),
        "counts_by_classes": {str(k): v for k, v in sorted(counts.items())},
        "total_proper_quotients": sum(counts.values()),
        "min_classes": min(counts) if counts else None,
        "c2_partitions": [list(p) for p in min_partitions.get(2, [])],
    }


def open_failure_witness():
    x_a = bits_to_int((0, 0, 0))  # integer 0, state 000
    x_b = bits_to_int((0, 1, 1))  # integer 6, lane-8 string "110"
    L, R = 0, 0
    out_a = {v: open_outputs(90, x_a, L, R, v) for v in INTERFACE_VARIANTS}
    out_b = {v: open_outputs(90, x_b, L, R, v) for v in INTERFACE_VARIANTS}
    return {
        "states": {
            "x_a": {"bits": list(cell_bits(x_a)), "integer": x_a, "parity": parity3(x_a)},
            "x_b": {"bits": list(cell_bits(x_b)), "integer": x_b, "parity": parity3(x_b)},
        },
        "boundary_LR": [L, R],
        "outputs": {
            "full": {"x_a": list(out_a["full"]), "x_b": list(out_b["full"])},
            "traces": {"x_a": list(out_a["traces"]), "x_b": list(out_b["traces"])},
            "final": {"x_a": out_a["final"], "x_b": out_b["final"]},
        },
        "same_parity": parity3(x_a) == parity3(x_b),
        "full_outputs_differ": out_a["full"] != out_b["full"],
        "trace_outputs_differ": out_a["traces"] != out_b["traces"],
        "final_outputs_differ": out_a["final"] != out_b["final"],
        "note": (
            "Both states have even parity, but endpoint traces (0,0) vs (0,1) "
            "and final states 000 vs 111 differ with boundary L=R=0; the "
            "closed parity quotient cannot support the trace-preserving interface."
        ),
    }


def open_minimal_replacement():
    """Exact minimal arbitrary transducer counts for Rule 90 open block."""
    boundary_alphabet = tuple(range(4))  # encoded 2L+R
    states = tuple(range(8))
    delta = {}
    for x in states:
        for u in boundary_alphabet:
            delta[(x, u)] = open_step(90, x, (u >> 1) & 1, u & 1)

    full_out = {
        (x, u): open_outputs(90, x, (u >> 1) & 1, u & 1, "full")
        for x in states
        for u in boundary_alphabet
    }
    final_out = {
        (x, u): open_outputs(90, x, (u >> 1) & 1, u & 1, "final")
        for x in states
        for u in boundary_alphabet
    }
    full_m = fs.MealyMachine(states, boundary_alphabet, delta, full_out, states)
    final_m = fs.MealyMachine(states, boundary_alphabet, delta, final_out, states)
    traces_m = fs.MooreMachine(
        states,
        boundary_alphabet,
        delta,
        {x: open_outputs(90, x, 0, 0, "traces") for x in states},
        states,
    )
    full_res = fs.mealy_contextual_partition(full_m)
    final_res = fs.mealy_contextual_partition(final_m)
    final_pair = fs.mealy_pair_marking(final_m)
    traces_res = fs.moore_contextual_partition(traces_m)
    traces_pair = fs.moore_pair_marking(traces_m)
    assert full_res["classes"] == 8
    assert final_res["classes"] == 4 == final_pair["classes"]
    assert traces_res["classes"] == 8 == traces_pair["classes"]
    # Verify final-only classes are exactly (x1, x0 xor x2).
    final_expected = {}
    for x in states:
        b = cell_bits(x, 3)
        final_expected.setdefault((b[1], b[0] ^ b[2]), set()).add(x)
    actual_sets = {frozenset(block) for block in final_res["blocks"]}
    expected_sets = {frozenset(v) for v in final_expected.values()}
    assert actual_sets == expected_sets

    # Full output is injective from state even for one fixed boundary stream.
    outputs_u0 = [open_outputs(90, x, 0, 0, "full") for x in states]
    assert len(set(outputs_u0)) == 8

    return {
        "boundary_alphabet": list(boundary_alphabet),
        "full_output_minimal_classes": full_res["classes"],
        "full_output_minimal_bits": full_res["bits"],
        "full_output_single_step_injective_for_u0": True,
        "traces_minimal_classes": traces_res["classes"],
        "traces_minimal_bits": traces_res["bits"],
        "final_minimal_classes": final_res["classes"],
        "final_minimal_bits": final_res["bits"],
        "final_classes_as_sets": sorted(
            sorted(block) for block in final_res["blocks"]
        ),
        "final_class_signature": "(x1, x0 xor x2)",
        "note": (
            "Mealy/Moore pair-marking and partition refinement agree: full and "
            "trace-preserving interfaces require all 8 states (3 bits); the "
            "final-only interface needs exactly 4 classes (2 bits). No cheaper "
            "arbitrary transducer exists for full/traces."
        ),
    }


def open_initial_and_interface_attacks():
    # Reachability from single initial states under all 4 boundary streams.
    def reach_from(init_set, alphabet):
        seen = set(init_set)
        queue = deque(init_set)
        while queue:
            x = queue.popleft()
            for u in alphabet:
                y = open_step(90, x, (u >> 1) & 1, u & 1)
                if y not in seen:
                    seen.add(y)
                    queue.append(y)
        return tuple(sorted(seen))

    reach_single = {}
    for x0 in range(8):
        reach = reach_from({x0}, (0, 1, 2, 3))
        reach_single[str(x0)] = {"reachable": list(reach), "size": len(reach)}
    restricted_u = {}
    for alph in ((0,), (0, 3), (1, 2), (0, 1, 2, 3)):
        r0 = reach_from({0}, alph)
        r_all = reach_from(tuple(range(8)), alph)
        restricted_u[str(list(alph))] = {
            "from_singleton_0": list(r0),
            "from_all_states": list(r_all),
        }
    interface_counts = {}
    for variant in INTERFACE_VARIANTS:
        res = open_quotient_counts(90, variant, (0, 1, 2, 3))
        interface_counts[variant] = {
            "total_proper_quotients": res["total_proper_quotients"],
            "min_classes": res["min_classes"],
            "counts_by_classes": res["counts_by_classes"],
            "c2_partitions": res["c2_partitions"],
        }
    # Periodic ring closure: set L=x2, R=x0; compare with ring_step.
    periodic_equals_ring = all(
        open_step(90, x, cell_bits(x, 3)[2], cell_bits(x, 3)[0])
        == ring_step(90, x, 3)
        for x in range(8)
    )
    return {
        "reachability_single_initial_all_boundaries": reach_single,
        "reachability_by_boundary_alphabet": restricted_u,
        "interface_variant_counts": interface_counts,
        "periodic_closure_equals_ring_step": periodic_equals_ring,
        "note": (
            "Every singleton initial state reaches all 8 states under the full "
            "boundary alphabet, so alternative initial sets do not explain the "
            "open obstruction. Coarsening the interface (e.g. final_parity) "
            "does restore a 2-class quotient: C(R|E) is interface-encoding-"
            "dependent. Periodic closure L=x2,R=x0 recovers the closed ring."
        ),
    }


def coarse_grain_all():
    return {
        "closed_ring": {
            "parity_quotients": ring_quotient_counts(90, 1, "parity"),
            "site0_quotients": ring_quotient_counts(90, 1, "site0"),
            "parity_witness": ring_parity_witness(),
            "initial_set_and_window_attacks": ring_initial_set_and_window_attacks(),
        },
        "open_block": {
            "full_quotients": open_quotient_counts(90, "full"),
            "traces_quotients": open_quotient_counts(90, "traces"),
            "final_quotients": open_quotient_counts(90, "final"),
            "failure_witness": open_failure_witness(),
            "minimal_replacement": open_minimal_replacement(),
            "initial_and_interface_attacks": open_initial_and_interface_attacks(),
        },
    }
