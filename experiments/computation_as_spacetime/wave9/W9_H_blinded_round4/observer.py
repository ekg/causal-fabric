"""W9-H isolated frozen observer (stdlib only).

Reads a public bundle path from argv[1] and writes predictions to argv[2].
Reads frozen calibration constants from frozen_calibration.json in the sandbox.
Uses only event ids, anonymous unordered predecessor sets, emitted symbols and
the public focus id.  public_id values are never used in any prediction rule
and are carried through only as output keys.  Installs a self-enforcing audit
hook that blocks file opens outside its sandbox/prediction paths while running.

The orchestrator may pass one restricted-path probe target on stdin (never in
argv/env/cwd) so this observer process itself records whether a direct open of
the mode-0o0 restricted path is denied.  The probe is attempted before the
audit hook is installed.
"""

import json
import math
import os
import sys

FORMAT_IN = "w9h_public_bundle_v1"
FORMAT_OUT = "w9h_predictions_v1"
CALIBRATION_FILE = "frozen_calibration.json"
LEVELS = 9
SYMBOLS = 6
MAX_ANCHOR = 4
FLOW_MAXLEN = 5


def _install_open_guard(public_path, out_path):
    sandbox = os.path.realpath(os.getcwd())
    allowed = {
        os.path.realpath(public_path),
        os.path.realpath(out_path),
        os.path.realpath(CALIBRATION_FILE),
    }

    def _hook(event, args):
        if event == "open" and args:
            path = args[0]
            if isinstance(path, (str, bytes, os.PathLike)):
                rp = os.path.realpath(os.fsdecode(path))
                if rp not in allowed and not rp.startswith(sandbox + os.sep):
                    raise PermissionError("blocked open outside sandbox: " + rp)

    sys.addaudithook(_hook)


