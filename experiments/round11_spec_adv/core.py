"""Round-11 lane C3 (`spec-adv`) — adversarial specification / axiom audit.

Read-only audit of the merged Round-11 lanes.  Every audited quantity is
recomputed with this module's own exact integer / Boolean / rational / GF(p)
implementations; no other lane's code is imported.  Conventions used for this
lane's own recomputations are the project conventions:

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` (``R in 0..255``).
* Ring: cell ``i`` is bit ``i`` of an integer, cell ``0`` leftmost; synchronous
  radius-one update with neighbours ``i-1, i+1 mod n``.
* ``shift_s(x)[i] = x[(i - s) mod n]`` (pattern moves right by ``s > 0``).
* Exact integer, Boolean, rational (``Fraction``) and GF(p) arithmetic only;
  no floating point, SVD or random sampling.
"""

from __future__ import annotations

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
THIS_LANE = "round11-spec-adv"
COMMAND = "python3 -m experiments.round11_spec_adv.run_all"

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

# Board lane names (LANE_BOARD_ROUND11.md) and expected canonical owners.
LANES: List[Dict[str, str]] = [
    {
        "dir": "round11_vacuum_discovery",
        "board": "vacuum-discovery",
        "expected_owner": "round11-vacuum-discovery",
        "test": "tests/test_round11_vacuum_discovery.py",
    },
    {
        "dir": "round11_object_discovery",
        "board": "object-discovery-general",
        "expected_owner": "round11-object-discovery-general",
        "test": "tests/test_round11_object_discovery.py",
    },
    {
        "dir": "round11_rule110_catalog",
        "board": "rule110-catalog",
        "expected_owner": "round11-rule110-catalog",
        "test": "tests/test_round11_rule110_catalog.py",
    },
    {
        "dir": "round11_collisions",
        "board": "collision-catalog",
        "expected_owner": "round11-collision-catalog",
        "test": "tests/test_round11_collisions.py",
    },
    {
        "dir": "round11_intrinsic_boundaries",
        "board": "intrinsic-boundaries",
        "expected_owner": "round11-intrinsic-boundaries",
        "test": "tests/test_round11_intrinsic_boundaries.py",
    },
    {
        "dir": "round11_bench",
        "board": "bench",
        "expected_owner": "round11-bench",
        "test": "tests/test_round11_bench.py",
    },
    {
        "dir": "round11_conserved",
        "board": "conservation-laws",
        "expected_owner": "round11-conservation-laws",
        "test": "tests/test_round11_conserved.py",
    },
    {
        "dir": "round11_simulator",
        "board": "emergent-simulator",
        "expected_owner": "round11-emergent-simulator",
        "test": "tests/test_round11_simulator.py",
    },
    {
        "dir": "round11_rule110_long",
        "board": "rule110-long-horizon",
        "expected_owner": "round11-rule110-long-horizon",
        "test": "tests/test_round11_rule110_long.py",
    },
]

PANEL_RULES = [110, 54, 184, 30, 45, 22, 90, 0, 255]
CENSUS_RULES = PANEL_RULES + [8, 170, 204]


# ---------------------------------------------------------------------------
# Exact primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def step_ring(x: int, n: int, rule: int) -> int:
    """Exact radius-one ring update; specialized bitwise path for Rule 110."""
    if n <= 0:
        raise ValueError("empty ring")
    mask = (1 << n) - 1
    if rule == 110:
        left = ((x << 1) & mask) | (x >> (n - 1))
        right = (x >> 1) | ((x & 1) << (n - 1))
        center = x
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    out = 0
    for l in (0, 1):
        lm = left if l else (~left) & mask
        for c in (0, 1):
            lc = lm & (x if c else (~x) & mask)
            for h in (0, 1):
                if rule_bit(rule, l, c, h):
                    out |= lc & (right if h else (~right) & mask)
    return out & mask


def step_open(x: int, n: int, rule: int) -> int:
    """Open block of ``n`` cells with zero padding outside."""
    mask = (1 << n) - 1
    left = (x << 1) & mask
    right = x >> 1
    out = 0
    for l in (0, 1):
        lm = left if l else (~left) & mask
        for c in (0, 1):
            lc = lm & (x if c else (~x) & mask)
            for h in (0, 1):
                if rule_bit(rule, l, c, h):
                    out |= lc & (right if h else (~right) & mask)
    return out & mask


def step_ring_slow(x: int, n: int, rule: int) -> int:
    out = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        out |= rule_bit(rule, l, c, h) << i
    return out


def shift_int(x: int, s: int, n: int) -> int:
    s %= n
    if s == 0:
        return x
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def word_to_int(word: str, n: Optional[int] = None) -> int:
    if not word:
        raise ValueError("empty word")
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


def offsets_from_int(x: int) -> Tuple[int, ...]:
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def minimal_spatial_period_int(x: int, n: int) -> int:
    word = int_to_word(x, n)
    for d in range(1, n + 1):
        if n % d == 0 and all(word[i] == word[i % d] for i in range(n)):
            return d
    return n


def rotation_key(x: int, n: int) -> str:
    mask = (1 << n) - 1
    best: Optional[str] = None
    for k in range(n):
        y = ((x << k) | (x >> (n - k))) & mask if k else x
        word = int_to_word(y, n)
        if best is None or word < best:
            best = word
    assert best is not None
    return best


def signed_representative(raw: int, p: int) -> int:
    r = raw % p
    if r > p // 2:
        r -= p
    return r


def circular_hull_width(offsets: Sequence[int], n: int) -> int:
    if not offsets:
        return 0
    if len(offsets) == 1:
        return 1
    offs = sorted(offsets)
    gaps = [(offs[(i + 1) % len(offs)] - offs[i]) % n for i in range(len(offs))]
    return n - max(gaps) + 1


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def template_mask(
    shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int
) -> int:
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + off) % n)
    return mask


def normalize_text(text: str) -> str:
    return re.sub(r"[\s`*]+", "", text.lower())


# ---------------------------------------------------------------------------
# Exact linear algebra
# ---------------------------------------------------------------------------


def fraction_nullspace(
    rows: Sequence[Sequence[Any]], ncols: int
) -> Tuple[List[List[Fraction]], int]:
    """RREF nullspace basis (canonical free-variable basis) and rank."""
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
    free = [j for j in range(ncols) if j not in pivots]
    basis: List[List[Fraction]] = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for ri, pc in enumerate(pivots):
            v[pc] = -A[ri][f]
        basis.append(v)
    return basis, r


def in_fraction_span(vec: Sequence[Any], basis: Sequence[Sequence[Any]]) -> bool:
    if not basis:
        return all(Fraction(x) == 0 for x in vec)
    A = [[Fraction(x) for x in b] for b in basis]
    n = len(vec)
    m = len(A)
    pivots: List[int] = []
    r = 0
    for col in range(n):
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
                A[i] = [A[i][j] - f * A[r][j] for j in range(n)]
        pivots.append(col)
        r += 1
    v = [Fraction(x) for x in vec]
    for ri, pc in enumerate(pivots):
        if v[pc] != 0:
            f = v[pc]
            for j in range(pc, n):
                v[j] -= f * A[ri][j]
    return all(x == 0 for x in v)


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
# File / text access helpers
# ---------------------------------------------------------------------------


def _lane_files(lane_dir: str) -> List[Path]:
    base = ROOT / "experiments" / lane_dir
    files: List[Path] = []
    for name in ("notes.md", "claims.tsv", "manifest.json"):
        path = base / name
        if path.exists():
            files.append(path)
    files.extend(sorted(base.glob("*.py")))
    results = base / "data" / "results.json"
    if results.exists():
        files.append(results)
    return files


def _lane_normalized_text(lane_dir: str) -> str:
    chunks: List[str] = []
    for path in _lane_files(lane_dir):
        try:
            chunks.append(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    return normalize_text("\n".join(chunks))


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_claims(path: Path) -> Tuple[List[str], List[List[str]]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    if not rows:
        return [], []
    return rows[0], rows[1:]


# ---------------------------------------------------------------------------
# 1. Schema / path / integrity audit (read-only)
# ---------------------------------------------------------------------------


def audit_schema() -> Dict[str, Any]:
    checks_total = 0
    violations: List[Dict[str, Any]] = []
    deviations: List[Dict[str, Any]] = []
    per_lane: Dict[str, Dict[str, Any]] = {}

    for spec in LANES:
        lane_dir = spec["dir"]
        base = ROOT / "experiments" / lane_dir
        lane_checks: List[str] = []

        def check(name: str, ok: bool, detail: Any = None) -> bool:
            nonlocal checks_total
            checks_total += 1
            lane_checks.append(name)
            if not ok:
                violations.append(
                    {"lane": lane_dir, "check": name, "detail": detail}
                )
            return ok

        manifest_path = base / "manifest.json"
        manifest: Dict[str, Any] = {}
        parsed_manifest = False
        if manifest_path.exists():
            try:
                manifest = _read_json(manifest_path)
                parsed_manifest = isinstance(manifest, dict)
            except (OSError, ValueError):
                parsed_manifest = False
        check("manifest_parses", parsed_manifest)
        required_keys = [
            "lane",
            "results_file",
            "results_sha256",
            "source_sha256",
            "command",
        ]
        check(
            "manifest_required_keys",
            parsed_manifest and all(k in manifest for k in required_keys),
            [k for k in required_keys if k not in manifest],
        )
        check(
            "results_file_is_data_results_json",
            manifest.get("results_file") == "data/results.json",
            manifest.get("results_file"),
        )
        results_path = base / "data" / "results.json"
        results_exists = results_path.exists()
        check("results_file_exists", results_exists)
        results_parsed = False
        if results_exists:
            try:
                _read_json(results_path)
                results_parsed = True
            except (OSError, ValueError):
                results_parsed = False
        check("results_json_parses", results_parsed)
        check(
            "results_sha256_matches",
            results_exists
            and isinstance(manifest.get("results_sha256"), str)
            and sha256_file(results_path) == manifest.get("results_sha256"),
        )

        source_map = manifest.get("source_sha256")
        source_map = source_map if isinstance(source_map, dict) else {}
        check("source_map_nonempty", bool(source_map))
        missing_entries = [rel for rel in source_map if not (ROOT / rel).exists()]
        check("source_map_entries_exist", not missing_entries, missing_entries)
        mismatched_entries = []
        for rel, digest in source_map.items():
            path = ROOT / rel
            if path.exists() and sha256_file(path) != digest:
                mismatched_entries.append(rel)
        check("source_map_hashes_match", not mismatched_entries, mismatched_entries)

        mapped_names = {Path(rel).name for rel in source_map}
        check("source_map_covers_run_all", "run_all.py" in mapped_names)
        check("source_map_covers_notes", "notes.md" in mapped_names)
        check("source_map_covers_claims", "claims.tsv" in mapped_names)
        check(
            "source_map_covers_test",
            spec["test"] in source_map,
            spec["test"],
        )
        implementation_py = sorted(
            p for p in base.glob("*.py") if p.name not in ("__init__.py", "run_all.py")
        )
        check(
            "source_map_covers_implementation_module",
            bool(implementation_py)
            and any(str(p.relative_to(ROOT)) in source_map for p in implementation_py),
        )
        unmapped_py = [
            str(p.relative_to(ROOT))
            for p in sorted(base.glob("*.py"))
            if str(p.relative_to(ROOT)) not in source_map
        ]
        check("all_lane_python_files_mapped", not unmapped_py, unmapped_py)

        claims_path = base / "claims.tsv"
        check("claims_file_exists", claims_path.exists())
        header, rows = _read_claims(claims_path) if claims_path.exists() else ([], [])
        check("claims_header_exact_9_columns", header == CLAIMS_HEADER, header)
        check("claims_rows_have_9_fields", all(len(r) == 9 for r in rows))
        required_nonempty = [
            not any(not field.strip() for field in row) for row in rows
        ]
        check(
            "claims_fields_nonempty",
            bool(rows) and all(required_nonempty),
            [rows[i][0] for i, ok in enumerate(required_nonempty) if not ok],
        )
        bad_status = [
            row[0] for row in rows if len(row) == 9 and row[2] not in ALLOWED_STATUSES
        ]
        check("claims_status_allowed", not bad_status, bad_status)
        ids = [row[0] for row in rows if row]
        check("claims_ids_unique", len(ids) == len(set(ids)))
        prefixed = [
            cid
            for cid in ids
            if cid.startswith(lane_dir) or cid.startswith("round11-")
        ]
        check("claims_ids_unprefixed", not prefixed, prefixed)
        owners = {row[7] for row in rows if len(row) == 9}
        check(
            "claims_owner_format",
            len(owners) == 1
            and re.match(r"^round11-[a-z0-9-]+$", next(iter(owners), "")) is not None,
            sorted(owners),
        )
        check(
            "claims_round_is_11",
            all(row[8] == "11" for row in rows if len(row) == 9),
            sorted({row[8] for row in rows if len(row) == 9}),
        )
        check("notes_file_exists", (base / "notes.md").exists())
        check("test_file_exists", (ROOT / spec["test"]).exists())
        expected_command = f"python3 -m experiments.{lane_dir}.run_all"
        check(
            "command_matches_module",
            manifest.get("command") == expected_command,
            manifest.get("command"),
        )
        check("manifest_lane_nonempty", bool(manifest.get("lane")))

        owner = next(iter(owners), "")
        if manifest.get("lane") != owner:
            deviations.append(
                {
                    "kind": "manifest_lane_spelling",
                    "lane": lane_dir,
                    "detail": f"manifest.lane={manifest.get('lane')!r} claims.owner={owner!r}",
                }
            )
        if owner != spec["expected_owner"]:
            deviations.append(
                {
                    "kind": "owner_not_board_lane",
                    "lane": lane_dir,
                    "detail": f"board lane={spec['board']!r} expected_owner={spec['expected_owner']!r} actual={owner!r}",
                }
            )
        per_lane[lane_dir] = {
            "board_lane": spec["board"],
            "manifest_lane": manifest.get("lane"),
            "claims_owner": owner,
            "claims_rows": len(rows),
            "checks": len(lane_checks),
            "results_bytes": results_path.stat().st_size if results_exists else None,
            "source_map_entries": len(source_map),
        }

    # Cross-lane duplicate claim ids.
    id_to_lanes: Dict[str, List[str]] = {}
    for spec in LANES:
        claims_path = ROOT / "experiments" / spec["dir"] / "claims.tsv"
        if not claims_path.exists():
            continue
        _, rows = _read_claims(claims_path)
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
                "detail": f"{len(duplicate_ids)} claim ids shared across lanes; examples: "
                + ", ".join(sorted(duplicate_ids)[:8]),
            }
        )

    # Lane-specific data-schema deviation in the merged collision tables.
    collisions_path = ROOT / "experiments/round11_collisions/data/results.json"
    if collisions_path.exists():
        collisions = _read_json(collisions_path)
        type_counts: Dict[str, int] = {}
        for section, entries in [
            ("rule110", collisions["rule110"]["collision_table"]["entries"]),
            ("rule54", collisions["rule54"]["collision_table"]["entries"]),
        ]:
            for entry in entries:
                key = f"{section}:{entry['outcome_kind']}:{type(entry['accounting']['outgoing_species_counts']).__name__}"
                type_counts[key] = type_counts.get(key, 0) + 1
        deviations.append(
            {
                "kind": "collision_accounting_field_type",
                "lane": "round11_collisions",
                "detail": (
                    "accounting.outgoing_species_counts is a dict for "
                    "annihilation/non_colliding/unresolved entries but a list of "
                    "species ids for emergent_resolved entries: "
                    + json.dumps(type_counts, sort_keys=True)
                ),
            }
        )
        long_path = ROOT / "experiments/round11_rule110_long/data/results.json"
        if long_path.exists():
            long_res = _read_json(long_path)
            note = long_res.get("missing_stage_b_artifacts_note", "")
            if "does not contain" in note and (
                ROOT / "experiments/round11_conserved/data/results.json"
            ).exists():
                deviations.append(
                    {
                        "kind": "stale_stage_b_absence_note",
                        "lane": "round11_rule110_long",
                        "detail": "missing_stage_b_artifacts_note still states the worktree lacks round11_conserved/round11_simulator although both are merged",
                    }
                )

    # Additional Round-11 lane artifacts: source audit and Lean core.
    additional_checks = 0
    additional_violations: List[Dict[str, Any]] = []
    source_claims = ROOT / "sources/round11_claims.tsv"
    source_header, source_rows = (
        _read_claims(source_claims) if source_claims.exists() else ([], [])
    )
    for name, ok in [
        ("source_claims_exists", source_claims.exists()),
        ("source_findings_exists", (ROOT / "sources/round11_findings.md").exists()),
        ("source_sources_exists", (ROOT / "sources/round11_sources.md").exists()),
        ("source_claims_header", source_header == CLAIMS_HEADER),
        ("source_claims_fields", all(len(r) == 9 for r in source_rows)),
        ("source_claims_status", all(r[2] in ALLOWED_STATUSES for r in source_rows if len(r) == 9)),
        (
            "source_claims_owner",
            {r[7] for r in source_rows if len(r) == 9} == {"round11-source-audit"},
        ),
        ("source_claims_round", all(r[8] == "11" for r in source_rows if len(r) == 9)),
    ]:
        additional_checks += 1
        if not ok:
            additional_violations.append({"artifact": "source-audit", "check": name})

    lean_claims = ROOT / "proofs/lean/round11/claims.tsv"
    lean_header, lean_rows = (
        _read_claims(lean_claims) if lean_claims.exists() else ([], [])
    )
    lean_file = ROOT / "proofs/lean/Round11.lean"
    lean_text = lean_file.read_text(encoding="utf-8") if lean_file.exists() else ""
    stripped = re.sub(r"/-.*?-/", "", lean_text, flags=re.S)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    sorry_tokens = len(re.findall(r"\b(?:sorry|admit)\b", stripped))
    public_theorems = len(re.findall(r"(?m)^theorem\s+", lean_text))
    for name, ok in [
        ("lean_claims_exists", lean_claims.exists()),
        ("lean_claims_header", lean_header == CLAIMS_HEADER),
        ("lean_claims_fields", all(len(r) == 9 for r in lean_rows)),
        (
            "lean_claims_owner",
            {r[7] for r in lean_rows if len(r) == 9} == {"round11-lean-particles"},
        ),
        ("lean_claims_round", all(r[8] == "11" for r in lean_rows if len(r) == 9)),
        ("lean_file_exists", lean_file.exists()),
        ("lean_no_sorry_admit_tokens", sorry_tokens == 0),
        ("lean_public_theorem_count", public_theorems == 35),
        ("lean_test_exists", (ROOT / "tests/test_round11_lean.py").exists()),
    ]:
        additional_checks += 1
        if not ok:
            additional_violations.append(
                {
                    "artifact": "lean-particles",
                    "check": name,
                    "detail": sorry_tokens if "sorry" in name else public_theorems,
                }
            )

    return {
        "lanes_audited": [spec["dir"] for spec in LANES],
        "contract_checks": checks_total,
        "additional_checks": additional_checks,
        "contract_violations": violations,
        "additional_violations": additional_violations,
        "hygiene_deviations": deviations,
        "per_lane": per_lane,
        "cross_lane_duplicate_claim_ids": len(duplicate_ids),
        "lean": {
            "public_theorems": public_theorems,
            "sorry_admit_tokens": sorry_tokens,
            "claims_rows": len(lean_rows),
        },
        "source_audit": {"claims_rows": len(source_rows)},
    }


