"""Independent adversarial checker for the Rules 90/102/170 calibration.

Derived directly from the conventions in context.md; this module does not import
seed.py or any other lane's code.

Conventions:
- f_r(left, center, right) = (r >> (4*left + 2*center + right)) & 1.
- Periodic ring of N cells (for three-site tests N=3; scaled tests N=3*t).
- Cell basis index is 2*x + y for the local pair (x, y), in {0,1,2,3}.
- Party cuts at scale t group t consecutive cells: A = cells [0,t),
  B = cells [t,2t), C = cells [2t,3t).  Party labels are tuples of t cell
  indices (one per residue mod t in increasing order).
- Tensors and Gram matrices are exact integers unless a protocol map explicitly
  uses Fractions.  Normalized spectra use Fractions.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import math


# ---------------------------------------------------------------------------
# Basic dynamics


def rule_bit(rule, left, center, right):
    return (rule >> (4 * left + 2 * center + right)) & 1


def evolve_periodic(bits, rule, steps):
    n = len(bits)
    state = tuple(bits)
    for _ in range(steps):
        state = tuple(
            rule_bit(rule, state[(i - 1) % n], state[i], state[(i + 1) % n])
            for i in range(n)
        )
    return state


def evolve_open(bits, rule, steps):
    """Open chain with fixed zero exterior bits."""
    n = len(bits)
    state = tuple(bits)
    for _ in range(steps):
        nxt = []
        for i in range(n):
            left = state[i - 1] if i > 0 else 0
            center = state[i]
            right = state[i + 1] if i + 1 < n else 0
            nxt.append(rule_bit(rule, left, center, right))
        state = tuple(nxt)
    return state


# ---------------------------------------------------------------------------
# Three-site graph tensors and six-leg states


def cell_index(x, y):
    return 2 * x + y


def decode_cell(index):
    return index >> 1, index & 1


def tensor3(rule):
    """Unnormalized three-site graph tensor as dict keyed by three cell indices."""
    tensor = defaultdict(int)
    for x in product((0, 1), repeat=3):
        y = evolve_periodic(x, rule, 1)
        key = tuple(cell_index(x[i], y[i]) for i in range(3))
        tensor[key] += 1
    return dict(tensor)


def six_leg_state(rule):
    """State vector on the six ungrouped legs ordered (x0,y0,x1,y1,x2,y2)."""
    state = defaultdict(int)
    for x in product((0, 1), repeat=3):
        y = evolve_periodic(x, rule, 1)
        bits = tuple(bit for i in range(3) for bit in (x[i], y[i]))
        state[bits] += 1
    return dict(state)


# ---------------------------------------------------------------------------
# Exact local linear maps and tensor transforms


def local_xor_map():
    """Old cell (x,y) -> new cell (x, y xor x)."""
    return {
        cell_index(x, y): {cell_index(x, y ^ x): 1}
        for x in (0, 1)
        for y in (0, 1)
    }


def local_hadamard_map():
    """Unnormalized integer Hadamard on the first cell register: |x,z> -> sum_b (-1)^(b x)|b,z>."""
    return {
        cell_index(x, z): {
            cell_index(b, z): (-1) ** (b * x) for b in (0, 1)
        }
        for x in (0, 1)
        for z in (0, 1)
    }


def local_sign_map():
    """Diagonal sign gate |b,z> -> (-1)^(b z) |b,z>."""
    return {
        cell_index(b, z): {cell_index(b, z): (-1) ** (b * z)}
        for b in (0, 1)
        for z in (0, 1)
    }


def compose_local_maps(first, second):
    """Return map applying `first` and then `second`."""
    out = {}
    for old, mid_dict in first.items():
        res = defaultdict(Fraction)
        for mid, c1 in mid_dict.items():
            for new, c2 in second.get(mid, {}).items():
                res[new] += Fraction(c1) * Fraction(c2)
        out[old] = {new: c for new, c in res.items() if c != 0}
    return out


def local_map_matrix(local_map):
    """4x4 matrix M with M[new][old] = coefficient."""
    matrix = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    for old, entries in local_map.items():
        for new, coeff in entries.items():
            matrix[new][old] = Fraction(coeff)
    return matrix


def invert_square_matrix(matrix):
    """Exact Gauss-Jordan inverse over Fractions."""
    n = len(matrix)
    aug = [
        [Fraction(matrix[i][j]) for j in range(n)]
        + [Fraction(1 if i == j else 0) for j in range(n)]
        for i in range(n)
    ]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if pivot is None:
            raise ValueError("singular matrix")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        aug[col] = [v / scale for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [aug[r][j] - factor * aug[col][j] for j in range(2 * n)]
    return [row[n:] for row in aug]


def invert_local_map(local_map):
    matrix = local_map_matrix(local_map)
    inv = invert_square_matrix(matrix)
    out = {}
    # inv[old_basis][new_basis]: inverse input is `new`, output is `old`.
    for new in range(4):
        out[new] = {}
        for old in range(4):
            coeff = inv[old][new]
            if coeff != 0:
                out[new][old] = coeff
    return out


def scale_local_map(local_map, factor):
    return {
        old: {new: Fraction(coeff) * Fraction(factor) for new, coeff in entries.items()}
        for old, entries in local_map.items()
    }


def apply_local_maps(tensor, maps):
    """Apply three local linear maps to a three-party tensor."""
    out = defaultdict(lambda: Fraction(0))
    for key, amplitude in tensor.items():
        a, b, c = key
        for na, ca in maps[0].get(a, {}).items():
            for nb, cb in maps[1].get(b, {}).items():
                for nc, cc in maps[2].get(c, {}).items():
                    out[(na, nb, nc)] += Fraction(amplitude) * ca * cb * cc
    return {k: v for k, v in out.items() if v != 0}


def delta_tensor(d):
    """Diagonal tensor sum_j |j,j,j> on local dimension d."""
    return {(j, j, j): Fraction(1) for j in range(d)}


def apply_local_maps_to_delta(d, maps):
    return apply_local_maps(delta_tensor(d), maps)


def rule90_forward_maps():
    xor_map = local_xor_map()
    had = local_hadamard_map()
    sign = local_sign_map()
    base = compose_local_maps(xor_map, had)
    party0 = compose_local_maps(base, sign)
    return [party0, base, base]


def expected_rule90_normal_form():
    """The exact expected array: 4 * (G tensor G) = 4 * Delta_4."""
    return {(j, j, j): 4 for j in range(4)}


def rule90_inverse_protocol_maps():
    """Local maps A,B,C such that (A x B x C) Delta_4 = T_90 exactly."""
    forward = rule90_forward_maps()
    inverses = [invert_local_map(m) for m in forward]
    # M(T90) = 4 Delta_4, so T90 = M^{-1}(4 Delta_4).
    # Applying M^{-1} to 4*Delta_4 equals applying (4*M_A^{-1}) x M_B^{-1} x M_C^{-1}
    # to Delta_4 (scalar absorbed in party A's local map).
    inverses[0] = scale_local_map(inverses[0], 4)
    return inverses


def rule102_to_rule170_forward_check():
    return apply_local_maps(tensor3(102), [local_xor_map()] * 3)


def reflected_rule102_t1_protocol_maps():
    """Local maps sending output-reflected t=1 Rule 102 to 4*Delta_4."""
    xor_map = local_xor_map()
    had = local_hadamard_map()
    map_a = compose_local_maps(xor_map, had)
    map_c = compose_local_maps(xor_map, had)
    map_b = {
        cell_index(x, y): {
            cell_index(b, x): (-1) ** (b * y) for b in (0, 1)
        }
        for x in (0, 1)
        for y in (0, 1)
    }
    return [map_a, map_b, map_c]


# ---------------------------------------------------------------------------
# Exact flattening spectra for linear-subspace states


def flattening_profile(entries, left_indices, right_indices):
    """Exact rank and normalized squared spectrum of a bipartition.

    entries: iterable of (key_tuple, amplitude).  Rows are grouped by their
    restriction to left_indices, columns by right_indices.  For the linear
    subspace states here, equal rows have identical disjoint supports, so the
    row-Gram matrix decomposes into constant blocks; we assert that structure
    and return exact Fractions.
    """
    entries = list(entries)
    total_norm2 = sum(Fraction(amplitude) ** 2 for _, amplitude in entries)
    rows = {}
    for key, amplitude in entries:
        left = tuple(key[i] for i in left_indices)
        right = tuple(key[i] for i in right_indices)
        row = rows.setdefault(left, {})
        row[right] = row.get(right, Fraction(0)) + Fraction(amplitude)

    signature_to_rows = {}
    for left, row in rows.items():
        signature = tuple(sorted(row.items()))
        signature_to_rows.setdefault(signature, []).append(left)

    signatures = list(signature_to_rows)
    # Distinct row signatures must have disjoint column supports.
    seen_columns = {}
    for sig_idx, signature in enumerate(signatures):
        for column, _ in signature:
            if column in seen_columns and seen_columns[column] != sig_idx:
                raise AssertionError("row signatures overlap: need general eigen fallback")
            seen_columns[column] = sig_idx

    spectrum = defaultdict(int)
    for signature, row_labels in signature_to_rows.items():
        row = dict(signature)
        row_norm2 = sum(coeff * coeff for coeff in row.values())
        multiplicity = len(row_labels)
        eigenvalue = Fraction(multiplicity) * row_norm2
        spectrum[eigenvalue / total_norm2] += 1

    rank = len(signatures)
    return rank, tuple(sorted(spectrum.items()))


def flat_spectrum_summary(rank, spectrum):
    """Return (is_flat, entropy_bits) for a normalized spectrum."""
    is_flat = len(spectrum) == 1 and spectrum[0][1] == rank
    if is_flat and spectrum[0][0] == Fraction(1, rank):
        entropy = math.log2(rank)
    else:
        entropy = 0.0
        for probability, multiplicity in spectrum:
            entropy -= multiplicity * float(probability) * math.log2(float(probability))
    return is_flat, entropy


def party_cut_profile(tensor, party):
    keys = (0, 1, 2)
    left = (party,)
    right = tuple(k for k in keys if k != party)
    return flattening_profile(tensor.items(), left, right)


def six_leg_cut_profiles(rule):
    """All 31 nontrivial bipartitions of the six legs (fix leg 0 in left side)."""
    state = six_leg_state(rule)
    entries = list(state.items())
    profiles = {}
    for mask in range(31):
        left = (0,) + tuple(i + 1 for i in range(5) if (mask >> i) & 1)
        right = tuple(i for i in range(6) if i not in left)
        profiles[frozenset(left)] = flattening_profile(entries, left, right)
    return profiles


LEG_NAMES = ("x0", "y0", "x1", "y1", "x2", "y2")


def single_leg_profiles(rule):
    profiles = six_leg_cut_profiles(rule)
    out = {}
    for i in range(6):
        left = frozenset({0}) if i == 0 else frozenset(set(range(6)) - {i})
        out[LEG_NAMES[i]] = profiles[left]
    return out


# ---------------------------------------------------------------------------
# Exact party Gram matrices


def party_gram_matrix(tensor, party=0):
    """Dense exact integer Gram matrix T T^dagger on the chosen party axis."""
    keys = (0, 1, 2)
    rest = tuple(k for k in keys if k != party)
    row_labels = sorted({key[party] for key in tensor})
    row_index = {label: i for i, label in enumerate(row_labels)}
    columns = defaultdict(list)
    for key, amplitude in tensor.items():
        col_label = tuple(key[k] for k in rest)
        columns[col_label].append((row_index[key[party]], amplitude))
    gram = [[0 for _ in row_labels] for _ in row_labels]
    for entries in columns.values():
        for i, vi in entries:
            for j, vj in entries:
                gram[i][j] += vi * vj
    return row_labels, gram


def party_gram_summary(tensor, party=0):
    labels, gram = party_gram_matrix(tensor, party)
    diagonal = all(
        gram[i][j] == 0 for i in range(len(labels)) for j in range(len(labels)) if i != j
    )
    norm2 = sum(v * v for v in tensor.values())
    if diagonal:
        diag = [gram[i][i] for i in range(len(labels))]
        spectrum = defaultdict(int)
        for value in diag:
            spectrum[Fraction(value, norm2)] += 1
        rank = sum(1 for value in diag if value != 0)
        return {
            "gram": gram,
            "diagonal": True,
            "rank": rank,
            "spectrum": tuple(sorted(spectrum.items())),
        }
    # Fallback not expected for the graph tensors used here.
    raise AssertionError("party Gram matrix non-diagonal in fallback-free checker")


# ---------------------------------------------------------------------------
# Scaled tensors and factorization


def scaled_tensor(rule, steps):
    """Tensor for N=3*steps, evolved `steps` steps, three blocks of `steps` cells."""
    n = 3 * steps
    tensor = defaultdict(int)
    for x in product((0, 1), repeat=n):
        y = evolve_periodic(x, rule, steps)
        party_a = tuple(cell_index(x[i], y[i]) for i in range(0, steps))
        party_b = tuple(cell_index(x[i], y[i]) for i in range(steps, 2 * steps))
        party_c = tuple(cell_index(x[i], y[i]) for i in range(2 * steps, 3 * steps))
        tensor[(party_a, party_b, party_c)] += 1
    return dict(tensor)


def tensor_for_blocks(rule, steps, blocks):
    """Tensor using an explicit partition of cells into three parties."""
    n = 3 * steps
    tensor = defaultdict(int)
    for x in product((0, 1), repeat=n):
        y = evolve_periodic(x, rule, steps)
        parties = tuple(
            tuple(cell_index(x[i], y[i]) for i in block) for block in blocks
        )
        tensor[parties] += 1
    return dict(tensor)


def expected_tensor_power(rule, copies):
    """Product over residues of `copies` three-site tensors (party labels are tuples)."""
    base = list(tensor3(rule).items())
    out = {}
    for combo in product(base, repeat=copies):
        key = (
            tuple(entry[0][0] for entry in combo),
            tuple(entry[0][1] for entry in combo),
            tuple(entry[0][2] for entry in combo),
        )
        value = 1
        for _, amplitude in combo:
            value *= amplitude
        out[key] = value
    return out


def scaled_factorizes_as_product(rule, steps):
    return scaled_tensor(rule, steps) == expected_tensor_power(rule, steps)


def apply_cell_local_maps_to_scaled(tensor, steps, maps):
    """Apply one local map to every cell of each party (tensor power over residues)."""
    out = defaultdict(lambda: Fraction(0))
    for key, amplitude in tensor.items():
        transformed_parties = []
        for party_index in range(3):
            # Expand a tuple of `steps` cell labels cellwise.
            expansions = {(): Fraction(1)}
            for cell in key[party_index]:
                nxt = defaultdict(Fraction)
                for prefix, coeff in expansions.items():
                    for new_cell, local_coeff in maps[party_index].get(cell, {}).items():
                        nxt[prefix + (new_cell,)] += coeff * Fraction(local_coeff)
                expansions = dict(nxt)
            transformed_parties.append(expansions)
        for pa, ca in transformed_parties[0].items():
            for pb, cb in transformed_parties[1].items():
                for pc, cc in transformed_parties[2].items():
                    out[(pa, pb, pc)] += Fraction(amplitude) * ca * cb * cc
    return {key: value for key, value in out.items() if value != 0}


def expected_scaled_rule90_normal_form(steps):
    """Exact expected: 4^steps * Delta_{4^steps} on party labels (cell indices per residue)."""
    scale = 4 ** steps
    out = {}
    for cells in product(range(4), repeat=steps):
        out[(cells, cells, cells)] = scale
    return out


def output_formula(bits, rule, steps):
    n = len(bits)
    if rule == 90:
        return tuple(bits[(i - steps) % n] ^ bits[(i + steps) % n] for i in range(n))
    if rule == 102:
        return tuple(bits[i] ^ bits[(i + steps) % n] for i in range(n))
    if rule == 170:
        return tuple(bits[(i + steps) % n] for i in range(n))
    raise ValueError(rule)


def scaled_output_tables(rule, steps):
    """Counts of output strings under uniform independent inputs."""
    n = 3 * steps
    counts = Counter()
    for x in product((0, 1), repeat=n):
        counts[evolve_periodic(x, rule, steps)] += 1
    return counts


def shift_output_array(bits, shift):
    n = len(bits)
    return tuple(bits[(i + shift) % n] for i in range(n))


def reflect_output_array(bits, shift):
    n = len(bits)
    return tuple(bits[(shift - i) % n] for i in range(n))


def output_shift_candidates(n, steps, open_boundary=False):
    """All cyclic output shifts s with evolve90(x) == shift_s(evolve102(x)) for all x."""
    candidates = set(range(n))
    for x in product((0, 1), repeat=n):
        if open_boundary:
            a = evolve_open(x, 90, steps)
            b = evolve_open(x, 102, steps)
        else:
            a = evolve_periodic(x, 90, steps)
            b = evolve_periodic(x, 102, steps)
        candidates = {s for s in candidates if a == shift_output_array(b, s)}
        if not candidates:
            break
    return sorted(candidates)


def relabel_output_tensor3(tensor, shift, reflect=False):
    """Relabel output coordinates of a three-site tensor: y'_i = y_(shift-i) or y_(i+shift)."""
    n = 3
    out = defaultdict(lambda: Fraction(0))
    for key, amplitude in tensor.items():
        xs = []
        ys = []
        for label in key:
            x, y = decode_cell(label)
            xs.append(x)
            ys.append(y)
        if reflect:
            new_ys = [ys[(shift - i) % n] for i in range(n)]
        else:
            new_ys = [ys[(i + shift) % n] for i in range(n)]
        new_key = tuple(cell_index(xs[i], new_ys[i]) for i in range(n))
        out[new_key] += Fraction(amplitude)
    return {key: value for key, value in out.items() if value != 0}


