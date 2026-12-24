"""Definitions, theorems and deterministic exact checks for Round 20 graph theory."""

from __future__ import annotations

from itertools import combinations, product

from . import core


class CheckFailure(Exception):
    """Raised when a deterministic check fails."""


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


CAPS = {
    "state_count": 15,
    "pairs_count": 6,
    "matchings_count": 3,
    "max_unlabeled_atlas_vertices": 5,
    "unlabeled_atlas_graph_counts": {"1": 1, "2": 2, "3": 4, "4": 11, "5": 34},
    "max_bruteforce_vertices": 4,
    "bruteforce_assignment_cap": 15 ** 4,
    "branch_bound_node_cap": 2000000,
    "branch_bound_atlas_total_node_cap": 2000000,
    "max_cycle_dp_vertices": 12,
    "max_path_dp_vertices": 10,
    "max_complete_graph_vertices": 9,
    "max_alpha_exact_vertices": 11,
    "max_color_backtracking_node_cap": 2000000,
    "max_collision_budget_dp_m": 12,
    "max_selected_bipartite_sum_vertices": 8,
    "max_mycielski_levels_checked": 2,
    "notes": (
        "All searches are bounded exact finite computations. Bounded atlas and colouring "
        "certificates establish only the declared finite instances; analytic proofs in notes.md "
        "cover the all-m theorems."
    ),
}

DEFINITIONS = {
    "domain": "X = {0,1,2,3}; input states are the four points of X.",
    "message": (
        "A message on a vertex/edge is a partition pi of X, identified with its class map "
        "m: X -> image(m); q(pi) = number of classes = |image(m)|."
    ),
    "collision_set": (
        "C(pi) = {{x,y} subset X : x != y and pi(x)=pi(y)}, a subset of the 6 unordered "
        "input pairs. The map pi -> C(pi) is injective on the 15 partitions of X."
    ),
    "four_state_graph_model": (
        "A finite simple graph H=(V,E) with one partition pi_v of X per vertex v. "
        "An edge uv in E requires meet(pi_u, pi_v) = discrete, equivalently C(pi_u) and "
        "C(pi_v) are disjoint as sets of input pairs."
    ),
    "realization_and_cost": (
        "A realization is a feasible assignment pi: V -> Partitions(X). Exact cost is the "
        "integer product P(pi) = prod_v q(pi_v); the bit cost is log2 P(pi) = sum_v log2 q(pi_v), "
        "represented symbolically as a + b*log2(3) with a,b in Z_{>=0}. P*(H) is the minimum "
        "integer product over realizations; the model is always feasible via all-discrete "
        "messages (P <= 4^|V|)."
    ),
    "binary_cap": (
        "Uniform binary cap: every vertex carries a partition with q(pi_v) <= 2. The induced "
        "compatibility graph on q <= 2 states determines feasibility (see theorem T10)."
    ),
    "compatibility_graph": (
        "C_15 has the 15 partitions as vertices, with adjacency (including the loop at the "
        "discrete state) when collision sets are disjoint. Realizations on H are exactly "
        "weighted graph homomorphisms H -> C_15."
    ),
    "alpha_and_bounds": (
        "alpha(H) is the independence number of H; nu(H) is the maximum matching size. "
        "For every realization, S_p = {v : p in C(pi_v)} is an independent set for each of the "
        "6 input pairs p, giving sum_v a(pi_v) <= 6*alpha(H) and the collision-alpha bound "
        "log2 P >= 2|V| - 3*alpha(H). The sharp collision-budget relaxation replaces a(pi_v) by "
        "a_min(q_v) = (6,2,1,0) for q=1,2,3,4."
    ),
    "exact_arithmetic": (
        "Python int only; every log2 comparison is reduced to exact integer exponentiation "
        "(3^b >= 2^c) or exact integer products. No floats, no RNG, no clock, no third-party "
        "library, no sibling-lane import. Caps are declared in CAPS."
    ),
}

PROVENANCE = {
    "starting_snapshot": "2fa96cc",
    "external_retrieval": (
        "No external web/source tool was available in this worker allowlist, so no search ids "
        "or external theorem quotations are claimed. Every quantitative statement in this lane "
        "is either proved in notes.md or checked by an exact finite certificate in sections.py."
    ),
    "classical_background_only": (
        "Koenig's bipartite matching/vertex-cover equality (used to identify nu = m - alpha on "
        "bipartite graphs), Mycielski's chromatic-number recurrence, and Erdos high-girth "
        "existence are named classical context; the Mycielski proof is included self-contained "
        "in notes.md, and no unverified external bound is used as lane evidence."
    ),
    "independent_cross_checks": (
        "Brute-force enumeration and branch-and-bound agree on all unlabeled graphs with "
        "m <= 4; forests are cross-checked by tree DP and the bipartite formula; cycles by "
        "cycle DP and the cycle formula; complete graphs by clique enumeration and the alpha "
        "bound; binary-cap feasibility by exact backtracking and 3-colourability."
    ),
}

