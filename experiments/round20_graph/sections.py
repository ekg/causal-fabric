"""Checks, definitions, theorems and provenance for Round-20 lane ``round20_graph``."""

from fractions import Fraction

from . import core

LANE = "round20_graph"
OWNER = "round20-graph"
ROUND = 20
PREFIX = "R20GRAPH-"

CAPS = {
    "exact_arithmetic": (
        "Python int, fractions.Fraction and GF(2) polynomial bit vectors only; log2 costs stored "
        "as exact integer class-count products (or exact integer ceiling-bit sums); all log "
        "comparisons by exact integer/Fraction exponentiation; no floats, no RNG, no clock, no "
        "third-party library, no sibling-lane import"
    ),
    "max_vertices_exhaustive_unlabeled": 5,
    "exhaustive_unlabeled_counts": {"0": 1, "1": 1, "2": 2, "3": 4, "4": 11, "5": 34},
    "max_vertices_named_exact_solver": 11,
    "exact_solver_node_cap_per_graph": 600000,
    "feasible_assignment_enumeration_max_vertices": 4,
    "feasible_assignment_enumeration_cap": 60000,
    "profile_relaxation_n_max": 9,
    "profile_relaxation_sizes_n_max": 6,
    "b2_profile_relaxation_caps": {
        "b=2": {"max_n": 6, "max_alpha": 6},
        "b=3": {"max_n": 4, "max_alpha": 1},
        "b=4": {"max_n": 7, "max_alpha": 1},
    },
    "b2_profile_relaxation_profile_cap": 2000000,
    "b2_collision_constant_b_range": [2, 3, 4, 5],
    "gf_t_max": 4,
    "gf_max_state_count": 256,
    "high_girth_subset_enumeration_cap": 5000,
    "named_graph_count": 24,
    "weighted_test_max_vertices": 5,
    "note": (
        "Bounded exact searches certify only the declared finite instances; general statements "
        "are proved analytically in notes.md or explicitly labelled as cited background."
    ),
}

STARTUP_PROVENANCE = {
    "method": (
        "This worker subagent has no live web-search tool. No search response ids are fabricated. "
        "Background references below were recorded from standard mathematical knowledge and are "
        "now cross-referenced in the coordinator's Round-20 prior-art verified source ledger "
        "(LPS1988 scanned PDF, STIER_LPS_NOTES, HOFFMAN1970 metadata corroborated by SPIELMAN_SAGT2025, "
        "FRIEDMAN2008 and ERDOS1959 fetched/hashed); every quantitative bound used for a lane claim "
        "is either proved from scratch in notes.md or explicitly labelled as cited background with a caveat."
    ),
    "searches": [],
    "sources": [
        {
            "key": "LPS1988",
            "authors": "A. Lubotzky, R. Phillips, P. Sarnak",
            "title": "Ramanujan graphs",
            "venue": "Combinatorica 8 (1988) 261-277",
            "doi": "10.1007/BF02126799",
            "theorem": (
                "For primes p (and suitable q) gives explicit infinite families of connected "
                "(p+1)-regular graphs with all nontrivial eigenvalues bounded by 2*sqrt(p) in "
                "absolute value (Ramanujan) and girth growing logarithmically in the number of "
                "vertices; for p = 1 mod 4 the graphs are non-bipartite."
            ),
            "caveat": (
                "Worker had no web-search tool; coordinator cross-check in round20_prior_art records "
                "the fetched scanned author PDF (no text layer), byte/SHA-256, and secondary Stier notes. "
                "Exact girth constant is not re-derived; only qualitative consequences and the "
                "source-ledger caveats are used, and the separation remains conditional."
            ),
        },
        {
            "key": "HOFFMAN1970",
            "authors": "A. J. Hoffman",
            "title": "On eigenvalues and colorings of graphs",
            "venue": "Graph Theory and its Applications (B. Harris, ed.), Academic Press, 1970, 79-91",
            "doi": "",
            "theorem": (
                "For a d-regular graph G on n vertices with smallest eigenvalue lambda_min, "
                "alpha(G) <= n * (-lambda_min) / (d - lambda_min)."
            ),
            "caveat": (
                "Original 1970 chapter was metadata-only in the verified prior-art ledger; the inequality "
                "is corroborated by fetched SPIELMAN_SAGT2025 Theorem 19.3.1. Elementary deduction in notes.md."
            ),
        },
        {
            "key": "FRIEDMAN2008",
            "authors": "J. Friedman",
            "title": "A proof of Alon's second eigenvalue conjecture and related problems",
            "venue": "Memoirs of the American Mathematical Society 195 (2008), no. 910",
            "doi": "10.1090/memo/0910",
            "theorem": (
                "For fixed d >= 3, a random d-regular graph on n vertices has all nontrivial "
                "eigenvalues at most 2*sqrt(d-1) + o(1) in absolute value with high probability "
                "as n -> infinity."
            ),
            "caveat": (
                "Cross-checked in round20_prior_art: author-manuscript PDF fetched/hashed and abstract quoted; "
                "used only as background secondary route; growing-d independence ratio not re-proved."
            ),
        },
        {
            "key": "ERDOS1959",
            "authors": "P. Erdos",
            "title": "Graph theory and probability",
            "venue": "Canadian Journal of Mathematics 11 (1959) 34-38",
            "doi": "10.4153/CJM-1959-003-9",
            "theorem": (
                "Probabilistic existence of graphs of arbitrarily large girth and arbitrarily "
                "large chromatic number."
            ),
            "caveat": (
                "Cross-checked in round20_prior_art: Renyi scanned PDF fetched/hashed, opening quoted; "
                "background only, not re-proved in this lane."
            ),
        },
        {
            "key": "BUSH1952",
            "authors": "K. A. Bush",
            "title": "Orthogonal arrays of index unity",
            "venue": "Annals of Mathematical Statistics 23 (1952) 426-434",
            "doi": "10.1214/aoms/1177729434",
            "theorem": (
                "Bush bound for index-one orthogonal arrays; in partition language at most q+1 "
                "pairwise orthogonal q-class partitions of q^2 points."
            ),
            "caveat": (
                "Used only as background; the q+1 bound needed here is re-proved from scratch "
                "via the averaging/Cauchy-Schwarz inequality in notes.md."
            ),
        },
    ],
}

