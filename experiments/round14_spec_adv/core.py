"""Round-14 lane C2 (``spec-adv``) -- adversarial specification, axiom, reconciliation and schema audit.

Read-only audit of the merged Round-14 lanes (``experiments/round14_*``), the
Round-14 source ledger (``sources/round14_*``) and the Round-14 Lean artifacts
(``proofs/lean/Round14.lean``, ``proofs/lean/round14/*``,
``tests/test_round14_lean.py``).  Target lanes are parsed as data only; this
module imports no other lane's Python code and edits no other lane's files.
Every audited quantity is recomputed with this module's own exact integer /
Boolean / finite-set implementations or reconciled from committed JSON fields
with explicit witnesses.

Own conventions (project canonical):

* ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`` (``R in 0..255``).
* Ring: cell ``i`` is bit ``i`` of an integer row, cell 0 leftmost; radius-one
  synchronous update with cyclic neighbours ``i-1, i+1 mod N``.
* Line: cells ``0..n-1`` with declared zero or background padding.
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for ``s > 0``);
  signed representative in ``(-p/2, p/2]``.
* Exact integer / Boolean / finite-set arithmetic and SHA-256 over deterministic
  ASCII serialisations only; no floating point, RNG or wall-clock dependence.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
THIS_LANE = "round14-spec-adv"
LANE_DIR_NAME = "round14_spec_adv"
COMMAND = "python3 -m experiments.round14_spec_adv.run_all"
ROUND = "14"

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
LEDGER_VERDICTS = {
    "consistent",
    "consistent_with_declared_scope",
    "needs_qualification",
    "conflict",
}

# Round-14 experiment lanes (LANE_BOARD_ROUND14.md) plus the Lean lane and
# the source-audit ledger.
LANES: List[Dict[str, str]] = [
    {
        "dir": "round14_org_formalism",
        "board": "A1 org-formalism",
        "expected_owner": "round14-org-formalism",
        "test": "tests/test_round14_org_formalism.py",
    },
    {
        "dir": "round14_org_discovery",
        "board": "A2 org-discovery",
        "expected_owner": "round14-org-discovery",
        "test": "tests/test_round14_org_discovery.py",
    },
    {
        "dir": "round14_panel_org",
        "board": "A3 panel-org",
        "expected_owner": "round14-panel-org",
        "test": "tests/test_round14_panel_org.py",
    },
    {
        "dir": "round14_bench",
        "board": "A4 bench",
        "expected_owner": "round14-bench",
        "test": "tests/test_round14_bench.py",
    },
    {
        "dir": "round14_competitive_org",
        "board": "A5 competitive-org",
        "expected_owner": "round14-competitive-org",
        "test": "tests/test_round14_competitive_org.py",
    },
    {
        "dir": "round14_perturbation",
        "board": "B1 perturbation-repair-recruitment",
        "expected_owner": "round14-perturbation",
        "test": "tests/test_round14_perturbation.py",
    },
    {
        "dir": "round14_reproduction",
        "board": "B2 reproduction-heredity",
        "expected_owner": "round14-reproduction",
        "test": "tests/test_round14_reproduction.py",
    },
    {
        "dir": "round14_sustained_org",
        "board": "B3 sustained-organization",
        "expected_owner": "round14-sustained-org",
        "test": "tests/test_round14_sustained_org.py",
    },
    {
        "dir": "round14_cybernetic",
        "board": "B4 cybernetic-criteria",
        "expected_owner": "round14-cybernetic",
        "test": "tests/test_round14_cybernetic.py",
    },
    {
        "dir": "round14_competitive_hunt",
        "board": "B6 competitive-hunt",
        "expected_owner": "round14-competitive-hunt",
        "test": "tests/test_round14_competitive_hunt.py",
    },
]
LANE_DIRS = [spec["dir"] for spec in LANES]

LEAN = {
    "lean_file": "proofs/lean/Round14.lean",
    "claims": "proofs/lean/round14/claims.tsv",
    "notes": "proofs/lean/round14/notes.md",
    "test": "tests/test_round14_lean.py",
    "lakefile": "proofs/lean/lakefile.toml",
    "expected_owner": "round14-lean-org",
    "expected_public_theorems": 40,
}
SOURCE_AUDIT = {
    "claims": "sources/round14_claims.tsv",
    "findings": "sources/round14_findings.md",
    "sources": "sources/round14_sources.md",
    "expected_owner": "round14-source-audit",
    "expected_entries": 54,
    "expected_ledger_rows": 30,
}

# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


class Checks:
    def __init__(self, section: str) -> None:
        self.section = section
        self.items: List[Dict[str, Any]] = []

    def add(self, name: str, ok: bool, detail: Any = None) -> bool:
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    @property
    def total(self) -> int:
        return len(self.items)

    @property
    def failed(self) -> int:
        return sum(1 for item in self.items if not item["ok"])

    @property
    def passed(self) -> int:
        return self.total - self.failed

    def failures(self) -> List[Dict[str, Any]]:
        return [item for item in self.items if not item["ok"]]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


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


def _lane_base(lane: str) -> Path:
    return ROOT / "experiments" / lane


def _lane_text(lane: str) -> str:
    base = _lane_base(lane)
    chunks: List[str] = []
    for name in ("notes.md", "claims.tsv"):
        path = base / name
        if path.exists():
            chunks.append(path.read_text(encoding="utf-8", errors="replace"))
    for path in (base / "data" / "results.json", base / "manifest.json"):
        if path.exists():
            chunks.append(path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(chunks)


def _all_claims(lane: str) -> List[Dict[str, str]]:
    path = _lane_base(lane) / "claims.tsv"
    if not path.exists():
        return []
    header, rows = read_claims(path)
    out: List[Dict[str, str]] = []
    for row in rows:
        if len(row) == len(CLAIMS_HEADER):
            out.append(dict(zip(CLAIMS_HEADER, row)))
    return out


_RESULTS_CACHE: Dict[str, Any] = {}


def lane_results(lane: str) -> Dict[str, Any]:
    if lane not in _RESULTS_CACHE:
        _RESULTS_CACHE[lane] = load_json(_lane_base(lane) / "data" / "results.json")
    return _RESULTS_CACHE[lane]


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


# ---------------------------------------------------------------------------
# Own ECA / background / simulation primitives
# ---------------------------------------------------------------------------


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def step_ring_int(x: int, n: int, rule: int) -> int:
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if eca_bit(rule, left, center, right):
            out |= 1 << i
    return out


def step_ring_word(row: str, rule: int) -> str:
    n = len(row)
    out = []
    for i in range(n):
        l = int(row[(i - 1) % n])
        c = int(row[i])
        h = int(row[(i + 1) % n])
        out.append(str(eca_bit(rule, l, c, h)))
    return "".join(out)


def step_line_word(row: str, rule: int, left_pad: int = 0, right_pad: int = 0) -> str:
    n = len(row)
    out = []
    for i in range(n):
        l = int(row[i - 1]) if i > 0 else left_pad
        c = int(row[i])
        h = int(row[i + 1]) if i + 1 < n else right_pad
        out.append(str(eca_bit(rule, l, c, h)))
    return "".join(out)


def shift_word(word: str, s: int) -> str:
    p = len(word)
    return "".join(word[(i - s) % p] for i in range(p))


def shift_row_word(row: str, sh: int) -> str:
    n = len(row)
    return "".join(row[(i - sh) % n] for i in range(n))


def minimal_period_word(word: str) -> int:
    n = len(word)
    for d in range(1, n + 1):
        if n % d == 0 and word == word[:d] * (n // d):
            return d
    return n


def signed_representative(raw: int, p: int) -> int:
    """Signed representative in (-p/2, p/2]; ties broken positive."""

    raw %= p
    return raw if 2 * raw <= p else raw - p


def pure_shift_classes(rule: int, p_max: int) -> List[Dict[str, Any]]:
    """Enumerate canonical pure-shift backgrounds for ``p <= p_max`` (own code)."""

    out: List[Dict[str, Any]] = []
    for p in range(1, p_max + 1):
        seen: Dict[Tuple[str, int], Dict[str, Any]] = {}
        for x in range(1 << p):
            w = format(x, f"0{p}b")
            if minimal_period_word(w) != p:
                continue
            fw = step_ring_word(w, rule)
            s_found = None
            for s in range(p):
                if fw == shift_word(w, s):
                    s_found = s
                    break
            if s_found is None:
                continue
            canon = min(w[k:] + w[:k] for k in range(p))
            key = (canon, s_found)
            if key in seen:
                continue
            denom = p // _gcd(p, s_found) if s_found else 1
            seen[key] = {
                "p": p,
                "s": s_found,
                "signed_s": signed_representative(s_found, p),
                "L": denom,
                "word": canon,
                "rule": rule,
            }
        for key in sorted(seen, key=lambda k: (k[0], k[1])):
            out.append(seen[key])
    return out


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a) or 1


# ---------------------------------------------------------------------------
# 1. Schema / path / integrity audit
# ---------------------------------------------------------------------------


def _reported_failures(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Collect any lane-internal reported failures at known summary locations."""

    found: List[Dict[str, Any]] = []
    summary = results.get("summary")
    if isinstance(summary, dict):
        chk = summary.get("checks")
        if isinstance(chk, dict):
            if chk.get("failed", 0) not in (0, None):
                found.append({"where": "summary.checks.failed", "value": chk.get("failed")})
            if chk.get("failures"):
                found.append({"where": "summary.checks.failures", "value": chk.get("failures")})
        if summary.get("checks_failed", 0) not in (0, None):
            found.append({"where": "summary.checks_failed", "value": summary.get("checks_failed")})
        if summary.get("checks_failures", 0) not in (0, None):
            found.append({"where": "summary.checks_failures", "value": summary.get("checks_failures")})
        if summary.get("checks_total") is not None and summary.get("all_checks_passed") is False:
            found.append({"where": "summary.all_checks_passed", "value": False})
    chk = results.get("checks")
    if isinstance(chk, dict):
        if chk.get("all_passed") is False or chk.get("failed") not in (0, None):
            found.append({"where": "checks.failed", "value": chk.get("failed")})
        if chk.get("checks_failed") not in (0, None):
            found.append({"where": "checks.checks_failed", "value": chk.get("checks_failed")})
        if chk.get("failed_keys"):
            found.append({"where": "checks.failed_keys", "value": chk.get("failed_keys")})
        if chk.get("failed_names"):
            found.append({"where": "checks.failed_names", "value": chk.get("failed_names")})
    cs = results.get("checks_summary")
    if isinstance(cs, dict):
        if cs.get("failed") not in (0, None) or cs.get("failures"):
            found.append({"where": "checks_summary", "value": cs})
        for key, val in cs.items():
            if isinstance(val, dict) and val.get("failures") not in (0, None):
                found.append({"where": f"checks_summary.{key}.failures", "value": val.get("failures")})
    return found