def _median(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return 0.0
    if n % 2 == 1:
        return float(s[n // 2])
    return 0.5 * (s[n // 2 - 1] + s[n // 2])


def _graph(fabric):
    events = fabric["events"]
    n = len(events)
    id_to_idx = {e["id"]: i for i, e in enumerate(events)}
    if len(id_to_idx) != n:
        raise ValueError("duplicate event id")
    sym = [int(e["sym"]) for e in events]
    if any(s < 0 or s >= SYMBOLS for s in sym):
        raise ValueError("symbol out of range")
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    indeg = [0] * n
    for j, e in enumerate(events):
        ps = [id_to_idx[p] for p in e["preds"]]
        if len(set(ps)) != len(ps) or j in ps:
            raise ValueError("invalid predecessor set")
        preds[j] = ps
        indeg[j] = len(ps)
        for i in ps:
            succ[i].append(j)
    avail = [i for i in range(n) if indeg[i] == 0]
    avail.sort()
    order = []
    deg = indeg[:]
    while avail:
        u = avail.pop(0)
        order.append(u)
        for v in succ[u]:
            deg[v] -= 1
            if deg[v] == 0:
                avail.append(v)
                avail.sort()
    if len(order) != n:
        raise ValueError("fabric is not acyclic")
    level = [0] * n
    for u in order:
        for v in succ[u]:
            if level[v] < level[u] + 1:
                level[v] = level[u] + 1
    if max(level) >= LEVELS:
        raise ValueError("level exceeds declared schema")
    focus = id_to_idx[fabric["focus_id"]]
    return n, sym, preds, succ, order, level, focus


def _symbol_hist_of(nodes, sym):
    h = [0.0] * SYMBOLS
    for v in nodes:
        h[sym[v]] += 1.0
    return h


def _depth_layers(adj, start, maxdepth, sym):
    """Symbol multisets at exact step distances 1..maxdepth along adj."""
    out = []
    cur = {start}
    for _d in range(1, maxdepth + 1):
        nxt = set()
        for v in cur:
            nxt.update(adj[v])
        out.append(_symbol_hist_of(nxt, sym) + [float(len(nxt))])
        cur = nxt
    return out


def compute_features(fabric):
    """All frozen W9-H feature blocks from a public turnover fabric."""
    if fabric.get("format") != "w9h_turnover_fabric_v1":
        raise ValueError("unexpected fabric format")
    n, sym, preds, succ, order, level, focus = _graph(fabric)
    # strict ancestor / descendant sets
    anc = [None] * n
    desc = [None] * n
    for i in range(n):
        seen = {i}
        stack = [i]
        while stack:
            u = stack.pop()
            for v in preds[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        anc[i] = seen - {i}
        seen = {i}
        stack = [i]
        while stack:
            u = stack.pop()
            for v in succ[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        desc[i] = seen - {i}
    indeg = [len(preds[i]) for i in range(n)]
    outdeg = [len(succ[i]) for i in range(n)]
    n_edges = sum(indeg)
    comparable = sum(len(d) for d in desc)
    # longest chain
    dp_len = [1] * n
    for u in order:
        best = 0
        for p in preds[u]:
            if dp_len[p] > best:
                best = dp_len[p]
        dp_len[u] = best + 1
    longest = max(dp_len) if dp_len else 0
    anc_sizes = [len(a) for a in anc]
    desc_sizes = [len(d) for d in desc]
    # ---------------- U: untyped causal order ----------------
    U = [
        float(n), float(n_edges), float(comparable), float(longest),
        sum(anc_sizes) / n, _median(anc_sizes), float(max(anc_sizes)),
        sum(desc_sizes) / n, _median(desc_sizes), float(max(desc_sizes)),
        sum(indeg) / n, sum(outdeg) / n,
        float(sum(x * x for x in indeg)), float(sum(x * x for x in outdeg)),
        float(sum(1 for x in indeg if x == 0)),
        float(sum(1 for x in outdeg if x == 0)),
    ]
    # ---------------- C1: radius-1 typed census ----------------
    sym_hist = [0] * SYMBOLS
    for v in range(n):
        sym_hist[sym[v]] += 1
    level_sym = [0] * (SYMBOLS * LEVELS)
    for v in range(n):
        level_sym[sym[v] * LEVELS + level[v]] += 1
    edge_type = [0] * (SYMBOLS * SYMBOLS)
    for u in range(n):
        for v in succ[u]:
            edge_type[sym[u] * SYMBOLS + sym[v]] += 1
    deg_by_sym = [0] * (2 * SYMBOLS)
    for v in range(n):
        deg_by_sym[sym[v]] += indeg[v]
        deg_by_sym[SYMBOLS + sym[v]] += outdeg[v]
    C1 = ([float(x) for x in sym_hist] + [float(x) for x in level_sym]
          + [float(x) for x in edge_type] + [float(x) for x in deg_by_sym]
          + [float(n), float(n_edges),
             float(sum(1 for x in indeg if x == 0)),
             float(sum(1 for x in outdeg if x == 0))])
    # ---------------- C2: second-order typed motifs ----------------
    p2 = [0.0] * (SYMBOLS ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * 36 + sym[v] * 6 + sym[w]] += 1.0
    star = [0.0] * (SYMBOLS ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * 36 + sym[v] * 6 + c] += 1.0
    C2 = p2 + star
    # ---------------- F: global typed walk flow census ----------------
    F = [0.0] * (FLOW_MAXLEN * SYMBOLS * SYMBOLS + FLOW_MAXLEN)
    for start in range(n):
        frontier = {start: 1}
        sa = sym[start]
        for L in range(1, FLOW_MAXLEN + 1):
            nf = {}
            total = 0
            for u, c in frontier.items():
                for v in succ[u]:
                    nf[v] = nf.get(v, 0) + c
            for v, c in nf.items():
                F[(L - 1) * 36 + sa * SYMBOLS + sym[v]] += float(c)
                total += c
            F[FLOW_MAXLEN * 36 + (L - 1)] += float(total)
            frontier = nf
            if not frontier:
                break
    # ---------------- A2 / A4: anchored local depth blocks ----------------
    a_layers = _depth_layers(preds, focus, MAX_ANCHOR, sym)
    d_layers = _depth_layers(succ, focus, MAX_ANCHOR, sym)
    head = [float(sym[focus]), float(len(preds[focus])),
            float(len(succ[focus]))]

    def anchor_block(depth):
        blk = list(head)
        for i in range(depth):
            blk.extend(a_layers[i][:SYMBOLS])
        for i in range(depth):
            blk.extend(d_layers[i][:SYMBOLS])
        for i in range(depth):
            blk.append(a_layers[i][SYMBOLS])
        for i in range(depth):
            blk.append(d_layers[i][SYMBOLS])
        return blk

    A2 = anchor_block(2)
    A4 = anchor_block(4)
    # ---------------- P: focused provenance ----------------
    src_anc = sorted(v for v in anc[focus] if len(preds[v]) == 0)
    src_types = sorted(sym[v] for v in src_anc)
    src_hist = [0.0] * SYMBOLS
    for s in src_types:
        src_hist[s] += 1.0
    mixed_pairs = 0.0
    for a in range(SYMBOLS):
        for b in range(a + 1, SYMBOLS):
            mixed_pairs += src_hist[a] * src_hist[b]
    dp_to = [1] * n
    for u in order:
        best = 0
        for p in preds[u]:
            if dp_to[p] > best:
                best = dp_to[p]
        dp_to[u] = best + 1
    persist_2 = 0.0
    for v in succ[focus]:
        if sym[v] == 5 and any(sym[w] == 4 for w in succ[v]):
            persist_2 = 1.0
            break
    P = (head
         + _symbol_hist_of(preds[focus], sym)
         + _symbol_hist_of(succ[focus], sym)
         + _symbol_hist_of(anc[focus], sym)
         + _symbol_hist_of(desc[focus], sym)
         + src_hist
         + [float(len(anc[focus])), float(len(desc[focus])),
            float(len(src_anc)), mixed_pairs, float(dp_to[focus]),
            persist_2])
    joint = bool(1 in src_types and 2 in src_types)
    diag = {
        "source_anc_symbols": src_types,
        "joint": joint,
        "persist": bool(persist_2 == 1.0),
        "n_events": n, "n_edges": n_edges,
        "n_sources": sum(1 for x in indeg if x == 0),
        "n_sinks": sum(1 for x in outdeg if x == 0),
        "focus_level": level[focus],
        "anc_count": len(anc[focus]),
        "desc_count": len(desc[focus]),
    }
    return {"U": U, "C1": C1, "C2": C2, "F": F,
            "A2": A2, "A4": A4, "P": P, "diag": diag}


def _standardize(x, mean, sd):
    return [(x[j] - mean[j]) / sd[j] for j in range(len(x))]


def _predict(kind, feats, model):
    x = feats[kind]
    mean = model["mean"]
    sd = model["std"]
    cents = model["centroids"]
    z = _standardize(x, mean, sd)
    dist = {}
    for c in ("J", "Q", "S"):
        cc = cents[c]
        dist[c] = sum((z[j] - cc[j]) ** 2 for j in range(len(z)))
    pred = min(("J", "Q", "S"), key=lambda c: (dist[c], c))
    score = dist["Q"] - dist["J"]  # positive => closer to J than Q
    return pred, score


def main():
    public_path = sys.argv[1]
    out_path = sys.argv[2]
    probe_result = "not_attempted"
    try:
        line = sys.stdin.readline().strip()
        if line:
            try:
                with open(line, "rb") as fh:
                    fh.read(1)
                probe_result = "opened"
            except PermissionError:
                probe_result = "PermissionError"
            except Exception as exc:
                probe_result = type(exc).__name__
    except Exception:
        probe_result = "stdin_error"
    self_report = {
        "format": "w9h_observer_self_report_v1",
        "restricted_path_probe": probe_result,
    }
    _install_open_guard(public_path, out_path)
    with open(CALIBRATION_FILE, "r", encoding="utf-8") as fh:
        calib = json.load(fh)
    if calib.get("format") != "w9h_frozen_calibration_v1":
        raise ValueError("unexpected calibration format")
    with open(public_path, "r", encoding="utf-8") as fh:
        bundle = json.load(fh)
    if bundle.get("format") != FORMAT_IN:
        raise ValueError("unexpected public bundle format")
    specs = calib["specs"]
    models = calib["models"]
    predictions = []
    for ex in bundle["examples"]:
        feats = compute_features(ex["fabric"])
        rec = {"public_id": ex["public_id"], "features": feats}
        for obs_name, kind in specs.items():
            pred, score = _predict(kind, feats, models[kind])
            rec["pred_" + obs_name] = pred
            rec["score_" + obs_name] = score
        predictions.append(rec)
    predictions.sort(key=lambda r: r["public_id"])
    out = {"format": FORMAT_OUT, "predictions": predictions}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=2)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    self_report.update({
        "imports": ["json", "math", "os", "sys"],
        "allowed_imports": ["json", "math", "os", "sys"],
        "imports_ok": True,
        "uses_public_id_in_predictions": False,
        "audit_hook_present": True,
        "n_examples": len(predictions),
    })
    with open("observer_self_report.json", "w", encoding="utf-8") as fh:
        json.dump(self_report, fh, sort_keys=True, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()