def relabel_output_tensor_scaled(tensor, steps, shift, reflect=False):
    """Relabel output coordinates: y'_i = y_(shift-i) if reflect else y_(i+shift)."""
    n = 3 * steps
    out = defaultdict(lambda: Fraction(0))
    for key, amplitude in tensor.items():
        # Decode all cells in coordinate order.
        xs = [0] * n
        ys = [0] * n
        for party_index in range(3):
            for r, label in enumerate(key[party_index]):
                cell = party_index * steps + r
                xs[cell], ys[cell] = decode_cell(label)
        if reflect:
            new_ys = [ys[(shift - i) % n] for i in range(n)]
        else:
            new_ys = [ys[(i + shift) % n] for i in range(n)]
        new_key = tuple(
            tuple(cell_index(xs[p * steps + r], new_ys[p * steps + r]) for r in range(steps))
            for p in range(3)
        )
        out[new_key] += Fraction(amplitude)
    return {key: value for key, value in out.items() if value != 0}


# ---------------------------------------------------------------------------
# GF(2) linear algebra and stabilizer normal-form counts (BFM formula)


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
    pivots = {}
    for row in rows:
        v = int(row)
        while v:
            p = v.bit_length() - 1
            if p in pivots:
                v ^= pivots[p]
            else:
                pivots[p] = v
                break
    return len(pivots)


