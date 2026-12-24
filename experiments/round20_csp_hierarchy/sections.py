"""Checks, theorems and exact computations for lane ``round20_csp_hierarchy``.

All statements are exact: integers, ``fractions.Fraction``, GF(2) bitmask
linear algebra and finite enumeration bounded by the declared caps.  No
floating point, no randomness, no clock, no third-party library, no sibling
lane import.

Deliverable map
---------------
1. ``DEFINITIONS``  : the message-kernel relation language, CSP instances and
                      six independently defined gluing hierarchies
                      ``POC``, ``NVE(k)``, ``MC``, ``HOL``, ``PAM``, ``MAT``.
2. ``THEOREMS``     : the join-tree theorem under running intersection,
                      the adjacent-agreement lemma, the width-consistency
                      theorem, the canonical-amalgam criterion, the holonomy
                      coboundary lemma, and the kernel-language universality /
                      counting results.
3. checks below     : exhaustive finite certificates at the declared caps,
                      positive and negative results, and explicit open items.
"""

from __future__ import annotations

from itertools import combinations, product

from . import core

# ---------------------------------------------------------------------------
# declared caps
# ---------------------------------------------------------------------------

CAPS = {
    "exhaustive_domain_size": 2,
    "exhaustive_max_variables": 4,
    "exhaustive_binary_scope_families_cap": 65536,
    "exhaustive_binary_scope_triples": 4096,
    "decomposition_chain_families": 65536,
    "relation_catalogue_binary_scope": 16,
    "affine_subspaces_gf2_domain": 2,
    "affine_subspaces_gf2_2_count": 12,
    "affine_family_triples": 1728,
    "partition_local_states": 4,
    "partition_local_bell_number": 15,
    "partition_triples": 3375,
    "assignment_space_partitions_bell_8": 4140,
    "partition_amalgam_bruteforce_sample": 16,
    "holonomy_domain_size": 3,
    "holonomy_bijection_triples": 216,
    "hypergraph_table_variables": 3,
    "hypergraph_table_families": 127,
    "treewidth_order_search_max_variables": 5,
    "note": (
        "bounded exact enumerations certify only the declared finite caps; every "
        "all-n statement in THEOREMS is proved analytically in notes.md and the "
        "finite computations are reported as verification of those proofs, never "
        "as the proof itself."
    ),
}

# ---------------------------------------------------------------------------
# source ledger (background only; nothing in this lane depends on an
# unverified external quantitative bound)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "BFMY1983",
        "citation": (
            "C. Beeri, R. Fagin, D. Maier, M. Yannakakis, 'On the Desirability of "
            "Acyclic Database Schemes', Journal of the ACM 30(3):479-513, 1983"
        ),
        "theorem": (
            "equivalence of alpha-acyclicity notions (GYO reducibility, existence of a "
            "join tree with the running intersection property, conformality + chordality) "
            "and: pairwise consistency of a relation family on a join tree implies global "
            "consistency"
        ),
        "used_for": "background for T1 (join-tree theorem) and T2 (adjacent agreement)",
        "caveat": (
            "citation metadata recorded from model knowledge, not re-fetched in this lane; "
            "T1 and T2 are proved from scratch in notes.md and are not inferred from the source"
        ),
    },
    {
        "key": "GYO1983",
        "citation": (
            "M. H. Graham, M. Yannakakis, O. Yannakakis and independently A. O. Mendelzon; "
            "reduction attributed to Yu and Ozsoyoglu (1979) and standardised in "
            "Beeri-Fagin-Maier-Yannakakis 1983 as the GYO reduction"
        ),
        "theorem": "hypergraph alpha-acyclicity is decided by the GYO ear/vertex reduction",
        "used_for": "background for the GYO cross-check of join-tree existence",
        "caveat": "attribution details are uncertain; the equivalence is verified here exhaustively on 127 small hypergraphs and only used as a cross-check",
    },
    {
        "key": "FREUDER1985",
        "citation": (
            "E. C. Freuder, 'A Sufficient Condition for Backtrack-Bounded Search', "
            "Journal of the ACM 32(4):755-761, 1985"
        ),
        "theorem": (
            "k-consistency plus bounded width (treewidth of the constraint graph, via a "
            "perfect elimination order) guarantees backtrack-free search"
        ),
        "used_for": "background for T4 (width-consistency theorem, proved here from scratch)",
        "caveat": "metadata from model knowledge; T4 is proved in notes.md for the declared NVE(k) definition, which is not identical to Freuder's convention",
    },
    {
        "key": "DECHTER2003",
        "citation": "R. Dechter, 'Constraint Processing', Morgan Kaufmann, 2003",
        "theorem": (
            "induced width, adaptive consistency, (i,j)-consistency and the equivalence of "
            "tree decompositions with acyclic constraint networks"
        ),
        "used_for": "background terminology for treewidth and marginal consistency",
        "caveat": "metadata from model knowledge; no quantitative claim in this lane relies on it",
    },
    {
        "key": "YANNAKAKIS1981",
        "citation": "M. Yannakakis, 'Algorithms for Acyclic Database Schemes', VLDB 1981",
        "theorem": "join-tree construction and the maximum-weight spanning-tree characterisation",
        "used_for": "background for the join-tree search",
        "caveat": "metadata from model knowledge; the join-tree search here is brute force over spanning trees",
    },
    {
        "key": "BARTOKOZIK2009",
        "citation": (
            "L. Barto, M. Kozik, 'Constraint Satisfaction Problems of Bounded Width', "
            "FOCS 2009"
        ),
        "theorem": "bounded-width dichotomy programme via relational width and (2,3)-consistency",
        "used_for": "background: the NVE(k) hierarchy is the finite deterministic shadow of relational width",
        "caveat": "no claim here about relational width of constraint languages; the lane is purely set-theoretic",
    },
    {
        "key": "OXLEY2011",
        "citation": "J. Oxley, 'Matroid Theory', 2nd edition, Oxford University Press, 2011",
        "theorem": (
            "two-matroid amalgamation: matroids M1 on S1 and M2 on S2 with M1|S = M2|S "
            "(S = S1 cap S2) have an amalgam"
        ),
        "used_for": "background for naming the linear/matroid amalgamation question (MAT)",
        "caveat": (
            "cited as background only; the lane tests the *linear* (GF(2) affine) special "
            "case exactly and leaves the general matroid amalgamation question open"
        ),
    },
    {
        "key": "ABRAMSKYBRANDENBURGER2011",
        "citation": (
            "S. Abramsky, A. Brandenburger, 'The sheaf-theoretic structure of non-locality "
            "and contextuality', New Journal of Physics 13:113036, 2011"
        ),
        "theorem": "local sections on a cover glue to a global section iff the descent/gluing obstruction vanishes",
        "used_for": "background terminology for HOL (relabeling holonomy / sheaf gluing)",
        "caveat": (
            "metadata from model knowledge; the holonomy computation here is a finite "
            "permutation-group computation on a collapsed-cycle cover, not a cohomology group"
        ),
    },
]

# ---------------------------------------------------------------------------
# definitions
# ---------------------------------------------------------------------------

DEFINITIONS = {
    "csp_instance": (
        "normalized finite CSP instance (V, D, R): finite variable set V, finite nonempty "
        "integer domains D_v, and distinct scopes S in E (sorted tuples of variables) each "
        "with a relation R_S subset of prod_{v in S} D_v.  Assignment space "
        "W = prod_{v in V} D_v with |W| = prod |D_v|; solution set sol = {w in W : "
        "w|_S in R_S for all S in E}; the indicator behavior is 1_sol: W -> {0,1}."
    ),
    "message_kernel_relation_language": (
        "fix a finite universe X.  A message is m: X -> A with A = image(m), identified "
        "with its kernel partition ker(m) of X; the kernel plus the block labelling is the "
        "message.  A kernel family {m_1,...,m_k} has meet partition ker(x -> (m_i(x))_i).  "
        "Class count q = |A|, exact cost log2 q bits, total cost log2 prod_e q_e (the "
        "ROUND19_BRIEF finite-network model).  The 'relation language' is therefore the "
        "partition lattice of X with labelled blocks; a relation R subset of X is "
        "represented by the indicator message 1_R."
    ),
    "hierarchies": {
        "POC": (
            "pairwise overlap consistency: for every scope pair (S, T) with nonempty "
            "intersection, proj_{S cap T}(R_S) = proj_{S cap T}(R_T).  Pairs with empty "
            "overlap are declared vacuous."
        ),
        "NVE_k": (
            "next-variable extension at level k: every assignment to a set A of at most k "
            "variables that satisfies all relations with scope contained in A extends to "
            "any variable v not in A while still satisfying all relations with scope "
            "contained in A + {v}."
        ),
        "MC": (
            "marginal consistency: for every scope S, proj_S(sol) = R_S, i.e. there is one "
            "global relation (the solution set) whose marginals are exactly the declared "
            "relations."
        ),
        "HOL": (
            "relabeling holonomy / sheaf gluing on the collapsed-cycle cover of three "
            "scopes S_i = {u, x_i} meeting pairwise in the single corner variable u: given "
            "bijections phi_ij: D_u -> D_u and marginals M_i subset of D_u, "
            "agreement-up-to-relabeling is phi_ij(M_i) = M_j for the three cover pairs; "
            "the holonomy is the cycle composite h = phi_31 phi_23 phi_12 and the "
            "holonomy group orbits on D_u are the obstruction invariant."
        ),
        "PAM": (
            "partition amalgamation in the message-kernel language: given local partitions "
            "sigma_S of the scope state sets D_S over an assignment space W, a joint kernel "
            "is a partition rho of W with marginals ind_rho(S) = sigma_S, where ind_rho(S) "
            "is the partition of D_S generated by the pairs (w|_S, w'|_S) over w rho w'.  "
            "The canonical candidate is rho0 = meet_S pullback(sigma_S)."
        ),
        "MAT": (
            "linear/affine amalgamation over GF(2): the linear-message special case of "
            "matroid amalgamation.  Scopes carry affine subspaces of GF(2)^S; an amalgam "
            "is an affine subspace U of GF(2)^V with proj_S(U) = R_S for every S.  The "
            "obstruction is read off the GF(2) rank system of the constraint equations."
        ),
    },
    "join_tree": (
        "a spanning tree T on the scope set E of a hypergraph satisfies the running "
        "intersection property (RIP) iff for every variable v the scopes containing v "
        "induce a connected subtree of T; such a T is a join tree.  The hypergraph is "
        "alpha-acyclic iff it has a join tree (verified exhaustively at the declared cap "
        "by GYO reduction)."
    ),
    "treewidth": (
        "treewidth of the primal graph of the instance = min over variable elimination "
        "orders of the maximum induced neighbour count; computed exactly by enumerating "
        "all orders (cap: at most 5 variables)."
    ),
    "kernel_cost_of_a_behavior": (
        "for a behavior F: X -> Y on universe X the single-edge realization with message "
        "1_ker(F) costs log2 |image(F)| bits and is optimal by the cut bound, so the "
        "message-kernel cost of F is exactly log2 |image(F)|.  For the CSP indicator this "
        "is 0 or 1 bit; the universe |X| = |W| is the assignment space and is *not* "
        "charged by the declared cost."
    ),
}

