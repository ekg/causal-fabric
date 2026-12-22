"""Round-7B lane-9 exact benchmark core.

Elementary CA rules follow the repository calibration convention

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

with closed-ring dynamics and 1D binary-concatenation SLPs for the initial row.

Everything is exact integer/Boolean arithmetic.  The cost model is declared
componentwise (node visits, point queries, rule evaluations, bit operations,
index/loop operations, memory bits) so no wall-clock or vague scalar is used as
a certificate.  Ratios are exact integer pairs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

Bit = int
Row = Tuple[int, ...]

VARIABLES = ("l", "c", "h")  # variable order used only for descriptions
VARIABLE_MASKS = (4, 2, 1)  # truth-table index bits: l=bit2, c=bit1, h=bit0
VARIABLE_TRUTH_MASKS = {"l": 4, "c": 2, "h": 1}


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Local rule helpers
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def rule_truth_table(rule: int) -> Tuple[int, ...]:
    return tuple(
        rule_bit(rule, (idx >> 2) & 1, (idx >> 1) & 1, idx & 1)
        for idx in range(8)
    )


def affine_form(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (a, b, c, d) with f(l,c,h)=a*l xor b*c xor c*h xor d, or None."""
    d = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ d
    b = rule_bit(rule, 0, 1, 0) ^ d
    c = rule_bit(rule, 0, 0, 1) ^ d
    for l in (0, 1):
        for centre in (0, 1):
            for right in (0, 1):
                if rule_bit(rule, l, centre, right) != (
                    (a * l) ^ (b * centre) ^ (c * right) ^ d
                ):
                    return None
    return (a, b, c, d)


def dependence_variables(rule: int) -> Tuple[str, ...]:
    tt = rule_truth_table(rule)
    deps: List[str] = []
    for var, mask in zip(VARIABLES, VARIABLE_MASKS):
        differs = False
        for idx in range(8):
            if not (idx & mask):
                if tt[idx] != tt[idx | mask]:
                    differs = True
                    break
        if differs:
            deps.append(var)
    return tuple(deps)


def direct_rule_info(rule: int) -> Optional[Dict[str, object]]:
    """Classify constant and single-input rules usable by an O(1) direct query."""
    deps = dependence_variables(rule)
    tt = rule_truth_table(rule)
    if len(deps) == 0:
        value = tt[0]
        if any(v != value for v in tt):
            raise AssertionError("constant classification failure")
        return {"kind": "constant", "value": value, "spatial_offset": 0, "negate": 0}
    if len(deps) == 1:
        var = deps[0]
        offset_by_var = {"l": -1, "c": 0, "h": 1}
        offset = offset_by_var[var]
        # Value when all inputs are zero is the complement bit e.
        e = tt[0]
        # Check f(l,c,h) = <var> xor e on all 8 entries.
        for idx in range(8):
            bit = 1 if (idx & VARIABLE_TRUTH_MASKS[var]) else 0
            if tt[idx] != (bit ^ e):
                raise AssertionError("single-input rule is not affine projection")
        return {
            "kind": "single_input",
            "variable": var,
            "spatial_offset": offset,
            "negate": e,
            "value": None,
        }
    return None



def anf_coefficients(rule: int) -> Tuple[int, ...]:
    """Algebraic normal form coefficients over GF(2), indexed by monomial mask.

    Truth-table index bits are (l=4, c=2, h=1), so monomial masks use the same
    convention: bit 0 = h, bit 1 = c, bit 2 = l.
    """
    coeffs = list(rule_truth_table(rule))
    for i in range(3):
        for mask in range(8):
            if mask & (1 << i):
                coeffs[mask] ^= coeffs[mask ^ (1 << i)]
    return tuple(coeffs)


def anf_profile(rule: int) -> Dict[str, object]:
    coeffs = anf_coefficients(rule)
    terms = [mask for mask, val in enumerate(coeffs) if val]
    degrees = [mask.bit_count() for mask in terms]
    degree = max(degrees) if degrees else 0
    and_ops = sum(max(0, m.bit_count() - 1) for m in terms)
    xor_ops = max(0, len(terms) - 1)
    return {
        "coefficients": coeffs,
        "terms": tuple(terms),
        "term_count": len(terms),
        "degree": degree,
        "and_ops": and_ops,
        "xor_ops": xor_ops,
        "gate_ops": and_ops + xor_ops,
    }


def anf_gate_ops(rule: int) -> int:
    return int(anf_profile(rule)["gate_ops"])  # type: ignore[arg-type]


def one_sided_side(rule: int) -> Optional[str]:
    deps = dependence_variables(rule)
    if len(deps) == 0:
        return "both"
    if "l" not in deps:
        return "right"
    if "h" not in deps:
        return "left"
    return None


# ---------------------------------------------------------------------------
# Local time-t maps and exhaustive window identities
# ---------------------------------------------------------------------------