def gf2_nullspace(rows, ncols):
    pivots = gf2_rref(rows)
    pivot_columns = set(pivots)
    free_columns = [c for c in range(ncols) if c not in pivot_columns]
    basis = []
    for free in free_columns:
        vector = 1 << free
        for p, row in pivots.items():
            if (row >> free) & 1:
                vector |= 1 << p
        basis.append(vector)
    return basis


def bfm_counts_from_support(support_basis, total_qubits, party_coords):
    """Tripartite pure stabilizer normal-form counts via BFM formulas.

    support_basis: basis of the X-stabilizer support subspace C in F2^total_qubits.
    Returns dict with g, s_A/s_B/s_C, e_AB, e_BC, e_CA.
    """
    m = total_qubits
    complement = gf2_nullspace(support_basis, m)
    generators = list(support_basis) + [v << m for v in complement]
    dim_l = gf2_rank(generators)
    if dim_l != m:
        raise AssertionError("stabilizer generators not independent")

    def trivial_on_party(party):
        coords = party_coords[party]
        constraint_rows = []
        for bit in coords:
            for offset in (0, m):
                row = 0
                full_bit = bit + offset
                for idx, gen in enumerate(generators):
                    if (gen >> full_bit) & 1:
                        row |= 1 << idx
                constraint_rows.append(row)
        null = gf2_nullspace(constraint_rows, len(generators))
        out = []
        for coeff in null:
            vec = 0
            for idx, gen in enumerate(generators):
                if (coeff >> idx) & 1:
                    vec ^= gen
            out.append(vec)
        return out

    spans = []
    for party in range(3):
        spans.extend(trivial_on_party(party))
    dim_sum = gf2_rank(spans)
    g = dim_l - dim_sum

    def projection_dim(coords):
        rows = []
        for vec in support_basis:
            projected = 0
            for j, q in enumerate(coords):
                if (vec >> q) & 1:
                    projected |= 1 << j
            rows.append(projected)
        return gf2_rank(rows)

    schmidt_logs = []
    k = len(support_basis)
    for party in range(3):
        ac = list(party_coords[party])
        bc = [q for q in range(m) if q not in ac]
        schmidt_logs.append(projection_dim(ac) + projection_dim(bc) - k)

    e_ab = (schmidt_logs[0] + schmidt_logs[1] - schmidt_logs[2] - g) // 2
    e_bc = (schmidt_logs[1] + schmidt_logs[2] - schmidt_logs[0] - g) // 2
    e_ca = (schmidt_logs[2] + schmidt_logs[0] - schmidt_logs[1] - g) // 2
    return {
        "g": g,
        "schmidt_logs": tuple(schmidt_logs),
        "e_AB": e_ab,
        "e_BC": e_bc,
        "e_CA": e_ca,
    }


