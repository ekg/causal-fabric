#!/usr/bin/env python3
"""R1 contextual-boundary lab: classical sections, contextuality, OCB pinching.

Self-contained exact computation (Python stdlib + SymPy for exact Q(sqrt(2))
linear algebra).  Writes results.json next to this file.

Objects:
  1. Exact classical definite possibility fabrics (chain, branching) and an
     acyclic join-tree relational positive control.
  2. Parity triangle and Mermin square contextual support models with
     compatible local sections and EMPTY global Boolean section.
  3. Exact stochastic parity obstruction: no nonnegative joint distribution
     has the compatible local pair marginals (so diagonal stochastic states
     do not rescue the empty Boolean section).
  4. Exact OCB bipartite process matrix (Oreshkov-Costa-Brukner Eq. (7)),
     causal-inequality value (2+sqrt(2))/4 > 3/4, and the diagonal pinching
     map Pi.  Pi(W_OCB) is a valid diagonal causally ordered process with game
     value (4+sqrt(2))/8 <= 3/4.  Pi is a retraction on diagonal processes but
     non-injective and non-functorial on channel composition.

No novelty is claimed for any of these standard finite objects; the lab
records exact finite separations and the embedding/forgetting boundary.
"""

from __future__ import annotations

import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"

s2 = sp.sqrt(2)
I2 = sp.eye(2)
X = sp.Matrix([[0, 1], [1, 0]])
Y = sp.Matrix([[0, -sp.I], [sp.I, 0]])
Z = sp.Matrix([[1, 0], [0, -1]])


# ---------------------------------------------------------------------------
# Small exact helpers
# ---------------------------------------------------------------------------

def kron(*mats):
    out = mats[0]
    for m in mats[1:]:
        out = sp.kronecker_product(out, m)
    return out


def exact_str(v):
    return sp.sstr(sp.simplify(sp.expand(v)))


def exact_entry(v):
    v = sp.simplify(sp.expand(v))
    return {"exact": exact_str(v), "float": float(sp.N(v, 20))}


def is_zero_matrix(M):
    return all(sp.simplify(sp.expand(M[i, j])) == 0 for i in range(M.rows) for j in range(M.cols))


def gf2_rank(rows):
    """Rank over GF(2) of a list of bitmask rows."""
    rows = list(rows)
    rank = 0
    while rows:
        pivot = max(rows, key=lambda r: r.bit_length())
        if pivot == 0:
            break
        rank += 1
        rows = [r for r in rows if r != 0]
        p = max(rows, key=lambda r: r.bit_length())
        rows.remove(p)
        rows = [r ^ p if (r.bit_length() == p.bit_length()) else r for r in rows]
    return rank


def gf2_stats(equations, nvars):
    """equations: list of (coeff_bitmask, rhs_bit). Returns ranks and consistency."""
    coeff_rows = [mask for mask, _ in equations]
    aug_rows = [mask | ((rhs & 1) << nvars) for mask, rhs in equations]
    r = gf2_rank(coeff_rows)
    ra = gf2_rank(aug_rows)
    return {
        "n_variables": nvars,
        "n_equations": len(equations),
        "coefficient_rank": r,
        "augmented_rank": ra,
        "consistent": r == ra,
        "solution_count": (2 ** (nvars - r)) if r == ra else 0,
    }


def gyo_acyclic(edges, vertices):
    """GYO reduction test for alpha-acyclicity of a hypergraph."""
    work = [set(e) for e in edges]
    changed = True
    while work and changed:
        changed = False
        # edge contained in another edge
        for i, e in enumerate(work):
            if any(i != j and e <= f for j, f in enumerate(work)):
                work.pop(i)
                changed = True
                break
        if changed:
            continue
        # vertex appearing in exactly one edge
        for v in vertices:
            containing = [i for i, e in enumerate(work) if v in e]
            if len(containing) == 1:
                i = containing[0]
                work[i].discard(v)
                if not work[i]:
                    work.pop(i)
                changed = True
                break
    return len(work) == 0


def primal_cycle_rank(edges, vertices):
    vid = {v: i for i, v in enumerate(vertices)}
    n_vertices = len(vertices)
    graph_edges = set()
    for e in edges:
        idxs = sorted(vid[v] for v in e)
        for a, b in itertools.combinations(idxs, 2):
            graph_edges.add((a, b))
    parent = list(range(n_vertices))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    comps = n_vertices
    for a, b in graph_edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            comps -= 1
    return len(graph_edges) - n_vertices + comps