THEOREMS = [
    {
        "id": "T1",
        "title": "Four-state partition and collision catalogue",
        "status": "proved",
        "statement": (
            "There are Bell(4)=15 partitions of X: 1 constant (a=6), 4 unbalanced binary "
            "(block sizes 3+1, a=3), 3 balanced binary (2+2, a=2), 6 ternary (2+1+1, a=1), "
            "1 discrete (a=0). The collision map is injective. The 6 input pairs partition into "
            "3 complementary perfect matchings M1,M2,M3, which are exactly the collision sets "
            "of the balanced binary states; every unbalanced triangle contains one edge from "
            "each matching. Under S4 the orbits have sizes 1,4,3,6,1. In C_15 the only loop is "
            "at the discrete state; compatibility degrees by type are 1,4,7,10,14 for "
            "constant, unbalanced, balanced, ternary, discrete respectively; the non-discrete "
            "states have a unique maximum clique of size 6, namely all six ternary states; the "
            "q<=2 induced graph is K3 on the balanced states plus 5 isolated states."
        ),
    },
    {
        "id": "T2",
        "title": "Weighted pointwise collision inequality",
        "status": "proved",
        "statement": (
            "For every partition pi of the 4-set, q(pi)^2 * 2^{a(pi)} >= 16, equivalently "
            "log2 q(pi) + a(pi)/2 >= 2. Equality holds exactly for the 3 balanced binary "
            "partitions and the discrete partition. Unbalanced binary (4*8=32), ternary "
            "(9*2=18) and constant (1*64=64) are strict. Hence every realization satisfies "
            "log2 P >= 2|V| - (1/2) sum_v a(pi_v)."
        ),
    },
    {
        "id": "T3",
        "title": "Collision-alpha lower bound (candidate 2|V|-3 alpha(H))",
        "status": "proved",
        "statement": (
            "For every simple graph H and realization pi, for each input pair p the set "
            "S_p={v: p in C(pi_v)} is independent in H, so |S_p| <= alpha(H) and "
            "sum_v a(pi_v) = sum_p |S_p| <= 6 alpha(H). Combining with T2 gives "
            "log2 P >= 2|V| - 3 alpha(H). The candidate 2|V|-3 alpha(H) is therefore TRUE "
            "as a universal lower bound. It is vacuous when 2|V|<=3 alpha(H)."
        ),
    },
    {
        "id": "T4",
        "title": "Equality characterization for the collision-alpha bound",
        "status": "proved",
        "statement": (
            "Equality log2 P = 2|V| - 3 alpha(H) holds iff every vertex is discrete or balanced "
            "binary and H contains three pairwise disjoint independent sets C1,C2,C3 each of "
            "size alpha(H); vertices in Ci carry matching Mi and all remaining vertices are "
            "discrete. In particular |V| >= 3 alpha(H). Complete graphs K_m (m>=3) and "
            "disjoint unions of cliques each of size >=3 attain equality. Verified exhaustively "
            "against exact optima for all unlabeled graphs with |V|<=5."
        ),
    },
    {
        "id": "T5",
        "title": "Sharp collision-budget relaxation and refutation of its converse",
        "status": "partially refuted",
        "statement": (
            "The exact integer minimum of prod q_v subject to sum_v a_min(q_v) <= 6 alpha(H) "
            "is 2^b with b = 2|V|-3 alpha(H) if 3 alpha(H)<=|V| and b = ceil(3(|V|-alpha(H))/2) "
            "otherwise; it is attained using only constants, balanced binary and discrete "
            "states (no ternary/unbalanced). It is a valid lower bound on P*(H), and it equals "
            "the candidate 2|V|-3 alpha(H) in the regime 3 alpha<=|V|. The converse/sufficiency "
            "is REFUTED: C4 has alpha=2, budget product 8 (profile 1 constant + 3 balanced "
            "binary), but P*(C4)=16; no feasible assignment has product<=8. Thus the weighted "
            "collision-budget characterization is necessary but not sufficient."
        ),
    },
    {
        "id": "T6",
        "title": "Matching lower bound and exact bipartite formula",
        "status": "proved",
        "statement": (
            "Every compatible pair of partitions has q_u q_v >= 4 (minimum 4, attained by "
            "disc/constant or by two distinct balanced matchings). Hence for any graph H, "
            "P*(H) >= 4^{nu(H)}. Conversely a maximum independent set I of size alpha gives a "
            "realization by constants on I and discrete on V\\I, of product 4^{|V|-alpha}. "
            "For bipartite H, nu(H)=|V|-alpha(H) (Koenig), so P*(H)=4^{|V|-alpha(H)}. This "
            "covers all forests, paths, even cycles, complete bipartite graphs and edgeless "
            "graphs."
        ),
    },
    {
        "id": "T7",
        "title": "Exact cycle formula",
        "status": "proved",
        "statement": (
            "For every cycle C_m with m>=3, P*(C_m)=2^m (bit cost m). Upper: cycles are "
            "3-colourable, so three balanced matchings give product 2^m. Lower: if some vertex "
            "is constant its two neighbours are discrete (factor >=2^4) and the remaining "
            "m-3 vertices form a path (factor >= 4^{floor((m-3)/2)}), giving at least 2^{m+1} "
            "for odd m; if no vertex is constant every q_v>=2, giving product >=2^m."
        ),
    },
    {
        "id": "T8",
        "title": "Exact complete-graph formula",
        "status": "proved",
        "statement": (
            "For K_m, P*(K_1)=1, P*(K_2)=4, and P*(K_m)=2^{2m-3} for m>=3. Upper: assign "
            "the three balanced matchings to three vertices and discrete to the remaining "
            "m-3 vertices, product 2^3*4^{m-3}=2^{2m-3}. Lower: alpha(K_m)=1 and T3 gives "
            "log2 P >= 2m-3. This recovers the standard four-state pairwise-injective values "
            "K_3=8, K_4=32, K_5=128, K_6=512, K_7=2048."
        ),
    },
    {
        "id": "T9",
        "title": "Component factorization and isolated vertices",
        "status": "proved",
        "statement": (
            "If H=H1 disjoint-union H2 then P*(H)=P*(H1)*P*(H2): constraints decouple and "
            "costs multiply, so minima multiply. In particular P*(H joined with K_1)=P*(H); "
            "an isolated vertex takes the constant partition q=1 in an optimum. The bound "
            "2|V|-3 alpha(H) however decreases by 1 bit per added isolated vertex because "
            "alpha increases by 1 while |V| increases by 1, so it becomes arbitrarily negative "
            "on K3 plus t isolates while P*=8 stays constant."
        ),
    },
    {
        "id": "T10",
        "title": "Uniform binary cap iff 3-colourability",
        "status": "proved",
        "statement": (
            "The induced compatibility graph on the 8 states with q<=2 is K3 on the three "
            "balanced binary states plus 5 isolated vertices (constant and 4 unbalanced). "
            "A graph H has a realization with q(pi_v)<=2 for every vertex iff H is "
            "3-colourable: non-isolated vertices cannot use isolated states of the target, "
            "so their states must be balanced matchings with adjacent vertices receiving "
            "distinct matchings (a 3-colouring), and conversely a 3-colouring gives the "
            "assignment. Isolated vertices may take a constant or any balanced state. The "
            "same equivalence holds with the constant state forbidden (q=2 exactly). If H is "
            "3-colourable with z isolated vertices, the binary-cap minimum product is "
            "2^{|V|-z}, achieved by constants on isolates and balanced states elsewhere."
        ),
    },
    {
        "id": "T11",
        "title": "Homomorphism and covering-array connections",
        "status": "proved",
        "statement": (
            "Realizations on H are exactly weighted graph homomorphisms H -> C_15. For H=K_m "
            "they are multisets of m pairwise collision-disjoint partitions, i.e. 4-row "
            "mixed-level arrays with pairwise column projections injective (two input rows "
            "agree in at most one coordinate). For binary balanced columns this is exactly "
            "an OA(4,3,2,2) (binary covering array strength 2, index 1, N=4), which explains "
            "the maximum of 3 binary columns. The unique maximum non-discrete clique of C_15 "
            "is the 6 ternary states (size 6); clique enumeration reproduces all K_m optima "
            "and the 2048 value at m=7 (3 balanced + 4 discrete)."
        ),
    },
    {
        "id": "T12",
        "title": "Dual/algorithmic characterization beyond exhaustive enumeration",
        "status": "proved",
        "statement": (
            "The finite-domain valued CSP admits exact polynomial algorithms on bounded "
            "treewidth: O(m*15^2) rooted tree DP for forests and O(m*15^3) fixed-boundary "
            "DP for cycles/unicyclic graphs (and path/cycle closed forms above). For general "
            "graphs an exact branch-and-bound uses the admissible lower bound combining "
            "per-vertex minimum allowed q with matching pair factors max(4, qmin_u qmin_v). "
            "Dual lower bounds are the alpha bound (independent sets S_p) and the sharp "
            "collision-budget integer program (T5). No polynomial general algorithm is "
            "claimed; binary-cap decision already contains 3-colourability."
        ),
    },
    {
        "id": "T13",
        "title": "Grotzsch/Mycielski local-vs-global and girth scope",
        "status": "proved",
        "statement": (
            "The Mycielski graph mu(G) is triangle-free when G is triangle-free, and satisfies "
            "chi(mu(G))=chi(G)+1 (self-contained proof in notes.md). Thus mu^t(C5) (t>=1) is "
            "connected, triangle-free, has chi=3+t, and is not 3-colourable, so its uniform "
            "binary cap is infeasible for every t>=1. Every radius-1 closed ball in a "
            "triangle-free graph is a star/tree, hence locally binary-cap feasible; this gives "
            "a scalable local-vs-global separation at radius 1. More generally if 2r+1 < girth(H) "
            "then every radius-r ball is a tree. The 11-vertex Grotzsch graph mu(C5) has girth "
            "4, alpha=5, is 4-chromatic and 4-critical (all vertex-deleted subgraphs are "
            "3-colourable); its exact optimum is P*=4096=2^12, separated from the alpha lower "
            "bound 2^7 and the sharp collision-budget bound 2^9."
        ),
    },
    {
        "id": "T14",
        "title": "High-girth scalable family scope",
        "status": "open",
        "statement": (
            "No scalable connected family with girth >=5 and infeasible binary cap is "
            "constructed in this lane; the Mycielski family above has girth 4 for t>=1. "
            "Classical Erdos high-girth high-chromatic existence is cited as context only, not "
            "as lane evidence; a bounded exact family/construction remains open. The finite "
            "local theorem (radius-r balls are trees when 2r+1<girth) is proved."
        ),
    },
    {
        "id": "T15",
        "title": "General exact minimum P*(H) characterization",
        "status": "open",
        "statement": (
            "Exact P*(H) is proved for complete graphs, bipartite graphs, cycles, and disjoint "
            "unions of those. A general closed form or polynomial algorithm for arbitrary H is "
            "open; binary-cap feasibility already encodes 3-colourability, and the gap between "
            "the sharp collision-budget bound and exact P* can be positive (C4, P5, Grotzsch)."
        ),
    },
    {
        "id": "T16",
        "title": "Unbalanced-binary elimination conjecture",
        "status": "conjectural",
        "statement": (
            "Unbalanced binary partitions have q=2 and a=3, are strictly slack in T2, have no "
            "compatible q<=2 neighbour, and are not subset-dominated among q<=2 states. "
            "Exhaustive checks on all unlabeled graphs with |V|<=5 show no graph whose optimum "
            "increases when unbalanced states are forbidden. Whether every graph admits an "
            "optimal realization without unbalanced binary partitions is open."
        ),
    },
]


