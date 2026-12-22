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
ID_PREFIX = {
    "experiments/contextual_theory/claims.tsv": "R3THEORY-",
    "experiments/contextual_ca/claims.tsv": "R3CA-",
    "experiments/contextual_tensor/claims.tsv": "R3TENSOR-",
    "experiments/contextual_control/claims.tsv": "R3CONTROL-",
    "experiments/contextual_composition/claims.tsv": "R3COMP-",
    "sources/round3_claims.tsv": "R3SOURCE-",
    "experiments/contextual_adversarial/claims.tsv": "R3ADV-",
    "experiments/contextual_bridge/claims.tsv": "R3BRIDGE-",
    "experiments/contextual_use/claims.tsv": "R3USE-",
    "experiments/context4_collapse/claims.tsv": "R4COLLAPSE-",
    "experiments/context4_partial/claims.tsv": "R4PARTIAL-",
    "experiments/context4_ca_partial/claims.tsv": "R4CAPART-",
    "experiments/context4_scan/claims.tsv": "R4SCAN-",
    "experiments/context4_tensor/claims.tsv": "R4TENSOR-",
    "experiments/context4_composition/claims.tsv": "R4COMP-",
    "experiments/context4_adversarial/claims.tsv": "R4ADV-",
    "sources/round4_claims.tsv": "R4SOURCE-",
    "experiments/context4_use/claims.tsv": "R4USE-",
    "proofs/lean/context4_claims.tsv": "R4LEAN-",
}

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
    "experiments/adversarial/round2_claims.tsv",
    "experiments/frames/claims.tsv",
    "experiments/contextual_theory/claims.tsv",
    "experiments/contextual_ca/claims.tsv",
    "experiments/contextual_tensor/claims.tsv",
    "experiments/contextual_control/claims.tsv",
    "experiments/contextual_composition/claims.tsv",
    "sources/round3_claims.tsv",
    "experiments/contextual_adversarial/claims.tsv",
    "experiments/contextual_bridge/claims.tsv",
    "experiments/contextual_use/claims.tsv",
    "proofs/lean/contextual_claims.tsv",
    "experiments/context4_collapse/claims.tsv",
    "experiments/context4_partial/claims.tsv",
    "experiments/context4_ca_partial/claims.tsv",
    "experiments/context4_scan/claims.tsv",
    "experiments/context4_tensor/claims.tsv",
    "experiments/context4_composition/claims.tsv",
    "experiments/context4_adversarial/claims.tsv",
    "sources/round4_claims.tsv",
    "experiments/context4_use/claims.tsv",
    "proofs/lean/context4_claims.tsv",
]


def canonical_status(raw: str) -> str:
    """Map ledger-specific status phrasing to the five required labels."""
    low = raw.strip().lower()
    if "refuted" in low:
        return "refuted"
    if (
        "missing evidence" in low
        or "preprint claim" in low
        or "preprint source" in low
        or "reported" in low
        or "interpretation" in low
        or low.startswith("conditional")
    ):
        return "conjectural"
    if "conjectural" in low or "coverage-limited negative" in low:
        return "conjectural"
    if "numerically supported" in low:
        return "numerically supported"
    if "independently reproduced" in low:
        return "independently reproduced"
    if low.startswith("proved") or low.startswith("derived") or low.startswith("formalization scope"):
        return "proved"
    raise SystemExit(f"unclassified claim status: {raw!r}")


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
                cid = ID_PREFIX.get(rel, "") + cid
                if cid in seen:
                    raise SystemExit(f"duplicate claim id {cid!r} in {rel} and {seen[cid]}")
                seen[cid] = rel
                row["id"] = cid
                row["status"] = canonical_status(row.get("status") or "")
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
