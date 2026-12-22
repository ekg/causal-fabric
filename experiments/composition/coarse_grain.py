"""Finite-domain coarse-graining and compositional interface checks.

The primary finite ring domain is N=3 cells, i.e. all 8 configurations.
The primary open-block domain is width w=3, height h=1, i.e. all 8 internal
states and all 4 exogenous boundary pairs (L,R).
"""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product


def int_to_bits(value, n):
    """Cell i is bit i of value (little-endian)."""
    return tuple((value >> i) & 1 for i in range(n))


def bits_to_int(bits):
    return sum(bit << i for i, bit in enumerate(bits))


def evolve_ring(bits, rule, steps, n=3):
    state = tuple(bits)
    for _ in range(steps):
        state = tuple(
            (rule >> (4 * state[(i - 1) % n] + 2 * state[i] + state[(i + 1) % n])) & 1
            for i in range(n)
        )
    return state


def ring_map(rule, steps, n=3):
    return tuple(
        bits_to_int(evolve_ring(int_to_bits(x, n), rule, steps, n))
        for x in range(1 << n)
    )


@lru_cache(maxsize=None)
def all_partitions(n):
    """All set partitions of {0,...,n-1} as restricted growth strings."""
    a = [0] * n

    def rec(i, max_label):
        if i == n:
            yield tuple(a)
            return
        for value in range(max_label + 1):
            a[i] = value
            yield from rec(i + 1, max(max_label, value + 1))

    return tuple(rec(1, 1))


def image_size(part):
    return max(part) + 1


def is_congruence(f_map, part):
    """P F = G P is well defined iff P(F(x)) is constant on P-classes."""
    classes = image_size(part)
    images = [-1] * classes
    for x, fx in enumerate(f_map):
        c = part[x]
        gc = part[fx]
        if images[c] == -1:
            images[c] = gc
        elif images[c] != gc:
            return False
    return True


def retains_observable(part, observable):
    """Observable O factors through P iff O is constant on P-classes."""
    classes = image_size(part)
    values = [None] * classes
    for x, obs in enumerate(observable):
        c = part[x]
        if values[c] is None:
            values[c] = obs
        elif values[c] != obs:
            return False
    return True


def quotient_map(f_map, part):
    """Define G on class labels for a validated congruence partition."""
    classes = image_size(part)
    g_map = [None] * classes
    for x, fx in enumerate(f_map):
        c = part[x]
        value = part[fx]
        if g_map[c] is None:
            g_map[c] = value
        elif g_map[c] != value:
            raise ValueError("partition is not a congruence")
    return tuple(g_map)


def verify_quotient_equality(f_map, part, g_map):
    """Explicit pointwise check P(F(x)) = G(P(x)) on the whole domain."""
    return all(part[f_map[x]] == g_map[part[x]] for x in range(len(f_map)))


def decoder_map(part, observable):
    classes = image_size(part)
    h_map = [None] * classes
    for x, obs in enumerate(observable):
        c = part[x]
        if h_map[c] is None:
            h_map[c] = obs
        elif h_map[c] != obs:
            raise ValueError("observable does not factor through partition")
    return tuple(h_map)


def ceil_log2(c):
    return (c - 1).bit_length() if c > 1 else 0


def quotient_cost(n, classes, observable_bits=1):
    """Table-bit cost model including encoder P and decoder h.

    Full block: table of F on 2^n states with n-bit outputs plus observable
    truth table. Quotient: G table on class labels, encoder P table on all
    full states, and observable decoder table on classes.
    """
    full_states = 1 << n
    bits_state_full = n
    bits_state_quotient = ceil_log2(classes)
    full_table = n * full_states + observable_bits * full_states
    g_table = ceil_log2(classes) * classes
    p_table = ceil_log2(classes) * full_states
    h_table = observable_bits * classes
    quotient_table = g_table + p_table + h_table
    return {
        "full_states": full_states,
        "classes": classes,
        "full_state_bits": bits_state_full,
        "quotient_state_bits": bits_state_quotient,
        "full_table_bits": full_table,
        "g_table_bits": g_table,
        "encoder_p_bits": p_table,
        "decoder_h_bits": h_table,
        "quotient_total_bits": quotient_table,
        "cheaper_state_bits": bits_state_quotient < bits_state_full,
        "cheaper_total_bits": quotient_table < full_table,
        "savings_total_bits": full_table - quotient_table,
    }


def congruence_partitions(f_map, partitions=None):
    n = len(f_map)
    if partitions is None:
        partitions = all_partitions(n)
    return [part for part in partitions if is_congruence(f_map, part)]


