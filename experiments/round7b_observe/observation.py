"""Clock-free sensor channels, observation restriction and event query complexity.

All sensor access is a ``READ(i) -> VALUE(i,v)`` event pair; no layer index
is supplied to a policy.  Three distinct resources are kept separate:

* **fixed sensor channels**: subset ``S`` of cell channels allowed for READ
  events (a channel is charged once, regardless of how often it is read);
* **query events**: worst-case number of READ events used by an adaptive event
  decision policy (event count, no wall-clock duration);
* **timed/free-clock schedules**: per-epoch sensor masks or per-epoch
  spacetime observation points that may vary with a free layer index; these
  are baselines, not the clock-free model.

Observation restriction is a time-invariant filter on interface output events
(endpoint events visible / hidden / coarsened; allowed READ channels; optional
per-epoch READ quota counted in events).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Dict, List, Optional, Sequence, Tuple

from .core import (
    ObservationRestriction,
    Trajectory,
    project_cells,
    trajectory_labels,
)

INF = 10 ** 9


# ---------------------------------------------------------------------------
# Observation signatures and exact sensor-channel search
# ---------------------------------------------------------------------------


def epoch_observation(
    traj: Trajectory, t: int, mask: int, restriction: ObservationRestriction
) -> Tuple:
    parts: List[Tuple] = []
    e_label = restriction.end_label(traj.endpoints[t])
    if e_label is not None:
        parts.append(("E", e_label))
    if mask:
        parts.append(("S", int(mask), project_cells(traj.states[t], mask)))
    return tuple(parts)


def trajectory_signature(
    traj: Trajectory, h: int, masks: Sequence[int],
    restriction: ObservationRestriction,
) -> Tuple:
    if len(masks) != h + 1:
        raise ValueError("masks must have one entry per epoch 0..h")
    return tuple(epoch_observation(traj, t, masks[t], restriction) for t in range(h + 1))


def evaluate_signatures(
    trajectories: Sequence[Trajectory], signatures: Sequence[Tuple],
    labels: Sequence[int],
) -> dict:
    groups: Dict[Tuple, set] = {}
    for sig, lab in zip(signatures, labels):
        groups.setdefault(sig, set()).add(int(lab))
    valid = all(len(v) <= 1 for v in groups.values())
    ambiguous_pairs = 0
    for v in groups.values():
        n = len(v)
        ambiguous_pairs += n * (n - 1) // 2
    return {
        "valid": valid,
        "num_signatures": len(groups),
        "ambiguous_label_pairs": ambiguous_pairs,
    }


def _candidate_masks(w: int, restriction: ObservationRestriction) -> List[int]:
    if restriction.allowed_channels is None:
        allowed_mask = (1 << w) - 1
    else:
        allowed_mask = 0
        for c in restriction.allowed_channels:
            if not 0 <= c < w:
                raise ValueError(f"allowed channel {c} out of range 0..{w - 1}")
            allowed_mask |= 1 << c
    return [m for m in range(1 << w) if (m & ~allowed_mask) == 0]


def min_fixed_sensors(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    restriction: ObservationRestriction = ObservationRestriction(),
    labels: Optional[Sequence[int]] = None,
    task: str = "identify_initial",
) -> dict:
    """Exact minimum fixed sensor-channel count with unlimited reads per epoch.

    A fixed mask ``S`` is observed at every epoch 0..h (plus visible END events
    per the restriction).  The per-epoch READ quota is an adaptive-query
    resource and is intentionally ignored here (requires ``None``).
    """
    if restriction.read_quota_per_epoch is not None:
        raise ValueError("fixed sensor channels assume unrestricted reads per epoch")
    if labels is None:
        labels = trajectory_labels(trajectories, task)
    labels = tuple(int(v) for v in labels)
    masks = _candidate_masks(w, restriction)
    evaluations = {}
    for mask in masks:
        masks_seq = (mask,) * (h + 1)
        sigs = [trajectory_signature(tr, h, masks_seq, restriction) for tr in trajectories]
        ev = evaluate_signatures(trajectories, sigs, labels)
        ev["mask"] = mask
        ev["sensor_count"] = mask.bit_count()
        evaluations[mask] = ev
    min_cost = None
    optimal_masks: List[int] = []
    for cost in range(w + 1):
        opts = [m for m in masks if m.bit_count() == cost and evaluations[m]["valid"]]
        if opts:
            min_cost = cost
            optimal_masks = sorted(opts)
            break
    return {
        "possible": min_cost is not None,
        "min_sensor_count": min_cost,
        "optimal_masks": optimal_masks,
        "optimal_sets": [[i for i in range(w) if (m >> i) & 1] for m in optimal_masks],
        "masks_evaluated": len(masks),
        "evaluations": {str(k): v for k, v in evaluations.items()},
        "trajectory_count": len(trajectories),
        "horizon_ticks": h,
    }


def timed_sensor_schedule_search(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    restriction: ObservationRestriction = ObservationRestriction(),
    labels: Optional[Sequence[int]] = None,
    task: str = "identify_initial",
) -> dict:
    """Exact search over per-epoch sensor masks ``m_0..m_h`` (free clock).

    Reports: (i) minimum max simultaneous read ports ``max_t |m_t|`` over
    schedules; (ii) minimum union of channels over schedules (equals the fixed
    channel minimum); (iii) per-port and per-epoch schedule witnesses.
    """
    if restriction.read_quota_per_epoch is not None:
        raise ValueError("timed schedule search assumes unrestricted reads per epoch")
    if labels is None:
        labels = trajectory_labels(trajectories, task)
    labels = tuple(int(v) for v in labels)
    masks = _candidate_masks(w, restriction)
    total = len(masks) ** (h + 1)
    valid_schedules = 0
    best_max_ports = None
    best_max_ports_schedule = None
    best_max_ports_union = None
    best_union = None
    best_union_schedule = None
    best_union_max_ports = None
    best_lex = None
    for schedule in product(masks, repeat=h + 1):
        sigs = [trajectory_signature(tr, h, schedule, restriction) for tr in trajectories]
        if not evaluate_signatures(trajectories, sigs, labels)["valid"]:
            continue
        valid_schedules += 1
        max_ports = max(m.bit_count() for m in schedule)
        union_mask = 0
        for m in schedule:
            union_mask |= m
        union_count = union_mask.bit_count()
        if best_max_ports is None or (max_ports, union_count, schedule) < (best_max_ports, best_max_ports_union, best_max_ports_schedule):
            best_max_ports = max_ports
            best_max_ports_union = union_count
            best_max_ports_schedule = schedule
        if best_union is None or (union_count, max_ports, schedule) < (best_union, best_union_max_ports, best_union_schedule):
            best_union = union_count
            best_union_max_ports = max_ports
            best_union_schedule = schedule
    return {
        "possible": valid_schedules > 0,
        "schedules_screened": total,
        "valid_schedules": valid_schedules,
        "min_max_ports": best_max_ports,
        "min_max_ports_schedule": list(best_max_ports_schedule) if best_max_ports_schedule else None,
        "min_max_ports_schedule_union": best_max_ports_union,
        "min_union_channels": best_union,
        "min_union_schedule": list(best_union_schedule) if best_union_schedule else None,
        "min_union_schedule_max_ports": best_union_max_ports,
        "trajectory_count": len(trajectories),
        "horizon_ticks": h,
    }


def min_individual_observations(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    restriction: ObservationRestriction = ObservationRestriction(),
    labels: Optional[Sequence[int]] = None,
    task: str = "identify_initial",
) -> dict:
    """Minimum nonadaptive spacetime point observations (timed/free-clock baseline).

    An observation point is ``(epoch t, cell i)``; choosing a set of points
    observes those cell bits at those epochs.  Visible END events are automatic
    in the same way as in the clock-free model.  Points are not constrained by
    per-epoch read quotas.
    """
    if labels is None:
        labels = trajectory_labels(trajectories, task)
    labels = tuple(int(v) for v in labels)
    allowed = (
        tuple(range(w))
        if restriction.allowed_channels is None
        else tuple(sorted(set(int(c) for c in restriction.allowed_channels)))
    )
    points = [(t, c) for t in range(h + 1) for c in allowed]
    n = len(points)
    end_visible = restriction.visible_end
    # Precompute automatic END label part (same for every observation subset).
    auto_end = []
    for tr in trajectories:
        if end_visible:
            auto_end.append(tuple(restriction.end_map[tr.endpoints[t]] for t in range(h + 1)))
        else:
            auto_end.append(())
    for k in range(0, n + 1):
        optimal: List[List[Tuple[int, int]]] = []
        subsets_checked = 0
        for subset in combinations(points, k):
            subsets_checked += 1
            sigs = []
            for idx, tr in enumerate(trajectories):
                bits = tuple((tr.states[t] >> c) & 1 for (t, c) in subset)
                sigs.append((auto_end[idx], bits))
            if evaluate_signatures(trajectories, sigs, labels)["valid"]:
                optimal.append(list(subset))
        if optimal:
            return {
                "possible": True,
                "min_individual_observations": k,
                "optimal_point_sets": [[list(p) for p in opt] for opt in optimal],
                "optimal_count": len(optimal),
                "subsets_checked_at_min": subsets_checked,
                "trajectory_count": len(trajectories),
                "horizon_ticks": h,
            }
    return {
        "possible": False,
        "min_individual_observations": None,
        "optimal_point_sets": [],
        "optimal_count": 0,
        "subsets_checked_at_min": 0,
        "trajectory_count": len(trajectories),
        "horizon_ticks": h,
    }


# ---------------------------------------------------------------------------
# Adaptive event-query complexity (decision tree over the event order)
# ---------------------------------------------------------------------------


@dataclass
class QuerySolverResult:
    possible: bool
    min_queries: Optional[int]
    states_explored: int
    root_action: Optional[str]
    policy: Optional[dict] = None
    policy_node_count: Optional[int] = None
    policy_leaf_count: Optional[int] = None
    max_queries_verified: Optional[int] = None
    verified_trajectories: Optional[int] = None
    verification_mismatches: Optional[int] = None


def _label_set_size(belief: int, label_partitions: Sequence[int]) -> int:
    count = 0
    for lm in label_partitions:
        if belief & lm:
            count += 1
            if count > 1:
                return count
    return count


def _label_of_belief(belief: int, label_partitions: Sequence[int], labels_sorted: Sequence[int]) -> int:
    for lab, lm in zip(labels_sorted, label_partitions):
        if belief & lm:
            return lab
    raise ValueError("empty belief")


def solve_min_queries_adaptive(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    restriction: ObservationRestriction = ObservationRestriction(),
    labels: Optional[Sequence[int]] = None,
    task: str = "identify_initial",
    want_policy: bool = False,
) -> QuerySolverResult:
    """Exact minimax worst-case READ-event count for adaptive identification.

    A policy sees the ordered output event trace (filtered by ``restriction``)
    and at each epoch may issue READ events on allowed channels or advance to
    the next event boundary (READY/TICK).  Boundary inputs are environment
    events; the trajectory pool contains every allowed boundary word (or every
    coupled ring initial state), so the minimax recursion is over all
    configurations.  Query cost counts READ events only; READY/TICK/END
    events are event-count/horizon accounting, reported separately.
    """
    if labels is None:
        labels = trajectory_labels(trajectories, task)
    labels = tuple(int(v) for v in labels)
    n_tr = len(trajectories)
    if n_tr == 0:
        raise ValueError("empty trajectory pool")
    all_mask = (1 << n_tr) - 1

    distinct_labels = sorted(set(labels))
    label_partitions: List[int] = []
    for lab in distinct_labels:
        m = 0
        for idx, v in enumerate(labels):
            if v == lab:
                m |= 1 << idx
        label_partitions.append(m)

    allowed_cells = (
        tuple(range(w))
        if restriction.allowed_channels is None
        else tuple(sorted(set(int(c) for c in restriction.allowed_channels)))
    )
    quota = restriction.read_quota_per_epoch

    # Bit masks of trajectories with state bit 1 at (epoch, cell).
    ones_masks: List[List[int]] = []
    for t in range(h + 1):
        row = []
        for c in range(w):
            m = 0
            for idx, tr in enumerate(trajectories):
                if (tr.states[t] >> c) & 1:
                    m |= 1 << idx
            row.append(m)
        ones_masks.append(row)

    # Partitions of the trajectory pool by observed END label at each epoch.
    end_masks: List[Optional[List[int]]] = []
    for t in range(h + 1):
        if not restriction.visible_end:
            end_masks.append(None)
            continue
        groups: Dict[int, int] = {}
        for idx, tr in enumerate(trajectories):
            lab = restriction.end_map[tr.endpoints[t]]
            groups[lab] = groups.get(lab, 0) | (1 << idx)
        end_masks.append([groups[k] for k in sorted(groups)])

    def groups_at(belief: int, t: int) -> List[Tuple[int, int]]:
        """(observed_label, subset_mask) groups after observing END at epoch t."""
        if not restriction.visible_end:
            return [(-1, belief)]
        out = []
        for g in end_masks[t] or []:
            sub = belief & g
            if sub:
                lab = restriction.end_map[trajectories[(g & -g).bit_length() - 1].endpoints[t]]
                out.append((lab, sub))
        return out

    memo_cost: Dict[Tuple[int, int, int], Tuple[int, Optional[Tuple]]] = {}
    states_explored = 0

    def solve(t: int, belief: int, used: int) -> Tuple[int, Optional[Tuple]]:
        nonlocal states_explored
        key = (t, belief, used)
        if key in memo_cost:
            return memo_cost[key]
        states_explored += 1
        if _label_set_size(belief, label_partitions) <= 1:
            memo_cost[key] = (0, ("accept",))
            return memo_cost[key]
        best_cost = INF
        best_action: Optional[Tuple] = None
        best_rank = 10 ** 9

        # PROCEED to the next epoch (rank 0 ties preferred).
        if t < h:
            groups = groups_at(belief, t + 1)
            worst = 0
            ok = True
            for _, sub in groups:
                c, _ = solve(t + 1, sub, 0)
                if c >= INF:
                    ok = False
                    break
                if c > worst:
                    worst = c
            if ok and (worst < best_cost or (worst == best_cost and 0 < best_rank)):
                best_cost = worst
                best_action = ("proceed",)
                best_rank = 0

        # READ events on allowed channels.
        for cell in allowed_cells:
            if quota is not None and used >= quota:
                break
            ones = belief & ones_masks[t][cell]
            zeros = belief & ~ones_masks[t][cell]
            if ones == 0 or zeros == 0:
                continue
            c1, _ = solve(t, ones, used + 1)
            if c1 >= INF:
                continue
            c0, _ = solve(t, zeros, used + 1)
            if c0 >= INF:
                continue
            cost = 1 + max(c0, c1)
            rank = 1 + cell
            if cost < best_cost or (cost == best_cost and rank < best_rank):
                best_cost = cost
                best_action = ("read", cell)
                best_rank = rank

        if best_action is None:
            memo_cost[key] = (INF, None)
        else:
            memo_cost[key] = (best_cost, best_action)
        return memo_cost[key]

    # Initial epoch: observe the initial END event if visible.
    if restriction.visible_end:
        root_groups = groups_at(all_mask, 0)
        costs = []
        possible = True
        for _, sub in root_groups:
            c, _ = solve(0, sub, 0)
            if c >= INF:
                possible = False
                break
            costs.append(c)
        min_queries = max(costs) if possible and costs else INF
    else:
        c, _ = solve(0, all_mask, 0)
        possible = c < INF
        min_queries = c if possible else INF

    def build_tree(t: int, belief: int, used: int) -> dict:
        c, action = solve(t, belief, used)
        if c >= INF or action is None:
            raise RuntimeError("cannot build policy from infeasible state")
        if action[0] == "accept":
            lab = _label_of_belief(belief, label_partitions, distinct_labels)
            return {"type": "accept", "label": lab}
        if action[0] == "read":
            cell = action[1]
            ones = belief & ones_masks[t][cell]
            zeros = belief & ~ones_masks[t][cell]
            return {
                "type": "read",
                "cell": cell,
                "outcomes": {
                    "0": build_tree(t, zeros, used + 1),
                    "1": build_tree(t, ones, used + 1),
                },
            }
        # proceed
        groups = groups_at(belief, t + 1)
        if restriction.visible_end:
            outcomes = {str(lab): build_tree(t + 1, sub, 0) for lab, sub in groups}
        else:
            outcomes = {"-": build_tree(t + 1, belief, 0)}
        return {"type": "proceed", "next_epoch": t + 1, "outcomes": outcomes}

    policy = None
    node_count = None
    leaf_count = None
    if want_policy and possible:
        if restriction.visible_end:
            root_groups = groups_at(all_mask, 0)
            policy = {
                "type": "end",
                "epoch": 0,
                "outcomes": {str(lab): build_tree(0, sub, 0) for lab, sub in root_groups},
            }
        else:
            policy = build_tree(0, all_mask, 0)
        memo_nodes: Dict[int, Tuple[int, int]] = {}

        def count_nodes(node: dict) -> Tuple[int, int]:
            key = id(node)
            if key in memo_nodes:
                return memo_nodes[key]
            if node["type"] == "accept":
                memo_nodes[key] = (1, 1)
                return memo_nodes[key]
            nodes = 1
            leaves = 0
            for child in node["outcomes"].values():
                cn, cl = count_nodes(child)
                nodes += cn
                leaves += cl
            memo_nodes[key] = (nodes, leaves)
            return memo_nodes[key]

        node_count, leaf_count = count_nodes(policy)

    if not possible:
        root_action = None
    elif restriction.visible_end:
        root_action = "end"
    else:
        root_action = memo_cost[(0, all_mask, 0)][1][0]
    result = QuerySolverResult(
        possible=possible,
        min_queries=min_queries if possible else None,
        states_explored=states_explored,
        root_action=root_action,
        policy=policy,
        policy_node_count=node_count,
        policy_leaf_count=leaf_count,
    )
    if want_policy and policy is not None:
        verified, mismatches, max_q = verify_query_policy(
            policy, trajectories, w, h, restriction, labels
        )
        result.verified_trajectories = verified
        result.verification_mismatches = mismatches
        result.max_queries_verified = max_q
    return result


def verify_query_policy(
    policy: dict,
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    restriction: ObservationRestriction,
    labels: Sequence[int],
) -> Tuple[int, int, int]:
    """Exhaustively replay a query policy on every trajectory configuration.

    Returns ``(verified_count, mismatches, max_reads)``.  A mismatch includes an
    accept of the wrong label, a missing outcome branch, or a read on a
    disallowed channel.  Also checks that no READ exceeds the per-epoch quota.
    """
    verified = 0
    mismatches = 0
    max_reads = 0
    for idx, tr in enumerate(trajectories):
        epoch = 0
        reads = 0
        reads_this_epoch = 0
        node = policy
        ok = True
        while True:
            kind = node["type"]
            if kind == "accept":
                if int(node["label"]) != int(labels[idx]):
                    ok = False
                break
            if kind == "end":
                if epoch != int(node.get("epoch", epoch)):
                    ok = False
                    break
                lab = restriction.end_label(tr.endpoints[epoch])
                key = str(lab) if lab is not None else "-"
                if key not in node["outcomes"]:
                    ok = False
                    break
                node = node["outcomes"][key]
                continue
            if kind == "read":
                cell = int(node["cell"])
                if not restriction.allows_channel(cell, w):
                    ok = False
                    break
                if restriction.read_quota_per_epoch is not None:
                    if reads_this_epoch >= restriction.read_quota_per_epoch:
                        ok = False
                        break
                reads += 1
                reads_this_epoch += 1
                bit = (tr.states[epoch] >> cell) & 1
                key = str(bit)
                if key not in node["outcomes"]:
                    ok = False
                    break
                node = node["outcomes"][key]
                continue
            if kind == "proceed":
                next_epoch = int(node["next_epoch"])
                if next_epoch != epoch + 1 or next_epoch > h:
                    ok = False
                    break
                epoch = next_epoch
                reads_this_epoch = 0
                lab = restriction.end_label(tr.endpoints[epoch])
                key = str(lab) if lab is not None else "-"
                if key not in node["outcomes"]:
                    ok = False
                    break
                node = node["outcomes"][key]
                continue
            raise ValueError(f"unknown policy node type {kind!r}")
        if ok:
            verified += 1
        else:
            mismatches += 1
        if reads > max_reads:
            max_reads = reads
    return verified, mismatches, max_reads
