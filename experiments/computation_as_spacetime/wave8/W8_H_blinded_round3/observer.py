"""W8-H isolated frozen observer (stdlib only).

Reads a public bundle path from argv[1] and writes predictions to argv[2].
Reads frozen calibration constants from frozen_calibration.json in the sandbox.
Uses only event ids, anonymous unordered predecessor sets, emitted symbols and
the public intervention id.  public_id values are never used in any prediction
rule and are carried through only as output keys.  Installs a self-enforcing
audit hook that blocks file opens outside its sandbox/prediction paths while
running.

The orchestrator may pass one restricted-path probe target on stdin (never in
argv/env/cwd) so this observer process itself records whether a direct open of
the mode-0o0 restricted path is denied.  The probe is attempted before the
audit hook is installed.
"""

import json
import math
import os
import sys

FORMAT_IN = "w8h_public_bundle_v1"
FORMAT_OUT = "w8h_predictions_v1"
CALIBRATION_FILE = "frozen_calibration.json"
LEVELS = 8
SYMBOLS = 4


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
    # Kahn topological order with deterministic tie-break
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
    e_star = id_to_idx[fabric["intervention_id"]]
    return n, sym, preds, succ, order, level, e_star


def compute_features(fabric):
    """All frozen W8-H feature blocks from a public typed construction fabric."""
    if fabric.get("format") != "w8h_typed_construction_v1":
        raise ValueError("unexpected fabric format")
    n, sym, preds, succ, order, level, e_star = _graph(fabric)
    # ancestor / descendant sets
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
    dp_len = [0] * n
    for u in order:
        best = 0
        for p in preds[u]:
            if dp_len[p] > best:
                best = dp_len[p]
        dp_len[u] = best + 1
    longest = max(dp_len) if dp_len else 0
    anc_sizes = [len(a) for a in anc]
    desc_sizes = [len(d) for d in desc]
    U = [
        float(n), float(n_edges), float(comparable), float(longest),
        sum(anc_sizes) / n, _median(anc_sizes), float(max(anc_sizes)),
        sum(desc_sizes) / n, _median(desc_sizes), float(max(desc_sizes)),
        sum(indeg) / n, sum(outdeg) / n,
        float(sum(x * x for x in indeg)), float(sum(x * x for x in outdeg)),
        float(sum(1 for x in indeg if x == 0)),
        float(sum(1 for x in outdeg if x == 0)),
    ]
    # radius-1 typed census C1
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
    # second-order typed motif census C2: 2-path triples + star-or patterns
    p2 = [0] * (SYMBOLS ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * 16 + sym[v] * 4 + sym[w]] += 1
    star = [0] * (SYMBOLS ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * 16 + sym[v] * 4 + c] += 1
    C2 = [float(x) for x in p2] + [float(x) for x in star]
    # intervention-anchored typed provenance T
    e_anc_sym = [0] * SYMBOLS
    e_desc_sym = [0] * SYMBOLS
    for v in anc[e_star]:
        e_anc_sym[sym[v]] += 1
    for v in desc[e_star]:
        e_desc_sym[sym[v]] += 1
    tc = [0] * (SYMBOLS * SYMBOLS)
    for u in range(n):
        for v in desc[u]:
            tc[sym[u] * SYMBOLS + sym[v]] += 1
    dp2 = [0] * n
    for u in order:
        if sym[u] == 2:
            best = 0
            for p in preds[u]:
                if sym[p] == 2 and dp2[p] > best:
                    best = dp2[p]
            dp2[u] = best + 1
        else:
            dp2[u] = 0
    par = [0] * SYMBOLS
    chi = [0] * SYMBOLS
    for p in preds[e_star]:
        par[sym[p]] += 1
    for c in succ[e_star]:
        chi[sym[c]] += 1
    T = ([float(sym[e_star]), float(len(preds[e_star])), float(len(succ[e_star]))]
         + [float(x) for x in par] + [float(x) for x in chi]
         + [float(x) for x in e_anc_sym] + [float(x) for x in e_desc_sym]
         + [float(x) for x in tc]
         + [float(max(dp2)), float(len(anc[e_star])), float(len(desc[e_star]))])
    # diagnostics (not used by any frozen classifier key)
    a2 = sum(1 for v in anc[e_star] if sym[v] == 2)
    d2 = sum(1 for v in desc[e_star] if sym[v] == 2)
    p2_232 = p2[2 * 16 + 3 * 4 + 2]
    typed_2to2 = tc[2 * SYMBOLS + 2]
    diag = {
        "a2": a2, "d2": d2, "continuity": bool(a2 > 0 and d2 > 0),
        "p2_232": p2_232, "typed_2to2": typed_2to2,
        "n_events": n, "n_edges": n_edges,
        "pre2": sum(1 for v in range(n) if sym[v] == 2 and level[v] < level[e_star]),
        "post2": sum(1 for v in range(n) if sym[v] == 2 and level[v] > level[e_star]),
        "e_level": level[e_star],
    }
    return {"U": U, "C1": C1, "C2": C2, "T": T, "diag": diag}


def _standardize(x, mean, sd):
    return [(x[j] - mean[j]) / sd[j] for j in range(len(x))]


def _predict(kind, feats, model):
    x = feats[kind]
    mean = model["mean"]
    sd = model["std"]
    cents = model["centroids"]
    z = _standardize(x, mean, sd)
    dist = {}
    for c in ("P", "R", "S"):
        cc = cents[c]
        dist[c] = sum((z[j] - cc[j]) ** 2 for j in range(len(z)))
    pred = min(("P", "R", "S"), key=lambda c: (dist[c], c))
    score = dist["R"] - dist["P"]  # positive => closer to P than R
    return pred, score


def main():
    public_path = sys.argv[1]
    out_path = sys.argv[2]
    # restricted-path probe on stdin BEFORE installing the audit hook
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
        "format": "w8h_observer_self_report_v1",
        "restricted_path_probe": probe_result,
    }
    _install_open_guard(public_path, out_path)
    with open(CALIBRATION_FILE, "r", encoding="utf-8") as fh:
        calib = json.load(fh)
    if calib.get("format") != "w8h_frozen_calibration_v1":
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
    # self-report (source/calibration/prediction hashes are computed by the
    # orchestrator and independent verifier from the files)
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
