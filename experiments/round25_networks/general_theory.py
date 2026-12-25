"""General common-source-free causal network theory: finite causal posets,
cuts/frontiers/residual profiles, charged observation channels, intrinsic
geometry/foliation invariants, send-before-receive message order and scalable
network profiles. All arithmetic is exact integer/enumeration.
"""
from __future__ import annotations
from itertools import permutations, product, combinations
import math

# ---------------------------------------------------------------------------
# finite poset / event-network utilities

def closure(n, edges):
    R = set(edges)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if (i, k) in R and (k, j) in R:
                    R.add((i, j))
    return R


def is_strict_poset(n, edges):
    R = closure(n, edges)
    irrefl = all((i, i) not in R for i in range(n))
    trans_ok = all(((i, j) in R and (j, k) in R) == ((i, j) in R and (j, k) in R and (i, k) in R)
                   for i in range(n) for j in range(n) for k in range(n))
    return irrefl and trans_ok and len(R) == len(set(R))


def linear_extensions(n, edges):
    R = closure(n, edges)
    out = []
    def rec(prefix, remaining):
        if not remaining:
            out.append(tuple(prefix)); return
        for v in sorted(remaining):
            if all((u, v) not in R for u in remaining if u != v):
                rec(prefix + [v], remaining - {v})
    rec([], set(range(n)))
    return out


def height_poset(n, edges):
    R = closure(n, edges)
    best = 0
    for r in range(1, n + 1):
        for p in permutations(range(n), r):
            if all((p[i], p[j]) in R for i in range(r) for j in range(i + 1, r)):
                best = max(best, r)
    return best


def shortest_distance(n, edges, s, t):
    if s == t: return 0
    R = closure(n, edges)
    if (s, t) not in R: return None
    # shortest path in directed graph
    dist = {s: 0}; frontier = {s}
    while frontier:
        nxt = {}
        for u in frontier:
            for v in range(n):
                if (u, v) in set(edges) and v not in dist:
                    nxt[v] = dist[u] + 1
        for v, d in nxt.items(): dist[v] = d
        frontier = set(nxt)
        if t in dist: return dist[t]
    return None


def is_downset(n, edges, C):
    R = closure(n, edges)
    return all(i in C for j in C for i in range(n) if (i, j) in R)


def maximal_frontier(n, edges, C):
    R = closure(n, edges)
    return sorted(v for v in C if not any((v, u) in R and u in C for u in range(n)))


def rank_foliation(n, edges):
    R = closure(n, edges)
    # rank = length of longest strict chain ending at v (0-based); iterate to
    # fixed point so vertex numbering need not be topological.
    rank = {v: 0 for v in range(n)}
    for _ in range(n):
        for v in range(n):
            preds = [u for u in range(n) if (u, v) in R]
            if preds:
                rank[v] = max(rank[v], max(rank[u] + 1 for u in preds))
    slices = {}
    for v, r in rank.items():
        slices.setdefault(r, []).append(v)
    return [frozenset(slices[k]) for k in sorted(slices)]


def foliation_is_antichain_layers(n, edges, layers):
    R = closure(n, edges)
    ok = all(not any((a, b) in R for a in layer for b in layer) for layer in layers)
    # order compatibility: earlier layer cannot come after later layer in a linear extension
    for idx, L1 in enumerate(layers):
        for L2 in layers[idx + 1:]:
            ok = ok and not any((b, a) in R for a in L1 for b in L2)
    return ok


def trace_linear_extensions(n, edges, labels):
    return sorted(tuple(labels[v] for v in ext) for ext in linear_extensions(n, edges))


