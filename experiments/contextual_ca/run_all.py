"""Generate deterministic data and manifest for the contextual CA atlas (lane 2)."""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

from . import atlas

ROOT = Path(__file__).resolve().parents[2]
PKG_DIR = Path(__file__).resolve().parent
DATA_DIR = PKG_DIR / "data"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def json_bytes(obj) -> bytes:
    return (
        json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("utf-8")


def write_json(name: str, obj, files: dict) -> None:
    data = json_bytes(obj)
    path = DATA_DIR / name
    path.write_bytes(data)
    files[name] = {
        "bytes": len(data),
        "sha256": sha256_bytes(data),
    }


def build_all() -> dict:
    data = {}
    data["all256_w2h1"] = atlas.build_all256_w2h1()
    data["all256_w3h1"] = atlas.build_all256_w3h1()
    data["all256_w2h2_ring_scan"] = atlas.build_all256_w2h2_ring_and_scan()
    data["all256_w3h2_scan"] = atlas.build_all256_w3h2_scan()
    data["all256_closed_ring"] = atlas.build_all256_closed_ring()
    data["cut_spectra_w2h1"] = atlas.build_cut_spectra_w2h1()
    data["ring_n3_graph_spectra"] = atlas.build_ring_n3_graph_spectra()
    data["search_separations"] = atlas.search_cut_spectrum_separations(
        data["cut_spectra_w2h1"],
        data["all256_w2h1"],
        data["ring_n3_graph_spectra"],
        data["all256_closed_ring"],
    )
    data["ordering_reversals"] = atlas.search_ordering_reversals(
        data["all256_w2h1"], data["all256_w3h1"], data["all256_w3h2_scan"]
    )
    data["rule90_closed_open"] = atlas.build_rule90_closed_open_report()
    data["atlas_curated"] = atlas.build_curated_atlas()
    data["atlas_heldout"] = atlas.build_heldout_atlas()
    data["memory_examples"] = atlas.build_memory_examples()
    return data


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    data = build_all()
    files = {}
    for name, obj in data.items():
        write_json(f"{name}.json", obj, files)
    # Source hashes (package code only; tests are hashed separately if present).
    source_files = {}
    for path in sorted(PKG_DIR.glob("*.py")):
        source_files[path.name] = {
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        }
    manifest = {
        "lane": "round3-lane2-contextual-ca",
        "command": "python3 -m experiments.contextual_ca.run_all",
        "conventions": {
            "rule": "f_r(l,c,h)=(r>>(4*l+2*c+h))&1",
            "open_block_time": "trace pair (x^t_0,x^t_{w-1}) emitted at t=0..h-1 before reading b_t; update to x^{t+1}; final x^h emitted after h updates",
            "boundary_code": "b=2*L+R",
            "cost": "persistent_bits=ceil(log2(max_t class_count_t)); transitions counted separately",
            "exactness": "all counts/ranks/charpolys exact integers/rationals; GF(2) and mod-1000003 ranks reported separately as modular cross-checks/lower bounds",
        },
        "parameters": {
            "curated_rules": list(atlas.CURATED_RULES),
            "heldout_rules": list(atlas.HELDOUT_RULES),
            "scan_alphabets": [list(a) for a in atlas.SCAN_ALPHABETS],
            "open_observation_modes": {
                k: list(v) for k, v in atlas.OBS_MODES.items()
            },
            "ring_observation_modes": {
                k: list(v) for k, v in atlas.RING_OBS_MODES.items()
            },
            "feedback_environments": list(atlas.FEEDBACK_NAMES),
        },
        "data_files": files,
        "source_files": source_files,
        "versions": {
            "python": sys.version.split()[0],
            "python_implementation": platform.python_implementation(),
            "sympy": __import__("sympy").__version__,
        },
        "summary_counts": {
            "curated_environment_entries": len(data["atlas_curated"]["environment_family_entries"]),
            "curated_observation_entries": len(data["atlas_curated"]["observation_restriction_entries"]),
            "curated_closed_ring_entries": len(data["atlas_curated"]["closed_ring_entries"]),
            "curated_detailed_records": len(data["atlas_curated"]["detailed_records"]),
            "heldout_entries": len(data["atlas_heldout"]["entries"]),
            "heldout_observation_entries": len(data["atlas_heldout"]["observation_restriction_entries"]),
            "heldout_closed_ring_entries": len(data["atlas_heldout"]["closed_ring_entries"]),
            "all256_w2h1_alphabets": len(data["all256_w2h1"]["sections"]["alphabets_default_trace_final"]) * 256,
            "all256_w3h1_alphabets": len(data["all256_w3h1"]["sections"]["alphabets_default_trace_final"]) * 256,
            "all256_w2h1_observation_modes": {
                env: len(obs) * 256
                for env, obs in data["all256_w2h1"]["sections"]["observation_restrictions"].items()
            },
            "all256_closed_ring_N3_h1": len(data["all256_closed_ring"]["sections"]["N3_h1"]) * 256,
        },
        "deterministic": True,
        "no_wall_clock_fields": True,
    }
    manifest_bytes = json_bytes(manifest)
    (DATA_DIR / "manifest.json").write_bytes(manifest_bytes)
    print("Wrote", len(files), "data files and manifest.json")


if __name__ == "__main__":
    main()
