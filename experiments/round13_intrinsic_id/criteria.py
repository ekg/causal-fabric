"""Intrinsic criteria, boundary criteria, identifiability witnesses and
compressed admissible-configuration representation.

All computations are exact integer / Boolean arithmetic within declared finite
caps.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from . import core as C
from . import segmentation as S


# ---------------------------------------------------------------------------
# Gauge equivalence checks
# ---------------------------------------------------------------------------


def gauge_report(rule: int, n: int) -> Dict:
    """Declared gauge group of ``rule`` and exact symmetry classification."""
    sym = C.rule_reflection_symmetric(rule)
    return {
        "rule": rule,
        "reflected_rule": C.reflected_rule(rule),
        "reflection_symmetric": sym,
        "allowed_gauge_generators": (
            ["spatial_translation", "temporal_phase", "background_phase", "reflection"]
            if sym
            else ["spatial_translation", "temporal_phase", "background_phase"]
        ),
    }


def reflection_witness(rule: int) -> Dict:
    """Exact finite witness on whether reflection is a symmetry of ``rule``."""
    sym = C.rule_reflection_symmetric(rule)
    witness = None
    for x in range(1 << 3):
        n = 3
        y = C.ring_step(rule, x, n)
        xr = C.word_to_int(C.reflect_word(C.ring_word(x, n)))
        yr = C.word_to_int(C.reflect_word(C.ring_word(y, n)))
        lhs = C.ring_step(rule, xr, n)
        if lhs != yr:
            witness = {
                "n": n,
                "row": C.ring_word(x, n),
                "F_R(row)": C.ring_word(y, n),
                "reflect_row": C.ring_word(xr, n),
                "F_R(reflect_row)": C.ring_word(lhs, n),
                "reflect_F_R_row": C.ring_word(yr, n),
            }
            break
    return {
        "rule": rule,
        "reflection_symmetric": sym,
        "reflected_rule": C.reflected_rule(rule),
        "first_mismatch_witness": witness,
    }


def translation_and_temporal_gauge_check(rule: int, orbit: Dict, n: int) -> Dict:
    """Exact check that translation and temporal phase leave canonical orbit
    observations invariant.

    Uses a background word tiled on an ``n``-ring with ``p | n``; checks the
    canonical gauge hash of the full temporal cycle is unchanged by every
    spatial rotation of the initial row and by every temporal phase shift.
    """
    p = orbit["p"]
    if n % p != 0:
        raise ValueError("gauge check requires p | n")
    L = orbit["L"]
    rows = []
    if orbit["is_shift_orbit"]:
        base_row = S.tiled_row(orbit["base_word"], 0, n)
        for t in range(L):
            rows.append(
                S.tiled_row(
                    orbit["base_word"], (orbit["shift_s"] * t) % p, n
                )
            )
    else:
        for t in range(L):
            rows.append(S.tiled_row(orbit["word_cycle"][t], 0, n))
    hashes = set()
    # spatial translations of the whole cycle and all temporal phase shifts
    for shift in range(n):
        shifted = [C.shift_int(r, shift, n) for r in rows]
        for tau in range(L):
            cycle = shifted[tau:] + shifted[:tau]
            hashes.add(C.canonical_trajectory_gauge(cycle, n, rule))
    return {
        "rule": rule,
        "orbit": C.orbit_label(orbit),
        "n": n,
        "p": p,
        "L": L,
        "n_translations": n,
        "n_temporal_phases": L,
        "n_combinations": n * L,
        "distinct_canonical_hashes": len(hashes),
        "invariant": len(hashes) == 1,
    }


# ---------------------------------------------------------------------------
# Intrinsic boundary criteria
# ---------------------------------------------------------------------------


def _pair_mask(u: int, v: int, n: int, table: Dict[Tuple[int, int], int]) -> int:
    """Bitmask over sites ``i`` where ``table[(u_i, v_i)] == 1``."""
    full = (1 << n) - 1
    nu = (~u) & full
    nv = (~v) & full
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            if table[(a, b)]:
                out |= (u if a else nu) & (v if b else nv)
    return out


def rule_dependence_tables(rule: int) -> Dict[str, Dict[Tuple[int, int], int]]:
    """Structured dependence tables of the radius-one local rule.

    - ``left_cell_on_right[(l,c)] = f(l,c,0) XOR f(l,c,1)``
    - ``right_cell_on_left[(c,h)] = f(0,c,h) XOR f(1,c,h)``
    - ``left_cell_on_left[(l,c)] = f(0,c,0?) ...`` not needed for cuts; for
      completeness we record centre/right derivatives only where used.
    """
    return {
        "left_cell_on_right": {
            (l, c): C.right_neighbour_influence(rule, l, c)
            for l in (0, 1)
            for c in (0, 1)
        },
        "right_cell_on_left": {
            (c, h): C.left_neighbour_influence(rule, c, h)
            for c in (0, 1)
            for h in (0, 1)
        },
    }


def influence_cut_report(
    rule: int, rows: List[int], n: int, time_cap: Optional[int] = None
) -> Dict:
    """Exact dynamical zero-influence subsystem-boundary criterion.

    A ring cut ``cut`` (between cells ``cut`` and ``cut+1``) is a
    *zero-influence cut* at time ``t`` iff the update of cell ``cut`` is
    independent of cell ``cut+1`` AND the update of cell ``cut+1`` is
    independent of cell ``cut`` for the observed local neighbourhood:

        f(x[cut-1], x[cut], 0) = f(x[cut-1], x[cut], 1)
        f(0, x[cut+1], x[cut+2]) = f(1, x[cut+1], x[cut+2]).

    - If the rule depends on a neighbour for *some* local context, a universal
      cut (zero influence for every row) does not exist.
    - For an observed trajectory we count exact zero-influence ``(t, cut)``
      pairs; this is a conditional, data-dependent boundary.
    """
    tabs = rule_dependence_tables(rule)
    full = (1 << n) - 1
    T = len(rows) - 1
    if time_cap is not None:
        T = min(T, time_cap)
    total_pairs = 0
    zero_pairs = 0
    counts_per_time = []
    witness = None
    for t in range(T + 1):
        x = rows[t]
        left = ((x << 1) & full) | (x >> (n - 1))
        right = (x >> 1) | ((x & 1) << (n - 1))
        # dependences for cut at cell i: left cell i with (l_i, c_i)
        # right cell i+1 with (c_{i+1}, h_{i+1})
        dep_l = _pair_mask(left, x, n, tabs["left_cell_on_right"])
        # right cell of cut i is site i+1; its (center,right) = (x_{i+1}, x_{i+2})
        x_next = right  # x_{i+1}
        x_next2 = (x >> 2) | ((x & 3) << (n - 2))  # x_{i+2}
        dep_r = _pair_mask(x_next, x_next2, n, tabs["right_cell_on_left"])
        depend = dep_l | dep_r
        zero_mask = (~depend) & full
        zc = zero_mask.bit_count()
        counts_per_time.append({"t": t, "zero_cuts": zc, "total_cuts": n})
        zero_pairs += zc
        total_pairs += n
        if witness is None and zc > 0:
            cut = 0
            while not ((zero_mask >> cut) & 1):
                cut += 1
            witness = {"t": t, "cut": cut}
    center_only = all(
        v == 0 for v in tabs["left_cell_on_right"].values()
    ) and all(v == 0 for v in tabs["right_cell_on_left"].values())
    return {
        "rule": rule,
        "center_only_rule": center_only,
        "universal_zero_influence_cut": center_only,
        "n_pairs": total_pairs,
        "zero_influence_pairs": zero_pairs,
        "first_zero_influence_witness": witness,
        "min_zero_cuts_per_time": min(
            (c["zero_cuts"] for c in counts_per_time), default=0
        ),
        "max_zero_cuts_per_time": max(
            (c["zero_cuts"] for c in counts_per_time), default=0
        ),
    }


def chain_step(rule: int, x: int, n: int) -> int:
    """One open-chain update with zero padding outside ``0..n-1``."""
    out = 0
    for i in range(n):
        lb = (x >> (i - 1)) & 1 if i > 0 else 0
        cb = (x >> i) & 1
        rb = (x >> (i + 1)) & 1 if i + 1 < n else 0
        if C.rule_bit(rule, lb, cb, rb):
            out |= 1 << i
    return out


def contiguous_partitions(n: int) -> List[List[Tuple[int, int]]]:
    """All contiguous partitions of the open chain ``0..n-1`` as interval lists."""
    out: List[List[Tuple[int, int]]] = []

    def rec(start: int, cur: List[Tuple[int, int]]) -> None:
        if start == n:
            out.append(list(cur))
            return
        for end in range(start, n):
            cur.append((start, end))
            rec(end + 1, cur)
            cur.pop()

    rec(0, [])
    return out


def partition_transfer_report(
    rule: int, n: int = 5, horizon: int = 3
) -> Dict:
    """Exact subsystem-boundary / port-width certificate on a small chain.

    Open chain of ``n`` cells with zero padding outside; all ``2^n`` initial
    rows; horizon ``horizon``.  For a contiguous partition and a declared port
    width ``b`` (external cells available on each side of a block at every
    step), each block predicts its next row from its own cells plus the ``b``
    observed exterior cells on each side; with ``b = 0`` the exterior is
    padding ``0``.  We report the exact total transfer mismatch count over all
    rows, times and cells for every partition.

    For a radius-one rule ``b = 1`` gives zero mismatch for every partition
    (exact port decomposition: boundary location is a free gauge).  With
    ``b = 0`` the undivided one-block partition still has zero mismatch (no
    cut), whereas every nontrivial partition of every rule that depends on a
    neighbour in some local context has strictly positive mismatch.
    """
    full_n = n
    parts = contiguous_partitions(n)
    per_partition = []
    for P in parts:
        mis_b0 = 0
        mis_b1 = 0
        for x0 in range(1 << n):
            rows = [x0]
            for _ in range(horizon):
                rows.append(chain_step(rule, rows[-1], n))
            for t in range(horizon):
                x = rows[t]
                y = rows[t + 1]
                # b = 0: block-local prediction with zero outside the block
                pred0 = 0
                for l, r in P:
                    for i in range(l, r + 1):
                        lb = (x >> (i - 1)) & 1 if i > l else 0
                        cb = (x >> i) & 1
                        rb = (x >> (i + 1)) & 1 if i < r else 0
                        if C.rule_bit(rule, lb, cb, rb):
                            pred0 |= 1 << i
                mis_b0 += (pred0 ^ y).bit_count()
                # b = 1: exterior neighbours at block edges are supplied as
                # observed ports (for the open chain outside is zero padding,
                # which equals the observed row's nonexistent cells treated as
                # zero); hence the prediction uses the global triples and is
                # exact.
                pred1 = 0
                for l, r in P:
                    for i in range(l, r + 1):
                        lb = (x >> (i - 1)) & 1 if i > 0 else 0
                        cb = (x >> i) & 1
                        rb = (x >> (i + 1)) & 1 if i + 1 < n else 0
                        if C.rule_bit(rule, lb, cb, rb):
                            pred1 |= 1 << i
                mis_b1 += (pred1 ^ y).bit_count()
        per_partition.append(
            {
                "partition": [list(seg) for seg in P],
                "n_cuts": len(P) - 1,
                "mismatch_b0": mis_b0,
                "mismatch_b1": mis_b1,
            }
        )
    return {
        "rule": rule,
        "n": n,
        "horizon": horizon,
        "n_initial_rows": 1 << n,
        "n_partitions": len(parts),
        "partitions_with_zero_b0_mismatch": sum(
            1 for p in per_partition if p["mismatch_b0"] == 0
        ),
        "partitions_with_zero_b1_mismatch": sum(
            1 for p in per_partition if p["mismatch_b1"] == 0
        ),
        "min_b0_mismatch": min(p["mismatch_b0"] for p in per_partition),
        "max_b0_mismatch": max(p["mismatch_b0"] for p in per_partition),
        "max_b1_mismatch": max(p["mismatch_b1"] for p in per_partition),
        "per_partition": per_partition,
    }


def local_causal_wall_report(
    rule: int, rows: List[int], n: int, depths: List[int]
) -> Dict:
    """Plain reference-free domain-wall counts from local causal states.

    For depth ``k``, the observable state at ``(t, i)`` is the future readout
    word ``X_{t+k}[i-k .. i+k]`` (exact C2 label, Round 11).  A domain wall is
    a cut whose two adjacent sites have different labels.  Reported for
    ``t = 0`` and the latest admissible time; no background reference is
    subtracted.
    """
    T = len(rows) - 1
    out: Dict[str, Dict] = {}
    for k in depths:
        def label(t: int, i: int) -> int:
            v = 0
            for off in range(-k, k + 1):
                v = (v << 1) | ((rows[t + k] >> ((i + off) % n)) & 1)
            return v

        t_list = [0]
        if T - k > 0 and T - k != 0:
            t_list.append(T - k)
        per_t = []
        for t in t_list:
            walls = sum(
                1 for i in range(n) if label(t, i) != label(t, (i + 1) % n)
            )
            per_t.append({"t": t, "walls": walls, "n": n})
        out[str(k)] = {
            "temporal_readout_width": 2 * k + 1,
            "per_t": per_t,
        }
    return {"rule": rule, "n": n, "depths": depths, "wall_counts": out}


# ---------------------------------------------------------------------------
# Composition / decomposition witnesses
# ---------------------------------------------------------------------------


def rule184_decomposition_ambiguity_witness() -> Dict:
    """Same Rule-184 spacetime has two exact rigid decompositions.

    Ring ``N = 8``, initial row ``101`` (cars at cells 0 and 2).  The row
    evolves to the right shift by one per step.  Two exact descriptions:
    (A) one composite template ``101`` of width 3 and velocity ``(q,d)=(1,1)``;
    (B) two elementary single-cell cars, each width 1 and ``(q,d)=(1,1)``.
    Both predict every observed row exactly (0 mismatches).  The trajectory
    alone therefore does not determine the grouping/composition.
    """
    n = 8
    horizon = 5
    rows = C.trajectory(184, C.word_to_int("101"), n, horizon)
    comp_template = "101"
    comp_start = 0
    mism_comp = 0
    mism_elem = 0
    for t in range(horizon + 1):
        # composite: shift the width-3 word right by t
        comp_row = 0
        for j, ch in enumerate(comp_template):
            if ch == "1":
                comp_row |= 1 << ((comp_start + j + t) % n)
        # elementary: two single cars at 0 and 2, each moving right one/step
        elem_row = (1 << ((0 + t) % n)) | (1 << ((2 + t) % n))
        mism_comp += (comp_row ^ rows[t]).bit_count()
        mism_elem += (elem_row ^ rows[t]).bit_count()
    return {
        "rule": 184,
        "n": n,
        "horizon": horizon,
        "initial_word": "101",
        "trajectory_sha256": C.sha256_json([f"{r:x}" for r in rows]),
        "decomposition_A": {
            "kind": "single_composite_template",
            "template": comp_template,
            "width": 3,
            "q": 1,
            "d": 1,
            "mismatches": mism_comp,
        },
        "decomposition_B": {
            "kind": "two_elementary_cars",
            "templates": ["1", "1"],
            "widths": [1, 1],
            "q": 1,
            "d": 1,
            "positions_at_t0": [0, 2],
            "mismatches": mism_elem,
        },
        "both_exact": mism_comp == 0 and mism_elem == 0,
    }


def rule90_superposition_control() -> Dict:
    """Additive control: Rule 90 is GF(2)-linear, so composition is exact."""
    n = 32
    horizon = 8
    seed_a = 1 << 3
    seed_b = 1 << 11
    rows_a = C.trajectory(90, seed_a, n, horizon)
    rows_b = C.trajectory(90, seed_b, n, horizon)
    rows_ab = C.trajectory(90, seed_a ^ seed_b, n, horizon)
    mism = sum(
        (rows_ab[t] ^ (rows_a[t] ^ rows_b[t])).bit_count()
        for t in range(horizon + 1)
    )
    return {
        "rule": 90,
        "n": n,
        "horizon": horizon,
        "seeds": [3, 11],
        "superposition_mismatches": mism,
        "linear": mism == 0,
    }


def common_cyclic_substring_report(rule: int, p_max: int, l_max: int) -> Dict:
    """Maximal common cyclic spatial substring between distinct orbit templates.

    A finite spatial domain agreeing with a word that occurs in two distinct
    orbit templates of length ``L`` (up to ``p_max``) cannot identify which
    template it belongs to from an observation shorter than the shortest
    distinguishing footprint.  We report the exact maximum common cyclic
    substring length over all distinct canonical orbit words in the library
    (bounded by ``min(p1,p2)``).
    """
    orbits = C.enumerate_background_orbits(rule, p_max, l_max)
    uniq: Dict[str, Tuple[int, int, str]] = {}
    for o in orbits:
        for w in o["word_cycle"]:
            cw = C.canonical_rotation(w)
            uniq.setdefault(cw, (o["p"], o["L"], o["canonical_key"]))
    words = sorted(uniq)

    def max_common(w1: str, w2: str) -> int:
        d1 = w1 + w1
        d2 = w2 + w2
        best = 0
        cap = min(len(w1), len(w2))
        for i in range(len(w1)):
            for j in range(len(w2)):
                l = 0
                while l < cap and d1[i + l] == d2[j + l]:
                    l += 1
                if l > best:
                    best = l
        return best

    best = 0
    arg = None
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            l = max_common(words[i], words[j])
            if l > best:
                best = l
                arg = (
                    words[i],
                    words[j],
                    uniq[words[i]],
                    uniq[words[j]],
                )
    return {
        "rule": rule,
        "p_max": p_max,
        "l_max": l_max,
        "n_unique_canonical_cycle_words": len(words),
        "max_common_cyclic_substring_length": best,
        "witness": (
            {
                "word_1": arg[0],
                "orbit_1": {"p": arg[2][0], "L": arg[2][1], "canonical_key": arg[2][2]},
                "word_2": arg[1],
                "orbit_2": {"p": arg[3][0], "L": arg[3][1], "canonical_key": arg[3][2]},
            }
            if arg
            else None
        ),
    }


# ---------------------------------------------------------------------------
# Pangenome-style compressed admissible-configuration representation
# ---------------------------------------------------------------------------


def orbit_node_bits(o: Dict) -> int:
    """Declared exact succinct cost (bits) of one orbit template node.

    Node payload: base word (p bits), period p (ceil log2(p+1)),
    temporal period L (ceil log2(L+1)), shift-orbit flag (1 bit) and either
    the shift s (ceil log2(p) bits) for a shift orbit or the temporal cycle
    words (L words of p bits; we charge the first word already stored in the
    base node and charge the remaining L-1 words at p bits each) for a
    general cycle.  No hidden program bits are assumed: this is the declared
    dictionary cost.
    """
    p = o["p"]
    L = o["L"]
    bits = p + C.ceil_log2(p + 1) + C.ceil_log2(L + 1) + 1
    if o["is_shift_orbit"]:
        bits += C.ceil_log2(p)
    else:
        bits += (L - 1) * p
    return bits


def template_graph_costs(
    rule: int, p_max: int, l_max: int, observed_edges: List[Dict]
) -> Dict:
    """Succinct cost of the rule-derived admissible-template graph.

    Vertices: all rule-derived background orbits within the caps.  Dynamics
    edges: the temporal next-step map (determined by the rule, charged zero
    extra bits).  Morphism edges: observed adjacent-domain relations with
    orbit pair and optional charge label, charged
    ``2*ceil_log2(|V|) + charge_bits`` bits each after deduplication.
    """
    orbits = C.enumerate_background_orbits(rule, p_max, l_max)
    labels = [C.orbit_label(o) for o in orbits]
    n_v = len(orbits)
    node_bits = sum(orbit_node_bits(o) for o in orbits)
    v_bits = max(1, C.ceil_log2(n_v))
    edge_set = set()
    for e in observed_edges:
        edge_set.add(
            (
                e.get("left_orbit"),
                e.get("right_orbit"),
                e.get("Q"),
                e.get("delta_idx"),
                e.get("delta_rho"),
            )
        )
    edge_bits = 0
    for e in sorted(edge_set, key=lambda z: str(z)):
        # decoder recovers the rule-determined dynamics; morphism descriptor:
        # two vertex ids + orientation flag + charge/label field
        eb = 2 * v_bits + 1
        if e[2] is not None:
            eb += max(1, C.ceil_log2(15))  # Q in 0..p-1, p<=14 -> 4 bits
        else:
            eb += 4 + 4
        edge_bits += eb
    return {
        "rule": rule,
        "p_max": p_max,
        "l_max": l_max,
        "n_nodes": n_v,
        "nodes_sha256": C.sha256_json(labels),
        "vertex_id_bits": v_bits,
        "node_dictionary_bits": node_bits,
        "mean_node_bits_numerator": node_bits,
        "mean_node_bits_denominator": n_v,
        "n_unique_morphism_edges": len(edge_set),
        "morphism_edge_bits": edge_bits,
        "total_graph_bits": node_bits + edge_bits,
    }


def recurrent_configuration_graph(
    rule: int,
    presentations: List[Dict],
) -> Dict:
    """Graph of recurrent/observed ring configurations modulo the gauge group.

    Vertices: distinct canonical gauge classes of all ring rows appearing in
    the declared presentations (rows are canonicalized under spatial
    translation, and reflection only when ``rule`` is reflection-symmetric).
    Edges: deterministic rule transitions between observed classes.
    Succinct encoding: node dictionary stores each canonical representative
    (``n`` bits each) and a walk uses ``ceil(log2 |V|)`` bits per time step.
    Compared against the raw spacetime cell count ``n * (T+1)``.
    """
    nodes: Dict[str, Dict] = {}
    per_presentation = []
    for p in presentations:
        n = p["n"]
        rows = p["rows"]
        canon = [C.canonical_row_gauge(r, n, rule) for r in rows]
        for c in canon:
            nodes.setdefault(c, {"bits": n})
        edges = set()
        for t in range(len(canon) - 1):
            edges.add((canon[t], canon[t + 1]))
        walk_bits = (len(canon) - 1) * max(1, C.ceil_log2(max(2, len(set(canon)))))
        per_presentation.append(
            {
                "id": p["id"],
                "n": n,
                "horizon": p["horizon"],
                "distinct_rows": len(set(canon)),
                "raw_spacetime_bits": n * (len(canon)),
                "raw_row_bits": n,
                "walk_index_bits": walk_bits,
                "distinct_transitions": len(edges),
            }
        )
    n_v = max(1, len(nodes))
    node_bits = sum(v["bits"] for v in nodes.values())
    vertex_bits = max(1, C.ceil_log2(n_v))
    for p in per_presentation:
        p["walk_index_bits"] = (p["horizon"]) * vertex_bits
    total_walk_bits = sum(p["walk_index_bits"] for p in per_presentation)
    total_raw = sum(p["raw_spacetime_bits"] for p in per_presentation)
    return {
        "rule": rule,
        "n_nodes": len(nodes),
        "n_edges": sum(p["distinct_transitions"] for p in per_presentation),
        "vertex_id_bits": vertex_bits,
        "node_dictionary_bits": node_bits,
        "walk_bits": total_walk_bits,
        "instance_plus_dictionary_bits": node_bits + total_walk_bits,
        "raw_spacetime_bits": total_raw,
        "compression_gain_numerator": total_raw - (node_bits + total_walk_bits),
        "compression_gain_denominator": total_raw,
        "per_presentation": per_presentation,
    }


def privileged_vs_full_instance_costs(
    rule: int,
    n: int,
    t0: int,
    segmentation: Dict,
    privileged_placement_label: str,
) -> Dict:
    """Compare reference-free template encoding vs privileged-reference encoding.

    Reference-free instance: every exclusive domain is encoded by a template
    node reference (``ceil log2 |V|`` bits) + placement bits (period/shift
    parameters) + region length + start bits; every gap/overlap region is raw
    at 1 bit/cell.

    Privileged-reference instance: only the single declared privileged
    *placement* (one background trajectory) is available as a template; sites
    outside its exclusive regions (all other domains plus gaps) are encoded
    raw at 1 bit/cell.  The privileged encoding has a smaller dictionary but
    pays raw bits proportional to the extent of other phases/defects; this is
    the reference-free bias.
    """
    # Cost declaration constants based on the declared caps p_max=14.
    template_ref_bits = 4  # ceil log2 of <=14 orbit nodes per rule in panel
    placement_bits = 4 + 4  # phase index / ring shift in 0..13
    length_bits = 11  # ceil log2(1121)
    start_bits = 11  # ceil log2(1120)
    full_bits = 0
    n_domains = 0
    for r in segmentation["exclusive_regions"]:
        n_domains += 1
        full_bits += template_ref_bits + placement_bits + length_bits + start_bits
    raw_sites = sum(
        r["length"] for r in segmentation["overlap_regions"]
    ) + sum(r["length"] for r in segmentation["gap_regions"])
    full_bits += raw_sites
    # privileged: only regions whose orbit labels include the privileged orbit
    priv_bits = 0
    covered_by_privileged = 0
    for r in segmentation["exclusive_regions"]:
        if privileged_placement_label in (r.get("placements") or []):
            priv_bits += template_ref_bits + placement_bits + length_bits + start_bits
            covered_by_privileged += r["length"]
    priv_bits += (
        n - covered_by_privileged
    )  # every other site raw (1 bit/cell)
    return {
        "rule": rule,
        "n": n,
        "t0": t0,
        "privileged_placement": privileged_placement_label,
        "n_exclusive_domains": n_domains,
        "raw_overlap_gap_sites": raw_sites,
        "full_library_instance_bits": full_bits,
        "privileged_reference_instance_bits": priv_bits,
        "privileged_covered_sites": covered_by_privileged,
        "raw_row_bits": n,
        "preferred": (
            "full_library"
            if full_bits < priv_bits
            else ("privileged" if priv_bits < full_bits else "tie")
        ),
    }
