"""Exact shift-XOR grammar/DAG core for additive (linear) cellular automata.

Model
-----
A finite-support state on the infinite line is a Laurent polynomial
P(S) = sum_i x_i S^i over GF(2).  An additive radius-r rule is a Laurent
polynomial p(S) = sum_{d in D} S^d; one update is P' = p(S) P.

A shift-XOR DAG node denotes a finitely supported GF(2) function of (x, t)
(or a formal Laurent polynomial in X, T):

    Delta                 : 1 at (x, t) = (0, 0)
    Shift(child, dx, dt)  : translate the support of child by (dx, dt)
    Xor(children)         : XOR of the child functions (GF(2) sum)

All node references point to earlier nodes (topological order).  Sharing is
program-level only; the unfolded tree recurrence counts every reference
occurrence, including repeated references to the same node.

The implementation is exact: only Python integers, dictionaries and bitwise
operations are used.  No floating point and no wall-clock timing is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

# Fixed format constants.  They are declared overheads; changing them cannot
# change any exponential-vs-polynomial comparison in this lane.
DAG_FORMAT_BITS = 8
TABLE_FORMAT_BITS = 4


def ceil_log2_int(n: int) -> int:
    """Exact ceil(log2(n)) for integer n >= 1; returns 0 for n <= 1."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class DeltaNode:
    """Unit monomial 1 at (x, t) = (0, 0)."""


@dataclass(frozen=True)
class ShiftNode:
    """Translate the child support by (dx, dt)."""

    child: int
    dx: int
    dt: int


@dataclass(frozen=True)
class XorNode:
    """GF(2) sum of two or more children."""

    children: Tuple[int, ...]


Node = Union[DeltaNode, ShiftNode, XorNode]


@dataclass
class ShiftXorDAG:
    """Finite topological DAG; nodes may only reference earlier nodes."""

    nodes: List[Node]

    def __init__(self) -> None:
        self.nodes = []

    def add_delta(self) -> int:
        idx = len(self.nodes)
        self.nodes.append(DeltaNode())
        return idx

    def add_shift(self, child: int, dx: int, dt: int) -> int:
        if not (0 <= child < len(self.nodes)):
            raise ValueError("shift child must be an existing earlier node")
        idx = len(self.nodes)
        self.nodes.append(ShiftNode(child=child, dx=dx, dt=dt))
        return idx

    def add_xor(self, children: Sequence[int]) -> int:
        kids = tuple(children)
        if len(kids) < 2:
            raise ValueError("Xor node requires at least two children")
        if any(not (0 <= c < len(self.nodes)) for c in kids):
            raise ValueError("xor children must be existing earlier nodes")
        idx = len(self.nodes)
        self.nodes.append(XorNode(children=kids))
        return idx

    @property
    def root(self) -> int:
        if not self.nodes:
            raise ValueError("empty DAG has no root")
        return len(self.nodes) - 1


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------


def build_dyadic_dag(p_terms: Sequence[int], k: int) -> ShiftXorDAG:
    """Build the dyadic spacetime block D_k for local polynomial p.

    B_0 = Delta; for j = 0..k-1, with d = 2^j,
        B_{j+1} = Xor(B_j, Shift(B_j, term*d, d) for term in p_terms).

    This is exact for every additive CA over GF(2); see notes Theorem 2.
    p_terms must be non-empty and sorted/deduplicated here for determinism.
    """
    terms = tuple(sorted(set(int(t) for t in p_terms)))
    if not terms:
        raise ValueError("p_terms must be non-empty for the dyadic builder")
    if k < 0:
        raise ValueError("k must be non-negative")
    dag = ShiftXorDAG()
    root = dag.add_delta()
    for j in range(k):
        d = 1 << j
        shifts = [dag.add_shift(root, term * d, d) for term in terms]
        root = dag.add_xor([root] + shifts)
    return dag


def build_row_rule90_dag(t: int) -> ShiftXorDAG:
    """Build the row polynomial R_t for Rule 90 from the delta seed.

    R_0 = Delta.  For each set bit 2^j of t, in increasing exponent order,
        R <- Xor(Shift(R, +2^j, 0), Shift(R, -2^j, 0)).
    Exponents are processed in increasing order so that at each level the
    two shifted supports are disjoint; this is used by the path query.
    """
    if t < 0:
        raise ValueError("t must be non-negative")
    dag = ShiftXorDAG()
    root = dag.add_delta()
    for j in range(t.bit_length()):
        if (t >> j) & 1:
            d = 1 << j
            sp = dag.add_shift(root, +d, 0)
            sm = dag.add_shift(root, -d, 0)
            root = dag.add_xor([sp, sm])
    return dag