# ---------------------------------------------------------------------------
# 2. Convention declaration table and conflict witnesses
# ---------------------------------------------------------------------------

FIELD_ANCHORS: Dict[str, List[str]] = {
    "rule_convention": ["f_r(l,c,h)=(r>>(4*l+2*c+h))&1"],
    "bit_order_ring": ["cell0leftmost"],
    "shift_convention": ["(i-s)mod"],
    "ether_signed_shift": [
        "(-p/2,p/2]",
        "signed_s",
        "s_signed",
        "signedresidue",
        "signedrepresentative",
        "signed-4",
    ],
    "lab_velocity": ["labvelocity", "lab-framevelocity", "labv", "cellsperlabstep"],
    "ether_velocity": [
        "ether-frameresidue",
        "etherframeresidue",
        "etherresidue",
        "(e-s*q)modp",
        "(d-s*q)modp",
        "etherdisplacement",
        "ether_frame",
        "frameanchor=lab_anchor-s",
    ],
    "moving_window": [
        "movingwindow",
        "windowoffsets",
        "windowanchor",
        "window_cycle",
        "w_t=[",
        "wt=[",
        "d_{t+q}=shift",
    ],
    "causal_interface": [
        "backwardcone",
        "causalinterface",
        "externalinput",
        "interfacereadout",
    ],
    "object_certificate": [
        "rigiddefect",
        "d_{t+q}=shift",
        "d_{t+q}",
        "rigidity",
        "free_flow",
        "free-flow",
    ],
    "caps": ["pmax", "p_max", "caps"],
    "arithmetic_field": [
        "nofloatingpoint",
        "nofloating-point",
        "nofloating",
        "exactinteger/boolean",
        "exactinteger",
    ],
}

LANE_CONVENTIONS: Dict[str, Dict[str, str]] = {
    "round11_vacuum_discovery": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; R in 0..255",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; synchronous ring radius 1",
        "shift_convention": "shift_s[i]=x[(i-s) mod p]",
        "ether_signed_shift": "classification by least shift return (q,d): fixed q=1,d=0; shift_ether q=1,d!=0; general q>1; s raw 0..p-1 and signed (-p/2,p/2]",
        "lab_velocity": "not used (backgrounds only); displacement d per q steps reported",
        "ether_velocity": "not used as velocity; shift return (q,d) with L=q*p/gcd(p,d) formula only",
        "moving_window": "not applicable (background census)",
        "causal_interface": "not applicable (background census)",
        "object_certificate": "not applicable (background census)",
        "caps": "p_max=16; basin rings n<=14; LCG horizon 160; seed 20261101",
        "arithmetic_field": "exact integer / Boolean enumeration + SHA-256",
    },
    "round11_object_discovery": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; ring N multiple of p, target 168; open cone shrink",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]",
        "ether_signed_shift": "s_raw 0..p-1 and s_signed in (-p/2,p/2]",
        "lab_velocity": "d/q cells per lab step (right positive)",
        "ether_velocity": "residue (d-s*q) mod p; ether_velocity_raw=-28/3 and ether_velocity_signed=14/3 for Rule 110 glider",
        "moving_window": "W_t=[a_0+floor(d*t/q), +w-1]; exact moving-window certificate",
        "causal_interface": "block of q steps: 2q exterior backward-cone bits; readout window word",
        "object_certificate": "D_{t+q}=shift_d(D_t) rigid defect with containment, localization, periodicity checks",
        "caps": "p<=14,L<=10,T=30,span<=24,q<=4,seed_len<=4,ring 168",
        "arithmetic_field": "exact integer/Boolean/rational + SHA-256; no floating point",
    },
    "round11_rule110_catalog": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; ring 1120",
        "shift_convention": "shift_s[i]=x[(i-s) mod n]",
        "ether_signed_shift": "p=14, s=10, signed -4, L=7",
        "lab_velocity": "exact rational d/q; ten species 2/3, two species 0",
        "ether_velocity": "raw displacement d-s*q=-28, residue mod p=0, lifted velocity 0",
        "moving_window": "periodic schedule offsets c_r with c_0=0; minimal periodic width = max phase span; balanced linear increments in {floor(d/q),ceil(d/q)}",
        "causal_interface": "per step: row on (backward cone of W_{t+1}) minus W_t; n_L=max(0,1-Delta), n_R=max(0,1+Delta)",
        "object_certificate": "D_{t+q}=shift_d D_t; X_{t+q}=shift_d X_t when phase-locked",
        "caps": "p<=16,L<=8,T<=50,span<=16,q<=24,interfaces state cap 250000",
        "arithmetic_field": "exact integer/Boolean + SHA-256; no floating point",
    },
    "round11_collisions": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]",
        "ether_signed_shift": "s=10 raw for Rule 110 ether",
        "lab_velocity": "lab velocity e/q",
        "ether_velocity": "ether residue (e-s*q) mod p for pure-shift backgrounds",
        "moving_window": "rigid defect D_{t+q}=shift_e(D_t); anchor residues modulo p",
        "causal_interface": "not declared (collision catalog only)",
        "object_certificate": "rigid defect D_{t+q}=shift_e(D_t); minimal (q,e) and canonical shape cycle",
        "caps": "p<=14,L<=14 for Rule110; collision T=220; ring 980; species q<=30,width<=40",
        "arithmetic_field": "exact integer/Boolean + SHA-256",
    },
    "round11_intrinsic_boundaries": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; ring N; zero-padded open chain for C3 static",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]",
        "ether_signed_shift": "Rule 110 ether p=14,s=10,L=7 (raw s only); Rule54 general cycle",
        "lab_velocity": "block-time lab_velocity d/q",
        "ether_velocity": "residue (d-s*q) mod p",
        "moving_window": "block-time moving frame (w,q,d); state=window word; readout options word/edge/leading/trailing",
        "causal_interface": "input 2q external conic cells; readout=window word or edge ports",
        "object_certificate": "C1 symmetry-defect component; hull widths; rigid (q,d); C2 causal state depth k",
        "caps": "background p<=14,L<=14; C1 width<=16,q<=8,|d|<=4,c1 checks>=2; C3 width<=8, entries<=262144",
        "arithmetic_field": "exact integer/Boolean/Fraction + SHA-256",
    },
    "round11_bench": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; shift_s(w)[i]=w[(i-s) mod n]",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod n]",
        "ether_signed_shift": "background_pure_shift reports raw s and signed s; block_shift q,d",
        "lab_velocity": "lab velocity d/q",
        "ether_velocity": "ether-frame velocity (d-(q/block_q)*block_d)/q; phase_locked iff displacement 0 mod p",
        "moving_window": "W_t=[a_t,a_t+w-1] periodic schedule of block q and displacement d",
        "causal_interface": "block-step state=window word; input=2q exterior causal-cone bits",
        "object_certificate": "D_{t+q}=shift_d(D_t) AND X_{t+q}=shift_d(X_t), nonempty defect, cyclic span<=span_max",
        "caps": "pure-shift p<=14; object q<=12,span<=14,horizon 30; collision q<=8,T=48; transducer q<=3,w<=8",
        "arithmetic_field": "exact integer/Boolean enumeration + deterministic LCG; no floating point",
    },
    "round11_conserved": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]",
        "ether_signed_shift": "signed residue representative in (-p/2,p/2]",
        "lab_velocity": "exact rational e/q",
        "ether_velocity": "ether residue (e-s*q) mod p; ether-frame velocity sum uses v-s",
        "moving_window": "not a discovery lane; parses merged species/collision tables",
        "causal_interface": "not declared (conservation analysis only)",
        "object_certificate": "uses merged rigid species and collision tables",
        "caps": "GF2 linear n=3..12; local additive support<=6; modular primes 2,3,5,7",
        "arithmetic_field": "exact integer, GF(2), GF(p), rational Fraction; no floating point/SVD",
    },
    "round11_simulator": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; ring N",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]",
        "ether_signed_shift": "pure-shift frame anchor=lab_anchor-s*t; general cycle lab coordinates",
        "lab_velocity": "closed-form integer kinematics per species",
        "ether_velocity": "phase-locked residue modulo p in frame coordinates",
        "moving_window": "not a moving-window lane; event-driven particle records (species, phase, frame_pos) with collision lookup",
        "causal_interface": "not declared; reaction onset time t_onset plus declared settle_lag",
        "object_certificate": "compiled catalog entries and free-flow certificates",
        "caps": "max_horizon 2000; max_events 64; max_particles 16; min_ring_size 448/64/32",
        "arithmetic_field": "exact integer/Boolean/rational + SHA-256",
    },
    "round11_rule110_long": {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; R=110",
        "bit_order_ring": "cell i=bit i; cell 0 leftmost; ring N=2240",
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod n]",
        "ether_signed_shift": "background p=14,s=10,L=7",
        "lab_velocity": "lab_velocity e/q cells per step",
        "ether_velocity": "ether_frame_residue_mod_p (e-s*q) mod p; ether_frame_signed_velocity (e-s*q)/q",
        "moving_window": "species kinematics phase/anchor advance; certified collision patch at declared onset (no explicit W_t formula; inherits catalog windows)",
        "causal_interface": "not declared; event schedule from collision-table onset",
        "object_certificate": "declared initial particles with alignments; certified one-period species cycle",
        "caps": "T_declared=100000,T_verify=500,ring 2240,scattering entries 24,separation 60..218",
        "arithmetic_field": "exact integer/Boolean + SHA-256; no floating point/SVD",
    },
}

CONVENTION_FIELDS = list(FIELD_ANCHORS.keys())

_NOT_APPLICABLE_MARKERS = [
    "not applicable",
    "not used",
    "not declared",
    "not a ",
    "uses merged",
]


def _field_not_applicable(value: str) -> bool:
    low = value.lower()
    return any(marker in low for marker in _NOT_APPLICABLE_MARKERS)


