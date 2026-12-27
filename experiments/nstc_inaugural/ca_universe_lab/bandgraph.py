"""Causal band graphs and their exact automorphism groups.

Foundational object (clock-free, coordinate-free): the *labeled event
poset* of a finite history.  Nodes are events ``e = (i, t)`` for t in
0..T-1 (all cells of one source tick); the label of a node is the
binary state produced by that event.  The declared causal dependency
structure of the universe family (radius-1, synchronous source tick)
gives directed edges from each event's input events of the previous
tick.  On ring N each event has exactly 3 inputs; on line w the two
boundary events have 2 inputs (the boundary bits are declared universe
constants, not events).

The observation channel C_causal reports the isomorphism class of this
labeled poset: no tick labels, no cell labels.  The layer structure is
*derived*, not assumed: layer-0 nodes are exactly the in-degree-0
nodes, and causal depth (longest chain from a source) recovers the tick
index of every event.

An isomorphism must preserve the (in,out)-degree profile, hence
preserves layers exactly, so every isomorphism is a sequence of
per-cell permutations ``sigma_1..sigma_T`` whose consecutive pairs
satisfy the *band-compatibility* condition

    tau(In(i)) = In(sigma(i))     for every cell i      (ring: In = ball)

This module computes, exactly and exhaustively:

* BallAut(N): all permutations tau of the ring that map the ball
  family {i-1, i, i+1} onto itself;
* the pair set P(N) = {(sigma, tau)} of band-compatible consecutive
  permutations;
* the full automorphism group Aut(band(N,T)) as sequences;
* the same for line bands;
* causal canonical keys of labeled histories (min over the group).

For N=4 a strictly larger-than-dihedral group is found (order 24, with
per-layer "shear" permutations); for N=3 the band is totally degenerate
(every per-layer permutation allowed).  These are exact finite
structural results, recomputed by the independent verifier.
"""

from __future__ import annotations

from itertools import permutations


def ring_ball(i: int, N: int) -> frozenset:
    return frozenset({(i - 1) % N, i, (i + 1) % N})


def line_in_set(i: int, w: int) -> frozenset:
    """Declared input-event set of event i on line w (w >= 3)."""
    if i == 0:
        return frozenset({0, 1})
    if i == w - 1:
        return frozenset({w - 2, w - 1})
    return frozenset({i - 1, i, i + 1})


def _perm_list(n: int):
    return [tuple(p) for p in permutations(range(n))]


def band_signature_ring(N: int, T: int) -> tuple:
    """Poset-invariant signature of the unlabeled ring band graph.

    Derived by any poset observer: causal depth (= recovered tick),
    per-depth node counts, and per-depth sorted in/out degrees.  These
    invariants separate every band of the declared universe space
    (asserted in tests/verifier), so they may serve as the structural
    part of the C_causal observation.
    """
    per_depth = []
    for t in range(T):
        layer_in = [0] * N if t == 0 else [3] * N
        layer_out = [0] * N if t == T - 1 else [3] * N
        per_depth.append((N, tuple(sorted(layer_in)), tuple(sorted(layer_out))))
    return ("band", N, T, tuple(per_depth))


def band_signature_line(w: int, T: int) -> tuple:
    """Poset-invariant signature of the unlabeled line band graph."""
    assert w >= 3, "line width >= 3 declared (w=2 is degenerate)"
    per_depth = []
    for t in range(T):
        if t == 0:
            layer_in = [0] * w
        else:
            layer_in = [2] + [3] * (w - 2) + [2]
        if t == T - 1:
            layer_out = [0] * w
        else:
            layer_out = [2] + [3] * (w - 2) + [2]
        per_depth.append((w, tuple(sorted(layer_in)), tuple(sorted(layer_out))))
    return ("band", w, T, tuple(per_depth))


def ball_aut_ring(N: int) -> list:
    """All tau with tau(ball(i)) a ball for every i (exact brute force).

    Returns list of (tau, psi_tau) where psi_tau(i) = centre of
    tau(ball(i)).  For N=3 every ball is the whole ring, so the centre
    is ambiguous; we return the special marker with psi=None and the
    caller uses the degenerate closed form.
    """
    balls = [ring_ball(i, N) for i in range(N)]
    if N == 3:
        # every tau maps the single ball {0,1,2} to itself
        return [(tau, None) for tau in _perm_list(3)]
    center_of = {b: i for i, b in enumerate(balls)}
    out = []
    for tau in _perm_list(N):
        ok = True
        psi = [0] * N
        for i in range(N):
            img = frozenset(tau[j] for j in balls[i])
            if img not in center_of:
                ok = False
                break
            psi[i] = center_of[img]
        if ok:
            out.append((tau, tuple(psi)))
    return out


def ball_aut_line(w: int) -> list:
    """(tau, psi) pairs for line bands; requires w >= 3.

    For w=2 both In-sets coincide and psi is ambiguous (degenerate);
    the census uses w >= 3 only.
    """
    insets = [line_in_set(i, w) for i in range(w)]
    center_of = {}
    for i, s in enumerate(insets):
        center_of.setdefault(s, []).append(i)
    if any(len(v) > 1 for v in center_of.values()):
        # In-sets not distinct: ambiguous (w=2); report as degenerate
        return []
    out = []
    for tau in _perm_list(w):
        ok = True
        psi = [0] * w
        for i in range(w):
            img = frozenset(tau[j] for j in insets[i])
            if img not in center_of:
                ok = False
                break
            psi[i] = center_of[img][0]
        if ok:
            out.append((tau, tuple(psi)))
    return out


