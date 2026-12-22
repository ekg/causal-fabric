"""Exact theory core for compressed spacetime prediction (Round 7, lane 4).

Conventions
-----------
* Radius-one elementary CA on the infinite line over GF(2), zero-padded
  initial row w0 of length N: w0[j] = 0 for j not in [0, N-1].  The local
  rule uses the calibration convention
      f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1,
  with l = w_t[i-1], c = w_t[i], h = w_t[i+1].
* A straight-line program (SLP) G is a topological DAG of terminal bit nodes
  ('bit', v) and binary concatenations ('cat', a, b).  Its size g is the
  number of distinct nodes; its expansion is w0.  Hash-consing is allowed.
* A prediction instance is (G, i, T) with i an integer cell index and T a
  nonnegative integer in binary.  The output is the single bit w_T[i].
  Output-only queries are distinguished from materialising the full row
  (N bits) or a light-cone spacetime field ((T+1)^2 cone cells).
* Every object computed here is exact integer / Boolean / GF(2) arithmetic.
  No floating point, sampling, wall-clock timing or probabilistic claim is
  used.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

RULE_COUNT = 256
ALL_BITS = 0xFF


# ---------------------------------------------------------------------------
# Rule table, ANF, and structural predicates
# ---------------------------------------------------------------------------

def local_rule(rule: int, l: int, c: int, h: int) -> int:
    """Boolean local rule under the calibration convention."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def rule_truth_table(rule: int) -> Tuple[int, ...]:
    """Truth table indexed by 4*l + 2*c + h."""
    return tuple((rule >> k) & 1 for k in range(8))


def rule_anf(rule: int) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    """Return (monomial masks with coefficient 1, all 8 ANF coefficients).

    Monomial mask bits are 4=l, 2=c, 1=h; the coefficient for monomial S is
    the XOR of f(l,c,h) over all (l,c,h) in S (Mobius transform over GF(2)).
    """
    vals = rule_truth_table(rule)
    coeff = [0] * 8
    for mask in range(8):
        s = 0
        for sub in range(8):
            if sub & ~mask == 0:
                s ^= vals[sub]
        coeff[mask] = s
    return tuple(m for m in range(8) if coeff[m]), tuple(coeff)


def rule_degree(rule: int) -> int:
    """Algebraic degree over GF(2) of the local rule."""
    monomials, _ = rule_anf(rule)
    return max((m.bit_count() for m in monomials), default=0)


def variable_dependence(rule: int) -> str:
    """Sorted subset of 'lch' on which the local rule essentially depends."""
    out = []
    for var, ch in enumerate("lch"):
        dependent = False
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    xs = [l, c, h]
                    if xs[var] != 0:
                        continue
                    xs2 = xs[:]
                    xs2[var] = 1
                    if local_rule(rule, xs[0], xs[1], xs[2]) != local_rule(
                        rule, xs2[0], xs2[1], xs2[2]
                    ):
                        dependent = True
                        break
                if dependent:
                    break
            if dependent:
                break
        if dependent:
            out.append(ch)
    return "".join(out)


def is_affine(rule: int) -> bool:
    """True iff local rule is affine over GF(2), i.e. degree <= 1."""
    return rule_degree(rule) <= 1


def is_linear(rule: int) -> bool:
    """True iff local rule is GF(2)-linear (affine and f(0,0,0)=0)."""
    return is_affine(rule) and local_rule(rule, 0, 0, 0) == 0


def affine_constant_bit(rule: int) -> int:
    """Constant term f(0,0,0) of an affine rule (0 for linear rules)."""
    if not is_affine(rule):
        raise ValueError(f"rule {rule} is not affine")
    return local_rule(rule, 0, 0, 0)


def linear_part_of_affine(rule: int) -> int:
    """Rule number of the GF(2)-linear part L when f = L xor constant."""
    if not is_affine(rule):
        raise ValueError(f"rule {rule} is not affine")
    if local_rule(rule, 0, 0, 0) == 0:
        return rule
    return rule ^ ALL_BITS


def linear_terms(rule: int) -> Tuple[int, ...]:
    """Sorted Laurent exponents D with y_i = XOR_{d in D} x_{i-d}.

    l = x_{i-1} contributes +1, c = x_i contributes 0, h = x_{i+1}
    contributes -1.  Rule 170 -> (-1,), rule 204 -> (0,), rule 240 -> (1,),
    rule 90 -> (-1, 1), rule 150 -> (-1, 0, 1).  The zero rule has D=().
    """
    if not is_linear(rule):
        raise ValueError(f"rule {rule} is not linear")
    terms = []
    if local_rule(rule, 1, 0, 0):
        terms.append(1)
    if local_rule(rule, 0, 1, 0):
        terms.append(0)
    if local_rule(rule, 0, 0, 1):
        terms.append(-1)
    return tuple(sorted(terms))