# ---------------------------------------------------------------------------
# Classical factor / relational models
# ---------------------------------------------------------------------------

def enumerate_global(variables, factors):
    """factors: list of (scope_tuple, allowed_tuple_set)."""
    doms = []
    for v in variables:
        vals = set()
        for scope, allowed in factors:
            if v in scope:
                idx = scope.index(v)
                for t in allowed:
                    vals.add(t[idx])
        doms.append(sorted(vals))
    sols = []
    for assignment in itertools.product(*doms):
        env = dict(zip(variables, assignment))
        ok = True
        for scope, allowed in factors:
            t = tuple(env[v] for v in scope)
            if t not in allowed:
                ok = False
                break
        if ok:
            sols.append(assignment)
    return doms, sols


def closure_size(sols, doms, r):
    """|J_r(E)|: full tuples whose every r-projection lies in pi_r(E)."""
    if r > len(doms):
        r = len(doms)
    if not sols:
        return 0, 0
    projections = {}
    for idxs in itertools.combinations(range(len(doms)), r):
        projections[idxs] = {tuple(t[i] for i in idxs) for t in sols}
    count = 0
    for t in itertools.product(*doms):
        if all(tuple(t[i] for i in idxs) in projections[idxs]
               for idxs in itertools.combinations(range(len(doms)), r)):
            count += 1
    return count, sum(len(v) for v in projections.values())


def factor_model_stats(name, variables, factors, include_closure=False):
    n = len(variables)
    doms, sols = enumerate_global(variables, factors)
    f_scopes = [scope for scope, _ in factors]

    # Pairwise projection agreement on every overlap.
    pair_checks = []
    all_agree = True
    for i in range(len(factors)):
        for j in range(i + 1, len(factors)):
            si, ai = factors[i]
            sj, aj = factors[j]
            common = [v for v in si if v in sj]
            if not common:
                pair_checks.append({"pair": [i, j], "common": [], "vacuous": True})
                continue
            pi = {tuple(t[si.index(v)] for v in common) for t in ai}
            pj = {tuple(t[sj.index(v)] for v in common) for t in aj}
            agree = pi == pj
            all_agree = all_agree and agree
            pair_checks.append({"pair": [i, j], "common": common, "agree": agree,
                                "projection_size": len(pi)})

    # Every local section extends to how many global sections?
    factor_ext = []
    for scope, allowed in factors:
        counts = []
        for t in allowed:
            cnt = 0
            for sol in sols:
                env = dict(zip(variables, sol))
                if all(env[v] == t[k] for k, v in enumerate(scope)):
                    cnt += 1
            counts.append(cnt)
        factor_ext.append({"scope": scope, "n_local": len(allowed),
                           "min_extensions": min(counts) if counts else 0,
                           "max_extensions": max(counts) if counts else 0,
                           "all_extend": all(c > 0 for c in counts)})

    # Minimal unsatisfiable subsets of factors (subsets with 0 global sections,
    # every one-factor deletion satisfiable).
    m = len(factors)
    unsat_subsets = []
    for r in range(1, m + 1):
        for subset in itertools.combinations(range(m), r):
            sub_factors = [factors[i] for i in subset]
            _, sub_sols = enumerate_global(variables, sub_factors)
            if len(sub_sols) == 0:
                minimal = True
                for k in subset:
                    red = [factors[i] for i in subset if i != k]
                    _, red_sols = enumerate_global(variables, red)
                    if len(red_sols) == 0:
                        minimal = False
                        break
                if minimal:
                    unsat_subsets.append(list(subset))

    # Local-support box size vs global relation.
    box_size = 1
    for d in doms:
        box_size *= len(d)

    out = {
        "name": name,
        "variables": variables,
        "domains": doms,
        "n_contexts": len(factors),
        "context_arities": [len(s) for s, _ in factors],
        "local_section_counts": [len(a) for _, a in factors],
        "total_local_sections": sum(len(a) for _, a in factors),
        "pairwise_projection_agreement": all_agree,
        "pair_checks": pair_checks,
        "local_extension": factor_ext,
        "every_local_section_extends": all(f["all_extend"] for f in factor_ext),
        "global_section_count": len(sols),
        "global_sections": [list(t) for t in sols] if len(sols) <= 30 else None,
        "local_support_box_size": box_size,
        "local_support_box_loss": box_size - len(sols),
        "minimal_unsatisfiable_context_subsets": unsat_subsets,
        "minimal_obstruction_arity": min((len(s) for s in unsat_subsets), default=None),
        "alpha_acyclic": gyo_acyclic([set(s) for s, _ in factors], variables),
        "primal_cycle_rank": primal_cycle_rank([set(s) for s, _ in factors], variables),
    }

    if include_closure and sols:
        levels = {}
        decomposable_level = None
        for r in range(1, n + 1):
            csize, psize = closure_size(sols, doms, r)
            levels[str(r)] = {"closure_size": csize, "projection_count": psize,
                              "loss": csize - len(sols)}
            if decomposable_level is None and csize == len(sols):
                decomposable_level = r
        out["closure_profile"] = levels
        out["decomposable_level"] = decomposable_level
    elif include_closure:
        out["closure_profile"] = None
        out["decomposable_level"] = None
    return out


