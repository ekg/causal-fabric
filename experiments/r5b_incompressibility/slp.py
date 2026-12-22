"""Grammar/DAG compression measures for binary spacetime diagram strings.

Classes implemented
------------------
1. ``min_slp_size``: exact minimum binary SLP size (number of nonterminals,
   root included) via a 0/1 integer program solved with SciPy/HiGHS and
   verified by reconstructing the string; for short strings cross-checked by
   exhaustive grammar enumeration.  The problem is NP-hard in general (see
   notes.md external citation); this implementation is an exact finite solver,
   not a polynomial-time claim.
2. ``repl_pair_grammar``: deterministic RePair grammar.  ``equiv_size`` turns
   the grammar + final sequence into a binary SLP by adding at most L-1 root
   concatenation rules, so it is directly comparable to ``min_slp_size`` and
   is always an upper bound on the minimum.
3. ``dyadic_block_dag``: canonical hash-consed balanced binary block DAG for
   a 2D rectangle (leaves are bits, internal nodes are shared subrectangles).
   Its size is an exact deterministic canonical size, not an optimized size.

Exactness of the MILP formulation
---------------------------------
Every nonterminal of a reduced binary grammar derives a distinct substring of
the target string s, a split of a substring is a prefix/suffix decomposition,
and every non-root selected substring must be used in the split of a larger
selected substring.  These constraints are enforced by the ILP; the solver
reports zero gap and a dual bound above ``opt-1`` (objective is integer), and
the extracted grammar is expanded and compared exactly to s.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

# ---------------------------------------------------------------------------
# Validation / expansion helpers
# ---------------------------------------------------------------------------


def _check_binary_string(s: str) -> None:
    if not isinstance(s, str) or not s or any(c not in "01" for c in s):
        raise ValueError("expected a non-empty binary string")


def expand_grammar(
    rules: Sequence[Tuple[str, str, str]], root_name: str
) -> str:
    """Expand rules ``(lhs, rhs_a, rhs_b)`` in chronological order."""
    values: Dict[str, str] = {}
    for lhs, a, b in rules:
        if lhs in values:
            raise ValueError(f"duplicate nonterminal {lhs}")
        va = a if a in ("0", "1") else values[a]
        vb = b if b in ("0", "1") else values[b]
        values[lhs] = va + vb
    return values[root_name] if root_name in values else root_name


def _verify_grammar(
    s: str, rules: Sequence[Tuple[str, str, str]], root_name: str
) -> bool:
    """Check binary syntax, ordering, and exact expansion of s."""
    seen = set()
    for lhs, a, b in rules:
        if lhs in seen:
            return False
        for sym in (a, b):
            if sym not in ("0", "1") and sym not in seen:
                return False
        seen.add(lhs)
    if not rules:
        return root_name == s and s in ("0", "1")
    if root_name not in seen:
        return False
    try:
        return expand_grammar(rules, root_name) == s
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Exact minimum binary SLP via 0/1 ILP
# ---------------------------------------------------------------------------


def distinct_substrings_length_at_least_2(s: str) -> List[str]:
    n = len(s)
    return sorted(
        {s[i:j] for i in range(n) for j in range(i + 2, n + 1)},
        key=lambda v: (len(v), v),
    )


def _build_slp_ilp(s: str):
    subs = distinct_substrings_length_at_least_2(s)
    index = {v: i for i, v in enumerate(subs)}
    m = len(subs)
    splits = []
    v_splits: List[List[int]] = [[] for _ in range(m)]
    used_in: List[List[int]] = [[] for _ in range(m)]
    for i, v in enumerate(subs):
        for k in range(1, len(v)):
            a, b = v[:k], v[k:]
            ai = index.get(a)
            bi = index.get(b)
            z = len(splits)
            splits.append(
                (
                    i,
                    ai if ai is not None else a,
                    bi if bi is not None else b,
                    ai is not None,
                    bi is not None,
                )
            )
            v_splits[i].append(z)
            if ai is not None:
                used_in[ai].append(z)
            if bi is not None:
                used_in[bi].append(z)
    root = index[s]
    return {
        "subs": subs,
        "index": index,
        "m": m,
        "splits": splits,
        "v_splits": v_splits,
        "used_in": used_in,
        "root": root,
        "nv": m,
        "nz": len(splits),
    }


def min_slp_size_with_witness(s: str) -> Dict[str, object]:
    """Solve the exact smallest binary SLP problem for one binary string.

    Returns a dict with keys: ``size`` (number of nonterminal rules including
    root; 0 for a length-1 terminal), ``rules``, ``root``, ``verified``,
    ``certified_optimal``, ``solver_status``, ``solver_obj``, ``dual_bound``,
    ``mip_gap``.  For len(s)==1, size=0 and certified_optimal=True trivially.
    """
    _check_binary_string(s)
    n = len(s)
    if n == 1:
        return {
            "string": s,
            "size": 0,
            "rules": [],
            "root": s,
            "verified": True,
            "certified_optimal": True,
            "solver_status": "terminal",
            "solver_obj": 0.0,
            "dual_bound": 0.0,
            "mip_gap": 0.0,
        }
    mod = _build_slp_ilp(s)
    subs = mod["subs"]
    splits = mod["splits"]
    v_splits = mod["v_splits"]
    used_in = mod["used_in"]
    root = mod["root"]
    m = mod["m"]
    nv, nz = mod["nv"], mod["nz"]
    nvar = nv + nz

    c = np.zeros(nvar)
    c[:nv] = 1.0
    lb = np.zeros(nvar)
    ub = np.ones(nvar)
    lb[root] = 1.0  # root must be selected

    rows: List[Dict[int, float]] = []
    lows: List[float] = []
    highs: List[float] = []

    # Exactly one selected split for each selected nonterminal.
    for i in range(m):
        row = {i: 1.0}
        for z in v_splits[i]:
            row[nv + z] = -1.0
        rows.append(row)
        lows.append(0.0)
        highs.append(0.0)

    # Every selected non-root substring is used in some selected split.
    for i in range(m):
        if i == root:
            continue
        row = {i: 1.0}
        for z in used_in[i]:
            row[nv + z] = -1.0
        rows.append(row)
        lows.append(-np.inf)
        highs.append(0.0)

    # Split selection implies selection of parent and nonterminal operands.
    for z, (vi, ai, bi, a_is_v, b_is_v) in enumerate(splits):
        rows.append({nv + z: 1.0, vi: -1.0})
        lows.append(-np.inf)
        highs.append(0.0)
        if a_is_v:
            rows.append({nv + z: 1.0, ai: -1.0})
            lows.append(-np.inf)
            highs.append(0.0)
        if b_is_v:
            rows.append({nv + z: 1.0, bi: -1.0})
            lows.append(-np.inf)
            highs.append(0.0)

    A = lil_matrix((len(rows), nvar), dtype=float)
    for r, row in enumerate(rows):
        for j, val in row.items():
            A[r, j] = val
    A = A.tocsr()

    res = milp(
        c=c,
        integrality=np.ones(nvar),
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(A, np.array(lows), np.array(highs)),
        options={"mip_rel_gap": 0.0, "presolve": True},
    )
    if not res.success:
        raise RuntimeError(f"MILP failed for {s!r}: {res.message}")

    x = np.round(res.x).astype(int)
    z_by_v: Dict[int, int] = {}
    chosen_y = 0
    for i in range(m):
        if x[i] == 1:
            chosen_y += 1
    for z in range(nz):
        if x[nv + z] == 1:
            vi = splits[z][0]
            if vi in z_by_v:
                raise RuntimeError("multiple selected splits for one substring")
            z_by_v[vi] = z

    rules: List[Tuple[str, str, str]] = []
    order: Dict[int, str] = {}

    def emit(vi: int) -> str:
        if vi in order:
            return order[vi]
        z = z_by_v.get(vi)
        if z is None:
            raise RuntimeError(f"selected substring without split: {subs[vi]!r}")
        _, aj, bj, aj_is_v, bj_is_v = splits[z]
        if aj_is_v:
            sa = emit(aj)
        else:
            sa = aj  # terminal character
        if bj_is_v:
            sb = emit(bj)
        else:
            sb = bj
        name = f"X{len(rules) + 1}"
        order[vi] = name
        rules.append((name, sa, sb))
        return name

    root_name = emit(root)
    verified = _verify_grammar(s, rules, root_name)
    size = len(rules)
    solver_obj = float(res.fun)
    dual_bound = float(res.mip_dual_bound)
    mip_gap = float(res.mip_gap)
    certified = bool(
        verified
        and res.status == 0
        and mip_gap <= 1e-9
        and dual_bound > size - 1 + 1e-6
        and abs(solver_obj - size) <= 1e-5
        and chosen_y == size
    )
    if not verified:
        raise RuntimeError(f"extracted grammar did not verify for {s!r}")
    return {
        "string": s,
        "size": size,
        "rules": rules,
        "root": root_name,
        "verified": verified,
        "certified_optimal": certified,
        "solver_status": int(res.status),
        "solver_obj": solver_obj,
        "dual_bound": dual_bound,
        "mip_gap": mip_gap,
    }


def min_slp_size(s: str) -> int:
    return int(min_slp_size_with_witness(s)["size"])


def _slp_worker(s: str) -> Tuple[str, int, bool]:
    info = min_slp_size_with_witness(s)
    return s, int(info["size"]), bool(info["certified_optimal"])


def solve_slp_batch(strings: Sequence[str], workers: int = 1) -> Dict[str, int]:
    """Exact min SLP sizes for a batch of unique strings, deterministic output."""
    unique = sorted(set(strings))
    if workers <= 1 or len(unique) <= 1:
        out = {}
        for s in unique:
            info = min_slp_size_with_witness(s)
            if not info["certified_optimal"]:
                raise RuntimeError(f"uncertified SLP optimum for {s!r}: {info}")
            out[s] = int(info["size"])
        return out
    from concurrent.futures import ProcessPoolExecutor

    out = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for s, size, certified in ex.map(_slp_worker, unique, chunksize=1):
            if not certified:
                raise RuntimeError(f"uncertified SLP optimum for {s!r}")
            out[s] = size
    return out


# ---------------------------------------------------------------------------
# Exhaustive exact enumeration for small N (independent cross-check)
# ---------------------------------------------------------------------------


def enumerate_min_slp_all_strings(N: int, gmax: int) -> Dict[str, int]:
    """Deduplicated exhaustive enumeration of all binary SLPs up to gmax rules.

    State at step i is the tuple of expanded strings of the i nonterminals;
    terminals are implicit b'0', b'1'.  Rule sequences with identical expanded
    nonterminal tuples are merged because they have identical future behavior.
    Returns the minimum rule count found for every length-N string generated.
    """
    if N < 2:
        raise ValueError("N must be >= 2")
    mins: Dict[str, int] = {}
    states = {()}
    for i in range(1, gmax + 1):
        new_states = set()
        for vals in states:
            syms = (b"0", b"1") + vals
            L = len(syms)
            for a in range(L):
                sa = syms[a]
                la = len(sa)
                for b in range(L):
                    sb = syms[b]
                    if la + len(sb) <= N:
                        new_states.add(vals + (sa + sb,))
        states = new_states
        for vals in states:
            root = vals[-1]
            if len(root) == N and root not in mins:
                mins[root] = i
        if len(mins) == (1 << N):
            break
    return {
        s.decode("ascii"): g
        for s, g in sorted(mins.items(), key=lambda kv: (kv[0].decode("ascii")))
    }


# ---------------------------------------------------------------------------
# Deterministic RePair grammar
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RePairResult:
    rule_count: int
    final_length: int
    equiv_size: int
    rules: Tuple[Tuple[int, int, int], ...]
    final_sequence: Tuple[int, ...]
    verified: bool


def repl_pair_grammar(s: str) -> RePairResult:
    """Deterministic RePair + equivalent binary-SLP size.

    Symbols 0 and 1 are terminals; new nonterminals are 2, 3, ... in creation
    order.  At each step the most frequent adjacent ordered pair is replaced;
    ties are broken by the lexicographically smallest ordered symbol pair
    (terminal ids < older nonterminal ids < newer nonterminal ids).  The
    grammar stops when no pair occurs at least twice.  Replacement occurrences
    are chosen non-overlapping from left to right.

    ``equiv_size = rule_count + max(0, final_length - 1)`` adds a right-comb
    of new binary rules to turn the final sequence into a single root; this
    makes the measure directly comparable with ``min_slp_size`` (and is an
    upper bound on it; RePair can be non-optimal, see notes.md).
    """
    _check_binary_string(s)
    seq = [int(ch) for ch in s]
    rules: List[Tuple[int, int, int]] = []
    next_symbol = 2
    while True:
        counts: Dict[Tuple[int, int], int] = {}
        for a, b in zip(seq, seq[1:]):
            counts[(a, b)] = counts.get((a, b), 0) + 1
        if not counts:
            break
        best_freq = max(counts.values())
        if best_freq < 2:
            break
        pair = min(p for p, c in counts.items() if c == best_freq)
        a, b = pair
        new_symbol = next_symbol
        next_symbol += 1
        rules.append((new_symbol, a, b))
        new_seq = []
        i = 0
        L = len(seq)
        while i < L:
            if i + 1 < L and seq[i] == a and seq[i + 1] == b:
                new_seq.append(new_symbol)
                i += 2
            else:
                new_seq.append(seq[i])
                i += 1
        seq = new_seq

    values = {0: "0", 1: "1"}
    for lhs, a, b in rules:
        values[lhs] = values[a] + values[b]
    expanded = "".join(values[sym] for sym in seq)
    verified = expanded == s
    rule_count = len(rules)
    final_length = len(seq)
    equiv_size = rule_count + max(0, final_length - 1)
    return RePairResult(
        rule_count=rule_count,
        final_length=final_length,
        equiv_size=equiv_size,
        rules=tuple(rules),
        final_sequence=tuple(seq),
        verified=verified,
    )


# ---------------------------------------------------------------------------
# Canonical dyadic block DAG (2D)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DyadicDagResult:
    internal_nodes: int
    distinct_leaves_used: int
    total_nodes: int
    full_internal_nodes: int
    full_total_nodes: int
    no_sharing: bool


def dyadic_block_dag(bitstring: str, w: int, h: int) -> DyadicDagResult:
    """Canonical hash-consed balanced binary block DAG on an h x w matrix.

    The split rule is deterministic: split rows when h >= w and h > 1,
    otherwise split columns when w > 1.  Leaves are the two terminal bits
    (ids 0 and 1).  Internal nodes are keyed by (h_block, w_block, left_id,
    right_id); identical subrectangles share a node.  ``internal_nodes`` is
    the DAG size excluding the two possible leaf ids.  An unshared split tree
    on N leaves has exactly N-1 internal nodes and 2N-1 total nodes.
    """
    _check_binary_string(bitstring)
    if w < 1 or h < 1 or len(bitstring) != w * h:
        raise ValueError("shape does not match bitstring length")
    mat = tuple(
        tuple(int(bitstring[t * w + i]) for i in range(w)) for t in range(h)
    )
    memo: Dict[Tuple[int, int, int, int], int] = {}
    counter = [0]
    leaves_used = set()

    def dfs(i0: int, j0: int, hh: int, ww: int) -> int:
        if hh == 1 and ww == 1:
            bit = mat[i0][j0]
            leaves_used.add(bit)
            return bit  # leaf ids 0 and 1
        if hh >= ww and hh > 1:
            h1 = hh // 2
            left = dfs(i0, j0, h1, ww)
            right = dfs(i0 + h1, j0, hh - h1, ww)
        else:
            if ww <= 1:
                raise RuntimeError("non-leaf block without splittable dimension")
            w1 = ww // 2
            left = dfs(i0, j0, hh, w1)
            right = dfs(i0, j0 + w1, hh, ww - w1)
        key = (hh, ww, left, right)
        if key in memo:
            return memo[key]
        node_id = 2 + counter[0]
        counter[0] += 1
        memo[key] = node_id
        return node_id

    dfs(0, 0, h, w)
    internal = counter[0]
    N = w * h
    full_internal = N - 1
    full_total = 2 * N - 1
    distinct_leaves = len(leaves_used)
    return DyadicDagResult(
        internal_nodes=internal,
        distinct_leaves_used=distinct_leaves,
        total_nodes=internal + distinct_leaves,
        full_internal_nodes=full_internal,
        full_total_nodes=full_total,
        no_sharing=(internal == full_internal),
    )
