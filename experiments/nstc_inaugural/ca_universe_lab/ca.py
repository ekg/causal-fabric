"""Exact elementary-cellular-automaton engine: integers and bitmasks only.

Conventions (fixed everywhere in this lane):

* ECA rule: an integer ``rule`` in 0..255.  The output bit for a
  neighbourhood word ``w = 4*l + 2*c + r`` (left, centre, right cell) is
  ``(rule >> w) & 1``.  This matches the repository convention
  ``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`` used by
  ``experiments/contextual_ca`` and ``experiments/context4_ca_partial``.

* Ring geometry ``ring N``: a configuration is the integer ``x`` in
  0..2^N-1 whose bit ``i`` is the state of cell ``i`` of Z_N.

* Line geometry ``line w, bl, br``: cells 0..w-1 stored in bits 0..w-1.
  The boundary constants ``bl`` (left of cell 0) and ``br`` (right of
  cell w-1) are declared constants of the universe, not events.

* A *history* is a tuple of layer integers of length ``T`` (layers
  0..T-1).  The synchronous source tick of the generator is a declared
  specialisation of the universe family; observer channels defined in
  ``channels.py`` declare separately which tick/position information
  they use or forget.

Everything here is exact integer arithmetic.  No floats appear anywhere
in this package.
"""

from __future__ import annotations

from itertools import permutations

# --------------------------------------------------------------------------
# Rule-table transforms (exact group actions on the 8 output bits)
# --------------------------------------------------------------------------


def rule_mirror(rule: int) -> int:
    """Reflection: swap left and right neighbour in every word."""
    out = 0
    for l in range(2):
        for c in range(2):
            for r in range(2):
                w = 4 * l + 2 * c + r
                wm = 4 * r + 2 * c + l
                out |= ((rule >> w) & 1) << wm
    return out


def rule_conj(rule: int) -> int:
    """State-complement conjugation: f*(l,c,r) = 1 - f(1-l,1-c,1-r)."""
    out = 0
    for l in range(2):
        for c in range(2):
            for r in range(2):
                w = 4 * l + 2 * c + r
                wstar = 4 * (1 - l) + 2 * (1 - c) + (1 - r)
                out |= (1 - ((rule >> wstar) & 1)) << w
    return out


def rule_mirror_conj(rule: int) -> int:
    return rule_mirror(rule_conj(rule))


RULE_GROUP = {
    "id": lambda r: r,
    "mirror": rule_mirror,
    "conj": rule_conj,
    "mirror_conj": rule_mirror_conj,
}


def rule_orbits_88() -> dict:
    """Orbits of the 256 ECA under the order-4 group <mirror, conj>.

    Classical result (Wolfram): exactly 88 orbits.  Returned together
    with the Burnside fixed-point counts, all computed exactly here.
    """
    reps = {}
    orbits = {}
    for rule in range(256):
        orbit = frozenset(
            {rule, rule_mirror(rule), rule_conj(rule), rule_mirror_conj(rule)}
        )
        orbits.setdefault(orbit, []).append(rule)
    fix_mirror = sum(1 for r in range(256) if rule_mirror(r) == r)
    fix_conj = sum(1 for r in range(256) if rule_conj(r) == r)
    fix_both = sum(1 for r in range(256) if rule_mirror_conj(r) == r)
    # Burnside cross-check
    burnside = (256 + fix_mirror + fix_conj + fix_both) // 4
    return {
        "orbit_count": len(orbits),
        "burnside": burnside,
        "fix_mirror": fix_mirror,
        "fix_conj": fix_conj,
        "fix_mirror_conj": fix_both,
        "orbit_of_rule": {
            r: sorted(orbit) for orbit in orbits for r in orbit
        },
    }


# --------------------------------------------------------------------------
# Ring dynamics
# --------------------------------------------------------------------------


def ring_word(x: int, i: int, N: int) -> int:
    """Neighbourhood word of cell i in ring configuration x."""
    left = (x >> ((i - 1) % N)) & 1
    centre = (x >> i) & 1
    right = (x >> ((i + 1) % N)) & 1
    return 4 * left + 2 * centre + right


