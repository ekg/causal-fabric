"""Generate exact OCS toy results (deterministic JSON).

Run:
  PYTHONDONTWRITEBYTECODE=1 python3 run_toy.py
Writes data/ocs_exact_results.json next to this file.
"""

import json
import os
from itertools import permutations, product

import ocs_core as O

HERE = os.path.dirname(os.path.abspath(__file__))


def instance_record(family):
    Rab, Rbc, Rca = family
    compatible = O.triangle_compatible(Rab, Rbc, Rca)
    S = O.triangle_global_realization(Rab, Rbc, Rca) if compatible else frozenset()
    return {
        "relations": {"ab": O.rel_name(Rab), "bc": O.rel_name(Rbc), "ca": O.rel_name(Rca)},
        "compatible": compatible,
        "global_realizable": bool(S),
        "num_global_modes": len(S),
        "global_section": [list(t) for t in sorted(S)],
        "single_probe_marginals": O.single_probe_marginals(Rab, Rbc, Rca),
    }


def relabeling_check():
    checked = 0
    violations = 0
    for Rab in O.ALL_RELATIONS:
        for Rbc in O.ALL_RELATIONS:
            for Rca in O.ALL_RELATIONS:
                if not O.triangle_compatible(Rab, Rbc, Rca):
                    continue
                checked += 1
                S = O.triangle_global_realization(Rab, Rbc, Rca)
                base = (bool(S), len(S))
                for perm in permutations(range(3)):
                    A, B, C = O.permute_triangle(Rab, Rbc, Rca, perm)
                    S2 = O.triangle_global_realization(A, B, C)
                    if (bool(S2), len(S2)) != base:
                        violations += 1
    return {
        "compatible_families_checked": checked,
        "permutations_per_family": 6,
        "violations": violations,
    }


def quadruple_extensions(family, R_cd):
    Rab, Rbc, Rca = family
    S = set()
    for a, b, c, d in product((0, 1), repeat=4):
        if (a, b) in Rab and (b, c) in Rbc and (c, a) in Rca and (c, d) in R_cd:
            S.add((a, b, c, d))
    if not S:
        return set()
    proj_ok = (
        {(a, b) for a, b, c, d in S} == Rab
        and {(b, c) for a, b, c, d in S} == Rbc
        and {(c, a) for a, b, c, d in S} == Rca
        and {(c, d) for a, b, c, d in S} == R_cd
    )
    return S if proj_ok else set()


def extension_summary(family):
    Rab, Rbc, Rca = family
    records = []
    compatible_count = global_count = nontrivial_count = 0
    for R_cd in O.ALL_RELATIONS:
        # compatibility on the shared probe c
        if O.pi2(Rbc) != O.pi1(R_cd):
            continue
        compatible_count += 1
        S = quadruple_extensions(family, R_cd)
        if S:
            global_count += 1
        nontrivial = (
            O.pi1(R_cd) == frozenset({0, 1})
            and O.pi2(R_cd) == frozenset({0, 1})
            and R_cd != frozenset(product(O.pi1(R_cd), O.pi2(R_cd)))
        )
        if S and nontrivial:
            nontrivial_count += 1
        records.append({
            "cd_relation": O.rel_name(R_cd),
            "global_realizable": bool(S),
            "num_global_modes": len(S),
            "nontrivial_coupling": nontrivial and bool(S),
        })
    return {
        "family": [O.rel_name(Rab), O.rel_name(Rbc), O.rel_name(Rca)],
        "compatible_extensions": compatible_count,
        "global_extensions": global_count,
        "nontrivial_global_extensions": nontrivial_count,
        "records": records,
    }


def main():
    eq_family = (O.EQ, O.EQ, O.EQ)
    nnn_family = (O.NEQ, O.NEQ, O.NEQ)
    full_family = (O.FULL, O.FULL, O.FULL)
    crystal_family = (O.CRYSTAL_00, O.CRYSTAL_00, O.CRYSTAL_00)
    damaged_nee = (O.NEQ, O.EQ, O.EQ)  # damage ab -> N, others E

    # Cover-relative witness: NNN restricted to path cover {ab, bc}
    S_path = O.path_global_realization(O.NEQ, O.NEQ)

    results = {
        "meta": {
            "title": "Operational Context Sheaf (OCS) round-2 H1 exact toy",
            "program": "Spontaneous Organization Round 2, Program H1",
            "date": "2027-01-01",
            "scope": (
                "Exact finite calibration toy for an independent speculative "
                "foundation (operational-context presheaf / local-to-global "
                "maintenance). No generic-spontaneous-organization, empirical, "
                "physical, quantum or gravitational claim; no priority claim."
            ),
            "arithmetic": "exact rational/integer; GF(2) rank via elimination",
        },
        "instances": {
            "equality_EEE": instance_record(eq_family),
            "anticorrelated_NNN": instance_record(nnn_family),
            "full_FFF": instance_record(full_family),
            "crystal_000": instance_record(crystal_family),
            "damaged_equality_NEE": instance_record(damaged_nee),
        },
        "triangle_enumeration": O.triangle_counts(),
        "path_enumeration": O.path_counts(),
        "cover_relative": {
            "NNN_triangle_global_realizable": bool(O.triangle_global_realization(*nnn_family)),
            "NNN_path_ab_bc_global_realizable": bool(S_path),
            "NNN_path_global_section": [list(t) for t in sorted(S_path)],
            "note": (
                "Same pair behaviors; obstruction exists on the 3-context cycle "
                "and disappears when context ca is not part of the declared cover."
            ),
        },
        "damage": {
            "equality_EEE": O.classify_damage((O.EQ, O.EQ)),
            "anticorrelated_NNN": O.classify_damage((O.NEQ, O.NEQ)),
            "full_FFF": O.classify_damage((O.FULL, O.FULL)),
            "crystal_000": O.classify_damage((O.CRYSTAL_00, O.CRYSTAL_00)),
        },
        "local_indistinguishability": {
            "EEE": O.single_probe_marginals(*eq_family),
            "NNN": O.single_probe_marginals(*nnn_family),
            "NEE": O.single_probe_marginals(*damaged_nee),
            "all_single_probe_marginals_equal": (
                O.single_probe_marginals(*eq_family)
                == O.single_probe_marginals(*nnn_family)
                == O.single_probe_marginals(*damaged_nee)
            ),
        },
        "cohomology_gf2": O.cohomology_table(),
        "sector_summary": O.sector_summary(),
        "relabeling_invariance": relabeling_check(),
        "extension": {
            "equality_plus_cd_NEQ_witness": O.extension_witness_equality(),
            "crystal_00_extension": O.crystal_extension_obstruction(),
            "equality_EEE_extension_summary": extension_summary(eq_family),
            "anticorrelated_NNN_extension_summary": extension_summary(nnn_family),
            "crystal_000_extension_summary": extension_summary(crystal_family),
            "full_FFF_extension_summary": extension_summary(full_family),
        },
    }

    out = os.path.join(HERE, "data", "ocs_exact_results.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