def _check_partition_collision_catalogue():
    states = core.STATES
    require(len(states) == 15, "Bell(4) must be 15")
    type_counts = {}
    q_counts = {}
    a_counts = {}
    for st in states:
        type_counts[st["type"]] = type_counts.get(st["type"], 0) + 1
        q_counts[st["q"]] = q_counts.get(st["q"], 0) + 1
        a_counts[st["a"]] = a_counts.get(st["a"], 0) + 1
    require(
        type_counts
        == {
            "constant": 1,
            "unbalanced_binary": 4,
            "balanced_binary": 3,
            "ternary": 6,
            "discrete": 1,
        },
        "type census mismatch: %r" % (type_counts,),
    )
    require(q_counts == {1: 1, 2: 7, 3: 6, 4: 1}, "q census mismatch")
    require(a_counts == {0: 1, 1: 6, 2: 3, 3: 4, 6: 1}, "a census mismatch")
    collision_sets = [st["collisions"] for st in states]
    require(len(set(collision_sets)) == 15, "collision map must be injective")
    matching_sets = {tuple(tuple(p) for p in matching) for matching in core.MATCHINGS}
    balanced_sets = {st["collisions"] for st in states if st["type"] == "balanced_binary"}
    require(matching_sets == balanced_sets, "balanced states must be the 3 matchings")
    covered = set()
    for matching in core.MATCHINGS:
        for pair in matching:
            covered.add(tuple(pair))
    require(len(covered) == 6 and covered == set(core.ALL_PAIRS), "matchings must cover all 6 pairs")
    # each unbalanced triangle meets each matching in exactly one pair
    for st in states:
        if st["type"] == "unbalanced_binary":
            tset = set(st["collisions"])
            for matching in core.MATCHINGS:
                require(len(tset & set(matching)) == 1, "triangle must meet each matching once")
    orbits = core.s4_orbit_sizes()
    orbit_sizes = {o["type"]: o["size"] for o in orbits}
    require(
        orbit_sizes
        == {
            "constant": 1,
            "unbalanced_binary": 4,
            "balanced_binary": 3,
            "ternary": 6,
            "discrete": 1,
        },
        "S4 orbit sizes mismatch: %r" % (orbit_sizes,),
    )
    # compatibility graph statistics
    degrees_by_type = {}
    self_compatible = []
    for idx, st in enumerate(states):
        deg = sum(
            1 for j in range(15) if core.COMPAT[idx][j] and j != idx
        )
        degrees_by_type.setdefault(st["type"], []).append(deg)
        if core.COMPAT[idx][idx]:
            self_compatible.append(idx)
    require(self_compatible == [core.DISCRETE_INDEX], "only discrete is self-compatible")
    expected_deg = {
        "constant": [1],
        "unbalanced_binary": [4, 4, 4, 4],
        "balanced_binary": [7, 7, 7],
        "ternary": [10] * 6,
        "discrete": [14],
    }
    require(degrees_by_type == expected_deg, "degree census mismatch: %r" % (degrees_by_type,))
    for i in range(15):
        for j in range(15):
            require(core.COMPAT[i][j] == core.COMPAT[j][i], "compatibility must be symmetric")
    constant_idx = core.TYPE_INDICES["constant"][0]
    compat_constant = [
        j for j in range(15) if core.COMPAT[constant_idx][j] and j != constant_idx
    ]
    require(compat_constant == [core.DISCRETE_INDEX], "constant must be compatible only with discrete")
    for u in core.TYPE_INDICES["unbalanced_binary"]:
        for s in range(15):
            if core.STATES[s]["q"] <= 2:
                require(not core.COMPAT[u][s], "unbalanced must have no q<=2 compatible partner")
    non_disc_cliques = core.non_discrete_cliques()
    max_size = max(len(c) for c in non_disc_cliques)
    max_cliques = [c for c in non_disc_cliques if len(c) == max_size]
    require(max_size == 6, "max non-discrete clique must be 6")
    require(
        max_cliques == [core.TYPE_INDICES["ternary"]],
        "unique max non-discrete clique must be the six ternary states",
    )
    return (
        "15 states; balanced matchings partition 6 pairs; unique K6 ternary clique; "
        "only discrete loops; S4 orbits 1,4,3,6,1",
        {
            "type_counts": type_counts,
            "q_counts": {str(k): v for k, v in sorted(q_counts.items())},
            "a_counts": {str(k): v for k, v in sorted(a_counts.items())},
            "state_table": [
                {
                    "index": st["index"],
                    "rgs": list(st["rgs"]),
                    "blocks": [list(b) for b in st["blocks"]],
                    "q": st["q"],
                    "type": st["type"],
                    "collisions": [list(p) for p in st["collisions"]],
                    "a": st["a"],
                    "log2_cost_symbol": list(st["log2_cost"]),
                }
                for st in states
            ],
            "s4_orbits": [
                {"type": o["type"], "size": o["size"], "members": list(o["members"])}
                for o in orbits
            ],
            "unbalanced_meets_each_matching_once": True,
            "max_non_discrete_clique": list(core.TYPE_INDICES["ternary"]),
            "compatibility_degree_by_type": {
                k: sorted(v) for k, v in sorted(degrees_by_type.items())
            },
            "constant_compatible_only_with": compat_constant,
            "self_compatible": self_compatible,
        },
    )


def _check_weighted_inequality_and_alpha_bound():
    rows = []
    equality_types = []
    for st in core.STATES:
        q = st["q"]
        a = st["a"]
        lhs = (q * q) * (1 << a)
        require(lhs >= 16, "pointwise inequality failed at state %d" % st["index"])
        eq = lhs == 16
        if eq:
            equality_types.append(st["type"])
        rows.append(
            {
                "index": st["index"],
                "type": st["type"],
                "q": q,
                "a": a,
                "q_squared_times_2_pow_a": lhs,
                "equality": eq,
            }
        )
    require(
        sorted(set(equality_types)) == ["balanced_binary", "discrete"]
        and equality_types.count("balanced_binary") == 3
        and equality_types.count("discrete") == 1,
        "equality types must be exactly balanced binary and discrete",
    )
    min_pair_product = None
    attaining = []
    for i in range(15):
        for j in range(15):
            if core.COMPAT[i][j]:
                val = core.STATES[i]["q"] * core.STATES[j]["q"]
                if min_pair_product is None or val < min_pair_product:
                    min_pair_product = val
                    attaining = [(i, j)]
                elif val == min_pair_product:
                    attaining.append((i, j))
    require(min_pair_product == 4, "minimum compatible pair product must be 4")
    # selected graphs and equality cases
    selected = {}
    for name, m, edges in [
        ("K2", 2, core.complete_graph(2)),
        ("K3", 3, core.complete_graph(3)),
        ("K4", 4, core.complete_graph(4)),
        ("K5", 5, core.complete_graph(5)),
        ("C3", 3, core.cycle_graph(3)),
        ("C4", 4, core.cycle_graph(4)),
        ("C5", 5, core.cycle_graph(5)),
        ("P3", 3, core.path_graph(3)),
        ("K33", 6, core.complete_bipartite(3, 3)),
        ("K3_union_K3", 6, core.disjoint_union([(3, core.complete_graph(3)), (3, core.complete_graph(3))])[1]),
    ]:
        res = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
        require(not res["cap_hit"], "cap hit on %s" % name)
        P = res["min_product"]
        alpha = core.independence_number(m, edges)
        bits = core.alpha_bound_bits(m, alpha)
        sym = core.log2_symbol_for_assignment(res["assignment"])
        require(core.log2_ge_integer(sym, bits), "alpha bound failed on %s" % name)
        if bits >= 0:
            require(P >= (1 << bits), "integer alpha bound failed on %s" % name)
        else:
            require(P >= 1, "trivial alpha bound failed on %s" % name)
        cond, witness = core.equality_condition_three_disjoint_max_independent_sets(m, edges)
        tight = (bits >= 0 and P == (1 << bits))
        require(cond == tight, "equality condition mismatch on %s" % name)
        selected[name] = {
            "m": m,
            "alpha": alpha,
            "exact_product": P,
            "alpha_bound_bits": bits,
            "tight": tight,
            "equality_witness": [list(s) for s in witness] if witness else None,
        }
    require(selected["K3"]["tight"], "K3 must be alpha-tight")
    require(selected["K4"]["tight"], "K4 must be alpha-tight")
    require(selected["K5"]["tight"], "K5 must be alpha-tight")
    require(selected["K3_union_K3"]["tight"], "K3 union K3 must be alpha-tight")
    require(not selected["C4"]["tight"], "C4 must not be alpha-tight")
    return (
        "pointwise q^2*2^a>=16 with equality iff balanced/discrete; min compatible pair product 4; "
        "alpha bound and equality condition verified on selected graphs",
        {
            "state_rows": rows,
            "equality_types": sorted(set(equality_types)),
            "min_compatible_pair_product": min_pair_product,
            "min_product_attaining_pairs": [list(p) for p in attaining],
            "selected_graphs": selected,
        },
    )


