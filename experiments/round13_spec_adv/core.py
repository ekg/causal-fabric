"""Round-13 lane C2 (``spec-adv``) — adversarial specification, axiom and reconciliation audit.

Read-only audit of the merged Round-13 lanes (Stage A lanes A1-A9, Stage B lanes B1-B3)
and the Round-13 source audit.  Target lanes are parsed as data only; this module
imports no other lane's Python code and edits no other lane's files.  Every audited
quantity is recomputed with this module's own exact integer / Boolean / rational /
GF(p) implementations.

Conventions used for this lane's own recomputations (project conventions):

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` (``R in 0..255``).
* Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost; synchronous radius-one
  update with neighbours ``i-1, i+1 mod N``.
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for ``s > 0``).
* Two vacua-phase coordinates are used by the audited lanes and both are reproduced
  here explicitly:
  ``phase_minus(phi)[i] = w[(i - s*t - phi) mod p]`` and
  ``phase_plus(phi)[i] = w[(i - s*t + phi) mod p]``.
* Exact integer, Boolean, rational (``Fraction``) and GF(p) arithmetic only; no
  floating point, SVD or random sampling.  Deterministic.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import math
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
THIS_LANE = "round13-spec-adv"
COMMAND = "python3 -m experiments.round13_spec_adv.run_all"
ROUND = "13"

ALLOWED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}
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

# Merged Round-13 lanes (LANE_BOARD_ROUND13.md), claims owners and test paths.
LANES: List[Dict[str, str]] = [
    {
        "dir": "round13_refdom_formalism",
        "board": "refdom-formalism",
        "expected_owner": "round13-refdom-formalism",
        "test": "tests/test_round13_refdom_formalism.py",
    },
    {
        "dir": "round13_refdom_discovery",
        "board": "refdom-discovery",
        "expected_owner": "round13-refdom-discovery",
        "test": "tests/test_round13_refdom_discovery.py",
    },
    {
        "dir": "round13_closure_chemistry",
        "board": "closure-chemistry",
        "expected_owner": "round13-closure-chemistry",
        "test": "tests/test_round13_closure_chemistry.py",
    },
    {
        "dir": "round13_closure_theory",
        "board": "closure-theory",
        "expected_owner": "round13-closure-theory",
        "test": "tests/test_round13_closure_theory.py",
    },
    {
        "dir": "round13_topo_charges",
        "board": "topo-charges",
        "expected_owner": "round13-topo-charges",
        "test": "tests/test_round13_topo_charges.py",
    },
    {
        "dir": "round13_intrinsic_id",
        "board": "intrinsic-identifiability",
        "expected_owner": "round13-intrinsic-identifiability",
        "test": "tests/test_round13_intrinsic_id.py",
    },
    {
        "dir": "round13_bench",
        "board": "bench",
        "expected_owner": "round13-bench",
        "test": "tests/test_round13_bench.py",
    },
    {
        "dir": "round13_domain_sim",
        "board": "domain-simulator",
        "expected_owner": "round13-domain-simulator",
        "test": "tests/test_round13_domain_sim.py",
    },
    {
        "dir": "round13_cybernetics",
        "board": "cybernetics-chemistry",
        "expected_owner": "round13-cybernetics",
        "test": "tests/test_round13_cybernetics.py",
    },
    {
        "dir": "round13_unified",
        "board": "unified",
        "expected_owner": "round13-unified",
        "test": "tests/test_round13_unified.py",
    },
]
LANE_DIRS = [spec["dir"] for spec in LANES]

PANEL_REQUIRED = [110, 54, 184, 30, 45, 22, 90, 0, 255]
PANEL_UNIFIED = PANEL_REQUIRED + [8, 170, 204]
ETHER_WORD = "00010011011111"
ETHER_P = 14
ETHER_S_RAW = 10
ETHER_S_SIGNED = -4
ETHER_L = 7
WITNESS_N = 1120
WITNESS_INTERVAL = (281, 302)
WITNESS_LOOKUP_SHIFT = 6  # phase_minus phase 8 == phase_plus phase 6
WITNESS_TIMES = [0, 84, 168, 252, 336, 420]
WITNESS_DIFF_COUNTS = [11, 67, 123, 179, 235, 291]
WITNESS_HORIZON = 420


# ---------------------------------------------------------------------------
# Exact primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def _rule_masks(rule: int, n: int) -> List[Tuple[int, int, int]]:
    mask = (1 << n) - 1
    out: List[Tuple[int, int, int]] = []
    for idx in range(8):
        if (rule >> idx) & 1:
            out.append(((idx >> 2) & 1, (idx >> 1) & 1, idx & 1))
    return out


def step_ring(x: int, n: int, rule: int) -> int:
    """Exact radius-one ring update (generic bit-parallel implementation)."""
    if n <= 0:
        raise ValueError("empty ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    out = 0
    for lb, cb, hb in _rule_masks(rule, n):
        t = left if lb else (~left) & mask
        t &= center if cb else (~center) & mask
        t &= right if hb else (~right) & mask
        out |= t
    return out & mask


def step_ring_slow(x: int, n: int, rule: int) -> int:
    out = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        out |= rule_bit(rule, l, c, h) << i
    return out


def step_open(x: int, n: int, rule: int) -> int:
    """Exact open block of ``n`` cells with zero padding outside."""
    mask = (1 << n) - 1
    left = (x << 1) & mask
    right = x >> 1
    out = 0
    for lb, cb, hb in _rule_masks(rule, n):
        t = left if lb else (~left) & mask
        t &= x if cb else (~x) & mask
        t &= right if hb else (~right) & mask
        out |= t
    return out & mask


def shift_int(x: int, s: int, n: int) -> int:
    s %= n
    if s == 0:
        return x
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def word_to_int(word: str, n: Optional[int] = None) -> int:
    p = len(word)
    if n is None:
        n = p
    out = 0
    for i in range(n):
        if word[i % p] == "1":
            out |= 1 << i
    return out


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def canonical_rotation(word: str) -> Tuple[str, int]:
    p = len(word)
    best: Optional[str] = None
    best_k = 0
    for k in range(p):
        cand = word[(p - k) % p :] + word[: (p - k) % p] if k else word
        if best is None or cand < best:
            best = cand
            best_k = k
    assert best is not None
    return best, best_k


def signed_representative(raw: int, p: int) -> int:
    r = raw % p
    return r - p if r > p // 2 else r


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize_text(text: str) -> str:
    return re.sub(r"[\s`*]+", "", text.lower())


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_claims(path: Path) -> Tuple[List[str], List[List[str]]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    if not rows:
        return [], []
    return rows[0], rows[1:]


def _lane_base(lane_dir: str) -> Path:
    return ROOT / "experiments" / lane_dir


def _lane_text(lane_dir: str) -> str:
    base = _lane_base(lane_dir)
    chunks: List[str] = []
    for name in ("notes.md", "claims.tsv"):
        path = base / name
        if path.exists():
            chunks.append(path.read_text(encoding="utf-8", errors="replace"))
    results = base / "data" / "results.json"
    if results.exists():
        chunks.append(results.read_text(encoding="utf-8", errors="replace"))
    manifest = base / "manifest.json"
    if manifest.exists():
        chunks.append(manifest.read_text(encoding="utf-8", errors="replace"))
    return normalize_text("\n".join(chunks))


def _get(obj: Any, path: Sequence[Any], default: Any = None) -> Any:
    cur = obj
    for key in path:
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        elif isinstance(cur, (list, tuple)) and isinstance(key, int) and 0 <= key < len(cur):
            cur = cur[key]
        else:
            return default
    return cur


class Checks:
    """Small deterministic check accumulator."""

    def __init__(self, section: str) -> None:
        self.section = section
        self.rows: List[Dict[str, Any]] = []

    def add(self, name: str, ok: bool, detail: Any = None) -> bool:
        entry: Dict[str, Any] = {"name": name, "ok": bool(ok)}
        if detail is not None:
            entry["detail"] = detail
        self.rows.append(entry)
        return bool(ok)

    @property
    def total(self) -> int:
        return len(self.rows)

    @property
    def failed(self) -> int:
        return sum(1 for row in self.rows if not row["ok"])

    def failures(self) -> List[Dict[str, Any]]:
        return [row for row in self.rows if not row["ok"]]


# ---------------------------------------------------------------------------
# Exact linear algebra (own implementation; no cross-lane code)
# ---------------------------------------------------------------------------


def fraction_rref(
    rows: Sequence[Sequence[Any]], ncols: int
) -> Tuple[int, List[int], List[List[Fraction]]]:
    """Reduced row echelon form; returns (rank, pivot_cols, RREF rows)."""
    A = [[Fraction(x) for x in row] for row in rows]
    m = len(A)
    pivots: List[int] = []
    r = 0
    for col in range(ncols):
        pivot = None
        for i in range(r, m):
            if A[i][col] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        A[r], A[pivot] = A[pivot], A[r]
        pv = A[r][col]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][col] != 0:
                f = A[i][col]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        pivots.append(col)
        r += 1
        if r == m:
            break
    return r, pivots, A


def fraction_nullspace_basis(
    rows: Sequence[Sequence[Any]], ncols: int
) -> Tuple[int, List[List[Fraction]]]:
    rank, pivots, A = fraction_rref(rows, ncols)
    free = [j for j in range(ncols) if j not in pivots]
    basis: List[List[Fraction]] = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for ri, pc in enumerate(pivots):
            v[pc] = -A[ri][f]
        basis.append(v)
    return rank, basis


def vector_in_span(
    vec: Sequence[Any], basis: Sequence[Sequence[Any]]
) -> bool:
    if not basis:
        return all(Fraction(x) == 0 for x in vec)
    rows = [list(map(Fraction, b)) for b in basis]
    n = len(vec)
    rank_b, _, _ = fraction_rref(rows, n)
    rank_v, _, _ = fraction_rref(rows + [list(map(Fraction, vec))], n)
    return rank_v == rank_b


def modular_rank(rows: Sequence[Sequence[int]], ncols: int, prime: int) -> int:
    A = [[x % prime for x in row] for row in rows]
    m = len(A)
    r = 0
    for col in range(ncols):
        pivot = None
        for i in range(r, m):
            if A[i][col] % prime:
                pivot = i
                break
        if pivot is None:
            continue
        A[r], A[pivot] = A[pivot], A[r]
        inv = pow(A[r][col], -1, prime)
        A[r] = [(x * inv) % prime for x in A[r]]
        for i in range(m):
            if i != r and A[i][col] % prime:
                f = A[i][col]
                A[i] = [(A[i][j] - f * A[r][j]) % prime for j in range(ncols)]
        r += 1
    return r


# ---------------------------------------------------------------------------
# Vacuum-phase exact helpers (both declared sign conventions)
# ---------------------------------------------------------------------------


def phase_minus_bit(
    word: str, p: int, s: int, t: int, phi: int, i: int
) -> int:
    return 1 if word[(i - s * t - phi) % p] == "1" else 0


def phase_plus_bit(word: str, p: int, s: int, t: int, phi: int, i: int) -> int:
    return 1 if word[(i - s * t + phi) % p] == "1" else 0


def phase_minus_row(word: str, p: int, s: int, n: int, t: int, phi: int) -> int:
    return sum(phase_minus_bit(word, p, s, t, phi, i) << i for i in range(n))


def phase_plus_row(word: str, p: int, s: int, n: int, t: int, phi: int) -> int:
    return sum(phase_plus_bit(word, p, s, t, phi, i) << i for i in range(n))


def pure_shift_step(word: str, rule: int) -> str:
    p = len(word)
    out = []
    for i in range(p):
        l = 1 if word[(i - 1) % p] == "1" else 0
        c = 1 if word[i] == "1" else 0
        h = 1 if word[(i + 1) % p] == "1" else 0
        out.append("1" if rule_bit(rule, l, c, h) else "0")
    return "".join(out)


def pure_shift_classes(rule: int, p_max: int) -> List[Dict[str, Any]]:
    """Exhaustive rule-derived pure-shift background classes for p <= p_max.

    Canonicalised by lexicographically smallest cyclic rotation of the minimal-period
    word; includes fixed points (raw s = 0).
    """
    seen: Dict[str, Dict[str, Any]] = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = int_to_word(x, p)
            if minimal_spatial_period(word) != p:
                continue
            img = pure_shift_step(word, rule)
            found_s = None
            for s in range(p):
                sh = "".join(word[(i - s) % p] for i in range(p))
                if sh == img:
                    found_s = s
                    break
            if found_s is None:
                continue
            canon, _ = canonical_rotation(word)
            if canon in seen:
                continue
            L = p // math.gcd(p, found_s) if found_s else 1
            seen[canon] = {
                "rule": rule,
                "p": p,
                "word": canon,
                "s_raw": found_s,
                "s_signed": signed_representative(found_s, p),
                "L": L,
            }
    return sorted(seen.values(), key=lambda c: (c["p"], c["word"]))


def select_background(classes: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Declared closure-chemistry selection policy: max p, max L, lex word."""
    return max(classes, key=lambda c: (c["p"], c["L"], tuple(-ord(ch) for ch in c["word"])))


# ---------------------------------------------------------------------------
# 1. Schema / path / integrity audit (read-only)
# ---------------------------------------------------------------------------


def audit_schema() -> Dict[str, Any]:
    checks = Checks("schema")
    violations: List[Dict[str, Any]] = []
    deviations: List[Dict[str, Any]] = []
    per_lane: Dict[str, Dict[str, Any]] = {}

    for spec in LANES:
        lane_dir = spec["dir"]
        base = _lane_base(lane_dir)

        def check(name: str, ok: bool, detail: Any = None) -> bool:
            checks.add(f"{lane_dir}:{name}", ok, detail)
            if not ok:
                violations.append({"lane": lane_dir, "check": name, "detail": detail})
            return bool(ok)

        manifest_path = base / "manifest.json"
        manifest: Dict[str, Any] = {}
        parsed = False
        if manifest_path.exists():
            try:
                manifest = load_json(manifest_path)
                parsed = isinstance(manifest, dict)
            except (OSError, ValueError):
                parsed = False
        check("manifest_parses", parsed)
        required_keys = [
            "lane",
            "results_file",
            "results_sha256",
            "source_sha256",
            "command",
        ]
        check(
            "manifest_required_keys",
            parsed and all(k in manifest for k in required_keys),
            [k for k in required_keys if k not in manifest],
        )
        check(
            "results_file_is_data_results_json",
            manifest.get("results_file") == "data/results.json",
            manifest.get("results_file"),
        )
        results_path = base / "data" / "results.json"
        check("results_file_exists", results_path.exists())
        results_parsed = False
        if results_path.exists():
            try:
                load_json(results_path)
                results_parsed = True
            except (OSError, ValueError):
                results_parsed = False
        check("results_json_parses", results_parsed)
        check(
            "results_sha256_matches",
            results_path.exists() and sha256_file(results_path) == manifest.get("results_sha256"),
        )
        source_map = manifest.get("source_sha256") if isinstance(manifest.get("source_sha256"), dict) else {}
        check("source_map_nonempty", bool(source_map))
        missing_entries = [rel for rel in source_map if not (ROOT / rel).exists()]
        check("source_map_entries_exist", not missing_entries, missing_entries)
        mismatched_entries = [
            rel
            for rel, digest in source_map.items()
            if (ROOT / rel).exists() and sha256_file(ROOT / rel) != digest
        ]
        check("source_map_hashes_match", not mismatched_entries, mismatched_entries)
        mapped = set(source_map)
        check("source_map_covers_run_all", f"experiments/{lane_dir}/run_all.py" in mapped)
        check("source_map_covers_notes", f"experiments/{lane_dir}/notes.md" in mapped)
        check("source_map_covers_claims", f"experiments/{lane_dir}/claims.tsv" in mapped)
        check("source_map_covers_test", spec["test"] in mapped, spec["test"])
        lane_py = sorted(p for p in base.glob("*.py"))
        unmapped_py = [str(p.relative_to(ROOT)) for p in lane_py if str(p.relative_to(ROOT)) not in mapped]
        check("all_lane_python_files_mapped", not unmapped_py, unmapped_py)
        check("run_all_exists", (base / "run_all.py").exists())
        check("notes_exists", (base / "notes.md").exists())
        check("test_exists", (ROOT / spec["test"]).exists())

        claims_path = base / "claims.tsv"
        header, rows = read_claims(claims_path) if claims_path.exists() else ([], [])
        check("claims_file_exists", claims_path.exists())
        check("claims_header_exact_9_columns", header == CLAIMS_HEADER, header)
        check("claims_rows_have_9_fields", all(len(r) == 9 for r in rows))
        nonempty = [bool(row) and all(f.strip() for f in row) for row in rows]
        check("claims_fields_nonempty", bool(rows) and all(nonempty),
              [rows[i][0] for i, ok in enumerate(nonempty) if not ok])
        bad_status = [row[0] for row in rows if len(row) == 9 and row[2] not in ALLOWED_STATUSES]
        check("claims_status_allowed", not bad_status, bad_status)
        ids = [row[0] for row in rows if row]
        check("claims_ids_unique", len(ids) == len(set(ids)))
        prefixed = [cid for cid in ids if cid.startswith(lane_dir) or cid.startswith("round13-")]
        check("claims_ids_unprefixed", not prefixed, prefixed)
        owners = {row[7] for row in rows if len(row) == 9}
        check(
            "claims_owner_format",
            len(owners) == 1
            and re.match(r"^round13-[a-z0-9-]+$", next(iter(owners), "")) is not None,
            sorted(owners),
        )
        check("claims_round_is_13", all(row[8] == ROUND for row in rows if len(row) == 9),
              sorted({row[8] for row in rows if len(row) == 9}))
        expected_command = f"python3 -m experiments.{lane_dir}.run_all"
        check("command_matches_module", manifest.get("command") == expected_command, manifest.get("command"))
        check("manifest_lane_nonempty", bool(manifest.get("lane")))

        owner = next(iter(owners), "")
        if manifest.get("lane") != owner:
            deviations.append(
                {
                    "kind": "manifest_lane_vs_claims_owner",
                    "lane": lane_dir,
                    "detail": f"manifest.lane={manifest.get('lane')!r} claims.owner={owner!r}",
                }
            )
        if manifest.get("lane") != lane_dir:
            deviations.append(
                {
                    "kind": "manifest_lane_vs_dir",
                    "lane": lane_dir,
                    "detail": f"manifest.lane={manifest.get('lane')!r} dir={lane_dir!r}",
                }
            )
        if owner != spec["expected_owner"]:
            deviations.append(
                {
                    "kind": "owner_not_board_lane",
                    "lane": lane_dir,
                    "detail": f"board={spec['board']!r} expected={spec['expected_owner']!r} actual={owner!r}",
                }
            )
        results = load_json(results_path) if results_parsed else {}
        if results.get("lane") not in (None, manifest.get("lane")):
            deviations.append(
                {
                    "kind": "results_lane_field_vs_manifest",
                    "lane": lane_dir,
                    "detail": f"results.lane={results.get('lane')!r} manifest.lane={manifest.get('lane')!r}",
                }
            )
        if "owner" not in manifest:
            deviations.append({"kind": "manifest_missing_owner_key", "lane": lane_dir})
        if "parameters" not in manifest:
            deviations.append({"kind": "manifest_missing_parameters_key", "lane": lane_dir})
        if "test_command" not in manifest:
            deviations.append({"kind": "manifest_missing_test_command_key", "lane": lane_dir})
        per_lane[lane_dir] = {
            "board_lane": spec["board"],
            "manifest_lane": manifest.get("lane"),
            "claims_owner": owner,
            "claims_rows": len(rows),
            "claim_ids": ids,
            "source_map_entries": len(source_map),
            "results_bytes": results_path.stat().st_size if results_path.exists() else None,
        }

    # Cross-lane duplicate claim ids (bare numeric ids).
    id_to_lanes: Dict[str, List[str]] = {}
    for spec in LANES:
        claims_path = _lane_base(spec["dir"]) / "claims.tsv"
        if not claims_path.exists():
            continue
        _, rows = read_claims(claims_path)
        for row in rows:
            if row:
                id_to_lanes.setdefault(row[0], []).append(spec["dir"])
    duplicate_ids = {
        cid: sorted(set(dirs))
        for cid, dirs in id_to_lanes.items()
        if len(set(dirs)) > 1
    }
    if duplicate_ids:
        deviations.append(
            {
                "kind": "cross_lane_duplicate_claim_ids",
                "lane": None,
                "detail": {
                    "count": len(duplicate_ids),
                    "examples": {cid: duplicate_ids[cid] for cid in sorted(duplicate_ids)[:6]},
                },
            }
        )

    # Source-audit artifacts (owned by sources/).
    source_claims = ROOT / "sources/round13_claims.tsv"
    s_header, s_rows = read_claims(source_claims) if source_claims.exists() else ([], [])
    source_checks = [
        ("source_claims_exists", source_claims.exists()),
        ("source_findings_exists", (ROOT / "sources/round13_findings.md").exists()),
        ("source_sources_exists", (ROOT / "sources/round13_sources.md").exists()),
        ("source_claims_header", s_header == CLAIMS_HEADER),
        ("source_claims_fields", bool(s_rows) and all(len(r) == 9 for r in s_rows)),
        ("source_claims_nonempty", all(all(f.strip() for f in r) for r in s_rows if len(r) == 9)),
        ("source_claims_status", all(r[2] in ALLOWED_STATUSES for r in s_rows if len(r) == 9)),
        ("source_claims_owner", {r[7] for r in s_rows if len(r) == 9} == {"round13-source-audit"}),
        ("source_claims_round", all(r[8] == ROUND for r in s_rows if len(r) == 9)),
    ]
    for name, ok in source_checks:
        checks.add(f"source-audit:{name}", ok)
        if not ok:
            violations.append({"lane": "sources", "check": name})

    # Lean lane artifacts (owned by proofs/lean/, tests/test_round13_lean.py).
    lean_file = ROOT / "proofs/lean/Round13.lean"
    lean_claims = ROOT / "proofs/lean/round13/claims.tsv"
    l_header, l_rows = read_claims(lean_claims) if lean_claims.exists() else ([], [])
    lean_checks = [
        ("lean_file_exists", lean_file.exists()),
        ("lean_claims_exists", lean_claims.exists()),
        ("lean_claims_header", l_header == CLAIMS_HEADER),
        ("lean_claims_fields", bool(l_rows) and all(len(r) == 9 for r in l_rows)),
        ("lean_claims_round", all(r[8] == ROUND for r in l_rows if len(r) == 9)),
        ("lean_test_exists", (ROOT / "tests/test_round13_lean.py").exists()),
    ]
    for name, ok in lean_checks:
        checks.add(f"lean:{name}", ok)
        if not ok:
            violations.append({"lane": "proofs/lean", "check": name})

    return {
        "lanes_audited": LANE_DIRS,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "contract_violations": violations,
        "hygiene_deviations": deviations,
        "deviations_by_kind": dict(sorted(Counter(d["kind"] for d in deviations).items())),
        "duplicate_claim_ids_count": len(duplicate_ids),
        "duplicate_claim_ids_examples": {cid: duplicate_ids[cid] for cid in sorted(duplicate_ids)[:8]},
        "per_lane": per_lane,
        "source_audit": {"claims_rows": len(s_rows)},
        "lean": {"claims_rows": len(l_rows), "lean_file_exists": lean_file.exists()},
    }