DEFINITIONS = {
    "four_state_graph_model": (
        "Given a finite simple graph H=(V,E), each vertex v chooses a partition pi_v of "
        "X=range(4); each edge (u,v) in E requires meet(pi_u, pi_v) = discrete on X, "
        "equivalently collision(pi_u) & collision(pi_v) = empty."
    ),
    "collision_set": (
        "For a partition pi of X, C(pi) = {{x,y}: x<y, pi(x)=pi(y)} subset of the 6 unordered "
        "pairs of X.  The map pi -> C(pi) is a bijection between the 15 partitions of range(4) "
        "and {empty, 6 singletons, 3 perfect matchings, 4 triangles, full K4}."
    ),
    "cost_conventions": {
        "exact_log_product": "C_log(H) = min over feasible assignments of sum_v log2 q_v = log2 P*(H)",
        "ceiling_bits": "C_ceil(H) = min over feasible assignments of sum_v ceil(log2 q_v)",
        "weighted_exact_log": (
            "With positive integer vertex weights w_v, C_w(H) = min sum_v w_v log2 q_v "
            "= log2 min prod_v q_v^{w_v}."
        ),
    },
    "isolated_vertices": (
        "Vertices with no incident edge carry no demand; the constant partition q=1 (cost 0, "
        "product factor 1) is always optimal on them and is allowed unless a cap says otherwise."
    ),
    "uniform_binary_cap": "q_v <= 2 for every non-isolated (demand) vertex; isolated vertices free.",
    "profile_relaxation": (
        "Integer counts n_q (# vertices with q classes), sum n_q = N, constraint "
        "sum n_q a(q) <= 6*alpha(H) with a(q) = min collision size for q classes on 4 states "
        "(a(1),a(2),a(3),a(4)) = (6,2,1,0); objective prod q^{n_q} (log mode) or sum n_q ceil(log2 q)."
    ),
    "profile_exponent_closed_form": (
        "E(N,alpha) = 2N - 3alpha if 3alpha <= N, else ceil(3*(N-alpha)/2); "
        "the unweighted b=2 profile relaxation minimum is 2^E (log) and E (ceiling)."
    ),
    "b2_extension": (
        "State space X_b = range(b^2); same partition model with q_v classes; collision sets are "
        "subsets of the C(b^2,2) state pairs; minimum collision size a_b(q) achieved by balanced "
        "blocks; forest local construction uses two orthogonal b-class coordinate partitions "
        "(row/column of [b]x[b]) with cost log2 b per vertex."
    ),
    "t_copy_joint_encoding": (
        "The b=2^t instance of the b^2 model, identifying range(4^t) with GF(2^t)^2; the "
        "2^t+1 projective linear functionals L_c(x,y)=x+c*y and L_inf(x,y)=y give pairwise "
        "orthogonal 2^t-class partitions (cost t bits per vertex)."
    ),
    "high_girth_scope": (
        "Local cost is over induced subgraphs H[S] with |S| <= k (forests when girth > k); "
        "global cost is over H.  The separation does not separate overlapping marginal "
        "hierarchies and does not supply new global independence-number bounds; existence of "
        "families with girth -> infinity and alpha/|V| -> 0 is cited background (LPS1988, "
        "HOFFMAN1970, FRIEDMAN2008, ERDOS1959)."
    ),
}

