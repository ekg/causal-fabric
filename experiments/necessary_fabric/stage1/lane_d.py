"""Lane D: common fabric and dynamical geometry response.

Controlled comparison:
- a geometric directed ring/local grid fabric with a persistent internal shortcut
  pointer that can be installed/removed;
- a non-geometric low-diameter hub-and-spoke (star) fabric with a persistent
  internal leaf-to-leaf direct link.

We measure exact operational distances (minimum local-event propagation cost)
before and after persistent structure changes, and separate a fixed external
observer's supplied-geometry view from the evolving organization-relative
causal geometry.  No metric, dimension or physical curvature is assumed.
"""
from __future__ import annotations
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

from core import (
    Event, World, apply_action, interface_bisimulation, reachable_states,
    shortest_event_paths, AdaptiveNetworkSpec, adaptive_network_profile,
)


def _set1_from_source(src: int):
    return lambda reads, old: 1 if reads[0] == 1 else None


def ring_fabric(n: int = 8, shortcut_to: int = 4, shortcut_initial: bool = False) -> World:
    """Directed ring signal fabric on sites 0..n-1 plus persistent flag site n.

    ``prop_i`` moves a signal clockwise one step.  ``short_forward`` moves a signal
    from site 0 to ``shortcut_to`` when the persistent flag (site n) is 1.
    ``install_shortcut`` / ``remove_shortcut`` change only the persistent pointer
    flag: an internal adaptive structural modification, not a new global clock.
    """
    events: Dict[str, Event] = {}
    for i in range(n):
        j = (i + 1) % n
        events[f"prop_{i}"] = Event(f"prop_{i}", (i, j), j, _set1_from_source(i))
    events["install_shortcut"] = Event("install_shortcut", (n,), n, lambda reads, old: 1)
    events["remove_shortcut"] = Event("remove_shortcut", (n,), n, lambda reads, old: 0)
    events["short_forward"] = Event(
        "short_forward", (0, n, shortcut_to), shortcut_to,
        lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None,
    )
    initial = [0] * (n + 1)
    initial[0] = 1
    initial[n] = 1 if shortcut_initial else 0
    return World(
        n=n + 1, initial=tuple(initial), events=events,
        site_names=tuple(f"s{i}" for i in range(n)) + ("shortcut_flag",),
        description=f"directed geometric ring signals n={n} with persistent shortcut 0->{shortcut_to} (shortcut_initial={shortcut_initial}; one flag site {n})",
    )


def star_fabric(n: int = 8, shortcut_link: Tuple[int, int] = (1, 2), shortcut_initial: bool = False) -> World:
    """Hub-and-spoke low-diameter signal fabric on sites 0..n-1 plus flag site n."""
    events: Dict[str, Event] = {}
    for i in range(1, n):
        events[f"down_{i}"] = Event(f"down_{i}", (0, i), i, _set1_from_source(0))
        events[f"up_{i}"] = Event(f"up_{i}", (i, 0), 0, _set1_from_source(i))
    events["install_shortcut"] = Event("install_shortcut", (n,), n, lambda reads, old: 1)
    events["remove_shortcut"] = Event("remove_shortcut", (n,), n, lambda reads, old: 0)
    a, b = shortcut_link
    events["short_forward"] = Event(
        "short_forward", (a, n, b), b,
        lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None,
    )
    initial = [0] * (n + 1)
    initial[0] = 1
    initial[n] = 1 if shortcut_initial else 0
    return World(
        n=n + 1, initial=tuple(initial), events=events,
        site_names=tuple(f"s{i}" for i in range(n)) + ("shortcut_flag",),
        description=f"star low-diameter fabric signals n={n} with persistent shortcut {a}->{b} (shortcut_initial={shortcut_initial}; one flag site {n})",
    )


def propagation_actions(world: World) -> Tuple[str, ...]:
    """Actions that transmit signals while holding the persistent structure fixed."""
    return tuple(sorted(a for a in world.events if a.startswith("prop_") or a in ("down_",) or a.startswith("down_") or a.startswith("up_") or a == "short_forward"))


def _state_with_flag(world: World, n_sites: int, flag: int, source: int) -> Tuple[int, ...]:
    st = [0] * world.n
    st[source] = 1
    st[n_sites] = flag
    return tuple(st)


