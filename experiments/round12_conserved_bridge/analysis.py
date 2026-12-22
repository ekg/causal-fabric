"""Exact conservation-bridge analysis for Round-12 lane B2.

This module parses committed Round-11/Stage-A JSON files as data (verified by
SHA-256), performs lane-local exact microscopic-invariant searches, re-derives
the resolved collision-table charge systems, tests microscopic bridges and
obstructions, audits the Sausedo-Solorio (2010) full text, and records explicit
counterexamples.  No sibling-lane code is imported.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent

INPUT_FILES = {
    "round11_collisions": "experiments/round11_collisions/data/results.json",
    "round11_conserved": "experiments/round11_conserved/data/results.json",
    "round11_rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "round12_closure_model": "experiments/round12_closure_model/data/results.json",
    "round12_bench": "experiments/round12_bench/data/results.json",
}

INPUT_EXPECTED_SHA256 = {
    "round11_collisions": "4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf",
    "round11_conserved": "092943312117ab09367a2f944d2fd83a8fd2a7974466a2d247dee886dfa4c948",
    "round11_rule110_catalog": "703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891",
    "round12_closure_model": "69961d93000549f50bb2910dc4fc14e50f2df69bd497e66e4dec90de9b6888bb",
    "round12_bench": "da7a5f0f6c152f17d63e9096bdbe8542340ae789217963a6ea0d8d2dcfb6b496",
}

DOCUMENTS = {
    "ROUND12_BRIEF.md": "b25136067349f0f3fb3ebb673adfec38f020da946c25797c8fb313662e19eda9",
    "LANE_BOARD_ROUND12.md": "ee6c93943e73b94b3f2927913879b03c1273f02520af8d708314e3c8b15f062d",
    "ROUND11_BRIEF.md": "d44e72c7cae610acbc016d02c65d8ac2fe2250af922c194b18b7a4e726970d06",
    "sources/round11_sources.md": "a7ac1ebc35e5ed8744b4be5b9b6e8aeab47bc1ac0995c8d82977fd6a8737d9c6",
}

STAGE_A_PRESENT = [
    "experiments/round12_closure_model/data/results.json",
    "experiments/round12_bench/data/results.json",
]
STAGE_A_ABSENT = []

STAGE_A_ABSENT_AT_LANE_START = [
    "experiments/round12_rule110_closure",
    "experiments/round12_panel_closure",
]

CAPS = {
    "eca_panel": [184, 54, 110, 90, 102, 170, 0, 255],
    "target_rules": [184, 54, 110],
    "raw_spin_linear_rules": [184, 54, 110, 90, 102, 170, 0, 255],
    "raw_spin_linear_n_min": 3,
    "raw_spin_linear_n_max": 12,
    "raw_spin_linear_primes": [2, 3, 5, 7],
    "local_additive_target_rules": [184, 54, 110],
    "local_additive_target_support_max": 8,
    "local_additive_control_rules": [90, 102, 170, 0, 255],
    "local_additive_control_support_max": 6,
    "local_additive_modular_base_prime": 1000000007,
    "local_additive_modular_certificate_ks": [7, 8],
    "local_additive_coboundary_crosscheck_target_support_max": 5,
    "local_additive_coboundary_crosscheck_control_support_max": 4,
    "local_additive_ring_crosscheck_rules": [54, 110, 184],
    "local_additive_ring_crosscheck_n": 10,
    "local_additive_ring_crosscheck_support_max": 4,
    "staggered_target_rules": [184, 54, 110],
    "staggered_target_support_max": 6,
    "staggered_control_rules": [90, 102, 170, 0, 255],
    "staggered_control_support_max": 4,
    "staggered_ring_crosscheck_rules": [54, 110, 184],
    "staggered_ring_crosscheck_n": 8,
    "staggered_ring_crosscheck_support_max": 3,
    "open_block_rules": [184, 54, 110],
    "open_block_n_values": [4, 6, 8],
    "open_block_support_max": 3,
    "rule184_exhaustive_n_min": 1,
    "rule184_exhaustive_n_max": 12,
    "naive_number_witness_n_min": 4,
    "naive_number_witness_n_max": 8,
    "non_injective_witness_n_min": 3,
    "non_injective_witness_n_max": 8,
    "rule184_superposition_n_values": [2, 4, 6, 8, 10],
    "rule184_superposition_steps": 6,
    "species_charge_map_rules": ["rule110", "rule54", "rule184_alternating", "rule184_zero"],
    "species_charge_map_support_max": 6,
    "modular_nullspace_primes": [2, 3, 5, 7],
    "replay_tags": {
        "rule110": ["R110-00001", "R110-00113", "R110-00137", "R110-00179"],
        "rule54": ["R54-00001", "R54-00005"],
        "rule184_alternating": ["R184-00001", "R184-00002"],
        "rule184_zero": ["control-R184zero-same-R184Z-S01"],
    },
}


# ---------------------------------------------------------------------------
# Input provenance and parsing
# ---------------------------------------------------------------------------


def _sha256_rel(rel: str) -> str:
    return core.sha256_file(ROOT / rel)


def input_provenance() -> Dict:
    results_files = []
    for name, rel in INPUT_FILES.items():
        p = ROOT / rel
        got = core.sha256_file(p)
        if got != INPUT_EXPECTED_SHA256[name]:
            raise RuntimeError(
                f"input hash mismatch for {rel}: expected {INPUT_EXPECTED_SHA256[name]}, got {got}"
            )
        results_files.append(
            {"name": name, "path": rel, "sha256": got, "bytes": p.stat().st_size}
        )
    documents = []
    for rel, expected in DOCUMENTS.items():
        got = _sha256_rel(rel)
        if got != expected:
            raise RuntimeError(f"document hash mismatch for {rel}: expected {expected}, got {got}")
        documents.append({"path": rel, "sha256": got})
    return {
        "results_files": results_files,
        "documents": documents,
        "stage_a_artifacts": {
            "present": [
                {"path": p, "sha256": _sha256_rel(p)} for p in STAGE_A_PRESENT
            ],
            "absent_in_this_worktree": STAGE_A_ABSENT,
            "absent_at_lane_start": STAGE_A_ABSENT_AT_LANE_START,
            "note": "At lane start (pre-integration worktree) only closure-model and bench Stage-A outputs were merged and rule110-closure/panel-closure were absent; after integration all Stage-A lanes are present (historical lane-start snapshot in absent_at_lane_start). This lane imports no sibling-lane code.",
        },
        "external_full_texts": {
            "sausedo_solorio_2010": SAUSEDO_ACCESS,
        },
        "import_rule": "lane code imports only experiments.round12_conserved_bridge modules; committed JSON parsed as data",
    }


@lru_cache(maxsize=None)
def load_inputs() -> Dict[str, Dict]:
    data = {}
    for name, rel in INPUT_FILES.items():
        raw = (ROOT / rel).read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        if got != INPUT_EXPECTED_SHA256[name]:
            raise RuntimeError(f"input hash mismatch for {rel}")
        data[name] = json.loads(raw.decode("utf-8"))
    return data


def _species_attrs(
    discovered: Sequence[Dict], emergent: Sequence[Dict], source_label: str
) -> Dict[str, Dict]:
    attrs: Dict[str, Dict] = {}
    for sp in list(discovered) + list(emergent):
        sid = sp["species_id"]
        q = int(sp["q"])
        e = int(sp["e"])
        vel = Fraction(e, q)
        stored = sp.get("reduced_velocity")
        if isinstance(stored, dict) and "numerator" in stored:
            sv = Fraction(stored["numerator"], stored["denominator"])
            if sv != vel:
                raise ValueError(f"velocity mismatch for {sid}: {sv} vs {vel}")
        attrs[sid] = {
            "species_id": sid,
            "q": q,
            "e": e,
            "velocity": vel,
            "velocity_string": f"{vel.numerator}/{vel.denominator}",
            "defect_width": int(sp["defect_width"]),
            "shapes": sp.get("shapes"),
            "alignments": sp.get("alignments"),
            "steps": sp.get("steps"),
            "source": source_label,
        }
    return attrs


def _normalize_entry(x: Dict) -> Dict:
    acc = x.get("accounting", {})
    inc = Counter(acc.get("incoming_species_counts", {}))
    if not inc and x.get("species_pair"):
        inc = Counter(x["species_pair"])
    out = x.get("outgoing_species_multiset")
    out_counts = Counter(out) if out is not None else Counter()
    residual = x.get("residual") if isinstance(x.get("residual"), dict) else {}
    outcome = x.get("outcome_kind")
    testable = outcome != "unresolved" and residual.get("kind") != "unresolved"
    return {
        "raw": x,
        "tag": x.get("tag"),
        "outcome_kind": outcome,
        "species_pair": x.get("species_pair", []),
        "in_counts": {k: int(v) for k, v in inc.items()},
        "out_counts": {k: int(v) for k, v in out_counts.items()},
        "accounting": acc,
        "testable": testable,
    }


@lru_cache(maxsize=None)
def parse_datasets() -> Dict[str, Dict]:
    data = load_inputs()
    coll = data["round11_collisions"]
    datasets: Dict[str, Dict] = {}

    def make_dataset(
        name: str,
        rule: int,
        sp_key: str,
        species_list: Sequence[Dict],
        emergent: Sequence[Dict],
        entries: Sequence[Dict],
        controls: Sequence[Dict],
        bg_cycle: Dict,
        extra: Dict | None = None,
    ) -> Dict:
        ds = {
            "name": name,
            "rule": rule,
            "attrs": _species_attrs(species_list, emergent, name),
            "collision_entries": [_normalize_entry(x) for x in entries],
            "control_entries": [_normalize_entry(x) for x in controls],
            "background": {
                "p": int(bg_cycle["p"]),
                "L": int(bg_cycle["L"]),
                "pure_shift": bool(bg_cycle["pure_shift"]),
                "shift_s": bg_cycle.get("shift_s"),
                "words": bg_cycle["words"],
            },
        }
        ds["unresolved_entries"] = [
            e for e in ds["collision_entries"] if not e["testable"]
        ]
        if extra:
            ds.update(extra)
        return ds

    tab110 = coll["rule110"]["collision_table"]
    datasets["rule110"] = make_dataset(
        "rule110",
        110,
        "rule110",
        coll["species_discovery"]["rule110"]["species"],
        tab110["emergent_species"],
        tab110["entries"],
        coll["rule110"]["negative_controls"],
        coll["background_discovery"]["rule110"]["selected_cycle"],
        {"composition_tests": coll["rule110"]["composition_tests"]},
    )
    tab54 = coll["rule54"]["collision_table"]
    datasets["rule54"] = make_dataset(
        "rule54",
        54,
        "rule54",
        coll["species_discovery"]["rule54"]["species"],
        tab54["emergent_species"],
        tab54["entries"],
        coll["rule54"]["negative_controls"],
        coll["background_discovery"]["rule54"]["selected_cycle"],
    )
    tab184a = coll["rule184"]["alternating_background"]["collision_table"]
    datasets["rule184_alternating"] = make_dataset(
        "rule184_alternating",
        184,
        "rule184_alternating",
        coll["species_discovery"]["rule184_alternating"]["species"],
        [],
        tab184a["entries"],
        coll["rule184"]["alternating_background"]["negative_controls"],
        coll["background_discovery"]["rule184_alternating"]["selected_cycle"],
    )
    datasets["rule184_zero"] = make_dataset(
        "rule184_zero",
        184,
        "rule184_zero",
        coll["species_discovery"]["rule184_zero"]["species"],
        [],
        [],
        coll["rule184"]["zero_background"]["negative_controls"],
        coll["background_discovery"]["rule184_zero"]["selected_cycle"],
        {"adjacent_cluster": coll["rule184"]["zero_background"]["adjacent_cluster"]},
    )
    return datasets


# ---------------------------------------------------------------------------
# Collision-table linear algebra
# ---------------------------------------------------------------------------


def _testable_entries(ds: Dict) -> List[Dict]:
    return [e for e in ds["collision_entries"] + ds["control_entries"] if e["testable"]]


def collision_linear_system(ds: Dict) -> Dict:
    entries = _testable_entries(ds)
    species = sorted({s for e in entries for s in list(e["in_counts"]) + list(e["out_counts"])})
    idx = {s: i for i, s in enumerate(species)}
    m = len(species)
    rows_count: List[List[int]] = []
    rows_vel: List[List[Fraction]] = []
    for e in entries:
        row = [0] * m
        for s, c in e["in_counts"].items():
            row[idx[s]] += c
        for s, c in e["out_counts"].items():
            row[idx[s]] -= c
        rows_count.append(row)
        rows_vel.append(
            [Fraction(row[j]) * ds["attrs"][species[j]]["velocity"] for j in range(m)]
        )
    basis_count, piv_count = core.rref_nullspace_q(rows_count, m)
    basis_both, piv_both = core.rref_nullspace_q(rows_count + rows_vel, m)

    def verify_basis(basis: Sequence[Sequence[Fraction]], with_velocity: bool) -> Dict:
        checks = 0
        failures = 0
        for e in entries:
            for b in basis:
                checks += 1
                lhs = Fraction(0)
                rhs = Fraction(0)
                for s, c in e["in_counts"].items():
                    w = Fraction(b[idx[s]])
                    if with_velocity:
                        w *= ds["attrs"][s]["velocity"]
                    lhs += w * c
                for s, c in e["out_counts"].items():
                    w = Fraction(b[idx[s]])
                    if with_velocity:
                        w *= ds["attrs"][s]["velocity"]
                    rhs += w * c
                if lhs != rhs:
                    failures += 1
        return {"checks": checks, "failures": failures}

    mod_info: Dict[str, Dict] = {}
    for p in CAPS["modular_nullspace_primes"]:
        mod_basis = core.nullspace_mod_prime(rows_count, m, p)
        mod_info[str(p)] = {
            "rank": m - len(mod_basis),
            "nullity": len(mod_basis),
            "basis": mod_basis,
        }
    q_mod2 = [[int(x) % 2 for x in vec] for vec in basis_count]
    mod2_basis = mod_info["2"]["basis"]
    mod2_lifts = [core.gf2_in_span(v, q_mod2, m) for v in mod2_basis]
    mod2_checks = {"checks": 0, "failures": 0}
    for e in entries:
        for b in mod2_basis:
            mod2_checks["checks"] += 1
            lhs = sum(b[idx[s]] * c for s, c in e["in_counts"].items()) % 2
            rhs = sum(b[idx[s]] * c for s, c in e["out_counts"].items()) % 2
            if lhs != rhs:
                mod2_checks["failures"] += 1

    result = {
        "species_order": species,
        "species_velocities": {s: ds["attrs"][s]["velocity_string"] for s in species},
        "testable_entries": len(entries),
        "collision_entries": len(ds["collision_entries"]),
        "control_entries": len(ds["control_entries"]),
        "excluded_unresolved_entries": len(ds["unresolved_entries"]),
        "excluded_unresolved_tags": [e["tag"] for e in ds["unresolved_entries"]],
        "count_system": {
            "equations": len(rows_count),
            "variables": m,
            "rank": len(piv_count),
            "nullity": len(basis_count),
            "basis_vectors": [core.primitive_integer_vector(v) for v in basis_count],
            "verification": verify_basis(basis_count, False),
        },
        "count_velocity_system": {
            "equations": len(rows_count) + len(rows_vel),
            "variables": m,
            "rank": len(piv_both),
            "nullity": len(basis_both),
            "basis_vectors": [core.primitive_integer_vector(v) for v in basis_both],
            "verification": verify_basis(basis_both, True),
        },
        "modular_nullspace": mod_info,
        "mod2_lifting": {
            "basis_lifts_to_Q_charge": mod2_lifts,
            "torsion_only_vectors": [
                b for b, lifts in zip(mod2_basis, mod2_lifts) if not lifts
            ],
            "verification": mod2_checks,
        },
    }
    return result


def collision_linear_algebra_all() -> Dict:
    datasets = parse_datasets()
    conserved = load_inputs()["round11_conserved"]["collision_table_linear_algebra"]
    out: Dict[str, Dict] = {}
    for name in ["rule110", "rule54", "rule184_alternating", "rule184_zero"]:
        rec = collision_linear_system(datasets[name])
        committed = conserved.get(name)
        if committed:
            committed_order = committed["species_order"]
            # verify committed count basis on our testable entries
            entries = _testable_entries(datasets[name])
            species = rec["species_order"]
            idx = {s: i for i, s in enumerate(species)}
            cb = committed["count_system"]["basis_vectors"]
            checks = 0
            failures = 0
            for e in entries:
                for bvec in cb:
                    checks += 1
                    # map committed order to our species order
                    cmap = {committed_order[i]: bvec[i] for i in range(len(committed_order))}
                    lhs = sum(cmap[s] * c for s, c in e["in_counts"].items() if s in cmap)
                    rhs = sum(cmap[s] * c for s, c in e["out_counts"].items() if s in cmap)
                    if lhs != rhs:
                        failures += 1
            rec["committed_comparison"] = {
                "committed_count_rank": committed["count_system"]["rank"],
                "committed_count_nullity": committed["count_system"]["nullity"],
                "committed_velocity_rank": committed["count_velocity_system"]["rank"],
                "committed_velocity_nullity": committed["count_velocity_system"]["nullity"],
                "rank_matches": rec["count_system"]["rank"] == committed["count_system"]["rank"],
                "nullity_matches": rec["count_system"]["nullity"] == committed["count_system"]["nullity"],
                "velocity_rank_matches": rec["count_velocity_system"]["rank"] == committed["count_velocity_system"]["rank"],
                "velocity_nullity_matches": rec["count_velocity_system"]["nullity"] == committed["count_velocity_system"]["nullity"],
                "committed_basis_checks": checks,
                "committed_basis_failures": failures,
                "species_order_matches": species == committed_order,
            }
        out[name] = rec
    return out


def naive_table_candidates() -> Dict:
    """Exact violation counts for naive species-additive candidates."""
    datasets = parse_datasets()
    out: Dict[str, Dict] = {}
    for name in ("rule110", "rule54", "rule184_alternating", "rule184_zero"):
        ds = datasets[name]
        entries = _testable_entries(ds)
        species = sorted(ds["attrs"])

        def violations(weights: Dict[str, Fraction]) -> Dict:
            coll: List[str] = []
            ctrl: List[str] = []
            for e in entries:
                lhs = sum(weights.get(s, Fraction(0)) * c for s, c in e["in_counts"].items())
                rhs = sum(weights.get(s, Fraction(0)) * c for s, c in e["out_counts"].items())
                if lhs != rhs:
                    (ctrl if str(e["tag"]).startswith("control") else coll).append(e["tag"])
            return {
                "collision_violations": len(coll),
                "control_violations": len(ctrl),
                "total_violations": len(coll) + len(ctrl),
                "violating_collision_tags_sample": coll[:5],
                "violating_control_tags_sample": ctrl[:5],
                "first_witness_tag": (coll + ctrl)[0] if (coll + ctrl) else None,
            }

        rec = {
            "testable_entries": len(entries),
            "particle_number": violations({s: Fraction(1) for s in species}),
            "lab_velocity_sum": violations(
                {s: ds["attrs"][s]["velocity"] for s in species}
            ),
            "net_mover_count": violations(
                {
                    s: Fraction(
                        1
                        if ds["attrs"][s]["velocity"] > 0
                        else (-1 if ds["attrs"][s]["velocity"] < 0 else 0)
                    )
                    for s in species
                }
            ),
        }
        out[name] = rec
    return out


# ---------------------------------------------------------------------------
# Microscopic invariants
# ---------------------------------------------------------------------------


def rule184_and_rule170_currents() -> Dict:
    # Local identity f_184(l,c,h)-c = j(l,c)-j(c,h) with j(a,b)=a*(1-b)
    failures = 0
    checks = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                checks += 1
                f184 = core.rule_bit(184, l, c, h)
                if f184 - c != l * (1 - c) - c * (1 - h):
                    failures += 1
                f170 = core.rule_bit(170, l, c, h)
                # current j_i = -x_{i+1}: j_{i-1}-j_i = -c + h
                if f170 - c != (-c) - (-h):
                    failures += 1
    n_min = CAPS["rule184_exhaustive_n_min"]
    n_max = CAPS["rule184_exhaustive_n_max"]
    ring_states = 0
    ring_failures = 0
    open_states = 0
    open_failures = 0
    rule170_open_states = 0
    rule170_open_failures = 0
    for n in range(n_min, n_max + 1):
        for x in range(1 << n):
            ring_states += 1
            if core.step_ring(x, 184, n).bit_count() != x.bit_count():
                ring_failures += 1
            open_states += 1
            if core.step_open(x, 184, n).bit_count() != x.bit_count() - ((x >> (n - 1)) & 1):
                open_failures += 1
            rule170_open_states += 1
            if core.step_open(x, 170, n).bit_count() != x.bit_count() - (x & 1):
                rule170_open_failures += 1
    # open loss witness 0001 -> 0000
    x_w = 1 << 3
    y_w = core.step_open(x_w, 184, 4)
    # rule 170 open witness 1000 -> 0000 (particle at cell 0 lost to left)
    x_170 = 1
    y_170 = core.step_open(x_170, 170, 4)
    return {
        "local_continuity_checks": checks,
        "local_continuity_failures": failures,
        "rule184_current": "j_i = x_i * (1 - x_{i+1}); x_i' - x_i = j_{i-1} - j_i",
        "rule184_ring_exhaustive": {
            "n_min": n_min,
            "n_max": n_max,
            "states_checked": ring_states,
            "failures": ring_failures,
        },
        "rule184_open_exhaustive": {
            "n_min": n_min,
            "n_max": n_max,
            "states_checked": open_states,
            "loss_formula": "P(F(x)) = P(x) - x_{N-1}",
            "failures": open_failures,
        },
        "rule170_current": "j_i = -x_{i+1}; x_i' - x_i = j_{i-1} - j_i",
        "rule170_open_exhaustive": {
            "n_min": n_min,
            "n_max": n_max,
            "states_checked": rule170_open_states,
            "loss_formula": "P(F(x)) = P(x) - x_0",
            "failures": rule170_open_failures,
        },
        "rule184_open_loss_witness": {
            "n": 4,
            "initial_word": core.int_to_word(x_w, 4),
            "next_word": core.int_to_word(y_w, 4),
            "initial_particles": x_w.bit_count(),
            "next_particles": y_w.bit_count(),
            "loss": x_w.bit_count() - y_w.bit_count(),
        },
        "rule170_open_loss_witness": {
            "n": 4,
            "initial_word": core.int_to_word(x_170, 4),
            "next_word": core.int_to_word(y_170, 4),
            "initial_particles": x_170.bit_count(),
            "next_particles": y_170.bit_count(),
            "loss": x_170.bit_count() - y_170.bit_count(),
        },
        "status": "proved by telescoping local identity; exhaustively checked for declared finite n",
    }


def raw_spin_linear_invariants_table() -> Dict:
    rules = CAPS["raw_spin_linear_rules"]
    n_min = CAPS["raw_spin_linear_n_min"]
    n_max = CAPS["raw_spin_linear_n_max"]
    primes = CAPS["raw_spin_linear_primes"]
    out: Dict[str, Dict] = {}
    for rule in rules:
        by_n = []
        for n in range(n_min, n_max + 1):
            rec = core.raw_spin_linear_invariants(rule, n, primes=primes, include_q=True)
            by_n.append(rec)
        out[str(rule)] = {
            "rule": rule,
            "n_min": n_min,
            "n_max": n_max,
            "by_n": by_n,
            "nullity_by_n": {
                str(r["ring_size"]): {
                    **{p: r["fields"][p]["nullity"] for p in r["fields"]},
                    "Q": r["Q"]["nullity"],
                }
                for r in by_n
            },
        }
    out["90"]["theorem"] = (
        "additive GF(2) rule: invariant functionals satisfy a_{j-1}+a_j+a_{j+1}=0; "
        "nullity 2 iff 3 | n, else 0; Q/GF(p>2) nullity 0."
    )
    out["102"]["theorem"] = (
        "additive rule F = I + S^{-1}: F(x)-x = S^{-1} x; a orthogonal to all shifts "
        "forces a = 0 in every field."
    )
    out["170"]["theorem"] = (
        "pure shift F(x)_i = x_{i+1}: total parity (all-ones functional) is the unique "
        "nonzero linear invariant in every field."
    )
    out["184"]["theorem"] = (
        "total parity is a corollary of exact integer particle-number conservation; "
        "Q-valued raw-spin linear invariant dimension is 1 for every n in caps."
    )
    out["54"]["theorem"] = (
        "no nonzero GF(2)/GF(3)/GF(5)/GF(7)/Q raw-spin linear invariant for n=3,5..12; "
        "n=4 has a 2-dimensional GF(2)-only even/odd parity artifact (not Q-valued)."
    )
    out["110"]["theorem"] = (
        "no nonzero raw-spin linear invariant over GF(2), GF(3), GF(5), GF(7), or Q "
        "for n=3..12 in caps."
    )
    out["0"]["theorem"] = "F(x)=0: only the zero functional is linear-conserved."
    out["255"]["theorem"] = "F(x)=1^n: only the zero functional is linear-conserved."
    return {
        "method": (
            "A raw-spin linear functional a.x over a field is conserved for every binary x "
            "iff a is orthogonal to the span of integer difference rows F(x)-x. Records "
            "exact nullities over GF(2),GF(3),GF(5),GF(7) and Q for declared ring sizes."
        ),
        "rules": out,
    }


def local_additive_charges_table() -> Dict:
    out: Dict[str, Dict] = {}
    prime = CAPS["local_additive_modular_base_prime"]
    target_rules = CAPS["local_additive_target_rules"]
    control_rules = CAPS["local_additive_control_rules"]
    for rule in target_rules:
        by_k = []
        for k in range(1, CAPS["local_additive_target_support_max"] + 1):
            rec = core.local_additive_cycle_q(rule, k)
            if k in CAPS["local_additive_modular_certificate_ks"]:
                mod = core.local_additive_cycle_mod(rule, k, prime)
                rec["modular_rank_crosscheck"] = mod
            by_k.append(rec)
        out[str(rule)] = {"rule": rule, "support_max": CAPS["local_additive_target_support_max"], "by_k": by_k}
    for rule in control_rules:
        by_k = []
        for k in range(1, CAPS["local_additive_control_support_max"] + 1):
            by_k.append(core.local_additive_cycle_q(rule, k))
        out[str(rule)] = {"rule": rule, "support_max": CAPS["local_additive_control_support_max"], "by_k": by_k}

    # direct coboundary cross-check
    cross_checks = 0
    cross_failures = 0
    cross_records = []
    for rule in CAPS["eca_panel"]:
        kmax = (
            CAPS["local_additive_coboundary_crosscheck_target_support_max"]
            if rule in target_rules
            else CAPS["local_additive_coboundary_crosscheck_control_support_max"]
        )
        by_k = {r["support_k"]: r for r in out[str(rule)]["by_k"]}
        for k in range(1, kmax + 1):
            direct = core.local_additive_coboundary_q(rule, k)
            agree = (
                direct["phi_space_dim"] == by_k[k]["phi_space_dim"]
                and direct["nontrivial_dim"] == by_k[k]["nontrivial_dim"]
            )
            cross_checks += 1
            if not agree:
                cross_failures += 1
            cross_records.append(
                {
                    "rule": rule,
                    "support_k": k,
                    "direct_phi_dim": direct["phi_space_dim"],
                    "direct_nontrivial_dim": direct["nontrivial_dim"],
                    "cycle_phi_dim": by_k[k]["phi_space_dim"],
                    "cycle_nontrivial_dim": by_k[k]["nontrivial_dim"],
                    "agree": agree,
                }
            )

    # direct finite-ring cross-check N=10, k=1..4
    ring_records = []
    ring_failures = 0
    n_ring = CAPS["local_additive_ring_crosscheck_n"]
    kmax_ring = CAPS["local_additive_ring_crosscheck_support_max"]
    for rule in CAPS["local_additive_ring_crosscheck_rules"]:
        by_k = {r["support_k"]: r for r in out[str(rule)]["by_k"]}
        for k in range(1, kmax_ring + 1):
            rec = core.local_additive_ring_q(rule, n_ring, k)
            agree = (
                rec["phi_space_dim"] == by_k[k]["phi_space_dim"]
                and rec["nontrivial_dim"] == by_k[k]["nontrivial_dim"]
                and rec["trivial_dim"] == by_k[k]["trivial_dim"]
            )
            if not agree:
                ring_failures += 1
            ring_records.append(
                {
                    "rule": rule,
                    "ring_size": n_ring,
                    "support_k": k,
                    "phi_space_dim": rec["phi_space_dim"],
                    "nontrivial_dim": rec["nontrivial_dim"],
                    "trivial_dim": rec["trivial_dim"],
                    "matches_cycle": agree,
                }
            )

    graph_stats = [
        core.de_bruijn_graph_stats(k)
        for k in range(1, CAPS["local_additive_target_support_max"] + 1)
    ]
    out["_meta"] = {
        "method": (
            "For translation-invariant k-site additive densities Q_phi(x)=sum_i phi(x_i..x_{i+k-1}) "
            "on rings, the de Bruijn transfer graph on (k+1)-bit windows gives E-V+1 exact cycle "
            "constraints on phi; exact Q nullspace is quotiented by the trivial subspace "
            "(constant density + total differences g(prefix)-g(suffix)). A direct coboundary "
            "system and finite-ring systems are independent cross-checks. For k=7,8 the modular "
            "rank certificate rank_mod = 2^k - trivial_dim forces rank_Q equal to it, hence exact "
            "absence of nontrivial Q densities."
        ),
        "de_bruijn_graph_stats": graph_stats,
        "coboundary_crosscheck": {
            "checks": cross_checks,
            "failures": cross_failures,
            "records": cross_records,
        },
        "ring_crosscheck": {
            "n": n_ring,
            "support_max": kmax_ring,
            "checks": len(ring_records),
            "failures": ring_failures,
            "records": ring_records,
        },
        "structural_notes": {
            "184": "particle-number density phi(x_0..x_{k-1}) = x_0 gives exactly 1 nontrivial density for every k; observed dimensions 1 for k=1..8.",
            "170": "pure shift conserves every translation-invariant density; nontrivial dimension equals 2^(k-1).",
            "54": "no nontrivial Q-valued local additive density for support k<=8; nontrivial dimension 0.",
            "110": "no nontrivial Q-valued local additive density for support k<=8; nontrivial dimension 0.",
            "90/102": "no nontrivial Q-valued local additive density for support k<=6.",
            "0/255": "constant maps; no nontrivial local additive density for support k<=6.",
        },
    }
    return out


def staggered_local_additive_charges_table() -> Dict:
    out: Dict[str, Dict] = {}
    for rule in CAPS["staggered_target_rules"]:
        by_k = []
        for k in range(1, CAPS["staggered_target_support_max"] + 1):
            by_k.append(core.staggered_local_additive_coboundary_q(rule, k))
        out[str(rule)] = {"rule": rule, "support_max": CAPS["staggered_target_support_max"], "by_k": by_k}
    for rule in CAPS["staggered_control_rules"]:
        by_k = []
        for k in range(1, CAPS["staggered_control_support_max"] + 1):
            by_k.append(core.staggered_local_additive_coboundary_q(rule, k))
        out[str(rule)] = {"rule": rule, "support_max": CAPS["staggered_control_support_max"], "by_k": by_k}
    ring_records = []
    ring_failures = 0
    for rule in CAPS["staggered_ring_crosscheck_rules"]:
        by_k = {r["support_k"]: r for r in out[str(rule)]["by_k"]}
        for k in range(1, CAPS["staggered_ring_crosscheck_support_max"] + 1):
            rec = core.staggered_local_additive_ring_q(
                rule, CAPS["staggered_ring_crosscheck_n"], k
            )
            agree = (
                rec["nontrivial_dim"] == by_k[k]["nontrivial_dim"]
                and rec["phi_space_dim"] == by_k[k]["phi_space_dim"]
                and rec["trivial_dim"] == by_k[k]["trivial_dim"]
            )
            if not agree:
                ring_failures += 1
            ring_records.append(
                {
                    "rule": rule,
                    "ring_size": CAPS["staggered_ring_crosscheck_n"],
                    "support_k": k,
                    "nontrivial_dim": rec["nontrivial_dim"],
                    "matches_coboundary": agree,
                }
            )
    out["_meta"] = {
        "method": (
            "Sublattice-alternating staggered additive density Q_phi(x)=sum_i (-1)^i phi(x_i..x_{i+k-1}) "
            "on even rings; conservation iff H_phi(w)=G(suffix)+G(prefix); quotient by constant and "
            "staggered-trivial densities g(prefix)+g(suffix). Added to test whether the staggered "
            "3-state RCA54 charge structure can descend to binary ECA54 raw spins."
        ),
        "ring_crosscheck": {
            "n": CAPS["staggered_ring_crosscheck_n"],
            "support_max": CAPS["staggered_ring_crosscheck_support_max"],
            "checks": len(ring_records),
            "failures": ring_failures,
            "records": ring_records,
        },
        "summary": "all nontrivial staggered dimensions are 0 in the declared caps for Rules 184, 54, 110, 90, 102, 170, 0, 255.",
    }
    return out


def open_block_local_additive_charges_table() -> Dict:
    records = []
    failures = 0
    for rule in CAPS["open_block_rules"]:
        for n in CAPS["open_block_n_values"]:
            for k in range(1, CAPS["open_block_support_max"] + 1):
                rec = core.open_local_additive_ring_q(rule, n, k)
                ok = rec["constant_density_only"] and rec["basis"] == [[1] * (1 << k)]
                if not ok:
                    failures += 1
                records.append(
                    {
                        "rule": rule,
                        "open_size": n,
                        "support_k": k,
                        "states_enumerated": rec["states_enumerated"],
                        "rank": rec["rank"],
                        "phi_space_dim": rec["phi_space_dim"],
                        "basis": rec["basis"],
                        "constant_density_only": rec["constant_density_only"],
                    }
                )
    return {
        "method": (
            "Exact Q solve of Q_phi(F_open(x))=Q_phi(x) for all x in {0,1}^n with zero padding. "
            "On open blocks only the constant density (Q=N*const) survives in caps; particle "
            "density is not conserved because boundary current leaks."
        ),
        "checks": len(records),
        "failures": failures,
        "records": records,
        "status": "exact finite checks for declared n,k caps; Rule-184 boundary current/loss is treated separately",
    }


def naive_number_change_witnesses() -> Dict:
    out = {}
    for rule in (54, 110, 184):
        found = None
        for n in range(CAPS["naive_number_witness_n_min"], CAPS["naive_number_witness_n_max"] + 1):
            for x in range(1 << n):
                if x == 0 or x == (1 << n) - 1:
                    continue
                y = core.step_ring(x, rule, n)
                if x.bit_count() != y.bit_count():
                    found = {
                        "rule": rule,
                        "found": True,
                        "n": n,
                        "initial_word": core.int_to_word(x, n),
                        "next_word": core.int_to_word(y, n),
                        "initial_ones": x.bit_count(),
                        "next_ones": y.bit_count(),
                        "delta": y.bit_count() - x.bit_count(),
                    }
                    break
            if found:
                break
        out[str(rule)] = found or {"rule": rule, "found": False}
    return out


def non_injective_witnesses() -> Dict:
    out = {}
    for rule in (54, 110, 184):
        found = None
        for n in range(CAPS["non_injective_witness_n_min"], CAPS["non_injective_witness_n_max"] + 1):
            seen: Dict[int, int] = {}
            for x in range(1 << n):
                y = core.step_ring(x, rule, n)
                if y in seen:
                    found = {
                        "rule": rule,
                        "found": True,
                        "n": n,
                        "word_a": core.int_to_word(seen[y], n),
                        "word_b": core.int_to_word(x, n),
                        "same_image_word": core.int_to_word(y, n),
                    }
                    break
                seen[y] = x
            if found:
                break
        out[str(rule)] = found or {"rule": rule, "found": False}
    return out


def microscopic_invariants() -> Dict:
    return {
        "rule184_rule170_currents": rule184_and_rule170_currents(),
        "raw_spin_linear_invariants": raw_spin_linear_invariants_table(),
        "local_additive_charges_Q": local_additive_charges_table(),
        "staggered_local_additive_charges_Q": staggered_local_additive_charges_table(),
        "open_block_local_additive_charges_Q": open_block_local_additive_charges_table(),
        "naive_number_change_witnesses": naive_number_change_witnesses(),
        "non_injective_witnesses": non_injective_witnesses(),
    }


# ---------------------------------------------------------------------------
# Species template charge maps
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def species_alignment_counts(dsname: str, sid: str, k: int) -> Tuple[Tuple[int, int, Tuple[int, ...]], ...]:
    """Per-alignment coefficient vectors c_s[w] with delta_s(phi)=sum_w c_s[w] phi[w]."""
    ds = parse_datasets()[dsname]
    sp = ds["attrs"][sid]
    alignments = sp.get("alignments") or []
    if not alignments:
        return tuple()
    bg = ds["background"]["words"][0]
    p = ds["background"]["p"]
    m = 1 << k
    out = []
    for al in alignments:
        ph = int(al["phase"])
        ar = int(al["anchor_residue"])
        shape = sp["shapes"][ph]
        positions = [ar + off for off in shape]
        pos_set = set(positions)
        counts: Dict[int, int] = {}
        for s in range(min(positions) - k + 1, max(positions) + 1):
            bwin = 0
            xwin = 0
            for j in range(k):
                pos = s + j
                bit = 1 if bg[pos % p] == "1" else 0
                bwin = (bwin << 1) | bit
                dbit = 1 if pos in pos_set else 0
                xwin = (xwin << 1) | (bit ^ dbit)
            counts[bwin] = counts.get(bwin, 0) - 1
            counts[xwin] = counts.get(xwin, 0) + 1
        out.append((ph, ar, tuple(counts.get(w, 0) for w in range(m))))
    return tuple(out)


@lru_cache(maxsize=None)
def species_number_changes(dsname: str) -> Dict[str, Dict]:
    """Total-ones defect change for every species and alignment (phi(x)=x)."""
    ds = parse_datasets()[dsname]
    out = {}
    for sid in sorted(ds["attrs"]):
        counts = species_alignment_counts(dsname, sid, 1)
        changes = [vec[1] for _, _, vec in counts]
        out[sid] = {
            "charges_by_alignment": changes,
            "constant_across_alignments": len(set(changes)) <= 1,
            "alignments_present": bool(counts),
        }
    return out


def _solve_with_rhs(rows: Sequence[Sequence[int]], rhs: Sequence[int], m: int) -> Dict:
    """Exact Q solve of rows @ x = rhs; returns consistency/rank/dim/particular."""
    A = [
        [Fraction(x) for x in row] + [Fraction(b)]
        for row, b in zip(rows, rhs)
    ]
    if any(len(row) != m + 1 for row in A):
        raise ValueError("row width mismatch")
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [a / pv for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                A[i] = [a - fac * b for a, b in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    for i in range(r, len(A)):
        if all(A[i][j] == 0 for j in range(m)) and A[i][m] != 0:
            return {"solvable": False, "rank": len(pivots), "nullity": m - len(pivots)}
    sol = [Fraction(0)] * m
    for i, c in enumerate(pivots):
        sol[c] = A[i][m]
    return {
        "solvable": True,
        "rank": len(pivots),
        "nullity": m - len(pivots),
        "particular_primitive": core.primitive_integer_vector(sol),
    }


def _alignment_constraint_rows(dsname: str, species_list: Sequence[str], k: int) -> List[List[int]]:
    m = 1 << k
    rows: List[List[int]] = []
    for sid in species_list:
        counts = species_alignment_counts(dsname, sid, k)
        if len(counts) < 2:
            continue
        base = counts[0][2]
        for _, _, other in counts[1:]:
            diff = [other[w] - base[w] for w in range(m)]
            if any(diff):
                rows.append(diff)
    return rows


def species_charge_summary(
    dsname: str,
    species_list: Sequence[str],
    targets: Dict[str, Dict[str, int]],
    k_max: int,
) -> Dict:
    """For k=1..k_max: alignment-independent subspace, image on species, target solves."""
    out: Dict[str, Dict] = {}
    for k in range(1, k_max + 1):
        m = 1 << k
        counts_by_species = {
            sid: species_alignment_counts(dsname, sid, k) for sid in species_list
        }
        constraint_rows = _alignment_constraint_rows(dsname, species_list, k)
        null_basis, piv = core.rref_nullspace_q(constraint_rows, m)
        quotient = core._quotient_by_trivial(null_basis, k, core.trivial_density_basis(k))
        # unconstrained species-charge matrix rank (species with alignments)
        species_rows = []
        species_with_alignment = []
        missing_alignment = []
        for sid in species_list:
            counts = counts_by_species[sid]
            if not counts:
                missing_alignment.append(sid)
                continue
            species_with_alignment.append(sid)
            species_rows.append([counts[0][2][w] for w in range(m)])
        unconstrained_rank = (
            core.rowspace_basis_q(species_rows, m)[0] if species_rows else 0
        )
        # image rank of alignment-independent phi on species charge vectors
        image_rows = []
        for sid in species_with_alignment:
            vec = counts_by_species[sid][0][2]
            image_rows.append(
                [
                    sum(vec[w] * int(b[w]) for w in range(m))
                    for b in null_basis
                ]
            )
        image_rank = (
            core.rowspace_basis_q(image_rows, len(null_basis))[0] if null_basis else 0
        )
        target_checks = {}
        for tname, target in targets.items():
            eval_species = [sid for sid in species_with_alignment if sid in target]
            rows = [list(counts_by_species[sid][0][2]) for sid in eval_species]
            rhs = [int(target[sid]) for sid in eval_species]
            unconstrained = _solve_with_rhs(rows, rhs, m)
            # alignment-independent target solve
            rows_ai = [list(r) for r in constraint_rows] + rows
            rhs_ai = [0] * len(constraint_rows) + rhs
            aligned = _solve_with_rhs(rows_ai, rhs_ai, m)
            target_checks[tname] = {
                "evaluated_species": eval_species,
                "missing_alignment_species": [sid for sid in species_list if sid in target and sid in missing_alignment],
                "unconstrained_solvable": unconstrained["solvable"],
                "unconstrained_solution_rank": unconstrained["rank"],
                "unconstrained_nullity": unconstrained["nullity"],
                "alignment_independent_solvable": aligned["solvable"],
                "alignment_independent_rank": aligned["rank"],
                "alignment_independent_nullity": aligned["nullity"],
                "particular_primitive_unconstrained": unconstrained.get("particular_primitive") if k <= 4 and unconstrained["solvable"] else None,
            }
        out[str(k)] = {
            "support_k": k,
            "variables": m,
            "species_count": len(species_list),
            "species_with_alignment": species_with_alignment,
            "species_without_alignment": missing_alignment,
            "alignment_constraint_rows": len(constraint_rows),
            "alignment_independent_phi_dim": len(null_basis),
            "trivial_dim": quotient["trivial_dim"],
            "alignment_independent_nontrivial_dim": quotient["nontrivial_dim"],
            "unconstrained_species_map_rank": unconstrained_rank,
            "alignment_independent_species_image_rank": image_rank,
            "target_checks": target_checks,
        }
    return out


def all_species_charge_maps() -> Dict:
    datasets = parse_datasets()
    linsys = collision_linear_algebra_all()
    out: Dict[str, Dict] = {}
    for dsname in CAPS["species_charge_map_rules"]:
        ds = datasets[dsname]
        ls = linsys[dsname]
        species = ls["species_order"]
        targets: Dict[str, Dict[str, int]] = {}
        if dsname == "rule110":
            basis = ls["count_system"]["basis_vectors"]
            for i, b in enumerate(basis):
                targets[f"count_basis_b{i + 1}"] = {
                    species[j]: int(b[j]) for j in range(len(species))
                }
        elif dsname == "rule54":
            basis = ls["count_system"]["basis_vectors"]
            for i, b in enumerate(basis):
                targets[f"count_basis_b{i + 1}"] = {
                    species[j]: int(b[j]) for j in range(len(species))
                }
            # mod-2 torsion charge
            torsion = ls["mod2_lifting"]["torsion_only_vectors"]
            for i, b in enumerate(torsion):
                targets[f"mod2_torsion_{i + 1}"] = {
                    species[j]: int(b[j]) for j in range(len(species))
                }
        elif dsname == "rule184_alternating":
            targets["signed_particle_charge"] = {
                sid: (1 if sid == "R184-S01" else -1) for sid in species
            }
        elif dsname == "rule184_zero":
            targets["particle_charge"] = {sid: 1 for sid in species}
        k_max = 6 if dsname in ("rule110", "rule54") else 4
        out[dsname] = species_charge_summary(dsname, species, targets, k_max)
    # number-change cross-check against Round-11 values
    r11 = load_inputs()["round11_conserved"]["particle_microscopic_bridges"][
        "species_number_change_by_alignment"
    ]
    cross_checks = 0
    cross_failures = 0
    for dsname in ["rule110", "rule54", "rule184_alternating", "rule184_zero"]:
        ours = species_number_changes(dsname)
        theirs = r11.get(dsname, {})
        for sid, rec in ours.items():
            cross_checks += 1
            if sid in theirs and theirs[sid].get("charges_by_alignment") != rec["charges_by_alignment"]:
                cross_failures += 1
    return {
        "by_dataset": out,
        "round11_number_change_crosscheck": {
            "checks": cross_checks,
            "failures": cross_failures,
        },
    }


# ---------------------------------------------------------------------------
# Independent micro replay
# ---------------------------------------------------------------------------


def _find_entry(ds: Dict, tag: str) -> Dict:
    for e in ds["collision_entries"] + ds["control_entries"]:
        if e["tag"] == tag:
            return e
    raise KeyError(f"entry {tag} not found in dataset {ds['name']}")


def replay_entry(entry: Dict, attrs: Dict[str, Dict]) -> Dict:
    x = entry.get("raw", entry)
    n = int(x["ring_size"])
    T = int(x["horizon"])
    p = int(x["background"]["p"])
    L = int(x["background"]["L"])
    words = x["background"]["words"]
    rule = int(x["rule"])
    center = (n // 2 // p) * p
    al = x["alignment_pair"]
    res_l = int(al["left"]["anchor_residue"])
    ph_l = int(al["left"]["phase"])
    res_r = int(al["right"]["anchor_residue"])
    ph_r = int(al["right"]["phase"])
    delta = int(x["separation_actual"])
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    if a2 % p != res_r % p:
        raise RuntimeError(f"anchor congruence failed for {x.get('tag')}")
    sp_l = attrs[x["species_pair"][0]]
    sp_r = attrs[x["species_pair"][1]]

    def mask(sp: Dict, ph: int, an: int) -> int:
        msk = 0
        for off in sp["shapes"][ph]:
            msk |= 1 << ((an + off) % n)
        return msk

    D1 = mask(sp_l, ph_l, a1)
    D2 = mask(sp_r, ph_r, a2)
    if D1 & D2:
        raise RuntimeError(f"incoming templates overlap for {x.get('tag')}")
    B = [core.word_to_int(words[t % L], n) for t in range(T + 1)]
    init = B[0] ^ D1 ^ D2
    rows = [init]
    D = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        rows.append(cur)
        D.append(cur ^ B[t + 1])
    h_initial = core.sha256_text(core.int_to_word(init, n))
    h_final = core.sha256_text(core.int_to_word(rows[-1], n))
    header = (
        f"round11_collisions;rule={rule};p={p};L={L};N={n};T={T};"
        f"bg={','.join(words)};tag={x['tag']}"
    )
    h_spacetime = core.hash_rows(rows, n, header)
    hashes = x["hashes"]
    ones = [r.bit_count() for r in rows]
    acc = x["accounting"]
    return {
        "tag": x["tag"],
        "rule": rule,
        "ring_size": n,
        "horizon": T,
        "initial_hash_match": h_initial == hashes["initial_row_sha256"],
        "final_hash_match": h_final == hashes["final_row_sha256"],
        "spacetime_hash_match": h_spacetime == hashes["spacetime_sha256"],
        "all_hashes_match": (
            h_initial == hashes["initial_row_sha256"]
            and h_final == hashes["final_row_sha256"]
            and h_spacetime == hashes["spacetime_sha256"]
        ),
        "accounting_defect_cells_t0_match": D[0].bit_count()
        == acc["incoming_total_defect_cells_at_t0"],
        "accounting_defect_cells_tT_match": D[-1].bit_count()
        == acc["outgoing_total_defect_cells_at_T"],
        "ones_t0": ones[0],
        "ones_tT": ones[-1],
        "ones_constant_all_t": len(set(ones)) == 1,
        "background_ones_t0": B[0].bit_count(),
        "background_ones_tT": B[-1].bit_count(),
        "defect_charge_t0": ones[0] - B[0].bit_count(),
        "defect_charge_tT": ones[-1] - B[-1].bit_count(),
        "defect_cells_t0_recomputed": D[0].bit_count(),
        "defect_cells_tT_recomputed": D[-1].bit_count(),
    }


def replay_rule184_adjacent_cluster(cluster: Dict) -> Dict:
    n = int(cluster["ring_size"])
    T = int(cluster["horizon"])
    center = n // 2
    init = (1 << (center - 1)) | (1 << center)
    rows = [init]
    cur = init
    for _ in range(T):
        cur = core.step_ring(cur, 184, n)
        rows.append(cur)
    supports = [[off - center for off in core.offsets_from_int(r)] for r in rows]
    h_init = core.sha256_text(core.int_to_word(init, n))
    h_final = core.sha256_text(core.int_to_word(rows[-1], n))
    h_space = core.hash_rows(
        rows, n, f"round11_collisions;rule=184;N={n};T={T};tag=adjacent-car-cluster"
    )
    return {
        "ring_size": n,
        "horizon": T,
        "all_hashes_match": (
            h_init == cluster["hashes"]["initial_row_sha256"]
            and h_final == cluster["hashes"]["final_row_sha256"]
            and h_space == cluster["hashes"]["spacetime_sha256"]
        ),
        "supports_match": supports == cluster["supports_by_t_relative_center"],
        "ones_constant_all_t": len({r.bit_count() for r in rows}) == 1,
        "ones_counts": sorted({r.bit_count() for r in rows}),
    }


def micro_replays() -> Dict:
    datasets = parse_datasets()
    selected: Dict[str, List[Dict]] = {}
    failures = 0
    for dsname, tags in CAPS["replay_tags"].items():
        ds = datasets[dsname]
        recs = []
        for tag in tags:
            e = _find_entry(ds, tag)
            rec = replay_entry(e, ds["attrs"])
            recs.append(rec)
            if not rec["all_hashes_match"] or not rec["accounting_defect_cells_t0_match"] or not rec["accounting_defect_cells_tT_match"]:
                failures += 1
        selected[dsname] = recs
    cluster_rec = replay_rule184_adjacent_cluster(datasets["rule184_zero"]["adjacent_cluster"])
    if not cluster_rec["all_hashes_match"] or not cluster_rec["supports_match"]:
        failures += 1
    return {
        "selected_replays": selected,
        "rule184_adjacent_cluster_replay": cluster_rec,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Rule-110 composition tests and table-extension counterexamples
# ---------------------------------------------------------------------------


def composition_test_checks() -> Dict:
    ds = parse_datasets()["rule110"]
    linsys = collision_linear_system(ds)
    comp = ds.get("composition_tests")
    if not comp:
        return {"applicable": False}
    species = linsys["species_order"]
    idx = {s: i for i, s in enumerate(species)}
    basis = linsys["count_system"]["basis_vectors"]
    lookup = {}
    for sid, a in ds["attrs"].items():
        if sid.startswith("R110-N"):
            lookup[(a["q"], a["e"], a["defect_width"])] = sid

    def parse_emergent(token: str):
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

    records = []
    testable = 0
    conserved = 0
    unmatched_count = 0
    for exp in comp["experiments"]:
        incoming = Counter(exp["incoming_species"])
        out_counts = Counter()
        unmatched = []
        for tok in exp.get("direct_tokens", []):
            if tok in ds["attrs"]:
                out_counts[tok] += 1
            else:
                mapped = parse_emergent(tok)
                if mapped is None:
                    unmatched.append(tok)
                else:
                    out_counts[mapped] += 1
        ok = None
        checks = 0
        if not unmatched:
            testable += 1
            ok = True
            for b in basis:
                checks += 1
                lhs = sum(b[idx[s]] * c for s, c in incoming.items() if s in idx)
                rhs = sum(b[idx[s]] * c for s, c in out_counts.items() if s in idx)
                if lhs != rhs:
                    ok = False
            if ok:
                conserved += 1
        else:
            unmatched_count += 1
        records.append(
            {
                "name": exp["name"],
                "incoming_species": exp["incoming_species"],
                "direct_tokens": exp.get("direct_tokens", []),
                "unmatched_tokens": unmatched,
                "testable_with_count_basis": not unmatched,
                "conserved": ok,
                "checks": checks,
            }
        )
    return {
        "experiments": len(comp["experiments"]),
        "testable_with_count_basis": testable,
        "conserved_on_testable": conserved,
        "untestable_unregistered": unmatched_count,
        "records": records,
    }


def unresolved_zero_extension_failures() -> Dict:
    ds = parse_datasets()["rule110"]
    linsys = collision_linear_system(ds)
    species = linsys["species_order"]
    idx = {s: i for i, s in enumerate(species)}
    basis = linsys["count_system"]["basis_vectors"]
    unresolved = ds["unresolved_entries"]
    out = {}
    for bi, b in enumerate(basis):
        fails = []
        for e in unresolved:
            lhs = sum(b[idx[s]] * c for s, c in e["in_counts"].items() if s in idx)
            rhs = sum(b[idx[s]] * c for s, c in e["out_counts"].items() if s in idx)
            if lhs != rhs:
                fails.append(e["tag"])
        out[f"b{bi + 1}"] = {
            "unresolved_entries_tested": len(unresolved),
            "failures_if_unresolved_outgoing_charge_zero": len(fails),
            "first_witness_tag": fails[0] if fails else None,
            "first_witness_incoming_counts": (
                {k: v for k, v in unresolved[0]["in_counts"].items()} if fails and len(fails) else None
            ),
            "witness_tag_example": None,
        }
        # attach the actual first failing entry summary
        if fails:
            e0 = next(e for e in unresolved if e["tag"] == fails[0])
            out[f"b{bi + 1}"]["first_witness_incoming_counts"] = e0["in_counts"]
            out[f"b{bi + 1}"]["first_witness_outgoing_counts"] = e0["out_counts"]
            out[f"b{bi + 1}"]["first_witness_key"] = e0["raw"].get("key")
    return out


def basis_velocity_violations() -> Dict:
    ds = parse_datasets()["rule110"]
    linsys = collision_linear_system(ds)
    entries = _testable_entries(ds)
    species = linsys["species_order"]
    idx = {s: i for i, s in enumerate(species)}
    basis = linsys["count_system"]["basis_vectors"]
    out = {}
    for bi, b in enumerate(basis):
        fails = []
        for e in entries:
            lhs = sum(
                b[idx[s]] * ds["attrs"][s]["velocity"] * c
                for s, c in e["in_counts"].items()
                if s in idx
            )
            rhs = sum(
                b[idx[s]] * ds["attrs"][s]["velocity"] * c
                for s, c in e["out_counts"].items()
                if s in idx
            )
            if lhs != rhs:
                fails.append(e["tag"])
        out[f"b{bi + 1}"] = {
            "testable_entries": len(entries),
            "velocity_moment_violations": len(fails),
            "first_witness_tag": fails[0] if fails else None,
        }
    return out


# ---------------------------------------------------------------------------
# Rule-54 literature charge audit
# ---------------------------------------------------------------------------


def rule54_klobas_prosen_audit() -> Dict:
    # Single-species restriction of Klobas-Prosen Eq. (24),(25) on binary states:
    # Q2 = sum_j [12]_j and Q3 = sum_j [21]_j vanish identically on {0,1} states;
    # Q1 = sum_j (-1)^j ([00]_j + [11]_j) = sum_j (-1)^j (1 - (x_j xor x_{j+1})).
    def Q1(x: int, n: int) -> int:
        return sum(
            (1 if i % 2 == 0 else -1)
            * (
                1
                if ((x >> i) & 1) == ((x >> ((i + 1) % n)) & 1)
                else 0
            )
            for i in range(n)
        )

    counter = None
    for n in range(2, 13, 2):
        for x in range(1 << n):
            y = core.step_ring(x, 54, n)
            if Q1(x, n) != Q1(y, n):
                counter = {
                    "n": n,
                    "initial_word": core.int_to_word(x, n),
                    "next_word": core.int_to_word(y, n),
                    "Q1_t0": Q1(x, n),
                    "Q1_t1": Q1(y, n),
                }
                break
        if counter:
            break
    return {
        "source": {
            "citation": "K. Klobas, T. Prosen, On two reversible cellular automata with two particle species, J. Phys. A: Math. Theor. 55(9):094003 (2022); arXiv:2109.01644v2",
            "url": "https://arxiv.org/pdf/2109.01644v2",
            "pdf_sha256_external": "af0a86c513ce859a15f5d1efb3d4a2db9791f4c0ea41a9bb1075689d63400f73",
            "exact_supporting_statements": [
                "models are reversible, 3 states per site (vacancy + two particle flavours), staggered even/odd two-step update",
                "with one species they reproduce Rule 54 RCA (equivalent to rule code 250R in Ref. [6]), not binary ECA54",
                "Eq. (24),(25): Q1=sum_j (-1)^j([00]_j+[11]_j+[22]_j), Q2=sum_j [12]_j, Q3=sum_j [21]_j; densities supported on 3 adjacent sites because of staggering",
                "Table 1 counts: #1(r)=3,4,5,6,7,8 for r=3..8; #2(r)=3 for r=3..8",
            ],
            "round11_source_audit_ref": "sources/round11_sources.md R11-S12 (sha256 a7ac1ebc...), R11-S13, R11-S14, R11-S15, R11-S16",
        },
        "binary_single_species_restriction": {
            "Q2_identically_zero": True,
            "Q3_identically_zero": True,
            "Q1_formula": "sum_j (-1)^j ([00]_j+[11]_j) = sum_j (-1)^j (1 - (x_j xor x_{j+1}))",
            "Q1_counterexample_binary_ECA54": counter,
            "status": "refuted: the single-species restriction of the 3-state staggered charge Q1 is not conserved by binary ECA54",
        },
        "non_reversibility_witness": non_injective_witnesses()["54"],
        "binary_ECA54_searches_in_caps": {
            "local_additive_Q_support_max": CAPS["local_additive_target_support_max"],
            "staggered_local_additive_Q_support_max": CAPS["staggered_target_support_max"],
            "raw_spin_linear_n_max": CAPS["raw_spin_linear_n_max"],
        },
    }


# ---------------------------------------------------------------------------
# Sausedo-Solorio (2010) full-text constant data and audit
# ---------------------------------------------------------------------------

SAUSEDO_ACCESS = {
    "citation": (
        "J. M. Sausedo-Solorio, Conservation Features in Binary Collisions for Rule 110 "
        "Cellular Automaton, Int. J. Mod. Phys. C 21(7):931-942 (2010), "
        "DOI 10.1142/S0129183110015579"
    ),
    "doi": "10.1142/S0129183110015579",
    "full_text_url_obtained": "https://www.uaeh.edu.mx/investigacion/productos/5158/ijmpc2010.pdf",
    "url_provenance": (
        "Institutional repository PDF URL found as raw_source_name in the OpenAlex record "
        "for the DOI (location pmh:oai:CiteSeerX.psu:10.1.1.964.6907); fetched HTTP 200, "
        "551524 bytes, 12 pages, text extracted locally."
    ),
    "pdf_bytes": 551524,
    "pdf_sha256_external": "91da2a83cdd11a029aec779333cd23bb076b5b578904eefc03c33e24ebca41cd",
    "pages": 12,
    "read_status": "full_text_inspected (Tables 2,3,4, Eqs. (1)-(3), Sections 1-5)",
    "prior_status_resolved": (
        "Round-11 R11-S10 and Round-13 R13-S09 recorded abstract/metadata only; this lane "
        "obtained the full text via the institutional repository."
    ),
}

SAUSEDO_TABLE3 = {
    "Phi": 0,
    "A": 2,
    "B": -2,
    "Bbar": -2,
    "Bbar8": -1,
    "C1": 3,
    "C2": 1,
    "C3": -1,
    "D1": -1,
    "D2": -3,
    "E": -3,
    "Ebar": -7,
    "F": 5,
    "G": -6,
    "H": -1,
}

SAUSEDO_EXTRA_VALUES = {"E2": -5, "G2": -8}

SAUSEDO_TABLE4_DISPLACEMENTS = {
    "Reference": {"displacement": [0, 0], "xi": 0},
    "Bbar8": {"displacement": [1, 1], "xi": -1},
    "C3": {"displacement": [1, 1], "xi": -1},
    "D1": {"displacement": [1, 1], "xi": -1},
    "H": {"displacement": [1, 1], "xi": -1},
    "C2": {"displacement": [-1, -1], "xi": 1},
    "B": {"displacement": [0, -2], "xi": -2},
    "Bbar": {"displacement": [0, -2], "xi": -2},
    "A": {"displacement": [0, 2], "xi": 2},
    "D2": {"displacement": [1, -1], "xi": -3},
    "E": {"displacement": [1, -1], "xi": -3},
    "C1": {"displacement": [-1, 1], "xi": 3},
    "F": {"displacement": [1, -1], "xi": 5},
    "G": {"displacement": [0, 1], "xi": -6},
    "Ebar": {"displacement": [1, 2], "xi": -7},
}

SAUSEDO_TABLE2_RELATIONS = [
    "A ⊕B →Φ",
    "A ⊕Bbar →Φ",
    "A ⊕Bbar8 →C2",
    "A ⊕C1 →F",
    "A ⊕C2 →C1",
    "A ⊕C3 →C2",
    "A ⊕D1 →C2",
    "A ⊕D2 →D1",
    "A ⊕E →D1",
    "A ⊕Ebar →A + Ebar",
    "A ⊕F →4B + C2",
    "A ⊕G →Ebar + C1",
    "A ⊕H →C2",
    "B ⊕C1 →C2",
    "B ⊕C2 →D1",
    "B ⊕C3 →E",
    "B ⊕D1 →E",
    "B ⊕D2 →A + Ebar",
    "B ⊕E →E2",
    "B ⊕Ebar →2A + 3B + Ebar",
    "B ⊕F →2A + D1",
    "B ⊕G →G2",
    "B ⊕H →Ebar",
    "Bbar ⊕C1 →2B + F",
    "Bbar ⊕C2 →3A + Ebar",
    "Bbar ⊕C3 →2A + Ebar",
    "Bbar ⊕D1 →E",
    "Bbar ⊕D2 →A + Ebar",
    "Bbar ⊕E →A + 4B + C2",
    "Bbar ⊕Ebar →4A + 5B + Ebar",
    "Bbar ⊕F →A + 4A + Ebar",
    "Bbar ⊕G →4B",
    "Bbar ⊕H →A + 2C2 + Ebar",
    "Bbar8 ⊕C1 →A + 2 Ebar",
    "Bbar8 ⊕C2 →2A + 3B + 2C2",
    "Bbar8 ⊕C3 →2A + 3B",
    "Bbar8 ⊕D1 →A + B + Bbar",
    "Bbar8 ⊕D2 →2A + 4B",
    "Bbar8 ⊕E →2A + B + G",
    "Bbar8 ⊕Ebar →3A + 2 Ebar",
    "Bbar8 ⊕F →2A + 2B + C2 + Bbar + F",
    "Bbar8 ⊕G →4A + 4B + Ebar",
    "Bbar8 ⊕H →2A + C2 + Ebar",
    "C1 ⊕D1 →4A + 3B",
    "C1 ⊕D2 →2A + 2B",
    "C1 ⊕E →A + Ebar + F",
    "C1 ⊕Ebar →C1 + Ebar",
    "C1 ⊕F →C1 + F",
    "C1 ⊕G →3A + F",
    "C1 ⊕H →3A + 3B + 2C2",
    "C2 ⊕D1 →2A + 2B",
    "C2 ⊕D2 →A + 2B",
    "C2 ⊕E →A + 2B",
    "C2 ⊕Ebar →3B",
    "C2 ⊕F →C1 + Bbar + F",
    "C2 ⊕G →3B + C2",
    "C2 ⊕H →3A + 2B + Bbar",
    "C3 ⊕D1 →A + 2B",
    "C3 ⊕D2 →A + 3B",
    "C3 ⊕E →A + G",
    "C3 ⊕Ebar →2C1",
    "C3 ⊕F →C1 + C2",
    "C3 ⊕G →Ebar",
    "C3 ⊕H →2B + Bbar + C3 + F",
    "D1 ⊕E →2B",
    "D1 ⊕Ebar →4B",
    "D1 ⊕F →2A",
    "D1 ⊕G →Ebar",
    "D1 ⊕H →A + D1 + E",
    "D2 ⊕E →G",
    "D2 ⊕Ebar →5B",
    "D2 ⊕F →2A + B",
    "D2 ⊕G →A + 3B + C2 + G",
    "D2 ⊕H →C1 + Ebar",
    "E ⊕F →4A + 3B",
    "E ⊕G →F",
    "E ⊕H →5A + 2 Ebar",
    "Ebar ⊕F →B",
    "Ebar ⊕G →4A + Ebar",
    "Ebar ⊕H →A + 3B + C1 + Ebar",
    "F ⊕G →3A + Ebar",
    "F ⊕H →F + D1",
    "G ⊕H →A + 2 Ebar + F",
]

SAUSEDO_SPECIAL_RELATIONS = [
    "A ⊕F →4B + C2",
    "E ⊕G →F",
    "Ebar ⊕G →4A + Ebar",
]

SAUSEDO_EXTRA_INCONSISTENT_RELATIONS = [
    "B ⊕H →Ebar",
    "Bbar8 ⊕C1 →A + 2 Ebar",
    "C1 ⊕G →3A + F",
    "C3 ⊕Ebar →2C1",
]

# Martínez et al. 2007 Table 2 speeds / periods used for the kinematic correspondence.
MARTINEZ_2007_GLIDER_KINEMATICS = {
    "A": {"velocity": "2/3", "period_q": 3, "shift_e": 2, "width": "6"},
    "B": {"velocity": "-1/2", "period_q": 4, "shift_e": -2, "width": "8"},
    "Bbar": {"velocity": "-1/2", "period_q": None, "shift_e": None, "width": "family Bbar_n (speed -6/12)"},
    "Bbar8": {"velocity": "-1/2", "period_q": None, "shift_e": None, "width": "family Bbar_n member (speed -1/2)"},
    "Bhat": {"velocity": "-1/2", "period_q": 12, "shift_e": -6, "width": "39"},
    "C1": {"velocity": "0", "period_q": 7, "shift_e": 0, "width": "9-23"},
    "C2": {"velocity": "0", "period_q": 7, "shift_e": 0, "width": "17"},
    "C3": {"velocity": "0", "period_q": 7, "shift_e": 0, "width": "11"},
    "D1": {"velocity": "1/5", "period_q": 10, "shift_e": 2, "width": "11-25"},
    "D2": {"velocity": "1/5", "period_q": 10, "shift_e": 2, "width": "19"},
    "E": {"velocity": "-4/15", "period_q": 15, "shift_e": -4, "width": "19"},
    "Ebar": {"velocity": "-4/15", "period_q": 30, "shift_e": -8, "width": "21"},
    "F": {"velocity": "-1/9", "period_q": 36, "shift_e": -4, "width": "15-29"},
    "G": {"velocity": "-1/3", "period_q": 42, "shift_e": -14, "width": "24-38"},
    "H": {"velocity": "-9/46", "period_q": 92, "shift_e": -18, "width": "39-53"},
}

MARTINEZ_2007_SOURCE = {
    "citation": (
        "G. Juarez Martinez, H. V. McIntosh, J. C. Seck Tuoh Mora, S. V. Chapa Vergara, "
        "Determining a regular language by glider-based structures called phases fi_1 in Rule 110, "
        "arXiv:0706.3348v1 (2007)"
    ),
    "url": "https://arxiv.org/pdf/0706.3348v1",
    "pdf_sha256_external": "ed874f75613ab5cb881d4779d627b1691201c785483f9a213201348e3cbc6737",
    "table2_note": (
        "Table 2 gives speeds and widths for A, B, Bbar_n, Bhat_n, C1, C2, C3, D1, D2, E_n, Ebar, F, G_n, H; "
        "Sausedo-Solorio names Bbar/Bbar8 are treated as members of the speed -1/2 B family, flagged as an assumption."
    ),
}


def _parse_sausedo_relation(line: str) -> Dict:
    left, right = line.split("→", 1)
    ins = [s.strip() for s in left.split("⊕")]
    outs = []
    if right.strip() != "Φ":
        for term in right.split("+"):
            term = term.strip()
            m = re.match(r"^(\d+)?\s*(.+)$", term)
            outs.append((int(m.group(1)) if m.group(1) else 1, m.group(2).strip()))
    return {"raw": line, "in": ins, "out": outs}


def sausedo_solorio_audit() -> Dict:
    datasets = parse_datasets()
    relations = [_parse_sausedo_relation(s) for s in SAUSEDO_TABLE2_RELATIONS]
    if len(relations) != 83:
        raise RuntimeError(f"expected 83 Sausedo relations, got {len(relations)}")
    values = {**SAUSEDO_TABLE3, **SAUSEDO_EXTRA_VALUES}
    names = sorted(
        [n for n in values if n != "Phi"],
        key=lambda x: x,
    )
    idx = {n: i for i, n in enumerate(names)}

    def residual(rel: Dict) -> int:
        lhs = sum(values[x] for x in rel["in"])
        rhs = sum(c * values[x] for c, x in rel["out"])
        return lhs - rhs

    zero_residual = []
    special_records = []
    extra_bad = []
    for rel in relations:
        d = residual(rel)
        if rel["raw"] in SAUSEDO_SPECIAL_RELATIONS:
            special_records.append(
                {"relation": rel["raw"], "lhs_minus_rhs": d, "alpha_expected": 14}
            )
        elif rel["raw"] in SAUSEDO_EXTRA_INCONSISTENT_RELATIONS:
            extra_bad.append({"relation": rel["raw"], "lhs_minus_rhs": d})
        elif d == 0:
            zero_residual.append(rel["raw"])
        else:
            extra_bad.append({"relation": rel["raw"], "lhs_minus_rhs": d})

    def make_row(rel: Dict, include_alpha: int = 0) -> List[int]:
        row = [0] * (len(names) + (1 if include_alpha else 0))
        for x in rel["in"]:
            row[idx[x]] += 1
        for c, x in rel["out"]:
            row[idx[x]] -= c
        return row

    # 76 consistent homogeneous equations
    rows76 = [
        make_row(rel)
        for rel in relations
        if rel["raw"] in zero_residual
    ]
    basis76, piv76 = core.rref_nullspace_q(rows76, len(names))
    basis76_int = [core.primitive_integer_vector(v) for v in basis76]
    basis76_named = [
        {names[i]: int(v[i]) for i in range(len(names)) if v[i] != 0}
        for v in basis76_int
    ]

    # all 80 non-special equations (exclude the three Eq. (3) relations)
    rows80 = [
        make_row(rel)
        for rel in relations
        if rel["raw"] not in SAUSEDO_SPECIAL_RELATIONS
    ]
    basis80, piv80 = core.rref_nullspace_q(rows80, len(names))

    # all 83 equations with alpha as an extra unknown
    rows83_alpha = []
    for rel in relations:
        row = make_row(rel, include_alpha=1)
        if rel["raw"] == SAUSEDO_SPECIAL_RELATIONS[0]:
            row[-1] = -1
        elif rel["raw"] in SAUSEDO_SPECIAL_RELATIONS[1:]:
            row[-1] = 1
        rows83_alpha.append(row)
    basis83a, piv83a = core.rref_nullspace_q(rows83_alpha, len(names) + 1)

    # 76 consistent + 3 Eq. (3) special equations with alpha variable: 79 rows
    rows79_alpha = []
    for rel in relations:
        if rel["raw"] in SAUSEDO_EXTRA_INCONSISTENT_RELATIONS:
            continue
        row = make_row(rel, include_alpha=1)
        if rel["raw"] == SAUSEDO_SPECIAL_RELATIONS[0]:
            row[-1] = -1
        elif rel["raw"] in SAUSEDO_SPECIAL_RELATIONS[1:]:
            row[-1] = 1
        rows79_alpha.append(row)
    basis79a, piv79a = core.rref_nullspace_q(rows79_alpha, len(names) + 1)

    # velocity-moment audit on the 76 consistent equations (E2/G2 entries lack
    # a source-audited velocity and are excluded from the moment rows).
    vel = {
        k: Fraction(v["velocity"])
        for k, v in MARTINEZ_2007_GLIDER_KINEMATICS.items()
        if k in names
    }
    moment_rows = []
    moment_checks = 0
    moment_violations = []
    for rel in relations:
        if rel["raw"] not in zero_residual:
            continue
        all_names = rel["in"] + [x for _, x in rel["out"]]
        if any(x in ("E2", "G2") for x in all_names):
            continue
        moment_checks += 1
        lhs = sum(values[x] * vel[x] for x in rel["in"])
        rhs = sum(c * values[x] * vel[x] for c, x in rel["out"])
        if lhs != rhs:
            moment_violations.append(
                {"relation": rel["raw"], "moment_lhs_minus_rhs": str(lhs - rhs)}
            )
        row = [0] * len(names)
        for x in rel["in"]:
            row[idx[x]] += vel[x]
        for c, x in rel["out"]:
            row[idx[x]] -= c * vel[x]
        moment_rows.append(row)
    basis_cm, piv_cm = core.rref_nullspace_q(rows76 + moment_rows, len(names))

    # Exact kinematic-class comparison with the Round-11 resolved Rule-110 table.
    linsys = collision_linear_algebra_all()["rule110"]
    species = linsys["species_order"]
    bvecs = linsys["count_system"]["basis_vectors"]

    def charge_values(c: Sequence[Fraction]) -> Dict[str, Fraction]:
        return {
            species[j]: sum(c[i] * bvecs[i][j] for i in range(len(bvecs)))
            for j in range(len(species))
        }

    # A constraint: all q=3,e=2 species have identical value -c3; match xi_A=+2.
    c3 = Fraction(-2)
    # Enumerate C-class assignments (S03,S04,N03 -> permutation of C1,C2,C3)
    c_species = ["R110-S03", "R110-S04", "R110-N03"]
    c_values = {"C1": 3, "C2": 1, "C3": -1}
    feasible_c = []
    import itertools

    for perm in itertools.permutations(["C1", "C2", "C3"]):
        # Solve c1,c2 from values on S03=c1, S04=c2, N03=c2+2 with c3=-2.
        # Try both? Formula exact: val(S03)=c1, val(S04)=c2, val(N03)=c2+2.
        eqs = [
            ([Fraction(1), Fraction(0)], Fraction(c_values[perm[0]])),
            ([Fraction(0), Fraction(1)], Fraction(c_values[perm[1]])),
            ([Fraction(0), Fraction(1)], Fraction(c_values[perm[2]]) - 2),
        ]
        # solve first two, check third
        c1 = eqs[0][1]
        c2 = eqs[1][1]
        if c2 + 2 == c_values[perm[2]]:
            feasible_c.append(
                {
                    "assignment": {c_species[i]: perm[i] for i in range(3)},
                    "c1": int(c1),
                    "c2": int(c2),
                    "c3": int(c3),
                }
            )
    # B-class compatibility and E/Ebar compatibility for each feasible c
    comparisons = []
    for fc in feasible_c:
        c = [Fraction(fc["c1"]), Fraction(fc["c2"]), c3]
        vals = charge_values(c)
        b_pair = {"R110-S01": int(vals["R110-S01"]), "R110-N02": int(vals["R110-N02"])}
        b_family_values = {"B": -2, "Bbar": -2, "Bbar8": -1}
        # multiset sub-multiset check
        remaining = list(b_family_values.values())
        b_match = True
        for v in b_pair.values():
            if v in remaining:
                remaining.remove(v)
            else:
                b_match = False
        n01_val = int(vals["R110-N01"])
        comparisons.append(
            {
                "c": [fc["c1"], fc["c2"], fc["c3"]],
                "assignment_C": fc["assignment"],
                "q3_class_value": int(vals["R110-S05"]),
                "q7_values": {s: int(vals[s]) for s in c_species},
                "q4_values": b_pair,
                "q4_values_are_submultiset_of_B_family": b_match,
                "q30_N01_value": n01_val,
                "matches_E_minus3": n01_val == -3,
                "matches_Ebar_minus7": n01_val == -7,
            }
        )

    # Exact impossibility certificate for simultaneous A, C multiset, B pair, Ebar:
    # A -> c3=-2; C -> c1 in {3,1,-1}; Ebar mapped to N01 -> c1+c3=-7 -> c1=-5.
    impossible_ebar = True
    c1_candidates = {3, 1, -1}
    implied_c1_for_ebar = -7 - int(c3)
    if implied_c1_for_ebar in c1_candidates:
        impossible_ebar = False

    return {
        "access": SAUSEDO_ACCESS,
        "declared_data": {
            "table2_relation_count": len(relations),
            "table2_relations": SAUSEDO_TABLE2_RELATIONS,
            "table3_values": SAUSEDO_TABLE3,
            "extra_values": SAUSEDO_EXTRA_VALUES,
            "table4_displacements": SAUSEDO_TABLE4_DISPLACEMENTS,
            "eq3_alpha": 14,
            "eq2": "xi_mu_i + xi_mu_j = xi_mu_1 + ... + xi_mu_n",
            "eq3_text": [
                "xi_A + xi_F = 4 xi_B + xi_C2 + alpha",
                "xi_E + xi_G = xi_F - alpha",
                "xi_Ebar + xi_G = 4 xi_A + xi_Ebar - alpha",
            ],
        },
        "exact_verification": {
            "table3_zero_residual_relations": len(zero_residual),
            "special_eq3_records": special_records,
            "additional_inconsistent_non_special_relations": extra_bad,
            "table3_satisfies_all_83_relations": False,
            "consistent_76_subsystem": {
                "equations": len(rows76),
                "variables": len(names),
                "rank": len(piv76),
                "nullity": len(basis76),
                "primitive_basis": basis76_named,
                "basis_equals_table3": len(basis76) == 1
                and all(
                    basis76_named[0].get(n, 0) == values[n]
                    for n in names
                ),
                "xiA_plus_xiB_automatic": all(
                    d.get("A", 0) + d.get("B", 0) == 0 for d in basis76_named
                ),
            },
            "all_80_non_special_system": {
                "equations": len(rows80),
                "variables": len(names),
                "rank": len(piv80),
                "nullity": len(basis80),
            },
            "all_83_with_alpha_system": {
                "equations": len(rows83_alpha),
                "variables": len(names) + 1,
                "rank": len(piv83a),
                "nullity": len(basis83a),
            },
            "consistent_79_with_alpha": {
                "equations": len(rows79_alpha),
                "variables": len(names) + 1,
                "rank": len(piv79a),
                "nullity": len(basis79a),
                "primitive_basis": [
                    core.primitive_integer_vector(v) for v in basis79a
                ],
            },
            "velocity_moment_audit": {
                "equations_checked": moment_checks,
                "violations_for_table3": len(moment_violations),
                "violation_examples": moment_violations[:5],
                "count_plus_moment_rank": len(piv_cm),
                "count_plus_moment_nullity": len(basis_cm),
                "velocities_source": MARTINEZ_2007_SOURCE,
            },
            "E2_G2_checks": {
                "B_plus_E_equals_E2": values["B"] + values["E"] == values["E2"],
                "B_plus_G_equals_G2": values["B"] + values["G"] == values["G2"],
            },
            "fig4_example_C1_Bbar_2B_F": values["C1"] + values["Bbar"]
            == 2 * values["B"] + values["F"],
        },
        "comparison_with_round11_table_charges": {
            "round11_resolved_table": {
                "species_count": len(species),
                "species_order": species,
                "count_rank": linsys["count_system"]["rank"],
                "count_nullity": linsys["count_system"]["nullity"],
                "count_velocity_nullity": linsys["count_velocity_system"]["nullity"],
                "count_basis_vectors": bvecs,
            },
            "sausedo_charge_space": {
                "glider_set_size_M": 14,
                "unknown_constants_including_E2_G2": 16,
                "consistent_count_nullity": len(basis76),
                "count_velocity_nullity": len(basis_cm),
                "table3_is_primitive_generator": len(basis76) == 1,
            },
            "kinematic_correspondence": {
                "assumption": (
                    "Sausedo glider names are matched to Round-11 species only through (q,e) "
                    "velocity classes. Round-11 does not assign Cook/McIntosh labels; Bbar/Bbar8 "
                    "are treated as speed -1/2 family members (assumption)."
                ),
                "feasible_C_assignments": feasible_c,
                "charge_comparisons": comparisons,
                "impossibility_simultaneous_A_C_B_Ebar": {
                    "certificate": "A forces c3=-2; C multiset forces c1 in {3,1,-1}; Ebar=-7 on N01 forces c1+c3=-7 => c1=-5; contradiction.",
                    "implied_c1_for_ebar": implied_c1_for_ebar,
                    "c1_candidates": sorted(c1_candidates),
                    "impossible": impossible_ebar,
                },
                "round11_species_qe": {
                    sid: {
                        "q": datasets["rule110"]["attrs"][sid]["q"],
                        "e": datasets["rule110"]["attrs"][sid]["e"],
                        "defect_width": datasets["rule110"]["attrs"][sid]["defect_width"],
                    }
                    for sid in species
                },
            },
            "agreement_summary": (
                "Under the kinematic-class correspondence, the unique Round-11 table charge vector "
                "c=(-1,1,-2) (basis order b1,b2,b3) gives the shared q=3,e=2 class value +2 "
                "(matching xi_A=+2), the multiset {3,1,-1} on the three q=7,e=0 species "
                "(matching C1,C2,C3 up to an unresolved permutation), and two of the three "
                "B-family values (-2,-1); it assigns -3 to the q=30,e=-8 species N01 "
                "(matching xi_E=-3, not xi_Ebar=-7). No table-charge combination matches all of A, "
                "C multiset, B pair and xi_Ebar=-7 exactly."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Bridge assembly
# ---------------------------------------------------------------------------


def rule184_bridge() -> Dict:
    datasets = parse_datasets()
    ds = datasets["rule184_alternating"]
    entries = _testable_entries(ds)
    sp_charges = {}
    const_flags = {}
    for sid in sorted(ds["attrs"]):
        changes = species_number_changes("rule184_alternating")[sid]["charges_by_alignment"]
        if len(set(changes)) != 1:
            raise RuntimeError(f"alignment-dependent Rule-184 charge for {sid}: {changes}")
        sp_charges[sid] = int(changes[0])
        const_flags[sid] = True
    bridge_checks = 0
    bridge_failures = 0
    for e in entries:
        bridge_checks += 1
        lhs = sum(sp_charges[s] * c for s, c in e["in_counts"].items())
        rhs = sum(sp_charges[s] * c for s, c in e["out_counts"].items())
        if lhs != rhs:
            bridge_failures += 1
    # selected replays and exact initial/final microscopic charge
    replays = micro_replays()["selected_replays"]["rule184_alternating"]
    replay_checks = 0
    replay_failures = 0
    for rec in replays:
        replay_checks += 1
        if not rec["all_hashes_match"] or not rec["ones_constant_all_t"]:
            replay_failures += 1
        if rec["defect_charge_t0"] != rec["defect_charge_tT"]:
            replay_failures += 1
    # exhaustive bounded superposition scan on alternating background
    words = ds["background"]["words"]
    p = ds["background"]["p"]
    scan_records = []
    scan_states = 0
    scan_steps = 0
    scan_failures = 0
    for n in CAPS["rule184_superposition_n_values"]:
        if n % p != 0:
            continue
        L = ds["background"]["L"]
        B = [core.word_to_int(words[t % L], n) for t in range(CAPS["rule184_superposition_steps"] + 1)]
        for x in range(1 << n):
            scan_states += 1
            cur = x
            prev_residual = None
            for t in range(CAPS["rule184_superposition_steps"] + 1):
                scan_steps += 1
                D = cur ^ B[t]
                residual = cur.bit_count() - B[t].bit_count()
                s01 = 0
                s02 = 0
                for i in core.offsets_from_int(D):
                    if ((B[t] >> i) & 1) == 0:
                        s01 += 1
                    else:
                        s02 += 1
                if residual != s01 - s02:
                    scan_failures += 1
                if t > 0 and residual != prev_residual:
                    scan_failures += 1
                prev_residual = residual
                if t < CAPS["rule184_superposition_steps"]:
                    cur = core.step_ring(cur, 184, n)
        scan_records.append(
            {
                "n": n,
                "states_checked": 1 << n,
                "steps_per_state": CAPS["rule184_superposition_steps"] + 1,
            }
        )
    # zero-background branch
    ds0 = datasets["rule184_zero"]
    zrecs = micro_replays()["selected_replays"]["rule184_zero"]
    cluster = micro_replays()["rule184_adjacent_cluster_replay"]
    return {
        "microscopic_invariant": "P(x)=sum_i x_i on a ring (proved by local identity/j_i=x_i(1-x_{i+1}) telescoping); open loss P(F)=P-x_{N-1}",
        "alternating_background": {
            "background": ds["background"],
            "species_defect_charges": sp_charges,
            "charge_constant_across_alignments": const_flags,
            "table_entry_checks": bridge_checks,
            "table_entry_failures": bridge_failures,
            "replay_checks": replay_checks,
            "replay_failures": replay_failures,
            "superposition_scan": {
                "n_values": CAPS["rule184_superposition_n_values"],
                "steps_per_state": CAPS["rule184_superposition_steps"] + 1,
                "states_checked": scan_states,
                "state_time_checks": scan_steps,
                "failures": scan_failures,
                "records": scan_records,
                "note": "For every ring state x on the declared alternating background and every checked t, P(x_t)-P(B_t) equals n_S01-n_S02 where S01/S02 are the single-cell background-0/1 flips.",
            },
            "hypotheses": [
                "exact ring boundary, N multiple of p=2",
                "state is background XOR disjoint aligned templates",
                "defect charges alignment-independent (checked for all recorded alignments)",
                "resolved species multiset (unresolved excluded)",
            ],
            "status": "proved for exact rings and disjoint templates; exhaustively checked for all states at N=2,4,6,8,10",
        },
        "zero_background": {
            "background": ds0["background"],
            "species_charge": {"R184Z-S01": 1},
            "control_replays": zrecs,
            "adjacent_cluster_replay": cluster,
            "status": "proved for exact rings and single-car/cluster witnesses; replay hashes and supports match",
        },
    }


def rule54_bridge() -> Dict:
    linsys = collision_linear_algebra_all()["rule54"]
    changes = species_number_changes("rule54")
    micro = {
        "local_additive_Q_nontrivial_dims_k1_to_8": None,
        "staggered_local_additive_Q_nontrivial_dims_k1_to_6": None,
        "raw_spin_linear_nullities": None,
    }
    return {
        "table_charge_system": linsys,
        "species_number_changes": changes,
        "species_charge_map_summary": None,
        "literature_audit": rule54_klobas_prosen_audit(),
        "microscopic_search_caps": {
            "local_additive_support_max": 8,
            "staggered_support_max": 6,
            "raw_spin_n_max": 12,
        },
        "status": "no microscopic additive/staggered/linear bridge found in caps; binary ECA54 differs from 3-state reversible RCA54; table charge is table-relative",
    }


def rule110_bridge() -> Dict:
    linsys = collision_linear_algebra_all()["rule110"]
    changes = species_number_changes("rule110")
    return {
        "table_charge_system": linsys,
        "species_number_changes": changes,
        "velocity_moment_violations": basis_velocity_violations(),
        "unresolved_zero_extension_failures": unresolved_zero_extension_failures(),
        "composition_checks": composition_test_checks(),
        "microscopic_search_caps": {
            "local_additive_support_max": 8,
            "staggered_support_max": 6,
            "raw_spin_n_max": 12,
        },
        "status": "no microscopic additive/linear bridge found in caps; 3-dim count-only resolved-table charges fail velocity moments and unresolved residuals cannot be assigned",
    }


def particle_microscopic_bridges() -> Dict:
    return {
        "rule184": rule184_bridge(),
        "rule54": rule54_bridge(),
        "rule110": rule110_bridge(),
    }
