"""Pure tripartite stabilizer normal-form counts and local Clifford actions.

Pauli conventions
-----------------
A state on ``n`` qubits has Pauli vectors in ``GF(2)^{2n}``.  For qubit
``q`` the X-component is bit ``q`` and the Z-component is bit ``n + q``.
Phases are ignored throughout.  A pure stabilizer state has a Lagrangian
stabilizer space ``L`` of dimension ``n`` (self-dual under the symplectic
form ``omega((x,z),(x',z')) = x.z' + z.x'``).

For a party ``P``:
* ``L_hatP`` = elements of ``L`` acting trivially on ``P`` (supported on the
  other parties); this is the subspace used in the ``g`` formula.
* ``L_P`` = elements of ``L`` supported only on ``P``; ``s_P`` (log2 Schmidt
  rank) equals ``n_P - dim L_P``.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from functools import lru_cache
import random

from experiments.matroids import gf2
from experiments.matroids.linear_codes import rational_rank_int_rows


@dataclass(frozen=True)
class TripartiteCounts:
    dim_L: int
    g: int
    e_AB: int
    e_AC: int
    e_BC: int
    s_A: int
    s_B: int
    s_C: int
    l_A: int
    l_B: int
    l_C: int
    dim_Lhat_A: int
    dim_Lhat_B: int
    dim_Lhat_C: int
    dim_Lhat_sum: int
    pair_intersection_AB: int | None = None

    @property
    def e_tuple(self):
        return (self.e_AB, self.e_AC, self.e_BC)

    @property
    def s_tuple(self):
        return (self.s_A, self.s_B, self.s_C)

    @property
    def l_tuple(self):
        return (self.l_A, self.l_B, self.l_C)


def symplectic_inner(v, w, n_qubits):
    """Symplectic inner product mod 2 for packed Pauli vectors."""
    x_mask = (1 << n_qubits) - 1
    xv = v & x_mask
    zv = v >> n_qubits
    xw = w & x_mask
    zw = w >> n_qubits
    return ((xv & zw).bit_count() + (zv & xw).bit_count()) & 1


def is_isotropic(basis, n_qubits):
    basis = tuple(basis)
    for i in range(len(basis)):
        for j in range(i + 1, len(basis)):
            if symplectic_inner(basis[i], basis[j], n_qubits):
                return False
    return True


def is_lagrangian(basis, n_qubits):
    basis = tuple(basis)
    return (
        len(gf2.echelon_basis(basis)) == n_qubits
        and is_isotropic(basis, n_qubits)
    )


def pauli_coord_mask(qubit_indices, n_qubits):
    """Mask of the X and Z Pauli coordinates belonging to ``qubit_indices``."""
    mask = 0
    for q in qubit_indices:
        mask |= 1 << q
        mask |= 1 << (n_qubits + q)
    return mask


def local_subgroup_basis(L_basis, qubit_indices, n_qubits):
    """Basis of ``L_P``: stabilizer elements supported only on ``qubit_indices``."""
    party_mask = pauli_coord_mask(qubit_indices, n_qubits)
    full = (1 << (2 * n_qubits)) - 1
    return gf2.kernel_on_coords(L_basis, full ^ party_mask)


def trivial_on_party_basis(L_basis, qubit_indices, n_qubits):
    """Basis of ``L_hatP``: stabilizer elements acting trivially on the party."""
    party_mask = pauli_coord_mask(qubit_indices, n_qubits)
    return gf2.kernel_on_coords(L_basis, party_mask)


def tripartite_counts(L_basis, parties, n_qubits):
    """Compute normal-form counts from a pure tripartite stabilizer space.

    ``parties`` is a triple of qubit-index sequences partitioning
    ``0..n_qubits-1``.  The stabilizer space must be Lagrangian (dimension
    ``n_qubits`` and isotropic); otherwise the pure-state formula does not
    apply and ``ValueError`` is raised.
    """
    L_basis = tuple(L_basis)
    if len(parties) != 3:
        raise ValueError("tripartite_counts requires exactly three parties")
    all_qubits = sorted(q for p in parties for q in p)
    if all_qubits != list(range(n_qubits)):
        raise ValueError("parties must partition all qubits")
    dim_L = len(gf2.echelon_basis(L_basis))
    if dim_L != n_qubits or not is_lagrangian(L_basis, n_qubits):
        raise ValueError("L_basis must be a Lagrangian stabilizer space")

    s = []
    l_counts = []
    for party in parties:
        n_p = len(party)
        local_basis = local_subgroup_basis(L_basis, party, n_qubits)
        s_p = n_p - len(local_basis)
        l_p = n_p - s_p
        if l_p < 0:
            raise ValueError("negative local factor count")
        s.append(s_p)
        l_counts.append(l_p)

    Lhat_bases = [trivial_on_party_basis(L_basis, p, n_qubits) for p in parties]
    dims_Lhat = [len(b) for b in Lhat_bases]
    sum_basis = gf2.subspace_sum_basis(*Lhat_bases)
    dim_sum = len(sum_basis)
    g = dim_L - dim_sum
    if g < 0:
        raise ValueError("negative g")

    e_numerators = [
        s[0] + s[1] - s[2] - g,
        s[0] + s[2] - s[1] - g,
        s[1] + s[2] - s[0] - g,
    ]
    if any(num % 2 for num in e_numerators):
        raise ValueError("non-integral pair counts")
    e = [num // 2 for num in e_numerators]
    if any(x < 0 for x in e):
        raise ValueError("negative pair count")

    # Internal consistency checks for a pure tripartite stabilizer state.
    if (s[0] != g + e[0] + e[1] or
            s[1] != g + e[0] + e[2] or
            s[2] != g + e[1] + e[2]):
        raise ValueError("s/g/e consistency failure")
    expected_dim = 3 * g + 2 * sum(e) + sum(l_counts)
    if expected_dim != dim_L:
        raise ValueError("dimension decomposition failure")

    # Optional pairwise intersection of L_hatA and L_hatB (supported on C).
    inter_AB = gf2.subspace_intersection_basis(Lhat_bases[0], Lhat_bases[1])
    dim_inter_AB = len(inter_AB)

    return TripartiteCounts(
        dim_L=dim_L,
        g=g,
        e_AB=e[0],
        e_AC=e[1],
        e_BC=e[2],
        s_A=s[0],
        s_B=s[1],
        s_C=s[2],
        l_A=l_counts[0],
        l_B=l_counts[1],
        l_C=l_counts[2],
        dim_Lhat_A=dims_Lhat[0],
        dim_Lhat_B=dims_Lhat[1],
        dim_Lhat_C=dims_Lhat[2],
        dim_Lhat_sum=dim_sum,
        pair_intersection_AB=dim_inter_AB,
    )


def reconstruct_normal_form(n_A, n_B, n_C, g, e_AB, e_AC, e_BC):
    """Construct a canonical normal-form stabilizer space and computational support.

    Returns a dict with ``basis`` (stabilizer space), ``party_qubits``,
    ``support`` (packed computational basis support vectors all with amplitude
    +1), and the ``counts`` expected for this normal form.
    """
    s_A = g + e_AB + e_AC
    s_B = g + e_AB + e_BC
    s_C = g + e_AC + e_BC
    l_A, l_B, l_C = n_A - s_A, n_B - s_B, n_C - s_C
    if min(g, e_AB, e_AC, e_BC, l_A, l_B, l_C) < 0:
        raise ValueError("invalid normal-form counts for the given party sizes")
    # Allocate party-contiguous qubit blocks so party_qubits matches the
    # order (A, B, C) used by local Clifford actions and tests.
    sizes = (n_A, n_B, n_C)
    party_qubits = [[], [], []]
    base = 0
    for party, size in enumerate(sizes):
        party_qubits[party] = list(range(base, base + size))
        base += size
    n_total = base
    cursor = [0, 0, 0]

    def take(party):
        q = party_qubits[party][cursor[party]]
        cursor[party] += 1
        return q

    triple_qubits = []
    for _ in range(g):
        triple_qubits.append((take(0), take(1), take(2)))
    ab_pairs, ac_pairs, bc_pairs = [], [], []
    for _ in range(e_AB):
        ab_pairs.append((take(0), take(1)))
    for _ in range(e_AC):
        ac_pairs.append((take(0), take(2)))
    for _ in range(e_BC):
        bc_pairs.append((take(1), take(2)))
    local_qubits = [[], [], []]
    for party, count in enumerate((l_A, l_B, l_C)):
        for _ in range(count):
            local_qubits[party].append(take(party))
    if tuple(len(p) for p in party_qubits) != sizes or tuple(cursor) != sizes:
        raise ValueError("allocation does not match party sizes")

    n = n_total
    basis = []
    for a, b, c in triple_qubits:
        basis.append((1 << a) | (1 << b) | (1 << c))  # X_a X_b X_c
        basis.append(((1 << a) | (1 << b)) << n)       # Z_a Z_b
        basis.append(((1 << b) | (1 << c)) << n)       # Z_b Z_c
    for pairs in (ab_pairs, ac_pairs, bc_pairs):
        for u, v in pairs:
            basis.append((1 << u) | (1 << v))           # X_u X_v
            basis.append(((1 << u) | (1 << v)) << n)    # Z_u Z_v
    for party in range(3):
        for q in local_qubits[party]:
            basis.append(1 << (n + q))                  # Z_q
    basis = gf2.rref_basis(basis)

    support = [0]
    for a, b, c in triple_qubits:
        bit = (1 << a) | (1 << b) | (1 << c)
        support += [w ^ bit for w in support]
    for pairs in (ab_pairs, ac_pairs, bc_pairs):
        for u, v in pairs:
            bit = (1 << u) | (1 << v)
            support += [w ^ bit for w in support]
    return {
        "basis": basis,
        "party_qubits": tuple(tuple(p) for p in party_qubits),
        "support": support,
        "n_qubits": n,
        "n_A": n_A,
        "n_B": n_B,
        "n_C": n_C,
        "g": g,
        "e_AB": e_AB,
        "e_AC": e_AC,
        "e_BC": e_BC,
    }


def support_flattening_rational_rank(support, party_qubits, n_qubits):
    """Exact rank over Q of the support flattening across one party cut."""
    party_mask = 0
    for q in party_qubits:
        party_mask |= 1 << q
    full = (1 << n_qubits) - 1
    rest_mask = full ^ party_mask
    rows_by_u = {}
    for w in support:
        u = w & party_mask
        v = w & rest_mask
        rows_by_u.setdefault(u, set()).add(v)
    v_patterns = sorted({v for vs in rows_by_u.values() for v in vs})
    v_index = {v: i for i, v in enumerate(v_patterns)}
    packed_rows = []
    for u in sorted(rows_by_u):
        r = 0
        for v in rows_by_u[u]:
            r |= 1 << v_index[v]
        packed_rows.append(r)
    return rational_rank_int_rows(packed_rows, len(v_patterns))


# ---------------------------------------------------------------------------
# Local Clifford / symplectic transformations
# ---------------------------------------------------------------------------


def single_qubit_clifford_images():
    """All six local Clifford symplectic maps on one qubit (phases ignored)."""
    nonzero = (1, 2, 3)
    out = []
    for img_x in nonzero:
        for img_z in nonzero:
            if img_x == img_z:
                continue
            if symplectic_inner(img_x, img_z, 1) == 1:
                out.append((img_x, img_z))
    return tuple(out)


def identity_images(k):
    return tuple(1 << i for i in range(2 * k))


def apply_images(images, vector):
    """Apply a linear map given by basis images to a packed local vector."""
    out = 0
    x = vector
    while x:
        lsb = x & -x
        b = lsb.bit_length() - 1
        out ^= images[b]
        x ^= lsb
    return out


def compose_images(g, h):
    """Return the basis images of the composition ``g o h``."""
    return tuple(apply_images(g, h[b]) for b in range(len(h)))


def is_symplectic_images(images, k):
    images = tuple(images)
    if len(images) != 2 * k:
        return False
    # Invertibility: images are independent.
    if len(gf2.echelon_basis(images)) != 2 * k:
        return False
    for i in range(2 * k):
        for j in range(i + 1, 2 * k):
            expected = symplectic_inner(1 << i, 1 << j, k)
            actual = symplectic_inner(images[i], images[j], k)
            if actual != expected:
                return False
    return True


def _one_qubit_gate_images(k, target, images_1q):
    """Embed a single-qubit symplectic map at local qubit ``target``."""
    images = [1 << i for i in range(2 * k)]
    ix, iz = target, k + target
    img_x, img_z = images_1q
    # Clear old basis images and set images of the target x,z basis vectors.
    images[ix] = 0
    images[iz] = 0
    for b in range(2):
        if (img_x >> b) & 1:
            images[ix] |= 1 << (ix if b == 0 else iz)
        if (img_z >> b) & 1:
            images[iz] |= 1 << (ix if b == 0 else iz)
    return tuple(images)


def _cnot_gate_images(k, control, target):
    if k < 2 or control == target:
        raise ValueError("invalid CNOT")
    images = [1 << i for i in range(2 * k)]
    xc, xt = control, target
    zc, zt = k + control, k + target
    images[xc] = (1 << xc) | (1 << xt)  # X_c -> X_c X_t
    images[xt] = 1 << xt
    images[zc] = 1 << zc
    images[zt] = (1 << zc) | (1 << zt)  # Z_t -> Z_c Z_t
    return tuple(images)


def _swap_gate_images(k, a, b):
    if k < 2 or a == b:
        raise ValueError("invalid SWAP")
    images = [1 << i for i in range(2 * k)]
    xa, xb = a, b
    za, zb = k + a, k + b
    images[xa], images[xb] = 1 << xb, 1 << xa
    images[za], images[zb] = 1 << zb, 1 << za
    return tuple(images)


def local_gate_generators(k):
    """Generating symplectic images for the local Clifford group on k qubits."""
    if k == 0:
        return [()]
    one_q = single_qubit_clifford_images()
    if k == 1:
        return list(one_q)
    gens = []
    # Single-qubit Clifford generators on every qubit.
    for q in range(k):
        for im in one_q:
            gens.append(_one_qubit_gate_images(k, q, im))
    # Adjacent CNOT and SWAP generate multi-qubit Sp(2k,2) with the 1q gates.
    for q in range(k - 1):
        gens.append(_cnot_gate_images(k, q, q + 1))
        gens.append(_swap_gate_images(k, q, q + 1))
    # Deduplicate.
    seen = set()
    unique = []
    for g in gens:
        if g not in seen:
            seen.add(g)
            unique.append(g)
    return unique


def enumerate_local_symplectic_group(k):
    """Enumerate the full local Clifford symplectic group Sp(2k,2) (small k)."""
    if k == 0:
        return ((),)
    gens = local_gate_generators(k)
    ident = identity_images(k)
    seen = {ident}
    frontier = [ident]
    while frontier:
        nxt = []
        for cur in frontier:
            for g in gens:
                new = compose_images(g, cur)
                if new not in seen:
                    seen.add(new)
                    nxt.append(new)
        frontier = nxt
    return tuple(seen)


def random_local_symplectic_images(k, rng, steps=None):
    """Generate a random local Clifford symplectic map on ``k`` qubits."""
    if k == 0:
        return ()
    if steps is None:
        steps = 4 * k + 8
    cur = identity_images(k)
    one_q = single_qubit_clifford_images()
    if k == 1:
        return one_q[rng.randrange(len(one_q))]
    for _ in range(steps):
        kind = rng.randrange(3)
        if kind == 0:
            q = rng.randrange(k)
            im1 = one_q[rng.randrange(len(one_q))]
            gate = _one_qubit_gate_images(k, q, im1)
        elif kind == 1:
            c = rng.randrange(k - 1)
            gate = _cnot_gate_images(k, c, c + 1)
        else:
            a = rng.randrange(k - 1)
            gate = _swap_gate_images(k, a, a + 1)
        cur = compose_images(gate, cur)
    if not is_symplectic_images(cur, k):
        raise AssertionError("random gate product is not symplectic")
    return cur


def apply_local_symplectic(L_basis, qubit_indices, images, n_qubits):
    """Apply a local symplectic map on one party to every basis vector."""
    qubit_indices = tuple(qubit_indices)
    k = len(qubit_indices)
    if not is_symplectic_images(images, k):
        raise ValueError("images do not define a symplectic map")
    out = []
    for row in L_basis:
        local_v = 0
        for i, q in enumerate(qubit_indices):
            if (row >> q) & 1:
                local_v |= 1 << i
            if (row >> (n_qubits + q)) & 1:
                local_v |= 1 << (k + i)
        new_local = apply_images(images, local_v)
        new_row = row
        for i, q in enumerate(qubit_indices):
            new_row &= ~(1 << q)
            new_row &= ~(1 << (n_qubits + q))
        for i, q in enumerate(qubit_indices):
            if (new_local >> i) & 1:
                new_row |= 1 << q
            if (new_local >> (k + i)) & 1:
                new_row |= 1 << (n_qubits + q)
        out.append(new_row)
    return gf2.rref_basis(out)


def random_local_clifford(L_basis, parties, n_qubits, rng, rounds=3):
    """Apply random local Cliffords (one random party per round)."""
    cur = tuple(L_basis)
    for _ in range(rounds):
        party_idx = rng.randrange(len(parties))
        party = parties[party_idx]
        if not party:
            continue
        images = random_local_symplectic_images(len(party), rng)
        cur = apply_local_symplectic(cur, party, images, n_qubits)
        if not is_lagrangian(cur, n_qubits):
            raise AssertionError("local Clifford image lost Lagrangian property")
    return cur


def local_clifford_orbit(representative_basis, party_sizes):
    """Full product local Clifford orbit of a stabilizer space.

    Only intended for tiny parties (e.g. sizes <=2 on one party); the product
    group is generated explicitly.
    """
    groups = [enumerate_local_symplectic_group(k) for k in party_sizes]
    party_qubits = []
    offset = 0
    for k in party_sizes:
        party_qubits.append(tuple(range(offset, offset + k)))
        offset += k
    n_qubits = offset
    orbit = set()
    for choices in product(*groups):
        cur = tuple(representative_basis)
        for qubits, images in zip(party_qubits, choices):
            if qubits:
                cur = apply_local_symplectic(cur, qubits, images, n_qubits)
        orbit.add(gf2.rref_basis(cur))
    return frozenset(orbit)


# ---------------------------------------------------------------------------
# Exhaustive enumeration of small Lagrangian stabilizer spaces
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def enumerate_lagrangian_subspaces(n_qubits):
    """Canonical RREF bases of all Lagrangian subspaces of GF(2)^{2 n_qubits}."""
    n = n_qubits
    m = 2 * n
    out = []
    for piv_cols in combinations(range(m), n):
        pivot_set = set(piv_cols)
        free_info = []
        free_total = 0
        for i, p in enumerate(piv_cols):
            free_cols = [c for c in range(p + 1, m) if c not in pivot_set]
            free_info.append((p, free_cols, free_total))
            free_total += len(free_cols)
        for bits in range(1 << free_total):
            rows = []
            ok = True
            for p, free_cols, start in free_info:
                r = 1 << p
                for j, c in enumerate(free_cols):
                    if (bits >> (start + j)) & 1:
                        r |= 1 << c
                for prev in rows:
                    if symplectic_inner(r, prev, n):
                        ok = False
                        break
                if not ok:
                    break
                rows.append(r)
            if ok:
                out.append(gf2.rref_basis(rows))
    return tuple(out)