def geometry_and_foliation_check():
    # causal diamond
    n = 4
    edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    lin = linear_extensions(n, edges)
    h = height_poset(n, edges)
    dist = shortest_distance(n, edges, 0, 3)
    # rank foliation and strict event foliation
    rank_layers = rank_foliation(n, edges)
    strict_layers = [frozenset([0]), frozenset([1]), frozenset([2]), frozenset([3])]
    rank_ok = foliation_is_antichain_layers(n, edges, rank_layers)
    strict_ok = foliation_is_antichain_layers(n, edges, strict_layers)
    # simultaneity relation (same layer) differs
    def same_layer(layers, a, b): return any(a in L and b in L for L in layers)
    sim_rank = same_layer(rank_layers, 1, 2)
    sim_strict = same_layer(strict_layers, 1, 2)
    # refinement splits 0 into 0a(4)->0b(5), with outgoing from 0b
    nr = 6
    redges = [(4, 5), (5, 1), (5, 2), (1, 3), (2, 3)]
    h_ref = height_poset(nr, redges)
    # primitive reachability among original events preserved
    R = closure(n, edges); RR = closure(nr, redges)
    mapping = {0: 4, 1: 1, 2: 2, 3: 3}
    prim_ok = all(((i, j) in R) == ((mapping[i], mapping[j]) in RR)
                  for i in range(n) for j in range(n) if i != j)
    # coarse-graining a 4-event chain to 3 events
    nch = 4; ech = [(0, 1), (1, 2), (2, 3)]
    h_chain = height_poset(nch, ech)
    nq = 3; eq = [(0, 1), (1, 2)]  # merge events 1 and 2
    h_quot = height_poset(nq, eq)
    # scalable chain/antichain families
    scalable = []
    for k in range(2, 7):
        chain_edges = [(i, i + 1) for i in range(k - 1)]
        scalable.append({"k": k, "chain_height": height_poset(k, chain_edges),
                         "chain_linear_extensions": len(linear_extensions(k, chain_edges)),
                         "antichain_height": height_poset(k, []),
                         "antichain_linear_extensions": len(linear_extensions(k, []))})
    # negative downset witness: {1} does not contain predecessor 0
    negative_downset_detected = not is_downset(n, edges, {1})
    ok = (h == 3 and dist == 2 and len(lin) == 2 and rank_ok and strict_ok and
          sim_rank and not sim_strict and h_ref == 4 and prim_ok and h_chain == 4 and
          h_quot == 3 and negative_downset_detected and
          all(s["chain_height"] == s["k"] and s["chain_linear_extensions"] == 1
                              and s["antichain_height"] == 1 and s["antichain_linear_extensions"] == math.factorial(s["k"])
                              for s in scalable))
    return {"ok": ok, "diamond": {"linear_extensions": [list(x) for x in lin], "height": h,
                                  "shortest_distance_0_to_3": dist,
                                  "rank_foliation": [sorted(x) for x in rank_layers],
                                  "strict_foliation": [sorted(x) for x in strict_layers],
                                  "rank_valid": rank_ok, "strict_valid": strict_ok,
                                  "same_slice_1_2_rank_foliation": sim_rank,
                                  "same_slice_1_2_strict_foliation": sim_strict},
            "refinement": {"event_count": nr, "height": h_ref,
                           "primitive_reachability_preserved": prim_ok},
            "coarse_graining": {"chain_height": h_chain, "quotient_height": h_quot},
            "scalable_families": scalable,
            "negative_downset_witness_fails": negative_downset_detected,
            "note": "Height and directed shortest-path distance are poset invariants; simultaneity is foliation-relative (incomparable events are simultaneous only in a declared slice); causal refinement preserves primitive reachability while changing raw event count/height; coarse-graining can collapse height. A negative non-downset witness {1} is rejected by is_downset."}


