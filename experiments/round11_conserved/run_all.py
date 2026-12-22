"""Deterministic driver for Round-11 lane B1 (conservation-laws).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
All arithmetic is exact integer/rational/GF(2); results are deterministic.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

from . import analysis, core

LANE = "round11_conserved"
OWNER = "round11-conservation-laws"
COMMAND = "python3 -m experiments.round11_conserved.run_all"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round11_conserved/__init__.py",
    "experiments/round11_conserved/core.py",
    "experiments/round11_conserved/analysis.py",
    "experiments/round11_conserved/run_all.py",
    "experiments/round11_conserved/notes.md",
    "experiments/round11_conserved/claims.tsv",
    "tests/test_round11_conserved.py",
]


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _parse_emergent_token(token: str, lookup: Dict) -> str | None:
    if not token.startswith("EMERGENT("):
        return None
    inner = token[len("EMERGENT(") : -1]
    q = e = w = None
    for part in inner.split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            if k == "q":
                q = int(v)
            elif k == "e":
                e = int(v)
            elif k == "w":
                w = int(v)
    if q is None or e is None or w is None:
        return None
    return lookup.get((q, e, w))


def composition_test_checks(ds: Dict, linsys: Dict) -> Dict:
    comp = ds.get("composition_tests")
    if not comp:
        return {"applicable": False, "reason": "no composition tests in merged table"}
    lookup = {}
    for sid in linsys["species_order"]:
        if sid.startswith("R110-N"):
            a = ds["attrs"][sid]
            lookup[(a["q"], a["e"], a["defect_width"])] = sid
    basis = linsys["count_system"]["basis_vectors"]
    species = linsys["species_order"]
    idx = {s: i for i, s in enumerate(species)}
    records = []
    checked = 0
    conserved = 0
    untestable = 0
    for exp in comp["experiments"]:
        incoming = Counter(exp["incoming_species"])
        out_counts = Counter()
        unmatched = []
        for tok in exp.get("direct_tokens", []):
            if tok in ds["attrs"]:
                out_counts[tok] += 1
            else:
                mapped = _parse_emergent_token(tok, lookup)
                if mapped is None:
                    unmatched.append(tok)
                else:
                    out_counts[mapped] += 1
        testable = not unmatched
        ok = None
        checks = 0
        if testable:
            ok = True
            for b in basis:
                checks += 1
                lhs = sum(b[idx[s]] * c for s, c in incoming.items())
                rhs = sum(b[idx[s]] * c for s, c in out_counts.items())
                if lhs != rhs:
                    ok = False
        if testable:
            checked += 1
            if ok:
                conserved += 1
        else:
            untestable += 1
        records.append(
            {
                "name": exp["name"],
                "incoming_species": exp["incoming_species"],
                "direct_tokens": exp.get("direct_tokens", []),
                "unmatched_tokens": unmatched,
                "testable_with_count_basis": testable,
                "count_charge_checks": checks,
                "count_charges_conserved": ok,
                "pairwise_captured": exp.get("pairwise_captured"),
            }
        )
    return {
        "applicable": True,
        "experiments": len(records),
        "testable_with_count_basis": checked,
        "conserved_on_testable": conserved,
        "untestable_unregistered_emergent": untestable,
        "records": records,
        "note": (
            "Count-only table charges are checked on the direct compositions; the non-pairwise "
            "experiment emits an unregistered emergent species (q=7,e=0,w=46), so it is not testable "
            "without assigning that residual a charge."
        ),
    }


def build_results() -> Dict:
    merged = analysis.load_merged_results()
    datasets = analysis.parse_datasets(merged)

    micro = analysis.microscopic_invariant_summary()
    linsys = {name: analysis.collision_linear_systems(ds) for name, ds in datasets.items()}
    candidates = {name: analysis.candidate_invariant_tests(ds) for name, ds in datasets.items()}
    replays = analysis.build_micro_replays(datasets)
    bridges = analysis.particle_microscopic_bridges(datasets, linsys)

    # Rule-54 charge audit (binary ECA vs prior 3-state charges).
    rule54_local = micro["local_additive_charges_Q"]["rules"]["54"]
    rule54_gf2 = micro["gf2_linear_invariants"]["rules"]["54"]
    rule54_audit = {
        "binary_eca_local_additive_nontrivial_dims": rule54_local["nontrivial_dimensions"],
        "binary_eca_gf2_linear_nullity_by_n": rule54_gf2["nullity_by_n"],
        "prior_charge_scope": (
            "R11-S12 (three local charges) and R11-S14 (3-site/9-site charges) are for 3-state "
            "reversible/two-species CA families and integrable deformations; they are not binary ECA54 "
            "raw-spin charges and are not imported."
        ),
        "table_count_charge_basis": linsys["rule54"]["count_system"]["basis_vectors"],
        "table_count_velocity_nullity": linsys["rule54"]["count_velocity_system"]["nullity"],
        "table_mod2_nullity": linsys["rule54"]["modular_nullspace"]["2"]["nullity"],
        "table_mod2_torsion_only_vectors": linsys["rule54"]["mod2_lifting"]["torsion_only_vectors"],
        "candidate_net_mover_violations": candidates["rule54"]["candidates"]["signed_count"]["violations"],
        "candidate_velocity_sum_violations": candidates["rule54"]["candidates"]["lab_velocity_sum"]["violations"],
        "status": (
            "refuted for nontrivial Q local additive raw-spin charges support<=6 in caps; "
            "table charges are exact consequences of the 10-entry resolved table only"
        ),
    }

    rule110_audit = {
        "binary_eca_local_additive_nontrivial_dims": micro["local_additive_charges_Q"]["rules"]["110"]["nontrivial_dimensions"],
        "binary_eca_gf2_linear_nullity_by_n": micro["gf2_linear_invariants"]["rules"]["110"]["nullity_by_n"],
        "table_count_charge_nullity": linsys["rule110"]["count_system"]["nullity"],
        "table_count_velocity_nullity": linsys["rule110"]["count_velocity_system"]["nullity"],
        "table_modular_nullities": {
            p: v["nullity"] for p, v in linsys["rule110"]["modular_nullspace"].items()
        },
        "table_mod2_lifts_to_Q": linsys["rule110"]["mod2_lifting"]["basis_lifts_to_Q_charge"],
        "ether_residue_vacuous": candidates["rule110"]["candidates"]["ether_residue_sum_mod_p"][
            "vacuous_or_algebraically_determined"
        ],
        "prior_note": (
            "R11-S10 (Sausedo-Solorio 2010, abstract-level read) assigns per-glider values in binary "
            "collisions; this lane does not claim novelty for Rule-110 glider charge and finds no "
            "microscopic additive/linear charge bridge in the declared caps."
        ),
        "status": (
            "no microscopic additive/linear invariant found in caps; count-only table charges are exact "
            "table consequences but have zero count+velocity nullity and no microscopic bridge"
        ),
    }

    # Outcome counts for summary.
    summary_by_rule = {}
    for name in ("rule110", "rule54", "rule184_alternating", "rule184_zero"):
        ls = linsys[name]
        cand = candidates[name]
        summary_by_rule[name] = {
            "testable_collision_entries": sum(
                1 for e in datasets[name]["collision_entries"] if e["testable"]
            ),
            "control_entries": ls["control_entries"],
            "unresolved_entries_excluded": ls["excluded_unresolved_entries"],
            "count_nullity": ls["count_system"]["nullity"],
            "count_velocity_nullity": ls["count_velocity_system"]["nullity"],
            "candidate_count": len(cand["candidates"]),
            "applicable_candidate_count": sum(
                1 for c in cand["candidates"].values() if c.get("applicable", True)
            ),
            "candidates_violated": sum(
                1 for c in cand["candidates"].values() if c["violations"] > 0
            ),
            "candidates_conserved": sum(
                1
                for c in cand["candidates"].values()
                if c.get("applicable", True) and c["violations"] == 0
            ),
        }

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": 11,
        "evidence_type": (
            "exact integer, GF(2), and rational (Fraction) arithmetic plus SHA-256 over declared finite "
            "rings/tables; no floating point, no numerical SVD, no random sampling"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i of integer; cell 0 leftmost; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
            "open_block": "cells 0..N-1 with zero padding outside; P(F(x)) = P(x) - x_{N-1} for Rule 184",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
            "lab_velocity": "exact rational e/q (cells per lab step)",
            "ether_residue": "(e - s*q) mod p for pure-shift backgrounds (signed representative in (-p/2,p/2])",
            "defect": "D_t = X_t XOR B_t relative to the declared background trajectory",
            "exact_fields": "Q (fractions), GF(2), and GF(p) for declared small primes",
            "trivial_local_density": "constant density plus total difference g(prefix)-g(suffix) on ring",
        },
        "caps": analysis.CAPS,
        "input_provenance": analysis.input_provenance(),
        "microscopic_invariants": micro,
        "collision_table_linear_algebra": linsys,
        "candidate_invariant_tests": candidates,
        "micro_replays": replays,
        "particle_microscopic_bridges": bridges,
        "rule54_known_charge_audit": rule54_audit,
        "rule110_glider_charge_audit": rule110_audit,
        "rule110_composition_test_checks": composition_test_checks(datasets["rule110"], linsys["rule110"]),
        "negative_results": [
            "Naive particle number is violated by every resolved Rule-110 collision entry (334/334) and every Rule-54 entry (10/10), and by both Rule-184 alternating entries (2/2).",
            "Naive particle number is NOT conserved microscopically by ECA54 (witness N=4 1000->1101, 1->3 ones) or ECA110 (witness N=4 1000->1001, 1->2 ones); Rule 184 conserves it exactly on rings.",
            "Naive total defect-cell count fails even on Rule-110 pass-through controls because defect size is phase-dependent.",
            "Rule-110 resolved-table count-only charges (nullity 3) are killed by velocity-moment equations (count+velocity nullity 0); no nonzero Q or extra mod-p charge survives.",
            "Rule-54 resolved table has one Q count+velocity charge (stationary content S02+N01) and one additional mod-2 torsion charge (N01+S01+S03); net mover/signed count and lab velocity sum are violated.",
            "No nontrivial Q-valued local additive spin charge of support <=6 exists for binary ECA54 or ECA110 in the exact coboundary search; no GF(2)-linear raw-spin invariant exists for ECA110 on rings N=3..12.",
            "Rule-110 ether-frame residue sum is identically zero for all species (phase-locked), hence vacuous rather than an independent predictor.",
        ],
        "status_labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
        "summary": {
            "by_rule": summary_by_rule,
            "micro_rule184_ring_failures": micro["rule184_particle_number"]["ring_exhaustive"]["failures"],
            "micro_rule184_open_failures": micro["rule184_particle_number"]["open_exhaustive"]["failures"],
            "micro_rule184_ring_states_checked": micro["rule184_particle_number"]["ring_exhaustive"]["states_checked"],
            "micro_rule184_open_states_checked": micro["rule184_particle_number"]["open_exhaustive"]["states_checked"],
            "local_charge_ring_crosscheck_failures": micro["local_additive_charges_Q"]["ring_crosscheck"]["failures"],
            "micro_replay_hash_failures": replays["hash_failures"],
            "rule110_count_basis_nullity": linsys["rule110"]["count_system"]["nullity"],
            "rule110_count_velocity_nullity": linsys["rule110"]["count_velocity_system"]["nullity"],
            "rule54_count_basis_nullity": linsys["rule54"]["count_system"]["nullity"],
            "rule54_count_velocity_nullity": linsys["rule54"]["count_velocity_system"]["nullity"],
            "rule184_alt_count_basis_nullity": linsys["rule184_alternating"]["count_system"]["nullity"],
            "rule184_alt_count_velocity_nullity": linsys["rule184_alternating"]["count_velocity_system"]["nullity"],
            "rule110_naive_particle_number_violations": candidates["rule110"]["candidates"]["particle_number"]["violations"],
            "rule54_naive_particle_number_violations": candidates["rule54"]["candidates"]["particle_number"]["violations"],
            "rule184_alt_naive_particle_number_violations": candidates["rule184_alternating"]["candidates"]["particle_number"]["violations"],
            "rule184_alt_signed_count_conserved": candidates["rule184_alternating"]["candidates"]["signed_count"]["conserved_on_tested"],
            "bridges_proved": ["rule184_alternating", "rule184_zero"],
            "bridges_not_found": ["rule54", "rule110"],
        },
    }
    return results


def write_manifest(results_bytes: bytes) -> Dict:
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "parameters": analysis.CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    return manifest


def main() -> None:
    results = build_results()
    raw = (json.dumps(results, sort_keys=True, indent=1) + "\n").encode("utf-8")
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "results.json").write_bytes(raw)
    manifest = write_manifest(raw)
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