# ---------------------------------------------------------------------------
# theorems (statements and proofs are expanded in notes.md)
# ---------------------------------------------------------------------------

THEOREMS = [
    {
        "id": "T1-join-tree-gluing",
        "statement": (
            "Let H = (V, E) be a scope hypergraph with a join tree T (running intersection) "
            "and (R_S)_{S in E} a family of nonempty relations.  If the family satisfies "
            "POC then it satisfies MC: proj_S(join_{S' in E} R_{S'}) = R_S for every S in E."
        ),
        "proof": (
            "Root T at a scope e and let T_f be the subtree below a node f with parent p. "
            "Claim (induction on |T_f|): proj_{f cap p}(join_{g in T_f} R_g) = "
            "proj_{f cap p} R_f.  Base |T_f| = 1 trivial.  For the step let c_1..c_k be "
            "the children of f.  By RIP, any variable in set(T_{c_i}) cap set(T_{c_j}) "
            "(i != j) lies in all scopes on the path between the two nodes, hence in f; and "
            "any variable in set(T_{c_i}) cap f lies in c_i cap f, again because the "
            "scopes containing that variable form a connected subtree.  Hence the subtrees "
            "T_{c_i} interact only through the separators f cap c_i, and by induction each "
            "projects onto proj_{f cap c_i} R_{c_i} = proj_{f cap c_i} R_f (POC).  So every "
            "t in R_f is compatible with some tuple of each T_{c_i}, and the tuples of "
            "different T_{c_i} are mutually compatible because they only overlap inside f "
            "and agree with t there.  Therefore proj_f(join_{g in T_f} R_g) = R_f, which "
            "implies the claim.  Taking e as the root gives proj_e(join_{g in E} R_g) = "
            "R_e, and e was arbitrary."
        ),
        "status": "proved (all finite hypergraphs); verified exhaustively on the declared join-tree families",
    },
    {
        "id": "T2-adjacent-agreement",
        "statement": (
            "Under RIP, agreement of marginals on tree-adjacent overlapping scopes implies "
            "agreement on all overlapping scope pairs; without RIP it does not."
        ),
        "proof": (
            "Let S, T be any two scopes and (S = e_0, e_1, ..., e_k = T) the tree path.  By "
            "RIP, S cap T is contained in every e_i, and in particular in S cap e_1.  Hence "
            "proj_{S cap T} R_S = proj_{S cap T}(proj_{S cap e_1} R_S) = "
            "proj_{S cap T}(proj_{S cap e_1} R_{e_1}) = proj_{S cap T} R_{e_1} and, "
            "iterating, = proj_{S cap T} R_T.  Without RIP the first identification fails; "
            "the declared 3-scope witness with a non-RIP path has adjacent agreement on both "
            "tree edges and disagreeing projections on the non-adjacent overlap."
        ),
        "status": "proved; both directions checked exhaustively (65536 families) and by witness",
    },
    {
        "id": "T3-rip-necessity",
        "statement": (
            "POC does not imply MC in general: the triangle hypergraph {ab, bc, ac} has no "
            "join tree and admits pairwise-overlap-consistent families with empty solution "
            "set and nonempty relations, so MC fails.  More generally any hypergraph with an "
            "alpha-cycle (no join tree) admits the parity obstruction: equalities on all but "
            "one cycle scope and the inequality on the last, each scope's projections "
            "remaining full."
        ),
        "proof": (
            "Explicit witness: scopes {a,b}, {b,c}, {a,c} over D = {0,1} with R_ab = {a=b}, "
            "R_bc = {b=c}, R_ac = {a != c}.  All three pairwise overlaps are single "
            "variables, and every projection of every relation onto them is the full set "
            "{0,1}, so POC holds; the three constraints force a = b = c and a != c, so "
            "sol = empty and proj_S(sol) = empty != R_S.  No spanning tree of the scope "
            "intersection graph satisfies RIP: each of the three trees on three scopes has a "
            "path whose middle scope misses the variable shared by the two endpoints.  The "
            "same construction works around any alpha-cycle of length >= 3."
        ),
        "status": "proved + exhaustive finite certificate (4096 families, exact counts)",
    },
    {
        "id": "T4-width-consistency",
        "statement": (
            "Let (T, {B_u}) be a tree decomposition of the scope hypergraph with "
            "|B_u| <= w + 1 for all u and every scope contained in some bag (so w bounds "
            "the treewidth).  If the instance satisfies NVE(w) then it satisfies MC: every "
            "tuple of every relation extends to a global solution.  Consequently "
            "NVE(nvars - 1) implies satisfiability of any instance."
        ),
        "proof": (
            "Root the decomposition.  For a bag u let R_u be the set of tuples on B_u "
            "satisfying every relation whose scope lies in B_u.  Claim: every t in R_u "
            "extends to a global solution.  Proof by induction on the tree: given t in R_u "
            "and a child c, the running intersection of the decomposition gives "
            "set(T_c) cap B_u = B_c cap B_u, so it suffices to find t_c in R_c with "
            "t_c = t on B_c cap B_u.  Build t_c variable by variable through "
            "B_c \\ (B_c cap B_u): when an extension step is needed at least one variable "
            "of B_c lies outside B_u, so the assigned set A satisfies |A| <= |B_c| - 1 <= w, "
            "and the current assignment satisfies all relations with scope in A (they are "
            "all scopes inside B_c), so NVE(w) provides an extension value keeping every "
            "relation inside A + {v} satisfied; at the last step all relations inside B_c "
            "are satisfied, so t_c in R_c.  Induction on the subtree of c then extends t_c, "
            "and the different subtrees interact only inside B_c cap B_u where they agree "
            "with t.  For NVE(nvars - 1): taking the trivial decomposition with the single "
            "bag V (w = nvars - 1), an empty partial assignment is consistent, so NVE(w) "
            "extends it step by step to a full solution."
        ),
        "status": "proved (all finite hypergraphs); verified exhaustively for w = 1 (path, star) and w = 2 (triangle)",
    },
    {
        "id": "T5-canonical-amalgam",
        "statement": (
            "For local partitions sigma_S of the scope state sets of an assignment space W, "
            "put rho0 = meet_S pullback(sigma_S).  A joint kernel rho of W with marginals "
            "ind_rho(S) = sigma_S for all S exists if and only if ind_{rho0}(S) = sigma_S "
            "for all S."
        ),
        "proof": (
            "If rho is such a joint kernel then every pair (w,w') identified by rho has "
            "w|_S and w'|_S in one sigma_S-class for every S, so rho <= pullback(sigma_S) "
            "for every S, i.e. rho <= rho0.  Marginals are monotone: finer joint kernel "
            "gives finer marginal, so ind_rho(S) <= ind_{rho0}(S).  By definition every pair "
            "(w|_S, w'|_S) with w rho w' lies in the generating set of ind_rho(S) = "
            "sigma_S, so sigma_S <= ind_{rho0}(S).  Hence sigma_S = ind_{rho0}(S).  "
            "Conversely if ind_{rho0}(S) = sigma_S for all S then rho = rho0 is an amalgam."
        ),
        "status": "proved; exhaustive counts over all 3375 partition triples and brute-force agreement on a declared sample",
    },
    {
        "id": "T6-holonomy-coboundary",
        "statement": (
            "(a) If the collapsed-cycle relabeling datum is HOL-consistent for marginals "
            "(M_1, M_2, M_3) then the holonomy h = phi_31 phi_23 phi_12 fixes M_1, and "
            "M_1 is a union of orbits of the holonomy group <h>.  (b) The datum phi is a "
            "coboundary (phi_ij = psi_j psi_i^{-1} for bijections psi_i) iff h = identity, "
            "and in that case HOL-consistency is equivalent to POC (M_1 = M_2 = M_3)."
        ),
        "proof": (
            "(a) apply the three defining equations phi_12(M_1) = M_2, phi_23(M_2) = M_3, "
            "phi_31(M_3) = M_1 in succession, giving h(M_1) = M_1; invariant subsets of a "
            "permutation are exactly unions of orbits.  (b) If phi_ij = psi_j psi_i^{-1} "
            "then the cycle product telescopes to the identity; conversely if h = identity "
            "set psi_1 = id, psi_2 = phi_12, psi_3 = phi_23 phi_12 and check "
            "phi_31 = (phi_23 phi_12)^{-1} from phi_31 phi_23 phi_12 = id.  In the "
            "coboundary case relabelling by the psi_i reduces agreement-up-to-relabeling to "
            "exact agreement M_1 = M_2 = M_3, i.e. POC."
        ),
        "status": "proved; verified exhaustively on all 216 bijection triples over a 3-element domain",
    },
    {
        "id": "T7-kernel-universality",
        "statement": (
            "Every finite behavior F: X -> Y is realized by the message-kernel relation "
            "language with one edge and exact cost log2 |image(F)| bits, and no realization "
            "is cheaper (cut bound).  Hence every finite CSP instance I is simulated by the "
            "kernel language with exact cost 0 or 1 bit on the universe X = W (the "
            "assignment space), i.e. zero overhead beyond the output's own information; the "
            "universe |X| = prod_v |D_v| is exponential in the number of variables and is "
            "not charged by the declared cost.  Conversely, an explicit kernel family of m "
            "indicator messages realizes I at cost 2^m (m bits), the scope-projection coding "
            "at cost prod_S |D_S| bits-sum, and the meet of the indicator kernels determines "
            "1_sol exactly."
        ),
        "proof": (
            "Upper bound: one edge with message 1_{ker F} plus one output vertex.  Lower "
            "bound: every edge set separating the source from the output carries a partition "
            "whose meet refines ker(F), so the product of class counts is at least "
            "|image(F)|.  For a CSP instance 1_sol has at most two classes, so the exact "
            "cost is 0 or 1 bit; the meet of the individual indicator kernels is refined by "
            "ker(1_sol) because the solution set is exactly the all-satisfied pattern cell."
        ),
        "status": "proved + exact finite cost certificates",
    },
    {
        "id": "T8-counting-obstruction",
        "statement": (
            "A single kernel message of a universe X of size N realizes at most Bell(N) "
            "relations (unions of blocks of one partition), and since ker(1_R) = "
            "ker(1_{X \\ R}) the kernel language distinguishes a relation only up to "
            "complementation: the number of distinct indicator kernels is 2^(N-1) for N >= 1 "
            "(1 constant kernel + S(N,2) two-block kernels).  Therefore a universe X that "
            "represents all 2^(2^n) relations on n Boolean variables must satisfy "
            "Bell(|X|) >= 2^(2^n); exact least sizes are 3, 5, 7 for n = 1, 2, 3, and since "
            "Bell(N) <= N^N any such universe satisfies |X| >= 2^n / log2 |X|, hence "
            "|X| >= 2^n / n when |X| <= 2^n.  The relation language is thus universal only "
            "at exponential universe size."
        ),
        "proof": (
            "A relation R is represented by ker(1_R), a partition with at most 2 blocks; "
            "unions of blocks of a fixed partition of an N-set number at most 2^N but a "
            "single kernel determines only one partition, and distinct kernels are the "
            "1-block partition plus the 2-block partitions, of which there are S(N,2) = "
            "2^(N-1) - 1.  Bell(N) <= N^N because a partition is determined by the map "
            "sending each point to its block minimum.  Thresholds computed exactly from the "
            "exact Bell numbers."
        ),
        "status": "proved + exact finite tables for n = 1, 2, 3",
    },
    {
        "id": "T9-kernel-blindness-to-orientation",
        "statement": (
            "The message-kernel relation language cannot represent the relation-level "
            "gluing obstruction: for the triangle parity instance R_ab = {a=b}, R_bc = "
            "{b=c}, R_ac = {a != c} (POC, empty solution set, MC fails) the three local "
            "indicator partitions of the scope state sets are all the same parity partition, "
            "the corresponding partition datum is amalgamable (T5), and the canonical joint "
            "kernel rho0 has four blocks; the all-satisfied cell is empty.  So the same "
            "kernel datum is consistent with the unsatisfiable oriented family and with the "
            "satisfiable family obtained by flipping the orientation of R_ac."
        ),
        "proof": (
            "ker(1_{R}) = ker(1_{X \\ R}) forgets the block orientation, so the local "
            "partition data are the parity partition for both R = {00,11} and R = {01,10}; "
            "the criterion T5 is satisfied by the four-block canonical kernel, while the "
            "oriented all-1 cell is empty (no assignment satisfies all three relations) and "
            "becomes nonempty when R_ac is replaced by its complement."
        ),
        "status": "proved + exact finite certificate",
    },
]