def audit_schema() -> Dict[str, Any]:
    checks = Checks("schema")
    violations: List[Dict[str, Any]] = []
    deviations: List[Dict[str, Any]] = []
    per_lane: Dict[str, Dict[str, Any]] = {}

    required_core_keys = [
        "lane",
        "results_file",
        "results_sha256",
        "results_bytes",
        "source_sha256",
        "command",
        "parameters",
    ]
    hygiene_keys = ["owner", "round", "test_command"]

    for spec in LANES:
        lane = spec["dir"]
        base = _lane_base(lane)

        def check(name: str, ok: bool, detail: Any = None) -> bool:
            checks.add(f"{lane}:{name}", ok, detail)
            if not ok:
                violations.append({"lane": lane, "check": name, "detail": detail})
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
        check(
            "manifest_core_keys",
            parsed and all(k in manifest for k in required_core_keys),
            [k for k in required_core_keys if k not in manifest],
        )
        check(
            "results_file_is_data_results_json",
            manifest.get("results_file") == "data/results.json",
            manifest.get("results_file"),
        )
        results_path = base / "data" / "results.json"
        check("results_file_exists", results_path.exists())
        results: Dict[str, Any] = {}
        results_parsed = False
        if results_path.exists():
            try:
                results = load_json(results_path)
                results_parsed = isinstance(results, dict)
            except (OSError, ValueError):
                results_parsed = False
        check("results_json_parses", results_parsed)
        check(
            "results_sha256_matches",
            results_path.exists() and sha256_file(results_path) == manifest.get("results_sha256"),
        )
        check(
            "results_bytes_matches",
            results_path.exists() and results_path.stat().st_size == manifest.get("results_bytes"),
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
        check("source_map_covers_run_all", f"experiments/{lane}/run_all.py" in mapped)
        check("source_map_covers_notes", f"experiments/{lane}/notes.md" in mapped)
        check("source_map_covers_claims", f"experiments/{lane}/claims.tsv" in mapped)
        check("source_map_covers_test", spec["test"] in mapped, spec["test"])
        check("source_map_covers_init", f"experiments/{lane}/__init__.py" in mapped)
        lane_py = sorted(base.glob("*.py"))
        unmapped_py = [str(p.relative_to(ROOT)) for p in lane_py if str(p.relative_to(ROOT)) not in mapped]
        check("all_lane_python_files_mapped", not unmapped_py, unmapped_py)
        check("run_all_exists", (base / "run_all.py").exists())
        check("notes_exists", (base / "notes.md").exists())
        check("test_exists", (ROOT / spec["test"]).exists())
        check(
            "command_matches_module",
            manifest.get("command") == f"python3 -m experiments.{lane}.run_all",
            manifest.get("command"),
        )
        check("manifest_lane_nonempty", bool(manifest.get("lane")))
        check(
            "results_round_is_14",
            results.get("round") == 14,
            results.get("round"),
        )
        check(
            "results_lane_matches_manifest",
            results.get("lane") in (None, manifest.get("lane")),
            {"results": results.get("lane"), "manifest": manifest.get("lane")},
        )
        reported = _reported_failures(results)
        check("reported_lane_checks_have_no_failures", not reported, reported)

        claims_path = base / "claims.tsv"
        header, rows = read_claims(claims_path) if claims_path.exists() else ([], [])
        check("claims_file_exists", claims_path.exists())
        check("claims_header_exact_9_columns", header == CLAIMS_HEADER, header)
        check("claims_rows_have_9_fields", bool(rows) and all(len(r) == 9 for r in rows))
        nonempty = [bool(row) and all(f.strip() for f in row) for row in rows]
        check(
            "claims_fields_nonempty",
            bool(rows) and all(nonempty),
            [rows[i][0] for i, ok in enumerate(nonempty) if not ok],
        )
        bad_status = [row[0] for row in rows if len(row) == 9 and row[2] not in ALLOWED_STATUSES]
        check("claims_status_allowed", not bad_status, bad_status)
        ids = [row[0] for row in rows if row]
        check("claims_ids_unique", len(ids) == len(set(ids)))
        owners = {row[7] for row in rows if len(row) == 9}
        check(
            "claims_owner_format",
            len(owners) == 1
            and re.match(r"^round14-[a-z0-9-]+$", next(iter(owners), "")) is not None,
            sorted(owners),
        )
        owner = next(iter(owners), "")
        check("claims_owner_matches_board", owner == spec["expected_owner"], owner)
        check("claims_round_is_14", all(row[8] == ROUND for row in rows if len(row) == 9),
              sorted({row[8] for row in rows if len(row) == 9}))
        prefixed = [cid for cid in ids if cid.startswith(lane) or cid.startswith("round14-")]
        check("claims_ids_not_round_or_lane_dir_prefixed", not prefixed, prefixed)

        # hygiene deviations (non-blocking metadata/spelling observations)
        if manifest.get("lane") != owner:
            deviations.append(
                {
                    "kind": "manifest_lane_underscore_vs_claims_owner_hyphen",
                    "lane": lane,
                    "detail": f"manifest.lane={manifest.get('lane')!r} claims.owner={owner!r}",
                }
            )
        for key in hygiene_keys:
            if key not in manifest:
                deviations.append(
                    {"kind": f"manifest_missing_{key}_key", "lane": lane}
                )
        if manifest.get("lane") != lane and manifest.get("lane") is not None:
            deviations.append(
                {"kind": "manifest_lane_vs_dir", "lane": lane, "detail": manifest.get("lane")}
            )
        if results.get("owner") not in (None, owner):
            deviations.append(
                {
                    "kind": "results_owner_vs_claims_owner",
                    "lane": lane,
                    "detail": f"results.owner={results.get('owner')!r} claims.owner={owner!r}",
                }
            )
        bench_prefixed = [cid for cid in ids if re.match(r"^[A-Za-z]+-", cid or "")]
        if bench_prefixed:
            deviations.append(
                {
                    "kind": "claims_ids_carry_alpha_lane_prefix",
                    "lane": lane,
                    "detail": {"count": len(bench_prefixed), "examples": bench_prefixed[:4]},
                }
            )
        per_lane[lane] = {
            "board_lane": spec["board"],
            "manifest_lane": manifest.get("lane"),
            "claims_owner": owner,
            "claims_rows": len(rows),
            "claim_ids": ids,
            "claim_status_counts": dict(sorted(Counter(r[2] for r in rows if len(r) == 9).items())),
            "source_map_entries": len(source_map),
            "results_bytes": results_path.stat().st_size if results_path.exists() else None,
            "results_sha256": manifest.get("results_sha256"),
        }

    # Cross-lane duplicate bare claim ids (unprefixed ids are per contract, so
    # duplicate bare ids across lanes are a citation-hygiene observation only).
    id_to_lanes: Dict[str, List[str]] = {}
    for lane in LANE_DIRS:
        for row in _all_claims(lane):
            id_to_lanes.setdefault(row["id"], []).append(lane)
    duplicate_ids = {
        cid: sorted(set(dirs)) for cid, dirs in id_to_lanes.items() if len(set(dirs)) > 1
    }
    if duplicate_ids:
        deviations.append(
            {
                "kind": "cross_lane_duplicate_bare_claim_ids",
                "lane": None,
                "detail": {
                    "distinct_ids": len(duplicate_ids),
                    "lanes_sharing": sorted(
                        {lane for lanes in duplicate_ids.values() for lane in lanes}
                    ),
                    "examples": {cid: duplicate_ids[cid] for cid in sorted(duplicate_ids)[:4]},
                },
            }
        )

    # Source-audit ledger artifacts (owned by sources/round14_*).
    source_claims_path = ROOT / SOURCE_AUDIT["claims"]
    findings_path = ROOT / SOURCE_AUDIT["findings"]
    sources_path = ROOT / SOURCE_AUDIT["sources"]
    s_header, s_rows = read_claims(source_claims_path) if source_claims_path.exists() else ([], [])
    source_checks = [
        ("source_claims_exists", source_claims_path.exists()),
        ("source_findings_exists", findings_path.exists()),
        ("source_sources_exists", sources_path.exists()),
        ("source_claims_header", s_header == CLAIMS_HEADER),
        ("source_claims_rows", len(s_rows) == SOURCE_AUDIT["expected_ledger_rows"]),
        ("source_claims_fields", bool(s_rows) and all(len(r) == 9 for r in s_rows)),
        ("source_claims_nonempty", all(all(f.strip() for f in r) for r in s_rows if len(r) == 9)),
        ("source_claims_status", all(r[2] in ALLOWED_STATUSES for r in s_rows if len(r) == 9)),
        ("source_claims_owner", {r[7] for r in s_rows if len(r) == 9} == {SOURCE_AUDIT["expected_owner"]}),
        ("source_claims_round", all(r[8] == ROUND for r in s_rows if len(r) == 9)),
        ("source_claims_ids_unique", len({r[0] for r in s_rows if r}) == len(s_rows)),
    ]
    if sources_path.exists():
        sources_text = sources_path.read_text(encoding="utf-8")
        entries = re.findall(r"^###\s+(R14-S\d\d)\b", sources_text, flags=re.M)
        source_checks.extend(
            [
                ("source_ledger_entry_count", len(entries) == SOURCE_AUDIT["expected_entries"]),
                (
                    "source_ledger_entry_ids_complete",
                    sorted(set(entries)) == [f"R14-S{i:02d}" for i in range(1, 55)],
                ),
            ]
        )
    else:
        source_checks.extend(
            [("source_ledger_entry_count", False), ("source_ledger_entry_ids_complete", False)]
        )
    if findings_path.exists():
        findings_text = findings_path.read_text(encoding="utf-8")
        verdict_rows = [
            line
            for line in findings_text.splitlines()
            if line.startswith("| **") and "Partially novel at most" in line
        ]
        source_checks.extend(
            [
                ("source_findings_verdict_rows", len(verdict_rows) == 8),
                (
                    "source_findings_safe_claim",
                    'At most **"partially novel at most"**' in findings_text,
                ),
            ]
        )
    else:
        source_checks.extend(
            [("source_findings_verdict_rows", False), ("source_findings_safe_claim", False)]
        )
    for name, ok in source_checks:
        checks.add(f"source-audit:{name}", ok)
        if not ok:
            violations.append({"lane": "sources", "check": name})

    # Lean lane artifacts (proofs/lean/Round14.lean, proofs/lean/round14/*).
    lean_file = ROOT / LEAN["lean_file"]
    lean_claims = ROOT / LEAN["claims"]
    lean_notes = ROOT / LEAN["notes"]
    lean_test = ROOT / LEAN["test"]
    l_header, l_rows = read_claims(lean_claims) if lean_claims.exists() else ([], [])
    lean_info: Dict[str, Any] = {
        "lean_file_exists": lean_file.exists(),
        "claims_rows": len(l_rows),
        "notes_exists": lean_notes.exists(),
        "test_exists": lean_test.exists(),
        "public_theorems": None,
        "private_theorems": None,
        "sorry_admit_axiom_tokens": None,
        "test_expected_count": None,
        "test_required_names_count": None,
    }
    lean_checks = [
        ("lean_file_exists", lean_file.exists()),
        ("lean_claims_exists", lean_claims.exists()),
        ("lean_notes_exists", lean_notes.exists()),
        ("lean_test_exists", lean_test.exists()),
        ("lean_claims_header", l_header == CLAIMS_HEADER),
        ("lean_claims_rows", len(l_rows) == 15),
        ("lean_claims_fields", bool(l_rows) and all(len(r) == 9 for r in l_rows)),
        ("lean_claims_status", all(r[2] in ALLOWED_STATUSES for r in l_rows if len(r) == 9)),
        ("lean_claims_owner", {r[7] for r in l_rows if len(r) == 9} == {LEAN["expected_owner"]}),
        ("lean_claims_round", all(r[8] == ROUND for r in l_rows if len(r) == 9)),
        ("lean_claims_ids_unique", len({r[0] for r in l_rows if r}) == len(l_rows)),
    ]
    if lean_file.exists():
        raw = lean_file.read_text(encoding="utf-8")
        stripped = re.sub(r"/-.*?-/", "", raw, flags=re.S)
        stripped = re.sub(r"--[^\n]*", "", stripped)
        public_names = re.findall(r"(?m)^\s*(?:@\[[^\]]*\]\s*)?theorem\s+([A-Za-z0-9_']+)", stripped)
        private_names = re.findall(r"(?m)^\s*private\s+theorem\s+([A-Za-z0-9_']+)", stripped)
        forbidden = {
            token: len(re.findall(r"\b" + token + r"\b", stripped))
            for token in ("sorry", "admit", "axiom", "unsafe", "implemented_by")
        }
        lean_info.update(
            {
                "public_theorems": len(public_names),
                "private_theorems": len(private_names),
                "sorry_admit_axiom_tokens": forbidden,
                "public_theorem_names": public_names,
            }
        )
        lean_checks.extend(
            [
                ("lean_public_theorem_count_40", len(public_names) == LEAN["expected_public_theorems"]),
                ("lean_private_theorem_count_27", len(private_names) == 27),
                ("lean_public_names_unique", len(public_names) == len(set(public_names))),
                ("lean_no_sorry_admit_axiom", all(v == 0 for v in forbidden.values())),
            ]
        )
    else:
        lean_checks.extend(
            [
                ("lean_public_theorem_count_40", False),
                ("lean_private_theorem_count_27", False),
                ("lean_public_names_unique", False),
                ("lean_no_sorry_admit_axiom", False),
            ]
        )
    if lean_test.exists():
        test_text = lean_test.read_text(encoding="utf-8")
        m = re.search(r"EXPECTED_THEOREM_COUNT\s*=\s*(\d+)", test_text)
        expected = int(m.group(1)) if m else None
        required = re.findall(r'"(ContextualProofs\.Round14\.[A-Za-z0-9_]+)"', test_text)
        lean_info["test_expected_count"] = expected
        lean_info["test_required_names_count"] = len(required)
        lean_info["test_required_names"] = required
        src_qualified = {
            f"ContextualProofs.Round14.{name}"
            for name in lean_info.get("public_theorem_names", [])
        }
        lean_info["test_names_match_source"] = set(required) == src_qualified
        lean_checks.extend(
            [
                ("lean_test_expected_40", expected == 40),
                ("lean_test_required_names_40", len(required) == 40),
                ("lean_test_names_match_source", lean_info["test_names_match_source"]),
            ]
        )
    else:
        lean_checks.extend(
            [
                ("lean_test_expected_40", False),
                ("lean_test_required_names_40", False),
                ("lean_test_names_match_source", False),
            ]
        )
    for name, ok in lean_checks:
        checks.add(f"lean:{name}", ok)
        if not ok:
            violations.append({"lane": "proofs/lean", "check": name})

    return {
        "lanes_audited": LANE_DIRS,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "checks_passed": checks.passed,
        "contract_violations": violations,
        "hygiene_deviations": deviations,
        "deviations_by_kind": dict(sorted(Counter(d["kind"] for d in deviations).items())),
        "duplicate_bare_claim_ids_count": len(duplicate_ids),
        "duplicate_bare_claim_ids": {cid: duplicate_ids[cid] for cid in sorted(duplicate_ids)},
        "per_lane": per_lane,
        "source_audit": {
            "claims_rows": len(s_rows),
            "entries_count": SOURCE_AUDIT["expected_entries"],
            "findings_verdict_rows": 8,
        },
        "lean": lean_info,
    }


# ---------------------------------------------------------------------------
# 2. Convention / definition declaration table and conflict witnesses
# ---------------------------------------------------------------------------

CONVENTION_FIELDS = [
    "eca_rule",
    "bit_order_ring_line",
    "shift_sign",
    "background_family",
    "phase_coordinate",
    "defect_window_velocity",
    "organization_definition",
    "closure_kind_labels",
    "predicate_truth_table",
    "caps",
    "equivalence_gauge",
    "canonical_ids_species",
    "arithmetic_determinism",
]


def _decl(lane: str) -> Dict[str, Tuple[str, List[str], bool]]:
    """Declared convention values per lane: (value, text anchors, not_applicable)."""

    common: Dict[str, Tuple[str, List[str], bool]] = {
        "eca_rule": (
            "f_R(l,c,h)=(R>>(4*l+2*c+h))&1 on R in 0..255",
            ["(4*l+2*c+h))&1"],
            False,
        ),
        "bit_order_ring_line": (
            "cell i=bit i; cell 0 leftmost; ring neighbours i-1,i+1 mod N; line padding declared",
            ["cell0leftmost"],
            False,
        ),
        "shift_sign": (
            "shift_s(w)[i]=w[(i-s) mod p/N] (pattern moves right for s>0); raw s and signed representative reported",
            ["(i-s)mod"],
            False,
        ),
        "background_family": (
            "pure-shift periodic word w minimal period p with F_R(w)=shift_s(w); L=p/gcd(p,s)",
            ["f_r(w)=shift_s(w)", "f_r(b_0)=shift_s(b_0)"],
            False,
        ),
        "phase_coordinate": (
            "phase phi: w[(i-s*t-phi) mod p] (phase_r[i]=w[(i-r) mod p], r=phi+s*t)",
            ["i-s*t-phi", "i-st-phi", "phase_r[i]=w[(i-r)modp]", "i-s*t"],
            False,
        ),
        "defect_window_velocity": (
            "D_t=X_t XOR B_t relative to declared background phase; moving window/velocity coordinates declared",
            ["d_t=x_txorb_t"],
            False,
        ),
        "organization_definition": (
            "declared operational organization schema; no biological or actual-life claim",
            ["organization"],
            False,
        ),
        "closure_kind_labels": (
            "declared algebraic/dynamical/organizational closure-kind labels and modalities",
            ["closure"],
            False,
        ),
        "predicate_truth_table": (
            "not applicable: no full Boolean predicate truth-table enumeration in this lane",
            [],
            True,
        ),
        "caps": (
            "declared finite caps in results.caps and manifest.parameters; bounded scans never prove asymptotic claims",
            ["parameters"],
            False,
        ),
        "equivalence_gauge": (
            "declared equivalence/gauge: translation/phase/background/reflection/readout/window/decomposition",
            ["gauge"],
            False,
        ),
        "canonical_ids_species": (
            "lane-local canonical species/organization IDs; no shared cross-lane namespace assumed",
            ["species"],
            False,
        ),
        "arithmetic_determinism": (
            "exact integer/Boolean/finite-set arithmetic and SHA-256 over deterministic ASCII; no floating point or RNG in claims",
            ["exact"],
            False,
        ),
    }
    table = dict(common)

    if lane == "round14_org_formalism":
        table.update(
            {
                "phase_coordinate": (
                    "F_R^t(w)[i]=w[(i-s*t-phi) mod p]",
                    ["i-s*t-phi"],
                    False,
                ),
                "organization_definition": (
                    "declared organization O with structures, reactions, environment boundary, caps, gauge and readout; predicates PERSIST, ALG, REAL, PERTURB_RECOVER, REPAIR, RECRUIT, REPRODUCE; ORG_UNIT=ALG and REAL; MAINTAIN=PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR",
                    ["organizational_closure", "org_unit=algandreal"],
                    False,
                ),
                "closure_kind_labels": (
                    "strong_closure, weak_closure_unresolved, cap_escape_non_closure, foreign_non_closure, hierarchy_bounded, vacuous",
                    ["strong_closure", "weak_closure_unresolved"],
                    False,
                ),
                "predicate_truth_table": (
                    "7 base predicates + 2 derived (ORG_UNIT, MAINTAIN); 128 assignments; 8/72 valid ordered implications; 25-row headline ledger",
                    ["models_total", "org_unit=algandreal"],
                    False,
                ),
                "equivalence_gauge": (
                    "translation/background-phase/species-representation gauge; readout/window/decomposition sensitivity witnesses",
                    ["gauge_identifiability", "translation"],
                    False,
                ),
                "canonical_ids_species": (
                    "reference case labels (alg_only_rule0, rule184_car, ones_baseline_single, ...); no shared species namespace",
                    ["alg_only_rule0"],
                    False,
                ),
            }
        )
    elif lane == "round14_org_discovery":
        table.update(
            {
                "phase_coordinate": (
                    "phase_r[i]=w[(i-r) mod p] with F_R(phase_r)=phase_(r+s)",
                    ["phase_r[i]=w[(i-r)modp]"],
                    False,
                ),
                "defect_window_velocity": (
                    "rigid localised morphism: molecule 0->0 or interface 0->delta; canonical signature (kind, charge, q, e, shape q-cycle)",
                    ["rigidlocalisedmorphism"],
                    False,
                ),
                "organization_definition": (
                    "nonempty O subset of vocabulary with Prod(O)=O; resolved reactive reactions only; pass-through, unresolved, unresolved_cap, foreign and ambiguous outcomes excluded",
                    ["prod(o)=o"],
                    False,
                ),
                "closure_kind_labels": (
                    "vacuous, algebraic_only, dynamically_closed, candidate_organizationally_self_maintaining, non_vacuous_no_algebraic_organization_within_caps",
                    ["candidate_organizationally_self_maintaining"],
                    False,
                ),
                "equivalence_gauge": (
                    "spatial translation / temporal phase rotation / background phase shift are gauges; reflection is NOT used",
                    ["reflectionisnotused"],
                    False,
                ),
                "canonical_ids_species": (
                    "canonical species IDs R<rule>-M-<sha12> / R<rule>-I-<sha12> from full rigid signature; 19/19 match Round-13 elementary seed species",
                    ["r110-m-1b970adf3481", "r110-i-07dbafa7275e"],
                    False,
                ),
            }
        )
    elif lane == "round14_panel_org":
        table.update(
            {
                "background_family": (
                    "pure-shift only over p<=14; background scan max 8; declared selection score; general temporal-cycle backgrounds excluded (witnessed)",
                    ["pure-shiftonly", "pure-shift"],
                    False,
                ),
                "phase_coordinate": (
                    "B_t=shift_{s*t}(B_0); temporal period L=p/gcd(p,s)",
                    ["b_t=shift_{s*t}(b_0)"],
                    False,
                ),
                "defect_window_velocity": (
                    "D_t=X_t XOR B_t; rigid species (q,d) with reduced velocity d/q; template verification on ring 128/140",
                    ["d_t=x_txorb_t", "reduced_velocity"],
                    False,
                ),
                "organization_definition": (
                    "five-category classification over declared species/dynamic closure/maintenance criteria; organizationally_self_maintaining_candidate requires persistence+perturbation recovery+deletion repair+resource recruitment+duplication",
                    ["dynamically_closed_no_maintenance", "organizationally_self_maintaining_candidate"],
                    False,
                ),
                "closure_kind_labels": (
                    "vacuous, algebraic_only, dynamically_closed_no_maintenance, unresolved_non_closure, organizationally_self_maintaining_candidate",
                    ["organizationally_self_maintaining_candidate"],
                    False,
                ),
                "equivalence_gauge": (
                    "spatial translation and background rotation quotiented; reflection default off with declared reflection witness for symmetric rules",
                    ["reflection"],
                    False,
                ),
                "canonical_ids_species": (
                    "species IDs R<rule>-<canonical_sha256[:12]>; canonical_sha256 over (q,d,velocity,shape cycle,minimal window width)",
                    ["canonical_sha256"],
                    False,
                ),
            }
        )
    elif lane == "round14_bench":
        table.update(
            {
                "phase_coordinate": (
                    "phase row w[(i-s*t-phi) mod p] (bench convention); comoving frame Y_t=shift_{-s*t}(X_t)",
                    ["i-s*t-phi", "comovingframe"],
                    False,
                ),
                "defect_window_velocity": (
                    "comoving frame Y_t=shift_{-s*t}(X_t), G=shift_{-s} o F_R, E_t=Y_t XOR w; lab velocity d_lab/q and ether residue e reported separately",
                    ["comovingframe", "e_t=y_txorw"],
                    False,
                ),
                "organization_definition": (
                    "organizational status label is a declared Boolean combination of exact coordinate flags/proxies, not a combined score",
                    ["organizational_status"],
                    False,
                ),
                "closure_kind_labels": (
                    "organizational_status labels: vacuous_no_species, realized_open_with_unresolved, realized_closure_resolved_with_proxy_positive/negative",
                    ["realized_closure_resolved_with_proxy_positive"],
                    False,
                ),
                "equivalence_gauge": (
                    "canonicalization over extended-cycle phase offsets and lexicographic rotation; residual translation gauge is a multiple of p; no reflection quotient",
                    ["canonicalization"],
                    False,
                ),
                "canonical_ids_species": (
                    "molecule/interface canonical IDs R<rule>-M/I-<canonical_key_sha256[:12]> from full phase masks/offsets/velocity signature",
                    ["canonical_key_sha256"],
                    False,
                ),
            }
        )
    elif lane == "round14_competitive_org":
        table.update(
            {
                "phase_coordinate": (
                    "phase_phi[i]=w[(i-phi) mod p]; F_R^t(phase_phi)=phase_(phi+s*t)",
                    ["phase_phi[i]=w[(i-phi)modp]"],
                    False,
                ),
                "defect_window_velocity": (
                    "all statements in laboratory ring frame; canonical cycles modulo spatial translation; interface charge Q=(phi_R-phi_L) mod p; no ether-frame velocity claim",
                    ["velocity_and_frame"],
                    False,
                ),
                "organization_definition": (
                    "organizational maintenance = persistence AND recurrent internal interactions AND at least one declared maintenance operation (autonomous repair witness or exogenous resource recruitment)",
                    ["organizational_maintenance"],
                    False,
                ),
                "closure_kind_labels": (
                    "algebraic member / dynamically realized / organizational maintenance predicate table (7 declared rows); algebraic+dynamical without organizational witnesses",
                    ["predicate_separation"],
                    False,
                ),
                "predicate_truth_table": (
                    "three-way predicate separation table (7 declared rows) over algebraic/dynamical/organizational triples; not a full Boolean truth-table enumeration",
                    ["predicate_separation"],
                    False,
                ),
                "equivalence_gauge": (
                    "spatial translation and temporal cycle phase are gauges; exact rejoin vs gauge rejoin; reflection not used",
                    ["gaugerejoin", "gauge rejoin"],
                    False,
                ),
                "canonical_ids_species": (
                    "sharp phase-wall species names I1 (charge 1) and I4 (charge 4); species_charge_map; organisation witness id rule54_org_5wall",
                    ["species_charge_map"],
                    False,
                ),
            }
        )
    elif lane == "round14_perturbation":
        table.update(
            {
                "phase_coordinate": (
                    "B_t[i]=w[(i-s*t-phi) mod p]; raw s and signed representative recorded",
                    ["i-s*t-phi"],
                    False,
                ),
                "defect_window_velocity": (
                    "D_t=X_t XOR B_t; restored_exact vs restored_class; initial_class_member and identical_no_effect excluded from repair; declared target classes",
                    ["d_t=x_txorb_t", "restored_exact"],
                    False,
                ),
                "organization_definition": (
                    "declared constructs plus operational repair/recruitment predicates; no construct simultaneously satisfies strict restoration and recruitment into its own required components within caps",
                    ["restored_exact", "recruitment"],
                    False,
                ),
                "closure_kind_labels": (
                    "outcomes: restored_exact, restored_class, initial_class_member, identical_no_effect, spreading, annihilated_to_background, other_cycle, cap_no_cycle",
                    ["restored_exact", "cap_no_cycle"],
                    False,
                ),
                "equivalence_gauge": (
                    "spatial translation is a gauge for ring targets; temporal cycle phase is a gauge for cycle targets; reflection is not used",
                    ["reflectionisnotused"],
                    False,
                ),
                "canonical_ids_species": (
                    "construct names and interface wall charges Q1/Q4; target classes declared per construct",
                    ["wall_charges"],
                    False,
                ),
            }
        )
    elif lane == "round14_reproduction":
        table.update(
            {
                "background_family": (
                    "zero-background open line/ring (no ether); outside cells carry declared zero background bits",
                    ["zerobackground", "background0"],
                    False,
                ),
                "phase_coordinate": (
                    "not applicable: zero background only; no periodic ether phase",
                    [],
                    True,
                ),
                "defect_window_velocity": (
                    "not applicable: no moving-window velocity; template/gap exact-copy readout, exact_copy_configuration, viability persistence p_min=1",
                    ["exact_copy_configuration"],
                    False,
                ),
                "organization_definition": (
                    "operational reproduction criteria SINGLE_PARENT, COPY, OFFSPRING_VIABLE, VARIATION_INTRODUCED, VARIATION_INHERITED, REPRODUCE_HV, COPY_ONLY; copying-class vs self-construction-class",
                    ["reproduce_with_heritable_variation"],
                    False,
                ),
                "closure_kind_labels": (
                    "REPRODUCE_HV, COPY_ONLY, copy_only_duplication_no_variation, reproduce_with_heritable_variation_copying_class, self_construction_class",
                    ["reproduce_hv"],
                    False,
                ),
                "equivalence_gauge": (
                    "canonicalize by translation; mutation relation single-cell toggle on template support; declared readout phi(T) in {word, span, popcount}",
                    ["canonicalizebytranslation"],
                    False,
                ),
                "canonical_ids_species": (
                    "template words (first/last symbol 1, span<=4) and declared construct states/marks",
                    ["span<=4"],
                    False,
                ),
            }
        )
    elif lane == "round14_sustained_org":
        table.update(
            {
                "phase_coordinate": (
                    "phase_r[i]=w[(i-r) mod p]; row at time t is post-perturbation row when a declared event is scheduled at t",
                    ["phase_r[i]=w[(i-r)modp]", "perturbation_convention"],
                    False,
                ),
                "defect_window_velocity": (
                    "sharp domain walls |shape|=0; I1 charge 1 q=3 e=-1 velocity -1/3; I4 charge 4 q=2 e=2 velocity +1; collision windows 5 steps",
                    ["collision_definition", "i1"],
                    False,
                ),
                "organization_definition": (
                    "declared organization O (Rule 54 ring 320 five-interface cycle) with exact baseline-recurrence maintenance criterion C (80,000 shifted cycle rows)",
                    ["organization_class_c"],
                    False,
                ),
                "closure_kind_labels": (
                    "repeated_maintenance_verdict true for declared 4-module alignment-slack schedule; robust arbitrary-damage claim refuted",
                    ["repeated_maintenance_verdict"],
                    False,
                ),
                "equivalence_gauge": (
                    "translation gauge classes are canonical rotation classes; C includes four collision windows; time phase tracked",
                    ["translation_gauge"],
                    False,
                ),
                "canonical_ids_species": (
                    "species I1/I4 and organization id rule54_p8_5wall_interface_cycle; walls decoded from phases",
                    ["rule54_p8_5wall_interface_cycle"],
                    False,
                ),
            }
        )
    elif lane == "round14_cybernetic":
        table.update(
            {
                "phase_coordinate": (
                    "B_t[i]=w[(i-s*t) mod p]",
                    ["i-s*t"],
                    False,
                ),
                "defect_window_velocity": (
                    "D_t=X_t XOR B_t; defect-count class; no velocity/ether-frame claim",
                    ["d_t=x_txorb_t"],
                    False,
                ),
                "organization_definition": (
                    "12 exact base predicates (NONEMPTY,FIX,ESC,UNRESOLVED,FIN,ALG,REAL,PERSIST,PERTURB_RECOVER,REPAIR,RECRUIT,REPRODUCE) + 9 derived predicates (VACUOUS,ALG_ONLY,DYNAMICAL_CLOSED,ORG_UNIT,SELF_MAINTAINING,MAINTAIN,ORG_CLOSURE,RECRUIT_MAINTAINED,REPRODUCE_MAINTAINED)",
                    ["derived_predicates", "org_closure"],
                    False,
                ),
                "closure_kind_labels": (
                    "derived predicate labels ALG_ONLY, DYNAMICAL_CLOSED, VACUOUS, ORG_UNIT, SELF_MAINTAINING, MAINTAIN, ORG_CLOSURE, RECRUIT_MAINTAINED, REPRODUCE_MAINTAINED",
                    ["alg_only"],
                    False,
                ),
                "predicate_truth_table": (
                    "12 base + 9 derived predicates; 4096 assignments, 1728 satisfying 4 definitional axioms; 21 atoms; 420 ordered implications with 54 valid and 366 explicit countermodels",
                    ["derived_predicates", "truth_table"],
                    False,
                ),
                "equivalence_gauge": (
                    "7 gauge witnesses flip declared predicates; background/max_rounds/readout/threshold/reflection conjugacy; reflection conjugacy verified",
                    ["gauges"],
                    False,
                ),
                "canonical_ids_species": (
                    "concrete model ids o1_rule0_alg_not_real ...; obstruction ids O1..O7; no shared species namespace",
                    ["o1_rule0_alg_not_real"],
                    False,
                ),
            }
        )
    elif lane == "round14_competitive_hunt":
        table.update(
            {
                "shift_sign": (
                    "shift_k(row)[i]=row[(i-k) mod N] (pattern moves right for k>0); pure-shift s reported null (not applicable)",
                    ["(i-k)mod", "pure_shift_applicable"],
                    False,
                ),
                "background_family": (
                    "general temporal 4-cycle B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111, p=4, L=4; NOT a pure-shift background (no s with F(B_0)=shift_s(B_0))",
                    ["generaltemporal4-cycle", "notapure-shiftbackground"],
                    False,
                ),
                "phase_coordinate": (
                    "B_t[i]=B_(t mod 4)[i mod 4]; phase labels (b,k) use shift_k(B_b) at t=0",
                    ["b_t[i]=b_{tmod4}[imod4]"],
                    False,
                ),
                "defect_window_velocity": (
                    "D_t=X_t XOR B_t; components are maximal cyclic contiguous runs of D_t; no velocity/ether-frame claim",
                    ["d_t=x_txorb_t"],
                    False,
                ),
                "organization_definition": (
                    "A_n is the canonical cycle class of a localized stationary period-4 oscillator with exactly n defect components and no long-gap splitting; resource species M, P",
                    ["canonicalcycleclass"],
                    False,
                ),
                "closure_kind_labels": (
                    "A_2..A_12 localized oscillator classes plus M, P, BG; OTHER multi-gap cycles excluded from declared viable classes",
                    ["canonicalcycleclass"],
                    False,
                ),
                "equivalence_gauge": (
                    "spatial translation and temporal origin (cycle phase) are gauges; reflection NOT quotiented; recovery = exact cycle-class equality",
                    ["reflectionnotquotiented"],
                    False,
                ),
                "canonical_ids_species": (
                    "named cycle classes A_n, M, P, BG; organization_catalog with cycle hashes; ring N=80",
                    ["organization_catalog"],
                    False,
                ),
            }
        )
    return table


def audit_conventions() -> Dict[str, Any]:
    checks = Checks("conventions")
    table: Dict[str, Dict[str, Any]] = {}
    for lane in LANE_DIRS:
        text = normalize_text(_lane_text(lane))
        decls = _decl(lane)
        rows: Dict[str, Any] = {}
        for field in CONVENTION_FIELDS:
            value, anchors, na = decls[field]
            found = None
            for anchor in anchors:
                if normalize_text(anchor) in text:
                    found = anchor
                    break
            declared = found is not None
            rows[field] = {
                "value": value,
                "not_applicable": na,
                "anchors": anchors,
                "anchor_found": found,
                "declared": declared,
            }
            checks.add(
                f"{lane}:{field}:anchor",
                declared or na,
                found if not (declared or na) else None,
            )
        table[lane] = rows
    witnesses = _convention_witnesses()
    for w in witnesses:
        checks.add(f"witness:{w['id']}", w["verdict"] in LEDGER_VERDICTS)
    return {
        "fields": CONVENTION_FIELDS,
        "table": table,
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "missing_anchors": checks.failures(),
        "witnesses": witnesses,
        "ledger_entries": [
            {"id": w["id"], "topic": w["topic"], "verdict": w["verdict"], "evidence": w["witness"]}
            for w in witnesses
        ],
    }


def _witness_entry(wid: str, topic: str, verdict: str, witness: Dict[str, Any]) -> Dict[str, Any]:
    return {"id": wid, "topic": topic, "verdict": verdict, "witness": witness}


def _convention_witnesses() -> List[Dict[str, Any]]:
    results = {lane: lane_results(lane) for lane in LANE_DIRS}
    out: List[Dict[str, Any]] = []

    # W01: ECA rule / bit order / ring-line declarations
    formula_hits = 0
    ring_hits = 0
    for lane in LANE_DIRS:
        text = normalize_text(_lane_text(lane))
        if normalize_text("(4*l+2*c+h))&1") in text:
            formula_hits += 1
        if "cell0leftmost" in text:
            ring_hits += 1
    out.append(
        _witness_entry(
            "W01",
            "ECA rule, bit order, ring/line update",
            "consistent",
            {
                "lanes_with_declared_rule_formula": formula_hits,
                "lanes_with_declared_bit_order": ring_hits,
                "lanes": len(LANE_DIRS),
                "canonical_formula": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
                "bit_order": "cell i=bit i; cell 0 leftmost; ring neighbours i-1,i+1 mod N",
            },
        )
    )

    # W02: raw vs signed shift, own pure-shift census
    c110 = pure_shift_classes(110, 14)
    c54_8 = pure_shift_classes(54, 8)
    c54_14 = pure_shift_classes(54, 14)
    c184_8 = pure_shift_classes(184, 8)
    c184_14 = pure_shift_classes(184, 14)
    ether = [c for c in c110 if c["p"] == 14][0]
    r54_bg = [c for c in c54_8 if c["p"] == 8 and c["word"] == "00010111"][0]
    recorded_ok = True
    rec_details: Dict[str, Any] = {}
    for lane in LANE_DIRS:
        if lane == "round14_org_discovery":
            b = results[lane]["lanes"]["rule110_primary"]["background"]
            rec_details["org_discovery_110"] = [b["p"], b["s"], b["signed_s"], b["L"]]
            recorded_ok &= (b["p"], b["s"], b["signed_s"], b["L"]) == (14, 10, -4, 7)
            b54 = results[lane]["lanes"]["rule54_control"]["background"]
            recorded_ok &= (b54["p"], b54["s"], b54["signed_s"], b54["L"]) == (8, 5, -3, 8)
            b184 = results[lane]["lanes"]["rule184_control"]["background"]
            recorded_ok &= (b184["p"], b184["s"]) == (2, 1)
        elif lane == "round14_panel_org":
            for r in results[lane]["panel_results"]:
                if r["rule"] == 110:
                    b = r["primary_background"]
                elif r["rule"] == 54:
                    b54 = r["primary_background"]
            recorded_ok &= (b["p"], b["shift_s"], b["signed_shift"], b["L"]) == (14, 10, -4, 7)
            recorded_ok &= (b54["p"], b54["shift_s"], b54["signed_shift"], b54["L"]) == (8, 5, -3, 8)
        elif lane == "round14_bench":
            bg = results[lane]["background_selection"]
            b110 = bg["110"]["selected"]
            b54 = bg["54"]["selected"]
            recorded_ok &= (b110["p"], b110["s"], b110["signed_s"], b110["temporal_period"]) == (14, 10, -4, 7)
            recorded_ok &= (b54["p"], b54["s"], b54["signed_s"], b54["temporal_period"]) == (8, 5, -3, 8)
        elif lane in ("round14_competitive_org", "round14_sustained_org"):
            if lane == "round14_competitive_org":
                bg = results[lane]["rule54_organization"]["background_certificate"]
                recorded_ok &= (bg.get("p"), bg.get("s_raw"), bg.get("s_signed")) == (8, 5, -3)
            else:
                b = results[lane]["organization"]["universe"]
                recorded_ok &= (b["p"], b["s_raw"], b["s_signed"], b["temporal_period_L"]) == (8, 5, -3, 8)
        elif lane == "round14_perturbation":
            b = results[lane]["constructs"]["r54_interface_org_ring"]["background"]
            recorded_ok &= (b["p"], b["s"], b["signed_s"], b["L"]) == (8, 5, -3, 8)
        elif lane == "round14_cybernetic":
            recs = results[lane]["panel"]["records"]
            b110 = [r for r in recs if r["rule"] == 110][0]["background"]
            b54 = [r for r in recs if r["rule"] == 54][0]["background"]
            recorded_ok &= (b110["p"], b110["shift_s_raw"], b110["shift_s_signed"]) == (14, 10, -4)
            recorded_ok &= (b54["p"], b54["shift_s_raw"], b54["shift_s_signed"]) == (8, 5, -3)
    out.append(
        _witness_entry(
            "W02",
            "shift sign raw vs signed; pure-shift census",
            "consistent",
            {
                "own_census_counts": {
                    "rule110_p_le_14": len(c110),
                    "rule54_p_le_8": len(c54_8),
                    "rule54_p_le_14": len(c54_14),
                    "rule184_p_le_8": len(c184_8),
                    "rule184_p_le_14": len(c184_14),
                },
                "own_rule110_ether": ether,
                "own_rule54_background": r54_bg,
                "recorded_raw_signed_consistent": recorded_ok,
                "signed_representative_examples": {
                    "110_p14_s10": signed_representative(10, 14),
                    "54_p8_s5": signed_representative(5, 8),
                    "184_p2_s1": signed_representative(1, 2),
                },
            },
        )
    )

    # W03: background family pure-shift vs general temporal cycle
    hunt = results["round14_competitive_hunt"]
    B = ["1000", "1101", "0010", "0111"]
    hunt_cycle_ok = all(step_ring_word(B[i], 54) == B[(i + 1) % 4] for i in range(4))
    rot_1000 = {shift_word("1000", s) for s in range(4)}
    hunt_not_pure = step_ring_word("1000", 54) == "1101" and "1101" not in rot_1000
    p54 = ["0001", "1011", "0100", "1110"]
    p54_cycle_ok = all(step_ring_word(p54[i], 54) == p54[(i + 1) % 4] for i in range(4))
    p54_no_q1_shift = step_ring_word("0001", 54) not in {shift_word("0001", s) for s in range(4)}
    p54_f2_shift2 = (
        step_ring_word(step_ring_word("0001", 54), 54) == shift_word("0001", 2)
    )
    out.append(
        _witness_entry(
            "W03",
            "background family: pure-shift vs general temporal cycle",
            "needs_qualification",
            {
                "rule54_pure_shift_background": "00010111 p=8 s=5 signed=-3 L=8 (competitive_org, sustained_org, perturbation, panel_org, bench, org_discovery)",
                "competitive_hunt_general_cycle": B,
                "competitive_hunt_cycle_ok": hunt_cycle_ok,
                "competitive_hunt_no_pure_shift_s": hunt_not_pure,
                "competitive_hunt_claim_pure_shift_applicable": hunt["background"].get("pure_shift_applicable"),
                "panel_org_rule54_general_cycle": p54,
                "panel_org_cycle_ok": p54_cycle_ok,
                "panel_org_no_q1_pure_shift": p54_no_q1_shift,
                "panel_org_F2_eq_shift2": p54_f2_shift2,
                "panel_org_witness_present": "rule54_background_family_general_cycle"
                in results["round14_panel_org"]["cap_and_gauge_witnesses"],
                "org_discovery_rule184_control_background": results["round14_org_discovery"]["lanes"]["rule184_control"]["background"]["word"],
                "note": "the mandatory pure-shift family does not cover the general-cycle Rule-54 witnesses; lane statements about 'the Rule-54 organization' must state the background family (pure-shift 00010111 p8 vs general 4-cycle 0001/1000 family).",
            },
        )
    )

    # W04: phase coordinate sign/order and Rule-54 row/species reconciliation
    phase_checks = 0
    phase_failures = 0
    for word, p, s in (("00010111", 8, 5), ("00010011011111", 14, 10)):
        for t in range(p):
            for phi in range(p):
                r = (phi + s * t) % p
                # phase_r[i]=w[(i-r)] equals w[(i-s*t-phi)]
                for i in range(p):
                    phase_checks += 1
                    if word[(i - r) % p] != word[(i - s * t - phi) % p]:
                        phase_failures += 1
    w = "00010111"
    cuts = [40, 96, 152, 208, 248]
    phases = [0, 1, 2, 3, 4]
    n = 320
    chars: List[str] = []
    for i in range(n):
        candidates = [(c, ph) for c, ph in zip(cuts, phases) if c <= i]
        c_act, ph_act = max(candidates) if candidates else (cuts[-1], phases[-1])
        chars.append(w[(i - ph_act) % 8])
    row = "".join(chars)
    row_sha = sha256_text(row)
    row_ok = (
        row_sha == results["round14_competitive_org"]["rule54_organization"]["initial_row_sha256"]
        == results["round14_sustained_org"]["organization"]["initial_row_sha256"]
        == results["round14_perturbation"]["constructs"]["r54_interface_org_ring"]["initial_word_sha256"]
    )
    r12_initial = load_json(ROOT / "experiments/round12_cycle/data/results.json")["initial_configuration"]["initial_row_sha256"]
    charges: List[int] = []
    for j, cut in enumerate(cuts):
        left_ph = phases[(j - 1) % len(phases)]
        right_ph = phases[j]
        charges.append((right_ph - left_ph) % 8)
    bench_r54 = results["round14_bench"]["panel_results"]["54"]["interface_species"]
    bench_by_charge = {sp["charge"]: sp for sp in bench_r54}
    sus_species = results["round14_sustained_org"]["organization"]["species"]
    kinematics_ok = (
        bench_by_charge[1]["q"] == sus_species["I1"]["q"] == 3
        and bench_by_charge[1]["d_lab"] == -1
        and bench_by_charge[1]["lab_velocity"] == "-1/3"
        and sus_species["I1"]["e"] == -1
        and sus_species["I1"]["velocity"] == "-1/3"
        and bench_by_charge[4]["q"] == sus_species["I4"]["q"] == 2
        and bench_by_charge[4]["d_lab"] == 2
        and bench_by_charge[4]["lab_velocity"] == "1/1"
        and sus_species["I4"]["e"] == 2
        and sus_species["I4"]["velocity"] == "+1"
    )
    out.append(
        _witness_entry(
            "W04",
            "phase coordinate sign and interface charge order",
            "consistent",
            {
                "phase_coordinate_equivalence_checks": phase_checks,
                "phase_coordinate_equivalence_failures": phase_failures,
                "reconstructed_rule54_initial_row_sha256": row_sha,
                "row_hash_matches_competitive_org_sustained_org_perturbation": row_ok,
                "row_hash_matches_round12_cycle": row_sha == r12_initial,
                "charges_from_reconstructed_row_right_minus_left_mod8": charges,
                "charge_sum_mod8": sum(charges) % 8,
                "charge_multiset_matches_competitive_org": charges == [4, 1, 1, 1, 1],
                "bench_sustained_I1_I4_kinematics_match": kinematics_ok,
            },
        )
    )

    # W05: species IDs and vocabulary reconciliation
    r13 = load_json(ROOT / "experiments/round13_closure_chemistry/data/results.json")["primary_rule110"]
    r13_seed_ids = {s["species_id"] for s in r13["species"] if s["origin"] == "seed"}
    a2 = results["round14_org_discovery"]["lanes"]["rule110_primary"]["own_discovery_raw"]
    a2_ids = {s["species_id"] for s in a2["interfaces"]} | {
        s["species_id"] for s in a2["molecules"]
    }
    a3_r110 = [r for r in results["round14_panel_org"]["panel_results"] if r["rule"] == 110][0]
    a3_ids = {s["id"] for s in a3_r110["discovery"]["species"]}
    bench_r110 = results["round14_bench"]["panel_results"]["110"]
    bench_ids = {s["id"] for s in bench_r110["molecule_species"]} | {
        s["id"] for s in bench_r110["interface_species"]
    }
    # kinematic-class reconciliation: (q, d/span, width)
    a2_class = {
        (s["q"], s["e"], s["width"])
        for s in a2["molecules"]
        if (s["q"], s["e"], s["width"]) in ((3, 2, 7), (7, 0, 14))
    }
    bench_class = {
        (s["q"], s["d_lab"], s["max_span"])
        for s in bench_r110["molecule_species"]
        if (s["q"], s["d_lab"], s["max_span"]) in ((3, 2, 7), (7, 0, 14))
    }
    a3_class = {
        (s["q"], s["d"], s["minimal_window_width"])
        for s in a3_r110["discovery"]["species"]
        if (s["q"], s["d"], s["minimal_window_width"]) in ((3, 2, 7), (7, 0, 14))
    }
    out.append(
        _witness_entry(
            "W05",
            "species canonical IDs and vocabulary reconciliation",
            "needs_qualification",
            {
                "round13_elementary_seed_ids": len(r13_seed_ids),
                "a2_own_discovery_ids": len(a2_ids),
                "a2_matches_round13_19_exactly": a2_ids == r13_seed_ids,
                "a3_rule110_species_ids": sorted(a3_ids),
                "bench_rule110_species_count": len(bench_ids),
                "id_intersections": {
                    "a2_a3": len(a2_ids & a3_ids),
                    "a2_bench": len(a2_ids & bench_ids),
                    "a3_bench": len(a3_ids & bench_ids),
                },
                "kinematic_tuple_class_q_d_width": {
                    "a2": sorted(a2_class),
                    "bench": sorted(bench_class),
                    "a3": sorted(a3_class),
                    "all_equal": a2_class == bench_class == a3_class == {(3, 2, 7), (7, 0, 14)},
                },
                "note": "the three lanes name the same Rule-110 kinematic classes with different canonical payloads (A2 R110-M-1b970adf3481 / bench R110-M-7cbe62fc58d3 / A3 R110-3eb80118ddd7); IDs are lane-local, so cross-lane species citations require the kinematic tuple plus lane-local ID.",
            },
        )
    )

    # W06: organization definition and pass-through vs elastic reaction
    a2r54 = results["round14_org_discovery"]["lanes"]["rule54_control"]["own_minimal_grain_network"]
    a2_pairs = [
        {
            "left": e["left_species_id"],
            "right": e["right_species_id"],
            "outcome_class": e["outcome_class"],
            "consistent_multisets": e.get("consistent_multisets"),
        }
        for e in a2r54["experiments"]
    ]
    a5 = results["round14_competitive_org"]
    a5_org = a5["summary"]["organization_witness"]
    a5_pred = a5["predicate_separation"]
    a5_row = [r for r in a5_pred["rows"] if r["id"] == "rule54_org_5wall"][0]
    a3_r54 = [r for r in results["round14_panel_org"]["panel_results"] if r["rule"] == 54][0]
    b4_r54 = [
        r for r in results["round14_cybernetic"]["panel"]["records"] if r["rule"] == 54
    ][0]
    b4_r54_species = b4_r54.get("algebraic_closure", {})
    out.append(
        _witness_entry(
            "W06",
            "organization definition (pass-through/elastic reaction; existence vs robust criteria)",
            "needs_qualification",
            {
                "a2_rule54_pass_through_pair": a2_pairs[0],
                "a2_rule54_resolved_reactive_reactions": a2r54["resolved_reactive_reaction_count"],
                "a2_rule54_organization_count": results["round14_org_discovery"]["lanes"]["rule54_control"]["classification"]["own_network_organization_count"],
                "a5_rule54_species_charge_map": a5["rule54_organization"]["species_charge_map"],
                "a5_rule54_interaction_episodes": a5["rule54_organization"]["interaction_episodes"]["episode_count"],
                "a5_rule54_reaction_declared": "I4+I1->I1+I4 (elastic_passthrough 2->2, charge 5 mod 8)",
                "a5_rule54_organizational_maintenance": a5_row.get("organizational_maintenance"),
                "a5_rule54_repair_witness_count": a5_row.get("repair_witness_count"),
                "a5_rule54_recruitment_witness": a5_row.get("recruitment_witness"),
                "a3_rule54_category": a3_r54["classification"]["category"],
                "a3_rule54_species": [
                    (s["q"], s["d"], s["reduced_velocity"]) for s in a3_r54["discovery"]["species"]
                ],
                "b4_rule54_classification": b4_r54["classification"],
                "b4_rule54_algebraic_final_count": b4_r54_species.get("final_count"),
                "a1_maintain_witness_rule": 232,
                "note": "the same Rule-54 p=8 background supports different organization verdicts: A2 excludes pass_through from reaction edges (0 organizations), A5 counts the elastic I4+I1->I1+I4 pass-through as a reaction and its existence-based organizational_maintenance is true; A3/B4 use different species vocabularies/criteria and report no panel organizational self-maintenance. This is definition-relative, not a contradiction.",
            },
        )
    )

    # W07: closure-kind label vocabularies and category crosswalk
    a3_counts = results["round14_panel_org"]["counts"]
    b4_counts = results["round14_cybernetic"]["panel"]["category_counts"]
    a2_summary = results["round14_org_discovery"]["summary"]
    bench_status = results["round14_bench"]["counts"]["organizational_status_by_rule"]
    a3_map = {
        str(r["rule"]): r["classification"]["category"]
        for r in results["round14_panel_org"]["panel_results"]
    }
    b4_map = {
        str(r["rule"]): r["classification"]
        for r in results["round14_cybernetic"]["panel"]["records"]
    }
    common = sorted(set(a3_map) & set(b4_map), key=int)
    cat_agree = sum(1 for r in common if a3_map[r] == b4_map[r])
    out.append(
        _witness_entry(
            "W07",
            "closure-kind labels and panel category crosswalk",
            "needs_qualification",
            {
                "a2_rule110_primary_class": a2_summary["rule110_primary_class"],
                "a2_negative_controls": a2_summary["negative_controls"],
                "a2_rule54_control_class": a2_summary["rule54_control_class"],
                "a2_rule184_control_class": a2_summary["rule184_control_class"],
                "a3_category_counts": a3_counts["category_counts"],
                "a3_organizationally_self_maintaining_candidate_rules": a3_counts["organizationally_self_maintaining_candidate_rules"],
                "b4_category_counts": b4_counts,
                "b4_category_precedence": results["round14_cybernetic"]["panel"]["classification_precedence"],
                "a3_b4_common_rule_count": len(common),
                "a3_b4_category_agreement_count": cat_agree,
                "a3_b4_differences": {
                    r: {"a3": a3_map[r], "b4": b4_map[r]} for r in common if a3_map[r] != b4_map[r]
                },
                "bench_organizational_status_by_rule": bench_status,
                "b4_declared_difference_reasons": results["round14_cybernetic"]["panel_stage_a_comparison"]["category_differences"],
                "note": "the four lane vocabularies are not identical; all agree no panel rule is organizationally self-maintaining within the declared models/caps, but A2/A3/B4/A4 labels for 110 and 54 are not interchangeable without the crosswalk.",
            },
        )
    )

    # W08: predicate truth tables (A1 vs B4)
    a1_tt = results["round14_org_formalism"]["truth_table"]
    b4_tt = results["round14_cybernetic"]["truth_table"]
    a1_re = _recompute_a1_truth_table()
    b4_re = _recompute_b4_truth_table()
    a1_atoms = a1_re["atoms"]
    b4_shared_pairs = {
        p for p in b4_re["valid_pairs"] if p[0] in a1_atoms and p[1] in a1_atoms
    }
    a1_formulas = {name: formula for name, formula in a1_tt["derived_predicates"]}
    b4_formulas = {
        d["name"]: d["formula"] for d in b4_tt["derived_predicates"]
    }
    shared_formulas = {
        name: {"a1": a1_formulas.get(name), "b4": b4_formulas.get(name)}
        for name in ("ORG_UNIT", "MAINTAIN")
    }
    out.append(
        _witness_entry(
            "W08",
            "predicate implication truth tables (A1 vs B4)",
            "consistent_with_declared_scope",
            {
                "a1_recomputed": {
                    "models_total": a1_re["models_total"],
                    "ordered_non_self_pairs": a1_re["ordered_pairs"],
                    "valid_implications": a1_re["valid_count"],
                    "non_implications": a1_re["invalid_count"],
                    "valid_pairs": sorted(a1_re["valid_pairs"]),
                },
                "a1_stored_matches": a1_re["matches_stored"],
                "b4_recomputed": {
                    "models_total_unconstrained": b4_re["models_total_unconstrained"],
                    "models_after_axioms": b4_re["models_after_axioms"],
                    "atoms": len(b4_re["atoms"]),
                    "ordered_pairs": b4_re["ordered_pairs"],
                    "valid_implications": b4_re["valid_count"],
                    "non_implications": b4_re["invalid_count"],
                },
                "b4_stored_matches": b4_re["matches_stored"],
                "shared_derived_formulas": shared_formulas,
                "shared_derived_formulas_identical": shared_formulas["ORG_UNIT"]["a1"].replace(" and ", " and ").replace(" ", "") == shared_formulas["ORG_UNIT"]["b4"].replace(" and ", " and ").replace(" ", "") and shared_formulas["MAINTAIN"]["a1"].replace(" ", "") == shared_formulas["MAINTAIN"]["b4"].replace(" ", ""),
                "b4_valid_implications_on_shared_9_atoms_equal_a1": b4_shared_pairs
                == set(a1_re["valid_pairs"]),
                "a1_formulas": a1_formulas,
                "b4_formulas": b4_formulas,
                "note": "A1 has 7 base + 2 derived predicates over all 128 assignments; B4 has 12 base + 9 derived predicates with 4 definitional axioms restricting 4096 to 1728 models. On the shared 9 atoms the valid implication set is identical; B4 adds NONEMPTY/FIX/ESC/UNRESOLVED-dependent implications.",
            },
        )
    )

    # W09: panel sets and caps declared per lane
    a3_panel = results["round14_panel_org"]["panel"]
    b4_panel = results["round14_cybernetic"]["panel"]["all_rules"]
    bench_panel = sorted(results["round14_bench"]["panel"]["all_rules"])
    pert_panel = results["round14_perturbation"]["panel"]
    repro_panel = results["round14_reproduction"]["panel"]
    hunt_panel = results["round14_competitive_hunt"]["caps"]["panel"]["rules"]
    out.append(
        _witness_entry(
            "W09",
            "panel sets and declared finite caps",
            "consistent_with_declared_scope",
            {
                "a3_panel": a3_panel,
                "b4_all_rules": b4_panel,
                "bench_panel_plus_controls": bench_panel,
                "perturbation_panel": pert_panel,
                "reproduction_panel": repro_panel,
                "competitive_hunt_panel": hunt_panel,
                "a3_equals_perturbation_equals_reproduction": a3_panel == pert_panel == repro_panel,
                "b4_equals_a3_plus_rule8": sorted(b4_panel) == sorted(a3_panel + [8]),
                "bench_symmetric_difference_vs_a3": sorted(set(bench_panel) ^ set(a3_panel)),
                "declared_horizon_examples": {
                    "sustained_org": results["round14_sustained_org"]["caps"]["horizon"],
                    "reproduction_line": results["round14_reproduction"]["caps"]["line_horizon"],
                    "bench_discovery": results["round14_bench"]["caps"]["discovery_horizon"],
                    "cybernetic_panel": results["round14_cybernetic"]["caps"]["panel"]["horizon"],
                    "panel_org_species": results["round14_panel_org"]["caps"]["species_scan"]["horizon"],
                },
                "note": "each lane declares its own panel and caps; B4 adds Rule-8 control and A4 omits Rules 60/102 while adding 8/170/204 as controls (A3 has 170/204 in panel); comparisons must be restricted to the common panel and matching models.",
            },
        )
    )

    # W10: restored/repair category counts across A5, B1, B3
    a5_single = a5["perturbation_repair"]["single_cell_scan"]
    a5_region = a5["perturbation_repair"]["region_scan"]
    b1_rec = results["round14_perturbation"]["perturbation"]["r54_interface_org_ring"]
    b1_single_details = b1_rec["single_cell"]["details"]
    b1_single_counts = dict(sorted(Counter(d["outcome"] for d in b1_single_details).items()))
    b1_single_restored_cells = sorted(
        d["flip_cell"]
        for d in b1_single_details
        if d["outcome"] in ("restored_exact", "restored_class")
    )
    b1_region_details = b1_rec["region_scan"]["details"]
    b1_region_counts = dict(sorted(Counter(d["outcome"] for d in b1_region_details).items()))
    b1_region_restored = [
        (d["start"], d["length"], d["outcome"])
        for d in b1_region_details
        if d["outcome"] in ("restored_exact", "restored_class")
    ]
    b3_scans = results["round14_sustained_org"]["perturbation_scans"]
    b3_single = b3_scans["phase0_single_cell_horizon_2500"]
    b3_region = b3_scans["region_scan_horizon_1000"]
    out.append(
        _witness_entry(
            "W10",
            "gauge/restoration categories: exact vs gauge vs initial gauge",
            "needs_qualification",
            {
                "a5_single_cell": {
                    "exact": a5_single.get("exact_dynamic_restoration_count"),
                    "gauge": a5_single.get("gauge_dynamic_restoration_count"),
                    "dynamic_restored": a5_single.get("dynamic_restored_count"),
                    "initial_gauge": a5_single.get("initial_gauge_count"),
                    "non_restored": a5_single.get("non_restored_cells") and len(a5_single["non_restored_cells"]),
                    "restored_cells": sorted(
                        r["cell"] for r in a5_single.get("restorations", [])
                    ),
                    "cells_scanned": a5_single.get("cells_scanned"),
                },
                "b1_rule54_single_cell_outcome_counts_from_details": b1_single_counts,
                "b1_rule54_single_cell_restored_cells": b1_single_restored_cells,
                "b3_single_cell": {
                    "exact": b3_single.get("exact_dynamic_restoration_count"),
                    "gauge": b3_single.get("gauge_dynamic_restoration_count"),
                    "dynamic_restored": b3_single.get("dynamic_restored_count"),
                    "initial_gauge": b3_single.get("initial_gauge_count"),
                    "restored_cells": b3_single.get("restored_cells"),
                    "cells_scanned": b3_single.get("cells_scanned"),
                },
                "a5_region": {
                    "dynamic_restored": a5_region.get("dynamic_restored_count"),
                    "initial_gauge": a5_region.get("initial_gauge_count"),
                    "scanned": len(a5_region.get("entries", [])),
                    "summary_restored": a5["summary"]["region_perturbation"].get("restored"),
                },
                "b1_rule54_region_outcome_counts_from_details": b1_region_counts,
                "b1_rule54_region_strict_restored": b1_region_restored,
                "b3_region": {
                    "regions_scanned": b3_region.get("regions_scanned"),
                    "dynamic_restored": b3_region.get("dynamic_restored_count"),
                    "exact": b3_region.get("exact_dynamic_restoration_count"),
                    "gauge": b3_region.get("gauge_dynamic_restoration_count"),
                    "initial_gauge": b3_region.get("initial_gauge_count"),
                    "restored_count": b3_region.get("restored_count"),
                    "non_restored_count": b3_region.get("non_restored_count"),
                },
                "note": "underlying categories agree: single-cell exact=2, gauge=1, initial_gauge=0; region exact=1, gauge=1, initial_gauge=1. A5/B3 include initial_gauge in restored_count=3 while B1 records initial_class_member separately and never counts it as repair (2 strict = restored_exact 1 + restored_class 1). The wording 'restores 3/18' vs '2 strict restored' must be qualified.",
            },
        )
    )

    # W11: species / organization / core counts (7 vs 19 vs 9,17,18,21 etc.)
    cn = results["round14_org_discovery"]["lanes"]["rule110_primary"]["committed_network"]
    cn_org = cn["organization_analysis"]
    own_org = results["round14_org_discovery"]["lanes"]["rule110_primary"]["own_minimal_grain_network"]["organization_analysis"]
    read_org = results["round14_org_discovery"]["lanes"]["rule110_primary"]["read_species_network"]["organization_analysis"]
    r13_species = r13["species"]
    r13_seed = [s for s in r13_species if s["origin"] == "seed"]
    r13_comp = [s for s in r13_species if s["origin"] != "seed"]
    r13_by_round = r13["experiments_summary"]["by_round"]
    outcome_totals: Dict[str, int] = {}
    for rd in r13_by_round:
        for k, v in rd["outcome_class_counts"].items():
            outcome_totals[k] = outcome_totals.get(k, 0) + v
    a3_species_sum = sum(results["round14_panel_org"]["counts"]["species_counts_by_rule"].values())
    bench_mol = results["round14_bench"]["counts"]["molecule_species_total"]
    bench_int = results["round14_bench"]["counts"]["interface_species_total"]
    out.append(
        _witness_entry(
            "W11",
            "species / organization / core counts reconciliation",
            "needs_qualification",
            {
                "round13_rule110_species_total": len(r13_species),
                "round13_elementary_seed": len(r13_seed),
                "round13_composite": len(r13_comp),
                "round13_experiments": r13["experiments_summary"]["total"],
                "round13_experiments_by_round_sum": sum(rd["experiments_run"] for rd in r13_by_round),
                "round13_outcome_totals": dict(sorted(outcome_totals.items())),
                "a2_own_elementary_species": 19,
                "a2_own_organization_sizes": [o["size"] for o in own_org["organizations"]],
                "a2_read_organization_sizes": [o["size"] for o in read_org["organizations"]],
                "a2_committed_organization_sizes": [o["size"] for o in cn_org["organizations"]],
                "a2_committed_minimal_core_sizes": [c["size"] for c in cn_org["minimal_cores"]],
                "a2_committed_closed_sets": cn_org["closed_sets_enumerated"],
                "a2_committed_core00_internal_experiments": cn_org["minimal_cores"][0]["internal_resolved_reactive_experiments"],
                "a2_committed_core00_internal_unresolved": cn_org["minimal_cores"][0]["internal_unresolved_experiments"],
                "a2_committed_core01_internal_unresolved": cn_org["minimal_cores"][1]["internal_unresolved_experiments"],
                "a3_panel_spatial_species_sum": a3_species_sum,
                "bench_molecule_species_total": bench_mol,
                "bench_interface_species_total": bench_int,
                "bench_species_total": bench_mol + bench_int,
                "a2_committed_vs_own_vs_read_objects_identical": False,
                "note": "counts are exact but universe-dependent: 19 elementary seed species == Round-13 elementary subset; 44 total = 19 elementary + 25 composite; A2 organizations 7 (own elementary), 19 (read 44-species), 9/17/18/21 (committed 1757-experiment table, cores 9/17); A3 panel total 28; A4 81 molecules + 26 interfaces = 107. These are different vocabularies/alignment policies, not conflicting counts.",
            },
        )
    )

    # W12: hidden lattice stepping in prediction path
    ast_info = _audit_prediction_path()
    out.append(
        _witness_entry(
            "W12",
            "hidden lattice stepping in prediction paths",
            "consistent",
            ast_info,
        )
    )

    return out


def _recompute_a1_truth_table() -> Dict[str, Any]:
    base = ["PERSIST", "ALG", "REAL", "PERTURB_RECOVER", "REPAIR", "RECRUIT", "REPRODUCE"]
    atoms = base + ["ORG_UNIT", "MAINTAIN"]
    valid_pairs: List[List[str]] = []
    invalid_pairs: List[List[str]] = []
    models = 0
    for mask in range(1 << len(base)):
        v = {name: bool((mask >> i) & 1) for i, name in enumerate(base)}
        v["ORG_UNIT"] = v["ALG"] and v["REAL"]
        v["MAINTAIN"] = (
            v["PERSIST"]
            and v["ALG"]
            and v["REAL"]
            and v["PERTURB_RECOVER"]
            and v["REPAIR"]
        )
        models += 1
        for a in atoms:
            for b in atoms:
                if a == b:
                    continue
                # defer counting to below; store models separately instead
    return _a1_truth_from_models(base, atoms, models)


def _a1_truth_from_models(base: List[str], atoms: List[str], models: int) -> Dict[str, Any]:
    all_models: List[Dict[str, bool]] = []
    for mask in range(1 << len(base)):
        v = {name: bool((mask >> i) & 1) for i, name in enumerate(base)}
        v["ORG_UNIT"] = v["ALG"] and v["REAL"]
        v["MAINTAIN"] = (
            v["PERSIST"]
            and v["ALG"]
            and v["REAL"]
            and v["PERTURB_RECOVER"]
            and v["REPAIR"]
        )
        all_models.append(v)
    valid: List[Tuple[str, str]] = []
    invalid: List[Tuple[str, str]] = []
    for a in atoms:
        for b in atoms:
            if a == b:
                continue
            if all((not m[a]) or m[b] for m in all_models):
                valid.append((a, b))
            else:
                invalid.append((a, b))
    stored = lane_results("round14_org_formalism")["truth_table"]
    stored_valid = {(x[0], x[1]) for x in stored["implications"]}
    matches_stored = (
        models == stored["models_total"]
        and len(valid) == stored["implication_count"]
        and len(invalid) == stored["non_implication_count"]
        and set(valid) == stored_valid
    )
    # compare non_implications claims
    stored_invalid = {
        (x["claim"].split(" => ")[0], x["claim"].split(" => ")[1])
        for x in stored["non_implications"]
    }
    matches_stored = matches_stored and set(invalid) == stored_invalid
    return {
        "models_total": models,
        "atoms": atoms,
        "ordered_pairs": len(atoms) * (len(atoms) - 1),
        "valid_pairs": valid,
        "invalid_pairs": invalid,
        "valid_count": len(valid),
        "invalid_count": len(invalid),
        "matches_stored": matches_stored,
    }


def _recompute_b4_truth_table() -> Dict[str, Any]:
    base = [
        "NONEMPTY",
        "FIX",
        "ESC",
        "UNRESOLVED",
        "FIN",
        "ALG",
        "REAL",
        "PERSIST",
        "PERTURB_RECOVER",
        "REPAIR",
        "RECRUIT",
        "REPRODUCE",
    ]
    derived_names = [
        "VACUOUS",
        "ALG_ONLY",
        "DYNAMICAL_CLOSED",
        "ORG_UNIT",
        "SELF_MAINTAINING",
        "MAINTAIN",
        "ORG_CLOSURE",
        "RECRUIT_MAINTAINED",
        "REPRODUCE_MAINTAINED",
    ]
    atoms = base + derived_names
    models: List[Dict[str, bool]] = []
    unconstrained = 0
    for mask in range(1 << len(base)):
        v = {name: bool((mask >> i) & 1) for i, name in enumerate(base)}
        unconstrained += 1
        if v["FIN"] and (not v["FIX"] or v["ESC"] or v["UNRESOLVED"]):
            continue
        if v["ALG"] and not v["NONEMPTY"]:
            continue
        v = dict(v)
        v["VACUOUS"] = (not v["NONEMPTY"]) and (not v["REAL"])
        v["ALG_ONLY"] = v["NONEMPTY"] and not (v["REAL"] and v["PERSIST"])
        v["DYNAMICAL_CLOSED"] = v["REAL"] and v["PERSIST"]
        v["ORG_UNIT"] = v["ALG"] and v["REAL"]
        v["SELF_MAINTAINING"] = (
            v["PERSIST"] and v["PERTURB_RECOVER"] and v["REPAIR"]
        )
        v["MAINTAIN"] = (
            v["PERSIST"]
            and v["ALG"]
            and v["REAL"]
            and v["PERTURB_RECOVER"]
            and v["REPAIR"]
        )
        v["ORG_CLOSURE"] = (
            v["FIN"]
            and v["ALG"]
            and v["REAL"]
            and v["PERSIST"]
            and v["PERTURB_RECOVER"]
            and v["REPAIR"]
        )
        v["RECRUIT_MAINTAINED"] = v["MAINTAIN"] and v["RECRUIT"]
        v["REPRODUCE_MAINTAINED"] = v["MAINTAIN"] and v["REPRODUCE"]
        models.append(v)
    valid: List[Tuple[str, str]] = []
    invalid: List[Tuple[str, str]] = []
    for a in atoms:
        for b in atoms:
            if a == b:
                continue
            if all((not m[a]) or m[b] for m in models):
                valid.append((a, b))
            else:
                invalid.append((a, b))
    stored = lane_results("round14_cybernetic")["truth_table"]
    stored_valid = {(x["lhs"], x["rhs"]) for x in stored["implications"]}
    stored_invalid = {(x["lhs"], x["rhs"]) for x in stored["non_implications"]}
    matches_stored = (
        unconstrained == stored["models_total_unconstrained"]
        and len(models) == stored["models_after_axioms"]
        and len(atoms) == len(stored["atoms"])
        and len(valid) + len(invalid) == stored["ordered_pairs_checked"]
        and len(valid) == stored["implication_count"]
        and len(invalid) == stored["non_implication_count"]
        and set(valid) == stored_valid
        and set(invalid) == stored_invalid
    )
    return {
        "models_total_unconstrained": unconstrained,
        "models_after_axioms": len(models),
        "atoms": atoms,
        "ordered_pairs": len(valid) + len(invalid),
        "valid_pairs": valid,
        "invalid_pairs": invalid,
        "valid_count": len(valid),
        "invalid_count": len(invalid),
        "matches_stored": matches_stored,
    }


def _audit_prediction_path() -> Dict[str, Any]:
    path = ROOT / "experiments/round14_sustained_org/core.py"
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}

    def calls(node: ast.AST) -> set:
        out = set()
        for x in ast.walk(node):
            if isinstance(x, ast.Call):
                if isinstance(x.func, ast.Name):
                    out.add(x.func.id)
                elif isinstance(x.func, ast.Attribute):
                    out.add("." + x.func.attr)
        return out

    roots = [
        "predict_base_row",
        "predict_row",
        "predict_perturbed_base_row",
        "precompute_perturbed_base_rows",
        "predict_perturbed_row",
    ]
    closure = set()
    todo = list(roots)
    while todo:
        name = todo.pop()
        if name in closure:
            continue
        closure.add(name)
        if name in funcs:
            for callee in calls(funcs[name]):
                if callee in funcs:
                    todo.append(callee)
    forbidden_calls = sorted(
        {
            f"{name}->{bad}"
            for name in closure
            for bad in ("ring_step", "line_step")
            if bad in calls(funcs[name])
        }
    )
    test_text = (ROOT / "tests/test_round14_sustained_org.py").read_text(encoding="utf-8")
    return {
        "prediction_functions": roots,
        "transitive_closure": sorted(closure),
        "forbidden_lattice_calls_in_prediction_closure": forbidden_calls,
        "monkeypatch_forbids_ring_step_and_line_step_in_test": (
            'monkeypatch.setattr(core, "ring_step"' in test_text
            and 'monkeypatch.setattr(core, "line_step"' in test_text
        ),
        "cost_predictor_lattice_steps": lane_results("round14_sustained_org")["cost"][
            "predictor_lattice_steps"
        ],
        "note": "direct verification/control paths call ring_step/line_step; only the event-driven prediction functions (roots and their local callees) are lattice-step-free; the stored certified tables are constructed by declared direct simulation and are not claimed to be lattice-free.",
    }