def exact_geometry_matrix(
    world: World,
    n_sites: int,
    flag: int,
    propagation: Sequence[str],
    source: int,
) -> List[Optional[int]]:
    """Minimum local-event count from singleton source to each target site."""
    init = _state_with_flag(world, n_sites, flag, source)
    paths = shortest_event_paths(world, init, actions=tuple(propagation))
    out: List[Optional[int]] = []
    for tgt in range(n_sites):
        best = None
        for st, (word, _cost) in paths.items():
            if st[tgt] == 1:
                if best is None or len(word) < best:
                    best = len(word)
        out.append(best)
    return out


def matrix_metrics(matrices: List[List[Optional[int]]], n: int) -> Dict[str, Any]:
    vals = [matrices[i][j] for i in range(n) for j in range(n) if i != j and matrices[i][j] is not None]
    finite_frac = Fraction(len(vals), n * (n - 1)) if n > 1 else Fraction(0)
    distinct = sorted(set(int(v) for v in vals if v is not None and v > 0))
    return {
        "diameter": max(vals) if vals else None,
        "sum_ordered_distances": sum(int(v) for v in vals),
        "finite_pair_fraction": str(finite_frac),
        "distinct_positive_distances": distinct,
    }


def _all_pair_matrix(world: World, n_sites: int, flag: int, propagation: Sequence[str]) -> List[List[Optional[int]]]:
    mat = []
    for s in range(n_sites):
        mat.append(exact_geometry_matrix(world, n_sites, flag, propagation, s))
    return mat



def adaptive_topology_world():
    """Genuine adaptive causal network: topology registers gate directed links.

    Four signal sites 0..3 and four topology-register sites 4..7.  Registers
    4,5,6 initially enable chain links 0->1,1->2,2->3; register 7 initially
    disables shortcut 0->2.  Local events write register 7 to install/remove
    the shortcut, and propagation events read their link register before
    writing a target signal site.  The active causal graph is therefore a
    function of evolving local state, not a fixed supplied graph.
    """
    initial = (1, 0, 0, 0, 1, 1, 1, 0)
    events = {
        "prop01": Event("prop01", (0, 4, 1), 1, lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None),
        "prop12": Event("prop12", (1, 5, 2), 2, lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None),
        "prop23": Event("prop23", (2, 6, 3), 3, lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None),
        "prop02": Event("prop02", (0, 7, 2), 2, lambda reads, old: 1 if (reads[0] == 1 and reads[1] == 1) else None),
        "install02": Event("install02", (7,), 7, lambda reads, old: 1),
        "remove02": Event("remove02", (7,), 7, lambda reads, old: 0),
        "noop": Event("noop", (), 0, lambda reads, old: old),
    }
    world = World(
        n=8, initial=initial, events=events,
        site_names=("s0", "s1", "s2", "s3", "reg01", "reg12", "reg23", "reg02"),
        description="adaptive causal network: topology registers gate chain and shortcut links",
    )
    spec = AdaptiveNetworkSpec(
        signal_sites=(0, 1, 2, 3),
        link_registers={(0, 1): 4, (1, 2): 5, (2, 3): 6, (0, 2): 7},
    )
    return world, spec


def _signal_distances_from_state(world: World, state, n_sites: int, actions: Sequence[str]) -> Dict[str, Any]:
    paths = shortest_event_paths(world, state, actions=tuple(actions))
    dists = []
    words = []
    for tgt in range(n_sites):
        best = None
        for st, (word, _cost) in paths.items():
            if st[tgt] == 1:
                if best is None or (len(word), word) < best[0]:
                    best = ((len(word), word), word)
        dists.append(None if best is None else len(best[1]))
        words.append(None if best is None else list(best[1]))
    return {"distances_from_site0": dists, "witness_words": words}

