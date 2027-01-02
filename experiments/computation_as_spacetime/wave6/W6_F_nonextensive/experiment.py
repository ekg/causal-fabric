#!/usr/bin/env python3
"""W6-F exact finite witnesses for the realization-geometry obstruction scheme.

Stdlib only; exact integer / Fraction arithmetic.  No floating point is used.

Objects
-------
* CTX face-mode witness: parity triangle (support non-gluing).
* CTX face-mode witness: Mermin square, with an explicit separating inequality.
* Fiber-mode toy: exact convexification gap (measure feasible, no Dirac feasible).
* CNS fiber-mode witness: Baumeler-Wolf deterministic process E_det1 (Eq. (97)
  of arXiv:1507.01714v2), validated as a logically consistent classical
  environment and separated from the total-order deterministic hull by the
  fixed causal-game functional of their Example 4.

Run:
    python3 experiments/computation_as_spacetime/wave6/W6_F_nonextensive/experiment.py
"""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def bits3(x: int):
    """Index 0..7 -> (b2, b1, b0)."""
    return ((x >> 2) & 1, (x >> 1) & 1, x & 1)


def idx3(t) -> int:
    return (t[0] << 2) | (t[1] << 1) | t[2]


def fs(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------------------
# 1. Parity triangle: CTX face target
# ---------------------------------------------------------------------------

def parity_analysis():
    # Contexts: XY, YZ, XZ; allowed deterministic local assignments.
    # XY: x == y; YZ: y == z; XZ: x != z.
    contexts = [
        ("XY", (0, 1), lambda a, b: a == b),
        ("YZ", (1, 2), lambda a, b: a == b),
        ("XZ", (0, 2), lambda a, b: a != b),
    ]
    X = list(product([0, 1], repeat=3))
    allowed = {}
    for name, pos, rel in contexts:
        allowed[name] = sorted(
            (o for o in product([0, 1], repeat=2) if rel(*o)),
        )

    def ok(name, x):
        pos = next(pos for nm, pos, _ in contexts if nm == name)
        return (x[pos[0]], x[pos[1]]) in allowed[name]

    global_sections = [x for x in X if all(ok(name, x) for name, _, _ in contexts)]

    # Forbidden local events cover every global assignment.
    forbidden = []
    for name, _, _ in contexts:
        for o in product([0, 1], repeat=2):
            if o not in allowed[name]:
                forbidden.append((name, o))

    violation_counts = []
    for x in X:
        n = 0
        for name, o in forbidden:
            pos = next(pos for nm, pos, _ in contexts if nm == name)
            if (x[pos[0]], x[pos[1]]) == o:
                n += 1
        violation_counts.append(n)

    # Common separator functional:
    #   ell(d) = P(x=y) + P(y=z) + P(x!=z).
    def ell_dirac(x):
        return int(x[0] == x[1]) + int(x[1] == x[2]) + int(x[0] != x[2])

    global_values = sorted({ell_dirac(x) for x in X})
    max_global = max(ell_dirac(x) for x in X)

    # On the face product, every allowed local section has indicator 1,
    # hence every distribution supported on the face has expectation 1
    # in each term; ell is identically 3.
    face_values = []
    for name, _, _ in contexts:
        vals = set()
        if name == "XY":
            for o in allowed[name]:
                vals.add(int(o[0] == o[1]))
        elif name == "YZ":
            for o in allowed[name]:
                vals.add(int(o[0] == o[1]))
        else:
            for o in allowed[name]:
                vals.add(int(o[0] != o[1]))
        face_values.append(sorted(vals))
    min_face = sum(v[0] for v in face_values)

    return {
        "name": "parity_triangle",
        "num_global_assignments": len(X),
        "num_global_sections": len(global_sections),
        "allowed_local": {k: [list(o) for o in v] for k, v in allowed.items()},
        "num_forbidden_local_events": len(forbidden),
        "forbidden_cover_min_violations": min(violation_counts),
        "forbidden_cover_max_violations": max(violation_counts),
        "separator": "P(x=y)+P(y=z)+P(x!=z)",
        "separator_max_on_global_diracs": max_global,
        "separator_min_on_face_product": min_face,
        "strict_gap": min_face - max_global,
        "global_value_set": global_values,
        "cover_certificate_values_neg_violations": sorted(set(-v for v in violation_counts)),
    }


# ---------------------------------------------------------------------------
# 2. Mermin square: CTX face target, explicit inequality
# ---------------------------------------------------------------------------

def mermin_analysis():
    # Nine positions row-major; six contexts (rows + columns).
    # Signs: rows +,+,+; columns +,+,- (Mermin 1990 Eq. (4), p. 3374).
    contexts = []
    for r in range(3):
        contexts.append((f"R{r+1}", tuple(3 * r + c for c in range(3)), 1))
    for c in range(3):
        contexts.append((f"C{c+1}", tuple(3 * r + c for r in range(3)),
                         -1 if c == 2 else 1))

    allowed = {}
    for name, idxs, sign in contexts:
        allowed[name] = {
            o for o in product([-1, 1], repeat=3) if o[0] * o[1] * o[2] == sign
        }

    X = list(product([-1, 1], repeat=9))

    def local_outcome(x, idxs):
        return tuple(x[i] for i in idxs)

    global_sections = [
        x for x in X
        if all(local_outcome(x, idxs) in allowed[name] for name, idxs, _ in contexts)
    ]

    forbidden = []
    for name, idxs, sign in contexts:
        for o in product([-1, 1], repeat=3):
            if o not in allowed[name]:
                forbidden.append((name, o))

    violation_counts = []
    for x in X:
        n = 0
        for name, o in forbidden:
            idxs = next(idxs for nm, idxs, _ in contexts if nm == name)
            if local_outcome(x, idxs) == o:
                n += 1
        violation_counts.append(n)

    # Explicit Mermin separator: +1 on the five + sign contexts, -1 on C3.
    coeffs = {name: (-1 if name == "C3" else 1) for name, _, _ in contexts}

    def z_of(x, idxs):
        z = 1
        for i in idxs:
            z *= x[i]
        return z

    def ell_dirac(x):
        return sum(coeffs[name] * z_of(x, idxs) for name, idxs, _ in contexts)

    global_values = sorted({ell_dirac(x) for x in X})
    max_global = max(ell_dirac(x) for x in X)

    # On each face, Z_U = sign(U) identically.
    face_value = sum(coeffs[name] * sign for name, _, sign in contexts)
    # Because Z_U is constant on every allowed local section, the linear
    # functional is identically face_value on the whole face product.

    return {
        "name": "mermin_square",
        "num_contexts": len(contexts),
        "num_global_assignments": len(X),
        "num_global_sections": len(global_sections),
        "allowed_count_per_context": {name: len(allowed[name]) for name, _, _ in contexts},
        "num_forbidden_local_events": len(forbidden),
        "forbidden_cover_min_violations": min(violation_counts),
        "forbidden_cover_max_violations": max(violation_counts),
        "separator": "sum_{U != C3} E[Z_U] - E[Z_C3]",
        "separator_coefficients": coeffs,
        "separator_max_on_global_diracs": max_global,
        "separator_value_on_face_product": face_value,
        "strict_gap": face_value - max_global,
        "global_value_set": global_values,
        "cover_certificate_values_neg_violations": sorted(set(-v for v in violation_counts)),
    }


# ---------------------------------------------------------------------------
# 3. Fiber-mode toy: convexification gap
# ---------------------------------------------------------------------------

def toy_fiber_analysis():
    # X = {0,1}; a_0 = 0, a_1 = 1.  Target C = {1/2}.
    w_in = Fraction(1, 2)
    # p = (1/2,1/2) realizes the target; no Dirac does.
    p = {0: Fraction(1, 2), 1: Fraction(1, 2)}
    mean = p[0] * 0 + p[1] * 1
    dirac_mean = {0: 0, 1: 1}
    dirac_feasible = any(Fraction(v) == w_in for v in dirac_mean.values())

    # No strict separator for w = 1/2:
    # For every y in R, max(0, y) >= y/2.  Branch verification on sign(y).
    no_separator_proof = {
        "y_positive": "max(0,y)=y > y/2",
        "y_zero": "max(0,0)=0 = 0",
        "y_negative": "max(0,y)=0 > y/2",
    }

    # Infeasible target C = {3/2}; separator y = 1.
    w_out = Fraction(3, 2)
    y = Fraction(1)
    max_global = max(y * 0, y * 1)
    sep_ok = max_global < y * w_out

    return {
        "name": "toy_fiber_gap",
        "X": [0, 1],
        "a_X": [0, 1],
        "w_in": fs(w_in),
        "mean_of_half_mix": fs(mean),
        "dirac_feasible_for_w_in": dirac_feasible,
        "no_strict_separator_for_w_in": no_separator_proof,
        "w_out": fs(w_out),
        "separator_y": fs(y),
        "max_y_times_aX": fs(max_global),
        "y_times_w_out": fs(y * w_out),
        "separator_valid_for_w_out": sep_ok,
    }


# ---------------------------------------------------------------------------
# 4. Baumeler-Wolf deterministic process E_det1: CNS fiber-mode witness
# ---------------------------------------------------------------------------

# Eq. (97) of arXiv:1507.01714v2.  Rows indexed by I=(IA,IB,IC),
# columns indexed by O=(OA,OB,OC), both in lexicographic binary order.
E_DET1_MATRIX = [
    [1, 0, 0, 0, 0, 0, 0, 1],
    [0, 0, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
]


def f98(O):
    """Eq. (98): IA = not OB * OC, IB = OA * not OC, IC = not OA * OB."""
    a, b, c = O
    return ((1 - b) * c, a * (1 - c), (1 - a) * b)


def matrix_from_f(fmap):
    """Column-stochastic deterministic environment P(I|O)."""
    M = [[0] * 8 for _ in range(8)]
    for o in range(8):
        M[idx3(fmap[o])][o] = 1
    return M


def decode_f_matrix(M):
    fmap = []
    for o in range(8):
        col = [i for i in range(8) if M[i][o] != 0]
        if len(col) != 1 or M[col[0]][o] != 1:
            raise ValueError("not a deterministic column-stochastic environment")
        fmap.append(bits3(col[0]))
    return tuple(fmap)


def game_target(O):
    """Example 4 (arXiv:1507.01714v2) guess vector for input tuple O=(A,B,C).

    maj(A,B,C)=0: (X,Y,Z)=(C,A,B).
    maj(A,B,C)=1: (X,Y,Z)=(not B, not C, not A).
    """
    a, b, c = O
    if a + b + c <= 1:
        return (c, a, b)
    return (1 - b, 1 - c, 1 - a)


def causal_game_functional(M):
    """L(E) = (1/8) sum_O E[I=game_target(O), O].

    This is the success probability of the fixed local strategy: each party
    forwards its input to the environment (O=input) and guesses the received
    environment value (output=I).
    """
    total = 0
    for o in range(8):
        target = game_target(bits3(o))
        total += M[idx3(target)][o]
    return Fraction(total, 8)


def local_functions_1bit():
    """All four functions {0,1}->{0,1}, as arrays."""
    return [[(k >> x) & 1 for x in range(2)] for k in range(4)]


def is_logically_consistent_deterministic(fmap, local_funcs):
    """For deterministic environment f, check sum_I 1[f(h(I))=I] == 1
    for all triples h=(h_A,h_B,h_C) of local deterministic operations
    mapping I_i -> O_i.
    """
    for hs in product(local_funcs, repeat=3):
        n_fixed = 0
        for I_idx in range(8):
            I = bits3(I_idx)
            O = (hs[0][I[0]], hs[1][I[1]], hs[2][I[2]])
            if fmap[idx3(O)] == I:
                n_fixed += 1
        if n_fixed != 1:
            return False
    return True


def enumerate_total_order_deterministic_envs():
    """Deterministic environments consistent with one of the 6 total orders.

    For order p0 < p1 < p2, I_{p0} is constant, I_{p1} depends only on O_{p0},
    and I_{p2} depends only on O_{p0},O_{p1}.
    """
    all_f = set()
    per_order_counts = {}
    for perm in permutations(range(3)):
        p0, p1, p2 = perm
        before = len(all_f)
        for c0 in range(2):
            for truth1 in range(4):
                for truth2 in range(16):
                    fmap = []
                    for o in range(8):
                        O = bits3(o)
                        bit = [0, 0, 0]
                        bit[p0] = c0
                        bit[p1] = (truth1 >> O[p0]) & 1
                        sel = (O[p0] << 1) | O[p1]
                        bit[p2] = (truth2 >> sel) & 1
                        fmap.append(tuple(bit))
                    all_f.add(tuple(fmap))
        per_order_counts["".join(map(str, perm))] = len(all_f) - before
    # union count is deduplicated; per_order_counts records unique new entries
    return sorted(all_f), per_order_counts


def bw_det1_analysis():
    M = E_DET1_MATRIX
    col_sums = [sum(M[i][o] for i in range(8)) for o in range(8)]
    entries_binary = all(M[i][o] in (0, 1) for i in range(8) for o in range(8))

    fmap = decode_f_matrix(M)
    eq98_match = all(
        fmap[o] == f98(bits3(o)) for o in range(8)
    )

    local_funcs = local_functions_1bit()
    logical_consistent = is_logically_consistent_deterministic(fmap, local_funcs)
    # Also verify the same total-probability condition directly from M.
    direct_total_prob_all_one = True
    for hs in product(local_funcs, repeat=3):
        s = 0
        for I_idx in range(8):
            I = bits3(I_idx)
            O = (hs[0][I[0]], hs[1][I[1]], hs[2][I[2]])
            s += M[idx3(I)][idx3(O)]
        if s != 1:
            direct_total_prob_all_one = False
            break

    L_Edet1 = causal_game_functional(M)

    order_envs, per_order_new = enumerate_total_order_deterministic_envs()
    max_order_L = None
    distribution = {}
    all_order_consistent = True
    for f in order_envs:
        if not is_logically_consistent_deterministic(f, local_funcs):
            all_order_consistent = False
        Mf = matrix_from_f(f)
        L = causal_game_functional(Mf)
        if max_order_L is None or L > max_order_L:
            max_order_L = L
        distribution[str(L)] = distribution.get(str(L), 0) + 1

    order_set_contains_Edet1 = any(
        all(tuple(f[o]) == fmap[o] for o in range(8)) for f in order_envs
    )

    return {
        "name": "bw_edet1_classical_process",
        "source": "Baumeler-Wolf arXiv:1507.01714v2, Eq. (97) and Eq. (98), Sec. IV.1; Example 4 / Sec. V",
        "matrix_column_sums": col_sums,
        "matrix_entries_binary": entries_binary,
        "f_map": [list(v) for v in fmap],
        "eq98_match": eq98_match,
        "logically_consistent_all_local_ops": logical_consistent,
        "direct_total_probability_all_ones": direct_total_prob_all_one,
        "game_functional_Edet1": fs(L_Edet1),
        "num_total_order_deterministic_envs": len(order_envs),
        "per_order_new_counts": per_order_new,
        "all_total_order_envs_logically_consistent": all_order_consistent,
        "max_game_functional_on_total_order_envs": fs(max_order_L),
        "game_value_distribution_on_total_order_envs": distribution,
        "order_set_contains_Edet1": order_set_contains_Edet1,
        "separator_gap": fs(L_Edet1 - max_order_L),
        "separator": "L(E)=1/8 sum_O E[game_target(O), O]",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build_results():
    parity = parity_analysis()
    mermin = mermin_analysis()
    toy = toy_fiber_analysis()
    bw = bw_det1_analysis()

    # Common schema checks: strict gap in the same direction for both modes.
    assert parity["num_global_sections"] == 0
    assert parity["separator_max_on_global_diracs"] < parity["separator_min_on_face_product"]
    assert mermin["num_global_sections"] == 0
    assert mermin["separator_max_on_global_diracs"] < mermin["separator_value_on_face_product"]
    assert toy["dirac_feasible_for_w_in"] is False
    assert toy["separator_valid_for_w_out"] is True
    assert bw["logically_consistent_all_local_ops"] is True
    assert bw["direct_total_probability_all_ones"] is True
    assert Fraction(bw["game_functional_Edet1"]) == 1
    assert Fraction(bw["max_game_functional_on_total_order_envs"]) == Fraction(5, 8)
    assert bw["order_set_contains_Edet1"] is False

    return {
        "framework": "realization-geometry common obstruction scheme",
        "parity_face_CTX": parity,
        "mermin_face_CTX": mermin,
        "toy_fiber_gap": toy,
        "bw_fiber_CNS": bw,
        "common_schema": {
            "form": "max_{x in X} ell(a_x) < min_{c in C} ell(c)",
            "parity": {
                "max": parity["separator_max_on_global_diracs"],
                "min": parity["separator_min_on_face_product"],
            },
            "mermin": {
                "max": mermin["separator_max_on_global_diracs"],
                "min": mermin["separator_value_on_face_product"],
            },
            "bw": {
                "max": bw["max_game_functional_on_total_order_envs"],
                "min": bw["game_functional_Edet1"],
            },
            "toy_infeasible": {
                "max": toy["max_y_times_aX"],
                "min": toy["y_times_w_out"],
            },
        },
    }


def main():
    results = build_results()
    out = HERE / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")
    print("parity: sections=", results["parity_face_CTX"]["num_global_sections"],
          "max=", results["parity_face_CTX"]["separator_max_on_global_diracs"],
          "face=", results["parity_face_CTX"]["separator_min_on_face_product"])
    print("mermin: sections=", results["mermin_face_CTX"]["num_global_sections"],
          "max=", results["mermin_face_CTX"]["separator_max_on_global_diracs"],
          "face=", results["mermin_face_CTX"]["separator_value_on_face_product"])
    print("bw: L(Edet1)=", results["bw_fiber_CNS"]["game_functional_Edet1"],
          "max_order=", results["bw_fiber_CNS"]["max_game_functional_on_total_order_envs"])


if __name__ == "__main__":
    main()