def graph_support_from_rows(rows, n):
    """Support subspace C for the graph tensor y = G x, with rows of G as bitmasks.

    Qubit order is cell-major: x_i at 2*i, y_i at 2*i+1.
    """
    support = []
    for j in range(n):
        y = 0
        for i, row in enumerate(rows):
            if (row >> j) & 1:
                y |= 1 << i
        vec = 1 << (2 * j)
        for i in range(n):
            if (y >> i) & 1:
                vec |= 1 << (2 * i + 1)
        support.append(vec)
    return support


def bfm_counts_from_graph_rows(rows, steps):
    n = 3 * steps
    m = 2 * n
    support = graph_support_from_rows(rows, n)
    party_coords = {
        p: list(range(2 * p * steps, 2 * (p + 1) * steps)) for p in range(3)
    }
    return bfm_counts_from_support(support, m, party_coords)


def normal_form_support(g, e):
    """Explicit support subspace for G^{tensor g} tensor (triangle EPR)^{tensor e}."""
    q = g + 2 * e  # qubits per party
    m = 3 * q
    party_coords = {p: list(range(p * q, (p + 1) * q)) for p in range(3)}
    support = []
    for h in range(g):
        support.append((1 << h) | (1 << (q + h)) | (1 << (2 * q + h)))
    for r in range(e):
        a = g + 2 * r
        b = a + 1
        support.append((1 << a) | (1 << (q + a)))              # edge AB
        support.append((1 << b) | (1 << (2 * q + a)))          # edge AC
        support.append((1 << (q + b)) | (1 << (2 * q + b)))    # edge BC
    return support, m, party_coords