def _check_collision_budget_relaxation():
    table = []
    formula_checks = 0
    candidate_vs_budget = []
    ternary_in_argmin = False
    for m in range(1, CAPS["max_collision_budget_dp_m"] + 1):
        for alpha in range(1, m + 1):
            dp_best, argmins, feasible = core.collision_budget_dp(m, alpha)
            formula_best = core.lb_collision_product_formula(m, alpha)
            require(dp_best == formula_best, "collision budget formula mismatch at m=%d a=%d" % (m, alpha))
            formula_checks += 1
            for prof in argmins:
                if prof[2] != 0:
                    ternary_in_argmin = True
            bits_dp = dp_best.bit_length() - 1
            bits_formula = core.lb_collision_bits_formula(m, alpha)
            require(dp_best == (1 << bits_dp), "budget product must be a power of two")
            require(bits_dp == bits_formula, "budget bit formula mismatch")
            alpha_bits = core.alpha_bound_bits(m, alpha)
            require(bits_dp >= alpha_bits, "budget bound must dominate alpha bound")
            if bits_dp > alpha_bits:
                candidate_vs_budget.append(
                    {
                        "m": m,
                        "alpha": alpha,
                        "candidate_alpha_bits": alpha_bits,
                        "sharp_budget_bits": bits_dp,
                        "sharp_budget_product": dp_best,
                    }
                )
            if m <= 6 and alpha <= 3:
                table.append(
                    {
                        "m": m,
                        "alpha": alpha,
                        "alpha_bound_bits": alpha_bits,
                        "budget_bits": bits_dp,
                        "budget_product": dp_best,
                        "argmin_profile": list(argmins[0]),
                        "feasible_profiles": feasible,
                    }
                )
    require(formula_checks == 78, "expected 78 (m,alpha) formula checks")
    require(not ternary_in_argmin, "ternary states must not appear in any budget argmin")
    # C4 refutes sufficiency/weighted characterization
    m = 4
    edges = core.cycle_graph(4)
    alpha = core.independence_number(m, edges)
    budget_product, argmins, _ = core.collision_budget_dp(m, alpha)
    brute = core.bruteforce_realizable(m, edges, cap=CAPS["bruteforce_assignment_cap"])
    require(budget_product == 8, "C4 budget product must be 8")
    require(brute["min_product"] == 16, "C4 exact product must be 16")
    require(argmins[0] == (1, 3, 0, 0), "C4 budget argmin profile must be (1,3,0,0)")
    require(brute["optimal_count"] > 0 and brute["min_product"] > budget_product, "C4 must separate")
    # count feasible assignments with product <= budget_product
    feasible_low = 0
    for assignment in product(range(15), repeat=m):
        if core.product_for_assignment(assignment) <= budget_product and core.edge_constraints_satisfied(edges, assignment):
            feasible_low += 1
    require(feasible_low == 0, "C4 must have no feasible assignment at budget product")
    # P5 also separates (budget 8, exact 16)
    p5_edges = core.path_graph(5)
    p5_alpha = core.independence_number(5, p5_edges)
    p5_budget = core.collision_budget_dp(5, p5_alpha)[0]
    p5_exact = core.tree_dp_solve(5, p5_edges)["min_product"]
    require(p5_budget == 8 and p5_exact == 16, "P5 separation expected")
    return (
        "sharp collision-budget formula verified for 78 (m,alpha) pairs; C4 refutes sufficiency "
        "(budget 8 vs exact 16); ternary never in argmin",
        {
            "formula_checks": formula_checks,
            "budget_table_m_le_6_a_le_3": table,
            "candidate_weaker_regime_examples": candidate_vs_budget[:12],
            "candidate_weaker_regime_count": len(candidate_vs_budget),
            "ternary_never_argmin": True,
            "C4_counterexample": {
                "alpha": alpha,
                "budget_product": budget_product,
                "budget_profile": list(argmins[0]),
                "exact_product": brute["min_product"],
                "feasible_assignments_at_or_below_budget": feasible_low,
            },
            "P5_counterexample": {"budget_product": p5_budget, "exact_product": p5_exact},
        },
    )


def _components_of(m, edges):
    adj = core.adjacency(m, edges)
    seen = [False] * m
    comps = []
    for start in range(m):
        if seen[start]:
            continue
        comp = []
        stack = [start]
        seen[start] = True
        while stack:
            v = stack.pop()
            comp.append(v)
            for u in adj[v]:
                if not seen[u]:
                    seen[u] = True
                    stack.append(u)
        comp = sorted(comp)
        remap = {v: i for i, v in enumerate(comp)}
        es = []
        eset = set(core.normalize_edges(m, edges))
        for a, b in combinations(comp, 2):
            if (min(a, b), max(a, b)) in eset:
                es.append((remap[a], remap[b]))
        comps.append((len(comp), core.normalize_edges(len(comp), es)))
    return tuple(comps)


def _is_forest_graph(m, edges):
    comps = _components_of(m, edges)
    for mc, ec in comps:
        if len(ec) != mc - 1:
            return False
    return True


def _check_exact_cost_theorems():
    bipartite_checks = []
    for m, edges in [
        (2, core.complete_bipartite(1, 1)),
        (3, core.complete_bipartite(1, 2)),
        (4, core.complete_bipartite(2, 2)),
        (5, core.complete_bipartite(2, 3)),
        (6, core.complete_bipartite(3, 3)),
        (6, core.complete_bipartite(2, 4)),
        (8, core.complete_bipartite(4, 4)),
    ]:
        require(core.is_bipartite(m, edges), "selected graph must be bipartite")
        alpha = core.independence_number(m, edges)
        nu = core.max_matching_size(m, edges)
        require(nu == m - alpha, "Koenig equality failed on selected bipartite graph")
        res = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
        require(not res["cap_hit"], "cap hit in bipartite check")
        expected = core.constant_discrete_upper_product(m, alpha)
        require(res["min_product"] == expected, "bipartite formula failed at m=%d" % m)
        bipartite_checks.append(
            {"m": m, "alpha": alpha, "nu": nu, "exact_product": res["min_product"], "nodes": res["nodes"]}
        )
    cycle_checks = []
    for m in range(3, CAPS["max_cycle_dp_vertices"] + 1):
        res = core.cycle_dp_solve(m)
        require(res["min_product"] == (1 << m), "cycle formula failed at C_%d" % m)
        cycle_checks.append({"m": m, "exact_product": res["min_product"]})
        if m <= 5:
            bb = core.branch_and_bound_solve(m, core.cycle_graph(m), node_cap=CAPS["branch_bound_node_cap"])
            require(bb["min_product"] == (1 << m), "cycle BB cross-check failed")
    complete_checks = []
    for m in range(1, CAPS["max_complete_graph_vertices"] + 1):
        data = core.optimal_complete_graph_product(m)
        P = data["min_product"]
        if m == 1:
            expected = 1
        elif m == 2:
            expected = 4
        else:
            expected = 1 << (2 * m - 3)
        require(P == expected, "complete graph formula failed at K_%d" % m)
        if m <= 5:
            bb = core.branch_and_bound_solve(m, core.complete_graph(m), node_cap=CAPS["branch_bound_node_cap"])
            require(bb["min_product"] == expected, "complete graph BB cross-check failed")
        complete_checks.append(
            {
                "m": m,
                "exact_product": P,
                "expected": expected,
                "clique_types": list(data["clique_types"]),
                "discrete_copies": data["discrete_copies"],
            }
        )
    # component factorization selected witnesses
    factor_checks = []
    for name, parts in [
        ("K2_plus_K2", [(2, core.complete_graph(2)), (2, core.complete_graph(2))]),
        ("K3_plus_K1", [(3, core.complete_graph(3)), (1, ())]),
        ("K3_plus_K2", [(3, core.complete_graph(3)), (2, core.complete_graph(2))]),
        ("P3_plus_K2", [(3, core.path_graph(3)), (2, core.complete_graph(2))]),
        ("K3_plus_K3", [(3, core.complete_graph(3)), (3, core.complete_graph(3))]),
    ]:
        m, edges = core.disjoint_union(parts)
        comps = _components_of(m, edges)
        prod_components = 1
        for mc, ec in comps:
            sub = core.branch_and_bound_solve(mc, ec, node_cap=CAPS["branch_bound_node_cap"])
            require(not sub["cap_hit"], "cap hit in factor component")
            prod_components *= sub["min_product"]
        whole = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
        require(not whole["cap_hit"], "cap hit in factor whole")
        require(whole["min_product"] == prod_components, "factorization failed on %s" % name)
        factor_checks.append(
            {
                "name": name,
                "m": m,
                "exact_product": whole["min_product"],
                "component_product": prod_components,
            }
        )
    return (
        "bipartite, cycle, complete and factorization formulas verified exactly",
        {
            "bipartite_selected": bipartite_checks,
            "cycle_values": cycle_checks,
            "complete_values": complete_checks,
            "factorization": factor_checks,
        },
    )


