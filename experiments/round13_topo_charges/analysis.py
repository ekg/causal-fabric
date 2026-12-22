"""Lane-specific analysis for Round-13 A5 (topo-charges).

Parses committed Round-11 collision/conservation tables as data (no cross-lane
code import), re-derives the table charge systems independently, compares them
with the phase-displacement charge and with exact microscopic additive/linear
searches, and records the Sausedo-Solorio 2010 full-text access attempt.
"""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]
COLLISIONS_REL = "experiments/round11_collisions/data/results.json"
CONSERVED_REL = "experiments/round11_conserved/data/results.json"


def input_provenance() -> Dict:
    paths = {
        "round11_collisions_results": COLLISIONS_REL,
        "round11_conserved_results": CONSERVED_REL,
        "round13_brief": "ROUND13_BRIEF.md",
        "round11_brief": "ROUND11_BRIEF.md",
    }
    out = {}
    for name, rel in paths.items():
        p = ROOT / rel
        out[name] = {"path": rel, "sha256": core.sha256_file(p)}
    return out


def load_inputs() -> Tuple[Dict, Dict]:
    with open(ROOT / COLLISIONS_REL, "r", encoding="utf-8") as f:
        collisions = json.load(f)
    with open(ROOT / CONSERVED_REL, "r", encoding="utf-8") as f:
        conserved = json.load(f)
    return collisions, conserved


def _dataset_entry_sources(collisions: Dict) -> Dict[str, List[Dict]]:
    out = {}
    r110 = collisions["rule110"]
    out["rule110"] = [
        e
        for e in r110["collision_table"]["entries"]
        if e.get("outcome_kind") in ("annihilation", "emergent_resolved")
    ] + list(r110.get("negative_controls", []))
    r54 = collisions["rule54"]
    out["rule54"] = [
        e
        for e in r54["collision_table"]["entries"]
        if e.get("outcome_kind") in ("annihilation", "emergent_resolved")
    ] + list(r54.get("negative_controls", []))
    r184a = collisions["rule184"]["alternating_background"]
    out["rule184_alternating"] = [
        e
        for e in r184a["collision_table"]["entries"]
        if e.get("outcome_kind") in ("annihilation", "emergent_resolved")
    ] + list(r184a.get("negative_controls", []))
    r184z = collisions["rule184"]["zero_background"]
    out["rule184_zero"] = list(r184z.get("negative_controls", []))
    return out


def _species_attrs(collisions: Dict) -> Dict[str, Dict[str, Dict]]:
    sd = collisions["species_discovery"]
    out = {}
    out["rule110"] = {}
    for sp in sd["rule110"]["species"]:
        out["rule110"][sp["species_id"]] = sp
    for sp in collisions["rule110"]["collision_table"]["emergent_species"]:
        out["rule110"][sp["species_id"]] = sp
    out["rule54"] = {}
    for sp in sd["rule54"]["species"]:
        out["rule54"][sp["species_id"]] = sp
    for sp in collisions["rule54"]["collision_table"]["emergent_species"]:
        out["rule54"][sp["species_id"]] = sp
    out["rule184_alternating"] = {
        sp["species_id"]: sp for sp in sd["rule184_alternating"]["species"]
    }
    out["rule184_zero"] = {
        sp["species_id"]: sp for sp in collisions["rule184"]["zero_background"]["species"]
    }
    return out


def _species_counts(accounting: Dict) -> Tuple[Counter, Counter]:
    inc = accounting["incoming_species_counts"]
    out = accounting["outgoing_species_counts"]
    if isinstance(inc, dict):
        inc_c = Counter({k: int(v) for k, v in inc.items()})
    else:
        inc_c = Counter(inc)
    if isinstance(out, dict):
        out_c = Counter({k: int(v) for k, v in out.items()})
    else:
        out_c = Counter(out)
    return inc_c, out_c


def _entry_charge_row(entry: Dict, species_index: Dict[str, int]) -> List[int]:
    inc, out = _species_counts(entry["accounting"])
    row = [0] * len(species_index)
    for s, c in inc.items():
        row[species_index[s]] += c
    for s, c in out.items():
        row[species_index[s]] -= c
    return row


