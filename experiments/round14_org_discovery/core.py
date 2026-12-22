"""Round-14 lane A2 (org-discovery): exact bounded discovery primitives.

This module implements a self-contained, deterministic pipeline that starts from
an elementary cellular automaton rule number alone and performs:

1. exact bounded enumeration and selection of pure-shift vacuum/ether
   backgrounds;
2. bounded seed discovery of rigid localised morphisms (``0 -> 0`` molecules
   and ``0 -> delta`` domain interfaces) on a finite line with exact vacuum
   phase boundary conditions;
3. exact pair-collision reaction experiments on a finite line, classified by
   an independent exact template parser that reconstructs the final row as a
   piecewise vacuum plus known morphism templates;
4. exact algebraic organization analysis of the finite reaction network:
   closure under resolved reactive outcomes, greatest self-sustaining core,
   and all fixed points of the production operator within declared caps;
5. direct spatial-realization tests on finite rings (and an explicit line
   witness) whose parsed trajectory membership is checked directly against the
   candidate core.

Conventions (mandatory in this lane):

* rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``;
* cell ``i`` is bit ``i`` of a Python integer, cell 0 leftmost;
* ring neighbours are ``i-1, i+1 mod N``;
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for ``s > 0``);
* a pure-shift vacuum is a primitive word ``w`` of minimal spatial period
  ``p <= p_max`` with ``F_R(w) = shift_s(w)``; its phase ``r in Z_p`` is
  ``phase_r[i] = w[(i - r) mod p]`` and ``F_R(phase_r) = phase_{r+s mod p}``;
* a finite line with vacuum phases ``(A, B)`` uses the exact infinite-line
  asymptotic fields as boundary values: left neighbour of cell 0 is
  ``phase_{A+s*t}[-1]`` and right neighbour of cell ``n-1`` is
  ``phase_{B+s*t}[n]`` at time ``t``;
* all arithmetic is exact integer / boolean / rational.  Every search carries
  explicit finite caps; bounded results never imply asymptotic claims.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Hashing / canonical serialisation
# ---------------------------------------------------------------------------


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_json(obj: object) -> str:
    return sha256_text(canonical_json(obj))


def reduced_velocity(e: int, q: int) -> Dict[str, object]:
    g = math.gcd(abs(int(e)), int(q))
    num = int(e) // g
    den = int(q) // g
    return {"numerator": num, "denominator": den, "string": f"{num}/{den}"}


# ---------------------------------------------------------------------------
# Exact local rule and bit-row primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    if not (0 <= rule <= 255):
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    for bit in (left, center, right):
        if bit not in (0, 1):
            raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def _apply_rule_masks(left: int, center: int, right: int, rule: int, mask: int) -> int:
    nl = (~left) & mask
    nc = (~center) & mask
    nr = (~right) & mask
    out = 0
    for triple in range(8):
        if (rule >> triple) & 1:
            lb = (triple >> 2) & 1
            cb = (triple >> 1) & 1
            hb = triple & 1
            out |= (
                (left if lb else nl)
                & (center if cb else nc)
                & (right if hb else nr)
            )
    return out & mask


def ring_step(x: int, rule: int, n: int) -> int:
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def line_step(x: int, left_pad_bit: int, right_pad_bit: int, rule: int, n: int) -> int:
    if n <= 0:
        raise ValueError("line must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the line")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (left_pad_bit & 1)
    right = (x >> 1) | ((right_pad_bit & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def rotate_int(x: int, shift: int, p: int) -> int:
    """``shift_s`` on a ``p``-bit word: output bit ``i`` = input bit ``(i-s) mod p``."""
    if p <= 0:
        raise ValueError("word length must be positive")
    shift %= p
    if shift == 0:
        return x
    mask = (1 << p) - 1
    return ((x << shift) | (x >> (p - shift))) & mask


def shift_int(x: int, e: int, n: int) -> int:
    """Translation of an ``n``-bit row: output bit ``i`` = input bit ``(i-e) mod n``."""
    e %= n
    if e == 0:
        return x
    mask = (1 << n) - 1
    return ((x << e) | (x >> (n - e))) & mask


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, p: int) -> str:
    if p <= 0:
        raise ValueError("word length must be positive")
    if x < 0 or x >> p:
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(p))


def minimal_period_int(x: int, p: int) -> int:
    for q in range(1, p + 1):
        if p % q:
            continue
        ok = True
        for i in range(q, p):
            if ((x >> i) & 1) != ((x >> (i - q)) & 1):
                ok = False
                break
        if ok:
            return q
    return p


def canonical_rotation(x: int, p: int) -> Tuple[int, str]:
    best_int = x
    best_word = int_to_word(x, p)
    for s in range(1, p):
        r = rotate_int(x, s, p)
        w = int_to_word(r, p)
        if w < best_word:
            best_int, best_word = r, w
    return best_int, best_word


def bit_at(x: int, i: int) -> int:
    return (x >> i) & 1


# ---------------------------------------------------------------------------
# Background (vacuum) enumeration and selection
# ---------------------------------------------------------------------------


def enumerate_pure_shift_backgrounds(rule: int, p_max: int) -> List[Dict]:
    """Exact bounded census of pure-shift vacuum classes with minimal period <= p_max."""
    classes: Dict[Tuple[int, str], Dict] = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            if minimal_period_int(x, p) != p:
                continue
            y = ring_step(x, rule, p)
            shift_s = None
            for s in range(p):
                if rotate_int(x, s, p) == y:
                    shift_s = s
                    break
            if shift_s is None:
                continue
            cw_int, cw = canonical_rotation(x, p)
            key = (p, cw)
            if key not in classes:
                L = 1 if shift_s == 0 else p // math.gcd(p, shift_s)
                classes[key] = {
                    "rule": rule,
                    "p": p,
                    "word": cw,
                    "word_int": cw_int,
                    "s": shift_s,
                    "L": L,
                    "fixed_point": shift_s == 0 and p == 1,
                }
    return sorted(classes.values(), key=lambda c: (c["p"], c["L"], c["word"]))


def select_background(
    rule: int,
    p_max: int,
    policy: str = "max_p",
    declared_word: Optional[str] = None,
) -> Dict:
    """Deterministic rule-derived vacuum selection with an explicit policy.

    ``max_p``: among pure-shift classes with minimal period ``p <= p_max``
    choose maximal ``p``, then maximal temporal period ``L``, then
    lexicographically smallest word.

    ``declared``: verify that ``declared_word`` is a representative of a
    pure-shift class in the census and select its class (used only for a
    declared control background, never for the primary rule).
    """
    candidates = enumerate_pure_shift_backgrounds(rule, p_max)
    if not candidates:
        raise ValueError(f"no pure-shift vacuum at p_max={p_max} for rule {rule}")
    if policy == "max_p":
        max_p = max(c["p"] for c in candidates)
        top = [c for c in candidates if c["p"] == max_p]
        max_L = max(c["L"] for c in top)
        top = [c for c in top if c["L"] == max_L]
        top.sort(key=lambda c: c["word"])
        chosen = dict(top[0])
        policy_note = "max minimal period p, then max temporal period L, then lexicographic word"
    elif policy == "declared":
        if declared_word is None:
            raise ValueError("declared policy requires declared_word")
        matches = [c for c in candidates if c["word"] == declared_word]
        if not matches:
            raise ValueError(
                f"declared word {declared_word!r} is not a pure-shift representative for rule {rule}"
            )
        chosen = dict(matches[0])
        policy_note = "declared control background, verified pure-shift in the bounded census"
    else:
        raise ValueError(f"unknown background policy {policy!r}")
    p = chosen["p"]
    chosen["phase_ints"] = tuple(rotate_int(chosen["word_int"], r, p) for r in range(p))
    chosen["signed_s"] = chosen["s"] if chosen["s"] <= p // 2 else chosen["s"] - p
    chosen["pure_shift_classes_within_p_max"] = len(candidates)
    chosen["selection_policy"] = policy
    chosen["selection_note"] = policy_note
    chosen["census"] = [
        {"p": c["p"], "word": c["word"], "s": c["s"], "L": c["L"]}
        for c in candidates
    ]
    return chosen


# ---------------------------------------------------------------------------
# Finite line with exact vacuum-phase boundary conditions
# ---------------------------------------------------------------------------


class LineBackground:
    """Exact finite-line simulator with vacuum-phase boundary conditions."""

    def __init__(self, rule: int, background: Dict, n: int, center: int):
        self.rule = int(rule)
        self.background = background
        self.p = int(background["p"])
        self.s = int(background["s"])
        self.phase_ints = tuple(background["phase_ints"])
        self.n = int(n)
        self.center = int(center)
        self.mask = (1 << self.n) - 1

    def phase_bit(self, phase: int, i: int) -> int:
        return (self.phase_ints[phase % self.p] >> (i % self.p)) & 1

    def phase_word_bit(self, phase: int, i: int) -> int:
        return (self.phase_ints[phase % self.p] >> (i % self.p)) & 1

    def phase_row_int(self, phase: int) -> int:
        row = 0
        pi = self.phase_ints[phase % self.p]
        for i in range(self.n):
            if (pi >> (i % self.p)) & 1:
                row |= 1 << i
        return row

    def piecewise_row(self, phases: Sequence[int], cuts: Sequence[int]) -> int:
        if len(cuts) != len(phases) + 1:
            raise ValueError("cuts must have length len(phases)+1")
        row = 0
        for j, phase in enumerate(phases):
            lo = max(0, int(cuts[j]))
            hi = min(self.n, int(cuts[j + 1]))
            if lo >= hi:
                continue
            pi = self.phase_ints[phase % self.p]
            for i in range(lo, hi):
                if (pi >> (i % self.p)) & 1:
                    row |= 1 << i
        return row

    def two_phase_row(self, left_phase: int, right_phase: int, cut: int) -> int:
        row = 0
        left_i = self.phase_ints[left_phase % self.p]
        right_i = self.phase_ints[right_phase % self.p]
        for i in range(self.n):
            pi = left_i if i < cut else right_i
            if (pi >> (i % self.p)) & 1:
                row |= 1 << i
        return row

    def simulate(self, x: int, left_phase0: int, right_phase0: int, T: int) -> List[int]:
        rows = [x]
        n = self.n
        p = self.p
        s = self.s
        for t in range(T):
            left_t = (left_phase0 + s * t) % p
            right_t = (right_phase0 + s * t) % p
            lp = self.phase_bit(left_t, -1)
            rp = self.phase_bit(right_t, n)
            x = line_step(x, lp, rp, self.rule, n)
            rows.append(x)
        return rows


# ---------------------------------------------------------------------------
# Rigid-morphism detection and canonical signatures
# ---------------------------------------------------------------------------


def shift_targets(q: int, s: int, p: int) -> List[int]:
    return [v for v in range(-q, q + 1) if (v - s * q) % p == 0]


def detect_rigid_line(
    rows: Sequence[int],
    n: int,
    p: int,
    s: int,
    q_max: int,
    min_checks: int,
    margin: int,
    t0_max: int = 0,
) -> Optional[Dict]:
    """Find the smallest rigid translation ``(q, e)`` on the interior of rows."""
    T = len(rows) - 1
    inner = ((1 << (n - 2 * margin)) - 1) << margin
    for t0 in range(0, min(t0_max, T) + 1):
        for q in range(1, q_max + 1):
            checks = T - t0 - q + 1
            if checks < min_checks:
                break
            for e in shift_targets(q, s, p):
                ok = True
                for t in range(t0, T - q + 1):
                    if ((rows[t + q] ^ shift_int(rows[t], e, n)) & inner) != 0:
                        ok = False
                        break
                if ok:
                    return {"q": q, "e": e, "t0": t0, "checks": checks}
    return None


def canonical_cyclic_rotation(cycle: Sequence[Tuple[int, ...]]) -> Tuple[Tuple[int, ...], ...]:
    q = len(cycle)
    if q == 0:
        return tuple()
    rotations = [tuple(cycle[(i + u) % q] for i in range(q)) for u in range(q)]
    return min(rotations)


def molecule_signature(
    rows: Sequence[int],
    det: Dict,
    line: LineBackground,
    left_phase0: int = 0,
    margin: int = 0,
) -> Optional[Dict]:
    q = det["q"]
    e = det["e"]
    t0 = det["t0"]
    n = line.n
    p = line.p
    s = line.s
    shapes: List[Tuple[int, ...]] = []
    sizes: List[int] = []
    for u in range(q):
        t = t0 + u
        phase_t = (left_phase0 + s * t) % p
        D = rows[t] ^ line.phase_row_int(phase_t)
        support = [i for i in range(margin, n - margin) if (D >> i) & 1]
        if not support:
            return None
        mn = support[0]
        shapes.append(tuple(i - mn for i in support))
        sizes.append(len(support))
    canon = canonical_cyclic_rotation(shapes)
    if any(len(sh) == 0 for sh in canon):
        return None
    width = max(sh[-1] + 1 for sh in canon)
    return {
        "kind": "molecule",
        "charge": 0,
        "q": q,
        "e": e,
        "shape_cycle": [list(sh) for sh in canon],
        "defect_sizes": [len(sh) for sh in canon],
        "width": width,
        "t0": t0,
    }


def _line_content_bounds(
    x: int, line: LineBackground, left_phase: int, right_phase: int
) -> Tuple[int, int]:
    n = line.n
    l = 0
    while l < n and ((x >> l) & 1) == line.phase_bit(left_phase, l):
        l += 1
    r = n - 1
    while r >= 0 and ((x >> r) & 1) == line.phase_bit(right_phase, r):
        r -= 1
    return l, r


def interface_signature(
    rows: Sequence[int],
    det: Dict,
    line: LineBackground,
    delta: int,
    left_phase0: int = 0,
    margin: int = 0,
) -> Optional[Dict]:
    q = det["q"]
    e = det["e"]
    t0 = det["t0"]
    n = line.n
    p = line.p
    s = line.s
    if int(delta) % p == 0:
        return None
    shapes: List[Tuple[int, ...]] = []
    sizes: List[int] = []
    for u in range(q):
        t = t0 + u
        A = (left_phase0 + s * t) % p
        B = (int(delta) + A) % p
        x = rows[t]
        l, r = _line_content_bounds(x, line, A, B)
        if not (margin <= l <= n - margin and margin <= r <= n - margin):
            return None
        support: List[int] = []
        if l <= r:
            for i in range(l, r + 1):
                if ((x >> i) & 1) != line.phase_bit(B, i):
                    support.append(i - l)
        shapes.append(tuple(support))
        sizes.append(len(support))
    canon = canonical_cyclic_rotation(shapes)
    width = max((sh[-1] + 1) if sh else 0 for sh in canon)
    return {
        "kind": "interface",
        "charge": int(delta % p),
        "q": q,
        "e": e,
        "shape_cycle": [list(sh) for sh in canon],
        "defect_sizes": [len(sh) for sh in canon],
        "width": width,
        "t0": t0,
    }


# ---------------------------------------------------------------------------
# Species canonical IDs
# ---------------------------------------------------------------------------


def species_canonical_key(species: Dict) -> Tuple:
    return (
        species["kind"],
        int(species["charge"]),
        int(species["q"]),
        int(species["e"]),
        tuple(tuple(sh) for sh in species["shape_cycle"]),
    )


def species_signature_string(rule: int, background: Dict, species: Dict) -> str:
    payload = {
        "rule": int(rule),
        "background": {
            "word": background["word"],
            "p": background["p"],
            "s": background["s"],
        },
        "kind": species["kind"],
        "charge": int(species["charge"]),
        "q": int(species["q"]),
        "e": int(species["e"]),
        "shape_cycle": [list(sh) for sh in species["shape_cycle"]],
    }
    return canonical_json(payload)


def species_canonical_id(rule: int, background: Dict, species: Dict) -> str:
    digest = sha256_text(species_signature_string(rule, background, species))[:12]
    letter = "M" if species["kind"] == "molecule" else "I"
    return f"R{rule}-{letter}-{digest}"


def register_species(rule: int, background: Dict, species: Dict) -> Dict:
    entry = dict(species)
    entry["rule"] = int(rule)
    entry["background"] = {
        "p": background["p"],
        "word": background["word"],
        "s": background["s"],
        "L": background["L"],
    }
    entry["reduced_velocity"] = reduced_velocity(int(entry["e"]), int(entry["q"]))
    entry["signature_string"] = species_signature_string(rule, background, entry)
    entry["signature_sha256"] = sha256_text(entry["signature_string"])
    entry["species_id"] = species_canonical_id(rule, background, entry)
    return entry


# ---------------------------------------------------------------------------
# Bounded seed discovery
# ---------------------------------------------------------------------------


def _skip_vacuous_pattern(line: LineBackground, phase: int, start: int, L: int, pat: int) -> bool:
    for j in range(L):
        if ((pat >> j) & 1) != line.phase_bit(phase, start + j):
            return False
    return True


def discover_elementary_species(rule: int, background: Dict, caps: Dict) -> Dict:
    """Bounded rule-only seed discovery of elementary rigid morphisms."""
    n = caps["line_n"]
    center = caps["line_center"]
    T = caps["discovery_horizon"]
    margin = caps["line_margin"]
    q_max = caps["q_max"]
    min_checks = caps["discovery_min_checks"]
    t0_max = caps["discovery_t0_max"]
    line = LineBackground(rule, background, n, center)
    p = line.p
    s = line.s

    molecules: Dict[Tuple, Dict] = {}
    interfaces: Dict[Tuple, Dict] = {}
    checks = 0
    sims = 0
    base0 = line.phase_row_int(0)

    for L in range(1, caps["molecule_seed_len_max"] + 1):
        for residue in range(p):
            start = center + ((residue - center) % p)
            for pat in range(1 << L):
                if _skip_vacuous_pattern(line, 0, start, L, pat):
                    continue
                x = base0
                for j in range(L):
                    if (pat >> j) & 1:
                        x |= 1 << (start + j)
                    else:
                        x &= ~(1 << (start + j))
                rows = line.simulate(x, 0, 0, T)
                sims += 1
                det = detect_rigid_line(rows, n, p, s, q_max, min_checks, margin, t0_max)
                if det is None:
                    continue
                sig = molecule_signature(rows, det, line, 0, margin)
                if sig is None:
                    continue
                checks += det["checks"]
                key = (sig["q"], sig["e"], tuple(tuple(sh) for sh in sig["shape_cycle"]))
                if key not in molecules:
                    entry = register_species(rule, background, sig)
                    entry["seed"] = {"L": L, "residue": residue, "pattern": pat}
                    molecules[key] = entry

    for delta in range(1, p):
        for residue in range(p):
            cut = center + ((residue - center) % p)
            for L in range(0, caps["interface_seed_len_max"] + 1):
                for pat in range(1 << L):
                    if L > 0 and _skip_vacuous_pattern(line, delta, cut, L, pat):
                        continue
                    x = line.two_phase_row(0, delta, cut)
                    for j in range(L):
                        if (pat >> j) & 1:
                            x |= 1 << (cut + j)
                        else:
                            x &= ~(1 << (cut + j))
                    rows = line.simulate(x, 0, delta, T)
                    sims += 1
                    det = detect_rigid_line(rows, n, p, s, q_max, min_checks, margin, 0)
                    if det is None:
                        continue
                    sig = interface_signature(rows, det, line, delta, 0, margin)
                    if sig is None:
                        continue
                    checks += det["checks"]
                    key = (
                        sig["charge"],
                        sig["q"],
                        sig["e"],
                        tuple(tuple(sh) for sh in sig["shape_cycle"]),
                    )
                    if key not in interfaces:
                        entry = register_species(rule, background, sig)
                        entry["seed"] = {
                            "delta": delta,
                            "residue": residue,
                            "L": L,
                            "pattern": pat,
                        }
                        interfaces[key] = entry

    mols = sorted(molecules.values(), key=lambda s: (s["charge"], s["q"], s["e"], s["shape_cycle"]))
    ifs = sorted(interfaces.values(), key=lambda s: (s["charge"], s["q"], s["e"], s["shape_cycle"]))
    for i, sp in enumerate(mols):
        sp["index"] = i
    for i, sp in enumerate(ifs):
        sp["index"] = len(mols) + i
    return {
        "line": line,
        "molecules": mols,
        "interfaces": ifs,
        "stats": {
            "line_seed_simulations": sims,
            "rigid_checks": checks,
            "molecules": len(mols),
            "interfaces": len(ifs),
            "species_total": len(mols) + len(ifs),
        },
    }


# ---------------------------------------------------------------------------
# Decomposability filter (declared minimal-grain vocabulary)
# ---------------------------------------------------------------------------

def _tile_shape_exact(
    target_shapes_by_phase: Sequence[Sequence[int]],
    atom_shapes_by_phase: Sequence[Sequence[Sequence[int]]],
    max_nodes: int = 8000,
    min_atoms: int = 2,
) -> Optional[List[Tuple[int, int]]]:
    """Find fixed-offset translated atoms whose disjoint union equals targets.

    ``target_shapes_by_phase[u]`` is the target shape at temporal phase ``u``;
    ``atom_shapes_by_phase[a][u]`` is atom ``a``'s shape at phase ``u`` (all
    atoms and the target share the same ``q``).  Returns a list of
    ``(atom_index, offset)`` placements with at least two atoms and constant
    offsets across all phases, or ``None``.  This is an exact finite exact-cover
    search with an explicit node cap.
    """
    q = len(target_shapes_by_phase)
    if q == 0:
        return None
    target_sets = [set(int(x) for x in sh) for sh in target_shapes_by_phase]
    if any(not s for s in target_sets):
        return None
    if not atom_shapes_by_phase or any(len(a) != q for a in atom_shapes_by_phase):
        return None
    nodes = 0

    def verify_constant(placed: Sequence[Tuple[int, int]], phase: int) -> bool:
        used: Set[int] = set()
        for ai, off in placed:
            for o in atom_shapes_by_phase[ai][phase]:
                c = off + int(o)
                if c in used:
                    return False
                used.add(c)
        return used == target_sets[phase]

    def cover(remaining: Set[int], placed: List[Tuple[int, int]]) -> Optional[List[Tuple[int, int]]]:
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes:
            return None
        if not remaining:
            if len(placed) < min_atoms:
                return None
            if all(verify_constant(placed, ph) for ph in range(q)):
                return list(placed)
            return None
        cell = min(remaining)
        for ai in range(len(atom_shapes_by_phase)):
            base_shape = atom_shapes_by_phase[ai][0]
            if not base_shape:
                continue
            min_off = int(base_shape[0])
            for off in range(cell - min_off, cell + 1):
                if off < 0:
                    continue
                cells = [off + int(o) for o in base_shape]
                if len(set(cells)) != len(cells):
                    continue
                if any(c not in remaining for c in cells):
                    continue
                new_placed = placed + [(ai, off)]
                res = cover(set(remaining) - set(cells), new_placed)
                if res is not None:
                    return res
        return None

    return cover(set(target_sets[0]), [])


def filter_decomposable_species(rule: int, background: Dict, molecules: Sequence[Dict],
                                interfaces: Sequence[Dict]) -> Dict:
    """Remove species that are exact fixed-offset unions of smaller atoms.

    This is a declared minimal-grain vocabulary policy: a molecule is kept iff
    its phase shape cycle cannot be tiled by at least two translated copies of
    strictly smaller-width molecules with the same ``(q, e)``; an interface is
    kept iff its shape cycle cannot be tiled by a sharp interface of the same
    ``(q, e, charge)`` plus molecule atoms.
    """
    p = int(background["p"])
    m_sorted = sorted(molecules, key=lambda s: (s["width"], s["q"], s["e"], s["shape_cycle"]))
    kept_mol: List[Dict] = []
    removed_mol: List[Dict] = []
    # Group potential atoms by (q, e).
    for sp in m_sorted:
        atoms = [
            a for a in kept_mol
            if int(a["q"]) == int(sp["q"]) and int(a["e"]) == int(sp["e"])
            and int(a["width"]) < int(sp["width"])
        ]
        decomposed = None
        if atoms and all(len(a["shape_cycle"]) == len(sp["shape_cycle"]) for a in atoms):
            atom_shapes_by_phase = [
                [tuple(int(x) for x in a["shape_cycle"][u]) for u in range(int(sp["q"]))]
                for a in atoms
            ]
            target_shapes = [tuple(int(x) for x in sh) for sh in sp["shape_cycle"]]
            tiling = _tile_shape_exact(target_shapes, atom_shapes_by_phase)
            if tiling is not None:
                decomposed = {
                    "atoms": [atoms[ai]["species_id"] for ai, _ in tiling],
                    "offsets": [off for _, off in tiling],
                }
        if decomposed is None:
            kept_mol.append(sp)
        else:
            removed_mol.append({"species_id": sp["species_id"], "width": sp["width"],
                                "decomposition": decomposed})

    # Interfaces: keep if no sharp interface of same (q,e,charge) plus atoms
    # tiles its shape cycle.
    removed_if: List[Dict] = []
    kept_if: List[Dict] = []
    for sp in interfaces:
        sharp = [a for a in interfaces if int(a["width"]) == 0
                 and int(a["charge"]) == int(sp["charge"])
                 and int(a["q"]) == int(sp["q"]) and int(a["e"]) == int(sp["e"])]
        decomposed = None
        if int(sp["width"]) > 0 and sharp and kept_mol:
            atoms = [a for a in kept_mol if int(a["q"]) == int(sp["q"]) and int(a["e"]) == int(sp["e"])]
            if atoms:
                atom_shapes_by_phase = [
                    [tuple(int(x) for x in a["shape_cycle"][u]) for u in range(int(sp["q"]))]
                    for a in atoms
                ]
                target_shapes = [tuple(int(x) for x in sh) for sh in sp["shape_cycle"]]
                tiling = _tile_shape_exact(target_shapes, atom_shapes_by_phase, min_atoms=1)
                if tiling is not None:
                    decomposed = {"sharp_interface": sharp[0]["species_id"],
                                  "molecule_atoms": [atoms[ai]["species_id"] for ai, _ in tiling],
                                  "offsets": [off for _, off in tiling]}
        if decomposed is None:
            kept_if.append(sp)
        else:
            removed_if.append({"species_id": sp["species_id"], "width": sp["width"],
                               "decomposition": decomposed})

    kept_mol = sorted(kept_mol, key=lambda s: (s["charge"], s["q"], s["e"], s["shape_cycle"]))
    kept_if = sorted(kept_if, key=lambda s: (s["charge"], s["q"], s["e"], s["shape_cycle"]))
    for i, sp in enumerate(kept_mol):
        sp["index"] = i
    for i, sp in enumerate(kept_if):
        sp["index"] = len(kept_mol) + i
    return {
        "molecules": kept_mol,
        "interfaces": kept_if,
        "removed_molecules": removed_mol,
        "removed_interfaces": removed_if,
        "stats": {
            "molecules_kept": len(kept_mol),
            "interfaces_kept": len(kept_if),
            "molecules_removed": len(removed_mol),
            "interfaces_removed": len(removed_if),
            "species_kept_total": len(kept_mol) + len(kept_if),
        },
    }


# ---------------------------------------------------------------------------
# Exact alignments
# ---------------------------------------------------------------------------


def shape_mask(shape: Sequence[int]) -> int:
    m = 0
    for off in shape:
        m |= 1 << off
    return m


def _place_anchor(center: int, residue: int, p: int) -> int:
    return center + ((residue - center) % p)


def compute_alignments(
    species: Dict,
    line: LineBackground,
    align_horizon: int,
    min_checks: int,
    margin: int,
) -> List[List[int]]:
    """All valid ``[temporal_phase_u, anchor_residue_a]`` placements."""
    p = line.p
    s = line.s
    q = species["q"]
    e = species["e"]
    shapes = species["shape_cycle"]
    horizon = max(align_horizon, q + min_checks + 4)
    valid: List[List[int]] = []
    key = species_canonical_key(species)
    for u in range(q):
        mask = shape_mask(shapes[u])
        for a in range(p):
            anchor = _place_anchor(line.center, a, p)
            if species["kind"] == "molecule":
                x = line.phase_row_int(0) ^ ((mask << anchor) & line.mask)
                rows = line.simulate(x, 0, 0, horizon)
                det = detect_rigid_line(
                    rows, line.n, p, s, q_max=max(q, 1), min_checks=min_checks,
                    margin=margin, t0_max=0,
                )
                if det is None or (det["q"], det["e"]) != (q, e):
                    continue
                sig = molecule_signature(rows, det, line, 0, margin)
            else:
                delta = int(species["charge"])
                x = line.two_phase_row(0, delta, anchor) ^ ((mask << anchor) & line.mask)
                rows = line.simulate(x, 0, delta, horizon)
                det = detect_rigid_line(
                    rows, line.n, p, s, q_max=max(q, 1), min_checks=min_checks,
                    margin=margin, t0_max=0,
                )
                if det is None or (det["q"], det["e"]) != (q, e):
                    continue
                sig = interface_signature(rows, det, line, delta, 0, margin)
            if sig is None:
                continue
            if species_canonical_key(sig) == key:
                valid.append([u, a])
    return valid


# ---------------------------------------------------------------------------
# Per-phase kinematics of a species (exact position step)
# ---------------------------------------------------------------------------


def compute_species_kinematics(species: Dict, line: LineBackground) -> Dict[int, Tuple[int, int]]:
    """Exact per-temporal-phase position step for an isolated species.

    Returns a dict mapping temporal phase index ``u`` to ``(next_u, delta)``
    where ``delta`` is the exact position shift of the species anchor/cut from
    phase ``u`` to phase ``u+1`` (for interfaces the anchor is the first cell
    differing from the left vacuum phase).  Derived directly from an isolated
    finite-line simulation and verified to sum to ``e`` over one period ``q``.
    """
    q = int(species["q"])
    e = int(species["e"])
    aligns = sorted(list(x) for x in species.get("alignments", []))
    if not aligns:
        raise ValueError(f"species {species['species_id']} has no alignment")
    u0, a0 = aligns[0]
    p = line.p
    s = line.s
    kind = species["kind"]
    mask = shape_mask(species["shape_cycle"][int(u0)])
    anchor = _place_anchor(line.center, int(a0), p)
    if kind == "molecule":
        x = line.phase_row_int(0) ^ ((mask << anchor) & line.mask)
        left_phase0, right_phase0 = 0, 0
    else:
        delta = int(species["charge"])
        x = line.two_phase_row(0, delta, anchor) ^ ((mask << anchor) & line.mask)
        left_phase0, right_phase0 = 0, delta
    rows = line.simulate(x, left_phase0, right_phase0, q + 1)
    positions: List[int] = []
    for t in range(q + 2):
        A = (left_phase0 + s * t) % p
        B = (right_phase0 + s * t) % p
        xrow = rows[t]
        if kind == "molecule":
            D = xrow ^ line.phase_row_int(A)
            support = [i for i in range(line.n) if (D >> i) & 1]
            if not support:
                raise ValueError("molecule kinematics lost support")
            positions.append(support[0])
        else:
            l, r = _line_content_bounds(xrow, line, A, B)
            positions.append(l)
    kin: Dict[int, Tuple[int, int]] = {}
    total = 0
    for t in range(q):
        u = (int(u0) + t) % q
        delta_pos = positions[t + 1] - positions[t]
        kin[u] = ((u + 1) % q, delta_pos)
        total += delta_pos
    if total != e:
        raise AssertionError(
            f"kinematics period shift mismatch for {species['species_id']}: {total} != {e}"
        )
    return kin


# ---------------------------------------------------------------------------
# Token layout on a finite line
# ---------------------------------------------------------------------------


def _next_with_residue(cursor: int, residue: int, p: int) -> int:
    return cursor + ((residue - cursor) % p)


def build_layout(
    line: LineBackground,
    tokens: Sequence[Dict],
    gap: int,
    margin: int,
) -> Dict:
    """Build an exact finite-line row for an ordered sequence of morphisms."""
    p = line.p
    n = line.n
    if not tokens:
        row = line.phase_row_int(0)
        return {
            "row": row, "total_charge": 0, "cuts": [], "placed": [],
            "phases": [0], "ok": True,
        }
    widths = [max(1, int(tok["species"]["width"])) for tok in tokens]
    span = sum(widths) + gap * max(0, len(tokens) - 1)
    cursor = line.center - span // 2
    cum_phase = 0
    phases: List[int] = [0]
    cuts: List[int] = []
    placed: List[Dict] = []
    defect_masks: List[Tuple[int, int]] = []
    for tok in tokens:
        species = tok["species"]
        if species["kind"] == "interface":
            if int(species["charge"]) % p == 0:
                raise ValueError("interface must have non-zero charge")
            res = (int(tok["a"]) + cum_phase) % p
            pos = _next_with_residue(cursor, res, p)
            mask = shape_mask(species["shape_cycle"][int(tok["u"])])
            defect_masks.append((pos, mask))
            cuts.append(pos)
            placed.append({
                "kind": "interface",
                "species_id": species["species_id"],
                "u": int(tok["u"]),
                "a": int(tok["a"]),
                "position": pos,
                "left_phase": cum_phase,
                "charge": int(species["charge"]),
                "width": int(species["width"]),
            })
            cum_phase = (cum_phase + int(species["charge"])) % p
            phases.append(cum_phase)
            cursor = pos + max(1, int(species["width"])) + gap
        else:
            res = (int(tok["a"]) + cum_phase) % p
            pos = _next_with_residue(cursor, res, p)
            mask = shape_mask(species["shape_cycle"][int(tok["u"])])
            defect_masks.append((pos, mask))
            placed.append({
                "kind": "molecule",
                "species_id": species["species_id"],
                "u": int(tok["u"]),
                "a": int(tok["a"]),
                "position": pos,
                "domain_phase": cum_phase,
                "width": int(species["width"]),
            })
            cursor = pos + max(1, int(species["width"])) + gap

    if cuts:
        cut_bounds = [0] + cuts + [n]
    else:
        cut_bounds = [0, n]
    # phases have length len(cuts)+1; cut_bounds has length len(cuts)+2
    if len(cut_bounds) != len(phases) + 1:
        raise AssertionError("layout cut/phase mismatch")
    base = line.piecewise_row(phases, cut_bounds)
    row = base
    ok = True
    for pos, mask in defect_masks:
        if pos < margin or pos + mask.bit_length() > n - margin:
            ok = False
        row ^= (mask << pos) & line.mask
    return {
        "row": row,
        "total_charge": cum_phase,
        "cuts": cuts,
        "placed": placed,
        "phases": phases,
        "ok": ok,
        "cut_bounds": cut_bounds,
    }


# ---------------------------------------------------------------------------
# Exact template parser for final rows (line and ring)
# ---------------------------------------------------------------------------


def _shape_set(shape: Sequence[int]) -> Set[int]:
    return set(int(x) for x in shape)


def template_table(species_list: Sequence[Dict]) -> List[Dict]:
    """Precompute unique per-shape template entries for the parser."""
    out: List[Dict] = []
    for si, sp in enumerate(species_list):
        seen_shapes: Set[Tuple[int, ...]] = set()
        for u, shape in enumerate(sp["shape_cycle"]):
            sh = tuple(int(x) for x in shape)
            if sh in seen_shapes:
                continue
            seen_shapes.add(sh)
            out.append({
                "species_index": si,
                "species_id": sp["species_id"],
                "kind": sp["kind"],
                "charge": int(sp["charge"]),
                "u": u,
                "shape": sh,
                "shape_set": _shape_set(sh),
                "width": (sh[-1] + 1) if sh else 0,
                "species_q": int(sp["q"]),
                "species_shape_cycle": tuple(tuple(int(x) for x in sh2) for sh2 in sp["shape_cycle"]),
            })
    return out


def prepare_templates(templates: Sequence[Dict], line: LineBackground) -> List[Dict]:
    """Precompute bit-segment expectations for fast exact template matching."""
    p = line.p
    out: List[Dict] = []
    for tpl in templates:
        if "expected" in tpl and "width_mask" in tpl:
            out.append(tpl)
            continue
        width = int(tpl["width"])
        sh_set = set(int(x) for x in tpl["shape"])
        entry = dict(tpl)
        entry["width"] = width
        entry["shape_set"] = sh_set
        entry["width_mask"] = (1 << width) - 1 if width > 0 else 0
        if width > 0:
            expected = {}
            for base_phi in range(p):
                rowphi = line.phase_ints[base_phi % p]
                per_mod = []
                for mmod in range(p):
                    seg = 0
                    for j in range(width):
                        b = (rowphi >> ((mmod + j) % p)) & 1
                        if j in sh_set:
                            b ^= 1
                        if b:
                            seg |= 1 << j
                    per_mod.append(seg)
                expected[base_phi] = per_mod
            entry["expected"] = expected
        out.append(entry)
    return out


def parse_row_tokens(
    row: int,
    line: LineBackground,
    left_phase: int,
    right_phase: int,
    templates: Sequence[Dict],
    margin: int,
    max_tokens: int = 6,
    max_parses: int = 16,
    max_nodes: int = 40000,
) -> Dict:
    """Exact minimum-token parse of a finite-line row as piecewise vacuum + templates.

    Uses iterative deepening on token count so that the returned parses are
    exactly the minimum-number-of-tokens explanations of the full row.  A token
    is ``(species_id, u, position)``.  The parser starts with vacuum phase
    ``left_phase``, requires an exact full-row explanation (no unexplained
    cells inside ``[margin, n-margin)`` and exact asymptotic phases in the
    boundary margins), and requires the final domain phase to equal
    ``right_phase``.
    """
    n = line.n
    p = line.p
    templates = prepare_templates(templates, line)
    for i in range(0, margin):
        if bit_at(row, i) != line.phase_bit(left_phase, i):
            return {"parses": [], "nodes": 0, "exhausted": False, "min_tokens": None}
    for i in range(n - margin, n):
        if bit_at(row, i) != line.phase_bit(right_phase, i):
            return {"parses": [], "nodes": 0, "exhausted": False, "min_tokens": None}

    nodes = 0
    exhausted = False
    limit = n - margin

    def search(depth_limit: int) -> Tuple[List[List[Tuple[str, int, int]]], bool]:
        nonlocal nodes, exhausted
        parses: List[List[Tuple[str, int, int]]] = []
        dead: Set[Tuple[int, int, int]] = set()

        def dfs(cursor: int, phi: int, depth: int, tokens: List[Tuple[str, int, int]]) -> None:
            nonlocal nodes, exhausted
            if exhausted or len(parses) >= max_parses:
                return
            nodes += 1
            if nodes > max_nodes:
                exhausted = True
                return
            state = (cursor, phi, depth)
            if state in dead:
                return
            m = cursor
            while m < limit and bit_at(row, m) == line.phase_bit(phi, m):
                m += 1
            if m >= limit:
                if phi == right_phase:
                    parses.append(list(tokens))
                else:
                    dead.add(state)
                return
            if depth >= depth_limit:
                dead.add(state)
                return
            for tpl in templates:
                width = tpl["width"]
                if m + width > limit:
                    continue
                if tpl["kind"] == "molecule":
                    if width > 0:
                        seg = (row >> m) & tpl["width_mask"]
                        if seg != tpl["expected"][phi % p][m % p]:
                            continue
                    tokens.append((tpl["species_id"], tpl["u"], m))
                    dfs(m + width, phi, depth + 1, tokens)
                    tokens.pop()
                else:
                    delta = tpl["charge"] % p
                    if delta == 0:
                        continue
                    phi2 = (phi + delta) % p
                    if width == 0:
                        if bit_at(row, m) != line.phase_bit(phi2, m):
                            continue
                        tokens.append((tpl["species_id"], tpl["u"], m))
                        dfs(m, phi2, depth + 1, tokens)
                        tokens.pop()
                    else:
                        seg = (row >> m) & tpl["width_mask"]
                        if seg != tpl["expected"][phi2 % p][m % p]:
                            continue
                        tokens.append((tpl["species_id"], tpl["u"], m))
                        dfs(m + width, phi2, depth + 1, tokens)
                        tokens.pop()
                if exhausted or len(parses) >= max_parses:
                    return
        dfs(margin, left_phase, 0, [])
        return parses, exhausted

    for d in range(0, max_tokens + 1):
        parses_d, ex = search(d)
        if parses_d:
            return {"parses": parses_d, "nodes": nodes, "exhausted": ex, "min_tokens": d}
        if ex:
            break
    return {"parses": [], "nodes": nodes, "exhausted": exhausted, "min_tokens": None}


def summarize_parses(parses: Sequence[Sequence[Tuple[str, int, int]]]) -> Dict:
    """Deduplicate parses by species multiset and classify ambiguity."""
    multisets: List[Tuple[str, ...]] = []
    for toks in parses:
        ms = tuple(sorted(t[0] for t in toks))
        if ms not in multisets:
            multisets.append(ms)
    multisets_sorted = sorted(multisets)
    return {
        "parse_count": len(parses),
        "distinct_multisets": [list(ms) for ms in multisets_sorted],
        "unique": len(multisets_sorted) == 1,
        "multiset": list(multisets_sorted[0]) if len(multisets_sorted) == 1 else None,
    }


# ---------------------------------------------------------------------------
# Pair-collision experiments
# ---------------------------------------------------------------------------


def enumerate_approaching_pairs(
    species: Sequence[Dict],
    alignment_policy: str = "canonical_first",
    max_experiments: int = 500,
) -> List[Dict]:
    """Deterministic approaching pair experiments in the lab frame.

    For each unordered pair of distinct species with strictly different reduced
    velocities, the faster species is placed on the left and the slower on the
    right (so they approach on the line).  Alignments are chosen by the declared
    policy: ``canonical_first`` uses the lexicographically first valid
    alignment of each species.  Explicit cap ``max_experiments``.
    """
    out: List[Dict] = []
    sp_sorted = sorted(species, key=lambda s: s["species_id"])
    for i in range(len(sp_sorted)):
        a = sp_sorted[i]
        va = Fraction(int(a["e"]), int(a["q"]))
        for j in range(i + 1, len(sp_sorted)):
            b = sp_sorted[j]
            vb = Fraction(int(b["e"]), int(b["q"]))
            if va == vb:
                continue
            left, right = (a, b) if va > vb else (b, a)
            al = sorted(list(x) for x in left.get("alignments", []))
            ar = sorted(list(x) for x in right.get("alignments", []))
            if not al or not ar:
                continue
            if alignment_policy == "canonical_first":
                pairs = [(al[0], ar[0])]
            elif alignment_policy == "first_two":
                pairs = [(x, y) for x in al[:2] for y in ar[:2]]
            elif alignment_policy == "all":
                pairs = [(x, y) for x in al for y in ar]
            else:
                raise ValueError(f"unknown alignment policy {alignment_policy!r}")
            for (la, ra) in pairs:
                if len(out) >= max_experiments:
                    return out
                out.append({
                    "left_species": left,
                    "right_species": right,
                    "left_alignment": la,
                    "right_alignment": ra,
                })
    return out


def run_pair_experiment(
    rule: int,
    background: Dict,
    left_species: Dict,
    right_species: Dict,
    left_alignment: Sequence[int],
    right_alignment: Sequence[int],
    caps: Dict,
    templates: Sequence[Dict],
    kinematics: Optional[Dict[str, Dict[int, Tuple[int, int]]]] = None,
) -> Dict:
    """One exact pair-collision experiment with multi-time consensus parsing."""
    n = caps["reaction_n"]
    center = caps["reaction_center"]
    margin = caps["reaction_margin"]
    gap = caps["reaction_gap"]
    T = caps["reaction_horizon"]
    window = int(caps.get("parse_time_window", 2))
    line = LineBackground(rule, background, n, center)
    p = line.p
    s = line.s
    tokens = [
        {
            "kind": left_species["kind"], "species": left_species,
            "u": int(left_alignment[0]), "a": int(left_alignment[1]),
        },
        {
            "kind": right_species["kind"], "species": right_species,
            "u": int(right_alignment[0]), "a": int(right_alignment[1]),
        },
    ]
    layout = build_layout(line, tokens, gap, margin)
    incoming = tuple(sorted([left_species["species_id"], right_species["species_id"]]))
    base = {
        "incoming_ids": list(incoming),
        "left_species_id": left_species["species_id"],
        "right_species_id": right_species["species_id"],
        "alignment_pair": [list(left_alignment), list(right_alignment)],
        "horizon": T,
        "line_n": n,
        "gap": gap,
    }
    if not layout.get("ok", False):
        return {
            **base,
            "layout_ok": False,
            "outcome_class": "foreign",
            "outgoing_ids": [],
            "layout_reason": "layout_out_of_margin",
            "initial_row_sha256": None,
            "final_row_sha256": None,
        }
    row0 = layout["row"]
    total_charge = layout["total_charge"]
    rows = line.simulate(row0, 0, total_charge, T + window)
    rowT = rows[T]
    left_T = (0 + s * T) % p
    right_T = (total_charge + s * T) % p
    # Boundary violation check at time T: any defect in the declared margins is
    # classified as foreign (the configuration left the certified interior).
    boundary_violation = False
    for i in range(0, margin):
        if bit_at(rowT, i) != line.phase_bit(left_T, i):
            boundary_violation = True
            break
    if not boundary_violation:
        for i in range(n - margin, n):
            if bit_at(rowT, i) != line.phase_bit(right_T, i):
                boundary_violation = True
                break
    if boundary_violation:
        return {
            **base,
            "layout_ok": True,
            "total_charge": total_charge,
            "outcome_class": "foreign",
            "outgoing_ids": [],
            "boundary_violation": True,
            "initial_row_sha256": sha256_text(int_to_word(row0, n)),
            "final_row_sha256": sha256_text(int_to_word(rowT, n)),
        }
    parses_by_time: List[List[List[Tuple[str, int, int]]]] = []
    nodes = 0
    exhausted = False
    for d in range(window + 1):
        t = T + d
        left_t = (0 + s * t) % p
        right_t = (total_charge + s * t) % p
        parsed = parse_row_tokens(
            rows[t], line, left_t, right_t, templates, margin,
            max_tokens=caps["parse_max_tokens"],
            max_parses=caps["parse_max_parses"],
            max_nodes=caps["parse_max_nodes"],
        )
        nodes += parsed["nodes"]
        exhausted = exhausted or parsed["exhausted"]
        parses_by_time.append(parsed["parses"])

    meta: Dict[str, Tuple[int, Tuple[Tuple[int, ...], ...]]] = {}
    for tpl in templates:
        sid = tpl["species_id"]
        if sid not in meta:
            meta[sid] = (int(tpl.get("species_q", 1)), tuple(tpl.get("species_shape_cycle", (tpl["shape"],))))

    def predict_options(sp_id: str, u_rep: int, pos: int, d: int) -> Set[Tuple[Tuple[int, ...], int]]:
        q, shape_cycle = meta[sp_id]
        shape0 = shape_cycle[u_rep % q]
        u_cands = [i for i, sh in enumerate(shape_cycle) if sh == shape0]
        out: Set[Tuple[Tuple[int, ...], int]] = set()
        for u in u_cands:
            uu, pp = u, int(pos)
            ok = True
            if kinematics is None or sp_id not in kinematics:
                out.add((shape0, pp))
                continue
            for _ in range(d):
                nu, delta = kinematics[sp_id][uu]
                uu, pp = nu, pp + delta
            out.add((shape_cycle[uu % q], pp))
        return out

    def tokens_compatible(toks0: Sequence[Tuple[str, int, int]],
                          toks1: Sequence[Tuple[str, int, int]], d: int) -> bool:
        # Group by species id; match each group by exact shape/position.
        by_sp0: Dict[str, List[Tuple[int, int]]] = {}
        by_sp1: Dict[str, List[Tuple[Tuple[int, ...], int]]] = {}
        for sp_id, u, pos in toks0:
            by_sp0.setdefault(sp_id, []).append((int(u), int(pos)))
        for sp_id, u, pos in toks1:
            q, shape_cycle = meta[sp_id]
            by_sp1.setdefault(sp_id, []).append((shape_cycle[int(u) % q], int(pos)))
        if set(by_sp0) != set(by_sp1):
            return False
        for sp_id, group0 in by_sp0.items():
            group1 = by_sp1[sp_id]
            if len(group0) != len(group1):
                return False
            options = [predict_options(sp_id, u, pos, d) for u, pos in group0]
            used = [False] * len(group1)

            def match(i: int) -> bool:
                if i == len(options):
                    return True
                for j, item in enumerate(group1):
                    if not used[j] and item in options[i]:
                        used[j] = True
                        if match(i + 1):
                            return True
                        used[j] = False
                return False

            if not match(0):
                return False
        return True

    consistent_multisets: Set[Tuple[str, ...]] = set()
    for toks in parses_by_time[0]:
        ok = True
        for d in range(1, window + 1):
            if not any(tokens_compatible(toks, other, d) for other in parses_by_time[d]):
                ok = False
                break
        if ok:
            consistent_multisets.add(tuple(sorted(t[0] for t in toks)))
    if len(consistent_multisets) == 1:
        out_ms = list(next(iter(consistent_multisets)))
        if tuple(out_ms) == tuple(incoming):
            oc = "pass_through"
        elif len(out_ms) == 0:
            oc = "annihilation"
        else:
            oc = "emergent_known"
        outgoing = out_ms
    else:
        if len(consistent_multisets) > 1:
            oc = "ambiguous"
        elif exhausted:
            oc = "unresolved_cap"
        else:
            oc = "unresolved"
        outgoing = []
    per_time_counts = [len(set(tuple(sorted(t[0] for t in toks)) for toks in pl)) for pl in parses_by_time]
    return {
        **base,
        "layout_ok": True,
        "total_charge": total_charge,
        "left_phase_T": left_T,
        "right_phase_T": right_T,
        "outcome_class": oc,
        "outgoing_ids": outgoing,
        "consistent_multisets": [list(x) for x in sorted(consistent_multisets)],
        "per_time_multiset_counts": per_time_counts,
        "parse_nodes": nodes,
        "parse_exhausted": exhausted,
        "initial_row_sha256": sha256_text(int_to_word(row0, n)),
        "final_row_sha256": sha256_text(int_to_word(rowT, n)),
        "spacetime_sha256": sha256_text("|".join(int_to_word(r, n) for r in rows)),
    }


# ---------------------------------------------------------------------------
# Algebraic organizations over a finite reaction network
# ---------------------------------------------------------------------------


def organization_analysis(
    species_ids: Sequence[str],
    reactions: Sequence[Dict],
    max_closed_sets: int = 50000,
) -> Dict:
    """Exact fixed-point organization analysis.

    A reaction is a dict with ``reactants`` (list of species ids) and
    ``products`` (list of species ids).  Pass-through reactions (equal
    multiset) and unresolved/foreign outcomes are excluded by the caller.

    Define the production operator ``Prod(X)`` as the union of products of all
    reactions whose reactants are a subset of ``X``.  A nonempty
    *organization* in the resolved closed-world network satisfies
    ``Prod(O) = O``: ``Prod(O) <= O`` is algebraic closure and ``O <= Prod(O)``
    is self-sustenance (every member is produced by an internal reaction).

    The code computes the greatest fixed point by descending iteration from the
    full vocabulary, then enumerates all closed sets (``Prod(X) <= X``) inside
    that greatest fixed point by Ganter's NextClosure and filters ``Prod(X)=X``.
    Explicit cap ``max_closed_sets``; if hit, ``capped=true`` is reported.
    """
    V = sorted(set(species_ids))
    idx = {s: i for i, s in enumerate(V)}
    reaction_masks: Set[Tuple[int, int]] = set()
    for r in reactions:
        inc = r["reactants"]
        out = r["products"]
        if not inc:
            continue
        a = 0
        for s in inc:
            if s in idx:
                a |= 1 << idx[s]
        b = 0
        for s in out:
            if s in idx:
                b |= 1 << idx[s]
        reaction_masks.add((a, b))
    masks = sorted(reaction_masks)

    def prod_mask(x: int) -> int:
        y = 0
        for a, b in masks:
            if (a & ~x) == 0:
                y |= b
        return y

    full = (1 << len(V)) - 1
    G = full
    descending_iterations = []
    while True:
        Y = prod_mask(G)
        descending_iterations.append(bin(G).count("1"))
        if Y == G:
            break
        G = Y
    g_count = bin(G).count("1")

    # Restrict masks to the greatest fixed point G.
    sub_masks = sorted({(a, b) for a, b in masks if (a & ~G) == 0 and (b & ~G) == 0})

    def prod_g(x: int) -> int:
        y = 0
        for a, b in sub_masks:
            if (a & ~x) == 0:
                y |= b
        return y

    def closure_g(x: int) -> int:
        while True:
            y = x | prod_g(x)
            if y == x:
                return x
            x = y

    active_indices = [i for i in range(len(V)) if (G >> i) & 1]
    # NextClosure uses a dense reindexing of G.
    dense_idx = {orig: k for k, orig in enumerate(active_indices)}
    n_dense = len(active_indices)
    dense_masks: Set[Tuple[int, int]] = set()
    for a, b in sub_masks:
        da = 0
        db = 0
        for orig, k in dense_idx.items():
            if (a >> orig) & 1:
                da |= 1 << k
            if (b >> orig) & 1:
                db |= 1 << k
        dense_masks.add((da, db))
    dense_masks_l = sorted(dense_masks)

    def prod_dense(x: int) -> int:
        y = 0
        for a, b in dense_masks_l:
            if (a & ~x) == 0:
                y |= b
        return y

    def closure_dense(x: int) -> int:
        while True:
            y = x | prod_dense(x)
            if y == x:
                return x
            x = y

    def next_closure(A: int) -> Optional[int]:
        for i in range(n_dense - 1, -1, -1):
            if (A >> i) & 1:
                continue
            B = closure_dense((A & ((1 << i) - 1)) | (1 << i))
            if (B & ((1 << i) - 1)) == (A & ((1 << i) - 1)):
                return B
        return None

    closed_count = 0
    capped = False
    organizations: List[int] = []
    A = closure_dense(0)
    while True:
        closed_count += 1
        if A != 0 and prod_dense(A) == A:
            organizations.append(A)
        if closed_count >= max_closed_sets:
            capped = True
            break
        A = next_closure(A)
        if A is None:
            break

    dense_to_id = [V[orig] for orig in active_indices]
    org_ids = []
    for mask in organizations:
        ids = sorted(dense_to_id[k] for k in range(n_dense) if (mask >> k) & 1)
        org_ids.append(ids)
    org_ids.sort(key=lambda x: (len(x), x))

    # Reaction counts on the greatest fixed point and on each organization.
    def sub_reactions(fixed_ids: Sequence[str]) -> List[Dict]:
        S = set(fixed_ids)
        return [r for r in reactions if set(r["reactants"]) <= S and set(r["products"]) <= S]

    greatest_ids = sorted(V[i] for i in range(len(V)) if (G >> i) & 1)

    minimal_cores = []
    for org in org_ids:
        if not any(set(m) < set(org) for m in minimal_cores):
            # only keep minimal by inclusion
            minimal_cores = [m for m in minimal_cores if not set(org) < set(m)]
            minimal_cores.append(org)
    minimal_cores.sort(key=lambda x: (len(x), x))

    return {
        "vocabulary_size": len(V),
        "reaction_masks": len(masks),
        "descending_iteration_sizes": descending_iterations,
        "greatest_fixed_point_size": g_count,
        "greatest_fixed_point_ids": greatest_ids,
        "closed_sets_enumerated": closed_count,
        "closed_enumeration_capped": capped,
        "organization_count": len(org_ids),
        "organizations": [
            {
                "id": f"org{k:02d}",
                "size": len(ids),
                "species_ids": ids,
                "internal_resolved_reactive_reactions": len(sub_reactions(ids)),
            }
            for k, ids in enumerate(org_ids)
        ],
        "minimal_cores": [
            {
                "id": f"core{k:02d}",
                "size": len(ids),
                "species_ids": ids,
                "internal_resolved_reactive_reactions": len(sub_reactions(ids)),
            }
            for k, ids in enumerate(minimal_cores)
        ],
    }


def dense_idx_inv(k: int, active_indices: Sequence[int]) -> int:
    return active_indices[k]


# ---------------------------------------------------------------------------
# Ring helpers and realization search
# ---------------------------------------------------------------------------


def ring_background_row(rule: int, background: Dict, N: int, phase: int = 0) -> int:
    """Periodic background row on a ring of size N (N must be a multiple of p)."""
    line = LineBackground(rule, background, N, N // 2)
    return line.phase_row_int(phase)


def build_ring_layout(
    rule: int,
    background: Dict,
    tokens: Sequence[Dict],
    N: int,
) -> Dict:
    """Build a ring row from a cyclically composable sequence of morphisms.

    Interface charges must sum to 0 mod p.  Tokens are placed at declared
    positions provided in each token's ``position`` field (or evenly if absent).
    """
    p = background["p"]
    line = LineBackground(rule, background, N, N // 2)
    total_charge = 0
    for tok in tokens:
        if tok["species"]["kind"] == "interface":
            total_charge = (total_charge + int(tok["species"]["charge"])) % p
    if total_charge % p != 0:
        return {"ok": False, "reason": "ring_total_charge_nonzero", "total_charge": total_charge}
    # Sort tokens by position.
    ordered = sorted(tokens, key=lambda t: t["position"])
    cuts = [int(t["position"]) for t in ordered if t["species"]["kind"] == "interface"]
    if not cuts:
        base = line.phase_row_int(0)
    else:
        # Ring phase at cell 0 is 0 by convention; cuts must all be in [0, N).
        # Build cyclic domains: start at cell 0 with phase 0, then apply
        # interfaces in order; the final cumulative phase must return to 0.
        phases = [0]
        cut_bounds = [0] + cuts + [N]
        cum = 0
        for tok in ordered:
            if tok["species"]["kind"] == "interface":
                cum = (cum + int(tok["species"]["charge"])) % p
                phases.append(cum)
        if len(cut_bounds) != len(phases) + 1 or cum != 0:
            return {"ok": False, "reason": "ring_phase_chain_mismatch", "total_charge": total_charge}
        base = line.piecewise_row(phases, cut_bounds)
    row = base
    placed = []
    for tok in ordered:
        species = tok["species"]
        pos = int(tok["position"])
        shape = species["shape_cycle"][int(tok["u"])]
        mask = shape_mask(shape)
        # XOR with wrapping.
        for off in shape:
            i = (pos + off) % N
            row ^= (1 << i)
        placed.append({
            "species_id": species["species_id"],
            "kind": species["kind"],
            "u": int(tok["u"]),
            "position": pos,
            "charge": int(species["charge"]),
        })
    return {
        "ok": True,
        "row": row,
        "total_charge": total_charge,
        "cuts": cuts,
        "placed": placed,
    }


def build_ring_cycle_row(
    rule: int,
    background: Dict,
    ordered_tokens: Sequence[Dict],
    N: int,
    start_gap: int = 8,
    gap: int = 24,
) -> Dict:
    """Build a ring row from an ordered sequence of morphism tokens.

    Each token is a dict with ``kind``, ``species``, ``u`` and ``a``.  Tokens
    are placed left-to-right at increasing positions; interface positions are
    chosen to satisfy the exact alignment residue ``a + cumulative_phase mod p``.
    Interface charges must sum to 0 mod p.  Declared gaps are explicit
    parameters and the layout fails if it overflows the ring.
    """
    p = background["p"]
    if not ordered_tokens:
        line = LineBackground(rule, background, N, N // 2)
        return {"ok": True, "row": line.phase_row_int(0), "cuts": [], "placed": [], "total_charge": 0}
    line = LineBackground(rule, background, N, N // 2)
    cursor = int(start_gap)
    cum = 0
    cuts: List[int] = []
    placed: List[Dict] = []
    defect_masks: List[Tuple[int, int]] = []
    for tok in ordered_tokens:
        sp = tok["species"]
        kind = sp["kind"]
        res = (int(tok["a"]) + cum) % p
        pos = cursor + ((res - cursor) % p)
        width = int(sp["width"])
        if pos + width >= N:
            return {"ok": False, "reason": "overflow", "placed": placed}
        mask = shape_mask(sp["shape_cycle"][int(tok["u"])])
        defect_masks.append((pos, mask))
        if kind == "interface":
            if int(sp["charge"]) % p == 0:
                return {"ok": False, "reason": "zero_charge_interface"}
            cuts.append(pos)
            placed.append({
                "species_id": sp["species_id"], "kind": kind, "u": int(tok["u"]),
                "a": int(tok["a"]), "position": pos, "left_phase": cum,
                "charge": int(sp["charge"]), "width": width,
            })
            cum = (cum + int(sp["charge"])) % p
            cursor = pos + max(1, width) + int(gap)
        else:
            placed.append({
                "species_id": sp["species_id"], "kind": kind, "u": int(tok["u"]),
                "a": int(tok["a"]), "position": pos, "domain_phase": cum, "width": width,
            })
            cursor = pos + max(1, width) + int(gap)
    if cum % p != 0:
        return {"ok": False, "reason": "ring_total_charge_nonzero", "total_charge": cum}
    # Build phase domains from ordered cuts (they are increasing by construction).
    phases = [0]
    cum2 = 0
    for tok in ordered_tokens:
        if tok["species"]["kind"] == "interface":
            cum2 = (cum2 + int(tok["species"]["charge"])) % p
            phases.append(cum2)
    cut_bounds = [0] + sorted(cuts) + [N]
    if len(cut_bounds) != len(phases) + 1:
        return {"ok": False, "reason": "phase_chain_mismatch"}
    row = line.piecewise_row(phases, cut_bounds)
    for pos, mask in defect_masks:
        row ^= (mask << pos) & line.mask
    return {
        "ok": True,
        "row": row,
        "cuts": sorted(cuts),
        "placed": placed,
        "total_charge": cum,
    }


def rotate_row_bits(x: int, i: int, N: int) -> int:
    """Cyclic right rotation: new bit j = old bit (j + i) mod N."""
    i %= N
    if i == 0:
        return x
    mask = (1 << N) - 1
    return ((x >> i) | ((x & ((1 << i) - 1)) << (N - i))) & mask


def parse_ring_row(
    row: int,
    rule: int,
    background: Dict,
    N: int,
    templates: Sequence[Dict],
    max_tokens: int = 6,
    max_parses: int = 16,
    max_nodes: int = 40000,
    vacuum_cut_pad: int = 12,
) -> Dict:
    """Exact cyclic parse of a ring row by cutting inside a vacuum stretch.

    Tries each rotation ``i`` and phase ``phi`` for which the cut is followed by
    at least ``vacuum_cut_pad`` cells exactly equal to the phase-``phi``
    background, then applies the exact minimum-token line parser on the rotated
    N-bit row with equal start/end phase ``phi_new``.  This is exact whenever a
    vacuum stretch of length >= ``vacuum_cut_pad`` exists; otherwise returns
    ``exhausted=True`` with no parses (declared obstruction).
    """
    p = background["p"]
    n = N
    line = LineBackground(rule, background, n, n // 2)
    for i in range(N):
        rot = rotate_row_bits(row, i, N)
        for phi_new in range(p):
            ok = True
            for j in range(min(vacuum_cut_pad, N)):
                if bit_at(rot, j) != line.phase_bit(phi_new, j):
                    ok = False
                    break
            if not ok:
                continue
            parsed = parse_row_tokens(
                rot, line, phi_new, phi_new, templates, 0,
                max_tokens=max_tokens, max_parses=max_parses, max_nodes=max_nodes,
            )
            if parsed["parses"]:
                summ = summarize_parses(parsed["parses"])
                return {
                    "cut_position": i,
                    "cut_phase": phi_new,
                    "distinct_multisets": summ["distinct_multisets"],
                    "unique": summ["unique"],
                    "multiset": summ["multiset"],
                    "parse_count": summ["parse_count"],
                    "nodes": parsed["nodes"],
                    "exhausted": parsed["exhausted"],
                }
    return {
        "cut_position": None,
        "cut_phase": None,
        "distinct_multisets": [],
        "unique": False,
        "multiset": None,
        "parse_count": 0,
        "nodes": 0,
        "exhausted": True,
    }
