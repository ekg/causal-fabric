"""Fresh exact primitives for Round-12 adversarial lane C1 (closure-adv).

Own implementation (no imports from any other Round-12 lane module).  All
arithmetic is exact integer / rational (``fractions.Fraction``) / GF(p) plus
SHA-256 over deterministic ASCII serialisations.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]

# Target Round-12 lanes whose committed data/results.json is read as DATA only.
TARGET_RESULTS = {
    "round12_closure_model": "experiments/round12_closure_model/data/results.json",
    "round12_bench": "experiments/round12_bench/data/results.json",
    "round12_rule110_closure": "experiments/round12_rule110_closure/data/results.json",
    "round12_panel_closure": "experiments/round12_panel_closure/data/results.json",
    "round12_conserved_bridge": "experiments/round12_conserved_bridge/data/results.json",
    "round12_cybernetic": "experiments/round12_cybernetic/data/results.json",
    "round12_hierarchy": "experiments/round12_hierarchy/data/results.json",
    "round12_sustained": "experiments/round12_sustained/data/results.json",
    # Round-11 committed inputs (data only)
    "round11_collisions": "experiments/round11_collisions/data/results.json",
    "round11_conserved": "experiments/round11_conserved/data/results.json",
    "round11_rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "round11_object_discovery": "experiments/round11_object_discovery/data/results.json",
    "round11_vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
    "round11_intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
    # Round-13 data consumed as committed input by lane B1 (source of its
    # Rule-110 sustained initial row hash / spot hashes)
    "round13_domain_sim": "experiments/round13_domain_sim/data/results.json",
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_target(lane: str) -> Dict:
    rel = TARGET_RESULTS[lane]
    path = ROOT / rel
    data = json.loads(path.read_text(encoding="utf-8"))
    return {"lane": lane, "path": rel, "sha256": sha256_file(path), "data": data}


# ---------------------------------------------------------------------------
# ECA conventions
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def reflected_rule(rule: int) -> int:
    """Rule of the left-right mirrored neighbourhood: R'(l,c,h)=R(h,c,l)."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def step_ring(x: int, rule: int, n: int) -> int:
    """Synchronous radius-1 ring update. Cell i = bit i, neighbours i-1,i+1 mod n."""
    if n <= 0:
        return 0
    mask = (1 << n) - 1
    left = ((x << 1) | (x >> (n - 1))) & mask      # bit i = x_{i-1}
    right = ((x >> 1) | ((x & 1) << (n - 1))) & mask  # bit i = x_{i+1}
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            lb = (idx >> 2) & 1
            cb = (idx >> 1) & 1
            hb = idx & 1
            a = left if lb else ~left
            b = x if cb else ~x
            c = right if hb else ~right
            out |= a & b & c
    return out & mask


def step_open(x: int, rule: int, n: int) -> int:
    """Open block update with zero padding outside cells 0..n-1."""
    mask = (1 << n) - 1
    left = (x << 1) & mask
    right = x >> 1
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            lb = (idx >> 2) & 1
            cb = (idx >> 1) & 1
            hb = idx & 1
            a = left if lb else ~left
            b = x if cb else ~x
            c = right if hb else ~right
            out |= a & b & c
    return out & mask


def shift_row(x: int, s: int, n: int) -> int:
    """shift_s(w)[i] = w[(i - s) mod n]; patterns move right for s > 0."""
    s %= n
    if s == 0:
        return x
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def shift_word(word: str, s: int) -> str:
    p = len(word)
    s %= p
    return "".join(word[(i - s) % p] for i in range(p))