def _entry_velocity_rows(
    entry: Dict,
    species_index: Dict[str, int],
    velocity: Dict[str, Fraction],
) -> Tuple[List[int], List[int]]:
    inc, out = _species_counts(entry["accounting"])
    count_row = [0] * len(species_index)
    moment_row = [Fraction(0)] * len(species_index)
    for s, c in inc.items():
        i = species_index[s]
        count_row[i] += c
        moment_row[i] += Fraction(c) * velocity[s]
    for s, c in out.items():
        i = species_index[s]
        count_row[i] -= c
        moment_row[i] -= Fraction(c) * velocity[s]
    den = 1
    for x in moment_row:
        den = lcm(den, x.denominator)
    moment_int = [int(x * den) for x in moment_row]
    return count_row, moment_int


def _rank_q(rows: Sequence[Sequence]) -> int:
    if not rows:
        return 0
    m = len(rows[0])
    _, pivots = core.rref_q(rows, m)
    return len(pivots)


def _vector_in_nullspace_q(vec: Sequence[int], rows: Sequence[Sequence[int]]) -> bool:
    return all(sum(int(vec[j]) * int(row[j]) for j in range(len(vec))) == 0 for row in rows)


def _matrix_rank_mod(rows: Sequence[Sequence[int]], m: int, p: int) -> int:
    return core.nullspace_mod_prime(rows, m, p)["rank"]