def band_pair_set_ring(N: int) -> list:
    """P(N) = all band-compatible consecutive pairs (sigma, tau).

    A pair is compatible iff tau(ball(i)) = ball(sigma(i)) for all i.
    Necessarily tau in BallAut and sigma = psi(tau) (N >= 4); for N=3
    every pair is compatible.
    """
    if N == 3:
        return [(a, b) for a in _perm_list(3) for b in _perm_list(3)]
    return [(psi, tau) for tau, psi in ball_aut_ring(N)]


def band_pair_set_line(w: int) -> list:
    return ball_aut_line(w)


def band_aut_sequences(N: int, T: int, *, line: bool = False, cap: int = 100000) -> list:
    """All automorphisms of the unlabeled band graph with T layers.

    Each automorphism is a tuple (sigma_1, ..., sigma_T) of per-layer
    cell permutations whose consecutive pairs are band-compatible.
    """
    n = N
    pairs = band_pair_set_line(N) if line else band_pair_set_ring(N)
    succ = {}
    for sigma, tau in pairs:
        succ.setdefault(sigma, []).append(tau)
    sequences = []
    # DFS over walks of length T-1 in the pair graph
    for start in sorted(succ):
        for seq in _walks(start, succ, T, cap):
            sequences.append(seq)
            if len(sequences) > cap:
                raise RuntimeError("aut sequence cap exceeded")
    return sequences


def _walks(start, succ, T, cap):
    out = []
    cur = [start]
    if T == 1:
        return [tuple(cur)]
    stack = [(cur, 0)]
    # iterative DFS
    def rec(prefix):
        if len(prefix) == T:
            out.append(tuple(prefix))
            return
        for nxt in succ.get(prefix[-1], ()):
            if len(out) > cap:
                raise RuntimeError("aut sequence cap exceeded")
            rec(prefix + [nxt])
    rec([start])
    return out


def aut_group_order(N: int, T: int, *, line: bool = False) -> int:
    if line and N == 2:
        raise ValueError("line w=2 degenerate: In-sets coincide")
    return len(band_aut_sequences(N, T, line=line))


def causal_canon_data_ring(N: int, T: int) -> dict:
    """Everything needed to canonicalise ring histories under C_causal."""
    import ca

    seqs = band_aut_sequences(N, T)
    perms = []
    index = {}
    for seq in seqs:
        for p in seq:
            if p not in index:
                index[p] = len(perms)
                perms.append(p)
    tables = [ca.perm_table(p, N) for p in perms]
    indexed = []
    for seq in seqs:
        indexed.append(tuple(index[p] for p in seq))
    return {"N": N, "T": T, "perms": perms, "tables": tables,
            "sequences": indexed, "order": len(seqs)}


def causal_key_ring(data: dict, layers: tuple) -> tuple:
    tables = data["tables"]
    best = None
    for seq in data["sequences"]:
        cand = tuple(tables[t][layers[k]] for k, t in enumerate(seq))
        if best is None or cand < best:
            best = cand
    return best


def causal_canon_data_line(w: int, T: int) -> dict:
    import ca

    seqs = band_aut_sequences(w, T, line=True)
    perms = []
    index = {}
    for seq in seqs:
        for p in seq:
            if p not in index:
                index[p] = len(perms)
                perms.append(p)
    tables = [ca.perm_table(p, w) for p in perms]
    indexed = [tuple(index[p] for p in seq) for seq in seqs]
    return {"N": w, "T": T, "perms": perms, "tables": tables,
            "sequences": indexed, "order": len(seqs)}


def causal_key_line(data: dict, layers: tuple) -> tuple:
    tables = data["tables"]
    best = None
    for seq in data["sequences"]:
        cand = tuple(tables[t][layers[k]] for k, t in enumerate(seq))
        if best is None or cand < best:
            best = cand
    return best


def explicit_band_graph_ring(layers: tuple, N: int) -> tuple:
    """(nodes, edges, labels): explicit labeled event poset of a ring history.

    nodes: frozenset of (i, t); edges: frozenset of ((j,t),(i,t+1));
    labels: dict node -> bit.
    """
    T = len(layers)
    nodes = frozenset((i, t) for t in range(T) for i in range(N))
    edges = set()
    for t in range(T - 1):
        for i in range(N):
            for j in ring_ball(i, N):
                edges.add(((j, t), (i, t + 1)))
    labels = {(i, t): (layers[t] >> i) & 1 for t in range(T) for i in range(N)}
    return nodes, frozenset(edges), labels


def apply_node_perm(nodes, edges, phi) -> tuple:
    """Apply a node bijection phi to an explicit graph."""
    new_nodes = frozenset(phi[n] for n in nodes)
    new_edges = frozenset((phi[a], phi[b]) for a, b in edges)
    return new_nodes, new_edges


def is_band_automorphism_ring(N: int, T: int, seq: tuple) -> bool:
    """Check (sigma_1..sigma_T) preserves every band edge, exactly."""
    for t in range(T - 1):
        sigma_t, sig_next = seq[t], seq[t + 1]
        for i in range(N):
            for j in ring_ball(i, N):
                if sigma_t[j] not in ring_ball(sig_next[i], N):
                    return False
    return True