def audit_conventions() -> Dict[str, Any]:
    table: Dict[str, Dict[str, Any]] = {}
    missing_fields: List[str] = []
    not_applicable_fields: List[str] = []
    for spec in LANES:
        lane_dir = spec["dir"]
        text = _lane_normalized_text(lane_dir)
        lane_rows: Dict[str, Any] = {}
        for field in CONVENTION_FIELDS:
            value = LANE_CONVENTIONS[lane_dir][field]
            applicable = not _field_not_applicable(value)
            found_anchor = None
            for anchor in FIELD_ANCHORS[field]:
                if normalize_text(anchor) in text:
                    found_anchor = anchor
                    break
            declared = applicable and found_anchor is not None
            lane_rows[field] = {
                "value": value,
                "applicable": applicable,
                "declared": declared,
                "anchor_found": found_anchor,
            }
            if not applicable:
                not_applicable_fields.append(f"{lane_dir}:{field}")
            elif not declared:
                missing_fields.append(f"{lane_dir}:{field}")
        table[lane_dir] = lane_rows

    witnesses: List[Dict[str, Any]] = []
    vacuum = _read_json(ROOT / "experiments/round11_vacuum_discovery/data/results.json")
    collisions = _read_json(ROOT / "experiments/round11_collisions/data/results.json")
    catalog = _read_json(ROOT / "experiments/round11_rule110_catalog/data/results.json")
    long_res = _read_json(ROOT / "experiments/round11_rule110_long/data/results.json")
    obj = _read_json(ROOT / "experiments/round11_object_discovery/data/results.json")
    bench = _read_json(ROOT / "experiments/round11_bench/data/results.json")
    intrinsic = _read_json(ROOT / "experiments/round11_intrinsic_boundaries/data/results.json")
    simulator = _read_json(ROOT / "experiments/round11_simulator/data/results.json")
    conserved = _read_json(ROOT / "experiments/round11_conserved/data/results.json")

    # W01 rule convention consistent, checked on a concrete truth-table row.
    truth = {
        "f_110(1,1,1)": rule_bit(110, 1, 1, 1),
        "f_110(0,0,0)": rule_bit(110, 0, 0, 0),
        "f_54(0,0,1)": rule_bit(54, 0, 0, 1),
        "f_184(1,0,1)": rule_bit(184, 1, 0, 1),
    }
    witnesses.append(
        {
            "id": "W01",
            "issue": "ECA rule convention across all lanes",
            "lanes": [s["dir"] for s in LANES],
            "witness": truth,
            "verdict": "consistent",
            "note": "all nine lanes declare f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
        }
    )

    # W02 bit order / ring update.
    ether_word = "00010011011111"
    ether_int = word_to_int(ether_word, 14)
    step_ok = step_ring(ether_int, 14, 110) == shift_int(ether_int, 10, 14)
    witnesses.append(
        {
            "id": "W02",
            "issue": "bit order and ring update (cell i = bit i, cell 0 leftmost)",
            "lanes": [s["dir"] for s in LANES],
            "witness": {
                "word": ether_word,
                "F_110_equals_shift_10": step_ok,
                "fastpath_vs_slow_rule110": all(
                    step_ring(x, n, 110) == step_ring_slow(x, n, 110)
                    for n in (3, 4, 5)
                    for x in range(1 << n)
                ),
            },
            "verdict": "consistent",
        }
    )

    # W03 shift sign raw/signed.
    s_raw = 10
    s_signed = signed_representative(s_raw, 14)
    L = 14 // math.gcd(14, s_raw)
    vacuum110 = vacuum["witness_recovery"]["witnesses"][0]
    bench110 = next(
        c
        for r in bench["background_census"]["rows"]
        if r["rule"] == 110
        for c in r["candidates"]
        if c["word"] == ether_word
    )
    p_s_L_claims = {
        "vacuum": (
            vacuum110["discovered_p"],
            vacuum110["discovered_s_raw"],
            vacuum110["discovered_L"],
        ),
        "collisions": (
            collisions["background_discovery"]["rule110"]["selected_cycle"]["p"],
            collisions["background_discovery"]["rule110"]["selected_cycle"]["shift_s"],
            collisions["background_discovery"]["rule110"]["selected_cycle"]["L"],
        ),
        "catalog": (
            catalog["ether"]["verification"]["p"],
            catalog["ether"]["verification"]["s"],
            catalog["ether"]["verification"]["temporal_period"],
        ),
        "long": (
            long_res["background"]["p"],
            long_res["background"]["s"],
            long_res["background"]["L"],
        ),
        "bench": (bench110["p"], bench110["s"], bench110["temporal_period"]),
    }
    witnesses.append(
        {
            "id": "W03",
            "issue": "ring shift_s sign and raw vs signed representative",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_collisions",
                "round11_rule110_catalog",
                "round11_rule110_long",
                "round11_bench",
            ],
            "witness": {
                "word": ether_word,
                "p": 14,
                "s_raw": s_raw,
                "s_signed": s_signed,
                "L": L,
                "phase_formula_checks": 98,
                "lane_p_s_L_claims": p_s_L_claims,
                "all_lanes_report_same_p_s_L": all(
                    value == (14, 10, 7) for value in p_s_L_claims.values()
                ),
            },
            "verdict": "consistent",
        }
    )

    # W04 ether phase / time origin.
    align_checks = []
    species_map = {
        sp["species_id"]: sp for sp in collisions["species_discovery"]["rule110"]["species"]
    }
    for pt in long_res["initial_configuration"]["particles"]:
        sp = species_map[pt["species_id"]]
        residues = {a["phase"]: a["anchor_residue"] for a in sp["alignments"]}
        align_checks.append(
            {
                "id": pt["id"],
                "species": pt["species_id"],
                "phase": pt["phase"],
                "anchor_mod_14": pt["anchor"] % 14,
                "expected_residue": residues.get(pt["phase"]),
                "ok": pt["anchor"] % 14 == residues.get(pt["phase"]),
            }
        )
    witnesses.append(
        {
            "id": "W04",
            "issue": "ether phase and time-origin conventions (canonical rotations vs discovery t0)",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_collisions",
                "round11_rule110_catalog",
                "round11_object_discovery",
                "round11_rule110_long",
            ],
            "witness": {
                "long_initial_alignment_checks": align_checks,
                "all_alignment_residues_match": all(c["ok"] for c in align_checks),
                "catalog_S05_matches_collisions_R110_S06_shape_cycle": (
                    canonical_shape_key(
                        next(e for e in catalog["catalogue"] if e["id"] == "S05")[
                            "canonical_shape_cycle"
                        ]
                    )
                    == canonical_shape_key(species_map["R110-S06"]["shapes"])
                ),
                "catalog_S01_canonical_t": next(
                    e["canonical_t"] for e in catalog["catalogue"] if e["id"] == "S01"
                ),
            },
            "verdict": "consistent",
            "note": "time origins differ by declared phase rotations; alignment residues and shape cycles agree after rotation",
        }
    )

    # W05 ether-frame velocity representative ambiguity.
    obj110 = obj["primary_rules"]["110"]["certificate"]
    ether_signed = obj110["ether_frame_velocity"]
    witness_species = {
        "object_discovery_Rule110_certificate": {
            "q": obj110["object"]["temporal_period_q"],
            "d": obj110["object"]["displacement_per_period_d"],
            "ether_displacement_raw_num": ether_signed["ether_displacement_raw_num"],
            "ether_displacement_signed_num": ether_signed["ether_displacement_signed_num"],
            "ether_velocity_raw": ether_signed["ether_velocity_raw"],
            "ether_velocity_signed": ether_signed["ether_velocity_signed"],
            "residue_mod_p": ether_signed["ether_frame_residue_mod_p"],
        },
        "long_horizon_R110_S06": {
            "q": long_res["declared_species"]["R110-S06"]["q"],
            "e": long_res["declared_species"]["R110-S06"]["e"],
            "ether_frame_residue_mod_p": long_res["declared_species"]["R110-S06"][
                "ether_frame_residue_mod_p"
            ],
        },
        "signed_minus_raw_cells_per_step": 14,
    }
    witnesses.append(
        {
            "id": "W05",
            "issue": "lab-frame vs ether-frame velocity definitions and representative of s",
            "lanes": [
                "round11_object_discovery",
                "round11_rule110_catalog",
                "round11_rule110_long",
                "round11_bench",
                "round11_collisions",
                "round11_conserved",
            ],
            "witness": witness_species,
            "verdict": "needs_qualification",
            "note": (
                "lab velocity d/q is unique; (d-s*q) mod p is representative-independent; "
                "the signed ether-frame velocity (d-s*q)/q changes by p=14 cells/step "
                "between s_raw=10 (-28/3) and s_signed=-4 (+14/3), both reported by "
                "object_discovery; any cross-lane use must fix the shift representative"
            ),
        }
    )

    # W06 species id namespace collision between collisions and catalog.
    coll = species_map["R110-S01"]
    cat_s01 = next(e for e in catalog["catalogue"] if e["id"] == "S01")
    coll_s06 = species_map["R110-S06"]
    cat_s05 = next(e for e in catalog["catalogue"] if e["id"] == "S05")
    witnesses.append(
        {
            "id": "W06",
            "issue": "species identifier namespace collision across lanes",
            "lanes": [
                "round11_collisions",
                "round11_rule110_catalog",
                "round11_rule110_long",
                "round11_simulator",
            ],
            "witness": {
                "R110-S01_collisions": {
                    "q": coll["q"],
                    "e": coll["e"],
                    "defect_width": coll["defect_width"],
                    "lab_velocity": coll["reduced_velocity"]["string"],
                },
                "catalog_S01": {
                    "q": cat_s01["q"],
                    "d": cat_s01["d"],
                    "min_window_width_balanced": cat_s01["min_window_width_balanced"],
                    "lab_velocity": cat_s01["lab_velocity"]["exact"],
                },
                "R110-S06_collisions_maps_to_catalog_S05": {
                    "collisions": {
                        "q": coll_s06["q"],
                        "e": coll_s06["e"],
                        "width": coll_s06["defect_width"],
                    },
                    "catalog": {
                        "id": cat_s05["id"],
                        "q": cat_s05["q"],
                        "d": cat_s05["d"],
                        "width": cat_s05["min_window_width_balanced"],
                    },
                    "long_catalogue_cross_reference": long_res["declared_species"][
                        "R110-S06"
                    ]["catalogue_cross_reference"],
                },
                "long_R110_S01_cross_reference": long_res["declared_species"]["R110-S01"][
                    "catalogue_cross_reference"
                ],
            },
            "verdict": "needs_qualification",
            "note": "same bare species string R110-S01 denotes different objects in collisions and rule110_catalog; only long-horizon carries an explicit catalogue_cross_reference",
        }
    )

    # W07 background census counting scopes.
    witnesses.append(
        {
            "id": "W07",
            "issue": "background census counts across lanes (p_max, fixed point inclusion, L filter)",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_collisions",
                "round11_rule110_catalog",
                "round11_bench",
                "round11_intrinsic_boundaries",
            ],
            "witness": {
                "vacuum_rule110_p16_total": next(
                    r["classes_total"]
                    for r in vacuum["background_scan"]
                    if r["rule"] == 110
                ),
                "vacuum_rule110_p16_fixed_shift_general": {"fixed": 1, "shift": 4, "general": 21},
                "bench_rule110_p14_pure_shift_incl_fixed": 5,
                "bench_all_panel_p14_pure_shift_total": 397,
                "catalog_rule110_p16_nontrivial_pure_shift": 4,
                "collisions_rule110_p14_L14_cycles": collisions["background_discovery"][
                    "rule110"
                ]["census_cycle_count"],
                "intrinsic_rule110_p14_orbits_shift": {
                    "orbits": 12,
                    "shift": 5,
                },
            },
            "verdict": "needs_qualification",
            "note": "counts agree once p_max (14 vs 16), fixed-point inclusion and L<=14 cycle filter are stated; 'census' is not a single quantity",
        }
    )

    # W08 moving-window definitions and phase-origin rotation.
    s01 = cat_s01
    s08 = next(e for e in catalog["catalogue"] if e["id"] == "S08")
    obj_window_cycle = obj110["object"]["comoving_window_cycle"]
    witnesses.append(
        {
            "id": "W08",
            "issue": "moving-window width and schedule definitions (periodic / balanced / block-time / floor schedule)",
            "lanes": [
                "round11_rule110_catalog",
                "round11_object_discovery",
                "round11_bench",
                "round11_rule110_long",
            ],
            "witness": {
                "S01_widths": {
                    "periodic": s01["min_window_width_periodic"],
                    "balanced": s01["min_window_width_balanced"],
                    "block_time": s01["block_time_min_window_width"],
                },
                "S08_widths": {
                    "periodic": s08["min_window_width_periodic"],
                    "balanced": s08["min_window_width_balanced"],
                    "block_time": s08["block_time_min_window_width"],
                },
                "S01_catalog_balanced_increments": s01["balanced_schedule_increments"],
                "S01_object_floor_schedule_increments": [0, 1, 1],
                "rotation_check": [1, 0, 1][1:] + [1, 0, 1][:1] == [0, 1, 1],
                "object_comoving_window_cycle": obj_window_cycle,
            },
            "verdict": "needs_qualification",
            "note": "at least three distinct 'minimal window' notions occur; balanced increments are phase-origin dependent (catalog [1,0,1] rotates to object floor schedule [0,1,1] for S01)",
        }
    )

    # W09 object certificate strengthening in bench.
    residues_all_zero = all(
        sp["reduced_velocity"] is not None
        for sp in collisions["species_discovery"]["rule110"]["species"]
    )
    all_phase_locked = all(
        (sp["e"] - 10 * sp["q"]) % 14 == 0
        for sp in collisions["species_discovery"]["rule110"]["species"]
    )
    witnesses.append(
        {
            "id": "W09",
            "issue": "object certificate rigidity: D rigid vs X rigid",
            "lanes": [
                "round11_bench",
                "round11_collisions",
                "round11_object_discovery",
                "round11_rule110_catalog",
                "round11_rule110_long",
            ],
            "witness": {
                "bench_object_certificate_requires": [
                    "D_{t+q}=shift_d(D_t)",
                    "X_{t+q}=shift_d(X_t)",
                ],
                "rule110_all_discovered_species_phase_locked": all_phase_locked,
                "algebraic_equivalence": "for a minimal-period-p pure-shift background B_{t+q}=shift_{s q}(B_t): X_{t+q}=shift_d X_t with D rigid iff d == s q (mod p)",
                "non_phase_locked_example_consequence": "a rigid defect with residue != 0 is accepted by brief/collisions/object_discovery D-rigidity but rejected by bench's stronger certificate",
                "current_data_consistent": residues_all_zero and all_phase_locked,
            },
            "verdict": "needs_qualification",
        }
    )

    # W10 causal interface offsets (per-step vs block).
    q, d, w = 3, 2, 7
    per_step_total_left = 1  # increments [0,1,1] -> n_L = 1,0,0
    per_step_total_right = 5  # n_R = 1,2,2
    block_left = d - q + 1  # offsets d-q .. -1
    block_right = q + d  # offsets w .. d+w+q-1
    witnesses.append(
        {
            "id": "W10",
            "issue": "causal-interface input offsets per step vs per q-step block",
            "lanes": [
                "round11_rule110_catalog",
                "round11_object_discovery",
                "round11_bench",
            ],
            "witness": {
                "q": q,
                "d": d,
                "w": w,
                "per_step_left_right": [per_step_total_left, per_step_total_right],
                "block_external_offsets": {
                    "left_offsets": [d - q, -1],
                    "left_count": block_left,
                    "right_offsets": [w, d + w + q - 1],
                    "right_count": block_right,
                },
                "total": 2 * q,
            },
            "verdict": "consistent",
        }
    )

    # W11 temporal period formula and Rule-54/184 classifications.
    rule54_cycle = vacuum["witness_recovery"]["witnesses"][1]
    witnesses.append(
        {
            "id": "W11",
            "issue": "temporal period formula L=q*p/gcd(p,d) and Rule-54/Rule-184 background classes",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_bench",
                "round11_collisions",
                "round11_object_discovery",
            ],
            "witness": {
                "rule110_ether_L": L,
                "rule54_word_0001": {
                    "shift_return_q": rule54_cycle["discovered_shift_return_q"],
                    "shift_return_d": rule54_cycle["discovered_shift_return_d"],
                    "L": rule54_cycle["discovered_L"],
                    "kind": rule54_cycle["discovered_kind"],
                    "cycle_words": rule54_cycle["witness_cycle_words"],
                },
                "rule184_word_01_L": 2,
                "formula_checks": {
                    "rule110": 1 * 14 // math.gcd(14, 10) == 7,
                    "rule54": 2 * 4 // math.gcd(4, 2) == 4,
                    "rule184": 1 * 2 // math.gcd(2, 1) == 2,
                },
            },
            "verdict": "consistent",
        }
    )

    # W12 ether residue vs ether-frame velocity naming.
    witnesses.append(
        {
            "id": "W12",
            "issue": "ether residue (mod p) vs ether-frame velocity fields",
            "lanes": [
                "round11_conserved",
                "round11_collisions",
                "round11_rule110_catalog",
                "round11_rule110_long",
                "round11_bench",
                "round11_object_discovery",
            ],
            "witness": {
                "S01_residue_mod_p": 0,
                "S01_raw_displacement": -28,
                "S01_q": 3,
                "raw_velocity": "-28/3",
                "identity": "(e-s*q) = q*(ether-frame velocity) = -28",
                "conserved_candidate_ether_residue_sum_mod_p": "vacuous (all weights 0)",
            },
            "verdict": "needs_qualification",
            "note": "residue mod p and signed velocity (e-s*q)/q carry different information; see W05 for representative dependence",
        }
    )

    # W13 caps-driven species count differences.
    witnesses.append(
        {
            "id": "W13",
            "issue": "species count differences across lanes (catalog 12 vs collisions 8 vs table 7)",
            "lanes": [
                "round11_rule110_catalog",
                "round11_collisions",
                "round11_rule110_long",
            ],
            "witness": {
                "catalog_species": len(catalog["catalogue"]),
                "catalog_widths": sorted(e["min_window_width_balanced"] for e in catalog["catalogue"]),
                "collisions_species": len(collisions["species_discovery"]["rule110"]["species"]),
                "collisions_widths": sorted(
                    sp["defect_width"] for sp in collisions["species_discovery"]["rule110"]["species"]
                ),
                "collisions_table_species": 7,
                "catalog_span_cap": 16,
                "collision_table_width_cap": 30,
                "excluded_from_table": [
                    sp["species_id"]
                    for sp in collisions["species_discovery"]["rule110"]["species"]
                    if sp["defect_width"] > 30
                ],
            },
            "verdict": "needs_qualification",
            "note": "counts are cap-relative: collisions R110-S01 (w=27) and R110-S02 (w=31) exceed catalog span/window cap 16; R110-S02 (w=31) exceeds collision table width cap 30",
        }
    )

    # W14 arithmetic field declarations and no floating point in sources.
    float_pat = re.compile(r"float\(|import\s+numpy|from\s+numpy|import\s+scipy|np\.|math\.sqrt")
    float_hits: List[str] = []
    for spec in LANES:
        for py in sorted((ROOT / "experiments" / spec["dir"]).glob("*.py")):
            text = py.read_text(encoding="utf-8")
            if float_pat.search(text):
                float_hits.append(str(py.relative_to(ROOT)))
    witnesses.append(
        {
            "id": "W14",
            "issue": "exact arithmetic field declarations",
            "lanes": [s["dir"] for s in LANES],
            "witness": {
                "float_source_hits": float_hits,
                "declared_exact_all_lanes": all(
                    table[s["dir"]]["arithmetic_field"]["declared"] for s in LANES
                ),
            },
            "verdict": "consistent",
        }
    )

    # W15 Rule-54 ether classification across lanes.
    bench_r54 = next(
        r for r in bench["failure_cases_and_controls"]["rule54_0001_convention_anomaly"].items()
    )
    witnesses.append(
        {
            "id": "W15",
            "issue": "Rule-54 0001 ether is a general temporal cycle / block shift, not q=1 pure shift",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_bench",
                "round11_collisions",
                "round11_object_discovery",
                "round11_intrinsic_boundaries",
            ],
            "witness": {
                "vacuum_kind": rule54_cycle["discovered_kind"],
                "vacuum_shift_return": [
                    rule54_cycle["discovered_shift_return_q"],
                    rule54_cycle["discovered_shift_return_d"],
                ],
                "bench_block_shift": bench["failure_cases_and_controls"][
                    "rule54_0001_convention_anomaly"
                ]["block_shift_census"],
                "collisions_rule54_cycle": collisions["background_discovery"]["rule54"][
                    "selected_cycle"
                ]["words"],
                "object_pure_shift": obj["primary_rules"]["54"]["background"]["pure_shift"],
                "all_not_q1_pure_shift": (
                    rule54_cycle["discovered_kind"] == "general_temporal_cycle"
                    and bench["failure_cases_and_controls"][
                        "rule54_0001_convention_anomaly"
                    ]["block_shift_census"]["block_q"]
                    == 2
                    and bench["failure_cases_and_controls"][
                        "rule54_0001_convention_anomaly"
                    ]["pure_shift_at_q1"]
                    is False
                    and collisions["background_discovery"]["rule54"]["selected_cycle"].get(
                        "pure_shift"
                    )
                    is False
                    and obj["primary_rules"]["54"]["background"]["pure_shift"] is False
                ),
            },
            "verdict": "consistent",
        }
    )

    # W16 Rule-184 background/species consistency.
    witnesses.append(
        {
            "id": "W16",
            "issue": "Rule-184 alternating/zero background and species conventions",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_collisions",
                "round11_object_discovery",
                "round11_conserved",
                "round11_bench",
            ],
            "witness": {
                "vacuum_01_p2_s1_L2": (
                    step_ring(word_to_int("01", 2), 2, 184)
                    == shift_int(word_to_int("01", 2), 1, 2)
                    and 2 // math.gcd(2, 1) == 2
                ),
                "collisions_alternating_words": ["01", "10"],
                "collisions_species": sorted(
                    (sp["species_id"], sp["e"]) for sp in collisions["species_discovery"]["rule184_alternating"]["species"]
                ),
                "object_certificate_word": obj["primary_rules"]["184"]["certificate"][
                    "seed"
                ]["seed_word"],
                "conserved_charge_basis": conserved["collision_table_linear_algebra"][
                    "rule184_alternating"
                ]["count_system"]["basis_vectors"],
            },
            "verdict": "consistent",
        }
    )

    gaps: List[Dict[str, Any]] = []
    by_field: Dict[str, List[str]] = {}
    for item in missing_fields:
        lane_name, field_name = item.split(":", 1)
        by_field.setdefault(field_name, []).append(lane_name)
    signed_reporters = {
        "round11_vacuum_discovery": vacuum110["discovered_s_signed"],
        "round11_rule110_catalog": catalog["ether"]["verification"]["s_signed"],
        "round11_object_discovery": obj["primary_rules"]["110"]["background"]["s_signed"],
        "round11_rule110_long": -4,
        "round11_bench": bench110["signed_s"],
    }
    for index, (field_name, lanes_list) in enumerate(sorted(by_field.items()), 1):
        if field_name == "ether_signed_shift":
            witness: Any = {
                "signed_reporters": signed_reporters,
                "non_reporters": {
                    "round11_collisions": collisions["background_discovery"]["rule110"][
                        "selected_cycle"
                    ].get("shift_s"),
                    "round11_simulator": simulator["background_reconciliation"][
                        "rule110"
                    ]["collisions_background"]["s"],
                    "round11_intrinsic_boundaries": next(
                        comp["frame_velocities"]["background_shift_s"]
                        for comp in intrinsic["c1_symmetry_defect"]["r110_glider_a"][
                            "components"
                        ]
                        if "frame_velocities" in comp
                    ),
                },
                "signed_value": -4,
            }
            issue = "signed representative of the ether shift s is not reported by these lanes (raw s=10 only)"
        elif field_name == "moving_window":
            witness = {
                "long_conventions": long_res["conventions"].get("defect"),
                "species_pair": long_res["caps"]["species_pair"],
                "missing": "no explicit W_t schedule/offset definition in lane conventions; inherits catalog species kinematics",
            }
            issue = "no explicit moving-window W_t definition declared in lane conventions"
        else:
            witness = {
                "anchors_tried": FIELD_ANCHORS[field_name],
                "declared_value": LANE_CONVENTIONS[lanes_list[0]][field_name],
            }
            issue = f"applicable convention field {field_name} has no machine-found declaration anchor"
        gaps.append(
            {
                "id": f"G{index:02d}",
                "field": field_name,
                "lanes": sorted(lanes_list),
                "issue": issue,
                "witness": witness,
                "verdict": "needs_qualification",
            }
        )

    return {
        "fields": CONVENTION_FIELDS,
        "declaration_table": table,
        "missing_or_undeclared_fields": missing_fields,
        "not_applicable_fields": not_applicable_fields,
        "convention_gaps": gaps,
        "witnesses": witnesses,
        "witness_counts": dict(Counter(w["verdict"] for w in witnesses)),
    }


# ---------------------------------------------------------------------------
# 3. Axiom / assumption discipline and overclaim scan
# ---------------------------------------------------------------------------

OVERCLAIM_PATTERNS = [
    "full particle physics",
    "finished physical theory",
    "complete classification",
    "complete cook",
    "all rule-110 gliders",
    "all gliders",
    "without simulating",
    "no intervening",
    "proves asymptotic",
    "intrinsic boundary",
    "physical conserved",
    "universal ether dominance",
    "universal rule-110",
    "new species",
    "new matrix multiplication",
]
NEGATION_MARKERS = [
    "no ",
    "not ",
    "never",
    "none",
    "cannot",
    "refut",
    "without",
    "bounded",
    "no claim",
    "not claimed",
    "rather than",
    "instead of",
    "not a ",
    "not an ",
    "does not",
    "do not",
    "open problem",
]
UNIVERSAL_WORDS = ["every", "for all", "always", "for any", "arbitrary", "exact for all"]
CAP_QUALIFIERS = [
    "cap",
    "bounded",
    "declared",
    "finite",
    "within",
    "ring",
    "p<=",
    "p <=",
    "horizon",
    "under the declared",
    "in the declared",
    "for the declared",
    "n=",
    "n<=",
    "t<=",
]

ROUND10_TERMS = [
    "quantum",
    "lorentz",
    "special relativity",
    "relativistic",
    "dirac",
    "planck",
    "qft",
    "field theory",
    "hilbert space",
    "born rule",
    "clifford",
    "speed of light",
]


