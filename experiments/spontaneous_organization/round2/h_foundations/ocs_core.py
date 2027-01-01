"""Operational Context Sheaf (OCS) exact toy library.

Round 2 Program H (H1 alternative foundation).  Additive, calibration-only
artifact.  Exact arithmetic only; no randomness, no external dependencies.

The toy is a finite possibilistic ('support') presheaf on a finite operational
compatibility cover of three binary probes a, b, c.  Local behaviors are
nonempty relations on probe pairs; restriction is projection (marginalization).
Global sections are nonempty subsets of {0,1}^3 whose pairwise projections are
the specified local relations.

No global clock, lattice, metric or spatial dimension is assumed.  The cover
{a b, b c, c a} is a declared finite operational compatibility specialization.

Notation:
  Rab subset {0,1}_a x {0,1}_b
  Rbc subset {0,1}_b x {0,1}_c
  Rca subset {0,1}_c x {0,1}_a
"""

from itertools import product

OUTCOMES = (0, 1)
PAIRS = ((0, 0), (0, 1), (1, 0), (1, 1))
TRIPLES = tuple(product(OUTCOMES, repeat=3))
QUADRUPLES = tuple(product(OUTCOMES, repeat=4))

# All 15 nonempty binary relations on two ordered coordinates.
ALL_RELATIONS = tuple(
    frozenset(PAIRS[i] for i in range(4) if (mask >> i) & 1)
    for mask in range(1, 16)
)

EQ = frozenset({(0, 0), (1, 1)})
NEQ = frozenset({(0, 1), (1, 0)})
FULL = frozenset(PAIRS)
CRYSTAL_00 = frozenset({(0, 0)})


def rel_name(R):
    """Canonical short string for a binary relation, e.g. '{00,11}'."""
    return "{" + ",".join(f"{x}{y}" for x, y in sorted(R)) + "}"


def rel_to_list(R):
    return [[x, y] for x, y in sorted(R)]


def pi1(R):
    return frozenset(x for x, _ in R)


def pi2(R):
    return frozenset(y for _, y in R)


def triangle_compatible(Rab, Rbc, Rca):
    """Possibilistic compatibility (matching one-probe marginals) on triangle."""
    return (
        pi1(Rab) == pi2(Rca)
        and pi2(Rab) == pi1(Rbc)
        and pi2(Rbc) == pi1(Rca)
    )


def path_compatible(Rab, Rbc):
    """Compatibility of the two-context cover {ab, bc}."""
    return pi2(Rab) == pi1(Rbc)


def triangle_s_max(Rab, Rbc, Rca):
    """All triples satisfying the three binary relations (may under-project)."""
    return frozenset(
        (a, b, c)
        for (a, b, c) in TRIPLES
        if (a, b) in Rab and (b, c) in Rbc and (c, a) in Rca
    )


def triangle_global_realization(Rab, Rbc, Rca):
    """Return the maximal global section S, or empty frozenset if none.

    A global section for the support presheaf is a nonempty S subset {0,1}^3
    whose three pairwise projections equal exactly Rab, Rbc, Rca.  S_max
    maximizes all projections simultaneously; if S_max fails to reproduce some
    local relation, no subset can reproduce it.
    """
    S = triangle_s_max(Rab, Rbc, Rca)
    if not S:
        return frozenset()
    if (
        frozenset((a, b) for a, b, _ in S) == Rab
        and frozenset((b, c) for _, b, c in S) == Rbc
        and frozenset((c, a) for a, _, c in S) == Rca
    ):
        return S
    return frozenset()


def path_global_realization(Rab, Rbc):
    """Maximal global section for cover {ab, bc}, or empty if none."""
    S = frozenset(
        (a, b, c)
        for (a, b, c) in TRIPLES
        if (a, b) in Rab and (b, c) in Rbc
    )
    if not S:
        return frozenset()
    if (
        frozenset((a, b) for a, b, _ in S) == Rab
        and frozenset((b, c) for _, b, c in S) == Rbc
    ):
        return S
    return frozenset()


