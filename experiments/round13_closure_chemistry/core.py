"""Round-13 lane A3 (closure-chemistry): exact core primitives.

This module implements the deterministic, rule-only part of the lane:

* elementary cellular-automaton (ECA) primitives on bit rows and finite rings;
* bounded rule-derived pure-shift vacuum/background enumeration and selection;
* exact finite-line simulation with vacuum phase boundary conditions;
* discovery and canonicalisation of rigid vacuum-phase morphisms
  (``0 -> 0`` localised molecules and ``0 -> delta`` domain interfaces);
* exact placement alignments for both species kinds.

Conventions (mandatory in this lane):

* rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``;
* cell ``i`` is bit ``i`` of a Python integer, cell 0 is leftmost;
* ring neighbours are ``i-1, i+1 mod N``;
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for ``s > 0``);
* a pure-shift vacuum is a primitive word ``w`` of minimal spatial period ``p``
  with ``F_R(w) = shift_s(w)``; its phase ``r in Z_p`` is the periodic word
  ``phase_r[i] = w[(i - r) mod p]`` and ``F_R(phase_r) = phase_{r+s mod p}``;
* a finite line with vacuum phases ``(A, B)`` uses the exact infinite-line
  asymptotic fields as boundary values (padding): left neighbour of cell 0 is
  ``phase_{A+s*t}[-1]`` and right neighbour of cell ``N-1`` is
  ``phase_{B+s*t}[N]`` at time ``t``.

All arithmetic in this module is exact integer / boolean arithmetic.  Every
search carries explicit finite caps; bounded results never imply asymptotic
claims.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def reduced_velocity(e: int, q: int) -> Dict[str, object]:
    g = math.gcd(abs(e), q)
    num = e // g
    den = q // g
    return {"numerator": num, "denominator": den, "string": f"{num}/{den}"}


# ---------------------------------------------------------------------------
# Exact local rule and bit-row primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not (0 <= rule <= 255):
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    for bit in (left, center, right):
        if bit not in (0, 1):
            raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def _apply_rule_masks(left: int, center: int, right: int, rule: int, mask: int) -> int:
    """Apply radius-one rule ``rule`` to three bit-mask rows."""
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
    """Exact periodic ring update of an ``n``-bit row."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def line_step(x: int, left_pad_bit: int, right_pad_bit: int, rule: int, n: int) -> int:
    """Exact update of an ``n``-cell open line with vacuum-padded neighbours."""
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


def shift_int_card(x: int, e: int, n: int) -> int:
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
    """Minimal spatial period of the ``p``-bit word ``x`` (a divisor of ``p``)."""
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
    """Lexicographically smallest cyclic rotation of a ``p``-bit word."""
    best_int = x
    best_word = int_to_word(x, p)
    for s in range(1, p):
        r = rotate_int(x, s, p)
        w = int_to_word(r, p)
        if w < best_word:
            best_int, best_word = r, w
    return best_int, best_word


def first_set_bit(x: int) -> int:
    return (x & -x).bit_length() - 1


# ---------------------------------------------------------------------------
# Background (vacuum) enumeration and selection
# ---------------------------------------------------------------------------


def enumerate_pure_shift_backgrounds(rule: int, p_max: int) -> List[Dict]:
    """Exact bounded census of pure-shift vacuum classes with minimal period <= p_max.

    A class is the shift orbit of a primitive word ``w`` of minimal spatial
    period ``p`` satisfying ``F_R(w) = shift_s(w)``.  Representatives are the
    lexicographically smallest word in the orbit; ``s`` is invariant over the
    orbit because ``F_R`` commutes with shifts.
    """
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