def observable_tuple(name, n=3):
    if name == "parity":
        return tuple(sum(int_to_bits(x, n)) % 2 for x in range(1 << n))
    if name == "site0":
        return tuple(int_to_bits(x, n)[0] for x in range(1 << n))
    raise ValueError(f"unknown observable: {name}")


def collect_ring_quotients(rule, steps=1, n=3, observable="parity", partitions=None):
    """Return all proper nonconstant exact quotients (image size 2..2^n-1)."""
    if n != 3:
        raise ValueError("exhaustive partition enumeration is implemented for n=3")
    f_map = ring_map(rule, steps, n)
    obs = observable_tuple(observable, n)
    if partitions is None:
        partitions = all_partitions(1 << n)
    results = []
    for part in congruence_partitions(f_map, partitions):
        classes = image_size(part)
        if not (2 <= classes < (1 << n)):
            continue
        if not retains_observable(part, obs):
            continue
        results.append(
            {
                "partition": part,
                "classes": classes,
                "f_map": f_map,
                "g_map": quotient_map(f_map, part),
                "h_map": decoder_map(part, obs),
                "cost": quotient_cost(n, classes),
            }
        )
    for item in results:
        if not verify_quotient_equality(item["f_map"], item["partition"], item["g_map"]):
            raise AssertionError("exact quotient equality failed")
    return results


def search_ring_all_rules(rules=range(256), steps=(1, 2), n=3, observables=("parity", "site0")):
    """Exhaustive exact-quotient counts for all rules, k, and observables."""
    if n != 3:
        raise ValueError("exhaustive partition enumeration is implemented for n=3")
    partitions = all_partitions(1 << n)
    congruence_cache = {}
    out = {}
    for rule in rules:
        for k in steps:
            f_map = ring_map(rule, k, n)
            if f_map not in congruence_cache:
                congruence_cache[f_map] = congruence_partitions(f_map, partitions)
            congs = congruence_cache[f_map]
            per_obs = {}
            for obs_name in observables:
                obs = observable_tuple(obs_name, n)
                retained = [
                    part
                    for part in congs
                    if 2 <= image_size(part) < (1 << n) and retains_observable(part, obs)
                ]
                counts_by_c = Counter(image_size(part) for part in retained)
                cheaper_bits = 0
                cheaper_state = 0
                for part in retained:
                    cost = quotient_cost(n, image_size(part))
                    if cost["cheaper_total_bits"]:
                        cheaper_bits += 1
                    if cost["cheaper_state_bits"]:
                        cheaper_state += 1
                per_obs[obs_name] = {
                    "proper_exact_count": len(retained),
                    "counts_by_image_size": {str(c): counts_by_c[c] for c in sorted(counts_by_c)},
                    "minimum_image_size": min(counts_by_c) if counts_by_c else None,
                    "cheaper_total_bits_count": cheaper_bits,
                    "cheaper_state_bits_count": cheaper_state,
                }
            out[f"{rule}:{k}"] = per_obs
    return out


# --- Open spacetime block and input-aware replacement ----------------------

def evolve_open_step(state, left, right, rule):
    w = len(state)
    out = []
    for i in range(w):
        l = left if i == 0 else state[i - 1]
        r = right if i == w - 1 else state[i + 1]
        c = state[i]
        out.append((rule >> (4 * l + 2 * c + r)) & 1)
    return tuple(out)


def boundary_streams(h):
    streams = []
    for bits in product((0, 1), repeat=2 * h):
        streams.append(tuple((bits[2 * t], bits[2 * t + 1]) for t in range(h)))
    return streams


def open_block_behavior(rule, w=3, h=1):
    """All internal initial states x and all exogenous streams u=(L_t,R_t)."""
    streams = boundary_streams(h)
    states = list(range(1 << w))
    behavior = {}
    for x in states:
        initial = int_to_bits(x, w)
        for ui, stream in enumerate(streams):
            cur = initial
            traces_l = []
            traces_r = []
            for left, right in stream:
                traces_l.append(cur[0])
                traces_r.append(cur[-1])
                cur = evolve_open_step(cur, left, right, rule)
            behavior[(x, ui)] = {
                "final": bits_to_int(cur),
                "final_bits": cur,
                "traces_l": tuple(traces_l),
                "traces_r": tuple(traces_r),
            }
    return behavior, streams


def block_output(record, variant):
    if variant == "traces+final":
        return (record["traces_l"], record["traces_r"], record["final_bits"])
    if variant == "traces":
        return (record["traces_l"], record["traces_r"])
    if variant == "final":
        return record["final"]
    raise ValueError(f"unknown output variant: {variant}")