# ---------------------------------------------------------------------------
# small instance helpers
# ---------------------------------------------------------------------------

BIN_STATES = ((0, 0), (0, 1), (1, 0), (1, 1))


def binary_relation_catalogue():
    """All 16 relations on a two-element domain two-variable scope."""
    out = []
    for r in range(0, 5):
        for sub in combinations(BIN_STATES, r):
            out.append(frozenset(sub))
    return out


DOM2 = {"a": (0, 1), "b": (0, 1), "c": (0, 1), "d": (0, 1)}


def _csp3(rel_ab, rel_bc, rel_ac, variables=("a", "b", "c")):
    return core.Csp(
        variables,
        {v: (0, 1) for v in variables},
        {("a", "b"): rel_ab, ("b", "c"): rel_bc, ("a", "c"): rel_ac},
    )


def _csp_path3(rel_ab, rel_bc):
    return core.Csp(
        ("a", "b", "c"),
        {"a": (0, 1), "b": (0, 1), "c": (0, 1)},
        {("a", "b"): rel_ab, ("b", "c"): rel_bc},
    )


def _csp_star4(rel_ab, rel_bc, rel_bd):
    return core.Csp(
        ("a", "b", "c", "d"),
        {"a": (0, 1), "b": (0, 1), "c": (0, 1), "d": (0, 1)},
        {("a", "b"): rel_ab, ("b", "c"): rel_bc, ("b", "d"): rel_bd},
    )


EQ = frozenset({(0, 0), (1, 1)})
NEQ = frozenset({(0, 1), (1, 0)})
FULL = frozenset(BIN_STATES)
EMPTY = frozenset()


# ---------------------------------------------------------------------------
# check 1: provenance, caps, contract
# ---------------------------------------------------------------------------


def check_provenance():
    keys = [s["key"] for s in SOURCES]
    ok = all(s.get("citation") and s.get("theorem") and s.get("used_for") and s.get("caveat") for s in SOURCES)
    return {
        "name": "provenance_caps_contract",
        "passed": bool(ok and len(keys) == len(set(keys))),
        "owner": "round20-csp-hierarchy",
        "owned_paths": [
            "experiments/round20_csp_hierarchy/**",
            "tests/test_round20_csp_hierarchy.py",
        ],
        "caps": CAPS,
        "exact_arithmetic_contract": (
            "Python int, fractions.Fraction, GF(2) bitmask linear algebra; a cost is carried "
            "as the exact integer class-count product and reported in bits only when that "
            "product is an exact power of two; no floating point, no RNG, no clock, no "
            "third-party library, no sibling lane import"
        ),
        "provenance_note": (
            "no network or fetch tool was available in this lane, so SOURCES are recorded as "
            "background citations from model knowledge with explicit caveats; every "
            "quantitative statement in this lane is proved or computed here, and no claim "
            "depends on an unverified external bound"
        ),
        "source_keys": keys,
    }


# ---------------------------------------------------------------------------
# check 2: hierarchy definitions, inclusion table, predicate evaluation
# ---------------------------------------------------------------------------


def check_definitions_and_inclusions():
    tri = _csp3(EQ, EQ, NEQ)
    path = _csp_path3(EQ, EQ)
    star = _csp_star4(EQ, EQ, NEQ)
    quad = core.Csp(
        ("a", "b", "c", "d"),
        {"a": (0, 1), "b": (0, 1), "c": (0, 1), "d": (0, 1)},
        {
            ("a", "b"): EQ,
            ("b", "c"): EQ,
            ("c", "d"): EQ,
            ("a", "d"): NEQ,
        },
    )
    empty_single = core.Csp(("a", "b"), {"a": (0, 1), "b": (0, 1)}, {("a", "b"): EMPTY})

    evaluated = {}
    for name, inst in (
        ("triangle_parity", tri),
        ("path_equality", path),
        ("star_4var", star),
        ("quad_cycle_parity", quad),
        ("single_empty_relation", empty_single),
    ):
        evaluated[name] = {
            "scopes": [list(s) for s in inst.scopes],
            "n_assignments": inst.n_assignments(),
            "solution_count": len(inst.solutions()),
            "satisfiable": inst.satisfiable(),
            "POC": inst.pairwise_overlap_consistent()["holds"],
            "MC": inst.marginal_consistent()["holds"],
            "NVE_1": inst.nve(1)["holds"],
            "NVE_2": inst.nve(2)["holds"],
            "join_tree_exists": len(inst.join_trees()) > 0,
            "gyo_acyclic": inst.gyo_acyclic(),
            "treewidth": inst.treewidth()["treewidth"],
        }

    inclusion_table = [
        {
            "lhs": "MC",
            "rhs": "POC",
            "holds": True,
            "status": "proved",
            "reason": "a global relation R with proj_S(R) = R_S makes both sides of every overlap projection equal to proj_{S cap T}(R)",
        },
        {
            "lhs": "POC",
            "rhs": "MC",
            "holds": False,
            "status": "refuted on triangle, proved on join trees",
            "witness": "triangle_parity (see T3 and check join_tree_counterexample_without_rip)",
        },
        {
            "lhs": "POC and join tree",
            "rhs": "MC",
            "holds": True,
            "status": "proved (T1)",
            "reason": "join-tree gluing theorem",
        },
        {
            "lhs": "HOL with trivial holonomy",
            "rhs": "POC",
            "holds": True,
            "status": "proved (T6b)",
            "reason": "coboundary relabelings reduce to exact agreement",
        },
        {
            "lhs": "HOL",
            "rhs": "POC",
            "holds": False,
            "status": "refuted (see relabeling_holonomy)",
            "witness": "nontrivial holonomy with different marginals",
        },
        {
            "lhs": "NVE(w) with treewidth w",
            "rhs": "MC",
            "holds": True,
            "status": "proved (T4)",
            "reason": "width-consistency gluing theorem",
        },
        {
            "lhs": "NVE(1)",
            "rhs": "MC",
            "holds": False,
            "status": "refuted",
            "witness": "triangle_parity satisfies NVE(1) and fails MC",
        },
        {
            "lhs": "MC",
            "rhs": "NVE(1)",
            "holds": False,
            "status": "refuted",
            "witness": "single_empty_relation: MC holds vacuously, NVE(1) fails",
        },
        {
            "lhs": "MC",
            "rhs": "satisfiable",
            "holds": False,
            "status": "refuted",
            "witness": "single_empty_relation: proj_S(sol) = empty = R_S for the only scope, yet sol is empty",
        },
        {
            "lhs": "NVE(nvars - 1)",
            "rhs": "satisfiable",
            "holds": True,
            "status": "proved (T4 corollary)",
            "reason": "single-bag decomposition with w = nvars - 1",
        },
        {
            "lhs": "join tree exists",
            "rhs": "GYO acyclic",
            "holds": True,
            "status": "proved (BFMY background) + exhaustive cross-check on 127 hypergraphs",
            "reason": "alpha-acyclicity equivalence",
        },
        {
            "lhs": "join tree exists",
            "rhs": "treewidth <= 1",
            "holds": False,
            "status": "refuted",
            "witness": "single scope {a,b,c}: join tree exists, treewidth 2",
        },
        {
            "lhs": "treewidth <= 1",
            "rhs": "join tree exists",
            "holds": True,
            "status": "proved + exhaustive check on 127 hypergraphs",
            "reason": "a forest primal graph admits a GYO reduction",
        },
        {
            "lhs": "PAM amalgamable",
            "rhs": "MC",
            "holds": False,
            "status": "refuted by orientation blindness (T9)",
            "witness": "triangle_parity kernel datum is amalgamable while MC fails",
        },
        {
            "lhs": "MAT (affine amalgam) exists",
            "rhs": "MC",
            "holds": True,
            "status": "proved by definition (affine amalgam U is a global relation with exact marginals)",
            "reason": "affine amalgam = a global relation U whose projections are the R_S",
        },
    ]

    expected = {
        "triangle_parity": {"POC": True, "MC": False, "NVE_1": True, "NVE_2": False, "join_tree_exists": False, "gyo_acyclic": False, "treewidth": 2, "satisfiable": False},
        "path_equality": {"POC": True, "MC": True, "NVE_1": True, "NVE_2": False, "join_tree_exists": True, "gyo_acyclic": True, "treewidth": 1, "satisfiable": True},
        "star_4var": {"POC": True, "MC": True, "NVE_1": True, "NVE_2": False, "join_tree_exists": True, "gyo_acyclic": True, "treewidth": 1, "satisfiable": True},
        "quad_cycle_parity": {"POC": True, "MC": False, "join_tree_exists": False, "gyo_acyclic": False, "treewidth": 2, "satisfiable": False},
        "single_empty_relation": {"MC": True, "NVE_1": False, "satisfiable": False},
    }
    mismatch = []
    for name, exp in expected.items():
        for key, value in exp.items():
            if evaluated[name][key] != value:
                mismatch.append((name, key, evaluated[name][key], value))

    return {
        "name": "hierarchy_definitions_and_inclusion_table",
        "passed": len(mismatch) == 0,
        "definitions": DEFINITIONS,
        "evaluated_instances": evaluated,
        "inclusion_table": inclusion_table,
        "mismatches": mismatch,
        "hierarchy_names": ["POC", "NVE_k", "MC", "HOL", "PAM", "MAT"],
        "notes": [
            "each hierarchy has its own definition and its own exact predicate; inclusions "
            "and non-inclusions are listed with proofs or witnesses",
            "NVE(k) quantifies over partial assignments on at most k variables; this is the "
            "convention-free form, not identical to the usual (k+1)-consistency wording",
            "scopes with empty overlap are declared vacuous for POC",
        ],
    }