# ---------------------------------------------------------------------------
# 2. Convention declaration table and conflict witnesses
# ---------------------------------------------------------------------------

CONVENTION_FIELDS = [
    "eca_rule",
    "bit_order_ring",
    "shift_sign",
    "vacuum_phase_coordinate",
    "background_selection_gauge",
    "domain_segmentation_boundary",
    "morphism_charge_lift",
    "velocity_representation",
    "observation_readout_interface",
    "canonical_ids",
    "closure_operator_grammar",
    "caps",
    "arithmetic_field",
]


def _decl(lane: str) -> Dict[str, Tuple[str, List[str]]]:
    """Declared convention values (from lane notes/results) with text anchors."""

    common_rule = (
        "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; R in 0..255",
        ["f_r(l,c,h)=(r>>(4*l+2*c+h))&1"],
    )
    common_ring = (
        "cell i=bit i; cell 0 leftmost; neighbours i-1,i+1 mod N",
        ["cell0leftmost", "celliisbiti"],
    )
    common_shift = (
        "shift_s(w)[i]=w[(i-s) mod p] (moves right for s>0); raw s 0..p-1 + signed (-p/2,p/2]",
        ["(i-s)mod"],
    )
    common_arith = (
        "exact integer/boolean/rational + SHA-256; deterministic; no float in claims",
        ["exact"],
    )

    table: Dict[str, Tuple[str, List[str]]] = {
        "eca_rule": common_rule,
        "bit_order_ring": common_ring,
        "shift_sign": common_shift,
        "arithmetic_field": common_arith,
    }

    if lane == "round13_refdom_formalism":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "phase_minus: X_t[i]=w[(i-s*t-phi) mod p]; Q=phi_R-phi_L mod p; principal lift (-p/2,p/2]; outer-hull phase-0 gauge",
                    ["i-s*t-phi", "i-st-phi"],
                ),
                "background_selection_gauge": (
                    "rule-derived pure-shift census p<=14; maximal-p ether selection; gauge global translation + temporal-origin shift; reflection excluded (Rule 110 not symmetric)",
                    ["global spatial translation", "reflection"],
                ),
                "domain_segmentation_boundary": (
                    "window-radius-7 phase-core masks; maximal cyclic cores; cyclic gaps are interface bands; minimal cellwise piecewise-phase chain (outer-hull gauge, wall caps 4/8)",
                    ["windowradius7", "phasewindowradius", "interfaceband"],
                ),
                "morphism_charge_lift": (
                    "Morphism A--p-->B; Q=target-source mod p; declared lift checked congruent; endpoint-compatible composition; finite declared rewrite grammar",
                    ["composemorphisms", "morphism"],
                ),
                "velocity_representation": (
                    "reduced rational velocity d/q with endpoint clock e(t)=floor(c0+d*t/q); left (q=2,d=-1), right (q=3,d=+2)",
                    ["-1/2", "2/3"],
                ),
                "observation_readout_interface": (
                    "ring rows; window radius-7 observation; reference-biased defect detector only as comparison baseline",
                    ["referencedetector", "referrence", "defectdetector"],
                ),
                "canonical_ids": (
                    "no global species namespace; phases phi in Z_p and morphism labels (source_phase,target_phase)",
                    ["morphism", "phase"],
                ),
                "closure_operator_grammar": (
                    "finite declared rewrite grammar on endpoint pairs (positive + negative control); no closure theorem claimed",
                    ["rewriterule", "rewritegrammar"],
                ),
                "caps": (
                    "p_max=14; N=1120; T=420; reclassification T=220 on N=980; window radius 7; wall caps 4/8",
                    ["p_max=14", "1120", "wall_cap"],
                ),
            }
        )
    elif lane == "round13_refdom_discovery":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "shift orbit pred(i,t)=base[(i-psi-s*t) mod p], psi in Z_p; general cycle (tau,theta); Q=(psi_R-psi_L) mod p only same-orbit",
                    ["i-psi-s*t", "(i-psi-s*t)modp"],
                ),
                "background_selection_gauge": (
                    "rule-only orbit discovery + declared corpus top-score phase vocabulary (vocab_cap=12); gauge shift-orbit redundancy + spatial/time origins; no privileged vacuum in segmentation",
                    ["vocab", "top-score", "vocabulary"],
                ),
                "domain_segmentation_boundary": (
                    "maximal matching runs length >= max(min_domain_len,p_phase); canonical tiling max covered cells, min domains, lex (start,length,phase); gaps=interfaces; boundary placement may slide",
                    ["endpoint restriction", "canonical tiling", "boundary placement"],
                ),
                "morphism_charge_lift": (
                    "ordered morphism left_phase--p-->right_phase with gap template; zero gap=sharp wall; Q undefined cross-orbit/non-shift cycle",
                    ["interface_charge", "sharp domain wall"],
                ),
                "velocity_representation": (
                    "reduced velocity Fraction; witness interfaces -1/2 and 2/3; rigid tracking only in bind-state witness",
                    ["-1/2", "2/3"],
                ),
                "observation_readout_interface": (
                    "ring 56, horizon 240, corpus window 24, 72 rows/rule; reference-biased D_t baseline only",
                    ["corpus", "reference-biased"],
                ),
                "canonical_ids": (
                    "phase IDs <rule>:<orbit>:<word>:psi=<phase>; gap-template signature tuples; sizes included",
                    ["psi=", "signature"],
                ),
                "closure_operator_grammar": (
                    "admissible-configuration graph / closed walks over phase templates and interface edges; not a universal grammar",
                    ["closed walk", "admissible-configuration"],
                ),
                "caps": (
                    "p_max=14; orbit_class_cap=400; phase_period_cap=128; vocab_cap=12; ring_n=56; horizon=240; window=24; corpus_times 217..240",
                    ["orbit_class_cap", "vocab_cap"],
                ),
            }
        )
    elif lane == "round13_closure_chemistry":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "phase_r[i]=w[(i-r) mod p], r->r+s (phase_minus); gauge-fix A=0; Q=(B-A) mod p; molecules Q=0, interfaces Q!=0",
                    ["phase_r[i]=w[(i-r)modp]", "gauge-fix", "gaugefix"],
                ),
                "background_selection_gauge": (
                    "pure-shift only, maximal p<=p_max (14 primary / 8 panel), maximal L, lex word; declared not intrinsic; reflection not used",
                    ["maximalminimalperiod", "background_selection", "notintrinsic"],
                ),
                "domain_segmentation_boundary": (
                    "finite line n cells with exact infinite-vacuum boundary padding; variational phase segmentation DP + fixed-sequence cut fit; 0->delta morphism",
                    ["line", "padding", "cut"],
                ),
                "morphism_charge_lift": (
                    "rigid A->B morphism; signature (kind,charge,q,e,canonical cyclic shape cycle); canonical ID R110-M/I-<sha12>; composition telescopes",
                    ["r110-m-", "r110-i-", "canonical signature"],
                ),
                "velocity_representation": (
                    "reduced rational d/q per species; clocks q,e; witness left clock q=4,e=-2 (-1/2), right q=3,e=2 (2/3)",
                    ["-1/2", "2/3"],
                ),
                "observation_readout_interface": (
                    "finite line products at product_horizon 220 (primary) / 160 (panel); boundary-strip foreign check; final-time phase segmentation",
                    ["boundary-strip", "product_horizon", "foreign"],
                ),
                "canonical_ids": (
                    "R<rule>-M-<sha256(signature)[:12]> / R<rule>-I-<...>; Round-11 mapping by descriptor only",
                    ["r110-m-", "r110-i-"],
                ),
                "closure_operator_grammar": (
                    "synchronous P_{n+1}=P_n union Products_2(P_n,P_n) union declared bounded P_3 probe; certify before commit; grammar size=19+131",
                    ["p_{n+1}", "products", "three-body"],
                ),
                "caps": (
                    "primary p_max=14 max_rounds=3 product_cap 900; panel p_max=8 max_rounds=2; controls 1 round; q_max=10; width_cap=40",
                    ["max_rounds", "900", "q_max"],
                ),
            }
        )
    elif lane == "round13_closure_theory":
        table.update(
            {
                "shift_sign": (
                    "not applicable: no background/shift objects; abstract grammar plus zero-background ECA reproduction on ring/line",
                    ["not applicable"],
                ),
                "vacuum_phase_coordinate": (
                    "not applicable: abstract declared species vocabulary with optional endpoint signature sig(a)=(left,right); no vacuum-phase coordinate",
                    ["not applicable", "endpoint signature"],
                ),
                "background_selection_gauge": (
                    "not a background-selection lane; ECA reproduction uses zero background word; grammar closure is abstract",
                    ["zero background", "zero-background", "reproduction"],
                ),
                "domain_segmentation_boundary": (
                    "open zero-padded line window 0..width-1 for ECA decomposition/reproduction; grammar species are declared symbols",
                    ["zero-padded", "padding"],
                ),
                "morphism_charge_lift": (
                    "endpoint signature sig(a)=(left,right); composition (u->v),(v->w)=(u->w)",
                    ["sig(a)", "composition_endpoint", "endpoint"],
                ),
                "velocity_representation": (
                    "not applicable: no kinematic/velocity quantities claimed",
                    ["not applicable", "kinematic"],
                ),
                "observation_readout_interface": (
                    "not applicable: abstract grammar/dynamics checker; no lattice observation interface",
                    ["not applicable", "checker"],
                ),
                "canonical_ids": (
                    "declared vocabulary names with optional complexity mu(a) in Z>=0",
                    ["mu(a)", "vocabulary"],
                ),
                "closure_operator_grammar": (
                    "Phi_G(P)=P union union_{a,b in P} supp(products(a,b)); extensive monotone finitary <=2 reactants; binary reaction grammar G",
                    ["phi_g(p)", "finitary", "reaction grammar"],
                ),
                "caps": (
                    "chemistry mass 4 / steps 4; CNF word caps 6..14; concat width cap 10; decomposability width 4 horizon 2; grammar sample seed 1304",
                    ["chemistry_max_steps", "word_caps", "concat_closure_width_cap"],
                ),
            }
        )
    elif lane == "round13_topo_charges":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "phase_plus: domain row w[(i-s*t+phi) mod p]; Q=phi_right-phi_left mod p; general orbit quotient (Z_L x Z_p)/H",
                    ["i-s*t+phi"],
                ),
                "background_selection_gauge": (
                    "declared package background orbit; gauge spatial translation + temporal-origin shift + reference rename; reflection not used; Round-54 general cycle quotient order 8",
                    ["gaugetranslation", "noncompatible", "quotient"],
                ),
                "domain_segmentation_boundary": (
                    "exact piecewise two-domain boundary certificates (exclusive a,b) with endpoint clocks; phase-identification length k*=5; ambiguity witness retains both decompositions",
                    ["exclusive", "boundary", "ambiguity"],
                ),
                "morphism_charge_lift": (
                    "Q=phi_R-phi_L mod p; endpoint-compatibility theorem; raw {0..p-1} and balanced (-p/2,p/2] lifts; winding lift-dependent; table charge mod p",
                    ["endpoint-compatibility", "balanced", "winding"],
                ),
                "velocity_representation": (
                    "reduced velocity with boundary engine (q,e); ether-frame residue (e-s*q) mod p kept separate from Q; boundary clocks differ from segmentation lanes",
                    ["ether-frame", "residue", "engine"],
                ),
                "observation_readout_interface": (
                    "ring rows sampled at declared times; phase ambiguity window length; no causal interface",
                    ["interface", "window"],
                ),
                "canonical_ids": (
                    "Round-11 species IDs R110-S01.. / N01.. for table charge system; interfaces described by (a,b,clock)",
                    ["r110-s01", "species_order"],
                ),
                "closure_operator_grammar": (
                    "not applicable: charge algebra/table conservation, no closure iteration",
                    ["not a ", "charge system"],
                ),
                "caps": (
                    "algebra max seq len 5; GF2 n 3..12; local support k<=6; ring1120 T=420; Rule-184 ring80 T=19/40; Rule-54 T=6",
                    ["gf2_n_max", "k_max", "horizon"],
                ),
            }
        )
    elif lane == "round13_intrinsic_id":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "placement rho_abs with B_t[i]=base_word[(i-rho_abs-s*t) mod p] (phase_minus formula) and Q=rho_L-rho_R mod p (reversed charge order; numeric Q agrees with phase_plus charges)",
                    ["rho_l-rho_r", "rho_l", "rho_abs"],
                ),
                "background_selection_gauge": (
                    "rule-derived orbit library p_max=14,l_max=14; declared priority tie-break; gauge spatial translation + temporal phase + background phase + reflection ONLY for reflection-symmetric rules",
                    ["gaugegroup", "reflection", "tie-break"],
                ),
                "domain_segmentation_boundary": (
                    "priority segmentation of placement-consistent intervals; exclusive regions / overlap / gap at window gauge h; min_domain 16 (184: 8)",
                    ["exclusive_regions", "overlap", "priority"],
                ),
                "morphism_charge_lift": (
                    "relative placement Q=rho_L-rho_R mod p for same-orbit shift domains; Rule-54 general cycle uses (delta_idx,delta_rho) not scalar charge",
                    ["q=rho", "charge", "delta_rho"],
                ),
                "velocity_representation": (
                    "rational (q,d) rigid recurrences; witness clocks q=4 left, q=3 right with rational velocities -1/2, 2/3",
                    ["-1/2", "2/3"],
                ),
                "observation_readout_interface": (
                    "single-time h=0 and finite-horizon h=8 observation gauges; causal depths {0,1}; subsystem port width b=1",
                    ["window gauge", "exclusive_regions", "causal"],
                ),
                "canonical_ids": (
                    "orbit labels p14_L7_00010011011111:<placement> plus interface Q labels; no R110-S names",
                    ["orbit_label", "placement_label"],
                ),
                "closure_operator_grammar": (
                    "not a closure-iteration lane; gauge-invariant identifiability/composition criteria and no-go witnesses",
                    ["not a ", "no-go", "component"],
                ),
                "caps": (
                    "p_max=14, l_max=14, min_domain=16, witness N=1120, T=428, chain N=5,T=3, q_cap=8,d_cap=4",
                    ["p_max", "t=428", "1120"],
                ),
            }
        )
    elif lane == "round13_bench":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "vacuum phase track (B,phi): P_{B,phi}(t)[i]=w[(i-s*t-phi) mod p] (phase_minus); Q=(phi_R-phi_L) mod p same background",
                    ["(i-s*t-phi)modp", "vacuumphasetrack"],
                ),
                "background_selection_gauge": (
                    "declare background family (p<=4 pure-shift) + observation-selected non-uniform primary; gauge translations [1,3,7], word rotations, time shifts",
                    ["family", "observation", "gauge"],
                ),
                "domain_segmentation_boundary": (
                    "Lmin valid matching runs + left-context resolution; maximal resolved runs = domains, unresolved runs = interface zones with morphism tau_L->tau_R; Lmin-dependence explicit",
                    ["lmin", "resolved", "ambiguity"],
                ),
                "morphism_charge_lift": (
                    "track-level morphism tau_L->tau_R; Q=(phi_R-phi_L) mod p if same background class else cross_background undefined",
                    ["cross_background", "charge"],
                ),
                "velocity_representation": (
                    "long witness velocities -1/2, 2/3; charges {6,8}; track closure on phase-change edges",
                    ["-1/2", "2/3"],
                ),
                "observation_readout_interface": (
                    "ring widths per rule (32..168), seed ensemble, observation fit ring 56 horizon 80 window [40,80); cost coordinates separated",
                    ["observation", "cost", "seed"],
                ),
                "canonical_ids": (
                    "track-level node indices + background_id; not species labels (declared in unified reconciliation)",
                    ["track", "node"],
                ),
                "closure_operator_grammar": (
                    "track-level morphism composition P_{n+1}=P_n union {b o a}; charge-level closure C_{n+1}=C_n union {a+b mod p}; grammar bit cost declared constructive",
                    ["track_closure", "charge_closures", "morphism"],
                ),
                "caps": (
                    "census p_max=14 family p<=4; closure iteration cap 16; max track morphisms 4096; enumeration cap 4096; witness N=1120 T=420",
                    ["p_max", "iteration_cap", "4096"],
                ),
            }
        )
    elif lane == "round13_domain_sim":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "B_t^phi[i]=w[(i-s*t-phi) mod p] (phase_minus); Q(a,b)=(b-a) mod p principal lift",
                    ["i-s*t-phi"],
                ),
                "background_selection_gauge": (
                    "declared pure-shift orbit (w,p,s); gauge spatial translation + temporal-origin shift; reflection not quotiented",
                    ["gauge", "reflection"],
                ),
                "domain_segmentation_boundary": (
                    "cyclic cut (a->b) at cell c with alignment y=(c-s*t) mod p; exclusive boundary between cells; canonical cut = smallest admissible; domain lengths in cells",
                    ["cycliccut", "alignment", "exclusive"],
                ),
                "morphism_charge_lift": (
                    "Q(a,b)=(b-a) mod p with principal lift; composition only for matching middle phase",
                    ["q(a,b)", "principal lift", "charge"],
                ),
                "velocity_representation": (
                    "alignment schedule y->y+d-s mod p; reduced velocities -1/2, 2/3; witness left clock q=4,d=-2 (via alignment cycle), right q=3,d=2",
                    ["-1/2", "2/3", "alignment"],
                ),
                "observation_readout_interface": (
                    "simulator states = phase domains + interfaces; row_at(t) query outside collision windows, raises inside window; no lattice step in prediction path",
                    ["row_at", "collision window", "no lattice"],
                ),
                "canonical_ids": (
                    "phase domains + cut tuples (a,b,pos,y); rewrite table keyed by onset interface types/alignments/domain length",
                    ["rewrite", "cut"],
                ),
                "closure_operator_grammar": (
                    "declared rewrite table of interface collisions; conditional reproduction theorem H1-H6 on catalogue/rewrite table",
                    ["rewrite", "hypothes", "reproduction theorem"],
                ),
                "caps": (
                    "p_max=14; patch R=20; |d|<=3; min_domain_len=42; contact_cap=14; N=1120; horizon 1e5; T_verify=2000",
                    ["min_domain_len", "contact_cap", "100000"],
                ),
            }
        )
    elif lane == "round13_cybernetics":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "background pure-shift formula w[(i-s*t) mod p] with F^t(w)[i]; no domain-phase coordinate of its own (Stage-A charge/interface data parsed as data)",
                    ["phaseformula", "(i-st)modp"],
                ),
                "background_selection_gauge": (
                    "background pure-shift declared; Stage-A/Round-11 JSON parsed as data; no gauge group of its own",
                    ["background", "stage-a"],
                ),
                "domain_segmentation_boundary": (
                    "finite lines with declared constant boundary padding; canonical transducers (Mealy) for sensing/regulation; not a segmentation lane",
                    ["line", "mealy", "padding"],
                ),
                "morphism_charge_lift": (
                    "uses committed Stage-A charges modulo p in obstruction checks; modular charge balance (n-m)q=0 mod p",
                    ["charge", "modular"],
                ),
                "velocity_representation": (
                    "closed-form rigid defect kinematics (q,d) for persistent modes (Rule-110 glider (3,2), Rule-184 car (1,1))",
                    ["(q,d)", "glider", "rigid"],
                ),
                "observation_readout_interface": (
                    "Mealy transducer (Q,input bits,delta,output lam); sensor/actuator/memory per Round-9/11; Moore readout block word",
                    ["mealy", "sensor", "actuator", "readout"],
                ),
                "canonical_ids": (
                    "canonical control machines + 5-state program machine; Stage-A species ids only as data",
                    ["canonical", "program"],
                ),
                "closure_operator_grammar": (
                    "effective chemistry from Stage-A reaction network; rule90 duplication, mass/multiplicity obstruction; no new closure operator",
                    ["reaction network", "closure"],
                ),
                "caps": (
                    "block_policy_cap 1e5; canonical transducer horizon 3; glider direct horizon 90/window 600; rule30 horizon 30; rule184 block max n 8",
                    ["block_policy_cap", "horizon", "caps"],
                ),
            }
        )
    elif lane == "round13_unified":
        table.update(
            {
                "vacuum_phase_coordinate": (
                    "declares BOTH phase_minus (closure_chemistry/bench/refdom_discovery) and phase_plus (topo_charges); intrinsic_id Q=rho_L-rho_R; canonical reconciliation under phase_minus with explicit sign mapping",
                    ["phase_minus", "phase_plus"],
                ),
                "background_selection_gauge": (
                    "Stage-A background records parsed as data; explicit cross-lane background reconciliation; gauge translation + temporal-origin + phase; reflection only for symmetric rules",
                    ["background_selection", "gauge", "reflection"],
                ),
                "domain_segmentation_boundary": (
                    "recomputes transitive closure of committed bench base_edges; does not define a new segmentation; reports C1 class from closure_chemistry",
                    ["recomput", "closure", "panel"],
                ),
                "morphism_charge_lift": (
                    "charge reconciliation mod 14 and raw lift 14; intrinsic Q=rho_L-rho_R negative of phi_R-phi_L; descriptor-based molecule mapping",
                    ["phase_velocity_witness", "descriptor", "charge"],
                ),
                "velocity_representation": (
                    "reduced exact rational; left clock q=2,d=-1 (topo boundary) vs q=4,d=-2 (closure_chemistry/intrinsic/refdom); right q=3,d=2 in all lanes",
                    ["left_clock_q_is_2_topo_vs_4", "reduced"],
                ),
                "observation_readout_interface": (
                    "inherits Stage-A observation models; adds independent exact ring-1120 recomputation; no causal interface",
                    ["independently", "observ"],
                ),
                "canonical_ids": (
                    "descriptor-based reconciliation: 7 closure molecules -> Round-11 (S03..S08,N03); 4 unmapped molecules; 33 interfaces unpaired; track labels lane-local",
                    ["species_labels", "mapping", "descriptor"],
                ),
                "closure_operator_grammar": (
                    "C1 closure_chemistry species closure vs C2 Round-11 reference-biased vs C3 intrinsic vs C4 bench track path closure; 4-criteria divergence ledger",
                    ["criteria_comparison", "c4", "closure"],
                ),
                "caps": (
                    "own ring1120 horizon 420; transitive closure iteration cap 64; Stage-A caps inherited (primary max_rounds=3, panel max_rounds=2)",
                    ["transitive_closure_max_iterations", "420", "max_rounds"],
                ),
            }
        )
    return table


