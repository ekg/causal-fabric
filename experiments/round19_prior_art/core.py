"""Exact arithmetic checks for the R19AUD prior-art/adversarial audit lane.

All computations are exact integer/finite-set operations.  No floats, RNG,
clock, third-party libraries or sibling-lane imports occur here.  Bounded
enumeration certifies finite statements only.
"""

from __future__ import annotations

from itertools import product


def sha256_text(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# finite set partitions and functions
# ---------------------------------------------------------------------------

def all_partitions(n: int) -> list:
    """All set partitions of range(n) as sorted tuples of sorted blocks."""
    out = []

    def rec(i: int, labels: list, mx: int) -> None:
        if i == n:
            blocks = {}
            for x, b in enumerate(labels):
                blocks.setdefault(b, []).append(x)
            out.append(tuple(tuple(sorted(v)) for _, v in sorted(blocks.items())))
            return
        for b in range(min(mx + 1, i) + 1):
            rec(i + 1, labels + [b], max(mx, b))

    rec(1, [0], 0)
    return sorted(set(out))


def refines(p: tuple, q: tuple) -> bool:
    """True iff partition p refines q (every block of p inside a block of q)."""
    return all(any(set(b) <= set(c) for c in q) for b in p)


def meet(p: tuple, q: tuple) -> tuple:
    blocks = []
    for b in p:
        for c in q:
            inter = set(b) & set(c)
            if inter:
                blocks.append(tuple(sorted(inter)))
    return tuple(sorted(blocks))


def join(p: tuple, q: tuple, n: int) -> tuple:
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for blocks in (p, q):
        for b in blocks:
            for x in b[1:]:
                union(b[0], x)
    groups = {}
    for x in range(n):
        groups.setdefault(find(x), []).append(x)
    return tuple(sorted(tuple(sorted(v)) for v in groups.values()))


def kernel_partition(func: tuple) -> tuple:
    """Kernel partition of a tuple of output values on domain 0..n-1."""
    groups = {}
    for x, val in enumerate(func):
        groups.setdefault(val, []).append(x)
    return tuple(sorted(tuple(sorted(v)) for _, v in sorted(groups.items())))


def nblocks(p: tuple) -> int:
    return len(p)


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

def check_factorization_through_kernel() -> dict:
    """Local determinism f = d o g iff ker(g) subset ker(f), exhaustively."""
    X = range(3)
    pairs = 0
    mismatches = 0
    for a_size in (1, 2, 3):
        for g in product(range(a_size), repeat=3):
            kg = kernel_partition(g)
            for y_size in (1, 2, 3):
                for f in product(range(y_size), repeat=3):
                    kf = kernel_partition(f)
                    # existence of d: A -> Y with f = d o g
                    d_exists = all(
                        (g[i] != g[j]) or (f[i] == f[j])
                        for i in X for j in X
                    )
                    subset = refines(kg, kf)  # ker(g) subset ker(f) iff kg refines kf
                    pairs += 1
                    if d_exists != subset:
                        mismatches += 1
    return {
        "ok": mismatches == 0,
        "pairs_checked": pairs,
        "mismatches": mismatches,
        "note": "exhaustive for |X|=3 and output alphabets of size 1..3",
    }


def check_kernel_tuple_is_meet() -> dict:
    """ker((g_i)_i) = intersection_i ker(g_i) = lattice meet of partitions."""
    bad = 0
    tested = 0
    for g in product(range(2), repeat=4):
        kg = kernel_partition(g)
        for h in product(range(2), repeat=4):
            kh = kernel_partition(h)
            joint = tuple(zip(g, h))
            kjoint = kernel_partition(joint)
            m = meet(kg, kh)
            tested += 1
            if kjoint != m:
                bad += 1
    return {
        "ok": bad == 0,
        "pairs_checked": tested,
        "mismatches": bad,
        "note": "on X=0..3 over all 16x16 binary maps",
    }


def check_partition_lattice_non_distributive_non_modular() -> dict:
    """Pi_3 contains M_3 (non-distributive); Pi_4 contains N_5 (non-modular)."""
    p3 = all_partitions(3)
    bot3 = ((0,), (1,), (2,))
    top3 = ((0, 1, 2),)
    pair_parts = [((0, 1), (2,)), ((0, 2), (1,)), ((1, 2), (0,))]
    m3_ok = (
        len(p3) == 5
        and all(meet(pair_parts[i], pair_parts[j]) == bot3
                for i in range(3) for j in range(3) if i != j)
        and all(join(pair_parts[i], pair_parts[j], 3) == top3
                for i in range(3) for j in range(3) if i != j)
    )
    lhs = meet(pair_parts[0], join(pair_parts[1], pair_parts[2], 3))
    rhs = join(meet(pair_parts[0], pair_parts[1]),
               meet(pair_parts[0], pair_parts[2]), 3)
    non_dist = (lhs != rhs) and lhs == pair_parts[0] and rhs == bot3

    p4 = all_partitions(4)
    bot4 = ((0,), (1,), (2,), (3,))
    top4 = ((0, 1, 2, 3),)
    x = ((0,), (1,), (2, 3))
    y = ((0, 1), (2, 3))
    z = ((0, 2), (1, 3))
    n5_ok = (
        len(p4) == 15
        and refines(bot4, x) and refines(x, y) and refines(y, top4)
        and x != y and y != top4
        and not refines(z, x) and not refines(z, y)
        and not refines(x, z) and not refines(y, z)
        and meet(z, y) == bot4
        and join(z, x, 4) == top4
    )
    return {
        "ok": bool(m3_ok and non_dist and n5_ok),
        "pi3_size": len(p3),
        "pi4_size": len(p4),
        "m3_diamond": bool(m3_ok),
        "distributivity_witness": {"lhs_blocks": nblocks(lhs), "rhs_blocks": nblocks(rhs)},
        "n5_pentagon": bool(n5_ok),
        "note": "Pi_3 is M_3 and non-distributive; Pi_4 contains N_5 and is non-modular",
    }


def check_class_counts_do_not_determine_meet() -> dict:
    """Same individual block counts can give different joint block counts."""
    p = ((0, 1), (2, 3))
    q = ((0, 2), (1, 3))
    r = ((0, 1), (2, 3))
    mpq = meet(p, q)
    mpr = meet(p, r)
    ok = (nblocks(p) == 2 and nblocks(q) == 2 and nblocks(r) == 2
          and nblocks(mpq) == 4 and nblocks(mpr) == 2)
    return {
        "ok": ok,
        "individual_block_counts": [nblocks(p), nblocks(q), nblocks(r)],
        "meet_pq_blocks": nblocks(mpq),
        "meet_pr_blocks": nblocks(mpr),
        "note": "scalar class counts of inputs do not determine joint partition",
    }


def check_scalar_rank_relaxation_unsound() -> dict:
    """|blocks(out)| <= |blocks(joint)| does not imply ker(joint) subset ker(out)."""
    joint = ((0, 1, 2), (3,))
    out = ((0, 1), (2, 3))
    inequality = nblocks(out) <= nblocks(joint)
    containment = refines(joint, out)
    return {
        "ok": inequality and not containment,
        "joint_blocks": nblocks(joint),
        "out_blocks": nblocks(out),
        "class_count_inequality": bool(inequality),
        "kernel_containment": bool(containment),
        "note": "explicit witness that scalar rank inequalities admit non-factorizations",
    }


def check_chain_monotone() -> dict:
    """If ker(g) subset ker(f) then |image(f)| <= |image(g)| (exhaustive)."""
    bad = 0
    implications = 0
    strict = 0
    for g in product(range(3), repeat=3):
        kg = kernel_partition(g)
        for f in product(range(3), repeat=3):
            kf = kernel_partition(f)
            if refines(kg, kf):
                implications += 1
                if nblocks(kf) > nblocks(kg):
                    bad += 1
                if nblocks(kf) < nblocks(kg):
                    strict += 1
    return {
        "ok": bad == 0,
        "implications_checked": implications,
        "strict_decreases": strict,
        "violations": bad,
        "note": "class count cannot increase along a directed chain of deterministic factors",
    }


def check_single_edge_exact() -> dict:
    """Single-edge network: exists pi with p_I <= pi <= p_F iff p_I <= p_F."""
    parts = all_partitions(3)
    bad = 0
    feasible_cases = 0
    for pI in parts:
        for pF in parts:
            exists = any(refines(pI, pi) and refines(pi, pF) for pi in parts)
            direct = refines(pI, pF)
            if exists != direct:
                bad += 1
            if direct:
                feasible_cases += 1
                best = min(nblocks(pi) for pi in parts
                           if refines(pI, pi) and refines(pi, pF))
                if best != nblocks(pF):
                    bad += 1
    return {
        "ok": bad == 0,
        "partition_pairs_checked": len(parts) * len(parts),
        "feasible_pairs": feasible_cases,
        "mismatches_and_nonminimal": bad,
        "note": "with unrestricted local gates a single edge costs exactly |image(F)|",
    }


def check_local_relaxation_gap() -> dict:
    """Decoupled tail/head feasibility with no global edge partition (cap 2)."""
    Xn = 2
    pI = ((0, 1),)          # constant boundary input: one block
    pF = ((0,), (1,))       # output separates both inputs: two blocks
    cap = 2
    parts = all_partitions(Xn)
    tail = [pi for pi in parts if refines(pI, pi) and nblocks(pi) <= cap]
    head = [pi for pi in parts if refines(pi, pF) and nblocks(pi) <= cap]
    global_ok = [pi for pi in parts
                 if refines(pI, pi) and refines(pi, pF) and nblocks(pi) <= cap]
    return {
        "ok": bool(tail) and bool(head) and not global_ok,
        "tail_feasible_partitions": len(tail),
        "head_feasible_partitions": len(head),
        "global_feasible_partitions": len(global_ok),
        "cap": cap,
        "note": "tail/head decoupling relaxation is feasible while global realization is not",
    }


def check_empty_intersection_convention() -> dict:
    """Empty incoming set: top-kernel convention forces constant, bottom allows all."""
    Xn = 2
    parts = all_partitions(Xn)
    top = ((0, 1),)
    bottom = ((0,), (1,))
    seen_top = [pi for pi in parts if refines(top, pi)]   # intersection = universal/top
    seen_bottom = [pi for pi in parts if refines(bottom, pi)]
    # count maps X -> {0,1}: constant maps have 1 block, injective maps have 2
    maps_top = 2 * len([pi for pi in seen_top if nblocks(pi) == 1])
    maps_bottom = 2 * len([pi for pi in seen_bottom])
    return {
        "ok": len(seen_top) == 1 and len(seen_bottom) == 2 and maps_top == 2 and maps_bottom == 4,
        "top_convention_partitions": len(seen_top),
        "bottom_convention_partitions": len(seen_bottom),
        "top_convention_maps_to_binary": maps_top,
        "bottom_convention_maps_to_binary": maps_bottom,
        "note": "empty intersection of kernels must be declared as universal relation",
    }


def check_bit_cost_integrality() -> dict:
    """Exact power-of-two test: log2 k is non-integer for k in {3,5,6,7}."""
    non_powers = []
    ceil_pairs = []
    for k in range(1, 9):
        c = 0
        p = 1
        while p < k:
            p *= 2
            c += 1
        exact = any(2 ** e == k for e in range(0, 5))
        if not exact:
            non_powers.append(k)
        ceil_pairs.append((k, c))
    ok = non_powers == [3, 5, 6, 7] and ceil_pairs[2] == (3, 2) and ceil_pairs[5] == (6, 3)
    return {
        "ok": ok,
        "non_power_of_two_class_counts_1_to_8": non_powers,
        "ceil_log2_pairs": ceil_pairs,
        "note": "log2 |image| bits is fractional for most class counts; fixed-length wires need ceil",
    }


def check_one_way_communication_rows() -> dict:
    """For all 16 binary 2x2 matrices, minimum one-way alphabet = number of rows."""
    mismatches = 0
    row_counts = []
    for bits in product((0, 1), repeat=4):
        f = {(0, 0): bits[0], (0, 1): bits[1], (1, 0): bits[2], (1, 1): bits[3]}
        rows = [tuple(f[(x, y)] for y in (0, 1)) for x in (0, 1)]
        row_equiv = len(set(rows))
        row_counts.append(row_equiv)
        # minimum number of Alice message classes that allow Bob to decode f
        parts = all_partitions(2)
        best = None
        for pi in parts:
            # joint partition of message and Bob's input y=ker(I_B)
            # on X_global={(x,y)}: message partition = pi on x, copy on y
            # decode iff for x,x' same pi-block and same y, f(x,y)=f(x',y)
            ok = True
            for x in (0, 1):
                for xp in (0, 1):
                    if any(set(b) >= {x, xp} for b in pi):
                        for y in (0, 1):
                            if f[(x, y)] != f[(xp, y)]:
                                ok = False
            if ok:
                b = nblocks(pi)
                if best is None or b < best:
                    best = b
        if best != row_equiv:
            mismatches += 1
    return {
        "ok": mismatches == 0,
        "functions_checked": 16,
        "mismatches": mismatches,
        "row_count_histogram": {
            "one_row": row_counts.count(1),
            "two_rows": row_counts.count(2),
        },
        "note": "deterministic one-way complexity equals row-equivalence/footprint size",
    }


def check_partition_lattice_sizes() -> dict:
    """Bell numbers for n=1..4 as a bounded structural sanity check."""
    sizes = [len(all_partitions(n)) for n in (1, 2, 3, 4)]
    return {
        "ok": sizes == [1, 2, 5, 15],
        "bell_sizes": sizes,
        "note": "bounded enumeration cap n<=4; Bell(5)=52 not used in evidence",
    }


def check_source_multi_leg_meet() -> dict:
    """Source with multiple boundary legs must have ker(joint legs) subset ker(m)."""
    # X=4 encoded as bit pairs; two boundary legs I0=x0, I1=x1
    bad = 0
    checked = 0
    for m in product((0, 1), repeat=4):
        # map index x in 0..3 to (x>>1, x&1); m is an arbitrary binary function of X
        # m is computable from joint legs always; test condition against tuple kernel
        joint = tuple((x >> 1, x & 1) for x in range(4))
        kjoint = kernel_partition(joint)
        km = kernel_partition(m)
        # ker(I0) meet ker(I1) = bottom; refines(bottom, km) should hold for any m
        kI0 = kernel_partition(tuple(x >> 1 for x in range(4)))
        kI1 = kernel_partition(tuple(x & 1 for x in range(4)))
        cond = refines(meet(kI0, kI1), km)
        expected = refines(kjoint, km)
        checked += 1
        if cond != expected:
            bad += 1
    return {
        "ok": bad == 0,
        "maps_checked": checked,
        "mismatches": bad,
        "note": "joint boundary kernel is the meet of individual boundary kernels",
    }


CHECKS = [
    ("factorization_through_kernel", check_factorization_through_kernel),
    ("kernel_tuple_is_meet", check_kernel_tuple_is_meet),
    ("partition_lattice_m3_n5", check_partition_lattice_non_distributive_non_modular),
    ("class_counts_not_sufficient", check_class_counts_do_not_determine_meet),
    ("scalar_rank_relaxation_unsound", check_scalar_rank_relaxation_unsound),
    ("chain_monotone", check_chain_monotone),
    ("single_edge_exact", check_single_edge_exact),
    ("local_relaxation_gap", check_local_relaxation_gap),
    ("empty_intersection_convention", check_empty_intersection_convention),
    ("bit_cost_integrality", check_bit_cost_integrality),
    ("one_way_communication_rows", check_one_way_communication_rows),
    ("partition_lattice_sizes", check_partition_lattice_sizes),
    ("source_multi_leg_meet", check_source_multi_leg_meet),
]


def run_checks() -> list:
    out = []
    for name, fn in CHECKS:
        res = fn()
        res["name"] = name
        out.append(res)
    return out