def _check_exhaustive_small_graph_atlas():
    rows = []
    by_canon = {}
    total_nodes = 0
    tight_alpha = []
    tight_budget = []
    equality_matches = True
    unbalanced_differences = []
    bipartite_count = 0
    bip_formula_count = 0
    from_to = {
        "1": 1,
        "2": 2,
        "3": 4,
        "4": 11,
        "5": 34,
    }
    allowed_no_unbal = [
        s for s in range(15) if core.STATES[s]["type"] != "unbalanced_binary"
    ]
    for m in range(1, CAPS["max_unlabeled_atlas_vertices"] + 1):
        graphs = core.all_unlabeled_graphs(m)
        require(len(graphs) == from_to[str(m)], "unlabeled graph count mismatch at m=%d" % m)
        for edges in graphs:
            res = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
            require(not res["cap_hit"], "atlas cap hit at m=%d" % m)
            total_nodes += res["nodes"]
            P = res["min_product"]
            if m <= CAPS["max_bruteforce_vertices"]:
                brute = core.bruteforce_realizable(m, edges, cap=CAPS["bruteforce_assignment_cap"])
                require(
                    brute["min_product"] == P,
                    "brute force and branch-and-bound disagree at m=%d edges=%r" % (m, edges),
                )
            alpha = core.independence_number(m, edges)
            bits = core.alpha_bound_bits(m, alpha)
            budget_product, _, _ = core.collision_budget_dp(m, alpha)
            require(budget_product == core.lb_collision_product_formula(m, alpha), "budget formula mismatch")
            upper = core.constant_discrete_upper_product(m, alpha)
            sym = core.log2_symbol_for_assignment(res["assignment"])
            require(core.log2_ge_integer(sym, bits), "symbolic alpha bound failed")
            if bits >= 0:
                require(P >= (1 << bits), "integer alpha bound failed")
            require(P >= budget_product, "collision budget bound violated")
            require(P <= upper, "constant/discrete upper bound violated")
            require(upper <= (4 ** m), "upper bound exceeds all-discrete")
            bip = core.is_bipartite(m, edges)
            if bip:
                bipartite_count += 1
                nu = core.max_matching_size(m, edges)
                require(nu == m - alpha, "Koenig equality failed in atlas")
                require(P == upper, "bipartite formula failed in atlas")
                if P == upper:
                    bip_formula_count += 1
            cond, witness = core.equality_condition_three_disjoint_max_independent_sets(m, edges)
            tight = bits >= 0 and P == (1 << bits)
            if cond != tight:
                equality_matches = False
                raise CheckFailure("equality characterization mismatch in atlas")
            if tight:
                tight_alpha.append(
                    {
                        "m": m,
                        "edges": [list(e) for e in edges],
                        "alpha": alpha,
                        "exact_product": P,
                        "witness": [list(s) for s in witness],
                    }
                )
            if P == budget_product:
                tight_budget.append((m, edges))
            restricted = core.branch_and_bound_solve(
                m,
                edges,
                allowed_states=allowed_no_unbal,
                node_cap=CAPS["branch_bound_node_cap"],
            )
            require(not restricted["cap_hit"], "cap hit in unbalanced exclusion check")
            if restricted["min_product"] != P:
                unbalanced_differences.append(
                    {"m": m, "edges": [list(e) for e in edges], "full": P, "no_unbalanced": restricted["min_product"]}
                )
            row = {
                "m": m,
                "edges": [list(e) for e in edges],
                "edge_count": len(edges),
                "exact_product": P,
                "alpha": alpha,
                "alpha_bound_bits": bits,
                "collision_budget_product": budget_product,
                "constant_discrete_upper": upper,
                "bipartite": bip,
                "forest": _is_forest_graph(m, edges),
                "tight_alpha": tight,
                "tight_collision_budget": P == budget_product,
                "unbalanced_free_same": restricted["min_product"] == P,
                "nodes": res["nodes"],
            }
            rows.append(row)
            by_canon[(m, core.canonical_graph(m, edges))] = P
    require(len(rows) == 52, "atlas must contain 52 unlabeled graphs on 1..5 vertices")
    require(total_nodes <= CAPS["branch_bound_atlas_total_node_cap"], "atlas node cap exceeded")
    # component factorization across the whole atlas
    factor_ok = True
    for row in rows:
        m = row["m"]
        edges = tuple(tuple(e) for e in row["edges"])
        comps = _components_of(m, edges)
        if len(comps) == 1:
            continue
        prod_components = 1
        for mc, ec in comps:
            key = (mc, core.canonical_graph(mc, ec))
            require(key in by_canon, "component missing from atlas map")
            prod_components *= by_canon[key]
        if prod_components != row["exact_product"]:
            factor_ok = False
            raise CheckFailure("atlas component factorization mismatch")
    require(factor_ok, "factorization across atlas failed")
    require(equality_matches, "equality condition must match tight alpha on all atlas rows")
    require(len(tight_alpha) == 3, "exactly K3,K4,K5 alpha-tight among m<=5")
    require(unbalanced_differences == [], "no atlas graph may need unbalanced states")
    value_distribution = {}
    for row in rows:
        key = str(row["exact_product"])
        value_distribution[key] = value_distribution.get(key, 0) + 1
    return (
        "52 unlabeled graphs m<=5 exact via branch-and-bound (m<=4 also brute force); "
        "all bounds verified; factorization, equality, unbalanced exclusion checked",
        {
            "graph_counts": from_to,
            "total_rows": len(rows),
            "total_nodes": total_nodes,
            "value_distribution": value_distribution,
            "tight_alpha_instances": tight_alpha,
            "tight_alpha_count": len(tight_alpha),
            "tight_collision_budget_count": len(tight_budget),
            "bipartite_count": bipartite_count,
            "bipartite_formula_matches": bip_formula_count,
            "equality_characterization_matches": equality_matches,
            "unbalanced_free_differences": unbalanced_differences,
            "component_factorization_ok": factor_ok,
            "rows": rows,
        },
    )


