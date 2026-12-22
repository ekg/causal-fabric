"""Run all Round-10 `qca-dirac` exact checks and write data + manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    res = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")

    srcs = {}
    for rel in (
        "experiments/round10_qca_dirac/exact.py",
        "experiments/round10_qca_dirac/core.py",
        "experiments/round10_qca_dirac/run_all.py",
        "experiments/round10_qca_dirac/notes.md",
        "experiments/round10_qca_dirac/claims.tsv",
        "tests/test_round10_qca_dirac.py",
    ):
        p = ROOT / rel
        if p.exists():
            srcs[rel] = sha256(p)

    manifest = {
        "lane": "round10-qca-dirac",
        "command": "python3 -m experiments.round10_qca_dirac.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": srcs,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "qca-dirac checks",
        res["checks"]["total"],
        "failures",
        len(res["checks"]["failures"]),
        "ring_N8_checks",
        res["finite_ring_1d"]["N=8"]["fourier_checks"],
        "ring_N16_checks",
        res["finite_ring_1d"]["N=16"]["fourier_checks"],
        "torus2_checks",
        res["weyl_2d"]["finite_torus_N4"]["fourier_checks"],
        "torus3_checks",
        res["dirac_3d"]["finite_torus_N2"]["fourier_checks"],
    )


if __name__ == "__main__":
    main()
