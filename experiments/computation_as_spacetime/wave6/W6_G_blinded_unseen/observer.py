"""W6-G isolated structure-only observer (stdlib only).

Reads a public bundle path from argv[1] and writes predictions to argv[2].
Uses only the causal wiring (event ids, predecessor sets); event labels are
ignored.  Installs a self-enforcing audit hook that blocks file opens outside
its sandbox/prediction paths while running.

The orchestrator may pass one restricted-path probe target on stdin (never in
argv/env/cwd) so this observer process itself records whether a direct open of
the mode-0o0 restricted path is denied.  The probe is attempted before the audit
hook is installed, so it tests filesystem permissions rather than the in-process
guard.  The result is written to observer_self_report.json in the sandbox and
contains no path text.
"""

import json
import math
import os
import sys

FORMAT_IN = "w6g_public_bundle_v1"
FORMAT_OUT = "w6g_predictions_v1"
MAX_D = 5


def _install_open_guard(public_path: str, out_path: str) -> None:
    sandbox = os.path.realpath(os.getcwd())
    allowed = {os.path.realpath(public_path), os.path.realpath(out_path)}

    def _hook(event, args):
        if event == "open" and args:
            path = args[0]
            if isinstance(path, (str, bytes, os.PathLike)):
                rp = os.path.realpath(os.fsdecode(path))
                if rp not in allowed and not rp.startswith(sandbox + os.sep):
                    raise PermissionError("blocked open outside sandbox: " + rp)

    sys.addaudithook(_hook)


def _ols_slope_r2(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    slope = sxy / sxx if sxx > 0 else 0.0
    r2 = (sxy * sxy) / (sxx * syy) if sxx > 0 and syy > 0 else 1.0
    return slope, r2


def observe_fabric(fabric: dict) -> dict:
    events = fabric["events"]
    n = len(events)
    id_to_idx = {e["id"]: i for i, e in enumerate(events)}
    preds = [tuple(id_to_idx[p] for p in e["preds"]) for e in events]

    level = [None] * n

    def get_level(v):
        lv = level[v]
        if lv is not None:
            return lv
        ps = preds[v]
        if not ps:
            lv = 0
        else:
            lv = 1 + max(get_level(p) for p in ps)
        level[v] = lv
        return lv

    for v in range(n):
        get_level(v)
    order = sorted(range(n), key=lambda v: (level[v], v))

    anc = [[frozenset() for _ in range(n)] for _ in range(MAX_D + 1)]
    for v in order:
        lv = level[v]
        if lv >= 1:
            anc[1][v] = frozenset(preds[v])
            for d in range(2, MAX_D + 1):
                if lv >= d:
                    acc = set()
                    for p in preds[v]:
                        acc.update(anc[d - 1][p])
                    anc[d][v] = frozenset(acc)

    mean_a = []
    for d in range(1, MAX_D + 1):
        vals = [len(anc[d][v]) for v in range(n) if level[v] >= d]
        mean_a.append(sum(vals) / len(vals) if vals else 0.0)

    cumulative = []
    running = 0.0
    for a in mean_a:
        running += a
        cumulative.append(running)

    xs = [math.log(d) for d in range(1, MAX_D + 1)]
    ys = [math.log(c) for c in cumulative]
    slope, r2 = _ols_slope_r2(xs, ys)

    m2 = mean_a[1]
    m3 = mean_a[2]
    if m2 <= 10.0:
        pred = "1D"
    elif m2 <= 13.5:
        pred = "2D"
    else:
        pred = "none"

    succ = [0] * n
    for ps in preds:
        for p in ps:
            succ[p] += 1
    und = [set() for _ in range(n)]
    for v, ps in enumerate(preds):
        for p in ps:
            und[v].add(p)
            und[p].add(v)
    seen = [False] * n
    comps = 0
    for start in range(n):
        if seen[start]:
            continue
        comps += 1
        stack = [start]
        seen[start] = True
        while stack:
            u = stack.pop()
            for w in und[u]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)

    in_hist = {}
    out_hist = {}
    for v in range(n):
        in_hist[str(len(preds[v]))] = in_hist.get(str(len(preds[v])), 0) + 1
        out_hist[str(succ[v])] = out_hist.get(str(succ[v]), 0) + 1

    features = {
        "n_events": n,
        "n_sources": sum(1 for ps in preds if not ps),
        "n_edges": sum(len(ps) for ps in preds),
        "n_components": comps,
        "max_level": max(level),
        "in_degree_hist": in_hist,
        "out_degree_hist": out_hist,
        "mean_a_1": mean_a[0],
        "mean_a_2": mean_a[1],
        "mean_a_3": mean_a[2],
        "mean_a_4": mean_a[3],
        "mean_a_5": mean_a[4],
        "m2": m2,
        "m3": m3,
        "cone_exponent": slope,
        "cone_r2": r2,
    }
    return {"predicted_dimension": pred, "features": features}


def _probe_restricted_from_stdin():
    """Attempt to open the path supplied on stdin (if any) before installing the guard."""
    info = {"probe_attempted": False, "probe_result": None, "probe_blocked": False,
            "probe_path_length": 0}
    stdin = sys.stdin
    if stdin is None:
        return info
    try:
        if stdin.isatty():
            return info
    except Exception:
        return info
    line = stdin.readline().strip()
    if not line:
        return info
    info["probe_attempted"] = True
    info["probe_path_length"] = len(line)
    try:
        with open(line, "rb") as fh:
            fh.read(1)
        info["probe_result"] = "opened"
    except PermissionError:
        info["probe_result"] = "PermissionError"
    except Exception as exc:
        info["probe_result"] = type(exc).__name__
    info["probe_blocked"] = info["probe_result"] == "PermissionError"
    return info


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 2:
        raise SystemExit("usage: observer.py PUBLIC_BUNDLE PREDICTIONS_OUT")
    public_path, out_path = argv[0], argv[1]
    probe = _probe_restricted_from_stdin()
    _install_open_guard(public_path, out_path)
    with open(public_path, "r", encoding="utf-8") as fh:
        bundle = json.load(fh)
    if bundle.get("format") != FORMAT_IN:
        raise SystemExit("unexpected public bundle format")
    predictions = []
    for example in bundle["examples"]:
        obs = observe_fabric(example["fabric"])
        predictions.append({
            "public_id": example["public_id"],
            "predicted_dimension": obs["predicted_dimension"],
            "features": obs["features"],
        })
    out = {
        "format": FORMAT_OUT,
        "observer": "w6g_structure_cone_observer_v1",
        "predictions": predictions,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")
    self_report = {
        "format": "w6g_observer_self_report_v1",
        "observer": "w6g_structure_cone_observer_v1",
        "pid": os.getpid(),
        "restricted_path_probe": probe,
        "n_predictions": len(predictions),
    }
    with open("observer_self_report.json", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(self_report, sort_keys=True, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