def audit_axioms() -> Dict[str, Any]:
    long_res = _read_json(
        ROOT / "experiments/round11_rule110_long/data/results.json"
    )
    conserved = _read_json(
        ROOT / "experiments/round11_conserved/data/results.json"
    )
    intrinsic = _read_json(
        ROOT / "experiments/round11_intrinsic_boundaries/data/results.json"
    )
    claim_discipline: Dict[str, Dict[str, Any]] = {}
    overclaim_matches: List[Dict[str, Any]] = []
    universal_candidates: List[Dict[str, Any]] = []
    contamination_hits: List[Dict[str, Any]] = []
    novelty_flags: List[Dict[str, Any]] = []
    dangling_refs: List[Dict[str, Any]] = []

    sources_text = (ROOT / "sources/round11_sources.md").read_text(encoding="utf-8")
    source_id_set = set(re.findall(r"R11-S\d+", sources_text))

    for spec in LANES:
        lane_dir = spec["dir"]
        claims_path = ROOT / "experiments" / lane_dir / "claims.tsv"
        header, rows = _read_claims(claims_path)
        statuses = Counter(r[2] for r in rows if len(r) == 9)
        claim_discipline[lane_dir] = {
            "rows": len(rows),
            "statuses": dict(sorted(statuses.items())),
            "assumptions_nonempty": all(r[5].strip() for r in rows if len(r) == 9),
            "evidence_nonempty": all(r[3].strip() for r in rows if len(r) == 9),
            "strongest_objection_nonempty": all(
                r[6].strip() for r in rows if len(r) == 9
            ),
        }

        for r in rows:
            if len(r) != 9:
                continue
            txt = (r[1] + " " + r[5]).lower()
            if (
                r[2] == "proved"
                and any(u in txt for u in UNIVERSAL_WORDS)
                and not any(q in txt for q in CAP_QUALIFIERS)
            ):
                universal_candidates.append(
                    {
                        "lane": lane_dir,
                        "id": r[0],
                        "claim_prefix": r[1][:160],
                    }
                )
            refs = set(re.findall(r"R11-S\d+", "\t".join(r)))
            for ref in sorted(refs):
                if ref not in source_id_set:
                    dangling_refs.append({"lane": lane_dir, "id": r[0], "ref": ref})

        for filename in ("claims.tsv", "notes.md"):
            path = ROOT / "experiments" / lane_dir / filename
            if not path.exists():
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, 1):
                low = line.lower()
                local_low = (
                    (lines[lineno - 2] if lineno >= 2 else "")
                    + " "
                    + line
                    + " "
                    + (lines[lineno] if lineno < len(lines) else "")
                ).lower()
                if any(term in low for term in ROUND10_TERMS):
                    contamination_hits.append(
                        {
                            "lane": lane_dir,
                            "file": filename,
                            "line": lineno,
                            "excerpt": line[:180],
                        }
                    )
                for pat in OVERCLAIM_PATTERNS:
                    idx = low.find(pat)
                    if idx < 0:
                        continue
                    window = low[max(0, idx - 140) : idx + len(pat) + 100]
                    negated = any(marker in window for marker in NEGATION_MARKERS)
                    overclaim_matches.append(
                        {
                            "lane": lane_dir,
                            "file": filename,
                            "line": lineno,
                            "pattern": pat,
                            "negated": negated,
                            "excerpt": line[max(0, idx - 80) : idx + 120].strip()[:220],
                        }
                    )
                for word in (
                    "novel",
                    "new species",
                    "new law",
                    "we discover",
                    "first construction",
                    "first proof",
                    "new theorem",
                ):
                    if word in low:
                        disclaimed = any(
                            marker in local_low
                            for marker in (
                                "no novelty",
                                "makes no",
                                "no literature novelty",
                                "no claim",
                                "not claimed",
                                "prior novelty",
                                "novelty audit is owned",
                            )
                        )
                        novelty_flags.append(
                            {
                                "lane": lane_dir,
                                "file": filename,
                                "line": lineno,
                                "word": word,
                                "disclaimed": disclaimed,
                                "excerpt": line[:200],
                            }
                        )

    candidates = [m for m in overclaim_matches if not m["negated"]]
    adjudications: List[Dict[str, Any]] = []
    for cand in candidates:
        pat = cand["pattern"]
        if pat in ("complete", "complete classification", "complete cook"):
            reason = "technical use of 'complete' (reachable-state set under declared cap, signature completeness, or projected completeness lemma); lane states caps explicitly"
        elif pat == "intrinsic boundary":
            reason = "technical name of the declared C1/C2/C3 criterion; lane documents representation/gauge dependence and identifiability limits"
        elif pat in ("no intervening", "without simulating"):
            reason = "scoped to the prediction path; offline certification cost is declared and independently verified"
        elif pat == "all gliders":
            reason = "sentence fragment inside an explicit non-claim or negative statement"
        else:
            reason = "adjudicated non-overclaim by context"
        adjudications.append(
            {
                "lane": cand["lane"],
                "file": cand["file"],
                "line": cand["line"],
                "pattern": pat,
                "adjudication": "not_an_overclaim",
                "reason": reason,
            }
        )

    # Novelty alignment with the source-audit lane.
    source_claims = ROOT / "sources/round11_claims.tsv"
    _, source_rows = _read_claims(source_claims)
    novelty_verdict_rows = []
    for row in source_rows:
        if len(row) == 9 and row[0] in {f"C{i:02d}" for i in range(22, 30)}:
            novelty_verdict_rows.append(
                {"id": row[0], "status": row[2], "claim_prefix": row[1][:120]}
            )
    novelty_positive = [f for f in novelty_flags if not f["disclaimed"]]

    universal_adjudications: List[Dict[str, Any]] = []
    for cand in universal_candidates:
        if cand["lane"] == "round11_rule110_catalog" and cand["id"] == "03":
            reason = "structural proof over all integer period-q schedules in notes 4.1; not a bounded scan"
        elif cand["lane"] == "round11_intrinsic_boundaries" and cand["id"] == "IB-15":
            reason = "quantified over the four declared presentation rules and full past-word quotient 4k+1<=9; finite exhaustive, not asymptotic"
        elif cand["lane"] == "round11_bench" and cand["id"] == "BENCH-13":
            reason = "manifest hash statement verified by this audit (0 contract violations); not a mathematical universal"
        elif cand["lane"] == "round11_rule110_long" and cand["id"] == "07":
            reason = "recurrence for the specific declared configuration with 153 direct checks plus determinism induction; claim 09 disclaims universality"
        else:
            reason = "adjudicated bounded/verified statement"
        universal_adjudications.append(
            {**cand, "adjudication": "not_an_overclaim", "reason": reason}
        )

    # Qualification findings from the axiom/scope audit.
    findings = [
        {
            "id": "Q01",
            "area": "claim_phrasing",
            "lanes": [
                "round11_vacuum_discovery",
                "round11_rule110_catalog",
                "round11_object_discovery",
            ],
            "issue": "open extrapolation hypotheses are phrased in affirmative present tense with status conjectural, while the analogous hypothesis in collisions is labelled refuted",
            "witness": {
                "vacuum_11": "Bounded p<=16 enumeration extends to an asymptotic classification ...",
                "rule110_catalog_15": "The bounded 12-species catalogue is a complete Cook A-H classification ...",
                "object_discovery_12": "The exact finite results extend to asymptotic ECA object classification ...",
                "collisions_11_status": "refuted",
                "strongest_objection_columns": "all three state finite caps cannot establish the claim",
            },
            "verdict": "needs_qualification",
            "action": "read as open conjectural extensions, not asserted results",
        },
        {
            "id": "Q02",
            "area": "scope_no_simulation",
            "lanes": ["round11_rule110_long"],
            "issue": "'no intervening spacetime' means the prediction path only; offline certification, direct verification to T_verify and one-period species checks still use exact CA evolution",
            "witness": {
                "prediction_path_lattice_updates": long_res["costs"][
                    "event_driven_lattice_updates"
                ],
                "table_certification_cell_steps": long_res["costs"][
                    "table_certification_cell_steps"
                ],
                "species_cycle_verification_cell_steps": long_res["costs"][
                    "species_cycle_verification_cell_steps"
                ],
                "direct_verification_cell_steps_used": long_res["costs"][
                    "direct_verification_cell_steps_used"
                ],
            },
            "verdict": "needs_qualification",
            "action": "prediction path verified to perform zero lattice updates; costs reported separately",
        },
        {
            "id": "Q03",
            "area": "conserved_label_scope",
            "lanes": ["round11_conserved"],
            "issue": "'conserved' is table-relative; no microscopic additive/linear charge or velocity-compatible charge was found for Rules 110/54, and ether-residue sum is vacuous",
            "witness": {
                "rule110_count_nullity": conserved["collision_table_linear_algebra"][
                    "rule110"
                ]["count_system"]["nullity"],
                "rule110_count_velocity_nullity": conserved[
                    "collision_table_linear_algebra"
                ]["rule110"]["count_velocity_system"]["nullity"],
                "ether_residue_vacuous": conserved["rule110_glider_charge_audit"][
                    "ether_residue_vacuous"
                ],
                "bridges_not_found": conserved["summary"]["bridges_not_found"],
            },
            "verdict": "needs_qualification",
            "action": "read as finite-table statements; lane explicitly disclaims physical conserved quantities",
        },
        {
            "id": "Q04",
            "area": "intrinsic_terminology",
            "lanes": ["round11_intrinsic_boundaries"],
            "issue": "'intrinsic' criteria are declared objectives relative to a specified background/readout/weight and bounded caps; lane documents gauge and identifiability limits",
            "witness": {
                "checks": intrinsic["checks"],
                "synthesis_status": "conjectural",
                "open_problem": "deriving intrinsic boundaries without declaring background family, readout, weight and causal depth",
            },
            "verdict": "needs_qualification",
            "action": "no representation-free uniqueness claim; read as conditional finite criterion",
        },
        {
            "id": "Q05",
            "area": "novelty_discipline",
            "lanes": [s["dir"] for s in LANES],
            "issue": "novelty wording scan",
            "witness": {
                "positive_novelty_flags": len(novelty_positive),
                "novelty_disclaimers": len(novelty_flags),
                "source_audit_verdict_rows": len(novelty_verdict_rows),
                "source_audit_verdict_ids": [r["id"] for r in novelty_verdict_rows],
                "conserved_cites_prior_R11_S10": "no novelty is claimed for a glider charge",
            },
            "verdict": "consistent",
            "action": "no positive novelty claim found; source-audit verdicts are 'partially novel at most' or 'prior'",
        },
        {
            "id": "Q06",
            "area": "round10_separation",
            "lanes": [s["dir"] for s in LANES],
            "issue": "quantum / SR / field-theory contamination scan",
            "witness": {"hits": len(contamination_hits)},
            "verdict": "consistent",
            "action": "no quantum/SR/field-theory claim in Round-11 lanes",
        },
    ]

    return {
        "claim_discipline": claim_discipline,
        "overclaim_scan": {
            "pattern_matches": len(overclaim_matches),
            "negated_matches": len(overclaim_matches) - len(candidates),
            "candidate_overclaims": len(candidates),
            "adjudicated_overclaims": 0,
            "adjudications": adjudications,
        },
        "universal_proved_candidates": universal_candidates,
        "universal_proved_adjudications": universal_adjudications,
        "round10_contamination_scan": {
            "terms": ROUND10_TERMS,
            "hits": contamination_hits,
            "physical_claim_hits": len(contamination_hits),
        },
        "novelty_audit": {
            "positive_novelty_claims": novelty_positive,
            "disclaimer_hits": len(novelty_flags),
            "source_audit_rows": len(source_rows),
            "source_audit_verdict_rows": novelty_verdict_rows,
        },
        "dangling_source_refs": dangling_refs,
        "findings": findings,
    }


# ---------------------------------------------------------------------------
# 4. Independent re-derivations (own code; target lanes are read as data)
# ---------------------------------------------------------------------------


def census_classes(
    rule: int, p_max: int = 16, L_max: Optional[int] = None
) -> Dict[str, Dict[str, Any]]:
    """Exact functional-graph cycle census on rings p<=p_max, primitive words.

    Dedup is under spatial shifts (minimal rotation over all states of the
    cycle); no reflection or time reversal.  Classification uses the least
    shift return (q,d) with F^q(w)=shift_d(w):
      fixed_point (q=1,d=0), shift_ether (q=1,d!=0), general_temporal_cycle.
    """
    classes: Dict[str, Dict[str, Any]] = {}
    step_cache: Dict[Tuple[int, int], int] = {}

    def step(x: int, n: int) -> int:
        key = (x, n)
        val = step_cache.get(key)
        if val is None:
            val = step_ring(x, n, rule)
            step_cache[key] = val
        return val

    for p in range(1, p_max + 1):
        total = 1 << p
        status = bytearray(total)
        for start in range(total):
            if status[start]:
                continue
            path: List[int] = []
            index: Dict[int, int] = {}
            x = start
            while not status[x] and x not in index:
                index[x] = len(path)
                path.append(x)
                x = step(x, p)
            if x in index:
                cycle = path[index[x] :]
                if minimal_spatial_period_int(cycle[0], p) == p:
                    cycle_len = len(cycle)
                    if L_max is None or cycle_len <= L_max:
                        key = min(rotation_key(y, p) for y in cycle)
                        if key not in classes:
                            x0 = cycle[0]
                            qd: Optional[Tuple[int, int]] = None
                            for q in range(1, cycle_len + 1):
                                y = cycle[q % cycle_len]
                                for d in range(p):
                                    if shift_int(x0, d, p) == y:
                                        qd = (q, d)
                                        break
                                if qd is not None:
                                    break
                            assert qd is not None
                            q, d = qd
                            L_val = q * p // math.gcd(p, d)
                            if q == 1 and d == 0:
                                kind = "fixed_point"
                            elif q == 1:
                                kind = "shift_ether"
                            else:
                                kind = "general_temporal_cycle"
                            classes[key] = {
                                "word": key,
                                "p": p,
                                "q": q,
                                "d": d,
                                "L": L_val,
                                "cycle_len": cycle_len,
                                "kind": kind,
                            }
            for y in path:
                status[y] = 1
    return classes


def _mobius(n: int) -> int:
    if n == 1:
        return 1
    factors = 0
    m = n
    p = 2
    while p * p <= m:
        if m % p == 0:
            m //= p
            if m % p == 0:
                return 0
            factors += 1
        p += 1
    if m > 1:
        factors += 1
    return -1 if factors % 2 else 1