# ---------------------------------------------------------------------------
# Structural properties: reachability, bboxes, unfolding, declared bit cost
# ---------------------------------------------------------------------------

def reachable_nodes(dag: ShiftXorDAG, root: Optional[int] = None) -> Tuple[int, ...]:
    root = dag.root if root is None else root
    if not (0 <= root < len(dag.nodes)):
        raise ValueError("bad root")
    seen = set()
    stack = [root]
    while stack:
        idx = stack.pop()
        if idx in seen:
            continue
        seen.add(idx)
        node = dag.nodes[idx]
        if isinstance(node, ShiftNode):
            stack.append(node.child)
        elif isinstance(node, XorNode):
            stack.extend(node.children)
    return tuple(sorted(seen))


def node_bboxes(dag: ShiftXorDAG) -> List[Tuple[int, int, int, int]]:
    """Exact bounding boxes (lo_x, hi_x, lo_t, hi_t) for every node."""
    boxes: List[Tuple[int, int, int, int]] = []
    for idx, node in enumerate(dag.nodes):
        if isinstance(node, DeltaNode):
            boxes.append((0, 0, 0, 0))
        elif isinstance(node, ShiftNode):
            lx, hx, lt, ht = boxes[node.child]
            boxes.append((lx + node.dx, hx + node.dx, lt + node.dt, ht + node.dt))
        elif isinstance(node, XorNode):
            kids = [boxes[c] for c in node.children]
            lx = min(b[0] for b in kids)
            hx = max(b[1] for b in kids)
            lt = min(b[2] for b in kids)
            ht = max(b[3] for b in kids)
            boxes.append((lx, hx, lt, ht))
        else:  # pragma: no cover - defensive
            raise TypeError(f"unknown node {node!r}")
    return boxes


def unfolded_counts(dag: ShiftXorDAG, root: Optional[int] = None) -> Dict[str, int]:
    """Count unfolded constructor occurrences and Delta leaves.

    Each child reference is counted as an independent occurrence: repeated
    references to a shared DAG node are counted repeatedly.
    """
    root = dag.root if root is None else root
    reachable = reachable_nodes(dag, root)
    tree = [0] * len(dag.nodes)
    leaves = [0] * len(dag.nodes)
    for idx in reachable:
        node = dag.nodes[idx]
        if isinstance(node, DeltaNode):
            tree[idx] = 1
            leaves[idx] = 1
        elif isinstance(node, ShiftNode):
            tree[idx] = 1 + tree[node.child]
            leaves[idx] = leaves[node.child]
        elif isinstance(node, XorNode):
            tree[idx] = 1 + sum(tree[c] for c in node.children)
            leaves[idx] = sum(leaves[c] for c in node.children)
    return {
        "unfolded_tree_nodes": tree[root],
        "delta_leaves": leaves[root],
    }