def analyze_table_dataset(
    key: str,
    entries: Sequence[Dict],
    attrs: Dict[str, Dict],
    background: Dict,
    round11_linear: Dict,
) -> Dict:
    """Build the exact species count/moment systems and test candidate charges."""
    # Species order is derived from the testable entries themselves so it
    # always matches the Round-11 table species set (wide excluded species such
    # as R110-S02 are not in the table).
    species_set = set()
    for e in entries:
        inc, out = _species_counts(e["accounting"])
        species_set.update(inc)
        species_set.update(out)
    species = sorted(species_set)
    missing = [s for s in species if s not in attrs]
    if missing:
        raise RuntimeError(f"missing species attributes for {key}: {missing}")
    index = {s: i for i, s in enumerate(species)}
    m = len(species)
    rows = [_entry_charge_row(e, index) for e in entries]
    # Velocity map from species records (exact rational e/q).
    velocity = {s: Fraction(int(attrs[s]["e"]), int(attrs[s]["q"])) for s in species}
    moment_rows = []
    for e in entries:
        cr, mr = _entry_velocity_rows(e, index, velocity)
        moment_rows.append(cr)
        moment_rows.append(mr)
    basis_q, _ = core.rref_nullspace_q(rows, m)
    basis_int = [core.primitive_integer_vector(v) for v in basis_q]
    nullity_q = len(basis_int)
    rank_q = m - nullity_q
    rank_cm = _rank_q(moment_rows)
    nullity_cm = m - rank_cm

    # Verify all entries satisfy every Q basis vector.
    verify_checks = 0
    verify_failures = 0
    for row in rows:
        for vec in basis_int:
            verify_checks += 1
            if sum(row[i] * vec[i] for i in range(m)) != 0:
                verify_failures += 1

    # Compare with Round-11 conserved basis (data-only, mapped to our species order).
    r11_order = list(round11_linear["species_order"])
    mapped = []
    for vec in round11_linear["count_system"]["basis_vectors"]:
        if len(vec) != len(r11_order):
            raise ValueError("Round-11 basis dimension mismatch")
        by_species = {s: int(vec[r11_order.index(s)]) for s in r11_order}
        mapped.append([by_species[s] for s in species])
    r11_checks = 0
    r11_failures = 0
    for vec in mapped:
        for row in rows:
            r11_checks += 1
            if sum(row[i] * vec[i] for i in range(m)) != 0:
                r11_failures += 1
    # Compare our primitive basis vector space with Round-11 basis over Q.
    same_span = (
        len(mapped) == len(basis_int)
        and r11_failures == 0
        and all(_vector_in_nullspace_q(v, rows) for v in basis_int)
    )

    mod = {}
    for p in (2, 3, 5, 7):
        res = core.nullspace_mod_prime(rows, m, p)
        mod[str(p)] = {"rank": res["rank"], "nullity": res["nullity"], "basis": res["basis"]}

    # Candidate species attribute charges.
    widths = [int(attrs[s]["defect_width"]) for s in species]
    p_bg = int(background["p"])
    width_mod_p = [w % p_bg for w in widths]
    width_failures = []
    for idx, row in enumerate(rows):
        if sum(row[i] * width_mod_p[i] for i in range(m)) % p_bg != 0:
            width_failures.append(entries[idx].get("tag", f"entry-{idx}"))
    width_candidate = {
        "attribute": "defect_width mod p",
        "p": p_bg,
        "weights": width_mod_p,
        "tested_entries": len(rows),
        "violations": len(width_failures),
        "conserved": len(width_failures) == 0,
        "first_violating_tags": width_failures[:5],
    }

    # Ether residue / generalized phase-lock audit from phase-group structure.
    cycle_words = list(background["words"])
    L_bg = int(background["L"])
    phase_group = core.spatiotemporal_phase_group(cycle_words, p_bg, L_bg)
    H = phase_group["symmetry_subgroup_H"]
    species_audit = {}
    phase_lock_all = True
    for s in species:
        q = int(attrs[s]["q"])
        e = int(attrs[s]["e"])
        locked = core.generalized_phase_lock(q, e, H, p_bg, L_bg)
        pure_shift_s = background.get("shift_s")
        residue = None
        if background.get("pure_shift") and pure_shift_s is not None:
            residue = (e - int(pure_shift_s) * q) % p_bg
        species_audit[s] = {
            "q": q,
            "e": e,
            "velocity_num_den": [q, e],
            "defect_width": int(attrs[s]["defect_width"]),
            "generalized_phase_locked": locked,
            "ether_residue_mod_p": residue,
        }
        if not locked:
            phase_lock_all = False
    residue_vacuous = background.get("pure_shift") and all(
        v["ether_residue_mod_p"] == 0 for v in species_audit.values()
    )

    # Alignment-template defect number changes (microscopic particle-number view).
    bg_word0 = cycle_words[0]
    alignment_changes = {}
    for s in species:
        sp = attrs[s]
        shapes = sp.get("shapes") or []
        aligns = sp.get("alignments") or []
        changes = []
        for al in aligns:
            ph = int(al["phase"])
            ar = int(al["anchor_residue"])
            shape = shapes[ph]
            delta = sum(1 if bg_word0[(ar + off) % p_bg] == "0" else -1 for off in shape)
            changes.append(delta)
        alignment_changes[s] = {
            "alignment_count": len(aligns),
            "changes_by_alignment": changes,
            "distinct_change_values": sorted(set(changes)),
            "constant_across_alignments": (len(set(changes)) == 1) if changes else None,
        }

    constant_all = all(
        v["constant_across_alignments"] is True for v in alignment_changes.values()
    )
    if constant_all:
        template_charge = {
            s: alignment_changes[s]["changes_by_alignment"][0] for s in species
        }
    else:
        template_charge = None
    template_charge_test = {
        "well_defined_constant_per_species": constant_all,
        "weights": template_charge,
        "tested_entries": 0,
        "violations": 0,
        "conserved": None,
    }
    if template_charge is not None:
        viol = 0
        for row in rows:
            if sum(row[i] * template_charge[species[i]] for i in range(m)) != 0:
                viol += 1
        template_charge_test.update(
            {"tested_entries": len(rows), "violations": viol, "conserved": viol == 0}
        )

    # Topological charge of localized species: finite support means both
    # asymptotes are the same phase, hence Q = 0 identically.
    topological_species = {
        "topological_charge_vector": [0] * m,
        "rationale": (
            "Every Table species is a finite-support rigid defect on the declared "
            "background; its left and right asymptotic domains are the same vacuum "
            "phase, so Q = phi_right - phi_left = 0 mod p. The topological charge is "
            "an interface/morphism charge, not a localized-particle charge."
        ),
        "nonzero_species_charge_exists": False,
    }

    return {
        "dataset": key,
        "entries": len(entries),
        "species_order": species,
        "species_count": m,
        "count_system": {
            "rank": rank_q,
            "nullity": nullity_q,
            "basis_vectors": basis_int,
            "verification_checks": verify_checks,
            "verification_failures": verify_failures,
            "round11_basis_mapped": mapped,
            "round11_basis_checks": r11_checks,
            "round11_basis_failures": r11_failures,
            "spans_match_round11_q": same_span,
            "round11_recorded_nullity": round11_linear["count_system"]["nullity"],
        },
        "count_velocity_system": {
            "rank": rank_cm,
            "nullity": nullity_cm,
            "round11_recorded_nullity": round11_linear["count_velocity_system"]["nullity"],
        },
        "modular_nullspaces": mod,
        "background": {
            "p": p_bg,
            "L": L_bg,
            "pure_shift": background.get("pure_shift"),
            "shift_s": background.get("shift_s"),
            "phase_group": phase_group,
        },
        "species_phase_lock_audit": species_audit,
        "all_species_generalized_phase_locked": phase_lock_all,
        "ether_residue_sum_vacuous": residue_vacuous,
        "alignment_template_defect_changes": alignment_changes,
        "alignment_template_charge_test": template_charge_test,
        "width_mod_p_candidate": width_candidate,
        "topological_species_charge": topological_species,
    }


