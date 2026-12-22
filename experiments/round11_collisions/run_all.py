"""Generate ``data/results.json`` and ``manifest.json`` for lane round11_collisions."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import collisions
from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round11_collisions/__init__.py",
    "experiments/round11_collisions/core.py",
    "experiments/round11_collisions/collisions.py",
    "experiments/round11_collisions/run_all.py",
    "experiments/round11_collisions/notes.md",
    "experiments/round11_collisions/claims.tsv",
    "tests/test_round11_collisions.py",
]

RULE110_BACKGROUND_CAPS = {"p_max": 14, "L_max": 14}
RULE110_SPECIES_CAPS = {
    "small_seed_len_max": 6,
    "small_ring_periods": 20,
    "small_horizon": 80,
    "small_t0_max": 15,
    "small_q_max": 8,
    "small_min_checks": 20,
    "small_span_max": 40,
    "lcg_trials": 4096,
    "lcg_seed": 777,
    "lcg_stride": 1,
    "lcg_max_seed_len": 24,
    "lcg_bits_seed": 1000,
    "scan_ring_periods": 32,
    "scan_horizon": 120,
    "scan_t0_max": 20,
    "scan_q_max": 30,
    "scan_min_checks": 20,
    "scan_span_max": 50,
}
RULE54_BACKGROUND_CAPS = {"p_max": 4, "L_max": 4}
RULE54_SPECIES_CAPS = {
    "seed_len_max": 4,
    "ring_periods": 60,
    "horizon": 60,
    "t0_max": 10,
    "q_max": 8,
    "min_checks": 25,
    "span_max": 30,
}
RULE54_COLLISION_CAPS = dict(collisions.COLLISION_CAPS)
RULE54_COLLISION_CAPS.update({"ring_periods": 80, "horizon": 80, "separation_scales": [0, 1]})
RULE184_BACKGROUND_CAPS = {"p_max": 4, "L_max": 4}
RULE184_ALT_SPECIES_CAPS = {
    "seed_len_max": 4,
    "ring_periods": 80,
    "horizon": 60,
    "t0_max": 10,
    "q_max": 8,
    "min_checks": 25,
    "span_max": 30,
}
RULE184_ALT_COLLISION_CAPS = dict(collisions.COLLISION_CAPS)
RULE184_ALT_COLLISION_CAPS.update({"ring_periods": 120, "horizon": 80, "separation_scales": [0, 1]})
RULE184_ZERO_SPECIES_CAPS = {
    "seed_len_max": 3,
    "ring_periods": 160,
    "horizon": 60,
    "t0_max": 10,
    "q_max": 8,
    "min_checks": 25,
    "span_max": 10,
}
RULE184_ZERO_COLLISION_CAPS = dict(collisions.COLLISION_CAPS)
RULE184_ZERO_COLLISION_CAPS.update({"ring_periods": 160, "horizon": 60, "separation_scales": [0]})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_background_cycle(cycle: Dict) -> Dict:
    p = cycle["p"]
    L = cycle["L"]
    words = cycle["words"]
    checks = 0
    failures = 0
    for t in range(L):
        nxt = core.step_ring(core.word_to_int(words[t]), cycle["rule"], p)
        checks += 1
        if nxt != core.word_to_int(words[(t + 1) % L]):
            failures += 1
    minimal_p = core.minimal_spatial_period(words[0])
    # no smaller temporal period
    min_L = L
    for d in range(1, L + 1):
        if L % d == 0 and all(words[t] == words[(t + d) % L] for t in range(L)):
            min_L = d
            break
    phase_formula_failures = 0
    phase_formula_checks = 0
    if cycle["pure_shift"] and cycle["shift_s"] is not None:
        s = cycle["shift_s"]
        row = core.word_to_int(words[0])
        for t in range(L):
            for i in range(p):
                # F^t(w)[i] = w[(i - s*t) mod p]
                cur = row
                for _ in range(t):
                    cur = core.step_ring(cur, cycle["rule"], p)
                phase_formula_checks += 3
                phase_formula_failures += (
                    ((cur >> i) & 1)
                    != ((row >> ((i - s * t) % p)) & 1)
                )
    return {
        "p": p,
        "L": L,
        "words": words,
        "pure_shift": cycle["pure_shift"],
        "shift_s": cycle["shift_s"],
        "temporal_period_minimal": min_L == L,
        "spatial_period_minimal": minimal_p == p,
        "cycle_checks": checks,
        "cycle_failures": failures,
        "phase_formula_checks": phase_formula_checks,
        "phase_formula_failures": phase_formula_failures,
    }


def validate_species_alignment_persistence(
    cycle: Dict,
    species: Dict,
    T: int = 300,
    ring_periods: int = 70,
) -> Dict:
    """Finite exact validation that a species placement reproduces its cycle."""
    p = cycle["p"]
    n = p * ring_periods
    center = (n // 2 // p) * p
    B = core.background_rows(cycle, n, T)
    base = B[0]
    results = []
    for al in species["alignments"]:
        a = center - ((center - al["anchor_residue"]) % p)
        D0 = collisions.template_mask(species["shapes"], al["phase"], a, n)
        cur = base ^ D0
        ok = True
        for t in range(T + 1):
            D = cur ^ B[t]
            ph, aa = collisions.kinematics(
                species["steps"], species["q"], al["phase"], a, t
            )
            if D != collisions.template_mask(species["shapes"], ph, aa, n):
                ok = False
                break
            if t < T:
                cur = core.step_ring(cur, cycle["rule"], n)
        results.append({"phase": al["phase"], "anchor_residue": al["anchor_residue"], "persistent": ok})
    return {"horizon": T, "ring_size": n, "alignments": results, "all_persistent": all(r["persistent"] for r in results)}


def round9_data_comparison(cyc110: Dict, rule110_species: List[Dict]) -> Dict:
    """Data-only comparison with committed Round-9 Rule-110 results (no code import)."""
    path = ROOT / "experiments/round9_object_rule110/data/results.json"
    if not path.exists():
        return {"available": False}
    r9 = json.loads(path.read_text(encoding="utf-8"))
    bg = r9["background_discovery"]["background"]
    gl = r9["glider_discovery"]
    r9_species = []
    for sp in gl["species"]:
        r9_species.append(
            {
                "q": sp["q"],
                "d": sp["d"],
                "canonical_shape_cycle": sp["canonical_shape_cycle"],
                "defect_sizes_by_phase": sp["defect_sizes_by_phase"],
            }
        )
    r9_keys = {
        (sp["q"], sp["d"], tuple(tuple(sh) for sh in sp["canonical_shape_cycle"]))
        for sp in r9["glider_discovery"]["species"]
    }
    our_keys = {
        (sp["q"], sp["e"], tuple(tuple(sh) for sh in sp["shapes"]))
        for sp in rule110_species
    }
    matched = sorted(r9_keys & our_keys)
    return {
        "available": True,
        "round9_ether_word": bg["word"],
        "round9_p": bg["p"],
        "round9_s": bg["s"],
        "round9_temporal_period": bg["temporal_period"],
        "ether_word_matches": bg["word"] == cyc110["words"][0] and cyc110["p"] == bg["p"] and cyc110["shift_s"] == bg["s"],
        "round9_species_count": len(r9_species),
        "round9_species": r9_species,
        "round9_species_exact_matches": len(matched),
        "round9_species_exact_match_keys": [
            {"q": k[0], "e": k[1], "shapes": [list(sh) for sh in k[2]]} for k in matched
        ],
        "all_round9_species_reproduced": len(matched) == len(r9_keys),
        "our_species_count": len(rule110_species),
        "our_extra_species": [
            {"q": sp["q"], "e": sp["e"], "defect_width": sp["defect_width"], "species_id": sp["species_id"]}
            for sp in rule110_species
            if (sp["q"], sp["e"], tuple(tuple(sh) for sh in sp["shapes"])) not in r9_keys
        ],
        "note": "Round-9 data read as data only; our discovery uses a declared bounded seed scan and canonical signature cycle.",
    }


def build_results() -> Dict:
    # ---- Rule 110 primary ----
    census110 = core.enumerate_background_cycles(110, **RULE110_BACKGROUND_CAPS)
    cyc110 = core.select_rule110_background(census110["cycles"])
    bg110 = verify_background_cycle(cyc110)
    disc110 = core.discover_rule110_species(cyc110, RULE110_SPECIES_CAPS)
    species110 = disc110["species"]
    table_species110 = [
        s
        for s in species110
        if s["q"] <= collisions.COLLISION_CAPS["table_species_q_max"]
        and s["defect_width"] <= collisions.COLLISION_CAPS["table_species_width_max"]
    ]
    table110 = collisions.build_pair_table(
        cyc110,
        species110,
        collisions.COLLISION_CAPS,
        "R110",
        "R110",
        table_species=table_species110,
        include_non_approaching=False,
        separation_scales=collisions.COLLISION_CAPS["separation_scales"],
    )
    # validate emergent species independently
    for sp in table110["emergent_species"]:
        sp_work = dict(sp)
        al = core.find_alignments(110, cyc110, sp_work, align_periods=16)
        sp_work["alignments"] = al
        sp["alignments"] = al
        sp["alignment_count"] = len(al)
        val = validate_species_alignment_persistence(cyc110, sp_work, T=300, ring_periods=70)
        sp["persistence_validation"] = val
    summary110 = collisions.summarize_table(table110["entries"])
    consistency110 = collisions.separation_scale_consistency(table110["entries"])
    controls110 = collisions.build_negative_controls_rule110(
        cyc110, species110, table_species110, collisions.COLLISION_CAPS
    )
    composition110 = collisions.run_rule110_composition_suite(
        cyc110, species110, table110, collisions.COLLISION_CAPS
    )

    # ---- Rule 54 secondary ----
    census54 = core.enumerate_background_cycles(54, **RULE54_BACKGROUND_CAPS)
    cyc54 = core.select_high_period_cycle(census54["cycles"], 4, None)
    bg54 = verify_background_cycle(cyc54)
    disc54 = core.discover_species_on_cycle(
        54,
        cyc54,
        RULE54_SPECIES_CAPS["seed_len_max"],
        RULE54_SPECIES_CAPS["ring_periods"],
        RULE54_SPECIES_CAPS["horizon"],
        RULE54_SPECIES_CAPS["t0_max"],
        RULE54_SPECIES_CAPS["q_max"],
        RULE54_SPECIES_CAPS["min_checks"],
        RULE54_SPECIES_CAPS["span_max"],
        "R54",
    )
    species54 = disc54["species"]
    table54 = collisions.build_pair_table(
        cyc54,
        species54,
        RULE54_COLLISION_CAPS,
        "R54",
        "R54",
        table_species=species54,
        include_non_approaching=False,
        separation_scales=RULE54_COLLISION_CAPS["separation_scales"],
    )
    controls54 = collisions.build_negative_controls_generic(
        cyc54,
        species54,
        RULE54_COLLISION_CAPS,
        same_species=True,
        separating_pairs=[("R54-S01", "R54-S03"), ("R54-S01", "R54-S02"), ("R54-S02", "R54-S03")],
        label_prefix="R54",
    )

    # ---- Rule 184 secondary: alternating-flow background ----
    census184 = core.enumerate_background_cycles(184, **RULE184_BACKGROUND_CAPS)
    cyc184_alt = core.select_high_period_cycle(census184["cycles"], 2, True)
    bg184_alt = verify_background_cycle(cyc184_alt)
    disc184_alt = core.discover_species_on_cycle(
        184,
        cyc184_alt,
        RULE184_ALT_SPECIES_CAPS["seed_len_max"],
        RULE184_ALT_SPECIES_CAPS["ring_periods"],
        RULE184_ALT_SPECIES_CAPS["horizon"],
        RULE184_ALT_SPECIES_CAPS["t0_max"],
        RULE184_ALT_SPECIES_CAPS["q_max"],
        RULE184_ALT_SPECIES_CAPS["min_checks"],
        RULE184_ALT_SPECIES_CAPS["span_max"],
        "R184",
    )
    species184_alt = disc184_alt["species"]
    table184_alt = collisions.build_pair_table(
        cyc184_alt,
        species184_alt,
        RULE184_ALT_COLLISION_CAPS,
        "R184",
        "R184",
        table_species=species184_alt,
        include_non_approaching=False,
        separation_scales=RULE184_ALT_COLLISION_CAPS["separation_scales"],
    )
    controls184_alt = collisions.build_negative_controls_generic(
        cyc184_alt,
        species184_alt,
        RULE184_ALT_COLLISION_CAPS,
        same_species=True,
        separating_pairs=[("R184-S01", "R184-S02")],
        label_prefix="R184alt",
    )

    # ---- Rule 184 secondary: zero-background single-car baseline ----
    zero_cycles = [c for c in census184["cycles"] if c["p"] == 1 and c["L"] == 1 and c["words"] == ["0"]]
    if not zero_cycles:
        raise RuntimeError("zero background not found in Rule-184 census")
    cyc184_zero = zero_cycles[0]
    bg184_zero = verify_background_cycle(cyc184_zero)
    disc184_zero = core.discover_species_on_cycle(
        184,
        cyc184_zero,
        RULE184_ZERO_SPECIES_CAPS["seed_len_max"],
        RULE184_ZERO_SPECIES_CAPS["ring_periods"],
        RULE184_ZERO_SPECIES_CAPS["horizon"],
        RULE184_ZERO_SPECIES_CAPS["t0_max"],
        RULE184_ZERO_SPECIES_CAPS["q_max"],
        RULE184_ZERO_SPECIES_CAPS["min_checks"],
        RULE184_ZERO_SPECIES_CAPS["span_max"],
        "R184Z",
    )
    species184_zero = disc184_zero["species"]
    controls184_zero = collisions.build_negative_controls_generic(
        cyc184_zero,
        species184_zero,
        RULE184_ZERO_COLLISION_CAPS,
        same_species=True,
        separating_pairs=[],
        label_prefix="R184zero",
    )
    adjacent184 = collisions.rule184_adjacent_cluster_experiment(RULE184_ZERO_COLLISION_CAPS)

    caps = {
        "rule110_background": RULE110_BACKGROUND_CAPS,
        "rule110_species": RULE110_SPECIES_CAPS,
        "rule110_collision": collisions.COLLISION_CAPS,
        "rule54_background": RULE54_BACKGROUND_CAPS,
        "rule54_species": RULE54_SPECIES_CAPS,
        "rule54_collision": RULE54_COLLISION_CAPS,
        "rule184_background": RULE184_BACKGROUND_CAPS,
        "rule184_alternating_species": RULE184_ALT_SPECIES_CAPS,
        "rule184_alternating_collision": RULE184_ALT_COLLISION_CAPS,
        "rule184_zero_species": RULE184_ZERO_SPECIES_CAPS,
        "rule184_zero_collision": RULE184_ZERO_COLLISION_CAPS,
        "alignment_horizon": collisions.ALIGNMENT_HORIZON,
    }

    control_summary = {
        "rule110_controls": len(controls110),
        "rule110_all_non_colliding": all(not c["collision_detected"] for c in controls110),
        "rule110_all_pass_through_multiset_ok": all(c["control"]["pass_through_multiset_ok"] for c in controls110),
        "rule110_all_residual_zero": all(c["control"]["residual_zero"] for c in controls110),
        "rule54_controls": len(controls54),
        "rule54_all_non_colliding": all(not c["collision_detected"] for c in controls54),
        "rule184_alt_controls": len(controls184_alt),
        "rule184_alt_all_non_colliding": all(not c["collision_detected"] for c in controls184_alt),
        "rule184_zero_controls": len(controls184_zero),
        "rule184_zero_all_non_colliding": all(not c["collision_detected"] for c in controls184_zero),
    }

    results = {
        "lane": "round11_collisions",
        "evidence_type": "exact integer/boolean arithmetic and SHA-256 over finite rings; no floating point",
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "declared_accounting_observables": [
            "species count vector (incoming and outgoing)",
            "total defect cells at t=0 and t=T",
            "sum of reduced incoming/outgoing velocities",
        ],
        "accounting_note": "Accounting observables are exact per entry; no conservation is claimed. Annihilation, creation and unresolved entries are explicit counterexamples to naive particle-number or defect-cell constancy.",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i of integer; update x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
            "defect": "D_t = X_t XOR B_t relative to declared background cycle B_t",
            "excitation": "rigid defect D_{t+q} = shift_e(D_t); lab velocity e/q; ether residue (e-s*q) mod p for pure-shift backgrounds",
            "species_signature": "minimal (q,e) + canonical cyclic rotation of normalized defect-support shapes + per-phase anchor steps + exact alignment set",
        },
        "caps": caps,
        "background_discovery": {
            "rule110": {
                "census_cycle_count": census110["cycle_count"],
                "census_checks": census110["checks"],
                "census_pure_shift_checks": census110["pure_shift_checks"],
                "selected_cycle": cyc110,
                "verification": bg110,
            },
            "rule54": {
                "census_cycle_count": census54["cycle_count"],
                "census_checks": census54["checks"],
                "selected_cycle": cyc54,
                "verification": bg54,
            },
            "rule184_alternating": {
                "census_cycle_count": census184["cycle_count"],
                "census_checks": census184["checks"],
                "selected_cycle": cyc184_alt,
                "verification": bg184_alt,
            },
            "rule184_zero": {
                "selected_cycle": cyc184_zero,
                "verification": bg184_zero,
            },
        },
        "species_discovery": {
            "rule110": {
                "species": species110,
                "species_count": len(species110),
                "table_species_ids": [s["species_id"] for s in table_species110],
                "table_species_count": len(table_species110),
                "decomposable_species_removed": disc110["decomposable_species_removed"],
                "stage_small": disc110["stage_small"],
                "stage_scan": disc110["stage_scan"],
                "stage_small_species_count": disc110["stage_small_species_count"],
                "stage_new_velocity_count": disc110["stage_new_velocity_count"],
            },
            "rule54": disc54,
            "rule184_alternating": disc184_alt,
            "rule184_zero": disc184_zero,
        },
        "round9_data_comparison": round9_data_comparison(cyc110, species110),
        "rule110": {
            "collision_table": {
                "entries": table110["entries"],
                "count": table110["count"],
                "emergent_species": table110["emergent_species"],
                "emergent_count": table110["emergent_count"],
                "summary": summary110,
                "separation_scale_consistency": consistency110,
            },
            "negative_controls": controls110,
            "composition_tests": composition110,
        },
        "rule54": {
            "collision_table": {
                "entries": table54["entries"],
                "count": table54["count"],
                "emergent_species": table54["emergent_species"],
                "emergent_count": table54["emergent_count"],
                "summary": collisions.summarize_table(table54["entries"]),
                "separation_scale_consistency": collisions.separation_scale_consistency(table54["entries"]),
            },
            "negative_controls": controls54,
        },
        "rule184": {
            "alternating_background": {
                "collision_table": {
                    "entries": table184_alt["entries"],
                    "count": table184_alt["count"],
                    "emergent_species": table184_alt["emergent_species"],
                    "emergent_count": table184_alt["emergent_count"],
                    "summary": collisions.summarize_table(table184_alt["entries"]),
                    "separation_scale_consistency": collisions.separation_scale_consistency(
                        table184_alt["entries"]
                    ),
                },
                "negative_controls": controls184_alt,
            },
            "zero_background": {
                "species": species184_zero,
                "species_count": len(species184_zero),
                "negative_controls": controls184_zero,
                "adjacent_cluster": adjacent184,
            },
        },
        "summary": {
            "rule110_species_discovered": len(species110),
            "rule110_table_species": len(table_species110),
            "rule110_collision_entries": table110["count"],
            "rule110_emergent_species": table110["emergent_count"],
            "rule110_outcome_counts": summary110["by_outcome_kind"],
            "rule110_controls": len(controls110),
            "rule110_composition_tests": composition110["count"],
            "rule54_species": len(species54),
            "rule54_collision_entries": table54["count"],
            "rule54_emergent_species": table54["emergent_count"],
            "rule184_alternating_species": len(species184_alt),
            "rule184_alternating_collision_entries": table184_alt["count"],
            "rule184_zero_species": len(species184_zero),
            "controls_summary": control_summary,
        },
    }
    return results


def main() -> None:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": "round11_collisions",
        "command": "python3 -m experiments.round11_collisions.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    s = results["summary"]
    print(
        "round11_collisions",
        "rule110_species=", s["rule110_species_discovered"],
        "rule110_entries=", s["rule110_collision_entries"],
        "rule110_emergent=", s["rule110_emergent_species"],
        "rule54_entries=", s["rule54_collision_entries"],
        "rule184_entries=", s["rule184_alternating_collision_entries"],
        "results_sha256=", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
