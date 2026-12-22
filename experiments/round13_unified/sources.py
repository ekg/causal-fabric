"""Data-only provenance loader for merged Stage-A Round-13 outputs.

Committed Stage-A ``results.json`` files are parsed as data only; no cross-lane
code is imported.  Every input is recorded with path, byte size and SHA-256.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict

STAGE_A_RESULTS = {
    "refdom_formalism": "experiments/round13_refdom_formalism/data/results.json",
    "refdom_discovery": "experiments/round13_refdom_discovery/data/results.json",
    "closure_chemistry": "experiments/round13_closure_chemistry/data/results.json",
    "closure_theory": "experiments/round13_closure_theory/data/results.json",
    "topo_charges": "experiments/round13_topo_charges/data/results.json",
    "intrinsic_id": "experiments/round13_intrinsic_id/data/results.json",
    "bench": "experiments/round13_bench/data/results.json",
}

ROUND11_RESULTS = {
    "round11_object_discovery": "experiments/round11_object_discovery/data/results.json",
    "round11_collisions": "experiments/round11_collisions/data/results.json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sources(root: Path) -> Dict:
    data: Dict[str, Dict] = {}
    provenance: Dict[str, Dict] = {}
    inputs = {**STAGE_A_RESULTS, **ROUND11_RESULTS}
    for name, rel in inputs.items():
        path = root / rel
        raw = path.read_bytes()
        provenance[name] = {
            "path": rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "present": True,
        }
        data[name] = json.loads(raw.decode("utf-8"))
    return {"data": data, "provenance": provenance}