def table_charge_comparison(collisions: Dict, conserved: Dict) -> Dict:
    entries_map = _dataset_entry_sources(collisions)
    attrs_map = _species_attrs(collisions)
    # Background records taken from the first resolved/control entry of each dataset.
    backgrounds = {}
    for key, entries in entries_map.items():
        backgrounds[key] = entries[0]["background"]
    datasets = {}
    for key in ("rule110", "rule54", "rule184_alternating", "rule184_zero"):
        datasets[key] = analyze_table_dataset(
            key,
            entries_map[key],
            attrs_map[key],
            backgrounds[key],
            conserved["collision_table_linear_algebra"][key],
        )

    # Exact mod-14 module check for Rule-110: compare solution module size with
    # the Z_14 span of the integer rational basis vectors.
    r110 = datasets["rule110"]
    m = r110["species_count"]
    basis = r110["count_system"]["basis_vectors"]
    rank2 = _matrix_rank_mod(basis, m, 2) if basis else 0
    rank7 = _matrix_rank_mod(basis, m, 7) if basis else 0
    nullity2 = r110["modular_nullspaces"]["2"]["nullity"]
    nullity7 = r110["modular_nullspaces"]["7"]["nullity"]
    solution_size = (2 ** nullity2) * (7 ** nullity7)
    span_size = (2 ** rank2) * (7 ** rank7)
    r110_mod14 = {
        "p": 14,
        "crt_factors": [2, 7],
        "nullity_mod2": nullity2,
        "nullity_mod7": nullity7,
        "solution_module_size": solution_size,
        "integer_basis_rank_mod2": rank2,
        "integer_basis_rank_mod7": rank7,
        "span_module_size_mod14": span_size,
        "mod14_solution_module_equals_reduced_rational_basis_span": (
            solution_size == span_size
        ),
        "conclusion": (
            "Every Z_14 species-count table charge is a Z_14 linear combination of "
            "the three rational count-only charges; there is no extra mod-14 "
            "topological/table charge beyond them."
        ),
    }

    # Rule-54 modulus 4: brute-force solution set and comparison to Q basis span.
    r54 = datasets["rule54"]
    m54 = r54["species_count"]
    rows54 = [_entry_charge_row(e, {s: i for i, s in enumerate(r54["species_order"])})
              for e in entries_map["rule54"]]
    brute54 = core.solution_count_mod_composite(rows54, m54, 4)
    # Z_4 span of the integer basis vectors.
    span54 = set()
    for coeffs in _product_range(4, len(r54["count_system"]["basis_vectors"])):
        vec = tuple(
            sum(coeffs[j] * r54["count_system"]["basis_vectors"][j][i]
                for j in range(len(coeffs))) % 4
            for i in range(m54)
        )
        span54.add(vec)
    r54_mod4 = {
        "p": 4,
        "solution_count": brute54["solution_count"],
        "solutions": brute54["solutions"],
        "integer_q_basis_span_mod4_size": len(span54),
        "all_solutions_in_q_basis_span_mod4": all(
            tuple(sol) in span54 for sol in brute54["solutions"]
        ),
    }

    # Rule-184 alternating mod-2 charge comparison.
    r184 = datasets["rule184_alternating"]
    r184_mod2 = {
        "p": 2,
        "nullity_mod2": r184["modular_nullspaces"]["2"]["nullity"],
        "basis_mod2": r184["modular_nullspaces"]["2"]["basis"],
        "rational_basis_mod2": [
            [int(x) % 2 for x in v] for v in r184["count_system"]["basis_vectors"]
        ],
        "rational_basis_span_equals_mod2_solution_set": (
            r184["modular_nullspaces"]["2"]["nullity"]
            == _matrix_rank_mod(r184["count_system"]["basis_vectors"], r184["species_count"], 2)
        ),
    }

    return {
        "datasets": datasets,
        "rule110_mod14_charge_module": r110_mod14,
        "rule54_mod4_charge_module": r54_mod4,
        "rule184_alternating_mod2_charge_module": r184_mod2,
    }