THEOREMS = [
    {
        "id": "T1",
        "name": "Collision-set bijection and meet criterion",
        "statement": (
            "The 15 partitions of range(4) are in bijection with their collision sets: "
            "empty (discrete, q=4), 6 singletons (q=3), 3 perfect matchings (balanced binary, "
            "q=2), 4 triangles (unbalanced binary, q=2), full K4 (constant, q=1). "
            "meet(pi,sigma)=discrete iff collision(pi) & collision(sigma)=empty."
        ),
        "status": "proved",
    },
    {
        "id": "T2",
        "name": "Uniform binary cap iff 3-colorability",
        "statement": (
            "With q_v <= 2 on non-isolated demand vertices (isolated vertices free, constants "
            "q=1 allowed but infeasible on non-isolated vertices), a feasible assignment exists "
            "iff H is 3-colorable.  In that case the optimal cap cost is product 2^{#active} "
            "(log cost #active, ceiling cost #active), attained by the 3 balanced matchings."
        ),
        "status": "proved",
    },
    {
        "id": "T3",
        "name": "Collision inequality and independence-number bound",
        "statement": (
            "For every feasible assignment, for each unordered state pair p the vertex set "
            "V_p={v: p in C(pi_v)} is independent in H, hence sum_v |C(pi_v)| <= 6*alpha(H) "
            "and sum_v a(q_v) <= sum_v |C(pi_v)| <= 6*alpha(H); a=(6,2,1,0)."
        ),
        "status": "proved",
    },
    {
        "id": "T4",
        "name": "Sharp b=2 profile relaxation",
        "statement": (
            "Minimizing over integer profiles with sum n_q = N and sum n_q a(q) <= 6*alpha "
            "gives product 2^{E(N,alpha)} (log mode) and E(N,alpha) (ceiling mode), where "
            "E(N,alpha) = 2N-3alpha if 3alpha <= N and ceil(3(N-alpha)/2) otherwise; this is a "
            "valid lower bound on C_log and C_ceil.  Exact profiles use only q in {1,2,4}."
        ),
        "status": "proved",
    },
    {
        "id": "T5",
        "name": "Candidate 2|V|-3alpha(H)",
        "statement": (
            "For every graph H with active reduced graph H' (N=|V(H')|, alpha'=alpha(H')), "
            "2*N - 3*alpha' is a valid LOWER bound on C_log(H) (and C_ceil(H)): pointwise "
            "2 - log2 q <= |C(pi)|/2 and sum |C(pi)| <= 6*alpha'.  It is not an upper bound: "
            "K_2 has bound 1 but exact cost 2 bits.  It is not tight when alpha' > N/3; e.g. "
            "C_6 bound 3, sharp profile E=5, exact 6 bits."
        ),
        "status": "proved",
    },
    {
        "id": "T6",
        "name": "Unbalanced and dominated partition behavior",
        "statement": (
            "No one of the 15 partitions is pointwise dominated by another in the order "
            "q' <= q and C' subseteq C.  An unbalanced binary triangle is compatible with only "
            "4 masks (discrete and 3 star singletons); a balanced matching with 7 masks (2 "
            "matchings, 4 singletons, discrete); a singleton with 10; discrete with 15; "
            "constant with 1.  Exhaustive exact optimization on all 52 unlabeled graphs with "
            "n <= 5 and the 23 named solver graphs (both cost conventions) shows no strict "
            "benefit from allowing unbalanced binary partitions, and no optimal assignment "
            "of any graph with n <= 4 uses one.  General eliminability is left open."
        ),
        "status": "proved (finite certificates); general eliminability open/conjectural",
    },
    {
        "id": "T7",
        "name": "Connected high-girth local/global cost separation",
        "statement": (
            "If girth(H) > k then every induced subgraph on at most k vertices is a forest, so "
            "it is bipartite and admits the uniform binary cap with cost at most |S| bits "
            "(<=1 bit/vertex locally).  Globally C_log(H) >= E(N,alpha) >= 2N - 3alpha when "
            "alpha <= N/3; for connected graphs with girth > k and alpha/|V| -> 0 (e.g. LPS "
            "Ramanujan graphs with d=p+1 -> infinity, using Hoffman's bound, or random regular "
            "graphs) global cost per vertex tends to 2 while local cost is at most 1 bit/vertex."
        ),
        "status": "proved from cited existence theorems; not re-proved existence",
    },
    {
        "id": "T8",
        "name": "b^2 extension and collision constant",
        "statement": (
            "For state space range(b^2) with b=2^t, sum_v |C(pi_v)| <= C(b^2,2)*alpha(H); "
            "the minimum collision size a_b(q) is attained by balanced blocks.  With "
            "c_b = max_q (2log2(b)-log2(q))/a_b(q), C_b(H) >= log2(b^{2N}/r_b^{K alpha}) "
            "where r_b = b^2/q_best and K = C(b^2,2)/a_b(q_best).  Exact constants: "
            "b=2 (q=2,a=2,r=2,K=3; recovers 2N-3alpha), b=3 (q=5,a=4,r=9/5,K=9), "
            "b=4 (q=8,a=8,r=2,K=15; gives 4N-15alpha), b=5 (q=13,a=12,r=25/13,K=25). "
            "On forests, row/column b-class partitions alternate on a bipartition and cost "
            "log2 b per vertex."
        ),
        "status": "proved",
    },
    {
        "id": "T9",
        "name": "t-copy GF(2^t) projective-direction joint encoding",
        "statement": (
            "For b=2^t, range(4^t) = GF(2^t)^2 has b+1 pairwise orthogonal b-class partitions "
            "given by the projective linear functionals L_c(x,y)=x+c*y and L_inf=y; cost t bits "
            "per vertex.  The averaging inequality gives the Bush-type upper bound m <= b+1 "
            "for pairwise orthogonal b-class partitions of b^2 points, so the orthogonality "
            "graph G_b has clique number b+1 and a uniform b-class cap is feasible on every "
            "(b+1)-colorable graph.  For b=2, G_2=K_3 so feasibility is equivalent to "
            "3-colorability; for b=4 equality of feasibility with 5-colorability is open. "
            "For every graph with a fractional perfect matching, C_b(H) >= |V| log2 b; if "
            "additionally chi(H) <= b+1 then C_b(H) = t|V| exactly.  For cliques K_n with "
            "n >= b+2, C_b(K_n) > t*n.  Exact b=4 values: K3=6, K4=8, K5=10 bits; "
            "10000 <= P*(K6) <= 16384 and 108000 <= P*(K7) <= 262144 (open)."
        ),
        "status": "proved except explicitly listed open items",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _frac_str(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


def _edges_json(H):
    return [[u, v] for u, v in H.edges]


def _active_info(H):
    active = H.nonisolated()
    nact = len(active)
    if nact:
        Hact, _ = core.induced_subgraph(H, active)
        alpha_act = core.independence_number(Hact)
    else:
        Hact = core.Graph(0, [])
        alpha_act = 0
    return {
        "active_vertices": list(active),
        "active_count": nact,
        "reduced_graph": Hact,
        "alpha_active": alpha_act,
    }


def _graph_row(H, solve=True, cap_nodes=None):
    if cap_nodes is None:
        cap_nodes = CAPS["exact_solver_node_cap_per_graph"]
    info = _active_info(H)
    nact = info["active_count"]
    alpha_total = core.independence_number(H)
    alpha_act = info["alpha_active"]
    chi = core.chromatic_number(H)
    E = core.profile_exponent_closed_form(nact, alpha_act) if nact else 0
    candidate = 2 * nact - 3 * alpha_act
    row = {
        "n": H.n,
        "m": H.m,
        "edges": _edges_json(H),
        "alpha": alpha_total,
        "alpha_active": alpha_act,
        "active_count": nact,
        "chromatic_number": chi,
        "three_colorable": chi <= 3,
        "fpm_criterion": core.fpm_criterion(H),
        "girth": core.girth(H),
        "profile_exponent_E": E,
        "profile_product_lower": 1 << E,
        "candidate_2N_minus_3alpha": candidate,
    }
    if solve:
        costs = core.exact_graph_costs(H, cap_nodes=cap_nodes)
        bcap = core.binary_cap_result(H)
        no_unb_log = core.exact_min_assignment(
            H, "log", allowed_masks=core.NO_UNBALANCED_MASKS, cap_nodes=cap_nodes
        )
        no_unb_ceil = core.exact_min_assignment(
            H, "ceil", allowed_masks=core.NO_UNBALANCED_MASKS, cap_nodes=cap_nodes
        )
        row.update({
            "min_product": costs["min_product"],
            "min_ceiling": costs["min_ceiling"],
            "min_product_is_power_of_two": (
                costs["min_product"] is not None
                and (costs["min_product"] & (costs["min_product"] - 1)) == 0
            ),
            "solver_nodes_log": costs["log_nodes"],
            "solver_nodes_ceil": costs["ceil_nodes"],
            "solver_capped": costs["capped"],
            "log_assignment_masks": list(costs["log_assignment"]),
            "ceil_assignment_masks": list(costs["ceil_assignment"]),
            "log_uses_unbalanced": costs["log_used_unbalanced"],
            "ceil_uses_unbalanced": costs["ceil_used_unbalanced"],
            "no_unbalanced_same_min_log": no_unb_log["min_product"] == costs["min_product"],
            "no_unbalanced_same_min_ceil": no_unb_ceil["min_ceiling"] == costs["min_ceiling"],
            "binary_cap_feasible": bcap["feasible"],
            "binary_cap_min_product": bcap["min_product"],
            "binary_cap_expected_product": (1 << nact) if bcap["feasible"] else None,
        })
    return row


def _catalog_graphs():
    out = []
    for n in range(0, 6):
        for idx, H in enumerate(core.unlabeled_graphs(n)):
            out.append(("U%d_%02d" % (n, idx), H))
    return out


def _named_solver_graphs():
    return [(name, H) for name, H in core.named_graph_catalog() if H.n <= 11]


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_provenance_contract():
    sources = STARTUP_PROVENANCE["sources"]
    keys = [s["key"] for s in sources]
    for required in ("LPS1988", "HOFFMAN1970", "FRIEDMAN2008", "ERDOS1959", "BUSH1952"):
        assert required in keys, required
    for s in sources:
        assert s["theorem"].strip() and s["caveat"].strip()
    assert STARTUP_PROVENANCE["searches"] == []
    assert "no live web-search tool" in STARTUP_PROVENANCE["method"]
    assert "no floats" in CAPS["exact_arithmetic"]
    assert CAPS["max_vertices_exhaustive_unlabeled"] == 5
    assert len(THEOREMS) >= 8
    return {
        "caps": CAPS,
        "source_keys": keys,
        "search_ids": [],
        "theorem_ids": [t["id"] for t in THEOREMS],
        "exact_arithmetic": CAPS["exact_arithmetic"],
    }


def check_collision_catalog():
    assert len(core.MASK_LIST) == 15
    assert len(set(core.MASK_LIST)) == 15
    assert len(core.PAIRS) == 6
    assert len(core.BALANCED_BINARY_MASKS) == 3
    assert len(core.UNBALANCED_BINARY_MASKS) == 4
    assert len(core.SINGLETON_MASKS) == 6
    assert len(core.MASK_ORBITS) == 5
    assert sorted(len(o) for o in core.MASK_ORBITS) == [1, 1, 3, 4, 6]
    # three complementary matchings partition all six pairs
    union = 0
    for m in core.BALANCED_BINARY_MASKS:
        assert m.bit_count() == 2
        union |= m
        for other in core.BALANCED_BINARY_MASKS:
            if m < other:
                assert (m & other) == 0
    assert union == core.FULL_MASK
    # meet-discrete equivalence verified against explicit RGS meet over all 15x15 pairs
    parts = [core.RGS_OF_MASK[m] for m in core.MASK_LIST]
    for i, m1 in enumerate(core.MASK_LIST):
        for j, m2 in enumerate(core.MASK_LIST):
            by_mask = core.meet_is_discrete_masks(m1, m2)
            by_parts = core.meet_is_discrete_parts(parts[i], parts[j])
            assert by_mask == by_parts, (m1, m2)
    # a(q) equals minimum collision size per class count
    for q in (1, 2, 3, 4):
        sizes = [core.SIZE_OF_MASK[m] for m in core.MASK_LIST if core.Q_OF_MASK[m] == q]
        assert core.A_OF_Q4[q] == min(sizes), q
    # no strict pointwise domination: q' <= q and C' subset C
    dominated = []
    for m in core.MASK_LIST:
        for x in core.MASK_LIST:
            if x != m and core.Q_OF_MASK[x] <= core.Q_OF_MASK[m] and (x & m) == x:
                dominated.append([m, x])
    assert dominated == []
    compat_summary = {}
    for kind in core.KIND_ORDER:
        reps = [m for m in core.MASK_LIST if core.KIND_OF_MASK[m] == kind]
        counts = sorted({sum(1 for x in core.MASK_LIST if (m & x) == 0) for m in reps})
        assert len(counts) == 1, (kind, counts)
        rep = reps[0]
        compat = [x for x in core.MASK_LIST if (rep & x) == 0]
        compat_summary[kind] = {
            "mask_count": len(reps),
            "compatible_mask_count": counts[0],
            "compatible_kinds": sorted({core.KIND_OF_MASK[x] for x in compat}),
        }
    return {
        "pair_count": 6,
        "partition_count": 15,
        "kinds": compat_summary,
        "s4_orbit_sizes": sorted(len(o) for o in core.MASK_ORBITS),
        "strict_pointwise_dominated_pairs": dominated,
        "catalog": core.collision_catalog_report(),
    }


def check_binary_cap_three_coloring():
    graphs = _catalog_graphs() + [(name, H) for name, H in core.named_graph_catalog()]
    rows = []
    feasible_count = 0
    infeasible_count = 0
    for name, H in graphs:
        bcap = core.binary_cap_result(H)
        three = core.is_3_colorable(H)
        chi = core.chromatic_number(H)
        assert bcap["feasible"] == three == (chi <= 3), (name, bcap["feasible"], three, chi)
        nact = len(H.nonisolated())
        if bcap["feasible"]:
            feasible_count += 1
            assert bcap["min_product"] == (1 << nact), (name, bcap["min_product"], nact)
            allows = core.exact_min_assignment(
                H, "log", allowed_masks=core.BINARY_CAP_MASKS,
                cap_nodes=CAPS["exact_solver_node_cap_per_graph"],
            )
            assert not allows["capped"]
            for v in H.nonisolated():
                m = allows["assignment"][v]
                assert core.KIND_OF_MASK[m] == "balanced_binary", (name, v, m)
            for v in H.isolated():
                assert allows["assignment"][v] == core.FULL_MASK
        else:
            infeasible_count += 1
        rows.append({
            "name": name,
            "n": H.n,
            "active_count": nact,
            "three_colorable": three,
            "chromatic_number": chi,
            "binary_cap_feasible": bcap["feasible"],
            "binary_cap_min_product": bcap["min_product"],
        })
    # exhaustive assignment check for n <= 4: only balanced masks on active vertices
    checked_assignments = 0
    for n in range(0, 5):
        for H in core.unlabeled_graphs(n):
            cassign = core.enumerate_feasible_assignments(H)
            for a in cassign:
                if all(core.Q_OF_MASK[a[v]] <= 2 for v in H.nonisolated()):
                    checked_assignments += 1
                    for v in H.nonisolated():
                        assert core.KIND_OF_MASK[a[v]] == "balanced_binary"
    # witnesses
    k3 = core.complete_graph(3)
    k3b = core.binary_cap_result(k3)
    k4b = core.binary_cap_result(core.complete_graph(4))
    star = core.star_graph(3)
    star_bcap = core.binary_cap_result(star)
    star_free = core.exact_graph_costs(star)
    k3_iso = core.Graph(4, [(0, 1), (0, 2), (1, 2)])
    k3_iso_b = core.binary_cap_result(k3_iso)
    k3_iso_free = core.exact_graph_costs(k3_iso)
    assert k3b["feasible"] and k3b["min_product"] == 8
    assert not k4b["feasible"]
    assert star_bcap["feasible"] and star_bcap["min_product"] == 16
    assert star_free["min_product"] == 4
    assert k3_iso_b["min_product"] == 8
    assert k3_iso_free["min_product"] == 8  # isolated constant q=1 factor 1
    return {
        "graphs_checked": len(rows),
        "feasible_count": feasible_count,
        "infeasible_count": infeasible_count,
        "feasible_binary_cap_assignments_checked_n_le_4": checked_assignments,
        "witnesses": {
            "K3_binary_assignment": list(k3b["assignment"]),
            "K3_binary_product": k3b["min_product"],
            "K4_binary_feasible": k4b["feasible"],
            "star_K1_3_binary_product": star_bcap["min_product"],
            "star_K1_3_unrestricted_product": star_free["min_product"],
            "K3_plus_isolated_binary_product": k3_iso_b["min_product"],
            "K3_plus_isolated_unrestricted_product": k3_iso_free["min_product"],
            "K3_plus_isolated_assignment": list(k3_iso_free["log_assignment"]),
        },
        "rows": rows,
    }


def check_collision_inequality():
    total_assignments = 0
    equality_assignments = 0
    max_per_graph = 0
    for n in range(0, 5):
        for H in core.unlabeled_graphs(n):
            alpha = core.independence_number(H)
            assigns = core.enumerate_feasible_assignments(
                H, limit=CAPS["feasible_assignment_enumeration_cap"]
            )
            max_per_graph = max(max_per_graph, len(assigns))
            total_assignments += len(assigns)
            for a in assigns:
                a_sum = sum(core.A_OF_Q4[core.Q_OF_MASK[m]] for m in a)
                size_sum = sum(core.SIZE_OF_MASK[m] for m in a)
                assert a_sum <= size_sum <= 6 * alpha, (n, H.edges, a, a_sum, size_sum, alpha)
                if a_sum == 6 * alpha:
                    equality_assignments += 1
                for bit in range(6):
                    verts = [v for v in range(H.n) if (a[v] >> bit) & 1]
                    for i in range(len(verts)):
                        for j in range(i + 1, len(verts)):
                            assert not H.has_edge(verts[i], verts[j]), (n, H.edges, a, bit)
    # optimal assignments of the catalog and named graphs
    opt_checked = 0
    opt_equality = []
    for name, H in _catalog_graphs() + _named_solver_graphs():
        alpha = core.independence_number(H)
        costs = core.exact_graph_costs(
            H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
        )
        assert not costs["capped"]
        for key in ("log_assignment", "ceil_assignment"):
            a = costs[key]
            a_sum = sum(core.A_OF_Q4[core.Q_OF_MASK[m]] for m in a)
            size_sum = sum(core.SIZE_OF_MASK[m] for m in a)
            assert a_sum <= size_sum <= 6 * alpha, (name, key, a_sum, size_sum, alpha)
            opt_checked += 1
            if a_sum == 6 * alpha:
                opt_equality.append({"name": name, "convention": key, "sum_a": a_sum, "alpha": alpha})
    return {
        "exhaustive_assignments_n_le_4": total_assignments,
        "max_feasible_assignments_one_graph": max_per_graph,
        "exhaustive_equality_assignments_n_le_4": equality_assignments,
        "optimal_assignments_checked": opt_checked,
        "optimal_equality_examples": opt_equality[:40],
        "per_pair_independent_sets_verified": True,
    }


def check_profile_relaxation():
    enums = []
    sizes_checked = 0
    for N in range(0, CAPS["profile_relaxation_n_max"] + 1):
        for alpha in range(0, N + 1):
            for mode in ("log", "ceil"):
                res = core.profile_relaxation(N, alpha, cost_mode=mode)
                assert res["closed_form_attained"], (N, alpha, mode, res)
                if N <= CAPS["profile_relaxation_sizes_n_max"]:
                    res2 = core.profile_relaxation(N, alpha, cost_mode=mode, exact_sizes=True)
                    assert res2["closed_form_attained"], (N, alpha, mode, "exact_sizes", res2)
                    assert res2["min_value"] == res["min_value"]
                    sizes_checked += 1
                enums.append((N, alpha, mode, res["min_value"]))
    # b=2 profile_relaxation_b agrees with closed form for sampled N, alpha
    b2_rows = []
    for N in range(1, CAPS["b2_profile_relaxation_caps"]["b=2"]["max_n"] + 1):
        for alpha in range(1, N + 1):
            for mode in ("log", "ceil"):
                r = core.profile_relaxation_b(N, 2, alpha, cost_mode=mode)
                assert not r["capped"]
                exp = core.profile_exponent_closed_form(N, alpha)
                expect = (1 << exp) if mode == "log" else exp
                assert r["min_value"] == expect, (N, alpha, mode, r["min_value"], expect)
                b2_rows.append({"N": N, "alpha": alpha, "mode": mode, "min": r["min_value"]})
    # lower bound against every exact catalog and named solver graph
    tight = []
    strict = []
    checked = 0
    for name, H in _catalog_graphs() + _named_solver_graphs():
        info = _active_info(H)
        E = core.profile_exponent_closed_form(info["active_count"], info["alpha_active"]) if info["active_count"] else 0
        costs = core.exact_graph_costs(
            H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
        )
        assert not costs["capped"]
        assert costs["min_product"] >= (1 << E), (name, costs["min_product"], E)
        assert costs["min_ceiling"] >= E, (name, costs["min_ceiling"], E)
        checked += 1
        entry = {
            "name": name,
            "n": H.n,
            "active": info["active_count"],
            "alpha_active": info["alpha_active"],
            "E": E,
            "min_product": costs["min_product"],
            "min_ceiling": costs["min_ceiling"],
        }
        if costs["min_product"] == (1 << E) and costs["min_ceiling"] == E:
            tight.append(entry)
        else:
            strict.append(entry)
    strict.sort(key=lambda e: (e["n"], e["name"]))
    return {
        "profile_enumeration_cases": len(enums),
        "exact_sizes_cases_checked": sizes_checked,
        "b2_profile_relaxation_rows": len(b2_rows),
        "exact_graphs_checked": checked,
        "tight_count": len(tight),
        "strict_count": len(strict),
        "tight_examples": [e["name"] for e in tight][:40],
        "strict_examples": strict[:20],
        "formula": "E(N,alpha) = 2N-3alpha if 3alpha<=N else ceil(3(N-alpha)/2)",
    }


def check_candidate_bound():
    rows = []
    equality = []
    failures = []
    for name, H in _catalog_graphs() + _named_solver_graphs():
        info = _active_info(H)
        nact = info["active_count"]
        alpha_act = info["alpha_active"]
        cand = 2 * nact - 3 * alpha_act
        costs = core.exact_graph_costs(
            H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
        )
        assert not costs["capped"]
        if cand > 0:
            assert costs["min_product"] >= (1 << cand), (name, costs["min_product"], cand)
            assert costs["min_ceiling"] >= cand, (name, costs["min_ceiling"], cand)
        ok = (cand <= 0) or (costs["min_product"] >= (1 << cand) and costs["min_ceiling"] >= cand)
        if not ok:
            failures.append(name)
        rows.append({
            "name": name,
            "active": nact,
            "alpha_active": alpha_act,
            "candidate": cand,
            "min_product": costs["min_product"],
            "min_ceiling": costs["min_ceiling"],
            "lower_bound_holds": ok,
        })
        if cand > 0 and costs["min_product"] == (1 << cand):
            equality.append(name)
    assert failures == []
    # explicit counterexamples to an upper-bound reading
    counterexamples = {}
    for label, H in (
        ("K2", core.complete_graph(2)),
        ("C4", core.cycle_graph(4)),
        ("C6", core.cycle_graph(6)),
        ("Petersen", core.petersen_graph()),
        ("W5", core.wheel5_graph()),
    ):
        info = _active_info(H)
        cand = 2 * info["active_count"] - 3 * info["alpha_active"]
        costs = core.exact_graph_costs(H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"])
        counterexamples[label] = {
            "N": info["active_count"],
            "alpha": info["alpha_active"],
            "candidate_2N_minus_3alpha": cand,
            "exact_min_product": costs["min_product"],
            "exact_min_ceiling": costs["min_ceiling"],
            "candidate_as_upper_bound_fails": costs["min_product"] > (1 << cand) if cand > 0 else True,
        }
    assert counterexamples["K2"]["candidate_2N_minus_3alpha"] == 1
    assert counterexamples["K2"]["exact_min_product"] == 4
    assert counterexamples["C6"]["candidate_2N_minus_3alpha"] == 3
    assert counterexamples["C6"]["exact_min_product"] == 64
    return {
        "graphs_checked": len(rows),
        "all_lower_bound_checks_passed": failures == [],
        "equality_count": len(equality),
        "equality_examples": sorted(equality)[:40],
        "counterexamples_to_upper_bound": counterexamples,
        "non_tightness_example": {
            "graph": "C6",
            "candidate_lower_bound": 3,
            "profile_E_lower_bound": 5,
            "exact_min_ceiling": 6,
            "exact_min_product": 64,
        },
    }


def check_exact_small_graph_catalog():
    # solver agreement with exhaustive enumeration for n <= 4 (both cost modes)
    agreement = 0
    for n in range(0, 5):
        for H in core.unlabeled_graphs(n):
            assigns = core.enumerate_feasible_assignments(
                H, limit=CAPS["feasible_assignment_enumeration_cap"]
            )
            bf_log = None
            bf_ceil = None
            for a in assigns:
                prod = 1
                ceil = 0
                for m in a:
                    q = core.Q_OF_MASK[m]
                    prod *= q
                    ceil += core.ceil_log2(q)
                if bf_log is None or prod < bf_log:
                    bf_log = prod
                if bf_ceil is None or ceil < bf_ceil:
                    bf_ceil = ceil
            costs = core.exact_graph_costs(
                H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
            )
            assert costs["min_product"] == bf_log, (n, H.edges)
            assert costs["min_ceiling"] == bf_ceil, (n, H.edges)
            agreement += 1
    # weighted solver agreement with exhaustive enumeration for n <= 3
    weighted_agreement = 0
    for n in range(0, 4):
        for H in core.unlabeled_graphs(n):
            weights = tuple(1 + i for i in range(n))
            assigns = core.enumerate_feasible_assignments(
                H, limit=CAPS["feasible_assignment_enumeration_cap"]
            )
            bf = None
            for a in assigns:
                prod = 1
                for v, m in enumerate(a):
                    prod *= core.Q_OF_MASK[m] ** weights[v]
                if bf is None or prod < bf:
                    bf = prod
            res = core.exact_min_assignment(
                H, "log", weights=weights,
                cap_nodes=CAPS["exact_solver_node_cap_per_graph"],
            )
            assert res["min_product"] == bf, (n, H.edges, weights)
            weighted_agreement += 1
    # fpm criterion vs exact rational BFS on all unlabeled n <= 5
    fpm_agreement = 0
    for n in range(0, 6):
        for H in core.unlabeled_graphs(n):
            crit = core.fpm_criterion(H)
            bfs = core.fractional_perfect_matching_exists(H)
            assert crit == bfs, (n, H.edges, crit, bfs)
            fpm_agreement += 1
    catalog_rows = []
    for name, H in _catalog_graphs():
        row = _graph_row(H)
        row["name"] = name
        assert row["solver_capped"] is False
        assert row["binary_cap_feasible"] == row["three_colorable"]
        catalog_rows.append(row)
    named_rows = []
    for name, H in _named_solver_graphs():
        row = _graph_row(H)
        row["name"] = name
        assert row["solver_capped"] is False
        named_rows.append(row)
    # Heawood invariants (full unrestricted exact solver not run: capped at declared cap)
    heawood = core.heawood_graph()
    heawood_row = {
        "name": "Heawood",
        "n": heawood.n,
        "m": heawood.m,
        "alpha": core.independence_number(heawood),
        "chromatic_number": core.chromatic_number(heawood),
        "girth": core.girth(heawood),
        "binary_cap_feasible": core.binary_cap_result(heawood)["feasible"],
        "binary_cap_min_product": core.binary_cap_result(heawood)["min_product"],
        "full_exact_solver_run": False,
        "reason": "exact unrestricted search exceeds declared node/time budget; binary cap certified",
    }
    assert heawood_row["alpha"] == 7 and heawood_row["chromatic_number"] == 2
    assert heawood_row["girth"] == 6
    assert heawood_row["binary_cap_min_product"] == (1 << 14)
    return {
        "unlabeled_catalog_count_by_n": {str(n): len(core.unlabeled_graphs(n)) for n in range(6)},
        "catalog_total": len(catalog_rows),
        "named_solver_total": len(named_rows),
        "solver_vs_exhaustive_agreement_n_le_4": agreement,
        "weighted_solver_vs_exhaustive_agreement_n_le_3": weighted_agreement,
        "fpm_criterion_vs_exact_bfs_agreement": fpm_agreement,
        "unbalanced_same_min_all_log": all(r["no_unbalanced_same_min_log"] for r in catalog_rows + named_rows),
        "unbalanced_same_min_all_ceil": all(r["no_unbalanced_same_min_ceil"] for r in catalog_rows + named_rows),
        "catalog_rows": catalog_rows,
        "named_rows": named_rows,
        "heawood": heawood_row,
    }


def check_unbalanced_and_weighted():
    # compatibility structure already checked; record representative masks
    reps = {}
    for kind in core.KIND_ORDER:
        m = [x for x in core.MASK_LIST if core.KIND_OF_MASK[x] == kind][0]
        compat = [x for x in core.MASK_LIST if (m & x) == 0]
        reps[kind] = {
            "representative_mask": m,
            "mask": m,
            "q": core.Q_OF_MASK[m],
            "collision_size": core.SIZE_OF_MASK[m],
            "compatible_mask_count": len(compat),
            "compatible_kinds": sorted({core.KIND_OF_MASK[x] for x in compat}),
        }
    assert reps["constant"]["compatible_mask_count"] == 1
    assert reps["discrete"]["compatible_mask_count"] == 15
    assert reps["singleton_pair"]["compatible_mask_count"] == 10
    assert reps["balanced_binary"]["compatible_mask_count"] == 7
    assert reps["unbalanced_binary"]["compatible_mask_count"] == 4
    assert reps["unbalanced_binary"]["compatible_kinds"] == ["discrete", "singleton_pair"]
    # exhaustive n <= 4: no optimal assignment uses unbalanced (log and ceil)
    opt_uses_unbalanced_log = 0
    opt_uses_unbalanced_ceil = 0
    optimal_assignments = 0
    for n in range(0, 5):
        for H in core.unlabeled_graphs(n):
            assigns = core.enumerate_feasible_assignments(
                H, limit=CAPS["feasible_assignment_enumeration_cap"]
            )
            vals = []
            for a in assigns:
                prod = 1
                ceil = 0
                unb = False
                for m in a:
                    q = core.Q_OF_MASK[m]
                    prod *= q
                    ceil += core.ceil_log2(q)
                    if core.KIND_OF_MASK[m] == "unbalanced_binary":
                        unb = True
                vals.append((prod, ceil, unb))
            min_log = min(v[0] for v in vals)
            min_ceil = min(v[1] for v in vals)
            for prod, ceil, unb in vals:
                if prod == min_log:
                    optimal_assignments += 1
                    if unb:
                        opt_uses_unbalanced_log += 1
                if ceil == min_ceil and unb:
                    opt_uses_unbalanced_ceil += 1
    assert opt_uses_unbalanced_log == 0 and opt_uses_unbalanced_ceil == 0
    # exclusion of unbalanced on all catalog + named solver graphs, both conventions
    exclusion_mismatches = []
    for name, H in _catalog_graphs() + _named_solver_graphs():
        full = core.exact_graph_costs(
            H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
        )
        for mode in ("log", "ceil"):
            noun = core.exact_min_assignment(
                H, mode, allowed_masks=core.NO_UNBALANCED_MASKS,
                cap_nodes=CAPS["exact_solver_node_cap_per_graph"],
            )
            assert not noun["capped"]
            key = "min_product" if mode == "log" else "min_ceiling"
            if full[key] != noun[key]:
                exclusion_mismatches.append([name, mode, full[key], noun[key]])
    assert exclusion_mismatches == []
    # weighted bounds on all unlabeled n <= 5 with deterministic weights (1,2,...,n)
    weighted_checked = 0
    weighted_samples = {}
    for n in range(0, 6):
        for H in core.unlabeled_graphs(n):
            weights = tuple(1 + i for i in range(n))
            w_total = sum(weights)
            alpha_w = core.independence_number(H, weights)
            res_log = core.exact_min_assignment(
                H, "log", weights=weights,
                cap_nodes=CAPS["exact_solver_node_cap_per_graph"],
            )
            res_ceil = core.exact_min_assignment(
                H, "ceil", weights=weights,
                cap_nodes=CAPS["exact_solver_node_cap_per_graph"],
            )
            assert not res_log["capped"] and not res_ceil["capped"]
            a = res_log["assignment"]
            weighted_a_sum = sum(
                weights[v] * core.A_OF_Q4[core.Q_OF_MASK[a[v]]] for v in range(n)
            )
            assert weighted_a_sum <= 6 * alpha_w, (n, H.edges, weighted_a_sum, alpha_w)
            exp = 2 * w_total - 3 * alpha_w
            if exp > 0:
                assert res_log["min_product"] >= (1 << exp), (n, H.edges, exp, res_log["min_product"])
                assert res_ceil["min_ceiling"] >= exp, (n, H.edges, exp, res_ceil["min_ceiling"])
            weighted_checked += 1
            if n == 4 and H.m == 6:
                weighted_samples["K4_weights_1_2_3_4"] = {
                    "weights": list(weights),
                    "weighted_alpha": alpha_w,
                    "weighted_bound": exp,
                    "min_product": res_log["min_product"],
                    "min_ceiling": res_ceil["min_ceiling"],
                }
    return {
        "representatives": reps,
        "no_strict_pointwise_dominated_pairs": True,
        "exhaustive_optimal_assignments_n_le_4": optimal_assignments,
        "optimal_using_unbalanced_log": opt_uses_unbalanced_log,
        "optimal_using_unbalanced_ceil": opt_uses_unbalanced_ceil,
        "unbalanced_exclusion_mismatches": exclusion_mismatches,
        "unbalanced_elimination_status": "verified finitely (n<=5 exhaustive + named); general proof open",
        "weighted_graphs_checked": weighted_checked,
        "weighted_samples": weighted_samples,
        "weighted_bound": "C_w(H) >= 2W - 3*alpha_w(H) via sum_v w_v a(q_v) <= 6*alpha_w",
    }


def check_high_girth_local_global():
    subset_checks = 0
    local_cert_checks = 0
    examples = {}
    graphs = _catalog_graphs() + [(name, H) for name, H in core.named_graph_catalog()]
    for name, H in graphs:
        g = core.girth(H)
        threshold = H.n + 1 if g is None else g
        subsets_checked_here = 0
        for mask in range(1 << H.n):
            size = mask.bit_count()
            if size == 0 or size >= threshold:
                continue
            if subset_checks >= CAPS["high_girth_subset_enumeration_cap"]:
                break
            verts = [v for v in range(H.n) if (mask >> v) & 1]
            HS, _ = core.induced_subgraph(H, verts)
            assert core.is_forest(HS), (name, verts, "induced subgraph not forest")
            subset_checks += 1
            subsets_checked_here += 1
            if size <= 4 and H.n <= 10:
                bcap = core.binary_cap_result(HS)
                assert bcap["feasible"], (name, verts)
                assert bcap["min_product"] == (1 << len(HS.nonisolated()))
                assert bcap["min_product"] <= (1 << size)
                local_cert_checks += 1
        if subsets_checked_here:
            examples.setdefault(name, {"girth": g, "subsets_checked": subsets_checked_here})
    # illustrative finite named examples (these do NOT show the asymptotic factor 2)
    illustrate = {}
    for name, H in (("Petersen", core.petersen_graph()), ("Heawood", core.heawood_graph()),
                    ("C5", core.cycle_graph(5)), ("C6", core.cycle_graph(6))):
        info = _active_info(H)
        alpha = core.independence_number(H)
        E = core.profile_exponent_closed_form(info["active_count"], info["alpha_active"]) if info["active_count"] else 0
        entry = {
            "n": H.n,
            "girth": core.girth(H),
            "alpha": alpha,
            "alpha_over_n": _frac_str(Fraction(alpha, H.n)),
            "profile_E": E,
            "binary_cap_product": core.binary_cap_result(H)["min_product"],
        }
        if H.n <= 11:
            costs = core.exact_graph_costs(H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"])
            entry["exact_min_product"] = costs["min_product"]
            entry["exact_min_ceiling"] = costs["min_ceiling"]
        illustrate[name] = entry
    return {
        "induced_subset_forest_checks": subset_checks,
        "local_binary_cap_certificates": local_cert_checks,
        "examples_by_graph": {k: v for k, v in sorted(examples.items())},
        "illustrative_finite_graphs": illustrate,
        "cited_existence": {
            "LPS1988": (
                "connected (p+1)-regular Ramanujan graphs with girth growing in n; "
                "with Hoffman bound alpha/n <= 2*sqrt(d-1)/d -> 0 as d=p+1 -> infinity"
            ),
            "FRIEDMAN2008": "random d-regular graphs have nontrivial eigenvalues <= 2*sqrt(d-1)+o(1)",
            "ERDOS1959": "probabilistic existence of arbitrarily large girth and chromatic number",
        },
        "proved_scope": (
            "girth>k => every induced <=k subgraph is a forest => local uniform binary cap cost "
            "<= 1 bit/vertex; global C_log >= E(N,alpha) and >= 2N-3alpha when alpha<=N/3, so "
            "global cost/vertex -> 2 along cited families with girth>k and alpha/N->0"
        ),
        "scope_limits": (
            "Does not separate overlapping marginal hierarchies; does not provide new global "
            "independence-number bounds (uses cited alpha/N->0 existence); finite graphs with "
            "girth>k do not themselves attain ratio 2 (e.g. Petersen alpha/N=2/5, Heawood 1/2)."
        ),
    }


def check_b2_local_and_global_collision():
    coordinate_certificates = {}
    for b in (2, 3, 4):
        rows, cols = core.row_column_partitions(b)
        states = b * b
        ok, witness, counts = core.pairwise_meet_discrete([rows, cols], states)
        assert ok, (b, witness)
        assert counts == [b, b], (b, counts)
        coordinate_certificates[str(b)] = {
            "states": states,
            "row_class_count": len(set(rows)),
            "column_class_count": len(set(cols)),
            "meet_discrete": ok,
            "cost_bits_per_vertex_log2_b": core.ceil_log2(b) if (b & (b - 1)) == 0 else None,
        }
    # forest local certificate: bipartite alternating row/column assignment
    forest_bounds = {}
    for b in (2, 3, 4):
        for label, H in (
            ("P4", core.path_graph(4)),
            ("star_K1_3", core.star_graph(3)),
            ("star_K1_4", core.star_graph(4)),
            ("C6_is_not_forest", core.cycle_graph(6)),
        ):
            if label.endswith("not_forest"):
                continue
            rows, cols = core.row_column_partitions(b)
            # bipartition via 2-coloring
            color = [-1] * H.n
            stack = [0]
            color[0] = 0
            while stack:
                v = stack.pop()
                for u in H.neighbors(v):
                    if color[u] == -1:
                        color[u] = 1 - color[v]
                        stack.append(u)
            assignment = [rows if color[v] == 0 else cols for v in range(H.n)]
            for u, v in H.edges:
                combined = set(zip(assignment[u], assignment[v]))
                assert len(combined) == b * b
            for v in range(H.n):
                assert len(set(assignment[v])) == b
            forest_bounds["b%d_%s" % (b, label)] = {
                "vertices": H.n,
                "cost_bits": H.n * core.ceil_log2(b) if (b & (b - 1)) == 0 else None,
                "classes_per_vertex": b,
                "meet_discrete_all_edges": True,
            }
    # exact collision constants c_b
    constants = {}
    for b in CAPS["b2_collision_constant_b_range"]:
        info = core.best_collision_constant_b(b)
        states = b * b
        pairs_total = info["pairs_total"]
        # verify pointwise inequality for every q by exact rational power comparison
        pointwise_ok = True
        for q in range(1, states + 1):
            aq = core.a_b(q, states, pairs_total)
            r = Fraction(states, q)
            if r == 1 or aq == 0:
                continue
            # log2(r)/aq <= log2(r_best)/a_best
            cmp = core._cmp_log_ratio(aq, r, info["a"], info["r"])
            if cmp > 0:
                pointwise_ok = False
        assert pointwise_ok, b
        constants[str(b)] = {
            "best_q": info["q"],
            "a_min_collision": info["a"],
            "r": _frac_str(info["r"]),
            "K": _frac_str(info["K"]),
            "pairs_total": pairs_total,
            "bound": info["bound_description"],
            "pointwise_inequality_verified_for_all_q": pointwise_ok,
        }
    # b=2 constants coincide with 2N-3alpha
    assert constants["2"]["best_q"] == 2 and constants["2"]["a_min_collision"] == 2
    assert constants["2"]["K"] == "3"
    assert constants["4"]["best_q"] == 8 and constants["4"]["a_min_collision"] == 8
    assert constants["4"]["K"] == "15"
    # b=2 profile_relaxation_b vs profile_relaxation agreement
    agreement = 0
    for N in range(1, 7):
        for alpha in range(1, N + 1):
            for mode in ("log", "ceil"):
                r1 = core.profile_relaxation_b(N, 2, alpha, cost_mode=mode)
                r2 = core.profile_relaxation(N, alpha, cost_mode=mode)
                assert not r1["capped"]
                assert r1["min_value"] == r2["min_value"], (N, alpha, mode)
                agreement += 1
    # bounded b=3, b=4 profile relaxations
    b_profiles = {}
    for b, N, alpha in ((3, 4, 1), (4, 4, 1), (4, 5, 1), (4, 6, 1), (4, 7, 1)):
        for mode in ("log", "ceil"):
            r = core.profile_relaxation_b(N, b, alpha, cost_mode=mode)
            assert not r["capped"]
            b_profiles["b%d_N%d_alpha%d_%s" % (b, N, alpha, mode)] = {
                "min_value": r["min_value"],
                "optimal_profile_counts": r["optimal_profile_counts"],
                "collision_budget": r["collision_budget"],
            }
    return {
        "coordinate_partitions": coordinate_certificates,
        "forest_local_certificates": forest_bounds,
        "collision_constants": constants,
        "b2_profile_agreement_cases": agreement,
        "b_profile_relaxations": b_profiles,
    }


def check_t_copy_joint_encoding():
    construction = {}
    for t in range(1, CAPS["gf_t_max"] + 1):
        assert core.gf_is_field(t), t
        parts = core.gf_projective_direction_partitions(t)
        q = 1 << t
        states = q * q
        assert len(parts) == q + 1, (t, len(parts))
        ok, witness, counts = core.pairwise_meet_discrete(parts, states)
        assert ok, (t, witness)
        assert set(counts) == {q}, (t, set(counts))
        assert all(len(set(p)) == q for p in parts)
        entry = {
            "t": t,
            "b": q,
            "states": states,
            "direction_count": len(parts),
            "class_count_per_partition": q,
            "cost_bits_per_vertex": t,
            "pairwise_meet_discrete": ok,
        }
        if t == 1:
            masks = {core.collision_mask_of_partition(p) for p in parts}
            assert masks == set(core.BALANCED_BINARY_MASKS), masks
            entry["collision_masks_match_three_balanced_matchings"] = sorted(masks)
        construction[str(t)] = entry
    # Bush-type bound m <= q+1 from averaging inequality (exact integer cross-multiplication)
    bush = {}
    for q in (2, 4, 8, 16):
        # m/q <= 1 + (m-1)/q^2  =>  m*(q-1) <= q^2-1  => m <= q+1
        m = q + 1
        assert m * (q - 1) <= q * q - 1
        assert (m + 1) * (q - 1) > q * q - 1
        bush[str(q)] = {"max_pairwise_orthogonal_q_class_partitions": m}
    # uniform b-class cap: (b+1)-colorable => feasible via direction assignment
    uniform_cap = {}
    for q, H_list in (
        (2, [("K2", core.complete_graph(2)), ("K3", core.complete_graph(3)), ("K4", core.complete_graph(4))]),
        (4, [("K3", core.complete_graph(3)), ("K4", core.complete_graph(4)), ("K5", core.complete_graph(5))]),
    ):
        parts = core.gf_projective_direction_partitions(1 if q == 2 else 2)
        for label, H in H_list:
            chi = core.chromatic_number(H)
            entry = {"chromatic_number": chi, "b": q}
            if chi <= q + 1:
                # assign distinct directions to vertices (proper coloring by direction index)
                assignment = [parts[v] for v in range(H.n)]
                for u, v in H.edges:
                    combined = set(zip(assignment[u], assignment[v]))
                    assert len(combined) == q * q, (q, label)
                entry["constructive_assignment_feasible"] = True
                entry["cost_bits"] = H.n * (1 if q == 2 else 2)
            else:
                entry["constructive_assignment_feasible"] = False
            uniform_cap["b%d_%s" % (q, label)] = entry
    # fpm lower bound at b=2 on all fpm catalog/named graphs
    fpm_rows = []
    for name, H in _catalog_graphs() + _named_solver_graphs():
        if not core.fpm_criterion(H):
            continue
        info = _active_info(H)
        costs = core.exact_graph_costs(
            H, cap_nodes=CAPS["exact_solver_node_cap_per_graph"]
        )
        assert not costs["capped"]
        assert costs["min_product"] >= (1 << H.n), (name, costs["min_product"], H.n)
        exact_equality = (costs["min_product"] == (1 << H.n)) and (core.chromatic_number(H) <= 3)
        if core.chromatic_number(H) <= 3:
            assert costs["min_product"] == (1 << H.n)
        fpm_rows.append({
            "name": name,
            "n": H.n,
            "alpha": core.independence_number(H),
            "chromatic_number": core.chromatic_number(H),
            "min_product": costs["min_product"],
            "fpm_lower_bound_product": 1 << H.n,
            "equality_at_chi_le_3": exact_equality,
        })
    # b=4 t-copy exact and bounded clique values
    tcopy = {}
    k4parts = core.gf_projective_direction_partitions(2)
    for n in (3, 4, 5, 6, 7):
        H = core.complete_graph(n)
        alpha = core.independence_number(H)
        fpm_lower_product = (4 ** n)  # |V| log2 b = 2n bits
        profile = core.profile_relaxation_b(n, 4, alpha, cost_mode="log")
        assert not profile["capped"]
        if n <= 5:
            # construct with n directions, all q=4
            assignment = [k4parts[v] for v in range(n)]
            for u, v in H.edges:
                assert len(set(zip(assignment[u], assignment[v]))) == 16
            construct_product = 4 ** n
            assert construct_product == fpm_lower_product
            tcopy["K%d" % n] = {
                "n": n,
                "chromatic_number": n,
                "fpm_lower_product": fpm_lower_product,
                "constructive_product": construct_product,
                "profile_relaxation_product": profile["min_value"],
                "exact": True,
                "exact_bits": 2 * n,
            }
        else:
            # 5 spread directions + (n-5) discrete q=16 vertices
            assignment = [k4parts[v] for v in range(5)] + [("discrete",)] * (n - 5)
            # verify spread directions pairwise orthogonal
            for i in range(5):
                for j in range(i + 1, 5):
                    assert len(set(zip(assignment[i], assignment[j]))) == 16
            # compatibility of discrete partition with all: collision empty
            upper_product = (4 ** 5) * (16 ** (n - 5))
            tcopy["K%d" % n] = {
                "n": n,
                "chromatic_number": n,
                "fpm_lower_product": fpm_lower_product,
                "profile_relaxation_product": profile["min_value"],
                "constructive_upper_product": upper_product,
                "exact": False,
                "product_interval": [profile["min_value"], upper_product],
            }
            assert profile["min_value"] <= upper_product
    assert tcopy["K4"]["exact_bits"] == 8
    assert tcopy["K5"]["exact_bits"] == 10
    assert tcopy["K6"]["product_interval"] == [10000, 16384]
    assert tcopy["K7"]["product_interval"] == [108000, 262144]
    return {
        "gf_projective_construction": construction,
        "bush_type_upper_bound": bush,
        "uniform_cap_construction": uniform_cap,
        "fpm_graph_rows": fpm_rows,
        "fpm_equality_graphs": [r["name"] for r in fpm_rows if r["equality_at_chi_le_3"]],
        "t_copy_b4_cliques": tcopy,
        "proved_vs_open": {
            "proved": [
                "GF(2^t) projective directions give 2^t+1 pairwise orthogonal 2^t-class partitions",
                "Bush-type averaging bound m <= q+1 for pairwise orthogonal q-class partitions of q^2 points",
                "uniform q-class cap feasible whenever H is (q+1)-colorable",
                "b=2 uniform binary cap feasible iff H is 3-colorable (orthogonality graph G_2 = K_3)",
                "fractional perfect matching lower bound C_b(H) >= |V| log2 b",
                "C_b(H) = t|V| exactly for fpm graphs with chi(H) <= 2^t+1",
                "K_n with n >= b+2 has C_b(K_n) > t*n (clique + Bush bound)",
                "exact b=4 clique values K3=6, K4=8, K5=10 bits",
            ],
            "open": [
                "whether feasibility under uniform q=b cap equals (b+1)-colorability for b>=4 "
                "(i.e. whether chromatic number of the b-class orthogonality graph G_b is b+1)",
                "exact C_4(K6) with 10000 <= P* <= 16384 (13 < C <= 14 bits)",
                "exact C_4(K7) with 108000 <= P* <= 262144",
                "exact C_b(H) for fpm graphs with chi(H) > b+1 in general",
                "existence of q+1 pairwise orthogonal q-class partitions of q^2 points for non-prime-power q",
                "whether nonlinear mixed partitions improve collision/profile bounds in general",
            ],
        },
    }


def check_primary_sources_ledger():
    keys = [s["key"] for s in STARTUP_PROVENANCE["sources"]]
    for key in ("LPS1988", "HOFFMAN1970", "FRIEDMAN2008", "ERDOS1959", "BUSH1952"):
        matches = [s for s in STARTUP_PROVENANCE["sources"] if s["key"] == key]
        assert len(matches) == 1, key
        s = matches[0]
        assert s["authors"] and s["title"] and s["venue"] and s["theorem"] and s["caveat"]
    assert STARTUP_PROVENANCE["searches"] == []
    return {
        "source_keys": keys,
        "search_ids": [],
        "note": "no live search tool available; no fabricated response ids",
        "sources": STARTUP_PROVENANCE["sources"],
    }


CHECK_FUNCTIONS = [
    ("provenance_contract", check_provenance_contract),
    ("collision_catalog", check_collision_catalog),
    ("binary_cap_three_coloring", check_binary_cap_three_coloring),
    ("collision_inequality", check_collision_inequality),
    ("profile_relaxation", check_profile_relaxation),
    ("candidate_bound", check_candidate_bound),
    ("exact_small_graph_catalog", check_exact_small_graph_catalog),
    ("unbalanced_and_weighted", check_unbalanced_and_weighted),
    ("high_girth_local_global", check_high_girth_local_global),
    ("b2_local_and_global_collision", check_b2_local_and_global_collision),
    ("t_copy_joint_encoding", check_t_copy_joint_encoding),
    ("primary_sources_ledger", check_primary_sources_ledger),
]


def build_checks():
    checks = []
    failed = []
    for name, fn in CHECK_FUNCTIONS:
        try:
            results = fn()
            checks.append({"name": name, "passed": True, "results": results})
        except Exception as exc:  # record failure for deterministic runner
            checks.append({
                "name": name,
                "passed": False,
                "error": "%s: %s" % (type(exc).__name__, str(exc)),
            })
            failed.append(name)
    return checks, failed
