"""Exact backward light-cone crops of an open-rectangle transducer.

Space-time nodes are (cell i, time t), i in 0..w-1, t in 0..h.
The output ports correspond to nodes as follows:
- F_i : node (i, h)
- LT_t: node (0, t), t = 0..h-1
- RT_t: node (w-1, t), t = 0..h-1

Geometric backward dependencies for node (i,t), t>0:
- left neighbour at t-1: external L_{t-1} if i==0 else node (i-1,t-1)
- centre node (i,t-1)
- right neighbour at t-1: external R_{t-1} if i==w-1 else node (i+1,t-1)
At t=0 the node is the initial internal bit I_i.

The geometric cone is a superset of exact semantic dependencies; for rules
that ignore some inputs the semantic dependency set can be strictly smaller.
The crop keeps the union of input ports in the geometric cone and the chosen
target output ports, and projects the exact relation onto those ports.
"""

from __future__ import annotations

from collections import deque
from typing import Dict, Iterable, List, Mapping, Sequence, Set, Tuple

from .rectangle import BlockTransducer, entry_port_bits
from .rules import bit
from .linalg import gf2_rank, rational_rank, rank_mod_prime

Port = Tuple[str, int]


def _target_nodes(
    target_ports: Sequence[Port], w: int, h: int
) -> Set[Tuple[int, int]]:
    nodes: Set[Tuple[int, int]] = set()
    for g, idx in target_ports:
        if g == "F":
            if not (0 <= idx < w):
                raise ValueError("bad F port")
            nodes.add((idx, h))
        elif g == "LT":
            if not (0 <= idx < h):
                raise ValueError("bad LT port")
            nodes.add((0, idx))
        elif g == "RT":
            if not (0 <= idx < h):
                raise ValueError("bad RT port")
            nodes.add((w - 1, idx))
        else:
            raise ValueError(f"target port must be F/LT/RT, got {g}")
    return nodes


def geometric_cone_inputs(
    w: int, h: int, target_ports: Sequence[Port]
) -> Tuple[List[Port], Set[Tuple[int, int]]]:
    """Input ports (I_i, L_t, R_t) and spacetime nodes in the backward cone."""
    needed_nodes: Set[Tuple[int, int]] = set(_target_nodes(target_ports, w, h))
    needed_inputs: Set[Port] = set()
    queue = deque(_target_nodes(target_ports, w, h))
    while queue:
        i, t = queue.popleft()
        if t == 0:
            needed_inputs.add(("I", i))
            continue
        # Dependencies needed to compute node (i,t) from time t-1.
        if w == 1:
            # The single cell has both an external left and right neighbour.
            needed_inputs.add(("L", t - 1))
            needed_inputs.add(("R", t - 1))
            deps = [(0, t - 1)]
        elif i == 0:
            needed_inputs.add(("L", t - 1))
            deps = [(0, t - 1), (1, t - 1)]
        elif i == w - 1:
            needed_inputs.add(("R", t - 1))
            deps = [(w - 1, t - 1), (w - 2, t - 1)]
        else:
            deps = [(i - 1, t - 1), (i, t - 1), (i + 1, t - 1)]
        for d in deps:
            if d not in needed_nodes:
                needed_nodes.add(d)
                queue.append(d)
    return sorted(needed_inputs), needed_nodes


def full_input_key_bits(
    inp: Tuple[int, int, int], w: int, h: int
) -> Dict[Port, int]:
    x0, ls, rs = inp
    vals: Dict[Port, int] = {}
    for i in range(w):
        vals[("I", i)] = bit(x0, i)
    for t in range(h):
        vals[("L", t)] = bit(ls, t)
        vals[("R", t)] = bit(rs, t)
    return vals


def semantic_essential_inputs(
    block: BlockTransducer, target_ports: Sequence[Port]
) -> List[Port]:
    """Input bits whose flip can change the chosen target outputs.

    Exact exhaustive test on all inputs of the finite block (small cases).
    """
    # Map full input bit assignment to target output tuple.
    table: Dict[int, Tuple[int, ...]] = {}
    for inp, out in block.relation.items():
        x0, ls, rs = inp
        vals_in = full_input_key_bits(inp, block.w, block.h)
        code = 0
        for j in range(block.w):
            code |= vals_in[("I", j)] << j
        for t in range(block.h):
            code |= vals_in[("L", t)] << (block.w + t)
            code |= vals_in[("R", t)] << (block.w + block.h + t)
        table[code] = _target_output_tuple(out, target_ports, block.w, block.h)
    nbits = block.w + 2 * block.h
    essential: Set[Port] = set()
    all_ports: List[Port] = [("I", i) for i in range(block.w)]
    all_ports += [("L", t) for t in range(block.h)]
    all_ports += [("R", t) for t in range(block.h)]
    for j in range(nbits):
        for code, target in table.items():
            toggled = code ^ (1 << j)
            if table.get(toggled) != target:
                essential.add(all_ports[j])
                break
    return sorted(essential)


def _target_output_tuple(
    out: Tuple[int, int, int],
    target_ports: Sequence[Port],
    w: int,
    h: int,
) -> Tuple[int, ...]:
    final, lt, rt = out
    res: List[int] = []
    for g, idx in target_ports:
        if g == "F":
            res.append(bit(final, idx))
        elif g == "LT":
            res.append(bit(lt, idx))
        elif g == "RT":
            res.append(bit(rt, idx))
        else:
            raise ValueError(g)
    return tuple(res)


