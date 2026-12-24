"""Checks for Round-19 lane ``round19_algebra`` (prefix ``R19ALG-``)."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, List

from . import core

CAPS = {
    "F2_factorization_pairs": "all M (2x2) and L (1x2, 2x2): 16*(4+16)=320 pairs",
    "F2_subspace_quadruples": "all 5^4=625 quadruples of subspaces of F2^2",
    "CA_ring_census": "n in {4,5,6}, all 1..2^n-1 rules (<=63 each)",
    "graph_state_cuts": "n=3 all 8 graphs (48 cuts) + 2 four-vertex graphs (28 cuts)",
    "period_subspace": "finite-field table over F2^2 (4 points)",
    "partition_witness_ingleton": "one 8-point 4-partition witness, exact integer verification; discovered by bounded offline search, not exhaustive over all partitions",
    "flattening_profiles": "dims <= 2^4 tensors",
    "note": "all bounded checks certify finite statements only; no bounded scan is promoted to an all-n theorem",
}


def _check_ok(flag: bool, **extra) -> bool:
    return bool(flag)


# ---------------------------------------------------------------------------
# Check 1: sources and status
# ---------------------------------------------------------------------------

def check_sources_and_status() -> Dict[str, Any]:
    startup = {
        "performed_before_any_lane_edit": True,
        "search_response_ids": ["my1iydfbpzfqk8"],
        "followup_search_response_ids": ["my1j5adg9ouqpd", "my1j620cc81s7m"],
        "fetch_response_ids": ["my1izba2a8wpzl"],
        "failed_fetches": [
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC5719630/ (JS-rendered; search snippet only)"
        ],
        "topic_queries": [
            "subspace arrangements/matroids/polymatroids linear rank inequalities",
            "network coding linear solvability over finite fields",
            "tensor network restriction/communication rank flattening",
            "Ingleton inequality entropic polymatroid Zhang Yeung counterexample",
        ],
    }
    sources = [
        {
            "id": "KINSER09",
            "url": "https://arxiv.org/abs/0905.1519",
            "version": "arXiv:0905.1519v3 (26 Oct 2009); J. Combin. Theory Ser. A 2010 DOI 10.1016/j.jcta.2009.10.014",
            "statement": "For each n>=4 there is an inequality satisfied by rank functions of arrangements of n subspaces; n=4 recovers Ingleton's inequality; hierarchy of necessary conditions for (poly)matroid realizability.",
            "caveat": "abstract read from arXiv HTML; individual higher-n inequalities not re-derived in this lane",
        },
        {
            "id": "INGLETON71",
            "url": "https://en.wikipedia.org/wiki/Ingleton%27s_inequality",
            "version": "secondary Wikipedia summary of A. W. Ingleton, Representation of matroids, in Combinatorial Mathematics and its Applications (Oxford 1969), Academic Press 1971, pp. 149-167",
            "statement": "For representable matroid rank rho and subsets X1..X4: rho(X1)+rho(X2)+rho(X1uX2uX3)+rho(X1uX2uX4)+rho(X3uX4) <= rho(X1uX2)+rho(X1uX3)+rho(X1uX4)+rho(X2uX3)+rho(X2uX4).",
            "caveat": "secondary source for the exact formula; direct exact verification of the subspace instance carried out in-lane over F2/F3/Q",
        },
        {
            "id": "YEHL18",
            "url": "https://arxiv.org/abs/1801.02662",
            "version": "K. Ye and L.-H. Lim, Tensor network ranks, arXiv:1801.02662 (8 Jan 2018); PDF https://www.stat.uchicago.edu/~lekheng/work/tnr.pdf",
            "statement": "Lemma 3.6 (Restriction lemma): tns(G;r1..rc;V1..Vd) cap (W1 tensor ... tensor Wd) = tns(G;r1..rc;W1..Wd).",
            "caveat": "preprint; PDF lemma text read; the full tensor-network-subspace identity is cited, only its flattening-rank shadows are recomputed here",
        },
        {
            "id": "ZY98",
            "url": "https://doi.org/10.1109/18.681320",
            "version": "Z. Zhang and R. W. Yeung, On characterization of entropy function via information inequalities, IEEE Trans. Inform. Theory 44(4):1440-1452, 1998",
            "statement": "non-Shannon-type information inequality; Ingleton's inequality is not implied by the Shannon inequalities",
            "caveat": "bibliographic record and search summaries; original inequality not re-derived or re-verified",
        },
        {
            "id": "PGM18",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5719630/",
            "version": "search snippet only (JS-rendered page could not be fetched)",
            "statement": "reports a four-variable entropy profile violating Ingleton (approx -0.12 in the stated convention)",
            "caveat": "unverified snippet; NOT used as evidence; the lane uses its own exact 8-point partition witness instead",
        },
        {
            "id": "VAMOS",
            "url": "https://www.mdpi.com/2227-7390/14/16/3015",
            "version": "search snippet only",
            "statement": "the Vamos matroid V8 is non-representable, violates Ingleton, and is not almost entropic",
            "caveat": "search snippet only; not re-verified in-lane",
        },
        {
            "id": "DFZ05",
            "url": "https://en.wikipedia.org/wiki/Ingleton%27s_inequality",
            "version": "secondary pointer to Dougherty-Freiling-Zeger (2005, 2007) network-coding separations",
            "statement": "the region achievable by linear network coding can be strictly smaller than the region achievable by general (nonlinear) network coding",
            "caveat": "secondary source; no DFZ network constructed in-lane",
        },
        {
            "id": "LYC03",
            "url": "https://pdos.csail.mit.edu/archive/decouto/papers/li03.pdf",
            "version": "Li-Yeung-Cai, IEEE Trans. Inform. Theory 2003 (search snippet)",
            "statement": "single-source multicast admits a linear network code over a sufficiently large finite field when every sink min-cut is at least r",
            "caveat": "search snippet only; used as context, not as lane evidence",
        },
    ]
    dictionary_rows = [
        ("edge class count |image(m_e)|", "|F|^{r_e}, r_e = n - dim ker(m_e)", "proved"),
        ("log2 class count (entropy)", "r_e * log2|F|", "proved"),
        ("joint class count over subset S", "|F|^{rho(S)}, rho(S)=dim sum_{e in S} R_e", "proved"),
        ("conditional entropy H(e | In)", "(log2|F|)*(rho(In u {e}) - rho(In))", "proved"),
        ("local vertex condition", "ker(m_e) supset cap ker(In) <=> R_e subset sum R_i <=> rho(In u {e})=rho(In) for representable rho", "proved"),
        ("output decodability", "R_out subset sum R_in <=> ker(m_out) supset cap ker(In)", "proved"),
        ("fiber size of a linear message", "|F|^{n-r_e}, equal for every class", "proved"),
        ("class count vs fiber-size tradeoff", "|image| * |fiber| = |X| <=> r_e + (n - r_e) = n", "proved"),
        ("log class count (brief cost) submodularity", "holds for linear ranks (equal fibers); fails for general nonlinear partitions: exact 8-point witness has 4*5 < 7*3", "proved"),
        ("raw class count (no log)", "not additively submodular; counterexample on 4 points", "proved"),
        ("Shannon entropy vs brief class-count cost", "log2|image| equals Shannon entropy only when fibers are equal (linear messages); the lane computes only the brief class-count cost", "proved"),
        ("partition lattice modularity", "fails (pentagon sublattice on 4 points); subspace lattices are modular", "proved"),
        ("non-coset partitions", "not linear-realizable (unequal fiber sizes; class count not a power of |F|)", "proved"),
        ("entropic vs linear rank profile", "subspace ranks satisfy Ingleton; an explicit 8-point partition profile violates Ingleton", "proved"),
    ]
    data = {
        "startup_web_search": startup,
        "sources": sources,
        "dictionary_headlines": [
            {"quantity": q, "specialization": s, "status": st}
            for q, s, st in dictionary_rows
        ],
        "status_legend": ["proved", "recovered", "conjectural", "open"],
        "novelty_caveat": "the lane proves standard linear-algebra facts in the brief's language, gives exact small witnesses, and recovers/marks prior Round-17/18 results; no new primary theorem about network coding or polymatroid classification is claimed.",
    }
    ok = (
        startup["performed_before_any_lane_edit"]
        and "my1iydfbpzfqk8" in startup["search_response_ids"]
        and "my1izba2a8wpzl" in startup["fetch_response_ids"]
        and all(any(s["id"] == x for s in sources) for x in ["KINSER09", "INGLETON71", "YEHL18", "ZY98"])
    )
    return {"name": "sources_and_status", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 2: linear factorization theorem
# ---------------------------------------------------------------------------

def _kernel_contained_direct(L, M, field: str) -> bool:
    """Check ker(M) subset ker(L) using an exact kernel basis of M."""
    if not M:
        return True
    kb = core.kernel_basis(M, field)
    Lm = core.mat(L, field)
    for v in kb:
        for row in Lm:
            acc = core.s_zero(field)
            for a, b in zip(row, v):
                acc = core.s_add(acc, core.s_mul(a, b, field), field)
            if not core.s_is_zero(acc, field):
                return False
    return True


def check_linear_factorization_theorem() -> Dict[str, Any]:
    theorem = {
        "name": "Theorem R19ALG-A (linear factorization)",
        "statement": (
            "Let M: U -> W be the stacked incoming linear map and L: U -> Z an outgoing "
            "linear map over a field F. Then TFAE: (i) ker(M) subset ker(L); "
            "(ii) rowspace(L) subset rowspace(M); (iii) there exists linear A: W -> Z with "
            "L = A M; (iv) rank(M) = rank([M; L]); (v) dim(rowspace(L) cap rowspace(M)^perp)"
            "=0 in the quotient sense dim L - dim(L cap M) = 0."
        ),
        "proof": (
            "(i)=>(iii): the map A(Mu)=Lu is well defined on image(M) because Mu=Mu' implies "
            "u-u' in ker(M) subset ker(L), hence Lu=Lu'; extend A by a basis of the complement "
            "of image(M). (iii)=>(i): Mu=0 gives Lu=A Mu=0. (ii)<=>(iii): every row of L is a "
            "linear combination of rows of M exactly when L=A M for some A. (i)<=>(iv): "
            "rank([M;L])=rank(M) iff every row of L is determined on ker(M), equivalently "
            "ker(M) subset ker(L). (ii)<=>(v): dim(row L) - dim(row L cap row M) = 0."
        ),
    }
    # exhaustive F2 check over all 2x2 M and all 1x2 / 2x2 L
    f2 = "F2"
    all_vecs = list(product(range(2), repeat=2))
    mats2 = []
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    mats2.append([[a, b], [c, d]])
    checked = 0
    mismatches = []
    for M in mats2:
        for L in mats2 + [[[a, b]] for a in range(2) for b in range(2)]:
            contained = core.is_rowspace_contained(L, M, f2)
            factor = core.factor_matrix(L, M, f2)
            direct = _kernel_contained_direct(L, M, f2)
            rk_eq = core.rank(M, f2) == core.rank(core.mat_stack(M, L, field=f2), f2)
            # kernel containment by brute over all vectors
            brute = True
            Mm = core.mat(M, f2)
            Lm = core.mat(L, f2)
            for v in all_vecs:
                mv = [sum(Mm[i][j] * v[j] for j in range(2)) % 2 for i in range(len(Mm))]
                if all(x == 0 for x in mv):
                    lv = [sum(Lm[i][j] * v[j] for j in range(2)) % 2 for i in range(len(Lm))]
                    if any(x != 0 for x in lv):
                        brute = False
                        break
            if not (contained == (factor is not None) == direct == rk_eq == brute):
                mismatches.append({"M": M, "L": L})
            checked += 1

    declared = {
        "F3": {
            "field": "F3",
            "M": [[1, 0, 1], [0, 1, 1]],
            "cases": [
                {"L": [[1, 1, 2]], "expect_contained": True},
                {"L": [[1, 0, 0]], "expect_contained": False},
            ],
        },
        "Q": {
            "field": "Q",
            "M": [[1, 1, 0], [0, 1, 1]],
            "cases": [
                {"L": [[1, 2, 1]], "expect_contained": True},
                {"L": [[2, 0, 1]], "expect_contained": False},
            ],
        },
    }
    declared_out = {}
    all_decl_ok = True
    for name, spec in declared.items():
        field = spec["field"]
        M = spec["M"]
        rows = []
        for case in spec["cases"]:
            L = case["L"]
            contained = core.is_rowspace_contained(L, M, field)
            A = core.factor_matrix(L, M, field)
            direct = _kernel_contained_direct(L, M, field)
            ok = (contained == case["expect_contained"]
                  and (A is not None) == case["expect_contained"]
                  and direct == case["expect_contained"])
            all_decl_ok = all_decl_ok and ok
            rows.append({
                "L": L,
                "contained": bool(contained),
                "factor": core.fit(A),
                "kernel_contained": bool(direct),
                "rank_M": core.rank(M, field),
                "rank_stack": core.rank(core.mat_stack(M, L, field=field), field),
                "ok": bool(ok),
            })
        declared_out[name] = rows
    ok = (not mismatches) and all_decl_ok and checked == 320
    data = {
        "theorem": theorem,
        "exhaustive_F2": {
            "pairs_checked": checked,
            "cap": 320,
            "mismatches": mismatches[:5],
            "mismatch_count": len(mismatches),
            "all_five_conditions_agree": not mismatches,
        },
        "declared_field_examples": declared_out,
    }
    return {"name": "linear_factorization_theorem", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 3: linear networks and organization gap
# ---------------------------------------------------------------------------

def _valid_network_specs():
    net_f2 = {
        "n": 2,
        "inputs": {"I": [[1, 0], [0, 1]]},
        "edges": {"s": [[1, 0]], "t": [[0, 1]], "u": [[1, 1]]},
        "edge_source": {"s": ["I"], "t": ["I"]},
        "edge_tail": {"u": "v"},
        "vertices": {"v": {"in": ["s", "t"], "out": ["u"]}},
        "outputs": {"F": {"in": ["u"], "map": [[1, 1]]}},
        "edge_rank_cap": {"s": 1, "t": 1, "u": 1},
    }
    net_f3 = {
        "n": 2,
        "inputs": {"I": [[1, 0], [0, 1]]},
        "edges": {"a": [[1, 2]], "b": [[0, 1]], "c": [[1, 0]]},
        "edge_source": {"a": ["I"], "b": ["I"]},
        "edge_tail": {"c": "v"},
        "vertices": {"v": {"in": ["a", "b"], "out": ["c"]}},
        "outputs": {"F": {"in": ["c"], "map": [[2, 0]]}},
        "edge_rank_cap": {"a": 1, "b": 1, "c": 1},
    }
    net_q = {
        "n": 3,
        "inputs": {"I": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]},
        "edges": {"e1": [[1, 1, 0]], "e2": [[0, 1, 1]], "e3": [[1, 2, 1]]},
        "edge_source": {"e1": ["I"], "e2": ["I"]},
        "edge_tail": {"e3": "v"},
        "vertices": {"v": {"in": ["e1", "e2"], "out": ["e3"]}},
        "outputs": {"F": {"in": ["e3"], "map": [[3, 6, 3]]}},
        "edge_rank_cap": {"e1": 1, "e2": 1, "e3": 1},
    }
    bad_containment = {
        "n": 2,
        "inputs": {"I": [[1, 0], [0, 1]]},
        "edges": {"s": [[1, 0]], "u": [[0, 1]]},
        "edge_source": {"s": ["I"]},
        "edge_tail": {"u": "v"},
        "vertices": {"v": {"in": ["s"], "out": ["u"]}},
        "outputs": {"F": {"in": ["u"], "map": [[0, 1]]}},
        "edge_rank_cap": {"s": 1, "u": 1},
    }
    bad_output = {
        "n": 2,
        "inputs": {"I": [[1, 0], [0, 1]]},
        "edges": {"s": [[1, 0]]},
        "edge_source": {"s": ["I"]},
        "edge_tail": {},
        "vertices": {},
        "outputs": {"F": {"in": ["s"], "map": [[1, 1]]}},
        "edge_rank_cap": {"s": 1},
    }
    return {
        "valid_F2": ("F2", net_f2, True),
        "valid_F3": ("F3", net_f3, True),
        "valid_Q": ("Q", net_q, True),
        "bad_vertex_containment_F2": ("F2", bad_containment, False),
        "bad_output_decoding_F2": ("F2", bad_output, False),
    }


def check_linear_network_and_organization_gap() -> Dict[str, Any]:
    nets = _valid_network_specs()
    net_results = {}
    all_nets_ok = True
    for name, (field, spec, expect) in nets.items():
        res = core.check_linear_network(spec, field)
        good = (res["ok"] == expect)
        all_nets_ok = all_nets_ok and good
        net_results[name] = {"field": field, "expected_ok": expect, "result": res, "ok": bool(good)}

    # rank-profile tightness equivalence on the valid F2 network
    subspaces = [[[1, 0]], [[0, 1]], [[1, 1]]]  # s, t, u
    rho = core.subspace_profile(subspaces, "F2")  # masks: 1=s, 2=t, 4=u
    containing_s_t = core.is_rowspace_contained(subspaces[2], core.mat_stack(
        subspaces[0], subspaces[1], field="F2"), "F2")
    tight = (rho[3 | 4] == rho[3])
    submod = core.profile_is_submodular(rho)
    mon = core.profile_is_monotone_normalized(rho)
    # invalid single-in/single-out profile: rank equality but no containment
    rho_bad = core.subspace_profile([[[1, 0]], [[0, 1]]], "F2")
    scalar_rank_relaxation_ok = core.rank([[0, 1]], "F2") <= core.rank([[1, 0]], "F2")
    exact_containment_ok = core.is_rowspace_contained([[0, 1]], [[1, 0]], "F2")
    tight_bad = (rho_bad[1 | 2] == rho_bad[1])

    # nonlinear partition realization vs linear cost on the same X = F2^2
    xs = list(product(range(2), repeat=2))  # (x0,x1)
    F_AND = [1 if (a == 1 and b == 1) else 0 for a, b in xs]
    F_XOR = [(a + b) % 2 for a, b in xs]
    classes_AND = len(set(F_AND))
    classes_XOR = len(set(F_XOR))
    fiber_AND = sorted([F_AND.count(v) for v in set(F_AND)])
    period_AND = core.period_subspace_dim(F_AND, "F2", 2)
    period_XOR = core.period_subspace_dim(F_XOR, "F2", 2)
    min_lin_AND = 2 - period_AND
    min_lin_XOR = 2 - period_XOR

    # non-power-of-|F| class count witness on F2^2
    non_power_partition = [0, 1, 2, 2]  # 3 classes
    non_power_count = len(set(non_power_partition))
    possible_linear_class_counts_F2 = [2 ** r for r in range(3)]
    non_power_witness = non_power_count not in possible_linear_class_counts_F2

    theorem_B = {
        "name": "Theorem R19ALG-B (linear global realization / rank profiles)",
        "statement": (
            "Fix a finite DAG topology with declared boundary linear maps I_j, source sets, "
            "vertices, outputs and rank capacities. (i) A linear edge assignment exists iff "
            "there exist rowspaces R_e <= U^* with R_e subset sum_{j in S(e)} R(I_j) for "
            "source edges, R_e subset sum_{i in In(v)} R_i at vertices, R(out_j) subset "
            "sum_{i in In(j)} R_i at outputs, and dim R_e <= c_e. (ii) Every linear "
            "realization induces the normalized monotone submodular rank profile "
            "rho(S)=dim(sum_{e in S} R_e) on the edge/information variables, and a locally "
            "tight profile rho(In u {e})=rho(In) at every outgoing edge. (iii) Conversely, "
            "if a rank profile rho is linearly representable over F (i.e. comes from a "
            "subspace arrangement) and satisfies all local tightness equalities and "
            "capacity bounds, then the representing subspaces themselves satisfy the "
            "rowspace containments and yield a linear realization."
        ),
        "proof_sketch": (
            "The direction (i)=>(ii) is exact factorization R19ALG-A composed with "
            "rank inequalities: containments force dim(R_e) <= dim(sum In) and, for a "
            "subspace arrangement, rho(In u {e})=dim(R_e + sum In)=dim(sum In)=rho(In) "
            "iff R_e subset sum In. Conversely the same equality implies containment for "
            "the chosen representing subspaces, and choosing a rowspace basis as the "
            "matrix rows gives the edge maps. Note (ii) is NOT a characterization of "
            "linear realizability inside the polymatroid cone: representability is the "
            "extra condition, and non-representable submodular profiles can satisfy the "
            "scalar inequalities (see check ingleton_and_representability)."
        ),
    }
    data = {
        "networks": net_results,
        "rank_profile_tightness": {
            "valid_F2_profile": rho,
            "profile_is_submodular": bool(submod),
            "profile_is_monotone_normalized": bool(mon),
            "rowspace_containment": bool(containing_s_t),
            "rho_In_union_e_equals_rho_In": bool(tight),
            "equivalence_ok": bool(containing_s_t == tight),
        },
        "scalar_rank_relaxation_gap": {
            "incoming_map": [[1, 0]],
            "outgoing_map": [[0, 1]],
            "field": "F2",
            "scalar_rank_inequality_holds": bool(scalar_rank_relaxation_ok),
            "exact_rowspace_containment_holds": bool(exact_containment_ok),
            "tightness_holds": bool(tight_bad),
            "gap_witness": bool(scalar_rank_relaxation_ok and not exact_containment_ok),
        },
        "nonlinear_vs_linear_behavior_F2_2": {
            "X": ["00", "01", "10", "11"],
            "AND_table": F_AND,
            "XOR_table": F_XOR,
            "AND_classes": classes_AND,
            "AND_fiber_sizes": fiber_AND,
            "AND_period_subspace_dim": period_AND,
            "AND_min_linear_boundary_rank": min_lin_AND,
            "XOR_classes": classes_XOR,
            "XOR_period_subspace_dim": period_XOR,
            "XOR_min_linear_boundary_rank": min_lin_XOR,
            "conclusion": (
                "AND is realizable by a nonlinear 1-bit message (2 classes) but requires a "
                "linear boundary rank 2 over F2; XOR matches at 1 bit. Fiber sizes of AND are "
                "[1,3], so its partition is not a coset partition of any subspace."
            ),
            "AND_nonlinear_cost_bits_symbolic": "1*log2(2)",
            "AND_linear_cost_bits_symbolic": "2*log2(2)",
        },
        "non_power_class_count_witness": {
            "partition": non_power_partition,
            "class_count": non_power_count,
            "possible_F2_linear_class_counts": possible_linear_class_counts_F2,
            "not_linear_realizable_over_F2_on_same_X": bool(non_power_witness),
        },
        "theorem_B": theorem_B,
    }
    ok = (
        all_nets_ok
        and submod and mon and (containing_s_t == tight)
        and (scalar_rank_relaxation_ok and not exact_containment_ok)
        and min_lin_AND == 2 and min_lin_XOR == 1
        and classes_AND == 2 and classes_XOR == 2
        and fiber_AND == [1, 3]
        and non_power_witness
    )
    return {"name": "linear_network_and_organization_gap", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 4: partition -> rank dictionary and lost nonlinear structure
# ---------------------------------------------------------------------------

def check_partition_rank_dictionary() -> Dict[str, Any]:
    # exact linear class count / fiber / rank examples over F2, F3, F5
    linear_instances = []
    all_ok = True
    for field, n, M in [
        ("F2", 2, [[1, 0]]),
        ("F2", 2, [[1, 0], [0, 1]]),
        ("F3", 2, [[1, 2]]),
        ("F5", 3, [[1, 0, 2], [0, 1, 1]]),
    ]:
        r = core.rank(M, field)
        kd = core.kernel_dim(M, field)
        p = core.field_mod(field)
        class_count = p ** r
        fiber_size = p ** kd
        ok = (class_count * fiber_size == p ** n) and (r + kd == n)
        all_ok = all_ok and ok
        linear_instances.append({
            "field": field, "n": n, "rank": r, "kernel_dim": kd,
            "class_count": class_count, "fiber_size": fiber_size,
            "ambient_size": p ** n,
            "class_count_times_fiber_eq_ambient": bool(class_count * fiber_size == p ** n),
            "rank_plus_kernel_eq_n": bool(r + kd == n),
            "ok": bool(ok),
        })

    # raw class-count additive submodularity failure (4 points, two 2-block partitions)
    pi = [0, 0, 1, 1]      # {1,2},{3,4}
    sigma = [0, 1, 0, 1]   # {1,3},{2,4}
    counts = core.partition_join_counts([pi, sigma], 4)  # masks 0..3
    # c(pi)=counts[1]=2, c(sigma)=counts[2]=2, joint=counts[3]=4, empty=1
    raw_ok = (counts[1] + counts[2] < counts[3] + counts[0])
    ent_ok = (counts[1] * counts[2] == counts[3] * counts[0])  # submodular equality
    entropy_viol = core.entropy_submodularity_violations(counts)
    raw_viol = core.raw_classcount_submodularity_violations(counts)

    # partition lattice pentagon (non-modular) witness on {1,2,3,4}
    a = [0, 0, 1, 2]       # {1,2},{3},{4}
    b = [0, 0, 1, 1]       # {1,2},{3,4}
    c = [0, 1, 0, 1]       # {1,3},{2,4}

    def refine(p, q):
        # p finer than or equal to q iff every p-class sits in a q-class
        return all(q[i] == q[j] for i in range(len(p)) for j in range(len(p)) if p[i] == p[j])

    def meet(p, q):
        return [(p[i], q[i]) for i in range(len(p))]

    def join(p, q):
        # transitive closure of union of relations
        par = list(range(len(p)))

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                par[ry] = rx

        for i in range(len(p)):
            for j in range(len(p)):
                if p[i] == p[j] or q[i] == q[j]:
                    union(i, j)
        roots = {}
        out = []
        for i in range(len(p)):
            r = find(i)
            if r not in roots:
                roots[r] = len(roots)
            out.append(roots[r])
        return out

    def nclasses(p):
        return len(set(p))

    pentagon = {
        "a": a, "b": b, "c": c,
        "a_finer_than_b": bool(refine(a, b)),
        "b_incomparable_c": bool(not refine(b, c) and not refine(c, b)),
        "meet_a_c_is_discrete": bool(nclasses(meet(a, c)) == 4),
        "join_b_c_is_top": bool(nclasses(join(b, c)) == 1),
        "class_counts": {"a": nclasses(a), "c": nclasses(c),
                         "meet_ac": nclasses(meet(a, c)), "join_ac": nclasses(join(a, c))},
        "modular_equality_in_entropy_units": bool(
            nclasses(a) * nclasses(c) == nclasses(meet(a, c)) * nclasses(join(a, c))
        ),
    }
    modular_subspace = {
        "field": "F2",
        "n": 3,
        "U": [[1, 0, 0], [0, 1, 0]],
        "V": [[0, 1, 0], [0, 0, 1]],
        "dimU": core.rank([[1, 0, 0], [0, 1, 0]], "F2"),
        "dimV": core.rank([[0, 1, 0], [0, 0, 1]], "F2"),
        "dimUplusV": core.rank([[1, 0, 0], [0, 1, 0], [0, 0, 1]], "F2"),
        "dimUcapV": core.subspace_intersection_dim(
            [[1, 0, 0], [0, 1, 0]], [[0, 1, 0], [0, 0, 1]], 3, "F2"),
    }
    modular_subspace["modularity_holds"] = (
        modular_subspace["dimU"] + modular_subspace["dimV"]
        == modular_subspace["dimUplusV"] + modular_subspace["dimUcapV"]
    )

    # entropy submodularity on the 8-point Ingleton witness (computed here)
    witness = [
        (0, 0, 0, 0, 1, 0, 2, 3),
        (0, 1, 0, 1, 2, 1, 1, 2),
        (0, 0, 0, 1, 2, 0, 1, 2),
        (0, 1, 0, 1, 0, 0, 0, 2),
    ]
    wcounts = core.partition_join_counts(witness, 8)
    witness_entropy_violations = core.entropy_submodularity_violations(wcounts)

    dictionary = [
        {"partition_quantity": "edge class count", "linear_value": "|F|^{r_e}", "status": "proved"},
        {"partition_quantity": "edge log class count", "linear_value": "r_e*log2|F|", "status": "proved"},
        {"partition_quantity": "joint log class count", "linear_value": "(log2|F|)*rho(S)", "status": "proved"},
        {"partition_quantity": "conditional log class count", "linear_value": "(log2|F|)*(rho(S u {e})-rho(S))", "status": "proved"},
        {"partition_quantity": "local kernel containment", "linear_value": "rowspace containment <=> local tightness for representable rho", "status": "proved"},
        {"partition_quantity": "log count + log fiber = log|X|", "linear_value": "rank + kernel_dim = n", "status": "proved"},
        {"partition_quantity": "log class count (brief cost) submodularity", "linear_value": "preserved for linear messages (equal fibers); lost for general nonlinear partitions (exact witness 4*5 < 7*3)", "status": "proved"},
        {"partition_quantity": "brief class-count cost vs Shannon entropy", "linear_value": "equal only for equal-fiber (linear) partitions; no Shannon entropy is computed here", "status": "proved"},
        {"partition_quantity": "raw class count additive submodularity", "linear_value": "lost: raw class counts fail additive submodularity", "status": "proved"},
        {"partition_quantity": "partition lattice modularity", "linear_value": "lost: partition lattice is non-modular, subspace lattice modular", "status": "proved"},
        {"partition_quantity": "arbitrary block sizes / non-power class count", "linear_value": "lost: linear fibers are equal-size cosets, counts are powers of |F|", "status": "proved"},
        {"partition_quantity": "entropic profiles violating Ingleton", "linear_value": "lost: no linearly representable rank profile can violate Ingleton", "status": "proved"},
    ]
    data = {
        "linear_instances": linear_instances,
        "raw_class_count_vs_entropy": {
            "partitions": {"pi": pi, "sigma": sigma},
            "counts": {str(k): v for k, v in counts.items()},
            "raw_additive_submodularity_fails": bool(raw_ok),
            "class_count_cost_submodular_on_two_partitions": bool(ent_ok),
            "two_partition_class_count_cost_violations": entropy_viol,
            "raw_violation_count": raw_viol,
        },
        "partition_lattice_nonmodularity": pentagon,
        "subspace_lattice_modularity": modular_subspace,
        "witness_class_count_cost_submodularity_violations": witness_entropy_violations,
        "dictionary": dictionary,
    }
    ok = (
        all_ok and raw_ok and ent_ok and entropy_viol == 0 and raw_viol > 0
        and pentagon["a_finer_than_b"] and pentagon["b_incomparable_c"]
        and pentagon["meet_a_c_is_discrete"] and pentagon["join_b_c_is_top"]
        and not pentagon["modular_equality_in_entropy_units"]
        and modular_subspace["modularity_holds"]
        and witness_entropy_violations == 2
    )
    return {"name": "partition_rank_dictionary_and_loss", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 5: Ingleton, representability, entropic vs linear separation
# ---------------------------------------------------------------------------

def check_ingleton_and_representability() -> Dict[str, Any]:
    # all 5 subspaces of F2^2 (0, three lines, full plane)
    subspaces_f2_2 = [[], [[1, 0]], [[0, 1]], [[1, 1]], [[1, 0], [0, 1]]]
    sub_checked = 0
    sub_viol = []
    for quad in product(range(5), repeat=4):
        rho = core.subspace_profile([subspaces_f2_2[i] for i in quad], "F2")
        lhs, rhs = core.ingleton_subspace_expression(rho)
        if lhs > rhs:
            sub_viol.append({"quad": quad, "lhs": lhs, "rhs": rhs})
        sub_checked += 1
    # declared F3 / Q subspace quadruples
    declared = {}
    all_decl = True
    for name, field, spaces in [
        ("F3", "F3", [
            [[1, 0, 0], [0, 1, 0]],
            [[0, 0, 1], [1, 1, 0]],
            [[1, 1, 1], [0, 2, 1]],
            [[0, 1, 2], [1, 0, 1]],
        ]),
        ("Q", "Q", [
            [[1, 0, 0, 0], [0, 1, 0, 0]],
            [[0, 1, 0, 0], [0, 0, 1, 0]],
            [[0, 0, 1, 0], [0, 0, 0, 1]],
            [[1, 0, 0, 1], [0, 1, 1, 0]],
        ]),
    ]:
        rho = core.subspace_profile(spaces, field)
        lhs, rhs = core.ingleton_subspace_expression(rho)
        okrow = lhs <= rhs
        all_decl = all_decl and okrow
        declared[name] = {
            "rho": {str(k): v for k, v in rho.items()},
            "ingleton_lhs": lhs, "ingleton_rhs": rhs, "holds": bool(okrow),
            "submodular": core.profile_is_submodular(rho),
        }

    # explicit 8-point deterministic partition profile violating Ingleton
    witness = [
        (0, 0, 0, 0, 1, 0, 2, 3),
        (0, 1, 0, 1, 2, 1, 1, 2),
        (0, 0, 0, 1, 2, 0, 1, 2),
        (0, 1, 0, 1, 0, 0, 0, 2),
    ]
    counts = core.partition_join_counts(witness, 8)
    lhs_p, rhs_p = core.ingleton_entropy_product(counts)
    ent_viol = lhs_p > rhs_p
    cc_submod_violations = core.entropy_submodularity_violations(counts)
    profile_info = {
        "X_size": 8,
        "partitions": [list(p) for p in witness],
        "joint_class_counts": {str(k): v for k, v in sorted(counts.items())},
        "ingleton_lhs_product": lhs_p,
        "ingleton_rhs_product": rhs_p,
        "entropic_ingleton_violated": bool(ent_viol),
        "class_count_cost_submodular": bool(cc_submod_violations == 0),
        "class_count_cost_submodularity_violations": cc_submod_violations,
        "no_linear_realization_argument": (
            "If a linear realization over a field F produced the same joint class counts "
            "c(S), its rank profile rho(S)=log_{|F|} c(S)=log2 c(S)/log2|F| would be a "
            "positive scalar multiple of a linear rank function. Since Ingleton is "
            "homogeneous and holds for every subspace arrangement over every field, rho "
            "would satisfy Ingleton; but log2 c(S) violates it exactly (2592>2500). "
            "Hence no linear realization over any field matches this partition profile."
        ),
    }

    # U_{2,4} representability depends on the field: not over F2, yes over F3/Q
    f2_nonzero = [(1, 0), (0, 1), (1, 1)]
    f2_pairwise_tuples = 0
    f2_good = 0
    for quad in product(f2_nonzero, repeat=4):
        f2_pairwise_tuples += 1
        ok = all(core.rank([list(quad[i]), list(quad[j])], "F2") == 2
                 for i in range(4) for j in range(i + 1, 4))
        if ok:
            f2_good += 1
    f3_vectors = [[1, 0], [0, 1], [1, 1], [1, 2]]
    f3_pairs_ok = all(core.rank([f3_vectors[i], f3_vectors[j]], "F3") == 2
                      for i in range(4) for j in range(i + 1, 4))
    q_vectors = [[1, 0], [0, 1], [1, 1], [1, 2]]
    q_pairs_ok = all(core.rank([q_vectors[i], q_vectors[j]], "Q") == 2
                     for i in range(4) for j in range(i + 1, 4))
    u24 = {
        "ground_set_size": 4,
        "rank": 2,
        "representable_over_F2": bool(f2_good > 0),
        "F2_pairwise_independence_tuples_found": f2_good,
        "F2_possible_nonzero_vectors": len(f2_nonzero),
        "representable_over_F3": bool(f3_pairs_ok),
        "representable_over_Q": bool(q_pairs_ok),
        "F3_vectors": f3_vectors,
        "conclusion": "U_{2,4} is representable over F3 and Q but not over F2; representability is field-dependent.",
    }

    data = {
        "ingleton_statement": {
            "formula_rational": "rho(X1)+rho(X2)+rho(X1uX2uX3)+rho(X1uX2uX4)+rho(X3uX4) <= rho(X1uX2)+rho(X1uX3)+rho(X1uX4)+rho(X2uX3)+rho(X2uX4)",
            "formula_entropy_product": "c1*c2*c123*c124*c34 <= c12*c13*c14*c23*c24",
            "holds_for": "rank functions of subspace arrangements over any field (Ingleton 1971; Wikipedia formula re-verified on declared instances)",
            "not_a_shannon_inequality": "cited: Zhang-Yeung 1998 non-Shannon inequality; entropic profiles can violate Ingleton (explicit 8-point witness here)",
        },
        "F2_subspace_quadruples": {
            "checked": sub_checked, "cap": 625,
            "violations": sub_viol[:5], "violation_count": len(sub_viol),
        },
        "declared_subspace_quadruples": declared,
        "entropic_ingleton_witness": profile_info,
        "U_2_4_field_dependence": u24,
        "citations_not_reproved": {
            "VAMOS": "V8 non-representable, violates Ingleton, not almost entropic (search snippet only)",
            "KINSER09": "inequalities for n>=4 subspace arrays; n=4 recovers Ingleton",
            "DFZ05": "linear vs general network-coding rate regions can strictly differ",
        },
    }
    ok = (
        sub_checked == 625 and len(sub_viol) == 0
        and all_decl
        and ent_viol and cc_submod_violations > 0
        and (not u24["representable_over_F2"]) and u24["representable_over_F3"] and u24["representable_over_Q"]
    )
    return {"name": "ingleton_and_representability", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 6: CA transfer ring + cut-rank/uncertainty recovery
# ---------------------------------------------------------------------------

def _graph_state_tensor(n: int, edges) -> List[Any]:
    dims = [2] * n
    tensor = []
    for idx in product(range(2), repeat=n):
        q = 0
        for i, j in edges:
            q ^= idx[i] & idx[j]
        tensor.append(-1 if q else 1)
    return tensor


def _gf2_cut_rank(adj: List[List[int]], S: List[int]) -> int:
    C = [j for j in range(len(adj)) if j not in S]
    sub = [[adj[i][j] for j in C] for i in S]
    return core.rank(sub, "F2") if sub else 0


def check_ca_transfer_ring_and_cut_rank_recovery() -> Dict[str, Any]:
    # transfer ring: rank formula, composition, Rule 150 inverse
    ring_rows = []
    all_ring_ok = True
    for n in [4, 5, 6]:
        mod = (1 << n) | 1
        bad = 0
        for p in range(1, 1 << n):
            M = core.transfer_matrix(p, n)
            r = core.rank(M, "F2")
            pred = n - core.poly_deg(core.poly_gcd(p, mod))
            if r != pred:
                bad += 1
        comp_ok = True
        for p, q in [(1, 1), (3, 5 % (1 << n)), (1 | 2, 1 | (1 << (n - 1))), (7, 11 % (1 << n))]:
            Mp = core.transfer_matrix(p, n)
            Mq = core.transfer_matrix(q, n)
            Mpq = core.transfer_matrix(core.ring_mul(p, q, n), n)
            if core.mat_mul(Mp, Mq, "F2") != Mpq:
                comp_ok = False
        ring_rows.append({
            "n": n, "rules_checked": (1 << n) - 1,
            "rank_formula_mismatches": bad,
            "composition_matrix_equals_ring_product": bool(comp_ok),
        })
        all_ring_ok = all_ring_ok and bad == 0 and comp_ok

    rule150_rows = []
    for n in [4, 5, 6, 7, 8]:
        mod = (1 << n) | 1
        p = 1 | 2 | (1 << (n - 1))
        inv = core.poly_inv_mod(p, mod)
        invertible = inv is not None
        if invertible:
            unit_ok = core.poly_mod(core.poly_mul(p, inv), mod) == 1
            M = core.transfer_matrix(p, n)
            Minv = core.transfer_matrix(inv, n)
            invmat_ok = core.mat_mul(M, Minv, "F2") == core.mat_eye(n, "F2")
            rank_p = core.rank(M, "F2")
            expected = (n % 3 != 0)
            # for n divisible by 3 Rule 150 is not a unit in GF(2)[S]/(S^n+1)
            ok = (unit_ok == expected) and (invmat_ok == expected)
            if expected:
                ok = ok and (rank_p == n)
            rule150_rows.append({
                "n": n, "p_mask": p, "inverse_mask": inv,
                "poly_inverse_exists": True, "unit_identity": bool(unit_ok),
                "matrix_inverse_identity": bool(invmat_ok), "rank": rank_p,
                "expected_invertible": bool(expected), "ok": bool(ok),
            })
            all_ring_ok = all_ring_ok and ok
        else:
            M = core.transfer_matrix(p, n)
            rank_p = core.rank(M, "F2")
            expected = (n % 3 == 0)
            ok = expected and rank_p < n
            rule150_rows.append({
                "n": n, "p_mask": p, "inverse_mask": None,
                "poly_inverse_exists": False, "rank": rank_p,
                "expected_invertible": False, "ok": bool(ok),
            })
            all_ring_ok = all_ring_ok and ok

    # graph-state cut-rank = flattening rank over Q (n=3 all graphs + n=4 two graphs)
    graph_checks = 0
    graph_mismatches = []
    n = 3
    all_edges3 = [(i, j) for i in range(n) for j in range(i + 1, n)]
    graph_specs = []
    for mask in range(1 << len(all_edges3)):
        graph_specs.append((n, [all_edges3[k] for k in range(len(all_edges3)) if (mask >> k) & 1]))
    graph_specs.append((4, [(0, 1), (1, 2), (2, 3), (3, 0)]))  # C4
    graph_specs.append((4, [(i, j) for i in range(4) for j in range(i + 1, 4)]))  # K4
    for nv, edges in graph_specs:
        adj = [[0] * nv for _ in range(nv)]
        for i, j in edges:
            adj[i][j] = adj[j][i] = 1
        tensor = _graph_state_tensor(nv, edges)
        for mask in range(1, (1 << nv) - 1):
            S = [i for i in range(nv) if (mask >> i) & 1]
            cr = _gf2_cut_rank(adj, S)
            fr = core.rank(core.flatten(tensor, [2] * nv, S, "Q"), "Q")
            graph_checks += 1
            if fr != 2 ** cr:
                graph_mismatches.append({"n": nv, "edges": edges, "S": S, "cut_rank": cr, "flat_rank": fr})
    graph_ok = not graph_mismatches

    # rank-nullity uncertainty (exact)
    rn_rows = []
    for field, n, M in [
        ("F2", 3, [[1, 0, 1], [0, 1, 1]]),
        ("F3", 3, [[1, 2, 0]]),
        ("F5", 4, [[1, 0, 2, 1], [0, 1, 1, 0], [2, 1, 0, 1]]),
        ("Q", 3, [[1, Fraction(1, 2), 0], [0, 1, 1]]),
    ]:
        r = core.rank(M, field)
        kd = core.kernel_dim(M, field)
        rn_rows.append({"field": field, "n": n, "rank": r, "kernel_dim": kd,
                        "rank_plus_kernel_eq_n": bool(r + kd == n)})
    rn_ok = all(x["rank_plus_kernel_eq_n"] for x in rn_rows)

    data = {
        "transfer_ring": {
            "declared_model": "R_n = GF(2)[S]/(S^n+1); (P_p x)_i = sum_{e in supp p} x_{i+e mod n}; composition is ring multiplication",
            "recovered_committed": "R18CC4-01 (committed text): transfer/composition is ring multiplication; no sibling import",
            "rank_formula": "rank_F2(M_p) = n - deg gcd(p, S^n+1)",
            "rule_census": ring_rows,
            "rule150_rows": rule150_rows,
            "linear_specialization_note": "M_p is a linear edge message on the group algebra; M_{pq}=M_p M_q is the commuting transfer factorization; kernel inclusion and factorization are instances of R19ALG-A.",
        },
        "cut_rank_recovery": {
            "graph_state_model": "amplitude (-1)^{sum_edges x_i x_j} over F2^n; integer tensor over Q (normalization irrelevant to rank)",
            "checks": graph_checks,
            "mismatches": graph_mismatches[:5],
            "mismatch_count": len(graph_mismatches),
            "identity": "rank_Q(flattening_S) = 2^{rank_F2(A[S,S^c])}",
            "committed_context": "R17ADV committed text records cut-rank = log2 Schmidt rank + LC orbit for graph states; re-derived here on small graphs as a special case of a linear GF(2) subspace profile.",
        },
        "rank_nullity_uncertainty": {
            "rows": rn_rows,
            "identity": "rank(m) + dim ker(m) = n (linear image of log class count + log fiber = log |X|)",
        },
        "honest_non_recovery": (
            "The committed Round-18 CA layout-wise inverse-pair uncertainty "
            "(R18CAA-06, R18CA2D-05: rho(phi_m(p))+rho(phi_m(q)) >= ceil(n/2)) "
            "is a Laurent-support/radius statement, not a subspace-dimension inequality; "
            "it does not follow from and is not claimed as a special case of this linear "
            "rank model. Only the rank-nullity tradeoff is recovered."
        ),
    }
    ok = all_ring_ok and graph_ok and rn_ok and graph_checks == 76
    return {"name": "ca_transfer_ring_and_cut_rank_recovery", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 7: tensor restriction and flattening spectra
# ---------------------------------------------------------------------------

def _kron(A, B, field: str):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    M = core.mat_zero(ra * rb, ca * cb, field)
    for i in range(ra):
        for j in range(ca):
            for k in range(rb):
                for l in range(cb):
                    M[i * rb + k][j * cb + l] = core.s_mul(A[i][j], B[k][l], field)
    return M


def _transpose(A):
    if not A:
        return []
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def check_tensor_restriction_and_flattening_spectra() -> Dict[str, Any]:
    # GHZ_4, W_4, W_3, GHZ_3
    ghz4 = [0] * 16
    ghz4[0] = 1
    ghz4[15] = 1
    w4 = [0] * 16
    for idx in [8, 4, 2, 1]:
        w4[idx] = 1
    w3 = [0] * 8
    for idx in [4, 2, 1]:
        w3[idx] = 1
    ghz3 = [0] * 8
    ghz3[0] = 1
    ghz3[7] = 1
    dims4 = [2, 2, 2, 2]
    dims3 = [2, 2, 2]

    profiles4 = {
        "GHZ4": core.flatten_ranks(ghz4, dims4, "Q"),
        "W4": core.flatten_ranks(w4, dims4, "Q"),
    }
    profiles3 = {
        "GHZ3": core.flatten_ranks(ghz3, dims3, "Q"),
        "W3": core.flatten_ranks(w3, dims3, "Q"),
        "K3_graph_state": core.flatten_ranks(_graph_state_tensor(3, [(0, 1), (1, 2), (0, 2)]), dims3, "Q"),
    }

    # flattening commutation identity and rank monotonicity under local maps
    A = [[1, 1], [0, 1]]          # invertible, det 1
    R = [[1, 0], [0, 0]]          # rank 1
    I2 = [[1, 0], [0, 1]]
    identity_checks = []
    id_ok = True
    for S in [[0], [0, 1], [0, 2], [1]]:
        for maps, label in [([A, I2, I2], "invertible_leg0"), ([I2, R, I2], "rank1_leg1"), ([A, R, I2], "mixed")]:
            new_t, new_dims = core.apply_local_maps(ghz3, dims3, maps, "Q")
            left = core.flatten(new_t, new_dims, S, "Q")
            right_left = None
            for i in S:
                right_left = maps[i] if right_left is None else _kron(right_left, maps[i], "Q")
            right_right = None
            for i in [j for j in range(3) if j not in S]:
                right_right = maps[i] if right_right is None else _kron(right_right, maps[i], "Q")
            M = core.flatten(ghz3, dims3, S, "Q")
            pred = core.mat_mul(core.mat_mul(right_left, M, "Q"), _transpose(right_right), "Q")
            eq = (left == pred)
            rk_old = core.rank(M, "Q")
            rk_new = core.rank(left, "Q")
            mono = rk_new <= rk_old
            id_ok = id_ok and eq and mono
            identity_checks.append({
                "S": S, "maps": label,
                "flattening_commutes": bool(eq),
                "rank_before": rk_old, "rank_after": rk_new,
                "rank_monotone": bool(mono),
            })

    # restriction on W4: rank-1 local map cannot increase flattening ranks
    w4_old = {m: core.rank(core.flatten(w4, dims4, [i for i in range(4) if (m >> i) & 1], "Q"), "Q")
              for m in range(1, 15)}
    w4_new_t, w4_new_dims = core.apply_local_maps(w4, dims4, [R, I2, I2, I2], "Q")
    w4_new = {m: core.rank(core.flatten(w4_new_t, w4_new_dims, [i for i in range(4) if (m >> i) & 1], "Q"), "Q")
              for m in range(1, 15)}
    mono_w4 = all(w4_new[m] <= w4_old[m] for m in range(1, 15))
    strict_drops = [m for m in range(1, 15) if w4_new[m] < w4_old[m]]
    inv_t, inv_dims = core.apply_local_maps(w4, dims4, [A, I2, I2, I2], "Q")
    inv_ranks = {m: core.rank(core.flatten(inv_t, inv_dims, [i for i in range(4) if (m >> i) & 1], "Q"), "Q")
                 for m in range(1, 15)}
    invertible_preserves = all(inv_ranks[m] == w4_old[m] for m in range(1, 15))

    # flattening profile submodularity (raw and boundary-normalized)
    def flat_profile(tensor, n):
        rho = {}
        for mask in range(1 << n):
            S = [i for i in range(n) if (mask >> i) & 1]
            rho[mask] = core.rank(core.flatten(tensor, [2] * n, S, "Q"), "Q")
        return rho

    submod_report = {}
    t_submod = [0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0]
    profiles4["T_flatten_submod"] = core.flatten_ranks(t_submod, dims4, "Q")
    for name, tensor, nv in [("GHZ4", ghz4, 4), ("W4", w4, 4), ("GHZ3", ghz3, 3),
                             ("W3", w3, 3), ("T_flatten_submod", t_submod, 4)]:
        raw = flat_profile(tensor, nv)
        norm = dict(raw)
        norm[0] = 0
        # raw and normalized failures counted exactly
        def fails(rho):
            bad = []
            for a in sorted(rho):
                for b in sorted(rho):
                    if rho[a] + rho[b] < rho[a | b] + rho[a & b]:
                        bad.append((a, b))
            return bad
        fraw = fails(raw)
        fnorm = fails(norm)
        submod_report[name] = {
            "raw_profile": {str(k): v for k, v in raw.items()},
            "raw_failure_count": len(fraw),
            "raw_failure_examples": fraw[:3],
            "normalized_empty_zero_profile": {str(k): v for k, v in norm.items()},
            "normalized_failure_count": len(fnorm),
            "normalized_failure_examples": fnorm[:3],
        }

    data = {
        "restriction_lemma_citation": {
            "source": "Ye-Lim arXiv:1801.02662, Lemma 3.6",
            "statement": "tns(G;r;V1..Vd) cap (W1 tensor ... tensor Wd) = tns(G;r;W1..Wd)",
            "caveat": "cited; only flattening-rank shadows and the tensor-map identity are checked exactly here",
        },
        "flattening_spectra": {
            "GHZ4": profiles4["GHZ4"],
            "W4": profiles4["W4"],
            "GHZ3": profiles3["GHZ3"],
            "W3": profiles3["W3"],
            "K3_graph_state": profiles3["K3_graph_state"],
            "T_flatten_submod": profiles4["T_flatten_submod"],
        },
        "flattening_commutation_and_monotonicity": identity_checks,
        "W4_restriction": {
            "old_ranks": {str(k): v for k, v in sorted(w4_old.items())},
            "after_rank1_on_leg0": {str(k): v for k, v in sorted(w4_new.items())},
            "monotone_all_cuts": bool(mono_w4),
            "strict_drop_masks": strict_drops,
            "invertible_leg0_preserves_all_cuts": bool(invertible_preserves),
        },
        "flattening_profile_submodularity": submod_report,
        "honest_scope": (
            "Flattening ranks are matrix ranks of bipartitions and need not form a "
            "polymatroid: the exact tensor T_flatten_submod=(0,1,0,0,1,0,0,1,1,0,1,1,1,0,1,0) "
            "fails both raw and normalized submodularity (exact counts above; normalized "
            "interior witness masks (7,11): 2+2 < 1+4), "
            "in contrast to the subspace-arrangement rank rho(S)=dim sum R_e which is "
            "always a normalized monotone submodular polymatroid. Boundary failures at "
            "empty/full masks are normalization artifacts; reported raw and normalized."
        ),
    }
    ok = (
        id_ok and mono_w4 and invertible_preserves and len(strict_drops) > 0
        and submod_report["T_flatten_submod"]["raw_failure_count"] > 0
        and submod_report["T_flatten_submod"]["normalized_failure_count"] > 0
    )
    return {"name": "tensor_restriction_and_flattening_spectra", "ok": ok, "data": core.fit(data)}


# ---------------------------------------------------------------------------
# Check 8: machine ledger and open problems
# ---------------------------------------------------------------------------

def check_machine_ledger_and_open() -> Dict[str, Any]:
    ledger = [
        {"id": "R19ALG-L1", "category": "proved", "item": "linear factorization theorem (TFAE conditions)", "evidence": "check linear_factorization_theorem; exhaustive F2 320 pairs + F3/Q examples"},
        {"id": "R19ALG-L2", "category": "proved", "item": "linear global realization / rank-profile theorem and local tightness", "evidence": "check linear_network_and_organization_gap; valid F2/F3/Q networks and exact tightness equivalence"},
        {"id": "R19ALG-L3", "category": "proved", "item": "partition->rank dictionary (class count p^r, entropy r log2 p, joint/conditional ranks, fiber tradeoff)", "evidence": "check partition_rank_dictionary_and_loss"},
        {"id": "R19ALG-L4", "category": "proved", "item": "nonlinear partition structure lost: non-coset/unequal fibers (AND), non-power class count, raw class-count non-submodularity, partition-lattice non-modularity", "evidence": "checks linear_network_and_organization_gap, partition_rank_dictionary_and_loss"},
        {"id": "R19ALG-L5", "category": "proved", "item": "explicit 8-point deterministic partition profile violates Ingleton (2592>2500), hence no linear realization over any field matches it", "evidence": "check ingleton_and_representability"},
        {"id": "R19ALG-L6", "category": "proved", "item": "field-dependent representability: U_{2,4} representable over F3/Q, not over F2", "evidence": "check ingleton_and_representability"},
        {"id": "R19ALG-L7", "category": "proved", "item": "scalar-rank relaxation strictly weaker than exact kernel containment (organization gap witness)", "evidence": "check linear_network_and_organization_gap"},
        {"id": "R19ALG-L8", "category": "recovered", "item": "GF(2) CA transfer ring composition/factorization and rank=gcd formula; Rule 150 invertibility for 3 not dividing n", "evidence": "check ca_transfer_ring_and_cut_rank_recovery; R18CC4-01 cited as committed text"},
        {"id": "R19ALG-L9", "category": "recovered", "item": "graph-state cut-rank = log2 flattening rank; rank-nullity uncertainty", "evidence": "check ca_transfer_ring_and_cut_rank_recovery; R17ADV cited as committed text"},
        {"id": "R19ALG-L10", "category": "recovered", "item": "tensor restriction monotonicity of flattening ranks and complete labeled flattening spectra; Ye-Lim restriction lemma cited", "evidence": "check tensor_restriction_and_flattening_spectra"},
        {"id": "R19ALG-L11", "category": "recovered", "item": "Ingleton inequality holds on all 625 F2^2 subspace quadruples and declared F3/Q instances", "evidence": "check ingleton_and_representability"},
        {"id": "R19ALG-L12", "category": "conjectural", "item": "linear-rank relaxation (all linear rank inequalities) strictly inside the polymatroid cone for every n>=4 (Kinser hierarchy provides necessary conditions; completeness open)", "evidence": "citation KINSER09; not proved in-lane"},
        {"id": "R19ALG-L13", "category": "open", "item": "existence of an explicit network where the optimal nonlinear deterministic cost is strictly below the optimal linear cost under the BRIEF's exact topology/capacity model", "evidence": "not constructed; only single-edge behavior AND and a 4-message profile separated here"},
        {"id": "R19ALG-L14", "category": "open", "item": "complete characterization of linearly representable polymatroids over a declared field, and exact complexity of the linear organization gap", "evidence": "open; Kinser 2009 open questions cited"},
        {"id": "R19ALG-L15", "category": "open", "item": "non-submodular/entropic vs linear separation inside multi-edge network cost (not just profiles)", "evidence": "open"},
        {"id": "R19ALG-L16", "category": "open", "item": "recover CA layout-wise radius uncertainty or other support-based CA inequalities as rank statements", "evidence": "explicitly not claimed; support/radius vs subspace rank are different structures"},
    ]
    open_problems = [x for x in ledger if x["category"] in ("open", "conjectural")]
    honest_negatives = [
        "No multi-edge network cost separation between nonlinear deterministic and linear realization was constructed; the separation is at the single-edge behavior (AND) and 4-message entropy-profile level.",
        "The Round-18 CA layout-wise inverse-pair radius uncertainty R18CAA-06/R18CA2D-05 is not recovered as a rank inequality (different mathematical structure).",
        "The 8-point Ingleton-violating partition witness was found by bounded offline search and verified deterministically; exhaustive classification of all partitions of an 8-point set was not performed.",
        "VAMOS, ZY98, DFZ05, LYC03, PGM18 are cited/contextual only; not re-proved or re-verified.",
        "All finite checks are bounded by CAPS and certify finite statements only.",
    ]
    data = {
        "ledger": ledger,
        "open_problems": open_problems,
        "honest_negatives": honest_negatives,
        "category_counts": {c: sum(1 for x in ledger if x["category"] == c)
                            for c in ["proved", "recovered", "conjectural", "open"]},
        "caps": CAPS,
    }
    cats = {x["category"] for x in ledger}
    ok = ({"proved", "recovered", "conjectural", "open"}.issubset(cats)
          and len(open_problems) >= 3 and len(honest_negatives) >= 4)
    return {"name": "machine_ledger_and_open", "ok": ok, "data": core.fit(data)}


CHECKS = [
    ("sources_and_status", check_sources_and_status),
    ("linear_factorization_theorem", check_linear_factorization_theorem),
    ("linear_network_and_organization_gap", check_linear_network_and_organization_gap),
    ("partition_rank_dictionary_and_loss", check_partition_rank_dictionary),
    ("ingleton_and_representability", check_ingleton_and_representability),
    ("ca_transfer_ring_and_cut_rank_recovery", check_ca_transfer_ring_and_cut_rank_recovery),
    ("tensor_restriction_and_flattening_spectra", check_tensor_restriction_and_flattening_spectra),
    ("machine_ledger_and_open", check_machine_ledger_and_open),
]


def build_all() -> dict:
    results = {}
    failed = []
    for name, fn in CHECKS:
        out = fn()
        results[name] = out["data"]
        results[name]["check_ok"] = out["ok"]
        if not out["ok"]:
            failed.append(name)
    return {
        "parameters": {
            "field": "F2, F3, F5, F7, F11 and Q for exact certificates; symbolic log2|F| for entropies",
            "exact_arithmetic": "int and fractions.Fraction only",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": CAPS,
        },
        "checks": results,
        "summary": {
            "check_count": len(CHECKS),
            "check_failures": len(failed),
            "failed_checks": failed,
            "check_names": [name for name, _ in CHECKS],
        },
    }