def select_background(rule: int, p_max: int) -> Dict:
    """Rule-only deterministic vacuum selection.

    Declared criterion: among pure-shift vacuum classes with minimal period
    ``p <= p_max`` choose the maximal minimal period ``p``; tie-break maximal
    temporal period ``L``; tie-break lexicographically smallest word.  No word
    or shift is hardcoded.  ``rule == 110`` with ``p_max == 14`` recovers the
    14-cell ether ``00010011011111`` (``s=10``, ``L=7``).
    """
    candidates = enumerate_pure_shift_backgrounds(rule, p_max)
    if not candidates:
        raise ValueError(f"no pure-shift vacuum at p_max={p_max} for rule {rule}")
    max_p = max(c["p"] for c in candidates)
    top = [c for c in candidates if c["p"] == max_p]
    max_L = max(c["L"] for c in top)
    top = [c for c in top if c["L"] == max_L]
    top.sort(key=lambda c: c["word"])
    chosen = dict(top[0])
    p = chosen["p"]
    chosen["phase_ints"] = tuple(
        rotate_int(chosen["word_int"], r, p) for r in range(p)
    )
    chosen["pure_shift_classes_within_p_max"] = len(candidates)
    chosen["candidate_summary"] = [
        {"p": c["p"], "word": c["word"], "s": c["s"], "L": c["L"]} for c in candidates
    ]
    return chosen


# ---------------------------------------------------------------------------
# Finite line with exact vacuum boundary conditions
# ---------------------------------------------------------------------------


class LineBackground:
    """Exact finite-line simulator with vacuum-phase boundary conditions."""

    def __init__(self, rule: int, background: Dict, n: int, center: int):
        self.rule = int(rule)
        self.background = background
        self.p = background["p"]
        self.s = background["s"]
        self.phase_ints = background["phase_ints"]
        self.n = n
        self.center = center
        self.mask = (1 << n) - 1

    def phase_bit(self, phase: int, i: int) -> int:
        """Bit of absolute phase ``phase`` at integer cell index ``i`` (periodic)."""
        return (self.phase_ints[phase % self.p] >> (i % self.p)) & 1

    def phase_row_int(self, phase: int) -> int:
        row = 0
        pi = self.phase_ints[phase % self.p]
        for i in range(self.n):
            if (pi >> (i % self.p)) & 1:
                row |= 1 << i
        return row

    def piecewise_row(self, phases: Sequence[int], cuts: Sequence[int]) -> int:
        """Row equal to phase ``phases[j]`` on ``[cuts[j], cuts[j+1])``.

        ``cuts`` has length ``len(phases)+1`` with ``cuts[0] <= ... <= cuts[-1]``
        and ``cuts[0] <= 0``, ``cuts[-1] >= n`` (or exactly [0, n]).
        """
        row = 0
        for j, phase in enumerate(phases):
            lo = max(0, cuts[j])
            hi = min(self.n, cuts[j + 1])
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
        """Return rows at times ``0..T`` with exact phase boundary padding."""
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

    def interior_mask(self, margin: int) -> int:
        width = self.n - 2 * margin
        if width <= 0:
            raise ValueError("margin too large for line length")
        return ((1 << width) - 1) << margin

    def background_int(self, phase: int) -> int:
        return self.phase_row_int(phase % self.p)


# ---------------------------------------------------------------------------
# Rigid-morphism detection and canonical signatures
# ---------------------------------------------------------------------------


def shift_targets(q: int, s: int, p: int) -> List[int]:
    """Causal shifts ``e`` with ``|e| <= q`` and ``e = s*q (mod p)``."""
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
    t0_min: int = 0,
) -> Optional[Dict]:
    """Find the smallest rigid translation ``(q, e)`` on the interior of rows.

    A morphism is declared rigid from time ``t0`` if there exist ``q >= 1``,
    ``|e| <= q`` with ``e = s*q (mod p)`` and ``rows[t+q][i] = rows[t][i-e]``
    for all ``t in [t0, T-q]`` and all interior cells ``i``.  The residue
    condition is necessary for any rigid object on a minimal-period pure-shift
    vacuum (XOR argument: ``X = B xor D`` and ``D_{t+q} = shift_e D_t`` imply
    ``shift_{s q} B = shift_e B``).
    """
    T = len(rows) - 1
    inner = ((1 << (n - 2 * margin)) - 1) << margin
    for t0 in range(max(0, t0_min), min(t0_max, T) + 1):
        for q in range(1, q_max + 1):
            checks = T - t0 - q + 1
            if checks < min_checks:
                break
            for e in shift_targets(q, s, p):
                ok = True
                for t in range(t0, T - q + 1):
                    if ((rows[t + q] ^ shift_int_card(rows[t], e, n)) & inner) != 0:
                        ok = False
                        break
                if ok:
                    return {"q": q, "e": e, "t0": t0, "checks": checks}
    return None