def _product_range(modulus: int, count: int):
    if count == 0:
        yield ()
        return
    from itertools import product

    for tup in product(range(modulus), repeat=count):
        yield tup


def microscopic_searches() -> Dict:
    rules = [184, 54, 110]
    gf2 = {}
    for rule in rules:
        per_n = {}
        for n in range(3, 13):
            r = core.linear_invariants_gf2(rule, n)
            per_n[str(n)] = {
                "nullity": r["linear_invariant_nullity"],
                "rank": r["difference_span_rank"],
                "states": r["states_enumerated"],
            }
        gf2[str(rule)] = {
            "n_min": 3,
            "n_max": 12,
            "by_n": per_n,
            "nullity_sequence": [per_n[str(n)]["nullity"] for n in range(3, 13)],
        }

    cob = {}
    for rule in rules:
        per_k = {}
        for k in range(1, 7):
            r = core.local_additive_charge_coboundary(rule, k)
            per_k[str(k)] = {
                "equations": r["equations"],
                "unknowns": r["unknowns"],
                "phi_space_dimension": r["phi_space_dimension"],
                "trivial_dimension": r["trivial_dimension"],
                "nontrivial_dimension": r["nontrivial_dimension"],
                "nontrivial_basis": r["nontrivial_basis"],
            }
        cob[str(rule)] = {
            "support_k_min": 1,
            "support_k_max": 6,
            "by_k": per_k,
            "nontrivial_dimensions": [per_k[str(k)]["nontrivial_dimension"] for k in range(1, 7)],
        }

    ring_cross = {}
    for rule in rules:
        rows = []
        for n in (8,):
            for k in (1, 2, 3):
                c = core.local_additive_charge_coboundary(rule, k)["nontrivial_dimension"]
                r = core.local_additive_charge_ring(rule, n, k)
                rows.append(
                    {
                        "n": n,
                        "k": k,
                        "coboundary_nontrivial_dimension": c,
                        "ring_nontrivial_dimension": r["nontrivial_dimension"],
                        "match": c == r["nontrivial_dimension"],
                    }
                )
        ring_cross[str(rule)] = {
            "n": 8,
            "k_values": [1, 2, 3],
            "checks": len(rows),
            "failures": sum(1 for x in rows if not x["match"]),
            "rows": rows,
        }

    transfer = {}
    for rule in rules:
        entries = []
        for k in (1, 2, 3):
            cob_res = core.local_additive_charge_coboundary(rule, k)
            if cob_res["nontrivial_basis"]:
                candidate = cob_res["nontrivial_basis"][0]
                kind = "nontrivial_basis_density"
            else:
                candidate = [0] * (1 << k)
                candidate[-1] = 1
                kind = "negative_candidate_last_site_density"
            chk = core.de_bruijn_transfer_potential(rule, k, candidate)
            entries.append(
                {
                    "k": k,
                    "candidate_kind": kind,
                    "candidate_phi": candidate,
                    "consistent": chk["consistent"],
                    "edge_checks": chk["edge_checks"],
                    "gradient_failures": chk["gradient_failures"],
                }
            )
        transfer[str(rule)] = entries

    rule184 = core.rule184_particle_number_checks(1, 12)
    return {
        "rules": rules,
        "gf2_linear_invariants": gf2,
        "q_coboundary_additive_charges": cob,
        "direct_ring_crosscheck": ring_cross,
        "de_bruijn_transfer_graph_certificates": transfer,
        "rule184_particle_number": rule184,
    }


