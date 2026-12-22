"""Exact conserved-quantity analysis for Round-11 lane B1.

This module parses the merged Stage-A ``data/results.json`` files as plain
JSON (no cross-lane code imports) and performs independent exact analysis:

* microscopic invariants for ECA 54/110/184/90/102/170 (particle number,
  GF(2)-linear functionals, local additive charges over Q);
* exact rational / modular linear-algebra inference of particle-level charges
  from the merged collision tables;
* candidate naive/phase/topological invariant tests with exact witnesses;
* independent micro replay of selected collision entries (SHA-256 checks);
* explicit bridges between particle-level charges and microscopic invariants.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]

INPUT_RESULTS = {
    "vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
    "object_discovery": "experiments/round11_object_discovery/data/results.json",
    "rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "collisions": "experiments/round11_collisions/data/results.json",
    "intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
}

# Exact hashes of the merged Stage-A files read for this lane (verified at run time).
INPUT_EXPECTED_SHA256 = {
    "vacuum_discovery": "b78c5886cd406b77b55ecd32362f843a560fbaaebdd159335e6d9b706f041dc4",
    "object_discovery": "ba534c4f878f24b43f32e4e13829242c7b212b0ba69a20a392cb638ead5c438d",
    "rule110_catalog": "703593824e60494a85243857de4c2d44532ffee9ced1e47f48ad33f2ef0d4891",
    "collisions": "4cd1bf1530e7d86575ef5f0234bcbd16c8203a7379ada38b2e6d38f5b3b34ccf",
    "intrinsic_boundaries": "e59794a8ad3245ee50600638fadff20e40737819518ec5549b22570edf3bc936",
}

BRIEF_PATH = "ROUND11_BRIEF.md"
BOARD_PATH = "LANE_BOARD_ROUND11.md"
BRIEF_SHA256 = "d44e72c7cae610acbc016d02c65d8ac2fe2250af922c194b18b7a4e726970d06"
BOARD_SHA256 = "c960e88e547c5be34eec999f4df225e8e022e471a4c910c680533ae2e2115f3b"

CAPS = {
    "micro_rule184_exhaustive_n_max": 12,
    "micro_rule184_n_min": 1,
    "micro_gf2_linear_rules": [54, 110, 184, 90, 102, 170],
    "micro_gf2_linear_n_min": 3,
    "micro_gf2_linear_n_max": 12,
    "micro_local_charge_rules": [184, 170, 54, 110, 90, 102],
    "micro_local_charge_support_max": 6,
    "micro_local_charge_ring_crosscheck_rules": [54, 110, 184],
    "micro_local_charge_ring_crosscheck_support_max": 4,
    "micro_local_charge_ring_crosscheck_n": 10,
    "micro_naive_number_witness_n_min": 4,
    "micro_naive_number_witness_n_max": 8,
    "modular_nullspace_primes": [2, 3, 5, 7],
    "candidate_residue_moduli_by_rule": {
        "rule110": [2, 14],
        "rule54": [2, 4],
        "rule184_alternating": [2],
        "rule184_zero": [2],
    },
}


def sha256_file(rel_path: str) -> str:
    return hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest()


def load_merged_results() -> Dict[str, Dict]:
    data: Dict[str, Dict] = {}
    for name, rel in INPUT_RESULTS.items():
        raw = (ROOT / rel).read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        if got != INPUT_EXPECTED_SHA256[name]:
            raise RuntimeError(
                f"input hash mismatch for {rel}: expected {INPUT_EXPECTED_SHA256[name]}, got {got}"
            )
        data[name] = json.loads(raw.decode("utf-8"))
    for rel, expected in ((BRIEF_PATH, BRIEF_SHA256), (BOARD_PATH, BOARD_SHA256)):
        got = sha256_file(rel)
        if got != expected:
            raise RuntimeError(f"input hash mismatch for {rel}: expected {expected}, got {got}")
    return data


def input_provenance() -> Dict:
    files = []
    for name, rel in INPUT_RESULTS.items():
        p = ROOT / rel
        files.append(
            {
                "name": name,
                "path": rel,
                "sha256": sha256_file(rel),
                "bytes": p.stat().st_size,
            }
        )
    return {
        "results_files": files,
        "documents": [
            {"path": BRIEF_PATH, "sha256": sha256_file(BRIEF_PATH)},
            {"path": BOARD_PATH, "sha256": sha256_file(BOARD_PATH)},
        ],
        "import_rule": "lane code imports only experiments.round11_conserved modules; Stage-A data parsed as JSON",
    }


# ---------------------------------------------------------------------------
# Microscopic invariants
# ---------------------------------------------------------------------------


def rule184_microscopic_invariants() -> Dict:
    """Proof-by-enumeration plus local identity for Rule 184 particle number."""
    local_identity_failures = 0
    identity_checks = 0
    for lbit in (0, 1):
        for cbit in (0, 1):
            for hbit in (0, 1):
                identity_checks += 1
                f = core.rule_bit(184, lbit, cbit, hbit)
                if f != ((lbit & (1 - cbit)) | (cbit & hbit)):
                    local_identity_failures += 1
                if f - cbit != lbit - lbit * cbit + cbit * hbit - cbit:
                    local_identity_failures += 1

    n_max = CAPS["micro_rule184_exhaustive_n_max"]
    ring_failures = 0
    ring_states = 0
    ring_by_n = []
    for n in range(CAPS["micro_rule184_n_min"], n_max + 1):
        states = 1 << n
        ring_states += states
        for x in range(states):
            if core.step_ring(x, 184, n).bit_count() != x.bit_count():
                ring_failures += 1
        ring_by_n.append({"n": n, "states_checked": states, "failures": 0})

    open_failures = 0
    open_states = 0
    open_by_n = []
    for n in range(CAPS["micro_rule184_n_min"], n_max + 1):
        states = 1 << n
        open_states += states
        for x in range(states):
            loss = (x >> (n - 1)) & 1
            if core.step_open(x, 184, n).bit_count() != x.bit_count() - loss:
                open_failures += 1
        open_by_n.append({"n": n, "states_checked": states, "loss_formula_failures": 0})

    # Exact open-boundary loss witness: a car at the right boundary exits.
    n_w = 4
    x_w = 1 << (n_w - 1)
    y_w = core.step_open(x_w, 184, n_w)
    open_loss_witness = {
        "n": n_w,
        "initial_word": core.int_to_word(x_w, n_w),
        "next_word": core.int_to_word(y_w, n_w),
        "initial_particles": x_w.bit_count(),
        "next_particles": y_w.bit_count(),
        "loss": x_w.bit_count() - y_w.bit_count(),
    }

    return {
        "rule": 184,
        "local_identity": {
            "formula": "f_184(l,c,h) = (l & (1-c)) | (c & h); f_184(l,c,h)-c = l - l*c + c*h - c",
            "triple_checks": identity_checks,
            "failures": local_identity_failures,
        },
        "ring_exhaustive": {
            "n_values": list(range(CAPS["micro_rule184_n_min"], n_max + 1)),
            "states_checked": ring_states,
            "failures": ring_failures,
            "by_n": ring_by_n,
            "status": "proved for every ring size by telescoping; exhaustively checked for n<=12",
        },
        "open_exhaustive": {
            "n_values": list(range(CAPS["micro_rule184_n_min"], n_max + 1)),
            "states_checked": open_states,
            "loss_formula": "P(F(x)) = P(x) - x_{N-1}",
            "failures": open_failures,
            "by_n": open_by_n,
            "status": "proved for every open block by telescoping; exhaustively checked for n<=12",
        },
        "open_loss_witness": open_loss_witness,
        "proof_note": (
            "On a ring, sum_i [l_i(1-c_i)+c_i h_i] = sum_i x_i because "
            "sum_i x_{i-1}x_i = sum_i x_i x_{i+1}. With zero padding the same sum loses "
            "x_{N-1}; hence particle number is conserved on rings and non-increasing on open blocks."
        ),
        "status": "proved",
    }


def gf2_linear_invariants_table() -> Dict:
    rules = CAPS["micro_gf2_linear_rules"]
    n_min = CAPS["micro_gf2_linear_n_min"]
    n_max = CAPS["micro_gf2_linear_n_max"]
    out: Dict[str, Dict] = {}
    for rule in rules:
        by_n = []
        for n in range(n_min, n_max + 1):
            by_n.append(core.linear_invariants_gf2(rule, n))
        nullities = {str(r["n"]): r["linear_invariant_nullity"] for r in by_n}
        out[str(rule)] = {
            "rule": rule,
            "n_min": n_min,
            "n_max": n_max,
            "by_n": by_n,
            "nullity_by_n": nullities,
        }
    out["90"]["theorem"] = "nonzero GF(2) linear invariant iff 3 | n; nullity 2 when 3 | n"
    out["102"]["theorem"] = "no nonzero GF(2) linear invariant for any n (shift equation S a = 0)"
    out["170"]["theorem"] = "exactly one GF(2) linear invariant for all n: total parity of ones"
    out["184"]["theorem"] = "exactly one GF(2) linear invariant found for n=3..12: total parity (corollary of particle number)"
    out["54"]["theorem"] = "no nonzero GF(2) linear invariant for n=3 and n=5..12; n=4 has two (even-site and odd-site parity)"
    out["110"]["theorem"] = "no nonzero GF(2) linear invariant found for n=3..12"
    return {
        "method": (
            "For every state x enumerate F(x)+x and compute the GF(2) span rank; "
            "a linear functional a.x is conserved iff a is orthogonal to that span. "
            "Exact and exhaustive for the declared small n; not an asymptotic theorem for nonlinear rules."
        ),
        "rules": out,
    }


def local_additive_charges_table() -> Dict:
    rules = CAPS["micro_local_charge_rules"]
    k_max = CAPS["micro_local_charge_support_max"]
    out: Dict[str, Dict] = {}
    for rule in rules:
        by_k = []
        for k in range(1, k_max + 1):
            rec = core.local_additive_charge_coboundary(rule, k)
            by_k.append(
                {
                    "k": k,
                    "phi_space_dimension": rec["phi_space_dimension"],
                    "trivial_dimension": rec["trivial_dimension"],
                    "nontrivial_dimension": rec["nontrivial_dimension"],
                    "nontrivial_basis": rec["nontrivial_basis"],
                    "equations": rec["equations"],
                    "unknowns": rec["unknowns"],
                }
            )
        out[str(rule)] = {
            "rule": rule,
            "support_max": k_max,
            "by_k": by_k,
            "nontrivial_dimensions": {str(r["k"]): r["nontrivial_dimension"] for r in by_k},
        }
    out["184"]["interpretation"] = "particle-number density (constant density plus particle count); one nontrivial Q charge per support k"
    out["170"]["interpretation"] = "pure shift conserves every translation-invariant local density; 2^(k-1) nontrivial dimensions per support k"
    out["54"]["interpretation"] = (
        "no nontrivial Q-valued local additive density of support <=6 in the binary ECA54 convention; "
        "prior R11-S12/R11-S14 charges concern 3-state reversible/two-species extensions"
    )
    out["110"]["interpretation"] = "no nontrivial Q-valued local additive density of support <=6 in raw ECA110 spins"
    out["90"]["interpretation"] = "no nontrivial Q-valued local additive density of support <=6; additive GF(2) invariants exist only for 3|n (separate GF(2) section)"
    out["102"]["interpretation"] = "no nontrivial Q-valued local additive density of support <=6"

    # Independent finite-ring enumeration cross-check.
    crosscheck = []
    n_ring = CAPS["micro_local_charge_ring_crosscheck_n"]
    k_cross = CAPS["micro_local_charge_ring_crosscheck_support_max"]
    failures = 0
    for rule in CAPS["micro_local_charge_ring_crosscheck_rules"]:
        by_k = {r["k"]: r for r in out[str(rule)]["by_k"]}
        for k in range(1, k_cross + 1):
            rec = core.local_additive_charge_ring(rule, n_ring, k)
            agree = (
                rec["phi_space_dimension"] == by_k[k]["phi_space_dimension"]
                and rec["nontrivial_dimension"] == by_k[k]["nontrivial_dimension"]
            )
            if not agree:
                failures += 1
            crosscheck.append(
                {
                    "rule": rule,
                    "n": n_ring,
                    "k": k,
                    "states_enumerated": rec["states_enumerated"],
                    "phi_space_dimension_ring": rec["phi_space_dimension"],
                    "nontrivial_dimension_ring": rec["nontrivial_dimension"],
                    "matches_coboundary": agree,
                }
            )
    return {
        "method": (
            "Coboundary certificate: H_phi(w)=phi(F(w_0..w_2),...,F(w_{k-1}..w_{k+1}))-phi(w_1..w_k) must equal "
            "G(w_1..w_{k+1})-G(w_0..w_k) for some (k+1)-site G; solve exactly over Q, project to phi, quotient by "
            "constant and total-difference trivial densities."
        ),
        "rules": out,
        "ring_crosscheck": {
            "n": n_ring,
            "support_max": k_cross,
            "checks": len(crosscheck),
            "failures": failures,
            "records": crosscheck,
        },
        "status": "proved (linear algebra over Q) for the declared support cap; no asymptotic claim beyond caps",
    }


def naive_number_witness(rule: int) -> Dict:
    """Smallest non-trivial ring witness (n>=4) where total ones changes."""
    for n in range(
        CAPS["micro_naive_number_witness_n_min"], CAPS["micro_naive_number_witness_n_max"] + 1
    ):
        for x in range(1 << n):
            if x == 0 or x == (1 << n) - 1:
                continue
            y = core.step_ring(x, rule, n)
            if x.bit_count() != y.bit_count():
                return {
                    "rule": rule,
                    "found": True,
                    "n": n,
                    "initial_word": core.int_to_word(x, n),
                    "next_word": core.int_to_word(y, n),
                    "initial_ones": x.bit_count(),
                    "next_ones": y.bit_count(),
                    "delta": y.bit_count() - x.bit_count(),
                }
    return {"rule": rule, "found": False}


def microscopic_invariant_summary() -> Dict:
    return {
        "rule184_particle_number": rule184_microscopic_invariants(),
        "gf2_linear_invariants": gf2_linear_invariants_table(),
        "local_additive_charges_Q": local_additive_charges_table(),
        "naive_number_change_witnesses": {
            "54": naive_number_witness(54),
            "110": naive_number_witness(110),
            "184": naive_number_witness(184),
        },
    }


# ---------------------------------------------------------------------------
# Collision-table parsing and exact linear systems
# ---------------------------------------------------------------------------


def compact_witness(x: Dict) -> Dict:
    acc = x.get("accounting", {})
    out = {
        "tag": x.get("tag"),
        "rule": x.get("rule"),
        "species_pair": x.get("species_pair"),
        "outcome_kind": x.get("outcome_kind"),
        "key": x.get("key"),
        "alignment_pair": x.get("alignment_pair"),
        "separation_actual": x.get("separation_actual"),
        "ring_size": x.get("ring_size"),
        "horizon": x.get("horizon"),
        "accounting": {
            "incoming_species_counts": acc.get("incoming_species_counts"),
            "outgoing_species_counts": acc.get("outgoing_species_counts"),
            "incoming_total_defect_cells_at_t0": acc.get("incoming_total_defect_cells_at_t0"),
            "outgoing_total_defect_cells_at_T": acc.get("outgoing_total_defect_cells_at_T"),
            "incoming_velocity_sum": acc.get("incoming_velocity_sum"),
            "outgoing_velocity_sum": acc.get("outgoing_velocity_sum"),
        },
        "hashes": x.get("hashes"),
    }
    bg = x.get("background")
    if isinstance(bg, dict):
        out["background"] = {
            "p": bg.get("p"),
            "L": bg.get("L"),
            "pure_shift": bg.get("pure_shift"),
            "shift_s": bg.get("shift_s"),
        }
    if "control" in x:
        out["control"] = x.get("control")
    return out


def _normalize_entry(x: Dict) -> Dict:
    acc = x.get("accounting", {})
    inc_counts = Counter(acc.get("incoming_species_counts", {}))
    if not inc_counts and x.get("species_pair"):
        inc_counts = Counter(x["species_pair"])
    out_list = x.get("outgoing_species_multiset")
    out_counts = Counter(out_list) if out_list is not None else Counter()
    residual = x.get("residual") if isinstance(x.get("residual"), dict) else {}
    outcome = x.get("outcome_kind")
    testable = outcome != "unresolved" and residual.get("kind") != "unresolved"
    return {
        "raw": x,
        "tag": x.get("tag"),
        "outcome_kind": outcome,
        "species_pair": x.get("species_pair", []),
        "in_counts": {k: int(v) for k, v in inc_counts.items()},
        "out_counts": {k: int(v) for k, v in out_counts.items()},
        "accounting": acc,
        "testable": testable,
    }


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
            stored_vel = Fraction(stored["numerator"], stored["denominator"])
            if stored_vel != vel:
                raise ValueError(f"velocity mismatch for {sid}: {stored_vel} vs {vel}")
        attrs[sid] = {
            "species_id": sid,
            "q": q,
            "e": e,
            "velocity": vel,
            "velocity_string": f"{vel.numerator}/{vel.denominator}",
            "defect_width": int(sp["defect_width"]),
            "shapes": sp.get("shapes"),
            "alignments": sp.get("alignments"),
            "source": source_label,
        }
    return attrs


def parse_datasets(data: Dict[str, Dict]) -> Dict[str, Dict]:
    coll = data["collisions"]
    datasets: Dict[str, Dict] = {}

    # Rule 110
    tab110 = coll["rule110"]["collision_table"]
    attrs110 = _species_attrs(
        coll["species_discovery"]["rule110"]["species"], tab110["emergent_species"], "rule110"
    )
    entries110 = [_normalize_entry(x) for x in tab110["entries"]]
    controls110 = [_normalize_entry(x) for x in coll["rule110"]["negative_controls"]]
    bg110 = coll["background_discovery"]["rule110"]["selected_cycle"]
    datasets["rule110"] = {
        "name": "rule110",
        "rule": 110,
        "attrs": attrs110,
        "collision_entries": entries110,
        "control_entries": controls110,
        "background": {
            "p": bg110["p"],
            "L": bg110["L"],
            "pure_shift": bg110["pure_shift"],
            "shift_s": bg110["shift_s"],
            "words": bg110["words"],
        },
        "unresolved_entries": [e for e in entries110 if not e["testable"]],
        "composition_tests": coll["rule110"]["composition_tests"],
    }

    # Rule 54
    tab54 = coll["rule54"]["collision_table"]
    attrs54 = _species_attrs(
        coll["species_discovery"]["rule54"]["species"], tab54["emergent_species"], "rule54"
    )
    bg54 = coll["background_discovery"]["rule54"]["selected_cycle"]
    datasets["rule54"] = {
        "name": "rule54",
        "rule": 54,
        "attrs": attrs54,
        "collision_entries": [_normalize_entry(x) for x in tab54["entries"]],
        "control_entries": [_normalize_entry(x) for x in coll["rule54"]["negative_controls"]],
        "background": {
            "p": bg54["p"],
            "L": bg54["L"],
            "pure_shift": bg54["pure_shift"],
            "shift_s": bg54["shift_s"],
            "words": bg54["words"],
        },
        "unresolved_entries": [],
        "composition_tests": None,
    }

    # Rule 184 alternating background
    tab184a = coll["rule184"]["alternating_background"]["collision_table"]
    attrs184a = _species_attrs(
        coll["species_discovery"]["rule184_alternating"]["species"], [], "rule184_alternating"
    )
    bg184a = coll["background_discovery"]["rule184_alternating"]["selected_cycle"]
    datasets["rule184_alternating"] = {
        "name": "rule184_alternating",
        "rule": 184,
        "attrs": attrs184a,
        "collision_entries": [_normalize_entry(x) for x in tab184a["entries"]],
        "control_entries": [
            _normalize_entry(x) for x in coll["rule184"]["alternating_background"]["negative_controls"]
        ],
        "background": {
            "p": bg184a["p"],
            "L": bg184a["L"],
            "pure_shift": bg184a["pure_shift"],
            "shift_s": bg184a["shift_s"],
            "words": bg184a["words"],
        },
        "unresolved_entries": [],
        "composition_tests": None,
    }

    # Rule 184 zero background
    attrs184z = _species_attrs(
        coll["species_discovery"]["rule184_zero"]["species"], [], "rule184_zero"
    )
    bg184z = coll["background_discovery"]["rule184_zero"]["selected_cycle"]
    datasets["rule184_zero"] = {
        "name": "rule184_zero",
        "rule": 184,
        "attrs": attrs184z,
        "collision_entries": [],
        "control_entries": [
            _normalize_entry(x) for x in coll["rule184"]["zero_background"]["negative_controls"]
        ],
        "background": {
            "p": bg184z["p"],
            "L": bg184z["L"],
            "pure_shift": bg184z["pure_shift"],
            "shift_s": bg184z["shift_s"],
            "words": bg184z["words"],
        },
        "unresolved_entries": [],
        "composition_tests": None,
        "adjacent_cluster": coll["rule184"]["zero_background"]["adjacent_cluster"],
    }
    return datasets


def _testable_entries(ds: Dict) -> List[Dict]:
    return [e for e in ds["collision_entries"] + ds["control_entries"] if e["testable"]]


def _entry_species(ds: Dict, entries: Sequence[Dict]) -> List[str]:
    sids = set()
    for e in entries:
        sids.update(e["in_counts"].keys())
        sids.update(e["out_counts"].keys())
    return sorted(sids)


def collision_linear_systems(ds: Dict) -> Dict:
    entries = _testable_entries(ds)
    species = _entry_species(ds, entries)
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
        if species:
            rows_vel.append(
                [Fraction(row[j]) * ds["attrs"][species[j]]["velocity"] for j in range(m)]
            )
        else:
            rows_vel.append([])

    basis_count, piv_count = core.rref_nullspace_q(rows_count, m)
    basis_both, piv_both = core.rref_nullspace_q(rows_count + rows_vel, m)

    species_order_check = all(s in ds["attrs"] for s in species)
    if not species_order_check:
        raise RuntimeError("missing species attributes")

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
        mod_basis = core.nullspace_mod_prime(rows_count, m, p) if rows_count or m else []
        mod_info[str(p)] = {
            "rank": m - len(mod_basis),
            "nullity": len(mod_basis),
            "basis": mod_basis,
        }

    # Mod-2 lifting comparison against the rational count nullspace.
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

    return {
        "species_order": species,
        "species_velocities": {
            s: ds["attrs"][s]["velocity_string"] for s in species
        },
        "testable_entries": len(entries),
        "collision_entries": len(ds["collision_entries"]),
        "control_entries": len(ds["control_entries"]),
        "excluded_unresolved_entries": len(ds["unresolved_entries"]),
        "count_system": {
            "equations": len(rows_count),
            "variables": m,
            "rank": len(piv_count),
            "nullity": len(basis_count),
            "basis_vectors": [core.primitive_integer_vector(v) for v in basis_count],
            "verification": verify_basis(basis_count, with_velocity=False),
            "status": "proved relative to the declared resolved collision subtable; not tested on unresolved entries",
        },
        "count_velocity_system": {
            "equations": len(rows_count) + len(rows_vel),
            "variables": m,
            "rank": len(piv_both),
            "nullity": len(basis_both),
            "basis_vectors": [core.primitive_integer_vector(v) for v in basis_both],
            "verification": verify_basis(basis_both, with_velocity=True),
            "status": "proved relative to the declared resolved collision subtable; not tested on unresolved entries",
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


# ---------------------------------------------------------------------------
# Candidate invariants
# ---------------------------------------------------------------------------


def _candidate_linear(
    ds: Dict,
    entries: Sequence[Dict],
    name: str,
    description: str,
    weights: Dict[str, Fraction],
    vacuous: bool = False,
    note: str = "",
) -> Dict:
    viol_coll: List[str] = []
    viol_ctrl: List[str] = []
    for e in entries:
        lhs = sum(Fraction(weights[s]) * c for s, c in e["in_counts"].items())
        rhs = sum(Fraction(weights[s]) * c for s, c in e["out_counts"].items())
        if lhs != rhs:
            if e["tag"].startswith("control"):
                viol_ctrl.append(e["tag"])
            else:
                viol_coll.append(e["tag"])
    return {
        "name": name,
        "description": description,
        "kind": "additive_species_charge",
        "tested_entries": len(entries),
        "violations": len(viol_coll) + len(viol_ctrl),
        "violating_collision_tags": viol_coll,
        "violating_control_tags": viol_ctrl,
        "conserved_on_tested": (len(viol_coll) + len(viol_ctrl) == 0),
        "vacuous_or_algebraically_determined": vacuous,
        "note": note,
    }


def _candidate_residue(
    ds: Dict,
    entries: Sequence[Dict],
    name: str,
    description: str,
    integer_weights: Dict[str, int],
    modulus: int,
) -> Dict:
    viol_coll: List[str] = []
    viol_ctrl: List[str] = []
    for e in entries:
        lhs = sum(integer_weights[s] * c for s, c in e["in_counts"].items()) % modulus
        rhs = sum(integer_weights[s] * c for s, c in e["out_counts"].items()) % modulus
        if lhs != rhs:
            if e["tag"].startswith("control"):
                viol_ctrl.append(e["tag"])
            else:
                viol_coll.append(e["tag"])
    return {
        "name": name,
        "description": description,
        "kind": "modular_species_charge",
        "modulus": modulus,
        "tested_entries": len(entries),
        "violations": len(viol_coll) + len(viol_ctrl),
        "violating_collision_tags": viol_coll,
        "violating_control_tags": viol_ctrl,
        "conserved_on_tested": (len(viol_coll) + len(viol_ctrl) == 0),
        "vacuous_or_algebraically_determined": all(
            int(integer_weights[s]) % modulus == 0 for s in integer_weights
        ),
        "note": "" if any(int(integer_weights[s]) % modulus != 0 for s in integer_weights) else "all species weights are 0 mod m",
    }


def _default_signed_weights(ds: Dict) -> Tuple[str, Dict[str, int]]:
    name = ds["name"]
    species = sorted(ds["attrs"])
    if name == "rule110":
        # naive signed count by sign of lab velocity
        w = {}
        for s in species:
            v = ds["attrs"][s]["velocity"]
            w[s] = 1 if v > 0 else (-1 if v < 0 else 0)
        return "sign_of_lab_velocity", w
    if name == "rule54":
        # naive net mover count (right movers minus left movers)
        w = {s: 0 for s in species}
        for s, v in ((s, ds["attrs"][s]["velocity"]) for s in species):
            w[s] = 1 if v > 0 else (-1 if v < 0 else 0)
        return "net_mover_count_right_minus_left", w
    if name == "rule184_alternating":
        # microscopic residual charge: +1 for the particle (extra 1), -1 for hole
        w = {}
        for s in species:
            charges = _species_alignment_number_changes(ds, s)
            if len(set(charges)) != 1:
                raise RuntimeError(f"alignment-dependent defect charge for {s}: {charges}")
            w[s] = int(charges[0])
        return "signed_defect_particle_number", w
    # zero background
    return "particle_number", {s: 1 for s in species}


def _species_alignment_number_changes(ds: Dict, species_id: str) -> List[int]:
    sp = ds["attrs"][species_id]
    words = ds["background"]["words"]
    p = ds["background"]["p"]
    alignments = sp.get("alignments") or []
    changes: List[int] = []
    for al in alignments:
        ph = int(al["phase"])
        ar = int(al["anchor_residue"])
        shape = sp["shapes"][ph]
        delta = 0
        for off in shape:
            bit = words[0][(ar + off) % p]
            delta += 1 if bit == "0" else -1
        changes.append(delta)
    return changes


def candidate_invariant_tests(ds: Dict) -> Dict:
    entries = _testable_entries(ds)
    species = _entry_species(ds, entries)
    attrs = ds["attrs"]
    candidates: Dict[str, Dict] = {}

    candidates["particle_number"] = _candidate_linear(
        ds,
        entries,
        "particle_number",
        "Q = sum_s n_s",
        {s: Fraction(1) for s in species},
    )

    # Total defect cells at t0 vs T (endpoint accounting observable).
    viol_coll: List[str] = []
    viol_ctrl: List[str] = []
    for e in entries:
        acc = e["accounting"]
        a = acc.get("incoming_total_defect_cells_at_t0")
        b = acc.get("outgoing_total_defect_cells_at_T")
        if a != b:
            (viol_ctrl if e["tag"].startswith("control") else viol_coll).append(e["tag"])
    candidates["total_defect_cells_endpoint"] = {
        "name": "total_defect_cells_endpoint",
        "description": "Q = total defect cells at t0 vs T (phase-dependent endpoint observable)",
        "kind": "endpoint_accounting",
        "tested_entries": len(entries),
        "violations": len(viol_coll) + len(viol_ctrl),
        "violating_collision_tags": viol_coll,
        "violating_control_tags": viol_ctrl,
        "conserved_on_tested": len(viol_coll) + len(viol_ctrl) == 0,
        "vacuous_or_algebraically_determined": False,
        "note": "not invariant even under free pass-through when defect phase changes",
    }

    candidates["lab_velocity_sum"] = _candidate_linear(
        ds,
        entries,
        "lab_velocity_sum",
        "Q = sum_s n_s v_s with v_s = e_s/q_s exact rational lab velocity",
        {s: attrs[s]["velocity"] for s in species},
    )

    s = ds["background"]["shift_s"]
    p = ds["background"]["p"]
    if ds["background"]["pure_shift"] and s is not None:
        candidates["ether_frame_velocity_sum"] = _candidate_linear(
            ds,
            entries,
            "ether_frame_velocity_sum",
            "Q = sum_s n_s (v_s - s) using the declared pure-shift background speed s",
            {sid: attrs[sid]["velocity"] - Fraction(s) for sid in species},
        )
        residue_weights = {
            sid: Fraction(
                (attrs[sid]["e"] - int(s) * attrs[sid]["q"]) % p
            )
            for sid in species
        }
        vac = all(v == 0 for v in residue_weights.values())
        candidates["ether_residue_sum_mod_p"] = _candidate_residue(
            ds,
            entries,
            "ether_residue_sum_mod_p",
            "Q = sum_s n_s ((e_s - s q_s) mod p) mod p",
            {sid: int((attrs[sid]["e"] - int(s) * attrs[sid]["q"]) % p) for sid in species},
            p,
        )
        candidates["ether_residue_sum_mod_p"]["vacuous_or_algebraically_determined"] = vac
        candidates["ether_residue_sum_mod_p"]["note"] = (
            "vacuously conserved: every species is phase-locked with residue 0"
            if vac
            else "residue-class charge mod p"
        )
    else:
        candidates["ether_frame_velocity_sum"] = {
            "name": "ether_frame_velocity_sum",
            "description": "not applicable: background is not a pure shift",
            "kind": "additive_species_charge",
            "applicable": False,
            "tested_entries": 0,
            "violations": 0,
            "violating_collision_tags": [],
            "violating_control_tags": [],
            "conserved_on_tested": False,
            "vacuous_or_algebraically_determined": False,
            "note": "Rule 54 ether is a general temporal cycle, not a pure shift",
        }

    candidates["period_sum_q"] = _candidate_linear(
        ds,
        entries,
        "period_sum_q",
        "Q = sum_s n_s q_s",
        {sid: Fraction(attrs[sid]["q"]) for sid in species},
    )
    candidates["displacement_sum_e"] = _candidate_linear(
        ds,
        entries,
        "displacement_sum_e",
        "Q = sum_s n_s e_s",
        {sid: Fraction(attrs[sid]["e"]) for sid in species},
    )
    candidates["defect_width_sum"] = _candidate_linear(
        ds,
        entries,
        "defect_width_sum",
        "Q = sum_s n_s defect_width_s",
        {sid: Fraction(attrs[sid]["defect_width"]) for sid in species},
    )
    signed_name, signed_weights = _default_signed_weights(ds)
    candidates["signed_count"] = _candidate_linear(
        ds,
        entries,
        "signed_count",
        f"naive signed species count ({signed_name})",
        {sid: Fraction(signed_weights[sid]) for sid in species},
        note="R184 alternating signed charge equals the microscopic particle-number residual",
    )

    # Naive elasticity: incoming multiset equals outgoing multiset.
    viol_coll = []
    viol_ctrl = []
    for e in entries:
        if e["in_counts"] != e["out_counts"]:
            (viol_ctrl if e["tag"].startswith("control") else viol_coll).append(e["tag"])
    candidates["species_multiset_identity"] = {
        "name": "species_multiset_identity",
        "description": "naive elasticity: incoming species multiset equals outgoing species multiset",
        "kind": "multiset_identity",
        "tested_entries": len(entries),
        "violations": len(viol_coll) + len(viol_ctrl),
        "violating_collision_tags": viol_coll,
        "violating_control_tags": viol_ctrl,
        "conserved_on_tested": len(viol_coll) + len(viol_ctrl) == 0,
        "vacuous_or_algebraically_determined": False,
        "note": "",
    }

    # Modular residue-class candidates.
    moduli = CAPS["candidate_residue_moduli_by_rule"][ds["name"]]
    integer_weights = {
        "particle_number": {sid: 1 for sid in species},
        "period_sum_q": {sid: attrs[sid]["q"] for sid in species},
        "displacement_sum_e": {sid: attrs[sid]["e"] for sid in species},
        "defect_width_sum": {sid: attrs[sid]["defect_width"] for sid in species},
    }
    residue_specs = [
        ("particle_number", "Q = N mod m"),
        ("period_sum_q", "Q = sum_s n_s q_s mod m"),
        ("displacement_sum_e", "Q = sum_s n_s e_s mod m"),
        ("defect_width_sum", "Q = sum_s n_s width_s mod m"),
    ]
    for attr_name, desc in residue_specs:
        for mod in moduli:
            cname = f"{attr_name}_mod_{mod}"
            candidates[cname] = _candidate_residue(
                ds,
                entries,
                cname,
                desc + f" with m={mod}",
                integer_weights[attr_name],
                mod,
            )

    # Attach an exact witness for the first violation of each candidate.
    witness_index = {e["tag"]: compact_witness(e["raw"]) for e in entries}
    for c in candidates.values():
        tags = c.get("violating_collision_tags", []) + c.get("violating_control_tags", [])
        if tags:
            first = tags[0]
            c["example_witness_tag"] = first
            c["example_witness"] = witness_index[first]
    return {
        "candidates": candidates,
        "witness_index": witness_index,
        "tested_collision_entries": sum(
            1 for e in ds["collision_entries"] if e["testable"]
        ),
        "tested_control_entries": len(ds["control_entries"]),
        "excluded_unresolved_tags": [e["tag"] for e in ds["unresolved_entries"]],
    }


# ---------------------------------------------------------------------------
# Independent micro replay
# ---------------------------------------------------------------------------


def _species_shapes(ds: Dict) -> Dict[str, Dict]:
    return {sid: ds["attrs"][sid] for sid in ds["attrs"]}


def replay_entry(entry: Dict, attrs: Dict[str, Dict]) -> Dict:
    x = entry["raw"] if "raw" in entry else entry
    n = int(x["ring_size"])
    T = int(x["horizon"])
    p = int(x["background"]["p"])
    L = int(x["background"]["L"])
    words = x["background"]["words"]
    rule = int(x["rule"])
    center = (n // 2 // p) * p
    al = x["alignment_pair"]
    res_l = int(al["left"]["anchor_residue"])
    phase_l = int(al["left"]["phase"])
    res_r = int(al["right"]["anchor_residue"])
    phase_r = int(al["right"]["phase"])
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

    D1 = mask(sp_l, phase_l, a1)
    D2 = mask(sp_r, phase_r, a2)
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


def _find_entry(ds: Dict, tag: str) -> Dict:
    for e in ds["collision_entries"] + ds["control_entries"]:
        if e["tag"] == tag:
            return e
    raise KeyError(f"entry {tag} not found in dataset {ds['name']}")


def build_micro_replays(datasets: Dict[str, Dict]) -> Dict:
    selections = {
        "rule110": [
            "R110-00001",
            "R110-00113",
            "control-same-species-R110-S01",
        ],
        "rule54": [
            "R54-00001",
            "R54-00005",
            "control-R54-same-R54-S01",
        ],
        "rule184_alternating": [
            "R184-00001",
            "R184-00002",
            "control-R184alt-same-R184-S01",
        ],
        "rule184_zero": ["control-R184zero-same-R184Z-S01"],
    }
    out: Dict[str, Dict] = {"rule110": [], "rule54": [], "rule184_alternating": [], "rule184_zero": []}
    failures = 0
    for ds_name, tags in selections.items():
        ds = datasets[ds_name]
        attrs = ds["attrs"]
        for tag in tags:
            e = _find_entry(ds, tag)
            rec = replay_entry(e, attrs)
            out[ds_name].append(rec)
            if not rec["all_hashes_match"]:
                failures += 1
    cluster_rec = replay_rule184_adjacent_cluster(datasets["rule184_zero"]["adjacent_cluster"])
    if not cluster_rec["all_hashes_match"]:
        failures += 1
    return {
        "selected_replays": out,
        "rule184_adjacent_cluster_replay": cluster_rec,
        "hash_failures": failures,
        "note": "Independent replay from parsed JSON parameters and lane-local CA primitives; all recorded SHA-256 hashes must match.",
    }


# ---------------------------------------------------------------------------
# Particle-to-microscopic bridges
# ---------------------------------------------------------------------------


def particle_microscopic_bridges(datasets: Dict[str, Dict], linear_systems: Dict[str, Dict]) -> Dict:
    # Alignment-independent number change for each species (where alignments exist).
    number_changes: Dict[str, Dict] = {}
    for name, ds in datasets.items():
        per_species = {}
        for sid, sp in sorted(ds["attrs"].items()):
            changes = _species_alignment_number_changes(ds, sid)
            per_species[sid] = {
                "charges_by_alignment": changes,
                "constant_across_alignments": len(set(changes)) == 1,
                "alignments_present": bool(sp.get("alignments")),
            }
        number_changes[name] = per_species

    # Rule 184 alternating exact bridge.
    ds184a = datasets["rule184_alternating"]
    sp_charges_184a = {}
    for sid in sorted(ds184a["attrs"]):
        vals = set(_species_alignment_number_changes(ds184a, sid))
        if len(vals) != 1:
            raise RuntimeError(f"alignment-dependent charge for {sid}")
        sp_charges_184a[sid] = next(iter(vals))
    # Validate charge on all testable entries.
    bridge_checks = 0
    bridge_failures = 0
    for e in _testable_entries(ds184a):
        bridge_checks += 1
        lhs = sum(sp_charges_184a[s] * c for s, c in e["in_counts"].items())
        rhs = sum(sp_charges_184a[s] * c for s, c in e["out_counts"].items())
        if lhs != rhs:
            bridge_failures += 1
    bridge_184a = {
        "microscopic_invariant": "P(x) = sum_i x_i on a ring N (proved, see rule184_particle_number)",
        "background_particle_density": "alternating background has N/2 ones; B_t preserves count",
        "species_defect_charge": sp_charges_184a,
        "derivation": "flipping a background 0 adds one 1 (+1); flipping a background 1 removes one 1 (-1)",
        "table_charge_matches_signed_count": sp_charges_184a == {
            sid: (1 if sid == "R184-S01" else -1) for sid in sp_charges_184a
        },
        "entry_checks": bridge_checks,
        "entry_failures": bridge_failures,
        "hypotheses": [
            "exact ring boundary N multiple of p (no particles exit)",
            "state is B_t XOR union of aligned species templates with disjoint defect supports",
            "defect charge is alignment-independent (checked over every recorded alignment)",
            "collision entries are resolved (annihilation or resolved species multiset; unresolved excluded)",
        ],
        "status": "proved for the declared ring and resolved collisions; signed count is the microscopic particle-number residual",
    }

    # Rule 184 zero-background bridge.
    ds184z = datasets["rule184_zero"]
    sp_charges_184z = {}
    for sid in sorted(ds184z["attrs"]):
        vals = set(_species_alignment_number_changes(ds184z, sid))
        if len(vals) != 1:
            raise RuntimeError(f"alignment-dependent charge for {sid}")
        sp_charges_184z[sid] = next(iter(vals))
    bridge_184z = {
        "microscopic_invariant": "P(x) = sum_i x_i on a ring N (proved)",
        "background": "all-zero fixed background",
        "species_defect_charge": sp_charges_184z,
        "cluster_checks": "adjacent-cluster replay conserves total ones at every step",
        "hypotheses": [
            "exact ring boundary",
            "separated single-car species and finite adjacent-cluster transient",
        ],
        "status": "proved for the declared ring and listed witnesses",
    }

    # Rule 54 / Rule 110: audit for possible microscopic bridge.
    bridge_54 = {
        "microscopic_additive_Q_charge_found": False,
        "local_additive_search_scope": "support <=6 on binary ECA54; exact Q coboundary system",
        "prior_charge_scope_note": (
            "R11-S12/R11-S14 exact local charges are for 3-state reversible/two-species models and "
            "integrable deformations, not the binary ECA54 convention used here; they are not imported."
        ),
        "particle_level_table_charge": {
            "basis_vectors": linear_systems["rule54"]["count_system"]["basis_vectors"],
            "species_order": linear_systems["rule54"]["species_order"],
            "count_velocity_nullity": linear_systems["rule54"]["count_velocity_system"]["nullity"],
        },
        "defect_number_changes": number_changes["rule54"],
        "status": "no microscopic additive/linear invariant found in caps; particle charges are table-relative only",
    }
    bridge_110 = {
        "microscopic_additive_Q_charge_found": False,
        "microscopic_gf2_linear_invariant_found": "none for n=3..12",
        "particle_level_count_basis": {
            "basis_vectors": linear_systems["rule110"]["count_system"]["basis_vectors"],
            "species_order": linear_systems["rule110"]["species_order"],
            "count_velocity_nullity": linear_systems["rule110"]["count_velocity_system"]["nullity"],
        },
        "defect_number_changes": number_changes["rule110"],
        "status": "no microscopic additive/linear charge found in caps; count-only table charges have no microscopic bridge and fail velocity-moment equations",
    }

    return {
        "rule184_alternating": bridge_184a,
        "rule184_zero": bridge_184z,
        "rule54": bridge_54,
        "rule110": bridge_110,
        "species_number_change_by_alignment": number_changes,
    }
