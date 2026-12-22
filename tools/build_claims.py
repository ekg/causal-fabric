#!/usr/bin/env python3
"""Merge lane-local claim ledgers into the integrated claims.tsv."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = [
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
LEDGERS = [
    "experiments/reference/claims.tsv",
    "experiments/matroids/claims.tsv",
    "experiments/geometry/claims.tsv",
    "sources/lane4_claims.tsv",
    "experiments/ring_atlas/claims.tsv",
    "experiments/transducer/claims.tsv",
    "experiments/observability/claims.tsv",
    "experiments/composition/claims.tsv",
    "experiments/adversarial/claims.tsv",
    "experiments/frames/claims.tsv",
]


def main() -> None:
    rows: list[dict[str, str]] = []
    seen: dict[str, str] = {}
    missing: list[str] = []
    for rel in LEDGERS:
        path = ROOT / rel
        if not path.exists():
            missing.append(rel)
            continue
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            if reader.fieldnames != COLUMNS:
                raise SystemExit(f"bad header in {rel}: {reader.fieldnames}")
            for row in reader:
                cid = row["id"].strip()
                if not cid:
                    continue
                if cid in seen:
                    raise SystemExit(f"duplicate claim id {cid!r} in {rel} and {seen[cid]}")
                seen[cid] = rel
                row["id"] = cid
                rows.append({col: (row.get(col) or "").strip() for col in COLUMNS})
    out = ROOT / "claims.tsv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {out} with {len(rows)} claims")
    for rel in missing:
        print(f"missing ledger (skipped): {rel}")


if __name__ == "__main__":
    main()
