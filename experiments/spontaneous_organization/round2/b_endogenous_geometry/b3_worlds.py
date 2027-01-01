"""Exact finite local-event worlds for the B3 four-layer geometry separation.

Every event reads declared local sites and writes exactly one site.  All site
alphabets are binary; event costs are exact positive integers.  No global
clock, lattice, metric or spatial embedding is used.  Supplied potential links
are declared over signal sites and are explicitly separate from active
register values, causal influence and observer traces.
"""
from __future__ import annotations

from typing import Dict, Tuple

from b3_core import Event, World


def frozen_actions(world: World) -> Tuple[str, ...]:
    """Raw events that do not write any topology-register site."""
    regs = set(world.link_registers.values())
    return tuple(sorted(name for name, ev in world.events.items() if ev.write not in regs))


# ---------------------------------------------------------------------------
# W1: register-controlled chain plus shortcut; expensive direct shortcut
# ---------------------------------------------------------------------------

def build_w1_register_shortcut() -> World:
    """Signals 0,1,2; register sites 3(r01),4(r12),5(r02).

    Supplied potential geometry: all three directed links (0->1,1->2,0->2).
    Realized active geometry: links whose register is 1.
    Propagation events copy the source value into the target when the register
    is 1 and are disabled otherwise.  Direct shortcut `prop02` costs 3 while
    each chain event costs 1, so hop-count and event-cost effective distances
    can disagree.
    """
    def copy_if_active(reads: Tuple[int, ...], old: int):
        reg, src = reads
        return src if reg == 1 else None

    def set1(reads: Tuple[int, ...], old: int):
        return 1

    def set0(reads: Tuple[int, ...], old: int):
        return 0

    events = {
        "link01_on": Event("link01_on", (), 3, set1, 1),
        "link01_off": Event("link01_off", (), 3, set0, 1),
        "link12_on": Event("link12_on", (), 4, set1, 1),
        "link12_off": Event("link12_off", (), 4, set0, 1),
        "link02_on": Event("link02_on", (), 5, set1, 1),
        "link02_off": Event("link02_off", (), 5, set0, 1),
        "prop01": Event("prop01", (3, 0), 1, copy_if_active, 1,
                        "if reg(0->1)=1 copy signal0 to signal1"),
        "prop12": Event("prop12", (4, 1), 2, copy_if_active, 1,
                        "if reg(1->2)=1 copy signal1 to signal2"),
        "prop02": Event("prop02", (5, 0), 2, copy_if_active, 3,
                        "expensive direct shortcut copy 0->2 if reg=1"),
        "pulse0": Event("pulse0", (), 0, set1, 1),
        "clear0": Event("clear0", (), 0, set0, 1),
        "clear1": Event("clear1", (), 1, set0, 1),
        "clear2": Event("clear2", (), 2, set0, 1),
    }
    links = ((0, 1), (1, 2), (0, 2))
    return World(
        name="W1_register_shortcut",
        n=6,
        initial=(0, 0, 0, 0, 0, 0),
        events=events,
        signal_sites=(0, 1, 2),
        potential_links=links,
        link_registers={(0, 1): 3, (1, 2): 4, (0, 2): 5},
        description="supplied 3-link register network with costly direct shortcut",
    )


def w1_state(regs: Tuple[int, int, int], signals: Tuple[int, int, int] = (0, 0, 0)):
    return (signals[0], signals[1], signals[2], regs[0], regs[1], regs[2])


W1_STATES = {
    "s_empty": w1_state((0, 0, 0)),
    "s_chain": w1_state((1, 1, 0)),
    "s_shortcut": w1_state((1, 1, 1)),
    "s_asym": w1_state((1, 0, 1)),
}


# ---------------------------------------------------------------------------
# W2: active link blocked by a nonrenewable gate resource
# ---------------------------------------------------------------------------