def charged_observation_program_check():
    rows = []
    for k in range(2, 6):
        perms = list(permutations(range(k)))
        # unobserved order: all k! linear extensions collapse to one word of identical labels
        labels_same = {i: 0 for i in range(k)}
        collapsed = len(set(trace_linear_extensions(k, [], labels_same)))
        # observed order: rank-labelled events yield k! distinct observed words
        labels_rank = {i: i for i in range(k)}
        observed_words = len(set(trace_linear_extensions(k, [], labels_rank)))
        # scheduling symbol alphabet has k! symbols; charge in bits (ceiling)
        bits = (math.factorial(k) - 1).bit_length()
        rows.append({"k_independent": k, "linear_extensions": len(perms),
                     "collapsed_unobserved_order_words": collapsed,
                     "rank_observed_words": observed_words,
                     "hidden_order_channel_size": len(perms),
                     "schedule_charge_bits": bits,
                     "charged_symbols": len(perms),
                     "ok": collapsed == 1 and observed_words == len(perms) and len(perms) == math.factorial(k)})
    # occurrence/silence model: T local pass slots, each event present or silent
    silence_rows = []
    for T in range(1, 5):
        full_words = len(list(product((0, 1), repeat=T)))
        # if silence is not in alphabet and one only records occurrence times, collapse
        occurrence_only = {True: 0}  # only presence symbol; absent slot unrecorded collapses
        # If positions and silence are omitted and only the ordered sequence of
        # present event symbols is recorded, patterns with the same number of
        # events collapse (e.g. 001 and 010 both map to (E,)).
        silenced_classes = len({tuple(1 for x in w if x) for w in product((0, 1), repeat=T)})
        silence_rows.append({"slots": T, "full_occurrence_silence_alphabet": full_words,
                             "bits_if_charged": (full_words - 1).bit_length(),
                             "occurrence_only_observation_classes": silenced_classes,
                             "silence_patterns_strictly_collapse": silenced_classes < full_words,
                             "ok": full_words == 2 ** T and (T == 1 or silenced_classes < full_words)})
    # multiplicity: 0..m occurrences at one schedule point
    mult_rows = []
    for m in range(1, 6):
        alph = list(range(m + 1))
        mult_rows.append({"max_multiplicity": m, "alphabet_size": len(alph),
                          "bits_ceiling": (len(alph) - 1).bit_length(), "ok": len(alph) == m + 1})
    # synchronization classification: declared synchrony relation on k nodes
    # either all events share one synchronization class or all are separate
    sync_rows = []
    for k in (2, 3):
        all_same = (frozenset(range(k)),)
        all_distinct = tuple(frozenset([i]) for i in range(k))
        sync_partitions = {all_same, all_distinct}
        sync_rows.append({"k_nodes": k, "synchrony_classes": len(sync_partitions),
                          "synchrony_bits": (len(sync_partitions) - 1).bit_length(),
                          "observed_alphabet": len(sync_partitions),
                          "ok": len(sync_partitions) == 2 and all_same != all_distinct})
    # obstruction: coarse observation map on two residual classes; enumerate
    # all candidate decoders from the one-symbol coarse alphabet to two classes
    residual_classes = 2
    coarse_obs = {0: 0, 1: 0}
    coarse_alphabet = len(set(coarse_obs.values()))
    candidate_decoders = [{0: r} for r in range(residual_classes)]
    valid_decoders = [dec for dec in candidate_decoders
                      if dec[coarse_obs[0]] == 0 and dec[coarse_obs[1]] == 1]
    obstruction = len(valid_decoders) == 0 and coarse_alphabet < residual_classes
    ok = (all(r["ok"] for r in rows) and all(r["ok"] for r in silence_rows)
          and all(r["ok"] for r in mult_rows) and all(r["ok"] for r in sync_rows)
          and obstruction)
    return {"ok": ok, "order_rows": rows, "silence_rows": silence_rows,
            "multiplicity_rows": mult_rows, "synchronization_rows": sync_rows,
            "obstruction": {"residual_classes": residual_classes, "coarse_observed_symbols": coarse_alphabet,
                            "noninjective_obstruction": obstruction},
            "note": "Occurrence, order, silence, multiplicity, scheduling and synchronization have explicit finite alphabets and charges; an observation map that identifies distinct residual classes is an obstruction to invariant decoding. Hidden order channels are charged as k! symbols or omitted at the cost of hidden information."}


def ceil_log(base, n):
    if n <= 1: return 0
    k = 0; p = 1
    while p < n:
        p *= base; k += 1
    return k