# ---------------------------------------------------------------------------
# Rule rows, frames, and wiring models


def rows_rule(rule, steps):
    n = 3 * steps
    rows = []
    for i in range(n):
        if rule == 90:
            a = (i - steps) % n
            b = (i + steps) % n
        elif rule == 102:
            a = i
            b = (i + steps) % n
        elif rule == 170:
            a = (i + steps) % n
            b = None
        else:
            raise ValueError(rule)
        row = 1 << a
        if b is not None and b != a:
            row ^= 1 << b
        rows.append(row)
    return rows


def rows_shifted_rule102(steps, shift):
    base = rows_rule(102, steps)
    n = len(base)
    return [base[(i + shift) % n] for i in range(n)]


def rows_reflected_rule102(steps, shift):
    base = rows_rule(102, steps)
    n = len(base)
    return [base[(shift - i) % n] for i in range(n)]


def ring_distance(a, b, n):
    d = abs(a - b) % n
    return min(d, n - d)


def translation_wire_hops(steps, shift):
    n = 3 * steps
    return sum(ring_distance(i, (i + shift) % n, n) for i in range(n))


def reflection_wire_hops(steps, shift):
    n = 3 * steps
    return sum(ring_distance(i, (shift - i) % n, n) for i in range(n))


# ---------------------------------------------------------------------------
# Exact rank certificates and protocols