def step_ring(rule: int, N: int, x: int) -> int:
    """One synchronous source tick of ``rule`` on ring N from config x.

    For N=1 every word is (x0,x0,x0); for N=2 the left and right
    neighbour coincide (declared degenerate convention).  Censuses in
    this lane use N >= 3.
    """
    out = 0
    for i in range(N):
        out |= ((rule >> ring_word(x, i, N)) & 1) << i
    return out


def history_ring(rule: int, N: int, x0: int, T: int) -> tuple:
    layers = [x0]
    x = x0
    for _ in range(T - 1):
        x = step_ring(rule, N, x)
        layers.append(x)
    return tuple(layers)


def ring_spectrum(x: int, N: int) -> tuple:
    """8-vector: how often each 3-bit word occurs in one ring layer."""
    counts = [0] * 8
    for i in range(N):
        counts[ring_word(x, i, N)] += 1
    return tuple(counts)


def layer_popcount(x: int) -> int:
    return bin(x).count("1")


# --------------------------------------------------------------------------
# Line dynamics (declared fixed boundary constants)
# --------------------------------------------------------------------------


def line_word(x: int, i: int, w: int, bl: int, br: int) -> int:
    if i == 0:
        left, centre, right = bl, (x >> 0) & 1, (x >> 1) & 1 if w > 1 else bl
    elif i == w - 1:
        left, centre, right = (x >> (w - 2)) & 1, (x >> (w - 1)) & 1, br
    else:
        left, centre, right = (
            (x >> (i - 1)) & 1,
            (x >> i) & 1,
            (x >> (i + 1)) & 1,
        )
    return 4 * left + 2 * centre + right


def step_line(rule: int, w: int, x: int, bl: int = 0, br: int = 0) -> int:
    out = 0
    for i in range(w):
        out |= ((rule >> line_word(x, i, w, bl, br)) & 1) << i
    return out


def history_line(rule: int, w: int, x0: int, T: int, bl: int = 0, br: int = 0):
    layers = [x0]
    x = x0
    for _ in range(T - 1):
        x = step_line(rule, w, x, bl, br)
        layers.append(x)
    return tuple(layers)


def line_spectrum(x: int, w: int, bl: int = 0, br: int = 0) -> tuple:
    counts = [0] * 8
    for i in range(w):
        counts[line_word(x, i, w, bl, br)] += 1
    return tuple(counts)


# --------------------------------------------------------------------------
# Patch events: (word, output) pairs with coordinates forgotten
# --------------------------------------------------------------------------


def patch_events(layers, N: int) -> tuple:
    """16-vector of counts of events (word -> output bit).

    An event is a pair (tick t < T-1, cell i); its word is the
    neighbourhood of cell i in layer t and its output bit is cell i in
    layer t+1.  The vector is indexed by ``2*word + output``.
    """
    vec = [0] * 16
    for t in range(len(layers) - 1):
        x, y = layers[t], layers[t + 1]
        for i in range(N):
            vec[2 * ring_word(x, i, N) + ((y >> i) & 1)] += 1
    return tuple(vec)


def mirror_word(w: int) -> int:
    """Reflect a 3-bit word: 4l+2c+r -> 4r+2c+l."""
    l, c, r = (w >> 2) & 1, (w >> 1) & 1, w & 1
    return 4 * r + 2 * c + l


def orientation_free_patch(vec: tuple) -> tuple:
    """Coordinate-free patch key: the multiset of cyclically-ordered
    local dependency triples has no named global orientation, so the
    observation is the pair {vector, globally-reflected vector}; the
    canonical key is the lexicographic minimum of the two.

    Without this quotient the channel would smuggle a global left/right
    convention (a coordinate) into a supposedly coordinate-free
    observation.
    """
    m = [0] * 16
    for w in range(8):
        for b in range(2):
            m[2 * mirror_word(w) + b] += vec[2 * w + b]
    m = tuple(m)
    return min(tuple(vec), m)