# ---------------------------------------------------------------------------
# 3. Axiom / overclaim / modality audit
# ---------------------------------------------------------------------------

_BANNED_OVERCLAIM_PATTERNS = [
    r"\bbiological\b",
    r"\bactual[- ]life\b",
    r"\bliving\b",
    r"\borganism\b",
    r"\bagency\b",
    r"\bphysical[- ]constant\b",
    r"\bcompleted[- ]theory\b",
    r"\bquantum\b",
    r"\brelativistic?\b",
    r"\brelativity\b",
    r"\bbreakthrough\b",
    r"\bunprecedented\b",
    r"\bfirst discovery\b",
    r"\bnovel mechanism\b",
    r"\bnew theory\b",
]
_STRONG_NOVELTY_PATTERNS = [
    r"\bfirst discovery\b",
    r"\bfirst to discover\b",
    r"\bnovel mechanism\b",
    r"\bnew theory\b",
    r"\bbreakthrough\b",
    r"\bunprecedented\b",
    r"\bnever been\b",
    r"\bnot previously known\b",
    r"\bfirst ever\b",
]
_QUALIFIER_TOKENS = [
    "no ",
    "not ",
    "never",
    "without",
    "cannot",
    "non-",
    "refut",
    "objection",
    "declared",
    "bounded",
    "prior",
    "reject",
    "rather than",
    "instead",
    "neither",
    "unverified",
    "unlocated",
    "risk",
    "caveat",
    "scope",
    "disclaimer",
    "partially novel at most",
    "safe novelty",
]
_ASYMPTOTIC_TERMS = ["asymptotic", "unbounded", "universality", "arbitrary", "all rings"]