def input_aware_partition_ok(part, behavior, num_streams, variant):
    """Exact transducer quotient: output and next state depend only on P(x),u."""
    x_count = len(part)
    classes = image_size(part)
    for ui in range(num_streams):
        out_seen = [None] * classes
        next_seen = [-1] * classes
        for x in range(x_count):
            rec = behavior[(x, ui)]
            c = part[x]
            out_val = block_output(rec, variant)
            if out_seen[c] is None:
                out_seen[c] = out_val
            elif out_seen[c] != out_val:
                return False
            next_class = part[rec["final"]]
            if next_seen[c] == -1:
                next_seen[c] = next_class
            elif next_seen[c] != next_class:
                return False
    return True


def search_block_quotients(rule, w=3, h=1, variant="traces+final", partitions=None):
    behavior, streams = open_block_behavior(rule, w, h)
    x_count = 1 << w
    if partitions is None:
        partitions = all_partitions(x_count)
    good = []
    for part in partitions:
        classes = image_size(part)
        if not (2 <= classes < x_count):
            continue
        if input_aware_partition_ok(part, behavior, len(streams), variant):
            good.append(part)
    return good


def search_block_all_rules(
    rules=range(256), w=3, h=1, variants=("traces+final", "traces", "final")
):
    """Exhaustive input-aware quotient counts for every rule and output variant."""
    partitions = all_partitions(1 << w)
    out = {variant: {} for variant in variants}
    for rule in rules:
        behavior, streams = open_block_behavior(rule, w, h)
        counts = {variant: 0 for variant in variants}
        min_classes = {variant: None for variant in variants}
        for part in partitions:
            classes = image_size(part)
            if not (2 <= classes < (1 << w)):
                continue
            for variant in variants:
                if input_aware_partition_ok(part, behavior, len(streams), variant):
                    counts[variant] += 1
                    if min_classes[variant] is None or classes < min_classes[variant]:
                        min_classes[variant] = classes
        for variant in variants:
            out[variant][str(rule)] = {
                "proper_exact_count": counts[variant],
                "minimum_image_size": min_classes[variant],
            }
    return out


# --- Exact, distributional, and approximate coarse-graining ----------------

def majority_quotient_map(f_map, observable):
    """Best deterministic class-only predictor with lowest-value tie-break."""
    classes = sorted(set(observable))
    predictor = {}
    for c in classes:
        xs = [x for x, value in enumerate(observable) if value == c]
        counts = Counter(observable[f_map[x]] for x in xs)
        best = max(counts.items(), key=lambda item: (item[1], -item[0]))[0]
        predictor[c] = best
    return predictor


def approximate_observable_report(rule, observable_name="parity", max_horizon=8, n=3):
    """Pointwise and distributional error under uniform input law.

    Input law: uniform over all 2^n ring configurations. Horizon L counts
    repeated applications of the reduced map G in place of F. Error metric:
    count/fraction of states whose observable differs, and total variation
    distance between output distributions of the retained observable.
    """
    x_count = 1 << n
    obs = observable_tuple(observable_name, n)
    f_map = ring_map(rule, 1, n)
    g_map = majority_quotient_map(f_map, obs)
    classes = sorted(set(obs))
    one_step_true = [obs[f_map[x]] for x in range(x_count)]
    one_step_pred = [g_map[obs[x]] for x in range(x_count)]
    one_step_errors = sum(a != b for a, b in zip(one_step_true, one_step_pred))
    exact_relation = one_step_errors == 0
    rows = []
    for horizon in range(1, max_horizon + 1):
        true_dist = []
        for x in range(x_count):
            state = int_to_bits(x, n)
            true_dist.append(obs[bits_to_int(evolve_ring(state, rule, horizon, n))])
        pred_dist = []
        for x in range(x_count):
            value = obs[x]
            for _ in range(horizon):
                value = g_map[value]
            pred_dist.append(value)
        errors = sum(a != b for a, b in zip(true_dist, pred_dist))
        true_counts = Counter(true_dist)
        pred_counts = Counter(pred_dist)
        values = set(true_counts) | set(pred_counts)
        tv_num = sum(abs(true_counts.get(v, 0) - pred_counts.get(v, 0)) for v in values)
        rows.append(
            {
                "horizon": horizon,
                "error_count": errors,
                "error_fraction": Fraction(errors, x_count),
                "tv_distance": Fraction(tv_num, 2 * x_count),
                "true_counts": {str(v): true_counts.get(v, 0) for v in sorted(values)},
                "pred_counts": {str(v): pred_counts.get(v, 0) for v in sorted(values)},
            }
        )
    return {
        "rule": rule,
        "n": n,
        "observable": observable_name,
        "classes": classes,
        "g_map": {str(k): v for k, v in g_map.items()},
        "one_step_error_count": one_step_errors,
        "one_step_error_fraction": Fraction(one_step_errors, x_count),
        "pointwise_exact_relation": exact_relation,
        "rows": rows,
    }
