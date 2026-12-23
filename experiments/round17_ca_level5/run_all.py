"""Deterministic runner for Round-17 Wave-3 lane `round17_ca_level5`.

Usage (from repo root):
    python3 -m experiments.round17_ca_level5.run_all

Writes ``data/results.json`` in canonical JSON (sorted keys, 2-space indent,
trailing newline).  No floating point, randomness, wall clock or sibling-lane
import.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core


def build_results() -> dict:
    return core.build_all()


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    rt = results["rule150_resource_table"]
    cc = results["circulant_census"]
    nl = results["nonlinear_census"]
    gs = results["gram_spot_checks"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"bridge inequality checks={rt['bridge_inequality_checks']} "
          f"failures={rt['bridge_inequality_failures']}")
    print(f"rule150 spectrum certs all={all(v['all_pairs_spectra_identical'] for v in rt['spectrum_certificates'].values())}")
    print(f"circulant census size<=2 and dual all={cc['all_size_le_2_and_dual']}")
    print(f"nonlinear N3 all depth1={nl['N3']['all_tensors_already_depth_1']} "
          f"N4 no cross-depth full match={nl['N4']['no_cross_depth_matched_complete_spectrum']}")
    print(f"gram spot checks cuts={gs['cuts_checked']} mismatches={gs['mismatches']}")


if __name__ == "__main__":
    main()
