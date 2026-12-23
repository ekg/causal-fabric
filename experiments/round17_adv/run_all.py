"""Deterministic runner for the Round-17 Wave-2 lane ``adv``.

Usage (from repo root):
    python3 -m experiments.round17_adv.run_all

Reads all target Wave-1 lane files as data only (hashed into results.json),
runs the fresh exact audit sections, writes data/results.json and canonical
manifest.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core


def main() -> None:
    lane_dir = Path(__file__).resolve().parent
    data_dir = lane_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = core.build_results()
    out_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")

    import hashlib

    def sha(p: Path) -> str:
        h = hashlib.sha256()
        with p.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    root = core.ROOT
    source_sha = {}
    for rel in core.OWN_SOURCE_FILES:
        p = root / rel
        if p.exists():
            source_sha[rel] = sha(p)
    manifest = {
        "lane": "round17_adv",
        "owner": "round17-tensor-adv",
        "round": 17,
        "wave": 2,
        "command": "python3 -m experiments.round17_adv.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_adv.py",
        "results_file": "data/results.json",
        "results_sha256": sha(out_path),
        "results_bytes": out_path.stat().st_size,
        "source_sha256": source_sha,
        "parameters": results["conventions"]["caps"],
        "audit_checks": results["check_summary"]["total_checks"],
        "audit_failures": results["check_summary"]["failures"],
        "verdict_claim_count": results["verdict_ledger"]["summary"]["total_claims"],
        "notes": "Round-17 Wave-2 lane adv: fresh stdlib-only non-importing adversarial "
                 "proof/counterexample audit of all merged Wave-1 lanes and Round-16 "
                 "corrections; targets parsed as data with SHA-256 provenance; exact "
                 "integer/Fraction/GF(2)/GF(3)/Q(i)/Q(sqrt2,sqrt3) arithmetic only.",
    }
    (lane_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    cs = results["check_summary"]
    vl = results["verdict_ledger"]["summary"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"audit checks={cs['total_checks']} failures={cs['failures']}")
    print(f"verdict ledger claims={vl['total_claims']} counts={vl['verdict_counts']}")
    if cs["failures"]:
        print("failed:", cs["failed_names"])


if __name__ == "__main__":
    main()
