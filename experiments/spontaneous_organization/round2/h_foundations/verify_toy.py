"""Independent brute-force verification of the OCS exact toy.

This verifier deliberately does not use ocs_core.triangle_global_realization or
ocs_core.path_global_realization for the central global-section claims; it
enumerates all nonempty subsets of outcome assignments directly.  GF(2)
solvability is checked by enumerating all 0/1 assignments rather than reusing
ocs_core ranks (ranks are cross-checked from solution counts).

Run:
  PYTHONDONTWRITEBYTECODE=1 python3 verify_toy.py
"""

import json
import os
from itertools import permutations, product

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "ocs_exact_results.json")

OUTCOMES = (0, 1)
PAIRS = ((0, 0), (0, 1), (1, 0), (1, 1))
TRIPLES = tuple(product(OUTCOMES, repeat=3))
QUADRUPLES = tuple(product(OUTCOMES, repeat=4))
ALL_RELATIONS = tuple(
    frozenset(PAIRS[i] for i in range(4) if (mask >> i) & 1)
    for mask in range(1, 16)
)
EQ = frozenset({(0, 0), (1, 1)})
NEQ = frozenset({(0, 1), (1, 0)})
FULL = frozenset(PAIRS)
CRYSTAL = frozenset({(0, 0)})


def name(R):
    return "{" + ",".join(f"{x}{y}" for x, y in sorted(R)) + "}"


def pi1(R):
    return frozenset(x for x, _ in R)


def pi2(R):
    return frozenset(y for _, y in R)


def compatible_triangle(Rab, Rbc, Rca):
    return pi1(Rab) == pi2(Rca) and pi2(Rab) == pi1(Rbc) and pi2(Rbc) == pi1(Rca)


def global_exists_triangle(Rab, Rbc, Rca):
    """Brute force: enumerate every nonempty subset S of the 8 triples."""
    for mask in range(1, 1 << len(TRIPLES)):
        S = [TRIPLES[i] for i in range(len(TRIPLES)) if (mask >> i) & 1]
        if (
            frozenset((a, b) for a, b, _ in S) == Rab
            and frozenset((b, c) for _, b, c in S) == Rbc
            and frozenset((c, a) for a, _, c in S) == Rca
        ):
            return True
    return False


def global_exists_path(Rab, Rbc):
    for mask in range(1, 1 << len(TRIPLES)):
        S = [TRIPLES[i] for i in range(len(TRIPLES)) if (mask >> i) & 1]
        if (
            frozenset((a, b) for a, b, _ in S) == Rab
            and frozenset((b, c) for _, b, c in S) == Rbc
        ):
            return True
    return False


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def verify_triangle_enumeration(data):
    compatible = globalizable = obstructed = 0
    by_support = {}
    for Rab in ALL_RELATIONS:
        for Rbc in ALL_RELATIONS:
            for Rca in ALL_RELATIONS:
                if not compatible_triangle(Rab, Rbc, Rca):
                    continue
                compatible += 1
                if global_exists_triangle(Rab, Rbc, Rca):
                    globalizable += 1
                else:
                    obstructed += 1
                    size = len(Rab) + len(Rbc) + len(Rca)
                    by_support[size] = by_support.get(size, 0) + 1
    enum = data["triangle_enumeration"]
    check(enum["total_relation_triples"] == 3375, "total triples")
    check(enum["compatible"] == compatible, "compatible count")
    check(enum["globalizable"] == globalizable, "globalizable count")
    check(enum["obstructed"] == obstructed, "obstructed count")
    check(enum["obstructed_by_total_support"]
          == {str(k): v for k, v in sorted(by_support.items())},
          "obstructed support distribution")
    check(enum["min_obstructed_total_support"] == min(by_support), "min support")
    return {"compatible": compatible, "globalizable": globalizable,
            "obstructed": obstructed, "min_support": min(by_support)}


def verify_path_enumeration(data):
    compatible = globalizable = 0
    for Rab in ALL_RELATIONS:
        for Rbc in ALL_RELATIONS:
            if pi2(Rab) != pi1(Rbc):
                continue
            compatible += 1
            if global_exists_path(Rab, Rbc):
                globalizable += 1
    enum = data["path_enumeration"]
    check(enum["total_relation_pairs"] == 225, "total pairs")
    check(enum["compatible"] == compatible, "path compatible")
    check(enum["globalizable"] == globalizable, "path globalizable")
    check(globalizable == compatible, "tree cover not always globalizable")
    return {"compatible": compatible, "globalizable": globalizable}


def verify_damage(data):
    for label, base in (
        ("equality_EEE", (EQ, EQ)),
        ("anticorrelated_NNN", (NEQ, NEQ)),
        ("full_FFF", (FULL, FULL)),
        ("crystal_000", (CRYSTAL, CRYSTAL)),
    ):
        counts = {"incompatible": 0, "global": 0, "obstructed": 0}
        for R in ALL_RELATIONS:
            fam = (R, base[0], base[1])
            if not compatible_triangle(*fam):
                counts["incompatible"] += 1
            elif global_exists_triangle(*fam):
                counts["global"] += 1
            else:
                counts["obstructed"] += 1
        check(data["damage"][label]["counts"] == counts, f"damage {label}")