def is_permutive(rule: int, variable: str) -> bool:
    """Local permutivity in 'l', 'c' or 'h' (binary: flipping input flips output)."""
    if variable == "l":
        return all(local_rule(rule, 0, c, h) != local_rule(rule, 1, c, h) for c in (0, 1) for h in (0, 1))
    if variable == "h":
        return all(local_rule(rule, l, c, 0) != local_rule(rule, l, c, 1) for l in (0, 1) for c in (0, 1))
    if variable == "c":
        return all(local_rule(rule, l, 0, h) != local_rule(rule, l, 1, h) for l in (0, 1) for h in (0, 1))
    raise ValueError(variable)


def is_monotone(rule: int) -> bool:
    """Coordinatewise monotone local Boolean rule."""
    for var in range(3):
        for mask in range(8):
            if (mask >> var) & 1:
                continue  # only compare x and x with var flipped 0->1
            lo = local_rule(rule, (mask >> 2) & 1, (mask >> 1) & 1, mask & 1)
            m2 = mask | (1 << var)
            hi = local_rule(rule, (m2 >> 2) & 1, (m2 >> 1) & 1, m2 & 1)
            if lo > hi:
                return False
    return True


def zero_preserving(rule: int) -> bool:
    return local_rule(rule, 0, 0, 0) == 0


def one_preserving(rule: int) -> bool:
    return local_rule(rule, 1, 1, 1) == 1


def self_dual(rule: int) -> bool:
    return all(
        local_rule(rule, l, c, h) ^ local_rule(rule, 1 - l, 1 - c, 1 - h) == 1
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )


def local_decision_tree_depth(rule: int) -> int:
    """Exact deterministic black-box query complexity of the 3-input local rule."""
    tt = rule_truth_table(rule)

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def solve(fixed: int, val: int) -> int:
        out = None
        constant = True
        for m in range(8):
            if (m & fixed) == val:
                o = tt[m]
                if out is None:
                    out = o
                elif o != out:
                    constant = False
                    break
        if constant:
            return 0
        best = 3
        for v in range(3):
            bit = 1 << (2 - v)  # l=4, c=2, h=1 in assignment index
            if fixed & bit:
                continue
            d = 1 + max(solve(fixed | bit, val), solve(fixed | bit, val | bit))
            best = min(best, d)
        return best

    return solve(0, 0)


# Named classes, all exact enumerations of the 256 elementary rules.
AFFINE_RULES: Tuple[int, ...] = tuple(r for r in range(RULE_COUNT) if is_affine(r))
LINEAR_RULES: Tuple[int, ...] = tuple(r for r in range(RULE_COUNT) if is_linear(r))
AFFINE_CONST_RULES: Tuple[int, ...] = tuple(r for r in AFFINE_RULES if not is_linear(r))
CONSTANT_RULES: Tuple[int, ...] = (0, 255)
LITERAL_RULES: Tuple[int, ...] = tuple(r for r in range(RULE_COUNT) if variable_dependence(r) in ("l", "c", "h"))
TRIVIAL_RULES: Tuple[int, ...] = tuple(sorted(set(CONSTANT_RULES) | set(LITERAL_RULES)))
AND_OR_RULES: Tuple[int, ...] = (128, 254, 192, 252, 136, 238, 160, 250)
# Rules that are spatially constant after at most two steps on every
# bi-infinite / zero-padded configuration (proved in notes Theorem 6).
NILPOTENT_TWO_RULES: Tuple[int, ...] = (0, 8, 64, 239, 253, 255)
NILPOTENT_TWO_VALUES: Dict[int, int] = {0: 0, 8: 0, 64: 0, 239: 1, 253: 1, 255: 1}

LINEAR_TERMS: Dict[int, Tuple[int, ...]] = {r: linear_terms(r) for r in LINEAR_RULES}