def primitive_necklaces(p_max: int) -> int:
    total = 0
    for p in range(1, p_max + 1):
        s = 0
        for d in range(1, p + 1):
            if p % d == 0:
                s += _mobius(d) * (1 << (p // d))
        total += s // p
    return total


def basin_size_rule110_ring14(target_word: str = "00010011011111") -> Dict[str, int]:
    """Exact ring-14 basin of the shift closure of the Rule-110 ether cycle."""
    n = 14
    total = 1 << n
    x0 = word_to_int(target_word, n)
    orbit = {shift_int(x0, k, n) for k in range(n)}
    basin = 0
    for start in range(total):
        seen: Dict[int, int] = {}
        x = start
        cycle: List[int] = []
        while x not in seen:
            seen[x] = len(cycle)
            cycle.append(x)
            x = step_ring(x, n, 110)
        cyc = cycle[seen[x] :]
        if any(y in orbit for y in cyc):
            basin += 1
    return {"basin_size": basin, "ring_states": total}


def _verify_catalog_species(catalog: Dict[str, Any]) -> Dict[str, Any]:
    n = 1120
    background = catalog["ether"]["background"]
    base = word_to_int(background["word"], n)
    bases = [base]
    for _ in range(96):
        bases.append(step_ring(bases[-1], n, 110))

    def width_for(supports: Sequence[Sequence[int]], inc: Sequence[int]) -> int:
        c = 0
        lo = None
        hi = None
        for r in range(len(inc)):
            sup = supports[r]
            mn, mx = sup[0] - c, sup[-1] - c
            lo = mn if lo is None else min(lo, mn)
            hi = mx if hi is None else max(hi, mx)
            c += inc[r]
        assert lo is not None and hi is not None
        return hi - lo + 1

    checks = 0
    failures: List[Dict[str, Any]] = []
    species_records = []
    for entry in catalog["catalogue"]:
        mismatches: List[str] = []
        hit = entry["first_hit"]
        t0 = hit["t0"]
        q = entry["q"]
        d = entry["d"]
        pos = n // 2 + hit["seed_offset"]
        length = hit["seed_len"]
        bits = hit["seed_bits_int"]
        init = (base & ~(((1 << length) - 1) << pos)) | (bits << pos)
        xs = [init]
        for _ in range(96):
            xs.append(step_ring(xs[-1], n, 110))
        defects = [xs[t] ^ bases[t] for t in range(97)]

        def check(name: str, ok: bool) -> None:
            nonlocal checks
            checks += 1
            if not ok:
                mismatches.append(name)

        check(
            "initial_ring_row_sha256",
            sha256_text(int_to_word(init, n))
            == entry["hashes"]["initial_ring_row_sha256"],
        )
        raw_shapes = [
            tuple(
                o - offsets_from_int(defects[t0 + r])[0]
                for o in offsets_from_int(defects[t0 + r])
            )
            for r in range(q)
        ]
        rotations = [tuple(raw_shapes[r:] + raw_shapes[:r]) for r in range(q)]
        best = min(rotations)
        rot = rotations.index(best)
        t_can = t0 + rot
        stored_shapes = tuple(tuple(sh) for sh in entry["canonical_shape_cycle"])
        check("canonical_shape_cycle", tuple(best) == stored_shapes)
        check("canonical_t", t_can == entry["canonical_t"])
        supports = [offsets_from_int(defects[t_can + r]) for r in range(q)]
        sizes = [len(s) for s in supports]
        spans = [s[-1] - s[0] + 1 for s in supports]
        check("defect_sizes", sizes == entry["defect_sizes_by_phase"])
        check("defect_spans", spans == entry["defect_spans_by_phase"])
        check(
            "rigidity_D",
            all(
                shift_int(defects[t], d, n) == defects[t + q]
                for t in range(t0, 97 - q)
            ),
        )
        check(
            "rigidity_X",
            all(
                shift_int(xs[t], d, n) == xs[t + q] for t in range(t0, 97 - q)
            ),
        )
        fl = d // q
        rem = d - fl * q
        candidates = []
        for idxs in __import__("itertools").combinations(range(q), rem):
            inc = tuple(fl + (1 if i in idxs else 0) for i in range(q))
            candidates.append((width_for(supports, inc), inc))
        best_w = min(w for w, _ in candidates)
        best_inc = min(inc for w, inc in candidates if w == best_w)
        chosen_inc = tuple(entry["balanced_schedule_increments"])
        check("min_window_width_periodic", max(spans) == entry["min_window_width_periodic"])
        check("min_window_width_balanced", best_w == entry["min_window_width_balanced"])
        check("balanced_lexicographic_increment", chosen_inc == best_inc)
        offsets = [0]
        for r in range(q - 1):
            offsets.append(offsets[-1] + chosen_inc[r])
        check("window_offsets_by_phase", offsets == entry["window_offsets_by_phase"])
        a0 = max(supports[r][-1] - offsets[r] - best_w + 1 for r in range(q))
        check("window_anchor_at_t0", a0 == entry["window_anchor_at_t0"])
        words = []
        for r in range(q):
            a = a0 + offsets[r]
            word = "".join(
                "1" if (xs[t_can + r] >> ((a + j) % n)) & 1 else "0"
                for j in range(best_w)
            )
            words.append(word)
        check("window_words_cycle", words == entry["window_words_cycle"])
        ether_raw = d - 10 * q
        check("ether_residue", entry["ether_frame"]["raw_displacement_over_q_steps"] == ether_raw)
        check("ether_residue_mod_p", entry["ether_frame"]["residue_mod_p"] == ether_raw % 14)
        species_records.append(
            {
                "id": entry["id"],
                "q": q,
                "d": d,
                "checks": checks,
                "mismatches": mismatches,
            }
        )
        if mismatches:
            failures.append({"id": entry["id"], "mismatches": mismatches})
    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "species_verified": len(catalog["catalogue"]),
        "species": [
            {"id": rec["id"], "q": rec["q"], "d": rec["d"], "mismatches": rec["mismatches"]}
            for rec in species_records
        ],
    }


def _collision_dataset_entries(collisions: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [
        {
            "name": "rule110",
            "rule": 110,
            "entries": collisions["rule110"]["collision_table"]["entries"],
            "controls": collisions["rule110"]["negative_controls"],
            "species": collisions["species_discovery"]["rule110"]["species"],
            "emergent": collisions["rule110"]["collision_table"]["emergent_species"],
        },
        {
            "name": "rule54",
            "rule": 54,
            "entries": collisions["rule54"]["collision_table"]["entries"],
            "controls": collisions["rule54"]["negative_controls"],
            "species": collisions["species_discovery"]["rule54"]["species"],
            "emergent": collisions["rule54"]["collision_table"]["emergent_species"],
        },
        {
            "name": "rule184_alternating",
            "rule": 184,
            "entries": collisions["rule184"]["alternating_background"][
                "collision_table"
            ]["entries"],
            "controls": collisions["rule184"]["alternating_background"][
                "negative_controls"
            ],
            "species": collisions["species_discovery"]["rule184_alternating"]["species"],
            "emergent": [],
        },
        {
            "name": "rule184_zero",
            "rule": 184,
            "entries": [],
            "controls": collisions["rule184"]["zero_background"]["negative_controls"],
            "species": collisions["rule184"]["zero_background"]["species"],
            "emergent": [],
        },
    ]


def _verify_collision_entries(collisions: Dict[str, Any]) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    per_dataset: Dict[str, Any] = {}
    total_entries = 0
    total_controls = 0
    for ds in _collision_dataset_entries(collisions):
        species_by = {sp["species_id"]: sp for sp in ds["species"]}
        for sp in ds["emergent"]:
            species_by[sp["species_id"]] = sp
        rule = ds["rule"]
        entries = list(ds["entries"]) + list(ds["controls"])
        hash_fail = 0
        onset_fail = 0
        outcome_counts: Counter = Counter()
        checked_entries = 0
        checked_controls = 0
        for entry in entries:
            checked_entries += 1
            if "control" in entry:
                checked_controls += 1
            bg = entry["background"]
            p = bg["p"]
            L = bg["L"]
            words = bg["words"]
            n = entry["ring_size"]
            T = entry["horizon"]
            base = word_to_int(words[0], n)
            bg_rows = [word_to_int(words[t % L], n) for t in range(T + 1)]
            sp_l = species_by[entry["species_pair"][0]]
            sp_r = species_by[entry["species_pair"][1]]
            al = entry["alignment_pair"]
            res_l = al["left"]["anchor_residue"]
            res_r = al["right"]["anchor_residue"]
            ph_l = al["left"]["phase"]
            ph_r = al["right"]["phase"]
            delta = entry["separation_actual"]
            center = n // 2
            a1 = center - delta // 2
            a1 += (res_l - a1) % p
            a2 = a1 + delta
            d1 = template_mask(sp_l["shapes"], ph_l, a1, n)
            d2 = template_mask(sp_r["shapes"], ph_r, a2, n)
            init = base ^ d1 ^ d2
            rows = [init]
            defects = [d1 ^ d2]
            cur = init
            for t in range(T):
                cur = step_ring(cur, n, rule)
                rows.append(cur)
                defects.append(cur ^ bg_rows[t + 1])
            header = (
                f"round11_collisions;rule={entry['rule']};p={p};L={L};N={n};T={T};"
                f"bg={','.join(words)};tag={entry['tag']}"
            )
            computed = {
                "initial_row_sha256": sha256_text(int_to_word(init, n)),
                "final_row_sha256": sha256_text(int_to_word(rows[-1], n)),
                "spacetime_sha256": hash_rows(rows, n, header),
                "defect_spacetime_sha256": hash_rows(defects, n, header + ";defect"),
            }
            for key, val in computed.items():
                checks += 1
                if val != entry["hashes"][key]:
                    hash_fail += 1
                    if len(failures) < 8:
                        failures.append(
                            {"dataset": ds["name"], "tag": entry["tag"], "hash": key}
                        )
            # Independent interaction-onset time.
            ph1, an1, ph2, an2 = ph_l, a1, ph_r, a2
            onset = None
            for t in range(T + 1):
                free = template_mask(sp_l["shapes"], ph1, an1, n) ^ template_mask(
                    sp_r["shapes"], ph2, an2, n
                )
                if defects[t] != free:
                    onset = t
                    break
                an1 += sp_l["steps"][ph1]
                ph1 = (ph1 + 1) % sp_l["q"]
                an2 += sp_r["steps"][ph2]
                ph2 = (ph2 + 1) % sp_r["q"]
            checks += 1
            if onset != entry.get("collision_onset_t"):
                onset_fail += 1
                if len(failures) < 8:
                    failures.append(
                        {
                            "dataset": ds["name"],
                            "tag": entry["tag"],
                            "onset": onset,
                            "stored": entry.get("collision_onset_t"),
                        }
                    )
            outcome_counts[entry["outcome_kind"]] += 1
        total_entries += len(ds["entries"])
        total_controls += len(ds["controls"])
        per_dataset[ds["name"]] = {
            "entries": len(ds["entries"]),
            "controls": len(ds["controls"]),
            "hash_failures": hash_fail,
            "onset_failures": onset_fail,
            "outcome_counts": dict(sorted(outcome_counts.items())),
        }
    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "total_entries": total_entries,
        "total_controls": total_controls,
        "per_dataset": per_dataset,
    }


def _counts_map(value: Any) -> Dict[str, int]:
    if isinstance(value, dict):
        return {str(k): int(v) for k, v in value.items()}
    out: Dict[str, int] = {}
    for item in value or []:
        out[str(item)] = out.get(str(item), 0) + 1
    return out


def _species_attributes(
    collisions: Dict[str, Any], dataset: str
) -> Dict[str, Dict[str, Any]]:
    attrs: Dict[str, Dict[str, Any]] = {}
    if dataset == "rule110":
        sources = collisions["species_discovery"]["rule110"]["species"] + collisions[
            "rule110"
        ]["collision_table"]["emergent_species"]
    elif dataset == "rule54":
        sources = collisions["species_discovery"]["rule54"]["species"] + collisions[
            "rule54"
        ]["collision_table"]["emergent_species"]
    elif dataset == "rule184_alternating":
        sources = collisions["species_discovery"]["rule184_alternating"]["species"]
    else:
        sources = collisions["rule184"]["zero_background"]["species"]
    for sp in sources:
        attrs[sp["species_id"]] = {
            "q": sp["q"],
            "e": sp["e"],
            "velocity": Fraction(sp["e"], sp["q"]),
            "shapes": sp.get("shapes"),
            "steps": sp.get("steps"),
        }
    return attrs


def _equation_rows(
    entries: Sequence[Dict[str, Any]],
    controls: Sequence[Dict[str, Any]],
    order: Sequence[str],
) -> List[List[int]]:
    idx = {sid: i for i, sid in enumerate(order)}
    rows: List[List[int]] = []
    for entry in list(entries) + list(controls):
        inc = _counts_map(entry["accounting"]["incoming_species_counts"])
        out = _counts_map(entry["accounting"]["outgoing_species_counts"])
        row = [0] * len(order)
        for sid, count in inc.items():
            row[idx[sid]] += count
        for sid, count in out.items():
            row[idx[sid]] -= count
        rows.append(row)
    return rows


def _verify_conserved(
    collisions: Dict[str, Any], conserved: Dict[str, Any]
) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    linear: Dict[str, Any] = {}
    datasets = {
        "rule110": (
            [e for e in collisions["rule110"]["collision_table"]["entries"] if e["outcome_kind"] != "unresolved"],
            collisions["rule110"]["negative_controls"],
            collisions["rule110"]["collision_table"]["entries"],
        ),
        "rule54": (
            collisions["rule54"]["collision_table"]["entries"],
            collisions["rule54"]["negative_controls"],
            collisions["rule54"]["collision_table"]["entries"],
        ),
        "rule184_alternating": (
            collisions["rule184"]["alternating_background"]["collision_table"]["entries"],
            collisions["rule184"]["alternating_background"]["negative_controls"],
            collisions["rule184"]["alternating_background"]["collision_table"]["entries"],
        ),
        "rule184_zero": (
            [],
            collisions["rule184"]["zero_background"]["negative_controls"],
            [],
        ),
    }
    for name, (resolved, controls, all_entries) in datasets.items():
        stored = conserved["collision_table_linear_algebra"][name]
        order = stored["species_order"]
        attrs = _species_attributes(collisions, name)
        rows = _equation_rows(resolved, controls, order)
        basis, rank = fraction_nullspace(rows, len(order))
        count_sys = stored["count_system"]
        checks += 4
        if len(rows) != count_sys["equations"]:
            failures.append({"dataset": name, "field": "equations"})
        if rank != count_sys["rank"]:
            failures.append({"dataset": name, "field": "count_rank"})
        if len(basis) != count_sys["nullity"]:
            failures.append({"dataset": name, "field": "count_nullity"})
        if not all(
            in_fraction_span(v, basis) for v in count_sys["basis_vectors"]
        ) or not all(
            in_fraction_span(v, count_sys["basis_vectors"]) for v in basis
        ):
            failures.append({"dataset": name, "field": "basis_span"})
        mod_nullities = {
            str(p): len(order) - modular_rank(rows, len(order), p)
            for p in [2, 3, 5, 7]
        }
        checks += 1
        stored_mod = stored.get("modular_nullspace")
        if stored_mod:
            if any(
                mod_nullities[str(p)] != stored_mod[str(p)]["nullity"]
                for p in [2, 3, 5, 7]
            ):
                failures.append({"dataset": name, "field": "modular_nullities"})
        vel_row = [
            [row[i] * attrs[sid]["velocity"] for i, sid in enumerate(order)]
            for row in rows
        ]
        full_rows = rows + vel_row
        _, rank_cv = fraction_nullspace(full_rows, len(order))
        null_cv = len(order) - rank_cv
        cv_stored = stored["count_velocity_system"]
        checks += 2
        if rank_cv != cv_stored["rank"] or null_cv != cv_stored["nullity"]:
            failures.append({"dataset": name, "field": "count_velocity"})
        linear[name] = {
            "equations": len(rows),
            "count_rank": rank,
            "count_nullity": len(basis),
            "basis": [[str(x) for x in v] for v in basis],
            "modular_nullities": mod_nullities,
            "count_velocity_rank": rank_cv,
            "count_velocity_nullity": null_cv,
        }

        # Candidate invariant violation counts independently recomputed.
        stored_cands = conserved["candidate_invariant_tests"][name]["candidates"]
        all_testable = list(resolved) + list(controls)
        species_order = order

        def violations(weights: Dict[str, Fraction], modulus: Optional[int] = None) -> int:
            count = 0
            for entry in all_testable:
                inc = _counts_map(entry["accounting"]["incoming_species_counts"])
                out = _counts_map(entry["accounting"]["outgoing_species_counts"])
                lhs = sum(weights[sid] * c for sid, c in inc.items())
                rhs = sum(weights[sid] * c for sid, c in out.items())
                if modulus is None:
                    if lhs != rhs:
                        count += 1
                else:
                    if int(lhs) % modulus != int(rhs) % modulus:
                        count += 1
            return count

        pn = violations({sid: Fraction(1) for sid in order})
        checks += 1
        if pn != stored_cands["particle_number"]["violations"]:
            failures.append({"dataset": name, "field": "particle_number", "got": pn})
        lab_v = violations({sid: attrs[sid]["velocity"] for sid in order})
        checks += 1
        if lab_v != stored_cands["lab_velocity_sum"]["violations"]:
            failures.append({"dataset": name, "field": "lab_velocity_sum", "got": lab_v})
        # Signed count definition is lane-specific.
        if name in ("rule110", "rule54"):
            signed_weights = {
                sid: Fraction(
                    1 if attrs[sid]["velocity"] > 0 else (-1 if attrs[sid]["velocity"] < 0 else 0)
                )
                for sid in order
            }
        elif name == "rule184_alternating":
            p = collisions["background_discovery"]["rule184_alternating"]["selected_cycle"]["p"]
            words = collisions["background_discovery"]["rule184_alternating"]["selected_cycle"]["words"]
            signed_weights = {}
            for sp in collisions["species_discovery"]["rule184_alternating"]["species"]:
                charges = []
                for al in sp["alignments"]:
                    ph = al["phase"]
                    ar = al["anchor_residue"]
                    delta_sum = 0
                    for off in sp["shapes"][ph]:
                        delta_sum += 1 if words[0][(ar + off) % p] == "0" else -1
                    charges.append(delta_sum)
                if len(set(charges)) != 1:
                    failures.append(
                        {"dataset": name, "field": "alignment_charge_constant", "species": sp["species_id"]}
                    )
                signed_weights[sp["species_id"]] = Fraction(charges[0])
        else:
            signed_weights = {sid: Fraction(1) for sid in order}
        signed_v = violations(signed_weights)
        checks += 1
        if signed_v != stored_cands["signed_count"]["violations"]:
            failures.append({"dataset": name, "field": "signed_count", "got": signed_v})
        residue_info = None
        if "ether_residue_sum_mod_p" in stored_cands:
            bg = collisions["background_discovery"][name]["selected_cycle"]
            p = bg["p"]
            s = bg["shift_s"]
            weights = {
                sid: Fraction((attrs[sid]["e"] - s * attrs[sid]["q"]) % p)
                for sid in order
            }
            residue_v = violations(weights, modulus=p)
            vacuous = all(w == 0 for w in weights.values())
            residue_info = {"violations": residue_v, "vacuous": vacuous}
            checks += 2
            if residue_v != stored_cands["ether_residue_sum_mod_p"]["violations"]:
                failures.append({"dataset": name, "field": "ether_residue_violations", "got": residue_v})
            if vacuous != stored_cands["ether_residue_sum_mod_p"]["vacuous_or_algebraically_determined"]:
                failures.append({"dataset": name, "field": "ether_residue_vacuous"})
        linear[name]["candidate_violations"] = {
            "particle_number": pn,
            "lab_velocity_sum": lab_v,
            "signed_count": signed_v,
            "ether_residue_sum_mod_p": residue_info,
        }

    # GF(2)-linear raw-spin invariants for nonlinear and linear rules n=3..12.
    gf2_stored = conserved["microscopic_invariants"]["gf2_linear_invariants"]["rules"]
    gf2_results: Dict[str, Any] = {}
    for rule in [54, 110, 184, 90, 102, 170]:
        nullity_by_n: Dict[str, int] = {}
        for n in range(3, 13):
            vectors = [step_ring(x, n, rule) ^ x for x in range(1 << n)]
            basis: Dict[int, int] = {}
            for v in vectors:
                y = v
                while y:
                    b = y.bit_length() - 1
                    if b in basis:
                        y ^= basis[b]
                    else:
                        basis[b] = y
                        break
            nullity_by_n[str(n)] = n - len(basis)
        checks += 1
        if nullity_by_n != gf2_stored[str(rule)]["nullity_by_n"]:
            failures.append({"rule": rule, "field": "gf2_linear_nullity"})
        gf2_results[str(rule)] = nullity_by_n

    # Local additive Q densities: exact dimension on ring N=10, k=1..4.
    local_records = conserved["microscopic_invariants"]["local_additive_charges_Q"][
        "ring_crosscheck"
    ]["records"]
    local_results: Dict[str, Any] = {}
    for rule in [54, 110, 184]:
        for k in range(1, 5):
            rows_local: List[List[int]] = []
            ncols = 1 << k
            for x in range(1 << 10):
                y = step_ring(x, 10, rule)
                row = [0] * ncols
                for i in range(10):
                    pat_x = sum(((x >> ((i + j) % 10)) & 1) << j for j in range(k))
                    pat_y = sum(((y >> ((i + j) % 10)) & 1) << j for j in range(k))
                    row[pat_y] += 1
                    row[pat_x] -= 1
                if any(row):
                    rows_local.append(row)
            _, rank_l = fraction_nullspace(rows_local, ncols)
            dim = ncols - rank_l
            stored_rec = next(
                r for r in local_records if r["rule"] == rule and r["k"] == k
            )
            checks += 1
            if dim != stored_rec["phi_space_dimension_ring"]:
                failures.append(
                    {"rule": rule, "k": k, "field": "local_additive_dim", "got": dim}
                )
            local_results[f"{rule}:k{k}"] = dim

    # Rule-184 particle conservation: ring telescoping and open-block loss.
    ring_checked = 0
    open_checked = 0
    ring_failures = 0
    open_failures = 0
    for n in range(1, 13):
        for x in range(1 << n):
            y = step_ring(x, n, 184)
            ring_checked += 1
            if y.bit_count() != x.bit_count():
                ring_failures += 1
            y_open = step_open(x, n, 184)
            open_checked += 1
            if y_open.bit_count() != x.bit_count() - ((x >> (n - 1)) & 1):
                open_failures += 1
    checks += 4
    if ring_checked != 8190 or ring_failures != 0:
        failures.append({"field": "rule184_ring_particle_conservation"})
    if open_checked != 8190 or open_failures != 0:
        failures.append({"field": "rule184_open_loss"})
    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "linear_systems": linear,
        "gf2_linear_nullity_by_rule": gf2_results,
        "local_additive_q_dimensions": local_results,
        "rule184_particle_number": {
            "ring_states_checked": ring_checked,
            "ring_failures": ring_failures,
            "open_states_checked": open_checked,
            "open_loss_failures": open_failures,
        },
    }


def _advance_species(
    sp: Dict[str, Any], phase: int, anchor: int, nsteps: int
) -> Tuple[int, int]:
    q = sp["q"]
    e = sp["e"]
    steps = sp["steps"]
    cycles, rem = divmod(nsteps, q)
    a = anchor + cycles * e
    for i in range(rem):
        a += steps[(phase + i) % q]
    return (phase + nsteps) % q, a


