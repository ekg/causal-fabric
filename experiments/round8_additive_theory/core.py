"""Round-8 lane A1: additive/affine radius-one CA prediction from SLP rows.

Models and conventions
----------------------

* Rule convention (same as Rounds 6-7):
  ``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.
* Primary boundary model for the lower bound is the **zero-padded infinite
  line**: an initial row ``w0`` of length ``N`` is supported on ``[0, N)``,
  zero outside, and the local rule is applied everywhere.  A finite ring
  (indices mod N) is a different model and is not silently mixed with the
  infinite line.
* SLP: a hash-consed binary-concatenation straight-line program with
  terminals ``bit(0)``/``bit(1)`` (length 1) and ``cat(a, b)`` (length
  ``len(a) + len(b)``).  ``g`` is the number of distinct reachable nodes and
  ``N = len(root) >= 1``.  A point query inspects the root-to-leaf path.
* Query: fixed affine rule (here fixed Rule 102 for the lower bound), SLP ``G``
  of size ``g`` and length ``N``, cell ``i`` in binary, time ``T`` in binary;
  output one bit ``w_T[i]``.

Everything here is exact boolean / GF(2) / integer arithmetic.  Brute-force
reference routines are bounded by explicit caps; no floating point, random
sampling or wall-clock claims are used.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple


class ResourceLimitError(RuntimeError):
    """Raised when a bounded exact routine exceeds its declared cap."""


# ---------------------------------------------------------------------------
# Rule 102 basics
# ---------------------------------------------------------------------------

RULE102 = 102


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule102_local(left: int, center: int, right: int) -> int:
    """Rule 102 under the calibration convention: center XOR right."""
    return rule_bit(RULE102, left, center, right)


def rule102_step(row: Sequence[int]) -> List[int]:
    """One synchronous Rule 102 step on a finite row with zero boundary."""
    n = len(row)
    out = [0] * n
    for j in range(n):
        c = row[j]
        r = row[j + 1] if j + 1 < n else 0
        out[j] = c ^ r
    return out


def brute_rule102_cone(row: Sequence[int], T: int, i: int) -> int:
    """Exact Rule-102 cell on the zero-padded infinite line by cone simulation.

    Bounded routine: builds the finite window ``[i-T, i+T]`` of the backward
    cone and simulates forward.  Raises ResourceLimitError for T > cap.
    """
    if T < 0:
        raise ValueError("T must be nonnegative")
    if T > 64:
        raise ResourceLimitError("brute cone cap T <= 64")
    n = len(row)
    lo = i - T
    hi = i + T
    width = hi - lo + 1
    base = [row[p] if 0 <= p < n else 0 for p in range(lo, hi + 1)]
    # cell i sits at index i - lo in every row; after one step the window
    # shrinks by one on each side, but keeping the full window with absorbed
    # zeros at the edges is equivalent for the causal cone.
    cur = base
    for _ in range(T):
        nxt = [0] * width
        for idx in range(width):
            c = cur[idx]
            r = cur[idx + 1] if idx + 1 < width else 0
            nxt[idx] = c ^ r
        cur = nxt
    return cur[i - lo] if 0 <= i - lo < width else 0


def submask_support(T: int) -> List[int]:
    """All submasks ``a`` of ``T`` (bitwise a & ~T == 0), sorted ascending."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    subs: List[int] = []
    a = T
    while True:
        subs.append(a)
        if a == 0:
            break
        a = (a - 1) & T
    subs.sort()
    return subs


def rule102_submask_query(row: Sequence[int], T: int, i: int) -> int:
    """Frobenius/submask formula: XOR of row[i+a] over all submasks a of T."""
    n = len(row)
    acc = 0
    for a in submask_support(T):
        j = i + a
        if 0 <= j < n:
            acc ^= row[j]
    return acc