def classify_rules() -> Dict[str, Any]:
    """Exact structural partition and predicate lists for all 256 rules."""
    dep_classes: Dict[str, List[int]] = {}
    for r in range(RULE_COUNT):
        dep_classes.setdefault(variable_dependence(r), []).append(r)
    degree_classes: Dict[int, List[int]] = {}
    for r in range(RULE_COUNT):
        degree_classes.setdefault(rule_degree(r), []).append(r)

    affine_nonmonomial = tuple(
        r for r in AFFINE_RULES
        if r not in TRIVIAL_RULES and r not in CONSTANT_RULES
    )
    nonlinear = [r for r in range(RULE_COUNT) if not is_affine(r)]
    nilpotent_nonlinear = [r for r in NILPOTENT_TWO_RULES if not is_affine(r)]
    other_nonlinear = [
        r for r in nonlinear
        if r not in AND_OR_RULES and r not in NILPOTENT_TWO_RULES
    ]
    return {
        "counts": {
            "total": RULE_COUNT,
            "affine": len(AFFINE_RULES),
            "linear": len(LINEAR_RULES),
            "affine_with_constant": len(AFFINE_CONST_RULES),
            "constant": len(CONSTANT_RULES),
            "literal": len(LITERAL_RULES),
            "trivial_constant_or_literal": len(TRIVIAL_RULES),
            "affine_nonmonomial": len(affine_nonmonomial),
            "and_or_nonlinear": len(AND_OR_RULES),
            "nilpotent_two": len(NILPOTENT_TWO_RULES),
            "nilpotent_nonlinear": len(nilpotent_nonlinear),
            "nonlinear": len(nonlinear),
            "other_nonlinear": len(other_nonlinear),
            "partition_sum": (
                len(CONSTANT_RULES) + len(LITERAL_RULES) + len(affine_nonmonomial)
                + len(AND_OR_RULES) + len(nilpotent_nonlinear) + len(other_nonlinear)
            ),
        },
        "lists": {
            "affine": list(AFFINE_RULES),
            "linear": list(LINEAR_RULES),
            "affine_with_constant": list(AFFINE_CONST_RULES),
            "constant": list(CONSTANT_RULES),
            "literal": list(LITERAL_RULES),
            "trivial": list(TRIVIAL_RULES),
            "affine_nonmonomial": list(affine_nonmonomial),
            "and_or": list(AND_OR_RULES),
            "nilpotent_two": list(NILPOTENT_TWO_RULES),
            "nilpotent_nonlinear": nilpotent_nonlinear,
            "nonlinear": nonlinear,
            "other_nonlinear": other_nonlinear,
        },
        "dependence_classes": {k: dep_classes.get(k, []) for k in ("", "l", "c", "h", "lc", "lh", "ch", "lch")},
        "degree_classes": {str(k): v for k, v in sorted(degree_classes.items())},
        "permutive": {
            "left": [r for r in range(RULE_COUNT) if is_permutive(r, "l")],
            "right": [r for r in range(RULE_COUNT) if is_permutive(r, "h")],
            "center": [r for r in range(RULE_COUNT) if is_permutive(r, "c")],
            "both_left_right": [
                r for r in range(RULE_COUNT) if is_permutive(r, "l") and is_permutive(r, "h")
            ],
            "left_nonlinear": [
                r for r in range(RULE_COUNT) if is_permutive(r, "l") and not is_affine(r)
            ],
            "right_nonlinear": [
                r for r in range(RULE_COUNT) if is_permutive(r, "h") and not is_affine(r)
            ],
            "center_nonlinear": [
                r for r in range(RULE_COUNT) if is_permutive(r, "c") and not is_affine(r)
            ],
        },
        "monotone": [r for r in range(RULE_COUNT) if is_monotone(r)],
        "zero_preserving_count": sum(1 for r in range(RULE_COUNT) if zero_preserving(r)),
        "one_preserving_count": sum(1 for r in range(RULE_COUNT) if one_preserving(r)),
        "self_dual": [r for r in range(RULE_COUNT) if self_dual(r)],
    }


# ---------------------------------------------------------------------------
# Exact straight-line programs (SLP) and range summaries
# ---------------------------------------------------------------------------

class SLPBuilder:
    """Topological SLP builder with optional hash-consing."""

    def __init__(self, hash_cons: bool = True) -> None:
        self.nodes: List[Tuple[Any, ...]] = []
        self._intern: Dict[Tuple[Any, ...], int] = {}
        self.hash_cons = hash_cons
        self.root: Optional[int] = None

    def _add(self, node: Tuple[Any, ...]) -> int:
        if self.hash_cons and node in self._intern:
            return self._intern[node]
        idx = len(self.nodes)
        self.nodes.append(node)
        if self.hash_cons:
            self._intern[node] = idx
        return idx

    def bit(self, value: int) -> int:
        if value not in (0, 1):
            raise ValueError("terminal bit must be 0 or 1")
        return self._add(("bit", int(value)))

    def cat(self, a: int, b: int) -> int:
        if not (0 <= a < len(self.nodes) and 0 <= b < len(self.nodes)):
            raise ValueError("cat children must be existing earlier nodes")
        return self._add(("cat", a, b))

    def finish(self, root: Optional[int] = None) -> "SLP":
        r = self.root if root is None else root
        if r is None:
            raise ValueError("root not set")
        return SLP(tuple(self.nodes), r)