def int_of_word(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def word_of(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def row_of_word(word: str, n: int) -> int:
    p = len(word)
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and word == word[:d] * (p // d):
            return d
    return p


def signed_shift(s: int, p: int) -> int:
    r = s % p
    return r - p if r > p // 2 else r


def bit_positions(x: int) -> List[int]:
    out: List[int] = []
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def defect_cells_span(x: int) -> Tuple[int, int]:
    """Return (popcount, span) with span=0 for the empty row."""
    if not x:
        return 0, 0
    lo = (x & -x).bit_length() - 1
    hi = x.bit_length() - 1
    return x.bit_count(), hi - lo + 1


# ---------------------------------------------------------------------------
# Background enumeration
# ---------------------------------------------------------------------------

def enum_pure_shift(rule: int, p_max: int) -> Dict:
    """Enumerate all primitive words of period p<=p_max with F_R(w)=shift_s(w).

    Counts follow the lane convention: ``words_enumerated`` counts all non-empty
    words of length 1..p_max, ``primitive_words`` the words with minimal period
    exactly p, ``pure_shift_hits`` the primitive words admitting a shift, and the
    orbit table is canonicalised by spatial rotation.
    """
    words_enumerated = 0
    primitive = 0
    hits = 0
    orbits: Dict[int, Dict] = {}
    for p in range(1, p_max + 1):
        mask = (1 << p) - 1
        for x in range(1 << p):
            words_enumerated += 1
            word = word_of(x, p)
            if minimal_spatial_period(word) != p:
                continue
            primitive += 1
            y = step_ring(x, rule, p)
            found_s: Optional[int] = None
            for s in range(p):
                if y == (shift_row(x, s, p) & mask):
                    found_s = s
                    break
            if found_s is None:
                continue
            hits += 1
            canon = min(shift_word(word, k) for k in range(p))
            if canon not in orbits:
                s_canon = None
                cx = int_of_word(canon)
                for s in range(p):
                    if step_ring(cx, rule, p) == (shift_row(cx, s, p) & mask):
                        s_canon = s
                        break
                L = p // _gcd(p, s_canon if s_canon is not None else 0) if s_canon else 1
                orbits[canon] = {
                    "p": p,
                    "canonical_word": canon,
                    "shift_s": s_canon,
                    "shift_s_signed": signed_shift(s_canon, p),
                    "L": L if s_canon else 1,
                }
    return {
        "rule": rule,
        "p_max": p_max,
        "words_enumerated": words_enumerated,
        "primitive_words": primitive,
        "pure_shift_hits": hits,
        "distinct_pure_shift_orbits": len(orbits),
        "orbits": sorted(orbits.values(), key=lambda r: (r["p"], r["canonical_word"])),
    }


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def enum_temporal_cycles(rule: int, p_max: int, L_max: int) -> List[Dict]:
    """All minimal temporal periodic cycles with spatial period p<=p_max.

    Canonicalised by uniform spatial rotation and temporal origin (matching the
    convention used across the Round-12 lanes).
    """
    seen: Dict[Tuple, Dict] = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = word_of(x, p)
            if minimal_spatial_period(word) != p:
                continue
            cur = x
            orbit: List[int] = []
            idx: Dict[int, int] = {}
            for t in range(L_max + 1):
                if cur in idx:
                    pre = idx[cur]
                    if pre == 0 and 1 <= t <= L_max:
                        words = [word_of(s, p) for s in orbit]
                        best = None
                        for i in range(t):
                            for sh in range(p):
                                cand = tuple(
                                    shift_word(words[(i + r) % t], sh) for r in range(t)
                                )
                                if best is None or cand < best:
                                    best = cand
                        key = (rule, p, t, best)
                        if key not in seen and best is not None:
                            seen[key] = {
                                "rule": rule,
                                "p": p,
                                "L": t,
                                "words": list(best),
                            }
                    break
                idx[cur] = t
                orbit.append(cur)
                cur = step_ring(cur, rule, p)
    return sorted(seen.values(), key=lambda c: (c["p"], c["L"], c["words"]))


# ---------------------------------------------------------------------------
# Species canonicalisation helpers (own conventions)
# ---------------------------------------------------------------------------

def normalize_shapes(shapes: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
    out = []
    for sh in shapes:
        vals = sorted(int(v) for v in sh)
        lo = vals[0]
        out.append(tuple(v - lo for v in vals))
    return tuple(out)


def canonical_shapes_steps(
    shapes: Sequence[Sequence[int]], steps: Sequence[int]
) -> Tuple[Tuple[Tuple[int, ...], ...], Tuple[int, ...]]:
    """Cyclic-rotation canonicalisation of a (shape cycle, anchor-step cycle)."""
    q = len(shapes)
    block = tuple(tuple(sorted(int(v) for v in sh)) for sh in shapes)
    st = tuple(int(v) for v in steps)
    best = None
    for r in range(q):
        cand = (
            tuple(block[(r + i) % q] for i in range(q)),
            tuple(st[(r + i) % q] for i in range(q)),
        )
        if best is None or cand < best:
            best = cand
    assert best is not None
    return best


def species_key(
    rule: int,
    background_tag: str,
    q: int,
    d: int,
    shapes: Sequence[Sequence[int]],
    steps: Sequence[int],
) -> Tuple:
    """Own canonical equivalence key (spatial translation and temporal phase
    quotiented; reflection NOT quotiented)."""
    cs, cst = canonical_shapes_steps(normalize_shapes(shapes), steps)
    return (int(rule), str(background_tag), int(q), int(d), cs, cst)


def reflection_species_key(
    rule: int,
    background_tag: str,
    q: int,
    d: int,
    shapes: Sequence[Sequence[int]],
    steps: Sequence[int],
) -> Tuple:
    """Reflection-inclusive equivalence key (only valid when reflected_rule=rule).

    Spatial reflection sends D_t -> -D_t, so d -> -d, each shape S_r becomes
    {max(S_r)-o} (same phase order), and anchor steps become
    step'_r = -(step_r + max(S_{r+1}) - max(S_r)).
    """
    q = len(shapes)
    nr = normalize_shapes(shapes)
    reflected = [tuple(max(sh) - o for o in sh) for sh in nr]
    refl_steps = [
        -(int(steps[r]) + max(nr[(r + 1) % q]) - max(nr[r])) for r in range(q)
    ]
    return species_key(
        rule, background_tag, q, -int(d), reflected, refl_steps
    )


def reflection_orbit_key(
    rule: int,
    background_tag: str,
    q: int,
    d: int,
    shapes: Sequence[Sequence[int]],
    steps: Sequence[int],
) -> Tuple:
    """Reflection-inclusive class key: min(own key, reflected key)."""
    own = species_key(rule, background_tag, q, d, shapes, steps)
    refl = reflection_species_key(rule, background_tag, q, d, shapes, steps)
    return min(own, refl)


# ---------------------------------------------------------------------------
# Exact linear algebra
# ---------------------------------------------------------------------------

def gf2_rank(rows: Iterable[int], ncols: int) -> int:
    basis: Dict[int, int] = {}
    for r in rows:
        x = int(r)
        while x:
            piv = x.bit_length() - 1
            if piv in basis:
                x ^= basis[piv]
            else:
                basis[piv] = x
                break
    return len(basis)


def gf2_nullspace(rows: Iterable[int], ncols: int) -> Tuple[int, List[int]]:
    """Return (rank, basis as bit-int vectors) over GF(2)."""
    pivots: Dict[int, int] = {}
    for r in rows:
        x = int(r)
        while x:
            piv = x.bit_length() - 1
            if piv in pivots:
                x ^= pivots[piv]
            else:
                pivots[piv] = x
                break
    rank = len(pivots)
    # back-substitute to RREF
    piv_list = sorted(pivots, reverse=True)
    for i, p in enumerate(piv_list):
        row = pivots[p]
        for q in piv_list[:i]:
            if (row >> q) & 1:
                row ^= pivots[q]
        pivots[p] = row
    pivset = set(pivots)
    free = [c for c in range(ncols) if c not in pivset]
    basis: List[int] = []
    for f in free:
        vec = 1 << f
        for p, row in pivots.items():
            if (row >> f) & 1:
                vec |= 1 << p
        basis.append(vec)
    return rank, basis


def field_rank(rows: Sequence[Sequence[int]], ncols: int, p: int) -> int:
    """Exact rank over GF(p) (p prime) by fraction-free modular elimination."""
    mat = [[int(v) % p for v in row] for row in rows]
    rank = 0
    nrows = len(mat)
    for col in range(ncols):
        piv = None
        for r in range(rank, nrows):
            if mat[r][col] % p:
                piv = r
                break
        if piv is None:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        inv = pow(mat[rank][col], p - 2, p)
        prow = mat[rank]
        for c in range(col, ncols):
            prow[c] = (prow[c] * inv) % p
        for r in range(nrows):
            if r != rank and mat[r][col]:
                factor = mat[r][col]
                rrow = mat[r]
                for c in range(col, ncols):
                    rrow[c] = (rrow[c] - factor * prow[c]) % p
        rank += 1
        if rank == nrows:
            break
    return rank


def field_nullspace(
    rows: Sequence[Sequence[int]], ncols: int, p: int
) -> Tuple[int, List[List[int]]]:
    mat = [[int(v) % p for v in row] for row in rows]
    pivots: List[int] = []
    r = 0
    for col in range(ncols):
        piv = None
        for rr in range(r, len(mat)):
            if mat[rr][col] % p:
                piv = rr
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        inv = pow(mat[r][col], p - 2, p)
        mat[r] = [(v * inv) % p for v in mat[r]]
        for rr in range(len(mat)):
            if rr != r and mat[rr][col]:
                factor = mat[rr][col]
                mat[rr] = [(a - factor * b) % p for a, b in zip(mat[rr], mat[r])]
        pivots.append(col)
        r += 1
        if r == len(mat):
            break
    rank = r
    pivset = set(pivots)
    free = [c for c in range(ncols) if c not in pivset]
    basis: List[List[int]] = []
    for f in free:
        vec = [0] * ncols
        vec[f] = 1
        for row_idx, pc in enumerate(pivots):
            vec[pc] = (-mat[row_idx][f]) % p
        basis.append(vec)
    return rank, basis


def rational_rref(
    rows: Sequence[Sequence[int]], ncols: int
) -> Tuple[int, List[List[Fraction]], List[int]]:
    mat = [[Fraction(int(v)) for v in row] for row in rows]
    pivots: List[int] = []
    r = 0
    for col in range(ncols):
        piv = None
        for rr in range(r, len(mat)):
            if mat[rr][col] != 0:
                piv = rr
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        inv = Fraction(1, 1) / mat[r][col]
        mat[r] = [v * inv for v in mat[r]]
        for rr in range(len(mat)):
            if rr != r and mat[rr][col] != 0:
                factor = mat[rr][col]
                mat[rr] = [a - factor * b for a, b in zip(mat[rr], mat[r])]
        pivots.append(col)
        r += 1
        if r == len(mat):
            break
    return r, mat[:r], pivots


def rational_nullspace(
    rows: Sequence[Sequence[int]], ncols: int
) -> Tuple[int, List[List[Fraction]]]:
    rank, rref, pivots = rational_rref(rows, ncols)
    pivset = set(pivots)
    free = [c for c in range(ncols) if c not in pivset]
    basis: List[List[Fraction]] = []
    for f in free:
        vec = [Fraction(0)] * ncols
        vec[f] = Fraction(1)
        for row_idx, pc in enumerate(pivots):
            vec[pc] = -rref[row_idx][f]
        basis.append(vec)
    return rank, basis


# ---------------------------------------------------------------------------
# Rigid-cycle detection (own implementation)
# ---------------------------------------------------------------------------

def find_rigid_cycle(
    rows: Sequence[int],
    q_max: int,
    span_max: int,
    min_checks: int,
    t0_max: Optional[int] = None,
) -> Optional[Dict]:
    """Search t0 ascending, q ascending, for D_{t+q}=shift_e(D_t).

    Requires |e| <= q (radius-one causal bound), span <= span_max for every
    phase of the cycle and at least ``min_checks`` consecutive shifted pairs.
    """
    L = len(rows)
    if t0_max is None:
        t0_max = L - 1
    for t0 in range(min(L, t0_max + 1)):
        D0 = rows[t0]
        if not D0:
            continue
        _, span0 = defect_cells_span(D0)
        if span0 > span_max:
            continue
        lo0 = (D0 & -D0).bit_length() - 1
        for q in range(1, q_max + 1):
            if t0 + q + min_checks - 1 > L - 1:
                break
            Dq = rows[t0 + q]
            if not Dq:
                continue
            loq = (Dq & -Dq).bit_length() - 1
            e = loq - lo0
            if abs(e) > q:
                continue
            if not _shift_eq(D0, Dq, e):
                continue
            ok = True
            checks = 0
            for t in range(t0, L - q):
                Dt = rows[t]
                Dtq = rows[t + q]
                if not Dt or not Dtq:
                    ok = False
                    break
                if not _shift_eq(Dt, Dtq, e):
                    ok = False
                    break
                checks += 1
            if not ok or checks < min_checks:
                continue
            width = 0
            good = True
            for t in range(t0, t0 + q):
                if not rows[t]:
                    good = False
                    break
                _, sp = defect_cells_span(rows[t])
                width = max(width, sp)
            if good and width <= span_max:
                return {
                    "t0": t0,
                    "q": q,
                    "e": e,
                    "width": width,
                    "checks": checks,
                    "constant_cells_at_t0_plus_q": rows[t0].bit_count()
                    == rows[t0 + q].bit_count(),
                }
    return None


def _shift_eq(a: int, b: int, e: int) -> bool:
    """Exact equality b == shift_e(a) on the infinite line (localised supports)."""
    if a == 0 or b == 0:
        return a == b
    lo_a = (a & -a).bit_length() - 1
    lo_b = (b & -b).bit_length() - 1
    if lo_b - lo_a != e:
        return False
    # After aligning the minimal supports the remaining bit patterns must match.
    return (a >> lo_a) == (b >> lo_b)


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def fraction_str(num: int, den: int) -> str:
    return str(Fraction(num, den))


def add_check(counter: Dict, key: str, ok: bool, count: int = 1) -> None:
    counter.setdefault("checks", 0)
    counter["checks"] += count
    if not ok:
        counter.setdefault("mismatches", 0)
        counter["mismatches"] += 1