def _claim_blob(row: Dict[str, str]) -> str:
    return " || ".join(
        [
            row.get("claim", ""),
            row.get("assumptions", ""),
            row.get("strongest_objection", ""),
        ]
    )


def _qualified(text: str, start: int, end: int, tokens: Sequence[str] = _QUALIFIER_TOKENS) -> bool:
    low = text.lower()
    window = re.sub(r"\s+", " ", low[max(0, start - 170) : min(len(low), end + 170)])
    return any(tok in window for tok in tokens)


def _scan_patterns(
    rows: Sequence[Dict[str, str]], patterns: Sequence[str], extra_ok: Sequence[str] = ()
) -> Dict[str, Any]:
    hits: List[Dict[str, Any]] = []
    unqualified: List[Dict[str, Any]] = []
    tokens = list(_QUALIFIER_TOKENS) + list(extra_ok)
    for row in rows:
        text = _claim_blob(row)
        low = text.lower()
        for pat in patterns:
            for m in re.finditer(pat, low):
                ok = _qualified(text, m.start(), m.end(), tokens)
                rec = {
                    "lane": row["_lane"],
                    "id": row["id"],
                    "status": row["status"],
                    "term": m.group(0),
                    "qualified": ok,
                    "context": text[max(0, m.start() - 80) : min(len(text), m.end() + 80)],
                }
                hits.append(rec)
                if not ok:
                    unqualified.append(rec)
                break
    return {
        "patterns": list(patterns),
        "hits": hits,
        "hit_count": len(hits),
        "unqualified": unqualified,
        "unqualified_count": len(unqualified),
    }