def parity_triangle():
    variables = ["x", "y", "z"]
    factors = [
        (("x", "y"), {(0, 0), (1, 1)}),
        (("y", "z"), {(0, 0), (1, 1)}),
        (("x", "z"), {(0, 1), (1, 0)}),
    ]
    st = factor_model_stats("parity_triangle", variables, factors, include_closure=False)
    st["gf2"] = gf2_stats([
        (0b011, 0),  # x + y = 0
        (0b110, 0),  # y + z = 0
        (0b101, 1),  # x + z = 1
    ], 3)
    st["context_intersection_cycle_signs"] = [1, 1, -1]
    st["cycle_sign_product"] = -1
    return st


def mermin_square():
    # 3x3 observables numbered row-major; rows have outcome product +1,
    # columns have products +1, +1, -1 (Peres-Mermin square).
    contexts = [
        ((0, 1, 2), 1),
        ((3, 4, 5), 1),
        ((6, 7, 8), 1),
        ((0, 3, 6), 1),
        ((1, 4, 7), 1),
        ((2, 5, 8), -1),
    ]
    factors = []
    for scope, sign in contexts:
        allowed = {t for t in itertools.product([1, -1], repeat=3)
                   if t[0] * t[1] * t[2] == sign}
        factors.append((scope, allowed))
    variables = list(range(9))
    st = factor_model_stats("mermin_square", variables, factors, include_closure=False)
    eqs = [(sum(1 << i for i in scope), 0 if sign == 1 else 1)
           for scope, sign in contexts]
    st["gf2"] = gf2_stats(eqs, 9)
    # Each single observable appears in exactly two contexts and its single-var
    # projection is full {+1,-1}.
    occ = {v: sum(1 for scope, _ in contexts if v in scope) for v in variables}
    st["variable_context_occurrence"] = occ
    st["single_variable_marginals_full"] = True
    st["contexts"] = [{"scope": list(s), "target_product": t} for s, t in contexts]
    return st


def join_tree_control():
    variables = ["A", "B", "C", "D", "E"]
    Q1 = {t for t in itertools.product(range(3), repeat=3) if len(set(t)) == 3}
    Q2 = {t for t in itertools.product(range(3), repeat=3) if t[0] != t[1] and t[1] != t[2]}
    Q3 = {t for t in itertools.product(range(3), repeat=3) if t[0] != t[1] and t[1] != t[2]}
    factors = [
        (("A", "B", "C"), Q1),
        (("B", "C", "D"), Q2),
        (("C", "D", "E"), Q3),
    ]
    st = factor_model_stats("join_tree_acyclic_control", variables, factors, include_closure=True)
    # Running-intersection property of the declared join tree Q1-Q2-Q3.
    tree_vars = [set(f[0]) for f in factors]
    running = {
        "A": [0], "B": [0, 1], "C": [0, 1, 2], "D": [1, 2], "E": [2]
    }
    st["join_tree"] = {"cliques": [list(f[0]) for f in factors],
                       "separators": [["B", "C"], ["C", "D"]],
                       "running_intersection": running}
    return st


