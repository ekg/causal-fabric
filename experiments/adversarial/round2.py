"""Round-2 independent adversarial verification of integrated lane witnesses.

This module is self-contained: it does not import other lanes' code or seed.py.
All ranks and tensor checks are exact over Q / GF(2) unless a log2 price is
reported explicitly.  Static tensor/rank claims are kept separate from the
explicitly modeled wiring/causal costs.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations
import math


# ---------------------------------------------------------------------------
# Exact rational and GF(2) linear algebra


def rational_rank(matrix):
    """Exact rank over Q (Fractions)."""
    if not matrix:
        return 0
    m = [[Fraction(x) for x in row] for row in matrix]
    nr = len(m)
    nc = len(m[0])
    r = 0
    for c in range(nc):
        pivot = next((i for i in range(r, nr) if m[i][c] != 0), None)
        if pivot is None:
            continue
        m[r], m[pivot] = m[pivot], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nr):
            if i != r and m[i][c] != 0:
                factor = m[i][c]
                m[i] = [m[i][j] - factor * m[r][j] for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


def gf2_rref(rows):
    pivots = {}
    for row in rows:
        v = int(row)
        for q in list(pivots):
            if (v >> q) & 1:
                v ^= pivots[q]
        if v == 0:
            continue
        p = v.bit_length() - 1
        for q in list(pivots):
            if (pivots[q] >> p) & 1:
                pivots[q] ^= v
        pivots[p] = v
    return pivots


def gf2_rank(rows):
    return len(gf2_rref(rows))


def gf2_nullspace(rows, ncols):
    pivots = gf2_rref(rows)
    pivot_cols = set(pivots)
    free_cols = [c for c in range(ncols) if c not in pivot_cols]
    basis = []
    for free in free_cols:
        vector = 1 << free
        for p, row in pivots.items():
            if (row >> free) & 1:
                vector |= 1 << p
        basis.append(vector)
    return basis


def gf2_in_span(vector, rows):
    return gf2_rank(list(rows) + [vector]) == gf2_rank(rows)


def gf2_spans_equal(rows_a, rows_b):
    return (
        all(gf2_in_span(row, rows_b) for row in rows_a)
        and all(gf2_in_span(row, rows_a) for row in rows_b)
    )


def charpoly_fraction(matrix):
    """Characteristic polynomial det(lambda I - A) via Faddeev-LeVerrier."""
    n = len(matrix)
    identity = [
        [Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)
    ]
    a_mat = [[Fraction(x) for x in row] for row in matrix]

    def matmul(x, y):
        return [
            [sum(x[i][k] * y[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)
        ]

    b_mat = identity
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        ab = matmul(a_mat, b_mat)
        trace = sum(ab[i][i] for i in range(n))
        coeff = -trace / Fraction(k)
        coeffs.append(coeff)
        b_mat = [
            [ab[i][j] + coeff * identity[i][j] for j in range(n)] for i in range(n)
        ]
    return coeffs


def charpoly_strs(matrix):
    return [str(c) for c in charpoly_fraction(matrix)]


def flattening_matrix_from_bits(entries, total_bits, left_positions):
    """Full-basis flattening matrix for bit-tuple tensor entries.

    entries: mapping from tuple of 0/1 of length total_bits to amplitude, or
    iterable of such keys (amplitude 1).  Rows use left_positions; columns the
    complement, both in increasing coordinate order.
    """
    if isinstance(entries, dict):
        items = entries.items()
    else:
        items = ((tuple(key), 1) for key in entries)
    right_positions = [q for q in range(total_bits) if q not in left_positions]
    matrix = [
        [0] * (1 << len(right_positions)) for _ in range(1 << len(left_positions))
    ]
    for key, amplitude in items:
        row = 0
        for idx, pos in enumerate(left_positions):
            if key[pos]:
                row |= 1 << idx
        col = 0
        for idx, pos in enumerate(right_positions):
            if key[pos]:
                col |= 1 << idx
        matrix[row][col] += amplitude
    return matrix


def flattening_gram_charpoly(entries, total_bits, left_positions):
    m = flattening_matrix_from_bits(entries, total_bits, left_positions)
    rank = rational_rank(m)
    gram = [
        [sum(m[i][k] * m[j][k] for k in range(len(m[0]))) for j in range(len(m))]
        for i in range(len(m))
    ]
    return {
        "rank": rank,
        "gram": gram,
        "charpoly": charpoly_strs(gram),
    }


# ---------------------------------------------------------------------------
# Elementary CA helpers


def fbit(rule, left, center, right):
    return (rule >> (4 * left + 2 * center + right)) & 1


def affine_coeffs(rule):
    """Return (is_affine, a, b, d, const) with f = a*l xor b*c xor d*h xor const."""
    const = fbit(rule, 0, 0, 0)
    a = fbit(rule, 1, 0, 0) ^ const
    b = fbit(rule, 0, 1, 0) ^ const
    d = fbit(rule, 0, 0, 1) ^ const
    is_affine = all(
        fbit(rule, l, c, h) == ((a & l) ^ (b & c) ^ (d & h) ^ const)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )
    return is_affine, a, b, d, const


def homogeneous_linear_coeffs(rule):
    """Return (a,b,d) if rule is GF(2)-linear (zero constant), else None."""
    is_affine, a, b, d, const = affine_coeffs(rule)
    if is_affine and const == 0:
        return a, b, d
    return None


# ---------------------------------------------------------------------------
# Witness 1: lane 6 rules 1 vs 50, w=2, h=1 four-party cuts


def open_rectangle_entries(rule, w=2, h=1):
    """Exact deterministic open-rectangle relation as a list of port->bit dicts."""
    entries = []
    for x0 in range(1 << w):
        for left_stream in range(1 << h):
            for right_stream in range(1 << h):
                x = x0
                lt_bits = 0
                rt_bits = 0
                for tt in range(h):
                    if (x >> 0) & 1:
                        lt_bits |= 1 << tt
                    if (x >> (w - 1)) & 1:
                        rt_bits |= 1 << tt
                    l_in = (left_stream >> tt) & 1
                    r_in = (right_stream >> tt) & 1
                    nxt = 0
                    for i in range(w):
                        l = l_in if i == 0 else ((x >> (i - 1)) & 1)
                        c = (x >> i) & 1
                        r = r_in if i == w - 1 else ((x >> (i + 1)) & 1)
                        if fbit(rule, l, c, r):
                            nxt |= 1 << i
                    x = nxt
                final = x
                vals = {}
                for i in range(w):
                    vals[("I", i)] = (x0 >> i) & 1
                    vals[("F", i)] = (final >> i) & 1
                for tt in range(h):
                    vals[("L", tt)] = (left_stream >> tt) & 1
                    vals[("R", tt)] = (right_stream >> tt) & 1
                    vals[("LT", tt)] = (lt_bits >> tt) & 1
                    vals[("RT", tt)] = (rt_bits >> tt) & 1
                entries.append(vals)
    return entries


OPEN_PARTY_PORTS = {
    "left_wall": ("L", "LT"),
    "right_wall": ("R", "RT"),
    "bottom": ("I",),
    "top": ("F",),
}
OPEN_PORT_LENGTHS = {"I": 2, "L": 1, "R": 1, "F": 2, "LT": 1, "RT": 1}


def open_ports_for_parties(parties):
    ports = []
    for party in parties:
        for group in OPEN_PARTY_PORTS[party]:
            for idx in range(OPEN_PORT_LENGTHS[group]):
                ports.append((group, idx))
    return ports


def open_flattening_matrix(entries, left_parties):
    all_parties = ("left_wall", "right_wall", "bottom", "top")
    left_ports = open_ports_for_parties([p for p in all_parties if p in left_parties])
    right_ports = open_ports_for_parties([p for p in all_parties if p not in left_parties])
    matrix = [
        [0] * (1 << len(right_ports)) for _ in range(1 << len(left_ports))
    ]

    def encode(vals, ports):
        index = 0
        for bit, port in enumerate(ports):
            if vals[port]:
                index |= 1 << bit
        return index

    for vals in entries:
        matrix[encode(vals, left_ports)][encode(vals, right_ports)] = 1
    return matrix


OPEN_CUTS = {
    "left_wall": {"left_wall"},
    "right_wall": {"right_wall"},
    "bottom": {"bottom"},
    "top": {"top"},
    "left_wall+right_wall": {"left_wall", "right_wall"},
    "time_faces_together": {"left_wall", "right_wall"},
    "left_wall+bottom": {"left_wall", "bottom"},
    "left_wall+top": {"left_wall", "top"},
}


def lane6_profile(rule):
    entries = open_rectangle_entries(rule, 2, 1)
    profile = {}
    for name, side in OPEN_CUTS.items():
        profile[name] = rational_rank(open_flattening_matrix(entries, side))
    # Output distribution (F, LT, RT) and truth-table popcount as conventional controls.
    outputs = Counter()
    for vals in entries:
        key = (vals[("F", 0)], vals[("F", 1)], vals[("LT", 0)], vals[("RT", 0)])
        outputs[key] += 1
    return {
        "ranks": profile,
        "output_image_size": len(outputs),
        "output_multiplicities": sorted(outputs.values()),
        "output_entropy_bits": -sum(
            v / len(entries) * math.log2(v / len(entries)) for v in outputs.values()
        ),
        "truth_table_popcount": sum(
            fbit(rule, l, c, h)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        ),
        "unique_seven_cut_rank_multiset": sorted(
            profile[key] for key in (
                "left_wall", "right_wall", "bottom", "top",
                "left_wall+right_wall", "left_wall+bottom", "left_wall+top",
            )
        ),
    }


# ---------------------------------------------------------------------------
# Witness 2: lane 7 Rule 15 vs Rule 30 passive sensors; dim-6 greedy witness


def apply_rule_ring(rule, n, x):
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if fbit(rule, left, center, right):
            out |= 1 << i
    return out


def sensor_projection(x, mask, n):
    out = 0
    pos = 0
    for i in range(n):
        if (mask >> i) & 1:
            if (x >> i) & 1:
                out |= 1 << pos
            pos += 1
    return out


def passive_trace(rule, n, horizon, mask, x0):
    x = x0
    trace = []
    for tt in range(horizon + 1):
        trace.append(sensor_projection(x, mask, n))
        if tt < horizon:
            x = apply_rule_ring(rule, n, x)
    return tuple(trace)


def passive_sensor_search(rule, n=3, horizon=2):
    evals = {}
    for mask in range(1 << n):
        classes = defaultdict(list)
        for x in range(1 << n):
            classes[passive_trace(rule, n, horizon, mask, x)].append(x)
        evals[mask] = {
            "num_classes": len(classes),
            "class_sizes": sorted(len(v) for v in classes.values()),
        }
    min_cost = None
    optimal = []
    for cost in range(n + 1):
        ok = [
            mask
            for mask in range(1 << n)
            if mask.bit_count() == cost and evals[mask]["num_classes"] == (1 << n)
        ]
        if ok:
            min_cost = cost
            optimal = ok
            break
    full_mask = (1 << n) - 1
    full_classes = defaultdict(list)
    for x in range(1 << n):
        full_classes[passive_trace(rule, n, horizon, full_mask, x)].append(x)
    full_entropy = math.log2(1 << n) - sum(
        len(v) * math.log2(len(v)) for v in full_classes.values()
    ) / (1 << n)
    return {
        "exact_min_sensors": min_cost,
        "optimal_sensor_masks": optimal,
        "full_sensor_entropy_bits": full_entropy,
        "mask_classes": {m: evals[m]["num_classes"] for m in range(1 << n)},
    }


def individual_observation_min(rule, n=3, horizon=2):
    """Brute force minimum number of single cell-time bits separating all states."""
    trajectories = []
    for x in range(1 << n):
        traj = []
        cur = x
        for _ in range(horizon + 1):
            traj.append(cur)
            cur = apply_rule_ring(rule, n, cur)
        trajectories.append(traj)
    points = [(tt, cell) for tt in range(horizon + 1) for cell in range(n)]
    for k in range(1, len(points) + 1):
        for subset in __import__("itertools").combinations(range(len(points)), k):
            sigs = set()
            for traj in trajectories:
                sigs.add(
                    tuple(
                        (traj[points[i][0]] >> points[i][1]) & 1 for i in subset
                    )
                )
            if len(sigs) == (1 << n):
                return k, [points[i] for i in subset]
    return None, None


def nonlinear_graph_entries(rule, n=3):
    """Six-bit graph support tuples ordered (x0,y0,x1,y1,x2,y2), amplitude 1."""
    entries = {}
    for x in range(1 << n):
        y = apply_rule_ring(rule, n, x)
        bits = tuple(bit for i in range(n) for bit in ((x >> i) & 1, (y >> i) & 1))
        entries[bits] = 1
    return entries


def nonlinear_party_cut_profiles(rule, n=3):
    entries = nonlinear_graph_entries(rule, n)
    norm2 = sum(v * v for v in entries.values())
    profiles = []
    for party in range(n):
        left_positions = [2 * party, 2 * party + 1]
        m = flattening_matrix_from_bits(entries, 2 * n, left_positions)
        gram = [
            [sum(m[i][k] * m[j][k] for k in range(len(m[0]))) for j in range(len(m))]
            for i in range(len(m))
        ]
        rank = rational_rank(m)
        trace = sum(gram[i][i] for i in range(len(gram)))
        gram2 = [
            [sum(gram[i][k] * gram[k][j] for k in range(len(gram))) for j in range(len(gram))]
            for i in range(len(gram))
        ]
        c = Fraction(trace, rank) if rank else Fraction(0)
        flat = all(
            gram2[i][j] == c * gram[i][j]
            for i in range(len(gram))
            for j in range(len(gram))
        )
        profiles.append(
            {
                "rank": rank,
                "log2_rank": math.log2(rank),
                "flat": flat,
                "normalized_squared_value": Fraction(c, norm2) if flat else None,
                "multiplicity": rank,
            }
        )
    return profiles


def support_is_affine(entries, nbits):
    """Check whether the support set of entries is an affine subspace of GF(2)^nbits."""
    keys = set(entries)
    if not keys:
        return False
    base = next(iter(keys))

    def to_int(bits):
        v = 0
        for i, b in enumerate(bits):
            if b:
                v |= 1 << i
        return v

    diffs = {to_int(k) ^ to_int(base) for k in keys}
    if len(diffs) != len(keys):
        return False
    for a in diffs:
        for b in diffs:
            if (a ^ b) not in diffs:
                return False
    return True


def rule15_stabilizer_profile():
    """g/e/s for the affine Rule 15 graph state, using its homogeneous linear part."""
    _, a, b, d, _ = affine_coeffs(15)
    rows = []
    for i in range(3):
        row = 0
        if a:
            row ^= 1 << ((i - 1) % 3)
        if b:
            row ^= 1 << i
        if d:
            row ^= 1 << ((i + 1) % 3)
        rows.append(row)
    return stabilizer_profile_graph(rows, 1)


# Linear observability helpers for the dim-6 witness


def xor_selected(rows, mask):
    out = 0
    m = int(mask)
    while m:
        lsb = m & -m
        idx = lsb.bit_length() - 1
        m ^= lsb
        out ^= rows[idx]
    return out


def row_orbit(c, a_rows, horizon):
    out = []
    cur = int(c)
    for _ in range(horizon + 1):
        out.append(cur)
        cur = xor_selected(a_rows, cur)
    return out


def greedy_grouped_cover(traces, n, tie_break="smallest"):
    chosen = []
    current = []
    while gf2_rank(current) < n:
        best_idx = None
        best_rank = -1
        for idx, trace in enumerate(traces):
            if idx in chosen:
                continue
            r = gf2_rank(current + trace)
            if r > best_rank:
                best_rank = r
                best_idx = idx
        chosen.append(best_idx)
        current += traces[best_idx]
    return chosen


def dim6_greedy_witness_check():
    a_rows = [3, 2, 1, 16, 24, 8]
    c_rows = [9, 4, 32]
    horizon = 3
    traces = [row_orbit(c, a_rows, horizon) for c in c_rows]
    dims = [gf2_rank(t) for t in traces]
    expected_rows = [
        [1, 2, 8, 16],   # span(e0,e1,e3,e4)
        [1, 2, 4],       # span(e0,e1,e2)
        [8, 16, 32],     # span(e3,e4,e5)
    ]
    span_ok = [
        gf2_spans_equal(traces[i], expected_rows[i]) for i in range(3)
    ]
    all_subsets = {}
    exact_cost = None
    exact_optima = []
    for mask in range(1, 1 << 3):
        rows = [r for i in range(3) if (mask >> i) & 1 for r in traces[i]]
        r = gf2_rank(rows)
        all_subsets[mask] = r
        if r == 6:
            c = mask.bit_count()
            if exact_cost is None or c < exact_cost:
                exact_cost = c
                exact_optima = [mask]
            elif c == exact_cost:
                exact_optima.append(mask)
    greedy = greedy_grouped_cover(traces, 6)
    strict = (
        dims[0] > max(dims[1], dims[2])
        and gf2_rank(traces[0] + traces[1]) == 5
        and gf2_rank(traces[0] + traces[2]) == 5
    )
    all_rows = [row for trace in traces for row in trace]
    rank_all_rows = gf2_rank(all_rows)
    # Minimum individual observations = rank of all individual rows (each costs 1).
    individual_min = rank_all_rows
    return {
        "a_rows": a_rows,
        "c_rows": c_rows,
        "horizon": horizon,
        "traces": traces,
        "trace_dims": dims,
        "trace_spans_match_expected": span_ok,
        "subset_ranks": all_subsets,
        "exact_grouped_cost": exact_cost,
        "exact_optimal_subsets": [
            [i for i in range(3) if (m >> i) & 1] for m in exact_optima
        ],
        "greedy_chosen": greedy,
        "greedy_cost": len(greedy),
        "strict_first_pick_margin": strict,
        "observability_rank": rank_all_rows,
        "individual_observation_min": individual_min,
    }


# ---------------------------------------------------------------------------
# Witness 3: lane 8 T1/T2 gluing witness and parity neighbor cuts


def tensor_from_amps3(amplitudes):
    """Dict keyed by 3 bits (a,b,c), index 4*a+2*b+c, for nonzero amplitudes."""
    out = {}
    for idx, amp in enumerate(amplitudes):
        if amp != 0:
            out[((idx >> 2) & 1, (idx >> 1) & 1, idx & 1)] = amp
    return out


def party_summary3(tensor):
    rows = []
    for party in range(3):
        m = flattening_matrix_from_bits(tensor, 3, [party])
        gram = [
            [sum(m[i][k] * m[j][k] for k in range(len(m[0]))) for j in range(len(m))]
            for i in range(len(m))
        ]
        rows.append(
            {
                "rank": rational_rank(m),
                "norm2": sum(v * v for v in tensor.values()),
                "gram": gram,
                "charpoly": charpoly_strs(gram),
            }
        )
    return rows


def tangle_raw(amplitudes):
    a000, a001, a010, a011, a100, a101, a110, a111 = amplitudes
    d1 = (
        a000**2 * a111**2
        + a001**2 * a110**2
        + a010**2 * a101**2
        + a100**2 * a011**2
    )
    d2 = (
        a000 * a001 * a110 * a111
        + a000 * a010 * a101 * a111
        + a000 * a100 * a011 * a111
        + a001 * a010 * a101 * a110
        + a001 * a100 * a011 * a110
        + a010 * a100 * a011 * a101
    )
    d3 = a000 * a011 * a101 * a110 + a001 * a010 * a100 * a111
    return 4 * abs(d1 - 2 * d2 + 4 * d3)


def tangle_normalized(amplitudes):
    norm2 = sum(a * a for a in amplitudes)
    if norm2 == 0:
        return Fraction(0)
    return Fraction(tangle_raw(amplitudes), norm2 * norm2)


def neighbor_parity3():
    return {
        (c, d, e): 1
        for c in (0, 1)
        for d in (0, 1)
        for e in (0, 1)
        if c == (d ^ e)
    }


def neighbor_copy3():
    return {
        (c, d, e): 1
        for c in (0, 1)
        for d in (0, 1)
        for e in (0, 1)
        if e == c
    }


def glue_three_with_neighbor(tensor, neighbor):
    out = defaultdict(int)
    for (a, b, c), amp in tensor.items():
        for (c2, d, e), namp in neighbor.items():
            if c == c2:
                out[(a, b, d, e)] += amp * namp
    return {k: v for k, v in out.items() if v != 0}


LANE8_CUTS = (
    ("A", [0]),
    ("B", [1]),
    ("D", [2]),
    ("E", [3]),
    ("AB", [0, 1]),
    ("AD", [0, 2]),
    ("AE", [0, 3]),
)


def lane8_gluing_table(amplitudes, neighbor_kind="parity"):
    tensor = tensor_from_amps3(amplitudes)
    neighbor = neighbor_parity3() if neighbor_kind == "parity" else neighbor_copy3()
    composite = glue_three_with_neighbor(tensor, neighbor)
    rows = {}
    for label, left_parties in LANE8_CUTS:
        sig = flattening_gram_charpoly(composite, 4, left_parties)
        rows[label] = {
            "rank": sig["rank"],
            "charpoly": sig["charpoly"],
            "gram": sig["gram"],
        }
    return rows


def lane8_gluing_comparison(neighbor_kind="parity"):
    t1 = lane8_gluing_table((0, 0, 1, 1, 1, 1, 0, 2), neighbor_kind)
    t2 = lane8_gluing_table((0, 1, 1, 0, 1, 0, 2, 1), neighbor_kind)
    return {
        label: {
            "T1": {k: v for k, v in t1[label].items() if k != "gram"},
            "T2": {k: v for k, v in t2[label].items() if k != "gram"},
            "same": (
                t1[label]["rank"] == t2[label]["rank"]
                and t1[label]["charpoly"] == t2[label]["charpoly"]
            ),
        }
        for label, _ in LANE8_CUTS
    }


def local_map_tensor3(tensor, matrices):
    n_parties = len(next(iter(tensor)))
    out = defaultdict(Fraction)
    for bits, amp in tensor.items():
        for new_bits in product((0, 1), repeat=n_parties):
            value = Fraction(amp)
            for p in range(n_parties):
                value *= Fraction(matrices[p][new_bits[p]][bits[p]])
            if value != 0:
                out[new_bits] += value
    return {k: v for k, v in out.items() if v != 0}


def apply_matrix_on_neighbor_port(neighbor, port_index, matrix):
    out = defaultdict(Fraction)
    for bits, amp in neighbor.items():
        for new_bit in (0, 1):
            value = Fraction(amp) * Fraction(matrix[new_bit][bits[port_index]])
            if value == 0:
                continue
            new_bits = list(bits)
            new_bits[port_index] = new_bit
            out[tuple(new_bits)] += value
    return {k: v for k, v in out.items() if v != 0}


def inverse_2x2(matrix):
    a, b = matrix[0]
    c, d = matrix[1]
    det = a * d - b * c
    return [
        [Fraction(d, det), Fraction(-b, det)],
        [Fraction(-c, det), Fraction(a, det)],
    ]


def lane8_small_frame_witness_check():
    f1_amps = (0, 1, 1, 1, 1, 0, 0, 0)
    f2_amps = (0, 1, 1, 0, 1, 0, 1, 0)
    a0 = [[1, -1], [1, 1]]
    identity = [[1, 0], [0, 1]]
    a2 = [[1, 1], [-1, 1]]
    mapped = local_map_tensor3(tensor_from_amps3(f1_amps), [a0, identity, a2])
    scaled_f2 = {k: Fraction(2 * v) for k, v in tensor_from_amps3(f2_amps).items()}
    local_map_exact = mapped == scaled_f2
    # Interface correction check for the parity neighbor.
    a2_inv = inverse_2x2(a2)
    a2_inv_t = [[a2_inv[j][i] for j in range(2)] for i in range(2)]
    neighbor = neighbor_parity3()
    corrected_neighbor = apply_matrix_on_neighbor_port(neighbor, 0, a2_inv_t)
    composite_mapped = glue_three_with_neighbor(mapped, corrected_neighbor)
    composite_f1 = glue_three_with_neighbor(tensor_from_amps3(f1_amps), neighbor)
    composite_f1_a0 = local_map_tensor3(
        {k: Fraction(v) for k, v in composite_f1.items()},
        [a0, identity, identity, identity],
    )
    corrected_exact = composite_mapped == composite_f1_a0
    return {
        "F1_amps": f1_amps,
        "F2_amps": f2_amps,
        "local_map_A0": a0,
        "local_map_A2": a2,
        "local_map_sends_F1_to_2F2": local_map_exact,
        "interface_corrected_composite_matches_external_A0": corrected_exact,
    }


# ---------------------------------------------------------------------------
# Witness 4: lane 10 N=9, t=3 Rules 90 vs 102 frame-optimized gap


def row_matrix_mul(a_rows, b_rows):
    out = []
    for row in a_rows:
        out.append(xor_selected(b_rows, row))
    return out


def row_matrix_pow(matrix, exponent):
    n = len(matrix)
    result = [1 << i for i in range(n)]
    base = list(matrix)
    k = exponent
    while k:
        if k & 1:
            result = row_matrix_mul(result, base)
        base = row_matrix_mul(base, base)
        k >>= 1
    return result


def ring_matrix(rule, n, steps):
    coeffs = homogeneous_linear_coeffs(rule)
    if coeffs is None:
        raise ValueError(f"rule {rule} is not GF(2)-linear")
    a, b, d = coeffs
    one_step = []
    for i in range(n):
        row = 0
        if a:
            row ^= 1 << ((i - 1) % n)
        if b:
            row ^= 1 << i
        if d:
            row ^= 1 << ((i + 1) % n)
        one_step.append(row)
    return row_matrix_pow(one_step, steps)


def dependency_components(matrix):
    n = len(matrix)
    parent = list(range(2 * n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    for i, row in enumerate(matrix):
        r = int(row)
        while r:
            lsb = r & -r
            j = lsb.bit_length() - 1
            r ^= lsb
            union(j, n + i)
    sizes = Counter()
    for x in range(2 * n):
        sizes[find(x)] += 1
    counts = Counter(sizes.values())
    return tuple(sorted(counts.items()))


def frame_rows(matrix, r, s):
    """F_{r,s} = S^s R^r F with (S u)_i=u_{i+1}, (R u)_i=u_{-i}."""
    n = len(matrix)
    if r == 0:
        return [matrix[(i + s) % n] for i in range(n)]
    return [matrix[(-(i + s)) % n] for i in range(n)]


def graph_support_code(matrix):
    n = len(matrix)
    total = 2 * n
    support = []
    for j in range(n):
        y = 0
        for i in range(n):
            if (matrix[i] >> j) & 1:
                y |= 1 << i
        support.append((1 << j) | (y << n))
    return support, total


def stabilizer_profile_graph(matrix, t, party_cells=None):
    """BFM g/e/s counts for the graph tensor with three party cell blocks."""
    n = len(matrix)
    total = 2 * n
    if party_cells is None:
        party_cells = [[p * t + r for r in range(t)] for p in range(3)]
    support, total = graph_support_code(matrix)
    complement = gf2_nullspace(support, total)
    generators = list(support) + [v << total for v in complement]
    if gf2_rank(generators) != total:
        raise AssertionError("stabilizer generators not independent")

    party_coords = []
    for cells in party_cells:
        coords = set()
        for cell in cells:
            coords.add(cell)
            coords.add(n + cell)
        party_coords.append(coords)

    def trivial_on(coords):
        positions = []
        for q in sorted(coords):
            positions.append(q)
            positions.append(total + q)
        rows = []
        for bit in positions:
            row = 0
            for idx, gen in enumerate(generators):
                if (gen >> bit) & 1:
                    row |= 1 << idx
            rows.append(row)
        coeffs = gf2_nullspace(rows, len(generators))
        out = []
        for coeff in coeffs:
            v = 0
            for idx, gen in enumerate(generators):
                if (coeff >> idx) & 1:
                    v ^= gen
            out.append(v)
        return out

    trivial = [trivial_on(party_coords[p]) for p in range(3)]
    dim_sum = gf2_rank(trivial[0] + trivial[1] + trivial[2])
    g = len(generators) - dim_sum

    def projection_dim(coords):
        rows = []
        for v in support:
            w = 0
            for k, q in enumerate(sorted(coords)):
                if (v >> q) & 1:
                    w |= 1 << k
            rows.append(w)
        return gf2_rank(rows)

    all_coords = set(range(total))
    svec = tuple(
        projection_dim(party_coords[p])
        + projection_dim(all_coords - party_coords[p])
        - n
        for p in range(3)
    )
    e_ab = (svec[0] + svec[1] - svec[2] - g) // 2
    e_bc = (svec[1] + svec[2] - svec[0] - g) // 2
    e_ca = (svec[0] + svec[2] - svec[1] - g) // 2
    return {
        "g": g,
        "e": (e_ab, e_bc, e_ca),
        "s": svec,
    }


def price_bounds(g, e, svec):
    lower = float(max(svec))
    k = min(e)
    upper = float(g + sum(e) - 3 * k + k * math.log2(7.0))
    return lower, upper


def frame_costs(r, s, n=9, t=3):
    sigma = [((j if r == 0 else -j) - s) % n for j in range(n)]

    def cyc_dist(a, b):
        d = (a - b) % n
        return min(d, n - d)

    dists = [cyc_dist(j, sigma[j]) for j in range(n)]
    c_swap = None
    if r == 0:
        d = min(s % n, n - (s % n))
        c_swap = d * (n - d)
    return {
        "C_hop": sum(dists),
        "C_cut": sum(1 for j in range(n) if j // t != sigma[j] // t),
        "D_lb": max(dists) if dists else 0,
        "C_swap": c_swap,
        "sigma": sigma,
    }


def lane10_frame_table(rule, t=3, party_cells=None):
    n = 3 * t
    matrix = ring_matrix(rule, n, t)
    rows = []
    for r in (0, 1):
        for s in range(n):
            framed = frame_rows(matrix, r, s)
            profile = stabilizer_profile_graph(framed, t, party_cells=party_cells)
            lower, upper = price_bounds(profile["g"], profile["e"], profile["s"])
            costs = frame_costs(r, s, n, t)
            rows.append(
                {
                    "r": r,
                    "s": s,
                    "g": profile["g"],
                    "e": profile["e"],
                    "s_vec": profile["s"],
                    "L": lower,
                    "U": upper,
                    "C_hop": costs["C_hop"],
                    "C_cut": costs["C_cut"],
                    "D_lb": costs["D_lb"],
                    "C_swap": costs["C_swap"],
                }
            )
    return rows


def min_price_summary(rows):
    min_l = min(row["L"] for row in rows)
    min_u = min(row["U"] for row in rows)
    return {
        "min_L": min_l,
        "min_U": min_u,
        "min_L_frames": [
            {"r": row["r"], "s": row["s"], "g": row["g"], "e": row["e"], "s_vec": row["s_vec"], "U": row["U"]}
            for row in rows
            if abs(row["L"] - min_l) <= 1e-12
        ],
        "min_U_frames": [
            {"r": row["r"], "s": row["s"], "g": row["g"], "e": row["e"], "s_vec": row["s_vec"], "L": row["L"]}
            for row in rows
            if abs(row["U"] - min_u) <= 1e-12
        ],
    }


def graph_cut_entropy(matrix, left_coords):
    support, total = graph_support_code(matrix)
    right_coords = [q for q in range(total) if q not in left_coords]

    def proj_dim(coords):
        rows = []
        for v in support:
            w = 0
            for k, q in enumerate(sorted(coords)):
                if (v >> q) & 1:
                    w |= 1 << k
            rows.append(w)
        return gf2_rank(rows)

    return proj_dim(left_coords) + proj_dim(right_coords) - len(support)


def lane10_six_register_profile(matrix):
    """Separate x/y block registers A_in,y_A,B_in,y_B,C_in,y_C (3 cells per block)."""
    n = len(matrix)
    blocks = [
        set(range(0, 3)),
        set(range(n, n + 3)),
        set(range(3, 6)),
        set(range(n + 3, n + 6)),
        set(range(6, 9)),
        set(range(n + 6, n + 9)),
    ]
    profiles = {}
    for mask in range(31):
        left = (0,) + tuple(i + 1 for i in range(5) if (mask >> i) & 1)
        coords = set()
        for p in left:
            coords.update(blocks[p])
        profiles[frozenset(left)] = graph_cut_entropy(matrix, coords)
    return profiles


def lane10_port_rebundling_scan():
    groupings = {
        "contiguous_offset0": [[0, 1, 2], [3, 4, 5], [6, 7, 8]],
        "contiguous_offset1": [[1, 2, 3], [4, 5, 6], [7, 8, 0]],
        "contiguous_offset2": [[2, 3, 4], [5, 6, 7], [8, 0, 1]],
        "residue_orbits": [[0, 3, 6], [1, 4, 7], [2, 5, 8]],
        "nonaligned_partition": [[0, 4, 8], [1, 5, 6], [2, 3, 7]],
    }
    out = {}
    for name, cells in groupings.items():
        out[name] = {}
        for rule in (90, 102):
            rows = lane10_frame_table(rule, t=3, party_cells=cells)
            out[name][str(rule)] = min_price_summary(rows)
    return out


def conventional_lane10_invariants():
    out = {}
    for rule in (90, 102):
        matrix = ring_matrix(rule, 9, 3)
        support, total = graph_support_code(matrix)
        profiles = lane10_six_register_profile(matrix)
        out[str(rule)] = {
            "rank_F": gf2_rank(matrix),
            "output_image_size": 1 << gf2_rank(matrix),
            "output_entropy_bits": math.log2(1 << gf2_rank(matrix)),
            "row_weights": sorted(set(row.bit_count() for row in matrix)),
            "total_edges": sum(row.bit_count() for row in matrix),
            "kernel_basis": gf2_nullspace(matrix, 9),
            "kernel_dim": 9 - gf2_rank(matrix),
            "components": dependency_components(matrix),
            "six_register_entropy_multiset": sorted(Counter(profiles.values()).items()),
            "six_register_single_entropies": {
                i: profiles[frozenset({i}) if i == 0 else frozenset(set(range(6)) - {i})]
                for i in range(6)
            },
            "six_register_profile": profiles,
        }
    # Check register permutations mapping Rule 90 profile to Rule 102 profile.
    p90 = out["90"]["six_register_profile"]
    p102 = out["102"]["six_register_profile"]
    mapping_perms = []
    for perm in permutations(range(6)):
        renamed = {
            frozenset(perm[i] for i in U): value for U, value in p90.items()
        }
        if renamed == p102:
            mapping_perms.append(perm)
    for rule in (90, 102):
        out[str(rule)].pop("six_register_profile")
    return {"rules": out, "six_register_profile_differences": sum(1 for U in p90 if p90[U] != p102[U]),
            "permutations_mapping_90_to_102": mapping_perms}
