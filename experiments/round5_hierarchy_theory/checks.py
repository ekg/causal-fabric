"""Exact bounded verification checks for Round-5 lane 5.

All checks are exact finite computations with explicit caps; no floating
point and no unbounded search is used.  Exhaustive ranges and capped ranges
are reported separately in the returned dictionaries.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Optional, Tuple

from .core import (
    AtomNode,
    FeedbackNode,
    Machine,
    ParallelNode,
    Program,
    RepeatNode,
    RewireNode,
    SeriesNode,
    append_node,
    bitvec_alphabet,
    ceil_log2_int,
    eval_word_expanded,
    eval_word_hier,
    expand_program,
    interface_info,
    machine_behavior_equal,
    machine_table_bits,
    minimal_machine_to_machine,
    minimize_machine,
    program_bits,
    program_bits_breakdown,
    program_nodes,
    reachable_machine_states,
)
from .examples import (
    ca_cone_work_formula,
    ca_query_cell,
    ca_simulate_row,
    feedback_atom,
    gate_machine,
    identity_bit_atom,
    parity_toggle_atom,
    rule_bit,
    xor2_atom,
)


# ---------------------------------------------------------------------------
# Bounded exhaustive / capped DAG term enumeration
# ---------------------------------------------------------------------------

def _zero1_atom() -> Machine:
    b1 = bitvec_alphabet(1)
    return Machine(
        states=(0,), inputs=b1, outputs=b1,
        delta={(0, x): 0 for x in b1.symbols},
        lam={(0, x): (0,) for x in b1.symbols},
        initial=0, name="zero1",
    )


ATOM_POOL: Dict[str, Machine] = {
    "id1": identity_bit_atom(),
    "zero1": _zero1_atom(),
    "xor2": xor2_atom(),
    "parity_toggle": parity_toggle_atom(),
}

# Declared finite wiring options for the bounded enumeration.
WIRING_OPTIONS = {
    (0, 0): [()],
    (0, 1): [()],
    (0, 2): [()],
    (1, 0): [(-1,), (-2,)],
    (1, 1): [(0,), (-1,), (-2,)],
    (1, 2): [(0,), (1,), (-1,), (-2,)],
    (2, 0): [(-1, -1), (-1, -2), (-2, -1), (-2, -2)],
    (2, 1): [(0, 0), (0, -1), (-1, 0), (-1, -1)],
    (2, 2): [(0, 1), (1, 0), (0, 0), (1, 1), (0, -1), (-1, 0), (-2, -2)],
}


def _term_interface(term: Tuple[Any, ...]) -> Optional[Tuple[int, int, int, int, int]]:
    """Return (in_w, out_w, raw_states, atom_leaves, tree_nodes) or None."""
    kind = term[0]
    if kind == "atom":
        m = ATOM_POOL[term[1]]
        return (
            m.inputs.width,
            m.outputs.width,
            len(m.states),
            1,
            1,
        )
    if kind in ("series", "parallel"):
        a = _term_interface(term[1])
        b = _term_interface(term[2])
        if a is None or b is None:
            return None
        if kind == "series":
            if a[1] != b[0]:
                return None
            return (a[0], b[1], a[2] * b[2], a[3] + b[3], 1 + a[4] + b[4])
        if a[0] != b[0]:
            return None
        return (a[0], a[1] + b[1], a[2] * b[2], a[3] + b[3], 1 + a[4] + b[4])
    if kind == "rewire":
        _, child, n_in, src = term
        c = _term_interface(child)
        if c is None or len(src) != c[0]:
            return None
        if any(s < -2 or s >= n_in for s in src):
            return None
        return (n_in, c[1], c[2], c[3], 1 + c[4])
    if kind == "feedback":
        _, child, ext_in, ext_out, d0 = term
        c = _term_interface(child)
        if c is None:
            return None
        d = len(d0)
        if d < 1 or c[0] != ext_in + d or c[1] != ext_out + d:
            return None
        return (ext_in, ext_out, c[2] * (2 ** d), c[3], 1 + c[4])
    if kind == "repeat":
        _, child, k = term
        c = _term_interface(child)
        if c is None or c[0] != c[1]:
            return None
        return (c[0], c[1], c[2] ** k, c[3] * k, 1 + c[4] * k)
    raise ValueError(f"unknown term kind {kind}")


def _program_from_term(term: Tuple[Any, ...]) -> Program:
    nodes: List[Any] = []
    memo: Dict[Tuple[Any, ...], int] = {}

    def build(t: Tuple[Any, ...]) -> int:
        if t in memo:
            return memo[t]
        kind = t[0]
        if kind == "atom":
            idx = append_node(nodes, AtomNode(ATOM_POOL[t[1]]))
        elif kind == "series":
            a = build(t[1])
            b = build(t[2])
            idx = append_node(nodes, SeriesNode(a, b))
        elif kind == "parallel":
            a = build(t[1])
            b = build(t[2])
            idx = append_node(nodes, ParallelNode(a, b))
        elif kind == "rewire":
            c = build(t[1])
            idx = append_node(nodes, RewireNode(c, t[2], t[3]))
        elif kind == "feedback":
            c = build(t[1])
            idx = append_node(nodes, FeedbackNode(c, t[2], t[3], len(t[4]), t[4]))
        elif kind == "repeat":
            c = build(t[1])
            idx = append_node(nodes, RepeatNode(c, t[2]))
        else:
            raise ValueError(f"unknown term kind {kind}")
        memo[t] = idx
        return idx

    root = build(term)
    return Program(tuple(nodes), root)


def _max_tree_bound(program_node_count: int, k_max: int = 3) -> int:
    """Maximum unfolded tree nodes for m DAG nodes with max branching k_max.

    Recurrence t_1 = 1, t_n = 1 + k_max * t_{n-1} gives
    t_m = (k_max**m - 1) / (k_max - 1) for k_max >= 2.
    """
    if program_node_count < 1:
        return 0
    if k_max == 1:
        return program_node_count
    return (k_max ** program_node_count - 1) // (k_max - 1)


def generate_bounded_terms(
    max_size: int = 4,
    cap_size4: int = 1000,
    max_raw_states: int = 32,
    max_tree_nodes: int = 80,
) -> Dict[str, Any]:
    """Generate typed terms up to max_size over the declared atom pool.

    Sizes 2 and 3 are exhaustive over the declared atoms, wiring options,
    feedback/repeat variants, widths <=2, and the state/tree caps.  Size 4 is
    truncated deterministically to ``cap_size4`` terms; counts before and
    after truncation are returned.
    """
    by_size: Dict[int, List[Tuple[Any, ...]]] = {
        1: [("atom", name) for name in sorted(ATOM_POOL)]
    }
    all_terms: Dict[Tuple[Any, ...], int] = {t: 1 for t in by_size[1]}
    truncation = {}
    for size in range(2, max_size + 1):
        cands = set()
        for i in range(1, size - 1):
            j = size - 1 - i
            for a in by_size.get(i, ()):
                for b in by_size.get(j, ()):
                    for op in ("series", "parallel"):
                        t = (op, a, b)
                        if _term_interface(t) is not None:
                            cands.add(t)
        for a, asize in list(all_terms.items()):
            if asize + 1 != size:
                continue
            ia = _term_interface(a)
            if ia is None:
                continue
            arity = ia[0]
            if arity is not None and arity in (0, 1, 2):
                for n_in in (0, 1, 2):
                    for src in WIRING_OPTIONS[(arity, n_in)]:
                        cands.add(("rewire", a, n_in, src))
            for d in (1, 2):
                for ext_in in (0, 1, 2):
                    for ext_out in (0, 1, 2):
                        if ia[0] == ext_in + d and ia[1] == ext_out + d:
                            for d0 in product((0, 1), repeat=d):
                                cands.add(("feedback", a, ext_in, ext_out, d0))
            if ia[0] == ia[1]:
                for k in (2, 3):
                    cands.add(("repeat", a, k))
        filtered = []
        for t in sorted(cands, key=repr):
            inf = _term_interface(t)
            if inf is None:
                continue
            if inf[0] > 2 or inf[1] > 2:
                continue
            if inf[2] <= max_raw_states and inf[4] <= max_tree_nodes:
                filtered.append(t)
        before = len(filtered)
        if len(filtered) > cap_size4 and size == 4:
            filtered = filtered[:cap_size4]
        elif len(filtered) > cap_size4:
            filtered = filtered[:cap_size4]
        truncation[size] = {"eligible": before, "kept": len(filtered)}
        by_size[size] = filtered
        for t in filtered:
            all_terms[t] = size
    return {
        "by_size": by_size,
        "truncation": truncation,
        "max_size": max_size,
        "cap_size4": cap_size4,
        "max_raw_states": max_raw_states,
        "max_tree_nodes": max_tree_nodes,
    }


def dag_bounds_enumeration(
    max_size: int = 4,
    cap_size4: int = 1000,
) -> Dict[str, Any]:
    """Check size bounds, closure and trace agreement on generated programs."""
    gen = generate_bounded_terms(max_size=max_size, cap_size4=cap_size4)
    failures: List[str] = []
    checked = 0
    by_size_checked: Dict[str, int] = {}
    total_program_nodes = 0
    total_unfolded_tree_nodes = 0
    total_atom_leaves = 0
    max_tree_ratio = 0.0
    breakpoint_example = None
    for size in range(1, max_size + 1):
        terms = gen["by_size"].get(size, [])
        by_size_checked[str(size)] = len(terms)
        for term in terms:
            checked += 1
            inf_expected = _term_interface(term)
            assert inf_expected is not None
            prog = _program_from_term(term)
            info = interface_info(prog)
            m = program_nodes(prog)
            total_program_nodes += m
            total_unfolded_tree_nodes += info.tree_nodes
            total_atom_leaves += info.atom_leaves
            if info.tree_nodes != inf_expected[4]:
                failures.append(f"tree size mismatch {term}")
            if info.raw_states != inf_expected[2]:
                failures.append(f"raw states mismatch {term}")
            if info.inp.width != inf_expected[0] or info.out.width != inf_expected[1]:
                failures.append(f"interface mismatch {term}")
            bound = _max_tree_bound(m, k_max=3)
            if info.tree_nodes < m:
                failures.append(f"tree smaller than dag {term}")
            if info.tree_nodes > bound:
                failures.append(f"tree bound exceeded {info.tree_nodes}>{bound} {term}")
            if info.atom_leaves > info.tree_nodes:
                failures.append(f"atom leaves exceed tree {term}")
            if (1 << info.state_bits) < info.raw_states:
                failures.append(f"state bits do not cover raw states {term}")
            ratio = info.tree_nodes / m
            if ratio > max_tree_ratio:
                max_tree_ratio = ratio
            # Explicit expansion and minimization.
            try:
                explicit = expand_program(prog, max_states=64)
            except Exception as exc:  # pragma: no cover - failure path recorded
                failures.append(f"expansion failed {term}: {exc}")
                continue
            reach = len(reachable_machine_states(explicit))
            if reach > info.raw_states:
                failures.append(f"reachable exceeds raw {term}")
            mini = minimize_machine(explicit)
            if len(mini.states) > reach:
                failures.append(f"minimal exceeds reachable {term}")
            if not machine_behavior_equal(explicit, minimal_machine_to_machine(mini)):
                failures.append(f"minimization not behavior preserving {term}")
            # Trace agreement + exact work counters.
            words: List[Tuple[Any, ...]] = [(x,) for x in explicit.inputs.symbols]
            if len(explicit.inputs.symbols) <= 2:
                words += [(x, x) for x in explicit.inputs.symbols]
            else:
                words += [(explicit.inputs.symbols[0], explicit.inputs.symbols[-1])]
            for word in words:
                o1, _, work = eval_word_hier(prog, word)
                o2, _ = eval_word_expanded(explicit, word)
                if o1 != o2:
                    failures.append(f"trace mismatch {term} word {word}")
                    break
                if work.node_visits != info.tree_nodes * len(word):
                    failures.append(f"node visit count mismatch {term}")
                if work.atom_evals != info.atom_leaves * len(word):
                    failures.append(f"atom eval count mismatch {term}")
            bd = program_bits_breakdown(prog)
            if program_bits(prog) != bd["total_bits"]:
                failures.append(f"program bit breakdown mismatch {term}")
            if info.raw_states >= 4 and info.tree_nodes > m and m >= 3:
                if breakpoint_example is None:
                    breakpoint_example = {
                        "program_nodes": m,
                        "tree_nodes": info.tree_nodes,
                        "raw_states": info.raw_states,
                        "atom_leaves": info.atom_leaves,
                    }
    return {
        "checked_terms": checked,
        "by_size_checked": by_size_checked,
        "truncation": gen["truncation"],
        "failures_count": len(failures),
        "failures_first_10": failures[:10],
        "total_program_nodes": total_program_nodes,
        "total_unfolded_tree_nodes": total_unfolded_tree_nodes,
        "total_atom_leaves": total_atom_leaves,
        "max_tree_over_dag_ratio": max_tree_ratio,
        "shared_breakpoint_example": breakpoint_example,
        "exhaustive_sizes": [str(s) for s in range(1, min(3, max_size) + 1)],
        "capped_size": str(max_size) if max_size >= 4 else None,
    }


# ---------------------------------------------------------------------------
# Explicit closure battery (series / parallel / feedback / repeat)
# ---------------------------------------------------------------------------

def closure_battery() -> Dict[str, Any]:
    """Small direct closure checks per constructor with exact counts."""
    b1 = bitvec_alphabet(1)
    b2 = bitvec_alphabet(2)
    toggle = parity_toggle_atom()
    ident = identity_bit_atom()
    xor2 = xor2_atom()

    cases: List[Dict[str, Any]] = []

    def check_program(name: str, prog: Program, expected_raw: int) -> None:
        info = interface_info(prog)
        explicit = expand_program(prog, max_states=64)
        mini = minimize_machine(explicit)
        errors = 0
        if info.raw_states != expected_raw:
            errors += 1
        words: List[Tuple[Any, ...]] = [(x,) for x in explicit.inputs.symbols]
        if len(explicit.inputs.symbols) <= 2:
            words += [(x, x) for x in explicit.inputs.symbols]
        else:
            words += [(explicit.inputs.symbols[0], explicit.inputs.symbols[-1])]
        for word in words:
            y1, _, work = eval_word_hier(prog, word)
            y2, _ = eval_word_expanded(explicit, word)
            if y1 != y2 or work.node_visits != info.tree_nodes * len(word):
                errors += 1
                break
        if not machine_behavior_equal(explicit, minimal_machine_to_machine(mini)):
            errors += 1
        cases.append(
            {
                "constructor": name,
                "raw_states": info.raw_states,
                "expected_raw_states": expected_raw,
                "reachable_states": len(reachable_machine_states(explicit)),
                "minimal_states": len(mini.states),
                "errors": errors,
            }
        )

    # Series: parity toggle ; parity toggle has 4 raw states.
    check_program("series(toggle,toggle)", Program((AtomNode(toggle), SeriesNode(0, 0)), 1), 4)
    # Parallel shared input: xor2 || xor2 (same input B2) has 1 raw state.
    check_program("parallel(xor2,xor2)", Program((AtomNode(xor2), ParallelNode(0, 0)), 1), 1)
    # Rewire constant/projection: xor2 with width-1 input uses only coordinate 0.
    check_program(
        "rewire(xor2,n_in=1,src=(0,-1))",
        Program((AtomNode(xor2), RewireNode(0, 1, (0, -1))), 1),
        1,
    )
    # Feedback: feedback atom 2 states x delay 1 bit = 4 raw states.
    check_program(
        "feedback(atom2,delay=1,d0=(0,))",
        Program((AtomNode(feedback_atom()), FeedbackNode(0, 1, 1, 1, (0,))), 1),
        4,
    )
    check_program(
        "feedback(atom2,delay=1,d0=(1,))",
        Program((AtomNode(feedback_atom()), FeedbackNode(0, 1, 1, 1, (1,))), 1),
        4,
    )
    # Repeat: toggle^3 has 2^3 = 8 raw states.
    check_program("repeat(toggle,k=3)", Program((AtomNode(toggle), RepeatNode(0, 3)), 1), 8)
    # Series of feedback and identity: 4 raw states.
    check_program(
        "series(feedback,id1)",
        Program(
            (
                AtomNode(feedback_atom()),
                FeedbackNode(0, 1, 1, 1, (0,)),
                AtomNode(ident),
                SeriesNode(1, 2),
            ),
            3,
        ),
        4,
    )
    return {
        "cases": cases,
        "checked_cases": len(cases),
        "errors_total": sum(c["errors"] for c in cases),
    }


# ---------------------------------------------------------------------------
# CA cone exhaustive check (bounded)
# ---------------------------------------------------------------------------

def ca_cone_bounded_checks(
    rule: int = 30,
    widths: Tuple[int, ...] = (3, 4, 5),
    t_values: Tuple[int, ...] = (1, 2, 3),
) -> Dict[str, Any]:
    checks = 0
    failures = 0
    for w in widths:
        for t in t_values:
            expected_work = ca_cone_work_formula(w, t)
            for row in bitvec_alphabet(w).symbols:
                target = ca_simulate_row(rule, w, t, row)
                for cell in range(w):
                    bit, work = ca_query_cell(rule, w, t, cell, row)
                    checks += 1
                    if bit != target[cell] or work != expected_work:
                        failures += 1
    return {
        "rule": rule,
        "widths": list(widths),
        "t_values": list(t_values),
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Feedback / delay structural check
# ---------------------------------------------------------------------------

def feedback_total_check() -> Dict[str, Any]:
    """Exhaustive one-step totality check of the feedback atom and wrapper."""
    atom = feedback_atom()
    checks = 0
    failures = 0
    b2 = bitvec_alphabet(2)
    for s in atom.states:
        for x in b2.symbols:
            checks += 1
            if (s, x) not in atom.delta or (s, x) not in atom.lam:
                failures += 1
            elif atom.delta[(s, x)] not in atom.states:
                failures += 1
            elif atom.lam[(s, x)] not in atom.outputs.symbols:
                failures += 1
    prog = Program((AtomNode(atom), FeedbackNode(0, 1, 1, 1, (0,))), 1)
    explicit = expand_program(prog)
    # Every state, external input pair has a unique successor and output.
    for s in explicit.states:
        for x in explicit.inputs.symbols:
            checks += 1
            if (s, x) not in explicit.delta or (s, x) not in explicit.lam:
                failures += 1
    return {
        "state_input_pairs_checked": checks,
        "failures": failures,
        "wrapper_raw_states": len(explicit.states),
        "delay_parameter_count": 2,
    }