def time_local_map(rule: int, t: int) -> Tuple[int, ...]:
    """Truth table of the radius-t local map F^t on 2t+1 bit windows.

    Window bit positions 0..2t correspond to offsets -t..+t from the centre.
    Index bit j (0 <= j <= 2t) is window position j.  The returned tuple is
    indexed by the little-endian bit mask of the window bits.
    """
    if t < 0:
        raise ValueError("time must be non-negative")
    if t == 0:
        return (0, 1)
    tt = rule_truth_table(rule)
    width = 2 * t + 1
    out: List[int] = []
    for idx in range(1 << width):
        row = [(idx >> j) & 1 for j in range(width)]
        for _ in range(t):
            row = [
                tt[(row[i - 1] << 2) | (row[i] << 1) | row[i + 1]]
                for i in range(1, len(row) - 1)
            ]
        out.append(row[0])
    return tuple(out)


def verify_relation_windows(rule: int, t: int, s: int, d: int) -> Dict[str, object]:
    """Exhaustively check F^t(x)[i] = F^s(x)[i+d] on all windows of radius t.

    Here a window of width 2t+1 carries positions -t..+t relative to the target
    cell i; ``d`` is the spatial offset of the right-hand target cell i+d.
    The check ranges over every binary window of width 2t+1, which is exact for
    the infinite-line radius-1 CA map identity because F^t is radius-t local.
    """
    if not (0 <= s < t):
        raise ValueError("require 0 <= s < t")
    if abs(d) > t - s:
        return {"ok": False, "windows_checked": 0, "reason": "offset_out_of_range"}
    gt = time_local_map(rule, t)
    gs = time_local_map(rule, s)
    width = 2 * t + 1
    sub_width = 2 * s + 1
    lo = t + d - s
    hi = t + d + s + 1
    if lo < 0 or hi > width:
        return {"ok": False, "windows_checked": 0, "reason": "subwindow_out_of_range"}
    for idx in range(1 << width):
        if s == 0:
            expected = (idx >> lo) & 1
        else:
            sub = 0
            for k in range(sub_width):
                if (idx >> (lo + k)) & 1:
                    sub |= 1 << k
            expected = gs[sub]
        if gt[idx] != expected:
            return {
                "ok": False,
                "windows_checked": idx + 1,
                "first_failure_index": idx,
            }
    return {"ok": True, "windows_checked": 1 << width, "t": t, "s": s, "d": d}


FOLD_NAMES = ("and_all", "or_all", "and_right", "and_left", "or_right", "or_left")


def fold_positions(fold_name: str, t: int) -> Tuple[int, ...]:
    """Window positions (0..2t, centre at t) folded by a monotone fold rule."""
    if fold_name in ("and_all", "or_all"):
        return tuple(range(0, 2 * t + 1))
    if fold_name in ("and_right", "or_right"):
        return tuple(range(t, 2 * t + 1))
    if fold_name in ("and_left", "or_left"):
        return tuple(range(0, t + 1))
    raise ValueError(f"unknown fold name {fold_name!r}")


def fold_offsets(fold_name: str, t: int) -> Tuple[int, ...]:
    """Offsets relative to the target cell for a monotone fold rule."""
    return tuple(pos - t for pos in fold_positions(fold_name, t))


def fold_expected_map(fold_name: str, t: int) -> Tuple[int, ...]:
    width = 2 * t + 1
    positions = fold_positions(fold_name, t)
    is_and = fold_name.startswith("and_")
    out: List[int] = []
    for idx in range(1 << width):
        vals = [(idx >> p) & 1 for p in positions]
        out.append(1 if (all(vals) if is_and else any(vals)) else 0)
    return tuple(out)


def verify_fold_windows(t_max: int) -> Dict[str, object]:
    """Exhaustively verify the fold families for every matching rule at t<=t_max.

    Returns per-rule verification results; a rule is accepted only if every
    window check up to ``t_max`` passes for its t=1 candidate formula.
    """
    per_rule: Dict[int, Dict[str, object]] = {}
    total_windows = 0
    candidate_rules: List[int] = []
    for rule in range(256):
        gt1 = time_local_map(rule, 1)
        match = None
        for name in FOLD_NAMES:
            if gt1 == fold_expected_map(name, 1):
                match = name
                break
        if match is None:
            continue
        candidate_rules.append(rule)
        ok = True
        checks = 0
        first_failure: Optional[int] = None
        for t in range(1, t_max + 1):
            width = 2 * t + 1
            gt = time_local_map(rule, t)
            expected = fold_expected_map(match, t)
            checks += 1 << width
            if gt != expected:
                ok = False
                first_failure = t
                break
        total_windows += checks
        if ok:
            per_rule[rule] = {
                "fold": match,
                "t_max": t_max,
                "windows_checked": checks,
                "ok": True,
            }
    return {
        "candidate_rules_at_t1": candidate_rules,
        "rules": [dict(rule=r, **per_rule[r]) for r in sorted(per_rule)],
        "rule_names": {str(r): per_rule[r]["fold"] for r in sorted(per_rule)},
        "total_windows_checked": total_windows,
        "t_max": t_max,
        "failures": 0,
    }