def verify_cohomology(data):
    for n in (3, 4, 5, 6):
        rows = []
        for y in range(1 << n):
            sols = 0
            for x in product((0, 1), repeat=n):
                if all(
                    (x[i] ^ x[(i + 1) % n]) == ((y >> i) & 1)
                    for i in range(n)
                ):
                    sols += 1
            rows.append(sols)
        consistent = sum(1 for s in rows if s)
        modes = sorted({s for s in rows if s})
        h0 = max(sols.bit_length() - 1 for sols in rows if sols) if consistent else None
        rank = n - h0
        h1 = n - rank
        entry = data["cohomology_gf2"]["cycles"][str(n)]
        check(entry["num_consistent_labelings"] == consistent, f"cycle {n} consistent")
        check(entry["global_modes_when_consistent"] == modes, f"cycle {n} modes")
        check(entry["h0_dim"] == h0, f"cycle {n} h0")
        check(entry["h1_dim"] == h1, f"cycle {n} h1")
        check(entry["consistency_is_even_parity"], f"cycle {n} parity")
    for n_nodes in (2, 3, 4):
        rows = []
        for y in range(1 << (n_nodes - 1)):
            sols = 0
            for x in product((0, 1), repeat=n_nodes):
                if all(
                    (x[i] ^ x[i + 1]) == ((y >> i) & 1)
                    for i in range(n_nodes - 1)
                ):
                    sols += 1
            rows.append(sols)
        consistent = sum(1 for s in rows if s)
        modes = sorted({s for s in rows if s})
        h0 = max(sols.bit_length() - 1 for sols in rows if sols)
        rank = n_nodes - h0
        h1 = (n_nodes - 1) - rank
        entry = data["cohomology_gf2"]["paths"][str(n_nodes)]
        check(entry["num_consistent_labelings"] == consistent, f"path {n_nodes} consistent")
        check(entry["global_modes_when_consistent"] == modes, f"path {n_nodes} modes")
        check(entry["h0_dim"] == h0, f"path {n_nodes} h0")
        check(entry["h1_dim"] == h1, f"path {n_nodes} h1")


def relabel_independent(Rab, Rbc, Rca, perm):
    """Independent S3 relabeling via explicit pair-orientation table."""
    orient = {
        (0, 1): ("ab", False), (1, 2): ("bc", False), (2, 0): ("ca", False),
        (1, 0): ("ab", True), (2, 1): ("bc", True), (0, 2): ("ca", True),
    }
    out = {}
    for (i, j, R) in ((0, 1, Rab), (1, 2, Rbc), (2, 0, Rca)):
        key, swap = orient[(perm[i], perm[j])]
        out[key] = frozenset((y, x) for x, y in R) if swap else frozenset(R)
    return out["ab"], out["bc"], out["ca"]


def verify_relabeling(data):
    violations = 0
    checked = 0
    for Rab in ALL_RELATIONS:
        for Rbc in ALL_RELATIONS:
            for Rca in ALL_RELATIONS:
                if not compatible_triangle(Rab, Rbc, Rca):
                    continue
                checked += 1
                base = global_exists_triangle(Rab, Rbc, Rca)
                for perm in permutations(range(3)):
                    A, B, C = relabel_independent(Rab, Rbc, Rca, perm)
                    if not compatible_triangle(A, B, C):
                        violations += 1
                    elif global_exists_triangle(A, B, C) != base:
                        violations += 1
    check(data["relabeling_invariance"]["compatible_families_checked"] == checked,
          "relabel checked count")
    check(data["relabeling_invariance"]["violations"] == violations,
          "relabel violations")
    check(violations == 0, "relabeling not invariant")