def program_bits_breakdown(
    dag: ShiftXorDAG, root: Optional[int] = None
) -> Dict[str, int]:
    """Declared exact bit encoding for a shift-XOR DAG program.

    Encoding convention (all fields fixed-width and explicitly accounted):
      header: 8 format bits + node-count field ceil_log2(m+1) + root index
              ceil_log2(m) + bound fields for max |dx| and max |dt|
              (ceil_log2(B+1) bits each) + arity field
              ceil_log2(max_xor_arity+1);
      node tag: 2 bits (Delta=0, Shift=1, Xor=2);
      Shift: tag + child reference ceil_log2(m) + dx,dt fields of width
             ceil_log2(2B+1) each (offset encoding in [-B,B]);
      Xor: tag + arity field + one child reference per child.
    m is the number of reachable nodes; builders here have no dead nodes.
    """
    root = dag.root if root is None else root
    reachable = reachable_nodes(dag, root)
    if len(reachable) != len(dag.nodes):
        raise ValueError("program_bits_breakdown requires all nodes reachable")
    m = len(dag.nodes)
    ref_bits = ceil_log2_int(m)
    shift_nodes = [n for n in dag.nodes if isinstance(n, ShiftNode)]
    xor_nodes = [n for n in dag.nodes if isinstance(n, XorNode)]
    max_abs_dx = max((abs(n.dx) for n in shift_nodes), default=0)
    max_abs_dt = max((abs(n.dt) for n in shift_nodes), default=0)
    max_arity = max((len(n.children) for n in xor_nodes), default=1)
    bound_x_bits = ceil_log2_int(max_abs_dx + 1)
    bound_t_bits = ceil_log2_int(max_abs_dt + 1)
    coord_bits_x = ceil_log2_int(2 * max_abs_dx + 1) if max_abs_dx > 0 else 0
    coord_bits_t = ceil_log2_int(2 * max_abs_dt + 1) if max_abs_dt > 0 else 0
    arity_bits = ceil_log2_int(max_arity + 1)
    node_count_bits = ceil_log2_int(m + 1)
    header_bits = (
        DAG_FORMAT_BITS
        + node_count_bits
        + ref_bits
        + bound_x_bits
        + bound_t_bits
        + arity_bits
    )
    node_bits = 0
    for node in dag.nodes:
        if isinstance(node, DeltaNode):
            node_bits += 2
        elif isinstance(node, ShiftNode):
            node_bits += 2 + ref_bits + coord_bits_x + coord_bits_t
        elif isinstance(node, XorNode):
            node_bits += 2 + arity_bits + len(node.children) * ref_bits
        else:  # pragma: no cover
            raise TypeError(f"unknown node {node!r}")
    return {
        "program_nodes": m,
        "reachable_nodes": len(reachable),
        "node_count_bits": node_count_bits,
        "ref_bits": ref_bits,
        "max_abs_dx": max_abs_dx,
        "max_abs_dt": max_abs_dt,
        "coord_bits_x": coord_bits_x,
        "coord_bits_t": coord_bits_t,
        "bound_x_bits": bound_x_bits,
        "bound_t_bits": bound_t_bits,
        "max_xor_arity": max_arity,
        "arity_bits": arity_bits,
        "header_bits": header_bits,
        "node_bits": node_bits,
        "total_bits": header_bits + node_bits,
    }


def program_bits(dag: ShiftXorDAG, root: Optional[int] = None) -> int:
    return program_bits_breakdown(dag, root)["total_bits"]


# ---------------------------------------------------------------------------
# Explicit table encodings (dense rectangle and sparse coordinate list)
# ---------------------------------------------------------------------------

def dense_table_encoding_bits(height: int, width: int) -> Dict[str, int]:
    if height < 1 or width < 1:
        raise ValueError("table dimensions must be positive")
    header = (
        TABLE_FORMAT_BITS
        + ceil_log2_int(height + 1)
        + ceil_log2_int(width + 1)
    )
    payload = height * width
    return {
        "height": height,
        "width": width,
        "payload_bits": payload,
        "header_bits": header,
        "total_bits": header + payload,
    }


def sparse_table_encoding_bits(points: int, bx: int, bt: int) -> Dict[str, int]:
    """Encoding a list/set of 1-points: header dumps count plus fixed coords.

    Coordinates are x in [-bx, bx] and t in [0, bt]; all listed points are 1,
    so no separate value bit is needed for the sparse list.
    """
    if points < 0 or bx < 0 or bt < 0:
        raise ValueError("counts and bounds must be non-negative")
    coord_x_bits = ceil_log2_int(2 * bx + 1) if bx > 0 else 0
    coord_t_bits = ceil_log2_int(bt + 1) if bt > 0 else 0
    count_bits = ceil_log2_int(points + 1)
    header = TABLE_FORMAT_BITS + count_bits + coord_x_bits + coord_t_bits
    per_point = coord_x_bits + coord_t_bits
    payload = points * per_point
    return {
        "points": points,
        "coord_x_bits": coord_x_bits,
        "coord_t_bits": coord_t_bits,
        "per_point_bits": per_point,
        "header_bits": header,
        "payload_bits": payload,
        "total_bits": header + payload,
    }