def find_finite_relation(rule: int, t_cap: int) -> Optional[Dict[str, object]]:
    """Find the lexicographically first verified F^t = S^d F^s with 1<=t<=t_cap."""
    for t in range(1, t_cap + 1):
        gt = time_local_map(rule, t)
        width = 2 * t + 1
        for s in range(0, t):
            gs = time_local_map(rule, s)
            sub_width = 2 * s + 1
            for d in range(-(t - s), t - s + 1):
                lo = t + d - s
                hi = t + d + s + 1
                if lo < 0 or hi > width:
                    continue
                ok = True
                for idx in range(1 << width):
                    if s == 0:
                        expected = (idx >> lo) & 1
                    else:
                        sub = 0
                        for k in range(sub_width):
                            if (idx >> (lo + k)) & 1:
                                sub |= 1 << k
                        expected = gs[sub]
                    if gt[idx] != expected:
                        ok = False
                        break
                if ok:
                    return {
                        "t": t,
                        "s": s,
                        "d": d,
                        "delta": t - s,
                        "windows_checked": 1 << width,
                        "ok": True,
                    }
    return None


def classify_rule(rule: int, relation_t_cap: int = 5, fold_t_max: int = 5) -> Dict[str, object]:
    """Exact structural classification of one elementary rule (bounded caps)."""
    affine = affine_form(rule)
    anf = anf_profile(rule)
    deps = dependence_variables(rule)
    direct = direct_rule_info(rule)
    fold_ver = verify_fold_windows_for_rule(rule, fold_t_max)
    relation = find_finite_relation(rule, relation_t_cap)
    return {
        "rule": rule,
        "truth_table": rule_truth_table(rule),
        "depends_on": deps,
        "one_sided": one_sided_side(rule),
        "affine_form": affine,
        "is_affine": affine is not None,
        "is_homogeneous_linear": affine is not None and affine[3] == 0,
        "is_affine_with_offset": affine is not None and affine[3] == 1,
        "anf_degree": anf["degree"],
        "anf_term_count": anf["term_count"],
        "anf_terms": anf["terms"],
        "anf_and_ops": anf["and_ops"],
        "anf_xor_ops": anf["xor_ops"],
        "anf_gate_ops": anf["gate_ops"],
        "direct": direct,
        "fold": fold_ver["fold"] if fold_ver else None,
        "fold_windows_checked": fold_ver["windows_checked"] if fold_ver else 0,
        "finite_relation": relation,
        "relation_t_cap": relation_t_cap,
        "fold_t_max": fold_t_max,
        "has_certified_shortcut": (
            direct is not None
            or fold_ver is not None
            or relation is not None
            or affine is not None
        ),
    }


def verify_fold_windows_for_rule(rule: int, t_max: int) -> Optional[Dict[str, object]]:
    gt1 = time_local_map(rule, 1)
    match = None
    for name in FOLD_NAMES:
        if gt1 == fold_expected_map(name, 1):
            match = name
            break
    if match is None:
        return None
    checks = 0
    for t in range(1, t_max + 1):
        width = 2 * t + 1
        checks += 1 << width
        if time_local_map(rule, t) != fold_expected_map(match, t):
            return None
    return {"fold": match, "t_max": t_max, "windows_checked": checks, "ok": True}


