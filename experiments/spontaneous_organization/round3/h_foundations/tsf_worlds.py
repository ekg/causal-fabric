"""World specifications for the Round 3 H4 TSF exact toy.

Every world is a finite partial-transformation frame (X, A, partial maps).
No global clock, lattice, metric or spatial geometry is assumed.  Event names
are strings; maps are tuples over integer states with -1 = undefined (disabled).
"""

from __future__ import annotations

from itertools import product


def _org_world(nsites=3, erase0=True):
    n = 1 << nsites

    def bits(s):
        return tuple((s >> (nsites - 1 - i)) & 1 for i in range(nsites))

    def pack(b):
        return sum(b[i] << (nsites - 1 - i) for i in range(nsites))

    def mk(fn):
        out = []
        for s in range(n):
            r = fn(s)
            out.append(-1 if r is None else r)
        return tuple(out)

    fmap = {}
    # growth: site i needs all earlier sites active and site i inactive
    for i in range(1, nsites):
        def f(s, i=i):
            b = list(bits(s))
            if all(b[j] == 1 for j in range(i)) and b[i] == 0:
                b[i] = 1
                return pack(b)
            return None
        fmap[f"grow{i}"] = mk(f)
    # decay: site i active -> inactive
    for i in range(1, nsites):
        def f(s, i=i):
            b = list(bits(s))
            if b[i] == 1:
                b[i] = 0
                return pack(b)
            return None
        fmap[f"decay{i}"] = mk(f)
    if erase0:
        def f(s):
            b = list(bits(s))
            if b[0] == 1:
                b[0] = 0
                return pack(b)
            return None
        fmap["erase0"] = mk(f)
    role_support = []
    for s in range(n):
        b = bits(s)
        role_support.append(frozenset(i for i in range(nsites) if b[i] == 1))
    return {
        "name": f"org{nsites}" + ("" if erase0 else "_safe"),
        "n": n,
        "fmap": fmap,
        "initial": 1 << (nsites - 1),
        "bits": bits,
        "pack": pack,
        "role_support": role_support,
        "nsites": nsites,
    }


def build_worlds():
    worlds = {}

    # ---- calibration / control worlds ------------------------------------
    worlds["sing"] = {
        "name": "sing", "n": 1, "fmap": {"stay": (0,)}, "initial": 0,
        "obs": (0,),
        "description": "single-state static control; maximal trivial persistence",
    }
    worlds["crystal"] = {
        "name": "crystal", "n": 2, "fmap": {"settle": (0, 0)}, "initial": 0,
        "obs": (0, 1),
        "description": "static absorbing crystal 0; settle merges 1 into 0",
    }
    worlds["osc"] = {
        "name": "osc", "n": 2, "fmap": {"tog": (1, 0)}, "initial": 0,
        "obs": (0, 1),
        "description": "2-state periodic oscillator (group C2)",
    }
    worlds["noise"] = {
        "name": "noise", "n": 3,
        "fmap": {"reset0": (0, 0, 0), "reset1": (1, 1, 1), "reset2": (2, 2, 2)},
        "initial": 0,
        "obs": (0, 1, 2),
        "description": "three total reset events; every nonempty word is constant",
    }
    worlds["c3"] = {
        "name": "c3", "n": 3, "fmap": {"r": (1, 2, 0)}, "initial": 0,
        "obs": (0, 1, 2),
        "description": "3-cycle group C3, single generator presentation",
    }
    worlds["c3_red"] = {
        "name": "c3_red", "n": 3,
        "fmap": {"r": (1, 2, 0), "s": (2, 0, 1)}, "initial": 0,
        "obs": (0, 1, 2),
        "description": "same C3 transformation set, redundant generator s=r^2",
    }
    worlds["inc"] = {
        "name": "inc", "n": 3, "fmap": {"inc": (1, 1, 2)}, "initial": 0,
        "obs": (0, 1, 2),
        "description": "idempotent rank-2 increasing map; aperiodic non-synchronizing",
    }
    full = {}
    for a, b, c in product(range(3), repeat=3):
        full[f"map{a}{b}{c}"] = (a, b, c)
    worlds["full_T3"] = {
        "name": "full_T3", "n": 3, "fmap": full, "initial": 0,
        "obs": (0, 1, 2),
        "description": "full transformation monoid T_3 (27 total maps as events)",
    }

    # ---- organizational local-event worlds -------------------------------
    for ns, er, key in [(3, True, "org3"), (3, False, "org3_safe"), (4, True, "org4")]:
        w = _org_world(ns, erase0=er)
        w["name"] = key
        w["description"] = (
            f"{ns}-site binary local-event scaffold world"
            + (" with erase0 trap channel" if er else " without erase0 (seed protected)")
        )
        worlds[key] = w

    # ---- observer/realization worlds -------------------------------------
    worlds["obs_direct"] = {
        "name": "obs_direct", "n": 2, "fmap": {"a": (1, 1)}, "initial": 0,
        "obs": (0, 1), "accept": {1},
        "description": "direct realization: obs 0 --a--> 1 (accept)",
    }
    worlds["obs_hidden"] = {
        "name": "obs_hidden", "n": 3, "fmap": {"a": (1, 2, 2)}, "initial": 0,
        "obs": (0, 1, 1), "accept": {1, 2},
        "description": "hidden relay: 0 --a--> h(obs 1) --a--> 1(obs 1); same observed traces",
    }
    worlds["hide_c2"] = {
        "name": "hide_c2", "n": 4,
        "fmap": {"on": (2, 3, 2, 3), "flip": (1, 0, 3, 2)}, "initial": 0,
        "obs": (0, 0, 1, 1), "accept": {2, 3},
        "description": "visible latch 'on' plus unobserved C2 toggle 'flip'",
    }
    return worlds