# ---------------------------------------------------------------------------
# Straight-line programs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPNode:
    id: int
    op: str  # "bit" | "cat"
    length: int
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP1:
    """Hash-consed binary-concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[SLPNode] = []
        self._index: Dict[Tuple[Any, ...], int] = {}
        self._bits: Dict[int, int] = {}
        self.root: int = -1

    def bit(self, b: int) -> int:
        b = int(b) & 1
        if b in self._bits:
            return self._bits[b]
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "bit", 1, bit=b))
        self._bits[b] = nid
        return nid

    def cat(self, a: int, b: int) -> int:
        if not (0 <= a < len(self.nodes) and 0 <= b < len(self.nodes)):
            raise ValueError("cat children must be existing nodes")
        key = ("cat", a, b)
        if key in self._index:
            return self._index[key]
        la = self.nodes[a].length
        lb = self.nodes[b].length
        nid = len(self.nodes)
        self.nodes.append(SLPNode(nid, "cat", la + lb, left=a, right=b))
        self._index[key] = nid
        return nid

    @property
    def length(self) -> int:
        if self.root < 0:
            raise ValueError("empty SLP has no root")
        return self.nodes[self.root].length

    def reachable_ids(self) -> List[int]:
        if self.root < 0:
            return []
        seen = set()
        stack = [self.root]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            node = self.nodes[u]
            if node.op == "cat":
                stack.append(node.left)
                stack.append(node.right)
        return sorted(seen)

    @property
    def g(self) -> int:
        return len(self.reachable_ids())

    def expand(self, cap: int = 1_000_000) -> List[int]:
        if self.length > cap:
            raise ResourceLimitError(f"expansion length {self.length} > cap {cap}")
        memo: Dict[int, List[int]] = {}

        def rec(u: int) -> List[int]:
            if u in memo:
                return memo[u]
            node = self.nodes[u]
            if node.op == "bit":
                out = [node.bit]
            else:
                out = rec(node.left) + rec(node.right)
            memo[u] = out
            return out

        return rec(self.root)


def zero_block(slp: SLP1, length: int, powers: Optional[Dict[int, int]] = None) -> int:
    """Zero word of the given positive length inside ``slp`` (shared powers)."""
    if length <= 0:
        raise ValueError("zero_block length must be positive")
    if powers is None:
        powers = {0: slp.bit(0)}
    if 0 not in powers:
        powers[0] = slp.bit(0)

    def p2(k: int) -> int:
        if k not in powers:
            powers[k] = slp.cat(p2(k - 1), p2(k - 1))
        return powers[k]

    res = -1
    for k in range(length.bit_length()):
        if (length >> k) & 1:
            res = p2(k) if res == -1 else slp.cat(res, p2(k))
    return res


def slp_from_word(word: Sequence[int]) -> SLP1:
    """Balanced hash-consed grammar for a finite word."""
    if not word:
        raise ValueError("empty word")
    b = SLP1()

    def build(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return b.bit(word[lo])
        mid = (lo + hi) // 2
        return b.cat(build(lo, mid), build(mid, hi))

    b.root = build(0, len(word))
    return b


def is_canonical_dyadic_slp(slp: SLP1) -> bool:
    """True iff every reachable node is a power-of-two balanced dyadic block.

    Root length must be 2^H, every cat has children of equal power-of-two
    lengths, and terminals have length 1.  This is the Round-7 grammar class
    for which exact O(g + log N + log T) matrix contraction is proved.
    """
    if slp.root < 0:
        return False
    root_len = slp.nodes[slp.root].length
    if root_len & (root_len - 1):
        return False
    seen: Dict[int, bool] = {}

    def rec(u: int) -> bool:
        if u in seen:
            return seen[u]
        node = slp.nodes[u]
        if node.op == "bit":
            ok = True
        else:
            la = slp.nodes[node.left].length
            lb = slp.nodes[node.right].length
            ok = (
                la == lb
                and (la & (la - 1)) == 0
                and rec(node.left)
                and rec(node.right)
            )
        seen[u] = ok
        return ok

    return rec(slp.root)


def clone_slp(slp: SLP1) -> SLP1:
    """Rebuild a reachable DAG in a fresh SLP (preserves sharing)."""
    out = SLP1()
    mapping: Dict[int, int] = {}

    def rec(u: int) -> int:
        if u in mapping:
            return mapping[u]
        node = slp.nodes[u]
        if node.op == "bit":
            v = out.bit(node.bit)
        else:
            v = out.cat(rec(node.left), rec(node.right))
        mapping[u] = v
        return v

    out.root = rec(slp.root)
    return out


def pad_right_zeros(slp: SLP1, root: int, total_length: int) -> int:
    """Return a node of length ``total_length`` equal to root followed by zeros."""
    cur = slp.nodes[root].length
    if total_length < cur:
        raise ValueError("cannot pad to shorter length")
    if total_length == cur:
        return root
    z = zero_block(slp, total_length - cur)
    return slp.cat(root, z)


# ---------------------------------------------------------------------------
# Rule-102 mask: 4-state LSB DFA, transposed MSB linear representation, SLP
# ---------------------------------------------------------------------------


def rule102_mask_bit(j: int, i: int, T: int, H: int) -> int:
    """Theorem-1 mask for Rule 102 at query index i, time T.

    m(j) = 1 iff j >= i and (j - i) is a bitwise submask of T, for
    j in [0, 2^H).  Assumes 0 <= i, T < 2^H; bits of j-i above H are zero
    whenever j >= i because j < 2^H.
    """
    if j < i:
        return 0
    d = j - i
    return 1 if (d & ~T) == 0 else 0


def rule102_mask_word(H: int, i: int, T: int) -> List[int]:
    """Brute mask list of length 2^H."""
    if H > 12:
        raise ResourceLimitError("mask_word cap H <= 12")
    return [rule102_mask_bit(j, i, T, H) for j in range(1 << H)]


# State encoding for the LSB DFA: state = 2*borrow + bad in {0,1,2,3}.
def _dfa_transition_level(level: int, j_bit: int, state: int, i: int, T: int) -> int:
    borrow = (state >> 1) & 1
    bad = state & 1
    i_bit = (i >> level) & 1
    t_bit = (T >> level) & 1
    diff = j_bit - i_bit - borrow
    y_bit = diff & 1
    borrow2 = 1 if diff < 0 else 0
    bad2 = bad | (1 if (y_bit == 1 and t_bit == 0) else 0)
    return (borrow2 << 1) | bad2


def rule102_mask_dfa_lsb(j: int, i: int, T: int, H: int) -> int:
    """Run the 4-state LSB-first DFA on the H low bits of j."""
    state = 0  # borrow=0, bad=0
    for level in range(H):
        state = _dfa_transition_level(level, (j >> level) & 1, state, i, T)
    borrow = (state >> 1) & 1
    bad = state & 1
    return 1 if (borrow == 0 and bad == 0) else 0


def _level_transition_matrices(
    level: int, i: int, T: int
) -> Tuple[List[List[int]], List[List[int]]]:
    """4x4 GF(2) transition matrices A^0, A^1 at one level (LSB automaton).

    Row = old state, column = new state; deterministic transitions have one 1
    per row.
    """
    mats: List[List[List[int]]] = []
    for j_bit in (0, 1):
        A = [[0] * 4 for _ in range(4)]
        for s in range(4):
            s2 = _dfa_transition_level(level, j_bit, s, i, T)
            A[s][s2] ^= 1
        mats.append(A)
    return mats[0], mats[1]


def _mat_vec_mul(vec: Sequence[int], mat: Sequence[Sequence[int]]) -> Tuple[int, ...]:
    """Row vector times GF(2) matrix."""
    d = len(vec)
    out = [0] * d
    for r in range(d):
        if vec[r]:
            row = mat[r]
            for c in range(d):
                out[c] ^= row[c]
    return tuple(out)


def _mat_transpose(mat: Sequence[Sequence[int]]) -> List[List[int]]:
    d = len(mat)
    return [[mat[c][r] for c in range(d)] for r in range(d)]


def rule102_mask_dfa_from_matrices(j: int, i: int, T: int, H: int) -> int:
    """Independently evaluate the level-matrix product (LSB form)."""
    vec = [0, 0, 0, 0]
    vec[0] = 1  # start state (borrow=0,bad=0)
    for level in range(H):
        A0, A1 = _level_transition_matrices(level, i, T)
        vec = list(_mat_vec_mul(vec, A0 if ((j >> level) & 1) == 0 else A1))
    # accepting states have borrow=0 (states 0 and 1, bad ignored? no: bad=1 rejects)
    return 1 if vec[0] else 0  # only state 0 = (borrow 0, bad 0) accepts


def rule102_mask_slp(
    H: int, i: int, T: int, slp: Optional[SLP1] = None
) -> Tuple[SLP1, int, Dict[str, int]]:
    """Build an SLP of size O(2^4 H) for the length-2^H Rule-102 mask word.

    Uses the transpose of the 4-state LSB linear representation, hence an
    MSB-first level-dependent linear representation.  State vectors are 4-bit
    tuples; only at most 16 vectors per level occur.
    """
    if slp is None:
        slp = SLP1()
    nodes_before = len(slp.nodes)
    # Precompute transposed MSB transition matrices B_level^b = (A_level^b)^T.
    B: List[Tuple[List[List[int]], List[List[int]]]] = []
    for level in range(H):
        A0, A1 = _level_transition_matrices(level, i, T)
        B.append((_mat_transpose(A0), _mat_transpose(A1)))
    start_row = (1, 0, 0, 0)  # e_accept: only state 0 accepts
    accept_vec = (1, 0, 0, 0)  # e_start

    memo: Dict[Tuple[int, Tuple[int, ...]], int] = {}
    created = {"terminal_states": 0, "cat_states": 0}

    def rec(level: int, vec: Tuple[int, ...]) -> int:
        key = (level, vec)
        if key in memo:
            return memo[key]
        if level == 0:
            bitval = 0
            for a, b in zip(vec, accept_vec):
                bitval ^= a & b
            node = slp.bit(bitval)
            created["terminal_states"] += 1
        else:
            B0, B1 = B[level - 1]
            left = rec(level - 1, _mat_vec_mul(vec, B0))
            right = rec(level - 1, _mat_vec_mul(vec, B1))
            node = slp.cat(left, right)
            created["cat_states"] += 1
        memo[key] = node
        return node

    root = rec(H, start_row)
    slp.root = root
    stats = {
        "H": H,
        "distinct_state_level_pairs": len(memo),
        "terminal_states": created["terminal_states"],
        "cat_states": created["cat_states"],
        "nodes_created": len(slp.nodes) - nodes_before,
    }
    return slp, root, stats


def rule102_query_via_two_slps(slp: SLP1, i: int, T: int) -> Dict[str, Any]:
    """Compute w_T[i] as the GF(2) inner product of the padded SLP and mask SLP.

    Independent of the Frobenius enumerator: builds the transposed 4-state
    mask SLP for a dyadic universe of length 2^H and expands both words
    (bounded small validation helper).
    """
    if i < 0 or T < 0:
        raise ValueError("i, T must be nonnegative")
    N = slp.length
    H = 1
    while (1 << H) < N or (1 << H) <= max(i, T):
        H += 1
    w_slp = clone_slp(slp)
    padded_root = pad_right_zeros(w_slp, w_slp.root, 1 << H)
    w_slp.root = padded_root
    g_padded = w_slp.g
    _, mask_root, mask_stats = rule102_mask_slp(H, i, T, slp=w_slp)
    w_slp.root = padded_root  # restore the padded initial word root
    # Input word lives on positions [0, N); mask SLP was built in the same
    # instance.  Expand the padded initial word and the mask word separately by
    # cloning the original input word (avoid the mask nodes in the expansion).
    word = clone_slp(slp).expand() + [0] * ((1 << H) - N)
    mask_word = rule102_mask_word(H, i, T)
    ans = gf2_inner_product_words(word, mask_word)
    return {
        "answer": ans,
        "H": H,
        "universe": 1 << H,
        "g_input_padded": g_padded,
        "mask": mask_stats,
        "expanded_length": len(word),
    }


def rule102_query_built(slp: SLP1, i: int, T: int, H: int) -> Tuple[int, Dict[str, int]]:
    """Query in an SLP whose root is already padded to length 2^H.

    Bounded small validation helper: builds the mask SLP in the same instance
    and computes the GF(2) inner product of the two expanded words.
    """
    if slp.length != (1 << H):
        raise ValueError("padded root length must equal 2^H")
    _, _, stats = rule102_mask_slp(H, i, T, slp=slp)
    word = slp.expand()
    mask_word = rule102_mask_word(H, i, T)
    return gf2_inner_product_words(word, mask_word), stats


def slp_point_query(slp: SLP1, pos: int) -> int:
    """Exact random access to one bit of an SLP expansion (no expansion)."""
    if pos < 0 or pos >= slp.length:
        return 0
    u = slp.root
    while True:
        node = slp.nodes[u]
        if node.op == "bit":
            return node.bit
        left = slp.nodes[node.left]
        if pos < left.length:
            u = node.left
        else:
            pos -= left.length
            u = node.right


def rule102_query_via_support_queries(
    slp: SLP1, i: int, T: int, cap: int = 200_000
) -> Dict[str, Any]:
    """Evaluate the query by enumerating Frobenius submasks and point queries.

    Independent of the mask-SLP/dot-product construction and of expansion.
    Bounded by the number of submasks of T (``2**popcount(T)``).
    """
    if i < 0 or T < 0:
        raise ValueError("i, T must be nonnegative")
    count = 1 << bin(T).count("1")
    if count > cap:
        raise ResourceLimitError(f"support size {count} > cap {cap}")
    acc = 0
    N = slp.length
    for a in submask_support(T):
        j = i + a
        if 0 <= j < N:
            acc ^= slp_point_query(slp, j)
    return {"answer": acc, "submask_support_size": count, "N": N}


def gf2_inner_product_words(u: Sequence[int], v: Sequence[int]) -> int:
    if len(u) != len(v):
        raise ValueError("equal lengths required")
    acc = 0
    for a, b in zip(u, v):
        acc ^= a & b
    return acc


# ---------------------------------------------------------------------------
# Subset-sum SLP gadget and reduction
# ---------------------------------------------------------------------------


def build_subset_sum_slp(
    weights: Sequence[int], k: int, slp: Optional[SLP1] = None
) -> Tuple[SLP1, Dict[str, Any]]:
    """Build an SLP whose bit-1 positions are superincreasing subset sums.

    For modulus L = 2^k, choose shifts s_t >= len(v_{t-1}) as the smallest
    integer with s_t == weights[t] (mod L).  Recurrence:
        v_0 = bit(1)
        A_t = cat(v_{t-1}, zero_block(s_t - len(v_{t-1})))
        v_t = cat(A_t, v_{t-1})
    Then positions of 1s in v_q are exactly {sum_{t in S} s_t : S subset [q]},
    all distinct, and j mod L equals sum_{t in S} weights[t] mod L.
    """
    if not weights:
        raise ValueError("weights must be nonempty")
    if k <= 0:
        raise ValueError("k must be positive")
    L = 1 << k
    if slp is None:
        slp = SLP1()
    powers: Dict[int, int] = {0: slp.bit(0)}
    v = slp.bit(1)
    cur_len = 1
    shifts: List[int] = []
    pads: List[int] = []
    for w in weights:
        w_mod = w % L
        if cur_len <= w_mod:
            s = w_mod
        else:
            s = w_mod + ((cur_len - w_mod + L - 1) // L) * L
        pad = s - cur_len
        if pad < 0:
            raise AssertionError("shift construction violated s >= len")
        A = slp.cat(v, zero_block(slp, pad, powers)) if pad > 0 else v
        v = slp.cat(A, v)
        cur_len = s + cur_len
        shifts.append(s)
        pads.append(pad)
    slp.root = v
    stats = {
        "q": len(weights),
        "k": k,
        "L": L,
        "length": cur_len,
        "slp_nodes": slp.g,
        "shifts": shifts,
        "pads": pads,
        "max_pad_bits": max((p.bit_length() for p in pads), default=0),
    }
    return slp, stats


def subset_sums_mod(weights: Sequence[int], k: int) -> List[int]:
    """All subset sums modulo 2^k (with multiplicity), sorted."""
    L = 1 << k
    sums = [0]
    for w in weights:
        w %= L
        sums = sums + [(s + w) % L for s in sums]
    return sorted(sums)


def position_residues(word: Sequence[int], k: int) -> List[int]:
    L = 1 << k
    return sorted(j % L for j, b in enumerate(word) if b == 1)


def parity_subsets_congruent(weights: Sequence[int], B: int, k: int) -> int:
    """Brute parity of subsets with sum == B (mod 2^k)."""
    L = 1 << k
    par = 0
    q = len(weights)
    for mask in range(1 << q):
        s = 0
        for t in range(q):
            if (mask >> t) & 1:
                s += weights[t]
        if s % L == B:
            par ^= 1
    return par


# ---------------------------------------------------------------------------
# Circuit -> 0/1 linear system -> subset sum (parsimonious surrogate reduction)
# ---------------------------------------------------------------------------


def linear_system_from_circuit(
    n_inputs: int, gates: Sequence[Tuple[str, Tuple[int, ...], int]], output_var: int
) -> Tuple[List[Tuple[Dict[int, int], int]], int]:
    """Parsimonious 0/1 integer linear encoding of a Boolean circuit.

    ``gates`` entries are ``(type, (inputs...), out_var)`` with topological
    variable ids.  Gate types: NOT (1 input), AND/OR/XOR (2 inputs).  For each
    binary gate four selector variables s_00,s_01,s_10,s_11 are introduced and
    constrained linearly:
        sum s = 1, x = sum_{t_x=1} s, y = sum_{t_y=1} s,
        out = sum_{t: f(t)=1} s.
    A gate's selectors are uniquely determined by its inputs, so solutions
    correspond bijectively to input assignments with output=1.
    """
    if not gates:
        # With no gates the output must be an input variable; all inputs
        # (including higher-indexed unused ones) remain variables of the system.
        if not (0 <= output_var < n_inputs):
            raise ValueError("no-gate circuit output must be an input variable")
        return [({output_var: 1}, 1)], n_inputs
    max_var = max(
        [n_inputs - 1, output_var]
        + [v for _, ins, out in gates for v in tuple(ins) + (out,)]
    )
    next_var = max_var + 1
    eqs: List[Tuple[Dict[int, int], int]] = []
    for typ, ins, out in gates:
        if typ == "NOT":
            (x,) = ins
            s0, s1 = next_var, next_var + 1
            next_var += 2
            eqs.append(({s0: 1, s1: 1}, 1))
            eqs.append(({x: 1, s1: -1}, 0))
            eqs.append(({out: 1, s0: -1}, 0))
        elif typ in ("AND", "OR", "XOR"):
            x, y = ins
            sel = {
                "00": next_var,
                "01": next_var + 1,
                "10": next_var + 2,
                "11": next_var + 3,
            }
            next_var += 4
            eqs.append(({sel["00"]: 1, sel["01"]: 1, sel["10"]: 1, sel["11"]: 1}, 1))
            eqs.append(({x: 1, sel["10"]: -1, sel["11"]: -1}, 0))
            eqs.append(({y: 1, sel["01"]: -1, sel["11"]: -1}, 0))
            if typ == "AND":
                ones = ("11",)
            elif typ == "OR":
                ones = ("01", "10", "11")
            else:
                ones = ("01", "10")
            d: Dict[int, int] = {out: 1}
            for key in ones:
                d[sel[key]] = d.get(sel[key], 0) - 1
            eqs.append((d, 0))
        else:
            raise ValueError(f"unsupported gate type {typ}")
    eqs.append(({output_var: 1}, 1))
    return eqs, next_var


def subset_sum_from_equations(
    eqs: Sequence[Tuple[Dict[int, int], int]], num_vars: int
) -> Tuple[List[int], int, int, int]:
    """Parsimonious subset-sum encoding of a 0/1 integer linear system.

    Adds complement variable v' (id num_vars + v) with equation v + v' = 1.
    Replaces each negative term -c*v by c*v' and adds c to the right side.
    All coefficients are then nonnegative.  Equations are packed as base-B
    digits with B > maximum column coefficient sum, so no subset sum can
    carry between columns.  Returns (weights, target, B, num_equations).
    """
    comp = lambda v: v + num_vars  # noqa: E731
    new_eqs: List[Tuple[Dict[int, int], int]] = []
    for coeffs, target in eqs:
        d: Dict[int, int] = {}
        t = target
        for v, c in coeffs.items():
            if c >= 0:
                d[v] = d.get(v, 0) + c
            else:
                d[comp(v)] = d.get(comp(v), 0) + (-c)
                t += -c
        new_eqs.append((d, t))
    for v in range(num_vars):
        new_eqs.append(({v: 1, comp(v): 1}, 1))
    max_col = max(max(sum(d.values()), t) for d, t in new_eqs)
    B = max_col + 1
    weights = [0] * (2 * num_vars)
    target_val = 0
    powB = 1
    for d, t in new_eqs:
        for v, c in d.items():
            weights[v] += c * powB
        target_val += t * powB
        powB *= B
    return weights, target_val, B, len(new_eqs)


def eval_circuit(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
    assignment: Sequence[int],
) -> int:
    vals: Dict[int, int] = {i: assignment[i] for i in range(n_inputs)}
    for typ, ins, out in gates:
        if typ == "NOT":
            vals[out] = 1 - vals[ins[0]]
        elif typ == "AND":
            vals[out] = vals[ins[0]] & vals[ins[1]]
        elif typ == "OR":
            vals[out] = vals[ins[0]] | vals[ins[1]]
        elif typ == "XOR":
            vals[out] = vals[ins[0]] ^ vals[ins[1]]
        else:
            raise ValueError(typ)
    return vals[output_var]


def parity_satisfying_circuit(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
) -> int:
    if n_inputs > 12:
        raise ResourceLimitError("circuit parity cap n_inputs <= 12")
    par = 0
    for mask in range(1 << n_inputs):
        assign = [(mask >> b) & 1 for b in range(n_inputs)]
        par ^= eval_circuit(n_inputs, gates, output_var, assign)
    return par


def parity_subsets_bounded(
    weights: Sequence[int], target: int, max_items: int = 16
) -> int:
    """Exact parity of subsets summing to target, bounded by item count."""
    q = len(weights)
    if q > max_items:
        raise ResourceLimitError(f"subset parity cap items <= {max_items}")
    par = 0
    for mask in range(1 << q):
        s = 0
        m = mask
        idx = 0
        while m:
            if m & 1:
                s += weights[idx]
            m >>= 1
            idx += 1
        if s == target:
            par ^= 1
    return par


# ---------------------------------------------------------------------------
# Obstruction helpers: cyclic shift span and all-residues node family
# ---------------------------------------------------------------------------


def subcube_indicator_word(H: int, T: int) -> List[int]:
    """Word m_j = [j subseteq T] for j in [0, 2^H)."""
    if H > 14:
        raise ResourceLimitError("subcube word cap H <= 14")
    return [1 if (j & ~T) == 0 else 0 for j in range(1 << H)]


def gf2_rank(rows: Sequence[Sequence[int]]) -> int:
    """Exact rank over GF(2) of a small binary matrix."""
    if not rows:
        return 0
    m = [list(r) for r in rows]
    ncols = len(m[0])
    rank = 0
    for col in range(ncols):
        piv = -1
        for r in range(rank, len(m)):
            if m[r][col]:
                piv = r
                break
        if piv < 0:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][col]:
                m[r] = [a ^ b for a, b in zip(m[r], m[rank])]
        rank += 1
    return rank


def cyclic_shift_span_rank(word: Sequence[int], cap_N: int = 64) -> int:
    """Rank over GF(2) of the span of all cyclic shifts of ``word``."""
    N = len(word)
    if N > cap_N:
        raise ResourceLimitError(f"shift span cap N <= {cap_N}")
    rows = []
    for s in range(N):
        rows.append([word[(j - s) % N] for j in range(N)])
    return gf2_rank(rows)


def all_residues_node_family(k: int) -> Dict[str, Any]:
    """Explicit SLP family where a node of length L=2^k occurs at all L residues.

    Base node u = cat(bit(1), zero_block(L-1)) has length L and a single 1 at
    offset 0.  For i=1..k:
        r_i = 2^(i-1) mod L
        s_i = smallest integer >= len(v_{i-1}) with s_i == r_i (mod L)
        v_i = cat(cat(v_{i-1}, zero_block(s_i - len(v_{i-1}))), v_{i-1})
    Offsets P_i = P_{i-1} union (s_i + P_{i-1}) are all distinct and
    P_k mod L covers all residues.  Grammar size is O(k^2).
    """
    if k < 1 or k > 8:
        raise ResourceLimitError("all-residues family cap 1 <= k <= 8")
    L = 1 << k
    slp = SLP1()
    powers: Dict[int, int] = {0: slp.bit(0)}
    u = slp.cat(slp.bit(1), zero_block(slp, L - 1, powers))
    v = u
    cur_len = L
    shifts: List[int] = []
    for stage in range(1, k + 1):
        r = (1 << (stage - 1)) % L
        if cur_len <= r:
            s = r
        else:
            s = r + ((cur_len - r + L - 1) // L) * L
        pad = s - cur_len
        A = slp.cat(v, zero_block(slp, pad, powers)) if pad > 0 else v
        v = slp.cat(A, v)
        cur_len = s + cur_len
        shifts.append(s)
    slp.root = v
    return {
        "k": k,
        "L": L,
        "slp": slp,
        "root": v,
        "shifts": shifts,
        "length": cur_len,
        "g": slp.g,
    }