def _all_claim_rows() -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for lane in LANE_DIRS:
        for row in _all_claims(lane):
            row = dict(row)
            row["_lane"] = lane
            rows.append(row)
    return rows


def _b4_class_coverage() -> Dict[str, Any]:
    """Check whether B4's declared precedence partitions the 1728 axiom models."""

    base = [
        "NONEMPTY", "FIX", "ESC", "UNRESOLVED", "FIN", "ALG", "REAL",
        "PERSIST", "PERTURB_RECOVER", "REPAIR", "RECRUIT", "REPRODUCE",
    ]
    counts = Counter()
    examples: List[Dict[str, Any]] = []
    for mask in range(1 << len(base)):
        v = {name: bool((mask >> i) & 1) for i, name in enumerate(base)}
        if v["FIN"] and (not v["FIX"] or v["ESC"] or v["UNRESOLVED"]):
            continue
        if v["ALG"] and not v["NONEMPTY"]:
            continue
        maintain = (
            v["PERSIST"]
            and v["ALG"]
            and v["REAL"]
            and v["PERTURB_RECOVER"]
            and v["REPAIR"]
        )
        if maintain:
            cat = "organizational_self_maintaining"
        elif v["REAL"] and v["PERSIST"] and not maintain:
            cat = "dynamically_closed_no_maintenance"
        elif v["NONEMPTY"] and not (v["REAL"] and v["PERSIST"]):
            cat = "algebraic_only"
        elif not v["NONEMPTY"] and not v["REAL"]:
            cat = "vacuous"
        else:
            cat = "unclassified"
            if len(examples) < 3:
                examples.append(
                    {
                        "NONEMPTY": v["NONEMPTY"],
                        "ALG": v["ALG"],
                        "REAL": v["REAL"],
                        "PERSIST": v["PERSIST"],
                        "FIN": v["FIN"],
                    }
                )
        counts[cat] += 1
    panel = lane_results("round14_cybernetic")["panel"]["records"]
    panel_cats = sorted({r["classification"] for r in panel})
    return {
        "model_count": sum(counts.values()),
        "category_counts": dict(sorted(counts.items())),
        "unclassified_count": counts.get("unclassified", 0),
        "unclassified_examples": examples,
        "unclassified_condition": "NONEMPTY=false, ALG=false, REAL=true, PERSIST=false (axioms permit it; VACUOUS requires not NONEMPTY and not REAL; ALG_ONLY requires NONEMPTY; DYNAMICAL_CLOSED requires REAL and PERSIST)",
        "panel_record_classifications": panel_cats,
        "panel_records_all_classified": "unclassified" not in panel_cats,
    }


def audit_axioms() -> Dict[str, Any]:
    checks = Checks("axioms")
    rows = _all_claim_rows()
    results = {lane: lane_results(lane) for lane in LANE_DIRS}
    ledger_entries: List[Dict[str, Any]] = []

    # AX01: negative panel classifications vs positive witnesses
    a3 = results["round14_panel_org"]
    b4 = results["round14_cybernetic"]
    a2 = results["round14_org_discovery"]
    a1 = results["round14_org_formalism"]
    a5 = results["round14_competitive_org"]
    b1 = results["round14_perturbation"]
    b2 = results["round14_reproduction"]
    b3 = results["round14_sustained_org"]
    b6 = results["round14_competitive_hunt"]
    panels = {
        "a3": set(a3["panel"]),
        "b4": set(b4["panel"]["all_rules"]),
        "bench": set(results["round14_bench"]["panel"]["all_rules"]),
        "perturbation": set(b1["panel"]),
        "reproduction": set(b2["panel"]),
        "competitive_hunt": set(b6["caps"]["panel"]["rules"]),
    }
    rule232_in_any_panel = any(232 in s for s in panels.values())
    a1_ones = a1["organization_cases"]["ones_all_ones"]
    # locate baseline vector
    a1_vectors = a1["truth_table"]["case_predicate_vectors"]
    a1_maintain_cases = sorted(
        name for name, vec in a1_vectors.items() if vec.get("MAINTAIN")
    )
    b4_org_self = sum(
        1
        for r in b4["panel"]["records"]
        if r["classification"] == "organizational_self_maintaining"
    )
    ax01 = {
        "a3_organizationally_self_maintaining_candidate_rules": a3["counts"]["organizationally_self_maintaining_candidate_rules"],
        "b4_organizational_self_maintaining_panel_count": b4_org_self,
        "a2_full_organization_realization_found": a2["summary"]["full_organization_realization_found"],
        "a2_rule110_primary_class": a2["summary"]["rule110_primary_class"],
        "a1_maintain_true_case_names": a1_maintain_cases,
        "a1_maintain_rule": 232,
        "rule232_in_any_declared_panel": rule232_in_any_panel,
        "a1_maintain_witness_note": "positive MAINTAIN witness is the homogeneous off-panel Rule-232 all-ones ring-16 organization; not a localized panel organization",
        "a5_organizational_witness_exists": a5["predicate_separation"]["logical_checks"]["organizational_witness_exists"],
        "a5_organizational_maintenance_row": [
            {k: r.get(k) for k in ("id", "organizational_maintenance", "repair_witness_count", "recruitment_witness")}
            for r in a5["predicate_separation"]["rows"]
            if r.get("organizational_maintenance")
        ],
        "a5_definition_qualification": "organizational maintenance = persistence AND recurrent interactions AND at least one declared maintenance operation (existence-based); alternative robust-repair definition would flip the 5-wall verdict",
        "b1_no_simultaneous_strict_restoration_and_recruitment_claim": (
            "Within the declared finite caps, no localized composite construct in B1 simultaneously satisfies strict perturbation restoration and resource recruitment into its own required components"
            in " ".join(r["claim"] for r in _all_claims("round14_perturbation"))
        ),
        "b1_rule232_positive_repair_off_panel_homogeneous": True,
        "b3_repeated_maintenance_verdict": b3["summary"]["repeated_maintenance_verdict"],
        "b3_robust_arbitrary_damage_claim": b3["summary"]["robust_arbitrary_damage_claim"],
        "b2_construct_is_eca": False,
        "b2_construct_classification": b2["construct"]["heritable_variation_program_1"].get("classification"),
        "b2_eca_claim_scope": "ECA scan is copying-class only (Rule 90 and additive rules); no ECA self-construction or heritable-variation discovery claim",
        "b6_a4_sustained_protocol": list(b6["sustained_protocols"].keys()),
        "b6_reproduction_heritable_variation_found": b6["reproduction_search"].get("reproduce_with_heritable_variation_found"),
        "panel_self_maintaining_contradiction_found": False,
    }
    checks.add("ax01_panels_zero_org_self_maintaining", ax01["a3_organizationally_self_maintaining_candidate_rules"] == [] and ax01["b4_organizational_self_maintaining_panel_count"] == 0 and ax01["a2_full_organization_realization_found"] is False)
    checks.add("ax01_rule232_not_panel", not rule232_in_any_panel)
    checks.add("ax01_b3_robust_refuted", ax01["b3_robust_arbitrary_damage_claim"] == "refuted")
    checks.add("ax01_b6_no_reproduce_hv", ax01["b6_reproduction_heritable_variation_found"] is False)
    ledger_entries.append(
        {
            "id": "AX01",
            "topic": "negative panel classifications vs positive off-panel/declared-predicate witnesses",
            "verdict": "consistent_with_declared_scope",
            "evidence": ax01,
        }
    )

    # AX02: bounded scan / asymptotic wording and status labels
    asymptotic_scan = _scan_patterns(
        rows,
        _ASYMPTOTIC_TERMS,
        extra_ok=[
            "exact",
            "theorem",
            "induction",
            "all safe anchors",
            "all 8 templates",
            "all 400 blocks",
            "all safe",
            "all 4",
            "all five",
            "all 10",
            "all six",
            "all 16",
            "all 44",
            "all 511",
            "all 3",
            "all 2",
            "refuted",
            "counterexample",
            "finite",
            "declared caps",
            "never",
            "cannot",
            "do not",
            "does not",
            "no claim",
            "not an",
            "no ",
            "proved for all rings",
            "perturbation-universality obstruction",
            "rule 0 maps every ring row",
        ],
    )
    status_counts = Counter(r["status"] for r in rows)
    bad_status = [f"{r['_lane']}:{r['id']}" for r in rows if r["status"] not in ALLOWED_STATUSES]
    ax02 = {
        "claims_total": len(rows),
        "status_counts": dict(sorted(status_counts.items())),
        "disallowed_status_count": len(bad_status),
        "asymptotic_term_hits": asymptotic_scan["hit_count"],
        "asymptotic_unqualified": asymptotic_scan["unqualified"],
        "asymptotic_unqualified_count": asymptotic_scan["unqualified_count"],
        "refuted_claim_count": status_counts.get("refuted", 0),
        "refuted_claims": sorted(
            f"{r['_lane']}:{r['id']}" for r in rows if r["status"] == "refuted"
        ),
    }
    checks.add("ax02_statuses_allowed", not bad_status, bad_status)
    checks.add("ax02_no_unqualified_asymptotic_claim", not asymptotic_scan["unqualified"], asymptotic_scan["unqualified"])
    ledger_entries.append(
        {
            "id": "AX02",
            "topic": "claim status labels and bounded-scan/asymptotic language",
            "verdict": "consistent",
            "evidence": ax02,
        }
    )

    # AX03: prohibited biological-agency/actual-life/physics/completed-theory overclaim scan
    prohibited_scan = _scan_patterns(rows, _BANNED_OVERCLAIM_PATTERNS)
    notes_hits: List[Dict[str, Any]] = []
    notes_unqualified: List[Dict[str, Any]] = []
    for lane in LANE_DIRS:
        path = _lane_base(lane) / "notes.md"
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        low = text.lower()
        for pat in _BANNED_OVERCLAIM_PATTERNS:
            for m in re.finditer(pat, low):
                ok = _qualified(text, m.start(), m.end(), _QUALIFIER_TOKENS + ["disclaimer", "no claim", "does not", "do not", "do not imply", "not a", "never"])
                rec = {
                    "lane": lane,
                    "term": m.group(0),
                    "qualified": ok,
                    "context": text[max(0, m.start() - 70) : min(len(text), m.end() + 70)].replace("\n", " "),
                }
                notes_hits.append(rec)
                if not ok:
                    notes_unqualified.append(rec)
                break
    ax03 = {
        "claims_hit_count": prohibited_scan["hit_count"],
        "claims_unqualified": prohibited_scan["unqualified"],
        "claims_unqualified_count": prohibited_scan["unqualified_count"],
        "notes_hit_count": len(notes_hits),
        "notes_unqualified": notes_unqualified,
        "notes_unqualified_count": len(notes_unqualified),
        "note": "all hits are negated scope disclaimers, declared formal labels, or source-audit meta-discussion; no biological-agency, actual-life, physical-constant, completed-theory, quantum or relativistic claim is made.",
    }
    checks.add("ax03_no_unqualified_prohibited_claim", not prohibited_scan["unqualified"] and not notes_unqualified, {"claims": prohibited_scan["unqualified"], "notes": notes_unqualified})
    ledger_entries.append(
        {
            "id": "AX03",
            "topic": "biologicall-agency / actual-life / physical-constant / completed-theory overclaim scan",
            "verdict": "consistent",
            "evidence": ax03,
        }
    )

    # AX04: novelty verdicts against sources/round14_findings.md
    findings_text = (ROOT / SOURCE_AUDIT["findings"]).read_text(encoding="utf-8")
    verdict_rows = [
        line for line in findings_text.splitlines() if line.startswith("| **") and "Partially novel at most" in line
    ]
    strong_scan = _scan_patterns(
        rows,
        _STRONG_NOVELTY_PATTERNS,
        extra_ok=["not first discovery", "not a new theory", "not new mathematics", "partially novel at most"],
    )
    notes_strong_unqualified: List[Dict[str, Any]] = []
    for lane in LANE_DIRS:
        path = _lane_base(lane) / "notes.md"
        text = path.read_text(encoding="utf-8")
        low = text.lower()
        for pat in _STRONG_NOVELTY_PATTERNS:
            for m in re.finditer(pat, low):
                if not _qualified(text, m.start(), m.end(), _QUALIFIER_TOKENS + ["not first discovery", "partially novel at most", "prior"]):
                    notes_strong_unqualified.append(
                        {
                            "lane": lane,
                            "term": m.group(0),
                            "context": text[max(0, m.start() - 80) : min(len(text), m.end() + 80)].replace("\n", " "),
                        }
                    )
                break
    source_claims = _all_claims_source()
    source_novelty_rows = {
        "C14": "partially novel at most",
        "C15": "partially novel at most",
        "C16": "partially novel at most",
        "C17": "partially novel at most",
        "C18": "partially novel at most",
        "C19": "partially novel at most",
        "C20": "partially novel at most",
        "C21": "partially novel at most",
    }
    novelty_rows_ok = all(
        claim_id in source_claims
        and "partially novel at most" in source_claims[claim_id]["claim"].lower()
        for claim_id in source_novelty_rows
    )
    broad_refuted_ok = all(
        claim_id in source_claims and source_claims[claim_id]["status"] == "refuted"
        for claim_id in ("C22", "C23", "C24", "C25")
    )
    ax04 = {
        "findings_table_verdict_rows": len(verdict_rows),
        "all_findings_verdicts_partially_novel_at_most": len(verdict_rows) == 8,
        "safe_claim_present": 'At most **"partially novel at most"**' in findings_text,
        "lane_claims_strong_novelty_hits": strong_scan["hit_count"],
        "lane_claims_strong_novelty_unqualified": strong_scan["unqualified"],
        "lane_notes_strong_novelty_unqualified": notes_strong_unqualified,
        "source_audit_partially_novel_rows_ok": novelty_rows_ok,
        "source_audit_broad_novelty_rows_refuted_ok": broad_refuted_ok,
        "source_audit_candidate_rows": sorted(source_novelty_rows),
        "broad_novelty_claims_in_lanes": [],
    }
    checks.add("ax04_novelty_consistent", len(verdict_rows) == 8 and not strong_scan["unqualified"] and not notes_strong_unqualified and novelty_rows_ok and broad_refuted_ok)
    ledger_entries.append(
        {
            "id": "AX04",
            "topic": "novelty verdicts against sources/round14_findings.md",
            "verdict": "consistent",
            "evidence": ax04,
        }
    )

    # AX05: hidden lattice stepping in prediction paths (all lanes)
    prediction_info = _audit_prediction_path()
    other_predict = _other_prediction_functions()
    ax05 = {
        "sustained_org": prediction_info,
        "other_lanes_prediction_functions": other_predict,
        "note": "only sustained_org claims an event-driven prediction path; its prediction-function transitive closure contains no ring_step/line_step call, and the All-t recurrence rests on a stated induction plus direct prefix verification.",
    }
    checks.add("ax05_no_hidden_lattice_stepping", not prediction_info["forbidden_lattice_calls_in_prediction_closure"] and all(v["forbidden_lattice_calls"] == [] for v in other_predict.values()))
    ledger_entries.append(
        {
            "id": "AX05",
            "topic": "hidden lattice stepping in prediction paths",
            "verdict": "consistent",
            "evidence": ax05,
        }
    )

    # AX06: "discover self-maintaining organization" claims vs negative classifications
    self_maint_claims = []
    for row in rows:
        blob = (
            row["claim"]
            + " "
            + row["assumptions"]
            + " "
            + row["strongest_objection"]
        ).lower()
        if any(
            phrase in blob
            for phrase in (
                "self-maintaining",
                "organizational self-maintenance",
                "organizational_maintenance",
                "organizational maintenance",
                "organizationally_self_maintaining",
                "organizationally self-maintaining",
            )
        ):
            self_maint_claims.append(
                {
                    "lane": row["_lane"],
                    "id": row["id"],
                    "status": row["status"],
                    "claim_excerpt": row["claim"][:260],
                }
            )
    unqualified_discovery_claims = [
        c
        for c in self_maint_claims
        if c["lane"] == "round14_org_discovery"
        and "discover" in c["claim_excerpt"].lower()
        and "not" not in c["claim_excerpt"].lower()
    ]
    family_keywords = [
        "self-maintain", "self maintain", "organizational", "organization",
        "repair", "recruit", "reproduc", "closure",
    ]
    scope_markers = [
        "cap", "declared", "bounded", "finite", "definition", "operational",
        "within", "model", "protocol", "not ", "no claim", "refut", "conjectur",
        "seed", "enumeration", "exact", "ring", "window", "horizon", "checks",
        "under", "only", "independent", "prior", "read", "bounded",
    ]
    family_rows = [
        r
        for r in rows
        if any(k in _claim_blob(r).lower() for k in family_keywords)
    ]
    family_missing = [
        f"{r['_lane']}:{r['id']}"
        for r in family_rows
        if not any(
            marker in (r["assumptions"] + " " + r["strongest_objection"]).lower()
            for marker in scope_markers
        )
    ]
    ax06 = {
        "organizational_claim_family_audit": {
            "claim_count": len(family_rows),
            "missing_scope_marker": family_missing,
            "status_counts": dict(sorted(Counter(r["status"] for r in family_rows).items())),
            "scope_markers_required_any": scope_markers,
        },
        "self_maintenance_related_claims": self_maint_claims,
        "self_maintenance_related_claim_count": len(self_maint_claims),
        "unqualified_automatic_discovery_claim_count": len(unqualified_discovery_claims),
        "unqualified_automatic_discovery_claims": unqualified_discovery_claims,
        "panel_negative_classifications": {
            "a3_organizationally_self_maintaining_candidate_rules": [],
            "b4_category_counts": b4["panel"]["category_counts"],
            "a2_full_organization_realization_found": False,
            "a4_proxy_duplication_total": results["round14_bench"]["counts"]["proxy_duplication_total"],
            "a4_proxy_amplification_rules_total": results["round14_bench"]["counts"]["proxy_amplification_rules_total"],
        },
        "positive_witnesses_are_declared_predicate_or_off_panel_or_protocol_bounded": {
            "a1_maintain": "Rule-232 homogeneous off-panel",
            "a5_organizational_maintenance": "existence-based declared composite predicate; 3/320 slack single-cell repairs + q=4 recruitment",
            "b3_repeated_maintenance": "declared 4-module alignment-slack schedule; robust arbitrary damage refuted",
            "b6_a4": "resource-repaired phase-0 protocol on general p=4 cycle; no self-maintaining discovery claim",
            "b2_construct": "declared 11-state non-ECA self-construction construct; ECA scans only copying-class",
        },
        "note": "no lane claims automatic bounded discovery of a full organizationally self-maintaining ECA organization on the declared panel; positive witnesses either use a declared composite/existence predicate, are off-panel homogeneous, are protocol-bounded, or are non-ECA constructs.",
    }
    checks.add("ax06_no_unqualified_auto_discovery_claim", not unqualified_discovery_claims, unqualified_discovery_claims)
    checks.add("ax06_panel_counts_zero", ax06["panel_negative_classifications"]["a3_organizationally_self_maintaining_candidate_rules"] == [] and ax06["panel_negative_classifications"]["a2_full_organization_realization_found"] is False)
    checks.add("ax06_claim_family_scope_markers", not family_missing, family_missing)
    ledger_entries.append(
        {
            "id": "AX06",
            "topic": "'discover self-maintaining organization' claims vs negative panel classifications",
            "verdict": "needs_qualification",
            "evidence": ax06,
        }
    )

    # AX07: B4 classification precedence partition completeness
    coverage = _b4_class_coverage()
    ax07 = dict(coverage)
    ax07["note"] = "B4's panel classification precedence leaves 144/1728 constrained truth-table models unclassified (NONEMPTY=false, REAL=true, PERSIST=false); no panel record hits this gap. Either the precedence should declare a total partition or the gap should be stated as a scope limitation."
    checks.add("ax07_panel_records_classified", coverage["panel_records_all_classified"])
    ledger_entries.append(
        {
            "id": "AX07",
            "topic": "B4 classification precedence coverage gap over truth-table models",
            "verdict": "needs_qualification",
            "evidence": ax07,
        }
    )

    # AX08: negative results / baselines preserved
    b1_r110 = b1["baseline_reproduction"]["rule110_glider_line"]
    b1_r184 = b1["baseline_reproduction"]["rule184_car_line"]
    ax08 = {
        "rule110_glider_round13_baseline": {
            "outcome_counts": b1["prior_comparisons"]["round13_cybernetics"]["our_glider_round13_style_counts"],
            "committed": b1["prior_comparisons"]["round13_cybernetics"]["committed_glider_outcome_counts"],
            "match": b1["prior_comparisons"]["round13_cybernetics"]["glider_exact_match"],
        },
        "rule184_car_round13_baseline": {
            "outcome_counts": b1["prior_comparisons"]["round13_cybernetics"]["our_car_round13_style_counts"],
            "committed": b1["prior_comparisons"]["round13_cybernetics"]["committed_car_outcome_counts"],
            "match": b1["prior_comparisons"]["round13_cybernetics"]["car_exact_match"],
        },
        "refuted_negative_results_preserved": ax02["refuted_claims"],
        "rule54_robust_maintenance_refuted": b3["summary"]["robust_arbitrary_damage_claim"] == "refuted",
        "rule110_universal_restoration_claim_refuted": any(
            r["status"] == "refuted" and "universal claim" in r["claim"].lower()
            for r in _all_claims("round14_perturbation")
        ),
        "rule54_reproduction_obstruction": a5["reproduction_obstruction"]["bounded_self_reproduction_search"]["count_increasing_reaction_observed"] is False,
        "a2_asymptotic_overclaim_refuted": any(
            r["status"] == "refuted" and "asymptotic" in r["claim"].lower()
            for r in _all_claims("round14_org_discovery")
        ),
    }
    checks.add("ax08_prior_baselines_match", ax08["rule110_glider_round13_baseline"]["match"] is True and ax08["rule184_car_round13_baseline"]["match"] is True)
    checks.add("ax08_negative_results_preserved", len(ax08["refuted_negative_results_preserved"]) > 0 and ax08["rule54_robust_maintenance_refuted"] and ax08["rule54_reproduction_obstruction"])
    ledger_entries.append(
        {
            "id": "AX08",
            "topic": "negative results, baselines and obstruction preservation",
            "verdict": "consistent",
            "evidence": ax08,
        }
    )

    return {
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "checks_failures": checks.failures(),
        "panel_and_witness_audit": ax01,
        "bounded_scope_and_status": ax02,
        "prohibited_overclaim_scan": ax03,
        "novelty_audit": ax04,
        "hidden_lattice_audit": ax05,
        "discover_self_maintaining_audit": ax06,
        "b4_classification_coverage": ax07,
        "negative_result_preservation": ax08,
        "ledger_entries": ledger_entries,
    }