# ---------------------------------------------------------------------------
# 1D SLP grammar (same declared serialization as Round-6 query bounds)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit" or "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP1Grammar:
    """Hash-consed binary concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._index: Dict[Tuple[object, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, value: int) -> int:
        value = int(value) & 1
        if value in self._bits:
            return self._bits[value]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "bit", 1, bit=value))
        self._bits[value] = nid
        return nid

    def cat(self, left: int, right: int) -> int:
        key = ("cat", left, right)
        if key in self._index:
            return self._index[key]
        nl, nr = self.nodes[left], self.nodes[right]
        nid = len(self.nodes)
        self.nodes.append(
            SLPNode(nid, "cat", nl.length + nr.length, left=left, right=right)
        )
        self._index[key] = nid
        return nid

    def power2(self, node: int, exponent: int) -> int:
        cur = node
        for _ in range(exponent):
            cur = self.cat(cur, cur)
        return cur

    def from_word_balanced(self, word: Sequence[int]) -> int:
        if not word:
            raise ValueError("empty word")
        memo: Dict[Tuple[int, int], int] = {}

        def build(lo: int, hi: int) -> int:
            key = (lo, hi)
            if key in memo:
                return memo[key]
            if hi - lo == 1:
                node = self.bit(word[lo])
            else:
                mid = (lo + hi) // 2
                node = self.cat(build(lo, mid), build(mid, hi))
            memo[key] = node
            return node

        self.root = build(0, len(word))
        return self.root

    def from_word_leftfold(self, word: Sequence[int]) -> int:
        if not word:
            raise ValueError("empty word")
        cur = self.bit(word[0])
        for value in word[1:]:
            cur = self.cat(cur, self.bit(value))
        self.root = cur
        return self.root

    def from_periodic_alternating(self, n: int) -> int:
        if n % 2 != 0 or n <= 0:
            raise ValueError("alternating periodic grammar requires even positive length")
        pair = self.cat(self.bit(0), self.bit(1))
        repeats = n // 2
        if repeats & (repeats - 1) != 0:
            # General binary exponentiation of repeated blocks; keep only used
            # powers.  Used for grammar robustness outside power-of-two sizes.
            powers = [pair]
            while (1 << len(powers)) <= repeats:
                powers.append(self.cat(powers[-1], powers[-1]))
            result = -1
            bit_index = 0
            remaining = repeats
            while remaining:
                if remaining & 1:
                    result = (
                        powers[bit_index]
                        if result == -1
                        else self.cat(result, powers[bit_index])
                    )
                remaining >>= 1
                bit_index += 1
            self.root = result
        else:
            self.root = self.power2(pair, repeats.bit_length() - 1)
        return self.root

    def from_constant(self, n: int, value: int) -> int:
        if n <= 0:
            raise ValueError("length must be positive")
        node = self.bit(value)
        if n & (n - 1) == 0:
            self.root = self.power2(node, n.bit_length() - 1)
        else:
            word = tuple(value for _ in range(n))
            self.root = self.from_word_balanced(word)
        return self.root

    def reachable_node_ids(self) -> List[int]:
        if self.root < 0:
            return []
        seen = set()
        stack = [self.root]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            node = self.nodes[i]
            if node.op == "cat":
                stack.append(node.left)
                stack.append(node.right)
        return sorted(seen)

    def depth_nodes(self) -> int:
        if self.root < 0:
            return 0
        memo: Dict[int, int] = {}

        def rec(i: int) -> int:
            if i in memo:
                return memo[i]
            node = self.nodes[i]
            val = 1 if node.op == "bit" else 1 + max(rec(node.left), rec(node.right))
            memo[i] = val
            return val

        return rec(self.root)

    def program_bits(self) -> Dict[str, int]:
        if self.root < 0:
            raise ValueError("empty grammar")
        g = len(self.nodes)
        ref = max(1, ceil_log2(g))
        node_bits = 0
        for node in self.nodes:
            if node.op == "bit":
                node_bits += 2 + 1
            else:
                node_bits += 2 + 2 * ref
        root = self.nodes[self.root]
        length_header = ceil_log2(root.length + 1)
        total = node_bits + ref + length_header
        reachable = self.reachable_node_ids()
        return {
            "node_count": g,
            "reachable_node_count": len(reachable),
            "all_nodes_reachable": len(reachable) == g,
            "ref_bits": ref,
            "node_bits": node_bits,
            "root_ref_bits": ref,
            "length_header_bits": length_header,
            "program_bits": total,
            "expanded_length": root.length,
            "explicit_bits": root.length,
        }

    def point_query(self, pos: int) -> Tuple[int, int]:
        if self.root < 0:
            raise ValueError("empty grammar")
        root = self.nodes[self.root]
        if not (0 <= pos < root.length):
            raise IndexError(pos)
        i = self.root
        p = pos
        visits = 0
        while True:
            visits += 1
            node = self.nodes[i]
            if node.op == "bit":
                return node.bit, visits
            left = self.nodes[node.left]
            if p < left.length:
                i = node.left
            else:
                p -= left.length
                i = node.right

    def expand_with_counts(self, max_len: int = 200000) -> Tuple[Row, Dict[str, int]]:
        """Materialize the row by a derivation-tree DFS expansion.

        Counts every entered grammar node record (for a full binary grammar
        with N leaves this is exactly 2N-1, including shared DAG nodes visited
        per occurrence) and every leaf bit write.  The traversal depth is at
        most the grammar depth.
        """
        if self.root < 0:
            raise ValueError("empty grammar")
        if self.nodes[self.root].length > max_len:
            raise ValueError("expansion exceeds max_len")
        node_visits = 0
        leaf_writes = 0
        concat_nodes = 0

        def rec(i: int) -> Row:
            nonlocal node_visits, leaf_writes, concat_nodes
            node_visits += 1
            node = self.nodes[i]
            if node.op == "bit":
                leaf_writes += 1
                return (node.bit,)
            concat_nodes += 1
            return rec(node.left) + rec(node.right)

        row = rec(self.root)
        return row, {
            "slp_node_visits": node_visits,
            "leaf_bit_writes": leaf_writes,
            "internal_concat_visits": concat_nodes,
        }


# ---------------------------------------------------------------------------
# Deterministic grammar families
# ---------------------------------------------------------------------------

LCG_A = 1103515245
LCG_C = 12345
LCG_MOD = 1 << 31
DEFAULT_LCG_SEED = 20250709


def lcg_bits(n: int, seed: int = DEFAULT_LCG_SEED) -> Row:
    x = seed
    out: List[int] = []
    for _ in range(n):
        x = (LCG_A * x + LCG_C) % LCG_MOD
        out.append((x >> 15) & 1)
    return tuple(out)


GRAMMAR_TYPES = (
    "alt_balanced",
    "seed_balanced",
    "lcg_balanced",
    "lcg_leftfold",
    "all_zero_balanced",
    "all_one_balanced",
)

DEGENERATE_GRAMMAR_TYPES = ("all_zero_balanced", "all_one_balanced")


def build_grammar(grammar_type: str, n: int, seed: int = DEFAULT_LCG_SEED) -> SLP1Grammar:
    g = SLP1Grammar()
    if grammar_type == "alt_balanced":
        g.from_periodic_alternating(n)
    elif grammar_type == "seed_balanced":
        pos = n // 3
        word = [0] * n
        word[pos] = 1
        g.from_word_balanced(word)
    elif grammar_type == "lcg_balanced":
        g.from_word_balanced(lcg_bits(n, seed))
    elif grammar_type == "lcg_leftfold":
        g.from_word_leftfold(lcg_bits(n, seed))
    elif grammar_type == "all_zero_balanced":
        g.from_constant(n, 0)
    elif grammar_type == "all_one_balanced":
        g.from_constant(n, 1)
    else:
        raise ValueError(f"unknown grammar_type {grammar_type!r}")
    return g


def grammar_metrics(grammar_type: str, n: int, seed: int = DEFAULT_LCG_SEED) -> Dict[str, object]:
    g = build_grammar(grammar_type, n, seed)
    bits = g.program_bits()
    row, expansion = g.expand_with_counts()
    return {
        "grammar_type": grammar_type,
        "size": n,
        "node_count": bits["node_count"],
        "reachable_node_count": bits["reachable_node_count"],
        "all_nodes_reachable": bits["all_nodes_reachable"],
        "depth_nodes": g.depth_nodes(),
        "program_bits": bits["program_bits"],
        "explicit_bits": bits["explicit_bits"],
        "node_bits": bits["node_bits"],
        "root_ref_bits": bits["root_ref_bits"],
        "length_header_bits": bits["length_header_bits"],
        "derivation_node_visits": expansion["slp_node_visits"],
        "expanded_length": len(row),
        "row_sha256": __import__("hashlib").sha256(bytes(row)).hexdigest(),
    }


# ---------------------------------------------------------------------------
# Ring dynamics and brute force
# ---------------------------------------------------------------------------


def step_ring(row: Sequence[int], rule: int) -> Row:
    n = len(row)
    tt = rule_truth_table(rule)
    return tuple(
        tt[(row[(i - 1) % n] << 2) | (row[i] << 1) | row[(i + 1) % n]]
        for i in range(n)
    )


def brute_rows(rule: int, initial: Sequence[int], t_max: int) -> List[Row]:
    rows = [tuple(int(b) & 1 for b in initial)]
    for _ in range(t_max):
        rows.append(step_ring(rows[-1], rule))
    return rows


def brute_ring_value(rule: int, initial: Sequence[int], t: int, target: int) -> int:
    row = tuple(int(b) & 1 for b in initial)
    for _ in range(t):
        row = step_ring(row, rule)
    return row[target % len(row)]


# ---------------------------------------------------------------------------
# Algorithms with exact counters
# ---------------------------------------------------------------------------


def _common_memory(
    grammar: SLP1Grammar,
    algorithm_state_bits: int,
    specialization_bits: int = 0,
) -> Dict[str, int]:
    grammar_bits = int(grammar.program_bits()["program_bits"])
    rule_library_bits = 16
    total = grammar_bits + rule_library_bits + algorithm_state_bits + specialization_bits
    return {
        "grammar_bits": grammar_bits,
        "rule_library_bits": rule_library_bits,
        "algorithm_state_bits": algorithm_state_bits,
        "specialization_bits": specialization_bits,
        "total_bits": total,
    }


def expanded_simulation_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    """Expand the SLP row and run t synchronous ring steps."""
    if grammar.nodes[grammar.root].length != n:
        raise ValueError("grammar length != n")
    row, exp_stats = grammar.expand_with_counts()
    gate_ops = anf_gate_ops(rule)
    rule_evals = n * t
    current = list(row)
    for _ in range(t):
        current = list(step_ring(current, rule))
    output = current[target % n]
    node_visits = exp_stats["slp_node_visits"]
    bit_ops = (
        exp_stats["leaf_bit_writes"]  # expansion output writes
        + 1  # final target read
        + rule_evals * (4 + gate_ops)  # 3 input bit reads + 1 write + ANF gates
    )
    index_ops = n * t
    total_ops = node_visits + rule_evals + bit_ops + index_ops
    memory = _common_memory(grammar, 2 * n)
    return {
        "algorithm": "expanded_simulation",
        "output": output,
        "slp_node_visits": node_visits,
        "slp_point_queries": 0,
        "rule_evals": rule_evals,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "expansion_leaf_writes": exp_stats["leaf_bit_writes"],
        "expansion_concat_visits": exp_stats["internal_concat_visits"],
    }


def cone_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    """Memoized causal-cone recursion from the SLP without expanding the row."""
    if grammar.nodes[grammar.root].length != n:
        raise ValueError("grammar length != n")
    tt = rule_truth_table(rule)
    gate_ops = anf_gate_ops(rule)
    memo: Dict[Tuple[int, int], int] = {}
    stats = {
        "get_calls": 0,
        "memo_hits": 0,
        "rule_evals": 0,
        "slp_point_queries": 0,
        "slp_node_visits": 0,
    }

    def get(step: int, pos: int) -> int:
        stats["get_calls"] += 1
        pos %= n
        key = (step, pos)
        if key in memo:
            stats["memo_hits"] += 1
            return memo[key]
        if step == 0:
            val, visits = grammar.point_query(pos)
            stats["slp_point_queries"] += 1
            stats["slp_node_visits"] += visits
            memo[key] = val
            return val
        left = get(step - 1, pos - 1)
        centre = get(step - 1, pos)
        right = get(step - 1, pos + 1)
        stats["rule_evals"] += 1
        val = tt[(left << 2) | (centre << 1) | right]
        memo[key] = val
        return val

    output = get(t, target % n)
    computed_cells = stats["rule_evals"]
    base_queries = stats["slp_point_queries"]
    memo_entries = len(memo)
    bit_ops = computed_cells * (4 + gate_ops) + base_queries
    index_ops = stats["get_calls"]
    total_ops = (
        stats["slp_node_visits"] + computed_cells + bit_ops + index_ops
    )
    step_bits = ceil_log2(t + 1)
    pos_bits = max(1, ceil_log2(n)) if n > 1 else 0
    memo_entry_bits = step_bits + pos_bits + 1
    state_bits = memo_entries * memo_entry_bits
    memory = _common_memory(grammar, state_bits)
    expected_rule_evals = sum(min(n, 2 * r + 1) for r in range(t))
    return {
        "algorithm": "cone_query",
        "output": output,
        "slp_node_visits": stats["slp_node_visits"],
        "slp_point_queries": base_queries,
        "rule_evals": computed_cells,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "memo_entries": memo_entries,
        "memo_hits": stats["memo_hits"],
        "get_calls": stats["get_calls"],
        "expected_rule_evals": expected_rule_evals,
        "expected_base_queries": min(n, 2 * t + 1),
        "recursion_depth": t,
    }


def _cyclic_convolve_masks(a_mask: int, b_mask: int, n: int) -> Tuple[int, int, int]:
    """GF(2) cyclic convolution of two n-bit offset masks.

    Returns ``(result_mask, pair_ops, scan_ops)``.  Each set-bit pair toggles
    one output bit (counted in pair_ops) and each set-bit extraction is counted
    in scan_ops.
    """
    result = 0
    pair_ops = 0
    scan_ops = 0
    aa = a_mask
    while aa:
        low = aa & -aa
        i = low.bit_length() - 1
        aa ^= low
        scan_ops += 1
        bb = b_mask
        while bb:
            lowb = bb & -bb
            j = lowb.bit_length() - 1
            bb ^= lowb
            scan_ops += 1
            pair_ops += 1
            result ^= 1 << ((i + j) % n)
    return result, pair_ops, scan_ops


def _frobenius_square_mask(mask: int, n: int) -> Tuple[int, int, int]:
    """Map each offset k to 2k mod n with GF(2) parity cancellation.

    Over GF(2), ``p(S)^2 = p(S^2)``; this is the exact cyclic-ring support map.
    Returns ``(result_mask, bits_processed, scan_ops)``.
    """
    result = 0
    bits_processed = 0
    scan_ops = 0
    mm = mask
    while mm:
        low = mm & -mm
        k = low.bit_length() - 1
        mm ^= low
        scan_ops += 1
        bits_processed += 1
        result ^= 1 << ((2 * k) % n)
    return result, bits_processed, scan_ops


def affine_poly_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    """Exact GF(2) algebraic query for any affine rule.

    The linear part is a cyclic convolution p(S)^t over GF(2); Frobenius gives
    p(S)^{2^j}=p(S^{2^j}) and the ring support is built by exact XOR toggles.
    The constant offset d is accumulated as d*sum_{j<t} A^j 1 using the two
    exact cases parity(a,b,c)=0 or 1.
    """
    form = affine_form(rule)
    if form is None:
        raise ValueError("affine_poly_query requires an affine rule")
    a, b, cr, d = form
    if grammar.nodes[grammar.root].length != n:
        raise ValueError("grammar length != n")
    local_mask = 0
    if a:
        local_mask ^= 1 << ((n - 1) % n)  # offset -1
    if b:
        local_mask ^= 1 << 0
    if cr:
        local_mask ^= 1 << (1 % n)
    # Build p(S)^t using Frobenius powers for set bits of t.
    acc: Optional[int] = None
    frob_bits = 0
    frob_scan = 0
    conv_pairs = 0
    conv_scan = 0
    square_steps = 0
    exponent_loop_steps = 0
    current = local_mask
    remaining = t
    bit_index = 0
    while remaining:
        exponent_loop_steps += 1
        if remaining & 1:
            if acc is None:
                acc = current
            else:
                acc, pairs, scan = _cyclic_convolve_masks(acc, current, n)
                conv_pairs += pairs
                conv_scan += scan
        remaining >>= 1
        if remaining:
            current, bits, scan = _frobenius_square_mask(current, n)
            frob_bits += bits
            frob_scan += scan
            square_steps += 1
        bit_index += 1
    if acc is None:
        acc = 1  # T=0 identity
    support_weight = acc.bit_count()
    # Constant offset term.
    eps = (a ^ b ^ cr) & 1
    if t == 0 or d == 0:
        offset_const = 0
    elif eps == 0:
        offset_const = d
    else:
        offset_const = d if (t & 1) else 0
    # Query each support position in deterministic increasing offset order.
    value = offset_const
    point_queries = 0
    node_visits = 0
    bits = acc
    support_positions: List[int] = []
    while bits:
        low = bits & -bits
        k = low.bit_length() - 1
        bits ^= low
        pos = (target + k) % n
        support_positions.append(pos)
        bit, visits = grammar.point_query(pos)
        point_queries += 1
        node_visits += visits
        value ^= bit
    output_xors = max(0, point_queries - 1) + (1 if offset_const else 0)
    bit_ops = (
        frob_bits  # one GF(2) toggle per Frobenius-processed term
        + conv_pairs  # one GF(2) toggle per convolution pair
        + point_queries  # one base bit read
        + output_xors
    )
    index_ops = (
        frob_bits
        + frob_scan
        + conv_pairs
        + conv_scan
        + exponent_loop_steps
        + support_weight  # support extraction / modular position arithmetic
    )
    total_ops = node_visits + bit_ops + index_ops
    state_bits = 3 * n + ceil_log2(t + 1) + 4
    memory = _common_memory(grammar, state_bits, specialization_bits=0)
    return {
        "algorithm": "affine_poly_query",
        "output": value,
        "slp_node_visits": node_visits,
        "slp_point_queries": point_queries,
        "rule_evals": 0,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "affine_form": form,
        "linear_mask": local_mask,
        "result_mask": acc,
        "support_weight": support_weight,
        "support_positions": tuple(support_positions),
        "offset_const": offset_const,
        "frobenius_bits": frob_bits,
        "frobenius_scan_ops": frob_scan,
        "convolution_pairs": conv_pairs,
        "convolution_scan_ops": conv_scan,
        "square_steps": square_steps,
        "exponent_loop_steps": exponent_loop_steps,
        "output_xors": output_xors,
    }


def rule90_lucas_query(
    grammar: SLP1Grammar,
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    """Exact Rule-90 submask shortcut with parity cancellation on the ring."""
    if grammar.nodes[grammar.root].length != n:
        raise ValueError("grammar length != n")
    odd_mask = 0
    terms_enumerated = 0
    sub = t
    while True:
        pos = (target + 2 * sub - t) % n
        odd_mask ^= 1 << pos
        terms_enumerated += 1
        if sub == 0:
            break
        sub = (sub - 1) & t
    value = 0
    point_queries = 0
    node_visits = 0
    bits = odd_mask
    while bits:
        low = bits & -bits
        pos = low.bit_length() - 1
        bits ^= low
        bit, visits = grammar.point_query(pos)
        point_queries += 1
        node_visits += visits
        value ^= bit
    xor_ops = max(0, point_queries - 1)
    bit_ops = point_queries + xor_ops
    index_ops = terms_enumerated
    total_ops = node_visits + bit_ops + index_ops
    state_bits = n + 1 + ceil_log2(t + 1)
    memory = _common_memory(grammar, state_bits, specialization_bits=0)
    return {
        "algorithm": "rule90_lucas_query",
        "output": value,
        "slp_node_visits": node_visits,
        "slp_point_queries": point_queries,
        "rule_evals": 0,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "terms_enumerated": terms_enumerated,
        "odd_positions": point_queries,
        "parity_cancelled_terms": terms_enumerated - point_queries,
        "xor_ops": xor_ops,
    }


def finite_relation_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
    relation: Dict[str, object],
) -> Dict[str, object]:
    """Reduce time using a verified identity F^tt = S^d F^ss, then cone-query."""
    tt = int(relation["t"])  # type: ignore[arg-type]
    ss = int(relation["s"])  # type: ignore[arg-type]
    dd = int(relation["d"])  # type: ignore[arg-type]
    delta = tt - ss
    reduced = False
    q = 0
    rem = 0
    shift = 0
    if t >= ss:
        q, rem = divmod(t - ss, delta)
        reduced_time = ss + rem
        shift = q * dd
        reduced = reduced_time < t or (shift % n) != 0
    else:
        reduced_time = t
    shifted_target = (target + shift) % n
    inner = cone_query(grammar, rule, n, reduced_time, shifted_target)
    # Extra arithmetic for the reduction: q, rem, shift, modular target.
    extra_index_ops = 3 if t >= ss else 0
    index_ops = inner["index_ops"] + extra_index_ops
    total_ops = inner["slp_node_visits"] + inner["rule_evals"] + inner["bit_ops"] + index_ops
    relation_bits = 2 * ceil_log2(tt + 1) + ceil_log2(2 * tt + 1)
    inner_state_bits = inner["memory"]["algorithm_state_bits"]
    memory = _common_memory(
        grammar,
        inner_state_bits,
        specialization_bits=relation_bits,
    )
    return {
        "algorithm": "finite_relation_query",
        "output": inner["output"],
        "slp_node_visits": inner["slp_node_visits"],
        "slp_point_queries": inner["slp_point_queries"],
        "rule_evals": inner["rule_evals"],
        "bit_ops": inner["bit_ops"],
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "relation_t": tt,
        "relation_s": ss,
        "relation_d": dd,
        "reduced_time": reduced_time,
        "shift_offset": shift % n,
        "shifted_target": shifted_target,
        "reduction_applied": reduced,
        "relation_metadata_bits": relation_bits,
        "inner_memo_entries": inner["memo_entries"],
    }


def fold_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
    fold_name: str,
) -> Dict[str, object]:
    """Exact monotone-fold query for the six verified fold rules."""
    if not fold_name.startswith("and_") and not fold_name.startswith("or_"):
        raise ValueError("unknown fold")
    offsets = fold_offsets(fold_name, t)
    seen = set()
    positions: List[int] = []
    for offset in offsets:
        pos = (target + offset) % n
        if pos not in seen:
            seen.add(pos)
            positions.append(pos)
    is_and = fold_name.startswith("and_")
    value = 1 if is_and else 0
    node_visits = 0
    for pos in positions:
        bit, visits = grammar.point_query(pos)
        node_visits += visits
        if is_and:
            value &= bit
        else:
            value |= bit
    point_queries = len(positions)
    fold_ops = max(0, point_queries - 1)
    bit_ops = point_queries + fold_ops
    index_ops = len(offsets)
    total_ops = node_visits + bit_ops + index_ops
    state_bits = (
        2  # accumulator/working bits
        + ceil_log2(len(offsets) + 1)
        + ceil_log2(n + 1)
    )
    specialization_bits = 3
    memory = _common_memory(grammar, state_bits, specialization_bits)
    return {
        "algorithm": "fold_query",
        "output": value,
        "slp_node_visits": node_visits,
        "slp_point_queries": point_queries,
        "rule_evals": 0,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "fold": fold_name,
        "window_length": len(offsets),
        "window_positions": tuple(positions),
        "fold_ops": fold_ops,
    }


def direct_trivial_query(
    grammar: SLP1Grammar,
    rule: int,
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    """Exact O(1) query for constant and single-input (shift/negation) rules."""
    info = direct_rule_info(rule)
    if info is None:
        raise ValueError("direct_trivial_query requires a direct rule")
    if info["kind"] == "constant":
        if t == 0:
            bit, visits = grammar.point_query(target % n)
            output = bit
            node_visits = visits
            point_queries = 1
            bit_ops = 1
            index_ops = 1
            state_bits = 1 + ceil_log2(n + 1)
            specialization_bits = 4
        else:
            output = int(info["value"])  # type: ignore[arg-type]
            bit_ops = 0
            index_ops = 0
            node_visits = 0
            point_queries = 0
            state_bits = 0
            specialization_bits = 4
    else:
        offset = int(info["spatial_offset"])  # type: ignore[arg-type]
        negate = int(info["negate"])  # type: ignore[arg-type]
        shift = (t * offset) % n
        pos = (target + shift) % n
        bit, visits = grammar.point_query(pos)
        output = bit ^ ((t & 1) * negate)
        node_visits = visits
        point_queries = 1
        bit_ops = 1 + (1 if ((t & 1) and negate) else 0)
        index_ops = 2  # shift and target position arithmetic
        state_bits = 1 + ceil_log2(n + 1) + ceil_log2(t + 1)
        specialization_bits = 4
    memory = _common_memory(grammar, state_bits, specialization_bits)
    total_ops = node_visits + bit_ops + index_ops
    return {
        "algorithm": "direct_trivial_query",
        "output": output,
        "slp_node_visits": node_visits,
        "slp_point_queries": point_queries,
        "rule_evals": 0,
        "bit_ops": bit_ops,
        "index_ops": index_ops,
        "total_ops": total_ops,
        "memory": memory,
        "memory_total_bits": memory["total_bits"],
        "direct_kind": info["kind"],
        "shift_offset": (t * int(info["spatial_offset"])) % n,  # type: ignore[arg-type]
    }


# ---------------------------------------------------------------------------
# Applicability / algorithm runner
# ---------------------------------------------------------------------------


def applicable_algorithms(rule_profile: Dict[str, object]) -> List[str]:
    names = ["expanded_simulation", "cone_query"]
    if rule_profile["is_affine"]:
        names.append("affine_poly_query")
    if rule_profile["rule"] == 90:
        names.append("rule90_lucas_query")
    if rule_profile["direct"] is not None:
        names.append("direct_trivial_query")
    if rule_profile["finite_relation"] is not None:
        names.append("finite_relation_query")
    if rule_profile["fold"] is not None:
        names.append("fold_query")
    return names


def run_algorithm(
    name: str,
    grammar: SLP1Grammar,
    rule_profile: Dict[str, object],
    n: int,
    t: int,
    target: int,
) -> Dict[str, object]:
    rule = int(rule_profile["rule"])  # type: ignore[arg-type]
    if name == "expanded_simulation":
        return expanded_simulation_query(grammar, rule, n, t, target)
    if name == "cone_query":
        return cone_query(grammar, rule, n, t, target)
    if name == "affine_poly_query":
        return affine_poly_query(grammar, rule, n, t, target)
    if name == "rule90_lucas_query":
        if rule != 90:
            raise ValueError("rule90_lucas_query only applies to rule 90")
        return rule90_lucas_query(grammar, n, t, target)
    if name == "direct_trivial_query":
        return direct_trivial_query(grammar, rule, n, t, target)
    if name == "finite_relation_query":
        rel = rule_profile["finite_relation"]
        if rel is None:
            raise ValueError("no verified finite relation")
        return finite_relation_query(grammar, rule, n, t, target, rel)  # type: ignore[arg-type]
    if name == "fold_query":
        fold = rule_profile["fold"]
        if fold is None:
            raise ValueError("no verified fold formula")
        return fold_query(grammar, rule, n, t, target, str(fold))
    raise ValueError(f"unknown algorithm {name!r}")


def compact_algorithm_record(record: Dict[str, object]) -> Dict[str, object]:
    keys = (
        "output",
        "total_ops",
        "slp_node_visits",
        "slp_point_queries",
        "rule_evals",
        "bit_ops",
        "index_ops",
        "memory_total_bits",
    )
    return {k: record[k] for k in keys}