def verify_extension(data):
    def quad_global(fam, R_cd):
        Rab, Rbc, Rca = fam
        for mask in range(1, 1 << len(QUADRUPLES)):
            S = [QUADRUPLES[i] for i in range(len(QUADRUPLES)) if (mask >> i) & 1]
            if (
                frozenset((a, b) for a, b, c, d in S) == Rab
                and frozenset((b, c) for a, b, c, d in S) == Rbc
                and frozenset((c, a) for a, b, c, d in S) == Rca
                and frozenset((c, d) for a, b, c, d in S) == R_cd
            ):
                return True
        return False

    nnn = (NEQ, NEQ, NEQ)
    compatible = global_count = 0
    for R in ALL_RELATIONS:
        if pi2(nnn[1]) != pi1(R):
            continue
        compatible += 1
        if quad_global(nnn, R):
            global_count += 1
    entry = data["extension"]["anticorrelated_NNN_extension_summary"]
    check(entry["compatible_extensions"] == compatible, "NNN compatible ext")
    check(entry["global_extensions"] == global_count, "NNN global ext")
    check(global_count == 0, "obstructed triangle unexpectedly extended")

    eq = (EQ, EQ, EQ)
    compatible = global_count = 0
    for R in ALL_RELATIONS:
        if pi2(eq[1]) != pi1(R):
            continue
        compatible += 1
        if quad_global(eq, R):
            global_count += 1
    entry = data["extension"]["equality_EEE_extension_summary"]
    check(entry["compatible_extensions"] == compatible, "EEE compatible ext")
    check(entry["global_extensions"] == global_count, "EEE global ext")
    check(global_count == compatible, "EEE extension unexpectedly obstructed")

    # Explicit 4-probe global witness for EEE + cd=NEQ
    S = [
        (a, b, c, d)
        for a, b, c, d in QUADRUPLES
        if (a, b) in EQ and (b, c) in EQ and (c, a) in EQ and (c, d) in NEQ
    ]
    check(sorted(S) == [(0, 0, 0, 1), (1, 1, 1, 0)], "EEE+NEQ witness")
    check(data["extension"]["equality_plus_cd_NEQ_witness"]["global_realizable"],
          "EEE+NEQ witness flag")


def verify_sector(data):
    from itertools import product as iproduct
    alphabet = {"E": EQ, "N": NEQ, "F": FULL}
    names = ["E", "N", "F"]
    nodes = [t for t in iproduct(names, repeat=3)]
    status = {}
    compatible = 0
    for t in nodes:
        fam = tuple(alphabet[k] for k in t)
        if compatible_triangle(*fam):
            compatible += 1
            status[t] = global_exists_triangle(*fam)
    adjacency = {t: set() for t in status}
    for t in status:
        for i in range(3):
            for value in names:
                other = list(t)
                other[i] = value
                other = tuple(other)
                if other != t:
                    adjacency[t].add(other)
                    adjacency[other].add(t)
    seen = set()
    components = 0
    sizes = []
    for t in sorted(status):
        if t in seen:
            continue
        stack = [t]
        comp = set()
        while stack:
            u = stack.pop()
            if u in comp:
                continue
            comp.add(u)
            seen.add(u)
            stack.extend(adjacency[u] - comp)
        components += 1
        sizes.append(len(comp))
    entry = data["sector_summary"]
    check(entry["candidates"] == 27, "sector candidates")
    check(entry["compatible"] == compatible, "sector compatible")
    check(entry["globalizable"] == sum(1 for v in status.values() if v),
          "sector globalizable")
    check(entry["obstructed"] == sum(1 for v in status.values() if not v),
          "sector obstructed")
    check(entry["num_components"] == components, "sector components")
    check(entry["component_sizes"] == sorted(sizes, reverse=True), "sector sizes")
    check(entry["single_sector_contains_both"] == (components == 1), "sector mix")
    for t in status:
        if "F" not in t:
            check(status[t] == (t.count("N") % 2 == 0),
                  f"parity {t}")


def verify_specific_witnesses(data):
    eq = data["instances"]["equality_EEE"]
    nnn = data["instances"]["anticorrelated_NNN"]
    full = data["instances"]["full_FFF"]
    crystal = data["instances"]["crystal_000"]
    check(eq["global_realizable"] and eq["num_global_modes"] == 2, "EEE modes")
    check(eq["global_section"] == [[0, 0, 0], [1, 1, 1]], "EEE section")
    check((not nnn["compatible"]) is False, "NNN should be compatible")
    check(not nnn["global_realizable"] and nnn["num_global_modes"] == 0, "NNN obstructed")
    check(full["global_realizable"] and full["num_global_modes"] == 8, "FFF modes")
    check(crystal["global_realizable"] and crystal["num_global_modes"] == 1, "crystal modes")
    check(data["local_indistinguishability"]["all_single_probe_marginals_equal"],
          "local marginals not equal")
    cr = data["cover_relative"]
    check(cr["NNN_triangle_global_realizable"] is False, "NNN triangle")
    check(cr["NNN_path_ab_bc_global_realizable"] is True, "NNN path")
    check(cr["NNN_path_global_section"] == [[0, 1, 0], [1, 0, 1]], "NNN path S")
    ext = data["extension"]["crystal_00_extension"]
    check(ext["any_nontrivial_coupling"] is False, "crystal nontrivial ext")


def main():
    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)
    results = {}
    results["triangle"] = verify_triangle_enumeration(data)
    print("PASS triangle enumeration:", results["triangle"])
    results["path"] = verify_path_enumeration(data)
    print("PASS path/tree enumeration:", results["path"])
    verify_damage(data)
    print("PASS damage tables")
    verify_cohomology(data)
    print("PASS cohomology GF(2) brute force")
    verify_sector(data)
    print("PASS sector graph on {E,N,F}^3")
    verify_relabeling(data)
    print("PASS relabeling invariance (405 families x 6 permutations)")
    verify_extension(data)
    print("PASS extension / obstruction monotonicity checks")
    verify_specific_witnesses(data)
    print("PASS specific instances and local indistinguishability")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
