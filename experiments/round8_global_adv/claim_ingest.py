"""Read-only snapshot of Round-8 frontier claims as they arrive in a worktree.

The snapshot is deterministic for a fixed worktree state.  When no sibling
Round-8 claims.tsv files are present it records that fact explicitly rather
than inventing claims to audit.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def parse_claims_tsv(path: Path) -> dict[str, Any]:
    lines = path.read_text().splitlines()
    header = lines[0].split("\t") if lines else []
    rows = []
    for line in lines[1:]:
        if not line.strip():
            continue
        fields = line.split("\t")
        row = {header[i] if i < len(header) else f"col{i}": fields[i] if i < len(fields) else "" for i in range(max(len(header), len(fields)))}
        rows.append(row)
    return {
        "header": header,
        "rows": rows,
        "row_count": len(rows),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def self_claims_summary(lane_dir: Path) -> dict[str, Any]:
    """Stable summary of this lane's own ledger, safe to embed in results.json."""
    lane_dir = Path(lane_dir)
    path = lane_dir / "claims.tsv"
    parsed = parse_claims_tsv(path)
    return {
        "path": "experiments/round8_global_adv/claims.tsv",
        "row_count": parsed["row_count"],
        "sha256": parsed["sha256"],
        "header": parsed["header"],
        "claim_ids": [r.get("id", "") for r in parsed["rows"]],
        "live_sibling_snapshot_note": (
            "Run python -m experiments.round8_global_adv.claim_ingest or "
            "snapshot_round8_claims(root) to ingest sibling Round-8 claims when present; "
            "not embedded in committed results so reproduction survives integration."
        ),
    }


def snapshot_round8_claims(root: Path) -> dict[str, Any]:
    """Find and parse Round-8 claim ledgers in ``root``.

    Searches ``experiments/round8_*/claims.tsv`` and ``sources/round8_*.tsv``
    only; no sibling worktree is read.  The X1 lane's own ledger is included
    under its path but marked ``own_lane``.
    """
    root = Path(root)
    paths = sorted(root.glob("experiments/round8_*/claims.tsv"))
    paths += sorted(root.glob("sources/round8_*.tsv"))
    entries = []
    for path in paths:
        rel = path.relative_to(root).as_posix()
        parsed = parse_claims_tsv(path)
        entries.append(
            {
                "path": rel,
                "own_lane": rel.startswith("experiments/round8_global_adv/"),
                "row_count": parsed["row_count"],
                "sha256": parsed["sha256"],
                "header": parsed["header"],
                "claim_ids": [r.get("id", "") for r in parsed["rows"]],
            }
        )
    return {
        "worktree_root_name": root.name,
        "files": entries,
        "file_count": len(entries),
        "sibling_round8_claim_files_present": any(not e["own_lane"] for e in entries),
        "note": (
            "Sibling Round-8 claims.tsv files present; rerun matrix review against them."
            if any(not e["own_lane"] for e in entries)
            else "No sibling Round-8 claims.tsv present in this worktree at snapshot time; matrix audits ROUND8_BRIEF targets and inherited Round-7 claims."
        ),
    }


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    print(json.dumps(snapshot_round8_claims(root), indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