def _check_binary_cap_three_coloring_equivalence():
    q2_states = [s for s in range(15) if core.STATES[s]["q"] <= 2]
    require(len(q2_states) == 8, "there must be 8 q<=2 states")
    balanced = set(core.TYPE_INDICES["balanced_binary"])
    isolated = [s for s in q2_states if s not in balanced]
    require(len(balanced) == 3 and len(isolated) == 5, "target split must be K3 + 5 isolates")
    for a, b in combinations(balanced, 2):
        require(core.COMPAT[a][b], "balanced states must form K3")
    for s in balanced:
        require(not core.COMPAT[s][s], "balanced state has no self-loop")
    for s in isolated:
        for t in q2_states:
            require(not core.COMPAT[s][t], "isolated q<=2 state must have no q<=2 adjacency")
    q2_only_states = [s for s in range(15) if core.STATES[s]["q"] == 2]
    require(len(q2_only_states) == 7, "there must be 7 q=2 states")
    q2_only_iso = [s for s in q2_only_states if s not in balanced]
    require(len(q2_only_iso) == 4, "q=2 target must be K3 + 4 isolates")
    for s in q2_only_iso:
        for t in q2_only_states:
            require(not core.COMPAT[s][t], "q=2 isolated state must have no q=2 adjacency")
    mismatches = []
    binary_min_formula_checks = 0
    for m in range(1, CAPS["max_unlabeled_atlas_vertices"] + 1):
        for edges in core.all_unlabeled_graphs(m):
            col = core.k_colorable(m, edges, 3, node_cap=CAPS["max_color_backtracking_node_cap"])
            require(not col["cap_hit"], "3-color cap hit")
            binf = core.binary_cap_feasible(m, edges, node_cap=CAPS["branch_bound_node_cap"])
            require(not binf["cap_hit"], "binary cap cap hit")
            binf_exact = core.binary_cap_feasible(
                m, edges, node_cap=CAPS["branch_bound_node_cap"], allow_constant=False
            )
            require(not binf_exact["cap_hit"], "binary exact cap hit")
            if col["colorable"] != binf["feasible"] or col["colorable"] != binf_exact["feasible"]:
                mismatches.append({"m": m, "edges": [list(e) for e in edges]})
            if col["colorable"]:
                # binary-cap minimum product formula 2^{m - isolates}
                isolates = sum(1 for v in range(m) if not core.adjacency(m, edges)[v])
                expected = 1 << (m - isolates)
                # brute force over the 8 q<=2 states for small m
                best = None
                for ass in product(q2_states, repeat=m):
                    if core.edge_constraints_satisfied(core.normalize_edges(m, edges), ass):
                        val = core.product_for_assignment(ass)
                        if best is None or val < best:
                            best = val
                require(best == expected, "binary cap min product formula failed")
                binary_min_formula_checks += 1
    require(mismatches == [], "binary cap and 3-colourability must agree on all atlas graphs")
    require(binary_min_formula_checks > 0, "expected 3-colourable atlas graph checks")
    # selected witnesses
    k4 = core.binary_cap_feasible(4, core.complete_graph(4))
    require(k4["feasible"] is False, "K4 must be binary-cap infeasible")
    k23 = core.binary_cap_feasible(5, core.complete_bipartite(2, 3))
    require(k23["feasible"] is True, "K23 must be binary-cap feasible")
    k23_all = core.branch_and_bound_solve(5, core.complete_bipartite(2, 3))["min_product"]
    k23_bin = core.product_for_assignment(k23["assignment"])
    require(k23_bin == 32 and k23_all == 16, "K23 binary cap cost 32 vs unconstrained 16")
    return (
        "q<=2 target is K3 + 5 isolates; binary cap iff 3-colourability on all 52 atlas graphs; "
        "binary-cap min product 2^{m-isolates} verified; K23 cap cost 32 vs exact 16",
        {
            "q_le_2_states": q2_states,
            "balanced_k3": sorted(balanced),
            "isolated_states": isolated,
            "atlas_mismatches": mismatches,
            "binary_min_formula_checks": binary_min_formula_checks,
            "K4_binary_feasible": False,
            "K23_binary_min": k23_bin,
            "K23_unconstrained_min": k23_all,
        },
    )


def _count_homomorphisms(m, edges):
    adj = core.adjacency(m, edges)
    order = sorted(range(m), key=lambda v: (-len(adj[v]), v))
    ass = [-1] * m
    total = [0]

    def rec(k):
        if k == m:
            total[0] += 1
            return
        v = order[k]
        for s in range(15):
            ok = True
            for u in adj[v]:
                if ass[u] != -1 and not core.COMPAT[s][ass[u]]:
                    ok = False
                    break
            if ok:
                ass[v] = s
                rec(k + 1)
                ass[v] = -1

    rec(0)
    return total[0]


def _check_homomorphism_and_covering_array():
    hom_checks = []
    for m in range(1, 4):
        for edges in core.all_unlabeled_graphs(m):
            brute = core.bruteforce_realizable(m, edges, cap=CAPS["bruteforce_assignment_cap"])
            hom = _count_homomorphisms(m, edges)
            require(hom == brute["feasible_count"], "homomorphism count mismatch")
            hom_checks.append(
                {"m": m, "edges": [list(e) for e in edges], "hom_count": hom, "feasible": brute["feasible_count"]}
            )
    cliques = core.non_discrete_cliques()
    require(len(cliques) == 157, "expected 157 non-discrete cliques")
    require(max(len(c) for c in cliques) == 6, "max clique size must be 6")
    complete_values = []
    for m in range(1, CAPS["max_complete_graph_vertices"] + 1):
        data = core.optimal_complete_graph_product(m)
        complete_values.append(
            {
                "m": m,
                "exact_product": data["min_product"],
                "clique_types": list(data["clique_types"]),
                "discrete_copies": data["discrete_copies"],
            }
        )
    require(complete_values[1]["exact_product"] == 4, "K2 must be 4")
    require(complete_values[2]["exact_product"] == 8, "K3 must be 8")
    require(complete_values[6]["exact_product"] == 2048, "K7 must be 2048")
    balanced = core.TYPE_INDICES["balanced_binary"]
    discrete = core.DISCRETE_INDEX
    k7_assignment = (balanced[0], balanced[1], balanced[2], discrete, discrete, discrete, discrete)
    k7_rows = core.row_code(k7_assignment, k7_assignment)
    # every pair of columns projects injectively on the 4 rows
    for i, j in combinations(range(7), 2):
        pairs = {(row[i], row[j]) for row in k7_rows}
        require(len(pairs) == 4, "K7 code pair projection not injective")
    # binary OA(4,3,2,2)
    oa_rows = core.row_code(balanced, balanced)
    for i, j in combinations(range(3), 2):
        pairs = [(row[i], row[j]) for row in oa_rows]
        require(set(pairs) == {(0, 0), (0, 1), (1, 0), (1, 1)}, "binary OA pair projection mismatch")
    for r1, r2 in combinations(range(4), 2):
        agreements = sum(1 for c in range(3) if oa_rows[r1][c] == oa_rows[r2][c])
        require(agreements <= 1, "binary OA row agreement must be at most 1")
    # all-binary complete graph max columns = 3
    binary_states = [s for s in range(15) if core.STATES[s]["q"] <= 2]
    best_binary_clique = 0
    for r in range(1, len(binary_states) + 1):
        for comb in combinations(binary_states, r):
            if all(core.COMPAT[a][b] for a, b in combinations(comb, 2)):
                best_binary_clique = max(best_binary_clique, r)
    require(best_binary_clique == 3, "max binary complete columns must be 3")
    return (
        "homomorphism counts match feasible assignments; 157 cliques; K7=2048; "
        "OA(4,3,2,2) binary columns and mixed-level K7 code verified",
        {
            "hom_count_checks": hom_checks,
            "non_discrete_clique_count": len(cliques),
            "max_non_discrete_clique_size": 6,
            "max_binary_complete_columns": best_binary_clique,
            "complete_graph_values": complete_values,
            "K7_witness_assignment": list(k7_assignment),
            "K7_code_rows": [list(r) for r in k7_rows],
            "OA_4_3_2_2_rows": [list(r) for r in oa_rows],
        },
    )


