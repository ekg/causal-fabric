"""Generate ``data/results.json`` and ``manifest.json`` for lane round11-rule110-long."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core
from . import simulator

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round11-rule110-long-horizon"
COMMAND = "python3 -m experiments.round11_rule110_long.run_all"

SOURCE_FILES = [
    "experiments/round11_rule110_long/__init__.py",
    "experiments/round11_rule110_long/core.py",
    "experiments/round11_rule110_long/scattering.py",
    "experiments/round11_rule110_long/simulator.py",
    "experiments/round11_rule110_long/run_all.py",
    "experiments/round11_rule110_long/notes.md",
    "experiments/round11_rule110_long/claims.tsv",
    "tests/test_round11_rule110_long.py",
]

CAPS = {
    "ring_periods": simulator.RING_PERIODS,
    "ring_size": simulator.N_RING,
    "background_period": 14,
    "T_declared": simulator.T_DECLARED,
    "T_verify": simulator.T_VERIFY,
    "initial_anchor_separation_min": simulator.INITIAL_ANCHOR_SEPARATION_MIN,
    "temporal_gap": simulator.TEMPORAL_GAP,
    "query_times": simulator.QUERY_TIMES,
    "species_pair": ["R110-S06", "R110-S01"],
    "scattering_table_entries": 24,
    "first_contact_separations": [120, 134, 148, 162, 176, 190, 204, 218],
    "species_cycle_ring_periods": 20,
    "rule110_fast_path_max_n": 8,
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    committed = core.load_committed()
    result = simulator.run_declared_experiment(committed)
    result["lane"] = LANE
    result["round"] = 11
    result["rule"] = 110
    result["caps"] = CAPS
    result["committed_artifacts"] = committed["sources"]
    result["rule110_fast_path_verification"] = core.verify_rule110_fast_path(
        CAPS["rule110_fast_path_max_n"]
    )
    result["status_labels"] = [
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    ]
    result["missing_stage_b_artifacts_note"] = (
        "This worktree (base commit 98579d3, Stage-A complete) does not contain "
        "experiments/round11_conserved or experiments/round11_simulator. "
        "Lane B3 therefore implements its own exact prediction/certificate code "
        "and consumes only the committed round11_collisions and "
        "round11_rule110_catalog artifacts whose SHA-256 hashes are recorded."
    )
    result["summary"] = {
        "events": len(result["prediction"]["events"]),
        "event_times": [e["t_event"] for e in result["prediction"]["events"]],
        "event_completions": [e["t_completion"] for e in result["prediction"]["events"]],
        "prelude_final_time": result["prediction"]["prelude_final_time"],
        "tail_particles": result["inductive_certificate"]["tail"]["final_particle_count"],
        "tail_species": result["inductive_certificate"]["tail"]["final_particle_species"],
        "T_declared": simulator.T_DECLARED,
        "T_verify": simulator.T_VERIFY,
        "direct_mismatches": result["direct_verification"]["mismatch_count"],
        "inductive_status": result["inductive_certificate"]["status"],
        "negative_controls": [c["name"] for c in result["negative_controls"]],
    }
    data = json.dumps(result, indent=2, sort_keys=True) + "\n"
    data_path = BASE / "data" / "results.json"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(data, encoding="utf-8")
    results_sha = sha256_file(data_path)
    source_sha = {rel: sha256_file(ROOT / rel) for rel in SOURCE_FILES}
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_bytes": data_path.stat().st_size,
        "results_sha256": results_sha,
        "parameters": CAPS,
        "source_sha256": source_sha,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {data_path} ({data_path.stat().st_size} bytes), sha256={results_sha}")
    print(f"events={result['summary']['events']} mismatches={result['summary']['direct_mismatches']} status={result['summary']['inductive_status']}")


if __name__ == "__main__":
    main()