def project_relation(
    block: BlockTransducer,
    target_ports: Sequence[Port],
    geometric_inputs: Sequence[Port],
) -> dict:
    """Project the exact relation onto retained input and target output ports."""
    retained = list(geometric_inputs)
    mapping: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
    functional = True
    raw_entries: List[Dict[Port, int]] = []
    for inp, out in block.relation.items():
        vals = entry_port_bits(inp, out, block.w, block.h)
        in_key = tuple(vals[p] for p in retained)
        out_key = tuple(vals[p] for p in target_ports)
        raw_entries.append(
            {p: vals[p] for p in list(retained) + list(target_ports)}
        )
        prev = mapping.get(in_key)
        if prev is None:
            mapping[in_key] = out_key
        elif prev != out_key:
            functional = False
    return {
        "retained_input_ports": retained,
        "target_output_ports": list(target_ports),
        "mapping": mapping,
        "functional": functional,
        "raw_entries": raw_entries,
    }


def crop_summary(
    block: BlockTransducer,
    target_ports: Sequence[Port],
    check_fraction: bool = True,
) -> dict:
    geo_inputs, _ = geometric_cone_inputs(block.w, block.h, target_ports)
    semantic = semantic_essential_inputs(block, target_ports)
    proj = project_relation(block, target_ports, geo_inputs)
    retained = proj["retained_input_ports"]
    targets = proj["target_output_ports"]
    # Tensor flattening retained inputs vs target outputs (Boolean support).
    n_in = len(retained)
    n_out = len(targets)
    mat = [[0] * (1 << n_out) for _ in range(1 << n_in)]
    for in_key, out_key in proj["mapping"].items():
        r = 0
        for k, v in enumerate(in_key):
            r |= v << k
        c = 0
        for k, v in enumerate(out_key):
            c |= v << k
        mat[r][c] = 1
    # Partition ranks of the cropped tensor under the same four-party
    # grouping, using the ports that survive the crop (Boolean support of the
    # projected relation; for a causal crop the omitted input bits are
    # causally irrelevant and multiplicities are uniform, so this rank equals
    # the marginalised tensor flattening rank).
    from .rectangle import FOUR_PARTY_CUTS, PARTY_GROUPS, indicator_matrix

    available = list(retained) + list(targets)
    by_group: Dict[str, List[int]] = {}
    for g, idx in available:
        by_group.setdefault(g, []).append(idx)
    for g in by_group:
        by_group[g] = sorted(set(by_group[g]))

    def party_ports(party: str) -> List[Port]:
        out: List[Port] = []
        for g in PARTY_GROUPS[party]:
            out.extend((g, i) for i in by_group.get(g, []))
        return out

    cropped_cuts: Dict[str, dict] = {}
    for name, side in FOUR_PARTY_CUTS.items():
        side_set = set(side)
        ports_a: List[Port] = []
        ports_b: List[Port] = []
        for p in PARTY_GROUPS:
            if p in side_set:
                ports_a.extend(party_ports(p))
            else:
                ports_b.extend(party_ports(p))
        cm = indicator_matrix(proj["raw_entries"], ports_a, ports_b)
        cropped_cuts[name] = {
            "matrix_shape": [len(cm), len(cm[0]) if cm else 0],
            "rational_rank": rational_rank(cm),
            "gf2_rank": gf2_rank(cm),
            "rank_mod_1000003": rank_mod_prime(cm, 1000003),
        }
    cropped_cuts["time_faces_together"] = cropped_cuts["left_wall+right_wall"]
    summary = {
        "target_ports": list(target_ports),
        "target_output_bits": n_out,
        "geometric_input_ports": list(geo_inputs),
        "geometric_input_bits": len(geo_inputs),
        "semantic_essential_input_ports": list(semantic),
        "semantic_essential_input_bits": len(semantic),
        "geometric_cone_covers_semantic": set(semantic).issubset(set(geo_inputs)),
        "retained_relation_size": len(proj["mapping"]),
        "functional": proj["functional"],
        "retained_input_vs_output_rational_rank": rational_rank(mat),
        "retained_input_vs_output_gf2_rank": gf2_rank(mat),
        "retained_input_vs_output_rank_mod_1000003": rank_mod_prime(mat, 1000003),
        "cropped_four_party_ranks": cropped_cuts,
    }
    if check_fraction and len(mat) * (len(mat[0]) if mat else 0) <= 4096:
        from .linalg import fraction_rank

        summary["retained_input_vs_output_fraction_rank"] = fraction_rank(mat)
    return summary


def standard_crop_targets(w: int, h: int) -> Dict[str, List[Port]]:
    """Output-port target sets used for light-cone crop comparisons."""
    return {
        "all_outputs": [("F", i) for i in range(w)]
        + [("LT", t) for t in range(h)]
        + [("RT", t) for t in range(h)],
        "final_interior": [("F", i) for i in range(w)],
        "left_trace": [("LT", t) for t in range(h)],
        "right_trace": [("RT", t) for t in range(h)],
        "both_traces": [("LT", t) for t in range(h)]
        + [("RT", t) for t in range(h)],
        "apex_centre": [("F", w // 2)],
    }
