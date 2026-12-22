"""Write data/results.json and manifest.json for the round9-renorm-spec-adv lane."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core


def _write_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, indent=1, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    lane_dir = Path(__file__).resolve().parent
    root = lane_dir.parents[1]  # repo root
    data_dir = lane_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    results = core.build_results()
    results_path = data_dir / "results.json"
    _write_json(results_path, results)
    results_sha256 = hashlib.sha256(results_path.read_bytes()).hexdigest()

    source_sha256 = {
        rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
        for rel in sorted(core.OWNED_SOURCE_FILES)
    }
    manifest = {
        "lane": "round9_renorm_spec_adv",
        "owner": "round9-renorm-spec-adv",
        "round": 9,
        "deterministic": True,
        "command": "python3 -m experiments.round9_renorm_spec_adv.run_all",
        "test_command": "python3 -m pytest -q tests/test_round9_renorm_spec_adv.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha256,
        "source_sha256": source_sha256,
    }
    _write_json(lane_dir / "manifest.json", manifest)


if __name__ == "__main__":
    main()