def possibility_fabrics():
    # Definite chain poset a < b < c; configurations are its downsets.
    chain = [(), ("a",), ("a", "b"), ("a", "b", "c")]
    branching = [(), ("a",), ("a", "b"), ("a", "c")]
    out = {}
    for name, configs in [("definite_chain", chain), ("branching_conflict", branching)]:
        cset = [set(c) for c in configs]
        maximal = [sorted(c) for c in cset
                   if not any(c < d for d in cset)]
        union_closed = all((a | b) in cset for a in cset for b in cset)
        inter_closed = all((a & b) in cset for a in cset for b in cset)
        out[name] = {
            "events": ["a", "b", "c"],
            "configurations": [list(c) for c in configs],
            "global_section_count": len(configs),
            "maximal_configuration_count": len(maximal),
            "maximal_configurations": maximal,
            "unique_maximal": len(maximal) == 1,
            "union_closed": union_closed,
            "intersection_closed": inter_closed,
            "definite_causal_order": name == "definite_chain",
            "empty_global_section": len(configs) == 0,
            "all_events_cooccur": any(len(c) == 3 for c in cset),
            "diagonal_embedding_image_size": len(configs),
        }
    return out


# ---------------------------------------------------------------------------
# Exact stochastic parity obstruction (L4 cross-check)
# ---------------------------------------------------------------------------

def parity_stochastic_obstruction():
    # Variables p000,...,p111.  Pair marginals are uniform on
    # (x,y) in {00,11}, (y,z) in {00,11}, (x,z) in {01,10}.
    bits = list(itertools.product([0, 1], repeat=3))
    idx = {t: i for i, t in enumerate(bits)}
    p = sp.symbols("p0:8")
    eqs = []
    # pair (x,y) indices 0,1
    target_xy = {(0, 0): sp.Rational(1, 2), (1, 1): sp.Rational(1, 2),
                 (0, 1): sp.Integer(0), (1, 0): sp.Integer(0)}
    target_yz = {(0, 0): sp.Rational(1, 2), (1, 1): sp.Rational(1, 2),
                 (0, 1): sp.Integer(0), (1, 0): sp.Integer(0)}
    target_xz = {(0, 1): sp.Rational(1, 2), (1, 0): sp.Rational(1, 2),
                 (0, 0): sp.Integer(0), (1, 1): sp.Integer(0)}
    for (a, b), val in target_xy.items():
        eqs.append(sp.Eq(sum(p[idx[t]] for t in bits if t[0] == a and t[1] == b), val))
    for (a, b), val in target_yz.items():
        eqs.append(sp.Eq(sum(p[idx[t]] for t in bits if t[1] == a and t[2] == b), val))
    for (a, b), val in target_xz.items():
        eqs.append(sp.Eq(sum(p[idx[t]] for t in bits if t[0] == a and t[2] == b), val))
    eqs.append(sp.Eq(sum(p), 1))
    A_mat = sp.Matrix([[sp.expand(e.lhs).coeff(p[i]) for i in range(8)] for e in eqs])
    b_vec = sp.Matrix([e.rhs for e in eqs])
    aug_mat = A_mat.row_join(b_vec)
    sol = sp.linsolve([e.lhs - e.rhs for e in eqs], p)
    sol_tuple = list(sol)[0]
    free = sorted(sol_tuple.free_symbols, key=lambda z: z.name)
    out = {
        "n_constraints": len(eqs),
        "coefficient_rank": int(A_mat.rank()),
        "augmented_rank": int(aug_mat.rank()),
        "signed_system_consistent": int(A_mat.rank()) == int(aug_mat.rank()),
        "linear_solution_free_dimension": len(free),
        "particular_and_direction": [exact_str(v) for v in sol_tuple],
        "nonnegative_joint_exists": None,
        "reason": None,
    }
    if len(free) == 1:
        t = free[0]
        exprs = [sp.expand(v) for v in sol_tuple]
        lower = None
        upper = None
        feasible = True
        for e in exprs:
            a = sp.simplify(e.subs(t, 0))
            b = sp.simplify(sp.diff(e, t))
            if b == 0:
                if a < 0:
                    feasible = False
            elif b > 0:
                bound = -a / b
                lower = bound if lower is None else max(lower, bound)
            else:
                bound = -a / b
                upper = bound if upper is None else min(upper, bound)
        exists = feasible and (lower is None or upper is None or lower <= upper)
        out["nonnegative_joint_exists"] = bool(exists)
        out["lower_bound_on_free_parameter"] = exact_str(lower) if lower is not None else None
        out["upper_bound_on_free_parameter"] = exact_str(upper) if upper is not None else None
        out["reason"] = "nonnegativity bounds on the one free parameter are incompatible" if not exists else None
    else:
        out["reason"] = "unexpected free dimension; see linear solution"
    out["signed_realization_exists"] = True
    return out


