#!/usr/bin/env python3
"""Run the exact B2 necessary-geometry probe and write b2_results.json.

Usage (from this directory):
    python3 b2_study.py
"""
from __future__ import annotations

import json
from pathlib import Path

import b2_core

HERE = Path(__file__).resolve().parent
OUT = HERE / "b2_results.json"


def main() -> None:
    data = b2_core.all_analyses()
    data["model_notes"] = {
        "nucleus": (
            "Lane-D base local-event family (supplied potential adjacency is a "
            "declared specialization): VACANT/RAW/SCAFFOLD/ROLE; nucleate/grow/"
            "role/disrupt each read declared neighbours and write one site. "
            "Writable-damage repair sets selected organized sites to VACANT and "
            "uses constructive events only (no disrupt) to re-reach the goal "
            "predicate scaffold>=3 and role>=2."
        ),
        "channel": (
            "Minimal local support model with protected terminals: VACANT/"
            "SCAFFOLD/BLOCKED; grow writes SCAFFOLD at a vacant site with a "
            "scaffold neighbour, blocked sites are not overwritten. Organization "
            "means a scaffold path between terminals; minimum non-terminal "
            "blocked damage to break it is the minimum internal vertex "
            "separator, checked against maximum internally vertex-disjoint "
            "paths (Menger 1927; Diestel Thm 3.3.1)."
        ),
        "no_physical_claim": (
            "All graphs are declared potential-adjacency specializations. No "
            "metric, dimension, spacetime or physical curvature claim is made."
        ),
    }
    OUT.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUT}")
    print("world       n diam kappa degmax  bV  bE  minsep  unrec  cost=|D|")
    for name in b2_core.WORLD_NAMES:
        w = data["worlds"][name]
        print(
            f"{name:11s} {w['n']:2d} {w['diameter']:4d} {w['vertex_connectivity']:5d} "
            f"{w['max_degree']:6d} {w['balanced_boundaries']['min_vertex_boundary']:4d} "
            f"{w['balanced_boundaries']['min_edge_boundary']:4d} "
            f"{str(w['menger']['min_separator_over_nonadjacent_pairs']):>6s} "
            f"{w['nucleus_writable_damage']['min_unrecoverable_damage_size']:5d} "
            f"{str(w['nucleus_writable_damage']['every_recoverable_cost_equals_damage_size']):>8s}"
        )


if __name__ == "__main__":
    main()