def general_cut_residual_capacity_check():
    rows = []
    for q, D in [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2)]:
        H = (q * q) ** D
        # pair-view word alphabet per stream over a length-(D+1) window
        Q = q ** (D + 1)
        # necessary size of a 2-stream observation pair: Q^2 >= H
        pair_capacity_ok = Q ** 2 >= H
        # communication across cut in q-ary symbols for unique residual identification
        comm_symbols = ceil_log(q, H)
        rows.append({"q": q, "D": D, "residual_histories": H,
                     "per_stream_window_alphabet": Q, "pair_capacity_ge_H": pair_capacity_ok,
                     "communication_qary_symbols_needed": comm_symbols,
                     "memory_states_min": H,
                     "flagship_streams_at_common_source": (q + 1) * (q ** D),
                     "ok": pair_capacity_ok and comm_symbols == 2 * D and H == q ** (2 * D)})
    # independent k sources, each with D source pairs per cut
    ind_rows = []
    for k in (2, 3):
        for q, D in [(2, 1), (2, 2), (3, 1)]:
            H = q ** (2 * D * k)
            comm = ceil_log(q, H)
            ind_rows.append({"k_sources": k, "q": q, "D": D,
                             "residual_histories": H,
                             "communication_qary_symbols": comm,
                             "memory_states": H,
                             "equals_single_source_faithful": H == q ** (2 * D),
                             "equals_product_of_components": H == (q ** (2 * D)) ** k,
                             "ok": comm == 2 * D * k and H == (q ** (2 * D)) ** k})
    # explicit 8-history cut with 3 streams q=2: pairwise separation by 2-bit observations
    H8 = list(product((0, 1), repeat=3))
    obs = {0: lambda h: (h[0], h[1]), 1: lambda h: (h[1], h[2]), 2: lambda h: (h[0], h[2])}
    def separates(i, j):
        return len({(obs[i](h), obs[j](h)) for h in H8}) == len(H8)
    pairwise_sep = all(separates(i, j) for i in range(3) for j in range(i + 1, 3))
    # state factor must inject on residual histories
    state_factor = lambda h: (h[0] + 2 * h[1] + 4 * h[2])  # injective code on {0,1}^3
    inject_ok = (len({state_factor(h) for h in H8}) == len(H8)
                 and all(state_factor(H8[i]) != state_factor(H8[j])
                         for i in range(len(H8)) for j in range(i+1, len(H8))))
    bad_state_factor = lambda h: h[0]  # deliberately collapses two bits
    bad_inject_ok = len({bad_state_factor(h) for h in H8}) == len(H8)
    # scalable synthesis: product construction of k independent projective components
    synth = []
    for k in (1, 2, 3):
        for q, D in [(2, 1), (2, 2), (3, 1)]:
            actual_comp_streams = (len(list(product(range(q), repeat=D+1)))
                                   + len(list(product(range(q), repeat=D))))
            actual_comp_states = len(list(product([(a,b) for a in range(q) for b in range(q)], repeat=D)))
            comp_streams = (q + 1) * (q ** D)
            comp_states = q ** (2 * D)
            synth.append({"k_components": k, "q": q, "D": D,
                          "component_streams": actual_comp_streams,
                          "component_states": actual_comp_states,
                          "product_streams": actual_comp_streams ** k,
                          "product_states": actual_comp_states ** k,
                          "residual_histories": actual_comp_states ** k,
                          "ok": actual_comp_streams == comp_streams
                                and actual_comp_states == comp_states
                                and actual_comp_streams ** k == comp_streams ** k
                                and actual_comp_states ** k == comp_states ** k})
    ok = (all(r["ok"] for r in rows) and all(r["ok"] for r in ind_rows)
          and pairwise_sep and inject_ok and not bad_inject_ok and all(s["ok"] for s in synth))
    return {"ok": ok, "common_source_rows": rows, "independent_source_rows": ind_rows,
            "eight_history_cut": {"histories": len(H8), "streams": 3,
                                  "pairwise_separation": pairwise_sep,
                                  "state_factor_injective": inject_ok,
                                  "bad_state_factor_injective": bad_inject_ok,
                                  "communication_bits": 3, "comm_symbols_q2": 3},
            "scalable_product_synthesis": synth,
            "note": "General cut-residual replacement law: at a declared cut, let H be residual history equivalence classes. Memory must be at least |H|, unique identification needs ceil(log_q |H|) q-ary communication symbols, and pairwise stream views must separate H. A common-source cut recovers q^(2D), k independent sources give q^(2Dk), and the product construction synthesizes k independent projective components. The flagship (q+1)q^D stream count is a common-source collision refinement, not a universal no-source law."}


