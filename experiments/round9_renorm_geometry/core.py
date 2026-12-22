"""Exact effective geometry of boundary transducers across scales and frames.

Model and conventions
---------------------
Rule convention: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` with
``l = x_{i-1}``, ``c = x_i``, ``h = x_{i+1}``.

Block transducer of width ``w`` (open absorbing block, explicit boundary
inputs): state ``x in {0,1}^w``; per-step boundary input ``u = (u_L, u_R)``
with ``x_{-1} = u_L`` and ``x_w = u_R``; update
``x'_{i} = f_R(x_{i-1}, x_i, x_{i+1})``; Moore output ``omega(x) =
(x_0, x_{w-1})`` (current edge pair).  Persistent behavioral minimization
is the Myhill-Nerode quotient of this finite deterministic Moore machine.

All arithmetic is exact integer / GF(2); no floating point, no random state.
"""

from __future__ import annotations

from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# 1. ECA conventions and local structure
# ---------------------------------------------------------------------------


def rule_output(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def dependency_offsets(rule: int) -> Tuple[int, ...]:
    """Structural dependency offsets D subset {-1,0,+1}.

    ``+1`` means the rule depends on the right neighbour ``h = x_{i+1}`` (its
    influence moves left in space-time), ``-1`` on the left neighbour
    ``l = x_{i-1}``, ``0`` on the centre ``c = x_i``.  A slot is in ``D`` iff
    flipping it changes the local output for at least one setting of the
    other two slots.
    """
    deps: List[int] = []
    for d, slot in ((-1, 0), (0, 1), (1, 2)):
        depends = False
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    args = [l, c, h]
                    a0 = list(args)
                    a1 = list(args)
                    a0[slot] = 0
                    a1[slot] = 1
                    if rule_output(rule, *a0) != rule_output(rule, *a1):
                        depends = True
        if depends:
            deps.append(d)
    return tuple(deps)


def affine_coeffs(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return ``(a,b,c,e)`` with ``x'_i = a x_{i-1} + b x_i + c x_{i+1} + e``
    over GF(2), or ``None`` if the rule is not affine/additive."""
    e = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ e
    b = rule_output(rule, 0, 1, 0) ^ e
    c = rule_output(rule, 0, 0, 1) ^ e
    for l in (0, 1):
        for cc in (0, 1):
            for h in (0, 1):
                if rule_output(rule, l, cc, h) != (e ^ (a & l) ^ (b & cc) ^ (c & h)):
                    return None
    return (a, b, c, e)


def affine_rules() -> List[Tuple[int, int, int, int, int]]:
    out = []
    for r in range(256):
        co = affine_coeffs(r)
        if co is not None:
            out.append((r,) + co)
    return out


# ---------------------------------------------------------------------------
# 2. Structural cones and exact additive (GF(2)) observable cones
# ---------------------------------------------------------------------------


def structural_cone_offsets(rule: int, T: int) -> Set[int]:
    """Offsets d such that site i+d at time 0 can reach site i at time T
    structurally (T-fold sumset of D; {0} for T=0; empty if D empty, T>=1)."""
    s: Set[int] = {0}
    D = dependency_offsets(rule)
    for _ in range(T):
        s = {x + d for x in s for d in D}
    return s


def additive_support(coeffs: Tuple[int, int, int, int], T: int) -> Set[int]:
    """Exact support of (a S^{-1} + b I + c S^{+1})^T over GF(2).

    Uses Frobenius: for a polynomial over GF(2), ``P^{2^k}`` multiplies every
    offset by ``2^k``.  Returns the set of offsets ``d`` with odd coefficient,
    i.e. the exact sites ``i+d`` on the infinite line that actually influence
    site ``i`` at time ``T`` (linear cancellation included).
    """
    a, b, c, _e = coeffs
    base = {d for d, co in ((-1, a), (0, b), (1, c)) if co}
    result: Set[int] = {0}
    k = 0
    t = T
    while t:
        if t & 1:
            factor = {d << k for d in base}
            out: Set[int] = set()
            for x in result:
                for y in factor:
                    z = x + y
                    if z in out:
                        out.remove(z)
                    else:
                        out.add(z)
            result = out
        t >>= 1
        k += 1
    return result


def additive_support_direct(coeffs: Tuple[int, int, int, int], T: int) -> Set[int]:
    """Direct repeated convolution over GF(2) (independent check of Frobenius)."""
    a, b, c, _e = coeffs
    base = {d for d, co in ((-1, a), (0, b), (1, c)) if co}
    result: Set[int] = {0}
    for _ in range(T):
        out: Set[int] = set()
        for x in result:
            for y in base:
                z = x + y
                if z in out:
                    out.remove(z)
                else:
                    out.add(z)
        result = out
    return result


def span_of_offsets(offsets: Iterable[int]) -> Optional[int]:
    offs = list(offsets)
    if not offs:
        return None
    return max(offs) - min(offs)


# ---------------------------------------------------------------------------
# 3. Boundary / site influence sets
# ---------------------------------------------------------------------------

Source = Tuple[str, int]  # ('init', j), ('bL', t), ('bR', t)


def structural_sources_by_time(rule: int, w: int, T: int) -> List[List[FrozenSet[Source]]]:
    """Structural influence sets at every time t=0..T for each site."""
    D = dependency_offsets(rule)
    cur: List[FrozenSet[Source]] = [frozenset({("init", i)}) for i in range(w)]
    frames = [cur]
    for t in range(T):
        nxt: List[FrozenSet[Source]] = []
        for i in range(w):
            s: Set[Source] = set()
            for d in D:
                j = i + d
                if j == -1:
                    s.add(("bL", t))
                elif j == w:
                    s.add(("bR", t))
                elif 0 <= j < w:
                    s.update(cur[j])
            nxt.append(frozenset(s))
        cur = nxt
        frames.append(cur)
    return frames


def structural_source_map(rule: int, w: int, T: int) -> List[FrozenSet[Source]]:
    """Structural influence: for each site i at time T, the set of sources
    (initial cells and boundary input events) that can influence it."""
    return structural_sources_by_time(rule, w, T)[T]


def linear_sources_by_time(
    coeffs: Tuple[int, int, int, int], w: int, T: int
) -> List[List[Dict[Source, int]]]:
    """Exact GF(2) linear influence coefficients at every time t=0..T."""
    a, b, c, _e = coeffs
    cur: List[Dict[Source, int]] = [{("init", i): 1} for i in range(w)]
    frames = [cur]

    def xor_into(acc: Dict[Source, int], src: Dict[Source, int]) -> None:
        for key in src:
            if key in acc:
                acc[key] ^= 1
                if acc[key] == 0:
                    del acc[key]
            else:
                acc[key] = 1

    for t in range(T):
        nxt: List[Dict[Source, int]] = []
        for i in range(w):
            acc: Dict[Source, int] = {}
            if a:
                if i - 1 == -1:
                    xor_into(acc, {("bL", t): 1})
                else:
                    xor_into(acc, cur[i - 1])
            if b:
                xor_into(acc, cur[i])
            if c:
                if i + 1 == w:
                    xor_into(acc, {("bR", t): 1})
                else:
                    xor_into(acc, cur[i + 1])
            nxt.append(acc)
        cur = nxt
        frames.append(cur)
    return frames


def linear_source_map(coeffs: Tuple[int, int, int, int], w: int, T: int) -> List[Dict[Source, int]]:
    """Exact GF(2) linear influence coefficients at time T."""
    return linear_sources_by_time(coeffs, w, T)[T]


def _var_truth_table(vindex: int, nvars: int) -> int:
    """Bit j of the returned int is (j >> vindex) & 1; j ranges over 0..2^nvars-1."""
    n = 1 << nvars
    half = 1 << vindex
    period = half << 1
    p = ((1 << half) - 1) << half
    width = period
    while width < n:
        p |= p << width
        width <<= 1
    return p


def _tt_step(rule: int, full: int, Ls: List[int], Cs: List[int], Hs: List[int]) -> List[int]:
    out: List[int] = []
    one = full
    for L, C, H in zip(Ls, Cs, Hs):
        masks = [0] * 8
        for idx in range(8):
            l = (idx >> 2) & 1
            c = (idx >> 1) & 1
            h = idx & 1
            t = one
            t &= L if l else (one ^ L)
            t &= C if c else (one ^ C)
            t &= H if h else (one ^ H)
            masks[idx] = t
        res = 0
        for idx in range(8):
            if (rule >> idx) & 1:
                res |= masks[idx]
        out.append(res)
    return out


def exact_influence_small(rule: int, w: int, T: int) -> Dict[str, object]:
    """Exact Boolean dependence for a bounded block.

    Variable order: ``0..w-1`` initial cells ``x_0..x_{w-1}``; for each
    ``t in 0..T-1`` variables ``w+2t = u_L(t)`` and ``w+2t+1 = u_R(t)``.
    A variable influences output site i at time T iff its Boolean derivative
    is nonzero for at least one assignment (exact, bounded by w+2T <= 14).
    """
    nvars = w + 2 * T
    if nvars > 14:
        raise ValueError("exact_influence_small requires w + 2*T <= 14")
    N = 1 << nvars
    full = (1 << N) - 1
    vartt = [_var_truth_table(v, nvars) for v in range(nvars)]
    cur = [vartt[i] for i in range(w)]
    for t in range(T):
        bl = vartt[w + 2 * t]
        br = vartt[w + 2 * t + 1]
        Ls = [bl] + cur[:-1]
        Cs = list(cur)
        Hs = cur[1:] + [br]
        cur = _tt_step(rule, full, Ls, Cs, Hs)
    per_site: List[Set[int]] = []
    for i in range(w):
        y = cur[i]
        dep: Set[int] = set()
        for v in range(nvars):
            shift = 1 << v
            mask0 = full ^ vartt[v]
            if ((y ^ (y >> shift)) & mask0) != 0:
                dep.add(v)
        per_site.append(dep)
    return {
        "nvars": nvars,
        "per_site_vars": per_site,
        "initial_vars": [sorted(v for v in d if v < w) for d in per_site],
        "boundary_vars": [sorted(v for v in d if v >= w) for d in per_site],
    }


def boundary_to_site_depth(rule: int, w: int, T: int, side: str = "L") -> int:
    """Depth into the block (in sites) that the outer boundary on ``side``
    structurally penetrates by time T.  For ``L`` this is ``max j`` with
    ``bL`` influencing site j at time T; for ``R`` it is ``max (w-1-j)``."""
    key = "bL" if side == "L" else "bR"
    smap = structural_source_map(rule, w, T)
    depth = -1
    for j in range(w):
        if any(src[0] == key for src in smap[j]):
            d = j if side == "L" else (w - 1 - j)
            depth = max(depth, d)
    return depth


# ---------------------------------------------------------------------------
# 4. Finite deterministic Moore transducers: minimization and coarse-graining
# ---------------------------------------------------------------------------


def block_transducer(rule: int, w: int) -> Dict[str, object]:
    """Block transducer T_R(w): states 0..2^w-1 (bit i = x_i), 4 inputs
    (u = u_L + 2*u_R), Moore output x_0 + 2*x_{w-1}, deterministic transition."""
    n = 1 << w
    delta = [[0] * 4 for _ in range(n)]
    omega = [0] * n
    for s in range(n):
        x = [(s >> i) & 1 for i in range(w)]
        omega[s] = x[0] | (x[w - 1] << 1)
        for u in range(4):
            ul = u & 1
            ur = (u >> 1) & 1
            s2 = 0
            for i in range(w):
                l = ul if i == 0 else x[i - 1]
                c = x[i]
                h = ur if i == w - 1 else x[i + 1]
                s2 |= rule_output(rule, l, c, h) << i
            delta[s][u] = s2
    return {"w": w, "states": n, "inputs": 4, "outputs": omega, "delta": delta}


def minimize_moore(machine: Dict[str, object]) -> Tuple[List[int], int]:
    """Persistent behavioral (Myhill-Nerode) partition via Moore refinement.
    Returns (class_of_state, number_of_classes)."""
    n = int(machine["states"])
    omega = machine["outputs"]
    delta = machine["delta"]
    vals = sorted(set(omega))  # type: ignore[arg-type]
    cls = [vals.index(o) for o in omega]  # type: ignore[union-attr]
    ncls = len(vals)
    while True:
        sigs = []
        for s in range(n):
            sigs.append((cls[s], tuple(cls[delta[s][u]] for u in range(int(machine["inputs"])))))
        uniq: Dict[object, int] = {}
        newcls: List[int] = []
        for s in range(n):
            key = sigs[s]
            if key not in uniq:
                uniq[key] = len(uniq)
            newcls.append(uniq[key])
        if len(uniq) == ncls:
            return cls, ncls
        cls = newcls
        ncls = len(uniq)


def quotient_moore(machine: Dict[str, object]) -> Dict[str, object]:
    """Minimal Moore machine (Myhill-Nerode quotient) of ``machine``."""
    cls, ncls = minimize_moore(machine)
    omega = machine["outputs"]
    delta = machine["delta"]
    nin = int(machine["inputs"])
    reps = [-1] * ncls
    for s in range(int(machine["states"])):
        if reps[cls[s]] == -1:
            reps[cls[s]] = s
    q_omega = [omega[reps[c]] for c in range(ncls)]  # type: ignore[index]
    q_delta = [[cls[delta[reps[c]][u]] for u in range(nin)] for c in range(ncls)]
    return {"w": machine["w"], "states": ncls, "inputs": nin, "outputs": q_omega, "delta": q_delta}


def induced_coarse_transducer(
    machine: Dict[str, object],
    pi: Sequence[int],
    output_merge: Optional[Dict[int, int]] = None,
) -> Optional[Dict[str, object]]:
    """Build the induced coarse transducer on coarse symbols ``pi(s)``.

    ``pi`` must be surjective onto ``0..k-1``.  ``output_merge`` maps fine
    output codes to coarse output codes; if ``None`` the finest compatible
    output map is used (fine outputs occurring in the same pi-class are
    merged by transitive closure).  Returns ``None`` if ``pi`` is not
    forward lumpable (``pi(delta(x,u))`` depends only on ``pi(x), u``).
    Output factoring is automatic for the constructed coarse output map.
    """
    n = int(machine["states"])
    omega = machine["outputs"]
    delta = machine["delta"]
    nin = int(machine["inputs"])
    k = max(pi) + 1
    reps: List[int] = [-1] * k
    members: List[List[int]] = [[] for _ in range(k)]
    for s in range(n):
        members[pi[s]].append(s)
        if reps[pi[s]] == -1:
            reps[pi[s]] = s
    if any(r == -1 for r in reps):
        return None  # not surjective
    # forward lumpability
    delta_pi = [[0] * nin for _ in range(k)]
    for a in range(k):
        for u in range(nin):
            targets = {pi[delta[s][u]] for s in members[a]}
            if len(targets) != 1:
                return None
            delta_pi[a][u] = next(iter(targets))
    # finest compatible coarse output map
    if output_merge is None:
        present = sorted(set(omega))  # type: ignore[arg-type]
        parent = {e: e for e in present}

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x: int, y: int) -> None:
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[ry] = rx

        for a in range(k):
            outs = {omega[s] for s in members[a]}  # type: ignore[index]
            outs = sorted(outs)
            for e in outs[1:]:
                union(outs[0], e)
        roots = sorted({find(e) for e in present})
        root_index = {r: i for i, r in enumerate(roots)}
        output_merge = {e: root_index[find(e)] for e in present}
    omega_pi = [output_merge[omega[reps[a]]] for a in range(k)]  # type: ignore[index]
    # verify output factoring explicitly
    for a in range(k):
        vals = {output_merge[omega[s]] for s in members[a]}  # type: ignore[index]
        if len(vals) != 1 or next(iter(vals)) != omega_pi[a]:
            return None
    return {
        "w": machine["w"],
        "states": k,
        "inputs": nin,
        "outputs": omega_pi,
        "delta": delta_pi,
        "pi": list(pi),
        "output_merge": dict(output_merge),
    }


def coarsening_comparison(
    machine: Dict[str, object], pi: Sequence[int]
) -> Optional[Dict[str, object]]:
    """Compare minimize-after-coarse-grain vs coarse-grain-after-minimize."""
    coarse = induced_coarse_transducer(machine, pi)
    if coarse is None:
        return None
    cls_micro, m_min = minimize_moore(machine)
    cls_coarse, m_cgmin = minimize_moore(coarse)
    n = int(machine["states"])
    # (i) pi descends to the micro minimal quotient: pi constant on ~-classes
    descends = True
    seen: Dict[int, int] = {}
    for s in range(n):
        c = cls_micro[s]
        if c in seen and seen[c] != pi[s]:
            descends = False
            break
        seen[c] = pi[s]
    # (ii) behavior-reflecting: coarse equivalent => micro equivalent
    reflecting = True
    seen2: Dict[int, int] = {}
    for s in range(n):
        cc = cls_coarse[pi[s]]
        if cc in seen2 and seen2[cc] != cls_micro[s]:
            reflecting = False
            break
        seen2[cc] = cls_micro[s]
    return {
        "m_min": m_min,
        "m_cgmin": m_cgmin,
        "coarse_states": max(pi) + 1,
        "descends": descends,
        "reflecting": reflecting,
        "commutes": bool(descends and reflecting),
        "coarse_output_values": sorted(set(coarse["outputs"])),  # type: ignore[arg-type]
        "coarse": coarse,
        "cls_micro": cls_micro,
        "cls_coarse": cls_coarse,
    }


def all_partitions(n: int) -> List[Tuple[int, ...]]:
    """All set partitions of range(n) as canonical restricted-growth strings."""
    out: List[Tuple[int, ...]] = []

    def rec(pos: int, labels: List[int], maxlab: int) -> None:
        if pos == n:
            out.append(tuple(labels))
            return
        for lab in range(maxlab + 1):
            labels.append(lab)
            rec(pos + 1, labels, max(maxlab, lab))
            labels.pop()
        labels.append(maxlab + 1)
        rec(pos + 1, labels, maxlab + 1)
        labels.pop()

    if n == 0:
        return [tuple()]
    rec(1, [0], 0)
    return out


def partition_from_function(values: Sequence[int]) -> Tuple[int, ...]:
    mapping: Dict[int, int] = {}
    out = []
    for v in values:
        if v not in mapping:
            mapping[v] = len(mapping)
        out.append(mapping[v])
    return tuple(out)


def natural_partitions(w: int) -> List[Tuple[int, ...]]:
    """Deterministic family of coarse-graining maps pi:{0,1}^w -> alphabet
    induced by coordinate projections, parity, output and value-function
    classes (used for wider state spaces where all partitions are too many)."""
    funcs: List[Sequence[int]] = []
    n = 1 << w
    # single bits and pairs of bits
    for i in range(w):
        funcs.append([(s >> i) & 1 for s in range(n)])
    for i in range(w):
        for j in range(i + 1, w):
            funcs.append([((s >> i) & 1) | (((s >> j) & 1) << 1) for s in range(n)])
    # all bits
    funcs.append(list(range(n)))
    # parity of all bits
    funcs.append([bin(s).count("1") & 1 for s in range(n)])
    # output pair
    funcs.append([(s & 1) | (((s >> (w - 1)) & 1) << 1) for s in range(n)])
    # Hamming weight
    funcs.append([bin(s).count("1") for s in range(n)])
    # constant
    funcs.append([0 for _ in range(n)])
    parts: List[Tuple[int, ...]] = []
    seen: Set[Tuple[int, ...]] = set()
    for f in funcs:
        p = partition_from_function(f)
        if p not in seen:
            seen.add(p)
            parts.append(p)
    return parts


# ---------------------------------------------------------------------------
# 5. Linear coarse-graining algebra over GF(2)
# ---------------------------------------------------------------------------


def gf2_rref(rows: Iterable[int]) -> List[int]:
    """Reduced row-echelon basis of row bitmasks (unique per row space)."""
    pivots: Dict[int, int] = {}
    for r in rows:
        x = r
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                for q in list(pivots):
                    if (pivots[q] >> p) & 1:
                        pivots[q] ^= x
                pivots[p] = x
                break
    return [pivots[p] for p in sorted(pivots, reverse=True)]


def gf2_in_span(v: int, basis: Sequence[int]) -> bool:
    x = v
    for row in basis:
        p = row.bit_length() - 1
        if (x >> p) & 1:
            x ^= row
    return x == 0


def gf2_coords(v: int, basis: Sequence[int]) -> Optional[int]:
    """Coordinates of v in ``basis`` (RREF, descending pivots) as bitmask."""
    x = v
    comb = 0
    for idx, row in enumerate(basis):
        p = row.bit_length() - 1
        if (x >> p) & 1:
            x ^= row
            comb |= 1 << idx
    return comb if x == 0 else None


def all_subspaces(w: int) -> List[FrozenSet[int]]:
    """All linear subspaces of GF(2)^w (including {0} and full space)."""
    spaces: Set[FrozenSet[int]] = {frozenset({0})}
    for v in range(1, 1 << w):
        new: Set[FrozenSet[int]] = set()
        for s in spaces:
            if v in s:
                continue
            span = set(s)
            for x in s:
                span.add(x ^ v)
            new.add(frozenset(span))
        spaces |= new
    return sorted(spaces, key=lambda s: (len(s), sorted(s)))


def orthogonal_complement_basis(kernel: Iterable[int], w: int) -> List[int]:
    """Basis (ints) of K^perp = {v : dot(v,k)=0 for all k in K}."""
    els = list(kernel)
    span = []
    for v in range(1 << w):
        ok = True
        for k in els:
            if bin(v & k).count("1") & 1:
                ok = False
                break
        if ok:
            span.append(v)
    return gf2_rref(span)


def linear_A(rule: int, w: int) -> List[int]:
    """Row masks of the linear state update: x'_i = parity(A[i] & x)."""
    co = affine_coeffs(rule)
    if co is None:
        raise ValueError("not an affine rule")
    a, b, c, _e = co
    A = [0] * w
    for i in range(w):
        if b:
            A[i] |= 1 << i
        if a and i > 0:
            A[i] |= 1 << (i - 1)
        if c and i + 1 < w:
            A[i] |= 1 << (i + 1)
    return A


def linear_B(rule: int, w: int) -> List[int]:
    """Boundary input row masks: x'_i = ... + parity(B[i] & u), u bit0=u_L, bit1=u_R."""
    co = affine_coeffs(rule)
    if co is None:
        raise ValueError("not an affine rule")
    a, b, c, _e = co
    B = [0] * w
    if a:
        B[0] |= 1
    if c:
        B[w - 1] |= 2
    return B


def row_action(v: int, A: Sequence[int]) -> int:
    """Row functional v composed with x -> A x: returns new row bitmask."""
    out = 0
    x = v
    while x:
        lsb = x & -x
        i = lsb.bit_length() - 1
        out ^= A[i]
        x ^= lsb
    return out


def observable_rowspace(A: Sequence[int], C: Sequence[int], w: int) -> List[int]:
    """Persistent observable row space span{C, CA, CA^2, ...} (RREF)."""
    rows: List[int] = []
    cur = list(C)
    for _ in range(w):
        rows.extend(cur)
        cur = [row_action(v, A) for v in cur]
    return gf2_rref(rows)


def linear_output_rows(w: int) -> List[int]:
    """Rows of C: y = (x_0, x_{w-1}).  Deduplicated for w=1."""
    return gf2_rref([1 << 0, 1 << (w - 1)])


def linear_coarsening_rowspace(
    rule: int, w: int, kernel: Iterable[int]
) -> Dict[str, object]:
    """Analyse one linear coarse-graining kernel K (P: GF(2)^w -> GF(2)^k,
    rowspace(P)=K^perp) for an additive rule on the block transducer."""
    A = linear_A(rule, w)
    C = linear_output_rows(w)
    P = orthogonal_complement_basis(kernel, w)
    k = len(P)
    PA = [row_action(v, A) for v in P]
    lumpable = all(gf2_in_span(v, P) for v in PA)
    res: Dict[str, object] = {"kernel_dim": w - k, "coarse_bits": k, "lumpable": lumpable}
    O_micro = observable_rowspace(A, C, w)
    r_micro = len(O_micro)
    res["r_micro"] = r_micro
    if not lumpable:
        return res
    # M a = coarse transition, with M P = P A
    M: List[int] = []
    for v in PA:
        co = gf2_coords(v, P)
        assert co is not None
        M.append(co)
    # coarse output rows: rowspace(P) ∩ rowspace(C), expressed in coarse coords
    all_C = set()
    for mask in range(1 << len(C)):
        v = 0
        for i, row in enumerate(C):
            if (mask >> i) & 1:
                v ^= row
        all_C.add(v)
    coarse_out: List[int] = []
    for v in sorted(all_C):
        if v and gf2_in_span(v, P):
            co = gf2_coords(v, P)
            assert co is not None
            coarse_out.append(co)
    C_c = gf2_rref(coarse_out)
    r_c = len(observable_rowspace(M, C_c, k)) if k > 0 else 0
    descends = all(gf2_in_span(v, O_micro) for v in P)
    res.update(
        {
            "coarse_transition": M,
            "r_coarse": r_c,
            "descends": descends,
            "reflecting": bool(r_c == r_micro),
            "commutes": bool(descends and r_c == r_micro),
            "strict_reduction": bool(r_c < r_micro),
        }
    )
    return res


# ---------------------------------------------------------------------------
# 6. Frobenius / decimation geometry on rings
# ---------------------------------------------------------------------------


def apply_rule_ring(rule: int, x: Sequence[int]) -> List[int]:
    n = len(x)
    a, b, c, e = affine_coeffs(rule)  # type: ignore[misc]
    out = []
    for i in range(n):
        l = x[(i - 1) % n]
        cc = x[i]
        h = x[(i + 1) % n]
        out.append(rule_output(rule, l, cc, h))
    return out


def frobenius_check(rule: int, N: int, k: int) -> Dict[str, object]:
    """Check L^{2^k} x at site i = a x_{i-2^k} + b x_i + c x_{i+2^k} on ring N."""
    co = affine_coeffs(rule)
    assert co is not None
    a, b, c, _e = co
    linear_rule = sum(
        rule_output_for_linear(a, b, c, l, cc, h) << (4 * l + 2 * cc + h)
        for l in (0, 1)
        for cc in (0, 1)
        for h in (0, 1)
    )
    T = 1 << k
    failures = 0
    checked = 0
    for j in range(N):
        basis = [0] * N
        basis[j] = 1
        pred = [0] * N
        if c:
            pred[(j - T) % N] ^= 1
        if b:
            pred[j % N] ^= 1
        if a:
            pred[(j + T) % N] ^= 1
        x = basis
        for _ in range(T):
            x = apply_rule_ring(linear_rule, x)
        checked += 1
        if x != pred:
            failures += 1
    return {"rule": rule, "N": N, "k": k, "T": T, "checked": checked, "failures": failures}


def rule_output_for_linear(a: int, b: int, c: int, l: int, cc: int, h: int) -> int:
    return (a & l) ^ (b & cc) ^ (c & h)


# ---------------------------------------------------------------------------
# 7. Distance distortion and effective cone radius under coarse-graining
# ---------------------------------------------------------------------------


def distance_distortion(N: int, b: int) -> Dict[str, object]:
    """Block map i -> floor(i/b) on 0..N-1; micro metric |i-j|, coarse |I-J|."""
    max_dev = 0
    max_ratio_num = 0
    max_ratio_den = 1
    collisions = 0
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            d = abs(i - j)
            db = abs(i // b - j // b)
            dev = abs(b * db - d)
            if dev > max_dev:
                max_dev = dev
            if db == 0:
                collisions += 1
            elif d * max_ratio_den > max_ratio_num * db:
                max_ratio_num = d
                max_ratio_den = db
    return {
        "N": N,
        "b": b,
        "max_additive_deviation": max_dev,
        "max_micro_over_coarse": [max_ratio_num, max_ratio_den],
        "block_collisions": collisions,
    }


def coarse_cone_radius(b: int, tau: int, span_blocks: int = 8) -> int:
    """Max block distance reachable in aux time tau from any micro site in a
    window of span_blocks blocks (structural radius-one cone d in [-tau,tau])."""
    N = b * span_blocks
    rad = 0
    for i in range(N):
        for d in range(-tau, tau + 1):
            j = i + d
            if 0 <= j < N:
                rad = max(rad, abs(i // b - j // b))
    return rad


# ---------------------------------------------------------------------------
# 8. Natural subsystem boundaries: sub-block transducer isomorphism classes
# ---------------------------------------------------------------------------


def _refine_colors(machine: Dict[str, object]) -> List[int]:
    """Canonical isomorphism-invariant state colors: iterative refinement
    with signatures ranked lexicographically (ids comparable across machines)."""
    n = int(machine["states"])
    omega = machine["outputs"]
    delta = machine["delta"]
    nin = int(machine["inputs"])
    vals = sorted(set(omega))  # type: ignore[arg-type]
    cols = [vals.index(o) for o in omega]  # type: ignore[union-attr]
    while True:
        sigs = [(cols[s],) + tuple(cols[delta[s][u]] for u in range(nin)) for s in range(n)]
        uniq = sorted(set(sigs))
        rank = {sig: i for i, sig in enumerate(uniq)}
        new = [rank[sig] for sig in sigs]
        if len(uniq) == len(set(cols)):
            return new
        cols = new


def moore_isomorphic(m1: Dict[str, object], m2: Dict[str, object]) -> bool:
    """Exact isomorphism of finite deterministic Moore machines up to a
    permutation of states (input and output labels fixed)."""
    n = int(m1["states"])
    if n != int(m2["states"]) or int(m1["inputs"]) != int(m2["inputs"]):
        return False
    c1 = _refine_colors(m1)
    c2 = _refine_colors(m2)
    keys1 = [str(c) for c in c1]
    keys2 = [str(c) for c in c2]
    if sorted(keys1) != sorted(keys2):
        return False
    nin = int(m1["inputs"])
    d1 = m1["delta"]
    d2 = m2["delta"]
    o1 = m1["outputs"]
    o2 = m2["outputs"]
    cand = {s: [t for t in range(n) if keys2[t] == keys1[s]] for s in range(n)}
    order = sorted(range(n), key=lambda s: (len(cand[s]), s))
    mapping: Dict[int, int] = {}
    inv: Dict[int, int] = {}

    def bt(pos: int) -> bool:
        if pos == n:
            return True
        s = order[pos]
        for t in cand[s]:
            if t in inv:
                continue
            ok = True
            for u in range(nin):
                ds = d1[s][u]
                if ds in mapping and mapping[ds] != d2[t][u]:
                    ok = False
                    break
                tgt = d2[t][u]
                if tgt in inv and inv[tgt] != ds:
                    ok = False
                    break
            if not ok:
                continue
            mapping[s] = t
            inv[t] = s
            if bt(pos + 1):
                return True
            del mapping[s]
            del inv[t]
        return False

    if not bt(0):
        return False
    for s in range(n):
        t = mapping[s]
        if o1[s] != o2[t]:  # type: ignore[index]
            return False
    return True


def cut_subblock_isomorphism_classes(rule: int, w: int) -> Dict[str, object]:
    """For each interior cut k=1..w-1 (splitting the block into left width k
    and right width w-k), compare the induced boundary behavior of the two
    sub-block transducers T_R(k) and T_R(w-k).  Two cuts are equivalent iff
    both the left sub-block transducers and the right sub-block transducers
    are isomorphic (minimal Moore machines)."""
    machines = {k: block_transducer(rule, k) for k in range(1, w)}
    minimal = {k: quotient_moore(machines[k]) for k in machines}
    cuts = list(range(1, w))
    eq_groups: List[List[int]] = []
    assigned: Set[int] = set()
    for k in cuts:
        if k in assigned:
            continue
        group = [k]
        assigned.add(k)
        for k2 in cuts:
            if k2 in assigned:
                continue
            if (
                moore_isomorphic(minimal[k], minimal[k2])
                and moore_isomorphic(minimal[w - k], minimal[w - k2])
            ):
                group.append(k2)
                assigned.add(k2)
        eq_groups.append(group)
    return {
        "w": w,
        "cuts": cuts,
        "subblock_min_states": {k: int(minimal[k]["states"]) for k in range(1, w)},
        "equivalence_classes": eq_groups,
        "num_classes": len(eq_groups),
    }


def _cut_source_pattern(
    frames: List[List[object]], w: int, T: int, k: int
) -> Tuple[FrozenSet[int], FrozenSet[int], FrozenSet[int]]:
    """Aligned dependency pattern of the cut stream observed at sites k-1,k
    over times 0..T.  Offsets are relative to site k-1 (origin 0); boundary
    events keep their event time and side label."""
    init_off: Set[int] = set()
    bl_t: Set[int] = set()
    br_t: Set[int] = set()
    for t in range(T + 1):
        for site in (k - 1, k):
            src = frames[t][site]
            keys = src.keys() if isinstance(src, dict) else src
            for s in keys:
                if s[0] == "init":
                    init_off.add(s[1] - (k - 1))
                elif s[0] == "bL":
                    bl_t.add(s[1])
                elif s[0] == "bR":
                    br_t.add(s[1])
    return frozenset(init_off), frozenset(bl_t), frozenset(br_t)


def _reflect_pattern(
    pat: Tuple[FrozenSet[int], FrozenSet[int], FrozenSet[int]]
) -> Tuple[FrozenSet[int], FrozenSet[int], FrozenSet[int]]:
    """Mirror a cut-local pattern about the cut between cells 0 and 1.
    A cell at offset d (relative to the left cut cell) maps to 1-d, and the
    left/right boundary labels are swapped."""
    off, bl, br = pat
    return frozenset(1 - d for d in off), br, bl


def cut_local_patterns(
    rule: int, w: int, T: int, exact_additive: bool = False
) -> Dict[str, object]:
    """Induced horizon-T boundary behavior of every interior cut k=1..w-1.

    The induced behavior is the aligned exact/structural dependency pattern
    of the two cut-adjacent streams over times 0..T (translation-aligned at
    site k-1).  Two cuts are *translation-equivalent* iff these patterns
    agree literally, and *dihedrally equivalent* iff one matches the mirror
    of the other (offset negation and left/right swap).  Caveat: for affine
    rules with ``exact_additive=True`` the pattern is exact GF(2) dependence;
    otherwise it is the structural light-cone pattern.
    """
    co = affine_coeffs(rule)
    if exact_additive and co is not None:
        frames: List[List[object]] = linear_sources_by_time(co, w, T)
    else:
        frames = structural_sources_by_time(rule, w, T)
    pats: Dict[int, Tuple[FrozenSet[int], FrozenSet[int], FrozenSet[int]]] = {}
    for k in range(1, w):
        pats[k] = _cut_source_pattern(frames, w, T, k)
    # translation equivalence classes
    trans_groups: List[List[int]] = []
    seen: Set[Tuple[FrozenSet[int], FrozenSet[int], FrozenSet[int]]] = set()
    by_pat: Dict[object, List[int]] = {}
    for k in range(1, w):
        by_pat.setdefault(pats[k], []).append(k)
    for pat, ks in by_pat.items():
        trans_groups.append(ks)
    trans_groups.sort(key=lambda g: g[0])
    # dihedral classes (up to reflection)
    dih_sig: Dict[int, Tuple[object, ...]] = {}
    for k in range(1, w):
        p = pats[k]
        rp = _reflect_pattern(p)
        a = (p[0], p[1], p[2])
        b = (rp[0], rp[1], rp[2])
        dih_sig[k] = (a, b) if repr(a) <= repr(b) else (b, a)
    dih_map: Dict[object, List[int]] = {}
    for k in range(1, w):
        dih_map.setdefault(dih_sig[k], []).append(k)
    dih_groups = sorted(dih_map.values(), key=lambda g: g[0])
    bulk = [k for k in range(1, w) if pats[k][1] == frozenset() and pats[k][2] == frozenset()]
    return {
        "w": w,
        "T": T,
        "patterns": {k: (sorted(pats[k][0]), sorted(pats[k][1]), sorted(pats[k][2])) for k in pats},
        "translation_classes": trans_groups,
        "dihedral_classes": dih_groups,
        "bulk_cuts": bulk,
        "num_translation_classes": len(trans_groups),
        "num_dihedral_classes": len(dih_groups),
    }


def cut_boundary_exposure(rule: int, w: int, T: int) -> Dict[str, object]:
    """Which cuts have their two adjacent cells influenced by the outer block
    boundary within horizon T (structural source map)."""
    smap = structural_source_map(rule, w, T)
    out: Dict[int, Dict[str, bool]] = {}
    for k in range(1, w):
        srcs = set(smap[k - 1]) | set(smap[k])
        out[k] = {
            "left_exposed": any(s[0] == "bL" for s in srcs),
            "right_exposed": any(s[0] == "bR" for s in srcs),
            "bulk": not any(s[0] in ("bL", "bR") for s in srcs),
        }
    return out
