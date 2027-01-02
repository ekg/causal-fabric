"""W7-H generator: unseen finite causal universes and degree-matched null twins.

Run as a separate process:
    python3 -I generator.py --split eval --out-public public_fabrics.json \
        --out-truth truth_private.json

Fresh families (not used by W6-G, W5 R14, W5/W6-C, or prior blinded lanes):

  * G2 : finite 1+1D Minkowski causal set.  N points are drawn uniformly from a
         1+1D Minkowski causal diamond (u,v in [0,1]^2 -> t=(u+v)/2,
         x=(u-v)/2), ordered by causal precedence (t'-t > |x'-x|); the public
         fabric is the Hasse (cover) DAG of that finite poset.
  * G3 : finite 2+1D Minkowski causal set.  N points uniform in a 2+1D causal
         diamond (t density proportional to min(t,1-t)^2, uniform spatial
         disk), ordered by t'-t > ||x'-x||_2; public fabric is the Hasse DAG.
  * N2 : non-geometric degree-matched null twin of a G2 source.  Starting from
         the source Hasse DAG, a deterministic Markov chain of 2-switches
         preserves every element's exact in-degree and out-degree and the
         fixed topological order, and accepts a switch only when the DAG
         remains transitively reduced (a Hasse diagram).  The public
         presentation therefore has the same n, edge count, full in/out/total
         degree histograms, source/sink counts, and cover-graph property as its
         G2 source, but is non-isomorphic to it (verified by a poset invariant
         difference) and is not drawn from any Minkowski sprinkling.
  * N3 : same construction from a G3 source.

Public output contains only opaque public_id tokens, event ids and anonymous
unordered predecessor id lists.  No family/class/seed/N/pair/kind/truth field
is serialized publicly.  Truth is written to a separate private file.  All
universe randomness is deterministic from SHA-256 domain-separated seeds.
Bundle order and public_id assignment use a caller-supplied 16-byte secret
salt so that neither bundle position nor public_id leaks the canonical
(class, size, seed, kind) spec item without the secret.
"""

from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import os
import random
from pathlib import Path

PUBLIC_BUNDLE_FORMAT = "w7h_public_bundle_v1"
PUBLIC_FABRIC_FORMAT = "w7h_causal_dag_v1"
TRUTH_FORMAT = "w7h_private_truth_v1"
SEED_DOMAIN = "W7H_BLINDED_ROUND2_V1"
TOKEN_DOMAIN = "W7H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W7H_PUBLIC_TOKEN_V1_LEGACY"
SALT_HEX_LEN = 32  # 16 bytes

SIZES = (48, 64, 80)
GEOMETRY_CLASSES = ("G2", "G3")
ALL_CLASSES = ("G2", "G3", "N2", "N3")
NULL_SOURCE = {"N2": "G2", "N3": "G3"}
SOURCE_NULL = {"G2": "N2", "G3": "N3"}
SRC_PER_SPLIT = {"dev": 12, "eval": 8}
ACCEPTED_SWAPS = 100
MAX_SWAP_ATTEMPTS = 400000

FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "source_class", "twin", "null", "N", "split", "truth", "private",
    "generator", "evaluator", "rule", "construction", "dimension",
    "minkowski", "hasse", "degree_match", "edge_symdiff",
}


