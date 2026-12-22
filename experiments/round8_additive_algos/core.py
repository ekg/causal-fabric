"""Round-8 lane A2: exact arbitrary-SLP additive/affine prediction algorithms.

Everything in this module is exact integer / boolean / GF(2) arithmetic.  No
floating point, random sampling, or wall-clock timing is used.  The module
reuses the Round-7 SLP / affine-rule / dyadic-matrix primitives from
``experiments.round7_slp_algorithms.core`` and adds:

* exact automatic-sequence / carry-automaton coefficient routines;
* an exact demand-driven offset-residue SLP DP for arbitrary binary SLPs on
  the infinite zero-background line and on dyadic rings (N = 2^H);
* exact O(g) query algorithms for arbitrary SLPs at all-ones binary times
  T = 2^L - 1 for Rules 60, 90, 102 and 150 on the infinite line;
* exact counterexample families and resource counters for candidate
  polynomial methods (canonical-dyadic recompression, offset-state DP,
  naive height-only dyadic recurrence, padded-dyadic embedding of a
  non-dyadic ring);
* exact 2-kernel closure / GF(2) span-rank measurement of ring coefficient
  sequences.

Models
------
``infinite``  infinite line, initial row supported on ``[0, N)`` and zero
              outside; the local rule is applied everywhere.
``ring``      finite periodic ring of width ``N``.  The offset-residue DP
              implements only dyadic rings ``N = 2^H``; non-dyadic wraps are
              handled by the exact Round-7 term/cone fallbacks and are audited
              as a separate obstruction.

Rule convention matches the project calibration:
``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1``.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from experiments.round7_slp_algorithms import core as r7

ResourceLimitError = r7.ResourceLimitError
NotAffineRuleError = r7.NotAffineRuleError
ModelError = r7.ModelError
SLP1 = r7.SLP1

MAT_IDENTITY = r7.MAT_IDENTITY
MAT_ZERO = r7.MAT_ZERO
START_STATE_INDEX = r7.START_STATE_INDEX


class UnsupportedRuleError(ValueError):
    """Raised when a special-T shortcut does not cover the requested rule."""


# ---------------------------------------------------------------------------
# Grammar builders for exact counterexample and validation families
# ---------------------------------------------------------------------------


def _build_balanced_in_slp(b: SLP1, word: Sequence[int]) -> int:
    """Build a balanced sub-DAG for ``word`` inside an existing SLP builder."""
    if not word:
        raise ValueError("empty word")
    if len(word) == 1:
        return b.bit(int(word[0]) & 1)

    def rec(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return b.bit(int(word[lo]) & 1)
        mid = (lo + hi) // 2
        return b.cat(rec(lo, mid), rec(mid, hi))

    return rec(0, len(word))


def fibonacci_word(k: int) -> Tuple[int, ...]:
    """Finite Fibonacci words: lengths 1, 2, 3, 5, 8, ... for k = 0, 1, ..."""
    if k < 0:
        raise ValueError("k must be nonnegative")
    if k == 0:
        return (0,)
    if k == 1:
        return (0, 1)
    a = (0,)
    c = (0, 1)
    for _ in range(2, k + 1):
        a, c = c, c + a
    return c


def fibonacci_slp(k: int) -> SLP1:
    """Hash-consed SLP for :func:`fibonacci_word` with k + 2 reachable nodes."""
    if k < 0:
        raise ValueError("k must be nonnegative")
    b = SLP1()
    if k == 0:
        root = b.bit(0)
    elif k == 1:
        root = b.cat(b.bit(0), b.bit(1))
    else:
        a = b.bit(0)
        c = b.cat(b.bit(0), b.bit(1))
        for _ in range(2, k + 1):
            a, c = c, b.cat(c, a)
        root = c
    b.root = root
    return b


def thue_morse_word(k: int) -> Tuple[int, ...]:
    """Thue-Morse block of length 2^k (t(0)=0, t(1)=1)."""
    if k < 0:
        raise ValueError("k must be nonnegative")
    cur = (0,)
    for _ in range(k):
        cur = cur + tuple(1 - x for x in cur)
    return cur


def thue_morse_pair_slp(k: int) -> Tuple[SLP1, int, int]:
    """SLP DAG for A_k = Thue-Morse block and B_k = its complement.

    Returns ``(slp, root_A, root_B)``.  There are ``2 + 2*k`` reachable nodes
    (two terminals plus paired nodes for each level).
    """
    if k < 0:
        raise ValueError("k must be nonnegative")
    b = SLP1()
    A = b.bit(0)
    B = b.bit(1)
    for _ in range(k):
        A, B = b.cat(A, B), b.cat(B, A)
    return b, A, B


def separator_family_slp(k: int, rich: bool = False) -> Dict[str, Any]:
    """Explicit unaligned-family SLP used as an alignment counterexample.

    ``rich=False`` computes W = (1 0^L)^L with ``L = 2^k``: the hash-consed
    grammar has ``g = 2*k + 3`` reachable nodes and length
    ``N = L*(L+1) = 2^k*(2^k+1)``.

    ``rich=True`` uses ``u`` = the length-``L`` Thue-Morse block and
    ``W = (u 1)^L``; the grammar has ``g = 3*k + 3`` reachable nodes and the
    same length.  The macro block ``v = u 1`` is primitive for every tested
    k, so the same aligned-block lower bound applies when verified.

    In both families the repeated block starts at offsets ``m*(L+1)``, which
    hit all ``L`` residues modulo ``L = 2^k`` once ``m`` ranges over
    ``0..L-1``.
    """
    if k < 1:
        raise ValueError("separator family requires k >= 1")
    L = 1 << k
    if not rich:
        b = SLP1()
        zero = b.power2(b.bit(0), k)  # length L
        one = b.bit(1)
        v = b.cat(one, zero)  # length L + 1
        root = b.power2(v, k)  # v repeated L = 2^k times
        b.root = root
        shared_root = one
    else:
        b, A, _B = thue_morse_pair_slp(k)
        A_len = L
        one = b.bit(1)
        v = b.cat(A, one)
        if b.nodes[v].length != A_len + 1:
            raise AssertionError("unexpected macro length")
        root = b.power2(v, k)
        b.root = root
        shared_root = A
    return {
        "slp": b,
        "k": k,
        "L": L,
        "grammar_nodes_reachable": len(r7.reachable_node_ids(b)),
        "length": b.length,
        "micro_length": L,
        "macro_length": L + 1,
        "repeat_count": L,
        "shared_node": shared_root,
    }


def separator_family_word(k: int, rich: bool = False) -> Tuple[int, ...]:
    """Expanded word of the separator family (bounded caller cap)."""
    if k < 1:
        raise ValueError("separator family requires k >= 1")
    L = 1 << k
    if not rich:
        block = (1,) + (0,) * L
    else:
        block = thue_morse_word(k) + (1,)
    out: List[int] = []
    for _ in range(L):
        out.extend(block)
    return tuple(out)


def periodic_slp(
    pattern: Sequence[int],
    length: int,
    splits: Optional[Sequence[int]] = None,
) -> SLP1:
    """SLP for the length-``length`` prefix of the periodic ``pattern``.

    ``splits`` is an optional increasing list of cut positions strictly inside
    ``(0, length)``; the root is built as a right-associated concatenation of
    the corresponding intervals.  Non-uniform cuts deliberately produce a
    non-canonical grammar of a periodic word.
    """
    p = len(pattern)
    if p <= 0:
        raise ValueError("empty pattern")
    if length <= 0:
        raise ValueError("length must be positive")
    pat = tuple(int(x) & 1 for x in pattern)
    b = SLP1()
    tile_cache: Dict[int, int] = {}

    def tile_root(rot: int) -> int:
        rot %= p
        if rot not in tile_cache:
            rotated = tuple(pat[(rot + i) % p] for i in range(p))
            tile_cache[rot] = _build_balanced_in_slp(b, rotated)
        return tile_cache[rot]

    def interval_root(start: int, seg_len: int) -> int:
        if seg_len <= 0:
            raise ValueError("empty interval")
        rot = start % p
        q, r = divmod(seg_len, p)
        pieces: List[int] = []
        if q > 0:
            pieces.append(b.repeat(tile_root(rot), q))
        if r > 0:
            rotated = tuple(pat[(rot + i) % p] for i in range(p))
            pieces.append(_build_balanced_in_slp(b, rotated[:r]))
        cur = pieces[0]
        for piece in pieces[1:]:
            cur = b.cat(cur, piece)
        return cur

    if splits is None:
        root = interval_root(0, length)
    else:
        cuts = [0] + [int(c) for c in splits] + [length]
        if any(not (0 <= c <= length) for c in cuts):
            raise ValueError("split out of range")
        if any(cuts[i] >= cuts[i + 1] for i in range(len(cuts) - 1)):
            raise ValueError("splits must be strictly increasing inside (0, length)")
        roots = [interval_root(cuts[i], cuts[i + 1] - cuts[i]) for i in range(len(cuts) - 1)]
        cur = roots[0]
        for piece in roots[1:]:
            cur = b.cat(cur, piece)
        root = cur
    b.root = root
    return b


def unaligned_padded_periodic_family(
    k: int, pattern: Sequence[int] = (1, 0, 0, 1)
) -> Dict[str, Any]:
    """Padded dyadic-ring word with a shared macro block at many residues.

    Let ``L = 2^k`` and let ``u`` be the length-``L`` periodic block of
    ``pattern`` (pattern length must divide ``L``).  With ``v = u . pattern``
    of length ``L + p``, take ``M = L // p`` copies of ``v`` and pad with
    zeros to the next power of two ``N_pad = 2^H``.  The resulting word is a
    valid dyadic-ring input of length ``2^H`` whose unbalanced grammar has
    ``O(k + log p)`` nodes while the shared macro ``u`` occurs at offsets
    ``m*(L+p)`` and hence occupies many distinct residues modulo
    ``2^{ceil_log2(L)}``.
    """
    p = len(pattern)
    if p <= 0 or (p & (p - 1)) != 0:
        raise ValueError("pattern length must be a power of two")
    if k < 2 or (1 << k) % p != 0:
        raise ValueError("need k >= 2 and pattern length dividing 2^k")
    L = 1 << k
    pat = tuple(int(x) & 1 for x in pattern)
    b = SLP1()
    # Canonical dyadic block u of length L equal to pattern repeated L/p times.
    tile = _build_balanced_in_slp(b, pat)
    u = b.power2(tile, k - (p.bit_length() - 1))
    if b.nodes[u].length != L:
        raise AssertionError("macro length mismatch")
    # v = u followed by one more copy of the pattern.
    v = b.cat(u, tile)
    if b.nodes[v].length != L + p:
        raise AssertionError("unaligned macro length mismatch")
    M = L // p
    root_rep = b.repeat(v, M)
    unpadded_length = M * (L + p)
    H = r7.ceil_log2(unpadded_length)
    padded_length = 1 << H
    pad = padded_length - unpadded_length
    if pad > 0:
        zero_pad = b.repeat(b.bit(0), pad)
        root = b.cat(root_rep, zero_pad)
    else:
        root = root_rep
    b.root = root
    if b.length != padded_length:
        raise AssertionError("padding length mismatch")
    return {
        "slp": b,
        "k": k,
        "pattern": pat,
        "pattern_length": p,
        "macro_length": L,
        "repeat_count": M,
        "unpadded_length": unpadded_length,
        "padded_length": padded_length,
        "H": H,
        "padding_length": pad,
        "grammar_nodes_reachable": len(r7.reachable_node_ids(b)),
        "shared_node": u,
    }


# ---------------------------------------------------------------------------
# Canonical-dyadic recompression statistics (exact, bounded by expansion)
# ---------------------------------------------------------------------------


def canonical_dyadic_stats_from_word(
    word: Sequence[int], max_padded_length: int = 1 << 18
) -> Dict[str, Any]:
    """Exact distinct aligned-block census of the padded canonical dyadic DAG.

    Pads ``word`` with zeros to ``2^H`` and counts distinct aligned blocks of
    length ``2^h`` at all positions multiples of ``2^h`` for ``h=0..H``.
    The sum over levels equals the number of distinct hash-consed nodes of the
    minimal canonical dyadic grammar for the padded word.
    """
    if not word:
        raise ValueError("empty word")
    N = len(word)
    H = r7.ceil_log2(N)
    padded_len = 1 << H
    if padded_len > max_padded_length:
        raise ResourceLimitError(
            f"padded length {padded_len} exceeds cap {max_padded_length}"
        )
    padded = tuple(int(x) & 1 for x in word) + (0,) * (padded_len - N)
    levels: List[Dict[str, int]] = []
    total_distinct = 0
    for h in range(H + 1):
        block_len = 1 << h
        blocks = {
            padded[pos : pos + block_len]
            for pos in range(0, padded_len, block_len)
        }
        distinct = len(blocks)
        levels.append(
            {
                "level": h,
                "block_length": block_len,
                "blocks": padded_len // block_len,
                "distinct_blocks": distinct,
            }
        )
        total_distinct += distinct
    return {
        "word_length": N,
        "height": H,
        "padded_length": padded_len,
        "padding_length": padded_len - N,
        "distinct_dyadic_nodes": total_distinct,
        "levels": levels,
    }


def canonical_dyadic_slp_from_word(
    word: Sequence[int], max_padded_length: int = 1 << 18
) -> Tuple[SLP1, Dict[str, Any]]:
    """Build the hash-consed canonical dyadic SLP of the zero-padded word."""
    stats = canonical_dyadic_stats_from_word(
        word, max_padded_length=max_padded_length
    )
    N = len(word)
    padded = tuple(int(x) & 1 for x in word) + (0,) * (stats["padded_length"] - N)
    slp = r7.slp_from_word(padded)
    if not r7.is_canonical_dyadic(slp):
        raise AssertionError("balanced builder on power-of-two length is not canonical")
    if len(r7.reachable_node_ids(slp)) != stats["distinct_dyadic_nodes"]:
        raise AssertionError("distinct-block census disagrees with DAG node count")
    return slp, stats


# ---------------------------------------------------------------------------
# O(g) residue-parity SLP queries and all-ones-time shortcuts
# ---------------------------------------------------------------------------


def slp_residue_parities(slp: SLP1, mod: int) -> Dict[int, List[int]]:
    """For every reachable node u, parities of bits by local position mod mod."""
    if mod <= 0:
        raise ValueError("mod must be positive")
    reachable = r7.reachable_node_ids(slp)
    parities: Dict[int, List[int]] = {}
    for u in reachable:
        node = slp.nodes[u]
        if node.op == "bit":
            row = [0] * mod
            row[0] = node.bit
            parities[u] = row
        else:
            left = parities[node.left]
            right = parities[node.right]
            shift = slp.nodes[node.left].length % mod
            row = [0] * mod
            for r in range(mod):
                row[r] = left[r] ^ right[(r - shift) % mod]
            parities[u] = row
    return parities


def slp_range_residue_xor(
    slp: SLP1,
    lo: int,
    hi: int,
    mod: int,
    allowed_residues: Sequence[int],
    parities: Optional[Dict[int, List[int]]] = None,
    max_visits: int = 100000,
) -> Dict[str, Any]:
    """XOR of bits at positions j in [lo, hi) with j mod mod allowed.

    The interval is clipped to [0, N).  Uses at most the canonical interval
    cover of the parse tree (O(depth) partial nodes, O(depth) full-cover
    nodes); node parities are computed once in O(g).
    """
    if mod <= 0:
        raise ValueError("mod must be positive")
    if not parities:
        parities = slp_residue_parities(slp, mod)
    allowed = {int(r) % mod for r in allowed_residues}
    allowed_bool = [r in allowed for r in range(mod)]
    N = slp.length
    lo = max(0, int(lo))
    hi = min(N, int(hi))
    if lo >= hi:
        return {
            "bit": 0,
            "visits": 0,
            "cover_nodes": 0,
            "node_parity_evaluations": len(parities),
            "clipped_interval": (lo, hi),
        }
    stats = {"visits": 0, "cover_nodes": 0}

    def rec(u: int, start: int, end: int) -> int:
        stats["visits"] += 1
        if stats["visits"] > max_visits:
            raise ResourceLimitError(
                f"range query visits exceeded cap {max_visits}"
            )
        node = slp.nodes[u]
        if lo <= start and end <= hi:
            stats["cover_nodes"] += 1
            row = parities[u]
            offset = start % mod
            val = 0
            for r in range(mod):
                if allowed_bool[(offset + r) % mod]:
                    val ^= row[r]
            return val
        if node.op == "bit":
            # Integer bounds and a leaf intersecting the clipped interval mean
            # the leaf is fully covered; this branch is a safety fallback.
            return node.bit if allowed_bool[start % mod] else 0
        mid = start + slp.nodes[node.left].length
        val = 0
        if lo < mid and start < hi:
            val ^= rec(node.left, start, mid)
        if hi > mid and end > lo:
            val ^= rec(node.right, mid, end)
        return val

    bit = rec(slp.root, 0, N)
    return {
        "bit": bit,
        "visits": stats["visits"],
        "cover_nodes": stats["cover_nodes"],
        "node_parity_evaluations": len(parities),
        "clipped_interval": (lo, hi),
    }


def rule150_all_ones_support_formula(L: int, x: int) -> int:
    """Exact support of p(S)^(2^L - 1) for Rule 150 on the infinite line.

    Coefficient at exponent x is 1 iff |x| <= 2^L - 1 and
    |x| mod 3 != (2^L mod 3) = (1 for even L, 2 for odd L).
    """
    if L < 1:
        raise ValueError("L must be positive")
    T = (1 << L) - 1
    if x < -T or x > T:
        return 0
    r = 1 if (L % 2 == 0) else 2
    return 1 if (abs(x) % 3) != r else 0


def predict_all_ones_T(
    slp: SLP1,
    rule: int,
    L: int,
    i: int,
    model: str = "infinite",
) -> Dict[str, Any]:
    """Exact O(g) query for an arbitrary SLP at all-ones time T = 2^L - 1.

    Supported on the infinite zero-background line for affine rules whose
    linear part is Rule 60, 90, 102 or 150.  The support of the linear
    operator is a union of at most two intervals with residue constraints:

    * Rule 60  : x = i-j in [0, T]                  -> j in [i-T, i].
    * Rule 102 : x = i-j in [-T, 0]                 -> j in [i, i+T].
    * Rule 90  : |x| <= T and x odd                 -> interval with j parity
                                                       opposite to i parity.
    * Rule 150 : |x| <= T and |x| mod 3 != 2^L mod 3 -> two signed intervals,
                                                       excluding one residue
                                                       class mod 3 each.
    """
    if not r7.is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if model != "infinite":
        raise ModelError(
            "the all-ones-T shortcut is implemented for model='infinite'"
        )
    if L < 1:
        raise ValueError("L must be positive")
    linear_rule = r7.linear_part_rule(rule)
    if linear_rule not in (60, 90, 102, 150):
        raise UnsupportedRuleError(
            f"all-ones-T shortcut not defined for linear rule {linear_rule}"
        )
    T = (1 << L) - 1
    N = slp.length
    queries: List[Dict[str, Any]] = []
    if linear_rule == 60:
        res = slp_range_residue_xor(slp, i - T, i + 1, 1, (0,))
        queries.append(
            {
                "interval": (i - T, i + 1),
                "mod": 1,
                "allowed_residues": (0,),
                **res,
            }
        )
        linear_bit = res["bit"]
        condition = "contiguous interval [i-T, i]"
    elif linear_rule == 102:
        res = slp_range_residue_xor(slp, i, i + T + 1, 1, (0,))
        queries.append(
            {
                "interval": (i, i + T + 1),
                "mod": 1,
                "allowed_residues": (0,),
                **res,
            }
        )
        linear_bit = res["bit"]
        condition = "contiguous interval [i, i+T]"
    elif linear_rule == 90:
        allowed = (1 - (i & 1),)
        res = slp_range_residue_xor(slp, i - T, i + T + 1, 2, allowed)
        queries.append(
            {
                "interval": (i - T, i + T + 1),
                "mod": 2,
                "allowed_residues": allowed,
                **res,
            }
        )
        linear_bit = res["bit"]
        condition = "|i-j|<=T and (i-j) odd"
    else:  # Rule 150
        rL = 1 if (L % 2 == 0) else 2
        allowed_pos = tuple(x for x in range(3) if x != ((i - rL) % 3))
        allowed_neg = tuple(x for x in range(3) if x != ((i + rL) % 3))
        res_pos = slp_range_residue_xor(slp, i - T, i + 1, 3, allowed_pos)
        res_neg = slp_range_residue_xor(slp, i + 1, i + T + 1, 3, allowed_neg)
        queries.append(
            {
                "interval": (i - T, i + 1),
                "mod": 3,
                "allowed_residues": allowed_pos,
                "side": "i-j>=0",
                **res_pos,
            }
        )
        queries.append(
            {
                "interval": (i + 1, i + T + 1),
                "mod": 3,
                "allowed_residues": allowed_neg,
                "side": "i-j<0",
                **res_neg,
            }
        )
        linear_bit = res_pos["bit"] ^ res_neg["bit"]
        condition = "|i-j|<=T and |i-j| mod 3 != 2^L mod 3"
    D = r7.polynomial_terms(linear_rule)
    affine_const = (
        r7.affine_accumulation(T, D) if r7.rule_constant_term(rule) else 0
    )
    bit = linear_bit ^ affine_const
    return {
        "bit": bit,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "linear_rule": linear_rule,
        "L": L,
        "time_bits": L,
        "time_mod_2": T & 1,
        "target": i,
        "grammar_length": N,
        "support_condition": condition,
        "queries": queries,
        "range_visits": sum(q["visits"] for q in queries),
        "range_cover_nodes": sum(q["cover_nodes"] for q in queries),
        "node_parity_evaluations": sum(
            q["node_parity_evaluations"] for q in queries
        ),
        "declared_row_bits": N,
    }


# ---------------------------------------------------------------------------
# Exact offset-residue SLP DP (arbitrary SLP; infinite line or dyadic ring)
# ---------------------------------------------------------------------------


def offset_table_upper_bound(slp: SLP1) -> Dict[str, Any]:
    """Full-residue-table entry upper bound sum_u 2^{ceil_log2 len(u)}."""
    reachable = r7.reachable_node_ids(slp)
    total = 0
    max_entries = 0
    for u in reachable:
        L = slp.nodes[u].length
        h = r7.ceil_log2(L)
        entries = 1 << h
        total += entries
        if entries > max_entries:
            max_entries = entries
    return {
        "reachable_nodes": len(reachable),
        "full_table_entries": total,
        "max_per_node_entries": max_entries,
    }


class OffsetResidueDP:
    """Demand-driven offset-residue 4-state matrix DP for an arbitrary SLP.

    For a node ``u`` of length ``L_u`` let ``h_u = ceil_log2(L_u)``.  For a
    residue ``r in [0, 2^{h_u})`` the DP memoizes a pair of 4x4 matrices
    ``(L_u(r,0), L_u(r,1))`` such that for any absolute offset
    ``O = q*2^{h_u} + r`` the weighted low-bit transition sum over positions
    ``O + t`` (``0 <= t < L_u``) is

        L_u(r,0) * HighProd(q) + L_u(r,1) * HighProd(q+1),

    where ``HighProd`` processes bit levels ``h_u .. H-1`` of the quotient.
    At the root ``O = 0`` and ``h_root = ceil_log2(N)`` only the ``c=0``
    matrix is needed, and the high acceptance vector accounts for levels
    ``>= h_root``.  Every concatenation promotes each child's stored residue
    pair through the intermediate bit levels, so the recursion is exact for
    arbitrary SLP shapes.  The only potential blow-up is the number of
    distinct requested residues per shared node.
    """

    def __init__(
        self,
        slp: SLP1,
        rule: int,
        T: int,
        i: int,
        model: str = "infinite",
        max_states: int = 200000,
        max_matrix_multiplications: int = 5000000,
    ) -> None:
        if not r7.is_affine_rule(rule):
            raise NotAffineRuleError(rule)
        if model not in ("infinite", "ring"):
            raise ModelError(model)
        if T < 0:
            raise ValueError("time must be nonnegative")
        N = slp.length
        if model == "ring" and (N & (N - 1)) != 0:
            raise ModelError(
                "offset-residue DP implements only dyadic ring widths N=2^H"
            )
        self.slp = slp
        self.rule = rule
        self.T = T
        self.i = i
        self.model = model
        self.N = N
        self.H = r7.ceil_log2(N)
        self.D = r7.polynomial_terms(r7.linear_part_rule(rule))
        self.i_eff = i % N if model == "ring" else i
        self.lows = r7.build_low_transitions(self.D, T, self.i_eff, self.H)
        if model == "infinite":
            self.accept_mask, self.high_levels_processed = (
                r7.final_accept_mask_infinite(self.D, T, self.i_eff, self.H)
            )
            self.shortcut_zero = self.accept_mask == 0
            self.high_time_factor = 1
        else:
            self.accept_mask = 0b1111
            self.high_levels_processed = 0
            m = len(self.D) & 1
            self.high_time_factor = (
                0 if (m == 0 and (T >> self.H) != 0) else 1
            )
            self.shortcut_zero = self.high_time_factor == 0
        self.max_states = max_states
        self.max_matrix_multiplications = max_matrix_multiplications
        self.memo: Dict[Tuple[int, int], Tuple[Tuple[int, ...], Tuple[int, ...]]] = {}
        self.matrix_multiplications = 0
        self.matrix_adds = 0
        self.middle_levels = 0
        self.max_recursion_depth = 0
        self._depth = 0
        self._h_cache: Dict[int, int] = {}

    def _node_h(self, length: int) -> int:
        h = self._h_cache.get(length)
        if h is None:
            h = r7.ceil_log2(length)
            self._h_cache[length] = h
        return h

    def _middle(self, lo: int, hi: int, value: int) -> Tuple[int, ...]:
        """Product of level transitions lo..hi-1 for the bits of value."""
        if hi <= lo:
            return MAT_IDENTITY
        bits_len = hi - lo
        val = value & ((1 << bits_len) - 1)
        if bits_len == 1:
            return self.lows[lo][val & 1]
        prod = self.lows[lo][val & 1]
        self.middle_levels += 1
        for r in range(lo + 1, hi):
            bit = (val >> (r - lo)) & 1
            prod = r7.gf2_mat_mul(prod, self.lows[r][bit])
            self.matrix_multiplications += 1
            if self.matrix_multiplications > self.max_matrix_multiplications:
                raise ResourceLimitError(
                    "offset DP matrix multiplications exceeded cap "
                    f"{self.max_matrix_multiplications}"
                )
            self.middle_levels += 1
        return prod

    def _mul(self, A: Tuple[int, ...], B: Tuple[int, ...]) -> Tuple[int, ...]:
        self.matrix_multiplications += 1
        if self.matrix_multiplications > self.max_matrix_multiplications:
            raise ResourceLimitError(
                "offset DP matrix multiplications exceeded cap "
                f"{self.max_matrix_multiplications}"
            )
        return r7.gf2_mat_mul(A, B)

    def _add(
        self, A: Tuple[int, ...], B: Tuple[int, ...]
    ) -> Tuple[int, ...]:
        self.matrix_adds += 1
        return tuple(A[r] ^ B[r] for r in range(4))

    def pair(
        self, u: int, r: int
    ) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
        node = self.slp.nodes[u]
        L = node.length
        h = self._node_h(L)
        if h > 0:
            r %= 1 << h
        else:
            r = 0
        key = (u, r)
        cached = self.memo.get(key)
        if cached is not None:
            return cached
        if len(self.memo) >= self.max_states:
            raise ResourceLimitError(
                f"offset DP state count exceeded cap {self.max_states}"
            )
        self._depth += 1
        if self._depth > self.max_recursion_depth:
            self.max_recursion_depth = self._depth
        try:
            if node.op == "bit":
                res = (MAT_IDENTITY, MAT_ZERO) if node.bit else (MAT_ZERO, MAT_ZERO)
            else:
                left_node = self.slp.nodes[node.left]
                right_node = self.slp.nodes[node.right]
                lv = left_node.length
                hz = self._node_h(right_node.length)
                hv = self._node_h(lv)
                out0 = MAT_ZERO
                out1 = MAT_ZERO
                # Left child at offset O: residue r mod 2^{h_v}; middle bits
                # of the quotient are determined by r >> h_v plus its carry.
                rv = r % (1 << hv) if hv > 0 else 0
                av = r >> hv
                M0, M1 = self.pair(node.left, rv)
                for cv, Mv in ((0, M0), (1, M1)):
                    if Mv == MAT_ZERO:
                        continue
                    mid = av + cv
                    if h > hv:
                        bits = mid & ((1 << (h - hv)) - 1)
                        Mmid = self._middle(hv, h, bits)
                        contrib = self._mul(Mv, Mmid)
                        cout = mid >> (h - hv)
                    else:
                        contrib = Mv
                        cout = mid
                    if cout == 0:
                        out0 = self._add(out0, contrib)
                    elif cout == 1:
                        out1 = self._add(out1, contrib)
                    else:
                        raise AssertionError("unexpected promotion carry")
                # Right child at absolute offset O + lv.
                X = r + lv
                cshift = X >> h
                rz_full = X - (cshift << h)
                rz = rz_full % (1 << hz) if hz > 0 else 0
                az = rz_full >> hz
                M0, M1 = self.pair(node.right, rz)
                for cz, Mz in ((0, M0), (1, M1)):
                    if Mz == MAT_ZERO:
                        continue
                    mid = az + cz
                    if h > hz:
                        bits = mid & ((1 << (h - hz)) - 1)
                        Mmid = self._middle(hz, h, bits)
                        contrib = self._mul(Mz, Mmid)
                        cout = mid >> (h - hz)
                    else:
                        contrib = Mz
                        cout = mid
                    ctot = cshift + cout
                    if ctot == 0:
                        out0 = self._add(out0, contrib)
                    elif ctot == 1:
                        out1 = self._add(out1, contrib)
                    else:
                        raise AssertionError("unexpected total promotion carry")
                res = (out0, out1)
            self.memo[key] = res
            return res
        finally:
            self._depth -= 1

    def query(self) -> Dict[str, Any]:
        affine_const = (
            r7.affine_accumulation(self.T, self.D)
            if r7.rule_constant_term(self.rule)
            else 0
        )
        if self.shortcut_zero:
            linear_bit = 0
            root_pair = (MAT_ZERO, MAT_ZERO)
        else:
            root_pair = self.pair(self.slp.root, 0)
            M0, M1 = root_pair
            linear_bit = (
                M0[START_STATE_INDEX] & self.accept_mask
            ).bit_count() & 1
        per_node: Dict[int, int] = {}
        for u, _r in self.memo:
            per_node[u] = per_node.get(u, 0) + 1
        max_states_one_node = max(per_node.values()) if per_node else 0
        distinct_values = len(set(self.memo.values())) if self.memo else 0
        state_bits = 0
        for (u, _r) in self.memo:
            h = self._node_h(self.slp.nodes[u].length)
            state_bits += 32 + h
        transition_bits = 16 * (2 * self.H + 1)
        matrix_bits = 32 * len(self.memo)
        reachable = r7.reachable_node_ids(self.slp)
        return {
            "bit": linear_bit ^ affine_const,
            "linear_bit": linear_bit,
            "affine_constant": affine_const,
            "model": self.model,
            "rule": self.rule,
            "time": self.T,
            "target": self.i,
            "grammar_length": self.N,
            "grammar_height": self.H,
            "grammar_nodes_reachable": len(reachable),
            "memo_states": len(self.memo),
            "max_states_one_node": max_states_one_node,
            "distinct_pair_values": distinct_values,
            "matrix_multiplications": self.matrix_multiplications,
            "matrix_adds": self.matrix_adds,
            "middle_levels": self.middle_levels,
            "max_recursion_depth": self.max_recursion_depth,
            "transition_build_levels": self.H,
            "high_levels_processed": self.high_levels_processed,
            "shortcut_zero": self.shortcut_zero,
            "root_carry1_zero": root_pair[1] == MAT_ZERO,
            "declared_matrix_bits": matrix_bits,
            "declared_state_bits": state_bits,
            "declared_transition_bits": transition_bits,
            "declared_memory_bits": state_bits + transition_bits,
        }


def predict_offset_dp(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    model: str = "infinite",
    max_states: int = 200000,
    max_matrix_multiplications: int = 5000000,
) -> Dict[str, Any]:
    """Exact arbitrary-SLP offset-residue DP query (infinite or dyadic ring)."""
    return OffsetResidueDP(
        slp,
        rule,
        T,
        i,
        model=model,
        max_states=max_states,
        max_matrix_multiplications=max_matrix_multiplications,
    ).query()


# ---------------------------------------------------------------------------
# Candidate methods refuted by exact counterexamples
# ---------------------------------------------------------------------------


def predict_naive_height_dp(
    slp: SLP1, rule: int, T: int, i: int, model: str = "infinite"
) -> Dict[str, Any]:
    """Candidate: apply the canonical dyadic matrix recurrence by node height.

    For any node u this uses level ``h-1`` with ``h = ceil_log2(len(u))`` and
    computes ``M_u = M_left * A_{h-1}^0 + M_right * A_{h-1}^1`` without the
    offset-residue promotion.  It is exact only on aligned canonical dyadic
    nodes; otherwise it is a demonstrably wrong candidate.
    """
    if not r7.is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if model not in ("infinite", "ring"):
        raise ModelError(model)
    D = r7.polynomial_terms(r7.linear_part_rule(rule))
    N = slp.length
    H = r7.ceil_log2(N)
    i_eff = i % N if model == "ring" else i
    lows = r7.build_low_transitions(D, T, i_eff, H)
    if model == "infinite":
        accept_mask, _ = r7.final_accept_mask_infinite(D, T, i_eff, H)
    else:
        if N & (N - 1) != 0:
            raise ModelError("naive height DP ring requires dyadic N")
        m = len(D) & 1
        if m == 0 and (T >> H) != 0:
            accept_mask = 0
        else:
            accept_mask = 0b1111
    memo: Dict[int, Tuple[int, ...]] = {}
    node_evals = 0
    matmuls = 0

    def rec(u: int) -> Tuple[int, ...]:
        nonlocal node_evals, matmuls
        if u in memo:
            return memo[u]
        node = slp.nodes[u]
        if node.op == "bit":
            res = MAT_IDENTITY if node.bit else MAT_ZERO
        else:
            h = r7.ceil_log2(node.length)
            if h <= 0:
                raise ValueError("invalid node height")
            ML = rec(node.left)
            MR = rec(node.right)
            A0, A1 = lows[h - 1]
            X = r7.gf2_mat_mul(ML, A0)
            Y = r7.gf2_mat_mul(MR, A1)
            matmuls += 2
            res = tuple(X[r] ^ Y[r] for r in range(4))
        node_evals += 1
        memo[u] = res
        return res

    M = rec(slp.root)
    linear_bit = (M[START_STATE_INDEX] & accept_mask).bit_count() & 1
    affine_const = (
        r7.affine_accumulation(T, D) if r7.rule_constant_term(rule) else 0
    )
    return {
        "bit": linear_bit ^ affine_const,
        "linear_bit": linear_bit,
        "affine_constant": affine_const,
        "model": model,
        "rule": rule,
        "time": T,
        "target": i,
        "grammar_length": N,
        "node_evaluations": node_evals,
        "matrix_multiplications": matmuls,
    }


def predict_ring_via_dyadic_padding(
    slp: SLP1,
    rule: int,
    T: int,
    i: int,
    max_padded_length: int = 1 << 16,
) -> Dict[str, Any]:
    """Candidate: treat a non-dyadic ring of width N as a 2^H ring.

    Expands the (small) word, pads with zeros to ``2^H``, builds the canonical
    dyadic grammar of the padded word, and runs the Round-7 dyadic-ring
    contraction on width ``2^H``.  This ignores the modulo-N wrap and is an
    exact counterexample target for non-dyadic cyclic offsets.
    """
    word = r7.slp_expand(slp, max_len=max_padded_length)
    padded_slp, stats = canonical_dyadic_slp_from_word(
        word, max_padded_length=max_padded_length
    )
    fast = r7.predict_dyadic(padded_slp, rule, T, i, model="ring")
    return {
        "bit": fast["bit"],
        "model": "dyadic_padded_ring_candidate",
        "source_ring_width": len(word),
        "padded_ring_width": stats["padded_length"],
        "padded_slp_nodes": len(r7.reachable_node_ids(padded_slp)),
        "dyadic_matrix_multiplications": fast["matrix_multiplications"],
        "dyadic_bit": fast["bit"],
    }


# ---------------------------------------------------------------------------
# Exact carry-automaton coefficients and 2-kernel representation measurements
# ---------------------------------------------------------------------------


def carry_coefficient_infinite(D: Sequence[int], T: int, x: int) -> int:
    """Standalone two-state ({-1,0} carry) Frobenius DP on the integer line."""
    if T < 0:
        raise ValueError("time must be nonnegative")
    D_tuple = tuple(int(d) for d in D)
    L = max(T.bit_length(), abs(x).bit_length() + 2, 2) + 3
    sign = 1 if x < 0 else 0
    states: Dict[int, int] = {0: 1}
    for r in range(L):
        Tb = (T >> r) & 1
        xb = (x >> r) & 1
        digits = D_tuple if Tb else (0,)
        nxt: Dict[int, int] = {}
        for carry, val in states.items():
            for d in digits:
                if ((carry + d - xb) & 1) == 0:
                    c2 = (carry + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ val
        states = {c: v for c, v in nxt.items() if v}
        if not states:
            return 0
    return states.get(-sign, 0)


def carry_coefficient_ring_dyadic(
    D: Sequence[int], T: int, x: int, N: int
) -> int:
    """Standalone carry DP for a dyadic ring N=2^H."""
    if N <= 0 or (N & (N - 1)) != 0:
        raise ValueError("dyadic ring width required")
    D_tuple = tuple(int(d) for d in D)
    H = N.bit_length() - 1
    m = len(D_tuple) & 1
    if (T >> H) != 0 and m == 0:
        return 0
    xm = x % N
    states: Dict[int, int] = {0: 1}
    for r in range(H):
        Tb = (T >> r) & 1
        xb = (xm >> r) & 1
        digits = D_tuple if Tb else (0,)
        nxt: Dict[int, int] = {}
        for carry, val in states.items():
            for d in digits:
                if ((carry + d - xb) & 1) == 0:
                    c2 = (carry + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ val
        states = {c: v for c, v in nxt.items() if v}
    total = 0
    for v in states.values():
        total ^= v
    return total


def _cyclic_poly_mul(a: int, b: int, N: int, mask: int) -> int:
    """Cyclic convolution mod 2 of two length-N bitmask polynomials."""
    out = 0
    aa = a
    while aa:
        low = aa & -aa
        shift = low.bit_length() - 1
        if shift == 0:
            out ^= b
        else:
            out ^= ((b << shift) | (b >> (N - shift))) & mask
        aa ^= low
    return out & mask


def ring_polynomial_vector(rule: int, T: int, N: int) -> int:
    """Exact coefficient vector of p(S)^T mod (S^N - 1), packed as bitmask.

    Uses binary exponentiation of the GF(2) polynomial p(S) in the ring
    GF(2)[S]/(S^N - 1).  Intended for small N (bounded kernel measurements)
    and arbitrary nonnegative T (including huge T).
    """
    if not r7.is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    if N <= 0:
        raise ValueError("N must be positive")
    D = r7.polynomial_terms(r7.linear_part_rule(rule))
    mask = (1 << N) - 1
    base = 0
    for d in D:
        base ^= 1 << (d % N)
    result = 1  # p^0 = 1
    cur = base
    tt = T
    while tt:
        if tt & 1:
            result = _cyclic_poly_mul(result, cur, N, mask)
        tt >>= 1
        if tt:
            cur = _cyclic_poly_mul(cur, cur, N, mask)
    return result & mask


def _gf2_rank_of_masks(vectors: Sequence[int]) -> int:
    basis: Dict[int, int] = {}
    for v in vectors:
        x = int(v)
        while x:
            pivot = x.bit_length() - 1
            if pivot in basis:
                x ^= basis[pivot]
            else:
                basis[pivot] = x
                break
    return len(basis)


def two_kernel_closure_periodic(
    vec_int: int, N: int, cap: int = 200000
) -> Dict[str, Any]:
    """Exact 2-kernel closure and GF(2) span rank of a period-N vector.

    The 2-kernel is the closure of f under the Cartier operators
    ``(E f)(n) = f(2n)`` and ``(O f)(n) = f(2n+1)``; both are represented as
    period-N vectors (their minimal period may divide N).  Bounded by ``cap``;
    if the closure would exceed the cap, ``capped`` is True and sizes are None.
    """
    if N <= 0:
        raise ValueError("N must be positive")
    if vec_int == 0:
        return {
            "kernel_size": 1,
            "span_rank": 0,
            "capped": False,
            "N": N,
        }
    start = int(vec_int) & ((1 << N) - 1)
    seen: Set[int] = {start}
    frontier = [start]
    while frontier:
        v = frontier.pop()
        w0 = 0
        w1 = 0
        for j in range(N):
            if (v >> ((2 * j) % N)) & 1:
                w0 |= 1 << j
            if (v >> ((2 * j + 1) % N)) & 1:
                w1 |= 1 << j
        for w in (w0, w1):
            if w not in seen:
                if len(seen) >= cap:
                    return {
                        "kernel_size": None,
                        "span_rank": None,
                        "capped": True,
                        "N": N,
                    }
                seen.add(w)
                frontier.append(w)
    return {
        "kernel_size": len(seen),
        "span_rank": _gf2_rank_of_masks(list(seen)),
        "capped": False,
        "N": N,
    }


def two_kernel_closure_infinite(
    rule: int, T: int, cap: int = 200000
) -> Dict[str, Any]:
    """Exact 2-kernel closure size of the infinite-line coefficient sequence.

    Uses the finite support bound: every sequence in the 2-kernel of c_T is
    supported in ``[-T-2, T+2]``, so the window representation is exact.
    """
    if not r7.is_affine_rule(rule):
        raise NotAffineRuleError(rule)
    if T < 0:
        raise ValueError("time must be nonnegative")
    B = T + 2
    base = tuple(
        r7.coefficient_power_additive(rule, T, n, modulus=None)
        for n in range(-B, B + 1)
    )
    seen: Set[Tuple[int, ...]] = {base}
    frontier = [base]
    idx = {n: i for i, n in enumerate(range(-B, B + 1))}

    def decimate(v: Tuple[int, ...], r: int) -> Tuple[int, ...]:
        out = []
        for n in range(-B, B + 1):
            arg = 2 * n + r
            out.append(v[idx[arg]] if -B <= arg <= B else 0)
        return tuple(out)

    while frontier:
        v = frontier.pop()
        for r in (0, 1):
            w = decimate(v, r)
            if w not in seen:
                if len(seen) >= cap:
                    return {
                        "kernel_size": None,
                        "capped": True,
                        "window_radius": B,
                    }
                seen.add(w)
                frontier.append(w)
    return {
        "kernel_size": len(seen),
        "capped": False,
        "window_radius": B,
    }


def odd_part(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    return n // (n & -n)
