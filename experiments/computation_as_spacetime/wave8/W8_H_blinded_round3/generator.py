"""W8-H generator: unseen typed construction fabrics and matched controls.

Run as a separate process:
    python3 -I generator.py --split eval --out-public public_fabrics.json \
        --out-truth truth_private.json

Fresh carrier (not used by W6-G, W7-H, W5 R14, or earlier blinded lanes):

  A universe is a finite *typed layered construction fabric*: a DAG of events
  on LAYERS = 8 layers x W = 10 lanes.  Every event carries an emitted type
  sym in {0,1,2,3}.  Edges connect layer t to layer t+1 only, so the DAG is
  layered (topological level = generator layer).  Every event in layers 1..7
  has in-degree 2 and every event in layers 0..6 has out-degree >= 1; the
  background lanes 2..9 carry the seeded merges.

  Lane 0 (the *object lane*) and lane 1 (its structurally identical shadow
  lane) are graph-theoretically identical twins: in every layer t they share
  the same support parent from the background.  This is the key construction.
  The declared class is:

    * P_persist : the object lane carries type 2 in every layer except the
                  intervention layer t*, where the marked event e* is forced
                  to damage type 3; the object is *repaired* at layer t*+1 by
                  the same lane (its child is again type 2).  Ground truth:
                  e* has a type-2 ancestor and a type-2 descendant.
    * R_reattach: exactly P's skeleton and type assignment, with ONE typed
                  2-switch at layer t*: the outgoing edges of e* (lane 0) and
                  of the shadow event b (lane 1, also type 3) are exchanged.
                  In/out degrees, every node's symbol, the per-level symbol
                  census, the full edge-type census and the entire untyped
                  causal order are preserved (an explicit bijection swapping
                  lanes 0<->1 above layer t* is an untyped isomorphism fixing
                  e*), but e*'s child is no longer type 2 and e* has NO type-2
                  descendant.  Ground truth: continuity false.
    * S_shuffle  : P's skeleton with P's symbols independently shuffled within
                   each layer (e* kept at type 3).  Value-shuffle null.
    * I_switch   : P's skeleton with 6 random typed 2-switches among edges of
                   the intervention layer transition (parents of equal symbol),
                   preserving the full radius-1 typed census exactly; random
                   local-census-preserving null with mixed continuity truth.

  Public output contains only opaque public_id tokens, a marked intervention
  event id, and anonymous event records {id, preds, sym}.  No class, seed,
  pair, level, lane, split, truth or generator field is serialized publicly.
  Truth is written to a separate private file.  All universe randomness is
  deterministic from SHA-256 domain-separated seeds; bundle order and
  public_id assignment use a caller-supplied 16-byte secret salt so neither
  bundle position nor public_id leaks the canonical (class, index) spec item
  without the secret.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
from pathlib import Path

PUBLIC_BUNDLE_FORMAT = "w8h_public_bundle_v1"
PUBLIC_FABRIC_FORMAT = "w8h_typed_construction_v1"
TRUTH_FORMAT = "w8h_private_truth_v1"
SEED_DOMAIN = "W8H_BLINDED_ROUND3_V1"
TOKEN_DOMAIN = "W8H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W8H_PUBLIC_TOKEN_V1_LEGACY"
SALT_HEX_LEN = 32  # 16 bytes

W = 10          # lanes per layer
T = 7           # last layer index; layers 0..T (8 layers)
LEVELS = T + 1
N_EVENTS = LEVELS * W  # 80
MERGES = 6
TSTAR_CHOICES = (2, 3, 4)
PER_LAYER_COUNTS = {0: 2, 1: 4, 2: 2, 3: 2}
CLASSES = ("P", "R", "S", "I")
SRC_PER_SPLIT = {"dev": 30, "eval": 48}
TYPED_SWITCHES = 6

FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "lane", "level", "tstar", "continuity",
    "typed", "switch", "shuffle", "reattach", "persist",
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


# ---------------------------------------------------------------------------
# Skeleton, symbol plan, and the derived controls
# ---------------------------------------------------------------------------

def build_universe(seed_text: str, tstar: int) -> dict:
    """Deterministically build a P_persist universe (skeleton + symbol plan)."""
    rng = random.Random(seed_int(seed_text))
    edges = set()
    # base lane edges
    for t in range(T):
        for lane in range(W):
            edges.add((vid(lane, t), vid(lane, t + 1)))
    # shared supports: lanes 0 and 1 get the same support parent at each layer
    supports = {}
    for t in range(1, T + 1):
        s = rng.randrange(2, W)
        supports[t] = s
        edges.add((vid(s, t - 1), vid(0, t)))
        edges.add((vid(s, t - 1), vid(1, t)))
    # background merges among lanes 2..W-1
    added = 0
    tries = 0
    while added < MERGES and tries < 800:
        tries += 1
        t = rng.randrange(1, T + 1)
        i = rng.randrange(2, W)
        j = rng.randrange(2, W)
        if i == j:
            continue
        e = (vid(j, t - 1), vid(i, t))
        if e in edges:
            continue
        edges.add(e)
        added += 1

    # symbol plan: per-layer totals fixed to PER_LAYER_COUNTS
    sym_rng = random.Random(seed_int(seed_text + "|symbols"))
    sym = {}
    for t in range(LEVELS):
        sym[vid(0, t)] = 3 if t == tstar else 2
        if t == tstar:
            sym[vid(1, t)] = 3
        else:
            sym[vid(1, t)] = sym_rng.randrange(0, 2)  # 0 or 1
    for t in range(LEVELS):
        used = {s: 0 for s in range(4)}
        for lane in (0, 1):
            used[sym[vid(lane, t)]] += 1
        rem = []
        for s, c in PER_LAYER_COUNTS.items():
            rem.extend([s] * (c - used[s]))
        if len(rem) != W - 2:
            raise AssertionError("symbol plan budget mismatch")
        sym_rng.shuffle(rem)
        for k, lane in enumerate(range(2, W)):
            sym[vid(lane, t)] = rem[k]

    # invariants of the declared plan
    for t in range(LEVELS):
        counts = {s: 0 for s in range(4)}
        for lane in range(W):
            counts[sym[vid(lane, t)]] += 1
        if counts != PER_LAYER_COUNTS:
            raise AssertionError(f"per-layer symbol counts broken at layer {t}")
    e_star = vid(0, tstar)
    if sym[e_star] != 3:
        raise AssertionError("intervention event must be damaged type 3")
    if sym[vid(1, tstar)] != 3:
        raise AssertionError("shadow event at intervention layer must be type 3")
    return {"edges": edges, "sym": sym, "supports": supports, "e_star": e_star,
            "tstar": tstar}


def swap_reattach(edges: set, tstar: int) -> set:
    """Exchange the outgoing edges of e* (lane 0) and b (lane 1) at layer t*."""
    e1 = (vid(0, tstar), vid(0, tstar + 1))
    e2 = (vid(1, tstar), vid(1, tstar + 1))
    if e1 not in edges or e2 not in edges:
        raise ValueError("reattachment requires both lane base edges at t*")
    out = set(edges)
    out.remove(e1)
    out.remove(e2)
    out.add((vid(0, tstar), vid(1, tstar + 1)))
    out.add((vid(1, tstar), vid(0, tstar + 1)))
    return out


def value_shuffle_symbols(sym: dict, tstar: int, seed_text: str) -> dict:
    """Shuffle P's symbols within each layer; keep e* at damaged type 3."""
    rng = random.Random(seed_int(seed_text + "|shuffle"))
    out = dict(sym)
    e_star = vid(0, tstar)
    for t in range(LEVELS):
        nodes = [vid(lane, t) for lane in range(W)]
        if t == tstar:
            others = [v for v in nodes if v != e_star]
            vals = [out[v] for v in others]
            rng.shuffle(vals)
            for v, val in zip(others, vals):
                out[v] = val
        else:
            vals = [out[v] for v in nodes]
            rng.shuffle(vals)
            for v, val in zip(nodes, vals):
                out[v] = val
    out[e_star] = 3
    return out


