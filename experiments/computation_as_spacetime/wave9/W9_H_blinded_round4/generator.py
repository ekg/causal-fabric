"""W9-H generator: unseen turnover-production fabrics and matched pairing controls.

Run as a separate process:
    python3 -I generator.py --split eval --out-public public_fabrics.json \
        --out-truth truth_private.json

Fresh carrier (not used by W6-G, W7-H, W8-H or earlier blinded lanes):

  A universe is a finite *typed turnover production fabric*: a DAG of 126
  events on LEVELS = 9 layers (0..8) x W = 14 lanes.  Every event emits one
  opaque type symbol sym in {0,1,2,3,4,5}.  Core sector (isolated from a
  seeded background turnover environment):

    * four resource arms, lanes 0..3, levels 0..t*-1, each a chain from a
      level-0 origin token to an endpoint token at level t*-1.  Their typed
      profiles are pairwise distinct:
          arm 0 : origin 1, intermediates 3, endpoint 1
          arm 1 : origin 1, intermediates 5, endpoint 1
          arm 2 : origin 2, intermediates 3, endpoint 2
          arm 3 : origin 1, intermediates 3, endpoint 2   (decoy: emits 2
                  but descends from a type-1 origin)
      At a seeded decay level d (1 <= d <= t*-2) each arm also emits a
      type-0 waste token (lanes 6..9, level d+1) with no successor: a
      non-monotone turnover event that destroys a token.
    * two product events at level t*, f* = (lane 4, t*) and its shadow
      b = (lane 5, t*), both type 4, followed by identical replacement
      chains alternating types 4,5,4,5,... to level 8 (persistence through
      replacement).
    * J_joint   : f* receives arms 0 and 2 (origins type 1 and type 2) and b
                  receives arms 1 and 3.  Joint construction at f*: true.
    * Q_pair    : J's skeleton and symbols with ONE pairing swap: f*
                  receives arms 0 and 3, b receives arms 1 and 2.  Now f*
                  has only type-1 origin ancestors (no distinct second
                  resource); joint construction at f*: false.  The type-2
                  origin is still present, paired to the shadow product.
    * S_shuffle : J's skeleton with symbols independently shuffled within
                  each computed topological level (focus kept at type 4).
                  Value-shuffle null with mixed joint truth.
    * I_switch  : J's skeleton/symbols with K=3 random typed pairing
                  switches among the four product-input edges (each switch
                  exchanges targets of two same-symbol parents feeding the
                  same-symbol products f* and b).  Preserves the full
                  radius-1 typed census and every degree; mixed joint truth.

  The J/Q contrast has exact matched structure: same n and m, identical
  degree vectors, symbol histogram, computed-level symbol census and
  directed edge-type census; an explicit *untyped* isomorphism tau swaps
  arms 2 <-> 3 (and their waste sinks) while fixing the focus f*; identical
  2-path and star-or typed motif censuses; identical typed walk counts of
  *every* possible length 0..9; yet shared-vocabulary 1-WL colour refinement
  distinguishes J from Q (so the unpointed typed graphs are non-isomorphic)
  and focused provenance differs.  An explicit focused anchor of depth
  < t* cannot see the origin types; depth >= t* can.

  Public output contains only opaque public_id tokens, the marked focus id,
  and anonymous event records {id, preds, sym}.  No class, seed, pair, lane,
  level, tstar, split, truth or generator field is serialized.  Truth goes to
  a separate private file.  Universe randomness is deterministic from
  SHA-256 domain-separated seeds; bundle order and public_id assignment use a
  caller-supplied 16-byte secret salt so neither position nor public_id
  leaks the canonical (class, index) item without the secret.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import random
from pathlib import Path

PUBLIC_BUNDLE_FORMAT = "w9h_public_bundle_v1"
PUBLIC_FABRIC_FORMAT = "w9h_turnover_fabric_v1"
TRUTH_FORMAT = "w9h_private_truth_v1"
SEED_DOMAIN = "W9H_BLINDED_ROUND4_V1"
TOKEN_DOMAIN = "W9H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W9H_PUBLIC_TOKEN_V1_LEGACY"
SALT_HEX_LEN = 32  # 16 bytes

LEVELS = 9
W = 14
N_EVENTS = LEVELS * W  # 126
SYMBOLS = 6
TSTAR_CHOICES = (3, 4, 5)
CLASSES = ("J", "Q", "S", "I")
SRC_PER_SPLIT = {"dev": 24, "eval": 40}
TYPED_SWITCHES = 3
BG_MERGE_RATE = 4        # seeded extra background merges per layer transition
BG_DEATH_PROB = 0.2      # probability a background base continuation is lost
BG_SYMBOL_POOL = (0, 1, 2, 3, 3, 3, 4, 5, 5)

FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "lane", "level", "tstar", "joint", "continuity",
    "origin", "arm", "waste", "decay", "switch", "shuffle",
}


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def seed_int(text: str) -> int:
    return int(_sha256_text(text)[:16], 16)


def validate_salt_hex(salt_hex: str) -> str:
    if not isinstance(salt_hex, str) or len(salt_hex) != SALT_HEX_LEN:
        raise ValueError("salt_hex must be 32 hex chars (16 bytes)")
    try:
        bytes.fromhex(salt_hex)
    except ValueError as exc:
        raise ValueError("salt_hex is not valid hex") from exc
    return salt_hex.lower()


def vid(lane: int, level: int) -> int:
    """Canonical internal id of the event at (lane, level)."""
    return level * W + lane


def lane_of(node: int) -> int:
    return node % W


def level_of(node: int) -> int:
    return node // W


def tstar_for_index(idx: int) -> int:
    return TSTAR_CHOICES[idx % len(TSTAR_CHOICES)]


def source_seed_text(split: str, tstar: int, idx: int) -> str:
    return f"{SEED_DOMAIN}|{split}|t{tstar}|seed{idx:03d}"


def waste_lane(arm: int) -> int:
    return 6 + arm


# ---------------------------------------------------------------------------
# Core turnover skeleton, background environment, symbols
# ---------------------------------------------------------------------------

def build_universe(seed_text: str, tstar: int) -> dict:
    """Deterministically build a J_joint universe (skeleton + symbol plan)."""
    rng = random.Random(seed_int(seed_text))
    decay_level = rng.randrange(1, tstar - 1)  # 1 .. t*-2 (nonempty for t*>=3)
    edges = set()
    sym = {}
    core = set()
    half = {}
    # four resource arms
    for lane in range(4):
        for t in range(0, tstar):
            v = vid(lane, t)
            core.add(v)
            if t < tstar - 1:
                edges.add((vid(lane, t), vid(lane, t + 1)))
            if t == 0:
                half[v] = 2 if lane == 2 else 1
            elif t == tstar - 1:
                half[v] = 1 if lane in (0, 1) else 2
            else:
                half[v] = 5 if lane == 1 else 3
    # non-monotone waste sinks: type-0 token destroyed with no successor
    for arm in range(4):
        w = vid(waste_lane(arm), decay_level + 1)
        core.add(w)
        edges.add((vid(arm, decay_level), w))
        half[w] = 0
    # two product events + identical alternating replacement chains
    for lane in (4, 5):
        for t in range(tstar, LEVELS):
            v = vid(lane, t)
            core.add(v)
            if t < LEVELS - 1:
                edges.add((vid(lane, t), vid(lane, t + 1)))
            half[v] = 4 if (t - tstar) % 2 == 0 else 5
    # J pairing: f* <- arms 0,2 ; b <- arms 1,3
    edges.add((vid(0, tstar - 1), vid(4, tstar)))
    edges.add((vid(2, tstar - 1), vid(4, tstar)))
    edges.add((vid(1, tstar - 1), vid(5, tstar)))
    edges.add((vid(3, tstar - 1), vid(5, tstar)))

    # background turnover environment: only background events connect to
    # background events, so the core is causally isolated from the noisy
    # spectator economy while sharing the global census.
    bg = [v for v in range(N_EVENTS) if v not in core]
    by_lane_level = {(lane_of(v), level_of(v)): v for v in bg}
    for (lane, t), v in sorted(by_lane_level.items()):
        if t + 1 < LEVELS:
            nxt = by_lane_level.get((lane, t + 1))
            if nxt is not None and rng.random() > BG_DEATH_PROB:
                edges.add((v, nxt))
    by_level = collections.defaultdict(list)
    for v in bg:
        by_level[level_of(v)].append(v)
    for t in range(LEVELS - 1):
        for _ in range(BG_MERGE_RATE):
            if not by_level[t] or not by_level[t + 1]:
                continue
            p = rng.choice(by_level[t])
            c = rng.choice(by_level[t + 1])
            edges.add((p, c))
    for v in bg:
        sym[v] = rng.choice(BG_SYMBOL_POOL)
    for v, s in half.items():
        sym[v] = s

    # invariants of the declared core
    if sym[vid(4, tstar)] != 4 or sym[vid(5, tstar)] != 4:
        raise AssertionError("product events must be type 4")
    if not (1 <= decay_level <= tstar - 2):
        raise AssertionError("invalid decay level")
    return {"edges": edges, "sym": sym, "focus": vid(4, tstar),
            "tstar": tstar, "decay_level": decay_level, "core": core,
            "background": set(bg)}


def swap_pair(edges: set, tstar: int) -> set:
    """Q_pair: exchange the pairing of arms 2 and 3 between f* and b."""
    e1 = (vid(2, tstar - 1), vid(4, tstar))
    e2 = (vid(3, tstar - 1), vid(5, tstar))
    if e1 not in edges or e2 not in edges:
        raise ValueError("pairing swap requires the J product-input edges")
    out = set(edges)
    out.remove(e1)
    out.remove(e2)
    out.add((vid(3, tstar - 1), vid(4, tstar)))
    out.add((vid(2, tstar - 1), vid(5, tstar)))
    return out


def adjacency(edges: set, n: int = N_EVENTS):
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for p, c in edges:
        preds[c].append(p)
        succ[p].append(c)
    for v in range(n):
        preds[v].sort()
        succ[v].sort()
    return preds, succ


def reach(adj, start: int) -> set:
    seen = {start}
    stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen - {start}


def topo_levels(preds, succ, n: int = N_EVENTS):
    """Kahn longest-path level, deterministic tie-break by internal id."""
    indeg = [len(preds[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    level = [0] * n
    seen = 0
    while avail:
        avail.sort()
        u = avail.pop(0)
        seen += 1
        for v in succ[u]:
            if level[v] < level[u] + 1:
                level[v] = level[u] + 1
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    if seen != n:
        raise AssertionError("fabric is cyclic")
    return level


def properties(edges: set, sym: dict, tstar: int) -> dict:
    """Exact truth-side properties of a labelled fabric."""
    preds, succ = adjacency(edges)
    focus = vid(4, tstar)
    anc = reach(preds, focus)
    desc = reach(succ, focus)
    level = topo_levels(preds, succ)
    sources = [v for v in range(N_EVENTS) if len(preds[v]) == 0]
    src_anc = sorted(sym[v] for v in anc if len(preds[v]) == 0)
    joint = (1 in src_anc and 2 in src_anc)
    # persistence diagnostic: f* -> type5 child -> type4 grandchild
    persist = False
    for v in succ[focus]:
        if sym[v] == 5 and any(sym[w] == 4 for w in succ[v]):
            persist = True
    indeg = [len(preds[i]) for i in range(N_EVENTS)]
    outdeg = [len(succ[i]) for i in range(N_EVENTS)]
    sym_hist = [sum(1 for v in range(N_EVENTS) if sym[v] == s)
                for s in range(SYMBOLS)]
    level_sym = [sum(1 for v in range(N_EVENTS)
                     if sym[v] == s and level[v] == L)
                 for s in range(SYMBOLS) for L in range(LEVELS)]
    level_hist = [sum(1 for v in range(N_EVENTS) if level[v] == L)
                  for L in range(LEVELS)]
    edge_type = [0] * (SYMBOLS * SYMBOLS)
    for p, c in edges:
        edge_type[sym[p] * SYMBOLS + sym[c]] += 1
    # 2-path and star-or typed motif censuses (truth-side duplicate)
    p2 = [0] * (SYMBOLS ** 3)
    for u in range(N_EVENTS):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * 36 + sym[v] * 6 + sym[w]] += 1
    star = [0] * (SYMBOLS ** 3)
    for v in range(N_EVENTS):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * 36 + sym[v] * 6 + c] += 1
    return {
        "joint": bool(joint),
        "persist": bool(persist),
        "source_anc_symbols": src_anc,
        "source_anc_count": len(src_anc),
        "anc_count": len(anc), "desc_count": len(desc),
        "n_events": N_EVENTS, "n_edges": len(edges),
        "n_sources": len(sources),
        "n_sinks": sum(1 for d in outdeg if d == 0),
        "sym_hist": sym_hist, "level_sym": level_sym,
        "level_hist": level_hist, "edge_type": edge_type,
        "indeg_vector": indeg, "outdeg_vector": outdeg,
        "focus_level": level[focus], "max_level": max(level),
        "p2_census": p2, "star_census": star,
    }


# ---------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------

def value_shuffle_symbols(edges: set, sym: dict, tstar: int,
                          seed_text: str) -> dict:
    """Core-arm value-shuffle null: permute symbols among the four arms at
    each arm level 0..t*-1.  The four arm events at a fixed level have
    identical degree profiles, so this preserves the symbol histogram, the
    per-level symbol census, every degree and the degree-by-symbol sums while
    randomising which arm carries the type-2 origin and breaking the typed
    arm profiles and edge-type census."""
    rng = random.Random(seed_int(seed_text + "|shuffle"))
    base_et = collections.Counter((sym[p], sym[c]) for p, c in edges)
    for _attempt in range(200):
        out = dict(sym)
        for t in range(0, tstar):
            nodes = [vid(lane, t) for lane in range(4)]
            vals = [out[v] for v in nodes]
            rng.shuffle(vals)
            for v, val in zip(nodes, vals):
                out[v] = val
        new_et = collections.Counter((out[p], out[c]) for p, c in edges)
        if new_et != base_et:
            return out
    raise AssertionError("could not break edge-type census with arm shuffle")


def _core_product_edges(tstar: int):
    """The four product-input edges: (arm endpoint -> product)."""
    return {
        "sym1": ((vid(0, tstar - 1), vid(4, tstar)),
                 (vid(1, tstar - 1), vid(5, tstar))),
        "sym2": ((vid(2, tstar - 1), vid(4, tstar)),
                 (vid(3, tstar - 1), vid(5, tstar))),
    }


def random_typed_switches(edges: set, sym: dict, tstar: int,
                          seed_text: str, k: int = TYPED_SWITCHES) -> set:
    """k random typed pairing switches among the four product-input edges.

    Each switch picks one of the two same-symbol parent pairs (arm0/arm1 both
    symbol 1, or arm2/arm3 both symbol 2) and exchanges the two targets (f* and
    b, both symbol 4).  Every node retains its symbol and in/out degree and the
    full radius-1 typed census (symbol histogram, per-level symbol census,
    directed edge-type census, degree-by-symbol sums) is preserved exactly.
    """
    rng = random.Random(seed_int(seed_text + "|typed_switch"))
    pairs = _core_product_edges(tstar)
    out = set(edges)
    # state: which target each arm feeds; start from J pairing
    feed = {
        vid(0, tstar - 1): vid(4, tstar),
        vid(1, tstar - 1): vid(5, tstar),
        vid(2, tstar - 1): vid(4, tstar),
        vid(3, tstar - 1): vid(5, tstar),
    }
    for _ in range(k):
        group = rng.choice(("sym1", "sym2"))
        (p1, _), (p2, _) = pairs[group]
        feed[p1], feed[p2] = feed[p2], feed[p1]
    # rewrite the four product-input edges
    for (p1, c1), (p2, c2) in pairs.values():
        out.discard((p1, c1))
        out.discard((p2, c2))
    for arm in range(4):
        p = vid(arm, tstar - 1)
        out.add((p, feed[p]))
    return out


def untyped_iso_map(tstar: int, decay_level: int) -> dict:
    """Explicit untyped isomorphism tau: swaps arms 2<->3 and waste 8<->9."""
    phi = {}
    for lane in range(W):
        for level in range(LEVELS):
            s = (lane, level)
            if lane in (2, 3) and level < tstar:
                s = (5 - lane, level)  # 2 <-> 3
            elif lane in (8, 9) and level == decay_level + 1:
                s = (17 - lane, level)  # 8 <-> 9
            phi[vid(lane, level)] = vid(s[0], s[1])
    return phi


def verify_untyped_iso(edges_p: set, edges_q: set, tstar: int,
                       decay_level: int) -> bool:
    """Check tau maps E_Q exactly onto E_J and fixes the focus f*."""
    phi = untyped_iso_map(tstar, decay_level)
    mapped = {(phi[p], phi[c]) for p, c in edges_q}
    if mapped != edges_p:
        return False
    if phi[vid(4, tstar)] != vid(4, tstar):
        return False
    return True


# ---------------------------------------------------------------------------
# Exact typed invariants used for construction checks
# ---------------------------------------------------------------------------

def typed_walk_census(edges: set, sym: dict, n: int = N_EVENTS,
                      maxlen: int = 9):
    """Full typed walk counts by exact type sequence for lengths 0..maxlen."""
    _, succ = adjacency(edges, n)
    counts = [collections.Counter() for _ in range(maxlen + 1)]
    end = [collections.defaultdict(int) for _ in range(n)]
    for v in range(n):
        end[v][(sym[v],)] += 1
        counts[0][(sym[v],)] += 1
    for L in range(1, maxlen + 1):
        new = [collections.defaultdict(int) for _ in range(n)]
        for p in range(n):
            if not end[p]:
                continue
            for v in succ[p]:
                for seq, c in end[p].items():
                    nseq = seq + (sym[v],)
                    new[v][nseq] += c
                    counts[L][nseq] += c
        end = new
    return counts


def wl_shared_distinguish(edges_j: set, edges_q: set, sym: dict,
                          n: int = N_EVENTS, maxiters: int = 8):
    """Shared-vocabulary 1-WL colour refinement on the disjoint union.

    Returns the first iteration at which the global colour histograms differ,
    or None if they agree through maxiters.  WL is isomorphism-invariant, so a
    difference certifies that the unpointed typed fabrics are non-isomorphic.
    """
    preds_p, succ_p = adjacency(edges_j, n)
    preds_q, succ_q = adjacency(edges_q, n)
    col_p = {v: ("s", sym[v]) for v in range(n)}
    col_q = {v: ("s", sym[v]) for v in range(n)}
    for it in range(1, maxiters + 1):
        sigs = {}
        for v in range(n):
            sigs[(0, v)] = (col_p[v],
                            tuple(sorted(col_p[p] for p in preds_p[v])),
                            tuple(sorted(col_p[u] for u in succ_p[v])))
            sigs[(1, v)] = (col_q[v],
                            tuple(sorted(col_q[p] for p in preds_q[v])),
                            tuple(sorted(col_q[u] for u in succ_q[v])))
        uniq = {s: i for i, s in enumerate(sorted(set(sigs.values())))}
        col_p = {v: uniq[sigs[(0, v)]] for v in range(n)}
        col_q = {v: uniq[sigs[(1, v)]] for v in range(n)}
        hp = tuple(sorted(collections.Counter(col_p.values()).items()))
        hq = tuple(sorted(collections.Counter(col_q.values()).items()))
        if hp != hq:
            return it
    return None


def anchor_depth_hist(edges: set, sym: dict, tstar: int, maxdepth: int):
    """Symbol multisets at exact causal depths 1..maxdepth around focus."""
    preds, succ = adjacency(edges)
    focus = vid(4, tstar)
    out = {}
    for name, adj in (("anc", preds), ("desc", succ)):
        cur = {focus}
        for depth in range(1, maxdepth + 1):
            nxt = set()
            for v in cur:
                nxt.update(adj[v])
            out[(name, depth)] = tuple(sorted(sym[v] for v in nxt))
            cur = nxt
    return out


def edge_symdiff_fraction(e1: set, e2: set) -> float:
    union = e1 | e2
    if not union:
        return 0.0
    return len(e1 ^ e2) / len(union)


# ---------------------------------------------------------------------------
# Public presentation with secret salt
# ---------------------------------------------------------------------------

def make_public_example(edges: set, sym: dict, focus: int, salt_hex: str,
                        split: str, canonical_index: int) -> tuple:
    """Return (public_example, labels) with permuted anonymous ids."""
    rng = random.Random(seed_int(
        f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{canonical_index}|idperm"))
    perm = list(range(N_EVENTS))
    rng.shuffle(perm)
    preds, _ = adjacency(edges)
    events = []
    for u in range(N_EVENTS):
        ps = [perm[p] for p in preds[u]]
        rng.shuffle(ps)
        events.append({"id": perm[u], "preds": ps, "sym": sym[u]})
    rng.shuffle(events)
    public_id = _sha256_text(
        f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{canonical_index}")[:16]
    labels = [None] * N_EVENTS
    for u in range(N_EVENTS):
        labels[perm[u]] = [lane_of(u), level_of(u)]
    fabric = {
        "format": PUBLIC_FABRIC_FORMAT,
        "focus_id": perm[focus],
        "events": events,
    }
    example = {"public_id": public_id, "fabric": fabric}
    return example, labels


def generate_split(split: str, salt_hex: str) -> tuple:
    salt_hex = validate_salt_hex(salt_hex)
    n_src = SRC_PER_SPLIT[split]
    examples = []
    truth_records = {}
    canonical_index = 0
    for idx in range(n_src):
        tstar = tstar_for_index(idx)
        seed_text = source_seed_text(split, tstar, idx)
        base = build_universe(seed_text, tstar)
        edges_j = base["edges"]
        sym_j = base["sym"]
        focus = base["focus"]
        decay_level = base["decay_level"]

        edges_q = swap_pair(edges_j, tstar)
        sym_q = sym_j
        sym_s = value_shuffle_symbols(edges_j, sym_j, tstar, seed_text)
        edges_s = edges_j
        edges_i = random_typed_switches(edges_j, sym_j, tstar, seed_text)
        sym_i = sym_j

        # ---------------- exact construction checks ----------------
        pj = properties(edges_j, sym_j, tstar)
        pq = properties(edges_q, sym_q, tstar)
        ps = properties(edges_s, sym_s, tstar)
        pi = properties(edges_i, sym_i, tstar)

        if not pj["joint"]:
            raise AssertionError("J must be jointly constructed at f*")
        if pq["joint"]:
            raise AssertionError("Q must not be jointly constructed at f*")
        if not pj["persist"] or not pq["persist"]:
            raise AssertionError("J/Q product persistence chain missing")
        if pj["indeg_vector"] != pq["indeg_vector"] or \
                pj["outdeg_vector"] != pq["outdeg_vector"]:
            raise AssertionError("J/Q per-node degrees must match")
        for key in ("sym_hist", "level_sym", "level_hist", "edge_type",
                    "n_events", "n_edges", "n_sources", "n_sinks"):
            if pj[key] != pq[key]:
                raise AssertionError(f"J/Q census mismatch: {key}")
        if not verify_untyped_iso(edges_j, edges_q, tstar, decay_level):
            raise AssertionError("explicit untyped isomorphism failed")
        if pj["p2_census"] != pq["p2_census"]:
            raise AssertionError("J/Q 2-path typed motif census must match")
        if pj["star_census"] != pq["star_census"]:
            raise AssertionError("J/Q star-or typed motif census must match")
        wj = typed_walk_census(edges_j, sym_j)
        wq = typed_walk_census(edges_q, sym_q)
        if any(wj[L] != wq[L] for L in range(10)):
            raise AssertionError("J/Q full typed walk census must match")
        wl_iter = wl_shared_distinguish(edges_j, edges_q, sym_j)
        if wl_iter is None:
            raise AssertionError("shared 1-WL must distinguish J/Q")
        a_prev = anchor_depth_hist(edges_j, sym_j, tstar, tstar - 1)
        a_prev_q = anchor_depth_hist(edges_q, sym_q, tstar, tstar - 1)
        if a_prev != a_prev_q:
            raise AssertionError("anchored depth t*-1 must be identical J/Q")
        a_cur = anchor_depth_hist(edges_j, sym_j, tstar, tstar)
        a_cur_q = anchor_depth_hist(edges_q, sym_q, tstar, tstar)
        if a_cur == a_cur_q:
            raise AssertionError("anchored depth t* must differ J/Q")
        # S shuffle preserves symbol/level/degree census but breaks edge types
        if ps["sym_hist"] != pj["sym_hist"] or \
                ps["level_sym"] != pj["level_sym"] or \
                ps["indeg_vector"] != pj["indeg_vector"] or \
                ps["outdeg_vector"] != pj["outdeg_vector"]:
            raise AssertionError("S must preserve symbol/level/degree census")
        if ps["edge_type"] == pj["edge_type"]:
            raise AssertionError("S must break the edge-type census")
        # I switch preserves full radius-1 typed census and degrees
        for key in ("sym_hist", "level_sym", "edge_type", "indeg_vector",
                    "outdeg_vector", "n_edges"):
            if pi[key] != pj[key]:
                raise AssertionError(f"I radius-1 census mismatch: {key}")

        variants = [
            ("J", edges_j, sym_j, pj, 0.0),
            ("Q", edges_q, sym_q, pq,
             edge_symdiff_fraction(edges_j, edges_q)),
            ("S", edges_s, sym_s, ps,
             edge_symdiff_fraction(edges_j, edges_s)),
            ("I", edges_i, sym_i, pi,
             edge_symdiff_fraction(edges_j, edges_i)),
        ]
        for cls, edges, sym, prop, sd in variants:
            example, labels = make_public_example(
                edges, sym, focus, salt_hex, split, canonical_index)
            public_id = example["public_id"]
            examples.append(example)
            truth_records[public_id] = {
                "format": TRUTH_FORMAT,
                "split": split,
                "class": cls,
                "source_index": idx,
                "pair_index": idx,
                "tstar": tstar,
                "decay_level": decay_level,
                "canonical_index": canonical_index,
                "joint": prop["joint"],
                "persist": prop["persist"],
                "source_anc_symbols": prop["source_anc_symbols"],
                "source_anc_count": prop["source_anc_count"],
                "anc_count": prop["anc_count"],
                "desc_count": prop["desc_count"],
                "n_events": prop["n_events"],
                "n_edges": prop["n_edges"],
                "n_sources": prop["n_sources"],
                "n_sinks": prop["n_sinks"],
                "sym_hist": prop["sym_hist"],
                "level_sym": prop["level_sym"],
                "level_hist": prop["level_hist"],
                "edge_type": prop["edge_type"],
                "focus_label": [4, tstar],
                "labels": labels,
                "edge_symdiff_vs_J": sd,
                "checks": {
                    "J_joint": pj["joint"],
                    "Q_joint_false": not pq["joint"],
                    "untyped_isomorphism_J_Q": True,
                    "full_typed_walk_census_equal_J_Q": True,
                    "wl_shared_distinguishes_J_Q": wl_iter,
                    "anchor_prev_depth_equal": True,
                    "anchor_tstar_depth_differs": True,
                },
            }
            canonical_index += 1

    order_rng = random.Random(seed_int(
        f"{TOKEN_DOMAIN}|{salt_hex}|{split}|bundle_order"))
    order_rng.shuffle(examples)
    public_bundle = {"format": PUBLIC_BUNDLE_FORMAT, "examples": examples}
    truth = {
        "format": TRUTH_FORMAT,
        "split": split,
        "n_sources": n_src,
        "n_examples": len(examples),
        "n_events_per_example": N_EVENTS,
        "records": truth_records,
    }
    return public_bundle, truth


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, sort_keys=True, indent=2) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())


def main() -> None:
    ap = argparse.ArgumentParser(description="W9-H generator")
    ap.add_argument("--split", choices=["dev", "eval"], required=True)
    ap.add_argument("--out-public", required=True)
    ap.add_argument("--out-truth", required=True)
    ap.add_argument("--salt-hex", default=None)
    args = ap.parse_args()
    salt_hex = args.salt_hex or os.environ.get("W9H_SALT_HEX")
    if not salt_hex:
        raise SystemExit("W9H_SALT_HEX env or --salt-hex is required")
    salt_hex = validate_salt_hex(salt_hex)
    public_bundle, truth = generate_split(args.split, salt_hex)
    write_json(Path(args.out_public), public_bundle)
    write_json(Path(args.out_truth), truth)


if __name__ == "__main__":
    main()
