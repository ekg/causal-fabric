"""Exact small tables and witnesses for compressed spacetime prediction theory.

All returned values are exact integers / booleans / tuples; no sampling or
floating point is used.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import core as c


def rule_classification_table() -> Dict[str, Any]:
    return c.classify_rules()


TRIVIAL_FORMULAS: Dict[int, Dict[str, str]] = {
    0: {"local": "0", "cell": "0 for T>=1; w0[i] at T=0", "queries": "0 (T>=1)"},
    255: {"local": "1", "cell": "1 for T>=1; w0[i] at T=0", "queries": "0 (T>=1)"},
    204: {"local": "c", "cell": "w0[i]", "queries": "1"},
    51: {"local": "not c", "cell": "w0[i] xor (T mod 2)", "queries": "1"},
    240: {"local": "l", "cell": "w0[i-T]", "queries": "1 (0 if outside row)"},
    15: {"local": "not l", "cell": "w0[i-T] xor (T mod 2)", "queries": "1"},
    170: {"local": "h", "cell": "w0[i+T]", "queries": "1 (0 if outside row)"},
    85: {"local": "not h", "cell": "w0[i+T] xor (T mod 2)", "queries": "1"},
}


def trivial_rule_table() -> Dict[str, Any]:
    rows = []
    for r in c.TRIVIAL_RULES:
        rows.append({
            "rule": r,
            "dependence": c.variable_dependence(r),
            "negated": bool(c.local_rule(r, 0, 0, 0)),
            **TRIVIAL_FORMULAS[r],
        })
    return {"rules": list(c.TRIVIAL_RULES), "rows": rows}


AND_OR_FORMULAS: Dict[int, Dict[str, str]] = {
    128: {
        "local": "l AND c AND h",
        "cone": "AND over interval [i-T, i+T]",
        "zero_padding": "0 unless interval is entirely inside [0,N-1]",
        "blackbox_queries": "2T+1 if interval inside row, else 0",
    },
    254: {
        "local": "l OR c OR h",
        "cone": "OR over interval [i-T, i+T]",
        "zero_padding": "clamp interval to row; empty -> 0",
        "blackbox_queries": "number of row cells in interval",
    },
    192: {
        "local": "l AND c",
        "cone": "AND over interval [i-T, i]",
        "zero_padding": "0 unless interval is entirely inside [0,N-1]",
        "blackbox_queries": "T+1 if interval inside row, else 0",
    },
    252: {
        "local": "l OR c",
        "cone": "OR over interval [i-T, i]",
        "zero_padding": "clamp interval to row; empty -> 0",
        "blackbox_queries": "number of row cells in interval",
    },
    136: {
        "local": "c AND h",
        "cone": "AND over interval [i, i+T]",
        "zero_padding": "0 unless interval is entirely inside [0,N-1]",
        "blackbox_queries": "T+1 if interval inside row, else 0",
    },
    238: {
        "local": "c OR h",
        "cone": "OR over interval [i, i+T]",
        "zero_padding": "clamp interval to row; empty -> 0",
        "blackbox_queries": "number of row cells in interval",
    },
    160: {
        "local": "l AND h",
        "cone": "AND over progression i-T+2s, s=0..T (parity (i+T) mod 2)",
        "zero_padding": "0 unless both endpoints i-T,i+T lie in row",
        "blackbox_queries": "T+1 if progression inside row, else 0",
    },
    250: {
        "local": "l OR h",
        "cone": "OR over progression i-T+2s, s=0..T (parity (i+T) mod 2)",
        "zero_padding": "clamp progression to row; empty -> 0",
        "blackbox_queries": "number of progression cells in row",
    },
}


def and_or_rule_table() -> Dict[str, Any]:
    rows = [{"rule": r, **AND_OR_FORMULAS[r]} for r in c.AND_OR_RULES]
    return {"rules": list(c.AND_OR_RULES), "rows": rows}


def nilpotent_two_table() -> Dict[str, Any]:
    rows = []
    for r in c.NILPOTENT_TWO_RULES:
        const_val = c.NILPOTENT_TWO_VALUES[r]
        rows.append({
            "rule": r,
            "local_rule": (
                "0" if r == 0 else "1" if r == 255 else
                "not l and c and h" if r == 8 else
                "l and c and not h" if r == 64 else
                "not (l and not c and not h)" if r == 239 else
                "not (not l and not c and h)"
            ),
            "eventual_constant": const_val,
            "first_constant_time": 1 if r in (0, 255) else 2,
            "T_equals_1_queries": 0 if r in (0, 255) else 3,
        })
    return {"rules": list(c.NILPOTENT_TWO_RULES), "rows": rows}


def affine_rule_table() -> Dict[str, Any]:
    rows = []
    literal_or_constant = set(c.TRIVIAL_RULES)
    for r in c.AFFINE_RULES:
        lin = c.linear_part_of_affine(r)
        const = c.affine_constant_bit(r)
        lam = c.local_rule(lin, 1, 1, 1)
        if const == 0:
            offset = "0"
        elif lam == 0:
            offset = "0 at T=0, 1 for T>=1"
        else:
            offset = "T mod 2"
        if r in literal_or_constant:
            cls = "constant_or_literal"
        else:
            cls = "affine_nonmonomial"
        rows.append({
            "rule": r,
            "linear_part": lin,
            "linear_terms": list(c.LINEAR_TERMS[lin]),
            "constant_bit": const,
            "lambda": lam,
            "offset_c_T": offset,
            "class": cls,
        })
    return {"rules": list(c.AFFINE_RULES), "rows": rows}


def linear_rule_sample_table(T_values: Sequence[int] = (0, 1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 127, 255)) -> Dict[str, Any]:
    rows = []
    for r in c.LINEAR_RULES:
        terms = c.LINEAR_TERMS[r]
        samples = []
        for T in T_values:
            poly = c.power_polynomial(r, T)
            size = len(poly)
            formula = c.support_size_closed_form(r, T)
            samples.append({
                "T": T,
                "popcount_T": T.bit_count(),
                "support_size": size,
                "closed_form": formula,
                "closed_form_matches": None if formula is None else formula == size,
            })
        rows.append({"rule": r, "terms": list(terms), "samples": samples})
    return {"T_values": list(T_values), "rows": rows}


def rule150_block_table(k_max: int = 12) -> Dict[str, Any]:
    rows = []
    for k in range(0, k_max + 1):
        T = (1 << k) - 1
        poly = c.power_polynomial(150, T)
        formula = (4 * (1 << k) - (1 if k % 2 == 0 else -1)) // 3
        rows.append({
            "k": k,
            "T": T,
            "support_size": len(poly),
            "formula": formula,
            "matches": len(poly) == formula,
            "algebraic_degree": 1,
        })
    return {"k_max": k_max, "rows": rows}


def rule150_power_of_two_table(k_max: int = 10) -> Dict[str, Any]:
    rows = []
    for k in range(0, k_max + 1):
        T = 1 << k
        poly = c.power_polynomial(150, T)
        rows.append({
            "k": k,
            "T": T,
            "support_size": len(poly),
            "expected_three_terms": 3,
            "matches": len(poly) == 3,
        })
    return {"k_max": k_max, "rows": rows}


def query_complexity_table(T_values: Sequence[int] = (1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 127, 128, 255)) -> Dict[str, Any]:
    """Affine black-box query complexity = number of support cells in cone.

    Wide-row convention: N = 2*T+1 and queried cell i = T; every nonzero
    coefficient offset maps to a distinct row cell, so the query count equals
    the full polynomial support size.
    """
    rows = []
    for r in c.AFFINE_RULES:
        lin = c.linear_part_of_affine(r)
        terms = c.LINEAR_TERMS[lin]
        if not terms:
            samples = [{"T": T, "queries": 0, "support_formula": None} for T in T_values]
        else:
            samples = []
            for T in T_values:
                poly = c.power_polynomial(lin, T)
                # cone is [i-T, i+T] with N=2T+1, i=T, so all support offsets
                # in [minD*T, maxD*T] subset [-T,T] are inside the row.
                samples.append({
                    "T": T,
                    "queries": len(poly),
                    "support_formula": c.support_size_closed_form(lin, T),
                })
        rows.append({"rule": r, "linear_part": lin, "terms": list(terms), "samples": samples})
    return {"T_values": list(T_values), "rows": rows}


DEGREE_PROBE_RULES: Tuple[int, ...] = (30, 110, 128, 150, 160, 192, 232)


def degree_sequence_table(t_max: int = 6) -> Dict[str, Any]:
    """Exact algebraic degree sequences of w_T[0] for probe rules."""
    rows = []
    for r in DEGREE_PROBE_RULES:
        seq = []
        for T in range(0, t_max + 1):
            info = c.cell_truth_table_analysis(r, T)
            seq.append({
                "T": T,
                "degree": info["degree"],
                "relevant_variable_count": info["relevant_variable_count"],
                "constant_value": info["constant_value"],
                "anf_monomial_count": info["anf_monomial_count"],
            })
        rows.append({"rule": r, "affine": c.is_affine(r), "degree_sequence": seq})
    return {"t_max": t_max, "rows": rows}


def slp_fixture_table() -> Dict[str, Any]:
    """Small grammar fixtures used for range-query and bound certificates."""
    fixtures = []
    for g in (1, 2, 4, 6, 8, 10):
        slp = c.doubling_slp(1, g)
        stats = c.slp_stats(slp)
        N = stats["length"][slp.root]
        fixtures.append({
            "name": f"doubling_1_g{g}",
            "g": slp.g,
            "N": N,
            "bound_2_pow_g_minus_1": 1 << (g - 1),
            "tight": N == (1 << (g - 1)),
            "max_depth": max(stats["depth"]),
        })
    for g in (4, 6, 8):
        slp = c.alternating_doubling_slp(g, (0, 1))
        stats = c.slp_stats(slp)
        fixtures.append({
            "name": f"alternating_doubling_g{g}",
            "g": slp.g,
            "N": stats["length"][slp.root],
            "bound_2_pow_g_minus_1": 1 << (slp.g - 1),
            "tight": stats["length"][slp.root] == (1 << (slp.g - 1)),
            "max_depth": max(stats["depth"]),
        })
    for g in (4, 6, 8):
        slp = c.fibonacci_slp(g)
        stats = c.slp_stats(slp)
        fixtures.append({
            "name": f"fibonacci_g{g}",
            "g": slp.g,
            "N": stats["length"][slp.root],
            "bound_2_pow_g_minus_1": 1 << (slp.g - 1),
            "tight": stats["length"][slp.root] == (1 << (slp.g - 1)),
            "max_depth": max(stats["depth"]),
        })
    return {"fixtures": fixtures}


def boundary_witness_table() -> Dict[str, Any]:
    """Exact witnesses that the boundary model changes cell predictions."""
    rows = []
    # Rule 170 (f=h): zero-padded line w1[i]=w0[i+1]; ring w1[i]=w0[(i+1) mod N].
    word = [1, 0, 0]
    N = len(word)
    line_val, _ = c.simulate_cell_cone(170, 1, 2, lambda p: c.word_get_bit(word, p))
    ring_val = word[(2 + 1) % N]
    rows.append({
        "rule": 170,
        "word": word,
        "N": N,
        "T": 1,
        "i": 2,
        "line_zero_padded": line_val,
        "ring_mod_N": ring_val,
        "differ": line_val != ring_val,
    })
    # Rule 90 on N=2: left and right neighbor both alias the other cell on the ring.
    word2 = [1, 0]
    N2 = len(word2)
    line2, _ = c.simulate_cell_cone(90, 1, 1, lambda p: c.word_get_bit(word2, p))
    ring2 = word2[(1 - 1) % N2] ^ word2[(1 + 1) % N2]
    rows.append({
        "rule": 90,
        "word": word2,
        "N": N2,
        "T": 1,
        "i": 1,
        "line_zero_padded": line2,
        "ring_mod_N": ring2,
        "differ": line2 != ring2,
    })
    return {"rows": rows}