def triangle_counts():
    """Exhaustive enumeration over all 15^3 relation triples."""
    compatible = globalizable = obstructed = 0
    obstructed_by_support = {}
    min_support = None
    min_support_examples = []
    for Rab in ALL_RELATIONS:
        for Rbc in ALL_RELATIONS:
            for Rca in ALL_RELATIONS:
                if not triangle_compatible(Rab, Rbc, Rca):
                    continue
                compatible += 1
                if triangle_global_realization(Rab, Rbc, Rca):
                    globalizable += 1
                else:
                    obstructed += 1
                    size = len(Rab) + len(Rbc) + len(Rca)
                    obstructed_by_support[size] = obstructed_by_support.get(size, 0) + 1
                    if min_support is None or size < min_support:
                        min_support = size
                        min_support_examples = [(Rab, Rbc, Rca)]
                    elif size == min_support:
                        min_support_examples.append((Rab, Rbc, Rca))
    return {
        "total_relation_triples": 15 ** 3,
        "compatible": compatible,
        "globalizable": globalizable,
        "obstructed": obstructed,
        "obstructed_by_total_support": dict(sorted(obstructed_by_support.items())),
        "min_obstructed_total_support": min_support,
        "min_obstructed_count": len(min_support_examples),
        "min_obstructed_examples": [
            [rel_name(Rab), rel_name(Rbc), rel_name(Rca)]
            for Rab, Rbc, Rca in min_support_examples
        ],
    }


def path_counts():
    """Exhaustive enumeration over all 15^2 relation pairs on cover {ab, bc}."""
    compatible = globalizable = 0
    for Rab in ALL_RELATIONS:
        for Rbc in ALL_RELATIONS:
            if not path_compatible(Rab, Rbc):
                continue
            compatible += 1
            if path_global_realization(Rab, Rbc):
                globalizable += 1
    return {"total_relation_pairs": 15 ** 2, "compatible": compatible,
            "globalizable": globalizable}


def classify_damage(base):
    """Replace context ab by each of the 15 relations; keep bc and ca at base.

    Returns aggregate counts and per-relation classifications.  A damage is
      incompatible  : no compatible population exists;
      global        : compatible population has a global section;
      obstructed    : compatible but no global section.
    """
    base = tuple(base)
    counts = {"incompatible": 0, "global": 0, "obstructed": 0}
    records = []
    for R in ALL_RELATIONS:
        fam = (R, base[0], base[1])
        compatible = triangle_compatible(*fam)
        if not compatible:
            category = "incompatible"
        elif triangle_global_realization(*fam):
            category = "global"
        else:
            category = "obstructed"
        counts[category] += 1
        records.append({"relation": rel_name(R), "category": category})
    return {"counts": counts, "records": records}


def single_probe_marginals(Rab, Rbc, Rca):
    """The observable one-probe marginals of a compatible triangle family."""
    return {
        "a": sorted(pi1(Rab)),
        "b": sorted(pi2(Rab)),
        "c": sorted(pi2(Rbc)),
    }


def linear_rank_over_gf2(rows):
    """Exact rank over GF(2); rows are integers interpreted as bit vectors."""
    rows = [r for r in rows if r]
    if not rows:
        return 0
    ncols = max(r.bit_length() for r in rows)
    rows = list(rows)
    rank = 0
    for col in range(ncols):
        pivot = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    return rank


def gf2_solvable(rows, ncols, y_bits):
    """Is M x = y solvable over GF(2)?  y_bits encodes RHS rows in order."""
    assert y_bits < (1 << len(rows))
    rank_m = linear_rank_over_gf2(rows)
    augmented = [
        rows[i] | (((y_bits >> i) & 1) << ncols) for i in range(len(rows))
    ]
    return rank_m == linear_rank_over_gf2(augmented)