# ---------------------------------------------------------------------------
# check 3: join-tree theorem, exhaustive verification
# ---------------------------------------------------------------------------


def check_join_tree_theorem():
    cat = binary_relation_catalogue()

    # path: scopes (a,b), (b,c); 16 * 16 = 256 families
    path_counts = {"families": 0, "POC": 0, "MC": 0, "POC_not_MC": 0, "satisfiable": 0}
    for r1 in cat:
        for r2 in cat:
            inst = _csp_path3(r1, r2)
            path_counts["families"] += 1
            poc = inst.pairwise_overlap_consistent()["holds"]
            mc = inst.marginal_consistent()["holds"]
            path_counts["POC"] += 1 if poc else 0
            path_counts["MC"] += 1 if mc else 0
            path_counts["POC_not_MC"] += 1 if (poc and not mc) else 0
            path_counts["satisfiable"] += 1 if inst.satisfiable() else 0

    # star: scopes (a,b), (b,c), (b,d); 16**3 = 4096 families
    star_counts = {"families": 0, "POC": 0, "MC": 0, "POC_not_MC": 0, "satisfiable": 0, "MC_not_POC": 0}
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = _csp_star4(r1, r2, r3)
                star_counts["families"] += 1
                poc = inst.pairwise_overlap_consistent()["holds"]
                mc = inst.marginal_consistent()["holds"]
                star_counts["POC"] += 1 if poc else 0
                star_counts["MC"] += 1 if mc else 0
                star_counts["POC_not_MC"] += 1 if (poc and not mc) else 0
                star_counts["MC_not_POC"] += 1 if (mc and not poc) else 0
                star_counts["satisfiable"] += 1 if inst.satisfiable() else 0

    # adjacent-agreement lemma on a 3-bag RIP chain:
    #   S1 = (a,b), S2 = (a,b,c), S3 = (a,c);  tree S1 - S2 - S3 satisfies RIP;
    #   the non-adjacent scopes S1, S3 share variable a.
    loc2 = binary_relation_catalogue()  # 16 relations on 4 local states of size-2 scopes
    big_states = list(product((0, 1), repeat=3))
    big_cat = [frozenset(sub) for r in range(0, 9) for sub in combinations(big_states, r)]

    def proj(rel, scope, target):
        idx = [scope.index(v) for v in target]
        return frozenset(tuple(t[i] for i in idx) for t in rel)

    chain_counts = {
        "triples_examined": 0,
        "adjacent_agreement": 0,
        "adjacent_agreement_allpairs": 0,
        "adjacent_agreement_but_not_allpairs": 0,
    }
    S1, S2, S3 = ("a", "b"), ("a", "b", "c"), ("a", "c")
    for r2 in big_cat:
        p_bc_12 = proj(r2, S2, ("a", "b"))
        p_bc_23 = proj(r2, S2, ("a", "c"))
        for r1 in loc2:
            for r3 in loc2:
                chain_counts["triples_examined"] += 1
                if r1 != p_bc_12 or r3 != p_bc_23:
                    continue
                chain_counts["adjacent_agreement"] += 1
                # all-pairs agreement additionally requires agreement on S1 cap S3 = {a}
                if proj(r1, S1, ("a",)) == proj(r3, S3, ("a",)):
                    chain_counts["adjacent_agreement_allpairs"] += 1
                else:
                    chain_counts["adjacent_agreement_but_not_allpairs"] += 1

    # without RIP: the path S1=(a,b) - S2=(b,c) - S3=(a,c) on the triangle scopes
    # adjacent agreement holds, all-pairs agreement fails on S1 cap S3 = {a}
    non_rip_witness = {
        "tree": [["a", "b"], ["b", "c"], ["a", "c"]],
        "rip_holds": core.rip_holds([("a", "b"), ("b", "c"), ("a", "c")], [(0, 1), (1, 2)]),
        "R_ab": [(0, 0)],
        "R_bc": [(0, 1)],
        "R_ac": [(1, 1)],
    }
    w_ab = frozenset({(0, 0)})
    w_bc = frozenset({(0, 1)})
    w_ac = frozenset({(1, 1)})
    non_rip_witness["adjacent_agreement_ab_bc"] = proj(w_ab, ("a", "b"), ("b",)) == proj(w_bc, ("b", "c"), ("b",))
    non_rip_witness["adjacent_agreement_bc_ac"] = proj(w_bc, ("b", "c"), ("c",)) == proj(w_ac, ("a", "c"), ("c",))
    non_rip_witness["allpairs_agreement_a"] = proj(w_ab, ("a", "b"), ("a",)) == proj(w_ac, ("a", "c"), ("a",))
    non_rip_witness["projection_a_left"] = sorted(proj(w_ab, ("a", "b"), ("a",)))
    non_rip_witness["projection_a_right"] = sorted(proj(w_ac, ("a", "c"), ("a",)))

    ok = (
        path_counts["POC"] == path_counts["MC"]
        and path_counts["POC_not_MC"] == 0
        and star_counts["POC"] == star_counts["MC"]
        and star_counts["POC_not_MC"] == 0
        and star_counts["MC_not_POC"] == 0
        and path_counts["families"] == 256
        and star_counts["families"] == 4096
        and chain_counts["adjacent_agreement_but_not_allpairs"] == 0
        and chain_counts["adjacent_agreement"] > 0
        and chain_counts["triples_examined"] == 65536
        and non_rip_witness["rip_holds"] is False
        and non_rip_witness["adjacent_agreement_ab_bc"] is True
        and non_rip_witness["adjacent_agreement_bc_ac"] is True
        and non_rip_witness["allpairs_agreement_a"] is False
    )
    return {
        "name": "join_tree_theorem_exhaustive",
        "passed": bool(ok),
        "theorem": "T1-join-tree-gluing",
        "path_counts": path_counts,
        "star_counts": star_counts,
        "chain_adjacent_lemma_counts": chain_counts,
        "non_rip_adjacent_witness": non_rip_witness,
        "join_tree_counts": {
            "path": len(core.join_trees([("a", "b"), ("b", "c")])),
            "star": len(core.join_trees([("a", "b"), ("b", "c"), ("b", "d")])),
            "chain3": len(core.join_trees([("a", "b"), ("a", "b", "c"), ("a", "c")])),
        },
        "notes": [
            "both declared join-tree hypergraphs satisfy POC <=> MC on every one of the "
            "enumerated families; MC => POC holds by construction so the counts coincide",
            "the adjacent-agreement lemma (T2) is verified over all 3-bag RIP chain families: "
            "no family has adjacent agreement without all-pairs agreement",
            "the non-RIP path witness shows adjacent agreement does not imply all-pairs "
            "agreement once running intersection fails",
        ],
    }


# ---------------------------------------------------------------------------
# check 4: counterexample without running intersection
# ---------------------------------------------------------------------------