def build_w2_gated_link() -> World:
    """Signals 0,1; register site 2 for supplied link 0->1; gate site 3.

    `prop` copies 0->1 only if reg=1 AND gate=1.  `consume` sets gate=0 and no
    event ever restores gate=1.  Hence two states can share the same realized
    active geometry ({0->1}) while their effective causal accessibility differs
    (finite vs infinite).  If the link register is 0 but gate=1, a finite
    schedule can first install the link and then propagate, so effective
    accessibility can exceed currently active geometry.
    """
    def set1(reads, old):
        return 1

    def set0(reads, old):
        return 0

    def gated_copy(reads, old):
        reg, gate, src = reads
        if reg == 1 and gate == 1:
            return src
        return None

    events = {
        "link_on": Event("link_on", (), 2, set1, 1),
        "link_off": Event("link_off", (), 2, set0, 1),
        "consume": Event("consume", (), 3, set0, 1,
                         "irreversibly set gate resource to 0"),
        "prop": Event("prop", (2, 3, 0), 1, gated_copy, 1,
                      "copy 0->1 only if link reg=1 and gate=1"),
        "pulse0": Event("pulse0", (), 0, set1, 1),
        "clear0": Event("clear0", (), 0, set0, 1),
        "clear1": Event("clear1", (), 1, set0, 1),
    }
    return World(
        name="W2_gated_link",
        n=4,
        initial=(0, 0, 1, 1),
        events=events,
        signal_sites=(0, 1),
        potential_links=((0, 1),),
        link_registers={(0, 1): 2},
        description="supplied link whose propagation also needs a consumable gate",
    )


W2_STATES = {
    "s_open": (0, 0, 1, 1),       # signals 0,0; reg=1; gate=1
    "s_blocked": (0, 0, 1, 0),    # same active link, gate consumed
    "s_inactive": (0, 0, 0, 1),   # reg=0, gate=1; link installable
    "s_dead": (0, 0, 0, 0),       # reg=0, gate=0; no influence possible
}


# ---------------------------------------------------------------------------
# W3: joint (AND) mechanism; pairwise effective projection hides influence
# ---------------------------------------------------------------------------

def build_w3_joint_mechanism() -> World:
    """Signals 0,1,2; active registers 3 for (0->2), 4 for (1->2).

    The single event `merge` writes signal2 := signal0 AND signal1 when both
    registers are 1.  Neither singleton intervention set can change signal2;
    the inclusion-minimal influence set is {0,1}.  Pairwise influence projection
    therefore reports no causal access to 2, while the full effective causal
    hypergeometry has one hyperedge {0,1} -> 2.
    """
    def merge_and(reads, old):
        r0, r1, s0, s1 = reads
        if r0 == 1 and r1 == 1:
            return 1 if (s0 == 1 and s1 == 1) else 0
        return None

    events = {
        "merge": Event("merge", (3, 4, 0, 1), 2, merge_and, 1,
                       "signal2 := signal0 AND signal1 if both links active"),
    }
    return World(
        name="W3_joint_mechanism",
        n=5,
        initial=(0, 0, 0, 1, 1),
        events=events,
        signal_sites=(0, 1, 2),
        potential_links=((0, 2), (1, 2)),
        link_registers={(0, 2): 3, (1, 2): 4},
        description="joint AND hyperedge; pairwise influence is empty",
    )


W3_STATES = {"s_and": (0, 0, 0, 1, 1)}


# ---------------------------------------------------------------------------
# W4: direct vs hidden-relay realizations with identical observer interface
# ---------------------------------------------------------------------------