# ---------------------------------------------------------------------------
# Additive elementary rules over GF(2)
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """Calibration convention: f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def additive_rule_terms(rule: int) -> Optional[Tuple[int, ...]]:
    """Return D for a linear elementary rule p(S)=sum_{d in D} S^d, or None.

    Under f(l,c,h), p(S) = a_l S + a_c + a_h S^{-1} where
    a_l = bit 4, a_c = bit 2, a_h = bit 1 of the rule integer.
    """
    al = rule_bit(rule, 1, 0, 0)
    ac = rule_bit(rule, 0, 1, 0)
    ah = rule_bit(rule, 0, 0, 1)
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, c, h) != (al * l ^ ac * c ^ ah * h):
                    return None
    terms: List[int] = []
    if al:
        terms.append(1)
    if ac:
        terms.append(0)
    if ah:
        terms.append(-1)
    return tuple(sorted(terms))


def linear_elementary_rules() -> List[Tuple[int, Tuple[int, ...]]]:
    """All additive elementary rules (0 inclusive), sorted by rule number."""
    out = []
    for r in range(256):
        terms = additive_rule_terms(r)
        if terms is not None:
            out.append((r, terms))
    return out


def rule90_terms() -> Tuple[int, int]:
    """Rule 90 local polynomial p(S) = S + S^{-1}; D = (-1, +1)."""
    return (-1, 1)


# ---------------------------------------------------------------------------
# GF(2) Laurent polynomial exact arithmetic (for Frobenius checks)
# ---------------------------------------------------------------------------

def poly_xor(a: Dict[Tuple[int, int], int], b: Dict[Tuple[int, int], int]) -> Dict[Tuple[int, int], int]:
    out = dict(a)
    for key, val in b.items():
        if val & 1:
            if key in out:
                del out[key]
            else:
                out[key] = 1
    return out


def poly_shift(a: Dict[Tuple[int, int], int], dx: int, dt: int) -> Dict[Tuple[int, int], int]:
    return {(x + dx, t + dt): 1 for (x, t) in a}


def poly_mul_1d(
    a: Dict[int, int], b: Dict[int, int], t: int = 0
) -> Dict[int, int]:
    """Multiply 1D Laurent polynomials over GF(2), cancelling collisions."""
    out: Dict[int, int] = {}
    for ea, ca in a.items():
        if ca & 1 == 0:
            continue
        for eb, cb in b.items():
            if cb & 1 == 0:
                continue
            e = ea + eb
            if e in out:
                del out[e]
            else:
                out[e] = 1
    return out


def poly_pow_1d(base: Dict[int, int], exponent: int) -> Dict[int, int]:
    if exponent < 0:
        raise ValueError("negative exponent")
    result = {0: 1}
    b = dict(base)
    e = exponent
    while e:
        if e & 1:
            result = poly_mul_1d(result, b)
        e >>= 1
        if e:
            b = poly_mul_1d(b, b)
    return result


def poly_frobenius_scaled(base: Dict[int, int], j: int) -> Dict[int, int]:
    scale = 1 << j
    return {e * scale: 1 for e, c in base.items() if c & 1}


def terms_to_poly(terms: Iterable[int]) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for d in terms:
        if d in out:
            del out[d]
        else:
            out[d] = 1
    return out


# ---------------------------------------------------------------------------
# Exact simulation (explicit rows and dense spacetime packing)
# ---------------------------------------------------------------------------

def simulate_additive_rows(
    p_terms: Sequence[int], t_max: int
) -> Tuple[List[int], int, int]:
    """Explicitly simulate rows t=0..t_max from delta at x=0.

    Returns (rows, width, origin), where rows[t] is an integer bitmask with
    bit index (origin + x) representing cell x.  width is the exact canvas
    width 2*r*t_max + 1 for radius r = max |d|.
    """
    if t_max < 0:
        raise ValueError("t_max must be non-negative")
    terms = tuple(p_terms)
    if not terms:
        raise ValueError("terms must be non-empty")
    r = max(abs(d) for d in terms)
    width = 2 * r * t_max + 1
    origin = r * t_max
    mask = (1 << width) - 1
    bits = 1 << origin
    rows: List[int] = []
    for _t in range(t_max + 1):
        rows.append(bits)
        nxt = 0
        for d in terms:
            if d >= 0:
                nxt ^= bits << d
            else:
                nxt ^= bits >> (-d)
        bits = nxt & mask
    return rows, width, origin


def rows_to_support_dict(
    rows: Sequence[int], origin: int
) -> Dict[Tuple[int, int], int]:
    out: Dict[Tuple[int, int], int] = {}
    for t, bits in enumerate(rows):
        b = bits
        while b:
            lsb = b & -b
            idx = lsb.bit_length() - 1
            out[(idx - origin, t)] = 1
            b ^= lsb
    return out


def pack_rows_bitboard(rows: Sequence[int], width: int) -> int:
    bb = 0
    for t, bits in enumerate(rows):
        bb |= bits << (t * width)
    return bb


# ---------------------------------------------------------------------------
# DAG exact evaluation: support dictionaries, bitboards, point queries
# ---------------------------------------------------------------------------

def dag_support_dict(
    dag: ShiftXorDAG, root: Optional[int] = None
) -> Dict[Tuple[int, int], int]:
    """Expand the DAG into its finite support dictionary (for small checks)."""
    root = dag.root if root is None else root
    reachable = reachable_nodes(dag, root)
    vals: Dict[int, Dict[Tuple[int, int], int]] = {}
    for idx in reachable:
        node = dag.nodes[idx]
        if isinstance(node, DeltaNode):
            vals[idx] = {(0, 0): 1}
        elif isinstance(node, ShiftNode):
            vals[idx] = {
                (x + node.dx, t + node.dt): 1
                for (x, t) in vals[node.child]
            }
        elif isinstance(node, XorNode):
            acc: Dict[Tuple[int, int], int] = {}
            for c in node.children:
                for key in vals[c]:
                    if key in acc:
                        del acc[key]
                    else:
                        acc[key] = 1
            vals[idx] = acc
        else:  # pragma: no cover
            raise TypeError(f"unknown node {node!r}")
    return vals[root]


def eval_dag_bitboard(
    dag: ShiftXorDAG,
    root: Optional[int] = None,
    *,
    width: int,
    height: int,
    origin_index: int,
) -> Tuple[int, Dict[str, int]]:
    """Evaluate DAG by arithmetic shifts/XORs on one exact bitboard integer.

    Bit index = t * width + (x + origin_x), so the origin (x=0,t=0) is at
    bit position origin_index.  A Shift(dx,dt) becomes a single integer
    shift by dt*width + dx.  This is exact whenever every shifted node
    support remains inside the declared width x height rectangle, which is
    verified for our constructions against explicit simulation.
    All DAG nodes are evaluated once (memoised by node index); repeated
    references are memo hits and do not repeat big-integer work.
    """
    root = dag.root if root is None else root
    total_bits = width * height
    memo: Dict[int, int] = {}
    stats = {
        "node_evals": 0,
        "memo_hits": 0,
        "bigint_shift_ops": 0,
        "bigint_xor_ops": 0,
        "canvas_width_bits": width,
        "canvas_height": height,
        "canvas_total_bits": total_bits,
    }

    def rec(idx: int) -> int:
        if idx in memo:
            stats["memo_hits"] += 1
            return memo[idx]
        stats["node_evals"] += 1
        node = dag.nodes[idx]
        if isinstance(node, DeltaNode):
            val = 1 << origin_index
        elif isinstance(node, ShiftNode):
            child_val = rec(node.child)
            delta = node.dt * width + node.dx
            if delta >= 0:
                val = child_val << delta
            else:
                val = child_val >> (-delta)
            stats["bigint_shift_ops"] += 1
        elif isinstance(node, XorNode):
            it = iter(node.children)
            val = rec(next(it))
            for c in it:
                val ^= rec(c)
                stats["bigint_xor_ops"] += 1
        else:  # pragma: no cover
            raise TypeError(f"unknown node {node!r}")
        if val < 0 or (val >> total_bits) != 0:
            raise ValueError("bitboard evaluation left the declared canvas")
        memo[idx] = val
        return val

    result = rec(root)
    stats["final_set_bits"] = result.bit_count()
    return result, stats


def query_point(
    dag: ShiftXorDAG,
    root: int,
    x: int,
    t: int,
    *,
    boxes: Optional[Sequence[Tuple[int, int, int, int]]] = None,
) -> Tuple[int, Dict[str, int]]:
    """Exact point query on a DAG without expansion.

    Xor children are visited only when their exact bounding box contains
    (x,t), so the traversed part is pruned.  For disjoint-child DAGs (our
    dyadic and row Rule-90 constructions) at most one child contains a point
    and the query follows a single root-to-leaf path.  The counters record
    node entries, child bounding-box tests and Delta leaf entries.
    """
    if boxes is None:
        boxes = node_bboxes(dag)
    stats = {"node_entries": 0, "child_bbox_tests": 0, "leaf_entries": 0}

    def rec(idx: int, qx: int, qt: int) -> int:
        stats["node_entries"] += 1
        node = dag.nodes[idx]
        if isinstance(node, DeltaNode):
            stats["leaf_entries"] += 1
            return 1 if (qx == 0 and qt == 0) else 0
        if isinstance(node, ShiftNode):
            return rec(node.child, qx - node.dx, qt - node.dt)
        if isinstance(node, XorNode):
            acc = 0
            for c in node.children:
                stats["child_bbox_tests"] += 1
                lx, hx, lt, ht = boxes[c]
                if lx <= qx <= hx and lt <= qt <= ht:
                    acc ^= rec(c, qx, qt)
            return acc
        raise TypeError(f"unknown node {node!r}")

    value = rec(root, x, t)
    return value, stats


# ---------------------------------------------------------------------------
# Closed-form Rule-90 cell query (Lucas / submask criterion)
# ---------------------------------------------------------------------------

def rule90_cell_formula(t: int, x: int) -> int:
    """Exact Rule-90 cell at (x,t) from the delta seed, without expansion.

    P_t(S) = sum_{s submask of t} S^{t - 2s}, so cell x is 1 iff
        s = (t - x) / 2 is an integer in [0,t] and (s & ~t) == 0.
    The implementation uses a fixed constant number of word operations on
    O(log t)-bit integers (see notes Theorem 5.1; <= 9 declared word ops).
    """
    if t < 0:
        raise ValueError("t must be non-negative")
    diff = t - x                      # 1: subtraction
    if (diff & 1) != 0:               # 2-3: bit-and + branch/comparison
        return 0
    s = diff >> 1                     # 4: arithmetic shift
    if s < 0 or s > t:                # 5-6: two range comparisons
        return 0
    if (s & ~t) == 0:                 # 7-8: bit-not + bit-and + comparison
        return 1                      # 9: result materialisation
    return 0


def rule90_cell_formula_cost_bound() -> int:
    """Declared upper bound on word ops for one formula query."""
    return 9


# ---------------------------------------------------------------------------
# Exact operation-count helpers for row programs
# ---------------------------------------------------------------------------

def rule90_row_eval(
    t: int,
) -> Dict[str, int]:
    """Build R_t and evaluate its dense row bitmask by arithmetic shifts.

    Canvas width is 2t+1 bits with origin t.  With memoisation each DAG node
    is evaluated once: 2*popcount(t) big-integer shifts and popcount(t)
    big-integer XORs on at most (2t+1)-bit integers.
    """
    dag = build_row_rule90_dag(t)
    width = 2 * t + 1
    bits, stats = eval_dag_bitboard(
        dag, dag.root, width=width, height=1, origin_index=t
    )
    bits_info = program_bits_breakdown(dag)
    s = t.bit_count()
    out = {
        "t": t,
        "popcount": s,
        "program_nodes": bits_info["program_nodes"],
        "program_bits": bits_info["total_bits"],
        "row_payload_bits": width,
        "bigint_operand_width_bits": width,
        **stats,
    }
    out["row_table_bits"] = dense_table_encoding_bits(1, width)["total_bits"]
    assert out["node_evals"] == 1 + 3 * s
    assert out["bigint_shift_ops"] == 2 * s
    assert out["bigint_xor_ops"] == s
    return out


def dyadic_rule90_eval(k: int) -> Dict[str, int]:
    """Evaluate full dyadic Rule-90 spacetime block D_k on one bitboard."""
    dag = build_dyadic_dag(rule90_terms(), k)
    height = 1 << k
    width = 2 * height - 1
    origin_index = height - 1  # x=0,t=0 in canvas origin
    bits, stats = eval_dag_bitboard(
        dag, dag.root, width=width, height=height, origin_index=origin_index
    )
    bits_info = program_bits_breakdown(dag)
    out = {
        "k": k,
        "height": height,
        "width": width,
        "program_nodes": bits_info["program_nodes"],
        "program_bits": bits_info["total_bits"],
        "canvas_total_bits": width * height,
        "final_set_bits": bits.bit_count(),
        "unfolded": unfolded_counts(dag),
        **stats,
    }
    assert out["node_evals"] == 1 + 3 * k
    assert out["bigint_shift_ops"] == 2 * k
    assert out["bigint_xor_ops"] == 2 * k
    assert out["unfolded"]["delta_leaves"] == 3 ** k
    return out