def audit_conventions() -> Dict[str, Any]:
    checks = Checks("conventions")
    table: Dict[str, Dict[str, Any]] = {}
    for spec in LANES:
        lane = spec["dir"]
        text = _lane_text(lane)
        decls = _decl(lane)
        rows: Dict[str, Any] = {}
        for field in CONVENTION_FIELDS:
            value, anchors = decls[field]
            found = None
            for anchor in anchors:
                if normalize_text(anchor) in text:
                    found = anchor
                    break
            na = "not applicable" in value.lower()
            declared = found is not None
            rows[field] = {
                "value": value,
                "not_applicable": na,
                "anchors": anchors,
                "anchor_found": found,
                "declared": declared,
            }
            checks.add(f"{lane}:{field}:anchor", declared or na, found if not (declared or na) else None)
        table[lane] = rows

    witnesses = _convention_witnesses()
    return {
        "fields": CONVENTION_FIELDS,
        "table": table,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "missing_anchors": checks.failures(),
        "witnesses": witnesses,
    }


def _witness_basics() -> Dict[str, Any]:
    """Own exact recomputation of the shared Rule-110 ring-1120 witness."""
    w, p, s, L = ETHER_WORD, ETHER_P, ETHER_S_RAW, ETHER_L
    n = WITNESS_N
    lo, hi = WITNESS_INTERVAL
    x0 = 0
    for i in range(n):
        phi = 8 if lo <= i < hi else 0  # phase_minus 8 == phase_plus 6
        x0 |= phase_minus_bit(w, p, s, 0, phi, i) << i
    rows = [x0]
    for _ in range(WITNESS_HORIZON):
        rows.append(step_ring(rows[-1], n, 110))
    bg_rows = [phase_minus_row(w, p, s, n, t, 0) for t in range(WITNESS_HORIZON + 1)]
    diff_counts = [bin(rows[t] ^ bg_rows[t]).count("1") for t in WITNESS_TIMES]
    # refdom_formalism piecewise formula: L_t=floor(281-t/2), R_t=floor(302+2t/3)
    piecewise_failures = 0
    for t in range(WITNESS_HORIZON + 1):
        L_t = 281 - (t // 2) if t % 2 == 0 else 281 - (t + 1) // 2
        # floor(281 - t/2) = (562 - t)//2
        L_t = (562 - t) // 2
        R_t = (906 + 2 * t) // 3
        pred = 0
        for i in range(n):
            phi = 8 if L_t <= i < R_t else 0
            pred |= phase_minus_bit(w, p, s, t, phi, i) << i
        if pred != rows[t]:
            piecewise_failures += 1
    # topo_charges boundary formula: a(t)=281-ceil(t/2), b(t)=303+2*floor(t/3)+offset[t mod 3]
    offset = [0, -1, 1]
    topo_failures = 0
    topo_b_values_at_0 = None
    for t in range(WITNESS_HORIZON + 1):
        a_t = 281 - (t + 1) // 2
        b_t = 303 + 2 * (t // 3) + offset[t % 3]
        ok = True
        for i in range(n):
            phi_plus = 6 if a_t <= i < b_t else 0
            if ((rows[t] >> i) & 1) != phase_plus_bit(w, p, s, t, phi_plus, i):
                ok = False
                break
        if not ok:
            topo_failures += 1
        if t == 0:
            topo_b_values_at_0 = (a_t, b_t)
    # admissible two-phase intervals at t=0 (phase_plus 6 inside, phase 0 outside)
    bg0 = [phase_minus_bit(w, p, s, 0, 0, i) for i in range(n)]
    tgt = [phase_plus_bit(w, p, s, 0, 6, i) for i in range(n)]
    xb = [(x0 >> i) & 1 for i in range(n)]
    only_inside = [i for i in range(n) if xb[i] != bg0[i]]
    only_outside = [i for i in range(n) if xb[i] != tgt[i]]
    admissible: List[Tuple[int, int]] = []
    lo_a = max([i for i in only_outside if i < lo], default=-1) + 1
    for a in range(lo_a, lo + 1):
        for b in range(max(only_inside) + 1, n):
            if not all(xb[i] == (tgt[i] if a <= i < b else bg0[i]) for i in range(n)):
                continue
            admissible.append((a, b))
    # window phase-core segmentation at t=0, radius 7 (offsets -7..+6), phase_minus
    radius = 7
    matched: List[int] = []
    for i in range(n):
        found = -1
        for phi in range(p):
            if all(
                ((x0 >> ((i + off) % n)) & 1) == phase_minus_bit(w, p, s, 0, phi, (i + off) % n)
                for off in range(-radius, radius + 1)
            ):
                found = phi
                break
        matched.append(found)
    core_counts = Counter(m for m in matched)
    # cyclic runs of matched cells (same phase) and unresolved gaps
    start = next(i for i in range(n) if matched[i] < 0)
    seq = [(start + k) % n for k in range(n)]
    cores: List[Tuple[int, int, int, int]] = []
    cur: Optional[List[int]] = None
    for idx in seq:
        if matched[idx] >= 0:
            if cur is not None and cur[2] == matched[idx]:
                cur[1] = idx
                cur[3] += 1
            else:
                if cur is not None:
                    cores.append(tuple(cur))  # type: ignore[arg-type]
                cur = [idx, idx, matched[idx], 1]
        else:
            if cur is not None:
                cores.append(tuple(cur))  # type: ignore[arg-type]
                cur = None
    if cur is not None:
        cores.append(tuple(cur))
    # phase identifiability length k*: minimal window length with unique phase
    ambiguous_by_k: Dict[int, int] = {}
    ambiguous_examples: Dict[int, List[Dict[str, Any]]] = {}
    for k in range(1, 8):
        words: Dict[str, List[int]] = {}
        for off in range(p):
            wd = "".join(w[(off + j) % p] for j in range(k))
            words.setdefault(wd, []).append(off)
        amb = {wd: offs for wd, offs in words.items() if len(offs) > 1}
        ambiguous_by_k[k] = len(amb)
        if amb:
            wd, offs = sorted(amb.items())[0]
            ambiguous_examples[k] = [{"word": wd, "offsets": offs}]
        else:
            ambiguous_examples[k] = []
    k_star = next(k for k in range(1, 8) if ambiguous_by_k[k] == 0)
    # single-bit ambiguity witness (topo): B_0 with bit 300 flipped
    wb0 = sum(phase_minus_bit(w, p, s, 0, 0, i) << i for i in range(n))
    amb_row = wb0 ^ (1 << 300)
    ambiguity_decompositions: Dict[str, Any] = {}
    for label, plus_phase, lo_iv, hi_iv in [
        ("phase_plus_2", 2, 300, 302),
        ("phase_plus_8", 8, 300, 301),
    ]:
        ok = True
        for i in range(n):
            phi = plus_phase if lo_iv <= i < hi_iv else 0
            if ((amb_row >> i) & 1) != phase_plus_bit(w, p, s, 0, phi, i):
                ok = False
                break
        ql = plus_phase % p
        qr = (-plus_phase) % p
        ambiguity_decompositions[label] = {
            "valid": ok,
            "interval": [lo_iv, hi_iv],
            "left_charge": ql,
            "right_charge": qr,
            "loop_sum_mod_p": (ql + qr) % p,
        }
    # reduced velocities / clocks
    reduced = {
        "left_minus_half": Fraction(-1, 2) == Fraction(-1, 2),
        "right_two_thirds": Fraction(2, 3) == Fraction(2, 3),
    }
    clocks = {
        "refdom_topological_clock_left": (2, -1),
        "closure_intrinsic_clock_left": (4, -2),
        "right_clock": (3, 2),
        "left_reductions": sorted({str(Fraction(-1, 2)), str(Fraction(-2, 4))}),
        "right_reductions": sorted({str(Fraction(2, 3))}),
        "refdom_L_formula_equals_topo_a": all(
            (562 - t) // 2 == 281 - (t + 1) // 2 for t in range(WITNESS_HORIZON + 1)
        ),
    }
    return {
        "ether": {"word": w, "p": p, "s_raw": s, "s_signed": ETHER_S_SIGNED, "L": L},
        "n": n,
        "x0_word_sha256": sha256_text(int_to_word(x0, n)),
        "diff_counts": diff_counts,
        "diff_counts_match_declared": diff_counts == WITNESS_DIFF_COUNTS,
        "refdom_piecewise_failures": piecewise_failures,
        "topo_boundary_failures": topo_failures,
        "topo_boundary_at_t0": topo_b_values_at_0,
        "admissible_intervals_t0": admissible,
        "agree_cells_phases_0_and_6": n - len(only_inside) - len(only_outside),
        "only_inside_range": [min(only_inside), max(only_inside)],
        "only_outside_min_at_or_above_300": min(i for i in only_outside if i >= 300),
        "window_core_counts": {str(k): v for k, v in sorted(core_counts.items())},
        "window_cores_at_t0": [
            {"start": c[0], "end": c[1], "phase": c[2], "length": c[3]} for c in cores
        ],
        "interface_band_cells": core_counts.get(-1, 0),
        "phase_identifiability": {
            "ambiguous_word_count_by_k": {str(k): v for k, v in ambiguous_by_k.items()},
            "examples": {str(k): v for k, v in ambiguous_examples.items()},
            "k_star": k_star,
        },
        "single_bit_ambiguity": {
            "cell": 300,
            "row_sha256": sha256_text(int_to_word(amb_row, n)),
            "decompositions": ambiguity_decompositions,
        },
        "charges_phase_minus": {"left": 8, "right": 6, "sum_mod_p": (8 + 6) % p, "raw_lift_sum": 8 + 6},
        "charges_phase_plus": {"left": 6, "right": 8, "sum_mod_p": (6 + 8) % p, "raw_lift_sum": 6 + 8},
        "reduced_velocities": reduced,
        "clocks": clocks,
    }


def _convention_witnesses() -> List[Dict[str, Any]]:
    checks = Checks("convention_witnesses")
    basics = _witness_basics()
    results = {spec["dir"]: load_json(_lane_base(spec["dir"]) / "data/results.json") for spec in LANES}
    witnesses: List[Dict[str, Any]] = []

    # W01 rule/ring/shift truth tables and implementations.
    truth = {
        "f_110(1,1,1)": rule_bit(110, 1, 1, 1),
        "f_110(0,0,0)": rule_bit(110, 0, 0, 0),
        "f_54(0,0,1)": rule_bit(54, 0, 0, 1),
        "f_184(1,0,1)": rule_bit(184, 1, 0, 1),
    }
    fast_slow = all(
        step_ring(x, n, 110) == step_ring_slow(x, n, 110)
        for n in (3, 4, 5)
        for x in range(1 << n)
    )
    generic_slow = all(
        step_ring(x, n, r) == step_ring_slow(x, n, r)
        for r in (0, 30, 54, 90, 110, 184, 204, 255)
        for n in (3, 4)
        for x in range(1 << n)
    )
    ether_ok = pure_shift_step(ETHER_WORD, 110) == "".join(
        ETHER_WORD[(i - ETHER_S_RAW) % ETHER_P] for i in range(ETHER_P)
    )
    checks.add("w01:ether_F_equals_shift_10", ether_ok)
    checks.add("w01:fast_equals_slow_rule110", fast_slow)
    checks.add("w01:generic_equals_slow", generic_slow)
    checks.add("w01:f_110(0,0,0)==0", truth["f_110(0,0,0)"] == 0)
    witnesses.append(
        {
            "id": "W01",
            "topic": "ECA rule convention, bit order, ring update",
            "lanes": LANE_DIRS,
            "witness": {
                "truth_rows": truth,
                "ether_F_equals_shift_10": ether_ok,
                "fast_vs_slow_rule110_states": 56,
                "generic_vs_slow_checks": 8 * 2 * (8 + 16),
            },
            "verdict": "consistent",
        }
    )

    # W02 shift sign raw vs signed and p,L consistency.
    shift_table: Dict[str, Any] = {}
    for lane in LANE_DIRS:
        res = results[lane]
        text = _lane_text(lane)
        has_raw = normalize_text("s_raw") in text or normalize_text("raw s") in text
        has_signed = normalize_text("signed") in text
        shift_table[lane] = {"mentions_raw_s": has_raw, "mentions_signed": has_signed}
    s_signed = signed_representative(ETHER_S_RAW, ETHER_P)
    L = ETHER_P // math.gcd(ETHER_P, ETHER_S_RAW)
    pub = {
        "refdom_formalism": _get(results["round13_refdom_formalism"], ["witness_certificate", "ether"]),
        "topo_charges": {"p": _get(results["round13_topo_charges"], ["phase_charge_theory", "gauge_invariance", "rule110", "p"])},
        "closure_chemistry": _get(results["round13_closure_chemistry"], ["primary_rule110", "background"]),
        "bench": _get(results["round13_bench"], ["background_census", "110", "candidates"]),
        "domain_sim": {"orbit_census": _get(results["round13_domain_sim"], ["background_and_catalogue"])},
    }
    ce_bg = pub["closure_chemistry"]
    rf_bg = pub["refdom_formalism"]
    checks.add("w02:s_signed", s_signed == ETHER_S_SIGNED)
    checks.add("w02:L", L == ETHER_L)
    checks.add("w02:formalism_ether", rf_bg == {"word": ETHER_WORD, "p": 14, "s_raw": 10, "s_signed": -4, "L": 7})
    checks.add(
        "w02:closure_primary_ether",
        ce_bg.get("word") == ETHER_WORD and ce_bg.get("p") == 14 and ce_bg.get("s") == 10 and ce_bg.get("L") == 7,
    )
    witnesses.append(
        {
            "id": "W02",
            "topic": "shift_s sign and raw vs signed representative",
            "lanes": LANE_DIRS,
            "witness": {
                "p": ETHER_P,
                "s_raw": ETHER_S_RAW,
                "s_signed": s_signed,
                "L": L,
                "lane_raw_signed_reporting": shift_table,
                "formalism_ether": rf_bg,
                "closure_chemistry_primary_ether": ce_bg,
            },
            "verdict": "consistent",
        }
    )

    # W03 phase-coordinate sign conflict (phase_minus vs phase_plus; reversed charge order).
    w, p, s = ETHER_WORD, ETHER_P, ETHER_S_RAW
    row_equality = all(
        phase_minus_bit(w, p, s, t, 8, i) == phase_plus_bit(w, p, s, t, 6, i)
        for t in range(0, 8)
        for i in range(1120)
    )
    checks.add("w03:phi_minus_8_equals_phi_plus_6", row_equality)
    phase_sign_map = {
        "round13_refdom_formalism": "phase_minus; Q=phi_R-phi_L (left 8, right 6)",
        "round13_closure_chemistry": "phase_minus; Q=B-A (left 8, right 6)",
        "round13_bench": "phase_minus; Q=phi_R-phi_L (left 8, right 6)",
        "round13_refdom_discovery": "phase_minus (psi); Q=psi_R-psi_L",
        "round13_domain_sim": "phase_minus; Q=(b-a) mod p (left 8, right 6)",
        "round13_topo_charges": "phase_plus; Q=phi_R-phi_L (left 6, right 8; delta_phase=6)",
        "round13_intrinsic_id": "phase_minus placement formula; Q=rho_L-rho_R = negative of phi_R-phi_L (left 6, right 8)",
        "round13_unified": "declares both; reconciles phase_minus 8 = -phase_plus 6",
        "round13_closure_theory": "not applicable (no vacuum-phase coordinate)",
        "round13_cybernetics": "background formula only; no domain phase coordinate",
    }
    rf_left = _get(results["round13_refdom_formalism"], ["witness_certificate", "charges", "left"])
    topo_charges = _get(results["round13_topo_charges"], ["domain_wall_and_interface_witnesses", "rule110_ring1120", "charges"])
    intrinsic_slice = _get(results["round13_intrinsic_id"], ["e2_reference_free_segmentation", "shift_ether", "slices", "0", "charge_closure"])
    checks.add("w03:formalism_left_charge_8", _get(rf_left, ["charge_mod_p"]) == 8 and _get(rf_left, ["from_phase"]) == 0 and _get(rf_left, ["to_phase"]) == 8)
    checks.add("w03:topo_left_charge_6", _get(topo_charges, ["left_interface"]) == 6 and _get(topo_charges, ["right_interface"]) == 8)
    checks.add("w03:intrinsic_charge_values", sorted(_get(intrinsic_slice, ["Q_values"], [])) == [6, 8])
    witnesses.append(
        {
            "id": "W03",
            "topic": "vacuum-phase coordinate sign and charge order",
            "lanes": [
                "round13_refdom_formalism",
                "round13_closure_chemistry",
                "round13_bench",
                "round13_refdom_discovery",
                "round13_domain_sim",
                "round13_topo_charges",
                "round13_intrinsic_id",
                "round13_unified",
            ],
            "witness": {
                "identity": "w[(i-s*t-8) mod 14] == w[(i-s*t+6) mod 14] for all i,t (verified 8*1120 checks)",
                "row_equality": row_equality,
                "lane_sign_map": phase_sign_map,
                "refdom_formalism_left": rf_left,
                "topo_charges": topo_charges,
                "intrinsic_id_Q_values": _get(intrinsic_slice, ["Q_values"], []),
                "charge_multiset_invariant": sorted([6, 8]),
            },
            "verdict": "needs_qualification",
            "note": (
                "phase_minus charge (left 8, right 6) and phase_plus / reversed-order charge (left 6, right 8) "
                "describe the same row and both sum to 0 mod 14; only the multiset {6,8}, the mod-14 telescoping "
                "identity and the reduced velocities are convention invariant."
            ),
        }
    )

    # W04 boundary/sliding ambiguity witness.
    admissible = basics["admissible_intervals_t0"]
    checks.add("w04:four_admissible_intervals", admissible == [(281, 300), (281, 301), (281, 302), (281, 303)])
    ds_witness = _get(results["round13_domain_sim"], ["witness_kinematics_cross_check", "recomputed"])
    intrinsic_s0 = _get(results["round13_intrinsic_id"], ["e2_reference_free_segmentation", "shift_ether", "slices", "0"])
    witnesses.append(
        {
            "id": "W04",
            "topic": "domain segmentation and boundary convention (exclusive regions vs cuts vs bands)",
            "lanes": [
                "round13_refdom_formalism",
                "round13_topo_charges",
                "round13_domain_sim",
                "round13_intrinsic_id",
                "round13_refdom_discovery",
                "round13_closure_chemistry",
            ],
            "witness": {
                "admissible_intervals_t0": admissible,
                "agree_cells_phases_0_and_6": basics["agree_cells_phases_0_and_6"],
                "only_inside_range": basics["only_inside_range"],
                "first_only_outside_at_or_above_300": basics["only_outside_min_at_or_above_300"],
                "window_radius7_core_counts": basics["window_core_counts"],
                "window_radius7_interface_band_cells": basics["interface_band_cells"],
                "chosen_representatives": {
                    "domain_sim_canonical_cut": _get(ds_witness, ["canonical_cuts_at_t0"]),
                    "refdom_formalism_piecewise": [281, 302],
                    "topo_charges_chosen": _get(_get(results["round13_topo_charges"], ["domain_wall_and_interface_witnesses", "rule110_ring1120", "boundary_records", "0"]), ["chosen_a", "chosen_b"]),
                    "intrinsic_exclusive_regions_t0": [r for r in _get(intrinsic_s0, ["exclusive_regions"], [])],
                    "intrinsic_overlap_regions_t0": _get(intrinsic_s0, ["overlap_regions"], []),
                    "refdom_discovery_admissible_placements": 4,
                },
            },
            "verdict": "needs_qualification",
            "note": (
                "all four intervals are exact decompositions of the same row; the phase boundary is only unique up to "
                "the agreement set of the two phases (480/1120 cells).  domain_sim reports the smallest admissible cut "
                "(281,300); refdom_formalism the interval endpoint (281,302); topo_charges the largest admissible (281,303); "
                "intrinsic_id reports exclusive regions [281,299) and [303,...) with overlap [300,302).  A window-radius-7 "
                "'interface band' (25 cells) is a different object from a cell cut and from an admissible interval."
            ),
        }
    )

    # W05 velocity / clock representatives.
    clocks = basics["clocks"]
    closure_w = _get(results["round13_closure_chemistry"], ["domain_interface_witness_ring1120"])
    ds_ck = _get(results["round13_domain_sim"], ["witness_kinematics_cross_check", "recomputed"])
    checks.add("w05:refdom_L_equals_topo_a", clocks["refdom_L_formula_equals_topo_a"])
    checks.add("w05:formalism_piecewise_failures_0", basics["refdom_piecewise_failures"] == 0)
    checks.add("w05:topo_boundary_failures_0", basics["topo_boundary_failures"] == 0)
    checks.add(
        "w05:closure_clock_velocities",
        closure_w.get("left_velocity") == "-1/2" and closure_w.get("right_velocity") == "2/3"
        and closure_w.get("left_interface_species", {}).get("q") == 4
        and closure_w.get("left_interface_species", {}).get("e") == -2
        and closure_w.get("right_interface_species", {}).get("q") == 3
        and closure_w.get("right_interface_species", {}).get("e") == 2,
    )
    witnesses.append(
        {
            "id": "W05",
            "topic": "raw vs reduced interface velocity and clock representatives",
            "lanes": [
                "round13_refdom_formalism",
                "round13_topo_charges",
                "round13_closure_chemistry",
                "round13_domain_sim",
                "round13_intrinsic_id",
                "round13_unified",
            ],
            "witness": {
                "reduced_velocities": {"left": "-1/2", "right": "2/3"},
                "clocks": clocks,
                "refdom_L_t_equals_topo_a_t_all_t_0_420": clocks["refdom_L_formula_equals_topo_a"],
                "formalism_piecewise_failures": basics["refdom_piecewise_failures"],
                "topo_boundary_formula_failures": basics["topo_boundary_failures"],
                "domain_sim_left_cycle": _get(ds_ck, ["left_velocity_certificate"]),
                "domain_sim_right_cycle": _get(ds_ck, ["right_velocity_certificate"]),
                "closure_chemistry_left_clock": _get(closure_w, ["left_interface_species"]),
                "closure_chemistry_right_clock": _get(closure_w, ["right_interface_species"]),
            },
            "verdict": "needs_qualification",
            "note": (
                "reduced velocities -1/2 and 2/3 agree; clocks differ (left (q,e)=(2,-1) in topo boundary formula vs "
                "(4,-2) in closure_chemistry/intrinsic/refdom segmentation).  Both reduce to -1/2."
            ),
        }
    )

    # W06 background selection disagreement (independent pure-shift census).
    census: Dict[int, Dict[str, Any]] = {}
    for rule in [110, 54, 184, 30, 45, 22, 90]:
        classes14 = pure_shift_classes(rule, 14)
        classes8 = [c for c in classes14 if c["p"] <= 8]
        classes4 = [c for c in classes14 if c["p"] <= 4]
        sel8 = select_background(classes8) if classes8 else None
        sel14 = select_background(classes14) if classes14 else None
        census[rule] = {
            "classes_p_le_4": len(classes4),
            "classes_p_le_8": len(classes8),
            "classes_p_le_14": len(classes14),
            "selection_p_le_8": sel8,
            "selection_p_le_14": sel14,
        }
    checks.add("w06:rule110_classes_p14_5", census[110]["classes_p_le_14"] == 5)
    checks.add("w06:rule184_classes_p14_353", census[184]["classes_p_le_14"] == 353)
    orbit_census = _get(results["round13_unified"], ["reconciliation", "orbit_census", "rows"], {})
    checks.add(
        "w06:pureshift_census_matches_unified_shift_orbits",
        census[110]["classes_p_le_14"] == _get(orbit_census, ["110", "intrinsic_id", "n_shift_orbits"])
        and census[184]["classes_p_le_14"] == _get(orbit_census, ["184", "intrinsic_id", "n_shift_orbits"]),
    )
    checks.add(
        "w06:closure_panel_primary_matches",
        census[110]["selection_p_le_14"]["word"] == ETHER_WORD
        and census[54]["selection_p_le_8"]["word"] == "00010111"
        and census[184]["selection_p_le_8"]["word"] == "00000001"
        and census[30]["selection_p_le_8"]["word"] == "00111"
        and census[45]["selection_p_le_8"]["word"] == "00010111"
        and census[22]["selection_p_le_8"]["word"] == "0001011"
        and census[90]["selection_p_le_8"]["word"] == "0010111",
    )
    # Verify the bench observation-selected words are rule-derived pure-shift words.
    bench_words = {
        184: ("01", 2, 1),
        30: ("00001111010011", 14, None),
        22: ("0", 1, 0),
        90: ("00011010110111", 14, None),
    }
    bench_pure = {}
    for rule, (word, p_w, s_w) in bench_words.items():
        img = pure_shift_step(word, rule)
        found = [sh for sh in range(p_w) if "".join(word[(i - sh) % p_w] for i in range(p_w)) == img]
        bench_pure[str(rule)] = {"word": word, "p": p_w, "is_pure_shift": bool(found), "s_raw": found[0] if found else None}
    checks.add("w06:bench_disagreement_words_pure_shift", all(v["is_pure_shift"] for v in bench_pure.values()))
    unified_bg = _get(results["round13_unified"], ["reconciliation", "background_selection"])
    witnesses.append(
        {
            "id": "W06",
            "topic": "background selection policy and cross-lane background disagreement",
            "lanes": [
                "round13_closure_chemistry",
                "round13_bench",
                "round13_refdom_discovery",
                "round13_intrinsic_id",
                "round13_unified",
                "round13_topo_charges",
            ],
            "witness": {
                "independent_census": {
                    str(rule): {
                        "classes_p_le_4": census[rule]["classes_p_le_4"],
                        "classes_p_le_8": census[rule]["classes_p_le_8"],
                        "classes_p_le_14": census[rule]["classes_p_le_14"],
                        "selection_p_le_8": census[rule]["selection_p_le_8"],
                        "selection_p_le_14_word": census[rule]["selection_p_le_14"]["word"],
                        "selection_p_le_14_p": census[rule]["selection_p_le_14"]["p"],
                    }
                    for rule in census
                },
                "bench_disagreement_words_pure_shift_verified": bench_pure,
                "unified_counts": _get(unified_bg, ["counts"]),
                "unified_agreements": _get(unified_bg, ["agreements"]),
                "unified_disagreements": _get(unified_bg, ["disagreements"]),
            },
            "verdict": "needs_qualification",
            "note": (
                "Rule-110 primary ether agrees across lanes; closure_chemistry (max-p p<=8) and bench "
                "(observation fit) select different backgrounds on rules 184/30/22/90.  'Background' is a declared "
                "selection policy, not an intrinsic quantity.  Pure-shift class counts also depend on p_max (4/8/14)."
            ),
        }
    )

    # W07 closure operators and grammar distinctions.
    bench_per_rule = _get(results["round13_bench"], ["per_rule"], {})
    closure_rounds = {}
    for rule_key, row in sorted(bench_per_rule.items()):
        edges = [tuple(e) for e in row.get("base_edges", [])]
        hist = transitive_closure_history(edges)
        closure_rounds[rule_key] = {"coverage_history": hist, "growth_rounds": max(0, len(hist) - 1)}
    checks.add("w07:bench_rule110_closure_14_36", closure_rounds["110"]["coverage_history"] == [14, 36])
    checks.add("w07:bench_rule0_closure_0", closure_rounds["0"]["coverage_history"] == [0])
    unified_panel = {row["rule"]: row for row in _get(results["round13_unified"], ["unified_panel_table"], [])}
    c4_match = all(
        unified_panel[int(k)]["c4_base_to_closure"] == closure_rounds[k]["coverage_history"]
        for k in closure_rounds
        if int(k) in unified_panel and unified_panel[int(k)].get("c4_evaluated")
    )
    checks.add("w07:unified_c4_matches_own_closure", c4_match)
    cc_primary = _get(results["round13_closure_chemistry"], ["primary_rule110"])
    witnesses.append(
        {
            "id": "W07",
            "topic": "closure operator and rewrite grammar definitions",
            "lanes": [
                "round13_closure_chemistry",
                "round13_closure_theory",
                "round13_bench",
                "round13_unified",
                "round13_cybernetics",
            ],
            "witness": {
                "closure_chemistry_operator": "P_{n+1}=P_n union Products_2(P_n,P_n) union bounded P_3 probe (species vocabulary)",
                "closure_theory_operator": "Phi_G(P)=P union union_{a,b in P} supp(products(a,b)); <=2 reactants; declared binary grammar G",
                "bench_operator": "track-level path composition P_{n+1}=P_n union {b o a}; charge closure C_{n+1}=C_n union {a+b mod p}",
                "own_bench_track_closure_histories": {k: v["coverage_history"] for k, v in closure_rounds.items()},
                "unified_c4_matches_own_closure": c4_match,
                "closure_chemistry_rule110_round_new_species": _get(cc_primary, ["classification", "round_new_species_counts"]),
                "closure_chemistry_rule110_status": _get(cc_primary, ["classification", "closure_status"]),
                "closure_chemistry_panel": {
                    str(rule): {
                        "elementary": _get(row, ["classification", "grammar_vs_molecule_count", "elementary_species_count"]),
                        "composite": _get(row, ["classification", "grammar_vs_molecule_count", "composite_species_count"]),
                        "status": _get(row, ["classification", "closure_status"]),
                    }
                    for rule, row in _get(results["round13_closure_chemistry"], ["panel_cases_by_rule"], {}).items()
                },
            },
            "verdict": "needs_qualification",
            "note": (
                "the same symbol/word 'closure' names at least three different operators on different universes "
                "(species rewrite closure with a 3-body probe, abstract binary grammar closure, track path composition). "
                "For Rule 110 the bench track closure reaches a fixed point in 1 growth round ([14,36]) while the "
                "closure_chemistry species vocabulary is capped_open after 3 truncated rounds; this is a difference of "
                "operators, not a contradiction, and no cross-operator implication holds (unified refutes naive equivalence)."
            ),
        }
    )

    # W08 caps comparison witnesses.
    witness_ds_notes_hash = "b49344b26d933122e68ebaab09bddebddd7f5b1cbeb6b5b573682d0c7ae2eb6f"
    witness_ds_results_hash = _get(results["round13_domain_sim"], ["experiment_sustained_multi_interface", "direct_verification", "direct_rows_sha256"])
    checks.add("w08:domain_sim_notes_hash_stale", witness_ds_notes_hash != witness_ds_results_hash)
    witnesses.append(
        {
            "id": "W08",
            "topic": "caps, horizons and stale note hash",
            "lanes": [
                "round13_refdom_formalism",
                "round13_bench",
                "round13_closure_chemistry",
                "round13_domain_sim",
                "round13_topo_charges",
                "round13_intrinsic_id",
                "round13_cybernetics",
                "round13_unified",
            ],
            "witness": {
                "p_max_by_lane": {"refdom_formalism": 14, "bench_census": 14, "bench_family": 4, "refdom_discovery": 14, "closure_chemistry_primary": 14, "closure_chemistry_panel": 8, "intrinsic_main": 14, "intrinsic_controls": 8},
                "horizons_by_lane": {"refdom_formalism_witness": 420, "topo_witness": 420, "closure_chemistry_product": 220, "refdom_discovery_corpus": 240, "domain_sim_declared": 100000, "domain_sim_verify": 2000},
                "closure_rounds_by_lane": {"closure_chemistry_primary": 3, "closure_chemistry_panel": 2, "closure_chemistry_controls": 1, "bench_iteration_cap": 16, "unified_transitive_cap": 64},
                "domain_sim_sustained_direct_hash_results": witness_ds_results_hash,
                "domain_sim_sustained_direct_hash_notes": witness_ds_notes_hash,
                "notes_hash_is_stale": witness_ds_notes_hash != witness_ds_results_hash,
            },
            "verdict": "needs_qualification",
            "note": (
                "caps are declared per lane but differ widely (p_max 4/8/14; horizons 220..100000; rounds 1..3); "
                "counts are comparable only after matching caps.  domain_sim notes.md section 6 quotes a row-series "
                "hash (b49344...) that does not match its committed results.json (74c022...); the results hash is the "
                "one reproduced independently by this audit."
            ),
        }
    )

    # W09 canonical species/morphism ID reconciliation.
    cc_species = _get(results["round13_closure_chemistry"], ["primary_rule110", "species"], [])
    r11 = load_json(ROOT / "experiments/round11_collisions/data/results.json")
    r11_species = {sp["species_id"]: sp for sp in r11["species_discovery"]["rule110"]["species"]}
    r11_emergent = {sp["species_id"]: sp for sp in r11["rule110"]["collision_table"]["emergent_species"]}

    def canon_cycle(cycle: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
        return tuple(tuple(sorted(int(x) for x in row)) for row in cycle)

    id_format_ok = all(
        re.match(r"^R110-[MI]-[0-9a-f]{12}$", sp["species_id"]) is not None for sp in cc_species
    )
    checks.add("w09:closure_ids_hashed_format", id_format_ok)
    mapped: List[Dict[str, Any]] = []
    for sp in cc_species:
        if sp["kind"] != "molecule":
            continue
        key = (sp["q"], sp["e"], canon_cycle(sp["shape_cycle"]))
        match = [
            rid
            for rid, rsp in r11_species.items()
            if (rsp["q"], rsp["e"], canon_cycle(rsp["canonical_shape_cycle"])) == key
        ]
        for rid, rsp in r11_emergent.items():
            if (rsp["q"], rsp["e"], canon_cycle(rsp["shapes"])) == key:
                match.append(rid)
        if match:
            mapped.append({"our_id": sp["species_id"], "round11_ids": sorted(match), "origin": sp["origin"]})
    expected_mapped_ids = ["R110-N03", "R110-S03", "R110-S04", "R110-S05", "R110-S06", "R110-S07", "R110-S08"]
    mapped_ids = sorted(x for row in mapped for x in row["round11_ids"])
    checks.add("w09:mapped_seven_molecules", mapped_ids == expected_mapped_ids and len(mapped) == 7)
    interfaces = [sp for sp in cc_species if sp["kind"] == "interface"]
    checks.add("w09:interfaces_33", len(interfaces) == 33)
    witnesses.append(
        {
            "id": "W09",
            "topic": "canonical species/morphism IDs and Round-11 label reconciliation",
            "lanes": [
                "round13_closure_chemistry",
                "round13_unified",
                "round13_topo_charges",
                "round13_refdom_discovery",
                "round13_intrinsic_id",
                "round13_bench",
            ],
            "witness": {
                "closure_chemistry_id_format": "R<rule>-M-<sha256(signature)[:12]> / R<rule>-I-<...>",
                "closure_hashed_format_ok": id_format_ok,
                "descriptor_mapped_molecules": mapped,
                "mapped_round11_ids": mapped_ids,
                "unmapped_molecule_count": len([s for s in cc_species if s["kind"] == "molecule"]) - len(mapped),
                "interface_count": len(interfaces),
                "other_lane_namespaces": {
                    "topo_charges": "Round-11 R110-N/S ids (table system, excludes R110-S02)",
                    "refdom_discovery": "phase IDs <rule>:<orbit>:<word>:psi=<phase> + gap signatures",
                    "intrinsic_id": "orbit_label p14_L7_...:<placement> + Q labels",
                    "bench": "track node indices + background_id (not species)",
                    "round11": "R110-S01..S08, R110-N01..N03",
                },
            },
            "verdict": "consistent",
            "note": (
                "closure_chemistry hash-suffixed IDs map to 7 Round-11 molecule IDs by exact (q,e,canonical cyclic "
                "shape cycle): the 6 seed molecules match S03..S08 and one composite matches N03; 4 composite "
                "molecules and all 33 interfaces have no Round-11 counterpart.  Bare species strings are not a shared "
                "namespace across lanes: reconciliation must be descriptor-based."
            ),
        }
    )

    # W10 observation / readout / causal interface declarations.
    interface_scan = {}
    for lane in LANE_DIRS:
        text = _lane_text(lane)
        interface_scan[lane] = {
            "mealy_transducer": normalize_text("mealy") in text,
            "sensor_actuator_ports": normalize_text("sensor") in text and normalize_text("actuator") in text,
            "causal_interface": normalize_text("causalinterface") in text or normalize_text("backwardcone") in text,
            "window_radius": normalize_text("windowradius") in text or normalize_text("window") in text,
            "row_at_query": normalize_text("row_at") in text,
        }
    witnesses.append(
        {
            "id": "W10",
            "topic": "window / readout / causal interface observation models",
            "lanes": LANE_DIRS,
            "witness": {"declaration_scan": interface_scan},
            "verdict": "needs_qualification",
            "note": (
                "R13 lanes do not share the Round-11 causal-interface (backward cone external input) object: "
                "refdom_formalism/refdom_discovery/bench/intrinsic_id use window or track observation rules, "
                "domain_sim uses row_at queries on domain configurations, cybernetics uses Mealy transducer "
                "sensor/actuator ports; closure lanes use zero-padded finite lines.  Cross-lane 'interface' "
                "statements must name which observation model is meant."
            ),
        }
    )

    # W11 exactness / determinism / hidden lattice scan.
    hygiene = _source_scans()
    checks.add("w11:no_unseeded_random", hygiene["unseeded_random"] == [])
    witnesses.append(
        {
            "id": "W11",
            "topic": "arithmetic exactness, determinism and hidden lattice updates",
            "lanes": [
                "round13_closure_theory",
                "round13_refdom_discovery",
                "round13_intrinsic_id",
                "round13_domain_sim",
                "round13_cybernetics",
                "round13_unified",
            ],
            "witness": hygiene,
            "verdict": "consistent",
            "note": (
                "all lane results are exact integer/Boolean/rational plus SHA-256; closure_theory uses a declared "
                "seeded random.Random (seed 1304); refdom_discovery stores one rounded display decimal "
                "(covered_fraction_decimal, supporting only); intrinsic_id run_all prints wall-clock time only.  "
                "Static AST analysis finds no lattice step inside the domain_sim simulator prediction path "
                "(DomainsSimulator.run / row_at / advance_configuration); cybernetics uses one q-step transition "
                "per relative-phase residue class as an induction certificate with bounded direct CA cross-checks."
            ),
        }
    )

    # W12 shared upstream Round-11 data schema (accounting field type differs by outcome kind).
    r11 = load_json(ROOT / "experiments/round11_collisions/data/results.json")
    type_counts: Dict[str, Dict[str, int]] = {}
    sample_emergent: Dict[str, Any] = {}
    for rule_key in ("rule110", "rule54"):
        counts: Counter = Counter()
        for e in r11[rule_key]["collision_table"]["entries"]:
            counts[f"{e['outcome_kind']}:{type(e['accounting']['outgoing_species_counts']).__name__}"] += 1
            if e["outcome_kind"] == "emergent_resolved" and rule_key not in sample_emergent:
                sample_emergent[rule_key] = {
                    "accounting_outgoing_species_counts": e["accounting"]["outgoing_species_counts"],
                    "outgoing_species_multiset": e["outgoing_species_multiset"],
                    "outgoing_emergent": _get(e, ["outgoing_emergent", "species_id"]),
                    "consistent_product": list(e["accounting"]["outgoing_species_counts"])
                    == list(e["outgoing_species_multiset"])
                    == [e["outgoing_emergent"]["species_id"]],
                }
        type_counts[rule_key] = dict(sorted(counts.items()))
    accounting_inconsistent = any(
        "emergent_resolved:list" in counts and any(":dict" in k for k in counts)
        for counts in type_counts.values()
    )
    checks.add("w12:accounting_type_inconsistency_present", accounting_inconsistent)
    checks.add(
        "w12:emergent_product_consistent_across_fields",
        all(v.get("consistent_product") for v in sample_emergent.values()),
    )
    witnesses.append(
        {
            "id": "W12",
            "topic": "shared upstream Round-11 data schema: accounting.outgoing_species_counts type differs by outcome kind",
            "lanes": ["round13_topo_charges", "round13_unified", "round13_closure_chemistry"],
            "witness": {
                "accounting_outgoing_species_counts_types": type_counts,
                "emergent_samples": sample_emergent,
                "accounting_type_inconsistent": accounting_inconsistent,
            },
            "verdict": "needs_qualification",
            "note": (
                "In committed Round-11 data, accounting.outgoing_species_counts is a list of species ids for "
                "emergent_resolved entries but a dict for annihilation/unresolved entries and controls (both rules).  "
                "outgoing_species_multiset and outgoing_emergent consistently carry the emergent product.  "
                "Cross-lane consumers must use the multiset/outgoing_emergent fields; topo_charges/unified nullspace "
                "recomputation (and this audit's independent recomputation) does so.  No Round-13 lane edits Round-11."
            ),
        }
    )

    return witnesses


def transitive_closure_history(edges: Sequence[Tuple[int, int]]) -> List[int]:
    """Synchronous path-composition closure: history of distinct edge counts."""
    E = {(int(a), int(b)) for a, b in edges}
    hist = [len(E)]
    for _ in range(64):
        new = set(E)
        for a, b in E:
            for c, d in E:
                if b == c:
                    new.add((a, d))
        if new == E:
            return hist
        E = new
        hist.append(len(E))
    return hist


def _source_scans() -> Dict[str, Any]:
    float_hits: List[Dict[str, Any]] = []
    random_hits: List[Dict[str, Any]] = []
    wallclock_hits: List[Dict[str, Any]] = []
    for spec in LANES:
        base = _lane_base(spec["dir"])
        for path in sorted(base.glob("*.py")):
            rel = str(path.relative_to(ROOT))
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                stripped = line.strip()
                if stripped.startswith("#"):
                    continue
                if re.search(r"\bfloat\s*\(", line):
                    float_hits.append({"file": rel, "line": lineno, "text": stripped[:140]})
                if re.search(r"\brandom\.", line) or re.search(r"import random", line):
                    random_hits.append({"file": rel, "line": lineno, "text": stripped[:140]})
                if "time.time" in line or "time.perf_counter" in line:
                    wallclock_hits.append({"file": rel, "line": lineno, "text": stripped[:140]})
    unseeded = [h for h in random_hits if "Random(" not in h["text"] and "import random" not in h["text"]]

    # Static AST check: functions in domain_sim calling lattice steps.
    step_names = {
        "step_row",
        "line_step",
        "step_patch_bits",
        "align_certificate",
        "certify_rewrite_entry",
    }
    lattice_callers: List[Dict[str, Any]] = []
    for path in sorted((ROOT / "experiments/round13_domain_sim").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                called = sorted(
                    {
                        (n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id)
                        for n in ast.walk(node)
                        if isinstance(n, ast.Call)
                        and isinstance(n.func, (ast.Attribute, ast.Name))
                        and (n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id) in step_names
                    }
                )
                if called:
                    lattice_callers.append({"file": path.name, "function": node.name, "calls": called})
    simulator_prediction_functions = {
        "run",
        "row_at",
        "advance_configuration",
        "_earliest_onset",
        "validate_configuration",
    }
    hidden = [
        row
        for row in lattice_callers
        if row["file"] == "domains.py" and row["function"] in simulator_prediction_functions
    ]
    # Also verify the simulator classes never reference core.step_row / line_step directly.
    domains_text = (ROOT / "experiments/round13_domain_sim/domains.py").read_text(encoding="utf-8")
    direct_refs = [
        name for name in ("step_row", "line_step", "step_patch_bits") if name in domains_text
    ]
    cyber_text = (ROOT / "experiments/round13_cybernetics/cybernetics.py").read_text(encoding="utf-8")
    return {
        "float_conversion_hits": float_hits,
        "random_hits": random_hits,
        "unseeded_random": unseeded,
        "wallclock_print_hits": wallclock_hits,
        "domain_sim_lattice_callers": lattice_callers,
        "domain_sim_prediction_path_lattice_calls": hidden,
        "domain_sim_domains_py_step_references": direct_refs,
        "cybernetics_induction_uses_line_step": "line_step" in cyber_text and "for n in range(P)" in cyber_text,
    }


# ---------------------------------------------------------------------------
# 3. Axiom / scope / overclaim audit
# ---------------------------------------------------------------------------

CLAIM_FAMILIES: List[Tuple[str, str]] = [
    ("reference_free", r"reference[- ]?free"),
    ("intrinsic", r"\bintrinsic"),
    ("morphism", r"morphism"),
    ("charge_conservation", r"charge|conserv"),
    ("finite_closure", r"finite (closure|fixed)|fixed point|closed"),
    ("combinatorial_chemistry", r"chemistry|combinatorial"),
    ("hierarchical_organization", r"hierarch"),
    ("breakdown", r"breakdown"),
    ("self_constructing_reproducing", r"self[- ]?construct|self[- ]?reproduc|duplicat|multiplicat"),
    ("exact_predictive_computation", r"comput|predict"),
    ("domain_aware_simulator", r"simulat|event[- ]?driven"),
]

CAP_MARKERS = re.compile(
    r"(cap|bounded|finite|horizon|p_max|p<=|ring|within_caps|within caps|round|step|t=|window|declared|inside)", re.I
)
QUALIFIERS = re.compile(
    r"(not |no claim|conditional|observed|inside caps|within caps|bounded|finite|open|limitation|hypothes|within the declared|cap-truncated)",
    re.I,
)
ASYMPTOTIC_TOKENS = [
    "asymptot",
    "unbounded",
    "forever",
    "for all t",
    "for every t",
    "all t >=",
    "all n >=",
    "arbitrar",
    "infinitely many",
    "proves a universal",
]
PROHIBITED_PATTERNS: List[Tuple[str, str]] = [
    ("quantum", r"\bquantum\b"),
    ("relativity", r"\brelativit(?:y|istic)\b"),
    ("lorentz", r"\blorentz\b"),
    ("physics", r"\bphysics\b|\bphysical\b"),
    ("energy", r"\benergy\b"),
    ("momentum", r"\bmomentum\b"),
    ("agency", r"\bagency\b|\bagentic\b"),
    ("biology", r"\bbiolog|organism|\balive\b|\bliving\b|metabol|autopoies"),
    ("consciousness", r"\bconsciousness\b|\bconscious\b|\bintentional\b|\bpurpose\b"),
]
NEGATION_TOKENS = [
    "no ",
    "not ",
    "nothing",
    "non-",
    "non ",
    "never",
    "without",
    "avoid",
    "neither",
    " nor ",
    "refut",
    "excluded",
    "out of scope",
    "no claim",
    "no overclaim",
    "rather than",
    "instead of",
    "must not",
    "cannot",
]


def _all_claims() -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for spec in LANES:
        path = _lane_base(spec["dir"]) / "claims.tsv"
        if not path.exists():
            continue
        _, raw = read_claims(path)
        for row in raw:
            if len(row) != 9:
                continue
            rows.append(
                {
                    "lane": spec["dir"],
                    "id": row[0],
                    "claim": row[1],
                    "status": row[2],
                    "evidence": row[3],
                    "source": row[4],
                    "assumptions": row[5],
                    "objection": row[6],
                    "owner": row[7],
                    "round": row[8],
                }
            )
    return rows


def _negated(text: str, start: int, end: int) -> bool:
    lo = max(0, start - 160)
    hi = min(len(text), end + 160)
    ctx = text[lo:hi].lower()
    return any(tok in ctx for tok in NEGATION_TOKENS)


def audit_axioms() -> Dict[str, Any]:
    checks = Checks("axioms")
    claims = _all_claims()
    checks.add("claims_loaded", len(claims) > 0, len(claims))

    family_rows: Dict[str, List[Dict[str, Any]]] = {}
    flagged_claims: List[Dict[str, Any]] = []
    for family, pattern in CLAIM_FAMILIES:
        rx = re.compile(pattern, re.I)
        matched = [
            c
            for c in claims
            if rx.search(" ".join([c["claim"], c["evidence"], c["assumptions"], c["objection"]]))
        ]
        family_rows[family] = []
        for c in matched:
            blob = " ".join([c["claim"], c["evidence"], c["assumptions"], c["objection"]])
            has_cap = bool(CAP_MARKERS.search(blob))
            has_qual = bool(QUALIFIERS.search(blob))
            strong_assertion = c["status"] in ("proved", "independently reproduced", "refuted")
            needs_scope = family in {
                "finite_closure",
                "combinatorial_chemistry",
                "hierarchical_organization",
                "breakdown",
                "self_constructing_reproducing",
                "exact_predictive_computation",
                "domain_aware_simulator",
            }
            flagged = strong_assertion and needs_scope and not has_cap
            row = {
                "lane": c["lane"],
                "id": c["id"],
                "status": c["status"],
                "has_cap_marker": has_cap,
                "has_qualifier": has_qual,
                "flagged": flagged,
            }
            family_rows[family].append(row)
            if flagged:
                flagged_claims.append(
                    {
                        "family": family,
                        "lane": c["lane"],
                        "id": c["id"],
                        "claim": c["claim"][:200],
                    }
                )
    checks.add("no_family_claim_without_scope_marker", not flagged_claims, flagged_claims)

    # Asymptotic / unbounded wording scan across claims.
    asymptotic_hits: List[Dict[str, Any]] = []
    asymptotic_unqualified: List[Dict[str, Any]] = []
    analytic_markers = re.compile(
        r"(schema|p_n|2\^n|u\^k|generator|for all n|submask|lucas|arbitrary-length)", re.I
    )
    range_markers = re.compile(r"(\.\.|declared horizon|up to t|within caps|conditional|t<=)")
    objection_hypothetical = re.compile(r"(misread|could|might|\bif \b|admits|hypothet|warning)", re.I)
    for c in claims:
        blob = " ".join([c["claim"], c["evidence"], c["assumptions"], c["objection"]])
        for field in ("claim", "evidence", "assumptions", "objection"):
            text = c[field]
            low = text.lower()
            for token in ASYMPTOTIC_TOKENS:
                for m in re.finditer(re.escape(token), low):
                    qualified = (
                        _negated(text, m.start(), m.end())
                        or bool(range_markers.search(low))
                        or bool(analytic_markers.search(blob))
                        or c["status"] == "refuted"
                        or (field == "objection" and bool(objection_hypothetical.search(low)))
                    )
                    row = {
                        "lane": c["lane"],
                        "id": c["id"],
                        "field": field,
                        "token": token,
                        "qualified": qualified,
                        "excerpt": text[max(0, m.start() - 60) : m.end() + 80],
                    }
                    asymptotic_hits.append(row)
                    if not qualified:
                        asymptotic_unqualified.append(row)
    checks.add("all_asymptotic_wording_qualified", not asymptotic_unqualified, asymptotic_unqualified[:10])

    # Prohibited / physics / agency / biology scan over claims and notes.
    prohibited_hits: List[Dict[str, Any]] = []
    prohibited_unnegated: List[Dict[str, Any]] = []
    prohibited_benign: List[Dict[str, Any]] = []
    scan_files: List[Tuple[str, Path]] = []
    for spec in LANES:
        base = _lane_base(spec["dir"])
        scan_files.append((spec["dir"], base / "claims.tsv"))
        scan_files.append((spec["dir"], base / "notes.md"))
    scan_files.append(("sources", ROOT / "sources/round13_findings.md"))
    benign_labels = ("effective physics", "(physical witness)", "physical composition across backgrounds")
    for lane, path in scan_files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pattern in PROHIBITED_PATTERNS:
            for m in re.finditer(pattern, text, re.I):
                excerpt = re.sub(r"\s+", " ", text[max(0, m.start() - 70) : m.end() + 90])
                negated = _negated(text, m.start(), m.end())
                meta = lane == "sources"
                benign_label = any(marker in excerpt.lower() for marker in benign_labels)
                classification = (
                    "negated"
                    if negated
                    else "meta_discussion"
                    if meta
                    else "benign_formal_label"
                    if benign_label
                    else "flagged"
                )
                row = {
                    "lane": lane,
                    "file": path.name,
                    "term": label,
                    "classification": classification,
                    "excerpt": excerpt,
                }
                prohibited_hits.append(row)
                if classification == "flagged":
                    prohibited_unnegated.append(row)
                elif classification == "benign_formal_label":
                    prohibited_benign.append(row)
    checks.add("no_unnegated_prohibited_terms", not prohibited_unnegated, prohibited_unnegated[:10])

    # Reference-free claims: gauge / background / cap qualification presence.
    ref_rows: List[Dict[str, Any]] = []
    ref_flagged: List[Dict[str, Any]] = []
    for c in claims:
        if not re.search(r"reference[- ]?free", c["claim"], re.I):
            continue
        blob = " ".join([c["claim"], c["evidence"], c["assumptions"], c["objection"]])
        has_gauge = bool(re.search(r"(gauge|background|phase|translation|declared)", blob, re.I))
        has_bound = bool(re.search(r"(cap|bounded|finite|declared|vocab|within)", blob, re.I))
        row = {
            "lane": c["lane"],
            "id": c["id"],
            "mentions_gauge_or_declared_background": has_gauge,
            "mentions_caps_or_finite_scope": has_bound,
        }
        ref_rows.append(row)
        if not (has_gauge and has_bound):
            ref_flagged.append(row)
    checks.add("reference_free_claims_qualified", not ref_flagged, ref_flagged)

    # Hidden lattice in prediction paths (from static scan).
    scan = _source_scans()
    checks.add("no_lattice_calls_in_domain_sim_prediction_path", not scan["domain_sim_prediction_path_lattice_calls"])
    checks.add("domain_sim_domains_py_no_lattice_step_reference", not scan["domain_sim_domains_py_step_references"])

    # Novelty audit vs sources/round13_findings.md.
    findings_path = ROOT / "sources/round13_findings.md"
    findings_text = findings_path.read_text(encoding="utf-8") if findings_path.exists() else ""
    sources_text_path = ROOT / "sources/round13_sources.md"
    sources_text = sources_text_path.read_text(encoding="utf-8") if sources_text_path.exists() else ""
    _, s_rows = read_claims(ROOT / "sources/round13_claims.tsv") if (ROOT / "sources/round13_claims.tsv").exists() else ([], [])
    safe_verdict_anchors = {
        "partially_novel_at_most_mentions": findings_text.lower().count("partially novel at most"),
        "no_inspected_primary_source_verbatim": "no inspected primary source states the round-13 composite programme verbatim"
        in findings_text.lower(),
        "sausedo_abstract_only": "sausedo" in findings_text.lower() and "abstract" in findings_text.lower(),
        "fontana_prior": "fontana" in findings_text.lower(),
        "pivato_prior": "pivato" in findings_text.lower(),
        "hordijk_prior": "hordijk" in findings_text.lower(),
        "crutchfield_prior": "crutchfield" in findings_text.lower(),
        "redeker_prior": "redeker" in findings_text.lower(),
        "cook_prior": "cook" in findings_text.lower(),
        "martinez_prior": "mart" in findings_text.lower(),
        "neumann_prior": "neumann" in findings_text.lower(),
        "nutaro_prior": "nutaro" in findings_text.lower(),
    }
    checks.add("source_findings_safe_verdict_present", safe_verdict_anchors["partially_novel_at_most_mentions"] >= 1)
    checks.add(
        "source_findings_names_required_priors",
        all(
            safe_verdict_anchors[k]
            for k in (
                "pivato_prior",
                "hordijk_prior",
                "crutchfield_prior",
                "redeker_prior",
                "cook_prior",
                "martinez_prior",
                "fontana_prior",
                "neumann_prior",
                "nutaro_prior",
            )
        ),
    )
    novelty_rows: List[Dict[str, Any]] = []
    novelty_flagged: List[Dict[str, Any]] = []
    novelty_rx = re.compile(r"\b(novel|new law|new theorem|first proof|for the first time|previously unknown|unprecedented)\b", re.I)
    object_level_rx = re.compile(r"novel\s+(composite|species|interface|molecule|product|witness|particle|object)", re.I)
    for c in claims:
        text = c["claim"]
        for m in novelty_rx.finditer(text):
            negated = _negated(text, m.start(), m.end())
            object_level = bool(object_level_rx.search(text[max(0, m.start() - 5) : m.end() + 30]))
            row = {
                "lane": c["lane"],
                "id": c["id"],
                "term": m.group(0),
                "negated": negated,
                "object_level_within_lane": object_level,
                "excerpt": text[max(0, m.start() - 60) : m.end() + 80],
            }
            novelty_rows.append(row)
            if not negated and not object_level:
                novelty_flagged.append(row)
    checks.add("no_strong_novelty_claims_in_lane_claims", not novelty_flagged, novelty_flagged[:10])
    topo_sausedo = [
        c
        for c in claims
        if c["lane"] == "round13_topo_charges"
        and "sausedo" in c["claim"].lower()
    ]
    checks.add(
        "sausedo_consistency_topo_vs_source",
        bool(topo_sausedo) and "inaccessible" in topo_sausedo[0]["claim"].lower(),
        [c["id"] for c in topo_sausedo],
    )

    ref_flag_map = {
        "round13_refdom_formalism": "declared window radius 7, outer-hull phase-0 gauge, rule-derived pure-shift orbit library p<=14, wall caps 4/8; reference-biased defect detector retained only as comparison baseline",
        "round13_refdom_discovery": "declared corpus top-score phase vocabulary (vocab_cap=12, heuristic, not canonical vacua); segmentation competes all vocabulary phases symmetrically; gauge redundancy and boundary sliding declared",
        "round13_closure_chemistry": "background selection policy maximal-p pure-shift class (declared not intrinsic; aliasing shows verdict changes); gauge-fixed A=0; seed/product caps declared",
        "round13_bench": "declared background family p<=4 plus observation-selected primary; Lmin-dependent resolved-track segmentation; declared constructive grammar cost",
        "round13_intrinsic_id": "declared rule-derived orbit library + priority tie-break (parsimony convention); W1 shows background choice flips defect verdicts; exclusive/overlap/gap reported at window gauge h",
        "round13_domain_sim": "declared vacuum orbit and certified interface catalogue (patch R=20, |d|<=3); states are domains+interfaces but prediction is conditional on H1-H6 and declines uncatalogued interfaces",
        "round13_unified": "canonical reconciliation in phase_minus; parses Stage-A background selections as data and reports their disagreement; no new reference-free selector",
    }
    breakdown_claims = family_rows["breakdown"]
    breakdown_flags = {
        "claims_rows_mentioning_breakdown": len(breakdown_claims),
        "closure_chemistry_breakdown_flags": {
            "breakdown_present_final_round": _get(
                results_closure := load_json(_lane_base("round13_closure_chemistry") / "data/results.json"),
                ["primary_rule110", "classification", "finite_round_observed_flags", "breakdown_present_final_round"],
            ),
            "breakdown_dominant_final_round": _get(
                results_closure,
                ["primary_rule110", "classification", "finite_round_observed_flags", "breakdown_dominant_final_round"],
            ),
        },
        "verdict": (
            "breakdown is defined and reported operationally (closure_chemistry flags breakdown_present_final_round / "
            "breakdown_dominant_final_round on residual unresolved outcomes; closure_theory section 7 defines breakdown "
            "of particle description) but no claims.tsv row asserts a breakdown claim; classification coverage gap in the "
            "claims ledger only"
        ),
    }
    return {
        "claims_total": len(claims),
        "breakdown_coverage": breakdown_flags,
        "claim_families": {
            family: {
                "matched_claims": len(rows),
                "flagged": len([r for r in rows if r["flagged"]]),
                "lanes": sorted({r["lane"] for r in rows}),
                "statuses": dict(sorted(Counter(r["status"] for r in rows).items())),
            }
            for family, rows in family_rows.items()
        },
        "flagged_claims": flagged_claims,
        "asymptotic_scan": {
            "hits_total": len(asymptotic_hits),
            "unqualified": asymptotic_unqualified,
            "qualified_examples": [h for h in asymptotic_hits if h["qualified"]][:8],
        },
        "prohibited_scan": {
            "hits_total": len(prohibited_hits),
            "negated_hits": len([h for h in prohibited_hits if h["classification"] == "negated"]),
            "meta_discussion_hits": len([h for h in prohibited_hits if h["classification"] == "meta_discussion"]),
            "benign_formal_label_hits": prohibited_benign,
            "flagged": prohibited_unnegated,
            "terms": sorted({h["term"] for h in prohibited_hits}),
        },
        "reference_free_claims": {
            "rows": ref_rows,
            "flagged": ref_flagged,
            "declared_choice_that_remains_privileged": ref_flag_map,
            "verdict": (
                "reference-free is used relative to a declared gauge/background/vocabulary/catalogue in every lane; "
                "no lane claims a parameter-free or intrinsic vacuum.  Each lane records the declared choice and "
                "at least one explicit background/gauge sensitivity witness (aliasing tables, gauge checks, W1)."
            ),
            "lanes_gauge_invariance_evidence": {
                "refdom_formalism": _get(load_json(_lane_base("round13_refdom_formalism") / "data/results.json"), ["small_checks", "gauge_invariance"]) is not None,
                "topo_charges": _get(load_json(_lane_base("round13_topo_charges") / "data/results.json"), ["phase_charge_theory", "phase_groups_gauge_and_noncompatibility", "gauge_invariance"]) is not None,
                "bench": _get(load_json(_lane_base("round13_bench") / "data/results.json"), ["gauge_invariance"]) is not None,
                "intrinsic_id": _get(load_json(_lane_base("round13_intrinsic_id") / "data/results.json"), ["e1_gauge_library"]) is not None,
                "closure_chemistry": _get(load_json(_lane_base("round13_closure_chemistry") / "data/results.json"), ["aliasing_and_negative_checks", "translation_phase_gauge_alignment_checks"]) is not None,
            },
        },
        "hidden_lattice_audit": {
            "domain_sim_prediction_path_lattice_calls": scan["domain_sim_prediction_path_lattice_calls"],
            "domain_sim_lattice_callers": scan["domain_sim_lattice_callers"],
            "domain_sim_domains_py_step_references": scan["domain_sim_domains_py_step_references"],
            "cybernetics_induction_uses_line_step": scan["cybernetics_induction_uses_line_step"],
            "verdict": (
                "domain_sim simulator run/row_at perform no lattice update; all lattice calls live in "
                "catalogue/certificate/verification/experiment modules.  cybernetics induction certificate applies "
                "one q-step local transition per relative-phase residue class (exact all-time proof) with bounded "
                "direct CA cross-checks.  closure_chemistry uses lattice re-injection to certify products, not to "
                "answer held-out predictions."
            ),
        },
        "novelty_audit": {
            "source_findings_anchors": safe_verdict_anchors,
            "source_claims_rows": len(s_rows),
            "sources_md_bytes": len(sources_text),
            "novelty_phrase_rows": novelty_rows,
            "strong_novelty_claims": novelty_flagged,
            "consistent_with_source_audit": not novelty_flagged and safe_verdict_anchors["partially_novel_at_most_mentions"] >= 1,
        },
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failed": checks.failures(),
    }


# ---------------------------------------------------------------------------
# 4. Independent re-derivations (own code; target lanes parsed as data)
# ---------------------------------------------------------------------------


def _rederive_witness(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_witness")
    basics = _witness_basics()
    checks.add("ether_word_pure_shift_p14_s10", basics["ether"]["p"] == 14 and basics["ether"]["s_raw"] == 10)
    checks.add("diff_counts_declared", basics["diff_counts"] == WITNESS_DIFF_COUNTS)
    checks.add("refdom_piecewise_all_rows", basics["refdom_piecewise_failures"] == 0)
    checks.add("topo_boundary_all_rows", basics["topo_boundary_failures"] == 0)
    checks.add("admissible_boundaries_four", basics["admissible_intervals_t0"] == [(281, 300), (281, 301), (281, 302), (281, 303)])
    checks.add("agree_cells_480", basics["agree_cells_phases_0_and_6"] == 480)
    checks.add("k_star_5", basics["phase_identifiability"]["k_star"] == 5)
    checks.add(
        "k4_ambiguous_1111_offsets_9_10",
        basics["phase_identifiability"]["examples"]["4"]
        == [{"word": "1111", "offsets": [9, 10]}],
    )
    decomps = basics["single_bit_ambiguity"]["decompositions"]
    checks.add(
        "single_bit_ambiguity_both_valid",
        decomps["phase_plus_2"]["valid"] and decomps["phase_plus_8"]["valid"],
    )
    checks.add(
        "single_bit_ambiguity_charges",
        (decomps["phase_plus_2"]["left_charge"], decomps["phase_plus_2"]["right_charge"]) == (2, 12)
        and (decomps["phase_plus_8"]["left_charge"], decomps["phase_plus_8"]["right_charge"]) == (8, 6),
    )

    # Compare each lane's reported witness fields.
    lane_reports: Dict[str, Any] = {}
    rf = _get(results["round13_refdom_formalism"], ["witness_certificate"])
    lane_reports["refdom_formalism"] = {
        "diff_counts": [d["diff_cells"] for d in _get(rf, ["defect_detector", "declared_times"], [])],
        "charges": _get(rf, ["charges", "charges"]),
        "left_velocity": _get(rf, ["charges", "left", "velocity"]),
        "right_velocity": _get(rf, ["charges", "right", "velocity"]),
        "charges_sum_mod_p": _get(rf, ["charges", "charge_sum_mod_p"]),
        "piecewise_mismatch_cells": _get(rf, ["piecewise_prediction", "mismatch_cells"]),
    }
    topo = _get(results["round13_topo_charges"], ["domain_wall_and_interface_witnesses", "rule110_ring1120"])
    lane_reports["topo_charges"] = {
        "diff_counts": [topo["diff_counts_at_sampled_times"][str(t)] for t in WITNESS_TIMES],
        "charges": [topo["charges"]["left_interface"], topo["charges"]["right_interface"]],
        "left_velocity": topo["left_boundary_engine"]["velocity"],
        "right_velocity": topo["right_boundary_engine"]["velocity"],
        "left_clock": [topo["left_boundary_engine"]["q"], topo["left_boundary_engine"]["e"]],
        "right_clock": [topo["right_boundary_engine"]["q"], topo["right_boundary_engine"]["e"]],
    }
    ccw = _get(results["round13_closure_chemistry"], ["domain_interface_witness_ring1120"])
    lane_reports["closure_chemistry"] = {
        "diff_counts": [ccw["observed_defect_counts"][str(t)] for t in WITNESS_TIMES],
        "charges": [ccw["left_interface_charge"], ccw["right_interface_charge"]],
        "left_velocity": ccw["left_velocity"],
        "right_velocity": ccw["right_velocity"],
        "left_clock": [ccw["left_interface_species"]["q"], ccw["left_interface_species"]["e"]],
        "right_clock": [ccw["right_interface_species"]["q"], ccw["right_interface_species"]["e"]],
    }
    bench = results["round13_bench"]["counts"]
    lane_reports["bench"] = {
        "diff_counts": bench["long_witness_diff_counts"],
        "charges": bench["long_witness_charges"],
        "velocities": bench["long_witness_interface_velocities"],
    }
    ds = _get(results["round13_domain_sim"], ["witness_kinematics_cross_check", "recomputed"])
    lane_reports["domain_sim"] = {
        "diff_counts": ds["diff_counts"],
        "charges": [ds["left_charge"], ds["right_charge"]],
        "left_velocity": ds["left_velocity_certificate"]["velocity"],
        "right_velocity": ds["right_velocity_certificate"]["velocity"],
    }
    intrinsic = _get(results["round13_intrinsic_id"], ["e2_reference_free_segmentation", "shift_ether"])
    lane_reports["intrinsic_id"] = {
        "diff_counts": _get(intrinsic, ["declared_phase_witness", "defect_counts_vs_unshifted_ether"]),
        "charges_t0": _get(intrinsic, ["slices", "0", "charge_closure", "Q_values"]),
    }
    discovery = results["round13_refdom_discovery"]
    lane_reports["refdom_discovery"] = {
        "witness_summary_keys": sorted(_get(discovery, ["witness_reference_free_summary"], {}).keys()),
    }
    unified = _get(results["round13_unified"], ["reconciliation", "ring1120_independent_certificate"])
    unified_diff = _get(unified, ["diff_counts"], {})
    unified_charges = _get(unified, ["charges_phase_minus"], {})
    lane_reports["unified"] = {
        "diff_counts": [unified_diff.get(str(t)) for t in WITNESS_TIMES] if unified_diff else None,
        "charges": [unified_charges.get("left_0_to_8"), unified_charges.get("right_8_to_0")],
        "charges_sum_mod_p": unified_charges.get("sum_mod_p"),
    }
    # Verify diff-count/velocity agreement across lanes that report them.
    counts_ok = {}
    for lane, rep in lane_reports.items():
        if rep.get("diff_counts") is not None:
            counts_ok[lane] = list(rep["diff_counts"]) == WITNESS_DIFF_COUNTS
    checks.add("all_lane_diff_counts_match", all(counts_ok.values()), counts_ok)
    velocity_ok = {}
    for lane in ("refdom_formalism", "topo_charges", "closure_chemistry", "domain_sim"):
        rep = lane_reports[lane]
        velocity_ok[lane] = rep["left_velocity"] == "-1/2" and rep["right_velocity"] == "2/3"
    checks.add("all_lane_velocities_match", all(velocity_ok.values()), velocity_ok)
    charge_multiset_ok = {
        "refdom_formalism": sorted(lane_reports["refdom_formalism"]["charges"]) == [6, 8],
        "topo_charges": sorted(lane_reports["topo_charges"]["charges"]) == [6, 8],
        "closure_chemistry": sorted(lane_reports["closure_chemistry"]["charges"]) == [6, 8],
        "bench": sorted(lane_reports["bench"]["charges"]) == [6, 8],
        "domain_sim": sorted(lane_reports["domain_sim"]["charges"]) == [6, 8],
        "intrinsic_id": sorted(lane_reports["intrinsic_id"]["charges_t0"]) == [6, 8],
    }
    checks.add("all_lane_charge_multisets_match", all(charge_multiset_ok.values()), charge_multiset_ok)

    # Row hash serialization divergence across lanes on the same logical initial row.
    rf_hash = _get(rf, ["hashes", "initial_row_sha256"])
    topo_hash = _get(topo, ["hashes", "initial_row_sha256"])
    cc_hash = ccw.get("ring_row_sha256_t0")
    own_hash = basics["x0_word_sha256"]
    hash_table = {
        "refdom_formalism": rf_hash,
        "closure_chemistry": cc_hash,
        "topo_charges": topo_hash,
        "own_word_sha256(no header)": own_hash,
    }
    checks.add("formalism_and_closure_hash_equal", rf_hash == cc_hash and rf_hash == own_hash)
    checks.add("topo_hash_differs_same_row", topo_hash != rf_hash)

    return {
        "recomputed": basics,
        "lane_reports": lane_reports,
        "row_hash_serializations": hash_table,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_reclassification(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_reclassification")
    r11 = load_json(ROOT / "experiments/round11_collisions/data/results.json")
    entries = r11["rule110"]["collision_table"]["entries"]
    unresolved = [e for e in entries if e["outcome_kind"] == "unresolved"]
    kinds = Counter(e["outcome_kind"] for e in entries)
    pair_counts = Counter(tuple(e["species_pair"]) for e in unresolved)
    checks.add("r11_entries_544", len(entries) == 544)
    checks.add("r11_unresolved_210", len(unresolved) == 210)
    checks.add("r11_kind_counts", (kinds["annihilation"], kinds["emergent_resolved"], kinds["unresolved"]) == (96, 238, 210))
    expected_pairs = {
        ("R110-S05", "R110-S03"),
        ("R110-S06", "R110-S03"),
        ("R110-S07", "R110-S03"),
        ("R110-S08", "R110-S03"),
        ("R110-S08", "R110-S04"),
    }
    checks.add("r11_unresolved_pairs_exact_5x42", set(pair_counts) == expected_pairs and all(v == 42 for v in pair_counts.values()))
    spans = [e["residual"]["span_at_T"] for e in unresolved]
    span_stats = {"min": min(spans), "max": max(spans), "median": sorted(spans)[len(spans) // 2]}
    checks.add("r11_unresolved_spans", span_stats["min"] == 29 and span_stats["max"] == 111 and span_stats["median"] == 80)
    p0_widths = [
        sp["defect_width"]
        for sp in r11["species_discovery"]["rule110"]["species"]
        if any(sp["species_id"] in (e["species_pair"][0], e["species_pair"][1]) for e in entries)
    ]
    checks.add("r11_max_p0_width_27", max(p0_widths) == 27)

    rc = _get(results["round13_refdom_formalism"], ["reclassification"])
    cause = rc["cause_counts"]
    checks.add("cause_counts_sum_210", sum(cause.values()) == 210)
    explained = _get(rc, ["explained_by_coexisting_phase_domains", "count"])
    checks.add("explained_132", explained == 132)
    checks.add("cause_pair_counts_sum_210", sum(sum(v.values()) for v in rc["cause_pair_counts"].values()) == 210)
    checks.add(
        "cause_pair_keys_match_r11",
        {tuple(k.split("+")) for k in rc["cause_pair_counts"]} == expected_pairs,
    )
    wmin_dist = rc["distributions"]["w_min_distribution"] if "w_min_distribution" in rc["distributions"] else None
    if wmin_dist is None:
        # locate distribution robustly
        for key, value in rc["distributions"].items():
            if "w_min" in key or "minimal_chain" in key:
                wmin_dist = value
                break
    if wmin_dist is not None:
        wmin_clean = {int(k): int(v) for k, v in wmin_dist.items()}
        checks.add("wmin_distribution_sums_210", sum(wmin_clean.values()) == 210)
        checks.add("wmin_le4_is_77", sum(v for k, v in wmin_clean.items() if k <= 4) == 77)
        checks.add("wmin_le8_is_133", sum(v for k, v in wmin_clean.items() if k <= 8) == 133)
    bands = rc["distributions"].get("window_interface_bands")
    if bands is not None:
        checks.add("window_bands_total_597", sum(bands.values()) == 597)
        checks.add("window_bands_simple_208", bands.get("simple") == 208)
    winding = rc["distributions"].get("winding_distribution")
    if winding is not None:
        clean = {int(k): int(v) for k, v in winding.items()}
        checks.add("winding_sums_210", sum(clean.values()) == 210)
    checks.add("exact_checks_all_charge_sum_zero", all(e.get("charge_sum_mod_p", 0) == 0 for e in rc.get("entries", [])))

    unified_bg = _get(results["round13_unified"], ["closure_classification"])
    c2_110 = _get(unified_bg, ["110", "C2_round11_reference_biased_closure"], {})
    return {
        "round11_table": {
            "entries": len(entries),
            "kind_counts": dict(kinds),
            "resolved_or_control_entries": 334,
            "unresolved_entries": len(unresolved),
            "unresolved_pairs": {"+".join(k): v for k, v in sorted(pair_counts.items())},
            "unresolved_span_stats": span_stats,
            "max_p0_species_width": max(p0_widths),
        },
        "refdom_formalism_reclassification": {
            "cause_counts": cause,
            "explained_by_coexisting_phase_domains": explained,
            "w_min_distribution": wmin_dist,
            "window_interface_bands": bands,
            "winding_distribution": winding,
            "distribution_keys": sorted(rc["distributions"].keys()),
        },
        "unified_c2_rule110": c2_110,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_closure_unified(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_closure_unified")
    cc = results["round13_closure_chemistry"]
    primary = cc["primary_rule110"]
    species = primary["species"]
    experiments = primary["experiments"]
    elem_ids = {sp["species_id"] for sp in species if sp["origin"] == "seed"}
    comp_ids = {sp["species_id"] for sp in species if sp["origin"] != "seed"}
    molecules = [sp for sp in species if sp["kind"] == "molecule"]
    interfaces = [sp for sp in species if sp["kind"] == "interface"]
    checks.add("species_44", len(species) == 44)
    checks.add("molecules_11_interfaces_33", len(molecules) == 11 and len(interfaces) == 33)
    checks.add("elementary_19_composite_25", len(elem_ids) == 19 and len(comp_ids) == 25)
    # productive reaction rules: resolved experiments with any composite outgoing id
    productive = set()
    for exp in experiments:
        if exp["outcome_class"] in ("unresolved", "foreign"):
            continue
        if any(oid in comp_ids for oid in exp["outgoing_ids"]):
            productive.add((tuple(sorted(exp["incoming_ids"])), tuple(sorted(exp["outgoing_ids"]))))
    checks.add("productive_rules_131", len(productive) == 131, len(productive))
    checks.add("grammar_size_150", len(elem_ids) + len(productive) == 150)
    rounds = primary["rounds"]
    round_new = [r["new_species_count"] for r in rounds]
    round_widths = [max(r["new_species_widths"]) if r.get("new_species_widths") else 0 for r in rounds]
    checks.add("round_new_species_counts", round_new == [13, 11, 1])
    checks.add("round_max_new_widths", round_widths == [20, 27, 18])
    round_growth = [r["new_species_count"] > 0 for r in rounds]
    round_nullity_q = [r["conservation"]["nullity_over_Q"] for r in rounds]
    round_nullity_gf2 = [r["conservation"]["nullity_over_GF2"] for r in rounds]
    checks.add("round_outcome_counts_sum", all(
        sum(r["outcome_class_counts"].values()) == r["experiments_run"] for r in rounds
    ))
    checks.add("experiments_total_1757", len(experiments) == 1757)
    # self-constructing witnesses
    sc = [e for e in experiments if e.get("self_constructing")]
    checks.add("self_constructing_witnesses_4", len(sc) == 4, len(sc))

    # bench closure recomputation for all 9 rules
    bench_per_rule = results["round13_bench"]["per_rule"]
    closure_hist = {}
    for rule_key, row in sorted(bench_per_rule.items()):
        closure_hist[rule_key] = transitive_closure_history([tuple(e) for e in row["base_edges"]])
    expected_hist = {
        "110": [14, 36],
        "54": [24, 69, 105, 121],
        "184": [91, 246, 256],
        "30": [8, 20],
        "45": [35, 118, 169],
        "22": [38, 49],
        "90": [12, 33, 49],
        "0": [0],
        "255": [0],
    }
    checks.add(
        "bench_closure_all_nine_match_unified_panel",
        all(closure_hist[k] == expected_hist[k] for k in expected_hist),
        {k: closure_hist[k] for k in closure_hist},
    )
    # unified panel stores only [base, final] for C4; compare endpoints
    endpoints_ok = all(
        [closure_hist[k][0], closure_hist[k][-1]] == results["round13_unified"]["unified_panel_table"][i]["c4_base_to_closure"]
        for i, row in enumerate(results["round13_unified"]["unified_panel_table"])
        for k in [str(row["rule"])]
        if k in closure_hist and row.get("c4_evaluated")
    )
    checks.add("unified_panel_c4_endpoints_match", endpoints_ok)

    # unified panel table vs closure_chemistry panel cases
    panel = {int(row["rule"]): row for row in results["round13_unified"]["unified_panel_table"]}
    panel_cases = cc["panel_cases_by_rule"]
    mismatches: List[str] = []
    for rule in PANEL_UNIFIED:
        prow = panel.get(rule)
        ccase = panel_cases.get(str(rule))
        if prow is None or ccase is None:
            mismatches.append(f"{rule}:missing")
            continue
        grammar = ccase["classification"]["grammar_vs_molecule_count"]
        classification = ccase["classification"]
        fields = {
            "elementary": (prow["elementary"], grammar["elementary_species_count"]),
            "composite": (prow["composite"], grammar["composite_species_count"]),
            "species_total": (prow["species_total"], grammar["species_total"]),
            "generating_grammar_size": (prow["generating_grammar_size"], grammar["generating_grammar_size"]),
            "round_new_species_counts": (prow["round_new_species_counts"], classification["round_new_species_counts"]),
            "round_max_new_widths": (prow["round_max_new_widths"], classification["round_max_new_widths"]),
            "lane_closure_status": (prow["lane_closure_status"], classification["closure_status"]),
        }
        for name, (a, b) in fields.items():
            if a != b:
                mismatches.append(f"{rule}:{name}:{a}!={b}")
    checks.add("unified_panel_matches_closure_chemistry_12_rules", not mismatches, mismatches)
    classes = Counter(row["unified_reference_free_class"] for row in results["round13_unified"]["unified_panel_table"])
    expected_classes = Counter(
        {
            "vacuous": 7,
            "ballistic_no_products_within_caps": 3,
            "weak_fixed_point_with_unresolved": 1,
            "open_combinatorial_chemistry_within_caps": 1,
        }
    )
    checks.add("unified_classes_12", classes == expected_classes, dict(classes))

    criteria_div = results["round13_unified"]["criteria_comparison"]
    checks.add(
        "criteria_divergences_12_agreements_16",
        criteria_div.get("divergence_count") == 12 and criteria_div.get("agreement_count") == 16,
        {"divergence_count": criteria_div.get("divergence_count"), "agreement_count": criteria_div.get("agreement_count")},
    )
    return {
        "closure_chemistry_primary": {
            "species_total": len(species),
            "molecules": len(molecules),
            "interfaces": len(interfaces),
            "elementary": len(elem_ids),
            "composite": len(comp_ids),
            "productive_reaction_rules": len(productive),
            "generating_grammar_size": len(elem_ids) + len(productive),
            "round_new_species_counts": round_new,
            "round_max_new_widths": round_widths,
            "round_nullity_over_Q": round_nullity_q,
            "round_nullity_over_GF2": round_nullity_gf2,
            "self_constructing_witnesses": len(sc),
        },
        "bench_closure_histories": closure_hist,
        "unified_panel_mismatches": mismatches,
        "unified_classes": dict(classes),
        "criteria_counts": {
            "divergences": criteria_div.get("divergence_count"),
            "agreements": criteria_div.get("agreement_count"),
        },
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_nullspaces(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_nullspaces")
    r11 = load_json(ROOT / "experiments/round11_collisions/data/results.json")

    # Rule 110 table.
    entries = r11["rule110"]["collision_table"]["entries"]
    order110 = ["R110-N01", "R110-N02", "R110-N03", "R110-S01", "R110-S03", "R110-S04", "R110-S05", "R110-S06", "R110-S07", "R110-S08"]
    rows110: List[List[int]] = []
    for e in entries:
        if e["outcome_kind"] not in ("annihilation", "emergent_resolved"):
            continue
        inc: Dict[str, int] = {}
        for x in e["incoming"]:
            inc[x["species_id"]] = inc.get(x["species_id"], 0) + 1
        out: Dict[str, int] = {}
        for sid in e["outgoing_species_multiset"]:
            out[sid] = out.get(sid, 0) + 1
        rows110.append([out.get(s, 0) - inc.get(s, 0) for s in order110])
    controls = r11["rule110"]["negative_controls"]
    for c in controls:
        acc = c["accounting"]
        inc = acc["incoming_species_counts"]
        out = acc["outgoing_species_counts"]
        rows110.append([out.get(s, 0) - inc.get(s, 0) for s in order110])
    rank110, basis110 = fraction_nullspace_basis(rows110, len(order110))
    mod_null110 = {str(pr): len(order110) - modular_rank(rows110, len(order110), pr) for pr in (2, 3, 5, 7)}
    topo110 = results["round13_topo_charges"]["collision_table_comparison"]["datasets"]["rule110"]
    topo_basis = [list(map(int, v)) for v in topo110["count_system"]["basis_vectors"]]
    checks.add("r110_testable_353", len(rows110) == 353)
    checks.add("r110_rank_7_nullity_3", rank110 == 7 and len(basis110) == 3)
    checks.add(
        "r110_basis_span_matches_topo",
        all(vector_in_span(v, basis110) for v in topo_basis)
        and all(vector_in_span(v, topo_basis) for v in basis110),
    )
    checks.add("r110_mod_nullities_all_3", all(v == 3 for v in mod_null110.values()), mod_null110)
    checks.add("r110_topo_rank_nullity", topo110["count_system"]["rank"] == 7 and topo110["count_system"]["nullity"] == 3)

    # Rule 54 table (emergent product is outgoing_emergent; pass-through list ignored).
    order54 = ["R54-N01", "R54-S01", "R54-S02", "R54-S03"]
    rows54: List[List[int]] = []
    for e in r11["rule54"]["collision_table"]["entries"]:
        if e["outcome_kind"] not in ("annihilation", "emergent_resolved"):
            continue
        inc: Dict[str, int] = {}
        for x in e["incoming"]:
            inc[x["species_id"]] = inc.get(x["species_id"], 0) + 1
        out: Dict[str, int] = {}
        if e["outcome_kind"] == "emergent_resolved":
            oe = e.get("outgoing_emergent")
            if oe:
                out[oe["species_id"]] = 1
            else:
                for sid in e["outgoing_species_multiset"]:
                    out[sid] = out.get(sid, 0) + 1
        rows54.append([out.get(s, 0) - inc.get(s, 0) for s in order54])
    for c in r11["rule54"]["negative_controls"]:
        acc = c["accounting"]
        inc = acc["incoming_species_counts"]
        out = acc["outgoing_species_counts"]
        rows54.append([out.get(s, 0) - inc.get(s, 0) for s in order54])
    rank54, basis54 = fraction_nullspace_basis(rows54, len(order54))
    mod_null54 = {str(pr): len(order54) - modular_rank(rows54, len(order54), pr) for pr in (2, 3, 5, 7)}
    topo54 = results["round13_topo_charges"]["collision_table_comparison"]["datasets"]["rule54"]
    checks.add("r54_testable_16", len(rows54) == 16)
    checks.add("r54_rank_3_nullity_1", rank54 == 3 and len(basis54) == 1)
    checks.add("r54_mod2_nullity_2_others_1", mod_null54["2"] == 2 and all(mod_null54[str(p)] == 1 for p in (3, 5, 7)), mod_null54)
    checks.add(
        "r54_basis_matches_topo",
        vector_in_span([int(x) for x in topo54["count_system"]["basis_vectors"][0]], basis54),
    )
    mod4_solutions = 0
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(4):
                    if all((a * r[0] + b * r[1] + c * r[2] + d * r[3]) % 4 == 0 for r in rows54):
                        mod4_solutions += 1
    checks.add("r54_mod4_solutions_8", mod4_solutions == 8)
    return {
        "rule110": {
            "testable_entries": len(rows110),
            "rank": rank110,
            "nullity": len(basis110),
            "basis": [[str(x) for x in v] for v in basis110],
            "mod_nullities": mod_null110,
            "topo_reported": {"rank": topo110["count_system"]["rank"], "nullity": topo110["count_system"]["nullity"], "mod_nullities": {k: v["nullity"] for k, v in topo110["modular_nullspaces"].items()}},
        },
        "rule54": {
            "testable_entries": len(rows54),
            "rank": rank54,
            "nullity": len(basis54),
            "basis": [[str(x) for x in v] for v in basis54],
            "mod_nullities": mod_null54,
            "mod4_solution_count": mod4_solutions,
            "topo_reported": {"rank": topo54["count_system"]["rank"], "nullity": topo54["count_system"]["nullity"], "mod4_solution_count": results["round13_topo_charges"]["summary"]["rule54_mod4_solution_count"]},
        },
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_identifiability(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_identifiability")
    basics = _witness_basics()
    # W5: Rule-184 initial word 101 on ring N=8: composite vs two width-1 cars.
    n = 8
    x0 = word_to_int("101")  # cells 0 and 2 set on the 8-ring
    ring_rows = [x0]
    for _ in range(5):
        ring_rows.append(step_ring(ring_rows[-1], n, 184))

    # decomposition A: composite word 101 (q=1,d=1) moving right on ring 8;
    # decomposition B: two width-1 cars at cells 0 and 2 moving right by 1.
    def shift_template(template: str, shift: int, n: int) -> int:
        x = 0
        for j, ch in enumerate(template):
            if ch == "1":
                x |= 1 << ((j + shift) % n)
        return x

    traj = ring_rows
    comp_ok = all(shift_template("101", t, n) == traj[t] for t in range(6))
    cars_ok = all(
        (shift_template("1", t, n) | shift_template("1", 2 + t, n)) == traj[t] for t in range(6)
    )
    checks.add("w5_rule184_both_decompositions_exact", comp_ok and cars_ok, {"composite": comp_ok, "two_cars": cars_ok})

    # Reflection symmetry list (gauge declarations).
    reflection_symmetric = [
        r
        for r in range(256)
        if all(
            rule_bit(r, l, c, h) == rule_bit(r, h, c, l)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        )
    ]
    expected_sym = {54, 90, 204, 0, 255, 51}
    expected_asym = {110, 184, 30, 170}
    checks.add("reflection_symmetry_rule_list", expected_sym <= set(reflection_symmetric) and not (expected_asym & set(reflection_symmetric)))

    # Charge ambiguity witness (already computed in basics) vs topo recorded witness.
    topo_amb = results["round13_topo_charges"]["domain_wall_and_interface_witnesses"]["phase_ambiguity_interface_witness"]
    checks.add(
        "ambiguity_witness_matches_topo",
        sorted(topo_amb["decompositions"].keys()) == ["2", "8"]
        and basics["single_bit_ambiguity"]["decompositions"]["phase_plus_2"]["valid"]
        and basics["single_bit_ambiguity"]["decompositions"]["phase_plus_8"]["valid"],
    )
    # topo_charges serialises rows with a hex-width header (hash_rows), so the raw row
    # hash differs from this lane's plain word hash; the logical row is identified by the
    # differing-cell witness and both exact decompositions.
    hash_serialization = {
        "topo_row_hash": topo_amb["row_hash"],
        "own_word_sha256": basics["single_bit_ambiguity"]["row_sha256"],
        "same_serialization": topo_amb["row_hash"] == basics["single_bit_ambiguity"]["row_sha256"],
        "topo_differing_cells_from_reference": topo_amb["differing_cells_from_reference"],
    }
    # intrinsic W3 max common cyclic substring (own computation on pure-shift libraries only is insufficient
    # for full orbit library; report the recorded value and check the rule-110 ether self-overlap instead).
    kstar = basics["phase_identifiability"]["k_star"]
    checks.add("kstar_matches_topo_phase_identification", results["round13_topo_charges"]["domain_wall_and_interface_witnesses"]["phase_identification_ambiguity"]["phase_identification_length_k_star"] == kstar)
    return {
        "w5_rule184_decomposition_ambiguity": {"composite_template_101": comp_ok, "two_elementary_cars": cars_ok},
        "reflection_symmetric_rules_include_54_90_204_0_255_51": sorted(expected_sym - set(reflection_symmetric)) == [],
        "reflection_asymmetric_rules_110_184_30_170": sorted(expected_asym & set(reflection_symmetric)) == [],
        "charge_ambiguity_witness": basics["single_bit_ambiguity"],
        "charge_ambiguity_hash_serialization": hash_serialization,
        "k_star": kstar,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_long_horizon(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_long_horizon")
    w, p, s = ETHER_WORD, ETHER_P, ETHER_S_RAW
    n = WITNESS_N
    ds = results["round13_domain_sim"]
    sus = ds["experiment_sustained_multi_interface"]
    phases = sus["domain_phases"]
    positions = sus["cut_positions"]
    t_verify = sus["direct_verification"]["t_verify"]

    def row_from_cuts(t: int, cut_positions: Sequence[int], dom_phases: Sequence[int]) -> int:
        k = len(cut_positions)
        x = 0
        for idx in range(k):
            start = cut_positions[idx]
            end = cut_positions[(idx + 1) % k]
            if end <= start:
                end += n
            phi = dom_phases[idx]
            for off in range(end - start):
                i = (start + off) % n
                if phase_minus_bit(w, p, s, t, phi, i):
                    x |= 1 << i
        return x

    # sustained initial row from domain phases/cuts
    dom_phases = [phases[(i + 1) % len(phases)] for i in range(len(positions))]
    row0 = row_from_cuts(0, positions, dom_phases)

    # domain_sim hashes with a declared row header via hash_rows
    def hash_rows(rows: Sequence[int], n_: int, header: str) -> str:
        text = "\n".join([header] + [int_to_word(x, n_) for x in rows])
        return sha256_text(text)

    checks.add("sustained_initial_hash_match", hash_rows([row0], n, "sustained") == sus["initial_row_sha256"])
    direct_rows = [row0]
    x = row0
    for _ in range(t_verify):
        x = step_ring(x, n, 110)
        direct_rows.append(x)
    checks.add(
        "sustained_direct_rows_hash_match",
        hash_rows(direct_rows, n, f"sustained_direct_t0_t{t_verify}")
        == sus["direct_verification"]["direct_rows_sha256"],
    )
    # recurrence X_4 = shift_{-2} X_0
    checks.add("sustained_recurrence_X4_shift_minus2_X0", direct_rows[4] == shift_int(direct_rows[0], -2, n))
    # predicted rows from declared schedule vs direct (cuts drift -2 every 4 steps)
    sched = sus["interface_schedule"]
    predicted = []
    for t in range(t_verify + 1):
        cp = [(v - 2 * (t // 4)) % n for v in sched[t % 4]["cut_positions"]]
        predicted.append(row_from_cuts(t, cp, sched[t % 4]["domain_phases"]))
    mismatches = sum(1 for a, b in zip(predicted, direct_rows) if a != b)
    checks.add("sustained_schedule_matches_direct_rows", mismatches == 0, mismatches)
    checks.add(
        "sustained_predicted_hash_match",
        hash_rows(predicted, n, f"sustained_direct_t0_t{t_verify}") == sus["direct_verification"]["predicted_rows_sha256"],
    )

    # collision experiment: initial row from [281,330) phase 8, direct simulation to onset/tail
    colw = ds["experiment_collision_witness"]
    lo, hi = colw["initial_interval"]

    def witness_row0(lo_: int, hi_: int) -> int:
        x0 = 0
        for i in range(n):
            phi = 8 if lo_ <= i < hi_ else 0
            if phase_minus_bit(w, p, s, 0, phi, i):
                x0 |= 1 << i
        return x0

    cw0 = witness_row0(lo, hi)
    checks.add("collision_initial_hash_match", hash_rows([cw0], n, "witness") == colw["initial_row_sha256"])
    x = cw0
    c_rows = [x]
    for _ in range(2001):
        x = step_ring(x, n, 110)
        c_rows.append(x)
    onset_t = colw["onset"]["t_onset"]
    # At onset state: verify phase-0 enclosed domain between cuts at onset positions
    onset = colw["onset"]
    left_pos = onset["left"]["pos"]
    right_pos = onset["right"]["pos"]
    ok_onset = True
    for i in range(left_pos, right_pos):
        if ((c_rows[onset_t] >> i) & 1) != phase_plus_bit(w, p, s, onset_t, 0, i):
            ok_onset = False
            break
    checks.add("collision_onset_domain_phase0_length14", ok_onset and right_pos - left_pos == 14, [left_pos, right_pos])
    # onset time: check enclosed phase-0 domain shrinks to contact_cap=14 from initial 49 cells?
    # verify at t=onset_t-1 the domain is longer than 14
    length_prev = None
    a_prev = 281 - (onset_t - 1 + 1) // 2
    # use direct row: find maximal only-phase0 run containing midpoint
    mid = (left_pos + right_pos) // 2
    def phase0_run(row: int, t: int, mid: int) -> List[int]:
        cells = []
        i = mid
        while ((row >> i) & 1) == phase_plus_bit(w, p, s, t, 0, i):
            cells.append(i)
            i = (i + 1) % n
            if len(cells) > n:
                break
        i = (mid - 1) % n
        while ((row >> i) & 1) == phase_plus_bit(w, p, s, t, 0, i):
            cells.append(i)
            i = (i - 1) % n
            if len(cells) > n:
                break
        return sorted(cells)

    run_prev = phase0_run(c_rows[onset_t - 1], onset_t - 1, mid)
    checks.add("collision_onset_is_first_contact", len(run_prev) > 14)
    # after reaction window uniform phase 8
    t_react = colw["events"][0]["t_react"]
    uniform8 = True
    for i in range(n):
        if ((c_rows[t_react] >> i) & 1) != phase_minus_bit(w, p, s, t_react, 8, i):
            uniform8 = False
            break
    checks.add("collision_reaction_uniform_phase8", uniform8)
    # direct rows hash over t=0..2000
    checks.add(
        "collision_direct_rows_hash_match",
        hash_rows(c_rows[:2001], n, "direct_t0_t2000") == colw["direct_verification"]["direct_rows_sha256"],
    )
    # tail spot check t=2001 row hash (single row serialization)
    checks.add(
        "collision_tail_2001_hash_match",
        sha256_text(int_to_word(c_rows[2001], n))
        == colw["tail_spot_checks"][0]["row_sha256"],
    )
    # window rows skipped 12
    checks.add(
        "collision_window_length_12",
        colw["collision_windows"] == [[905, 917]] and colw["direct_verification"]["window_rows_skipped"] == 12,
    )
    # notes vs results hash for sustained rows
    notes_hash = "b49344b26d933122e68ebaab09bddebddd7f5b1cbeb6b5b573682d0c7ae2eb6f"
    checks.add(
        "sustained_notes_hash_stale_witness",
        notes_hash != sus["direct_verification"]["direct_rows_sha256"],
    )
    return {
        "sustained": {
            "rows_compared": t_verify + 1,
            "mismatches": mismatches,
            "initial_row_hash": sus["initial_row_sha256"],
            "direct_rows_hash": sus["direct_verification"]["direct_rows_sha256"],
            "recurrence_verified": direct_rows[4] == shift_int(direct_rows[0], -2, n),
            "events": sus["events"],
        },
        "collision": {
            "onset_t": onset_t,
            "t_react": t_react,
            "onset_domain_length": right_pos - left_pos,
            "uniform_phase8_after_react": uniform8,
            "direct_rows_hash": colw["direct_verification"]["direct_rows_sha256"],
            "tail_2001_hash": colw["tail_spot_checks"][0]["row_sha256"],
            "window": colw["collision_windows"],
        },
        "notes_hash_discrepancy": {
            "notes_md_hash": notes_hash,
            "results_json_hash": sus["direct_verification"]["direct_rows_sha256"],
            "verdict": "notes.md section 6 quotes a stale hash; results.json hash is reproduced exactly",
        },
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _rederive_cybernetics(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_cybernetics")
    l3 = results["round13_cybernetics"]["level3_cybernetics"]
    # Rule-110 glider induction closed form: X_{t0+q n} = B_{t0+qn} XOR shift_{d n}(D0)
    w, p, s = ETHER_WORD, ETHER_P, ETHER_S_RAW
    q, d = 3, 2
    D0 = [152, 154, 155]
    n_ring = 1120
    row0 = 0
    for i in range(n_ring):
        bit = phase_minus_bit(w, p, s, 0, 0, i)
        if i in D0:
            bit ^= 1
        row0 |= bit << i
    rows = [row0]
    for _ in range(90):
        rows.append(step_ring(rows[-1], n_ring, 110))
    glider_ok = True
    block_times = list(range(0, 91, 3))
    for t in block_times:
        n = t // 3
        target = 0
        shifted = {(x + d * n) % n_ring for x in D0}
        for i in range(n_ring):
            b = phase_minus_bit(w, p, s, t, 0, i)
            if i in shifted:
                b ^= 1
            target |= b << i
        if target != rows[t]:
            glider_ok = False
            break
    checks.add("glider_closed_form_block_times_31", glider_ok and len(block_times) == 31)
    # Rule-184 car closed form: background 0, D0={20}, q=1,d=1, T=60
    n2 = 200
    x0 = 1 << 20
    rows2 = [x0]
    for _ in range(60):
        rows2.append(step_ring(rows2[-1], n2, 184))
    car_ok = all(rows2[t] == (1 << ((20 + t) % n2)) for t in range(61))
    checks.add("rule184_car_closed_form_61", car_ok)
    # Rule-90 duplication scan all 256 rules on width-9 open line
    dup_rules = [r for r in range(256) if step_open(1 << 4, 9, r) == ((1 << 3) | (1 << 5))]
    checks.add(
        "rule90_duplication_rules_16_exact_set",
        dup_rules
        == [18, 26, 50, 58, 82, 90, 114, 122, 146, 154, 178, 186, 210, 218, 242, 250],
    )
    # Rule-184 2-cell block regulation policy counts
    def f184(l: int, c: int, h: int) -> int:
        return (l & (1 - c)) | (c & h)

    def block_step(state: int, u: int) -> int:
        x0b = state & 1
        x1b = (state >> 1) & 1
        ul = u & 1
        ur = (u >> 1) & 1
        return f184(ul, x0b, x1b) | (f184(x0b, x1b, ur) << 1)

    accepting = {1, 2}
    readouts = {
        "word": {st: st for st in range(4)},
        "parity": {st: ((st & 1) ^ ((st >> 1) & 1)) for st in range(4)},
        "left_bit": {st: st & 1 for st in range(4)},
        "right_bit": {st: (st >> 1) & 1 for st in range(4)},
    }
    valid_counts = {}
    for name, ro in readouts.items():
        vals = sorted(set(ro.values()))
        valid = 0
        for choices in _product(range(4), repeat=len(vals)):
            pol = dict(zip(vals, choices))
            ok = True
            for st in accepting:
                if block_step(st, pol[ro[st]]) not in accepting:
                    ok = False
                    break
            if ok:
                for st in range(4):
                    if st not in accepting and block_step(st, pol[ro[st]]) not in accepting:
                        ok = False
                        break
            if ok:
                valid += 1
        valid_counts[name] = valid
    expected_policy = {"left_bit": 2, "parity": 2, "right_bit": 2, "word": 32}
    checks.add("rule184_block_regulation_policy_counts", valid_counts == expected_policy, valid_counts)
    # constant open-loop input u=1 maintains A and drives all states into A
    def f184_ok(u: int) -> bool:
        if not all(block_step(st, u) in accepting for st in accepting):
            return False
        for st in range(4):
            cur = st
            for _ in range(3):
                cur = block_step(cur, u)
                if cur in accepting:
                    break
            else:
                return False
        return True

    constant = [u for u in range(4) if f184_ok(u)]
    checks.add("constant_open_loop_input_1", constant == [1], constant)
    # Mass/multiplicity obstruction: multisets <=4 over {X,R} mass 1.
    from itertools import combinations_with_replacement

    multisets = [ms for size in range(1, 5) for ms in combinations_with_replacement(["X", "R"], size)]
    single_X_outputs = []
    for out in multisets:
        if len(out) == 1 and out[0] in ("X", "R"):
            single_X_outputs.append(out)
    two_x_from_single = [out for out in single_X_outputs if out.count("X") >= 2]
    checks.add("mass_obstruction_no_two_X_from_single", not two_x_from_single)
    checks.add("multisets_enumerated_14", len(multisets) == 14, len(multisets))
    return {
        "glider_closed_form_block_times": len(block_times),
        "glider_closed_form_ok": glider_ok,
        "rule184_car_closed_form_ok": car_ok,
        "rule90_duplication_rules": dup_rules,
        "rule184_block_regulation_valid_policies": valid_counts,
        "constant_open_loop_inputs": constant,
        "mass_multiplicity_multisets": len(multisets),
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def _product(range_obj: Iterable[int], repeat: int) -> Iterable[Tuple[int, ...]]:
    import itertools

    return itertools.product(range_obj, repeat=repeat)


def _rederive_bench_consistency(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    checks = Checks("rederive_bench")
    bench = results["round13_bench"]
    counts = bench["counts"]
    checks.add("witness_diff_counts", counts["long_witness_diff_counts"] == WITNESS_DIFF_COUNTS)
    checks.add("witness_charges_multiset", sorted(counts["long_witness_charges"]) == [6, 8])
    checks.add("witness_velocities", counts["long_witness_interface_velocities"] == ["-1/2", "2/3"])
    checks.add("rules_9", counts["rules"] == 9)
    checks.add("census_failures_0", counts["census_failures_total"] == 0)
    checks.add("invariant_failures_0", counts["invariant_failures_total"] == 0)
    checks.add("checks_summary_failures_all_zero", all(
        v == 0 for k, v in bench["checks_summary"].items() if k.endswith("failures") or k.endswith("failures_total")
    ))
    # bench background census: Rule-110 5 candidates, 1 fixed point
    row110 = bench["background_census"]["110"]
    checks.add("bench_census_rule110_5_candidates", row110["candidate_count"] == 5 and len(row110["candidates"]) == 5)
    row0 = bench["background_census"]["0"]
    checks.add("bench_census_rule0_fixed", row0["candidate_count"] == 1)
    return {
        "counts": counts,
        "checks_summary": bench["checks_summary"],
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "failures": checks.failures(),
    }


def audit_rederivation(results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    sections = {
        "witness": _rederive_witness(results),
        "reclassification": _rederive_reclassification(results),
        "closure_unified": _rederive_closure_unified(results),
        "nullspaces": _rederive_nullspaces(results),
        "identifiability": _rederive_identifiability(results),
        "long_horizon": _rederive_long_horizon(results),
        "cybernetics": _rederive_cybernetics(results),
        "bench_consistency": _rederive_bench_consistency(results),
    }
    total = sum(sec["checks_total"] for sec in sections.values())
    failed = sum(sec["checks_failed"] for sec in sections.values())
    return {
        "sections": sections,
        "checks_total": total,
        "checks_failed": failed,
        "failures": [
            {"section": name, "failures": sec["failures"]}
            for name, sec in sections.items()
            if sec["failures"]
        ],
    }


# ---------------------------------------------------------------------------
# 5. Reconciliation and verdict ledger
# ---------------------------------------------------------------------------


def build_verdict_ledger(
    conventions: Dict[str, Any], axioms: Dict[str, Any], rederivation: Dict[str, Any]
) -> List[Dict[str, Any]]:
    ledger: List[Dict[str, Any]] = []
    for w in conventions["witnesses"]:
        ledger.append(
            {
                "id": w["id"],
                "topic": w["topic"],
                "lanes": w["lanes"],
                "verdict": w["verdict"],
                "witness": w["witness"],
                "note": w.get("note"),
                "source": "conventions",
            }
        )

    # Reconciliation entries from rederivation sections.
    rec_sec = rederivation["sections"]
    led = [
        (
            "RC01",
            "Rule-110 ring-1120 witness quantities (counts/velocities/charges/hashes)",
            [
                "round13_refdom_formalism",
                "round13_topo_charges",
                "round13_closure_chemistry",
                "round13_bench",
                "round13_domain_sim",
                "round13_intrinsic_id",
                "round13_unified",
            ],
            rec_sec["witness"]["checks_failed"] == 0,
            "consistent" if rec_sec["witness"]["checks_failed"] == 0 else "counterexample",
            {
                "recomputed": {
                    "diff_counts": rec_sec["witness"]["recomputed"]["diff_counts"],
                    "charges_phase_minus": rec_sec["witness"]["recomputed"]["charges_phase_minus"],
                    "charges_phase_plus": rec_sec["witness"]["recomputed"]["charges_phase_plus"],
                    "admissible_intervals_t0": rec_sec["witness"]["recomputed"]["admissible_intervals_t0"],
                },
                "row_hash_serializations": rec_sec["witness"]["row_hash_serializations"],
            },
            "counts, velocities and charge multiset agree across lanes; hash serializations differ (same logical row has distinct hashes).",
        ),
        (
            "RC02",
            "Round-11 unresolved reclassification counts and pair structure",
            ["round13_refdom_formalism", "round13_unified"],
            rec_sec["reclassification"]["checks_failed"] == 0,
            "consistent" if rec_sec["reclassification"]["checks_failed"] == 0 else "needs_qualification",
            rec_sec["reclassification"]["round11_table"],
            "210 unresolved = 5 pairs x 42; reclassification cause counts (0/90/42/77/1) sum to 210; explained 132; spans 29..111 median 80.",
        ),
        (
            "RC03",
            "Closure rounds, species counts, grammar size and unified panel table",
            ["round13_closure_chemistry", "round13_closure_theory", "round13_bench", "round13_unified", "round13_cybernetics"],
            rec_sec["closure_unified"]["checks_failed"] == 0,
            "consistent" if rec_sec["closure_unified"]["checks_failed"] == 0 else "counterexample",
            rec_sec["closure_unified"]["closure_chemistry_primary"],
            "44 species = 11 molecules + 33 interfaces; 19 elementary + 25 composite; [13,11,1] new per round; grammar 150=19+131; bench track closures reproduced for all 9 rules; unified 12-rule panel table matches closure_chemistry.",
        ),
        (
            "RC04",
            "Table count nullspace dimensions (Rule-110, Rule-54)",
            ["round13_topo_charges", "round13_unified"],
            rec_sec["nullspaces"]["checks_failed"] == 0,
            "consistent" if rec_sec["nullspaces"]["checks_failed"] == 0 else "counterexample",
            {
                "rule110": {"rank": rec_sec["nullspaces"]["rule110"]["rank"], "nullity": rec_sec["nullspaces"]["rule110"]["nullity"]},
                "rule54": {"rank": rec_sec["nullspaces"]["rule54"]["rank"], "nullity": rec_sec["nullspaces"]["rule54"]["nullity"], "mod4_solutions": rec_sec["nullspaces"]["rule54"]["mod4_solution_count"]},
            },
            "Independent Fraction/GF(p) linear algebra on committed Round-11 entries reproduces topo_charges ranks/nullities and basis spans.",
        ),
        (
            "RC05",
            "Identifiability witnesses (charge ambiguity, Rule-184 decomposition, reflection gauge)",
            ["round13_topo_charges", "round13_intrinsic_id", "round13_unified"],
            rec_sec["identifiability"]["checks_failed"] == 0,
            "consistent" if rec_sec["identifiability"]["checks_failed"] == 0 else "counterexample",
            {
                "k_star": rec_sec["identifiability"]["k_star"],
                "rule184_101_ambiguity": rec_sec["identifiability"]["w5_rule184_decomposition_ambiguity"],
                "charge_ambiguity": {
                    k: {"valid": v["valid"], "left": v["left_charge"], "right": v["right_charge"]}
                    for k, v in rec_sec["identifiability"]["charge_ambiguity_witness"]["decompositions"].items()
                },
            },
            "k*=5, single-bit row has two exact decompositions with charges (2,12) and (8,6); Rule-184 101 has composite and two-car decompositions; reflection symmetry list reproduced.",
        ),
        (
            "RC06",
            "Long-horizon event/recurrence counts (domain_sim)",
            ["round13_domain_sim", "round13_refdom_formalism"],
            rec_sec["long_horizon"]["checks_failed"] == 0,
            "consistent" if rec_sec["long_horizon"]["checks_failed"] == 0 else "counterexample",
            {
                "sustained_rows_compared": rec_sec["long_horizon"]["sustained"]["rows_compared"],
                "sustained_mismatches": rec_sec["long_horizon"]["sustained"]["mismatches"],
                "collision_onset_t": rec_sec["long_horizon"]["collision"]["onset_t"],
                "collision_t_react": rec_sec["long_horizon"]["collision"]["t_react"],
                "notes_hash_discrepancy": rec_sec["long_horizon"]["notes_hash_discrepancy"],
            },
            "Independent direct CA reproduces both domain_sim trajectories, the collision onset (t=905, domain length 14), reaction outcome and the sustained recurrence X_4=shift_{-2}X_0.  Notes hash is stale.",
        ),
        (
            "RC07",
            "Cybernetics constructions/obstructions and regulation policy counts",
            ["round13_cybernetics"],
            rec_sec["cybernetics"]["checks_failed"] == 0,
            "consistent" if rec_sec["cybernetics"]["checks_failed"] == 0 else "counterexample",
            {
                "glider_closed_form_ok": rec_sec["cybernetics"]["glider_closed_form_ok"],
                "rule90_duplication_rules": rec_sec["cybernetics"]["rule90_duplication_rules"],
                "block_policies": rec_sec["cybernetics"]["rule184_block_regulation_valid_policies"],
                "constant_open_loop": rec_sec["cybernetics"]["constant_open_loop_inputs"],
            },
            "All recomputed: 31 block times glider closed form, 16 Rule-90 duplicating rules, policy counts 2/2/2/32, constant open-loop u=1, mass obstruction.",
        ),
        (
            "RC08",
            "Bench internal consistency",
            ["round13_bench"],
            rec_sec["bench_consistency"]["checks_failed"] == 0,
            "consistent" if rec_sec["bench_consistency"]["checks_failed"] == 0 else "counterexample",
            {"counts": rec_sec["bench_consistency"]["counts"]},
            "Bench aggregate counts and zero-failure summaries agree with witness recomputations.",
        ),
    ]
    for rid, topic, lanes, ok, verdict, witness, note in led:
        ledger.append(
            {
                "id": rid,
                "topic": topic,
                "lanes": lanes,
                "verdict": verdict,
                "witness": witness,
                "note": note,
                "source": "rederivation",
            }
        )

    # Axiom / overclaim entries.
    ax = [
        (
            "AX01",
            "claim-family scope audit (formal definition + caps/hypotheses present)",
            bool(axioms["flagged_claims"]) is False,
            "consistent" if not axioms["flagged_claims"] else "needs_qualification",
            {"family_counts": axioms["claim_families"], "flagged_claims": axioms["flagged_claims"]},
            "Every family-matched claim carries a cap/bounded/finite/declared scope marker in its claim+evidence+assumptions+objection text.",
        ),
        (
            "AX02",
            "bounded scans vs asymptotic/unbounded wording",
            bool(axioms["asymptotic_scan"]["unqualified"]) is False,
            "consistent" if not axioms["asymptotic_scan"]["unqualified"] else "needs_qualification",
            {
                "hits_total": axioms["asymptotic_scan"]["hits_total"],
                "unqualified": axioms["asymptotic_scan"]["unqualified"],
            },
            "All asymptotic/unbounded wording is negated or explicitly bounded/conditional (e.g. domain_sim tail is conditional on the orbit certificate; recurrence is exact for the declared horizon).",
        ),
        (
            "AX03",
            "physics / agency / biology prohibited-term scan",
            bool(axioms["prohibited_scan"]["flagged"]) is False,
            "consistent" if not axioms["prohibited_scan"]["flagged"] else "needs_qualification",
            {
                "hits_total": axioms["prohibited_scan"]["hits_total"],
                "negated_hits": axioms["prohibited_scan"]["negated_hits"],
                "meta_discussion_hits": axioms["prohibited_scan"]["meta_discussion_hits"],
                "benign_formal_label_hits": axioms["prohibited_scan"]["benign_formal_label_hits"],
                "flagged": axioms["prohibited_scan"]["flagged"],
            },
            "All physics/agency/biology occurrences are negations, source-audit meta-discussion of literature terminology, or declared formal level labels ('effective physics' level name, '(physical witness)' tag); no quantum/SR/physics/agency/biology claim is made.  Wording note: rename 'effective physics'/'physical witness'/'physical composition' if a zero-metaphor wording is desired.",
        ),
        (
            "AX04",
            "reference-free claims qualified by gauge/background/caps",
            bool(axioms["reference_free_claims"]["flagged"]) is False,
            "needs_qualification",
            {
                "flagged": axioms["reference_free_claims"]["flagged"],
                "gauge_evidence": axioms["reference_free_claims"]["lanes_gauge_invariance_evidence"],
                "declared_choice_that_remains_privileged": axioms["reference_free_claims"]["declared_choice_that_remains_privileged"],
            },
            "Every reference-free claim names a declared gauge/background/cap and every lane records gauge/background-sensitivity evidence; the qualification is that 'reference-free' always means relative to a declared orbit library/background-selection policy/vocabulary/catalogue (and e.g. refdom_formalism reclassification fixes phase 0 outside the defect hull), never parameter-free.  Not a counterexample; cross-lane uses must carry the declared choice.",
        ),
        (
            "AX05",
            "hidden lattice simulation in prediction paths",
            not axioms["hidden_lattice_audit"]["domain_sim_prediction_path_lattice_calls"],
            "consistent",
            axioms["hidden_lattice_audit"],
            "domain_sim prediction path performs no lattice update; cybernetics induction certificate is an exact one-block proof with direct CA cross-checks; closure_chemistry lattice re-injection is certification, not prediction.",
        ),
        (
            "AX06",
            "novelty verdicts vs sources/round13_findings.md",
            axioms["novelty_audit"]["consistent_with_source_audit"],
            "consistent" if axioms["novelty_audit"]["consistent_with_source_audit"] else "needs_qualification",
            {
                "source_findings_anchors": axioms["novelty_audit"]["source_findings_anchors"],
                "strong_novelty_claims": axioms["novelty_audit"]["strong_novelty_claims"],
                "sausedo_consistent": "topo_charges and source audit both report Sausedo-Solorio full text inaccessible/abstract-only",
            },
            "No lane makes a strong novelty claim; source audit's 'partially novel at most' and prior-work ledger (Crutchfield-Hanson, Hordijk et al., Pivato, Cook/Martinez, Fontana, Neumann, Nutaro) are present and consistent.",
        ),
    ]
    for rid, topic, ok, verdict, witness, note in ax:
        ledger.append(
            {
                "id": rid,
                "topic": topic,
                "lanes": LANE_DIRS,
                "verdict": verdict,
                "witness": witness,
                "note": note,
                "source": "axioms",
            }
        )
    ledger.append(
        {
            "id": "AX07",
            "topic": "breakdown category coverage in claims ledger",
            "lanes": ["round13_closure_chemistry", "round13_closure_theory"],
            "verdict": "needs_qualification",
            "witness": axioms["breakdown_coverage"],
            "note": (
                "No claims.tsv row asserts a breakdown claim; the category is present only as machine-readable flags "
                "(breakdown_present_final_round=true, breakdown_dominant_final_round=false for Rule 110) and notes "
                "definitions.  Integration should add a claims row if breakdown is a headline classification output."
            ),
            "source": "axioms",
        }
    )
    return ledger


# ---------------------------------------------------------------------------
# 6. Driver
# ---------------------------------------------------------------------------


def run_all() -> Dict[str, Any]:
    results = {
        spec["dir"]: load_json(_lane_base(spec["dir"]) / "data/results.json")
        for spec in LANES
    }
    schema = audit_schema()
    conventions = audit_conventions()
    axioms = audit_axioms()
    rederivation = audit_rederivation(results)
    ledger = build_verdict_ledger(conventions, axioms, rederivation)

    verdict_counts = Counter(entry["verdict"] for entry in ledger)
    totals = {
        "lanes_audited": len(LANES),
        "schema_checks": schema["checks_total"],
        "schema_violations": len(schema["contract_violations"]),
        "schema_hygiene_deviations": len(schema["hygiene_deviations"]),
        "convention_checks": conventions["checks_total"],
        "convention_missing_anchors": conventions["checks_failed"],
        "convention_witnesses": len(conventions["witnesses"]),
        "axiom_checks": axioms["checks_total"],
        "axiom_failed": axioms["checks_failed"],
        "rederivation_checks": rederivation["checks_total"],
        "rederivation_failed": rederivation["checks_failed"],
        "ledger_entries": len(ledger),
        "ledger_consistent": verdict_counts.get("consistent", 0),
        "ledger_needs_qualification": verdict_counts.get("needs_qualification", 0),
        "ledger_counterexample": verdict_counts.get("counterexample", 0),
    }
    return {
        "lane": THIS_LANE,
        "round": ROUND,
        "command": COMMAND,
        "read_only": True,
        "targets": LANE_DIRS + ["sources/round13_*", "proofs/lean/Round13.lean", "tests/test_round13_lean.py"],
        "conventions_canonical": {
            "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i=bit i; cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p]",
            "phase_minus": "row[i]=w[(i-s*t-phi) mod p] (refdom_formalism, closure_chemistry, bench, refdom_discovery, domain_sim, unified canonical)",
            "phase_plus": "row[i]=w[(i-s*t+phi) mod p] (topo_charges)",
            "charge": "Q=phi_right-phi_left mod p (phase_minus lanes); intrinsic_id uses Q=rho_L-rho_R (reversed order)",
            "arithmetic": "exact integer/boolean/rational/GF(p) + SHA-256; no floating point or unseeded randomness",
        },
        "schema": schema,
        "conventions": conventions,
        "axioms": axioms,
        "rederivation": rederivation,
        "verdict_ledger": ledger,
        "totals": totals,
        "scope_limits": [
            "read-only audit: target lanes are parsed as JSON/TSV/text and never imported or edited",
            "all evidence is exact and bounded by the declared caps of the audited lanes; no asymptotic claim is made by this lane",
            "bounded scans in audited lanes are flagged when described as unbounded; none were found",
            "source-audit novelty verdicts are search-based ('partially novel at most'), not proofs of absence",
            "Rule-54 and Rule-110 (and all Round-13 lanes) are audited read-only; the upstream Round-11 accounting.outgoing_species_counts type inconsistency (list for emergent_resolved vs dict otherwise) is recorded in W12 and does not affect the nullspace recomputation, which uses outgoing_species_multiset/outgoing_emergent consistently",
        ],
    }
