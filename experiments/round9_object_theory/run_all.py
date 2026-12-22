"""Generate data/results.json and manifest.json for the Round-9 object-theory lane."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

from . import boundaries as bd
from . import cybernetics as cy
from . import objects as ob
from . import transducers as tr

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_object_theory/__init__.py",
    "experiments/round9_object_theory/transducers.py",
    "experiments/round9_object_theory/objects.py",
    "experiments/round9_object_theory/boundaries.py",
    "experiments/round9_object_theory/cybernetics.py",
    "experiments/round9_object_theory/run_all.py",
    "experiments/round9_object_theory/notes.md",
    "experiments/round9_object_theory/claims.tsv",
    "tests/test_round9_object_theory.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frame_persistence_summary() -> Dict[str, Any]:
    """Exact persistence status across rules, widths and frames (speeds)."""
    by_frame: Dict[str, int] = {}
    triples: List[Dict[str, Any]] = []
    for width in (1, 2, 3):
        for speed in (-1, 0, 1):
            count = 0
            for rule in range(256):
                T = ob.moving_region_transducer(rule, width, speed)
                per = tr.persistent_report(T, background_input=0, zero_output=0)
                triples.append(
                    {
                        "rule": rule,
                        "width": width,
                        "speed": speed,
                        "nontrivial_persistent": per["nontrivial_persistent_mode"],
                    }
                )
                if per["nontrivial_persistent_mode"]:
                    count += 1
            by_frame[f"width={width},speed={speed}"] = count
    mv_only = 0
    fx_only = 0
    both = 0
    neither = 0
    grid: Dict[tuple, Dict[int, bool]] = {}
    for row in triples:
        grid.setdefault((row["rule"], row["width"]), {})[row["speed"]] = row[
            "nontrivial_persistent"
        ]
    for _, speeds in grid.items():
        p0 = speeds[0]
        pm = speeds[-1]
        pp = speeds[1]
        moving = pp or pm
        if moving and not p0:
            mv_only += 1
        elif p0 and not moving:
            fx_only += 1
        elif p0 and moving:
            both += 1
        else:
            neither += 1
    return {
        "family": {"rules": "0..255", "widths": [1, 2, 3], "speeds": [-1, 0, 1]},
        "triples_scanned": len(triples),
        "nontrivial_persistent_counts_by_frame": by_frame,
        "rules_x_widths": {
            "moving_only": mv_only,
            "fixed_only": fx_only,
            "both_moving_and_fixed": both,
            "neither": neither,
        },
        "rule184_width1_speeds": {
            str(s): next(
                r["nontrivial_persistent"]
                for r in triples
                if r["rule"] == 184 and r["width"] == 1 and r["speed"] == s
            )
            for s in (-1, 0, 1)
        },
    }


def translation_gauge_check(
    rule: int = 184, N: int = 6, horizon: int = 3, width: int = 2, speed: int = 1
) -> Dict[str, Any]:
    """Spacetime translation gauge: shift frame and observation jointly."""
    base_obs = [[(t) % N] for t in range(horizon)]
    base = ob.economy_comparison(
        rule,
        N,
        horizon,
        base_obs,
        [{"a": 0, "width": width, "speed": speed}],
    )
    base_profile = base["candidates"][0]["profile"]
    checks = []
    all_equal = True
    for shift in range(1, N):
        shifted_obs = [[(t + shift) % N] for t in range(horizon)]
        res = ob.economy_comparison(
            rule,
            N,
            horizon,
            shifted_obs,
            [{"a": shift, "width": width, "speed": speed}],
        )
        prof = res["candidates"][0]["profile"]
        same = tr.compare_profiles(base_profile, prof) == "equal"
        if not same:
            all_equal = False
        checks.append(
            {
                "shift": shift,
                "profile": prof,
                "profile_equal_to_base": same,
                "obs_stream_count": res["obs_stream_count"],
            }
        )
    return {
        "rule": rule,
        "N": N,
        "horizon": horizon,
        "base_frame": {"a": 0, "width": width, "speed": speed},
        "base_obs_positions_by_t": base_obs,
        "base_profile": base_profile,
        "shift_checks": checks,
        "all_shifted_profiles_equal": all_equal,
    }


def width3_edge_memory_witness() -> Dict[str, Any]:
    """Explicit hidden-memory witness: states 100 vs 110 (same edges, diff future)."""
    T = ob.moving_region_transducer(184, 3, 1)
    q_a, q_b = 1, 3  # bits 001 -> (s0,s1,s2)=(1,0,0) and 011 -> (1,1,0)
    d = tr.distinguishing_word(T, q_a, q_b)
    return {
        "rule": 184,
        "width": 3,
        "speed": 1,
        "states": {
            "q_a": q_a,
            "pattern_a": "100",
            "q_b": q_b,
            "pattern_b": "110",
        },
        "current_edges_symbol_a": T.lam[q_a][0],
        "current_edges_symbol_b": T.lam[q_b][0],
        "same_current_edges": T.lam[q_a][0] == T.lam[q_b][0],
        "distinguishing": d,
    }


def build_results() -> Dict[str, Any]:
    portraits = []
    for rule in (184,):
        for width in (1, 2, 3, 4):
            for speed in (-1, 0, 1):
                T = ob.moving_region_transducer(rule, width, speed)
                part, rounds = tr.eventual_partition(T)
                portraits.append(
                    {
                        "rule": rule,
                        "width": width,
                        "speed": speed,
                        "input_ports": list(T.input_ports),
                        "output_ports": list(T.output_ports),
                        "profile": tr.cost_profile(T),
                        "eventual_partition": list(part),
                        "refinement_rounds": rounds,
                        "persistent": tr.persistent_report(
                            T, background_input=0, zero_output=0
                        ),
                    }
                )

    frames = ob.frame_family(N=6, max_width=4, speeds=(-1, 0, 1))
    obs_positions_by_t = [[0], [1], [2]]
    economy = ob.economy_comparison(184, 6, 3, obs_positions_by_t, frames)

    extraction_ca = {
        "rule184_w1_v1": cy.ca_object_report(184, 1, 1, accepting_state=1),
        "rule184_w2_v1": cy.ca_object_report(184, 2, 1, accepting_state=1),
        "rule184_w3_v1": cy.ca_object_report(184, 3, 1, accepting_state=1),
        "rule204_w1_v0": cy.ca_object_report(204, 1, 0, accepting_state=1),
    }

    natural = bd.all_rules_boundary_scan(N=5, horizon=3)

    ident = cy.identifiability_report()
    collisions = cy.profile_collision_scan()
    trivial_pair = cy.trivial_vs_object_pair()
    frame_summary = frame_persistence_summary()
    gauge = translation_gauge_check()
    w3_witness = width3_edge_memory_witness()

    results = {
        "lane": "round9_object_theory",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "moving_frame": "R_t = {(a + speed*t + i) mod N : i=0..width-1}",
            "frame_boundary_transducer": (
                "state = core row on R_t; declared initial set = all states; "
                "input ports = external relative positions "
                "[p in range(speed-1, width+speed+1) if p<0 or p>=width] "
                "ordered ascending; state-only output readout = core edge pair "
                "(one port 'edge' for width 1, ports 'edge_L','edge_R' for width>=2)"
            ),
            "cost_profile_encoding": (
                "q minimal behavioral classes; state_bits=ceil(log2 q); "
                "transition_entries=q*2**n_in; program_bits="
                "transition_entries*state_bits + (q if state-only output else "
                "transition_entries)*n_out; clock_bits charged only for layered "
                "phase-indexed realizations (ceil(log2 h) for h>1); no scalar "
                "total is collapsed"
            ),
            "comparison_unit": (
                "componentwise tuple (q, state_bits, clock_bits, "
                "input_bits_per_step, output_bits_per_step, transition_entries, "
                "program_bits); Pareto-minimal = no strictly componentwise "
                "dominating tuple in the declared candidate family"
            ),
            "arithmetic": "exact integers and GF(2)/Boolean tables; no floats",
            "layered_replacement_class": (
                "finite-horizon phase-indexed deterministic layered machine with "
                "backward residual minimization, partial domain equality, and one "
                "global phase clock (ceil(log2 h) bits)"
            ),
            "natural_boundary_combined_objective": (
                "sum_blocks state_bits + 2 * n_internal_cuts (each internal cut "
                "declared to carry 2 boundary channels per step); full cost tuple "
                "reported and global clock constant excluded from the objective"
            ),
        },
        "moving_frame": {
            "rule184_width2_closed_form": ob.rule184_width2_closed_form_check(),
            "rule184_portraits": portraits,
            "frame_persistence_summary": frame_summary,
            "translation_gauge_check": gauge,
        },
        "sensor_actuator_memory_environment": {
            "toy_machines": cy.toy_extraction_report(),
            "ca_objects": extraction_ca,
            "width3_edge_memory_witness": w3_witness,
        },
        "economy_comparison": {
            "rule184_ring6_h3_worldline": economy,
        },
        "natural_boundaries": natural,
        "identifiability_and_controls": {
            "identifiability": ident,
            "trivial_vs_object_identical_cost": trivial_pair,
            "profile_collision_scan": collisions,
        },
        "summary_counts": {
            "moving_frame_portraits": len(portraits),
            "frame_persistence_triples": frame_summary["triples_scanned"],
            "economy_candidates_evaluated": len(economy["candidates"]),
            "economy_candidates_rejected": economy["rejected_count"],
            "economy_pareto_labels": economy["pareto_labels"],
            "natural_boundary_rules_scanned": natural["rules_scanned"],
            "natural_boundary_rules_nontrivial_beats_no_boundary": natural[
                "rules_nontrivial_beats_no_boundary"
            ],
            "natural_boundary_rules_nontrivial_sum_state_bits_below_no_boundary": natural[
                "rules_nontrivial_sum_state_bits_below_no_boundary"
            ],
            "profile_collision_transducers_scanned": collisions[
                "transducers_scanned"
            ],
            "profile_collision_pairs_differing_persistence": collisions[
                "equal_profile_pairs_differing_persistence"
            ],
            "trivial_vs_object_profiles_equal": trivial_pair["profiles_equal"],
        },
    }
    return results


def main() -> None:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")

    source_sha256: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_sha256[rel] = sha256(path)

    manifest = {
        "lane": "round9_object_theory",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha256,
        "command": "python3 -m experiments.round9_object_theory.run_all",
        "test_command": "python3 -m pytest tests/test_round9_object_theory.py -q",
        "claims_file": "experiments/round9_object_theory/claims.tsv",
        "notes_file": "experiments/round9_object_theory/notes.md",
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    sc = results["summary_counts"]
    print(
        "round9_object_theory:",
        "portraits", sc["moving_frame_portraits"],
        "economy_candidates", sc["economy_candidates_evaluated"],
        "pareto", sc["economy_pareto_labels"],
        "boundary_rules", sc["natural_boundary_rules_scanned"],
        "collision_pairs", sc["profile_collision_pairs_differing_persistence"],
    )


if __name__ == "__main__":
    main()