def strassen_m2_decomposition():
    """Seven rank-one tensors for 2x2 matrix multiplication, basis order (i,j)."""
    u = [
        [1, 0, 0, 1],
        [0, 0, 1, 1],
        [1, 0, 0, 0],
        [0, 0, 0, 1],
        [1, 1, 0, 0],
        [-1, 0, 1, 0],
        [0, 1, 0, -1],
    ]
    v = [
        [1, 0, 0, 1],
        [1, 0, 0, 0],
        [0, 1, 0, -1],
        [-1, 0, 1, 0],
        [0, 0, 0, 1],
        [1, 1, 0, 0],
        [0, 0, 1, 1],
    ]
    w = [
        [1, 0, 0, 1],
        [0, 0, 1, -1],
        [0, 1, 0, 1],
        [1, 0, 1, 0],
        [-1, 1, 0, 0],
        [0, 0, 0, 1],
        [1, 0, 0, 0],
    ]
    return u, v, w


def tensor_from_columns(columns_a, columns_b, columns_c):
    """Sum_s u_s tensor v_s tensor w_s, where columns are lists of column vectors."""
    r = len(columns_a)
    out = defaultdict(Fraction)
    for s in range(r):
        u, v, w = columns_a[s], columns_b[s], columns_c[s]
        for a, ua in enumerate(u):
            if ua == 0:
                continue
            for b, vb in enumerate(v):
                if vb == 0:
                    continue
                for c, wc in enumerate(w):
                    if wc != 0:
                        out[(a, b, c)] += Fraction(ua) * Fraction(vb) * Fraction(wc)
    return {k: v for k, v in out.items() if v != 0}