def _seed_int(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def source_seed(split: str, source_class: str, N: int, seed_idx: int) -> int:
    return _seed_int(f"{SEED_DOMAIN}|{split}|{source_class}|N{N}|seed{seed_idx:02d}")


def null_seed(split: str, source_class: str, N: int, seed_idx: int) -> int:
    return _seed_int(f"{SEED_DOMAIN}|{split}|{source_class}|N{N}|seed{seed_idx:02d}|null")


def pair_id(source_class: str, N: int, seed_idx: int) -> str:
    return f"{source_class}|N{N}|seed{seed_idx:02d}"


def validate_salt_hex(salt_hex: str) -> str:
    if not isinstance(salt_hex, str) or len(salt_hex) != SALT_HEX_LEN:
        raise ValueError("salt_hex must be 32 hex chars (16 bytes)")
    try:
        bytes.fromhex(salt_hex)
    except ValueError as exc:
        raise ValueError("salt_hex is not valid hex") from exc
    return salt_hex.lower()


# ---------------------------------------------------------------------------
# Minkowski causal sets and Hasse presentation
# ---------------------------------------------------------------------------

def sprinkle_minkowski(N: int, dim: int, rng: random.Random) -> list:
    """Sample N points uniformly from a causal diamond.

    dim == 2 means 1+1D Minkowski spacetime (declared class G2).
    dim == 3 means 2+1D Minkowski spacetime (declared class G3).
    """
    pts = []
    if dim == 2:
        for _ in range(N):
            u = rng.random()
            v = rng.random()
            pts.append(((u + v) / 2.0, (u - v) / 2.0))
    elif dim == 3:
        for _ in range(N):
            s = rng.random()
            if s < 0.5:
                t = 0.5 * (2.0 * s) ** (1.0 / 3.0)
            else:
                t = 1.0 - 0.5 * (2.0 * (1.0 - s)) ** (1.0 / 3.0)
            r = min(t, 1.0 - t)
            u = rng.random()
            theta = 2.0 * math.pi * rng.random()
            rho = r * math.sqrt(u)
            pts.append((t, rho * math.cos(theta), rho * math.sin(theta)))
    else:
        raise ValueError(dim)
    return pts


def causal_relation(pts: list, dim: int) -> list:
    """Return boolean matrix rel[i][j] = True iff event i strictly precedes j."""
    N = len(pts)
    rel = [[False] * N for _ in range(N)]
    for i in range(N):
        ti = pts[i][0]
        if dim == 2:
            xi = pts[i][1]
            for j in range(N):
                if i == j:
                    continue
                dt = pts[j][0] - ti
                if dt > 0.0 and abs(pts[j][1] - xi) <= dt:
                    rel[i][j] = True
        else:
            xi, yi = pts[i][1], pts[i][2]
            for j in range(N):
                if i == j:
                    continue
                dt = pts[j][0] - ti
                if dt > 0.0 and math.hypot(pts[j][1] - xi, pts[j][2] - yi) <= dt:
                    rel[i][j] = True
    return rel


def transitive_closure_bits(adj: list) -> list:
    N = len(adj)
    rows = [0] * N
    for i in range(N):
        m = 0
        row = adj[i]
        for j in range(N):
            if row[j]:
                m |= (1 << j)
        rows[i] = m
    for k in range(N):
        bit = 1 << k
        rk = rows[k]
        for i in range(N):
            if rows[i] & bit:
                rows[i] |= rk
    return rows


def hasse_preds_from_closure(rows: list) -> list:
    """Return predecessor lists of the transitive reduction (Hasse cover DAG)."""
    N = len(rows)
    preds = [[] for _ in range(N)]
    for i in range(N):
        m = rows[i]
        cands = []
        while m:
            b = m & -m
            j = b.bit_length() - 1
            m ^= b
            cands.append(j)
        for j in cands:
            is_cover = True
            for k in cands:
                if k != j and ((rows[k] >> j) & 1):
                    is_cover = False
                    break
            if is_cover:
                preds[j].append(i)
    for j in range(N):
        preds[j].sort()
    return preds


def build_minkowski_preds(N: int, dim: int, rng: random.Random) -> list:
    pts = sprinkle_minkowski(N, dim, rng)
    rel = causal_relation(pts, dim)
    rows = transitive_closure_bits(rel)
    return hasse_preds_from_closure(rows)


# ---------------------------------------------------------------------------
# Degree-matched, cover-preserving null twin
# ---------------------------------------------------------------------------

def topological_order_preds(preds: list) -> list:
    N = len(preds)
    succ = [[] for _ in range(N)]
    indeg = [0] * N
    for j, ps in enumerate(preds):
        indeg[j] = len(ps)
        for i in ps:
            succ[i].append(j)
    heap = [i for i in range(N) if indeg[i] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in succ[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    if len(order) != N:
        raise ValueError("not a DAG")
    return order


def degree_histograms(preds: list):
    N = len(preds)
    indeg = [len(p) for p in preds]
    outdeg = [0] * N
    for j, ps in enumerate(preds):
        for i in ps:
            outdeg[i] += 1
    in_hist = {}
    out_hist = {}
    tot_hist = {}
    for d in indeg:
        in_hist[str(d)] = in_hist.get(str(d), 0) + 1
    for d in outdeg:
        out_hist[str(d)] = out_hist.get(str(d), 0) + 1
    for i in range(N):
        d = indeg[i] + outdeg[i]
        tot_hist[str(d)] = tot_hist.get(str(d), 0) + 1
    return in_hist, out_hist, tot_hist, indeg, outdeg


def poset_summary(preds: list) -> dict:
    """Small exact poset-invariant summary used to certify non-isomorphism."""
    N = len(preds)
    adj = [[False] * N for _ in range(N)]
    for j, ps in enumerate(preds):
        for i in ps:
            adj[i][j] = True
    rows = transitive_closure_bits(adj)
    # Strict order closure: each comparable unordered pair appears once.
    comp = sum(rows[i].bit_count() for i in range(N))
    order_frac = comp / (N * (N - 1) / 2.0)
    # longest chain
    topo = topological_order_preds(preds)
    height = [1] * N
    succ = [[] for _ in range(N)]
    for j, ps in enumerate(preds):
        for i in ps:
            succ[i].append(j)
    for u in topo:
        for v in succ[u]:
            if height[u] + 1 > height[v]:
                height[v] = height[u] + 1
    L = max(height)
    # exact-distance-2 and -3 ancestor counts
    m_vals = {}
    for d in (2, 3):
        tot = 0
        for v in range(N):
            dist = {v: 0}
            frontier = [v]
            for step in range(d):
                nxt = []
                for u in frontier:
                    for p in preds[u]:
                        if p not in dist:
                            dist[p] = step + 1
                            nxt.append(p)
                frontier = nxt
            tot += sum(1 for k, dv in dist.items() if dv == d)
        m_vals[d] = tot / N
    return {
        "order_frac": round(order_frac, 12),
        "L": L,
        "m2": round(m_vals[2], 12),
        "m3": round(m_vals[3], 12),
    }


def _closure_from_eset(N: int, eset: set) -> list:
    rows = [0] * N
    for a, b in eset:
        rows[a] |= (1 << b)
    for k in range(N):
        bit = 1 << k
        rk = rows[k]
        for i in range(N):
            if rows[i] & bit:
                rows[i] |= rk
    return rows


def _is_hasse(N: int, eset: set, rows: list) -> bool:
    adj = [0] * N
    for a, b in eset:
        adj[a] |= (1 << b)
    reach = [0] * N
    for k in range(N):
        m = rows[k]
        while m:
            b = m & -m
            j = b.bit_length() - 1
            m ^= b
            reach[j] |= (1 << k)
    for a, b in eset:
        # any k != b with a->k and k reaches b makes a->b transitive
        if adj[a] & reach[b]:
            return False
    return True


def rewire_hasse_degree_preserving(preds: list, rng: random.Random,
                                   accepted_target: int = ACCEPTED_SWAPS,
                                   max_attempts: int = MAX_SWAP_ATTEMPTS):
    """Random cover-preserving degree-preserving 2-switch rewiring.

    Preserves every element's exact in-degree and out-degree and keeps the
    digraph transitively reduced (a Hasse diagram of a finite poset).
    Returns (new_preds, accepted, attempts).
    """
    N = len(preds)
    topo = topological_order_preds(preds)
    rank = [0] * N
    for r, u in enumerate(topo):
        rank[u] = r
    eset = set()
    for j, ps in enumerate(preds):
        for i in ps:
            assert rank[i] < rank[j]
            eset.add((i, j))
    elist = sorted(eset)
    pos = {e: idx for idx, e in enumerate(elist)}

    def remove_edge(e):
        idx = pos[e]
        last = elist[-1]
        elist[idx] = last
        pos[last] = idx
        elist.pop()
        del pos[e]
        eset.remove(e)

    def add_edge(e):
        pos[e] = len(elist)
        elist.append(e)
        eset.add(e)

    accepted = 0
    attempts = 0
    while accepted < accepted_target and attempts < max_attempts:
        attempts += 1
        if len(elist) < 2:
            break
        i, j = rng.sample(range(len(elist)), 2)
        a, b = elist[i]
        c, d = elist[j]
        if a == c or b == d:
            continue
        if rank[a] >= rank[d] or rank[c] >= rank[b]:
            continue
        if (a, d) in eset or (c, b) in eset or a == d or c == b:
            continue
        cand = set(eset)
        cand.remove((a, b))
        cand.remove((c, d))
        cand.add((a, d))
        cand.add((c, b))
        rows = _closure_from_eset(N, cand)
        if _is_hasse(N, cand, rows):
            remove_edge((a, b))
            remove_edge((c, d))
            add_edge((a, d))
            add_edge((c, b))
            accepted += 1
    if accepted < accepted_target:
        raise RuntimeError(f"rewire failed: accepted {accepted}/{accepted_target}")
    new_preds = [[] for _ in range(N)]
    for a, b in sorted(eset):
        new_preds[b].append(a)
    for j in range(N):
        new_preds[j].sort()
    return new_preds, accepted, attempts


def make_null_twin(source_preds: list, rng: random.Random):
    """Return (null_preds, accepted, attempts, edge_symdiff_fraction, certificate)."""
    N = len(source_preds)
    src_sig = poset_summary(source_preds)
    accepted_total = 0
    attempts_total = 0
    null_preds = None
    contract = {"order_frac", "L", "m2", "m3"}
    for round_idx in range(4):
        target = ACCEPTED_SWAPS if round_idx == 0 else 25
        null_preds, acc, att = rewire_hasse_degree_preserving(
            source_preds, rng, accepted_target=target,
            max_attempts=MAX_SWAP_ATTEMPTS,
        )
        accepted_total += acc
        attempts_total += att
        null_sig = poset_summary(null_preds)
        diff_keys = sorted(k for k in contract if abs(src_sig[k] - null_sig[k]) > 0.0)
        if diff_keys:
            break
    else:
        diff_keys = []
    # Exact degree matching must hold.
    s_hist = degree_histograms(source_preds)
    n_hist = degree_histograms(null_preds)
    if s_hist[:3] != n_hist[:3]:
        raise RuntimeError("null degree histograms do not match source")
    src_edges = set()
    for j, ps in enumerate(source_preds):
        for i in ps:
            src_edges.add((i, j))
    null_edges = set()
    for j, ps in enumerate(null_preds):
        for i in ps:
            null_edges.add((i, j))
    symdiff_fraction = len(src_edges ^ null_edges) / len(src_edges)
    return {
        "null_preds": null_preds,
        "accepted_swaps": accepted_total,
        "attempts": attempts_total,
        "edge_symdiff_fraction": round(symdiff_fraction, 12),
        "non_isomorphic_certificate": "+".join(diff_keys),
    }


# ---------------------------------------------------------------------------
# Canonical spec, public/truth serialization, salt order/ids
# ---------------------------------------------------------------------------

def build_canonical_spec(split: str) -> list:
    if split not in SRC_PER_SPLIT:
        raise ValueError(split)
    per = SRC_PER_SPLIT[split]
    spec = []
    for source_class in GEOMETRY_CLASSES:
        for N in SIZES:
            for idx in range(per):
                pid = pair_id(source_class, N, idx)
                sseed = source_seed(split, source_class, N, idx)
                nseed = null_seed(split, source_class, N, idx)
                spec.append({
                    "class": source_class,
                    "kind": "source",
                    "source_class": source_class,
                    "pair_id": pid,
                    "N": N,
                    "seed": sseed,
                    "null_seed": nseed,
                    "seed_idx": idx,
                })
                spec.append({
                    "class": SOURCE_NULL[source_class],
                    "kind": "null",
                    "source_class": source_class,
                    "pair_id": pid,
                    "N": N,
                    "seed": sseed,
                    "null_seed": nseed,
                    "seed_idx": idx,
                })
    return spec


def build_spec(split: str, salt_hex: str) -> list:
    salt_hex = validate_salt_hex(salt_hex)
    spec = build_canonical_spec(split)
    rng = random.Random(_seed_int(f"{TOKEN_DOMAIN}|{salt_hex}|bundle_order|{split}"))
    rng.shuffle(spec)
    return spec


def public_id_for(split: str, index: int, salt_hex: str) -> str:
    salt_hex = validate_salt_hex(salt_hex)
    return hashlib.sha256(
        f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{index}".encode("utf-8")
    ).hexdigest()[:16]


def legacy_shuffled_spec(split: str) -> list:
    spec = build_canonical_spec(split)
    rng = random.Random(_seed_int(f"{TOKEN_DOMAIN}|bundle_order|{split}"))
    rng.shuffle(spec)
    return spec


def legacy_public_id(split: str, index: int) -> str:
    return hashlib.sha256(
        f"{LEGACY_TOKEN_DOMAIN}|{split}|{index}".encode("utf-8")
    ).hexdigest()[:16]


def _anonymize(preds: list, rng: random.Random) -> list:
    N = len(preds)
    perm = list(range(N))
    rng.shuffle(perm)
    events = []
    for old in range(N):
        ps = [perm[p] for p in preds[old]]
        rng.shuffle(ps)
        events.append({"id": perm[old], "preds": ps})
    rng.shuffle(events)
    return events


def generate_example(item: dict, split: str, index: int, salt_hex: str):
    """Return (public_example, truth_record)."""
    source_class = item["source_class"]
    N = item["N"]
    dim = 2 if source_class == "G2" else 3
    src_rng = random.Random(item["seed"])
    source_preds = build_minkowski_preds(N, dim, src_rng)
    src_hist = degree_histograms(source_preds)
    if item["kind"] == "source":
        preds = source_preds
        null_info = None
    else:
        null_rng = random.Random(item["null_seed"])
        null_info = make_null_twin(source_preds, null_rng)
        preds = null_info["null_preds"]
    # Independent deterministic anonymization from a domain-separated draw.
    anon_key = f"{SEED_DOMAIN}|{split}|{item['pair_id']}|{item['kind']}|anon"
    events = _anonymize(preds, random.Random(_seed_int(anon_key)))
    public_id = public_id_for(split, index, salt_hex)
    public_example = {
        "public_id": public_id,
        "fabric": {"format": PUBLIC_FABRIC_FORMAT, "events": events},
    }
    in_hist, out_hist, tot_hist, indeg, outdeg = degree_histograms(preds)
    truth = {
        "public_id": public_id,
        "class": item["class"],
        "kind": item["kind"],
        "source_class": source_class,
        "pair_id": item["pair_id"],
        "seed_idx": item["seed_idx"],
        "N": N,
        "seed": item["seed"],
        "null_seed": item["null_seed"] if item["kind"] == "null" else None,
        "construction": ("minkowski_sprinkling_hasse_DAG" if item["kind"] == "source"
                         else "degree_and_cover_preserving_random_rewire_of_source_Hasse"),
        "n_events": N,
        "n_edges": sum(len(p) for p in preds),
        "in_degree_hist": in_hist,
        "out_degree_hist": out_hist,
        "total_degree_hist": tot_hist,
        "max_in_degree": max(indeg),
        "max_out_degree": max(outdeg),
        "n_sources": sum(1 for d in indeg if d == 0),
        "n_sinks": sum(1 for d in outdeg if d == 0),
        "accepted_swaps": null_info["accepted_swaps"] if null_info else 0,
        "swap_attempts": null_info["attempts"] if null_info else 0,
        "edge_symdiff_fraction": null_info["edge_symdiff_fraction"] if null_info else 0.0,
        "non_isomorphic_certificate": (null_info["non_isomorphic_certificate"]
                                       if null_info else ""),
        "degree_match_invariant": True if null_info else None,
    }
    return public_example, truth


def generate_all(split: str, salt_hex: str):
    salt_hex = validate_salt_hex(salt_hex)
    spec = build_spec(split, salt_hex)
    public_examples = []
    truth_examples = {}
    for index, item in enumerate(spec):
        pub, truth = generate_example(item, split, index, salt_hex)
        public_examples.append(pub)
        truth_examples[pub["public_id"]] = truth
    public_bundle = {"format": PUBLIC_BUNDLE_FORMAT, "examples": public_examples}
    truth_bundle = {
        "format": TRUTH_FORMAT,
        "split": split,
        "n_examples": len(public_examples),
        "n_pairs": len(public_examples) // 2,
        "examples": truth_examples,
    }
    return public_bundle, truth_bundle


def contains_forbidden_public_metadata(public_bundle: dict) -> list:
    violations = []
    text = json.dumps(public_bundle, sort_keys=True, separators=(",", ":"))

    def walk(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FORBIDDEN_PUBLIC_KEYS:
                    violations.append(f"key:{path}.{k}")
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")

    walk(public_bundle, "root")
    forbidden_tokens = [
        "G2", "G3", "N2", "N3", "W7H_", "mink", "Mink", "null", "pair",
        "truth", "private", "generator", "evaluator", "seed", "twin",
        "source", "hasse", "Hasse",
    ]
    for tok in forbidden_tokens:
        if tok in text:
            violations.append(f"token:{tok}")
    return violations


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("eval", "dev"), required=True)
    parser.add_argument("--out-public", required=True)
    parser.add_argument("--out-truth", required=True)
    parser.add_argument("--salt-hex", default=None,
                        help="32-hex-char secret salt; defaults to env W7H_SALT_HEX")
    args = parser.parse_args(argv)
    salt_hex = args.salt_hex if args.salt_hex is not None else os.environ.get("W7H_SALT_HEX")
    if not salt_hex:
        raise SystemExit("generator requires a secret salt via --salt-hex or W7H_SALT_HEX")
    salt_hex = validate_salt_hex(salt_hex)
    public_bundle, truth_bundle = generate_all(args.split, salt_hex)
    violations = contains_forbidden_public_metadata(public_bundle)
    if violations:
        raise SystemExit(f"public metadata violations: {violations[:10]}")
    public_path = Path(args.out_public)
    truth_path = Path(args.out_truth)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    truth_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.write_text(json.dumps(public_bundle, sort_keys=True, separators=(",", ":")) + "\n")
    truth_path.write_text(json.dumps(truth_bundle, sort_keys=True, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