@dataclass(frozen=True)
class SLP:
    nodes: Tuple[Tuple[Any, ...], ...]
    root: int

    @property
    def g(self) -> int:
        return len(self.nodes)

    def __post_init__(self) -> None:
        if not self.nodes:
            raise ValueError("empty SLP")
        for idx, node in enumerate(self.nodes):
            if node[0] == "cat":
                _, a, b = node
                if not (0 <= a < idx and 0 <= b < idx):
                    raise ValueError("SLP is not topological")
            elif node[0] != "bit":
                raise ValueError(f"unknown node {node!r}")
        if not (0 <= self.root < len(self.nodes)):
            raise ValueError("bad root")


def slp_from_word(bits: Sequence[int], hash_cons: bool = True) -> SLP:
    """Balanced SLP for a short explicit word (terminal nodes shared)."""
    b = SLPBuilder(hash_cons=hash_cons)
    if not bits:
        raise ValueError("empty words are not used")
    level = [b.bit(int(x)) for x in bits]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                nxt.append(b.cat(level[i], level[i + 1]))
            else:
                nxt.append(level[i])
        level = nxt
    return b.finish(level[0])


def doubling_slp(terminal_bit: int, g: int) -> SLP:
    """Self-concatenation chain of g nodes: length 2^(g-1), all bits equal."""
    if g < 1:
        raise ValueError("g >= 1")
    b = SLPBuilder()
    node = b.bit(terminal_bit)
    for _ in range(g - 1):
        node = b.cat(node, node)
    return b.finish(node)


def alternating_doubling_slp(g: int, pattern: Sequence[int] = (0, 1)) -> SLP:
    """Base pattern then repeated self-concatenation; length len(pattern)*2^(g-base_g)."""
    if g < 2 or not pattern:
        raise ValueError("need g >= 2 and nonempty pattern")
    b = SLPBuilder()
    nodes = [b.bit(int(x)) for x in pattern]
    while len(nodes) > 1:
        nxt = []
        for i in range(0, len(nodes), 2):
            nxt.append(b.cat(nodes[i], nodes[i + 1]) if i + 1 < len(nodes) else nodes[i])
        nodes = nxt
    node = nodes[0]
    while len(b.nodes) < g:
        node = b.cat(node, node)
    return b.finish(node)


def fibonacci_slp(g: int) -> SLP:
    """Fibonacci-word grammar: u0=0, u1=1, u_i=cat(u_{i-1}, u_{i-2})."""
    if g < 2:
        raise ValueError("g >= 2")
    b = SLPBuilder()
    prev2 = b.bit(0)
    prev1 = b.bit(1)
    for _ in range(2, g):
        cur = b.cat(prev1, prev2)
        prev2, prev1 = prev1, cur
    return b.finish(prev1)


def slp_stats(slp: SLP) -> Dict[str, List[Any]]:
    """Length, depth, and exact aggregate summaries for every SLP node."""
    n = len(slp.nodes)
    length = [0] * n
    depth = [0] * n
    and_all = [True] * n
    or_all = [False] * n
    xor_all = [0] * n
    and_par = [[True, True] for _ in range(n)]
    or_par = [[False, False] for _ in range(n)]
    xor_par = [[0, 0] for _ in range(n)]
    count_par = [[0, 0] for _ in range(n)]
    for idx, node in enumerate(slp.nodes):
        if node[0] == "bit":
            v = int(node[1])
            length[idx] = 1
            depth[idx] = 1
            and_all[idx] = bool(v)
            or_all[idx] = bool(v)
            xor_all[idx] = v
            and_par[idx] = [bool(v), True]
            or_par[idx] = [bool(v), False]
            xor_par[idx] = [v, 0]
            count_par[idx] = [1, 0]
        else:
            _, a, b = node
            L = length[a]
            length[idx] = L + length[b]
            depth[idx] = 1 + max(depth[a], depth[b])
            and_all[idx] = and_all[a] and and_all[b]
            or_all[idx] = or_all[a] or or_all[b]
            xor_all[idx] = xor_all[a] ^ xor_all[b]
            # local parity flips when left length is odd
            flip = L & 1
            for p in (0, 1):
                q = p ^ flip
                and_par[idx][p] = and_par[a][p] and and_par[b][q]
                or_par[idx][p] = or_par[a][p] or or_par[b][q]
                xor_par[idx][p] = xor_par[a][p] ^ xor_par[b][q]
                count_par[idx][p] = count_par[a][p] + count_par[b][q]
    return {
        "length": length,
        "depth": depth,
        "and_all": and_all,
        "or_all": or_all,
        "xor_all": xor_all,
        "and_par": and_par,
        "or_par": or_par,
        "xor_par": xor_par,
        "count_par": count_par,
    }


