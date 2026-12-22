"""Exact factor-graph / tensor-contraction DAGs for CA spacetime regions.

Each local rule is a 0/1 factor ``f_r(l,c,r,y) = [y = rule_bit(r,l,c,r)]`` on
four named Boolean variables.  Equality/copy factors connect endpoint traces
to cell variables.  A rectangle or ring network is a product of such factors
over shared variables; the associated tensor is the 0/1 indicator of the
deterministic relation on the selected external variables.

Operations without full expansion:
  * ``membership(net, assignment)`` checks the local factors directly;
  * ``bucket_eliminate(net, eliminate_vars, observed)`` contracts exact
    integer marginals with a declared deterministic min-cost elimination
    order, recording table entries, multiplications and additions;
  * ``expand_external_tensor(net, external_vars)`` materializes dense 0/1
    entries for small verification cases;
  * ``series_compose`` / ``parallel_compose`` combine networks by sharing
    variables and recording the interface-wire cost separately.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import ca


def ceil_log2(n: int) -> int:
    if n <= 0:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class Factor:
    op: str  # "rule" or "eq"
    scope: Tuple[str, ...]
    rule: int = 0


@dataclass
class TensorNetwork:
    rule: int
    kind: str
    width: int
    horizon: int
    variables: List[str]
    factors: List[Factor]
    input_ports: Dict[str, str]
    output_ports: Dict[str, str]
    metadata: Dict[str, object] = field(default_factory=dict)

    def all_variables(self) -> List[str]:
        return list(self.variables)

    def external_variables(self) -> List[str]:
        return list(self.input_ports.values()) + list(self.output_ports.values())

    # -- serialized program size ---------------------------------------
    def program_metrics(self) -> Dict[str, int]:
        n_vars = len(self.variables)
        var_ref = max(1, ceil_log2(max(1, n_vars)))
        rules = sorted({f.rule for f in self.factors if f.op == "rule"})
        rule_idx = max(1, ceil_log2(max(1, len(rules))))
        factor_bits = 0
        for f in self.factors:
            factor_bits += 3  # opcode
            if f.op == "rule":
                factor_bits += rule_idx
            factor_bits += len(f.scope) * var_ref
        rule_library_bits = 16 * len(rules)
        n_ports = len(self.input_ports) + len(self.output_ports)
        port_bits = n_ports * (1 + var_ref)
        ext_vars = set(self.external_variables())
        n_internal = len(set(self.variables) - ext_vars)
        interface = int(self.metadata.get("composition_interface_bits", 0))
        return {
            "variable_count": n_vars,
            "factor_count": len(self.factors),
            "internal_variable_count": n_internal,
            "distinct_rules": len(rules),
            "factor_program_bits": factor_bits,
            "rule_library_bits": rule_library_bits,
            "external_port_table_bits": port_bits,
            "total_program_bits": factor_bits + rule_library_bits + port_bits,
            "total_with_interface_bits": factor_bits + rule_library_bits + port_bits + interface,
            "dense_external_entries": 1 << len(ext_vars),
            "dense_external_bits": 1 << len(ext_vars),
            "dense_all_variable_entries": 1 << n_vars,
            "dense_all_variable_bits": 1 << n_vars,
            "composition_interface_bits": interface,
        }


# ---------------------------------------------------------------------------
# Network builders
# ---------------------------------------------------------------------------


def _factor_value(f: Factor, assignment: Dict[str, int]) -> int:
    if f.op == "rule":
        l, c, r, y = (assignment[v] for v in f.scope)
        return 1 if ca.rule_bit(f.rule, l, c, r) == y else 0
    if f.op == "eq":
        a, b = (assignment[v] for v in f.scope)
        return 1 if a == b else 0
    raise ValueError(f.op)


def build_open_rectangle_network(
    rule: int, w: int, h: int, rules_by_cell: Optional[Sequence[int]] = None
) -> TensorNetwork:
    if rules_by_cell is None:
        rules_by_cell = [rule] * w
    if len(rules_by_cell) != w:
        raise ValueError("rules_by_cell width mismatch")
    variables: List[str] = []
    input_ports: Dict[str, str] = {}
    output_ports: Dict[str, str] = {}
    for i in range(w):
        name = f"I_{i}"
        variables.append(name)
        input_ports[name] = name
    for t in range(h):
        for p in ("L", "R"):
            name = f"{p}_{t}"
            variables.append(name)
            input_ports[name] = name
    for i in range(w):
        name = f"F_{i}"
        variables.append(name)
        output_ports[name] = name
    for t in range(h):
        for p in ("LT", "RT"):
            name = f"{p}_{t}"
            variables.append(name)
            output_ports[name] = name
    internal: List[str] = []
    for t in range(1, h):
        for i in range(w):
            name = f"X_{t}_{i}"
            internal.append(name)
            variables.append(name)

    def state(t: int, i: int) -> str:
        if t == 0:
            return f"I_{i}"
        if t == h:
            return f"F_{i}"
        return f"X_{t}_{i}"

    factors: List[Factor] = []
    for t in range(h):
        for i in range(w):
            l = f"L_{t}" if i == 0 else state(t, i - 1)
            c = state(t, i)
            r = f"R_{t}" if i == w - 1 else state(t, i + 1)
            y = state(t + 1, i)
            factors.append(Factor("rule", (l, c, r, y), rule=int(rules_by_cell[i])))
    for t in range(h):
        if t == 0:
            factors.append(Factor("eq", (f"LT_{t}", state(0, 0))))
            factors.append(Factor("eq", (f"RT_{t}", state(0, w - 1))))
        else:
            factors.append(Factor("eq", (f"LT_{t}", state(t, 0))))
            factors.append(Factor("eq", (f"RT_{t}", state(t, w - 1))))
    return TensorNetwork(
        rule=rule,
        kind="open_rectangle",
        width=w,
        horizon=h,
        variables=variables,
        factors=factors,
        input_ports=input_ports,
        output_ports=output_ports,
        metadata={"rules_by_cell": list(rules_by_cell)},
    )


def build_ring_spacetime_network(rule: int, n: int, h: int) -> TensorNetwork:
    variables = [f"X_{t}_{i}" for t in range(h + 1) for i in range(n)]
    factors: List[Factor] = []
    for t in range(h):
        for i in range(n):
            l = f"X_{t}_{(i - 1) % n}"
            c = f"X_{t}_{i}"
            r = f"X_{t}_{(i + 1) % n}"
            y = f"X_{t + 1}_{i}"
            factors.append(Factor("rule", (l, c, r, y), rule=rule))
    # Treat the initial row as inputs and final row as outputs; middle rows are
    # part of the spacetime tensor but exposed as variables for queries.
    input_ports = {f"I_{i}": f"X_0_{i}" for i in range(n)}
    output_ports = {f"F_{i}": f"X_{h}_{i}" for i in range(n)}
    return TensorNetwork(
        rule=rule,
        kind="ring_spacetime",
        width=n,
        horizon=h,
        variables=variables,
        factors=factors,
        input_ports=input_ports,
        output_ports=output_ports,
        metadata={"expose_middle_rows": True},
    )


# ---------------------------------------------------------------------------
# Membership, dense expansion, variable elimination
# ---------------------------------------------------------------------------


def membership(net: TensorNetwork, assignment: Dict[str, int]) -> dict:
    checks = 0
    rules = 0
    for f in net.factors:
        missing = [v for v in f.scope if v not in assignment]
        if missing:
            raise ValueError(f"assignment missing {missing}")
        val = _factor_value(f, assignment)
        checks += 1
        if f.op == "rule":
            rules += 1
        if val == 0:
            return {"value": 0, "factor_checks": checks, "rule_checks": rules}
    return {"value": 1, "factor_checks": checks, "rule_checks": rules}


def expand_external_tensor(net: TensorNetwork) -> dict:
    """Materialize dense 0/1 indicators over external variables (small cases)."""
    ext = net.external_variables()
    entries = 1 << len(ext)
    arr = [0] * entries
    factor_checks = 0
    support = 0
    for value in range(entries):
        bits = ca.bits_of_int(value, len(ext))
        assignment = dict(zip(ext, bits))
        # Fill missing internal variables deterministically by enumerating them
        # only if needed; in our networks internal variables are pinned by the
        # rule factors from the external boundary values, so solve by brute
        # enumeration over internal variables when present.
        internal = [v for v in net.variables if v not in assignment]
        if not internal:
            val, cks = 1, 0
            for f in net.factors:
                cks += 1
                if _factor_value(f, assignment) == 0:
                    val = 0
                    break
            factor_checks += cks
            arr[value] = val
            support += val
        else:
            # Small fallback (only used for tiny open rectangles).
            if len(internal) > 10:
                raise ValueError("dense fallback internal variable count too large")
            good = 0
            for iv in range(1 << len(internal)):
                ibits = ca.bits_of_int(iv, len(internal))
                full = dict(assignment)
                full.update(zip(internal, ibits))
                ok = 1
                for f in net.factors:
                    factor_checks += 1
                    if _factor_value(f, full) == 0:
                        ok = 0
                        break
                if ok:
                    good += 1
            arr[value] = 1 if good else 0
            support += 1 if good else 0
    return {
        "external_variables": tuple(ext),
        "entries": entries,
        "support": support,
        "factor_checks": factor_checks,
        "array": arr,
    }


def _table_from_factor(f: Factor, observed: Dict[str, int]) -> Optional[Tuple[Tuple[str, ...], Dict[Tuple[int, ...], int]]]:
    scope = list(f.scope)
    fixed: Dict[str, int] = {}
    free: List[str] = []
    for v in scope:
        if v in observed:
            fixed[v] = observed[v]
        else:
            free.append(v)
    table: Dict[Tuple[int, ...], int] = {}
    if f.op == "rule":
        for vals in product((0, 1), repeat=len(scope)):
            full = dict(zip(scope, vals))
            full.update(fixed)
            if _factor_value(f, full):
                table[tuple(full[v] for v in free)] = 1
    elif f.op == "eq":
        for vals in product((0, 1), repeat=len(scope)):
            full = dict(zip(scope, vals))
            full.update(fixed)
            if _factor_value(f, full):
                table[tuple(full[v] for v in free)] = 1
    else:
        raise ValueError(f.op)
    if not free:
        scalar = table.get((), 0)
        return ((), {(): scalar}) if scalar else ((), {(): 0})
    return (tuple(free), table)


def bucket_eliminate(
    net: TensorNetwork,
    eliminate_vars: Optional[Sequence[str]] = None,
    observed: Optional[Dict[str, int]] = None,
) -> dict:
    """Exact variable elimination; if ``eliminate_vars`` is None, eliminate every
    variable not in ``observed``."""
    observed = dict(observed or {})
    for v, b in observed.items():
        if b not in (0, 1):
            raise ValueError("non-binary observation")
    remaining = [v for v in net.variables if v not in observed]
    if eliminate_vars is None:
        to_eliminate = list(remaining)
    else:
        to_eliminate = [v for v in eliminate_vars if v not in observed]
        if any(v not in net.variables for v in to_eliminate):
            raise ValueError("unknown variable in elimination order")
    factors: List[Tuple[Tuple[str, ...], Dict[Tuple[int, ...], int]]] = []
    for f in net.factors:
        t = _table_from_factor(f, observed)
        if t is not None:
            factors.append(t)
    stats = {
        "tables_created": 0,
        "entries_created": 0,
        "multiplications": 0,
        "additions": 0,
        "max_table_entries": max((len(t[1]) for t in factors), default=1),
        "elimination_order": [],
        "initial_factor_count": len(factors),
    }
    remaining_set = set(remaining)
    for var in to_eliminate:
        related = [i for i, (scope, _) in enumerate(factors) if var in scope]
        stats["elimination_order"].append(var)
        if not related:
            # Free unconstrained variable contributes a factor of 2.
            factors.append(((), {(): 2}))
            remaining_set.discard(var)
            continue
        chosen = [factors[i] for i in related]
        for i in reversed(related):
            factors.pop(i)
        union_scope: List[str] = []
        seen = set()
        for scope, _ in chosen:
            for v in scope:
                if v not in seen:
                    seen.add(v)
                    union_scope.append(v)
        out_scope = [v for v in union_scope if v != var]
        out_table: Dict[Tuple[int, ...], int] = {}
        # Enumerate assignments of out_scope and var.
        for vals in product((0, 1), repeat=len(out_scope) + 1):
            outer = dict(zip(out_scope, vals[:-1]))
            varval = vals[-1]
            outer[var] = varval
            acc = 1
            for scope, table in chosen:
                key = tuple(outer[v] for v in scope)
                acc *= table.get(key, 0)
                stats["multiplications"] += 1
                if acc == 0:
                    break
            out_key = tuple(outer[v] for v in out_scope)
            out_table[out_key] = out_table.get(out_key, 0) + acc
            stats["additions"] += 1
        # Keep zeros out of the sparse table to reduce memory, while counting
        # all entries created (including zeros) as exact work.
        sparse = {k: v for k, v in out_table.items() if v != 0}
        stats["tables_created"] += 1
        stats["entries_created"] += len(out_table)
        stats["max_table_entries"] = max(stats["max_table_entries"], len(out_table))
        factors.append((tuple(out_scope), sparse))
        remaining_set.discard(var)
    # Multiply remaining scalar/table factors; after eliminating everything not
    # observed, answer is the scalar value if all factors have empty scope.
    if any(scope for scope, _ in factors):
        raise ValueError("remaining variables not eliminated; pass all unobserved vars")
    scalar = 1
    for _, table in factors:
        scalar *= table.get((), 0)
    return {
        "value": scalar,
        "observed": observed,
        "eliminated": to_eliminate,
        **stats,
    }


def dense_all_variable_count(net: TensorNetwork, observed: Optional[Dict[str, int]] = None) -> dict:
    """Exact dense enumeration work over all free variables (baseline only)."""
    obs = dict(observed or {})
    free = [v for v in net.variables if v not in obs]
    entries = 1 << len(free)
    # Check factors for each assignment; this is the dense baseline work count.
    return {
        "free_variables": len(free),
        "assignments": entries,
        "factor_checks": entries * len(net.factors),
    }


def dense_enumerate_all(
    net: TensorNetwork, observed: Optional[Dict[str, int]] = None
) -> dict:
    """Materialize/enumerate every free-variable assignment (small cases)."""
    obs = dict(observed or {})
    free = [v for v in net.variables if v not in obs]
    assignments = 1 << len(free)
    total = 0
    checks = 0
    for value in range(assignments):
        bits = ca.bits_of_int(value, len(free))
        full = dict(obs)
        full.update(zip(free, bits))
        acc = 1
        for f in net.factors:
            checks += 1
            if _factor_value(f, full) == 0:
                acc = 0
                break
        total += acc
    return {
        "value": total,
        "free_variables": len(free),
        "assignments": assignments,
        "factor_checks": checks,
    }


def port_observed(net: TensorNetwork, port_values: Dict[str, int], kind: str = "input") -> Dict[str, int]:
    """Translate port-name observations (e.g. I_0) to variable names."""
    ports = net.input_ports if kind == "input" else net.output_ports
    out: Dict[str, int] = {}
    for name, val in port_values.items():
        out[ports[name]] = val
    return out


# ---------------------------------------------------------------------------
# Tensor-network composition (variable sharing + interface cost)
# ---------------------------------------------------------------------------


def _canonical_open_state(t: int, i: int, width: int, horizon: int) -> str:
    if t == 0:
        return f"I_{i}"
    if t == horizon:
        return f"F_{i}"
    return f"X_{t}_{i}"


def series_compose_rectangles(
    rule: int, w: int, h1: int, h2: int
) -> TensorNetwork:
    """Compose two open rectangles vertically by identifying A.F_i with B.I_i."""
    a = build_open_rectangle_network(rule, w, h1)
    b = build_open_rectangle_network(rule, w, h2)
    total_h = h1 + h2
    map_a: Dict[str, str] = {}
    for i in range(w):
        map_a[f"I_{i}"] = _canonical_open_state(0, i, w, total_h)
        map_a[f"F_{i}"] = _canonical_open_state(h1, i, w, total_h)
    for t in range(h1):
        map_a[f"L_{t}"] = f"L_{t}"
        map_a[f"R_{t}"] = f"R_{t}"
        map_a[f"LT_{t}"] = f"LT_{t}"
        map_a[f"RT_{t}"] = f"RT_{t}"
    for t in range(1, h1):
        for i in range(w):
            map_a[f"X_{t}_{i}"] = _canonical_open_state(t, i, w, total_h)
    map_b: Dict[str, str] = {}
    for i in range(w):
        map_b[f"I_{i}"] = _canonical_open_state(h1, i, w, total_h)
        map_b[f"F_{i}"] = f"F_{i}"
    for t in range(h2):
        map_b[f"L_{t}"] = f"L_{h1 + t}"
        map_b[f"R_{t}"] = f"R_{h1 + t}"
        map_b[f"LT_{t}"] = f"LT_{h1 + t}"
        map_b[f"RT_{t}"] = f"RT_{h1 + t}"
    for t in range(1, h2):
        for i in range(w):
            map_b[f"X_{t}_{i}"] = _canonical_open_state(h1 + t, i, w, total_h)
    factors: List[Factor] = []
    for net, mapping in ((a, map_a), (b, map_b)):
        for f in net.factors:
            scope = tuple(mapping[v] for v in f.scope)
            if f.op == "eq" and scope[0] == scope[1]:
                continue
            factors.append(Factor(f.op, scope, rule=f.rule))
    direct = build_open_rectangle_network(rule, w, total_h)
    variables = list(direct.variables)
    input_ports = dict(direct.input_ports)
    output_ports = dict(direct.output_ports)
    interface_bits = w * (1 + max(1, ceil_log2(max(1, len(variables)))))
    return TensorNetwork(
        rule=rule,
        kind="open_rectangle",
        width=w,
        horizon=total_h,
        variables=variables,
        factors=factors,
        input_ports=input_ports,
        output_ports=output_ports,
        metadata={
            "rules_by_cell": [rule] * w,
            "composition_interface_bits": interface_bits,
            "composition": {
                "operation": "series",
                "left_width": w,
                "left_horizon": h1,
                "right_horizon": h2,
                "shared_row_wires": w,
            },
        },
    )


def parallel_compose_rectangles(
    rule_a: int, w_a: int, rule_b: int, w_b: int, h: int
) -> TensorNetwork:
    """Compose two open rectangles side by side with shared boundary traces."""
    a = build_open_rectangle_network(rule_a, w_a, h)
    b = build_open_rectangle_network(rule_b, w_b, h)
    total_w = w_a + w_b
    map_a: Dict[str, str] = {}
    for i in range(w_a):
        map_a[f"I_{i}"] = _canonical_open_state(0, i, total_w, h)
        map_a[f"F_{i}"] = _canonical_open_state(h, i, total_w, h)
    for t in range(h):
        map_a[f"L_{t}"] = f"L_{t}"
        map_a[f"R_{t}"] = _canonical_open_state(t, w_a, total_w, h)
        map_a[f"LT_{t}"] = f"LT_{t}"
        map_a[f"RT_{t}"] = _canonical_open_state(t, w_a - 1, total_w, h)
    for t in range(1, h):
        for i in range(w_a):
            map_a[f"X_{t}_{i}"] = _canonical_open_state(t, i, total_w, h)
    map_b: Dict[str, str] = {}
    for i in range(w_b):
        map_b[f"I_{i}"] = _canonical_open_state(0, w_a + i, total_w, h)
        map_b[f"F_{i}"] = _canonical_open_state(h, w_a + i, total_w, h)
    for t in range(h):
        map_b[f"L_{t}"] = _canonical_open_state(t, w_a - 1, total_w, h)
        map_b[f"R_{t}"] = f"R_{t}"
        map_b[f"LT_{t}"] = _canonical_open_state(t, w_a, total_w, h)
        map_b[f"RT_{t}"] = f"RT_{t}"
    for t in range(1, h):
        for i in range(w_b):
            map_b[f"X_{t}_{i}"] = _canonical_open_state(t, w_a + i, total_w, h)
    factors: List[Factor] = []
    for net, mapping in ((a, map_a), (b, map_b)):
        for f in net.factors:
            scope = tuple(mapping[v] for v in f.scope)
            if f.op == "eq" and scope[0] == scope[1]:
                continue
            factors.append(Factor(f.op, scope, rule=f.rule))
    rules_by_cell = [rule_a] * w_a + [rule_b] * w_b
    direct = build_open_rectangle_network(rule_a, total_w, h, rules_by_cell=rules_by_cell)
    interface_bits = 2 * h * (1 + max(1, ceil_log2(max(1, len(direct.variables)))))
    return TensorNetwork(
        rule=rule_a,
        kind="open_rectangle",
        width=total_w,
        horizon=h,
        variables=list(direct.variables),
        factors=factors,
        input_ports=dict(direct.input_ports),
        output_ports=dict(direct.output_ports),
        metadata={
            "rules_by_cell": rules_by_cell,
            "composition_interface_bits": interface_bits,
            "composition": {
                "operation": "parallel",
                "left_width": w_a,
                "right_width": w_b,
                "horizon": h,
                "cross_links": 2 * h,
            },
        },
    )


def feedback_close_ring(open_net: TensorNetwork) -> TensorNetwork:
    """Close an open rectangle network into a ring spacetime network."""
    if open_net.kind != "open_rectangle":
        raise ValueError("feedback input must be an open rectangle")
    w, h = open_net.width, open_net.horizon

    def ring_state(t: int, i: int) -> str:
        return f"X_{t}_{i}"

    mapping: Dict[str, str] = {}
    for i in range(w):
        mapping[f"I_{i}"] = ring_state(0, i)
        mapping[f"F_{i}"] = ring_state(h, i)
    for t in range(h):
        mapping[f"L_{t}"] = ring_state(t, w - 1)
        mapping[f"R_{t}"] = ring_state(t, 0)
        mapping[f"LT_{t}"] = ring_state(t, 0)
        mapping[f"RT_{t}"] = ring_state(t, w - 1)
    for t in range(1, h):
        for i in range(w):
            mapping[f"X_{t}_{i}"] = ring_state(t, i)
    factors: List[Factor] = []
    for f in open_net.factors:
        scope = tuple(mapping[v] for v in f.scope)
        if f.op == "eq" and scope[0] == scope[1]:
            continue
        factors.append(Factor(f.op, scope, rule=f.rule))
    variables = [f"X_{t}_{i}" for t in range(h + 1) for i in range(w)]
    input_ports = {f"I_{i}": f"X_0_{i}" for i in range(w)}
    output_ports = {f"F_{i}": f"X_{h}_{i}" for i in range(w)}
    interface_bits = 2 * h * (1 + max(1, ceil_log2(max(1, len(variables)))))
    return TensorNetwork(
        rule=open_net.rule,
        kind="ring_spacetime",
        width=w,
        horizon=h,
        variables=variables,
        factors=factors,
        input_ports=input_ports,
        output_ports=output_ports,
        metadata={
            "expose_middle_rows": True,
            "composition_interface_bits": interface_bits,
            "composition": {
                "operation": "feedback",
                "width": w,
                "horizon": h,
                "boundary_links": 2 * h,
            },
        },
    )