def sausedo_solorio_access_record() -> Dict:
    """Record of the exact full-text access attempt for Sausedo-Solorio 2010."""
    return {
        "reference": {
            "citation": (
                "J. M. Sausedo-Solorio, Conservation Features in Binary Collisions "
                "for Rule 110 Cellular Automaton, Int. J. Mod. Phys. C 21(7):931-942 (2010)"
            ),
            "doi": "10.1142/S0129183110015579",
            "prior_lane_status": "R11-S10 abstract/metadata only (sources/round11_sources.md)",
        },
        "reading_status": "abstract_only_full_text_paywalled_not_obtained",
        "attempts": [
            {
                "endpoint": "https://api.crossref.org/works/10.1142/S0129183110015579",
                "outcome": "metadata + Crossref abstract returned; abstract reports per-glider value and binary-collision sum equation; no full text",
            },
            {
                "endpoint": "https://doi.org/10.1142/S0129183110015579",
                "outcome": "HTTP 302 redirect to worldscientific.com/doi/abs/...",
            },
            {
                "endpoint": "https://www.worldscientific.com/doi/abs/10.1142/S0129183110015579",
                "outcome": "blocked by Cloudflare challenge page ('Just a moment...'); no article text",
            },
            {
                "endpoint": "https://api.unpaywall.org/v2/10.1142/S0129183110015579",
                "outcome": "is_oa=false, oa_status=closed, no OA locations",
            },
            {
                "endpoint": "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1142/S0129183110015579",
                "outcome": "openAccessPdf status=CLOSED, abstract elided by publisher",
            },
            {
                "endpoint": "http://export.arxiv.org/api/query?search_query=ti:%22Conservation%20Features%20in%20Binary%20Collisions%22",
                "outcome": "0 arXiv entries found",
            },
        ],
        "abstract_statements_preserved": (
            "A specific value is associated with each glider and an algebraic equation "
            "for binary collisions states that the sum of the colliding gliders' values "
            "equals the sum of the product gliders' values, allowing filtering of "
            "possible products without time evolution (analogy to energy conservation)."
        ),
        "exact_limitation": (
            "Full text was not obtained, so the exact per-glider values, the exact "
            "collision equation, the phase/separation coverage, and whether the equation "
            "is proved or empirically fitted remain unverified. No agreement or "
            "disagreement between the Round-13 computed charges and the Sausedo-Solorio "
            "values is claimed."
        ),
        "comparison_to_computed_charges": (
            "Round-13 computed objects on the resolved Round-11 Rule-110 table: a "
            "3-dimensional rational count-only charge space (count+moment nullity 0), "
            "no nonzero microscopic Q/GF(2) additive invariant in declared caps, and a "
            "separate interface phase-displacement charge Q in Z_14 (zero on localized "
            "gliders). Without the paper's values/equation, no exact mapping or "
            "counterexample to R11-S10 can be certified."
        ),
    }


