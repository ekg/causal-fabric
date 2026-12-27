"""Observer channels: declared coordinate-forgetting observation maps.

A channel C maps a history (tuple of layer ints) to an exact canonical
key.  Two universes are observationally equivalent under C (on a
declared repertoire) iff their keys agree.  Every channel declares
explicitly:

* what coordinate information it forgets;
* whether it uses the observer's own sample counting (an endogenous
  counter, not a global clock) and what alignment assumption, if any,
  couples the observer's samples to the source ticks;
* whether the key is a function of the labeled history only.

Channels (ring and line variants where noted):

C_full          labeled spatiotemporal trace; forgets nothing.
                (sample index = observer counting; alignment declared
                'one sample per source tick'.)

C_scramble      fixed but unknown arbitrary spatial relabeling applied
                to every layer alike (scrambled-coordinate trace).
                Key = sorted multiset of per-cell time traces.

C_dihedral      fixed unknown rotation/reflection (geometric
                relabeling).  Key = min over the 2N dihedral maps of the
                relabeled trace.

C_causal        clock-free labeled event poset up to isomorphism
                (partial-order/event observation).  Key = min over the
                exact automorphism group Aut(band) of the poset.

C_patch         clock-free multiset of local causal patches
                (word -> output-bit) events over the declared window,
                all coordinates and sample order forgotten.
                Key = 16-count vector.

C_layersample   unordered spatial sample taken once per source tick
                (declared alignment): per-sample state histograms.
                Key = tuple of popcounts, observer sample index kept.

C_samplemultiset C_layersample with the sample order also forgotten.
                Key = sorted tuple of popcounts.

C_dspatial      C_dihedral additionally forgetting the global state
                labeling (0/1 names are conventions): key is the min of
                the C_dihedral keys of the history and of its
                complement.  Under this channel complement-conjugate
                universes merge; this is the observation-level version
                of the classical rule-table 88-class quotient.

No channel reads any global tick counter: 'sample index' is the
observer's own count of its own observations.  The foundational
clock-free channels (C_causal, C_patch, C_samplemultiset) use neither
sample indices nor alignment assumptions.
"""

from __future__ import annotations

import ca
import bandgraph


CHANNEL_IDS = (
    "full",
    "scramble",
    "dihedral",
    "causal",
    "patch",
    "layersample",
    "samplemultiset",
    "dspatial",
)

CHANNEL_META = {
    "full": {
        "forgets": "nothing (baseline labeled trace)",
        "clock": "observer counts its own samples; declared alignment: one sample per source tick",
        "clock_free": False,
    },
    "scramble": {
        "forgets": "absolute cell identity (fixed unknown arbitrary permutation)",
        "clock": "observer sample index kept; alignment: one sample per source tick",
        "clock_free": False,
    },
    "dihedral": {
        "forgets": "absolute cell identity up to fixed unknown rotation/reflection",
        "clock": "observer sample index kept; alignment: one sample per source tick",
        "clock_free": False,
    },
    "causal": {
        "forgets": "all cell labels and all tick labels; keeps the causal order and states",
        "clock": "none: tick index is recovered as causal depth; no alignment assumption",
        "clock_free": True,
    },
    "patch": {
        "forgets": "all coordinates and all order: only the multiset of local patch events",
        "clock": "none: no sample order at all",
        "clock_free": True,
    },
    "layersample": {
        "forgets": "spatial order within each sample",
        "clock": "observer counts its own samples; declared alignment: one sample per source tick",
        "clock_free": False,
    },
    "samplemultiset": {
        "forgets": "spatial order within each sample and the order of samples",
        "clock": "none",
        "clock_free": True,
    },
    "dspatial": {
        "forgets": "cell identity up to rotation/reflection and the 0/1 state naming",
        "clock": "observer sample index kept; alignment: one sample per source tick",
        "clock_free": False,
    },
}


class RingChannelBank:
    """Precomputed tables for all channels on one ring geometry."""

    def __init__(self, N: int, T: int):
        self.N = N
        self.T = T
        self.dih_tables = [ca.perm_table(p, N) for p in ca.dihedral_perms(N)]
        self.causal_data = bandgraph.causal_canon_data_ring(N, T)
        self.causal_signature = bandgraph.band_signature_ring(N, T)

    # -- individual keys ---------------------------------------------------

    def key_full(self, layers: tuple) -> tuple:
        return tuple(layers)

    def key_scramble(self, layers: tuple) -> tuple:
        cols = []
        for i in range(self.N):
            col = 0
            for t, x in enumerate(layers):
                col |= ((x >> i) & 1) << t
            cols.append(col)
        return tuple(sorted(cols))

    def key_dihedral(self, layers: tuple) -> tuple:
        return ca.dihedral_canon_layers(layers, self.dih_tables)

    def key_causal(self, layers: tuple) -> tuple:
        return (self.causal_signature,
                bandgraph.causal_key_ring(self.causal_data, layers))

    def key_patch(self, layers: tuple) -> tuple:
        return ca.patch_events(layers, self.N)

    def key_layersample(self, layers: tuple) -> tuple:
        return tuple(ca.layer_popcount(x) for x in layers)

    def key_samplemultiset(self, layers: tuple) -> tuple:
        return tuple(sorted(ca.layer_popcount(x) for x in layers))

    def key_dspatial(self, layers: tuple) -> tuple:
        a = self.key_dihedral(layers)
        b = self.key_dihedral(ca.complement_layers(layers, self.N))
        return min(a, b)

    def key(self, channel: str, layers: tuple) -> tuple:
        return getattr(self, "key_" + channel)(layers)

    def keys_all(self, layers: tuple) -> dict:
        return {c: self.key(c, layers) for c in CHANNEL_IDS}


class LineChannelBank:
    """Precomputed tables for all channels on one line geometry."""

    def __init__(self, w: int, T: int, bl: int = 0, br: int = 0):
        self.w = w
        self.T = T
        self.bl = bl
        self.br = br
        self.dih_tables = [
            ca.perm_table(tuple(range(w)), w),
            ca.perm_table(ca.reflect_perm(w), w),
        ]
        self.causal_data = bandgraph.causal_canon_data_line(w, T)
        self.causal_signature = bandgraph.band_signature_line(w, T)

    def key_full(self, layers: tuple) -> tuple:
        return tuple(layers)

    def key_scramble(self, layers: tuple) -> tuple:
        cols = []
        for i in range(self.w):
            col = 0
            for t, x in enumerate(layers):
                col |= ((x >> i) & 1) << t
            cols.append(col)
        return tuple(sorted(cols))

    def key_dihedral(self, layers: tuple) -> tuple:
        return ca.dihedral_canon_layers(layers, self.dih_tables)

    def key_causal(self, layers: tuple) -> tuple:
        return (self.causal_signature,
                bandgraph.causal_key_line(self.causal_data, layers))

    def key_patch(self, layers: tuple) -> tuple:
        return ca.patch_events_line(layers, self.w, self.bl, self.br)

    def key_layersample(self, layers: tuple) -> tuple:
        return tuple(ca.layer_popcount(x) for x in layers)

    def key_samplemultiset(self, layers: tuple) -> tuple:
        return tuple(sorted(ca.layer_popcount(x) for x in layers))

    def key_dspatial(self, layers: tuple) -> tuple:
        a = self.key_dihedral(layers)
        b = self.key_dihedral(ca.complement_layers(layers, self.w))
        return min(a, b)

    def key(self, channel: str, layers: tuple) -> tuple:
        return getattr(self, "key_" + channel)(layers)