def random_typed_switches(edges: set, sym: dict, tstar: int,
                          seed_text: str, k: int = TYPED_SWITCHES) -> set:
    """k random typed 2-switches among edges leaving layer tstar.

    A typed 2-switch exchanges the targets of two edges (p1->c1), (p2->c2)
    whose parents have equal symbol: sym(p1) == sym(p2).  It preserves every
    node's in/out degree, every node symbol, the per-level symbol census and
    the full directed edge-type pair census.
    """
    rng = random.Random(seed_int(seed_text + "|typed_switch"))
    out = set(edges)
    done = 0
    for _ in range(k * 40):
        if done >= k:
            break
        by_parent_sym = {}
        for p, c in out:
            if p // W != tstar:
                continue
            by_parent_sym.setdefault(sym[p], []).append((p, c))
        groups = [lst for lst in by_parent_sym.values() if len(lst) >= 2]
        if not groups:
            continue
        lst = rng.choice(groups)
        (p1, c1), (p2, c2) = rng.sample(lst, 2)
        if p1 == p2 or c1 == c2:
            continue
        if (p1, c2) in out or (p2, c1) in out:
            continue
        out.remove((p1, c1))
        out.remove((p2, c2))
        out.add((p1, c2))
        out.add((p2, c1))
        done += 1
    return out