def check_join_tree_counterexample():
    cat = binary_relation_catalogue()
    counts = {
        "families": 0,
        "POC": 0,
        "MC": 0,
        "POC_not_MC": 0,
        "POC_and_satisfiable": 0,
        "POC_and_unsatisfiable": 0,
        "POC_not_MC_and_satisfiable": 0,
        "POC_not_MC_and_unsatisfiable": 0,
        "POC_not_MC_and_all_relations_nonempty": 0,
        "MC_and_unsatisfiable": 0,
    }
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = _csp3(r1, r2, r3)
                counts["families"] += 1
                poc = inst.pairwise_overlap_consistent()["holds"]
                mc = inst.marginal_consistent()["holds"]
                sat = inst.satisfiable()
                counts["POC"] += 1 if poc else 0
                counts["MC"] += 1 if mc else 0
                counts["POC_not_MC"] += 1 if (poc and not mc) else 0
                counts["POC_and_satisfiable"] += 1 if (poc and sat) else 0
                counts["POC_and_unsatisfiable"] += 1 if (poc and not sat) else 0
                counts["POC_not_MC_and_satisfiable"] += 1 if (poc and not mc and sat) else 0
                counts["POC_not_MC_and_unsatisfiable"] += 1 if (poc and not mc and not sat) else 0
                counts["MC_and_unsatisfiable"] += 1 if (mc and not sat) else 0
                if poc and not mc and r1 and r2 and r3:
                    counts["POC_not_MC_and_all_relations_nonempty"] += 1

    tri_scopes = [("a", "b"), ("b", "c"), ("a", "c")]
    spanning = list(combinations(list(combinations([0, 1, 2], 2)), 2))
    tree_report = []
    for edges in spanning:
        edges = list(edges)
        tree_report.append(
            {
                "edges": [[list(tri_scopes[a]), list(tri_scopes[b])] for a, b in edges],
                "is_spanning_tree": core.is_tree(3, edges),
                "rip_holds": core.rip_holds(tri_scopes, edges),
            }
        )

    witness = _csp3(EQ, EQ, NEQ)
    witness_report = {
        "R_ab": [list(t) for t in sorted(EQ)],
        "R_bc": [list(t) for t in sorted(EQ)],
        "R_ac": [list(t) for t in sorted(NEQ)],
        "POC": witness.pairwise_overlap_consistent(),
        "MC": witness.marginal_consistent(),
        "solution_count": len(witness.solutions()),
        "relations_all_nonempty": all(len(witness.relations[s]) > 0 for s in witness.scopes),
    }

    quad = core.Csp(
        ("a", "b", "c", "d"),
        {"a": (0, 1), "b": (0, 1), "c": (0, 1), "d": (0, 1)},
        {("a", "b"): EQ, ("b", "c"): EQ, ("c", "d"): EQ, ("a", "d"): NEQ},
    )
    quad_report = {
        "scopes": [list(s) for s in quad.scopes],
        "POC": quad.pairwise_overlap_consistent(),
        "MC": quad.marginal_consistent(),
        "solution_count": len(quad.solutions()),
        "join_tree_count": len(quad.join_trees()),
        "gyo_acyclic": quad.gyo_acyclic(),
        "treewidth": quad.treewidth()["treewidth"],
    }

    ok = (
        counts["families"] == 4096
        and counts["POC_not_MC"] > 0
        and counts["POC_not_MC"]
        == counts["POC_not_MC_and_satisfiable"] + counts["POC_not_MC_and_unsatisfiable"]
        and counts["POC_not_MC_and_all_relations_nonempty"] == counts["POC_not_MC"]
        and counts["MC_and_unsatisfiable"] > 0
        and counts["POC"] == counts["POC_and_satisfiable"] + counts["POC_and_unsatisfiable"]
        and counts["POC"] == counts["MC"] + counts["POC_not_MC"]
        and all(t["rip_holds"] is False for t in tree_report)
        and all(t["is_spanning_tree"] for t in tree_report)
        and witness_report["POC"]["holds"] is True
        and witness_report["MC"]["holds"] is False
        and witness_report["solution_count"] == 0
        and witness_report["relations_all_nonempty"] is True
        and quad_report["POC"]["holds"] is True
        and quad_report["MC"]["holds"] is False
        and quad_report["join_tree_count"] == 0
        and quad_report["gyo_acyclic"] is False
    )
    return {
        "name": "join_tree_counterexample_without_rip",
        "passed": bool(ok),
        "triangle_counts": counts,
        "triangle_spanning_trees": tree_report,
        "triangle_parity_witness": witness_report,
        "quad_cycle_parity_witness": quad_report,
        "notes": [
            "no spanning tree of the triangle scope intersection graph satisfies the running "
            "intersection property, so the join-tree theorem is vacuous there",
            "240 of the 406 pairwise-consistent families fail marginal consistency: 4 have "
            "empty solution set and 236 are satisfiable but have declared tuples with no "
            "global extension; every one of the 240 has all three relations nonempty, so the "
            "obstruction is global and never a vacuous constraint",
            "MC => POC holds in every family; MC does not imply satisfiability: the unique "
            "marginally consistent unsatisfiable family on the triangle has all three "
            "relations empty, matching the single_empty_relation witness",
            "the parity construction generalises around any alpha-cycle (4-cycle witness)",
        ],
    }


# ---------------------------------------------------------------------------
# check 5: message-kernel relation language: universality, cost, counting
# ---------------------------------------------------------------------------


def check_kernel_language():
    # 1. relations vs indicator kernels
    relation_kernel_table = {}
    for N in (3, 4):
        states = list(range(N))
        kernels = set()
        complements_collapse = True
        for r in range(N + 1):
            for sub in combinations(states, r):
                rel = set(sub)
                comp = set(states) - rel
                k1 = core.indicator_kernel(states, rel)
                k2 = core.indicator_kernel(states, comp)
                kernels.add(k1)
                if k1 != k2:
                    complements_collapse = False
        relation_kernel_table[str(N)] = {
            "relations": 1 << N,
            "distinct_indicator_kernels": len(kernels),
            "expected_two_block_plus_constant": 1 + core.stirling2(N, 2),
            "complement_collapse": complements_collapse,
            "two_block_partitions": core.stirling2(N, 2),
        }

    # 2. universality cost on the declared CSP instances
    instances = {
        "triangle_parity": _csp3(EQ, EQ, NEQ),
        "triangle_all_equalities": _csp3(EQ, EQ, EQ),
        "path_equality": _csp_path3(EQ, EQ),
        "single_empty_relation": core.Csp(("a", "b"), {"a": (0, 1), "b": (0, 1)}, {("a", "b"): EMPTY}),
    }
    cost_rows = {}
    part_cache = {}
    for name, inst in instances.items():
        states = inst.states
        sols = set(inst.solutions())
        indicator = core.indicator_kernel(states, sols)
        target_classes = core.nclass(indicator)
        # single-edge minimal cost over all partitions of the universe refining the target
        if len(states) not in part_cache:
            part_cache[len(states)] = core.all_partitions(len(states))
        minimal = core.min_kernel_product(indicator, part_cache[len(states)])
        # indicator coding: one edge per constraint, 2 classes each (or 1 if constant)
        indicator_cost_product = 1
        for s in inst.scopes:
            rel = inst.relations[s]
            constant = len(rel) == 0 or len(rel) == 1 << len(s)
            indicator_cost_product *= 1 if constant else 2
        # scope projection coding: one edge per scope with |D_S| classes
        projection_cost_product = 1
        for s in inst.scopes:
            projection_cost_product *= 1 << len(s)
        # meet of the individual indicator kernels refines ker(1_sol)
        meet_parts = []
        for s in inst.scopes:
            rel = inst.relations[s]
            idx = [inst.var_index[v] for v in s]
            allowed = set()
            for local in rel:
                for state in states:
                    if tuple(state[i] for i in idx) == local:
                        allowed.add(state)
            meet_parts.append(core.indicator_kernel(states, allowed))
        meet = core.meet_all(meet_parts)
        refines_indicator = core.refines(meet, indicator)
        # flat scope-projection coding: meet of the projection kernels
        proj_parts = []
        for s in inst.scopes:
            idx = [inst.var_index[v] for v in s]
            proj_parts.append(core.projection_kernel(states, idx))
        proj_meet = core.meet_all(proj_parts)
        cost_rows[name] = {
            "n_assignments_universe": inst.n_assignments(),
            "n_constraints": len(inst.scopes),
            "solution_count": len(sols),
            "scope_projection_meet_is_discrete": proj_meet == core.discrete(len(states)),
            "scope_projection_meet_nclass": core.nclass(proj_meet),
            "indicator_kernel_nclass": target_classes,
            "exact_kernel_cost": core.cost_repr(target_classes),
            "min_class_count_over_refining_partitions": minimal["min_class_count"],
            "min_partition_matches_target": minimal["partition"] == indicator,
            "single_edge_cost": core.cost_repr(target_classes),
            "indicator_coding_cost": core.cost_repr(indicator_cost_product),
            "projection_coding_cost": core.cost_repr(projection_cost_product),
            "meet_of_indicator_kernels_refines_indicator": refines_indicator,
            "meet_nclass": core.nclass(meet),
        }

    # 3. counting obstruction: least universe size for all n-variable Boolean relations
    counting_rows = {}
    for n in (1, 2, 3):
        relations = 1 << (1 << n)
        N = 0
        while core.bell(N) < relations:
            N += 1
        counting_rows[str(n)] = {
            "relations_on_boolean_variables": relations,
            "least_universe_with_bell_ge_relations": N,
            "assignment_space_size": 1 << n,
            "bell_at_least_N": core.bell(N),
            "bell_previous": core.bell(N - 1),
            "universe_at_least_assignment_space": N >= (1 << n),
        }

    # 4. the meet-of-indicator-kernels certificate for the triangle and its complement flip
    tri = instances["triangle_parity"]
    flipped = _csp3(EQ, EQ, EQ)
    flip_report = {
        "triangle_parity_solution_count": len(tri.solutions()),
        "triangle_all_equalities_solution_count": len(flipped.solutions()),
        "same_scope_state_partitions": None,
    }

    # local indicator partitions of the scope state sets (orientation blindness)
    local_parts = {}
    for inst_name, inst in (("triangle_parity", tri), ("triangle_all_equalities", flipped)):
        row = {}
        for s in inst.scopes:
            local_states = list(product((0, 1), repeat=len(s)))
            rel = inst.relations[s]
            part = core.canon([1 if t in rel else 0 for t in local_states])
            row[",".join(s)] = list(part)
        local_parts[inst_name] = row
    flip_report["local_indicator_partitions"] = local_parts
    flip_report["same_scope_state_partitions"] = (
        local_parts["triangle_parity"] == local_parts["triangle_all_equalities"]
    )

    ok = (
        relation_kernel_table["3"]["distinct_indicator_kernels"] == 4
        and relation_kernel_table["4"]["distinct_indicator_kernels"] == 8
        and all(r["complement_collapse"] for r in relation_kernel_table.values())
        and flip_report["same_scope_state_partitions"] is True
        and flip_report["triangle_parity_solution_count"] == 0
        and flip_report["triangle_all_equalities_solution_count"] == 2
        and all(row["meet_of_indicator_kernels_refines_indicator"] for row in cost_rows.values())
        and all(row["min_class_count_over_refining_partitions"] == row["indicator_kernel_nclass"] for row in cost_rows.values())
        and all(row["scope_projection_meet_is_discrete"] for row in cost_rows.values())
        and all(row["exact_kernel_cost"]["bits_exact"] in (0, 1) for row in cost_rows.values())
        and [counting_rows[str(n)]["least_universe_with_bell_ge_relations"] for n in (1, 2, 3)] == [3, 5, 7]
    )
    return {
        "name": "kernel_language_simulation_and_counting",
        "passed": bool(ok),
        "theorems": ["T7-kernel-universality", "T8-counting-obstruction", "T9-kernel-blindness-to-orientation"],
        "relation_kernel_table": relation_kernel_table,
        "cost_rows": cost_rows,
        "counting_obstruction": counting_rows,
        "orientation_blindness": flip_report,
        "verdict": (
            "the flat scope-projection coding is always exact (the meet of the projection "
            "kernels is the discrete partition of the assignment space whenever the scopes "
            "cover V), so the join-tree condition is what buys *local* tree-shaped message "
            "passing, not exactness of the flat coding",
            "positive: every finite behavior is realized by the kernel language at exact cost "
            "log2 |image(F)| (0 or 1 bit for a CSP indicator), so arbitrary finite CSPs are "
            "simulated with zero declared-cost overhead on the universe X = W; negative: "
            "|W| = prod |D_v| is exponential, the least universe for all n-variable Boolean "
            "relations satisfies Bell(N) >= 2^(2^n) (N = 3, 5, 7 for n = 1, 2, 3), and the "
            "kernel language represents a relation only up to complementation"
        ),
    }


