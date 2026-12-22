"""Deterministic driver for Round-12 lane ``round12-cycle``.

Produces the sustained-interacting periodic collision schedule certificate:

* Rule 54, background ``00010111`` (p=8, s=5 signed -3, L=8), domain-phase
  interface species I1 (charge +1, q=3, e=-1) and I4 (charge +4, q=2, e=+2);
* ring N=320 initial configuration with four I1 and one I4 walls, total charge
  8 = 0 mod 8, four certified elastic collisions per 250-step recurrence block
  (onsets 42, 87, 132, 163), recurrence ``X_{t+250} = shift_238(X_t)``;
* event-driven prediction to T=100000 with zero predictor lattice steps,
  direct base-block verification (250 rows), prefix verification (2501 rows
  through t=2500), recurrence checks, and direct spot checks at
  25000/50000/75000/100000.

Run from the repository root:
    python3 -m experiments.round12_cycle.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

LANE = "round12-cycle"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round12_cycle/__init__.py",
    "experiments/round12_cycle/core.py",
    "experiments/round12_cycle/run_all.py",
    "experiments/round12_cycle/notes.md",
    "experiments/round12_cycle/claims.tsv",
    "tests/test_round12_cycle.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = core.build_results()
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = data_dir / "results.json"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required lane source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round12_cycle.run_all",
        "test_command": "python3 -m pytest -q tests/test_round12_cycle.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    s = results["summary"]
    print(
        "round12_cycle:",
        "events_per_block", s["collisions_per_recurrence_block"],
        "period", s["base_period"], "shift", s["base_shift"],
        "base_events", s["base_events"],
        "base_exact", s["base_block_exact"],
        "prefix_exact", s["prefix_exact"],
        "spots_exact", s["spots_exact"],
        "events_to_horizon", s["events_up_to_horizon"],
        "negative_controls", s["negative_controls_refuted"],
        "results_sha256", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