def linear_label_summary(nodes, edges, y_bits):
    """Rank/H0/H1 and number of solutions for an affine GF(2) edge-labelling.

    nodes: number of binary variables (columns).
    edges: list of (u, v, bit) meaning x_u + x_v = bit.
    y_bits: candidate RHS bit vector (bit i for edge i).
    """
    rows = [(1 << u) | (1 << v) for u, v, _ in edges]
    rank = linear_rank_over_gf2(rows)
    solvable = gf2_solvable(rows, nodes, y_bits)
    H0_dim = nodes - rank
    H1_dim = len(rows) - rank
    num_sections = (1 << H0_dim) if solvable else 0
    return {
        "nodes": nodes,
        "edges": len(edges),
        "rank": rank,
        "h0_dim": H0_dim,
        "h1_dim": H1_dim,
        "solvable": solvable,
        "num_global_modes": num_sections,
    }


def cycle_edges(n):
    return [(i, (i + 1) % n, None) for i in range(n)]


def path_edges(n_nodes):
    return [(i, i + 1, None) for i in range(n_nodes - 1)]


def cohomology_table():
    """Exact GF(2) rank tables for cycle and path covers."""
    table = {"cycles": {}, "paths": {}}
    for n in (3, 4, 5, 6):
        rows = [(1 << i) | (1 << ((i + 1) % n)) for i in range(n)]
        rank = linear_rank_over_gf2(rows)
        h0 = n - rank
        h1 = n - rank
        consistent = []
        for y in range(1 << n):
            if gf2_solvable(rows, n, y):
                consistent.append(y)
        sections = sorted({1 << h0 for _ in consistent}) if consistent else []
        # parity check: sum of edge label bits even
        parity_matches = all(
            (bin(y).count("1") % 2 == 0) == gf2_solvable(rows, n, y)
            for y in range(1 << n)
        )
        table["cycles"][str(n)] = {
            "rank_delta0": rank,
            "h0_dim": h0,
            "h1_dim": h1,
            "num_consistent_labelings": len(consistent),
            "global_modes_when_consistent": sections,
            "consistency_is_even_parity": parity_matches,
        }
    for n_nodes in (2, 3, 4):
        rows = [(1 << i) | (1 << (i + 1)) for i in range(n_nodes - 1)]
        rank = linear_rank_over_gf2(rows)
        h0 = n_nodes - rank
        h1 = (n_nodes - 1) - rank
        solvable_count = sum(
            1 for y in range(1 << (n_nodes - 1))
            if gf2_solvable(rows, n_nodes, y)
        )
        table["paths"][str(n_nodes)] = {
            "rank_delta0": rank,
            "h0_dim": h0,
            "h1_dim": h1,
            "num_consistent_labelings": solvable_count,
            "total_labelings": 1 << (n_nodes - 1),
            "global_modes_when_consistent": [1 << h0],
        }
    return table


def all_probe_permutations():
    """All 6 permutations of probes (a, b, c)."""
    from itertools import permutations
    return list(permutations(range(3)))


def permute_triangle(Rab, Rbc, Rca, perm):
    """Relabel probes by perm: old probe i maps to new probe perm[i].

    Canonical ordered edges are (0,1)=ab, (1,2)=bc, (2,0)=ca; reverse
    orientations use the corresponding swapped relation.
    """
    orientation = {
        (0, 1): ("ab", False), (1, 2): ("bc", False), (2, 0): ("ca", False),
        (1, 0): ("ab", True), (2, 1): ("bc", True), (0, 2): ("ca", True),
    }
    acc = {}
    for (old_i, old_j, R) in ((0, 1, Rab), (1, 2, Rbc), (2, 0, Rca)):
        key, swap = orientation[(perm[old_i], perm[old_j])]
        acc[key] = frozenset((y, x) for x, y in R) if swap else frozenset(R)
    return acc["ab"], acc["bc"], acc["ca"]