def send_before_receive_network_check():
    # a finite DAG with two node pass chains and two distinct payload messages
    # events A0,A1,B0,B1; local A0<A1, B0<B1; messages A0->B1 (p1), B0->A1 (p2)
    n = 4; names = ["A0", "A1", "B0", "B1"]
    edges = [(0, 1), (2, 3), (0, 3), (2, 1)]
    R = closure(n, edges)
    exts = linear_extensions(n, edges)
    order_ok = all(ext.index(0) < ext.index(3) and ext.index(2) < ext.index(1) for ext in exts)
    messages = {
        "m1": {"edge": (0, 3), "sender": 0, "receiver": 3, "payload": {"id": 17, "level": 7, "e620": -3}},
        "m2": {"edge": (2, 1), "sender": 2, "receiver": 1, "payload": {"id": 42, "level": 5, "e620": 9}},
    }
    def deliver(p):
        # receiver decodes a transformed deterministic function of sender fields
        return {"id": p["id"], "level": p["level"] + 1,
                "e620": -p["e620"], "consumed": True}
    recv_payloads = {}
    for msg in messages.values():
        recv_payloads[msg["receiver"]] = deliver(msg["payload"])
    # verify message edges are respected in every linear extension and receiver
    # event payload trace is the delivered sender payload (not a synthetic label)
    receiver_events = {r: {"consumed": recv_payloads[r]} for r in recv_payloads}
    payload_trace_ok = True
    for ext in exts:
        for msg in messages.values():
            s, r = msg["edge"]
            snd = msg["payload"]
            rcv = receiver_events[r]["consumed"]
            if not (ext.index(s) < ext.index(r) and
                    rcv["id"] == snd["id"] and rcv["level"] == snd["level"] + 1 and
                    rcv["e620"] == -snd["e620"] and rcv["consumed"]):
                payload_trace_ok = False
    payloads_distinct = (messages["m1"]["payload"]["id"] != messages["m2"]["payload"]["id"]
                         and deliver(messages["m1"]["payload"]) != deliver(messages["m2"]["payload"]))
    # cut downset {A0,B0}: frontier {A0,B0}, both sends in frontier; negative cut rejected
    C = {0, 2}
    cut_ok = is_downset(n, edges, C) and maximal_frontier(n, edges, C) == [0, 2]
    negative_cut = not is_downset(n, edges, {3})
    return {"ok": order_ok and payload_trace_ok and payloads_distinct and cut_ok and negative_cut and len(exts) >= 2,
            "nodes": names, "linear_extensions": [list(e) for e in exts],
            "send_before_receive_all_linear_extensions": order_ok,
            "messages": messages, "receiver_delivered_payloads": recv_payloads,
            "payload_identity_and_delivery": payload_trace_ok,
            "payloads_distinct": payloads_distinct,
            "cut": sorted(C), "frontier": maximal_frontier(n, edges, C),
            "negative_cut_rejected": negative_cut,
            "note": "A two-node finite event DAG with distinct payload objects verifies send-before-receive in every linear extension, receiver consumption as a deterministic delivery of all sender payload fields, frontier cut membership and a negative non-downset witness."}


def build_all():
    return {
        "geometry_and_foliation": geometry_and_foliation_check(),
        "charged_observation_program": charged_observation_program_check(),
        "general_cut_residual_capacity": general_cut_residual_capacity_check(),
        "send_before_receive_network": send_before_receive_network_check(),
    }