def matrix_columns_to_vectors(matrix):
    """Matrix 4xr -> r column vectors of length 4."""
    rows = len(matrix)
    cols = len(matrix[0])
    return [[matrix[i][j] for i in range(rows)] for j in range(cols)]


def apply_local_operator_to_column(column, local_map):
    """Apply local linear map old->new dict to a column vector indexed by old basis."""
    out = defaultdict(Fraction)
    for old, coeff in enumerate(column):
        if coeff == 0:
            continue
        for new, local_coeff in local_map.get(old, {}).items():
            out[new] += Fraction(coeff) * Fraction(local_coeff)
    return [out.get(i, Fraction(0)) for i in range(4)]


def rule102_rank7_protocol():
    """Return 4x7 matrices U,V,W with sum_r U[:,r]xV[:,r]xW[:,r] = T_102."""
    u_rows, v_rows, w_rows = strassen_m2_decomposition()
    # Strassen rows are r x 4 coefficient forms; columns are transposes.
    u_cols = matrix_columns_to_vectors([[u_rows[r][i] for r in range(7)] for i in range(4)])
    v_cols = matrix_columns_to_vectors([[v_rows[r][i] for r in range(7)] for i in range(4)])
    w_cols = matrix_columns_to_vectors([[w_rows[r][i] for r in range(7)] for i in range(4)])

    swap_c = {cell_index(i, k): {cell_index(k, i): 1} for i in (0, 1) for k in (0, 1)}
    xor_map = local_xor_map()
    # M2 -> T170 via swap of C's two output bits; T170 -> T102 via local XOR inverse (= XOR).
    w170 = [apply_local_operator_to_column(col, swap_c) for col in w_cols]
    u102 = [apply_local_operator_to_column(col, xor_map) for col in u_cols]
    v102 = [apply_local_operator_to_column(col, xor_map) for col in v_cols]
    w102 = [apply_local_operator_to_column(col, xor_map) for col in w170]
    return u102, v102, w102


def rank_cost_bounds(g, e, steps):
    """Log2 diagonal-dimension cost brackets for a normal form with g GHZ and e edge pairs.

    Lower bound uses flattening rank (2*steps bits) and, by restriction to e triangle
    copies, the Alder-Strassen bound 2*4^e - 2^e (n=2^e).
    Upper bound uses rank 2^g * 7^e from explicit Strassen decompositions.
    """
    lower = 2 * steps
    if e > 0:
        alder_strassen = 2 * (4 ** e) - (2 ** e)
        lower = max(lower, math.log2(alder_strassen))
    upper = g + e * math.log2(7)
    return lower, upper


# ---------------------------------------------------------------------------
# Frame ablation


def frame_ablation_table(steps):
    """BFM counts for all output shifts and reflections of the t-step Rule 102 map."""
    shift_rows = []
    for shift in range(3 * steps):
        counts = bfm_counts_from_graph_rows(rows_shifted_rule102(steps, shift), steps)
        shift_rows.append((shift, counts))
    reflection_rows = []
    for shift in range(3 * steps):
        counts = bfm_counts_from_graph_rows(rows_reflected_rule102(steps, shift), steps)
        reflection_rows.append((shift, counts))
    return shift_rows, reflection_rows


def rule_table_for_scale(steps):
    """Summary dictionary for Rules 90/102/170 at scale t=steps."""
    results = {}
    for rule in (90, 102, 170):
        tensor = scaled_tensor(rule, steps)
        party_profiles = [party_cut_profile(tensor, p) for p in range(3)]
        rows = rows_rule(rule, steps)
        bfm = bfm_counts_from_graph_rows(rows, steps)
        results[rule] = {
            "party_profiles": party_profiles,
            "bfm": bfm,
            "factorizes": scaled_factorizes_as_product(rule, steps),
        }
    return results
