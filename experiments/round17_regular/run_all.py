"""Deterministic runner for Round-17 lane `regular`.

Usage (from repo root):
    python3 -m experiments.round17_regular.run_all

Writes ``data/results.json`` with canonical JSON (sorted keys, sorted
indentation) containing every exact certificate and the provenance hashes of
the Round-17 inputs the lane builds on.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core

PROVENANCE_PATHS = [
    "ROUND17_BRIEF.md",
    "LANE_BOARD_ROUND17.md",
    "tools/build_claims.py",
    "experiments/round17_balanced/notes.md",
    "experiments/round17_ca/notes.md",
    "experiments/round17_isospectral/notes.md",
]


def build_results() -> dict:
    return {
        "lane": "round17_regular",
        "owner": "round17-regular",
        "round": 17,
        "conventions": core.conventions_section(),
        "m_infty_properties": core.m_infty_properties_section(),
        "bipartite_regularization": core.bipartite_regularization_section(),
        "quantum_functionals": core.quantum_functional_section(),
        "ca_regular": core.ca_regular_section(),
        "group_lu_obstruction": core.group_lu_section(),
        "oa_ame_obstruction": core.oa_section(),
        "obstruction_register": core.obstruction_register_section(),
        "open_questions": core.open_questions_section(),
        "provenance_sha256": core.provenance_hashes(PROVENANCE_PATHS),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    b = results["bipartite_regularization"]
    print("bipartite: rooted_t2_in_M(Delta2)="
          f"{b['rooted_t2_witness']['rooted_measure_in_M_Delta2']} "
          f"unit_separation={b['unit_tensor_separation']['mass_bound_strictly_less_than_1']}")
    q = results["quantum_functionals"]
    print(f"quantum: A3_eq_Delta3={q['A3_equals_Delta3_complete_profile']} "
          f"all_flat_rank3={q['A3_all_cuts_flat_rank3']}")
    ca = results["ca_regular"]
    print(f"ca: lambda_mismatches={ca['lambda_profile_mismatches_P_vs_P2']} "
          f"depth1_rules={ca['depth1_rules_realizing_P2']} "
          f"rule150_depth2_ok={ca['rule150_depth2_realizes_P2']}")
    g = results["group_lu_obstruction"]
    print(f"group: Z4~Z2xZ2={g['Z4_Z2xZ2']['local_unitary_maps_T_Z4_to_T_Z2xZ2']} "
          f"D4~Q8={g['D4_Q8']['local_unitary_U_maps_T_D4_to_T_Q8']}")
    o = results["oa_ame_obstruction"]
    print(f"oa: profiles_equal={o['profiles_equal']} maximal={o['all_cuts_maximally_mixed_rank']} "
          f"rank={o['exact_rank_and_border_rank']}")


if __name__ == "__main__":
    main()