def canonical_cyclic_rotation(cycle: Sequence[Tuple[int, ...]]) -> Tuple[Tuple[int, ...], ...]:
    """Lexicographically smallest cyclic rotation of a list of shape tuples."""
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
    """Extract a canonical molecule (``0 -> 0``) signature from a rigid line.

    The defect is taken relative to the absolute vacuum phase at each time,
    ``B_t = phase_{left_phase0 + s*t}``, and per-phase supports are normalised
    to their smallest occupied cell.  Empty support at any phase means the
    object is the bare vacuum and is rejected.
    """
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
    """First mismatch from left phase and last mismatch from right phase."""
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
    """Extract a canonical interface (``0 -> delta``) signature from a rigid line.

    At each phase the interface cut ``l`` is the first cell that differs from
    the left vacuum phase; the interface defect support is the set of cells
    ``i >= l`` up to the last cell differing from the right phase whose bit
    differs from the right vacuum phase.  Supports are recorded relative to the
    cut ``l`` (anchor 0).  Empty support at all phases is a sharp interface.
    """
    q = det["q"]
    e = det["e"]
    t0 = det["t0"]
    n = line.n
    p = line.p
    s = line.s
    if delta % p == 0:
        return None
    shapes: List[Tuple[int, ...]] = []
    sizes: List[int] = []
    for u in range(q):
        t = t0 + u
        A = (left_phase0 + s * t) % p
        B = (delta + A) % p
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
# Elementary species discovery (bounded seed enumeration)
# ---------------------------------------------------------------------------


def _skip_vacuous_pattern(line: LineBackground, phase: int, start: int, L: int, pat: int) -> bool:
    """True if a seed pattern leaves the window equal to the local vacuum."""
    for j in range(L):
        if ((pat >> j) & 1) != line.phase_bit(phase, start + j):
            return False
    return True


def discover_elementary_species(
    rule: int,
    background: Dict,
    caps: Dict,
) -> Dict:
    """Bounded rule-only seed discovery of elementary morphisms.

    Molecule seeds: a contiguous window of length ``1..seed_len_max`` at every
    background phase residue on a finite line with phase-0 vacuum on both
    sides, all bit patterns except the local vacuum pattern.

    Interface seeds: for each relative charge ``delta in 1..p-1`` and each cut
    residue, the piecewise vacuum ``phase_0 | phase_delta`` is perturbed by all
    bit patterns of length ``0..iface_len_max`` starting at the cut (length 0
    is the sharp interface).

    A seed is accepted when exact line evolution is rigid with the declared
    caps; the canonical signature is extracted and deduplicated.
    """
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
    phase_ints = line.phase_ints

    molecules: Dict[Tuple, Dict] = {}
    interfaces: Dict[Tuple, Dict] = {}
    checks = 0
    sims = 0

    base0 = line.phase_row_int(0)
    # Molecule seeds (delta = 0)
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
                    molecules[key] = {
                        **sig,
                        "rule": rule,
                        "background": {
                            "p": p,
                            "word": background["word"],
                            "s": s,
                            "L": background["L"],
                        },
                        "seed": {"L": L, "residue": residue, "pattern": pat},
                    }

    # Interface seeds (delta = 1..p-1)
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
                        interfaces[key] = {
                            **sig,
                            "rule": rule,
                            "background": {
                                "p": p,
                                "word": background["word"],
                                "s": s,
                                "L": background["L"],
                            },
                            "seed": {"delta": delta, "residue": residue, "L": L, "pattern": pat},
                        }

    return {
        "background": background,
        "line": line,
        "molecules": list(molecules.values()),
        "interfaces": list(interfaces.values()),
        "stats": {
            "line_seed_simulations": sims,
            "rigid_checks": checks,
            "molecules": len(molecules),
            "interfaces": len(interfaces),
        },
    }