def _check_dual_algorithmic_solvers():
    forest_checks = []
    path_values = []
    for m in range(1, CAPS["max_path_dp_vertices"] + 1):
        edges = core.path_graph(m)
        tree = core.tree_dp_solve(m, edges)
        alpha = core.independence_number(m, edges)
        expected = 4 ** (m - alpha)
        require(tree["min_product"] == expected, "path formula mismatch")
        require(expected == 4 ** (m // 2), "path floor formula mismatch")
        path_values.append({"m": m, "exact_product": tree["min_product"]})
    atlas_forests = 0
    for m in range(1, CAPS["max_unlabeled_atlas_vertices"] + 1):
        for edges in core.all_unlabeled_graphs(m):
            if not _is_forest_graph(m, edges):
                continue
            atlas_forests += 1
            tree = core.tree_dp_solve(m, edges)
            bb = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
            require(not bb["cap_hit"], "cap hit in forest cross-check")
            alpha = core.independence_number(m, edges)
            require(tree["min_product"] == bb["min_product"] == 4 ** (m - alpha), "forest cross-check failed")
            forest_checks.append({"m": m, "edges": [list(e) for e in edges], "exact_product": tree["min_product"]})
    cycle_values = []
    for m in range(3, CAPS["max_cycle_dp_vertices"] + 1):
        res = core.cycle_dp_solve(m)
        require(res["min_product"] == 1 << m, "cycle DP formula mismatch")
        if m <= 5:
            bb = core.branch_and_bound_solve(m, core.cycle_graph(m), node_cap=CAPS["branch_bound_node_cap"])
            require(bb["min_product"] == res["min_product"], "cycle DP vs BB mismatch")
        cycle_values.append({"m": m, "exact_product": res["min_product"]})
    require(atlas_forests > 0, "expected forests in atlas")
    return (
        "tree DP, cycle DP, branch-and-bound cross-checked; closed forms confirm bipartite/cycle theorems",
        {
            "path_values": path_values,
            "atlas_forest_checks": len(forest_checks),
            "forest_checks": forest_checks,
            "cycle_values": cycle_values,
        },
    )


def _check_adversarial_edge_cases():
    # isolated vertices
    k3 = core.complete_graph(3)
    isolates_rows = []
    for t in range(5):
        parts = [(3, k3)] + [(1, ()) for _ in range(t)]
        m, edges = core.disjoint_union(parts)
        res = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])
        require(not res["cap_hit"], "cap hit in isolate check")
        require(res["min_product"] == 8, "isolates must preserve K3 optimum 8")
        alpha = core.independence_number(m, edges)
        require(alpha == 1 + t, "alpha must increase by one per isolate")
        bits = core.alpha_bound_bits(m, alpha)
        require(bits == 3 - t, "alpha bound bits must decrease by one per isolate")
        isolates_rows.append(
            {"t": t, "m": m, "alpha": alpha, "exact_product": res["min_product"], "alpha_bound_bits": bits}
        )
    require(isolates_rows[4]["alpha_bound_bits"] == -1, "K3 plus 4 isolates must have negative alpha bound")
    # empty graphs
    empty_rows = []
    for m in range(1, 7):
        res = core.branch_and_bound_solve(m, (), node_cap=CAPS["branch_bound_node_cap"])
        require(res["min_product"] == 1, "empty graph optimum must be 1")
        require(all(core.STATES[s]["type"] == "constant" for s in res["assignment"]), "empty optimum must be constant")
        alpha = core.independence_number(m, ())
        empty_rows.append(
            {
                "m": m,
                "exact_product": 1,
                "alpha": alpha,
                "alpha_bound_bits": core.alpha_bound_bits(m, alpha),
                "collision_budget_product": core.collision_budget_dp(m, alpha)[0],
            }
        )
    # K1/K2 exceptions
    k1 = core.branch_and_bound_solve(1, ())["min_product"]
    k2 = core.branch_and_bound_solve(2, core.complete_graph(2))["min_product"]
    require(k1 == 1 and k2 == 4, "K1/K2 exceptions")
    # constants
    constant_idx = core.TYPE_INDICES["constant"][0]
    compat_const = [j for j in range(15) if core.COMPAT[constant_idx][j] and j != constant_idx]
    require(compat_const == [core.DISCRETE_INDEX], "constant compatibility lemma")
    p3_brute = core.bruteforce_realizable(3, core.path_graph(3), cap=CAPS["bruteforce_assignment_cap"])
    require(p3_brute["min_product"] == 4 and p3_brute["optimal_count"] == 1, "P3 unique constant-discrete optimum")
    unique_ass = p3_brute["optimal_assignments"][0]
    p3_profile = [core.STATES[s]["type"] for s in unique_ass]
    require(p3_profile == ["constant", "discrete", "constant"], "P3 profile mismatch: %r" % (p3_profile,))
    no_const_allowed = [s for s in range(15) if core.STATES[s]["type"] != "constant"]
    star_values = []
    for leaves in range(1, 5):
        m = leaves + 1
        edges = core.star_graph(leaves)
        val = core.branch_and_bound_solve(m, edges, node_cap=CAPS["branch_bound_node_cap"])["min_product"]
        require(val == 4, "star optimum must be 4")
        no_const = core.branch_and_bound_solve(m, edges, allowed_states=no_const_allowed, node_cap=CAPS["branch_bound_node_cap"])["min_product"]
        star_values.append({"leaves": leaves, "m": m, "exact_product": val, "no_constant_product": no_const})
    p3_no_const = core.branch_and_bound_solve(3, core.path_graph(3), allowed_states=no_const_allowed)["min_product"]
    require(p3_no_const == 8, "P3 without constants must be 8")
    k23_no_const = core.branch_and_bound_solve(
        5, core.complete_bipartite(2, 3), allowed_states=no_const_allowed
    )["min_product"]
    require(k23_no_const == 32, "K23 without constants must be 32")
    # unbalanced
    unbalanced = list(core.TYPE_INDICES["unbalanced_binary"])
    for u in unbalanced:
        for s in range(15):
            if core.STATES[s]["q"] <= 2:
                require(not core.COMPAT[u][s], "unbalanced has no q<=2 partner")
    unb = unbalanced[0]
    triangle = set(core.STATES[unb]["collisions"])
    subset_states = [
        s
        for s in range(15)
        if core.STATES[s]["q"] <= 2 and set(core.STATES[s]["collisions"]) <= triangle
    ]
    require(subset_states == [unb], "unbalanced is not subset-dominated among q<=2 states")
    pick_ternary = None
    for s in core.TYPE_INDICES["ternary"]:
        if core.COMPAT[unb][s]:
            pick_ternary = s
            break
    require(pick_ternary is not None, "unbalanced must have a compatible ternary state")
    k2_assignment = (unb, pick_ternary)
    k2_val = core.product_for_assignment(k2_assignment)
    require(k2_val == 6 and core.edge_constraints_satisfied(core.complete_graph(2), k2_assignment), "unbalanced ternary K2 witness")
    require(k2_val > k2, "unbalanced ternary K2 witness must be non-optimal")
    # balanced-compatible examples and C4/C5 adversarial
    c4_budget = core.collision_budget_dp(4, 2)[0]
    c4_exact = core.branch_and_bound_solve(4, core.cycle_graph(4))["min_product"]
    c5_exact = core.cycle_dp_solve(5)["min_product"]
    c5_budget = core.collision_budget_dp(5, 2)[0]
    require(c4_budget == 8 and c4_exact == 16, "C4 adversarial gap")
    require(c5_budget == 32 and c5_exact == 32, "C5 budget tight")
    require(core.alpha_bound_bits(5, 2) == 4, "C5 alpha bound bits")
    # relabel and duplicate edge invariance
    base_edges = core.path_graph(4)
    perm = (2, 0, 3, 1)
    relabeled = core.permutation_relabel(4, base_edges, perm)
    require(core.branch_and_bound_solve(4, base_edges)["min_product"] == core.branch_and_bound_solve(4, relabeled)["min_product"], "relabel invariance failed")
    duplicated = tuple(base_edges) + (base_edges[0],)
    require(core.normalize_edges(4, duplicated) == base_edges, "duplicate edge normalization failed")
    return (
        "isolates preserve P* while weakening alpha bound; constants/empty/K1/K2/P3/star edge cases; "
        "C4/C5 gaps; unbalanced no q<=2 partner and not needed m<=5; relabel/duplicate invariance",
        {
            "isolated_rows": isolates_rows,
            "empty_rows": empty_rows,
            "K1_K2_exceptions": {"K1": k1, "K2": k2},
            "P3_unique_profile": p3_profile,
            "P3_no_constant_product": p3_no_const,
            "star_values": star_values,
            "K23_no_constant_product": k23_no_const,
            "unbalanced_subset_states": subset_states,
            "unbalanced_ternary_K2_witness": {
                "states": list(k2_assignment),
                "product": k2_val,
                "optimal_K2": k2,
            },
            "C4": {"budget_product": c4_budget, "exact_product": c4_exact},
            "C5": {"budget_product": c5_budget, "exact_product": c5_exact, "alpha_bound_bits": core.alpha_bound_bits(5, 2)},
            "relabel_duplicate_invariant": True,
        },
    )