def untyped_iso_phi(tstar: int) -> dict:
    """Explicit untyped isomorphism phi: swaps lanes 0<->1 above layer t*."""
    phi = {}
    for t in range(LEVELS):
        for lane in range(W):
            if t > tstar and lane in (0, 1):
                phi[vid(lane, t)] = vid(1 - lane, t)
            else:
                phi[vid(lane, t)] = vid(lane, t)
    return phi


def verify_untyped_iso(edges_p: set, edges_r: set, tstar: int) -> bool:
    """Check phi maps E_R exactly onto E_P (and fixes layers <= t*)."""
    phi = untyped_iso_phi(tstar)
    mapped = {(phi[p], phi[c]) for p, c in edges_r}
    if mapped != edges_p:
        return False
    # phi is an involution fixing the intervention event and its layer
    if phi[vid(0, tstar)] != vid(0, tstar):
        return False
    return True


# ---------------------------------------------------------------------------
# Graph analysis (truth-side, canonical internal ids)
# ---------------------------------------------------------------------------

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
    indeg = [len(preds[i]) for i in range(n)]
    queue = [i for i in range(n) if indeg[i] == 0]
    queue.sort()
    level = [0] * n
    while queue:
        u = queue.pop(0)
        for v in succ[u]:
            if level[v] < level[u] + 1:
                level[v] = level[u] + 1
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
                queue.sort()
    if any(d > 0 for d in indeg):
        raise AssertionError("fabric is cyclic")
    return level


def properties(edges: set, sym: dict, e_star: int) -> dict:
    """Exact truth-side properties of a labelled fabric."""
    preds, succ = adjacency(edges)
    anc = reach(preds, e_star)
    desc = reach(succ, e_star)
    level = topo_levels(preds, succ)
    a2 = sum(1 for v in anc if sym[v] == 2)
    d2 = sum(1 for v in desc if sym[v] == 2)
    tstar = level_of(e_star)
    pre2 = sum(1 for v in range(N_EVENTS) if sym[v] == 2 and level[v] < tstar)
    post2 = sum(1 for v in range(N_EVENTS) if sym[v] == 2 and level[v] > tstar)
    p2_232 = 0
    for p, c in edges:
        if sym[p] == 2 and sym[c] == 3:
            for d in succ[c]:
                if sym[d] == 2:
                    p2_232 += 1
    # global typed comparability of type-2 pairs (ordered ancestor pairs)
    typed_2to2 = 0
    for u in range(N_EVENTS):
        if sym[u] == 2:
            for v in reach(succ, u):
                if sym[v] == 2:
                    typed_2to2 += 1
    edge_type = [0] * 16
    for p, c in edges:
        edge_type[sym[p] * 4 + sym[c]] += 1
    indeg = [len(preds[i]) for i in range(N_EVENTS)]
    outdeg = [len(succ[i]) for i in range(N_EVENTS)]
    sym_hist = [sum(1 for v in range(N_EVENTS) if sym[v] == s) for s in range(4)]
    level_sym = [sum(1 for v in range(N_EVENTS)
                     if sym[v] == s and level[v] == L)
                 for s in range(4) for L in range(LEVELS)]
    level_hist = [sum(1 for v in range(N_EVENTS) if level[v] == L)
                  for L in range(LEVELS)]
    return {
        "continuity": bool(a2 > 0 and d2 > 0),
        "a2": a2, "d2": d2, "pre2": pre2, "post2": post2,
        "p2_232": p2_232, "typed_2to2": typed_2to2,
        "edge_type": edge_type, "sym_hist": sym_hist,
        "level_sym": level_sym, "level_hist": level_hist,
        "indeg_vector": indeg, "outdeg_vector": outdeg,
        "n_events": N_EVENTS, "n_edges": len(edges),
        "n_sources": sum(1 for d in indeg if d == 0),
        "n_sinks": sum(1 for d in outdeg if d == 0),
        "max_level": max(level),
    }