def slp_expand(slp: SLP, max_cells: Optional[int] = None) -> List[int]:
    """Expand the SLP word.  Optional cap is for tests only."""
    stats = slp_stats(slp)
    total = stats["length"][slp.root]
    if max_cells is not None and total > max_cells:
        raise ValueError(f"expansion {total} exceeds cap {max_cells}")
    out: List[int] = []

    def rec(u: int) -> None:
        node = slp.nodes[u]
        if node[0] == "bit":
            out.append(int(node[1]))
        else:
            _, a, b = node
            rec(a)
            rec(b)

    rec(slp.root)
    return out


def slp_query_bit(slp: SLP, pos: int, count_visits: bool = False) -> Any:
    """Random-access query; zero-padded outside [0, N)."""
    stats = slp_stats(slp)
    N = stats["length"][slp.root]
    if pos < 0 or pos >= N:
        return (0, 0) if count_visits else 0
    visits = 0
    u = slp.root
    p = pos
    while True:
        visits += 1
        node = slp.nodes[u]
        if node[0] == "bit":
            val = int(node[1])
            return (val, visits) if count_visits else val
        _, a, b = node
        la = stats["length"][a]
        if p < la:
            u = a
        else:
            p -= la
            u = b


def slp_range_query(
    slp: SLP,
    lo: int,
    hi: int,
    op: str = "and",
    parity: Optional[int] = None,
) -> Tuple[Any, int]:
    """Exact aggregate over positions j in [lo, hi) with j mod 2 == parity.

    op in {'and', 'or', 'xor'}; parity None means all positions.  Identity for
    an empty selected set: AND -> True, OR -> False, XOR -> 0.  The second
    return value is the number of inspected grammar-node occurrences.
    """
    if op not in ("and", "or", "xor"):
        raise ValueError(op)
    if parity not in (None, 0, 1):
        raise ValueError(parity)
    if hi <= lo:
        return (True if op == "and" else False if op == "or" else 0), 0
    stats = slp_stats(slp)
    lengths = stats["length"]
    identity = True if op == "and" else False if op == "or" else 0
    visits = 0

    def full_value(u: int, off: int) -> Any:
        if parity is None:
            return stats[f"{op}_all"][u]
        local_p = parity ^ (off & 1)
        return stats[f"{op}_par"][u][local_p]

    def rec(u: int, off: int) -> Any:
        nonlocal visits
        end = off + lengths[u]
        if end <= lo or hi <= off:
            return identity
        visits += 1
        if lo <= off and end <= hi:
            return full_value(u, off)
        node = slp.nodes[u]
        if node[0] == "bit":
            # integer interval overlapping a length-one node must contain it
            return full_value(u, off)
        _, a, b = node
        left = rec(a, off)
        right = rec(b, off + lengths[a])
        if op == "and":
            return left and right
        if op == "or":
            return left or right
        return left ^ right

    val = rec(slp.root, 0)
    return val, visits


# ---------------------------------------------------------------------------
# Light-cone costs and exact local simulation
# ---------------------------------------------------------------------------

def cone_intersection_size(N: int, i: int, T: int) -> int:
    """Number of initial row cells in [i-T, i+T] intersected with [0,N-1]."""
    if N <= 0:
        return 0
    lo = max(0, i - T)
    hi = min(N - 1, i + T)
    return max(0, hi - lo + 1)


def cone_costs(N: int, i: int, T: int) -> Dict[str, int]:
    """Exact naive light-cone work and output-field sizes."""
    return {
        "cone_field_cells": (T + 1) ** 2,
        "cone_rule_evaluations": T ** 2,
        "initial_row_queries": cone_intersection_size(N, i, T),
        "rectangle_field_cells": (T + 1) * (2 * T + 1),
        "whole_row_output_bits": N,
    }


def simulate_cell_cone(rule: int, T: int, i: int, get_bit: Callable[[int], int]) -> Tuple[int, int]:
    """Exact triangular light-cone simulation; returns (value, rule evals).

    Only positions inside the causal cone of (i, T) are touched; the initial
    row is provided by get_bit (zero-padded).  Cost is exactly T^2 rule
    evaluations and 2T+1 initial calls.
    """
    if T < 0:
        raise ValueError("T >= 0")
    cur = [get_bit(i - T + k) for k in range(2 * T + 1)]
    evals = 0
    for _ in range(T):
        m = len(cur) - 2
        nxt = [0] * m
        for j in range(m):
            nxt[j] = local_rule(rule, cur[j], cur[j + 1], cur[j + 2])
            evals += 1
        cur = nxt
    return cur[0], evals