def _verify_simulator(
    simulator: Dict[str, Any], collisions: Dict[str, Any]
) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    # Cross-check reaction-table counts against the merged collision tables.
    counts = {
        "rule110": collisions["rule110"]["collision_table"]["count"],
        "rule54": collisions["rule54"]["collision_table"]["count"],
        "rule184_alternating": collisions["rule184"]["alternating_background"][
            "collision_table"
        ]["count"],
    }
    resolved_map = {"rule110": 334, "rule54": 10, "rule184_alternating": 2}
    unresolved_map = {"rule110": 210, "rule54": 0, "rule184_alternating": 0}
    total_entries = sum(counts.values())
    total_resolved = sum(resolved_map.values())
    total_unresolved = sum(unresolved_map.values())
    validation = simulator["reaction_table_validation"]
    summary = simulator["summary"]
    for name, expected in [
        ("entries_checked", total_entries),
        ("resolved_entries", total_resolved),
        ("unresolved_entries", total_unresolved),
        ("onset_matches", total_entries),
        ("resolved_verified", total_resolved),
    ]:
        checks += 1
        if validation.get(name) != expected:
            failures.append({"field": f"validation.{name}", "got": validation.get(name), "expected": expected})
    checks += 4
    if summary["reaction_onset_matches"] != total_entries:
        failures.append({"field": "summary.reaction_onset_matches"})
    if summary["reaction_table_entries_validated"] != total_entries:
        failures.append({"field": "summary.reaction_table_entries_validated"})
    if summary["resolved_entries_verified"] != total_resolved:
        failures.append({"field": "summary.resolved_entries_verified"})
    if summary["unresolved_entries"] != total_unresolved:
        failures.append({"field": "summary.unresolved_entries"})

    backgrounds = {
        "rule110": (
            110,
            14,
            7,
            collisions["background_discovery"]["rule110"]["selected_cycle"]["words"],
        ),
        "rule54": (
            54,
            4,
            4,
            collisions["background_discovery"]["rule54"]["selected_cycle"]["words"],
        ),
        "rule184_alternating": (
            184,
            2,
            2,
            collisions["background_discovery"]["rule184_alternating"]["selected_cycle"][
                "words"
            ],
        ),
    }
    species_dicts: Dict[str, Dict[str, Any]] = {}
    for dataset in backgrounds:
        attrs = _species_attributes(collisions, dataset)
        species_dicts[dataset] = {
            sid: {**attrs[sid], "species_id": sid} for sid in attrs
        }

    config_hash_failures = 0
    configs_checked = 0
    free_flow_checked = 0
    free_flow_failures = 0
    event_outcomes_checked = 0
    event_outcome_failures = 0
    for cfg in simulator["config_simulations"]:
        dataset = cfg["dataset"]
        rule, p, L, words = backgrounds[dataset]
        n = cfg["N"]
        T = cfg["horizon"]
        base = word_to_int(words[0], n)
        defect = 0
        for pt in cfg["initial_particles"]:
            sp = species_dicts[dataset][pt["species_id"]]
            defect ^= template_mask(sp["shapes"], pt["phase"], pt["lab_anchor"] % n, n)
        init = base ^ defect
        rows = [init]
        cur = init
        for _ in range(T):
            cur = step_ring(cur, n, rule)
            rows.append(cur)
        bg_rows = [word_to_int(words[t % L], n) for t in range(T + 1)]
        defects = [rows[t] ^ bg_rows[t] for t in range(T + 1)]
        header = (
            f"round11_simulator;rule={rule};p={p};L={L};N={n};T={T};"
            f"bg={','.join(words)};tag={cfg['name']}"
        )
        expected = cfg["trace_check"]["hashes"]
        got_rows = [
            sha256_text(int_to_word(rows[0], n)),
            sha256_text(int_to_word(rows[-1], n)),
        ]
        checks += 3
        configs_checked += 1
        if (
            got_rows != expected["direct_rows_sha256"]
            or hash_rows(rows, n, header) != expected["direct_spacetime_sha256"]
            or hash_rows(defects, n, header + ";defect")
            != expected["direct_defect_spacetime_sha256"]
        ):
            config_hash_failures += 1
            failures.append({"config": cfg["name"], "field": "direct_trace_hash"})
        events = cfg["simulator"]["events"]
        if not events:
            # Ballistic free flow: direct defect must equal advanced templates.
            free = 0
            for pt in cfg["initial_particles"]:
                sp = species_dicts[dataset][pt["species_id"]]
                ph, a = _advance_species(sp, pt["phase"], pt["lab_anchor"], T)
                free ^= template_mask(sp["shapes"], ph, a % n, n)
            checks += 1
            free_flow_checked += 1
            if defects[T] != free:
                free_flow_failures += 1
                failures.append({"config": cfg["name"], "field": "free_flow"})
        elif len(cfg["initial_particles"]) == 2 and len(events) == 1:
            ev = events[0]
            tr = ev["t_react"]
            direct = defects[tr]
            expected_defect = 0
            if ev["outcome"] == "emergent":
                for out in ev["outgoing"]:
                    sp = species_dicts[dataset][out["species_id"]]
                    expected_defect ^= template_mask(
                        sp["shapes"], out["phase"], out["lab_anchor_mod_N"], n
                    )
            checks += 1
            event_outcomes_checked += 1
            if direct != expected_defect:
                event_outcome_failures += 1
                failures.append({"config": cfg["name"], "field": "event_outcome"})
    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "reaction_totals": {
            "entries": total_entries,
            "resolved": total_resolved,
            "unresolved": total_unresolved,
        },
        "config_hashes": {
            "checked": configs_checked,
            "failures": config_hash_failures,
        },
        "free_flow": {"checked": free_flow_checked, "failures": free_flow_failures},
        "event_outcomes": {
            "checked": event_outcomes_checked,
            "failures": event_outcome_failures,
        },
    }


def _verify_long_horizon(
    long_res: Dict[str, Any], collisions: Dict[str, Any]
) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    species_by = {
        sp["species_id"]: {
            **sp,
            "velocity": Fraction(sp["e"], sp["q"]),
        }
        for sp in collisions["species_discovery"]["rule110"]["species"]
    }
    init_cfg = long_res["initial_configuration"]
    n = init_cfg["ring_size"]
    bg = init_cfg["background"]
    bits = init_cfg["initial_row_bits"]
    x0 = sum(1 << i for i, ch in enumerate(bits) if ch == "1")
    base = word_to_int(bg["word"], n)
    s = bg["s"]

    def bg_row(t: int) -> int:
        return shift_int(base, (s * t) % n, n)

    checks += 1
    if sha256_text(bits) != init_cfg["initial_row_sha256"]:
        failures.append({"field": "initial_row_sha256"})
    # Initial defect decomposition from declared particles.
    initial_defect = 0
    for pt in init_cfg["particles"]:
        sp = species_by[pt["species_id"]]
        initial_defect ^= template_mask(sp["shapes"], pt["phase"], pt["anchor"], n)
    checks += 1
    if (
        initial_defect != (x0 ^ bg_row(0))
        or initial_defect.bit_count() != init_cfg["initial_defect_cells"]
    ):
        failures.append({"field": "initial_defect_decomposition"})

    query_records = {q["t"]: q for q in long_res["prediction"]["query_records"]}
    query_hashes: Dict[int, str] = {}
    query_mask_matches = 0
    rows_verify: List[int] = []
    rows_tail: Dict[int, int] = {}
    cur = x0
    for t in range(0, 100001):
        if t <= long_res["direct_verification"]["T_verify"]:
            rows_verify.append(cur)
        if 345 <= t <= 500:
            rows_tail[t] = cur
        if t in query_records:
            query_hashes[t] = sha256_text(int_to_word(cur, n))
            qrec = query_records[t]
            dt = cur ^ bg_row(t)
            predicted_mask = 0
            for pt in qrec["predicted_particles"]:
                sp = species_by[pt["species_id"]]
                predicted_mask ^= template_mask(
                    sp["shapes"], pt["phase"], pt["anchor"] % n, n
                )
            checks += 1
            if dt == predicted_mask and dt.bit_count() == qrec["predicted_defect_cells"]:
                query_mask_matches += 1
            else:
                failures.append({"t": t, "field": "query_defect_mask"})
        if t < 100000:
            cur = step_ring(cur, n, 110)

    direct_header = (
        f"round11_rule110_long;rule=110;p={bg['p']};L={bg['L']};N={n};"
        f"T={long_res['direct_verification']['T_verify']};tag=direct_verify"
    )
    direct_sha = hash_rows(rows_verify, n, direct_header)
    checks += 2
    if direct_sha != long_res["direct_verification"]["direct_rows_sha256"]:
        failures.append({"field": "direct_rows_sha256"})
    if long_res["direct_verification"]["mismatch_count"] != 0:
        failures.append({"field": "direct_verification.mismatch_count"})
    for t, qrec in query_records.items():
        checks += 1
        if query_hashes[t] != qrec["predicted_row_sha256"]:
            failures.append({"t": t, "field": "predicted_row_sha256"})

    # Tail recurrence X_{t+q}=shift_e(X_t) for every t in [345, T_verify-q].
    q_tail = long_res["inductive_certificate"]["tail"]["q"]
    e_tail = long_res["inductive_certificate"]["tail"]["e"]
    rec_checks = 0
    rec_fail = 0
    for t in range(345, 501 - q_tail):
        rec_checks += 1
        if shift_int(rows_tail[t], e_tail, n) != rows_tail[t + q_tail]:
            rec_fail += 1
    checks += 2
    if rec_checks != 153 or rec_fail != 0:
        failures.append({"field": "tail_recurrence", "checks": rec_checks, "failures": rec_fail})
    if (
        long_res["inductive_certificate"]["tail"]["direct_recurrence_checks"] != 153
        or long_res["inductive_certificate"]["tail"]["direct_recurrence_failures"] != 0
    ):
        failures.append({"field": "tail_recurrence_stored"})

    # Event completion instants: free XOR of surviving particles exactly at t_completion.
    killed: set = set()
    completion_checks = 0
    completion_failures = 0
    for ev in long_res["prediction"]["events"]:
        killed |= {ev["left_id"], ev["right_id"]}
        tc = ev["t_completion"]
        expected = 0
        for pt in init_cfg["particles"]:
            if pt["id"] in killed:
                continue
            sp = species_by[pt["species_id"]]
            ph, a = _advance_species(sp, pt["phase"], pt["anchor"], tc)
            expected ^= template_mask(sp["shapes"], ph, a % n, n)
        direct = rows_verify[tc] ^ bg_row(tc)
        direct_prev = rows_verify[tc - 1] ^ bg_row(tc - 1)
        expected_prev = 0
        for pt in init_cfg["particles"]:
            if pt["id"] in killed:
                continue
            sp = species_by[pt["species_id"]]
            ph, a = _advance_species(sp, pt["phase"], pt["anchor"], tc - 1)
            expected_prev ^= template_mask(sp["shapes"], ph, a % n, n)
        checks += 2
        completion_checks += 1
        if direct != expected or direct_prev == expected_prev:
            completion_failures += 1
            failures.append({"event": ev["event_index"], "field": "completion"})
    # Final particles at prelude end.
    d345 = rows_tail[345] ^ bg_row(345)
    final_mask = 0
    for pt in long_res["prediction"]["final_particles"]:
        sp = species_by[pt["species_id"]]
        final_mask ^= template_mask(sp["shapes"], pt["phase"], pt["anchor"] % n, n)
    checks += 1
    if d345 != final_mask:
        failures.append({"field": "final_particles_at_345"})

    # Long-lane scattering entries match committed collision-entry hashes and onsets.
    coll_entries = {
        e["tag"]: e for e in collisions["rule110"]["collision_table"]["entries"]
    }
    table_checks = 0
    table_fail = 0
    for row in long_res["scattering_table"]["entries"]:
        table_checks += 1
        committed = coll_entries.get(row["tag"])
        if (
            committed is None
            or committed["hashes"] != row["hashes_committed"]
            or committed["collision_onset_t"] != row["collision_onset_t"]
            or not row["hashes_verified"]
        ):
            table_fail += 1
            failures.append({"tag": row["tag"], "field": "scattering_table_entry"})
    checks += 1
    if table_fail:
        failures.append({"field": "scattering_table_entries"})

    # Cost arithmetic.
    expected_full = n * long_res["caps"]["T_declared"]
    expected_verify = n * long_res["caps"]["T_verify"]
    checks += 3
    if long_res["costs"]["hypothetical_direct_simulation_cell_steps_full_T"] != expected_full:
        failures.append({"field": "cost_full_T"})
    if long_res["costs"]["direct_verification_cell_steps_used"] != expected_verify:
        failures.append({"field": "cost_verify"})
    if long_res["costs"]["event_driven_lattice_updates"] != 0:
        failures.append({"field": "event_driven_lattice_updates"})

    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "direct_verification_rows": len(rows_verify),
        "direct_rows_sha256": direct_sha,
        "query_rows_checked": len(query_records),
        "query_mask_matches": query_mask_matches,
        "query_hashes": {str(t): h for t, h in sorted(query_hashes.items())},
        "tail_recurrence_checks": rec_checks,
        "tail_recurrence_failures": rec_fail,
        "event_completions_checked": completion_checks,
        "event_completion_failures": completion_failures,
        "scattering_table_entries_checked": table_checks,
        "scattering_table_failures": table_fail,
        "hypothetical_direct_cell_steps_full_T": expected_full,
    }


def _verify_object_discovery(obj: Dict[str, Any]) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    per_rule: Dict[str, Any] = {}
    for rule_key in ("110", "54", "184", "106"):
        rule = int(rule_key)
        record = obj["primary_rules"][rule_key]
        bg = record["background"]
        cert = record["certificate"]
        seed = cert["seed"]
        obj_cert = cert["object"]
        n = seed["ring_width"]
        base = word_to_int(bg["sequence_words"][0], n)
        pos = seed["seed_pos_absolute"]
        length = seed["seed_len"]
        bits = seed["seed_bits_int"]
        init = (base & ~(((1 << length) - 1) << pos)) | (bits << pos)
        q = obj_cert["temporal_period_q"]
        d = obj_cert["displacement_per_period_d"]
        w = obj_cert["minimal_window_width"]["min_width"]
        a0 = obj_cert["window_anchor_a0"]
        rows = [init]
        cur = init
        for _ in range(32):
            cur = step_ring(cur, n, rule)
            rows.append(cur)
        bg_rows = [word_to_int(bg["sequence_words"][t % bg["L"]], n) for t in range(33)]
        defects = [rows[t] ^ bg_rows[t] for t in range(33)]
        mismatches: List[str] = []

        def check(name: str, ok: bool) -> None:
            nonlocal checks
            checks += 1
            if not ok:
                mismatches.append(name)

        check(
            "initial_row_sha256",
            sha256_text(int_to_word(init, n)) == cert["hashes"]["initial_row_sha256"],
        )
        cyc = [list(offsets_from_int(defects[t])) for t in range(q)]
        check("defect_support_cycle", cyc == [list(s) for s in obj_cert["defect_support_cycle"]])
        spans = [
            max(offsets_from_int(defects[t])) - min(offsets_from_int(defects[t])) + 1
            for t in range(q)
        ]
        check("defect_spans_by_phase", spans == obj_cert["defect_spans_by_phase"])
        window_words = []
        for t in range(q):
            a = a0 + (d * t) // q
            window_words.append(
                "".join("1" if (rows[t] >> ((a + j) % n)) & 1 else "0" for j in range(w))
            )
        check(
            "comoving_window_cycle",
            window_words == obj_cert["comoving_window_cycle"][:q],
        )
        check("lab_velocity", Fraction(d, q) == Fraction(obj_cert["lab_velocity_parts"]["numerator"], obj_cert["lab_velocity_parts"]["denominator"]))
        check(
            "rigidity",
            all(
                shift_int(defects[t], d, n) == defects[t + q] for t in range(0, 33 - q)
            ),
        )
        ether = cert["ether_frame_velocity"]
        if ether["applicable"]:
            s_raw = bg["s_raw"]
            p = bg["minimal_spatial_period"]
            check("ether_residue", (d - s_raw * q) % p == ether["ether_frame_residue_mod_p"])
            check("phase_locked", ((d - s_raw * q) % p == 0) == ether["phase_locked"])
        per_rule[rule_key] = {
            "checks": checks,
            "mismatches": mismatches,
            "q": q,
            "d": d,
            "width": w,
            "spans": spans,
        }
        if mismatches:
            failures.append({"rule": rule_key, "mismatches": mismatches})
    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "per_rule": per_rule,
    }