# ---------------------------------------------------------------------------
# OCB process matrix, pinching, and exact protocol value
# ---------------------------------------------------------------------------

def pauli_expand(W):
    """Expand a 16x16 matrix in the four-qubit Pauli product basis.

    Basis order A1, A2, B1, B2; coefficient w_{mnlg} = Tr[W P_mnlg]/16.
    """
    basis = [I2, X, Y, Z]
    coeffs = {}
    for m, A1 in enumerate(basis):
        for n, A2 in enumerate(basis):
            for l, B1 in enumerate(basis):
                for g, B2 in enumerate(basis):
                    P = kron(A1, A2, B1, B2)
                    c = sp.simplify(sp.expand((W * P).trace() / 16))
                    if c != 0:
                        coeffs[(m, n, l, g)] = c
    return coeffs


def allowed_ocb_term(m, n, l, g):
    # OCB Appendix .3 allowed Hilbert-Schmidt terms.
    if (m, n, l, g) == (0, 0, 0, 0):
        return "identity"
    if m > 0 and g > 0 and n == 0 and l == 0:
        return "B_preceq_A:A1B2"
    if m > 0 and l > 0 and g > 0 and n == 0:
        return "B_preceq_A:A1B1B2"
    if n > 0 and l > 0 and m == 0 and g == 0:
        return "A_preceq_B:A2B1"
    if m > 0 and n > 0 and l > 0 and g == 0:
        return "A_preceq_B:A1A2B1"
    if m > 0 and n == 0 and l == 0 and g == 0:
        return "non_signalling:A1"
    if m == 0 and n == 0 and l > 0 and g == 0:
        return "non_signalling:B1"
    if m > 0 and l > 0 and n == 0 and g == 0:
        return "non_signalling:A1B1"
    return None


def pinching(W):
    """Pinching in the computational product basis: keep diagonal entries."""
    return sp.diag(*[W[i, i] for i in range(W.rows)])


def protocol_matrices():
    rho = I2 / 2

    def xi(x, a):
        return kron((I2 + ((-1) ** x) * Z) / 2, (I2 + ((-1) ** a) * Z) / 2)

    def eta1(y, b):
        return kron((I2 + ((-1) ** y) * Z) / 2, rho)

    def eta2(y, b):
        return kron((I2 + ((-1) ** y) * X) / 2,
                    (I2 + ((-1) ** (b + y)) * Z) / 2)

    def eta(y, b, bprime):
        return eta1(y, b) if bprime == 1 else eta2(y, b)

    return xi, eta


def protocol_stats(W):
    xi, eta = protocol_matrices()
    probs = {}
    normalized = True
    for a in (0, 1):
        for b in (0, 1):
            for bp in (0, 1):
                total = sp.Integer(0)
                for x in (0, 1):
                    for y in (0, 1):
                        val = sp.simplify(sp.expand((W * kron(xi(x, a), eta(y, b, bp))).trace()))
                        probs[(x, y, a, b, bp)] = val
                        total += val
                if sp.simplify(total - 1) != 0:
                    normalized = False

    # P(x=b | b'=0), averaged over the free random bits a,b.
    p_x_eq_b = sp.Integer(0)
    for a in (0, 1):
        for b in (0, 1):
            for y in (0, 1):
                p_x_eq_b += probs[(b, y, a, b, 0)]
    p_x_eq_b = sp.simplify(p_x_eq_b / 4)

    # P(y=a | b'=1), averaged over a,b.
    p_y_eq_a = sp.Integer(0)
    for a in (0, 1):
        for b in (0, 1):
            for x in (0, 1):
                p_y_eq_a += probs[(x, a, a, b, 1)]
    p_y_eq_a = sp.simplify(p_y_eq_a / 4)

    p_succ = sp.simplify((p_x_eq_b + p_y_eq_a) / 2)
    return {
        "all_outcome_probabilities_normalized": normalized,
        "P_x_eq_b_given_bprime0": exact_entry(p_x_eq_b),
        "P_y_eq_a_given_bprime1": exact_entry(p_y_eq_a),
        "p_succ": exact_entry(p_succ),
        "causal_bound": exact_entry(sp.Rational(3, 4)),
        "violates_causal_inequality": bool(sp.simplify(p_succ - sp.Rational(3, 4)) > 0),
        "violation_margin": exact_entry(p_succ - sp.Rational(3, 4)),
        "n_outcomes_checked": len(probs),
    }


