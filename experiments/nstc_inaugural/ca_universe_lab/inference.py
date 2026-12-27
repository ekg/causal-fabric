"""Exact census, candidate sets, and identifiability metrics.

The inference engine is deliberately brute-force and exact:

* a *census* of a universe space V under a channel groups universes by
  canonical key (dict on exact tuples);
* *candidates(observation)* returns every universe in V whose channel
  key equals the observation key (possibly empty: a realizability
  obstruction is detected, never hidden);
* identifiability metrics are exact integer/fraction statistics over
  the resulting equivalence classes.

All numbers stored in results are integers or [numerator, denominator]
pairs.  No floats.
"""

from __future__ import annotations

import math
from collections import Counter

import universes


def census(space, bank, channel):
    """Group universes by channel key (insertion order kept)."""
    classes = {}
    for u in space:
        key = bank.key(channel, universes.history(u))
        classes.setdefault(key, []).append(u)
    return classes


def census_from_observed(space, key_of):
    """Same, but with an explicit key function over universes."""
    classes = {}
    for u, k in zip(space, key_of):
        classes.setdefault(k, []).append(u)
    return classes


def class_size_histogram(classes) -> dict:
    sizes = Counter(len(v) for v in classes.values())
    return {str(k): sizes[k] for k in sorted(sizes)}


def _frac(num, den):
    g = math.gcd(num, den)
    return [num // g, den // g]


def identifiability_index(space, classes) -> list:
    """|V| / #classes as an exact fraction [num, den]."""
    return _frac(len(space), len(classes))


def attribute_recovery(classes, attrs=("rule", "geometry", "size", "tick_mult", "radius")):
    """Universe-weighted fraction of universes whose equivalence class
    fixes each attribute (all candidates share its value)."""
    total = 0
    fixed = {a: 0 for a in attrs}
    fixed_classes = {a: 0 for a in attrs}
    nclasses = len(classes)
    for members in classes.values():
        total += len(members)
        attr_vals = {a: {universes.attributes(u)[a] for u in members} for a in attrs}
        for a in attrs:
            if len(attr_vals[a]) == 1:
                fixed[a] += len(members)
                fixed_classes[a] += 1
    out = {}
    for a in attrs:
        out[a] = {
            "universe_weighted_fraction": _frac(fixed[a], total),
            "classes_fixing": _frac(fixed_classes[a], nclasses),
        }
    return out


def candidates(index, key):
    """Every universe in V consistent with the observation (may be [])."""
    return list(index.get(key, ()))


def refinement_check(space, bank, fine_channel, coarse_channel):
    """Structural check: coarse key is a function of fine key on V.

    Returns (ok, info).  Must hold when the coarser channel forgets a
    superset of what the finer channel forgets; asserted on censuses as
    an integrity check.
    """
    coarse_of_fine_key = {}
    fine_count = 0
    for u in space:
        layers = universes.history(u)
        fk = bank.key(fine_channel, layers)
        ck = bank.key(coarse_channel, layers)
        if fk in coarse_of_fine_key:
            if coarse_of_fine_key[fk] != ck:
                return False, {}
        else:
            coarse_of_fine_key[fk] = ck
            fine_count += 1
    return True, {
        "fine_channel": fine_channel,
        "coarse_channel": coarse_channel,
        "fine_classes": fine_count,
    }


def summarize(space, classes, attrs=("rule", "geometry", "size", "tick_mult", "radius"),
              max_members=12):
    largest = sorted(classes.items(), key=lambda kv: (-len(kv[1]), repr(kv[0])))[:3]
    return {
        "universes": len(space),
        "classes": len(classes),
        "class_size_histogram": class_size_histogram(classes),
        "identifiability_index": identifiability_index(space, classes),
        "largest_classes": [
            {
                "size": len(members),
                "members": [compact_universe(u) for u in members[:max_members]],
            }
            for _, members in largest
        ],
        "attribute_recovery": attribute_recovery(classes, attrs),
    }


def compact_universe(u):
    out = {
        "rule": u["rule"],
        "geom": u["geom"],
        "size": u["size"],
        "x0": u["x0"],
        "T": u["T"],
    }
    if u.get("m", 1) != 1:
        out["m"] = u["m"]
    if u.get("radius", 1) != 1:
        out["radius"] = u["radius"]
    if u.get("bl", 0) != 0 or u.get("br", 0) != 0:
        out["bl"] = u["bl"]
        out["br"] = u["br"]
    return out