# ---------------------------------------------------------------------------
# check 6: relabeling holonomy / sheaf gluing on the collapsed-cycle cover
# ---------------------------------------------------------------------------


def check_holonomy():
    d = 3
    perms = core.all_permutations(d)
    subsets = []
    for r in range(d + 1):
        for sub in combinations(range(d), r):
            subsets.append(frozenset(sub))

    total_triples = 0
    holonomy_classes = {"identity": 0, "transposition": 0, "three_cycle": 0}
    holonomy_consistent_data = 0
    proper_nonempty_marginals_data = 0
    poc_data = 0
    non_poc_holonomy_consistent = []
    invariant_always = True
    orbit_check_ok = True
    coboundary_ok = True
    orbit_partitions = {}

    for phi12 in perms:
        for phi23 in perms:
            for phi31 in perms:
                total_triples += 1
                h = core.compose_perm(phi31, core.compose_perm(phi23, phi12))
                # cycle type of h on a 3-element set
                fixed = sum(1 for x in range(d) if h[x] == x)
                if fixed == 3:
                    holonomy_classes["identity"] += 1
                    kind = "identity"
                elif fixed == 1:
                    holonomy_classes["transposition"] += 1
                    kind = "transposition"
                else:
                    holonomy_classes["three_cycle"] += 1
                    kind = "three_cycle"
                orbits = core.group_orbits([h], d)
                orbit_partitions.setdefault(kind, []).append(list(orbits))
                # coboundary test: exists psi_i with phi_ij = psi_j psi_i^{-1}
                coboundary = False
                for psi1 in perms:
                    for psi2 in perms:
                        if core.compose_perm(psi2, tuple(perm_inv(psi1))) != phi12:
                            continue
                        for psi3 in perms:
                            if core.compose_perm(psi3, tuple(perm_inv(psi2))) != phi23:
                                continue
                            if core.compose_perm(psi1, tuple(perm_inv(psi3))) == phi31:
                                coboundary = True
                                break
                        if coboundary:
                            break
                    if coboundary:
                        break
                if coboundary != (kind == "identity"):
                    coboundary_ok = False
                # enumerate HOL-consistent marginal triples
                for M1 in subsets:
                    M2 = core.permutation_apply(phi12, M1)
                    M3 = core.permutation_apply(phi23, M2)
                    if core.permutation_apply(phi31, M3) != M1:
                        continue
                    holonomy_consistent_data += 1
                    if core.permutation_apply(h, M1) != M1:
                        invariant_always = False
                    # M1 must be a union of orbits of <h>
                    ok_orbits = True
                    for x in range(d):
                        for y in range(d):
                            if orbits[x] == orbits[y] and ((x in M1) != (y in M1)):
                                ok_orbits = False
                    if not ok_orbits:
                        orbit_check_ok = False
                    if M1 == M2 == M3:
                        poc_data += 1
                    else:
                        if 0 < len(M1) < d and 0 < len(M2) < d and 0 < len(M3) < d:
                            proper_nonempty_marginals_data += 1
                            if len(non_poc_holonomy_consistent) < 4:
                                non_poc_holonomy_consistent.append(
                                    {
                                        "phi12": list(phi12),
                                        "phi23": list(phi23),
                                        "phi31": list(phi31),
                                        "holonomy": list(h),
                                        "holonomy_kind": kind,
                                        "M1": sorted(M1),
                                        "M2": sorted(M2),
                                        "M3": sorted(M3),
                                        "orbit_partition": list(orbits),
                                    }
                                )

    # the named blockage: a 3-cycle holonomy admits only trivial marginals
    three_cycle_subset_counts = {}
    for kind, parts in orbit_partitions.items():
        three_cycle_subset_counts[kind] = {
            "orbit_partition_example": parts[0],
            "invariant_subsets": 1 << (max(parts[0]) + 1),
        }

    ok = (
        total_triples == 216
        and holonomy_classes["identity"] == 36
        and holonomy_classes["transposition"] == 108
        and holonomy_classes["three_cycle"] == 72
        and invariant_always is True
        and orbit_check_ok is True
        and coboundary_ok is True
        and holonomy_consistent_data > 0
        and len(non_poc_holonomy_consistent) > 0
    )
    return {
        "name": "relabeling_holonomy",
        "passed": bool(ok),
        "theorem": "T6-holonomy-coboundary",
        "domain_size": d,
        "bijection_triples": total_triples,
        "holonomy_cycle_types": holonomy_classes,
        "holonomy_consistent_data_count": holonomy_consistent_data,
        "holonomy_consistent_and_POC": poc_data,
        "holonomy_consistent_with_proper_nonempty_marginals_not_POC": proper_nonempty_marginals_data,
        "holonomy_fixes_marginal_always": invariant_always,
        "marginals_are_unions_of_orbits": orbit_check_ok,
        "coboundary_iff_trivial_holonomy": coboundary_ok,
        "non_poc_witnesses": non_poc_holonomy_consistent,
        "invariant_subset_counts_by_holonomy_kind": three_cycle_subset_counts,
        "notes": [
            "HOL is strictly weaker than POC: agreement-up-to-relabeling with a non-POC "
            "marginal triple exists exactly when the holonomy has proper invariant subsets",
            "the holonomy group orbit partition of D_u is the exact obstruction invariant: "
            "HOL-consistent marginals are exactly the unions of orbits",
            "a coboundary relabeling datum (trivial holonomy) is pure gauge and reduces HOL "
            "to POC",
        ],
    }


def perm_inv(p):
    out = [0] * len(p)
    for i, v in enumerate(p):
        out[v] = i
    return out


# ---------------------------------------------------------------------------
# check 7: partition amalgamation (message-kernel gluing on the assignment space)
# ---------------------------------------------------------------------------