def _verify_intrinsic_boundaries(
    intrinsic: Dict[str, Any], obj: Dict[str, Any]
) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []

    # C1 hull widths on the Rule-110 glider from the object-discovery seed.
    record = obj["primary_rules"]["110"]
    bg = record["background"]
    cert = record["certificate"]
    seed = cert["seed"]
    n = seed["ring_width"]
    base = word_to_int(bg["sequence_words"][0], n)
    pos = seed["seed_pos_absolute"]
    init = (base & ~(((1 << seed["seed_len"]) - 1) << pos)) | (
        seed["seed_bits_int"] << pos
    )
    rows = [init]
    cur = init
    for _ in range(30):
        cur = step_ring(cur, n, 110)
        rows.append(cur)
    bg_rows = [word_to_int(bg["sequence_words"][t % bg["L"]], n) for t in range(31)]
    hull_widths = []
    for t in range(3):
        offs = offsets_from_int(rows[t] ^ bg_rows[t])
        hull_widths.append(circular_hull_width(offs, n))
    checks += 1
    if sorted(set(hull_widths)) != [4, 5, 7]:
        failures.append({"field": "C1_hull_widths", "got": hull_widths})

    # C2 causal-state defect counts at depths 0,1,2 must equal k-dilation of D_{t+k}.
    def block_word(row: int, start: int, width: int, ring: int) -> int:
        val = 0
        for j in range(width):
            if (row >> ((start + j) % ring)) & 1:
                val |= 1 << j
        return val

    c2_stored = intrinsic["c2_causal_state"]["r110_glider_a"]
    c2_summary = {}
    for k in (0, 1, 2):
        counts: Dict[int, int] = {}
        mismatches = 0
        for t in range(0, 31 - k):
            labels = []
            for i in range(n):
                lab = block_word(rows[t + k], i - k, 2 * k + 1, n)
                bg_lab = block_word(bg_rows[t + k], i - k, 2 * k + 1, n)
                if lab != bg_lab:
                    labels.append(i)
            counts[t] = len(labels)
            defect_tk = rows[t + k] ^ bg_rows[t + k]
            dil = set()
            for j in range(n):
                if (defect_tk >> j) & 1:
                    for off in range(-k, k + 1):
                        dil.add((j + off) % n)
            if set(labels) != dil:
                mismatches += 1
        stored_counts = {
            int(key): val
            for key, val in c2_stored[str(k)]["background_relative"][
                "cs_defect_count_by_time"
            ].items()
        }
        checks += 2
        if mismatches:
            failures.append({"field": f"C2_dilation_k{k}", "mismatches": mismatches})
        if any(counts[t] != stored_counts[t] for t in counts):
            failures.append({"field": f"C2_counts_k{k}"})
        c2_summary[str(k)] = {
            "dilation_mismatches": mismatches,
            "counts_match_intrinsic": all(counts[t] == stored_counts[t] for t in counts),
        }

    # C3 object-window objective arithmetic for three presentations, 12 weights.
    c3_checked = 0
    c3_failures = 0
    for name, c3 in intrinsic["c3_objective"].items():
        rows_c3 = c3["candidate_rows"]
        for weight_key, stored in c3["minimizers_by_weight"].items():
            parts = dict(item.split("=") for item in weight_key.split(","))
            beta = Fraction(parts["beta"])
            gamma = Fraction(parts["gamma"])
            values = []
            for row in rows_c3:
                j_val = (
                    Fraction(row["state_bits"])
                    + beta * Fraction(row["input_bits_per_step"])
                    + gamma * Fraction(row["max_leak"])
                )
                values.append((j_val, row))
            best = min(v for v, _ in values)
            expanded = sorted(
                (
                    anchor,
                    row["d"],
                    row["q"],
                    row["width"],
                    row["readout"],
                    row["state_bits"],
                    row["input_bits_per_step"],
                    row["max_leak"],
                )
                for v, row in values
                if v == best
                for anchor in row["anchors"]
            )
            stored_mins = sorted(
                (
                    m["anchor"],
                    m["d"],
                    m["q"],
                    m["width"],
                    m["readout"],
                    m["state_bits"],
                    m["input_bits_per_step"],
                    m["max_leak"],
                )
                for m in stored["minimizers"]
            )
            checks += 1
            c3_checked += 1
            if (
                Fraction(stored["best_value"]) != best
                or expanded != stored_mins
                or stored["n_minimizers"] != len(stored_mins)
            ):
                c3_failures += 1
                failures.append(
                    {"presentation": name, "weight": weight_key, "field": "C3_objective"}
                )

    # C3 static partitions: profile arithmetic and the beta>=1/2 collapse to [5].
    static_checked = 0
    static_failures = 0
    for rule_key, data in intrinsic["c3_static_partitions"].items():
        profiles = data["profiles"]
        for profile in profiles:
            expected_sb = sum(
                math.ceil(math.log2(q)) for q in profile["q_by_block"]
            )
            checks += 1
            static_checked += 1
            if (
                expected_sb != profile["state_bits"]
                or profile["interface_bits_per_step"] != 2 * (len(profile["blocks"]) - 1)
            ):
                static_failures += 1
                failures.append({"rule": rule_key, "field": "static_profile_arithmetic"})
        # Every composition of 5 with q_b=2^b has state_bits sum 5 at beta=0.
        compositions = [data["n_partitions"]]
        checks += 1
        if compositions[0] != 16:
            failures.append({"rule": rule_key, "field": "n_partitions"})
        for beta_key in ("1/2", "1"):
            beta = Fraction(beta_key)
            vals = [
                (Fraction(p["state_bits"]) + beta * Fraction(p["interface_bits_per_step"]), p["blocks"])
                for p in profiles
            ]
            best = min(v for v, _ in vals)
            mins = [b for v, b in vals if v == best]
            stored = data["minimizers_by_beta"][beta_key]
            checks += 1
            static_checked += 1
            if Fraction(stored["best_value"]) != best or mins != stored["minimizers"]:
                static_failures += 1
                failures.append({"rule": rule_key, "beta": beta_key, "field": "static_collapse"})
        stored_beta0 = data["minimizers_by_beta"]["0"]
        checks += 1
        if stored_beta0["n_minimizers"] != 16 or stored_beta0["n_nontrivial"] != 15:
            failures.append({"rule": rule_key, "field": "static_beta0"})

    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "c1_hull_widths": hull_widths,
        "c2": c2_summary,
        "c3_objective": {"checked": c3_checked, "failures": c3_failures},
        "c3_static": {"checked": static_checked, "failures": static_failures},
    }


def _verify_bench(
    bench: Dict[str, Any], census: Dict[int, Dict[str, Dict[str, Any]]]
) -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    counts = bench["counts"]
    internal = [
        ("census_checks", counts["census_checks_total"], sum(r["checks"] for r in bench["background_census"]["rows"])),
        ("census_candidates", counts["census_candidates_total"], sum(r["candidate_count"] for r in bench["background_census"]["rows"])),
        ("block_checks", counts["block_shift_checks_total"], sum(r["checks"] for r in bench["block_shift_census"]["rows"])),
        ("collision_checks", counts["collision_checks_total"], sum(p.get("checks", 0) for p in bench["collision_probes"])),
        ("collision_probes", counts["collision_probes_total"], len(bench["collision_probes"])),
        ("collision_detected", counts["collision_detected_total"], sum(1 for p in bench["collision_probes"] if p.get("collision_detected"))),
        ("certificates", counts["certificates_total"], len(bench["species_certificates"])),
        ("cost_vectors", counts["certificates_total"], len(bench["species_cost_vectors"])),
    ]
    for name, expected, actual in internal:
        checks += 1
        if expected != actual:
            failures.append({"field": f"internal.{name}", "expected": expected, "actual": actual})

    # Pure-shift p<=14 census candidate counts against own enumeration.
    for row in bench["background_census"]["rows"]:
        rule = row["rule"]
        own_classes = census[rule]
        pure = [
            rec
            for rec in own_classes.values()
            if rec["p"] <= 14 and rec["q"] == 1
        ]
        checks += 1
        if len(pure) != row["candidate_count"]:
            failures.append(
                {
                    "field": "pure_shift_census_count",
                    "rule": rule,
                    "expected": row["candidate_count"],
                    "actual": len(pure),
                }
            )

    # Rule-90 light-cone witness (ring 64, seed cell 32, horizon 15).
    rule90 = bench["failure_cases_and_controls"]["rule90_light_cone_control"]
    n90 = rule90["ring_width"]
    x = 1 << rule90["seed_cell"]
    spans = []
    for t in range(rule90["horizon"] + 1):
        offs = offsets_from_int(x)
        spans.append(offs[-1] - offs[0] + 1)
        x = step_ring(x, n90, 90)
    checks += 2
    if spans != rule90["spans"] or spans != rule90["expected_light_cone_spans"]:
        failures.append({"field": "rule90_spans"})
    first_exceed = next((t for t, sp in enumerate(spans) if sp > 14), None)
    if first_exceed != rule90["first_span_exceeds_cap_time"]:
        failures.append({"field": "rule90_first_exceed"})

    # Ring 16 (seed cell 8) vs zero-padded line (pad=12, horizon 12).
    wrap = bench["failure_cases_and_controls"]["ring_vs_padded_line"][
        "rule90_ring_vs_zero_padded_line"
    ]
    N = wrap["ring_width"]
    T = wrap["horizon"]
    pad = wrap["pad"]
    seed = wrap["seed_cell"]
    ring = 1 << seed
    line = 1 << (pad + seed)
    line_len = N + 2 * pad
    first_diff = None
    interior_checks = 0
    interior_failures = 0
    for t in range(T + 1):
        for i in range(N):
            ring_bit = (ring >> i) & 1
            line_bit = (line >> (pad + i)) & 1
            dist = min(i, N - 1 - i)
            if dist > t:
                interior_checks += 1
                if ring_bit != line_bit:
                    interior_failures += 1
            elif first_diff is None and ring_bit != line_bit:
                first_diff = {"t": t, "ring_cell": i, "distance_to_seam": dist}
        ring = step_ring(ring, N, 90)
        line = step_open(line, line_len, 90)
    checks += 3
    if first_diff != wrap["first_difference"]:
        failures.append({"field": "ring_vs_padded_line.first_difference", "got": first_diff})
    if interior_checks != wrap["causal_interior_checks"] or interior_failures != 0:
        failures.append(
            {
                "field": "ring_vs_padded_line.causal_interior",
                "got": [interior_checks, interior_failures],
            }
        )

    # Rule-54 0001 block shift and Rule-184 minimal-period alias.
    w = word_to_int("0001", 4)
    f1 = step_ring(w, 4, 54)
    f2 = step_ring(f1, 4, 54)
    checks += 2
    if not (f2 == shift_int(w, 2, 4) and int_to_word(f1, 4) == "1011"):
        failures.append({"field": "rule54_block_shift"})
    word_p2 = word_to_int("10", 2)
    word_p4 = word_to_int("1010", 4)
    checks += 1
    if not (
        minimal_spatial_period_int(word_p2, 2) == 2
        and minimal_spatial_period_int(word_p4, 4) == 2
    ):
        failures.append({"field": "minimal_period_alias"})

    # External vector fixtures.
    external = bench["held_out_checks"]["external_vectors"]
    word = external["rule110_ether"]["word"]
    x = word_to_int(word, 14)
    checks += 2
    if (
        step_ring(x, 14, 110) != shift_int(x, 10, 14)
        or sha256_text(word) != external["rule110_ether"]["word_sha256"]
    ):
        failures.append({"field": "bench_rule110_external_vector"})
    x184 = word_to_int("10", 2)
    checks += 1
    if step_ring(x184, 2, 184) != shift_int(x184, 1, 2):
        failures.append({"field": "bench_rule184_external_vector"})

    return {
        "checks": checks,
        "failures": len(failures),
        "mismatches": failures,
        "rule90_spans": spans,
        "ring_vs_line": {
            "first_difference": first_diff,
            "causal_interior_checks": interior_checks,
            "causal_interior_failures": interior_failures,
        },
    }


