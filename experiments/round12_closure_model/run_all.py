"""Deterministic driver for Round-12 lane A1 (closure model).

Run from the repository root::

    python3 -m experiments.round12_closure_model.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results, all
owned source/notes/claims/test files, command, lane and declared caps).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import reconcile, synthetic

LANE = "round12-closure-model"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
OWNED_SOURCE_FILES = [
    "experiments/round12_closure_model/__init__.py",
    "experiments/round12_closure_model/core.py",
    "experiments/round12_closure_model/collision.py",
    "experiments/round12_closure_model/language.py",
    "experiments/round12_closure_model/reconcile.py",
    "experiments/round12_closure_model/synthetic.py",
    "experiments/round12_closure_model/run_all.py",
    "experiments/round12_closure_model/notes.md",
    "experiments/round12_closure_model/claims.tsv",
    "tests/test_round12_closure_model.py",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def axiom_census() -> List[Dict]:
    return [
        {
            "id": "A1",
            "statement": "ECA rule convention f_R(l,c,h)=(R>>(4*l+2*c+h))&1 on synchronous radius-one finite rings/declared open blocks.",
            "role": "rule semantics",
        },
        {
            "id": "A2",
            "statement": "Ring cell i is bit i; cell 0 leftmost; neighbours mod N; shift_s(w)[i]=w[(i-s) mod p] moves patterns right for s>0.",
            "role": "geometry and velocity sign convention",
        },
        {
            "id": "A3",
            "statement": "A background is a minimal temporal cycle of minimal-period spatial words, canonical under uniform spatial rotation and temporal origin rotation; pure-shift backgrounds satisfy F_R(B_t)=shift_s(B_t) with L=p/gcd(p,s).",
            "role": "background orbit equivalence",
        },
        {
            "id": "A4",
            "statement": "Defect relative to a declared background phase is D_t=X_t XOR B_t; a rigid localized species has minimal temporal period q, displacement d, normalized support shape cycle and anchor steps with sum(steps)=d.",
            "role": "species trajectory definition",
        },
        {
            "id": "A5",
            "statement": "Species equivalence quotients spatial translation (anchor choice), temporal phase shift and background-orbit phase/spatial rotation; it preserves rule, background orbit, q, d, canonical shape/step cycle, minimal periodic window width and declared readout.",
            "role": "canonicalization equivalence relation",
        },
        {
            "id": "A6",
            "statement": "Left-right reflection is quotiented out ONLY when the rule is reflection symmetric (reflected_rule(R)=R); for Rule 110 reflected_rule(110)=124!=110 so reflection is not a species symmetry (Round-11 refutation preserved).",
            "role": "reflection symmetry restriction",
        },
        {
            "id": "A7",
            "statement": "Canonical IDs are deterministic R{rule}-{sha256(canonical payload)[:prefix]} with a collision-free prefix registry recording any prefix extension; full canonical SHA-256 is stored as provenance.",
            "role": "canonical ID determinism",
        },
        {
            "id": "A8",
            "statement": "Language state L=(rule, backgrounds, species set S, reaction table R keyed by species pair/alignment/separation scale/horizon plus declared arity-3 probes, conservation basis C, caps, provenance DAG).",
            "role": "language data model",
        },
        {
            "id": "A9",
            "statement": "One application of Phi is synchronous: declared keys are generated from S at the start of the application; new persistent products enter S and the declared collision domain at the next application; conservation nullspace is recomputed from resolved rows over the resulting species set.",
            "role": "update operator semantics",
        },
        {
            "id": "A10",
            "statement": "Outcome classes are annihilation, resolved_known, non_colliding, emergent_resolved (known/new), unresolved and foreign; foreign carries an exact cap-escape witness; emergent products carry exact persistence/localization certificates.",
            "role": "collision outcome classification",
        },
        {
            "id": "A11",
            "statement": "Conservation basis C is the exact rational nullspace of count equations count_out-count_in=0 over the declared resolved reaction subtable only; unresolved/foreign/uncatalogued rows are excluded and counted; no microscopic or physical conservation claim is made.",
            "role": "conservation scope",
        },
        {
            "id": "A12",
            "statement": "Closure modalities strong_closure, weak_closure/round_fixed_point, hierarchy, non_closure and vacuous are evaluated only within declared finite caps/horizon/rounds; finite observation cannot prove unbounded hierarchy or asymptotic completeness.",
            "role": "closure modality scope and finite-observation limit",
        },
        {
            "id": "A13",
            "statement": "Provenance DAG records first-discovery edges (participant species -> producer collision key -> newly discovered product species); first-discovery edges are acyclic by construction and verified.",
            "role": "provenance DAG semantics",
        },
        {
            "id": "A14",
            "statement": "All arithmetic and hashing are exact integer/boolean/rational (Fraction) arithmetic with SHA-256 over deterministic ASCII JSON; no floating point or wall-clock dependence.",
            "role": "exactness declaration",
        },
    ]


def formalism_summary() -> Dict:
    return {
        "species_representative_fields": [
            "rule",
            "background_orbit",
            "temporal_period_q",
            "displacement_d",
            "reduced_velocity",
            "canonical_shape_cycle",
            "canonical_anchor_steps",
            "minimal_window_width",
            "window_width_convention",
            "readout",
            "reflection_symmetry_allowed",
            "canonical_payload_sha256",
            "id",
        ],
        "language_state_fields": [
            "rule",
            "backgrounds",
            "species",
            "alignments",
            "reaction_table",
            "conservation_basis",
            "caps",
            "provenance",
        ],
        "reaction_key_fields": {
            "arity": "2 (or declared arity-3 probes)",
            "species_pair": "ordered canonical species IDs",
            "alignment": "left/right (phase, anchor_residue)",
            "separation_scale": "integer multiple of background period p",
            "horizon": "declared exact evolution horizon",
        },
        "outcome_classes": [
            "annihilation",
            "resolved_known",
            "non_colliding",
            "emergent_resolved (known/new)",
            "unresolved",
            "foreign (cap escape witness)",
        ],
        "closure_modalities": {
            "strong_closure": "non-empty S, full declared-domain coverage, every outcome resolved in S, no unresolved/foreign/uncatalogued outcomes",
            "weak_closure/round_fixed_point": "Phi(L)=L (stabilized projection) with no new species; unresolved outcomes permitted and reported",
            "hierarchy": "at least two consecutive growth rounds adding new canonical species with strictly increasing measured defect width; bounded evidence only",
            "non_closure": "exact witness of a foreign/cap-escaping product or declared-domain growth escape",
            "vacuous": "no persistent localized species in declared caps",
        },
        "termination_rules": "iterate to stabilized round fixed point or explicit max_rounds cap; every search declares q_max, width_max, horizon, separation scales, max_keys, ring periods and residual caps",
        "finite_observation_scope": "bounded scans/caps/rounds give exact bounded evidence only; induction/invariant hypotheses would be needed for unbounded claims",
        "label": "scoping/model milestone; no closure theorem claim yet",
    }


def compute_results() -> Dict:
    real_out = reconcile.run_real_data_checks()
    recon = real_out["recon"]
    invariance = synthetic.run_canonicalization_invariance_checks(recon)
    synthetic_cases = synthetic.run_synthetic_closure_cases()

    recon_checks = recon["public"]["checks"]
    real_checks = real_out["results"]["checks"]
    total_failures = (
        recon_checks["failures"]
        + real_checks["failures"]
        + invariance["failures"]
        + synthetic_cases["failures"]
    )
    results = {
        "lane": LANE,
        "round": 12,
        "evidence_type": "exact integer/boolean/rational arithmetic and SHA-256 over finite rings; no floating point",
        "conventions": {
            "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i is bit i of integer; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p] (pattern moves right for s>0)",
            "background": "minimal temporal cycle of minimal spatial period words; pure-shift has F_R(B_t)=shift_s(B_t), L=p/gcd(p,s)",
            "defect": "D_t = X_t XOR B_t relative to declared background phase",
            "species": "rigid defect D_{t+q}=shift_d(D_t) with canonical shape/step cycle and minimal window width",
            "labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        },
        "formalism": formalism_summary(),
        "axiom_census": axiom_census(),
        "caps": {
            "round11_real_data": reconcile.REAL_CAPS,
            "synthetic_scan": {
                "ring_periods": 40,
                "seed_len_max": 2,
                "horizon": 12,
                "q_max": 4,
                "min_checks": 4,
                "span_max": 4,
                "t0_max": 2,
            },
        },
        "round11_reconciliation": recon["public"],
        "canonicalization_invariance": invariance,
        "synthetic_closure_cases": synthetic_cases,
        "round11_real_data": real_out["results"],
        "checks_summary": {
            "reconciliation_failures": recon_checks["failures"],
            "real_data_failures": real_checks["failures"],
            "canonicalization_invariance_failures": invariance["failures"],
            "synthetic_closure_case_failures": synthetic_cases["failures"],
            "canonicalization_invariance_checks": invariance["checks"],
            "mapping_table_rows": len(recon["public"]["mapping_table"]),
            "registry_species_count": recon["public"]["registry"]["species_count"],
            "phi_repeat_deterministic": real_out["results"]["phi_determinism"][
                "repeat_equal"
            ],
            "direct_replays_passed": real_checks["direct_replays_count"]
            - real_checks["direct_replay_failures"],
            "direct_replays_total": real_checks["direct_replays_count"],
            "total_failures": total_failures,
            "all_checks_passed": total_failures == 0,
        },
    }
    return results


def write_manifest(results_sha256: str) -> Dict:
    source_hashes = {}
    for rel in OWNED_SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"owned source file missing: {rel}")
        source_hashes[rel] = sha256_file(path)
    manifest = {
        "command": "python3 -m experiments.round12_closure_model.run_all",
        "lane": LANE,
        "parameters": {
            "round11_real_data_caps": reconcile.REAL_CAPS,
            "synthetic_scan_caps": {
                "ring_periods": 40,
                "seed_len_max": 2,
                "horizon": 12,
                "q_max": 4,
                "min_checks": 4,
                "span_max": 4,
                "t0_max": 2,
            },
        },
        "results_file": "data/results.json",
        "results_sha256": results_sha256,
        "source_sha256": source_hashes,
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = compute_results()
    out_dir = LANE_DIR / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"
    results_path.write_text(
        json.dumps(results, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    results_sha = sha256_file(results_path)
    manifest = write_manifest(results_sha)
    cs = results["checks_summary"]
    print(
        f"lane={LANE} failures={cs['total_failures']} "
        f"all_checks_passed={cs['all_checks_passed']} "
        f"mapping_rows={cs['mapping_table_rows']} "
        f"registry_species={cs['registry_species_count']} "
        f"results_sha256={manifest['results_sha256']}"
    )


if __name__ == "__main__":
    main()