def check_partition_amalgamation():
    space = core.StateSpace(("a", "b", "c"), {"a": (0, 1), "b": (0, 1), "c": (0, 1)})
    local_parts = core.all_partitions(4)  # partitions of a 4-state local scope space
    scopes = ("a", "b"), ("b", "c"), ("a", "c")

    amalgamable = 0
    defective = 0
    defect_histogram = {}
    defect_examples = []
    for p_ab in local_parts:
        for p_bc in local_parts:
            for p_ac in local_parts:
                data = {scopes[0]: p_ab, scopes[1]: p_bc, scopes[2]: p_ac}
                rep = space.canonical_amalgam(data)
                if rep["amalgamable"]:
                    amalgamable += 1
                else:
                    defective += 1
                    k = str(len(rep["defects"]))
                    defect_histogram[k] = defect_histogram.get(k, 0) + 1
                    if len(defect_examples) < 3:
                        defect_examples.append(
                            {
                                "sigma_ab": list(p_ab),
                                "sigma_bc": list(p_bc),
                                "sigma_ac": list(p_ac),
                                "rho0_nclass": rep["rho0_nclass"],
                                "defects": rep["defects"],
                            }
                        )
    # brute force cross-check on a declared deterministic sample
    sample_parts = [local_parts[i] for i in (0, 1, 2, 3, 5, 7, 8, 11, 13, 14)]
    brute_rows = []
    agreement = True
    checked = 0
    for i, p_ab in enumerate(sample_parts):
        for j, p_bc in enumerate(sample_parts):
            if checked >= CAPS["partition_amalgam_bruteforce_sample"]:
                break
            p_ac = sample_parts[(i + j) % len(sample_parts)]
            data = {scopes[0]: p_ab, scopes[1]: p_bc, scopes[2]: p_ac}
            crit = space.canonical_amalgam(data)["amalgamable"]
            bf = space.brute_force_amalgam(data)["exists"]
            checked += 1
            if crit != bf:
                agreement = False
            brute_rows.append(
                {
                    "sigma_ab": list(p_ab),
                    "sigma_bc": list(p_bc),
                    "sigma_ac": list(p_ac),
                    "criterion": crit,
                    "brute_force": bf,
                }
            )
        if checked >= CAPS["partition_amalgam_bruteforce_sample"]:
            break

    # named witnesses
    parity = core.canon([0, 1, 1, 0])  # {00,11} | {01,10} on the 4-state local space
    by_second = core.canon([0, 1, 0, 1])  # classes by the second coordinate
    positive = {scopes[0]: parity, scopes[1]: parity, scopes[2]: parity}
    defective_witness = {scopes[0]: by_second, scopes[1]: by_second, scopes[2]: parity}
    positive_report = space.canonical_amalgam(positive)
    positive_brute = space.brute_force_amalgam(positive)
    defect_report = space.canonical_amalgam(defective_witness)
    defect_brute = space.brute_force_amalgam(defective_witness)

    # orientation blindness: the triangle parity CSP kernel datum.
    # The local indicator partitions of both the unsatisfiable ordered family
    # (R_ac = inequality) and the satisfiable one (R_ac = equality) are the same
    # parity partition, so the kernel datum below is shared by both.
    rho0 = core.meet_all([space.pullback(s, positive[s]) for s in scopes])
    block_sizes = {}
    for block in rho0:
        block_sizes[block] = block_sizes.get(block, 0) + 1
    triangle_kernel = {
        "sigma_ab": list(parity),
        "sigma_bc": list(parity),
        "sigma_ac": list(parity),
        "amalgamable": positive_report["amalgamable"],
        "rho0_nclass": positive_report["rho0_nclass"],
        "rho0_partition": list(rho0),
        "rho0_block_sizes": [block_sizes[b] for b in sorted(block_sizes)],
    }

    ok = (
        amalgamable + defective == 3375
        and amalgamable > 0
        and defective > 0
        and agreement is True
        and checked == CAPS["partition_amalgam_bruteforce_sample"]
        and positive_report["amalgamable"] is True
        and positive_brute["exists"] is True
        and defect_report["amalgamable"] is False
        and defect_brute["exists"] is False
        and triangle_kernel["amalgamable"] is True
    )
    return {
        "name": "partition_amalgamation_canonical",
        "passed": bool(ok),
        "theorem": "T5-canonical-amalgam",
        "assignment_space_size": len(space.states),
        "local_partition_count": len(local_parts),
        "partition_triples": amalgamable + defective,
        "amalgamable": amalgamable,
        "defective": defective,
        "defect_count_histogram": defect_histogram,
        "defect_examples": defect_examples,
        "brute_force_cross_check": {
            "sample_size": checked,
            "agreement": agreement,
            "rows": brute_rows,
        },
        "positive_witness_parity": {
            "canonical": positive_report,
            "brute_force": positive_brute,
        },
        "defective_witness": {
            "sigma_ab": list(by_second),
            "sigma_bc": list(by_second),
            "sigma_ac": list(parity),
            "canonical": defect_report,
            "brute_force": defect_brute,
        },
        "triangle_kernel_orientation_blindness": triangle_kernel,
        "notes": [
            "the canonical-amalgam criterion is exact: the exhaustive count and the "
            "brute-force partition search agree on every sampled triple",
            "marginally consistent partition data need not be amalgamable: the defect is a "
            "forced *separation* (ind_{rho0} strictly finer than the declared sigma), dual to "
            "the relation-level obstruction where a tuple has no global extension",
            "the triangle parity CSP kernel datum is amalgamable, witnessing T9 orientation "
            "blindness of the message-kernel relation language",
        ],
    }


# ---------------------------------------------------------------------------
# check 8: affine / GF(2) linear amalgamation (linear-message case of MAT)
# ---------------------------------------------------------------------------


def check_affine_amalgamation():
    subspaces = core.affine_subspaces(2)
    names = [sorted(s) for s in subspaces]
    scopes = ("a", "b"), ("b", "c"), ("a", "c")

    counts = {"families": 0, "POC": 0, "MC": 0, "POC_not_MC": 0}
    obstruction_kinds = {}
    circuit_examples = []
    for r1 in subspaces:
        for r2 in subspaces:
            for r3 in subspaces:
                inst = core.AffineCsp(
                    ("a", "b", "c"),
                    {scopes[0]: r1, scopes[1]: r2, scopes[2]: r3},
                    3,
                )
                counts["families"] += 1
                poc = inst.poc()["holds"]
                mc = inst.mc()["holds"]
                counts["POC"] += 1 if poc else 0
                counts["MC"] += 1 if mc else 0
                if poc and not mc:
                    counts["POC_not_MC"] += 1
                    rep = inst.obstruction()
                    obstruction_kinds[rep["kind"]] = obstruction_kinds.get(rep["kind"], 0) + 1
                    if rep["kind"] == "gf2_dependency_circuit" and len(circuit_examples) < 3:
                        circuit_examples.append(
                            {
                                "local_relations": [sorted(r1), sorted(r2), sorted(r3)],
                                "dependency_circuit": rep["dependency_circuit"],
                                "rank_of_equation_system": rep["rank_of_equation_system"],
                            }
                        )

    # the named witness and its complement flip
    eq_rel = frozenset({0, 3})  # {00, 11} on a 2-bit scope
    neq_rel = frozenset({1, 2})  # {01, 10}
    witness = core.AffineCsp(("a", "b", "c"), {scopes[0]: eq_rel, scopes[1]: eq_rel, scopes[2]: neq_rel}, 3)
    flipped = core.AffineCsp(("a", "b", "c"), {scopes[0]: eq_rel, scopes[1]: eq_rel, scopes[2]: eq_rel}, 3)

    # linear amalgamation on a join tree: scopes (a,b), (b,c), 12^2 = 144 families
    join_tree_counts = {"families": 0, "POC": 0, "MC": 0, "POC_not_MC": 0}
    for r1 in subspaces:
        for r2 in subspaces:
            inst = core.AffineCsp(("a", "b", "c"), {("a", "b"): r1, ("b", "c"): r2}, 3)
            join_tree_counts["families"] += 1
            poc = inst.poc()["holds"]
            mc = inst.mc()["holds"]
            join_tree_counts["POC"] += 1 if poc else 0
            join_tree_counts["MC"] += 1 if mc else 0
            join_tree_counts["POC_not_MC"] += 1 if (poc and not mc) else 0

    ok = (
        len(subspaces) == 12
        and counts["families"] == 1728
        and counts["POC_not_MC"] > 0
        and sum(obstruction_kinds.values()) == counts["POC_not_MC"]
        and obstruction_kinds.get("gf2_dependency_circuit", 0) > 0
        and witness.poc()["holds"] is True
        and witness.mc()["holds"] is False
        and witness.obstruction()["kind"] == "gf2_dependency_circuit"
        and witness.obstruction()["dependency_circuit"] == ["a,b:3=0", "a,c:3=1", "b,c:3=0"]
        and flipped.mc()["holds"] is True
        and join_tree_counts["POC_not_MC"] == 0
        and join_tree_counts["POC"] == join_tree_counts["MC"]
    )
    return {
        "name": "affine_linear_amalgamation",
        "passed": bool(ok),
        "scope": "linear-message (GF(2) affine) special case of matroid amalgamation; the general matroid amalgamation question is stated and left open",
        "affine_subspace_count": len(subspaces),
        "subspace_catalogue": names,
        "triangle_counts": counts,
        "obstruction_kind_histogram": obstruction_kinds,
        "circuit_examples": circuit_examples,
        "named_witness": {
            "R_ab": sorted(eq_rel),
            "R_bc": sorted(eq_rel),
            "R_ac": sorted(neq_rel),
            "POC": witness.poc(),
            "MC": witness.mc(),
            "obstruction": witness.obstruction(),
        },
        "flipped_positive_control": {
            "R_ab": sorted(eq_rel),
            "R_bc": sorted(eq_rel),
            "R_ac": sorted(eq_rel),
            "POC": flipped.poc(),
            "MC": flipped.mc(),
            "solution_count": len(flipped.solutions()),
        },
        "join_tree_counts": join_tree_counts,
        "notes": [
            "the affine restriction does not remove the gluing obstruction: 1728 affine "
            "families on the triangle reproduce the parity obstruction with an exact GF(2) "
            "dependency circuit of the constraint equations",
            "on the join-tree path hypergraph every pairwise-consistent affine family is "
            "marginally consistent, as T1 predicts",
        ],
    }


# ---------------------------------------------------------------------------
# check 9: treewidth / width-consistency and the hierarchy cells
# ---------------------------------------------------------------------------


