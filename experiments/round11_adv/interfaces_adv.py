"""Independent exact minimal moving-window boundary transducers (Moore quotients)."""

from __future__ import annotations

from collections import Counter, deque
from typing import Dict, List, Sequence, Tuple

import hashlib

from . import core


def _step_window_word(x: int, w: int, u: int, n_left: int, n_right: int) -> int:
    """One local rule-110 step of a window word (bit 0 = leftmost cell)."""
    u_left = u & ((1 << n_left) - 1)
    u_right = u >> n_left
    ext = u_left | (x << n_left) | (u_right << (n_left + w))
    total = n_left + w + n_right
    mask = (1 << total) - 1
    left = (ext << 1) & mask
    right = ext >> 1
    y = (((~left) & (ext | right)) | (left & (ext ^ right))) & mask
    return (y >> 1) & ((1 << w) - 1)


def _edge_output(x: int, w: int) -> int:
    return (x & 1) | (((x >> (w - 1)) & 1) << 1)


def _moore_refine(state_ids: Sequence[int], rows_idx: Sequence[Sequence[int]],
                  outs: Sequence[int]) -> Dict:
    n = len(state_ids)
    mp: Dict[int, int] = {}
    cls = [mp.setdefault(v, len(mp)) for v in outs]
    iterations = 0
    while True:
        iterations += 1
        mp2: Dict[Tuple, int] = {}
        new = [0] * n
        for i in range(n):
            sig = (cls[i], cls[rows_idx[i][0]], cls[rows_idx[i][1]],
                   cls[rows_idx[i][2]], cls[rows_idx[i][3]])
            c = mp2.get(sig)
            if c is None:
                c = len(mp2)
                mp2[sig] = c
            new[i] = c
        if len(mp2) == len(mp):
            cls = new
            break
        cls = new
        mp = mp2
    remap: Dict[int, int] = {}
    canon = [0] * n
    for i, c in enumerate(cls):
        if c not in remap:
            remap[c] = len(remap)
        canon[i] = remap[c]
    cc = Counter(canon)
    size_dist = Counter(cc.values())
    fingerprint = core.sha256_text("|".join(f"{state_ids[i]}:{canon[i]}" for i in range(n)))
    return {
        "state_set_size": n,
        "quotient_states": len(cc),
        "iterations": iterations,
        "class_size_distribution": {str(k): v for k, v in sorted(size_dist.items())},
        "fingerprint_sha256": fingerprint,
        "class_of_index": canon,
        "index_of_state": {s: i for i, s in enumerate(state_ids)},
    }


def _quotient_summary(result: Dict, output_bits: int, selected_ids: Sequence[int]) -> Dict:
    qs = result["quotient_states"]
    state_bits = (qs - 1).bit_length() if qs > 1 else 0
    index = result["index_of_state"]
    canon = result["class_of_index"]
    selected_classes = [canon[index[s]] for s in selected_ids if s in index]
    return {
        "state_set_size": result["state_set_size"],
        "quotient_states": qs,
        "state_bits": state_bits,
        "output_bits": output_bits,
        "residual_bits_state_minus_output": state_bits - output_bits,
        "residual_bits_nonnegative": max(0, state_bits - output_bits),
        "iterations": result["iterations"],
        "class_size_distribution": result["class_size_distribution"],
        "fingerprint_sha256": result["fingerprint_sha256"],
        "object_phase_class_labels": selected_classes,
        "object_phase_classes_distinct": len(set(selected_classes)),
    }