def patch_events_line(layers, w: int, bl: int = 0, br: int = 0) -> tuple:
    vec = [0] * 16
    for t in range(len(layers) - 1):
        x, y = layers[t], layers[t + 1]
        for i in range(w):
            vec[2 * line_word(x, i, w, bl, br) + ((y >> i) & 1)] += 1
    return tuple(vec)


def history_words(layers, N: int) -> frozenset:
    """Set of 3-bit words occurring anywhere in the observed window."""
    words = set()
    for t in range(len(layers) - 1):
        x = layers[t]
        for i in range(N):
            words.add(ring_word(x, i, N))
    return frozenset(words)


def history_word_outputs(layers, N: int) -> dict:
    """word -> set of output bits seen in the window (consistency check)."""
    out = {}
    for t in range(len(layers) - 1):
        x, y = layers[t], layers[t + 1]
        for i in range(N):
            w = ring_word(x, i, N)
            out.setdefault(w, set()).add((y >> i) & 1)
    return out


def rules_consistent_with_history(layers, N: int) -> list:
    """All ECA rules reproducing this labeled history on ring N."""
    wo = history_word_outputs(layers, N)
    if any(len(v) > 1 for v in wo.values()):
        return []
    fixed = {w: next(iter(v)) for w, v in wo.items() if v}
    free = [w for w in range(8) if w not in fixed]
    rules = []
    for mask in range(1 << len(free)):
        rule = 0
        for w, b in fixed.items():
            rule |= b << w
        for j, w in enumerate(free):
            if (mask >> j) & 1:
                rule |= 1 << w
        rules.append(rule)
    return sorted(rules)


# --------------------------------------------------------------------------
# Permutations acting on configurations
# --------------------------------------------------------------------------


def all_perms(N: int):
    return [tuple(p) for p in permutations(range(N))]


def rot_perm(N: int, k: int) -> tuple:
    return tuple((i + k) % N for i in range(N))


def reflect_perm(N: int) -> tuple:
    return tuple(N - 1 - i for i in range(N))


def dihedral_perms(N: int) -> list:
    """The 2N geometric symmetries of the ring (rotations + reflections)."""
    perms = [rot_perm(N, k) for k in range(N)]
    rp = reflect_perm(N)
    perms += [tuple(rp[p] for p in rot_perm(N, k)) for k in range(N)]
    return perms


def permute(x: int, sigma: tuple, N: int) -> int:
    """Relabel cells: the value at cell i moves to cell sigma(i)."""
    y = 0
    for i in range(N):
        y |= ((x >> i) & 1) << sigma[i]
    return y


def perm_table(sigma: tuple, N: int) -> list:
    """Precomputed permutation table over all 2^N configurations."""
    return [permute(x, sigma, N) for x in range(1 << N)]


def compose_perm(a: tuple, b: tuple) -> tuple:
    """(a after b): i -> a[b[i]]."""
    return tuple(a[b[i]] for i in range(len(a)))


# --------------------------------------------------------------------------
# Radius-2 rules (used by the update-organization / temporal module)
# --------------------------------------------------------------------------

R2_WORDS = list(range(32))


def r2_word_bits(idx5: int) -> tuple:
    """(a,b,c,d,e) = cells (i-2,i-1,i,i+1,i+2) for 5-bit word idx5."""
    return (
        (idx5 >> 4) & 1,
        (idx5 >> 3) & 1,
        (idx5 >> 2) & 1,
        (idx5 >> 1) & 1,
        idx5 & 1,
    )


def comp_rule_r2(rule: int) -> int:
    """Two steps of a radius-1 ECA as a radius-2 rule (5-bit words).

    Output bit ``idx5`` of the result is the state of the centre cell
    after two ticks, given the 5-bit window.  Requires N >= 5 to be
    directly applicable to a ring (on smaller rings the two-step *map*
    is still well defined by iterated simulation, which is what the
    temporal module uses).
    """
    tbl = 0
    for idx5 in range(32):
        a, b, c, d, e = r2_word_bits(idx5)
        y_left = (rule >> (4 * a + 2 * b + c)) & 1
        y_centre = (rule >> (4 * b + 2 * c + d)) & 1
        y_right = (rule >> (4 * c + 2 * d + e)) & 1
        out = (rule >> (4 * y_left + 2 * y_centre + y_right)) & 1
        tbl |= out << idx5
    return tbl


