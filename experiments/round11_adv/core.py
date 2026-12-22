"""Independent exact primitives for the Round-11 adversarial lane.

No target-lane module is imported.  Target artifacts are read as JSON data
only; every evolution, hash, linear-algebra and certificate check here is
implemented from the canonical Round-11 conventions.

Conventions (ROUND11_BRIEF.md):
- ECA rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
- Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost (LSB-first
  integer encoding); synchronous radius-one update with neighbours
  ``(i-1) mod n`` and ``(i+1) mod n``.
- Shift: ``shift_s(x)[i] = x[(i - s) mod n]`` (pattern moves right for s>0).
- Open blocks: zero padding outside; infinite line uses sufficiently large
  finite zero padding for the declared horizon.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]

TARGET_LANE_RESULTS = {
    "vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
    "object_discovery": "experiments/round11_object_discovery/data/results.json",
    "rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "collisions": "experiments/round11_collisions/data/results.json",
    "intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
    "conserved": "experiments/round11_conserved/data/results.json",
    "simulator": "experiments/round11_simulator/data/results.json",
    "rule110_long": "experiments/round11_rule110_long/data/results.json",
    "bench": "experiments/round11_bench/data/results.json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def eca_rule_output(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def int_to_word_cell_order(x: int, n: int) -> str:
    """Cell-order bitstring x[0] x[1] ... x[n-1] (cell i is bit i)."""
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def word_to_int_cell_order(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
        elif ch != "0":
            raise ValueError(f"non-binary character {ch!r}")
    return x


def tile_word_int(word: str, n: int) -> int:
    """Tile ``word`` periodically across an n-cell ring (cell 0 leftmost)."""
    p = len(word)
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def shift_cells_int(x: int, shift: int, n: int) -> int:
    """Return ``shift_s(x)[i] = x[(i - s) mod n]`` (right shift for s>0)."""
    mask = (1 << n) - 1
    s = shift % n
    if s == 0:
        return x & mask
    return ((x << s) | (x >> (n - s))) & mask


def ring_step_int(x: int, n: int, rule: int) -> int:
    """One synchronous radius-one step of ``rule`` on an n-cell ring."""
    mask = (1 << n) - 1
    x &= mask
    left = ((x << 1) | (x >> (n - 1))) & mask if n > 1 else x
    right = ((x >> 1) | ((x & 1) << (n - 1))) if n > 1 else x
    if rule == 110:
        # truth-table equivalent: bits 1,2,3,5,6 set
        return (((~left) & x) | ((~x) & right) | (left & x & (~right))) & mask
    if rule == 54:
        return (((~x) & (right | left)) | ((~left) & x & (~right))) & mask
    if rule == 184:
        return ((left & (~x)) | (x & right)) & mask
    if rule == 90:
        return (left ^ right) & mask
    if rule == 102:
        return (x ^ right) & mask
    if rule == 170:
        return right & mask
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            l = (idx >> 2) & 1
            c = (idx >> 1) & 1
            h = idx & 1
            term = (left if l else ~left) & (x if c else ~x) & (right if h else ~right)
            out |= term & mask
    return out & mask


def open_step_int(x: int, n: int, rule: int) -> int:
    """One step on an open block of n cells with zero padding outside."""
    mask = (1 << n) - 1
    x &= mask
    left = (x << 1) & mask
    right = x >> 1
    if rule == 110:
        return (((~left) & x) | ((~x) & right) | (left & x & (~right))) & mask
    if rule == 54:
        return (((~x) & (right | left)) | ((~left) & x & (~right))) & mask
    if rule == 184:
        return ((left & (~x)) | (x & right)) & mask
    if rule == 90:
        return (left ^ right) & mask
    if rule == 102:
        return (x ^ right) & mask
    if rule == 170:
        return right & mask
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            l = (idx >> 2) & 1
            c = (idx >> 1) & 1
            h = idx & 1
            term = (left if l else ~left) & (x if c else ~x) & (right if h else ~right)
            out |= term & mask
    return out & mask


def offsets_from_bits(x: int) -> List[int]:
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return out


def normalized_support(x: int) -> Tuple[int, ...]:
    offs = offsets_from_bits(x)
    if not offs:
        return ()
    mn = offs[0]
    return tuple(o - mn for o in offs)


def span_of_offsets(offs: Sequence[int]) -> int:
    if not offs:
        return 0
    return max(offs) - min(offs) + 1


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def minimal_word_rotation(word: str) -> str:
    p = len(word)
    return min(word[r:] + word[:r] for r in range(p))


def canonical_shape_rotation(shapes: Sequence[Sequence[int]]) -> Tuple[Tuple[Tuple[int, ...], ...], int]:
    q = len(shapes)
    tup = tuple(tuple(int(v) for v in sh) for sh in shapes)
    rotations = [tup[r:] + tup[:r] for r in range(q)]
    best = min(rotations)
    return best, rotations.index(best)


def template_mask(species: Dict, phase: int, anchor: int, n: int) -> int:
    mask = 0
    for off in species["shapes"][phase]:
        mask ^= 1 << ((anchor + off) % n)
    return mask


def species_full_period_displacement(species: Dict) -> int:
    return sum(int(v) for v in species["steps"])


def advance_species(species: Dict, phase: int, anchor: int, steps: int) -> Tuple[int, int]:
    q = int(species["q"])
    disp = species_full_period_displacement(species)
    full, rem = divmod(steps, q)
    anchor = anchor + full * disp
    p = phase % q
    for _ in range(rem):
        anchor += int(species["steps"][p])
        p = (p + 1) % q
    return p, anchor


def retreat_species(species: Dict, phase: int, anchor: int, steps: int) -> Tuple[int, int]:
    q = int(species["q"])
    p = phase % q
    for _ in range(steps):
        p = (p - 1) % q
        anchor -= int(species["steps"][p])
    return p, anchor


def free_defect_mask(species: Dict, phase: int, anchor: int, steps: int, n: int) -> int:
    ph, a = advance_species(species, phase, anchor, steps)
    return template_mask(species, ph, a, n)


def background_row_int(background: Dict, t: int, n: int) -> int:
    """Declared background trajectory row ``B_t`` tiled on an n-cell ring."""
    words = background["words"]
    return tile_word_int(words[t % len(words)], n)


def background_from_pure_shift(base_word: str, p: int, s: int, t: int, n: int) -> int:
    x = 0
    for i in range(n):
        if base_word[(i - s * t) % p] == "1":
            x |= 1 << i
    return x


def hash_rows_hex(rows: Sequence[int], n: int, header: str) -> str:
    """A4/collision-style row-series hash: fixed-width hex rows under header."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def collision_row_series_header(
    rule: int, p: int, L: int, n: int, T: int, words: Sequence[str], tag: str
) -> str:
    return (
        f"round11_collisions;rule={rule};p={p};L={L};N={n};T={T};"
        f"bg={','.join(words)};tag={tag}"
    )


def load_target_artifacts() -> Dict:
    """Load all available merged Round-11 target lane results as data only."""
    data: Dict[str, Dict] = {}
    provenance: Dict[str, Dict] = {}
    for lane, rel in TARGET_LANE_RESULTS.items():
        path = ROOT / rel
        if not path.exists():
            provenance[lane] = {"path": rel, "present": False}
            continue
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        manifest_path = path.parent.parent / "manifest.json"
        manifest_sha = None
        manifest_match = None
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text())
            manifest_sha = manifest.get("results_sha256")
            manifest_match = manifest_sha == sha
        provenance[lane] = {
            "path": rel,
            "present": True,
            "bytes": len(raw),
            "sha256": sha,
            "manifest_results_sha256": manifest_sha,
            "manifest_matches_actual": manifest_match,
        }
        data[lane] = json.loads(raw.decode("utf-8"))
    return {"data": data, "provenance": provenance}


def fractions_str(fr) -> str:
    return f"{fr.numerator}/{fr.denominator}"
