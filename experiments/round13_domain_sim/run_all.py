"""Deterministic driver for lane B1 ``domain-simulator``.

Writes ``data/results.json`` (declared artefacts and every exact certificate)
and ``manifest.json`` (results hash, repo-relative source hashes, command).

Run from the repository root::

    python3 -m experiments.round13_domain_sim.run_all
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Dict

from . import core
from . import experiments
from . import walls

LANE = "round13-domain-simulator"
LANE_DIR = "experiments/round13_domain_sim"
RESULTS_FILE = "data/results.json"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return _sha256_bytes(fh.read())


def build_results() -> Dict[str, object]:
    orbit = core.select_ether_orbit(110, int(experiments.CAPS["orbit_p_max"]))
    catalog = walls.WallCatalog(orbit)
    results: Dict[str, object] = {
        "lane": LANE,
        "round": 13,
        "module": "experiments.round13_domain_sim",
        "evidence_type": (
            "exact integer/boolean arithmetic on finite rings plus SHA-256 over "
            "declared deterministic serialisations; no floating point, no "
            "randomness, no wall-clock dependence"
        ),
        "conventions": experiments.CONVENTIONS,
        "caps": experiments.CAPS,
        "simulator_caps": dict(__import__(
            "experiments.round13_domain_sim.domains", fromlist=["SIM_CAPS"]
        ).SIM_CAPS),
        "stage_a_sources": experiments.source_hashes(),
    }
    results["background_and_catalogue"] = experiments.background_and_catalogue(110)
    results["witness_kinematics_cross_check"] = experiments.witness_kinematics_cross_check(
        orbit, catalog
    )
    results["reproduction_theorem"] = experiments.reproduction_theorem_checks(
        orbit, catalog
    )
    results["experiment_collision_witness"] = experiments.experiment_collision_witness(
        orbit, catalog
    )
    results["experiment_sustained_multi_interface"] = (
        experiments.experiment_sustained_multi_interface(orbit, catalog)
    )
    results["boundary_composite_object"] = experiments.boundary_composite_object(
        orbit, catalog
    )
    results["hypothesis_violations"] = experiments.hypothesis_violations(
        orbit, catalog
    )
    results["negative_controls"] = experiments.negative_controls(orbit, catalog)
    results["cost_accounting"] = experiments.cost_accounting(results)
    return results


def main() -> None:
    lane_dir = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(os.path.dirname(lane_dir))
    data_dir = os.path.join(lane_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    results = build_results()
    results_path = os.path.join(lane_dir, RESULTS_FILE)
    text = json.dumps(results, indent=1, sort_keys=True) + "\n"
    with open(results_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    results_sha = _sha256_bytes(text.encode("utf-8"))
    source_files = [
        "core.py",
        "walls.py",
        "domains.py",
        "objects.py",
        "experiments.py",
        "run_all.py",
        "__init__.py",
        "notes.md",
        "claims.tsv",
    ]
    source_sha = {}
    for name in source_files:
        path = os.path.join(lane_dir, name)
        if os.path.exists(path):
            source_sha[f"{LANE_DIR}/{name}"] = _sha256_file(path)
    test_path = os.path.join(root, "tests", "test_round13_domain_sim.py")
    if os.path.exists(test_path):
        source_sha["tests/test_round13_domain_sim.py"] = _sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "results_file": RESULTS_FILE,
        "results_sha256": results_sha,
        "source_sha256": source_sha,
        "command": "python3 -m experiments.round13_domain_sim.run_all",
        "test_command": "python3 -m pytest -q tests/test_round13_domain_sim.py",
        "stage_a_sources": results["stage_a_sources"],
    }
    with open(os.path.join(lane_dir, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("results_sha256:", results_sha)


if __name__ == "__main__":
    main()