# ---------------------------------------------------------------------------
# Exact alignments (valid placements for morphism species)
# ---------------------------------------------------------------------------


def shape_mask(shape: Sequence[int]) -> int:
    m = 0
    for off in shape:
        m |= 1 << off
    return m


def _place_anchor(center: int, residue: int, p: int) -> int:
    return center + ((residue - center) % p)


def compute_molecule_alignments(
    species: Dict, line: LineBackground, align_horizon: int, min_checks: int, margin: int
) -> List[List[int]]:
    """All valid ``[temporal_phase_u, anchor_residue_a]`` placements."""
    p = line.p
    s = line.s
    q = species["q"]
    e = species["e"]
    shapes = species["shape_cycle"]
    horizon = max(align_horizon, q + min_checks + 4)
    base0 = line.phase_row_int(0)
    valid: List[List[int]] = []
    key = (q, e, tuple(tuple(sh) for sh in shapes))
    for u in range(q):
        mask = shape_mask(shapes[u])
        for a in range(p):
            anchor = _place_anchor(line.center, a, p)
            x = base0 ^ ((mask << anchor) & line.mask)
            rows = line.simulate(x, 0, 0, horizon)
            det = detect_rigid_line(rows, line.n, p, s, q_max=max(q, 1), min_checks=min_checks, margin=margin, t0_max=0)
            if det is None or (det["q"], det["e"]) != (q, e):
                continue
            sig = molecule_signature(rows, det, line, 0, margin)
            if sig is None:
                continue
            if (sig["q"], sig["e"], tuple(tuple(sh) for sh in sig["shape_cycle"])) == key:
                valid.append([u, a])
    return valid


def compute_interface_alignments(
    species: Dict, line: LineBackground, align_horizon: int, min_checks: int, margin: int
) -> List[List[int]]:
    """All valid ``[temporal_phase_u, cut_residue_a]`` placements."""
    p = line.p
    s = line.s
    q = species["q"]
    e = species["e"]
    delta = species["charge"]
    shapes = species["shape_cycle"]
    horizon = max(align_horizon, q + min_checks + 4)
    valid: List[List[int]] = []
    key = (delta, q, e, tuple(tuple(sh) for sh in shapes))
    for u in range(q):
        mask = shape_mask(shapes[u])
        for a in range(p):
            cut = _place_anchor(line.center, a, p)
            x = line.two_phase_row(0, delta, cut) ^ ((mask << cut) & line.mask)
            rows = line.simulate(x, 0, delta, horizon)
            det = detect_rigid_line(rows, line.n, p, s, q_max=max(q, 1), min_checks=min_checks, margin=margin, t0_max=0)
            if det is None or (det["q"], det["e"]) != (q, e):
                continue
            sig = interface_signature(rows, det, line, delta, 0, margin)
            if sig is None:
                continue
            if (
                sig["charge"],
                sig["q"],
                sig["e"],
                tuple(tuple(sh) for sh in sig["shape_cycle"]),
            ) == key:
                valid.append([u, a])
    return valid


# ---------------------------------------------------------------------------
# Canonical IDs and species registry helpers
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


def register_species(
    registry: Dict[Tuple, Dict],
    rule: int,
    background: Dict,
    species: Dict,
) -> Dict:
    """Insert a species signature into ``registry`` keyed by canonical key."""
    key = species_canonical_key(species)
    if key in registry:
        return registry[key]
    entry = dict(species)
    entry["rule"] = rule
    entry["background"] = {
        "p": background["p"],
        "word": background["word"],
        "s": background["s"],
        "L": background["L"],
    }
    entry["reduced_velocity"] = reduced_velocity(int(entry["e"]), int(entry["q"]))
    entry["signature_string"] = species_signature_string(rule, background, entry)
    entry["signature_sha256"] = sha256_text(entry["signature_string"])
    entry["canonical_id"] = species_canonical_id(rule, background, entry)
    entry["alignments"] = []
    registry[key] = entry
    return entry
