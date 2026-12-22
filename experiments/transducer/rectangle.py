"""Exact open-rectangle spacetime transducers and spatial gluing.

Geometry and time indices
-------------------------
A rectangle has width w internal cells (0..w-1) and horizon h steps.
State at time t is x^t in {0,1}^w for t = 0..h.  The local rule is applied
synchronously:

    x^(t+1)_i = f( left_i(x^t, L_t), x^t_i, right_i(x^t, R_t) )

for t = 0..h-1, where L_t and R_t are the two exogenous neighbour bits at
time t (left of cell 0 and right of cell w-1).

Inputs of the open transducer:
- I: the w initial internal bits x^0,
- L: the h left neighbour bits L_t (t=0..h-1),
- R: the h right neighbour bits R_t (t=0..h-1).

Outputs:
- F: the w final internal bits x^h,
- LT: the h left endpoint trace bits x^t_0 (t=0..h-1),
- RT: the h right endpoint trace bits x^t_{w-1} (t=0..h-1).

Thus input and output each carry w+2h bits.  The indicator tensor is 1 on
every assignment (I,L,R,F,LT,RT) produced by the deterministic synchronous
evolution, and 0 otherwise.  Every input assignment (I,L,R) has exactly one
output assignment (F,LT,RT).

For w=1, LT and RT are both the single cell trace, so they are equal as
functions but are kept as two named output legs so that left/right gluing is
uniform.  For t=0, LT_0=x^0_0 and RT_0=x^0_{w-1}; these are equal to bits of
the I leg and are likewise kept as distinct tensor legs with the equality
enforced by the indicator.

Spatial gluing
--------------
Joining a left rectangle of width w1 to a right rectangle of width w2
identifies, for each time t=0..h-1:
  * the right boundary input R_t of the left block with the left endpoint
    trace LT_t of the right block, and
  * the left boundary input L_t of the right block with the right endpoint
    trace RT_t of the left block.
Both h-bit internal labels are summed over.  Because the full dynamics is
deterministic, a consistent full input has exactly one internal label pair,
so the sum is 1; this is checked against direct simulation of width w1+w2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

from .linalg import gf2_rank, rank_mod_prime, rational_rank, fraction_rank
from .rules import all_inputs, bit, endpoints, simulate_trajectory

InputKey = Tuple[int, int, int]  # (x0, left_stream, right_stream)
OutputKey = Tuple[int, int, int]  # (final, left_trace, right_trace)

# Port group names, in a fixed canonical order.
GROUP_ORDER = ("I", "L", "R", "F", "LT", "RT")

# Four geometric parties of the open rectangle.
PARTY_GROUPS: Dict[str, Tuple[str, ...]] = {
    "left_wall": ("L", "LT"),
    "right_wall": ("R", "RT"),
    "bottom": ("I",),
    "top": ("F",),
}

# Three bipartitions chosen in advance: left wall, right wall, and both time
# faces together.  Each entry is the canonical side's party names; the
# complement is the other side.
CHOSEN_PARTITIONS: Dict[str, Tuple[str, ...]] = {
    "left_wall": ("left_wall",),
    "right_wall": ("right_wall",),
    "time_faces_together": ("bottom", "top"),
}

# All seven bipartitions of the four parties (up to complement).  The first
# four are single-party cuts; the last three are pair-vs-pair cuts.  Note
# that "left_wall+right_wall vs bottom+top" is the same cut as the chosen
# time_faces_together partition.
FOUR_PARTY_CUTS: Dict[str, Tuple[str, ...]] = {
    "left_wall": ("left_wall",),
    "right_wall": ("right_wall",),
    "bottom": ("bottom",),
    "top": ("top",),
    "left_wall+right_wall": ("left_wall", "right_wall"),
    "left_wall+bottom": ("left_wall", "bottom"),
    "left_wall+top": ("left_wall", "top"),
}


@dataclass(frozen=True)
class BlockTransducer:
    rule: int
    w: int
    h: int
    relation: Mapping[InputKey, OutputKey]


def build_relation(rule: int, w: int, h: int) -> Dict[InputKey, OutputKey]:
    """Enumerate the exact deterministic indicator relation for w x h."""
    if w < 1 or h < 0:
        raise ValueError("require w >= 1 and h >= 0")
    rel: Dict[InputKey, OutputKey] = {}
    for x0, ls, rs in all_inputs(w, h):
        _, out = simulate_trajectory(rule, w, h, x0, ls, rs)
        rel[(x0, ls, rs)] = out
    return rel


def build_block(rule: int, w: int, h: int) -> BlockTransducer:
    return BlockTransducer(rule, w, h, build_relation(rule, w, h))


def port_list(groups: Sequence[str], w: int, h: int) -> List[Tuple[str, int]]:
    """Ordered list of (group, coordinate) legs for the named groups."""
    lengths = {"I": w, "L": h, "R": h, "F": w, "LT": h, "RT": h}
    ports: List[Tuple[str, int]] = []
    for g in groups:
        if g not in lengths:
            raise KeyError(g)
        ports.extend((g, i) for i in range(lengths[g]))
    return ports


def entry_port_bits(
    inp: InputKey, out: OutputKey, w: int, h: int
) -> Dict[Tuple[str, int], int]:
    """Full port assignment of one consistent relation entry."""
    x0, ls, rs = inp
    final, lt, rt = out
    vals: Dict[Tuple[str, int], int] = {}
    for i in range(w):
        vals[("I", i)] = bit(x0, i)
        vals[("F", i)] = bit(final, i)
    for t in range(h):
        vals[("L", t)] = bit(ls, t)
        vals[("R", t)] = bit(rs, t)
        vals[("LT", t)] = bit(lt, t)
        vals[("RT", t)] = bit(rt, t)
    return vals


def encode_ports(
    vals: Mapping[Tuple[str, int], int], ports: Sequence[Tuple[str, int]]
) -> int:
    idx = 0
    for k, p in enumerate(ports):
        idx |= (vals[p] & 1) << k
    return idx


def indicator_matrix(
    entries: Iterable[Mapping[Tuple[str, int], int]],
    ports_a: Sequence[Tuple[str, int]],
    ports_b: Sequence[Tuple[str, int]],
) -> List[List[int]]:
    """Dense 0/1 matrix of the tensor restricted/projected to two port sets.

    Each entry contributes one 1 at (row(a), col(b)).  For a full partition
    of all ports of a deterministic relation no two entries collide; for a
    projected/cropped relation, collisions are recorded as a 1 (Boolean
    support of the relation after hiding the omitted legs).  Rank of the
    0/1 support matrix is used only for the stated exact tensor flattening;
    callers must keep projection and full-flattening uses distinct.
    """
    na = len(ports_a)
    nb = len(ports_b)
    rows = [[0] * (1 << nb) for _ in range(1 << na)]
    for vals in entries:
        r = encode_ports(vals, ports_a)
        c = encode_ports(vals, ports_b)
        rows[r][c] = 1
    return rows


def full_entry_stream(block: BlockTransducer) -> Iterable[Dict[Tuple[str, int], int]]:
    for inp, out in block.relation.items():
        yield entry_port_bits(inp, out, block.w, block.h)


def flattening_matrix(
    block: BlockTransducer,
    party_a: Sequence[str],
    party_groups: Mapping[str, Tuple[str, ...]] = PARTY_GROUPS,
) -> List[List[int]]:
    """Exact flattening matrix for a bipartition of the four parties.

    party_a lists the parties on one side.  All remaining parties are on the
    other side; every port belongs to exactly one party.
    """
    if not party_a:
        raise ValueError("party_a must not be empty")
    if len(set(party_a)) != len(party_a):
        raise ValueError("duplicate party")
    if set(party_a) >= set(party_groups):
        raise ValueError("party_a must leave at least one party on the other side")
    groups_a: List[str] = []
    groups_b: List[str] = []
    for p in party_groups:
        target = groups_a if p in party_a else groups_b
        target.extend(party_groups[p])
    ports_a = port_list(groups_a, block.w, block.h)
    ports_b = port_list(groups_b, block.w, block.h)
    return indicator_matrix(full_entry_stream(block), ports_a, ports_b)


def cut_rank(
    block: BlockTransducer,
    party_a: Sequence[str],
    party_groups: Mapping[str, Tuple[str, ...]] = PARTY_GROUPS,
    check_fraction: bool = True,
) -> Dict[str, int]:
    mat = flattening_matrix(block, party_a, party_groups)
    out = {
        "rational_rank": rational_rank(mat),
        "gf2_rank": gf2_rank(mat),
        "rank_mod_1000003": rank_mod_prime(mat, 1000003),
    }
    if check_fraction and len(mat) * (len(mat[0]) if mat else 0) <= 4096:
        out["fraction_rank"] = fraction_rank(mat)
    return out


def rank_profile(block: BlockTransducer, check_fraction: bool = True) -> Dict[str, Dict[str, int]]:
    """Ranks of the three chosen cuts and all seven four-party cuts."""
    prof: Dict[str, Dict[str, int]] = {}
    cache: Dict[frozenset, Dict[str, int]] = {}
    for name, side in FOUR_PARTY_CUTS.items():
        key = frozenset(side)
        if key not in cache:
            cache[key] = cut_rank(block, side, check_fraction=check_fraction)
        prof[name] = cache[key]
    # The chosen time-faces-together cut is the complement of left+right; the
    # rank is symmetric under complement, so reference the same matrix rank.
    prof["time_faces_together"] = prof["left_wall+right_wall"]
    return prof


def chosen_and_extra_profiles(prof: Mapping[str, Mapping[str, int]]) -> dict:
    """Summarize chosen three cuts versus the four remaining four-party cuts."""
    chosen = {k: prof[k] for k in ("left_wall", "right_wall", "time_faces_together")}
    extra = {
        k: prof[k]
        for k in ("bottom", "top", "left_wall+bottom", "left_wall+top")
    }
    return {"chosen": chosen, "extra_four_party": extra}


# ---------------------------------------------------------------------------
# Spatial gluing (tensor contraction over interface trace labels)
# ---------------------------------------------------------------------------


def compose_horizontal(
    left: BlockTransducer, right: BlockTransducer
) -> Dict[InputKey, Dict[OutputKey, int]]:
    """Gluing of adjacent rectangles with summed internal interface labels.

    Returns combined_input -> {combined_output: multiplicity}.  The two
    h-bit interface labels are:
      a = left block's right endpoint trace (and right block's L input),
      b = right block's left endpoint trace (and left block's R input).
    """
    if left.h != right.h:
        raise ValueError("blocks must have the same horizon")
    if left.rule != right.rule:
        raise ValueError("direct composition check assumes one rule")
    h = left.h
    wL = left.w
    wR = right.w
    composed: Dict[InputKey, Dict[OutputKey, int]] = {}
    for x0L in range(1 << wL):
        for x0R in range(1 << wR):
            for lext in range(1 << h):
                for rext in range(1 << h):
                    counts: Dict[OutputKey, int] = {}
                    for a in range(1 << h):
                        for b in range(1 << h):
                            # Left block has right boundary input b; its
                            # right trace output must be a.
                            lo = left.relation.get((x0L, lext, b))
                            if lo is None:
                                continue
                            fL, ltL, rtL = lo
                            if rtL != a:
                                continue
                            # Right block has left boundary input a; its left
                            # trace output must be b.
                            ro = right.relation.get((x0R, a, rext))
                            if ro is None:
                                continue
                            fR, ltR, rtR = ro
                            if ltR != b:
                                continue
                            combined_in = (x0L | (x0R << wL), lext, rext)
                            combined_out = (
                                fL | (fR << wL),
                                ltL,
                                rtR,
                            )
                            counts[combined_out] = counts.get(combined_out, 0) + 1
                    combined_in = (x0L | (x0R << wL), lext, rext)
                    if counts:
                        composed[combined_in] = counts
    return composed


def verify_gluing(
    rule: int, w_left: int, w_right: int, h: int
) -> Tuple[bool, dict]:
    """Compare glued relation against direct w_left+w_right simulation."""
    left = build_block(rule, w_left, h)
    right = build_block(rule, w_right, h)
    composed = compose_horizontal(left, right)
    direct = build_block(rule, w_left + w_right, h)
    ok = True
    details = {
        "composed_inputs": len(composed),
        "direct_inputs": len(direct.relation),
        "max_multiplicity": 0,
        "mismatches": 0,
    }
    if set(composed) != set(direct.relation):
        ok = False
        details["key_mismatch"] = True
    for key, out_counts in composed.items():
        max_mult = max(out_counts.values())
        details["max_multiplicity"] = max(details["max_multiplicity"], max_mult)
        if len(out_counts) != 1 or max_mult != 1:
            ok = False
            details["mismatches"] += 1
            continue
        only_out = next(iter(out_counts))
        if direct.relation.get(key) != only_out:
            ok = False
            details["mismatches"] += 1
    if len(composed) != len(direct.relation):
        ok = False
    return ok, details


def rank_profile_from_entries(
    w: int,
    h: int,
    entries: Iterable[Mapping[Tuple[str, int], int]],
    check_fraction: bool = True,
    party_groups: Mapping[str, Tuple[str, ...]] = PARTY_GROUPS,
) -> Dict[str, Dict[str, int]]:
    """Cut-rank profile for an arbitrary subset/restriction of full entries.

    ``entries`` must assign every port of the w x h rectangle.  The indicator
    matrix is 1 on the support of the supplied entries (Boolean restriction).
    This is used for environment-restricted tensors, not for cropping away
    ports.
    """
    entries_list = list(entries)
    prof: Dict[str, Dict[str, int]] = {}
    cache: Dict[frozenset, Dict[str, int]] = {}
    for name, side in FOUR_PARTY_CUTS.items():
        key = frozenset(side)
        if key in cache:
            prof[name] = cache[key]
            continue
        groups_a: List[str] = []
        groups_b: List[str] = []
        for p in party_groups:
            target = groups_a if p in side else groups_b
            target.extend(party_groups[p])
        ports_a = port_list(groups_a, w, h)
        ports_b = port_list(groups_b, w, h)
        mat = indicator_matrix(entries_list, ports_a, ports_b)
        info = {
            "rational_rank": rational_rank(mat),
            "gf2_rank": gf2_rank(mat),
            "rank_mod_1000003": rank_mod_prime(mat, 1000003),
        }
        if check_fraction and len(mat) * (len(mat[0]) if mat else 0) <= 4096:
            from .linalg import fraction_rank

            info["fraction_rank"] = fraction_rank(mat)
        cache[key] = info
        prof[name] = info
    prof["time_faces_together"] = prof["left_wall+right_wall"]
    return prof
