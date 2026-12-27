"""Universe families, repertoires, and the observer's inference engine.

A *universe* is a dict:

    {"rule": r,        ECA table (radius 1) or radius-2 table (radius=2)
     "radius": 1|2,    declared local dependency radius
     "geom": "ring"|"line",
     "size": N or w,
     "x0": initial configuration (integer),
     "T": number of observed layers in the window,
     "m": tick multiple (update-organisation parameter): the source
          advances m ticks per observer layer, m >= 1,
     "bl","br": line boundary constants (declared universe constants)}

The synchronous tick and the ring/line geometry are *declared
specialisations of the source family* (the lab's generator).  Channels
declare independently which of the generator's labels survive to the
observer.

The observer's universe space V and the initial-condition repertoire R
are explicit parameters of every experiment: identifiability statements
are always quantified over (V, R, window T).
"""

from __future__ import annotations

import ca


def universe(rule, size, x0, T, *, geom="ring", m=1, radius=1, bl=0, br=0):
    return {
        "rule": rule,
        "radius": radius,
        "geom": geom,
        "size": size,
        "x0": x0,
        "T": T,
        "m": m,
        "bl": bl,
        "br": br,
    }


def history(u: dict) -> tuple:
    if u["geom"] == "ring":
        if u["radius"] == 1:
            return ca.history_ring(u["rule"], u["size"], u["x0"], u["T"])
        if u["radius"] == 2:
            layers = [u["x0"]]
            x = u["x0"]
            for _ in range(u["T"] - 1):
                x = ca.step_ring_r2(u["rule"], u["size"], x)
                layers.append(x)
            return tuple(layers)
        raise ValueError("radius must be 1 or 2")
    if u["geom"] == "line":
        return ca.history_line(u["rule"], u["size"], u["x0"], u["T"], u["bl"], u["br"])
    raise ValueError("geom must be ring or line")


def observed_history(u: dict) -> tuple:
    """Layers the observer samples: one per m source ticks (ring)."""
    if u["geom"] != "ring":
        raise ValueError("tick multiple only declared for ring universes")
    return ca.observed_layers_ring(u["rule"], u["size"], u["x0"], u["T"], u["m"])


def attributes(u: dict) -> dict:
    return {
        "rule": u["rule"],
        "geometry": u["geom"],
        "size": u["size"],
        "tick_mult": u["m"],
        "radius": u["radius"],
    }


def ring_space(N, T, rules=None, x0s=None, m=1, radius=1):
    rules = list(range(256)) if rules is None else list(rules)
    x0s = list(range(1 << N)) if x0s is None else list(x0s)
    return [
        universe(r, N, x0, T, geom="ring", m=m, radius=radius)
        for r in rules
        for x0 in x0s
    ]


def line_space(w, T, rules=None, x0s=None, bl=0, br=0):
    rules = list(range(256)) if rules is None else list(rules)
    x0s = list(range(1 << w)) if x0s is None else list(x0s)
    return [
        universe(r, w, x0, T, geom="line", bl=bl, br=br)
        for r in rules
        for x0 in x0s
    ]