def _check_groetzsch_mycielski_local_global():
    c5_edges = core.cycle_graph(5)
    require(core.triangle_count(5, c5_edges) == 0, "C5 triangle-free")
    require(core.girth_exact(5, c5_edges) == 5, "C5 girth 5")
    require(core.k_colorable(5, c5_edges, 2)["colorable"] is False, "C5 not 2-colorable")
    require(core.k_colorable(5, c5_edges, 3)["colorable"] is True, "C5 3-colorable")
    m1, e1 = core.mycielski(5, c5_edges)
    require((m1, len(e1)) == (11, 20), "mu(C5) size/edge count")
    require(core.is_connected(m1, e1), "mu(C5) connected")
    require(core.triangle_count(m1, e1) == 0, "mu(C5) triangle-free")
    require(core.girth_exact(m1, e1) == 4, "mu(C5) girth 4")
    alpha1 = core.independence_number(m1, e1)
    require(alpha1 == 5, "mu(C5) alpha must be 5")
    col3 = core.k_colorable(m1, e1, 3, node_cap=CAPS["max_color_backtracking_node_cap"])
    require(col3["colorable"] is False and not col3["cap_hit"], "mu(C5) must not be 3-colorable")
    col4 = core.k_colorable(m1, e1, 4, node_cap=CAPS["max_color_backtracking_node_cap"])
    require(col4["colorable"] is True, "mu(C5) must be 4-colorable")
    # 4-critical: every vertex-deleted subgraph 3-colorable
    deleted_nodes = 0
    for v in range(m1):
        kept = [u for u in range(m1) if u != v]
        remap = {u: i for i, u in enumerate(kept)}
        sub_edges = core.normalize_edges(
            m1 - 1,
            [(remap[a], remap[b]) for a, b in e1 if a != v and b != v],
        )
        res = core.k_colorable(m1 - 1, sub_edges, 3, node_cap=CAPS["max_color_backtracking_node_cap"])
        require(res["colorable"] is True and not res["cap_hit"], "vertex-deleted Grotzsch must be 3-colorable")
        deleted_nodes += res["nodes"]
    # radius-1 balls are trees (stars)
    radius1_trees = []
    for v in range(m1):
        require(core.induced_ball_is_tree(m1, e1, v, 1), "radius-1 ball must be tree")
        radius1_trees.append(v)
    # direct binary cap infeasible
    bincap = core.binary_cap_feasible(m1, e1, node_cap=CAPS["branch_bound_node_cap"])
    require(bincap["feasible"] is False and not bincap["cap_hit"], "Grotzsch binary cap must be infeasible")
    # exact optimum and bounds
    bb = core.branch_and_bound_solve(m1, e1, node_cap=CAPS["branch_bound_node_cap"])
    require(not bb["cap_hit"], "Grotzsch BB cap hit")
    P1 = bb["min_product"]
    require(P1 == 4096, "Grotzsch exact product must be 4096")
    alpha_bits = core.alpha_bound_bits(m1, alpha1)
    budget_bits = core.lb_collision_bits_formula(m1, alpha1)
    upper = core.constant_discrete_upper_product(m1, alpha1)
    require(alpha_bits == 7 and budget_bits == 9 and upper == 4096, "Grotzsch bound values")
    require((1 << alpha_bits) <= (1 << budget_bits) <= P1 <= upper, "Grotzsch bound chain")
    # mu^2 structural checks and exact colouring bounds
    m2, e2 = core.mycielski(m1, e1)
    require((m2, len(e2)) == (23, 71), "mu^2(C5) size/edge count")
    require(core.is_connected(m2, e2), "mu^2(C5) connected")
    require(core.triangle_count(m2, e2) == 0, "mu^2(C5) triangle-free")
    require(core.girth_exact(m2, e2) == 4, "mu^2(C5) girth 4")
    c3b = core.k_colorable(m2, e2, 3, node_cap=CAPS["max_color_backtracking_node_cap"])
    c4b = core.k_colorable(m2, e2, 4, node_cap=CAPS["max_color_backtracking_node_cap"])
    c5b = core.k_colorable(m2, e2, 5, node_cap=CAPS["max_color_backtracking_node_cap"])
    require(c3b["colorable"] is False and not c3b["cap_hit"], "mu^2 not 3-colorable")
    require(c4b["colorable"] is False and not c4b["cap_hit"], "mu^2 not 4-colorable")
    require(c5b["colorable"] is True and not c5b["cap_hit"], "mu^2 5-colorable")
    # girth-ball theorem check on cycles: balls of radius r are trees when 2r+1 < girth
    cycle_ball_checks = 0
    for m in range(3, 10):
        edges = core.cycle_graph(m)
        g = core.girth_exact(m, edges)
        for r in range(1, 5):
            if 2 * r + 1 < g:
                for v in range(m):
                    require(core.induced_ball_is_tree(m, edges, v, r), "cycle ball must be tree under girth condition")
                    cycle_ball_checks += 1
    return (
        "Grotzsch graph: 11 vertices, triangle-free girth4, alpha5, 4-chromatic 4-critical, "
        "exact P*=4096 vs bounds 2^7/2^9; mu^2 23 vertices chi=5 certified; radius1 local trees",
        {
            "C5": {"m": 5, "girth": 5, "3_colorable": True, "2_colorable": False},
            "mu1": {
                "m": m1,
                "edges": len(e1),
                "triangle_free": True,
                "girth": 4,
                "alpha": alpha1,
                "exact_product": P1,
                "alpha_bound_bits": alpha_bits,
                "collision_budget_bits": budget_bits,
                "constant_discrete_upper": upper,
                "binary_cap_feasible": False,
                "vertex_deleted_all_3_colorable": True,
                "vertex_deleted_nodes": deleted_nodes,
                "radius1_ball_trees": len(radius1_trees),
                "bb_nodes": bb["nodes"],
                "color3_nodes": col3["nodes"],
                "color4_nodes": col4["nodes"],
            },
            "mu2": {
                "m": m2,
                "edges": len(e2),
                "triangle_free": True,
                "girth": 4,
                "3_colorable": False,
                "4_colorable": False,
                "5_colorable": True,
                "color3_nodes": c3b["nodes"],
                "color4_nodes": c4b["nodes"],
                "color5_nodes": c5b["nodes"],
            },
            "cycle_ball_tree_checks": cycle_ball_checks,
            "girth_ball_condition": "2r+1 < girth implies radius-r balls are trees",
            "scalable_high_girth_family_constructed": False,
        },
    )


def _check_contract_caps_and_scope():
    require(core.STATE_COUNT == 15 and len(core.ALL_PAIRS) == 6 and len(core.MATCHINGS) == 3, "catalogue constants")
    for key, value in CAPS.items():
        if key in ("notes", "unlabeled_atlas_graph_counts"):
            continue
        require(type(value) is int and value > 0, "cap %s must be positive int" % key)
    require(type(CAPS["unlabeled_atlas_graph_counts"]["5"]) is int, "atlas graph counts int")
    require(DEFINITIONS["exact_arithmetic"].find("No floats") >= 0, "exact arithmetic declaration")
    require(PROVENANCE["starting_snapshot"] == "2fa96cc", "snapshot provenance")
    statuses = {t["status"] for t in THEOREMS}
    for status in ("proved", "partially refuted", "open", "conjectural"):
        require(status in statuses, "missing theorem status %s" % status)
    require(len(THEOREMS) == 16, "expected 16 theorem records")
    return (
        "contract, caps, provenance and theorem status discipline verified",
        {
            "caps_keys": sorted(k for k in CAPS if k != "unlabeled_atlas_graph_counts"),
            "theorem_count": len(THEOREMS),
            "statuses": sorted(statuses),
            "no_external_retrieval_claimed": True,
            "starting_snapshot": PROVENANCE["starting_snapshot"],
        },
    )


CHECK_FUNCTIONS = [
    ("partition_collision_catalogue", _check_partition_collision_catalogue),
    ("weighted_inequality_and_alpha_bound", _check_weighted_inequality_and_alpha_bound),
    ("collision_budget_relaxation", _check_collision_budget_relaxation),
    ("exact_cost_theorems", _check_exact_cost_theorems),
    ("exhaustive_small_graph_atlas", _check_exhaustive_small_graph_atlas),
    ("binary_cap_three_coloring_equivalence", _check_binary_cap_three_coloring_equivalence),
    ("homomorphism_and_covering_array", _check_homomorphism_and_covering_array),
    ("dual_algorithmic_solvers", _check_dual_algorithmic_solvers),
    ("adversarial_edge_cases", _check_adversarial_edge_cases),
    ("groetzsch_mycielski_local_global", _check_groetzsch_mycielski_local_global),
    ("contract_caps_and_scope", _check_contract_caps_and_scope),
]


def build_checks():
    checks = []
    failed = []
    for name, fn in CHECK_FUNCTIONS:
        try:
            summary, data = fn()
            passed = True
            error = None
        except CheckFailure as exc:
            summary = "check failed"
            data = {}
            passed = False
            error = str(exc)
            failed.append(name)
        checks.append(
            {
                "name": name,
                "passed": passed,
                "summary": summary,
                "error": error,
                "data": data,
            }
        )
    return checks, failed