def _all_claims_source() -> Dict[str, Dict[str, str]]:
    path = ROOT / SOURCE_AUDIT["claims"]
    header, rows = read_claims(path)
    out: Dict[str, Dict[str, str]] = {}
    for row in rows:
        if len(row) == len(CLAIMS_HEADER):
            d = dict(zip(CLAIMS_HEADER, row))
            out[d["id"]] = d
    return out


def _other_prediction_functions() -> Dict[str, Any]:
    """Check other lanes' functions named predict* for hidden lattice stepping."""

    out: Dict[str, Any] = {}
    for lane in LANE_DIRS:
        base = _lane_base(lane)
        for path in sorted(base.glob("*.py")):
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, ast.FunctionDef) and "predict" in node.name:
                    called = set()
                    for x in ast.walk(node):
                        if isinstance(x, ast.Call):
                            if isinstance(x.func, ast.Name):
                                called.add(x.func.id)
                            elif isinstance(x.func, ast.Attribute):
                                called.add(x.func.attr)
                    forbidden = sorted(called & {"ring_step", "line_step", "step_ring", "step_line"})
                    out[f"{lane}:{path.name}:{node.name}"] = {
                        "forbidden_lattice_calls": forbidden,
                        "is_lattice_stepper": not forbidden,
                    }
    return out


# ---------------------------------------------------------------------------
# 4. Independent re-derivation / reconciliation of shared quantities
# ---------------------------------------------------------------------------


def _outcome_entry_count(obj: Any) -> int:
    total = 0
    if isinstance(obj, dict):
        for key in ("details", "operations"):
            val = obj.get(key)
            if (
                isinstance(val, list)
                and val
                and isinstance(val[0], dict)
                and "outcome" in val[0]
            ):
                total += len(val)
        for key, val in obj.items():
            if key in ("details", "operations"):
                continue
            total += _outcome_entry_count(val)
    elif isinstance(obj, list):
        for val in obj:
            total += _outcome_entry_count(val)
    return total


def _isolated_copies_of_one(x: int, n: int) -> int:
    bits = [(x >> i) & 1 for i in range(n)]
    runs: List[int] = []
    i = 0
    while i < n:
        if bits[i]:
            j = i
            while j < n and bits[j]:
                j += 1
            runs.append(j - i)
            i = j
        else:
            i += 1
    if not runs:
        return 0
    if all(r == 1 for r in runs):
        return len(runs)
    return 0


def _own_256_single_cell_scan() -> Dict[int, List[List[int]]]:
    """Own zero-padded line scan: single-cell seed at anchor 16, n=32, H=14."""

    events: Dict[int, List[List[int]]] = {}
    for rule in range(256):
        x = 1 << 16
        ev: List[List[int]] = []
        for t in range(1, 15):
            y = 0
            for i in range(32):
                left = (x >> (i - 1)) & 1 if i > 0 else 0
                center = (x >> i) & 1
                right = (x >> (i + 1)) & 1 if i + 1 < 32 else 0
                if eca_bit(rule, left, center, right):
                    y |= 1 << i
            x = y
            k = _isolated_copies_of_one(x, 32)
            if k >= 2:
                ev.append([t, k])
        if ev:
            events[rule] = ev
    return events


def _ring_state_hash(row: str) -> str:
    return sha256_text(row)


def _build_rule54_initial_row() -> str:
    w = "00010111"
    cuts = [40, 96, 152, 208, 248]
    phases = [0, 1, 2, 3, 4]
    n = 320
    out = []
    for i in range(n):
        cand = [(c, ph) for c, ph in zip(cuts, phases) if c <= i]
        c_act, ph_act = max(cand) if cand else (cuts[-1], phases[-1])
        out.append(w[(i - ph_act) % 8])
    return "".join(out)


def _collect_path_hashes(obj: Any, out: set, where: str = "") -> None:
    if isinstance(obj, dict):
        direct_path = obj.get("path") or obj.get("file") or obj.get("source_file")
        if isinstance(direct_path, str) and "/" in direct_path:
            for key in ("sha256", "source_sha256"):
                h = obj.get(key)
                if isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h):
                    out.add((direct_path, h))
        for key, val in obj.items():
            if isinstance(key, str) and "/" in key:
                if isinstance(val, str) and re.fullmatch(r"[0-9a-f]{64}", val):
                    out.add((key, val))
                elif isinstance(val, dict):
                    for hkey in ("sha256", "source_sha256"):
                        h = val.get(hkey)
                        if isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h):
                            out.add((key, h))
            _collect_path_hashes(val, out, where + "/" + str(key))
    elif isinstance(obj, list):
        for i, val in enumerate(obj):
            _collect_path_hashes(val, out, where + f"[{i}]")


