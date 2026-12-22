"""Exact ECA, background, species-kinematics and hashing primitives.

Round-11 lane B3 (`rule110-long-horizon`).  Everything is exact integer /
boolean arithmetic over finite rings; hashes are SHA-256 over deterministic
ASCII serialisations.  No floating point, no random sampling, no wall-clock
dependence.

Canonical conventions (project ``context.md`` / ROUND11_BRIEF):

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` with ``l, c, h``
  the left, centre and right neighbourhood bits (``R = 110``).
* Ring convention: cell ``i`` is bit ``i`` of an integer, cell ``0``
  leftmost; synchronous radius-one update with neighbours ``i-1, i+1 mod n``.
* ``shift_s(x)[i] = x[(i - s) mod n]`` (pattern moves right by ``s > 0``).
* Background cycle: spatial word ``w`` of minimal period ``p`` with
  ``F_R(w) = shift_s(w)``; then ``B_t = shift_{s*t}(B_0)`` and
  ``L = p / gcd(p, s)``.
* Defect: ``D_t = X_t XOR B_t``.  Species cycle:
  ``phase_{t+1} = (phase_t + 1) mod q`` and
  ``anchor_{t+1} = anchor_t + steps[phase_t]`` with
  ``sum(steps) = e`` (displacement per full cycle).
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from math import gcd
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
COMMITTED_COLLISIONS = "experiments/round11_collisions/data/results.json"
COMMITTED_CATALOG = "experiments/round11_rule110_catalog/data/results.json"

# ---------------------------------------------------------------------------
# Exact ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Project ECA truth-table convention."""
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_cell_slow(row: int, i: int, n: int, rule: int = 110) -> int:
    l = (row >> ((i - 1) % n)) & 1
    c = (row >> i) & 1
    h = (row >> ((i + 1) % n)) & 1
    return rule_bit(rule, l, c, h)


def step_ring_slow(row: int, n: int, rule: int = 110) -> int:
    """Reference truth-table ring update (used only to verify the fast path)."""
    out = 0
    for i in range(n):
        out |= step_cell_slow(row, i, n, rule) << i
    return out