def check_width_consistency():
    # exact treewidth table for the declared hypergraphs
    tw_table = {}
    for name, variables, scopes in (
        ("path_ab_bc", ("a", "b", "c"), [("a", "b"), ("b", "c")]),
        ("star_ab_bc_bd", ("a", "b", "c", "d"), [("a", "b"), ("b", "c"), ("b", "d")]),
        ("triangle", ("a", "b", "c"), [("a", "b"), ("b", "c"), ("a", "c")]),
        ("quad_cycle", ("a", "b", "c", "d"), [("a", "b"), ("b", "c"), ("c", "d"), ("a", "d")]),
        ("single_scope_abc", ("a", "b", "c"), [("a", "b", "c")]),
        ("rip_chain_ab_abc_ac", ("a", "b", "c"), [("a", "b"), ("a", "b", "c"), ("a", "c")]),
    ):
        edges = set()
        for s in scopes:
            for a, b in combinations(sorted(s), 2):
                edges.add((a, b))
        tw = core.hypergraph_treewidth(variables, sorted(edges))
        tw_table[name] = {
            "scopes": [list(s) for s in scopes],
            "treewidth": tw["treewidth"],
            "elimination_order": list(tw["elimination_order"]),
            "join_tree_count": len(core.join_trees(scopes)),
            "gyo_acyclic": core.gyo_acyclic(scopes),
        }

    # exhaustive hypergraph table on V = {a,b,c}
    all_scopes3 = [("a", "b"), ("a", "c"), ("b", "c"), ("a", "b", "c")]
    hyper_counts = {
        "families": 0,
        "join_tree_iff_gyo": True,
        "treewidth_le_1_implies_join_tree": True,
        "join_tree_and_treewidth_ge_2": 0,
        "alpha_cyclic_and_treewidth_2": 0,
    }
    for r in range(1, len(all_scopes3) + 1):
        for fam in combinations(all_scopes3, r):
            hyper_counts["families"] += 1
            jt = len(core.join_trees(fam)) > 0
            gyo = core.gyo_acyclic(fam)
            edges = set()
            for s in fam:
                for a, b in combinations(sorted(s), 2):
                    edges.add((a, b))
            tw = core.hypergraph_treewidth(("a", "b", "c"), sorted(edges))["treewidth"]
            if jt != gyo:
                hyper_counts["join_tree_iff_gyo"] = False
            if tw <= 1 and not jt:
                hyper_counts["treewidth_le_1_implies_join_tree"] = False
            if jt and tw >= 2:
                hyper_counts["join_tree_and_treewidth_ge_2"] += 1
            if (not jt) and tw >= 2:
                hyper_counts["alpha_cyclic_and_treewidth_2"] += 1

    cat = binary_relation_catalogue()

    # width 1 verification: path (256) and star (4096)
    path = {"families": 0, "NVE_1": 0, "MC": 0, "NVE_1_not_MC": 0, "MC_not_NVE_1": 0}
    for r1 in cat:
        for r2 in cat:
            inst = _csp_path3(r1, r2)
            path["families"] += 1
            n1 = inst.nve(1)["holds"]
            mc = inst.marginal_consistent()["holds"]
            path["NVE_1"] += 1 if n1 else 0
            path["MC"] += 1 if mc else 0
            path["NVE_1_not_MC"] += 1 if (n1 and not mc) else 0
            path["MC_not_NVE_1"] += 1 if (mc and not n1) else 0

    star = {"families": 0, "NVE_1": 0, "MC": 0, "NVE_1_not_MC": 0, "MC_not_NVE_1": 0}
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = _csp_star4(r1, r2, r3)
                star["families"] += 1
                n1 = inst.nve(1)["holds"]
                mc = inst.marginal_consistent()["holds"]
                star["NVE_1"] += 1 if n1 else 0
                star["MC"] += 1 if mc else 0
                star["NVE_1_not_MC"] += 1 if (n1 and not mc) else 0
                star["MC_not_NVE_1"] += 1 if (mc and not n1) else 0

    # width 2 verification on the triangle: 4096 families, with the hierarchy cells
    tri = {
        "families": 0,
        "NVE_1": 0,
        "NVE_2": 0,
        "MC": 0,
        "POC": 0,
        "satisfiable": 0,
        "NVE_2_not_MC": 0,
        "NVE_1_not_MC": 0,
        "NVE_2_not_satisfiable": 0,
        "NVE_1_not_satisfiable": 0,
    }
    cells = {}
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = _csp3(r1, r2, r3)
                tri["families"] += 1
                poc = inst.pairwise_overlap_consistent()["holds"]
                mc = inst.marginal_consistent()["holds"]
                n1 = inst.nve(1)["holds"]
                n2 = inst.nve(2)["holds"]
                sat = inst.satisfiable()
                tri["POC"] += 1 if poc else 0
                tri["MC"] += 1 if mc else 0
                tri["NVE_1"] += 1 if n1 else 0
                tri["NVE_2"] += 1 if n2 else 0
                tri["satisfiable"] += 1 if sat else 0
                tri["NVE_2_not_MC"] += 1 if (n2 and not mc) else 0
                tri["NVE_1_not_MC"] += 1 if (n1 and not mc) else 0
                tri["NVE_2_not_satisfiable"] += 1 if (n2 and not sat) else 0
                tri["NVE_1_not_satisfiable"] += 1 if (n1 and not sat) else 0
                key = "POC=%d,MC=%d,NVE1=%d,NVE2=%d,SAT=%d" % (
                    int(poc),
                    int(mc),
                    int(n1),
                    int(n2),
                    int(sat),
                )
                cells[key] = cells.get(key, 0) + 1

    ok = (
        tw_table["path_ab_bc"]["treewidth"] == 1
        and tw_table["star_ab_bc_bd"]["treewidth"] == 1
        and tw_table["triangle"]["treewidth"] == 2
        and tw_table["quad_cycle"]["treewidth"] == 2
        and tw_table["single_scope_abc"]["treewidth"] == 2
        and tw_table["single_scope_abc"]["join_tree_count"] > 0
        and tw_table["rip_chain_ab_abc_ac"]["join_tree_count"] > 0
        and tw_table["rip_chain_ab_abc_ac"]["treewidth"] == 2
        and tw_table["triangle"]["join_tree_count"] == 0
        and hyper_counts["families"] == 15
        and hyper_counts["join_tree_iff_gyo"] is True
        and hyper_counts["treewidth_le_1_implies_join_tree"] is True
        and hyper_counts["join_tree_and_treewidth_ge_2"] > 0
        and path["NVE_1_not_MC"] == 0
        and path["MC_not_NVE_1"] > 0
        and path["families"] == 256
        and star["NVE_1_not_MC"] == 0
        and star["MC_not_NVE_1"] > 0
        and star["families"] == 4096
        and tri["NVE_2_not_MC"] == 0
        and tri["NVE_2_not_satisfiable"] == 0
        and tri["NVE_1_not_MC"] > 0
        and tri["families"] == 4096
    )
    return {
        "name": "width_consistency_and_hierarchy_cells",
        "passed": bool(ok),
        "theorem": "T4-width-consistency",
        "treewidth_table": tw_table,
        "hypergraph_table_v3": hyper_counts,
        "width_1_path": path,
        "width_1_star": star,
        "width_2_triangle": tri,
        "triangle_hierarchy_cells": cells,
        "notes": [
            "NVE(w) with w = treewidth implies MC on every enumerated family: width 1 for "
            "path and star, width 2 for the triangle",
            "NVE(1) does not imply MC or satisfiability on the triangle: arc consistency is "
            "not enough at treewidth 2; conversely MC does not imply NVE(1) even on a tree",
            "MC => POC and MC => satisfiable in every enumerated cell (see the cell table)",
            "join-tree existence (alpha-acyclicity) and bounded treewidth are incomparable: "
            "the single scope {a,b,c} has a join tree and treewidth 2, while the triangle "
            "has treewidth 2 and no join tree",
            "on V = {a,b,c} every hypergraph whose primal graph has treewidth <= 1 has a "
            "join tree, and join-tree existence coincides with GYO reducibility",
        ],
    }


# ---------------------------------------------------------------------------
# check 10: sources, open questions, honest limits
# ---------------------------------------------------------------------------


OPEN_QUESTIONS = [
    {
        "id": "O1",
        "statement": (
            "Is the implication POC => MC on an instance family equivalent to alpha-"
            "acyclicity of the scope hypergraph for *all* hypergraphs with at least three "
            "scopes?  We prove the join-tree direction for all hypergraphs, verify the "
            "converse failure on every enumerated small alpha-cyclic hypergraph, and give "
            "the parity construction around any alpha-cycle, but we do not prove that no "
            "alpha-cyclic hypergraph is POC=>MC tight for every relation family."
        ),
        "status": "open in this lane",
    },
    {
        "id": "O2",
        "statement": (
            "Exact complexity of the minimum message-kernel cost of a CSP indicator when the "
            "topology is fixed and per-edge capacities are bounded: on join trees the "
            "junction-tree separator counts |D_{S cap T}| are exact, but the exact optimum "
            "for general bounded-capacity topologies is not determined here."
        ),
        "status": "open in this lane",
    },
    {
        "id": "O3",
        "statement": (
            "Matroid amalgamation in full generality: three matroids on a 3-cycle of "
            "overlapping ground sets can be pairwise amalgamable and yet have no global "
            "amalgam.  We test only the GF(2) affine/linear special case (exact rank "
            "certificates) and cite the two-matroid amalgamation theorem as background."
        ),
        "status": "open in this lane",
    },
    {
        "id": "O4",
        "statement": (
            "The width-consistency theorem T4 is proved for all w but verified exhaustively "
            "only for w = 1 and w = 2 at domain size 2; no larger-width exhaustive check is "
            "performed because the enumeration cost exceeds the declared caps."
        ),
        "status": "bounded verification only",
    },
    {
        "id": "O5",
        "statement": (
            "Whether the NVE(k) hierarchy collapses to relational width (2,3)-consistency for "
            "a constraint language in the sense of Barto-Kozik is not addressed: this lane is "
            "purely set-theoretic and has no polymorphism or language-level structure."
        ),
        "status": "open in this lane",
    },
]

HONEST_LIMITS = [
    "all exhaustive enumerations are at domain size 2 and at most 4 variables; no finite check is promoted to an all-n theorem",
    "the holonomy computation is a finite permutation-group computation on a collapsed-cycle cover, not a cohomology group",
    "the affine/GF(2) analysis is the linear-message special case of matroid amalgamation only",
    "SOURCES are background citations recorded from model knowledge without fetching; the lane proves or computes every quantitative statement it uses",
    "the kernel-language cost follows the Round-19 declared cost model, which charges log2 of the message class count and does not charge the universe size |X|; the exponential universe is reported as a separate declared fact, not silently absorbed",
]


def check_sources_open():
    keys = [s["key"] for s in SOURCES]
    ok = (
        len(keys) >= 5
        and all(s.get("citation") and s.get("theorem") and s.get("caveat") for s in SOURCES)
        and len(OPEN_QUESTIONS) >= 4
        and len(HONEST_LIMITS) >= 4
        and all(t["statement"] and t["proof"] and t["status"] for t in THEOREMS)
    )
    return {
        "name": "sources_open_questions_ledger",
        "passed": bool(ok),
        "source_keys": keys,
        "sources": SOURCES,
        "open_questions": OPEN_QUESTIONS,
        "honest_limits": HONEST_LIMITS,
        "theorem_ids": [t["id"] for t in THEOREMS],
        "theorem_statuses": {t["id"]: t["status"] for t in THEOREMS},
    }


# ---------------------------------------------------------------------------
# runner
# ---------------------------------------------------------------------------


def build_checks():
    checks = [
        check_provenance(),
        check_definitions_and_inclusions(),
        check_join_tree_theorem(),
        check_join_tree_counterexample(),
        check_kernel_language(),
        check_holonomy(),
        check_partition_amalgamation(),
        check_affine_amalgamation(),
        check_width_consistency(),
        check_sources_open(),
    ]
    failed = [c["name"] for c in checks if not c.get("passed")]
    return checks, failed
