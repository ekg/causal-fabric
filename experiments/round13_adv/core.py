"""Fresh-code primitives for Round-13 lane C1 (`closure-adv`).

This module intentionally contains no imports from any other Round-13 lane.
Target lane ``data/results.json`` files are loaded as opaque JSON data only.
All arithmetic is exact integer / Boolean / rational.
"""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]

CLAIMS_HEADER = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]

TARGET_LANES = [
    "round13_refdom_formalism",
    "round13_refdom_discovery",
    "round13_closure_chemistry",
    "round13_closure_theory",
    "round13_topo_charges",
    "round13_intrinsic_id",
    "round13_domain_sim",
    "round13_cybernetics",
    "round13_unified",
    "round13_bench",
]


# ---------------------------------------------------------------------------
# ECA / ring / word primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def rule_table(rule: int) -> List[int]:
    return [rule_bit(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]


def step_ring(x: int, rule: int, n: int) -> int:
    """Exact ring step using bit-parallel neighbour masks (cell i = bit i)."""
    mask = (1 << n) - 1
    left = ((x << 1) | (x >> (n - 1))) & mask
    right = ((x >> 1) | ((x & 1) << (n - 1))) & mask
    c = x
    nl = (~left) & mask
    nc = (~c) & mask
    nr = (~right) & mask
    out = 0
    combos = [
        (nl, nc, nr), (nl, nc, right), (nl, c, nr), (nl, c, right),
        (left, nc, nr), (left, nc, right), (left, c, nr), (left, c, right),
    ]
    for idx, (a, b, d) in enumerate(combos):
        if (rule >> idx) & 1:
            out |= a & b & d
    return out & mask


def step_row(row: Sequence[int], rule: int, n: int) -> List[int]:
    out = [0] * n
    for i in range(n):
        out[i] = rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
    return out


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def row_ints_to_word(row: Sequence[int]) -> str:
    return "".join("1" if b else "0" for b in row)


def word_to_row(word: str) -> List[int]:
    return [1 if ch == "1" else 0 for ch in word]


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def canonical_rotation(word: str) -> str:
    p = len(word)
    return min(word[k:] + word[:k] for k in range(p))


def shift_word(word: str, s: int) -> str:
    p = len(word)
    return "".join(word[(i - s) % p] for i in range(p))


def shift_ring_word(word: str, s: int) -> str:
    n = len(word)
    return "".join(word[(i - s) % n] for i in range(n))


def signed_shift(s_raw: int, p: int) -> int:
    s = s_raw % p
    if s == 0:
        return 0
    return s - p if s > p // 2 else s


# ---------------------------------------------------------------------------
# Exact hashing / provenance
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_json(obj: object) -> str:
    return sha256_text(json.dumps(obj, sort_keys=True, separators=(",", ":")))


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """Round-11-compatible tagged fixed-width hex row hash."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def load_target(lane: str) -> Tuple[dict, str, str]:
    rel = f"experiments/{lane}/data/results.json"
    path = ROOT / rel
    if not path.exists():
        return {}, "", rel
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest(), rel


def load_json_rel(rel: str) -> Tuple[dict, str]:
    path = ROOT / rel
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()


# ---------------------------------------------------------------------------
# Rational velocities
# ---------------------------------------------------------------------------


def fraction_of(text: str) -> Fraction:
    num, den = text.split("/")
    return Fraction(int(num), int(den))


def parse_velocity(text: str) -> Tuple[int, int]:
    f = fraction_of(text)
    return f.numerator, f.denominator


# ---------------------------------------------------------------------------
# Exact background census (fresh implementation)
# ---------------------------------------------------------------------------


def orbit_step_word(word: str, rule: int) -> str:
    p = len(word)
    row = word_to_row(word)
    out = [rule_bit(rule, row[(i - 1) % p], row[i], row[(i + 1) % p]) for i in range(p)]
    return row_ints_to_word(out)


def enumerate_pure_shift_orbits(rule: int, p_max: int = 14) -> List[dict]:
    """All pure-shift backgrounds of minimal spatial period <= p_max, canonicalized."""
    seen: Dict[str, dict] = {}
    for p in range(1, p_max + 1):
        for val in range(1 << p):
            word = "".join("1" if (val >> i) & 1 else "0" for i in range(p))
            if minimal_spatial_period(word) != p:
                continue
            if word != canonical_rotation(word):
                continue
            nxt = orbit_step_word(word, rule)
            s_raw = None
            for s in range(p):
                if shift_word(word, s) == nxt:
                    s_raw = s
                    break
            if s_raw is None:
                continue
            key = canonical_rotation(word)
            if key in seen:
                continue
            L = p // _gcd(p, s_raw) if s_raw else 1
            seen[key] = {
                "p": p,
                "word": word,
                "canonical_word": key,
                "s_raw": s_raw,
                "s_signed": signed_shift(s_raw, p),
                "L": L,
                "pure_shift": True,
            }
    return sorted(seen.values(), key=lambda o: (o["p"], o["word"]))


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def enumerate_background_cycles(rule: int, p_max: int = 14, L_max: int = 14) -> List[dict]:
    """All periodic spatial words w (minimal period <= p_max) whose forward
    orbit has minimal temporal period <= L_max, canonicalized by spatial rotation
    and temporal origin (fresh implementation)."""
    seen: Dict[str, dict] = {}
    for p in range(1, p_max + 1):
        for val in range(1 << p):
            word = "".join("1" if (val >> i) & 1 else "0" for i in range(p))
            if minimal_spatial_period(word) != p:
                continue
            if word != canonical_rotation(word):
                continue
            orbit_w = [word]
            cur = word
            pure_shift = False
            s_raw = None
            nxt = orbit_step_word(cur, rule)
            for s in range(p):
                if shift_word(cur, s) == nxt:
                    pure_shift = True
                    s_raw = s
                    break
            for _ in range(L_max):
                cur = orbit_step_word(cur, rule)
                if cur == word:
                    break
                orbit_w.append(cur)
            if cur != word or len(orbit_w) > L_max:
                continue
            L = len(orbit_w)
            # canonical key: min over rotations of min temporal phase
            variants = []
            for tau in range(L):
                seq = orbit_w[tau:] + orbit_w[:tau]
                for k in range(p):
                    variants.append(tuple(w[k:] + w[:k] for w in seq))
            best = min(variants)
            key = "|".join(best)
            if key in seen:
                continue
            seen[key] = {
                "p": p,
                "L": L,
                "word": best[0],
                "canonical_word": canonical_rotation(best[0]),
                "cycle_words": list(best),
                "pure_shift": pure_shift,
                "s_raw": s_raw,
                "s_signed": signed_shift(s_raw, p) if pure_shift else None,
            }
    return sorted(seen.values(), key=lambda o: (o["p"], o["L"], o["word"]))


# ---------------------------------------------------------------------------
# Linear algebra (exact) for nullities / ranks
# ---------------------------------------------------------------------------


def rank_q(matrix: Sequence[Sequence[Fraction]]) -> int:
    if not matrix:
        return 0
    rows = [list(map(Fraction, r)) for r in matrix]
    m, n = len(rows), len(rows[0])
    rank = 0
    for col in range(n):
        piv = None
        for r in range(rank, m):
            if rows[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        pv = rows[rank][col]
        rows[rank] = [x / pv for x in rows[rank]]
        for r in range(m):
            if r != rank and rows[r][col] != 0:
                f = rows[r][col]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
        if rank == m:
            break
    return rank


def nullity_q(matrix: Sequence[Sequence[Fraction]]) -> int:
    n = len(matrix[0]) if matrix else 0
    return n - rank_q(matrix)


def rank_gf2(matrix: Sequence[Sequence[int]]) -> int:
    if not matrix:
        return 0
    rows = [sum((b & 1) << j for j, b in enumerate(r)) for r in matrix]
    rank = 0
    n = len(matrix[0])
    for col in range(n):
        piv = None
        for r in range(rank, len(rows)):
            if (rows[r] >> col) & 1:
                piv = r
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for r in range(len(rows)):
            if r != rank and ((rows[r] >> col) & 1):
                rows[r] ^= rows[rank]
        rank += 1
    return rank


def nullity_gf2(matrix: Sequence[Sequence[int]]) -> int:
    n = len(matrix[0]) if matrix else 0
    return n - rank_gf2(matrix)


# ---------------------------------------------------------------------------
# Check ledger
# ---------------------------------------------------------------------------


class Checks:
    def __init__(self) -> None:
        self.items: List[dict] = []

    def add(self, name: str, target, own, note: str = "", *, ok: Optional[bool] = None) -> bool:
        passed = bool(target == own) if ok is None else bool(ok)
        self.items.append(
            {
                "name": name,
                "target": _jsonable(target),
                "own": _jsonable(own),
                "passed": passed,
                "note": note,
            }
        )
        return passed

    def add_true(self, name: str, ok: bool, note: str = "", target=None, own=None) -> bool:
        self.items.append(
            {
                "name": name,
                "target": _jsonable(target),
                "own": _jsonable(own),
                "passed": bool(ok),
                "note": note,
            }
        )
        return bool(ok)

    def summary(self) -> dict:
        failed = [i["name"] for i in self.items if not i["passed"]]
        return {
            "total": len(self.items),
            "failed": len(failed),
            "failed_keys": failed,
            "items": self.items,
        }


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, Fraction):
        return str(x)
    return x


# ---------------------------------------------------------------------------
# AST independence audit
# ---------------------------------------------------------------------------


def ast_independence_audit() -> dict:
    """Verify owned lane sources do not import any other Round-13 lane module."""
    base = ROOT / "experiments/round13_adv"
    offenders: List[dict] = []
    scanned: List[str] = []
    for path in sorted(list(base.glob("*.py")) + [ROOT / "tests/test_round13_adv.py"]):
        if not path.exists():
            continue
        rel = str(path.relative_to(ROOT))
        scanned.append(rel)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            mods: List[str] = []
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods = [node.module]
            for mod in mods:
                for lane in TARGET_LANES:
                    if mod.startswith("experiments." + lane):
                        offenders.append({"file": rel, "import": mod})
    return {"scanned_files": scanned, "forbidden_imports": offenders, "clean": not offenders}


def target_hashes() -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for lane in TARGET_LANES:
        rel = f"experiments/{lane}/data/results.json"
        p = ROOT / rel
        out[lane] = {
            "path": rel,
            "exists": p.exists(),
            "sha256": sha256_file(p) if p.exists() else None,
            "bytes": p.stat().st_size if p.exists() else None,
        }
    return out