def word_get_bit(word: Sequence[int], pos: int) -> int:
    return int(word[pos]) if 0 <= pos < len(word) else 0


# ---------------------------------------------------------------------------
# Closed-form predictions for proved families
# ---------------------------------------------------------------------------

def predict_trivial(rule: int, T: int, i: int, slp: SLP) -> int:
    """Exact prediction for the 8 constant/literal rules (all T >= 0)."""
    if T < 0:
        raise ValueError("T >= 0")
    bit = lambda p: slp_query_bit(slp, p)
    if T == 0:
        return bit(i)
    if rule == 0:
        return 0
    if rule == 255:
        return 1
    if rule == 204:  # c
        return bit(i)
    if rule == 51:   # not c
        return bit(i) ^ (T & 1)
    if rule == 240:  # l
        return bit(i - T)
    if rule == 15:   # not l
        return bit(i - T) ^ (T & 1)
    if rule == 170:  # h
        return bit(i + T)
    if rule == 85:   # not h
        return bit(i + T) ^ (T & 1)
    raise ValueError(f"rule {rule} is not trivial")


def predict_and_or_cell(rule: int, T: int, i: int, slp: SLP) -> Tuple[int, int]:
    """Exact prediction for the 8 associative AND/OR cone rules; O(g) visits."""
    if T < 0:
        raise ValueError("T >= 0")
    N = slp_stats(slp)["length"][slp.root]

    def and_interval(lo: int, hi: int, parity: Optional[int] = None) -> Tuple[int, int]:
        # zero-padded AND: any out-of-row position makes the conjuction 0
        if lo < 0 or hi >= N:
            return 0, 0
        val, visits = slp_range_query(slp, lo, hi + 1, op="and", parity=parity)
        return int(val), visits

    def or_interval(lo: int, hi: int, parity: Optional[int] = None) -> Tuple[int, int]:
        # clamp to row; zero padding does not affect OR
        lo2 = max(lo, 0)
        hi2 = min(hi, N - 1)
        if lo2 > hi2:
            return 0, 0
        val, visits = slp_range_query(slp, lo2, hi2 + 1, op="or", parity=parity)
        return int(val), visits

    if rule == 128:  # l AND c AND h: interval [i-T, i+T]
        return and_interval(i - T, i + T)
    if rule == 254:  # l OR c OR h
        return or_interval(i - T, i + T)
    if rule == 192:  # l AND c: interval [i-T, i]
        return and_interval(i - T, i)
    if rule == 252:  # l OR c
        return or_interval(i - T, i)
    if rule == 136:  # c AND h: interval [i, i+T]
        return and_interval(i, i + T)
    if rule == 238:  # c OR h
        return or_interval(i, i + T)
    if rule == 160:  # l AND h: progression i-T+2s, s=0..T, parity (i+T)&1
        if i - T < 0 or i + T >= N:
            return 0, 0
        val, visits = slp_range_query(slp, i - T, i + T + 1, op="and", parity=(i + T) & 1)
        return int(val), visits
    if rule == 250:  # l OR h
        par = (i + T) & 1
        lo = max(i - T, 0)
        hi = min(i + T, N - 1)
        if lo > hi:
            return 0, 0
        # adjust to positions of parity par in [lo, hi]
        if (lo & 1) != par:
            lo += 1
        if (hi & 1) != par:
            hi -= 1
        if lo > hi:
            return 0, 0
        val, visits = slp_range_query(slp, lo, hi + 1, op="or", parity=par)
        return int(val), visits
    raise ValueError(f"rule {rule} is not in the AND/OR class")


def predict_nilpotent_two(rule: int, T: int, i: int, slp: SLP) -> int:
    """Exact prediction for {0,8,64,239,253,255} for all T >= 0."""
    if T < 0:
        raise ValueError("T >= 0")
    if T == 0:
        return slp_query_bit(slp, i)
    if rule == 0:
        return 0
    if rule == 255:
        return 1
    if rule in (8, 64, 239, 253):
        if T >= 2:
            return NILPOTENT_TWO_VALUES[rule]
        # T == 1: local application of the rule to the three queried cells
        l = slp_query_bit(slp, i - 1)
        c = slp_query_bit(slp, i)
        h = slp_query_bit(slp, i + 1)
        return local_rule(rule, l, c, h)
    raise ValueError(f"rule {rule} is not in the nilpotent-two class")


# ---------------------------------------------------------------------------
# Additive / affine algebra over GF(2)
# ---------------------------------------------------------------------------

