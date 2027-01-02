"""W10-H isolated frozen observer (stdlib only).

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
import os
import sys

FORMAT_IN = "w10h_public_bundle_v1"
FORMAT_OUT = "w10h_predictions_v1"
CALIBRATION_FILE = "frozen_calibration.json"
SYMBOLS = 5
S = SYMBOLS
ANCHOR_DEPTH = 4
FLOW_MAXLEN = 6
LEVEL_BINS = 8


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
    if any(s < 0 or s >= S for s in sym):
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
    focus = id_to_idx[fabric["focus_id"]]
    return n, sym, preds, succ, order, level, focus


def _symbol_hist(nodes, sym):
    h = [0.0] * S
    for v in nodes:
        h[sym[v]] += 1.0
    return h


def _depth_layers(adj, start, maxdepth, sym):
    out = []
    cur = {start}
    for _d in range(1, maxdepth + 1):
        nxt = set()
        for v in cur:
            nxt.update(adj[v])
        out.append(_symbol_hist(nxt, sym) + [float(len(nxt))])
        cur = nxt
    return out


def compute_features(fabric):
    """All frozen W10-H feature blocks from a public turnover-assembly fabric."""
    if fabric.get("format") != "w10h_turnover_assembly_v1":
        raise ValueError("unexpected fabric format")
    n, sym, preds, succ, order, level, focus = _graph(fabric)
    anc = [None] * n
    desc = [None] * n
    for i in range(n):
        seen = set()
        stack = [i]
        while stack:
            u = stack.pop()
            for v in preds[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        anc[i] = seen
        seen = set()
        stack = [i]
        while stack:
            u = stack.pop()
            for v in succ[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        desc[i] = seen
    indeg = [len(preds[i]) for i in range(n)]
    outdeg = [len(succ[i]) for i in range(n)]
    n_edges = sum(indeg)
    comparable = sum(len(d) for d in desc)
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
    # ---------------- U: untyped causal order (16) ----------------
    U = [
        float(n), float(n_edges), float(comparable), float(longest),
        sum(anc_sizes) / n, _median(anc_sizes), float(max(anc_sizes)),
        sum(desc_sizes) / n, _median(desc_sizes), float(max(desc_sizes)),
        sum(indeg) / n, sum(outdeg) / n,
        float(sum(x * x for x in indeg)), float(sum(x * x for x in outdeg)),
        float(sum(1 for x in indeg if x == 0)),
        float(sum(1 for x in outdeg if x == 0)),
    ]
    # ---------------- C1: global radius-1 typed census (84) ----------------
    sym_hist = [0] * S
    for v in range(n):
        sym_hist[sym[v]] += 1
    level_sym = [0] * (S * LEVEL_BINS)
    for v in range(n):
        b = min(level[v], LEVEL_BINS - 1)
        level_sym[sym[v] * LEVEL_BINS + b] += 1
    edge_type = [0] * (S * S)
    for u in range(n):
        for v in succ[u]:
            edge_type[sym[u] * S + sym[v]] += 1
    deg_by_sym = [0] * (2 * S)
    for v in range(n):
        deg_by_sym[sym[v]] += indeg[v]
        deg_by_sym[S + sym[v]] += outdeg[v]
    C1 = ([float(x) for x in sym_hist] + [float(x) for x in level_sym]
          + [float(x) for x in edge_type] + [float(x) for x in deg_by_sym]
          + [float(n), float(n_edges),
             float(sum(1 for x in indeg if x == 0)),
             float(sum(1 for x in outdeg if x == 0))])
    # ---------------- C2: second-order typed motifs (250) ----------------
    p2 = [0.0] * (S ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * S * S + sym[v] * S + sym[w]] += 1.0
    star = [0.0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * S * S + sym[v] * S + c] += 1.0
    C2 = p2 + star
    # ---------------- F: global typed walk flow census (156) ----------------
    F = [0.0] * (FLOW_MAXLEN * S * S + FLOW_MAXLEN)
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    for L in range(1, FLOW_MAXLEN + 1):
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
        mat = [0.0] * (S * S)
        for v in range(n):
            t = sym[v]
            for s in range(S):
                mat[s * S + t] += float(dp[v][s])
        for k in range(S * S):
            F[(L - 1) * S * S + k] = mat[k]
        F[FLOW_MAXLEN * S * S + (L - 1)] = float(sum(mat))
    # ---------------- A: focused ancestor depth anchor (27) ----------------
    a_layers = _depth_layers(preds, focus, ANCHOR_DEPTH, sym)
    head = [float(sym[focus]), float(len(preds[focus])),
            float(len(succ[focus]))]
    A = list(head)
    for i in range(ANCHOR_DEPTH):
        A.extend(a_layers[i][:S])
    for i in range(ANCHOR_DEPTH):
        A.append(a_layers[i][S])
    # ---------------- P_anc: ancestor-only provenance (22) ----------------
    src_anc = sorted(v for v in anc[focus] if len(preds[v]) == 0)
    src_hist = _symbol_hist(src_anc, sym)
    dp_to = [1] * n
    for u in order:
        best = 0
        for p in preds[u]:
            if dp_to[p] > best:
                best = dp_to[p]
        dp_to[u] = best + 1
    P_anc = (list(head)
             + _symbol_hist(preds[focus], sym)
             + _symbol_hist(anc[focus], sym)
             + src_hist
             + [float(len(anc[focus])), float(len(src_anc)),
                float(dp_to[focus]), float(len(desc[focus]))])
    # ---------------- T_turn: turnover-aware provenance (29) ----------------
    anc_set = anc[focus]
    side_hist = [0.0] * S
    type2_decay_anc = 0.0
    type0_side = 0.0
    for v in anc_set:
        for w in succ[v]:
            if w in anc_set or w == focus:
                continue
            side_hist[sym[w]] += 1.0
            if sym[w] == 0:
                type0_side += 1.0
                if sym[v] == 2:
                    type2_decay_anc += 1.0
    T_turn = list(P_anc) + side_hist + [type2_decay_anc, type0_side]
    diag = {
        "n_events": n, "n_edges": n_edges,
        "focus_in_deg": len(preds[focus]), "focus_out_deg": len(succ[focus]),
        "focus_anc_count": len(anc[focus]),
        "side_out_hist": [int(x) for x in side_hist],
        "type2_decay_anc": int(type2_decay_anc),
    }
    return {"U": U, "C1": C1, "C2": C2, "F": F,
            "A": A, "P_anc": P_anc, "T_turn": T_turn, "diag": diag}


def _predict(kind, feats, model):
    x = feats[kind]
    mean = model["mean"]
    sd = model["std"]
    cents = model["centroids"]
    z = [(x[j] - mean[j]) / sd[j] for j in range(len(x))]
    dist = {}
    for c in ("C", "X", "D"):
        cc = cents[c]
        dist[c] = sum((z[j] - cc[j]) ** 2 for j in range(len(z)))
    pred = min(("C", "X", "D"), key=lambda c: (dist[c], c))
    score = dist["X"] - dist["C"]  # positive => closer to C than X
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
        "format": "w10h_observer_self_report_v1",
        "restricted_path_probe": probe_result,
    }
    _install_open_guard(public_path, out_path)
    with open(CALIBRATION_FILE, "r", encoding="utf-8") as fh:
        calib = json.load(fh)
    if calib.get("format") != "w10h_frozen_calibration_v1":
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
        "imports": ["json", "os", "sys"],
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