def r2_ring_word(x: int, i: int, N: int) -> int:
    idx = 0
    for d in range(-2, 3):
        idx |= ((x >> ((i + d) % N)) & 1) << (2 - d)
    return idx


def step_ring_r2(tbl5: int, N: int, x: int) -> int:
    """One tick of a radius-2 rule (32-entry table) on ring N >= 5."""
    out = 0
    for i in range(N):
        out |= ((tbl5 >> r2_ring_word(x, i, N)) & 1) << i
    return out


# --------------------------------------------------------------------------
# Necklace / dihedral canonical forms
# --------------------------------------------------------------------------


def necklace_canon(x: int, N: int) -> int:
    """Dihedral canonical form of a single ring configuration."""
    best = x
    m = (1 << N) - 1
    y = x
    for _ in range(N):
        y = ((y << 1) & m) | (y >> (N - 1))
        if y < best:
            best = y
    # reflection: reverse bits
    z = 0
    for i in range(N):
        z |= ((x >> i) & 1) << (N - 1 - i)
    y = z
    for _ in range(N):
        y = ((y << 1) & m) | (y >> (N - 1))
        if y < best:
            best = y
    return best


def dihedral_canon_layers(layers: tuple, tables: list) -> tuple:
    """Canonical labeled-history key up to one fixed dihedral map."""
    return min(tuple(tbl[x] for x in layers) for tbl in tables)


def complement_layers(layers: tuple, N: int) -> tuple:
    m = (1 << N) - 1
    return tuple(m ^ x for x in layers)


# --------------------------------------------------------------------------
# de Bruijn sequences (for the radius-2 spectrum obstruction witness)
# --------------------------------------------------------------------------


def _is_lyndon(word: int, k: int) -> bool:
    """Is the k-bit cyclic word minimal in its rotation orbit?"""
    best = word
    m = (1 << k) - 1
    y = word
    for _ in range(k):
        y = ((y << 1) & m) | (y >> (k - 1))
        if y < best:
            return False
    return True


def de_bruijn_binary(k: int) -> int:
    """Lexicographically least binary de Bruijn sequence B(2,k).

    FKM construction: concatenate Lyndon words whose lengths divide k
    in lexicographic order.  Returns the length-2^k cyclic word as an
    integer (bit i = position i).
    """
    parts = []
    for word in range(1 << k):
        if _is_lyndon(word, k):
            # length of the primitive word
            n = k
            m = (1 << k) - 1
            y = word
            for d in range(1, k + 1):
                y = ((y << 1) & m) | (y >> (k - 1))
                if y == word:
                    n = d
                    break
            if k % n == 0:
                for i in range(n - 1, -1, -1):
                    parts.append((word >> i) & 1)
    seq = 0
    for pos, b in enumerate(parts):
        seq |= b << pos
    return seq


def cyclic_kmer_counts(x: int, N: int, k: int) -> tuple:
    """2^k-vector: occurrences of each k-bit word in cyclic x (N>=k)."""
    counts = [0] * (1 << k)
    for i in range(N):
        w = 0
        for d in range(k):
            w = (w << 1) | ((x >> ((i + d) % N)) & 1)
        counts[w] += 1
    return tuple(counts)


# --------------------------------------------------------------------------
# Temporal (tick-multiple) observation
# --------------------------------------------------------------------------


def observed_layers_ring(rule: int, N: int, x0: int, T_obs: int, m: int) -> tuple:
    """Layers visible when the source tick label is a multiple of m."""
    layers = [x0]
    x = x0
    for _ in range(T_obs - 1):
        for _ in range(m):
            x = step_ring(rule, N, x)
        layers.append(x)
    return tuple(layers)


def composite_map_ring(rule: int, N: int, m: int) -> tuple:
    """Exact table of x -> rule^m(x) over all 2^N ring configurations."""
    table = []
    for x0 in range(1 << N):
        x = x0
        for _ in range(m):
            x = step_ring(rule, N, x)
        table.append(x)
    return tuple(table)