def bridge_and_obstruction_summary(table_comparison: Dict, micro: Dict) -> Dict:
    """Explicit Rule-184 bridges and Rule-54/110 obstructions."""
    r184 = table_comparison["datasets"]["rule184_alternating"]
    r184z = table_comparison["datasets"]["rule184_zero"]
    r110 = table_comparison["datasets"]["rule110"]
    r54 = table_comparison["datasets"]["rule54"]

    rule184_bridge = {
        "microscopic_invariant": (
            "P(x)=sum_i x_i on a ring is conserved for Rule 184 "
            "(local identity f_184(l,c,h)-c = l-l*c+c*h-c; exhaustive ring checks "
            "n=1..12, 8190 states, 0 failures)."
        ),
        "alternating_background_table_charge": r184["alignment_template_charge_test"],
        "alternating_bridge_checks": r184["alignment_template_charge_test"]["tested_entries"],
        "alternating_bridge_failures": r184["alignment_template_charge_test"]["violations"],
        "zero_background_table_charge": r184z["alignment_template_charge_test"],
        "bridge_holds": (
            r184["alignment_template_charge_test"]["conserved"] is True
            and r184z["alignment_template_charge_test"]["conserved"] is True
        ),
        "not_the_topological_phase_charge": (
            "Q in Z_2 for Rule-184 phase interfaces is a different invariant: it is "
            "zero for localized same-phase particles and its interface sum is 0 mod 2 "
            "by telescoping; the table signed charge [1,-1] is the microscopic "
            "particle-number defect, proved only via P conservation."
        ),
    }

    rule110_obstruction = {
        "table_charge_system": {
            "rank": r110["count_system"]["rank"],
            "nullity": r110["count_system"]["nullity"],
            "basis_vectors": r110["count_system"]["basis_vectors"],
            "count_velocity_nullity": r110["count_velocity_system"]["nullity"],
        },
        "microscopic_invariants_in_caps": {
            "gf2_linear_nullity_sequence_n3_to_12": micro["gf2_linear_invariants"]["110"]["nullity_sequence"],
            "q_additive_nontrivial_dimensions_k1_to_6": micro["q_coboundary_additive_charges"]["110"]["nontrivial_dimensions"],
        },
        "alignment_template_numbers_alignment_dependent": {
            s: v["distinct_change_values"]
            for s, v in r110["alignment_template_defect_changes"].items()
        },
        "total_ones_not_conserved_witness": {
            "n": 4,
            "input": "1000",
            "output": core.int_to_word(core.step_ring_int(1, 110, 4), 4),
        },
        "topological_species_charge": r110["topological_species_charge"],
        "conclusion": (
            "Rule-110 table charges are table-relative exact consequences of the "
            "resolved finite table only: no microscopic additive/linear bridge exists "
            "in the declared caps, and the topological phase-displacement charge q "
            "(nonzero on domain-wall interfaces, as in the ring-1120 witness) is zero "
            "on every localized table species. No conflation is made."
        ),
    }

    rule54_obstruction = {
        "table_charge_system": {
            "rank": r54["count_system"]["rank"],
            "nullity": r54["count_system"]["nullity"],
            "basis_vectors": r54["count_system"]["basis_vectors"],
            "count_velocity_nullity": r54["count_velocity_system"]["nullity"],
        },
        "microscopic_invariants_in_caps": {
            "gf2_linear_nullity_sequence_n3_to_12": micro["gf2_linear_invariants"]["54"]["nullity_sequence"],
            "q_additive_nontrivial_dimensions_k1_to_6": micro["q_coboundary_additive_charges"]["54"]["nontrivial_dimensions"],
        },
        "alignment_template_defect_changes": r54["alignment_template_defect_changes"],
        "total_ones_not_conserved_witness": {
            "n": 4,
            "input": "1000",
            "output": core.int_to_word(core.step_ring_int(1, 54, 4), 4),
        },
        "phase_group_obstruction": {
            "background_is_pure_shift": r54["background"]["pure_shift"],
            "phase_group_order": r54["background"]["phase_group"]["phase_group_order"],
            "phase_group_is_Z_p": r54["background"]["phase_group"]["phase_group_is_Z_p"],
            "generalized_phase_locked_species": [
                s for s, v in r54["species_phase_lock_audit"].items()
                if v["generalized_phase_locked"]
            ],
        },
        "conclusion": (
            "Rule-54 table charge [1,0,1,0] (plus a mod-2 torsion vector) is "
            "table-relative; no microscopic additive/linear bridge exists in caps; the "
            "Round-11 ether is not pure-shift so its phase quotient has order 8 "
            "(Z_4 x Z_2), not Z_4, and the naive mod-4 phase charge is incomplete."
        ),
    }

    return {
        "rule184_bridge_proved": rule184_bridge,
        "rule110_obstruction": rule110_obstruction,
        "rule54_obstruction": rule54_obstruction,
    }