def build_lane() -> Dict[str, Any]:
    n_ring = 8
    n_star = 8
    ring = ring_fabric(n_ring, shortcut_to=4, shortcut_initial=False)
    ring_flag = ring_fabric(n_ring, shortcut_to=4, shortcut_initial=True)
    star = star_fabric(n_star, shortcut_link=(1, 2), shortcut_initial=False)
    star_flag = star_fabric(n_star, shortcut_link=(1, 2), shortcut_initial=True)
    ring_prop = propagation_actions(ring)
    star_prop = propagation_actions(star)
    # sanity: no structural actions in propagation sets
    assert "install_shortcut" not in ring_prop and "remove_shortcut" not in ring_prop
    assert "short_forward" in ring_prop and "short_forward" in star_prop

    ring_base_mat = _all_pair_matrix(ring, n_ring, 0, ring_prop)
    ring_short_mat = _all_pair_matrix(ring, n_ring, 1, ring_prop)
    ring_base = matrix_metrics(ring_base_mat, n_ring)
    ring_short = matrix_metrics(ring_short_mat, n_ring)
    ring_base_src0 = exact_geometry_matrix(ring, n_ring, 0, ring_prop, 0)
    ring_short_src0 = exact_geometry_matrix(ring, n_ring, 1, ring_prop, 0)
    assert ring_base_src0 == [0, 1, 2, 3, 4, 5, 6, 7], ring_base_src0
    assert ring_short_src0 == [0, 1, 2, 3, 1, 2, 3, 4], ring_short_src0
    assert ring_base["sum_ordered_distances"] == 224
    assert ring_short_src0[4] == 1 and ring_base_src0[4] == 4

    star_base_mat = _all_pair_matrix(star, n_star, 0, star_prop)
    star_short_mat = _all_pair_matrix(star, n_star, 1, star_prop)
    star_base = matrix_metrics(star_base_mat, n_star)
    star_short = matrix_metrics(star_short_mat, n_star)
    star_base_hub = exact_geometry_matrix(star, n_star, 0, star_prop, 0)
    star_short_hub = exact_geometry_matrix(star, n_star, 1, star_prop, 0)
    star_base_leaf1 = exact_geometry_matrix(star, n_star, 0, star_prop, 1)
    star_short_leaf1 = exact_geometry_matrix(star, n_star, 1, star_prop, 1)
    assert star_base_hub == [0] + [1] * 7, star_base_hub
    assert star_base_leaf1[1] == 0 and star_base_leaf1[0] == 1 and star_base_leaf1[2] == 2
    assert star_short_leaf1[2] == 1
    assert star_base["diameter"] == 2 and star_short["diameter"] == 2

    # Persistent structure install/remove exact state witnesses.
    ring_after_install = apply_action(ring, ring.initial, "install_shortcut")
    assert ring_after_install is not None and ring_after_install[n_ring] == 1
    assert ring_after_install[:n_ring] == ring.initial[:n_ring]
    ring_after_remove = apply_action(ring, ring_after_install, "remove_shortcut")
    assert ring_after_remove == ring.initial
    star_after_install = apply_action(star, star.initial, "install_shortcut")
    assert star_after_install is not None and star_after_install[n_star] == 1
    assert star_after_install[:n_star] == star.initial[:n_star]

    # Restricted external observer: reads only signal sites and can issue
    # propagation and structural actions but not the internal short_forward
    # event.  This is an explicitly restricted interface; keep it as a control.
    external_actions = tuple(a for a in ring.actions() if a not in ("short_forward",))
    ext_equiv = interface_bisimulation(
        ring, ring.initial, ring_flag, ring_flag.initial,
        read_sites=tuple(range(n_ring)), actions=external_actions,
    )
    assert ext_equiv.equivalent, ext_equiv
    # Full-interface observer: reads signal sites and may issue EVERY world
    # action including short_forward and install/remove.  This observer is not
    # artificially blind: baseline and shortcut states are separable by one
    # short_forward action.
    full_actions = tuple(sorted(ring.actions()))
    full_equiv = interface_bisimulation(
        ring, ring.initial, ring_flag, ring_flag.initial,
        read_sites=tuple(range(n_ring)), actions=full_actions,
    )
    assert not full_equiv.equivalent, "full-interface observer should separate baseline and shortcut"
    # Reading the flag site directly also separates them at the empty word.
    flag_equiv = interface_bisimulation(
        ring, ring.initial, ring_flag, ring_flag.initial,
        read_sites=tuple(range(n_ring + 1)), actions=full_actions,
    )
    assert not flag_equiv.equivalent
    # Adaptive causal network topology-register witness.
    adapt_world, adapt_spec = adaptive_topology_world()
    adapt_prop = ("prop01", "prop12", "prop23", "prop02")
    adapt_init_profile = adaptive_network_profile(adapt_spec, adapt_world, adapt_world.initial)
    adapt_installed = apply_action(adapt_world, adapt_world.initial, "install02")
    adapt_installed_profile = adaptive_network_profile(adapt_spec, adapt_world, adapt_installed)
    adapt_removed = apply_action(adapt_world, adapt_installed, "remove02")
    adapt_removed_profile = adaptive_network_profile(adapt_spec, adapt_world, adapt_removed)
    adapt_init_geo = _signal_distances_from_state(adapt_world, adapt_world.initial, 4, adapt_prop)
    adapt_installed_geo = _signal_distances_from_state(adapt_world, adapt_installed, 4, adapt_prop)
    adapt_removed_geo = _signal_distances_from_state(adapt_world, adapt_removed, 4, adapt_prop)
    assert adapt_init_geo["distances_from_site0"][3] == 3
    assert adapt_installed_geo["distances_from_site0"][3] == 2
    assert adapt_removed_geo["distances_from_site0"][3] == 3
    assert ring_short_src0[4] != ring_base_src0[4]

    # Exact external fixed baseline vs internal organization-relative geometry.
    external_fixed_0_4 = ring_base_src0[4]
    internal_after_shortcut_0_4 = ring_short_src0[4]
    star_external_fixed_1_2 = star_base_leaf1[2]
    star_internal_after_shortcut_1_2 = star_short_leaf1[2]

    # Compare equal-size source-set response: ring source0 sum decreases 12,
    # star leaf1 sum decreases 1; hub-source star response is 0.
    ring_src_sum_base = sum(d for d in ring_base_src0 if d is not None)
    ring_src_sum_short = sum(d for d in ring_short_src0 if d is not None)
    star_leaf_sum_base = sum(d for d in star_base_leaf1 if d is not None)
    star_leaf_sum_short = sum(d for d in star_short_leaf1 if d is not None)
    star_hub_sum_base = sum(d for d in star_base_hub if d is not None)
    star_hub_sum_short = sum(d for d in star_short_hub if d is not None)
    assert ring_src_sum_base - ring_src_sum_short == 12
    assert star_leaf_sum_base - star_leaf_sum_short == 1
    assert star_hub_sum_base - star_hub_sum_short == 0

    # Geometry response for removing the persistent structure restores baseline.
    restored_after_remove = exact_geometry_matrix(ring, n_ring, 0, ring_prop, 0)

    return {
        "lane": "D_common_fabric_dynamical_geometry",
        "worlds": {
            "ring": ring.description,
            "ring_shortcut": ring_flag.description,
            "star": star.description,
            "star_shortcut": star_flag.description,
        },
        "geometric_ring": {
            "signal_sites": n_ring,
            "world_n_sites": ring.n,
            "n": n_ring,
            "propagation_actions": list(ring_prop),
            "base_matrix": ring_base_mat,
            "shortcut_matrix": ring_short_mat,
            "base_metrics": ring_base,
            "shortcut_metrics": ring_short,
            "source0_base": ring_base_src0,
            "source0_shortcut": ring_short_src0,
            "source_sum_base": ring_src_sum_base,
            "source_sum_shortcut": ring_src_sum_short,
            "source_sum_delta": ring_src_sum_base - ring_src_sum_short,
            "pair_0_4_delta": external_fixed_0_4 - internal_after_shortcut_0_4,
            "persistent_install_preserves_signals": True,
            "remove_restores_base_source0": restored_after_remove == ring_base_src0,
        },
        "low_diameter_star": {
            "signal_sites": n_star,
            "world_n_sites": star.n,
            "n": n_star,
            "propagation_actions": list(star_prop),
            "base_matrix": star_base_mat,
            "shortcut_matrix": star_short_mat,
            "base_metrics": star_base,
            "shortcut_metrics": star_short,
            "hub_source_base": star_base_hub,
            "hub_source_shortcut": star_short_hub,
            "leaf1_source_base": star_base_leaf1,
            "leaf1_source_shortcut": star_short_leaf1,
            "hub_source_sum_delta": star_hub_sum_base - star_hub_sum_short,
            "leaf1_source_sum_delta": star_leaf_sum_base - star_leaf_sum_short,
            "pair_leaf1_leaf2_delta": star_external_fixed_1_2 - star_internal_after_shortcut_1_2,
            "diameter_base": star_base["diameter"],
            "diameter_shortcut": star_short["diameter"],
        },
        "geometry_response_finding": {
            "statement": (
                "For matched 8-signal-site fabrics (nine local sites including one persistent flag site) with one persistent internal shortcut, the geometric directed ring's "
                "source operational-distance sum falls by 12 (28->16; pair 0->4 4->1; all-pairs sum 224->"
                f"{ring_short['sum_ordered_distances']}), while the low-diameter star's hub source sum is unchanged "
                "(7->7) and its leaf-source sum changes only by 1 (13->12; pair 1->2 2->1); star diameter remains 2. "
                "A full-interface signal observer that may issue every action separates baseline from shortcut-installed "
                f"state with witness word {list(full_equiv.witness_word or ())}, while a restricted external interface "
                f"without short_forward is bisimilar (relation size {ext_equiv.relation_size}); a fixed supplied-topology "
                "geometry model reports 0->4 distance 4 whereas organization-relative internal geometry reports 1. "
                "Thus geometry inference is model/intervention-layer relative, not inherently unobservable."
            ),
            "ring_source_sum_delta": ring_src_sum_base - ring_src_sum_short,
            "ring_all_pairs_sum_delta": ring_base["sum_ordered_distances"] - ring_short["sum_ordered_distances"],
            "star_hub_source_sum_delta": star_hub_sum_base - star_hub_sum_short,
            "star_leaf_source_sum_delta": star_leaf_sum_base - star_leaf_sum_short,
            "external_fixed_0_4": external_fixed_0_4,
            "internal_shortcut_0_4": internal_after_shortcut_0_4,
            "external_fixed_1_2": star_external_fixed_1_2,
            "internal_shortcut_1_2": star_internal_after_shortcut_1_2,
            "restricted_external_observer_bisimulation_equivalent": ext_equiv.equivalent,
            "restricted_external_observer_relation_size": ext_equiv.relation_size,
            "full_interface_observer_bisimulation_equivalent": full_equiv.equivalent,
            "full_interface_observer_relation_size": full_equiv.relation_size,
            "full_interface_observer_witness_word": list(full_equiv.witness_word or ()),
            "flag_reading_observer_bisimulation_equivalent": flag_equiv.equivalent,
            "flag_reading_observer_witness_word": list(flag_equiv.witness_word or ()),
        },
        "layer_distinction": {
            "supplied_fixed_external_geometry": "baseline supplied propagation graph with shortcut_forward excluded from observer interface",
            "internal_organization_relative_geometry": "operational distances computed with the evolving persistent flag and internal propagation events",
            "same_supplied_graph_two_internal_values": {
                "ring_flag0": ring_base_src0,
                "ring_flag1": ring_short_src0,
            },
            "lesson": (
                "Geometry is relative to whether persistent internal structure and events are included in the causal "
                "realization; a fixed external observer with the supplied interface can miss the change while internal "
                "operational distances change exactly."
            ),
        },
        "adaptive_network": {
            "description": adapt_world.description,
            "link_registers": {f"{k[0]}->{k[1]}": v for k, v in adapt_spec.link_registers.items()},
            "initial_profile": adapt_init_profile,
            "installed_profile": adapt_installed_profile,
            "removed_profile": adapt_removed_profile,
            "initial_geometry": adapt_init_geo,
            "installed_geometry": adapt_installed_geo,
            "removed_geometry": adapt_removed_geo,
            "installed_equals_initial_after_remove": adapt_removed == adapt_world.initial,
            "lesson": (
                "Local topology-register events add/remove causal links in an adaptive network; the active edge set "
                "and exact operational distance 0->3 change 3 -> 2 -> 3 on install/remove, with no primitive global clock."
            ),
        },
        "scope_note": (
            "This is a finite network operational-distance experiment. It does not claim physical curvature, "
            "Lorentzian dimension, or that low diameter is spatial geometry; it isolates a controlled causal "
            "accessibility response difference across two explicitly declared fabrics."
        ),
    }