def step_ring(row: int, n: int, rule: int = 110) -> int:
    """One exact radius-one ring update on an ``n``-bit integer.

    ``rule`` is supported for 110 (fast Boolean path) and any 0..255
    (truth-table path).  The fast path is exhaustively checked against
    :func:`step_ring_slow` on small rings by the lane's certificate.
    """
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if row < 0 or row >> n:
        raise ValueError("row has bits outside the ring")
    if rule != 110:
        return step_ring_slow(row, n, rule)
    left = ((row << 1) & mask) | (row >> (n - 1))
    right = (row >> 1) | ((row & 1) << (n - 1))
    center = row
    return (((~left) & (center | right)) | (left & (center ^ right))) & mask


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i - s) mod n]`` (pattern moves right)."""
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def word_to_int(word: str, n: Optional[int] = None) -> int:
    """Encode a left-to-right bit word (cell 0 first; tiled to length ``n``)."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    p = len(word)
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def offsets_from_int(x: int) -> Tuple[int, ...]:
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """Committed A4 row-series hash: fixed-width hex rows under ``header``."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


# ---------------------------------------------------------------------------
# Committed Stage-A artifact access
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def load_committed() -> Dict:
    """Read the committed Stage-A artifacts and record exact hashes."""
    out: Dict = {"sources": {}}
    for rel in (COMMITTED_COLLISIONS, COMMITTED_CATALOG):
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"missing committed artifact {rel}")
        raw = path.read_bytes()
        out["sources"][rel] = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
        key = "collisions" if "collisions" in rel else "catalog"
        out[key] = json.loads(raw.decode("utf-8"))
    return out


def committed_background(committed: Dict) -> Dict:
    """Extract and independently verify the selected Rule-110 ether.

    The word is *not* hardcoded here: it is read from the committed Stage-A
    collision artifact and verified against the committed catalogue artifact.
    """
    cyc = committed["collisions"]["background_discovery"]["rule110"]["selected_cycle"]
    cat_ether = committed["catalog"]["ether"]["verification"]
    p = cyc["p"]
    s = cyc["shift_s"]
    L = cyc["L"]
    words = list(cyc["words"])
    word0 = words[0]
    x0 = word_to_int(word0, p)
    checks = 0
    failures = 0
    for t in range(L):
        expects = word_to_int(words[(t + 1) % L], p)
        cur = x0
        for _ in range(t):
            cur = step_ring(cur, p, 110)
        got = step_ring(cur, p, 110)
        checks += 1
        if got != expects:
            failures += 1
    # phase formula on the p-ring: F^t(w)[i] = w[(i - s*t) mod p]
    phase_checks = 0
    phase_failures = 0
    for t in range(L):
        cur = x0
        for _ in range(t):
            cur = step_ring(cur, p, 110)
        for i in range(p):
            phase_checks += 1
            if ((cur >> i) & 1) != ((x0 >> ((i - s * t) % p)) & 1):
                phase_failures += 1
    pure_shift = shift_int(x0, s, p) == step_ring(x0, p, 110)
    min_p = minimal_spatial_period(word0)
    min_L = next(d for d in range(1, L + 1) if L % d == 0 and all(words[u] == words[(u + d) % L] for u in range(L)))
    return {
        "word": word0,
        "p": p,
        "s": s,
        "L": L,
        "words": words,
        "pure_shift": pure_shift,
        "minimal_spatial_period": min_p,
        "minimal_temporal_period": min_L,
        "cycle_checks": checks,
        "cycle_failures": failures,
        "phase_formula_checks": phase_checks,
        "phase_formula_failures": phase_failures,
        "catalogue_ether_agrees": (
            cat_ether["p"] == p
            and cat_ether["s"] == s
            and cat_ether["temporal_period"] == L
            and cat_ether["word"] == word0
            and cat_ether["phase_formula_failures"] == 0
        ),
        "word_sha256": sha256_text(word0),
        "cycle_words_sha256": sha256_text("|".join(words)),
    }


def background_row_at(bg: Dict, n: int, t: int) -> int:
    """Exact background row ``B_t`` on an ``n``-ring (``p | n``)."""
    if n % bg["p"] != 0:
        raise ValueError("ring size must be a multiple of the background period")
    base = word_to_int(bg["word"], n)
    return shift_int(base, bg["s"] * t, n)


def background_rows(bg: Dict, n: int, T: int) -> List[int]:
    return [background_row_at(bg, n, t) for t in range(T + 1)]


# ---------------------------------------------------------------------------
# Species kinematics and defect templates
# ---------------------------------------------------------------------------


def template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + off) % n)
    return mask


def advance(sp: Dict, phase: int, anchor: int, nsteps: int) -> Tuple[int, int]:
    """Exact free species state ``nsteps`` later (``nsteps >= 0``)."""
    if nsteps < 0:
        raise ValueError("advance requires nsteps >= 0")
    q = sp["q"]
    e = sp["e"]
    steps = sp["steps"]
    cycles, rem = divmod(nsteps, q)
    a = anchor + cycles * e
    for i in range(rem):
        a += steps[(phase + i) % q]
    return (phase + nsteps) % q, a


def alignment_residue_map(sp: Dict) -> Dict[int, int]:
    """Unique ``phase -> anchor_residue mod p`` map from committed alignments.

    Raises if a species has zero or multiple residues for one phase (the lane's
    chosen species both have exactly one alignment per phase).
    """
    out: Dict[int, int] = {}
    for al in sp["alignments"]:
        ph = al["phase"]
        r = al["anchor_residue"]
        if ph in out and out[ph] != r:
            raise ValueError(f"non-unique alignment residue for {sp['species_id']} phase {ph}")
        out[ph] = r
    if len(out) != sp["q"]:
        raise ValueError("alignment map is not one-per-phase")
    return out


def species_hash_serialisation(sp: Dict) -> Dict[str, str]:
    shapes = sp["shapes"]
    return {
        "shape_cycle_sha256": sha256_text("|".join(",".join(str(o) for o in sh) for sh in shapes)),
        "steps_sha256": sha256_text(",".join(str(x) for x in sp["steps"])),
    }


def find_catalog_match(committed: Dict, collisions_species: Dict) -> Optional[Dict]:
    """Find a catalogue species with the same (q, d) and canonical shape cycle."""
    shapes = collisions_species["shapes"]
    q = collisions_species["q"]
    e = collisions_species["e"]
    rots = [tuple(tuple(shapes[(k + j) % q]) for j in range(q)) for k in range(q)]
    for cs in committed["catalog"]["catalogue"]:
        if cs["q"] == q and cs["d"] == e:
            cat_shapes = tuple(tuple(sh) for sh in cs["canonical_shape_cycle"])
            if cat_shapes in rots:
                return {
                    "catalog_id": cs["id"],
                    "q": cs["q"],
                    "d": cs["d"],
                    "min_window_width_periodic": cs["min_window_width_periodic"],
                    "min_window_width_balanced": cs["min_window_width_balanced"],
                    "shape_cycle_matches_up_to_phase_rotation": True,
                }
    return None


# ---------------------------------------------------------------------------
# Small exact verification helpers
# ---------------------------------------------------------------------------


def verify_rule110_fast_path(max_n: int = 8) -> Dict:
    """Exhaustively compare the fast 110 ring path with the truth table."""
    checks = 0
    failures = 0
    for n in range(1, max_n + 1):
        for x in range(1 << n):
            checks += 1
            if step_ring(x, n, 110) != step_ring_slow(x, n, 110):
                failures += 1
    return {"max_n": max_n, "checks": checks, "failures": failures}


def verify_committed_species_cycle(
    bg: Dict,
    sp: Dict,
    ring_periods: int = 20,
) -> Dict:
    """Verify one full species cycle for every valid alignment individually.

    Places the canonical template on a background ring ``n = p*ring_periods``
    at each committed alignment ``(phase, anchor_residue)``, evolves exactly
    ``q`` steps, and checks that at every step the defect equals the next
    canonical template at the exact kinematic anchor.  Because the rule is
    radius-one and the defect support stays far from the ring wrap, these
    finite exact checks certify the local species transition used in the
    induction.
    """
    p = bg["p"]
    n = p * ring_periods
    q = sp["q"]
    checks = 0
    failures = 0
    cell_updates = 0
    max_t = q * 2
    per_phase_ok: Dict[str, bool] = {}
    for al in sp["alignments"]:
        phase0 = al["phase"]
        res = al["anchor_residue"]
        # two periods: phase returns and defect is translated by e per period
        anchor = (n // 2 // p) * p + res
        cur = background_row_at(bg, n, 0) ^ template_mask(sp["shapes"], phase0, anchor, n)
        rows_ok = True
        for t in range(max_t + 1):
            ph_t, a_t = advance(sp, phase0, anchor, t)
            expect = template_mask(sp["shapes"], ph_t, a_t, n)
            checks += 1
            if (cur ^ background_row_at(bg, n, t)) != expect:
                failures += 1
                rows_ok = False
                break
            if t < max_t:
                cur = step_ring(cur, n, 110)
                cell_updates += n
        per_phase_ok[f"{phase0}@{res}"] = rows_ok
    # full-ring translation X_{t+q} = shift_e(X_t) on a longer horizon
    trans_checks = 0
    trans_failures = 0
    for al in sp["alignments"]:
        phase0 = al["phase"]
        res = al["anchor_residue"]
        anchor = (n // 2 // p) * p + res
        D0 = template_mask(sp["shapes"], phase0, anchor, n)
        X = background_row_at(bg, n, 0) ^ D0
        rows = [X]
        for _ in range(3 * q):
            X = step_ring(X, n, 110)
            cell_updates += n
            rows.append(X)
        for t in range(len(rows) - q):
            trans_checks += 1
            if rows[t + q] != shift_int(rows[t], sp["e"], n):
                trans_failures += 1
    return {
        "ring_size": n,
        "horizon_per_alignment": max_t,
        "alignments_checked": len(sp["alignments"]),
        "checks": checks,
        "failures": failures,
        "cell_updates": cell_updates,
        "per_alignment_ok": per_phase_ok,
        "translation_checks": trans_checks,
        "translation_failures": trans_failures,
        "q": q,
        "e": sp["e"],
    }