def verify_interfaces(catalog: Dict, cap: int = 250000) -> Dict:
    field_checks = 0
    field_mismatches: List[Dict] = []
    per_species: List[Dict] = []
    quotient_cache: Dict[Tuple, Dict] = {}
    graph_cache: Dict[Tuple, Dict] = {}
    natural_transition_checks = 0
    natural_transition_failures = 0

    for sp in catalog["catalogue"]:
        sid = sp["id"]
        q = int(sp["q"])
        d = int(sp["d"])
        w = int(sp["min_window_width_balanced"])
        increments = tuple(int(v) for v in sp["balanced_schedule_increments"])
        frame = catalog["interfaces"][sid]["frame"]
        n_left = [max(0, 1 - delta) for delta in increments]
        n_right = [max(0, 1 + delta) for delta in increments]
        size = 1 << w
        starts = [r * size + int(sp["object_phase_states"][r]["window_word_int"]) for r in range(q)]
        graph_key = (q, d, w, increments)
        graph = graph_cache.get(graph_key)
        if graph is None:
            row_cache: Dict[int, Tuple[int, ...]] = {}

            def make_row(sid_state: int, _size=size, _q=q, _w=w,
                         _nL=n_left, _nR=n_right, _cache=row_cache):
                cached = _cache.get(sid_state)
                if cached is not None:
                    return cached
                r = sid_state // _size
                x = sid_state - r * _size
                base = ((r + 1) % _q) * _size
                row = tuple(base + _step_window_word(x, _w, u, _nL[r], _nR[r]) for u in range(4))
                _cache[sid_state] = row
                return row

            graph = {"row": make_row}
            graph_cache[graph_key] = graph
        row_fn = graph["row"]
        seen = set(starts)
        dq = deque(starts)
        while dq:
            s = dq.popleft()
            for nxt in row_fn(s):
                if nxt not in seen:
                    seen.add(nxt)
                    if len(seen) > cap:
                        raise RuntimeError("reachable state cap exceeded")
                    dq.append(nxt)
        ids = sorted(seen)
        ids_key = core.sha256_text(",".join(str(s) for s in ids))
        idx_map = {s: i for i, s in enumerate(ids)}
        rows_idx = [[idx_map[v] for v in row_fn(s)] for s in ids]
        outs_w = [s % size for s in ids]
        outs_e = [_edge_output(s % size, w) for s in ids]

        def get_q(mode: str, outs: Sequence[int]) -> Dict:
            key = (graph_key, mode, ids_key)
            res = quotient_cache.get(key)
            if res is None:
                res = _moore_refine(ids, rows_idx, outs)
                quotient_cache[key] = res
            return res

        q_word = get_q("window_word", outs_w)
        q_edges = get_q("edge_ports", outs_e)
        mem_w = _quotient_summary(q_word, w, starts)
        mem_e = _quotient_summary(q_edges, 2, starts)

        target_iface = catalog["interfaces"][sid]
        target_frame = target_iface["frame"]

        def check(condition: bool, field: str, own, target) -> None:
            nonlocal field_checks
            field_checks += 1
            if not condition:
                field_mismatches.append({"species": sid, "field": field, "own": own, "target": target})

        check(q == target_frame["q"], "frame.q", q, target_frame["q"])
        check(d == target_frame["d"], "frame.d", d, target_frame["d"])
        check(w == target_frame["window_width"], "frame.window_width", w, target_frame["window_width"])
        check(list(increments) == target_frame["increments"], "frame.increments",
              list(increments), target_frame["increments"])
        check(target_frame["input_alphabet_size"] == 4 and target_frame["input_bits_per_step"] == 2,
              "frame.input_alphabet", 4, target_frame["input_alphabet_size"])
        check(target_iface["state_space_total"] == q * size, "state_space_total", q * size,
              target_iface["state_space_total"])
        check(target_iface["reachable_states_from_object_orbit"] == len(ids),
              "reachable_states_from_object_orbit", len(ids), target_iface["reachable_states_from_object_orbit"])
        check(list(target_iface["object_phase_state_ids"]) == starts, "object_phase_state_ids",
              starts, target_iface["object_phase_state_ids"])
        check(target_iface["reachable_within_declared_cap"] == (len(ids) <= cap),
              "reachable_within_declared_cap", len(ids) <= cap, target_iface["reachable_within_declared_cap"])

        for mode, mem in (("window_word", mem_w), ("edge_ports", mem_e)):
            tq = target_iface["quotients"][mode]
            for key in ("state_set_size", "quotient_states", "state_bits", "output_bits",
                        "residual_bits_state_minus_output", "residual_bits_nonnegative",
                        "iterations", "class_size_distribution", "fingerprint_sha256",
                        "object_phase_class_labels", "object_phase_classes_distinct"):
                check(mem.get(key) == tq.get(key), f"quotients.{mode}.{key}", mem.get(key), tq.get(key))

        tm = target_iface["memory"]
        check(tm["quotient_states_window_readout"] == mem_w["quotient_states"],
              "memory.quotient_states_window_readout", mem_w["quotient_states"],
              tm["quotient_states_window_readout"])
        check(tm["quotient_states_edge_readout"] == mem_e["quotient_states"],
              "memory.quotient_states_edge_readout", mem_e["quotient_states"],
              tm["quotient_states_edge_readout"])
        check(tm["state_bits_window_readout"] == mem_w["state_bits"],
              "memory.state_bits_window_readout", mem_w["state_bits"], tm["state_bits_window_readout"])
        check(tm["state_bits_edge_readout"] == mem_e["state_bits"],
              "memory.state_bits_edge_readout", mem_e["state_bits"], tm["state_bits_edge_readout"])
        check(tm["residual_bits_window_readout"] == mem_w["residual_bits_nonnegative"],
              "memory.residual_bits_window_readout", mem_w["residual_bits_nonnegative"],
              tm["residual_bits_window_readout"])
        check(tm["residual_bits_edge_readout"] == mem_e["residual_bits_nonnegative"],
              "memory.residual_bits_edge_readout", mem_e["residual_bits_nonnegative"],
              tm["residual_bits_edge_readout"])

        # natural-transition closure
        for r in range(q):
            natural_transition_checks += 1
            ob = sp["object_phase_states"][r]
            nxt = _step_window_word(int(ob["window_word_int"]), w, int(ob["natural_input_int"]),
                                    int(ob["n_left"]), int(ob["n_right"]))
            if nxt != int(sp["object_phase_states"][(r + 1) % q]["window_word_int"]):
                natural_transition_failures += 1

        per_species.append({
            "id": sid,
            "q": q,
            "w": w,
            "reachable": len(ids),
            "quotient_window": mem_w["quotient_states"],
            "quotient_edge": mem_e["quotient_states"],
            "iterations_window": mem_w["iterations"],
            "iterations_edge": mem_e["iterations"],
            "fingerprint_window": mem_w["fingerprint_sha256"],
            "fingerprint_edge": mem_e["fingerprint_sha256"],
        })

    check(natural_transition_checks == 44 and natural_transition_failures == 0,
          "natural_transition_closure", natural_transition_failures, 0)
    return {
        "species_checked": len(catalog["catalogue"]),
        "field_checks": field_checks,
        "field_mismatches": field_mismatches,
        "natural_transition_checks": natural_transition_checks,
        "natural_transition_failures": natural_transition_failures,
        "per_species": per_species,
        "status": "replicated" if not field_mismatches and natural_transition_failures == 0 else "qualified",
    }