def build_w4_direct_relay() -> Dict[str, World]:
    """Direct and relay worlds on three sites with shared observer protocols.

    Observer protocols (read sites {0,2}, actions pulse, reset1, toggle):
    * pulse sets site0=1 and then makes site2=1;
    * reset1 clears site0 and sets site2=0;
    * toggle flips site2.
    Direct: pulse protocol = [d_set0, d_prop] (2 raw events; hidden site1
    untouched, remains 0).
    Relay: pulse protocol = [r_set0, r_copy01, r_copy12] (3 raw events;
    hidden buffer site1 becomes 1).  All observer traces on read sites {0,2}
    coincide for every finite word, while internal effective causal distance
    d_eff(0,2) is 1 in direct and 2 in relay.
    """
    def set1(reads, old):
        return 1

    def set0(reads, old):
        return 0

    def identity_copy(reads, old):
        return reads[0]

    def toggle(reads, old):
        return 1 - old

    direct = World(
        name="W4_direct",
        n=3,
        initial=(0, 0, 0),
        events={
            "d_set0": Event("d_set0", (), 0, set1, 1),
            "d_clear0": Event("d_clear0", (), 0, set0, 1),
            "d_prop": Event("d_prop", (0,), 2, identity_copy, 1),
            "d_reset": Event("d_reset", (), 2, set0, 1),
            "d_toggle": Event("d_toggle", (), 2, toggle, 1),
        },
        protocols={
            "pulse": ("d_set0", "d_prop"),
            "reset1": ("d_clear0", "d_reset"),
            "toggle": ("d_toggle",),
        },
        signal_sites=(0, 1, 2),
        potential_links=None,  # fallback event support -> {(0,2)}
        description="direct 1-event propagation realization",
    )
    relay = World(
        name="W4_relay",
        n=3,
        initial=(0, 0, 0),
        events={
            "r_set0": Event("r_set0", (), 0, set1, 1),
            "r_clear0": Event("r_clear0", (), 0, set0, 1),
            "r_copy01": Event("r_copy01", (0,), 1, identity_copy, 1),
            "r_copy12": Event("r_copy12", (1,), 2, identity_copy, 1),
            "r_reset": Event("r_reset", (), 2, set0, 1),
            "r_toggle": Event("r_toggle", (), 2, toggle, 1),
        },
        protocols={
            "pulse": ("r_set0", "r_copy01", "r_copy12"),
            "reset1": ("r_clear0", "r_copy01", "r_copy12"),
            "toggle": ("r_toggle",),
        },
        signal_sites=(0, 1, 2),
        potential_links=None,  # fallback event support -> {(0,1),(1,2)}
        description="2-step hidden-buffer relay realization",
    )
    return {"direct": direct, "relay": relay}


W4_OBSERVER_ACTIONS = ("pulse", "reset1", "toggle")
W4_READ_SITES = (0, 2)
W4_ENRICHED_READ_SITES = (0, 1, 2)


# ---------------------------------------------------------------------------
# W5: dead supplied potential link vs absent link
# ---------------------------------------------------------------------------

def build_w5_dead_potential() -> Dict[str, World]:
    """Two worlds with identical sites, initial state, and disabled action labels.

    W_dead declares potential link 0->1 with register site 3, but gate site 2
    is 0 and no event writes it; `activate_link` and `prop_dead` are always
    disabled.  W_nolink declares no potential link; the same observer action
    labels are disabled because the events are absent.  Every observer trace
    (reads {0,1,2,3}, actions pulse0,clear0,activate_link,prop_dead) coincides
    for all finite words, while G_sup differs: {(0,1)} vs empty.
    """
    def set1(reads, old):
        return 1

    def set0(reads, old):
        return 0

    def activate_if_gate(reads, old):
        gate = reads[0]
        return 1 if gate == 1 else None

    def prop_if_enabled(reads, old):
        reg, gate, src = reads
        if reg == 1 and gate == 1:
            return src
        return None

    dead = World(
        name="W5_dead_link",
        n=4,
        initial=(0, 0, 0, 0),
        events={
            "pulse0": Event("pulse0", (), 0, set1, 1),
            "clear0": Event("clear0", (), 0, set0, 1),
            "activate_link": Event("activate_link", (2,), 3, activate_if_gate, 1),
            "prop_dead": Event("prop_dead", (3, 2, 0), 1, prop_if_enabled, 1),
        },
        signal_sites=(0, 1),
        potential_links=((0, 1),),
        link_registers={(0, 1): 3},
        description="potential link declared but gate permanently 0",
    )
    nolink = World(
        name="W5_no_link",
        n=4,
        initial=(0, 0, 0, 0),
        events={
            "pulse0": Event("pulse0", (), 0, set1, 1),
            "clear0": Event("clear0", (), 0, set0, 1),
        },
        signal_sites=(0, 1),
        potential_links=(),
        link_registers={},
        description="no potential link, same sites/initial/visible actions",
    )
    return {"dead": dead, "nolink": nolink}


W5_OBSERVER_ACTIONS = ("pulse0", "clear0", "activate_link", "prop_dead")
W5_FULL_READ_SITES = (0, 1, 2, 3)
W5_SIGNAL_READ_SITES = (0, 1)
W5_STATE = (0, 0, 0, 0)


def build_all() -> Dict[str, World]:
    worlds: Dict[str, World] = {}
    worlds["W1_register_shortcut"] = build_w1_register_shortcut()
    worlds["W2_gated_link"] = build_w2_gated_link()
    worlds["W3_joint_mechanism"] = build_w3_joint_mechanism()
    worlds.update(build_w4_direct_relay())
    worlds.update(build_w5_dead_potential())
    return worlds