def affine_constant_at_time(rule_affine: int, T: int) -> int:
    """Exact global offset c_T for the affine rule f = L xor 1.

    c_0 = 0; c_{t+1} = lambda*c_t xor 1, where lambda = L(1,1,1).
    Closed form: lambda=0 -> c_0=0, c_T=1 for T>=1; lambda=1 -> c_T=T mod 2.
    """
    if not is_affine(rule_affine):
        raise ValueError("not affine")
    c1 = affine_constant_bit(rule_affine)
    if c1 == 0:
        return 0
    linear = linear_part_of_affine(rule_affine)
    lam = local_rule(linear, 1, 1, 1)
    if lam == 0:
        return 0 if T == 0 else 1
    return T & 1


def gf2_mul(poly_a: Dict[int, int], poly_b: Dict[int, int]) -> Dict[int, int]:
    """Exact GF(2) Laurent polynomial product, sparse dict exponent -> 1."""
    out: Dict[int, int] = {}
    for ea in poly_a:
        for eb in poly_b:
            e = ea + eb
            if e in out:
                del out[e]
            else:
                out[e] = 1
    return out


def power_polynomial(linear_rule: int, T: int) -> Dict[int, int]:
    """Sparse GF(2) polynomial p(S)^T for any linear rule (small T use)."""
    if T < 0:
        raise ValueError("T >= 0")
    terms = linear_terms(linear_rule)
    if not terms:
        return {0: 1} if T == 0 else {}
    res: Dict[int, int] = {0: 1}
    for k in range(T.bit_length()):
        if (T >> k) & 1:
            scale = 1 << k
            factor = {d * scale: 1 for d in terms}
            res = gf2_mul(res, factor)
    return res


def coefficient_of_power(linear_rule: int, T: int, d: int) -> int:
    """[S^d] p(S)^T over GF(2), exact via a 2-state carry digit DP.

    Write p(S) = S^{m} q(S) with m = min(D) and q terms in {0,1,2} (radius
    one).  Then [S^d] p^T = [S^{d - mT}] q^T.  Since
    q(S)^T = prod_{k: bit_k(T)=1} q(S^{2^k}), a coefficient is the parity of
    choices e_k in supp(q) with sum e_k 2^k = target.  Processing bits LSB
    first only the carry 0/1 is needed because e_k <= 2.
    """
    terms = linear_terms(linear_rule)
    if T < 0:
        raise ValueError("T >= 0")
    if not terms:
        return 1 if (T == 0 and d == 0) else 0
    min_d = min(terms)
    q_terms = tuple(x - min_d for x in terms)
    target = d - min_d * T
    if target < 0:
        return 0
    bits = max(T.bit_length(), target.bit_length()) + 2
    dp: Dict[int, int] = {0: 1}
    for k in range(bits):
        t_bit = (T >> k) & 1
        m_bit = (target >> k) & 1
        allowed = q_terms if t_bit else (0,)
        ndp: Dict[int, int] = {}
        for carry, parity in dp.items():
            for e in allowed:
                s = e + carry
                if (s & 1) == m_bit:
                    nc = s >> 1
                    ndp[nc] = ndp.get(nc, 0) ^ parity
        dp = ndp
        if not dp:
            return 0
    return dp.get(0, 0)


def support_size_closed_form(linear_rule: int, T: int) -> Optional[int]:
    """Proved closed form where available; None otherwise (e.g. Rule 150 general T)."""
    terms = linear_terms(linear_rule)
    if T < 0:
        raise ValueError("T >= 0")
    if not terms:
        return 1 if T == 0 else 0
    if len(terms) == 1:
        return 1
    if len(terms) == 2:
        return 1 << T.bit_count()
    if linear_rule == 150:
        # full dyadic block T = 2^k - 1: support = (4*2^k - (-1)^k)/3
        t_plus = T + 1
        if t_plus > 0 and (t_plus & (t_plus - 1)) == 0:
            k = t_plus.bit_length() - 1
            return (4 * (1 << k) - (1 if k % 2 == 0 else -1)) // 3
    return None


def linear_cell_sum_by_cone(linear_rule: int, T: int, i: int, slp: SLP) -> int:
    """Exact linear prediction by iterating row cells in the dependency interval.

    Cost: O(g * M + M log T) where M = dependency interval intersect row.
    Used for finite verification and as the exact query-based upper bound.
    """
    if T < 0:
        raise ValueError("T >= 0")
    terms = linear_terms(linear_rule)
    if not terms:
        return 0
    N = slp_stats(slp)["length"][slp.root]
    min_d, max_d = min(terms), max(terms)
    # W_T = p^T W_0; coefficient at i uses w0[i-d] for d in [min_d*T, max_d*T]
    j_lo = max(0, i - max_d * T)
    j_hi = min(N - 1, i - min_d * T)
    if j_lo > j_hi:
        return 0
    out = 0
    for j in range(j_lo, j_hi + 1):
        if coefficient_of_power(linear_rule, T, i - j):
            out ^= slp_query_bit(slp, j)
    return out


