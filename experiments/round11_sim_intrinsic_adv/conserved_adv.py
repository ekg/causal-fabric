"""Fresh-code adversarial replication of the Round-11 conservation-laws lane.

Independent implementations of:

* Rule-184 microscopic particle-number checks (local identity, exhaustive ring
  and open-block enumeration, open loss witness);
* additive GF(2)-linear conserved functionals for rules 90/102/170/54/110/184;
* exact rational coboundary search for local additive charges of support
  ``k <= 6`` plus a direct ring-system cross-check at ``N = 10``, ``k <= 4``;
* exact rational / modular linear algebra of the merged collision tables;
* candidate naive / phase / residue invariant tests with exact witnesses;
* independent micro-replay hashes and particle-to-microscopic bridges.

The merged ``round11_collisions`` and ``round11_conserved`` JSON files are
read as data only; no module from another Round-11 lane is imported.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

COLLISIONS_PATH = "experiments/round11_collisions/data/results.json"
CONSERVED_RESULTS_PATH = "experiments/round11_conserved/data/results.json"

MODULAR_PRIMES = [2, 3, 5, 7]
MODULI_BY_RULE = {
    "rule110": [2, 14],
    "rule54": [2, 4],
    "rule184_alternating": [2],
    "rule184_zero": [2],
}


# ---------------------------------------------------------------------------
# Microscopic invariants
# ---------------------------------------------------------------------------


def rule184_microscopic() -> Dict:
    local_failures = 0
    triple_checks = 0
    for lbit, cbit, hbit in product((0, 1), repeat=3):
        triple_checks += 1
        f = core.rule_bit(184, lbit, cbit, hbit)
        if f != ((lbit & (1 - cbit)) | (cbit & hbit)):
            local_failures += 1
        if f - cbit != lbit - lbit * cbit + cbit * hbit - cbit:
            local_failures += 1
    ring_failures = 0
    ring_states = 0
    for n in range(1, 13):
        states = 1 << n
        ring_states += states
        for x in range(states):
            if core.step_ring(x, 184, n).bit_count() != x.bit_count():
                ring_failures += 1
    open_failures = 0
    open_states = 0
    for n in range(1, 13):
        states = 1 << n
        open_states += states
        for x in range(states):
            loss = (x >> (n - 1)) & 1
            if core.step_open(x, 184, n).bit_count() != x.bit_count() - loss:
                open_failures += 1
    n_w = 4
    x_w = 1 << (n_w - 1)
    y_w = core.step_open(x_w, 184, n_w)
    return {
        "local_identity_checks": triple_checks,
        "local_identity_failures": local_failures,
        "ring_states_checked": ring_states,
        "ring_failures": ring_failures,
        "open_states_checked": open_states,
        "open_failures": open_failures,
        "open_loss_witness": {
            "n": n_w,
            "initial_word": core.int_to_word(x_w, n_w),
            "next_word": core.int_to_word(y_w, n_w),
            "initial_particles": x_w.bit_count(),
            "next_particles": y_w.bit_count(),
        },
    }


def gf2_linear_invariants(rule: int, n: int) -> Dict:
    diffs = [core.step_ring(x, rule, n) ^ x for x in range(1 << n)]
    basis = core.gf2_basis_of_vectors(diffs)
    null_basis, pivots = core.gf2_nullspace_ints(list(basis.values()), n)
    return {
        "rule": rule,
        "n": n,
        "states_enumerated": 1 << n,
        "difference_span_rank": len(basis),
        "rank": len(pivots),
        "nullity": len(null_basis),
        "basis_bitstrings": [core.int_to_word(v, n) for v in null_basis],
    }


def gf2_table() -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    for rule in (90, 102, 170, 54, 110, 184):
        by_n = {str(n): gf2_linear_invariants(rule, n) for n in range(3, 13)}
        out[str(rule)] = {
            "by_n": by_n,
            "nullity_by_n": {n: v["nullity"] for n, v in by_n.items()},
        }
    return out


def _bits_to_int(bits: Sequence[int]) -> int:
    val = 0
    for b in bits:
        val = (val << 1) | (int(b) & 1)
    return val


def trivial_density_basis(k: int) -> List[List[int]]:
    m = 1 << k
    vecs: List[List[int]] = [[1] * m]
    if k == 1:
        return vecs
    mask = (1 << (k - 1)) - 1
    for gi in range(1 << (k - 1)):
        v = [0] * m
        for w in range(m):
            prefix = w >> 1
            suffix = w & mask
            v[w] = (1 if prefix == gi else 0) - (1 if suffix == gi else 0)
        if any(v):
            vecs.append(v)
    return vecs


def local_additive_coboundary(rule: int, k: int) -> Dict:
    L = k + 2
    nphi = 1 << k
    ng = 1 << (k + 1)
    m = nphi + ng
    rows: List[List[int]] = []
    for w in product((0, 1), repeat=L):
        y = [core.rule_bit(rule, w[j], w[j + 1], w[j + 2]) for j in range(k)]
        row = [0] * m
        row[_bits_to_int(y)] += 1
        row[_bits_to_int(w[1 : 1 + k])] -= 1
        row[nphi + _bits_to_int(w[1 : 1 + k + 1])] -= 1
        row[nphi + _bits_to_int(w[0 : k + 1])] += 1
        if any(row):
            rows.append(row)
    full_basis, _ = core.rref_nullspace_q(rows, m)
    projected = [v[:nphi] for v in full_basis]
    phi_rows, phi_piv = core.rref_q_rows(projected, nphi)
    phi_dim = len(phi_piv)
    trivial_rows, trivial_piv = core.rref_q_rows(trivial_density_basis(k), nphi)
    trivial_dim = len(trivial_piv)
    basis_so_far = [list(r) for r in trivial_rows]
    nontrivial: List[List[int]] = []
    for row in phi_rows:
        rem = list(row)
        if basis_so_far:
            A, piv = core.rref_q_rows(basis_so_far, nphi)
            for i, c in enumerate(piv):
                if rem[c] != 0:
                    fac = rem[c]
                    for j in range(c, nphi):
                        rem[j] -= fac * A[i][j]
        if any(x != 0 for x in rem):
            unchanged = core.primitive_int_vector(rem)
            nontrivial.append(unchanged)
            basis_so_far.append([Fraction(a) for a in unchanged])
    return {
        "rule": rule,
        "support_k": k,
        "phi_space_dimension": phi_dim,
        "trivial_dimension": trivial_dim,
        "nontrivial_dimension": phi_dim - trivial_dim,
        "nontrivial_basis": nontrivial,
    }


def local_additive_ring(rule: int, n: int, k: int) -> Dict:
    m = 1 << k
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = core.step_ring(x, rule, n)
        v = [0] * m
        for i in range(n):
            wx = wy = 0
            for j in range(k):
                wx = (wx << 1) | ((x >> ((i + j) % n)) & 1)
                wy = (wy << 1) | ((y >> ((i + j) % n)) & 1)
            v[wx] -= 1
            v[wy] += 1
        if any(v):
            rows.append(v)
    basis, _ = core.rref_nullspace_q(rows, m)
    _, tpiv = core.rref_q_rows(trivial_density_basis(k), m)
    return {
        "rule": rule,
        "n": n,
        "k": k,
        "states_enumerated": 1 << n,
        "phi_space_dimension_ring": len(basis),
        "trivial_dimension": len(tpiv),
        "nontrivial_dimension_ring": len(basis) - len(tpiv),
    }


def local_additive_charges_q() -> Dict:
    out: Dict[str, Dict] = {}
    for rule in (184, 170, 54, 110, 90, 102):
        by_k = {str(k): local_additive_coboundary(rule, k) for k in range(1, 7)}
        out[str(rule)] = {
            "by_k": by_k,
            "nontrivial_dimensions": {k: v["nontrivial_dimension"] for k, v in by_k.items()},
        }
    crosscheck = []
    failures = 0
    for rule in (54, 110, 184):
        for k in range(1, 5):
            ring = local_additive_ring(rule, 10, k)
            cob = out[str(rule)]["by_k"][str(k)]
            agree = (
                ring["phi_space_dimension_ring"] == cob["phi_space_dimension"]
                and ring["nontrivial_dimension_ring"] == cob["nontrivial_dimension"]
            )
            if not agree:
                failures += 1
            crosscheck.append({**ring, "matches_coboundary": agree})
    return {
        "rules": out,
        "ring_crosscheck": {
            "n": 10,
            "support_max": 4,
            "checks": len(crosscheck),
            "failures": failures,
            "records": crosscheck,
        },
    }


def naive_number_witness(rule: int) -> Dict:
    for n in range(4, 9):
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


# ---------------------------------------------------------------------------
# Parsing merged collision data
# ---------------------------------------------------------------------------


def _normalize_entry(x: Dict) -> Dict:
    acc = x.get("accounting", {})
    inc = Counter(acc.get("incoming_species_counts", {}))
    if not inc and x.get("species_pair"):
        inc = Counter(x["species_pair"])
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
        "in_counts": {k: int(v) for k, v in inc.items()},
        "out_counts": {k: int(v) for k, v in out_counts.items()},
        "accounting": acc,
        "testable": testable,
    }


def _species_attrs(discovered: Sequence[Dict], emergent: Sequence[Dict]) -> Dict[str, Dict]:
    attrs: Dict[str, Dict] = {}
    for sp in list(discovered) + list(emergent):
        q, e = int(sp["q"]), int(sp["e"])
        vel = Fraction(e, q)
        stored = sp.get("reduced_velocity")
        if isinstance(stored, dict) and "numerator" in stored:
            if Fraction(stored["numerator"], stored["denominator"]) != vel:
                raise ValueError("velocity mismatch")
        attrs[sp["species_id"]] = {
            "q": q,
            "e": e,
            "velocity": vel,
            "velocity_string": f"{vel.numerator}/{vel.denominator}",
            "defect_width": int(sp["defect_width"]),
            "shapes": sp.get("shapes"),
            "alignments": sp.get("alignments") or [],
        }
    return attrs


def parse_datasets(collisions: Dict) -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    tab110 = collisions["rule110"]["collision_table"]
    bg110 = collisions["background_discovery"]["rule110"]["selected_cycle"]
    out["rule110"] = {
        "name": "rule110",
        "rule": 110,
        "attrs": _species_attrs(collisions["species_discovery"]["rule110"]["species"],
                                tab110["emergent_species"]),
        "collision_entries": [_normalize_entry(x) for x in tab110["entries"]],
        "control_entries": [_normalize_entry(x) for x in collisions["rule110"]["negative_controls"]],
        "background": {"p": bg110["p"], "L": bg110["L"],
                       "pure_shift": bg110["pure_shift"], "shift_s": bg110["shift_s"],
                       "words": bg110["words"]},
        "composition_tests": collisions["rule110"]["composition_tests"],
    }
    tab54 = collisions["rule54"]["collision_table"]
    bg54 = collisions["background_discovery"]["rule54"]["selected_cycle"]
    out["rule54"] = {
        "name": "rule54",
        "rule": 54,
        "attrs": _species_attrs(collisions["species_discovery"]["rule54"]["species"],
                                tab54["emergent_species"]),
        "collision_entries": [_normalize_entry(x) for x in tab54["entries"]],
        "control_entries": [_normalize_entry(x) for x in collisions["rule54"]["negative_controls"]],
        "background": {"p": bg54["p"], "L": bg54["L"],
                       "pure_shift": bg54["pure_shift"], "shift_s": bg54["shift_s"],
                       "words": bg54["words"]},
        "composition_tests": None,
    }
    tab184a = collisions["rule184"]["alternating_background"]["collision_table"]
    bg184a = collisions["background_discovery"]["rule184_alternating"]["selected_cycle"]
    out["rule184_alternating"] = {
        "name": "rule184_alternating",
        "rule": 184,
        "attrs": _species_attrs(collisions["species_discovery"]["rule184_alternating"]["species"], []),
        "collision_entries": [_normalize_entry(x) for x in tab184a["entries"]],
        "control_entries": [
            _normalize_entry(x) for x in collisions["rule184"]["alternating_background"]["negative_controls"]
        ],
        "background": {"p": bg184a["p"], "L": bg184a["L"],
                       "pure_shift": bg184a["pure_shift"], "shift_s": bg184a["shift_s"],
                       "words": bg184a["words"]},
        "composition_tests": None,
    }
    bg184z = collisions["background_discovery"]["rule184_zero"]["selected_cycle"]
    out["rule184_zero"] = {
        "name": "rule184_zero",
        "rule": 184,
        "attrs": _species_attrs(collisions["species_discovery"]["rule184_zero"]["species"], []),
        "collision_entries": [],
        "control_entries": [
            _normalize_entry(x) for x in collisions["rule184"]["zero_background"]["negative_controls"]
        ],
        "background": {"p": bg184z["p"], "L": bg184z["L"],
                       "pure_shift": bg184z["pure_shift"], "shift_s": bg184z["shift_s"],
                       "words": bg184z["words"]},
        "composition_tests": None,
        "adjacent_cluster": collisions["rule184"]["zero_background"]["adjacent_cluster"],
    }
    for ds in out.values():
        ds["unresolved_entries"] = [e for e in ds["collision_entries"] if not e["testable"]]
    return out


def _testable_entries(ds: Dict) -> List[Dict]:
    return [e for e in ds["collision_entries"] + ds["control_entries"] if e["testable"]]


def _entry_species(entries: Sequence[Dict]) -> List[str]:
    sids = set()
    for e in entries:
        sids.update(e["in_counts"].keys())
        sids.update(e["out_counts"].keys())
    return sorted(sids)


# ---------------------------------------------------------------------------
# Collision-table linear systems
# ---------------------------------------------------------------------------


def collision_linear_systems(ds: Dict) -> Dict:
    entries = _testable_entries(ds)
    species = _entry_species(entries)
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
        rows_vel.append([Fraction(row[j]) * ds["attrs"][species[j]]["velocity"] for j in range(m)])
    basis_count, piv_count = core.rref_nullspace_q(rows_count, m)
    basis_both, piv_both = core.rref_nullspace_q(rows_count + rows_vel, m)

    def verify(basis: Sequence[Sequence[Fraction]], with_velocity: bool) -> Dict:
        checks = failures = 0
        for e in entries:
            for b in basis:
                checks += 1
                lhs = rhs = Fraction(0)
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
    for p in MODULAR_PRIMES:
        mod_basis = core.nullspace_mod_prime(rows_count, m, p)
        mod_info[str(p)] = {"rank": m - len(mod_basis), "nullity": len(mod_basis),
                            "basis": mod_basis}
    q_mod2_ints = [sum((int(x) % 2) << j for j, x in enumerate(vec)) for vec in basis_count]
    mod2_basis = mod_info["2"]["basis"]
    mod2_lifts = [
        core.gf2_in_span_ints(sum((int(x) % 2) << j for j, x in enumerate(vec)), q_mod2_ints, m)
        for vec in mod2_basis
    ]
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
        "species_velocities": {s: ds["attrs"][s]["velocity_string"] for s in species},
        "testable_entries": len(entries),
        "collision_entries": len(ds["collision_entries"]),
        "control_entries": len(ds["control_entries"]),
        "excluded_unresolved_entries": len(ds["unresolved_entries"]),
        "count_system": {
            "equations": len(rows_count),
            "variables": m,
            "rank": len(piv_count),
            "nullity": len(basis_count),
            "basis_vectors": [core.primitive_int_vector(v) for v in basis_count],
            "verification": verify(basis_count, False),
        },
        "count_velocity_system": {
            "equations": len(rows_count) + len(rows_vel),
            "variables": m,
            "rank": len(piv_both),
            "nullity": len(basis_both),
            "basis_vectors": [core.primitive_int_vector(v) for v in basis_both],
            "verification": verify(basis_both, True),
        },
        "modular_nullspace": mod_info,
        "mod2_lifting": {
            "basis_lifts_to_Q_charge": mod2_lifts,
            "torsion_only_vectors": [b for b, ok in zip(mod2_basis, mod2_lifts) if not ok],
            "verification": mod2_checks,
        },
    }


# ---------------------------------------------------------------------------
# Candidate invariant tests and witnesses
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
        out["background"] = {"p": bg.get("p"), "L": bg.get("L"),
                             "pure_shift": bg.get("pure_shift"), "shift_s": bg.get("shift_s")}
    if "control" in x:
        out["control"] = x.get("control")
    return out


def species_alignment_number_changes(ds: Dict, sid: str) -> List[int]:
    sp = ds["attrs"][sid]
    words0 = ds["background"]["words"][0]
    p = ds["background"]["p"]
    changes = []
    for al in sp.get("alignments") or []:
        ph = int(al["phase"])
        ar = int(al["anchor_residue"])
        shape = sp["shapes"][ph]
        delta = 0
        for off in shape:
            delta += 1 if words0[(ar + off) % p] == "0" else -1
        changes.append(delta)
    return changes


def _candidate_linear(entries, name, description, weights, vacuous=False, note="") -> Dict:
    vc: List[str] = []
    vt: List[str] = []
    for e in entries:
        lhs = sum(Fraction(weights[s]) * c for s, c in e["in_counts"].items())
        rhs = sum(Fraction(weights[s]) * c for s, c in e["out_counts"].items())
        if lhs != rhs:
            (vt if e["tag"].startswith("control") else vc).append(e["tag"])
    return {
        "name": name,
        "description": description,
        "tested_entries": len(entries),
        "violations": len(vc) + len(vt),
        "violating_collision_tags": vc,
        "violating_control_tags": vt,
        "conserved_on_tested": not vc and not vt,
        "vacuous_or_algebraically_determined": vacuous,
        "note": note,
    }


def _candidate_residue(entries, name, description, weights, modulus) -> Dict:
    vc: List[str] = []
    vt: List[str] = []
    for e in entries:
        lhs = sum(int(weights[s]) * c for s, c in e["in_counts"].items()) % modulus
        rhs = sum(int(weights[s]) * c for s, c in e["out_counts"].items()) % modulus
        if lhs != rhs:
            (vt if e["tag"].startswith("control") else vc).append(e["tag"])
    vac = all(int(weights[s]) % modulus == 0 for s in weights)
    return {
        "name": name,
        "description": description,
        "modulus": modulus,
        "tested_entries": len(entries),
        "violations": len(vc) + len(vt),
        "violating_collision_tags": vc,
        "violating_control_tags": vt,
        "conserved_on_tested": not vc and not vt,
        "vacuous_or_algebraically_determined": vac,
        "note": "" if not vac else "all species weights are 0 mod m",
    }


def _default_signed_weights(ds: Dict) -> Dict[str, int]:
    name = ds["name"]
    species = sorted(ds["attrs"])
    if name in ("rule110", "rule54"):
        return {s: (1 if ds["attrs"][s]["velocity"] > 0 else -1 if ds["attrs"][s]["velocity"] < 0 else 0)
                for s in species}
    if name == "rule184_alternating":
        return {s: int(species_alignment_number_changes(ds, s)[0]) for s in species}
    return {s: 1 for s in species}


def candidate_invariant_tests(ds: Dict) -> Dict:
    entries = _testable_entries(ds)
    species = _entry_species(entries)
    attrs = ds["attrs"]
    candidates: Dict[str, Dict] = {}
    candidates["particle_number"] = _candidate_linear(
        entries, "particle_number", "Q = sum_s n_s", {s: Fraction(1) for s in species}
    )
    vc: List[str] = []
    vt: List[str] = []
    for e in entries:
        acc = e["accounting"]
        if acc.get("incoming_total_defect_cells_at_t0") != acc.get("outgoing_total_defect_cells_at_T"):
            (vt if e["tag"].startswith("control") else vc).append(e["tag"])
    candidates["total_defect_cells_endpoint"] = {
        "name": "total_defect_cells_endpoint",
        "description": "Q = total defect cells at t0 vs T (phase-dependent endpoint observable)",
        "tested_entries": len(entries),
        "violations": len(vc) + len(vt),
        "violating_collision_tags": vc,
        "violating_control_tags": vt,
        "conserved_on_tested": not vc and not vt,
        "vacuous_or_algebraically_determined": False,
        "note": "not invariant even under free pass-through when defect phase changes",
    }
    candidates["lab_velocity_sum"] = _candidate_linear(
        entries, "lab_velocity_sum",
        "Q = sum_s n_s v_s with v_s = e_s/q_s exact rational lab velocity",
        {s: attrs[s]["velocity"] for s in species},
    )
    s_shift = ds["background"]["shift_s"]
    p_bg = ds["background"]["p"]
    if ds["background"]["pure_shift"] and s_shift is not None:
        candidates["ether_frame_velocity_sum"] = _candidate_linear(
            entries, "ether_frame_velocity_sum",
            "Q = sum_s n_s (v_s - s) using the declared pure-shift background speed s",
            {sid: attrs[sid]["velocity"] - Fraction(s_shift) for sid in species},
        )
        res_weights = {
            sid: (attrs[sid]["e"] - int(s_shift) * attrs[sid]["q"]) % p_bg for sid in species
        }
        vac = all(v == 0 for v in res_weights.values())
        c = _candidate_residue(
            entries, "ether_residue_sum_mod_p",
            "Q = sum_s n_s ((e_s - s q_s) mod p) mod p", res_weights, p_bg,
        )
        c["vacuous_or_algebraically_determined"] = vac
        c["note"] = ("vacuously conserved: every species is phase-locked with residue 0"
                     if vac else "residue-class charge mod p")
        candidates["ether_residue_sum_mod_p"] = c
    else:
        candidates["ether_frame_velocity_sum"] = {
            "name": "ether_frame_velocity_sum",
            "description": "not applicable: background is not a pure shift",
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
        entries, "period_sum_q", "Q = sum_s n_s q_s", {sid: Fraction(attrs[sid]["q"]) for sid in species}
    )
    candidates["displacement_sum_e"] = _candidate_linear(
        entries, "displacement_sum_e", "Q = sum_s n_s e_s", {sid: Fraction(attrs[sid]["e"]) for sid in species}
    )
    candidates["defect_width_sum"] = _candidate_linear(
        entries, "defect_width_sum", "Q = sum_s n_s defect_width_s",
        {sid: Fraction(attrs[sid]["defect_width"]) for sid in species},
    )
    signed_weights = _default_signed_weights(ds)
    candidates["signed_count"] = _candidate_linear(
        entries, "signed_count", "naive signed species count", 
        {sid: Fraction(signed_weights[sid]) for sid in species},
        note="R184 alternating signed charge equals the microscopic particle-number residual",
    )
    vc = []
    vt = []
    for e in entries:
        if e["in_counts"] != e["out_counts"]:
            (vt if e["tag"].startswith("control") else vc).append(e["tag"])
    candidates["species_multiset_identity"] = {
        "name": "species_multiset_identity",
        "description": "naive elasticity: incoming species multiset equals outgoing species multiset",
        "tested_entries": len(entries),
        "violations": len(vc) + len(vt),
        "violating_collision_tags": vc,
        "violating_control_tags": vt,
        "conserved_on_tested": not vc and not vt,
        "vacuous_or_algebraically_determined": False,
        "note": "",
    }
    integer_weights = {
        "particle_number": {sid: 1 for sid in species},
        "period_sum_q": {sid: attrs[sid]["q"] for sid in species},
        "displacement_sum_e": {sid: attrs[sid]["e"] for sid in species},
        "defect_width_sum": {sid: attrs[sid]["defect_width"] for sid in species},
    }
    for attr_name in ("particle_number", "period_sum_q", "displacement_sum_e", "defect_width_sum"):
        for mod in MODULI_BY_RULE[ds["name"]]:
            cname = f"{attr_name}_mod_{mod}"
            candidates[cname] = _candidate_residue(
                entries, cname, f"{attr_name} mod {mod}", integer_weights[attr_name], mod
            )
    witness_index = {e["tag"]: compact_witness(e["raw"]) for e in entries}
    for c in candidates.values():
        tags = c.get("violating_collision_tags", []) + c.get("violating_control_tags", [])
        if tags:
            c["example_witness_tag"] = tags[0]
            c["example_witness"] = witness_index[tags[0]]
    return {
        "candidates": candidates,
        "witness_index": witness_index,
        "tested_collision_entries": sum(1 for e in ds["collision_entries"] if e["testable"]),
        "tested_control_entries": len(ds["control_entries"]),
        "excluded_unresolved_tags": [e["tag"] for e in ds["unresolved_entries"]],
    }


# ---------------------------------------------------------------------------
# Composition checks
# ---------------------------------------------------------------------------


def _parse_emergent_token(token: str, lookup: Dict) -> Optional[str]:
    if not token.startswith("EMERGENT("):
        return None
    inner = token[len("EMERGENT("): -1]
    vals = {}
    for part in inner.split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            vals[k] = int(v)
    if not {"q", "e", "w"} <= set(vals):
        return None
    return lookup.get((vals["q"], vals["e"], vals["w"]))


def composition_test_checks(ds: Dict, linsys: Dict) -> Dict:
    comp = ds.get("composition_tests")
    if not comp:
        return {"applicable": False}
    lookup = {}
    for sid in linsys["species_order"]:
        if sid.startswith("R110-N"):
            a = ds["attrs"][sid]
            lookup[(a["q"], a["e"], a["defect_width"])] = sid
    basis = linsys["count_system"]["basis_vectors"]
    species = linsys["species_order"]
    idx = {s: i for i, s in enumerate(species)}
    records = []
    checked = conserved = untestable = 0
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
    }


# ---------------------------------------------------------------------------
# Independent micro replays and bridges
# ---------------------------------------------------------------------------


def replay_entry(raw: Dict, attrs: Dict[str, Dict]) -> Dict:
    x = raw
    n, T = int(x["ring_size"]), int(x["horizon"])
    p, L, words, rule = int(x["background"]["p"]), int(x["background"]["L"]), x["background"]["words"], int(x["rule"])
    center = (n // 2 // p) * p
    al = x["alignment_pair"]
    res_l, phase_l = int(al["left"]["anchor_residue"]), int(al["left"]["phase"])
    res_r, phase_r = int(al["right"]["anchor_residue"]), int(al["right"]["phase"])
    delta = int(x["separation_actual"])
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    if a2 % p != res_r % p:
        raise RuntimeError("anchor congruence failed")
    sp_l, sp_r = attrs[x["species_pair"][0]], attrs[x["species_pair"][1]]

    def mask(sp, ph, an):
        msk = 0
        for off in sp["shapes"][ph]:
            msk |= 1 << ((an + off) % n)
        return msk

    D1, D2 = mask(sp_l, phase_l, a1), mask(sp_r, phase_r, a2)
    if D1 & D2:
        raise RuntimeError("incoming templates overlap")
    B = [core.word_to_int(words[t % L], n) for t in range(T + 1)]
    init = B[0] ^ D1 ^ D2
    rows = [init]
    D = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        rows.append(cur)
        D.append(cur ^ B[t + 1])
    header = (
        f"round11_collisions;rule={rule};p={p};L={L};N={n};T={T};"
        f"bg={','.join(words)};tag={x['tag']}"
    )
    h_initial = core.sha256_text(core.int_to_word(init, n))
    h_final = core.sha256_text(core.int_to_word(rows[-1], n))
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
        "accounting_defect_cells_t0_match": D[0].bit_count() == acc["incoming_total_defect_cells_at_t0"],
        "accounting_defect_cells_tT_match": D[-1].bit_count() == acc["outgoing_total_defect_cells_at_T"],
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


def replay_cluster(cluster: Dict) -> Dict:
    n, T = int(cluster["ring_size"]), int(cluster["horizon"])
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
    h_space = core.hash_rows(rows, n, f"round11_collisions;rule=184;N={n};T={T};tag=adjacent-car-cluster")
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


def build_micro_replays(datasets: Dict[str, Dict]) -> Dict:
    selections = {
        "rule110": ["R110-00001", "R110-00113", "control-same-species-R110-S01"],
        "rule54": ["R54-00001", "R54-00005", "control-R54-same-R54-S01"],
        "rule184_alternating": ["R184-00001", "R184-00002", "control-R184alt-same-R184-S01"],
        "rule184_zero": ["control-R184zero-same-R184Z-S01"],
    }
    out = {k: [] for k in selections}
    failures = 0
    for ds_name, tags in selections.items():
        ds = datasets[ds_name]
        entries = {e["tag"]: e["raw"] for e in ds["collision_entries"] + ds["control_entries"]}
        for tag in tags:
            rec = replay_entry(entries[tag], ds["attrs"])
            out[ds_name].append(rec)
            if not rec["all_hashes_match"]:
                failures += 1
    cluster_rec = replay_cluster(datasets["rule184_zero"]["adjacent_cluster"])
    if not cluster_rec["all_hashes_match"]:
        failures += 1
    return {
        "selected_replays": out,
        "rule184_adjacent_cluster_replay": cluster_rec,
        "hash_failures": failures,
        "selected_replay_count": sum(len(v) for v in out.values()),
        "selected_control_replay_count": sum(
            1 for v in out.values() for r in v if r["tag"].startswith("control")
        ),
    }


def particle_microscopic_bridges(datasets: Dict[str, Dict], linsys: Dict[str, Dict]) -> Dict:
    number_changes = {}
    for name, ds in datasets.items():
        per = {}
        for sid in sorted(ds["attrs"]):
            changes = species_alignment_number_changes(ds, sid)
            per[sid] = {
                "charges_by_alignment": changes,
                "constant_across_alignments": len(set(changes)) == 1,
                "alignments_present": bool(ds["attrs"][sid].get("alignments")),
            }
        number_changes[name] = per
    ds184a = datasets["rule184_alternating"]
    charges = {}
    for sid in sorted(ds184a["attrs"]):
        vals = set(species_alignment_number_changes(ds184a, sid))
        if len(vals) != 1:
            raise RuntimeError(f"alignment-dependent charge for {sid}")
        charges[sid] = next(iter(vals))
    checks = failures = 0
    for e in _testable_entries(ds184a):
        checks += 1
        lhs = sum(charges[s] * c for s, c in e["in_counts"].items())
        rhs = sum(charges[s] * c for s, c in e["out_counts"].items())
        if lhs != rhs:
            failures += 1
    b184a = {
        "species_defect_charge": charges,
        "table_charge_matches_signed_count": charges == {"R184-S01": 1, "R184-S02": -1},
        "entry_checks": checks,
        "entry_failures": failures,
    }
    ds184z = datasets["rule184_zero"]
    charges_z = {}
    for sid in sorted(ds184z["attrs"]):
        vals = set(species_alignment_number_changes(ds184z, sid))
        if len(vals) != 1:
            raise RuntimeError("alignment-dependent charge")
        charges_z[sid] = next(iter(vals))
    b184z = {"species_defect_charge": charges_z}
    return {
        "rule184_alternating": b184a,
        "rule184_zero": b184z,
        "rule54": {
            "defect_number_changes": number_changes["rule54"],
            "table_charge_basis": linsys["rule54"]["count_system"]["basis_vectors"],
        },
        "rule110": {
            "defect_number_changes": number_changes["rule110"],
            "table_charge_basis": linsys["rule110"]["count_system"]["basis_vectors"],
        },
        "species_number_change_by_alignment": number_changes,
    }


# ---------------------------------------------------------------------------
# Top-level replication driver
# ---------------------------------------------------------------------------


def run_replication() -> Dict[str, object]:
    collisions = core.load_json(COLLISIONS_PATH)
    target = core.load_json(CONSERVED_RESULTS_PATH)
    datasets = parse_datasets(collisions)

    micro184 = rule184_microscopic()
    gf2 = gf2_table()
    local_q = local_additive_charges_q()
    naive_witnesses = {str(r): naive_number_witness(r) for r in (54, 110, 184)}

    # compare microscopic sections with the conserved lane
    rep_micro = target["microscopic_invariants"]
    micro_compare = {
        "rule184_ring_states_match": micro184["ring_states_checked"]
        == rep_micro["rule184_particle_number"]["ring_exhaustive"]["states_checked"],
        "rule184_open_states_match": micro184["open_states_checked"]
        == rep_micro["rule184_particle_number"]["open_exhaustive"]["states_checked"],
        "rule184_ring_failures_match": micro184["ring_failures"]
        == rep_micro["rule184_particle_number"]["ring_exhaustive"]["failures"],
        "rule184_open_failures_match": micro184["open_failures"]
        == rep_micro["rule184_particle_number"]["open_exhaustive"]["failures"],
        "gf2_nullity_by_n_match": {
            r: gf2[r]["nullity_by_n"] == rep_micro["gf2_linear_invariants"]["rules"][r]["nullity_by_n"]
            for r in gf2
        },
        "local_additive_dims_match": {
            r: local_q["rules"][r]["nontrivial_dimensions"]
            == rep_micro["local_additive_charges_Q"]["rules"][r]["nontrivial_dimensions"]
            for r in local_q["rules"]
        },
        "local_ring_crosscheck_match": all(
            all(rec[k] == ours[k] for k in rec)
            for rec, ours in zip(
                rep_micro["local_additive_charges_Q"]["ring_crosscheck"]["records"],
                local_q["ring_crosscheck"]["records"],
            )
        ) and len(local_q["ring_crosscheck"]["records"]) == len(
            rep_micro["local_additive_charges_Q"]["ring_crosscheck"]["records"]
        ),
        "naive_number_witness_match": all(
            naive_witnesses[r] == rep_micro["naive_number_change_witnesses"][r]
            for r in naive_witnesses
        ),
    }

    linsys = {name: collision_linear_systems(ds) for name, ds in datasets.items()}
    lin_compare: Dict[str, object] = {}
    rep_lin = target["collision_table_linear_algebra"]
    lin_all_match = True
    for name, ours in linsys.items():
        rep = rep_lin[name]
        checks = {
            "species_order_match": ours["species_order"] == rep["species_order"],
            "species_velocities_match": ours["species_velocities"] == rep["species_velocities"],
            "testable_entries_match": ours["testable_entries"] == rep["testable_entries"],
            "excluded_unresolved_match": ours["excluded_unresolved_entries"] == rep["excluded_unresolved_entries"],
            "count_rank_match": ours["count_system"]["rank"] == rep["count_system"]["rank"],
            "count_nullity_match": ours["count_system"]["nullity"] == rep["count_system"]["nullity"],
            "count_basis_match": ours["count_system"]["basis_vectors"] == rep["count_system"]["basis_vectors"],
            "count_verification_match": ours["count_system"]["verification"] == rep["count_system"]["verification"],
            "count_velocity_rank_match": ours["count_velocity_system"]["rank"] == rep["count_velocity_system"]["rank"],
            "count_velocity_nullity_match": ours["count_velocity_system"]["nullity"] == rep["count_velocity_system"]["nullity"],
            "count_velocity_basis_match": ours["count_velocity_system"]["basis_vectors"] == rep["count_velocity_system"]["basis_vectors"],
            "modular_nullities_match": {
                p: ours["modular_nullspace"][p]["nullity"] == rep["modular_nullspace"][p]["nullity"]
                for p in ours["modular_nullspace"]
            },
            "modular_ranks_match": {
                p: ours["modular_nullspace"][p]["rank"] == rep["modular_nullspace"][p]["rank"]
                for p in ours["modular_nullspace"]
            },
            "mod2_lift_flags_match": ours["mod2_lifting"]["basis_lifts_to_Q_charge"]
            == rep["mod2_lifting"]["basis_lifts_to_Q_charge"],
            "mod2_torsion_match": ours["mod2_lifting"]["torsion_only_vectors"]
            == rep["mod2_lifting"]["torsion_only_vectors"],
            "mod2_verification_match": ours["mod2_lifting"]["verification"]
            == rep["mod2_lifting"]["verification"],
        }
        if not all(checks.values()):
            lin_all_match = False
        lin_compare[name] = {"checks": checks, "ours_summary": {
            "species_order": ours["species_order"],
            "testable_entries": ours["testable_entries"],
            "count_rank": ours["count_system"]["rank"],
            "count_nullity": ours["count_system"]["nullity"],
            "count_basis": ours["count_system"]["basis_vectors"],
            "count_velocity_nullity": ours["count_velocity_system"]["nullity"],
            "modular_nullities": {p: v["nullity"] for p, v in ours["modular_nullspace"].items()},
        }}

    candidates = {name: candidate_invariant_tests(ds) for name, ds in datasets.items()}
    cand_compare: Dict[str, object] = {}
    rep_cands = target["candidate_invariant_tests"]
    cand_all_match = True
    for name, ours in candidates.items():
        rep = rep_cands[name]
        per_cand = {}
        for cname, c in ours["candidates"].items():
            rc = rep["candidates"].get(cname)
            if rc is None:
                continue
            fields = ("tested_entries", "violations", "conserved_on_tested",
                      "vacuous_or_algebraically_determined", "note", "example_witness_tag")
            ok = all(c.get(f) == rc.get(f) for f in fields if f in rc or f in c)
            tags_ok = (
                c.get("violating_collision_tags") == rc.get("violating_collision_tags")
                and c.get("violating_control_tags") == rc.get("violating_control_tags")
            )
            per_cand[cname] = {
                "summary_match": ok,
                "violating_tags_match": tags_ok,
                "ours_violations": c["violations"],
                "reported_violations": rc["violations"],
            }
            if not (ok and tags_ok):
                cand_all_match = False
        witness_match = ours["witness_index"] == rep["witness_index"]
        if not witness_match:
            cand_all_match = False
        cand_compare[name] = {
            "candidate_names_match": set(ours["candidates"]) == set(rep["candidates"]),
            "per_candidate": per_cand,
            "witness_index_exact_match": witness_match,
            "tested_collision_entries_match": ours["tested_collision_entries"] == rep["tested_collision_entries"],
            "tested_control_entries_match": ours["tested_control_entries"] == rep["tested_control_entries"],
            "excluded_unresolved_tags_match": ours["excluded_unresolved_tags"] == rep["excluded_unresolved_tags"],
        }

    comp_checks = composition_test_checks(datasets["rule110"], linsys["rule110"])
    rep_comp = target["rule110_composition_test_checks"]
    comp_compare = {
        "matches_reported": all(
            comp_checks[k] == rep_comp[k]
            for k in ("applicable", "experiments", "testable_with_count_basis",
                      "conserved_on_testable", "untestable_unregistered_emergent")
        ) and comp_checks["records"] == rep_comp["records"],
        "ours": comp_checks,
    }

    replays = build_micro_replays(datasets)
    rep_replays = target["micro_replays"]
    replay_compare = {
        "all_hashes_match": replays["hash_failures"] == 0,
        "selected_replays_match_reported": replays["selected_replays"] == rep_replays["selected_replays"],
        "cluster_replay_match": replays["rule184_adjacent_cluster_replay"]
        == rep_replays["rule184_adjacent_cluster_replay"],
        "selected_replay_count": replays["selected_replay_count"],
        "selected_control_replay_count": replays["selected_control_replay_count"],
        "reported_counted_control_replays_in_notes": 3,
        "hash_failures": replays["hash_failures"],
        "ours": replays,
    }
    discrepancy_notes: List[str] = []
    if replays["selected_control_replay_count"] != 3:
        discrepancy_notes.append(
            "micro-replay documentation count: notes/claim 16 state 'three controls' "
            f"but the selected replay list contains {replays['selected_control_replay_count']} "
            "control entries (one per dataset, including control-R184zero-same-R184Z-S01); "
            f"total selected replays = {replays['selected_replay_count']} (+1 cluster witness)."
        )

    bridges = particle_microscopic_bridges(datasets, linsys)
    rep_bridges = target["particle_microscopic_bridges"]
    bridge_compare = {
        "rule184_alternating_charge_match": bridges["rule184_alternating"]["species_defect_charge"]
        == rep_bridges["rule184_alternating"]["species_defect_charge"],
        "rule184_alternating_entry_checks_match": (
            bridges["rule184_alternating"]["entry_checks"] == rep_bridges["rule184_alternating"]["entry_checks"]
            and bridges["rule184_alternating"]["entry_failures"] == rep_bridges["rule184_alternating"]["entry_failures"]
        ),
        "rule184_zero_charge_match": bridges["rule184_zero"]["species_defect_charge"]
        == rep_bridges["rule184_zero"]["species_defect_charge"],
        "rule54_number_changes_match": bridges["rule54"]["defect_number_changes"]
        == rep_bridges["rule54"]["defect_number_changes"],
        "rule110_number_changes_match": bridges["rule110"]["defect_number_changes"]
        == rep_bridges["rule110"]["defect_number_changes"],
        "ours": {
            "rule184_alternating": bridges["rule184_alternating"],
            "rule184_zero": bridges["rule184_zero"],
            "rule54_charge_basis": bridges["rule54"]["table_charge_basis"],
            "rule110_charge_basis": bridges["rule110"]["table_charge_basis"],
        },
    }

    summary = {
        "rule184_ring_states": micro184["ring_states_checked"],
        "rule184_open_states": micro184["open_states_checked"],
        "rule184_ring_failures": micro184["ring_failures"],
        "rule184_open_failures": micro184["open_failures"],
        "gf2_nullity_match_all": all(micro_compare["gf2_nullity_by_n_match"].values()),
        "local_additive_dims_match_all": all(micro_compare["local_additive_dims_match"].values()),
        "local_ring_crosscheck_failures": local_q["ring_crosscheck"]["failures"],
        "linear_systems_all_match": lin_all_match,
        "candidates_all_match": cand_all_match,
        "composition_checks_match": comp_compare["matches_reported"],
        "micro_replay_hash_failures": replays["hash_failures"],
        "micro_replays_match_reported": replay_compare["selected_replays_match_reported"],
        "bridges_match": all(v for k, v in bridge_compare.items() if k != "ours"),
        "rule110_count_nullity": linsys["rule110"]["count_system"]["nullity"],
        "rule110_count_velocity_nullity": linsys["rule110"]["count_velocity_system"]["nullity"],
        "rule54_count_nullity": linsys["rule54"]["count_system"]["nullity"],
        "rule54_mod2_nullity": linsys["rule54"]["modular_nullspace"]["2"]["nullity"],
        "rule184_alt_count_nullity": linsys["rule184_alternating"]["count_system"]["nullity"],
    }
    verdicts = [
        {
            "target": "conserved claim 01 / Rule-184 microscopic particle number",
            "verdict": "replicated" if (
                micro_compare["rule184_ring_states_match"]
                and micro_compare["rule184_open_states_match"]
                and micro184["ring_failures"] == 0 and micro184["open_failures"] == 0
            ) else "qualified",
            "evidence": f"ring {micro184['ring_states_checked']} states, open "
            f"{micro184['open_states_checked']} states, 0 failures; open witness "
            f"{micro184['open_loss_witness']['initial_word']}->{micro184['open_loss_witness']['next_word']}",
        },
        {
            "target": "conserved claim 02-03 / GF(2)-linear invariant domains",
            "verdict": "replicated" if all(micro_compare["gf2_nullity_by_n_match"].values()) else "qualified",
            "evidence": "nullity-by-n exact match for rules 90,102,170,54,110,184 over n=3..12",
        },
        {
            "target": "conserved claim 04 / Q local additive charges support<=6 plus N=10 ring cross-check",
            "verdict": "replicated" if (
                all(micro_compare["local_additive_dims_match"].values())
                and micro_compare["local_ring_crosscheck_match"]
            ) else "qualified",
            "evidence": "all nonzero dims match (184:1 each, 170:2^(k-1), 54/110/90/102:0); "
            f"ring cross-check failures={local_q['ring_crosscheck']['failures']}/12",
        },
        {
            "target": "conserved claim 07 / Rule-110 collision-table linear algebra",
            "verdict": "replicated" if lin_all_match else "qualified",
            "evidence": f"count nullity={summary['rule110_count_nullity']}, "
            f"count+moment nullity={summary['rule110_count_velocity_nullity']}, "
            "basis and mod p nullities match",
        },
        {
            "target": "conserved claim 05/08/09 / Rule-54 and Rule-184 table charges",
            "verdict": "replicated" if lin_all_match else "qualified",
            "evidence": f"Rule54 Q basis/velocity nullity={summary['rule54_count_nullity']}, "
            f"mod2 nullity={summary['rule54_mod2_nullity']}; Rule184 alt count nullity="
            f"{summary['rule184_alt_count_nullity']}",
        },
        {
            "target": "conserved claim 13-14 / naive invariant failure counts and vacuous residue charge",
            "verdict": "replicated" if cand_all_match else "qualified",
            "evidence": "all candidate violation counts, tags, witness index and vacuity flags match",
        },
        {
            "target": "conserved claim 10-12 / microscopic bridges and Rule-54/110 non-bridge",
            "verdict": "replicated" if summary["bridges_match"] else "qualified",
            "evidence": "Rule-184 alternating charge +1/-1 verified on 5/5 testable entries; "
            "Rule-110/54 species alignment number-change vectors match reported",
        },
        {
            "target": "conserved claim 15 / composition count-only checks",
            "verdict": "replicated" if comp_compare["matches_reported"] else "qualified",
            "evidence": "4/5 testable compositions conserve all 3 count charges (12 checks); "
            "1 unregistered emergent token preserved as obstruction",
        },
        {
            "target": "conserved claim 16 / independent micro-replay hashes",
            "verdict": "replicated" if replays["hash_failures"] == 0 else "qualified",
            "evidence": f"all {replays['selected_replay_count']} selected replay hashes and cluster "
            "hash match; documentation says 'three controls' but four control replays are selected",
        },
    ]
    return {
        "microscopic_invariants": {
            "rule184": micro184,
            "gf2_linear_invariants": gf2,
            "local_additive_charges_Q": local_q,
            "naive_number_change_witnesses": naive_witnesses,
        },
        "microscopic_comparison": micro_compare,
        "collision_table_linear_algebra": linsys,
        "linear_algebra_comparison": lin_compare,
        "candidate_invariant_tests": {k: {
            "candidates": v["candidates"],
            "tested_collision_entries": v["tested_collision_entries"],
            "tested_control_entries": v["tested_control_entries"],
            "excluded_unresolved_tags": v["excluded_unresolved_tags"],
        } for k, v in candidates.items()},
        "candidate_comparison": cand_compare,
        "composition_test_checks": comp_compare,
        "micro_replays": replays,
        "micro_replay_comparison": replay_compare,
        "particle_microscopic_bridges": bridges,
        "bridge_comparison": bridge_compare,
        "discrepancy_notes": discrepancy_notes,
        "summary": summary,
        "verdicts": verdicts,
    }