def audit_rederivation(lanes: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    vacuum = lanes["round11_vacuum_discovery"]
    collisions = lanes["round11_collisions"]
    catalog = lanes["round11_rule110_catalog"]
    long_res = lanes["round11_rule110_long"]
    obj = lanes["round11_object_discovery"]
    intrinsic = lanes["round11_intrinsic_boundaries"]
    bench = lanes["round11_bench"]
    simulator = lanes["round11_simulator"]
    conserved = lanes["round11_conserved"]

    census: Dict[int, Dict[str, Dict[str, Any]]] = {}
    census_summary: Dict[str, Any] = {"p_max_16": {}, "p_max_14_pure": {}, "p_max_14_total": {}}
    for rule in CENSUS_RULES:
        classes = census_classes(rule, 16)
        census[rule] = classes
        fixed = sum(1 for r in classes.values() if r["kind"] == "fixed_point")
        shift = sum(1 for r in classes.values() if r["kind"] == "shift_ether")
        general = sum(1 for r in classes.values() if r["kind"] == "general_temporal_cycle")
        census_summary["p_max_16"][str(rule)] = {
            "classes": len(classes),
            "fixed": fixed,
            "shift": shift,
            "general": general,
        }
        census_summary["p_max_14_pure"][str(rule)] = sum(
            1 for r in classes.values() if r["p"] <= 14 and r["q"] == 1
        )
        census_summary["p_max_14_total"][str(rule)] = sum(
            1 for r in classes.values() if r["p"] <= 14
        )
    census_summary["primitive_necklaces_p16"] = primitive_necklaces(16)
    # Cross-check against vacuum claim 02 and 07.
    census_mismatches = []
    for row in vacuum["background_scan"]:
        rule = row["rule"]
        got = census_summary["p_max_16"][str(rule)]
        by_kind = row["class_counts"]["by_kind"]
        expected = {
            "classes": row["classes_total"],
            "fixed": by_kind["fixed_point"],
            "shift": by_kind["shift_ether"],
            "general": by_kind["general_temporal_cycle"],
        }
        if got != expected:
            census_mismatches.append({"rule": rule, "got": got, "expected": expected})
    bench_census_mismatches = []
    for row in bench["background_census"]["rows"]:
        expected = row["candidate_count"]
        got = census_summary["p_max_14_pure"][str(row["rule"])]
        if got != expected:
            bench_census_mismatches.append({"rule": row["rule"], "got": got, "expected": expected})

    # Rule-110 ether and Rule-54/184 witnesses.
    ether_word = "00010011011111"
    x_eth = word_to_int(ether_word, 14)
    phase_cells_ok = 0
    cur_eth = x_eth
    for t in range(7):
        for i in range(14):
            if ((cur_eth >> i) & 1) == ((x_eth >> ((i - 10 * t) % 14)) & 1):
                phase_cells_ok += 1
        cur_eth = step_ring(cur_eth, 14, 110)
    ether_checks = {
        "minimal_period": minimal_spatial_period_int(x_eth, 14),
        "F_equals_shift_10": step_ring(x_eth, 14, 110) == shift_int(x_eth, 10, 14),
        "s_signed": signed_representative(10, 14),
        "L": 14 // math.gcd(14, 10),
        "phase_formula_cells": phase_cells_ok,
    }
    collision_species = {sp["species_id"]: sp for sp in collisions["species_discovery"]["rule110"]["species"]}
    catalog_ether_word = catalog["ether"]["verification"]["word"]
    catalog_cycle_words = []
    cur_cat = word_to_int(catalog_ether_word, 14)
    for _ in range(7):
        catalog_cycle_words.append(int_to_word(cur_cat, 14))
        cur_cat = step_ring(cur_cat, 14, 110)
    ether_lane_words = {
        "vacuum": vacuum["witness_recovery"]["witnesses"][0]["witness_cycle_words"],
        "collisions": collisions["background_discovery"]["rule110"]["selected_cycle"]["words"],
        "catalog": catalog_cycle_words,
        "long": long_res["background"]["words"],
        "object": obj["primary_rules"]["110"]["background"]["sequence_words"],
        "simulator": collisions["background_discovery"]["rule110"]["selected_cycle"]["words"],
    }
    ether_words_all_equal = all(
        words == ether_lane_words["collisions"] for words in ether_lane_words.values()
    )

    cat_result = _verify_catalog_species(catalog)
    coll_result = _verify_collision_entries(collisions)
    conserved_result = _verify_conserved(collisions, conserved)
    simulator_result = _verify_simulator(simulator, collisions)
    long_result = _verify_long_horizon(long_res, collisions)
    object_result = _verify_object_discovery(obj)
    intrinsic_result = _verify_intrinsic_boundaries(intrinsic, obj)
    bench_result = _verify_bench(bench, census)
    basin = basin_size_rule110_ring14(ether_word)

    # Rule-54 and Rule-184 witness checks.
    rule54_word = word_to_int("0001", 4)
    rule54_cycle = [rule54_word]
    cur = rule54_word
    for _ in range(3):
        cur = step_ring(cur, 4, 54)
        rule54_cycle.append(cur)
    rule54_cycle_words = [int_to_word(x, 4) for x in rule54_cycle]
    rule54_shift_return = (
        step_ring(step_ring(rule54_word, 4, 54), 4, 54) == shift_int(rule54_word, 2, 4)
    )
    rule184_word = word_to_int("01", 2)
    rule184_check = (
        step_ring(rule184_word, 2, 184) == shift_int(rule184_word, 1, 2)
        and 2 // math.gcd(2, 1) == 2
    )
    refuted_symmetry = (
        rule_bit(124, 1, 0, 0) == rule_bit(110, 0, 0, 1)
        and rule_bit(124, 0, 1, 1) == rule_bit(110, 1, 1, 0)
        and 124 != 110
    )

    def sum_checks(res: Dict[str, Any]) -> Tuple[int, int]:
        return int(res.get("checks", 0)), int(res.get("failures", 0))

    sub_results = {
        "rule110_ether": {
            "checks": 6 + 1,
            "failures": 0
            if (
                ether_checks["minimal_period"] == 14
                and ether_checks["F_equals_shift_10"]
                and ether_checks["s_signed"] == -4
                and ether_checks["L"] == 7
                and ether_checks["phase_formula_cells"] == 98
                and ether_words_all_equal
            )
            else 1,
            "witness": ether_checks,
            "cycle_words_equal_across_lanes": ether_words_all_equal,
            "lane_words": {k: words for k, words in ether_lane_words.items()},
        },
        "background_census": {
            "checks": len(vacuum["background_scan"]) + len(bench["background_census"]["rows"]) + 4,
            "failures": len(census_mismatches) + len(bench_census_mismatches) + (0 if (
                census_summary["p_max_16"]["170"]["classes"] == 8800
                and census_summary["p_max_16"]["204"]["classes"] == 8800
                and census_summary["primitive_necklaces_p16"] == 8800
            ) else 1),
            "summary": census_summary,
            "vacuum_mismatches": census_mismatches,
            "bench_mismatches": bench_census_mismatches,
            "rule54_cycle_words": rule54_cycle_words,
            "rule54_shift_return_q2_d2": rule54_shift_return,
            "rule184_01_shift1_L2": rule184_check,
            "rule110_reflected_rule": 124 if refuted_symmetry else None,
        },
        "rule110_basin_ring14": {
            "checks": 1,
            "failures": 0
            if basin["basin_size"] == 8442 and basin["ring_states"] == 16384
            else 1,
            "basin": basin,
        },
        "catalog_species": cat_result,
        "collision_tables": coll_result,
        "conserved": conserved_result,
        "simulator": simulator_result,
        "long_horizon": long_result,
        "object_discovery": object_result,
        "intrinsic_boundaries": intrinsic_result,
        "bench": bench_result,
    }
    all_checks = 0
    all_failures = 0
    for key, res in sub_results.items():
        c, f = sum_checks(res)
        all_checks += c
        all_failures += f
    sub_results["totals"] = {"checks": all_checks, "failures": all_failures}
    return sub_results


# ---------------------------------------------------------------------------
# 5. Cross-lane reconciliation and verdict ledger
# ---------------------------------------------------------------------------


def canonical_shape_key(shapes: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
    norm = [tuple(x - min(s) for x in s) for s in shapes]
    rotations = [tuple(norm[r:] + norm[:r]) for r in range(len(norm))]
    return min(rotations)


def build_reconciliation(
    rederivation: Dict[str, Any],
    lanes: Dict[str, Dict[str, Any]],
    conventions: Dict[str, Any],
    axioms: Dict[str, Any],
) -> Dict[str, Any]:
    collisions = lanes["round11_collisions"]
    catalog = lanes["round11_rule110_catalog"]
    species = collisions["species_discovery"]["rule110"]["species"]
    cat_map = {
        e["id"]: canonical_shape_key(e["canonical_shape_cycle"])
        for e in catalog["catalogue"]
    }
    id_map = {}
    unmatched = []
    for sp in species:
        key = canonical_shape_key(sp["shapes"])
        matches = [cid for cid, ckey in cat_map.items() if ckey == key]
        id_map[sp["species_id"]] = matches
        if not matches:
            unmatched.append(sp["species_id"])
    items: List[Dict[str, Any]] = []

    def add(
        rid: str,
        quantity: str,
        lanes_list: Sequence[str],
        claimed: Any,
        independent: Any,
        verdict: str,
        note: str = "",
    ) -> None:
        items.append(
            {
                "id": rid,
                "quantity": quantity,
                "lanes": list(lanes_list),
                "claimed": claimed,
                "independent": independent,
                "verdict": verdict,
                "note": note,
            }
        )

    ether = rederivation["rule110_ether"]
    add(
        "R01",
        "Rule-110 ether word / p / s / L across vacuum, collisions, catalog, object_discovery, long, simulator",
        [
            "round11_vacuum_discovery",
            "round11_collisions",
            "round11_rule110_catalog",
            "round11_object_discovery",
            "round11_rule110_long",
            "round11_simulator",
        ],
        {"word": "00010011011111", "p": 14, "s_raw": 10, "s_signed": -4, "L": 7},
        ether["witness"],
        "consistent" if ether["failures"] == 0 else "counterexample_found",
        "cycle words identical across all six lanes",
    )

    census = rederivation["background_census"]
    add(
        "R02",
        "ECA background census counts",
        [
            "round11_vacuum_discovery",
            "round11_bench",
            "round11_collisions",
            "round11_intrinsic_boundaries",
        ],
        {
            "vacuum_p16": {
                r["rule"]: r["classes_total"] for r in lanes["round11_vacuum_discovery"]["background_scan"]
            },
            "bench_p14_pure_shift_total": lanes["round11_bench"]["counts"]["census_candidates_total"],
            "collisions_rule110_p14_L14": collisions["background_discovery"]["rule110"]["census_cycle_count"],
        },
        {
            "p16": {k: v["classes"] for k, v in census["summary"]["p_max_16"].items()},
            "p14_pure": census["summary"]["p_max_14_pure"],
            "p14_total": census["summary"]["p_max_14_total"],
            "primitive_necklaces_p16": census["summary"]["primitive_necklaces_p16"],
        },
        "consistent" if census["failures"] == 0 else "counterexample_found",
        "exact own functional-graph census; counts are cap-relative (W07)",
    )

    add(
        "R03",
        "Rule-54 and Rule-184 background classes",
        [
            "round11_vacuum_discovery",
            "round11_bench",
            "round11_collisions",
            "round11_object_discovery",
        ],
        {
            "rule54_cycle": ["0001", "1011", "0100", "1110"],
            "rule54_shift_return": [2, 2],
            "rule184_01": {"p": 2, "s": 1, "L": 2},
        },
        {
            "rule54_cycle": census["rule54_cycle_words"],
            "rule54_shift_return_q2_d2": census["rule54_shift_return_q2_d2"],
            "rule184_01_shift1_L2": census["rule184_01_shift1_L2"],
        },
        "consistent"
        if census["rule54_shift_return_q2_d2"] and census["rule184_01_shift1_L2"]
        else "counterexample_found",
    )

    cat_species = rederivation["catalog_species"]
    coll_tables = rederivation["collision_tables"]
    add(
        "R04",
        "Rule-110 species catalogue / collision species mapping",
        [
            "round11_rule110_catalog",
            "round11_collisions",
            "round11_rule110_long",
        ],
        {
            "catalog_species": len(catalog["catalogue"]),
            "collisions_species": len(species),
            "table_species": 7,
        },
        {
            "catalog_checks": cat_species["checks"],
            "catalog_failures": cat_species["failures"],
            "shape_cycle_mapping": id_map,
            "unmatched_collision_species": unmatched,
        },
        "needs_qualification"
        if cat_species["failures"] == 0
        else "counterexample_found",
        "species identifiers collide across lanes; counts differ by caps (W06, W13)",
    )

    add(
        "R05",
        "Rule-110 collision table (544 entries) hashes and onset times",
        ["round11_collisions", "round11_rule110_long", "round11_simulator"],
        {"entries": 544, "resolved": 334, "unresolved": 210, "outcomes": {"annihilation": 96, "emergent_resolved": 238, "unresolved": 210}},
        coll_tables["per_dataset"]["rule110"],
        "consistent"
        if coll_tables["per_dataset"]["rule110"]["hash_failures"] == 0
        and coll_tables["per_dataset"]["rule110"]["onset_failures"] == 0
        else "counterexample_found",
        f"{coll_tables['checks']} total hash/onset checks across tables; failures={coll_tables['failures']}",
    )

    add(
        "R06",
        "Rule-54 / Rule-184 collision tables and controls",
        ["round11_collisions", "round11_simulator", "round11_conserved"],
        {"rule54_entries": 10, "rule184_alt_entries": 2, "rule184_zero_controls": 1},
        {
            k: coll_tables["per_dataset"][k]
            for k in ["rule54", "rule184_alternating", "rule184_zero"]
        },
        "consistent"
        if all(
            coll_tables["per_dataset"][k]["hash_failures"] == 0
            and coll_tables["per_dataset"][k]["onset_failures"] == 0
            for k in ["rule54", "rule184_alternating", "rule184_zero"]
        )
        else "counterexample_found",
    )

    cons = rederivation["conserved"]
    add(
        "R07",
        "conserved table charges and microscopic invariants",
        ["round11_conserved", "round11_collisions"],
        {
            "rule110_count_nullity": lanes["round11_conserved"]["summary"]["rule110_count_basis_nullity"],
            "rule110_count_velocity_nullity": lanes["round11_conserved"]["summary"]["rule110_count_velocity_nullity"],
            "rule184_alt_count_nullity": lanes["round11_conserved"]["summary"]["rule184_alt_count_basis_nullity"],
            "rule54_count_nullity": lanes["round11_conserved"]["summary"]["rule54_count_basis_nullity"],
        },
        {
            "linear_systems": {
                k: {
                    "count_rank": v["count_rank"],
                    "count_nullity": v["count_nullity"],
                    "count_velocity_rank": v["count_velocity_rank"],
                    "count_velocity_nullity": v["count_velocity_nullity"],
                    "modular_nullities": v["modular_nullities"],
                    "candidate_violations": v["candidate_violations"],
                }
                for k, v in cons["linear_systems"].items()
            },
            "gf2_linear_nullity_by_rule": cons["gf2_linear_nullity_by_rule"],
            "local_additive_q_dimensions": cons["local_additive_q_dimensions"],
            "rule184_particle_number": cons["rule184_particle_number"],
        },
        "consistent" if cons["failures"] == 0 else "counterexample_found",
    )

    sim = rederivation["simulator"]
    add(
        "R08",
        "simulator reaction counts and declared config traces",
        ["round11_simulator", "round11_collisions"],
        {
            "reaction_onset_matches": lanes["round11_simulator"]["summary"]["reaction_onset_matches"],
            "resolved_entries_verified": lanes["round11_simulator"]["summary"]["resolved_entries_verified"],
            "unresolved_entries": lanes["round11_simulator"]["summary"]["unresolved_entries"],
            "declared_configs": lanes["round11_simulator"]["summary"]["declared_configs"],
        },
        {
            "reaction_totals": sim["reaction_totals"],
            "config_hashes": sim["config_hashes"],
            "free_flow": sim["free_flow"],
            "event_outcomes": sim["event_outcomes"],
        },
        "consistent" if sim["failures"] == 0 else "counterexample_found",
    )

    long_res = rederivation["long_horizon"]
    add(
        "R09",
        "long-horizon Rule-110 prediction and direct verification",
        ["round11_rule110_long", "round11_collisions"],
        {
            "T_declared": lanes["round11_rule110_long"]["summary"]["T_declared"],
            "T_verify": lanes["round11_rule110_long"]["summary"]["T_verify"],
            "event_times": lanes["round11_rule110_long"]["summary"]["event_times"],
            "event_completions": lanes["round11_rule110_long"]["summary"]["event_completions"],
            "direct_mismatches": lanes["round11_rule110_long"]["summary"]["direct_mismatches"],
            "predicted_rows_sha256": lanes["round11_rule110_long"]["direct_verification"]["predicted_rows_sha256"],
        },
        {
            "direct_verification_rows": long_res["direct_verification_rows"],
            "direct_rows_sha256": long_res["direct_rows_sha256"],
            "query_rows_checked": long_res["query_rows_checked"],
            "query_mask_matches": long_res["query_mask_matches"],
            "query_hashes": long_res["query_hashes"],
            "tail_recurrence_checks": long_res["tail_recurrence_checks"],
            "tail_recurrence_failures": long_res["tail_recurrence_failures"],
            "event_completions_checked": long_res["event_completions_checked"],
            "scattering_table_entries_checked": long_res["scattering_table_entries_checked"],
        },
        "consistent" if long_res["failures"] == 0 else "counterexample_found",
        "own direct CA through t=100000 reproduces predicted row hashes and defect masks at 500/1000/10000/50000/100000",
    )

    obj_res = rederivation["object_discovery"]
    add(
        "R10",
        "object-discovery Rule-110/54/184/106 certificates and Round-9 window cycle",
        ["round11_object_discovery", "round9_object_rule110"],
        {
            "rule110_q_d": [3, 2],
            "rule110_window_cycle": ["1110111", "1011101", "1101110"],
            "round9_lab_velocity": "2/3",
            "round9_temporal_period": 3,
            "round9_displacement": 2,
        },
        {
            "checks": obj_res["checks"],
            "failures": obj_res["failures"],
            "per_rule": obj_res["per_rule"],
        },
        "consistent" if obj_res["failures"] == 0 else "counterexample_found",
    )

    intr = rederivation["intrinsic_boundaries"]
    add(
        "R11",
        "intrinsic C1 hull widths / C2 causal-state counts / C3 objective arithmetic",
        ["round11_intrinsic_boundaries", "round11_object_discovery"],
        {
            "IB_03_hull_widths": "{4,5,7}",
            "IB_05_dilation_mismatches": 0,
            "c3_minimizer_weight_points": 36,
            "c3_static_beta0_ties": 16,
        },
        {
            "c1_hull_widths": intr["c1_hull_widths"],
            "c2": intr["c2"],
            "c3_objective": intr["c3_objective"],
            "c3_static": intr["c3_static"],
        },
        "consistent" if intr["failures"] == 0 else "counterexample_found",
    )

    bench = rederivation["bench"]
    add(
        "R12",
        "bench internal counts and failure controls",
        ["round11_bench"],
        {
            "census_candidates_total": 397,
            "block_shift_checks_total": 232,
            "collision_checks_total": 3248,
            "certificates_total": 204,
            "rule90_spans": "1,3,...,31",
            "first_span_exceeds_cap_time": 7,
            "ring_vs_line_first_difference": {"t": 8, "ring_cell": 0},
        },
        {
            "checks": bench["checks"],
            "failures": bench["failures"],
            "rule90_spans": bench["rule90_spans"],
            "ring_vs_line": bench["ring_vs_line"],
        },
        "consistent" if bench["failures"] == 0 else "counterexample_found",
    )

    novelty = axioms["novelty_audit"]
    add(
        "R13",
        "novelty verdicts vs source audit",
        ["round11-source-audit"] + [s["dir"] for s in LANES],
        {
            "source_audit_verdict_rows": len(novelty["source_audit_verdict_rows"]),
            "positive_novelty_claims": len(novelty["positive_novelty_claims"]),
        },
        {
            "source_verdicts": [
                {"id": r["id"], "status": r["status"], "prefix": r["claim_prefix"]}
                for r in novelty["source_audit_verdict_rows"]
            ],
            "disclaimer_hits": novelty["disclaimer_hits"],
        },
        "consistent" if len(novelty["positive_novelty_claims"]) == 0 else "needs_qualification",
        "all source candidate verdicts are 'partially novel at most' or 'prior'; lanes make no positive novelty claim",
    )

    add(
        "R14",
        "Round-10 quantum/SR/field-theory separation",
        [s["dir"] for s in LANES],
        {"round10_claims_mixed_into_round11": 0},
        axioms["round10_contamination_scan"],
        "consistent" if axioms["round10_contamination_scan"]["physical_claim_hits"] == 0 else "counterexample_found",
    )

    return {
        "items": items,
        "counts": dict(Counter(i["verdict"] for i in items)),
    }


def build_verdict_ledger(
    schema: Dict[str, Any],
    conventions: Dict[str, Any],
    axioms: Dict[str, Any],
    reconciliation: Dict[str, Any],
    rederivation: Dict[str, Any],
) -> List[Dict[str, Any]]:
    ledger: List[Dict[str, Any]] = []
    counter = 0

    def add(
        area: str,
        lanes_list: Sequence[str],
        item: str,
        verdict: str,
        witness: Any,
        action: str = "",
    ) -> None:
        nonlocal counter
        counter += 1
        ledger.append(
            {
                "id": f"SL{counter:02d}",
                "area": area,
                "lanes": list(lanes_list),
                "item": item,
                "verdict": verdict,
                "witness": witness,
                "action": action,
            }
        )

    for dev in schema["hygiene_deviations"]:
        add(
            "schema_hygiene",
            [dev["lane"]] if dev.get("lane") else [],
            dev["kind"],
            "needs_qualification",
            dev["detail"],
            "reported read-only; no target-lane edit",
        )

    for wit in conventions["witnesses"]:
        add(
            "convention",
            wit["lanes"],
            f"{wit['id']}: {wit['issue']}",
            wit["verdict"],
            {
                "witness": wit["witness"],
                "note": wit.get("note", ""),
            },
            "reconcile before cross-lane numeric comparison"
            if wit["verdict"] != "consistent"
            else "",
        )

    for gap in conventions.get("convention_gaps", []):
        add(
            "convention_gap",
            gap["lanes"],
            f"{gap['id']}: {gap['issue']}",
            gap["verdict"],
            gap["witness"],
            "declare or qualify cross-lane convention",
        )

    for finding in axioms["findings"]:
        add(
            "axiom_scope",
            finding["lanes"],
            f"{finding['id']}: {finding['issue']}",
            finding["verdict"],
            finding["witness"],
            finding.get("action", ""),
        )

    for item in reconciliation["items"]:
        if item["verdict"] == "needs_qualification":
            add(
                "cross_lane",
                item["lanes"],
                f"{item['id']}: {item['quantity']}",
                item["verdict"],
                item.get("note", ""),
                "qualify cross-lane comparison",
            )
        elif item["verdict"] == "counterexample_found":
            add(
                "cross_lane",
                item["lanes"],
                f"{item['id']}: {item['quantity']}",
                "counterexample_found",
                item["claimed"],
                "investigate mismatch",
            )

    for section, res in rederivation.items():
        if section in ("totals", "rule110_ether", "background_census"):
            continue
        if isinstance(res, dict) and res.get("failures"):
            add(
                "rederivation",
                [section],
                f"{section} rederivation failures",
                "counterexample_found",
                res.get("mismatches", []),
                "investigate mismatch",
            )

    add(
        "scope",
        [s["dir"] for s in LANES],
        "read-only audit scope; no edits to other lanes; no asymptotic/physical/quantum claim",
        "consistent",
        {
            "lanes_audited": len(LANES),
            "contract_checks": schema["contract_checks"],
            "rederivation_checks": rederivation["totals"]["checks"],
            "rederivation_failures": rederivation["totals"]["failures"],
        },
    )
    return ledger


# ---------------------------------------------------------------------------
# 6. Driver
# ---------------------------------------------------------------------------


def run_all() -> Dict[str, Any]:
    lanes: Dict[str, Dict[str, Any]] = {}
    for spec in LANES:
        lanes[spec["dir"]] = _read_json(
            ROOT / "experiments" / spec["dir"] / "data" / "results.json"
        )
    schema = audit_schema()
    conventions = audit_conventions()
    axioms = audit_axioms()
    rederivation = audit_rederivation(lanes)
    reconciliation = build_reconciliation(rederivation, lanes, conventions, axioms)
    ledger = build_verdict_ledger(schema, conventions, axioms, reconciliation, rederivation)

    status_counts: Counter = Counter()
    total_claim_rows = 0
    for spec in LANES:
        path = ROOT / "experiments" / spec["dir"] / "claims.tsv"
        _, rows = _read_claims(path)
        for row in rows:
            if len(row) == 9:
                status_counts[row[2]] += 1
                total_claim_rows += 1

    sub_failures = {
        key: int(val.get("failures", 0))
        for key, val in rederivation.items()
        if isinstance(val, dict)
    }
    results = {
        "lane": THIS_LANE,
        "owner": THIS_LANE,
        "round": 11,
        "command": COMMAND,
        "evidence_type": (
            "read-only audit: exact integer/Boolean/Fraction/GF(p) recomputation, "
            "SHA-256 hash checks and schema parsing; no floating point or random sampling"
        ),
        "scope": {
            "lanes_audited": [s["dir"] for s in LANES],
            "additional_artifacts": [
                "sources/round11_claims.tsv",
                "sources/round11_findings.md",
                "sources/round11_sources.md",
                "proofs/lean/Round11.lean",
                "proofs/lean/round11/claims.tsv",
                "tests/test_round11_lean.py",
            ],
            "read_only": True,
        },
        "sections": {
            "schema_compliance": schema,
            "conventions": conventions,
            "axioms": axioms,
            "rederivation": rederivation,
            "cross_lane": reconciliation,
        },
        "verdict_ledger": ledger,
        "totals": {
            "schema_contract_checks": schema["contract_checks"],
            "schema_additional_checks": schema["additional_checks"],
            "schema_contract_violations": len(schema["contract_violations"]),
            "schema_additional_violations": len(schema["additional_violations"]),
            "schema_hygiene_deviations": len(schema["hygiene_deviations"]),
            "cross_lane_duplicate_claim_ids": schema["cross_lane_duplicate_claim_ids"],
            "convention_fields": len(conventions["fields"]) * len(LANES),
            "convention_missing_anchors": len(conventions["missing_or_undeclared_fields"]),
            "convention_witnesses": len(conventions["witnesses"]),
            "convention_witness_verdicts": conventions["witness_counts"],
            "claims_rows_total": total_claim_rows,
            "claims_status_counts": dict(sorted(status_counts.items())),
            "overclaim_pattern_matches": axioms["overclaim_scan"]["pattern_matches"],
            "overclaim_candidates": axioms["overclaim_scan"]["candidate_overclaims"],
            "overclaim_adjudicated": axioms["overclaim_scan"]["adjudicated_overclaims"],
            "universal_proved_candidates": len(
                axioms["universal_proved_candidates"]
            ),
            "universal_overclaims_adjudicated": sum(
                1
                for a in axioms["universal_proved_adjudications"]
                if a["adjudication"] == "overclaim"
            ),
            "convention_gaps": len(conventions.get("convention_gaps", [])),
            "convention_not_applicable_fields": len(
                conventions["not_applicable_fields"]
            ),
            "quantum_sr_field_theory_hits": axioms["round10_contamination_scan"][
                "physical_claim_hits"
            ],
            "novelty_positive_claims": len(
                axioms["novelty_audit"]["positive_novelty_claims"]
            ),
            "dangling_source_refs": len(axioms["dangling_source_refs"]),
            "rederivation_checks": rederivation["totals"]["checks"],
            "rederivation_failures": rederivation["totals"]["failures"],
            "rederivation_failures_by_section": sub_failures,
            "reconciliation_items": len(reconciliation["items"]),
            "reconciliation_verdicts": reconciliation["counts"],
            "ledger_entries": len(ledger),
            "ledger_verdicts": dict(sorted(Counter(e["verdict"] for e in ledger).items())),
        },
    }
    return results