def predict_affine(rule_affine: int, T: int, i: int, slp: SLP) -> int:
    """Exact affine prediction = linear part prediction xor offset c_T."""
    if not is_affine(rule_affine):
        raise ValueError("not affine")
    if T == 0:
        return slp_query_bit(slp, i)
    linear = linear_part_of_affine(rule_affine)
    # monomial linear parts are already handled by predict_trivial in dispatch,
    # but keep this function exact for every affine rule.
    val = linear_cell_sum_by_cone(linear, T, i, slp)
    return val ^ affine_constant_at_time(rule_affine, T)


def predict_rule(rule: int, T: int, i: int, slp: SLP) -> int:
    """Exact prediction for all rules with proved poly(g, log N, log T) algorithms.

    Covered: all 8 trivial/literal rules, all 8 AND/OR cone rules, all 6
    nilpotent-by-2 rules, and (via exact coefficient enumeration) all 16
    affine rules on rows where the dependency interval is affordable.  For
    the remaining nonlinear rules this lane proves no generic polynomial
    algorithm; callers should use simulate_cell_cone for small exact checks.
    """
    if T < 0:
        raise ValueError("T >= 0")
    if T == 0:
        return slp_query_bit(slp, i)
    if rule in TRIVIAL_RULES:
        return predict_trivial(rule, T, i, slp)
    if rule in AND_OR_RULES:
        return predict_and_or_cell(rule, T, i, slp)[0]
    if rule in NILPOTENT_TWO_RULES:
        return predict_nilpotent_two(rule, T, i, slp)
    if is_affine(rule):
        return predict_affine(rule, T, i, slp)
    raise ValueError(f"no proved compressed-prediction algorithm for rule {rule}")


# ---------------------------------------------------------------------------
# Exact algebraic degree / dependency truth tables (bit-parallel)
# ---------------------------------------------------------------------------

def _variable_bitsets(n: int) -> Tuple[List[int], int]:
    """Truth-table bitsets for n variables; bit mask indexes assignments."""
    total = 1 << n
    all_ones = (1 << total) - 1
    bitsets = []
    for k in range(n):
        block = (1 << (1 << k)) - 1
        v = 0
        start = 1 << k
        step = 1 << (k + 1)
        while start < total:
            v |= block << start
            start += step
        bitsets.append(v)
    return bitsets, all_ones


def _local_rule_bitset(rule: int, L: int, C: int, H: int, all_ones: int) -> int:
    monomials, _ = rule_anf(rule)
    out = 0
    for mask in monomials:
        term = all_ones
        if mask & 4:
            term &= L
        if mask & 2:
            term &= C
        if mask & 1:
            term &= H
        out ^= term
    return out


def cell_truth_table_analysis(rule: int, T: int) -> Dict[str, Any]:
    """Exact ANF degree and dependency positions of w_T[0] over cone variables.

    Variables are initial cells at positions -T, -T+1, ..., T (n=2T+1).
    Returns exact algebraic degree, number of relevant variables, relevant
    relative positions, constant value, ANF monomial count and truth table
    bit count.  Cap: intended for T <= 7 (truth-table bits 2^(2T+1)).
    """
    if T < 0:
        raise ValueError("T >= 0")
    n = 2 * T + 1
    total = 1 << n
    var_bits, all_ones = _variable_bitsets(n)
    cur = list(var_bits)
    for _ in range(T):
        m = len(cur) - 2
        nxt = [0] * m
        for j in range(m):
            nxt[j] = _local_rule_bitset(rule, cur[j], cur[j + 1], cur[j + 2], all_ones)
        cur = nxt
    tt = cur[0]
    arr = bytearray(total)
    for mask in range(total):
        arr[mask] = (tt >> mask) & 1
    for i in range(n):
        step = 1 << i
        for mask in range(total):
            if mask & step:
                arr[mask] ^= arr[mask ^ step]
    degree = 0
    monomial_count = 0
    used_var_mask = 0
    for mask in range(total):
        if arr[mask]:
            monomial_count += 1
            degree = max(degree, mask.bit_count())
            used_var_mask |= mask
    positions = [k - T for k in range(n) if (used_var_mask >> k) & 1]
    return {
        "rule": rule,
        "T": T,
        "n_variables": n,
        "degree": degree,
        "relevant_variable_count": len(positions),
        "relevant_positions": positions,
        "constant_value": tt & 1,
        "anf_monomial_count": monomial_count,
        "truth_table_bits": total,
    }