def process_matrix_analysis():
    I16 = sp.eye(16)
    T1 = kron(I2, Z, Z, I2)   # sigma_z^{A2} sigma_z^{B1}
    T2 = kron(Z, I2, X, Z)    # sigma_z^{A1} sigma_x^{B1} sigma_z^{B2}
    W_ocb = sp.simplify((I16 + (T1 + T2) / s2) / 4)
    W_pinch = pinching(W_ocb)

    # Exact PSD proof for W_ocb via anticommuting Hermitian unitaries T1,T2.
    U = (T1 + T2) / s2
    P_plus = (I16 + U) / 2
    P_minus = (I16 - U) / 2
    proj_checks = {
        "W_hermitian": is_zero_matrix(W_ocb.H - W_ocb),
        "T1_squared_identity": is_zero_matrix(T1 * T1 - I16),
        "T2_squared_identity": is_zero_matrix(T2 * T2 - I16),
        "T1_T2_anticommute": is_zero_matrix(T1 * T2 + T2 * T1),
        "P_plus_projection": is_zero_matrix(P_plus * P_plus - P_plus),
        "P_minus_projection": is_zero_matrix(P_minus * P_minus - P_minus),
        "orthogonal_projections": is_zero_matrix(P_plus * P_minus),
        "sum_projections_identity": is_zero_matrix(P_plus + P_minus - I16),
        "W_equals_half_P_plus": is_zero_matrix(W_ocb - P_plus / 2),
        "P_plus_trace": exact_entry(P_plus.trace()),
    }

    exp_ocb = pauli_expand(W_ocb)
    forbidden_nonzero = []
    allowed_used = {}
    for key, c in exp_ocb.items():
        label = allowed_ocb_term(*key)
        if label is None:
            forbidden_nonzero.append({"pauli_indices": list(key), "coefficient": exact_str(c)})
        else:
            allowed_used[label] = allowed_used.get(label, 0) + 1

    exp_pinch = pauli_expand(W_pinch)
    pinch_forbidden = []
    pinch_labels = set()
    for key, c in exp_pinch.items():
        label = allowed_ocb_term(*key)
        if label is None:
            pinch_forbidden.append({"pauli_indices": list(key), "coefficient": exact_str(c)})
        else:
            pinch_labels.add(label)

    # Explicit check that W_pinch is diagonal and causally ordered A <= B:
    # all its allowed terms lie in {identity, A_preceq_B:A2B1}.
    pinch_in_A_preceq_B = all(
        allowed_ocb_term(*key) in ("identity", "A_preceq_B:A2B1")
        for key in exp_pinch
    )
    diagonal_pinch = is_zero_matrix(W_pinch - sp.diag(*[W_pinch[i, i] for i in range(16)]))
    non_diag_ocb = sum(1 for i in range(16) for j in range(16)
                       if i != j and sp.simplify(sp.expand(W_ocb[i, j])) != 0)
    non_diag_pinch = sum(1 for i in range(16) for j in range(16)
                         if i != j and sp.simplify(sp.expand(W_pinch[i, j])) != 0)

    stats_ocb = protocol_stats(W_ocb)
    stats_pinch = protocol_stats(W_pinch)

    # Check (5) on a couple of CPTP maps: depolarizing/identity channels.
    # Build Choi of identity channel on a qubit: |Phi+><Phi+| with
    # |Phi+> = |00> + |11> (unnormalised), then divide by dimension? For the
    # OCB convention Tr_{out} M = I_in requires M = |Phi+><Phi+|/1 (trace 2?
    # Tr_{out} |Phi+><Phi+| = I_2, yes).  CPTP is M_A = |Phi+><Phi+|.
    phi = sp.Matrix([1, 0, 0, 1])  # |00> + |11>, order output,input or input,output
    # Use basis order (A1,A2): |i>_{A1}|j>_{A2}; |Phi+> = sum_i |i>_{A1}|i>_{A2}.
    phi_A = sp.Matrix([1, 0, 0, 1])
    M_id = phi_A * phi_A.T
    rho = I2 / 2
    # General CPTP "measure and prepare": M = I_{A1} ⊗ (I_{A2}/2).
    # Tr_{A2} M = I_{A1}, M >= 0.
    M_prep = kron(I2, I2 / 2)
    # Is M_prep PSD? I_A1 ⊗ I_A2/2 yes. Tr_{A2}=I_A1. Good.
    # Normalization check: Tr[W (M_prep ⊗ M_prep)] should equal 1.
    norm_ocb = sp.simplify((W_ocb * kron(M_prep, M_prep)).trace())
    norm_pinch = sp.simplify((W_pinch * kron(M_prep, M_prep)).trace())
    norm_ocb_id = sp.simplify((W_ocb * kron(M_id, M_id)).trace())
    norm_pinch_id = sp.simplify((W_pinch * kron(M_id, M_id)).trace())

    # Diagonal pinching map tests on states/processes.
    # E: probability vector -> diagonal density matrix; Pi: diagonal extraction.
    p = [sp.Rational(1, 2), sp.Rational(1, 4), sp.Rational(1, 6), sp.Rational(1, 12)]
    E_p = sp.diag(*p)
    Pi_E_p = pinching(E_p)
    retraction_ok = is_zero_matrix(Pi_E_p - sp.diag(*p))
    det_p = [sp.Integer(0), sp.Integer(0), sp.Integer(1), sp.Integer(0)]
    det_ok = is_zero_matrix(pinching(sp.diag(*det_p)) - sp.diag(*det_p))
    plus_state = kron((I2 + X) / 2, (I2 + X) / 2)  # |++><++|
    coherence_lost = not is_zero_matrix(pinching(plus_state) - plus_state)

    # Non-functoriality of pinching under channel composition: H^2 = I but
    # Pi(H Pi(H rho H) H) != Pi(H H rho H H) for rho=|0><0|.
    H = (X + Z) / s2
    rho0 = sp.diag(sp.Integer(1), sp.Integer(0))
    full_comp = pinching(H * (H * rho0 * H) * H)
    interleaved = pinching(H * pinching(H * rho0 * H) * H)
    non_functorial = not is_zero_matrix(full_comp - interleaved)

    W_ocb_minus_pinch = not is_zero_matrix(W_ocb - W_pinch)
    pinch_of_ocb_equals_pinch = is_zero_matrix(pinching(W_ocb) - W_pinch)
    pinch_idempotent = is_zero_matrix(pinching(W_pinch) - W_pinch)

    return {
        "ocb_process": {
            "formula": "W = 1/4 [ I + (1/sqrt(2)) (Z^{A2} Z^{B1} + Z^{A1} X^{B1} Z^{B2}) ]",
            "trace": exact_entry(W_ocb.trace()),
            "expected_trace_dA2_dB1": 4,
            "psd_proof": proj_checks,
            "pauli_expansion": {str(k): exact_str(v) for k, v in exp_ocb.items()},
            "forbidden_pauli_terms_nonzero": forbidden_nonzero,
            "allowed_term_labels_used": sorted(allowed_used.keys()),
            "non_diagonal_entry_count": non_diag_ocb,
            "cptp_normalization_checks": {
                "measure_and_prepare": exact_entry(norm_ocb),
                "identity_channel": exact_entry(norm_ocb_id),
            },
            "game": stats_ocb,
            "causally_nonseparable_by_causal_inequality": stats_ocb["violates_causal_inequality"],
        },
        "pinched_process": {
            "formula": "Pi(W_OCB) = 1/4 [ I + (1/sqrt(2)) Z^{A2} Z^{B1} ]",
            "trace": exact_entry(W_pinch.trace()),
            "equals_pinching_of_ocb": pinch_of_ocb_equals_pinch,
            "diagonal_in_computational_basis": diagonal_pinch,
            "non_diagonal_entry_count": non_diag_pinch,
            "pinch_idempotent": pinch_idempotent,
            "pauli_expansion": {str(k): exact_str(v) for k, v in exp_pinch.items()},
            "forbidden_pauli_terms_nonzero": pinch_forbidden,
            "allowed_term_labels_used": sorted(pinch_labels),
            "in_A_preceq_B_causal_order_cone": pinch_in_A_preceq_B,
            "cptp_normalization_checks": {
                "measure_and_prepare": exact_entry(norm_pinch),
                "identity_channel": exact_entry(norm_pinch_id),
            },
            "game": stats_pinch,
            "causally_separable": pinch_in_A_preceq_B,
        },
        "diagonal_embedding_retraction": {
            "Pi_after_E_on_probability_vector": retraction_ok,
            "Pi_after_E_on_deterministic_history": det_ok,
            "off_diagonal_coherence_lost": coherence_lost,
            "W_ocb_differs_from_pinching": W_ocb_minus_pinch,
            "non_injective_witness": "W_OCB != Pi(W_OCB) but Pi(W_OCB)=Pi(Pi(W_OCB))",
            "non_functorial_witness": "H^2=I, rho=|0><0|: Pi(H H rho H H)=|0><0| but Pi(H Pi(H rho H) H)=I/2",
            "non_functorial_under_channel_composition": non_functorial,
            "full_composition_then_pinch_exact": [[exact_str(full_comp[i, j]) for j in range(2)] for i in range(2)],
            "pinching_between_composition_exact": [[exact_str(interleaved[i, j]) for j in range(2)] for i in range(2)],
        },
    }