def edge_symdiff_fraction(e1: set, e2: set) -> float:
    union = e1 | e2
    if not union:
        return 0.0
    return len(e1 ^ e2) / len(union)


# ---------------------------------------------------------------------------
# Public presentation with secret salt
# ---------------------------------------------------------------------------

def make_public_example(edges: set, sym: dict, e_star: int, salt_hex: str,
                        split: str, canonical_index: int) -> tuple:
    """Return (public_example, labels) with permuted anonymous ids."""
    rng = random.Random(seed_int(f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{canonical_index}|idperm"))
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
    # labels indexed by public id: [lane, level]
    labels = [None] * N_EVENTS
    for u in range(N_EVENTS):
        labels[perm[u]] = [lane_of(u), level_of(u)]
    fabric = {
        "format": PUBLIC_FABRIC_FORMAT,
        "intervention_id": perm[e_star],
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
        edges_p = base["edges"]
        sym_p = base["sym"]
        e_star = base["e_star"]

        edges_r = swap_reattach(edges_p, tstar)
        sym_r = sym_p
        sym_s = value_shuffle_symbols(sym_p, tstar, seed_text)
        edges_s = edges_p
        edges_i = random_typed_switches(edges_p, sym_p, tstar, seed_text)
        sym_i = sym_p

        # ---------------- exact construction checks ----------------
        prop_p = properties(edges_p, sym_p, e_star)
        prop_r = properties(edges_r, sym_r, e_star)
        prop_s = properties(edges_s, sym_s, e_star)
        prop_i = properties(edges_i, sym_i, e_star)

        if not prop_p["continuity"]:
            raise AssertionError("P must have object continuity")
        if prop_r["continuity"]:
            raise AssertionError("R must break object continuity")
        if prop_r["a2"] != prop_p["a2"] or prop_r["a2"] <= 0:
            raise AssertionError("R must preserve e* type-2 ancestry")
        if prop_p["d2"] != T - tstar:
            raise AssertionError("P d2 must equal T - t*")
        if prop_r["d2"] != 0:
            raise AssertionError("R must have no type-2 descendant of e*")
        if prop_p["pre2"] != prop_r["pre2"] or prop_p["post2"] != prop_r["post2"]:
            raise AssertionError("P/R must match pre2/post2 counts")
        if prop_p["sym_hist"] != prop_r["sym_hist"]:
            raise AssertionError("P/R symbol histograms must match")
        if prop_p["level_sym"] != prop_r["level_sym"]:
            raise AssertionError("P/R per-level symbol census must match")
        if prop_p["edge_type"] != prop_r["edge_type"]:
            raise AssertionError("P/R edge-type census must match")
        if prop_p["indeg_vector"] != prop_r["indeg_vector"] or \
                prop_p["outdeg_vector"] != prop_r["outdeg_vector"]:
            raise AssertionError("P/R per-node degrees must match")
        if not verify_untyped_iso(edges_p, edges_r, tstar):
            raise AssertionError("explicit untyped isomorphism failed")
        if prop_p["typed_2to2"] == prop_r["typed_2to2"]:
            raise AssertionError("typed invariant must distinguish P/R")
        if prop_p["sym_hist"] != prop_s["sym_hist"]:
            raise AssertionError("P/S symbol histograms must match")
        if prop_p["level_sym"] != prop_s["level_sym"]:
            raise AssertionError("P/S per-level symbol census must match")
        if prop_p["edge_type"] == prop_s["edge_type"]:
            raise AssertionError("P/S edge-type census must differ")
        if prop_p["indeg_vector"] != prop_s["indeg_vector"] or \
                prop_p["outdeg_vector"] != prop_s["outdeg_vector"]:
            raise AssertionError("P/S per-node degrees must match")
        if prop_p["sym_hist"] != prop_i["sym_hist"] or \
                prop_p["edge_type"] != prop_i["edge_type"] or \
                prop_p["level_sym"] != prop_i["level_sym"] or \
                prop_p["indeg_vector"] != prop_i["indeg_vector"] or \
                prop_p["outdeg_vector"] != prop_i["outdeg_vector"]:
            raise AssertionError("P/I radius-1 census must match")
        if prop_i["n_edges"] != prop_p["n_edges"]:
            raise AssertionError("P/I edge count must match")

        symdiff = edge_symdiff_fraction(edges_p, edges_r)
        if len(edges_p ^ edges_r) != 4:
            raise AssertionError("reattachment must change exactly 2 edges")

        variants = [
            ("P", edges_p, sym_p, prop_p, symdiff),
            ("R", edges_r, sym_r, prop_r, symdiff),
            ("S", edges_s, sym_s, prop_s, edge_symdiff_fraction(edges_p, edges_s)),
            ("I", edges_i, sym_i, prop_i, edge_symdiff_fraction(edges_p, edges_i)),
        ]
        for cls, edges, sym, prop, sd in variants:
            example, labels = make_public_example(
                edges, sym, e_star, salt_hex, split, canonical_index)
            public_id = example["public_id"]
            examples.append(example)
            truth_records[public_id] = {
                "format": TRUTH_FORMAT,
                "split": split,
                "class": cls,
                "source_index": idx,
                "pair_index": idx,
                "tstar": tstar,
                "canonical_index": canonical_index,
                "continuity": prop["continuity"],
                "a2": prop["a2"],
                "d2": prop["d2"],
                "pre2": prop["pre2"],
                "post2": prop["post2"],
                "p2_232": prop["p2_232"],
                "typed_2to2": prop["typed_2to2"],
                "n_events": prop["n_events"],
                "n_edges": prop["n_edges"],
                "n_sources": prop["n_sources"],
                "n_sinks": prop["n_sinks"],
                "level_hist": prop["level_hist"],
                "sym_hist": prop["sym_hist"],
                "level_sym": prop["level_sym"],
                "edge_type": prop["edge_type"],
                "edge_symdiff_vs_P": sd,
                "intervention_label": [0, tstar],
                "labels": labels,
                "checks": {
                    "P_continuity": prop_p["continuity"],
                    "R_continuity": prop_r["continuity"],
                    "untyped_isomorphism_P_R": True,
                    "typed_invariant_differs_P_R":
                        prop_p["typed_2to2"] != prop_r["typed_2to2"],
                    "radius1_census_equal_P_I": True,
                },
            }
            canonical_index += 1

    # salted bundle order (Fisher-Yates by SHA-256(salt)-seeded RNG)
    order_rng = random.Random(seed_int(f"{TOKEN_DOMAIN}|{salt_hex}|{split}|bundle_order"))
    order_rng.shuffle(examples)
    public_bundle = {
        "format": PUBLIC_BUNDLE_FORMAT,
        "examples": examples,
    }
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
    ap = argparse.ArgumentParser(description="W8-H generator")
    ap.add_argument("--split", choices=["dev", "eval"], required=True)
    ap.add_argument("--out-public", required=True)
    ap.add_argument("--out-truth", required=True)
    ap.add_argument("--salt-hex", default=None)
    args = ap.parse_args()
    salt_hex = args.salt_hex or os.environ.get("W8H_SALT_HEX")
    if not salt_hex:
        raise SystemExit("W8H_SALT_HEX env or --salt-hex is required")
    salt_hex = validate_salt_hex(salt_hex)
    public_bundle, truth = generate_split(args.split, salt_hex)
    write_json(Path(args.out_public), public_bundle)
    write_json(Path(args.out_truth), truth)


if __name__ == "__main__":
    main()
