"""Structural screening of all 256 elementary rules on the infinite line.

Two exact structural classes yield bounded-size or aggregate compressed
queries with proofs independent of empirical fitting:

1. **Shift-relation / bounded-front class.**  A rule has a map relation
   ``(a,p,s)`` if as local maps on the infinite line

       F^a(x)_0 = F^{a+p}(x)_s

   for all local configurations.  Translation invariance gives
   ``F^a = R_s F^{a+p}`` where ``(R_s y)_i = y_{i+s}``, hence
   ``F^{a+p} = R_{-s} F^a`` and, by induction,
   ``F^{a+q p+r} = R_{-q s} F^{a+r}`` for ``0 <= r < p``.
   Therefore every cell at any time is a fixed-radius local function of at
   most ``2*(a+p-1)+1`` initial cells at an explicitly shifted position.

2. **Window AND/OR class.**  Ten nonlinear rules have exact closed forms
   ``F^T_i`` as a conjunction or disjunction of literals over a window of
   radius T (contiguous, parity-stride-2, or alternating parity).  These are
   evaluated from SLP summaries without expanding the row.

All other rules are left as unresolved candidates.  No hardness claim is
inferred from failing to find a relation or from a rule's universality or
randomness; conditional hardness is a separate lane.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from .rules import (
    conjunction_disjunction_form,
    dependency_offsets,
    iterate_tables,
    local_map_is_affine,
    local_map_constant_value,
    table_algebraic_degree,
    table_anf_monomial_count,
)

DEFAULT_LOCAL_DEPTH = 6


def _table_value_on_positions(
    table: Sequence[int], t: int, positions: Sequence[int], values: Sequence[int]
) -> int:
    """Evaluate a local table at an assignment given on selected offsets."""
    mask = 0
    for pos, val in zip(positions, values):
        if val:
            mask |= 1 << (pos + t)
    return table[mask]


def _verify_map_equality(
    tab_a: Sequence[int],
    a: int,
    tab_b: Sequence[int],
    b: int,
    s: int,
    deps_a: Sequence[int],
    deps_b: Sequence[int],
) -> bool:
    """Exact check of ``F^a(x)_0 == F^b(x)_s`` as local maps.

    Dependency sets are exact; if they do not coincide after shifting by s
    the maps cannot be equal.  Otherwise equality is checked on all
    assignments of the common dependency variables (the local function is
    constant off its dependency set, so this is exhaustive).
    """
    if {d + s for d in deps_b} != set(deps_a):
        return False
    if not deps_a:
        # Both maps are constant on their windows; value is table[0].
        return tab_a[0] == tab_b[0]
    positions = sorted(deps_a)
    m = len(positions)
    shifted_positions = [p - s for p in positions]
    for bits in range(1 << m):
        vals = [(bits >> i) & 1 for i in range(m)]
        if _table_value_on_positions(tab_a, a, positions, vals) != _table_value_on_positions(
            tab_b, b, shifted_positions, vals
        ):
            return False
    return True


def find_shift_relations(
    max_total: int = DEFAULT_LOCAL_DEPTH,
) -> Dict[int, Dict[str, object]]:
    """Find exact relations ``F^a(x)_0 = F^{a+p}(x)_s`` with ``a+p <= max_total``.

    Returns a mapping ``rule -> relation record`` containing all verified
    relations with ``a+p <= max_total`` plus a canonical minimal relation.
    Rules with no relation in the bounded search are omitted.
    """
    if max_total < 2:
        raise ValueError("max_total must be at least 2")
    out: Dict[int, Dict[str, object]] = {}
    for rule in range(256):
        tabs = iterate_tables(rule, max_total)
        deps = {t: dependency_offsets(tabs[t], t) for t in range(1, max_total + 1)}
        found: List[Tuple[int, int, int]] = []
        for a in range(1, max_total):
            for p in range(1, max_total - a + 1):
                b = a + p
                da = deps[a]
                db = deps[b]
                if len(da) != len(db):
                    continue
                if not da:
                    if tabs[a][0] == tabs[b][0]:
                        # Any shift works for constant maps; canonicalise s=0.
                        found.append((a, p, 0))
                    continue
                span_a = da[-1] - da[0]
                span_b = db[-1] - db[0]
                if span_a != span_b:
                    continue
                s = da[0] - db[0]
                if not all((d + s) in set(da) for d in db):
                    continue
                if _verify_map_equality(tabs[a], a, tabs[b], b, s, da, db):
                    found.append((a, p, s))
        if found:
            # Prefer smallest total power, then smallest preperiod a, then p,
            # then smallest |s|, then deterministic sign.
            minimal = sorted(found, key=lambda r: (r[0] + r[1], r[0], r[1], abs(r[2]), r[2]))[0]
            out[rule] = {
                "relations": sorted(found),
                "minimal": {
                    "a": minimal[0],
                    "p": minimal[1],
                    "s": minimal[2],
                    "total_power": minimal[0] + minimal[1],
                },
            }
    return out


# ---------------------------------------------------------------------------
# Window AND/OR normal forms
# ---------------------------------------------------------------------------

WINDOW_KINDS = (
    "centered_and_all",
    "centered_or_all",
    "left_and_all",
    "left_or_all",
    "right_and_all",
    "right_or_all",
    "centered_parity2_and",
    "centered_parity2_or",
    "centered_alternating_and",
    "centered_alternating_or",
)

_WINDOW_KIND_INFO = {
    "centered_and_all": ("and", "centered_all", "constant"),
    "centered_or_all": ("or", "centered_all", "constant"),
    "left_and_all": ("and", "left_interval", "constant"),
    "left_or_all": ("or", "left_interval", "constant"),
    "right_and_all": ("and", "right_interval", "constant"),
    "right_or_all": ("or", "right_interval", "constant"),
    "centered_parity2_and": ("and", "centered_stride2", "constant"),
    "centered_parity2_or": ("or", "centered_stride2", "constant"),
    "centered_alternating_and": ("and", "centered_all", "alternating"),
    "centered_alternating_or": ("or", "centered_all", "alternating"),
}


def _window_offsets(kind: str, t: int) -> Tuple[int, ...]:
    if kind in (
        "centered_and_all",
        "centered_or_all",
        "centered_alternating_and",
        "centered_alternating_or",
    ):
        return tuple(range(-t, t + 1))
    if kind in ("left_and_all", "left_or_all"):
        return tuple(range(-t, 1))
    if kind in ("right_and_all", "right_or_all"):
        return tuple(range(0, t + 1))
    if kind in ("centered_parity2_and", "centered_parity2_or"):
        return tuple(range(-t, t + 1, 2))
    raise ValueError(f"unknown window kind {kind}")


def _window_required_value(kind: str, t: int, d: int) -> int:
    """Required value of x_{i+d} in the unique defining assignment."""
    if kind in (
        "centered_and_all",
        "left_and_all",
        "right_and_all",
        "centered_parity2_and",
    ):
        return 1
    if kind in (
        "centered_or_all",
        "left_or_all",
        "right_or_all",
        "centered_parity2_or",
    ):
        return 0
    if kind == "centered_alternating_and":
        return 1 if ((d - t) % 2 == 0) else 0
    if kind == "centered_alternating_or":
        return 0 if ((d - t) % 2 == 0) else 1
    raise ValueError(f"unknown window kind {kind}")


def _window_table(kind: str, t: int) -> List[int]:
    """Build the truth table predicted by a window normal form."""
    offsets = _window_offsets(kind, t)
    n = 2 * t + 1
    is_and = _WINDOW_KIND_INFO[kind][0] == "and"
    vals = [0] * (1 << n)
    for mask in range(1 << n):
        holds = True
        for d in offsets:
            bit = (mask >> (d + t)) & 1
            if bit != _window_required_value(kind, t, d):
                holds = False
                break
        vals[mask] = int(holds) if is_and else int(not holds)
    return vals


def derive_window_spec(
    rule: int, max_t: int = DEFAULT_LOCAL_DEPTH
) -> Optional[str]:
    """Return the window-normal-form kind matching F^1..F^max_t, or None."""
    tabs = iterate_tables(rule, max_t)
    for kind in WINDOW_KINDS:
        ok = True
        for t in range(1, max_t + 1):
            if _window_table(kind, t) != tabs[t]:
                ok = False
                break
        if ok:
            return kind
    return None


def window_spec_details(kind: str) -> Dict[str, str]:
    connective, support, polarity = _WINDOW_KIND_INFO[kind]
    return {"kind": kind, "connective": connective, "support": support, "polarity": polarity}


def window_formula_text(kind: str) -> str:
    """Human-readable exact formula for a window normal form."""
    formulas = {
        "centered_and_all": "F^T_i = AND_{d=-T..T} x_{i+d}",
        "centered_or_all": "F^T_i = OR_{d=-T..T} x_{i+d}",
        "left_and_all": "F^T_i = AND_{d=-T..0} x_{i+d}",
        "left_or_all": "F^T_i = OR_{d=-T..0} x_{i+d}",
        "right_and_all": "F^T_i = AND_{d=0..T} x_{i+d}",
        "right_or_all": "F^T_i = OR_{d=0..T} x_{i+d}",
        "centered_parity2_and": "F^T_i = AND_{d=-T,-T+2,...,T} x_{i+d}",
        "centered_parity2_or": "F^T_i = OR_{d=-T,-T+2,...,T} x_{i+d}",
        "centered_alternating_and": (
            "F^T_i = AND_{d=-T..T} (x_{i+d} == 1 iff d==T mod 2)"
        ),
        "centered_alternating_or": (
            "F^T_i = OR of literals; F^T_i = 0 iff "
            "x_{i+d} == (0 iff d==T mod 2) for all d=-T..T"
        ),
    }
    return formulas[kind]


# ---------------------------------------------------------------------------
# Per-rule structural record
# ---------------------------------------------------------------------------


def rule_structure_record(rule: int, relation: Optional[Dict[str, object]] = None) -> Dict[str, object]:
    """Exact local structural summary for one rule at bounded depth 6."""
    tabs = iterate_tables(rule, DEFAULT_LOCAL_DEPTH)
    deps = {t: dependency_offsets(tabs[t], t) for t in range(1, DEFAULT_LOCAL_DEPTH + 1)}
    degrees = {
        t: table_algebraic_degree(tabs[t], t) for t in range(1, DEFAULT_LOCAL_DEPTH + 1)
    }
    anf_counts = {
        t: table_anf_monomial_count(tabs[t], t) for t in range(1, DEFAULT_LOCAL_DEPTH + 1)
    }
    const_vals = {
        t: local_map_constant_value(tabs[t]) for t in range(1, DEFAULT_LOCAL_DEPTH + 1)
    }
    affine_flags = {
        t: local_map_is_affine(tabs[t], t) for t in range(1, DEFAULT_LOCAL_DEPTH + 1)
    }
    and_or_forms = {
        t: conjunction_disjunction_form(tabs[t], t)
        for t in range(1, DEFAULT_LOCAL_DEPTH + 1)
    }
    first_const = next((t for t in range(1, DEFAULT_LOCAL_DEPTH + 1) if const_vals[t] is not None), None)
    first_affine = next((t for t in range(1, DEFAULT_LOCAL_DEPTH + 1) if affine_flags[t]), None)
    out: Dict[str, object] = {
        "rule": rule,
        "dependency_offsets_t1_to_t6": {str(t): list(deps[t]) for t in range(1, 7)},
        "dependency_sizes_t1_to_t6": [len(deps[t]) for t in range(1, 7)],
        "algebraic_degrees_t1_to_t6": [degrees[t] for t in range(1, 7)],
        "anf_monomial_counts_t1_to_t6": [anf_counts[t] for t in range(1, 7)],
        "local_map_constant_value_t": (
            {str(t): const_vals[t] for t in range(1, 7) if const_vals[t] is not None}
        ),
        "first_local_constant_t": first_const,
        "first_local_affine_t": first_affine,
        "local_affine_t1_to_t6": [bool(affine_flags[t]) for t in range(1, 7)],
        "and_or_form_t": [None if and_or_forms[t] is None else and_or_forms[t][0] for t in range(1, 7)],
    }
    if relation is not None:
        out["shift_relation"] = relation
    return out


def classify_cheap_classes(
    relations: Dict[int, Dict[str, object]], window_specs: Dict[int, str]
) -> Dict[str, object]:
    """Partition rules into exact cheap-query classes and unresolved rules."""
    from .rules import is_affine

    affine_rules = [r for r in range(256) if is_affine(r)]
    relation_rules = sorted(relations)
    window_rules = sorted(window_specs)
    relation_nonlinear = [r for r in relation_rules if not is_affine(r)]
    window_nonlinear = [r for r in window_rules if not is_affine(r)]
    cheap_nonlinear = sorted(set(relation_nonlinear) | set(window_nonlinear))
    unresolved = [
        r for r in range(256)
        if (not is_affine(r)) and r not in set(cheap_nonlinear)
    ]
    overlap = sorted(set(relation_rules) & set(window_rules))
    return {
        "affine_rules": affine_rules,
        "affine_count": len(affine_rules),
        "relation_rules": relation_rules,
        "relation_count": len(relation_rules),
        "relation_nonlinear_rules": relation_nonlinear,
        "relation_nonlinear_count": len(relation_nonlinear),
        "window_rules": window_rules,
        "window_count": len(window_rules),
        "window_nonlinear_rules": window_nonlinear,
        "cheap_nonlinear_rules": cheap_nonlinear,
        "cheap_nonlinear_count": len(cheap_nonlinear),
        "unresolved_nonlinear_rules": unresolved,
        "unresolved_nonlinear_count": len(unresolved),
        "relation_window_overlap": overlap,
    }


__all__ = [
    "DEFAULT_LOCAL_DEPTH",
    "WINDOW_KINDS",
    "find_shift_relations",
    "derive_window_spec",
    "window_spec_details",
    "window_formula_text",
    "rule_structure_record",
    "classify_cheap_classes",
]