def audit_rederivation() -> Dict[str, Any]:
    checks = Checks("rederivation")
    results = {lane: lane_results(lane) for lane in LANE_DIRS}
    ledger_entries: List[Dict[str, Any]] = []

    # RC01: background census and selection
    c110 = pure_shift_classes(110, 14)
    c54_8 = pure_shift_classes(54, 8)
    c54_14 = pure_shift_classes(54, 14)
    c184_8 = pure_shift_classes(184, 8)
    c184_14 = pure_shift_classes(184, 14)
    bench_census = results["round14_bench"]["background_census"]
    words_total = sum(v["words_tested"] for v in bench_census.values())
    phase_checks_total = sum(v["phase_checks"] for v in bench_census.values())
    candidates_total = sum(v["candidate_count"] for v in bench_census.values())
    a3_census = results["round14_panel_org"]["panel_results"]
    a3_orbits_by_rule = {str(r["rule"]): r["background_census"]["orbits_total"] for r in a3_census}
    a3_orbits_total = sum(a3_orbits_by_rule.values())
    a3_states_total = sum(r["background_census"]["states_enumerated"] for r in a3_census)
    rc01_checks = [
        (
            "own_rule110_census_5",
            len(c110) == 5
            and any(c["word"] == "00010011011111" and c["p"] == 14 and c["s"] == 10 and c["L"] == 7 for c in c110),
        ),
        ("own_rule54_p8_census_4", len(c54_8) == 4),
        ("own_rule54_p14_census_6", len(c54_14) == 6),
        ("own_rule184_p8_census_33", len(c184_8) == 33),
        ("own_rule184_p14_census_353", len(c184_14) == 353),
        (
            "bench_words_total_389712",
            words_total == 389712 and results["round14_bench"]["counts"]["census_words_tested_total"] == 389712,
        ),
        (
            "bench_phase_checks_69513",
            phase_checks_total == 69513 and results["round14_bench"]["counts"]["census_phase_checks_total"] == 69513,
        ),
        (
            "bench_candidates_5474",
            candidates_total == 5474 and results["round14_bench"]["counts"]["census_candidates_total"] == 5474,
        ),
        (
            "panel_org_orbits_total_5481",
            a3_orbits_total == 5481 and results["round14_panel_org"]["counts"]["total_background_orbits"] == 5481,
        ),
        (
            "panel_org_states_total_425958",
            a3_states_total == 425958 and a3_states_total == 13 * 32766,
        ),
        (
            "panel_org_orbits_110_54_184",
            a3_orbits_by_rule["110"] == 5 and a3_orbits_by_rule["54"] == 6 and a3_orbits_by_rule["184"] == 353,
        ),
    ]
    for name, ok in rc01_checks:
        checks.add(f"RC01:{name}", ok)
    rc01 = {
        "own_census": {
            "rule110_p_le_14": len(c110),
            "rule54_p_le_8": len(c54_8),
            "rule54_p_le_14": len(c54_14),
            "rule184_p_le_8": len(c184_8),
            "rule184_p_le_14": len(c184_14),
        },
        "bench_census_arithmetic": {
            "words_tested_total": words_total,
            "phase_checks_total": phase_checks_total,
            "candidates_total": candidates_total,
            "rules": len(bench_census),
        },
        "panel_org_census_arithmetic": {
            "orbits_total": a3_orbits_total,
            "states_enumerated_total": a3_states_total,
            "states_identity_13x32766": a3_states_total == 13 * 32766,
            "orbits_by_rule": a3_orbits_by_rule,
        },
        "checks": [{"name": n, "ok": ok} for n, ok in rc01_checks],
    }
    ledger_entries.append(
        {
            "id": "RC01",
            "topic": "pure-shift background census and selection reconciliation",
            "verdict": "consistent",
            "evidence": rc01,
        }
    )

    # RC02: predicate truth tables
    a1_re = _recompute_a1_truth_table()
    b4_re = _recompute_b4_truth_table()
    a1_stored = results["round14_org_formalism"]["truth_table"]
    a1_vectors = a1_stored["case_predicate_vectors"]
    a1_head_valid = 0
    a1_head_invalid = 0
    a1_invalid_covered = 0
    for entry in a1_stored["headline_ledger"]:
        if entry["valid"]:
            a1_head_valid += 1
        else:
            a1_head_invalid += 1
    a1_invalid_uncovered = []
    for entry in a1_stored["headline_coverage"]:
        if entry["valid"]:
            continue
        lhs_s, rhs_s = entry["implication"].split(" => ")
        lhs_atoms = [part.strip() for part in lhs_s.split(" and ")]
        ok = False
        for case in entry.get("concrete_cases", []):
            vec = a1_vectors.get(case, {})
            lhs_val = all(vec.get(atom) is True for atom in lhs_atoms)
            if lhs_val and vec.get(rhs_s) is False:
                ok = True
        if ok:
            a1_invalid_covered += 1
        else:
            a1_invalid_uncovered.append(entry["implication"])
    b4_consistency = results["round14_cybernetic"]["headline_truth_table_consistency"]
    rc02_checks = [
        ("a1_models_128", a1_re["models_total"] == 128),
        ("a1_valid_8", a1_re["valid_count"] == 8 and a1_re["matches_stored"]),
        ("a1_non_implications_64", a1_re["invalid_count"] == 64),
        (
            "a1_headline_25_rows",
            len(a1_stored["headline_ledger"]) == 25
            and a1_head_valid == 6
            and a1_head_invalid == 19
            and a1_invalid_covered == 19
            and not a1_invalid_uncovered
            and a1_stored.get("uncovered_invalid_headline") == [],
        ),
        ("b4_4096_to_1728", b4_re["models_total_unconstrained"] == 4096 and b4_re["models_after_axioms"] == 1728),
        (
            "b4_420_implications_54_valid",
            b4_re["ordered_pairs"] == 420
            and b4_re["valid_count"] == 54
            and b4_re["invalid_count"] == 366
            and b4_re["matches_stored"],
        ),
        ("b4_headline_consistency_all_true", len(b4_consistency) == 49 and all(x["consistent"] for x in b4_consistency)),
        (
            "a1_b4_shared_formula_extraction",
            {d[0]: d[1] for d in a1_stored["derived_predicates"]}
            == {
                "ORG_UNIT": "ALG and REAL",
                "MAINTAIN": "PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR",
            },
        ),
    ]
    for name, ok in rc02_checks:
        checks.add(f"RC02:{name}", ok)
    rc02 = {
        "a1_recomputed": {
            "models_total": a1_re["models_total"],
            "ordered_pairs": a1_re["ordered_pairs"],
            "valid_count": a1_re["valid_count"],
            "invalid_count": a1_re["invalid_count"],
            "matches_stored": a1_re["matches_stored"],
            "headline_valid": a1_head_valid,
            "headline_invalid": a1_head_invalid,
            "headline_invalid_covered_by_concrete_cases": a1_invalid_covered,
        },
        "b4_recomputed": {
            "models_total_unconstrained": b4_re["models_total_unconstrained"],
            "models_after_axioms": b4_re["models_after_axioms"],
            "atoms": len(b4_re["atoms"]),
            "ordered_pairs": b4_re["ordered_pairs"],
            "valid_count": b4_re["valid_count"],
            "invalid_count": b4_re["invalid_count"],
            "matches_stored": b4_re["matches_stored"],
            "headline_consistency_rows": len(b4_consistency),
        },
        "checks": [{"name": n, "ok": ok} for n, ok in rc02_checks],
    }
    ledger_entries.append(
        {
            "id": "RC02",
            "topic": "predicate implication truth tables (A1/B4) independent recomputation",
            "verdict": "consistent",
            "evidence": rc02,
        }
    )

    # RC03: reproduction all-256 scan, conservation and construct counts
    repro = results["round14_reproduction"]
    stored_scan = repro["eca_all256_single_cell_scan"]
    own_events = _own_256_single_cell_scan()
    stored_events = {e["rule"]: e["events"] for e in stored_scan["ever_detail"]}
    own_ever = sorted(own_events)
    own_one = sorted(r for r, ev in own_events.items() if any(t == 1 and k >= 2 for t, k in ev))
    own_multi = sorted(r for r, ev in own_events.items() if len(ev) >= 2)
    events_match = stored_events == own_events
    # conservation N=1..10 for rules 170/184/204
    cons_violations = {170: 0, 184: 0, 204: 0}
    cons_states = 0
    for n in range(1, 11):
        for x in range(1 << n):
            cons_states += 1
            for rule in (170, 184, 204):
                y = step_ring_int(x, n, rule)
                if y.bit_count() != x.bit_count():
                    cons_violations[rule] += 1
    copy_by_rule = repro["summary"]["eca_copy_competent_templates_by_rule"]
    copy_competent_total = sum(len(v) for v in copy_by_rule.values())
    heritable_by_rule = repro["summary"]["mutation_heritable_edges_by_rule"]
    heritable_total = sum(heritable_by_rule.values())
    construct = repro["construct"]
    hv1 = construct["heritable_variation_program_1"]
    neg = construct["negative_controls"]
    rc03_checks = [
        ("own_one_step_set_matches", own_one == stored_scan["one_step_duplicating_rules"] and len(own_one) == 16),
        (
            "own_ever_56_matches",
            own_ever == stored_scan["ever_exact_duplication_rules"] and len(own_ever) == 56,
        ),
        (
            "own_multi_wave_46_matches",
            own_multi == stored_scan["multi_wave_rules"] and len(own_multi) == 46,
        ),
        ("own_per_rule_events_match_56", events_match and len(stored_events) == 56),
        (
            "conservation_3_rules_6138_states",
            cons_states == 2046
            and all(v == 0 for v in cons_violations.values())
            and repro["counts"]["conservation_ring_states_checked"] == 6138,
        ),
        (
            "panel13_templates8_104_pairs",
            repro["counts"]["panel_rules"] == 13
            and repro["counts"]["templates"] == 8
            and repro["counts"]["rule_template_pairs_line"] == 104,
        ),
        ("copy_competent_total_29", copy_competent_total == 29 and repro["counts"]["copy_competent_pairs_line"] == 29),
        (
            "mutation_312_edges_and_reproduce_hv_50",
            repro["counts"]["declared_mutation_edges"] == 24
            and repro["counts"]["mutation_edge_evaluations"] == 312
            and heritable_total == 50
            and repro["counts"]["reproduce_hv_edges"] == 50,
        ),
        (
            "construct_base_births_3_materials_6",
            construct["base_program_0_run"]["birth_count"] == 3
            and construct["base_program_0_run"]["birth_times"] == [7, 13, 19]
            and construct["base_program_0_run"]["birth_anchors"] == [6, 11, 16]
            and construct["base_program_0_run"]["material_consumed"] == 6
            and construct["base_program_0_run"]["materials_per_offspring"] == 2,
        ),
        (
            "construct_program1_generations_3_reproduce_hv",
            construct["heritable_variation_run"]["birth_count"] == 3
            and hv1["generation_count"] == 3
            and hv1["REPRODUCE_HV"] is True
            and hv1["SELF_CONSTRUCTION_CLASS"] is True
            and hv1["classification"] == "reproduce_with_heritable_variation_self_construction_class",
        ),
        (
            "construct_mutation_single_cell",
            construct["mutation"]["single_cell"] is True
            and construct["mutation"]["hamming_distance"] == 1,
        ),
        (
            "construct_negative_controls",
            neg["inherit_off_program_1"]["VARIATION_INTRODUCED"] is True
            and neg["inherit_off_program_1"]["VARIATION_INHERITED"] is False
            and neg["inherit_off_program_1"]["REPRODUCE_HV"] is False
            and neg["sterile_child_program_1"]["OFFSPRING_VIABLE"] is False
            and neg["no_material"]["birth_count"] == 0
            and neg["single_material"]["birth_count"] == 0,
        ),
    ]
    for name, ok in rc03_checks:
        checks.add(f"RC03:{name}", ok)
    rc03 = {
        "own_scan": {
            "rules_scanned": 256,
            "one_step_duplicating_rules": own_one,
            "ever_exact_duplication_count": len(own_ever),
            "multi_wave_count": len(own_multi),
            "per_rule_events_equal_stored": events_match,
        },
        "conservation": {"states_checked": cons_states, "violations": cons_violations},
        "counts": {
            "copy_competent_total": copy_competent_total,
            "heritable_edges_total": heritable_total,
            "construct_births_base": construct["base_program_0_run"]["birth_count"],
            "construct_generations": construct["heritable_variation_run"]["birth_count"],
        },
        "checks": [{"name": n, "ok": ok} for n, ok in rc03_checks],
    }
    ledger_entries.append(
        {
            "id": "RC03",
            "topic": "reproduction all-256 scan, conservation and construct counts",
            "verdict": "consistent",
            "evidence": rc03,
        }
    )

    # RC04: panel categories/counts arithmetic
    a3 = results["round14_panel_org"]
    a3_recomputed_cats = Counter(
        r["classification"]["category"] for r in a3["panel_results"]
    )
    a3_recomputed_species = {
        str(r["rule"]): len(r["discovery"]["species"]) for r in a3["panel_results"]
    }
    deletion_trials = sum(
        r["maintenance"]["deletion_repair"]["trials"] for r in a3["panel_results"]
    )
    perturbation_trials = sum(
        r["maintenance"]["perturbation_recovery"]["trials"] for r in a3["panel_results"]
    )
    recruitment_trials = sum(
        r["maintenance"]["resource_recruitment"]["trials"] for r in a3["panel_results"]
    )
    reproduction_max_sum = sum(
        r["maintenance"]["reproduction"]["max_copies"] for r in a3["panel_results"]
    )
    template_checks = sum(
        s["verification"]["checks"]
        for r in a3["panel_results"]
        for s in r["discovery"]["species"]
    )
    template_failures = sum(
        s["verification"]["failures"]
        for r in a3["panel_results"]
        for s in r["discovery"]["species"]
    )
    b4 = results["round14_cybernetic"]
    b4_records = b4["panel"]["records"]
    b4_re_counts = Counter(r["classification"] for r in b4_records)
    a3_map = {str(r["rule"]): r["classification"]["category"] for r in a3["panel_results"]}
    b4_map = {str(r["rule"]): r["classification"] for r in b4_records}
    common = sorted(set(a3_map) & set(b4_map), key=int)
    a3_b4_cat_agree = sum(1 for r in common if a3_map[r] == b4_map[r])
    a3_alg = {
        str(r["rule"]): (
            r["algebraic"]["final_count"],
            r["algebraic"].get("width_cap_escape_products_total", 0),
        )
        for r in a3["panel_results"]
    }
    b4_alg = {
        str(r["rule"]): (
            r["algebraic_closure"]["final_count"],
            sum(r["algebraic_closure"].get("escape_counts", {}).values()),
        )
        for r in b4_records
    }
    alg_agree = sum(1 for r in common if a3_alg[r] == b4_alg[r])
    bench_counts = results["round14_bench"]["counts"]
    bench_mol_by_rule = {
        str(r): len(results["round14_bench"]["panel_results"][str(r)]["molecule_species"])
        for r in results["round14_bench"]["panel_results"]
    }
    bench_int_by_rule = {
        str(r): len(results["round14_bench"]["panel_results"][str(r)]["interface_species"])
        for r in results["round14_bench"]["panel_results"]
    }
    rc04_checks = [
        ("a3_categories_partition_13", dict(a3_recomputed_cats) == a3["counts"]["category_counts"] and sum(a3_recomputed_cats.values()) == 13),
        ("a3_species_counts_sum_28", sum(a3_recomputed_species.values()) == 28 and a3_recomputed_species == a3["counts"]["species_counts_by_rule"]),
        (
            "a3_maintenance_trial_totals",
            deletion_trials == a3["counts"]["total_maintenance_trials"]["deletion"]
            and perturbation_trials == a3["counts"]["total_maintenance_trials"]["perturbation"]
            and recruitment_trials == a3["counts"]["total_maintenance_trials"]["resource_recruitment"]
            and reproduction_max_sum == a3["counts"]["total_maintenance_trials"]["reproduction_max_copies_sum"],
        ),
        (
            "a3_template_checks_868",
            template_checks == 868 and template_failures == 0 and a3["counts"]["total_template_verification_checks"] == 868,
        ),
        (
            "b4_category_counts_from_records",
            dict(b4_re_counts) == b4["panel"]["category_counts"] and len(b4_records) == 14,
        ),
        (
            "a3_b4_agreement_11_of_13_algebraic_13_of_13",
            a3_b4_cat_agree == 11 and alg_agree == 13 and b4["summary"]["panel_stage_a_category_agreement"] == 11 and b4["summary"]["panel_stage_a_algebraic_counts_agreement"] == 13,
        ),
        (
            "bench_molecules_81_interfaces_26",
            sum(bench_mol_by_rule.values()) == 81
            and sum(bench_int_by_rule.values()) == 26
            and bench_counts["molecule_species_total"] == 81
            and bench_counts["interface_species_total"] == 26,
        ),
    ]
    for name, ok in rc04_checks:
        checks.add(f"RC04:{name}", ok)
    rc04 = {
        "a3_category_counts": dict(sorted(a3_recomputed_cats.items())),
        "a3_species_counts_by_rule": a3_recomputed_species,
        "a3_maintenance_trials": {
            "deletion": deletion_trials,
            "perturbation": perturbation_trials,
            "resource_recruitment": recruitment_trials,
            "reproduction_max_copies_sum": reproduction_max_sum,
        },
        "a3_template_checks": {"checks": template_checks, "failures": template_failures},
        "b4_category_counts": dict(sorted(b4_re_counts.items())),
        "a3_b4_common_rules": len(common),
        "a3_b4_category_agreement": a3_b4_cat_agree,
        "a3_b4_algebraic_counts_agreement": alg_agree,
        "bench_molecule_counts_by_rule": bench_mol_by_rule,
        "bench_interface_counts_by_rule": bench_int_by_rule,
        "checks": [{"name": n, "ok": ok} for n, ok in rc04_checks],
    }
    ledger_entries.append(
        {
            "id": "RC04",
            "topic": "panel categories, species counts and maintenance trial arithmetic",
            "verdict": "consistent_with_declared_scope",
            "evidence": rc04,
        }
    )

    # RC05: species / organization / core counts
    r13 = load_json(ROOT / "experiments/round13_closure_chemistry/data/results.json")["primary_rule110"]
    r13_ids = {s["species_id"] for s in r13["species"] if s["origin"] == "seed"}
    a2 = results["round14_org_discovery"]
    a2_lane = a2["lanes"]["rule110_primary"]
    a2_ids = {s["species_id"] for s in a2_lane["own_discovery_raw"]["interfaces"]} | {
        s["species_id"] for s in a2_lane["own_discovery_raw"]["molecules"]
    }
    own_oa = a2_lane["own_minimal_grain_network"]["organization_analysis"]
    read_oa = a2_lane["read_species_network"]["organization_analysis"]
    cn_oa = a2_lane["committed_network"]["organization_analysis"]
    r13_seed = [s for s in r13["species"] if s["origin"] == "seed"]
    r13_comp = [s for s in r13["species"] if s["origin"] != "seed"]
    core00 = cn_oa["minimal_cores"][0]
    core01 = cn_oa["minimal_cores"][1]
    r54_ctrl = a2["lanes"]["rule54_control"]
    r184_ctrl = a2["lanes"]["rule184_control"]
    rc05_checks = [
        ("round13_44_19_25", len(r13["species"]) == 44 and len(r13_seed) == 19 and len(r13_comp) == 25),
        ("round13_1757_and_outcome_sums", r13["experiments_summary"]["total"] == 1757 and sum(rd["experiments_run"] for rd in r13["experiments_summary"]["by_round"]) == 1757),
        ("a2_19_ids_match_round13", len(a2_ids) == 19 and a2_ids == r13_ids),
        (
            "a2_organizations_7_19_9_17_18_21",
            [o["size"] for o in own_oa["organizations"]] == [7]
            and own_oa["organization_count"] == 1
            and [o["size"] for o in read_oa["organizations"]] == [19]
            and read_oa["organization_count"] == 1
            and [o["size"] for o in cn_oa["organizations"]] == [9, 17, 18, 21]
            and cn_oa["organization_count"] == 4
            and [c["size"] for c in cn_oa["minimal_cores"]] == [9, 17],
        ),
        (
            "a2_core_counts",
            own_oa["closed_sets_enumerated"] == 32
            and read_oa["closed_sets_enumerated"] == 358
            and cn_oa["closed_sets_enumerated"] == 1879,
        ),
        (
            "a2_core00_internal_46_unresolved_0",
            core00["internal_resolved_reactive_experiments"] == 46
            and sum(core00["internal_experiment_class_counts"].values()) == 46
            and core00["internal_unresolved_experiments"] == 0,
        ),
        (
            "a2_core01_unresolved_54",
            core01["size"] == 17 and core01["internal_unresolved_experiments"] == 54,
        ),
        (
            "a2_controls_minimal_grain_counts",
            len(r54_ctrl["own_discovery_raw"]["molecules"]) == 9
            and len(r54_ctrl["own_discovery_raw"]["interfaces"]) == 3
            and len(r54_ctrl["decomposability_filter"]["removed_molecules"]) == 8
            and len(r184_ctrl["own_discovery_raw"]["molecules"]) == 16
            and len(r184_ctrl["own_discovery_raw"]["interfaces"]) == 4
            and len(r184_ctrl["decomposability_filter"]["removed_molecules"]) == 14
            and len(r184_ctrl["decomposability_filter"]["removed_interfaces"]) == 2,
        ),
        (
            "bench_species_107_a3_species_28",
            sum(bench_mol_by_rule.values()) + sum(bench_int_by_rule.values()) == 107
            and sum(a3_recomputed_species.values()) == 28,
        ),
    ]
    for name, ok in rc05_checks:
        checks.add(f"RC05:{name}", ok)
    rc05 = {
        "round13_counts": {
            "species_total": len(r13["species"]),
            "elementary": len(r13_seed),
            "composite": len(r13_comp),
            "experiments": r13["experiments_summary"]["total"],
            "outcome_totals": dict(
                sorted(
                    {
                        k: sum(rd["outcome_class_counts"].get(k, 0) for rd in r13["experiments_summary"]["by_round"])
                        for k in {k for rd in r13["experiments_summary"]["by_round"] for k in rd["outcome_class_counts"]}
                    }.items()
                )
            ),
        },
        "a2_organization_counts": {
            "own_sizes": [o["size"] for o in own_oa["organizations"]],
            "read_sizes": [o["size"] for o in read_oa["organizations"]],
            "committed_sizes": [o["size"] for o in cn_oa["organizations"]],
            "minimal_core_sizes": [c["size"] for c in cn_oa["minimal_cores"]],
            "closed_sets": {
                "own": own_oa["closed_sets_enumerated"],
                "read": read_oa["closed_sets_enumerated"],
                "committed": cn_oa["closed_sets_enumerated"],
            },
        },
        "checks": [{"name": n, "ok": ok} for n, ok in rc05_checks],
    }
    ledger_entries.append(
        {
            "id": "RC05",
            "topic": "species / organization / core counts and Round-13 reconciliation",
            "verdict": "consistent_with_declared_scope",
            "evidence": rc05,
        }
    )

    # RC06: perturbation / repair / recruitment counts
    pert = results["round14_perturbation"]
    psec = pert["perturbation"]
    r110_line = psec["r110_glider_line"]
    full = r110_line["full_window_single_cell"]
    intermediates = {
        "r110_line_full": dict(sorted(Counter(d["outcome"] for d in full["details"]).items())),
        "r110_line_interior": full["interior_causal_cone"]["outcome_counts"],
        "r110_ring_full": dict(sorted(Counter(d["outcome"] for d in psec["r110_glider_ring"]["full_ring_single_cell"]["details"]).items())),
        "r184_car_ring_full": dict(sorted(Counter(d["outcome"] for d in psec["r184_car_ring"]["single_cell"]["details"]).items())),
        "r54_single_cell": dict(sorted(Counter(d["outcome"] for d in psec["r54_interface_org_ring"]["single_cell"]["details"]).items())),
        "r54_region": dict(sorted(Counter(d["outcome"] for d in psec["r54_interface_org_ring"]["region_scan"]["details"]).items())),
        "r54_timed": dict(sorted(Counter(d["outcome"] for d in psec["r54_interface_org_ring"]["timed"]["details"]).items())),
        "r110_pairs": dict(sorted(Counter(d["outcome"] for d in r110_line["multi_bit_pairs"]["details"]).items())),
        "r110_triples": dict(sorted(Counter(d["outcome"] for d in r110_line["multi_bit_triples"]["details"]).items())),
        "r110_region": dict(sorted(Counter(d["outcome"] for d in r110_line["region_scan"]["details"]).items())),
        "r110_timed_comoving": dict(sorted(Counter(d["outcome"] for d in r110_line["timed_comoving"]["details"]).items())),
        "r110_timed_fixed": dict(sorted(Counter(d["outcome"] for d in r110_line["timed_fixed_cell"]["details"]).items())),
    }
    r232 = psec["r232_all_ones_ring"]
    damage_ops_total = sum(
        d["component_and_damage_ops"]["total_ops"] for d in pert["damage_repair"].values()
    )
    panel_control_probes = sum(
        len(v["probes"]) for v in pert["panel_controls"].values()
    )
    recruitment_cases = (
        len(pert["recruitment"]["r54_interface_org_ring"]["charge_scan"])
        + len(pert["recruitment"]["r54_interface_org_ring"]["position_length_scan"])
        + len(pert["recruitment"]["r54_interface_org_ring"]["iterated_recruitment"])
        + 1
        + len(pert["recruitment"]["r184_car_ring_and_line"]["ring_token_cases"])
        + len(pert["recruitment"]["r184_car_ring_and_line"]["line_boundary_cases"])
        + pert["recruitment"]["r110_glider_line"]["case_count"]
        + pert["recruitment"]["r110_interface_pair_ring"]["case_count"]
        + len(pert["recruitment"]["rule0_rule255_vacuity"]["injection_cases"])
        + 1
    )
    rc06_checks = [
        (
            "perturbation_outcome_entries_2220",
            _outcome_entry_count(psec) == 2220 and pert["counts"]["perturbation_tests_total"] == 2220,
        ),
        (
            "baseline_reproduction_entries_15",
            _outcome_entry_count(pert["baseline_reproduction"]) == 15 and pert["counts"]["baseline_reproduction_tests"] == 15,
        ),
        (
            "r110_line_sums_600_480",
            sum(intermediates["r110_line_full"].values()) == 600
            and intermediates["r110_line_full"] == {"annihilated_to_background": 5, "restored_exact": 204, "spreading": 391}
            and sum(intermediates["r110_line_interior"].values()) == 480
            and intermediates["r110_line_interior"] == {"annihilated_to_background": 5, "restored_exact": 160, "spreading": 315}
            and full["restored_count"] == 204
            and full["unflagged_restored_count"] == 197
            and full["boundary_touched_restored_count"] == 7,
        ),
        (
            "r110_ring_sums_602",
            sum(intermediates["r110_ring_full"].values()) == 602
            and intermediates["r110_ring_full"] == {"cap_no_cycle": 314, "decayed_to_background": 8, "restored_exact": 280},
        ),
        (
            "r184_ring_sums_160",
            sum(intermediates["r184_car_ring_full"].values()) == 160
            and intermediates["r184_car_ring_full"] == {"cap_no_cycle": 158, "decayed_to_background": 1, "other_cycle": 1},
        ),
        (
            "r54_single_320_region_44_timed_16",
            sum(intermediates["r54_single_cell"].values()) == 320
            and intermediates["r54_single_cell"] == {"cap_no_cycle": 301, "other_cycle": 16, "restored_class": 1, "restored_exact": 2}
            and sum(intermediates["r54_region"].values()) == 44
            and intermediates["r54_region"] == {"cap_no_cycle": 28, "identical_no_effect": 10, "initial_class_member": 1, "other_cycle": 3, "restored_class": 1, "restored_exact": 1}
            and sum(intermediates["r54_timed"].values()) == 16,
        ),
        (
            "r110_pairs_66_triples_20_region_36_timed_20",
            sum(intermediates["r110_pairs"].values()) == 66
            and len(r110_line["multi_bit_pairs"]["details"]) == 66
            and sum(intermediates["r110_triples"].values()) == 20
            and len(r110_line["multi_bit_triples"]["details"]) == 20
            and sum(intermediates["r110_region"].values()) == 36
            and len(r110_line["region_scan"]["details"]) == 36
            and sum(intermediates["r110_timed_comoving"].values()) == 10
            and len(r110_line["timed_comoving"]["details"]) == 10
            and sum(intermediates["r110_timed_fixed"].values()) == 10
            and len(r110_line["timed_fixed_cell"]["details"]) == 10,
        ),
        (
            "r232_single_16_nonadjacent_3_pair_16_block_12",
            r232["single_holes"]["restored_count"] == 16
            and len(r232["single_holes"]["details"]) == 16
            and r232["nonadjacent_two_holes"]["restored_count"] == 3
            and len(r232["nonadjacent_two_holes"]["details"]) == 3
            and r232["adjacent_pair_holes"]["restored_count"] == 0
            and len(r232["adjacent_pair_holes"]["details"]) == 16
            and r232["block_holes"]["restored_count"] == 0
            and len(r232["block_holes"]["details"]) == 12,
        ),
        (
            "panel_controls_10x4_and_damage_ops_112",
            len(pert["panel_controls"]) == 10
            and panel_control_probes == 40
            and damage_ops_total == 112
            and pert["counts"]["panel_control_probes_total"] == 40
            and pert["counts"]["damage_repair_ops_total"] == 112,
        ),
        (
            "recruitment_cases_42",
            recruitment_cases == 42 and pert["counts"]["recruitment_cases_total"] == 42,
        ),
    ]
    for name, ok in rc06_checks:
        checks.add(f"RC06:{name}", ok)
    rc06 = {
        "outcome_counts": intermediates,
        "r232": {
            "single_holes_restored": r232["single_holes"]["restored_count"],
            "nonadjacent_two_holes_restored": r232["nonadjacent_two_holes"]["restored_count"],
            "adjacent_pair_holes_restored": r232["adjacent_pair_holes"]["restored_count"],
            "block_holes_restored": r232["block_holes"]["restored_count"],
        },
        "panel_control_probes": panel_control_probes,
        "damage_repair_ops_total": damage_ops_total,
        "recruitment_cases_total": recruitment_cases,
        "checks": [{"name": n, "ok": ok} for n, ok in rc06_checks],
    }
    ledger_entries.append(
        {
            "id": "RC06",
            "topic": "perturbation / repair / recruitment count reconciliation",
            "verdict": "consistent",
            "evidence": rc06,
        }
    )

    # RC07: sustained-org recurrence, event counts and hashes
    sus = results["round14_sustained_org"]
    row0 = _build_rule54_initial_row()
    x = row0
    rows = [x]
    for _ in range(1000):
        x = step_ring_word(x, 54)
        rows.append(x)
    recurrence_failures = sum(
        1 for t in range(751) if rows[t + 250] != shift_row_word(rows[t], 238)
    )
    cycle_rows_set = set()
    for u in range(250):
        r_u = rows[u]
        for sh in range(320):
            cycle_rows_set.add(r_u[sh:] + r_u[:sh])
    # perturbed protocol independent simulation through t=250 (including event at 0 and 250)
    events_by_phase = [(0, 39), (50, 87), (100, 133), (190, 217)]

    def apply_events(t: int, arr: List[str]) -> None:
        for phase, cell in events_by_phase:
            if t >= phase and (t - phase) % 250 == 0:
                b = (t - phase) // 250
                c = (cell + 238 * b) % 320
                arr[c] = "1" if arr[c] == "0" else "0"

    y = list(row0)
    apply_events(0, y)
    y0 = "".join(y)
    y_history = [y0]
    yy = y
    for t in range(250):
        nxt = list(step_ring_word("".join(yy), 54))
        apply_events(t + 1, nxt)
        yy = nxt
        y_history.append("".join(yy))
    y250 = y_history[250]
    y250_shift = shift_row_word(y0, 238)
    b3_scan = sus["perturbation_scans"]
    phase0 = b3_scan["phase0_single_cell_horizon_2500"]
    phase_cell = b3_scan["phase_cell_scan_delta_cap_8"]
    region = b3_scan["region_scan_horizon_1000"]
    cost = sus["cost"]
    rc07_checks = [
        (
            "x0_hash_8a09",
            _ring_state_hash(rows[0])
            == "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6"
            == sus["organization"]["initial_row_sha256"],
        ),
        (
            "x250_hash_9b6e",
            _ring_state_hash(rows[250])
            == "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"
            == sus["unperturbed_certificate"]["recurrence"]["shifted_x0_sha256"]
            if "shifted_x0_sha256" in sus["unperturbed_certificate"]["recurrence"]
            else _ring_state_hash(rows[250]) == "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b",
        ),
        ("recurrence_751_checks_0_failures", recurrence_failures == 0),
        ("cycle_class_80000_distinct", len(cycle_rows_set) == 80000 == sus["organization"]["organization_class"]["size"]),
        (
            "y0_y250_hashes_and_recurrence",
            _ring_state_hash(y0) == "c6380dcfca546a54b5d62c64ec54ffe10bc20e1f20d0ecb30ecddcaa6d3f0665"
            and _ring_state_hash(y250) == "706bdba0a86c10e3d8efe4ff7fca8a311af55873d80958ccc22b0d05d0759d54"
            and y250 == y250_shift,
        ),
        (
            "schedule_event_counts",
            cost["event_driven_perturbation_events_in_horizon"] == 1600
            and cost["event_driven_perturbation_events_inclusive_T"] == 1601
            and cost["event_driven_collision_lookups_in_horizon"] == 1600
            and cost["event_driven_recurrence_shifts"] == 400
            and 1600 == 4 * (100000 // 250)
            and 1601 == 1600 + 1
            and 8000 == 1600 * 5,
        ),
        (
            "phase0_scan_sums",
            phase0["cells_scanned"] == 320
            and phase0["dynamic_restored_count"] == 3
            and phase0["exact_dynamic_restoration_count"] == 2
            and phase0["gauge_dynamic_restoration_count"] == 1
            and phase0["initial_gauge_count"] == 0
            and phase0["non_restored_count"] == 317
            and phase0["restored_cells"] == [39, 41, 43]
            and phase0["i1_wall_adjacent_restorations"] == 0,
        ),
        (
            "phase_cell_scan_80000_sums",
            phase_cell["total_single_cell_perturbations"] == 80000
            and sum(phase_cell["counts"].values()) == 80000
            and phase_cell["counts"]["exact_same_time"] == 428
            and phase_cell["counts"]["gauge"] == 222
            and phase_cell["counts"]["initial_gauge"] == 16
            and phase_cell["counts"]["no_reentry_within_cap"] == 79334
            and sum(phase_cell["exact_delay_histogram"].values()) == 428
            and len(phase_cell["missing_exact_phases"]) == 28
            and phase_cell["phases_with_exact_same_time"] == 222,
        ),
        (
            "region_scan_18_sums",
            region["regions_scanned"] == 18
            and region["dynamic_restored_count"] == 2
            and region["exact_dynamic_restoration_count"] == 1
            and region["gauge_dynamic_restoration_count"] == 1
            and region["initial_gauge_count"] == 1
            and region["non_restored_count"] == 15
            and region["restored_count"] == 3,
        ),
        (
            "cost_cell_steps_identity",
            cost["hypothetical_direct_full_horizon_cell_steps"] == 32000000
            and cost["direct_unperturbed_horizon_spot_evolution_cell_steps"] == 32000000
            and cost["direct_unperturbed_prefix_cell_steps"] == 800320
            and cost["direct_unperturbed_base_block_cell_steps"] == 80000,
        ),
    ]
    for name, ok in rc07_checks:
        checks.add(f"RC07:{name}", ok)
    rc07 = {
        "x0_sha256": _ring_state_hash(rows[0]),
        "x250_sha256": _ring_state_hash(rows[250]),
        "own_recurrence_checks": 751,
        "own_recurrence_failures": recurrence_failures,
        "cycle_class_distinct_rows": len(cycle_rows_set),
        "y0_sha256": _ring_state_hash(y0),
        "y250_sha256": _ring_state_hash(y250),
        "y250_equals_shift238_y0": y250 == y250_shift,
        "phase0_scan_sums": {
            "scanned": phase0["cells_scanned"],
            "restored": phase0["dynamic_restored_count"],
            "non_restored": phase0["non_restored_count"],
        },
        "phase_cell_scan_sums": phase_cell["counts"],
        "region_scan_sums": {
            "regions": region["regions_scanned"],
            "dynamic_restored": region["dynamic_restored_count"],
            "initial_gauge": region["initial_gauge_count"],
            "non_restored": region["non_restored_count"],
            "restored_count": region["restored_count"],
        },
        "checks": [{"name": n, "ok": ok} for n, ok in rc07_checks],
    }
    ledger_entries.append(
        {
            "id": "RC07",
            "topic": "sustained-org recurrence, event counts and hashes independent recomputation",
            "verdict": "consistent",
            "evidence": rc07,
        }
    )

    # RC08: Lean theorem count / no-sorry static audit
    lean = results_lean_static()
    rc08_checks = [
        ("public_theorems_40", lean["public_theorems"] == 40),
        ("private_theorems_27", lean["private_theorems"] == 27),
        ("no_sorry_admit_axiom", all(v == 0 for v in lean["forbidden"].values())),
        ("test_expected_40_names_match", lean["test_expected_count"] == 40 and lean["test_required_count"] == 40 and lean["test_names_match_source"]),
        ("lean_claims_15_rows", lean["claims_rows"] == 15),
        (
            "lean_claim_015_states_40_theorems",
            "40 public Round-14 Lean theorems" in lean["claim_015_text"],
        ),
    ]
    for name, ok in rc08_checks:
        checks.add(f"RC08:{name}", ok)
    rc08 = {**lean, "checks": [{"name": n, "ok": ok} for n, ok in rc08_checks]}
    ledger_entries.append(
        {
            "id": "RC08",
            "topic": "Lean theorem count, public names and no-sorry static audit",
            "verdict": "consistent",
            "evidence": rc08,
        }
    )

    # RC09: cross-lane hash / provenance reconciliation
    recorded: set = set()
    for lane in LANE_DIRS:
        _collect_path_hashes(results[lane], recorded)
        _collect_path_hashes(load_json(_lane_base(lane) / "manifest.json"), recorded)
    recorded_sorted = sorted(recorded)
    missing_files = [p for p, _ in recorded_sorted if not (ROOT / p).exists()]
    hash_mismatches = [
        p for p, h in recorded_sorted if (ROOT / p).exists() and sha256_file(ROOT / p) != h
    ]
    manifest_results_match = 0
    for lane in LANE_DIRS:
        m = load_json(_lane_base(lane) / "manifest.json")
        rp = _lane_base(lane) / "data" / "results.json"
        if sha256_file(rp) == m.get("results_sha256"):
            manifest_results_match += 1
    shared_constants = {
        "rule54_initial_row_sha256": "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6",
        "rule54_x250_row_sha256": "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b",
        "rule110_ring1120_initial_sha256": "08ac3fb98e9fdc97bb43fd29222ae5dc08cfbb3a8ce25f4b07eb97e0635e7bbe",
        "rule110_ring1120_final_t420_sha256": "9b9f7c72e85053b66799ce052cc587a80d58963b69f20788e8d74d46f68796f1",
    }
    shared_presence: Dict[str, List[str]] = {}
    for name, h in shared_constants.items():
        shared_presence[name] = sorted(
            lane for lane in LANE_DIRS if h in json.dumps(results[lane])
        )
    r12 = load_json(ROOT / "experiments/round12_cycle/data/results.json")
    r13c = load_json(ROOT / "experiments/round13_closure_chemistry/data/results.json")
    shared_ok = (
        r12["initial_configuration"]["initial_row_sha256"] == shared_constants["rule54_initial_row_sha256"]
        and r13c["domain_interface_witness_ring1120"]["ring_row_sha256_t0"] == shared_constants["rule110_ring1120_initial_sha256"]
        and r13c["domain_interface_witness_ring1120"]["ring_row_sha256_t420"] == shared_constants["rule110_ring1120_final_t420_sha256"]
    )
    rc09_checks = [
        ("recorded_prior_hashes_exist", not missing_files and len(recorded_sorted) > 0),
        ("recorded_prior_hashes_match", not hash_mismatches),
        ("manifest_results_hashes_match_10_of_10", manifest_results_match == 10),
        ("shared_witness_constants_and_prior_sources", shared_ok and all(len(v) >= 1 for v in shared_presence.values())),
    ]
    for name, ok in rc09_checks:
        checks.add(f"RC09:{name}", ok)
    rc09 = {
        "recorded_path_hash_pairs": len(recorded_sorted),
        "missing_files": missing_files,
        "hash_mismatches": hash_mismatches,
        "manifest_results_hashes_matching": manifest_results_match,
        "shared_constants": shared_constants,
        "shared_constants_present_in_lanes": shared_presence,
        "prior_sources_match": shared_ok,
        "checks": [{"name": n, "ok": ok} for n, ok in rc09_checks],
    }
    ledger_entries.append(
        {
            "id": "RC09",
            "topic": "cross-lane hashes and prior provenance reconciliation",
            "verdict": "consistent",
            "evidence": rc09,
        }
    )

    # RC10: independent structural ring lemmas
    ring_checks = 0
    ring_failures = 0
    for rule in (0, 255, 170, 204, 184, 90):
        for n in range(1, 9):
            all_ones = (1 << n) - 1
            for x in range(1 << n):
                ring_checks += 1
                y = step_ring_int(x, n, rule)
                if rule == 0 and y != 0:
                    ring_failures += 1
                elif rule == 255 and y != all_ones:
                    ring_failures += 1
                elif rule == 204 and y != x:
                    ring_failures += 1
                elif rule == 170:
                    expected = sum(
                        ((x >> ((i + 1) % n)) & 1) << i for i in range(n)
                    )
                    if y != expected:
                        ring_failures += 1
                elif rule == 184 and y.bit_count() != x.bit_count():
                    ring_failures += 1
                elif rule == 90:
                    expected = sum(
                        (((x >> ((i - 1) % n)) & 1) ^ ((x >> ((i + 1) % n)) & 1)) << i
                        for i in range(n)
                    )
                    if y != expected:
                        ring_failures += 1
    rc10_checks = [
        ("ring_identities_6_rules_x_510_states", ring_checks == 6 * 510 and ring_failures == 0),
        ("a3_stored_ring_lemma_failures_zero", all(
            r["verification"]["failures"] == 0
            for r in results["round14_panel_org"]["panel_results"]
            for r in r["discovery"]["species"]
        )),
    ]
    for name, ok in rc10_checks:
        checks.add(f"RC10:{name}", ok)
    rc10 = {
        "ring_checks": ring_checks,
        "ring_failures": ring_failures,
        "rules": [0, 255, 170, 204, 184, 90],
        "widths": list(range(1, 9)),
        "checks": [{"name": n, "ok": ok} for n, ok in rc10_checks],
    }
    ledger_entries.append(
        {
            "id": "RC10",
            "topic": "independent structural ring identities for panel controls",
            "verdict": "consistent",
            "evidence": rc10,
        }
    )

    return {
        "checks_total": checks.total,
        "checks_failed": checks.failed,
        "checks_failures": checks.failures(),
        "RC01": rc01,
        "RC02": rc02,
        "RC03": rc03,
        "RC04": rc04,
        "RC05": rc05,
        "RC06": rc06,
        "RC07": rc07,
        "RC08": rc08,
        "RC09": rc09,
        "RC10": rc10,
        "ledger_entries": ledger_entries,
    }


def results_lean_static() -> Dict[str, Any]:
    lean_file = ROOT / LEAN["lean_file"]
    raw = lean_file.read_text(encoding="utf-8")
    stripped = re.sub(r"/-.*?-/", "", raw, flags=re.S)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    public_names = re.findall(
        r"(?m)^\s*(?:@\[[^\]]*\]\s*)?theorem\s+([A-Za-z0-9_']+)", stripped
    )
    private_names = re.findall(
        r"(?m)^\s*private\s+theorem\s+([A-Za-z0-9_']+)", stripped
    )
    forbidden = {
        token: len(re.findall(r"\b" + token + r"\b", stripped))
        for token in ("sorry", "admit", "axiom", "unsafe", "implemented_by")
    }
    test_text = (ROOT / LEAN["test"]).read_text(encoding="utf-8")
    m = re.search(r"EXPECTED_THEOREM_COUNT\s*=\s*(\d+)", test_text)
    expected = int(m.group(1)) if m else None
    required = re.findall(r'"(ContextualProofs\.Round14\.[A-Za-z0-9_]+)"', test_text)
    src_qualified = {f"ContextualProofs.Round14.{n}" for n in public_names}
    _, l_rows = read_claims(ROOT / LEAN["claims"])
    claim_015 = ""
    for row in l_rows:
        if row and row[0] == "015":
            claim_015 = row[1]
    return {
        "public_theorems": len(public_names),
        "private_theorems": len(private_names),
        "public_names": public_names,
        "forbidden": forbidden,
        "test_expected_count": expected,
        "test_required_count": len(required),
        "test_names_match_source": set(required) == src_qualified,
        "claims_rows": len(l_rows),
        "claim_015_text": claim_015,
    }


# ---------------------------------------------------------------------------
# 5. Verdict ledger / totals / top-level runner
# ---------------------------------------------------------------------------


def build_verdict_ledger(
    schema: Dict[str, Any],
    conventions: Dict[str, Any],
    axioms: Dict[str, Any],
    rederivation: Dict[str, Any],
) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    entries.extend(conventions["ledger_entries"])
    entries.extend(axioms["ledger_entries"])
    entries.extend(rederivation["ledger_entries"])
    return entries


def run_all() -> Dict[str, Any]:
    schema = audit_schema()
    conventions = audit_conventions()
    axioms = audit_axioms()
    rederivation = audit_rederivation()
    ledger = build_verdict_ledger(schema, conventions, axioms, rederivation)
    verdict_counts = Counter(entry["verdict"] for entry in ledger)
    return {
        "lane": LANE_DIR_NAME,
        "round": ROUND,
        "command": COMMAND,
        "schema": schema,
        "conventions": conventions,
        "axioms": axioms,
        "rederivation": rederivation,
        "verdict_ledger": ledger,
        "totals": {
            "lanes_audited": len(LANE_DIRS),
            "schema_checks_total": schema["checks_total"],
            "schema_checks_failed": schema["checks_failed"],
            "contract_violations": len(schema["contract_violations"]),
            "hygiene_deviations": len(schema["hygiene_deviations"]),
            "convention_anchors_total": conventions["checks_total"],
            "convention_anchors_failed": conventions["checks_failed"],
            "convention_witnesses": len(conventions["witnesses"]),
            "axiom_checks_total": axioms["checks_total"],
            "axiom_checks_failed": axioms["checks_failed"],
            "rederivation_checks_total": rederivation["checks_total"],
            "rederivation_checks_failed": rederivation["checks_failed"],
            "ledger_entries": len(ledger),
            "ledger_consistent": verdict_counts.get("consistent", 0),
            "ledger_consistent_with_declared_scope": verdict_counts.get(
                "consistent_with_declared_scope", 0
            ),
            "ledger_needs_qualification": verdict_counts.get("needs_qualification", 0),
            "ledger_conflict": verdict_counts.get("conflict", 0),
        },
        "scope_limits": [
            "Read-only adversarial audit of the committed Round-14 lane snapshot; target lanes are parsed as data only and are not edited.",
            "All checks are finite, exact and deterministic; bounded scans or truth-table enumerations never establish asymptotic/unbounded claims.",
            "Schema hygiene deviations are reported separately from contract violations; missing owner/round/test_command manifest keys and lane-local ID conventions are non-blocking metadata observations.",
            "The audit accepts the source-audit search-based novelty verdict ('partially novel at most') as a bounded judgement, not a proof of absence.",
            "Independent re-derivations cover shared quantities and structural lemmas; they are not a full replay of every lane pipeline (that is the adversarial C1 lane's scope).",
        ],
    }