def extension_witness_equality():
    """Check the EEE -> EEE+N(cd) nontrivial extension to a 4th probe d."""
    # Old global section S_old = {000,111}; new context cd has relation N.
    S_new = frozenset(
        t for t in QUADRUPLES
        if (t[0], t[1]) in EQ and (t[1], t[2]) in EQ
        and (t[2], t[0]) in EQ and (t[2], t[3]) in NEQ
    )
    old_proj = frozenset(t[:3] for t in S_new)
    ab = frozenset((a, b) for a, b, c, d in S_new)
    bc = frozenset((b, c) for a, b, c, d in S_new)
    ca = frozenset((c, a) for a, b, c, d in S_new)
    cd = frozenset((c, d) for a, b, c, d in S_new)
    return {
        "S_new": [list(t) for t in sorted(S_new)],
        "old_projection": [list(t) for t in sorted(old_proj)],
        "projections_equal": {
            "ab": ab == EQ,
            "bc": bc == EQ,
            "ca": ca == EQ,
            "cd": cd == NEQ,
        },
        "global_realizable": bool(S_new),
        "nontrivial_coupling": (
            pi1(cd) == frozenset({0, 1})
            and pi2(cd) == frozenset({0, 1})
            and cd != frozenset({(x, y) for x in (0, 1) for y in (0, 1)})
            and cd != frozenset(product(pi1(cd), pi2(cd)))
        ),
    }


def crystal_extension_obstruction():
    """Crystal {00} on abc: any extension on cd has fixed c=0 and no coupling."""
    records = []
    for R in ALL_RELATIONS:
        if pi1(R) != frozenset({0}):
            continue  # incompatible with old c marginal {0}
        is_product = R == frozenset(product(pi1(R), pi2(R)))
        records.append({
            "relation": rel_name(R),
            "product_relation": is_product,
            "nontrivial_coupling": (not is_product) and len(pi2(R)) > 1,
        })
    return {
        "compatible_extensions": records,
        "any_nontrivial_coupling": any(r["nontrivial_coupling"] for r in records),
    }


def sector_summary():
    """Exact one-coordinate-edit sector graph on the {E, N, F}^3 subfamily.

    All 27 assignments are compatible (every relation has full one-probe
    marginals).  Undirected edges change exactly one context relation to E, N
    or F.  The graph is connected, so one operational sector contains both
    globally viable and globally obstructed populations.
    """
    alphabet = {"E": EQ, "N": NEQ, "F": FULL}
    names = ["E", "N", "F"]
    nodes = {}
    for triple in product(names, repeat=3):
        fam = tuple(alphabet[k] for k in triple)
        S = triangle_global_realization(*fam)
        nodes[triple] = bool(S)
    adjacency = {k: set() for k in nodes}
    for triple in nodes:
        for i in range(3):
            for value in names:
                other = list(triple)
                other[i] = value
                other = tuple(other)
                if other != triple:
                    adjacency[triple].add(other)
                    adjacency[other].add(triple)
    seen = set()
    components = []
    for start in sorted(nodes):
        if start in seen:
            continue
        stack = [start]
        comp = set()
        while stack:
            u = stack.pop()
            if u in comp:
                continue
            comp.add(u)
            seen.add(u)
            stack.extend(adjacency[u] - comp)
        components.append(comp)
    en_parity_ok = True
    for triple in nodes:
        if "F" in triple:
            continue
        parity_even = (triple.count("N") % 2 == 0)
        if nodes[triple] != parity_even:
            en_parity_ok = False
    return {
        "candidates": 27,
        "compatible": len(nodes),
        "globalizable": sum(1 for v in nodes.values() if v),
        "obstructed": sum(1 for v in nodes.values() if not v),
        "num_components": len(components),
        "component_sizes": sorted((len(c) for c in components), reverse=True),
        "single_sector_contains_both": (
            len(components) == 1
            and any(nodes[k] for k in nodes)
            and any(not nodes[k] for k in nodes)
        ),
        "EN_subfamily_global_iff_even_N": en_parity_ok,
    }