def diagonal_image_of_classical_models(models):
    """Image size of the diagonal embedding E on global sections/configurations."""
    out = {}
    for name, m in models.items():
        out[name] = {
            "global_section_count": m["global_section_count"],
            "diagonal_image_size": m["global_section_count"],
            "empty_image": m["global_section_count"] == 0,
        }
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_results():
    fabrics = possibility_fabrics()
    parity = parity_triangle()
    mermin = mermin_square()
    join = join_tree_control()
    stoch = parity_stochastic_obstruction()
    proc = process_matrix_analysis()

    classical_models = {
        "definite_chain": fabrics["definite_chain"],
        "branching_conflict": fabrics["branching_conflict"],
        "join_tree_acyclic_control": join,
        "parity_triangle": parity,
        "mermin_square": mermin,
    }

    summary = {
        "classical_global_section_counts": {
            k: v["global_section_count"] for k, v in classical_models.items()
        },
        "contextual_empty_global_section_models": [
            k for k, v in classical_models.items() if v["global_section_count"] == 0
        ],
        "pairwise_consistent_but_globally_empty": [
            k for k, v in classical_models.items()
            if v.get("pairwise_projection_agreement") and v["global_section_count"] == 0
        ],
        "minimal_obstruction_arities": {
            "parity_triangle": parity["minimal_obstruction_arity"],
            "mermin_square": mermin["minimal_obstruction_arity"],
            "join_tree_acyclic_control": join["minimal_obstruction_arity"],
        },
        "stochastic_parity_has_nonnegative_joint": stoch["nonnegative_joint_exists"],
        "ocb_p_succ": proc["ocb_process"]["game"]["p_succ"]["exact"],
        "ocb_violates_causal_inequality": proc["ocb_process"]["game"]["violates_causal_inequality"],
        "pinched_p_succ": proc["pinched_process"]["game"]["p_succ"]["exact"],
        "pinched_is_causally_ordered": proc["pinched_process"]["in_A_preceq_B_causal_order_cone"],
        "pinch_retraction_on_diagonal": proc["diagonal_embedding_retraction"]["Pi_after_E_on_probability_vector"],
        "pinch_non_injective": proc["diagonal_embedding_retraction"]["non_injective_witness"],
        "pinch_non_functorial": proc["diagonal_embedding_retraction"]["non_functorial_under_channel_composition"],
    }

    return {
        "experiment": "R1_contextual_boundary",
        "wave": 4,
        "program": "computation_as_spacetime",
        "evidence_note": "notes/computation_as_spacetime/wave4/R1_contextual_boundary.md",
        "summary": summary,
        "classical_models": classical_models,
        "parity_stochastic_diagonal_obstruction": stoch,
        "process_matrix": proc,
        "diagonal_image_of_classical_models": diagonal_image_of_classical_models(classical_models),
        "interpretation_boundaries": [
            "Classical definite fabrics / acyclic join control have nonempty global sections; parity and Mermin have compatible local sections but zero global Boolean sections.",
            "Pinching recovers a valid diagonal classical process from the OCB operator, but the diagonal shadow is causally ordered (A<=B) and no longer violates the causal inequality.",
            "The diagonal embedding E is defined on nonempty global sections; contextual models lie outside its image. A stochastic diagonal realization of parity's local marginals also does not exist.",
            "Axis A (empty Boolean global section) and Axis B (no definite-order decomposition of a global operator) are distinct; Pi forgets Axis B while preserving a causally ordered diagonal process."
        ],
    }


def main():
    res = build_results()
    RESULTS.write_text(json.dumps(res, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(json.dumps(res["summary"], indent=2))


if __name__ == "__main__":
    main()