def phase_group_and_gauge_tests() -> Dict:
    """Exact phase-group quotients, gauge invariance and incompatibility witnesses."""
    # Rule-110 primary ether and Rule-184 alternating ether (pure shift).
    r110_w = "00010011011111"
    r110_p, r110_s, r110_L = 14, 10, 7
    r110_group = core.spatiotemporal_phase_group(
        [
            "00010011011111",
            "00110111110001",
            "01111100010011",
            "11000100110111",
            "01001101111100",
            "11011111000100",
            "11110001001101",
        ],
        r110_p,
        r110_L,
    )
    r184_group = core.spatiotemporal_phase_group(["01", "10"], 2, 2)
    # Rule-54 Round-11 ether: non-pure-shift cycle.
    r54_ether_cycle = ["0001", "1011", "0100", "1110"]
    r54_ether_group = core.spatiotemporal_phase_group(r54_ether_cycle, 4, 4)
    # Rule-54 pure-shift background p=4, s=2 (negative wall case).
    r54_pure = core.enumerate_pure_shift_backgrounds(54, 4)[1]
    r54_pure_cycle = []
    cur = core.word_str_to_bits(r54_pure["word"])
    for _ in range(r54_pure["L"]):
        r54_pure_cycle.append(core.bits_to_word_str(cur))
        cur = core.step_word(cur, 54)
    r54_pure_group = core.spatiotemporal_phase_group(
        r54_pure_cycle, r54_pure["p"], r54_pure["L"]
    )
    # Rule-110 additional pure-shift background p=4, s=2 (same rule, different group).
    r110_p4 = core.enumerate_pure_shift_backgrounds(110, 4)[1]
    r110_p4_cycle = []
    cur = core.word_str_to_bits(r110_p4["word"])
    for _ in range(r110_p4["L"]):
        r110_p4_cycle.append(core.bits_to_word_str(cur))
        cur = core.step_word(cur, 110)
    r110_p4_group = core.spatiotemporal_phase_group(
        r110_p4_cycle, r110_p4["p"], r110_p4["L"]
    )

    # Rule-54 ether: (a=1,d=0) is not equivalent to any spatial translate
    # (a=0,d') of temporal phase 0, even though the spatial coordinate d=0 agrees.
    H54 = [tuple(x) for x in r54_ether_group["symmetry_subgroup_H"]]

    def equivalent(a1, d1, a2, d2):
        diff = ((a1 - a2) % 4, (d1 - d2) % 4)
        return diff in H54

    distinct_temporal_phase_witness = {
        "phase_1": {"a": 1, "d": 0, "row_at_t0": "1011"},
        "phase_2": {"a": 0, "d": 0, "row_at_t0": "0001"},
        "same_naive_spatial_offset_mod_p": True,
        "equivalent_under_H": equivalent(1, 0, 0, 0),
        "distinct_from_every_temporal_phase_0_spatial_shift": all(
            not equivalent(1, 0, 0, d) for d in range(4)
        ),
        "implication": (
            "A scalar mod-4 spatial phase difference cannot label Rule-54 ether "
            "phases; the phase group has order 8 (Z_4 x Z_2)."
        ),
    }

    return {
        "rule110_primary_ether_group": r110_group,
        "rule184_alternating_group": r184_group,
        "rule54_round11_ether_group": r54_ether_group,
        "rule54_pure_shift_p4_group": r54_pure_group,
        "rule110_pure_shift_p4_group": r110_p4_group,
        "rule54_ether_distinct_temporal_phase_witness": distinct_temporal_phase_witness,
        "gauge_invariance": {
            "rule110": core.gauge_invariance_checks(14, 10, 7),
            "rule184_alternating": core.gauge_invariance_checks(2, 1, 2),
            "rule54_pure_shift": core.gauge_invariance_checks(
                r54_pure["p"], r54_pure["s_raw"], r54_pure["L"]
            ),
        },
        "noncompatible_endpoints": {
            "rule110_primary": {"background_word": r110_w, "p": 14, "phase_group": "Z_14"},
            "rule110_p4": {"background_word": r110_p4["word"], "p": 4, "phase_group": "Z_4"},
            "rule184_alternating": {"background_word": "01", "p": 2, "phase_group": "Z_2"},
            "rule54_round11_ether": {
                "background_word_cycle": r54_ether_cycle,
                "p": 4,
                "L": 4,
                "phase_group_order": r54_ether_group["phase_group_order"],
                "phase_group_is_Z_p": r54_ether_group["phase_group_is_Z_p"],
            },
            "composition_obstruction": (
                "Charges are elements of the phase-difference group of a declared "
                "background orbit. Morphisms on different orbits (Z_14 vs Z_4 vs "
                "Z_2, or Z_4 vs Z_4 x Z_2) have no common endpoint phase coordinate; "
                "their charges cannot be added, and endpoint compatibility fails. "
                "A separate bridge/interface type with a declared common coordinate "
                "would be required."
            ),
        },
    }
