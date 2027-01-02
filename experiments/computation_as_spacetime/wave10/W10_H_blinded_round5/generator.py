"""W10-H generator: unseen turnover-assembly fabrics and matched pairing controls.

Run as a separate process:
    python3 -I generator.py --split eval --out-public public_fabrics.json \
        --out-truth truth_private.json

Fresh carrier (not used by W5 / W6-G / W7-H / W8-H / W9-H):

  A universe is a finite *turnover-assembly fabric*: a DAG on N = 70 + 2*tail_len
  events (tail_len in {2,3,4}; N in {74,76,78}).  Every event emits one opaque
  type symbol sym in {0,1,2,3,4}.  There are no lanes, no layers, no lattice and
  no Minkowski embedding.  The core consists of four untyped-isomorphic
  *turnover arms* plus two product slots f* and b* with identical typed
  replacement tails; a seeded irregular random background assembly/decay DAG is
  causally isolated from the core but contributes global census noise.

  An arm is the 5-event untyped diamond-with-tail shape
        o -> d, o -> u, d -> v (sink), d -> r, u -> r
  (o source; v a decay/waste sink child of d; r the arm endpoint feeding a
  product).
  The four arm typed profiles (o, d, v, u, r) are pairwise distinct:
        arm 0 : (1, 2, 0, 4, 2)   complete repair motif: old type-2 token d,
                                  type-0 decay waste child v, type-4 template u,
                                  type-2 repaired token r with preds {d,u}
        arm 1 : (1, 3, 0, 4, 2)   decayed but old token is type 3 (not type-2)
        arm 2 : (1, 2, 3, 4, 2)   type-2 old token but no type-0 decay sink
        arm 3 : (1, 2, 0, 3, 2)   decayed type-2 token but template type 3
  All arm endpoints r have symbol 2.  Products f* and b* have symbol 2 and
  identical typed tails.

  Declared classes (derived from each seeded source skeleton + arm symbols):
    C_closed   : f* receives arms 0 and 1; b* receives arms 2 and 3.
                 Truth repair_continuity(f*) = True (repair motif arm 0 is in
                 f*'s causal past; its decayed branch v0 lies outside that past).
    X_swap     : C skeleton/symbols with one pairing swap of arms 0 and 2 at the
                 product layer: f* receives arms 2 and 1; the repair motif arm 0
                 is still present but paired to b*.  Truth False for f*.
    D_shuffle  : C skeleton with arm symbols shuffled role-wise across arms
                 (retry until the directed edge-type census differs).  Preserves
                 role symbol histograms and all degrees; mixes repair truth.
    M_switch   : C skeleton/symbols with K=2 random pair-swaps of arm endpoint
                 targets.  Preserves symbol histogram, degrees, radius-1 typed
                 census, 2-path/star censuses and all-length typed walk counts;
                 mixes repair truth.

  The truth predicate repair_continuity(f*) is: there exists an ancestor r of f*
  with sym[r] == 2 and predecessors d,u with sym[d] == 2, sym[u] == 4, and a
  successor v of d with sym[v] == 0 that is NOT in anc(f*) union {f*} (the decay
  branch leaves the object's causal past; the type-2 lineage continues through
  the repair).  Truth depends on an out-of-past decay child of a past ancestor.

  Public output contains only opaque public_id tokens, the marked focus id and
  anonymous event records {id, preds, sym}.  No class, seed, pair, source,
  tail, split, truth or generator field is serialized.  Truth goes to a
  separate private file.  Universe randomness is deterministic from SHA-256
  domain-separated seeds; bundle order and public_id assignment use a
  caller-supplied 16-byte secret salt.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import random
from pathlib import Path

PUBLIC_BUNDLE_FORMAT = "w10h_public_bundle_v1"
PUBLIC_FABRIC_FORMAT = "w10h_turnover_assembly_v1"
TRUTH_FORMAT = "w10h_private_truth_v1"
SEED_DOMAIN = "W10H_BLINDED_ROUND5_V1"
TOKEN_DOMAIN = "W10H_PUBLIC_TOKEN_v1"
SALT_HEX_LEN = 32

SYMBOLS = 5
S = SYMBOLS
BG_EVENTS = 48
TAIL_CHOICES = (2, 3, 4)
CLASSES = ("C", "X", "D", "M")
CLASS_ORDER = CLASSES
SRC_PER_SPLIT = {"dev": 24, "eval": 40}
TYPED_SWITCHES = 2

ROLES = ("o", "d", "v", "u", "r")  # 0..4 within an arm
ARM_PROFILES = [
    (1, 2, 0, 4, 2),
    (1, 3, 0, 4, 2),
    (1, 2, 3, 4, 2),
    (1, 2, 0, 3, 2),
]
FOCUS = 20          # arm nodes are 0..19
SHADOW = 21
TAIL_BASE = 22
FOCUS_TAIL = 0
SHADOW_TAIL = 1
BG_SYMBOL_POOL = (0, 1, 1, 2, 2, 3, 3, 4)
BG_PRED_CHOICES = (0, 1, 1, 1, 2, 2)

FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "arm", "role", "decay", "repair", "motif",
    "switch", "shuffle", "tail", "shadow",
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


def arm_node(arm: int, role: int) -> int:
    return arm * 5 + role


def tail_node(product: int, i: int, tail_len: int) -> int:
    return TAIL_BASE + product * tail_len + i


def bg_base(tail_len: int) -> int:
    return TAIL_BASE + 2 * tail_len


def n_events(tail_len: int) -> int:
    return bg_base(tail_len) + BG_EVENTS


def tail_len_for_index(idx: int) -> int:
    return TAIL_CHOICES[idx % len(TAIL_CHOICES)]


def source_seed_text(split: str, idx: int) -> str:
    return f"{SEED_DOMAIN}|{split}|seed{idx:03d}"


# ---------------------------------------------------------------------------
# Universe construction
# ---------------------------------------------------------------------------

def build_universe(seed_text: str, tail_len: int) -> dict:
    """Deterministically build a C_closed universe (skeleton + symbols)."""
    rng = random.Random(seed_int(seed_text))
    n = n_events(tail_len)
    edges = set()
    sym = {}

    # four turnover arms (untyped claw-with-merge)
    for a in range(4):
        o, d, v, u, r = (arm_node(a, k) for k in range(5))
        edges.add((o, d))
        edges.add((o, u))
        edges.add((d, v))
        edges.add((d, r))
        edges.add((u, r))
        for k in range(5):
            sym[arm_node(a, k)] = ARM_PROFILES[a][k]

    # products and identical typed tails (both products symbol 2)
    sym[FOCUS] = 2
    sym[SHADOW] = 2
    tail_types = [rng.choice((0, 1, 2, 3, 4)) for _ in range(tail_len)]
    for product, which in ((FOCUS, FOCUS_TAIL), (SHADOW, SHADOW_TAIL)):
        prev = product
        for i in range(tail_len):
            node = tail_node(which, i, tail_len)
            edges.add((prev, node))
            sym[node] = tail_types[i]
            prev = node

    # C pairing: f* <- arms 0,1 ; b* <- arms 2,3
    edges.add((arm_node(0, 4), FOCUS))
    edges.add((arm_node(1, 4), FOCUS))
    edges.add((arm_node(2, 4), SHADOW))
    edges.add((arm_node(3, 4), SHADOW))

    # seeded irregular background assembly/decay DAG, causally isolated
    base = bg_base(tail_len)
    bg_nodes = list(range(base, base + BG_EVENTS))
    for i, node in enumerate(bg_nodes):
        k = rng.choice(BG_PRED_CHOICES)
        k = min(k, i)
        if k > 0:
            for p in rng.sample(bg_nodes[:i], k):
                edges.add((p, node))
        sym[node] = rng.choice(BG_SYMBOL_POOL)

    return {
        "edges": edges,
        "sym": sym,
        "focus": FOCUS,
        "shadow": SHADOW,
        "tail_len": tail_len,
        "n": n,
    }


def edges_for_targets(base_edges: set, targets: list, tail_len: int) -> set:
    """Replace the four arm-endpoint -> product edges by targets[a] in {0,1}."""
    out = set(base_edges)
    products = (FOCUS, SHADOW)
    for a in range(4):
        out.discard((arm_node(a, 4), FOCUS))
        out.discard((arm_node(a, 4), SHADOW))
    for a in range(4):
        out.add((arm_node(a, 4), products[targets[a]]))
    return out


def class_X_edges(base: dict) -> set:
    """X_swap: exchange the pairing of arms 0 and 2 (targets [0,0,1,1]->[1,0,0,1])."""
    targets = [1, 0, 0, 1]
    return edges_for_targets(base["edges"], targets, base["tail_len"])


def class_M_edges(base: dict, seed_text: str) -> set:
    """M_switch: K=2 random pair-swaps of arm endpoint targets."""
    rng = random.Random(seed_int(seed_text + "|M_switch"))
    targets = [0, 0, 1, 1]
    for _ in range(TYPED_SWITCHES):
        a, b = rng.sample(range(4), 2)
        targets[a], targets[b] = targets[b], targets[a]
    return edges_for_targets(base["edges"], targets, base["tail_len"])


def class_D_symbols(base: dict, seed_text: str) -> dict:
    """D_shuffle: randomly permute the four arm typed profiles among arms, then
    swap two non-endpoint arm symbols of different type so the directed
    edge-type census differs.  Preserves symbol histogram and all degrees;
    mixes repair truth (motif arm may land on f* or b*) and breaks census."""
    rng = random.Random(seed_int(seed_text + "|D_shuffle"))
    base_edges = base["edges"]
    base_sym = base["sym"]
    base_census = edge_type_census(base_edges, base_sym)
    order = [0, 1, 2, 3]
    rng.shuffle(order)
    sym = dict(base_sym)
    for arm in range(4):
        src_arm = order[arm]
        for k in range(5):
            sym[arm_node(arm, k)] = base_sym[arm_node(src_arm, k)]
    # break the edge-type census with a symbol transposition among non-r roles
    non_r = [arm_node(a, k) for a in range(4) for k in range(4)]
    for _attempt in range(500):
        i, j = rng.sample(range(len(non_r)), 2)
        v1, v2 = non_r[i], non_r[j]
        if sym[v1] == sym[v2]:
            continue
        trial = dict(sym)
        trial[v1], trial[v2] = trial[v2], trial[v1]
        if edge_type_census(base_edges, trial) != base_census:
            return trial
    raise AssertionError("D shuffle failed to change edge-type census")


# ---------------------------------------------------------------------------
# Graph utilities
# ---------------------------------------------------------------------------

def adjacency(edges: set, n: int):
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for p, c in edges:
        if not (0 <= p < n and 0 <= c < n) or p == c:
            raise AssertionError("bad edge")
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


def topo_order(preds, succ, n: int):
    indeg = [len(preds[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    order = []
    while avail:
        avail.sort()
        u = avail.pop(0)
        order.append(u)
        for v in succ[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    if len(order) != n:
        raise AssertionError("fabric is cyclic")
    return order


def edge_type_census(edges: set, sym: dict) -> list:
    c = [0] * (S * S)
    for p, c2 in edges:
        c[sym[p] * S + sym[c2]] += 1
    return c


def p2_census(edges: set, sym: dict, n: int) -> list:
    preds, succ = adjacency(edges, n)
    out = [0] * (S ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                out[sym[u] * S * S + sym[v] * S + sym[w]] += 1
    return out


def star_census(edges: set, sym: dict, n: int) -> list:
    preds, succ = adjacency(edges, n)
    out = [0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                out[a * S * S + sym[v] * S + c] += 1
    return out


def walk_census(edges: set, sym: dict, n: int) -> dict:
    """Exact typed walk counts by (length, start symbol, end symbol), all lengths."""
    preds, succ = adjacency(edges, n)
    order = topo_order(preds, succ, n)
    dp_len = [1] * n
    for u in reversed(order):
        best = 0
        for v in succ[u]:
            if dp_len[v] > best:
                best = dp_len[v]
        dp_len[u] = best + 1
    max_len = max(dp_len) - 1
    # dp[u][s] = walks of current length starting at symbol s and ending at u
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    counts = {}
    totals = {}
    for L in range(1, max_len + 1):
        ndp = [[0] * S for _ in range(n)]
        for u in range(n):
            row = dp[u]
            if not any(row):
                continue
            for v in succ[u]:
                nrow = ndp[v]
                for s in range(S):
                    nrow[s] += row[s]
        dp = ndp
        mat = [0] * (S * S)
        for v in range(n):
            t = sym[v]
            for s in range(S):
                mat[s * S + t] += dp[v][s]
        counts[L] = mat
        totals[L] = sum(mat)
    return {"max_len": max_len, "counts": counts, "totals": totals}


def wl_distinguishes(edges_a, sym_a, n_a, edges_b, sym_b, n_b, max_iter=8):
    """Shared-vocabulary directed typed 1-WL on the disjoint union."""
    n = n_a + n_b
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for p, c in edges_a:
        preds[c].append(p)
        succ[p].append(c)
    for p, c in edges_b:
        preds[c + n_a].append(p + n_a)
        succ[p + n_a].append(c + n_a)
    syms = [sym_a[i] for i in range(n_a)] + [sym_b[i] for i in range(n_b)]
    col = list(syms)
    # compress initial colours (shared vocabulary: same symbol -> same colour)
    vocab = {v: i for i, v in enumerate(sorted(set(col)))}
    col = [vocab[c] for c in col]
    first_diff = None
    if hist(col[:n_a], 0) != hist(col[n_a:], 0):
        first_diff = 0
    max_seen_iter = 0
    for it in range(1, max_iter + 1):
        sigs = []
        for v in range(n):
            sigs.append((col[v],
                         tuple(sorted(col[u] for u in preds[v])),
                         tuple(sorted(col[u] for u in succ[v]))))
        uniq = {sig: i for i, sig in enumerate(sorted(set(sigs)))}
        newcol = [uniq[sig] for sig in sigs]
        if newcol == col:
            max_seen_iter = it
            break
        col = newcol
        max_seen_iter = it
        if first_diff is None and hist(col[:n_a], 0) != hist(col[n_a:], 0):
            first_diff = it
    return first_diff is not None, first_diff, max_seen_iter


def hist(colours, _unused):
    c = collections.Counter(colours)
    return tuple(sorted(c.items()))


def truth_predicate(edges: set, sym: dict, focus: int, n: int) -> bool:
    """repair_continuity(focus): type-2 ancestor repaired via type-4 template with
    a type-0 decay child leaving the focus causal past."""
    preds, succ = adjacency(edges, n)
    anc = reach(preds, focus)
    for r in anc:
        if sym[r] != 2:
            continue
        ps = preds[r]
        for d in ps:
            if sym[d] != 2:
                continue
            for u in ps:
                if u == d or sym[u] != 4:
                    continue
                for v in succ[d]:
                    if sym[v] == 0 and v != r and v not in anc and v != focus:
                        return True
    return False


def motif_in_past(edges: set, sym: dict, focus: int, n: int) -> bool:
    return truth_predicate(edges, sym, focus, n)


# ---------------------------------------------------------------------------
# Exact truth-side checks for a source
# ---------------------------------------------------------------------------

def validate_source(base: dict, edges_c: set, edges_x: set, edges_m: set,
                    sym_d: dict, seed_text: str) -> None:
    n = base["n"]
    sym = base["sym"]
    focus = FOCUS
    tail_len = base["tail_len"]

    # truth flip
    t_c = truth_predicate(edges_c, sym, focus, n)
    t_x = truth_predicate(edges_x, sym, focus, n)
    t_b_x = truth_predicate(edges_x, sym, SHADOW, n)
    if not (t_c is True and t_x is False and t_b_x is True):
        raise AssertionError("truth flip invariant failed")

    # same untyped degree vectors and census
    def degrees(e):
        preds, succ = adjacency(e, n)
        return ([len(preds[i]) for i in range(n)],
                [len(succ[i]) for i in range(n)])

    deg_c = degrees(edges_c)
    deg_x = degrees(edges_x)
    deg_m = degrees(edges_m)
    if deg_c != deg_x or deg_c != deg_m:
        raise AssertionError("degree vectors differ")
    if edge_type_census(edges_c, sym) != edge_type_census(edges_x, sym):
        raise AssertionError("edge census differs C/X")
    if edge_type_census(edges_c, sym) != edge_type_census(edges_m, sym):
        raise AssertionError("edge census differs C/M")
    if edge_type_census(edges_c, sym) == edge_type_census(edges_c, sym_d):
        raise AssertionError("D failed to break edge census")
    sym_hist = [sum(1 for v in range(n) if sym[v] == s) for s in range(S)]
    sym_hist_d = [sum(1 for v in range(n) if sym_d[v] == s) for s in range(S)]
    if sym_hist != sym_hist_d:
        raise AssertionError("D symbol hist differs")

    # p2 / star / walk censuses
    p2_c = p2_census(edges_c, sym, n)
    if p2_c != p2_census(edges_x, sym, n):
        raise AssertionError("p2 differs C/X")
    if p2_c != p2_census(edges_m, sym, n):
        raise AssertionError("p2 differs C/M")
    st_c = star_census(edges_c, sym, n)
    if st_c != star_census(edges_x, sym, n):
        raise AssertionError("star differs C/X")
    if st_c != star_census(edges_m, sym, n):
        raise AssertionError("star differs C/M")
    wc_c = walk_census(edges_c, sym, n)
    wc_x = walk_census(edges_x, sym, n)
    wc_m = walk_census(edges_m, sym, n)
    if wc_c != wc_x or wc_c != wc_m:
        raise AssertionError("walk census differs")

    # explicit untyped isomorphism tau (arm0 <-> arm2) fixing focus
    def tau(v):
        if v < 20:
            a, k = divmod(v, 5)
            if a == 0:
                return arm_node(2, k)
            if a == 2:
                return arm_node(0, k)
        return v

    if {tuple(sorted((tau(p), tau(c)))) for p, c in edges_x} != \
            {tuple(sorted((p, c))) for p, c in edges_c}:
        raise AssertionError("explicit untyped isomorphism failed")

    # induced typed ancestor subgraph equality (phi arm0->arm2, arm1 fixed)
    preds_c, _ = adjacency(edges_c, n)
    preds_x, _ = adjacency(edges_x, n)
    anc_c = reach(preds_c, focus)
    anc_x = reach(preds_x, focus)

    def phi(v):
        if v < 20 and v // 5 == 0:
            return arm_node(2, v % 5)
        if v < 20 and v // 5 == 2:
            return arm_node(0, v % 5)
        return v

    if {phi(v) for v in anc_c} != anc_x:
        raise AssertionError("ancestor sets not matched by phi")
    for v in anc_c:
        if sym[v] != sym[phi(v)]:
            raise AssertionError("ancestor symbol mismatch")
    edges_c_anc = {(phi(p), phi(c)) for p, c in edges_c
                   if p in anc_c and c in anc_c}
    edges_x_anc = {(p, c) for p, c in edges_x if p in anc_x and c in anc_x}
    if edges_c_anc != edges_x_anc:
        raise AssertionError("ancestor induced subgraph differs")

    # ancestor depth symbol-layer equality (multiset) C vs X
    def layer_hist(edges, focus_v):
        pr, _ = adjacency(edges, n)
        cur = {focus_v}
        out = []
        for _ in range(3):
            nxt = set()
            for vv in cur:
                nxt.update(pr[vv])
            out.append(tuple(sorted(sym[vv] for vv in nxt)))
            cur = nxt
        return tuple(out)

    if layer_hist(edges_c, focus) != layer_hist(edges_x, focus):
        raise AssertionError("anchor depth layers differ C/X")

    # exact 4-edge symmetric difference C vs X
    diff = edges_c ^ edges_x
    if len(diff) != 4:
        raise AssertionError(f"C/X symmetric difference {len(diff)} != 4")

    # D preserves degrees
    deg_d = degrees(edges_c)  # skeleton unchanged; symbols only
    if deg_c != deg_d:
        raise AssertionError("D skeleton degrees changed")

    # 1-WL distinguishes C vs X (assert only; recorded by evaluator)
    ok_wl, _, _ = wl_distinguishes(edges_c, sym, n, edges_x, sym, n)
    if not ok_wl:
        raise AssertionError("1-WL failed to distinguish C/X")


# ---------------------------------------------------------------------------
# Split generation
# ---------------------------------------------------------------------------

def build_split(split: str, salt_hex: str) -> tuple:
    n_src = SRC_PER_SPLIT[split]
    records = {}
    public_examples = []
    for src in range(n_src):
        tail_len = tail_len_for_index(src)
        seed_text = source_seed_text(split, src)
        base = build_universe(seed_text, tail_len)
        n = base["n"]
        sym_c = base["sym"]
        edges_c = base["edges"]
        edges_x = class_X_edges(base)
        edges_m = class_M_edges(base, seed_text)
        sym_d = class_D_symbols(base, seed_text)
        validate_source(base, edges_c, edges_x, edges_m, sym_d, seed_text)

        variants = [
            ("C", edges_c, sym_c, truth_predicate(edges_c, sym_c, FOCUS, n)),
            ("X", edges_x, sym_c, truth_predicate(edges_x, sym_c, FOCUS, n)),
            ("D", edges_c, sym_d, truth_predicate(edges_c, sym_d, FOCUS, n)),
            ("M", edges_m, sym_c, truth_predicate(edges_m, sym_c, FOCUS, n)),
        ]
        for cls_index, (cls, edges, sym, truth) in enumerate(variants):
            ci = src * 4 + cls_index
            pid = _sha256_text(
                f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{ci}")[:16]
            # fresh event-id permutation and unordered predecessor sets
            rng = random.Random(seed_int(
                f"W10H_EVENT_PERM|{salt_hex}|{split}|{ci}"))
            perm = list(range(n))
            rng.shuffle(perm)
            preds, _ = adjacency(edges, n)
            ev_list = []
            for v in range(n):
                ps = [perm[p] for p in preds[v]]
                rng.shuffle(ps)
                ev_list.append({"id": perm[v], "preds": ps, "sym": sym[v]})
            rng.shuffle(ev_list)
            focus_pub = perm[FOCUS]
            public_examples.append({
                "public_id": pid,
                "fabric": {
                    "format": PUBLIC_FABRIC_FORMAT,
                    "focus_id": focus_pub,
                    "events": ev_list,
                },
            })
            truth_shadow = truth_predicate(edges, sym, SHADOW, n)
            records[pid] = {
                "canonical_index": ci,
                "class": cls,
                "source_index": src,
                "tail_len": tail_len,
                "split": split,
                "n": n,
                "truth": bool(truth),
                "truth_shadow": bool(truth_shadow),
                "focus_canonical": FOCUS,
                "shadow_canonical": SHADOW,
                "edges": [[p, c] for p, c in sorted(edges)],
                "sym": [sym[v] for v in range(n)],
            }
    # salt-seeded Fisher-Yates bundle order
    rng = random.Random(seed_int(f"W10H_BUNDLE_ORDER|{salt_hex}|{split}"))
    rng.shuffle(public_examples)
    public = {"format": PUBLIC_BUNDLE_FORMAT, "examples": public_examples}
    truth = {"format": TRUTH_FORMAT, "split": split, "records": records}
    return public, truth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["dev", "eval"], required=True)
    ap.add_argument("--out-public", required=True)
    ap.add_argument("--out-truth", required=True)
    args = ap.parse_args()
    salt_hex = validate_salt_hex(os.environ.get("W10H_SALT_HEX", ""))
    public, truth = build_split(args.split, salt_hex)
    # leak scan on public text
    pub_text = json.dumps(public, sort_keys=True)
    for key in FORBIDDEN_PUBLIC_KEYS:
        if f'"{key}"' in pub_text:
            raise AssertionError(f"forbidden public key {key}")
    if salt_hex in pub_text:
        raise AssertionError("salt leaked into public bundle")
    Path(args.out_public).write_text(
        json.dumps(public, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    Path(args.out_truth).write_text(
        json.dumps(truth, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"split": args.split, "n_examples": len(public["examples"]),
                      "n_sources": SRC_PER_SPLIT[args.split]}))


if __name__ == "__main__":
    main()
