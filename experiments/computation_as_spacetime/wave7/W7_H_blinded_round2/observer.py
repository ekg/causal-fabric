"""W7-H isolated frozen observer (stdlib only).

Reads a public bundle path from argv[1] and writes predictions to argv[2].
Reads frozen calibration constants from frozen_calibration.json in the sandbox.
Uses only the causal wiring (event ids, anonymous unordered predecessor sets);
public_id values are never used in any prediction rule and are carried through
only as output keys.  Installs a self-enforcing audit hook that blocks file
opens outside its sandbox/prediction paths while running.

The orchestrator may pass one restricted-path probe target on stdin (never in
argv/env/cwd) so this observer process itself records whether a direct open of
the mode-0o0 restricted path is denied.  The probe is attempted before the
audit hook is installed.
"""

import json
import math
import os
import sys

FORMAT_IN = "w7h_public_bundle_v1"
FORMAT_OUT = "w7h_predictions_v1"
CALIBRATION_FILE = "frozen_calibration.json"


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


def _ols_slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx if sxx > 0 else 0.0


def _myrheim_meyer_r(d):
    return math.exp(math.lgamma(d + 1.0) + math.lgamma(d / 2.0)
                    - math.log(2.0) - math.lgamma(1.5 * d))


def myrheim_meyer_dimension(r):
    """Invert r(d) = Gamma(d+1)Gamma(d/2)/(2 Gamma(3d/2)) on d in [1,30]."""
    if r >= 1.0:
        return 1.0
    if r <= _myrheim_meyer_r(30.0):
        return 30.0
    lo, hi = 1.0, 30.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _myrheim_meyer_r(mid) > r:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _hist(values):
    out = {}
    for v in values:
        k = str(v)
        out[k] = out.get(k, 0) + 1
    return out


def compute_features(fabric):
    """Compute all frozen W7-H features from a public causal DAG fabric."""
    if fabric.get("format") != "w7h_causal_dag_v1":
        raise ValueError("unexpected fabric format")
    events = fabric["events"]
    n = len(events)
    id_to_idx = {e["id"]: i for i, e in enumerate(events)}
    if len(id_to_idx) != n:
        raise ValueError("duplicate event id")
    preds = [tuple(id_to_idx[p] for p in e["preds"]) for e in events]
    for i in range(n):
        if len(set(preds[i])) != len(preds[i]) or i in preds[i]:
            raise ValueError("invalid predecessor set")
    succ = [[] for _ in range(n)]
    indeg = [0] * n
    for j in range(n):
        indeg[j] = len(preds[j])
        for i in preds[j]:
            succ[i].append(j)
    # Kahn topological order
    avail = [i for i in range(n) if indeg[i] == 0]
    topo = []
    deg = indeg[:]
    while avail:
        # deterministic: pick smallest index
        avail.sort()
        u = avail.pop(0)
        topo.append(u)
        for v in succ[u]:
            deg[v] -= 1
            if deg[v] == 0:
                avail.append(v)
    if len(topo) != n:
        raise ValueError("fabric is not acyclic")
    # transitive closure
    rows = [0] * n
    for i in range(n):
        m = 0
        for j in succ[i]:
            m |= (1 << j)
        rows[i] = m
    for k in range(n):
        bit = 1 << k
        rk = rows[k]
        for i in range(n):
            if rows[i] & bit:
                rows[i] |= rk
    # Every comparable unordered pair {i,j} appears exactly once in the strict
    # order closure (row of the earlier event), regardless of event id order.
    comp = sum(rows[i].bit_count() for i in range(n))
    denom = n * (n - 1) / 2.0
    order_frac = comp / denom if denom > 0 else 0.0
    d_mm = myrheim_meyer_dimension(order_frac)
    # longest chain / level profile
    height = [1] * n
    for u in topo:
        for v in succ[u]:
            if height[u] + 1 > height[v]:
                height[v] = height[u] + 1
    L = max(height) if height else 0
    d_chain = math.log(n) / math.log(L) if L > 1 else float("inf")
    level_count = {}
    for h in height:
        level_count[h] = level_count.get(h, 0) + 1
    lc = list(level_count.values())
    level_size_var = sum((c - sum(lc) / len(lc)) ** 2 for c in lc) / len(lc)
    max_level_size = max(lc)
    # exact-distance ancestor means m_d, d=1..5, over all events
    mean_a = {}
    for d in range(1, 6):
        total = 0
        for v in range(n):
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
            total += sum(1 for k, dv in dist.items() if dv == d)
        mean_a[d] = total / n
    cumulative = []
    running = 0.0
    for d in range(1, 6):
        running += mean_a[d]
        cumulative.append(running)
    cone_exp = _ols_slope([math.log(d) for d in range(1, 6)],
                          [math.log(c) if c > 0 else 0.0 for c in cumulative])
    # undirected ball growth
    und = [set() for _ in range(n)]
    for j, ps in enumerate(preds):
        for i in ps:
            und[i].add(j)
            und[j].add(i)
    balls = {}
    for rad in range(1, 5):
        sizes = []
        for v in range(n):
            seen = {v}
            frontier = [v]
            for _ in range(rad):
                nxt = []
                for u in frontier:
                    for w in und[u]:
                        if w not in seen:
                            seen.add(w)
                            nxt.append(w)
                frontier = nxt
            sizes.append(len(seen))
        balls[rad] = sum(sizes) / n
    ball_exp = _ols_slope([math.log(r) for r in range(1, 5)],
                          [math.log(balls[r]) for r in range(1, 5)])
    # all-pairs undirected mean shortest path
    dist_sum = 0
    dist_count = 0
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        frontier = [s]
        while frontier:
            nxt = []
            for u in frontier:
                for w in und[u]:
                    if dist[w] < 0:
                        dist[w] = dist[u] + 1
                        nxt.append(w)
            frontier = nxt
        for d in dist:
            if d > 0:
                dist_sum += d
                dist_count += 1
    mean_dist = dist_sum / dist_count if dist_count else 0.0
    # interval statistics (over comparable pairs)
    des = [set() for _ in range(n)]
    anc = [set() for _ in range(n)]
    for i in range(n):
        m = rows[i]
        while m:
            b = m & -m
            j = b.bit_length() - 1
            m ^= b
            des[i].add(j)
            anc[j].add(i)
    int_sizes = []
    num_diamonds = 0
    max_inter = 0
    for i in range(n):
        for j in des[i]:
            s = len(des[i] & anc[j])
            int_sizes.append(s)
            if s == 2:
                num_diamonds += 1
            if s > max_inter:
                max_inter = s
    mean_inter = sum(int_sizes) / len(int_sizes) if int_sizes else 0.0
    # degree features and assortativity
    outdeg = [len(succ[i]) for i in range(n)]
    in_deg = [len(preds[j]) for j in range(n)]
    tot_deg = [in_deg[i] + outdeg[i] for i in range(n)]
    xs = []
    ys = []
    for i in range(n):
        for j in succ[i]:
            xs.append(outdeg[i])
            ys.append(in_deg[j])
    if xs:
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        vx = sum((x - mx) ** 2 for x in xs)
        vy = sum((y - my) ** 2 for y in ys)
        assort = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                  / math.sqrt(vx * vy)) if vx > 0 and vy > 0 else 0.0
    else:
        assort = 0.0
    # undirected spectral radius estimate by deterministic power iteration
    x = [1.0] * n
    for _ in range(50):
        y = [sum(x[w] for w in und[i]) for i in range(n)]
        norm = math.sqrt(sum(v * v for v in y)) or 1.0
        x = [v / norm for v in y]
    Ax = [sum(x[w] for w in und[i]) for i in range(n)]
    spectral_radius = sum(x[i] * Ax[i] for i in range(n))
    n_edges = sum(len(p) for p in preds)
    features = {
        "n_events": n,
        "n_sources": sum(1 for d in in_deg if d == 0),
        "n_sinks": sum(1 for d in outdeg if d == 0),
        "n_edges": n_edges,
        "order_frac": order_frac,
        "d_mm": d_mm,
        "L": L,
        "d_chain": d_chain,
        "n_levels": len(level_count),
        "max_level_size": max_level_size,
        "level_size_var": level_size_var,
        "m1": mean_a[1],
        "m2": mean_a[2],
        "m3": mean_a[3],
        "m4": mean_a[4],
        "m5": mean_a[5],
        "cone_exp": cone_exp,
        "ball1": balls[1],
        "ball2": balls[2],
        "ball3": balls[3],
        "ball4": balls[4],
        "ball_exp": ball_exp,
        "mean_dist": mean_dist,
        "mean_inter": mean_inter,
        "max_inter": max_inter,
        "num_diamonds": num_diamonds,
        "assort": assort,
        "spectral_radius": spectral_radius,
        "two_paths_per_edge": (sum(in_deg[i] * outdeg[i] for i in range(n)) / n_edges
                               if n_edges else 0.0),
        "max_in_degree": max(in_deg) if in_deg else 0,
        "max_out_degree": max(outdeg) if outdeg else 0,
        "max_total_degree": max(tot_deg) if tot_deg else 0,
        "total_degree_mean": sum(tot_deg) / n if n else 0.0,
        "total_degree_var": (sum((d - sum(tot_deg) / n) ** 2 for d in tot_deg) / n
                             if n else 0.0),
        "in_degree_sq_sum": sum(d * d for d in in_deg),
        "out_degree_sq_sum": sum(d * d for d in outdeg),
        "in_degree_hist": _hist(in_deg),
        "out_degree_hist": _hist(outdeg),
        "total_degree_hist": _hist(tot_deg),
    }
    return features


def _feature_value(features, name):
    if name == "log1p_m3":
        return math.log(1.0 + features["m3"])
    if name == "log1p_m2":
        return math.log(1.0 + features["m2"])
    if name == "log_L":
        return math.log(max(1.0, features["L"]))
    if name == "log1p_num_diamonds":
        return math.log(1.0 + features["num_diamonds"])
    if name == "log1p_num_diamonds_per_N":
        return math.log(1.0 + features["num_diamonds"] / features["n_events"])
    if name == "log1p_mean_inter":
        return math.log(1.0 + features["mean_inter"])
    if name == "log_cone_exp":
        return math.log(max(1e-9, features["cone_exp"] + 0.1))
    return features[name]


def _vector(features, spec):
    return [_feature_value(features, name) for name in spec]


def _nearest_centroid(features, cal):
    spec = cal["feature_spec"]
    mu = cal["mu"]
    sd = cal["sd"]
    cen = cal["centroids"]
    v = _vector(features, spec)
    z = [(v[i] - mu[i]) / sd[i] for i in range(len(v))]
    best = None
    best_d = None
    for cls in sorted(cen.keys()):
        cc = cen[cls]
        d = sum((z[i] - cc[i]) ** 2 for i in range(len(z)))
        if best_d is None or d < best_d:
            best_d = d
            best = cls
    return best


def predict_from_features(features, calibration):
    n = features["n_events"]
    key = str(n)
    mb = calibration["metric_band"][key]
    v = features["ball_exp"]
    if v < mb["lo"] or v > mb["hi"]:
        pred_metric = "NONE"
    elif mb["g2_high"]:
        pred_metric = "G2" if v >= mb["tau"] else "G3"
    else:
        pred_metric = "G2" if v <= mb["tau"] else "G3"
    mm = calibration["mm_band"][key]
    v2 = features["d_mm"]
    if v2 < mm["lo"] or v2 > mm["hi"]:
        pred_mm = "NONE"
    elif mm["g2_low"]:
        pred_mm = "G2" if v2 <= mm["tau"] else "G3"
    else:
        pred_mm = "G2" if v2 >= mm["tau"] else "G3"
    pred_struct = _nearest_centroid(features, calibration["struct_nc"][key])
    return {
        "pred_metric": pred_metric,
        "pred_mm": pred_mm,
        "pred_struct": pred_struct,
    }


def observe_fabric(fabric, calibration):
    features = compute_features(fabric)
    preds = predict_from_features(features, calibration)
    return {"features": features, "predictions": preds}


def _probe_restricted_from_stdin():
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
    with open(CALIBRATION_FILE, "r", encoding="utf-8") as fh:
        calibration = json.load(fh)
    with open(public_path, "r", encoding="utf-8") as fh:
        bundle = json.load(fh)
    if bundle.get("format") != FORMAT_IN:
        raise SystemExit("unexpected public bundle format")
    predictions = []
    for example in bundle["examples"]:
        obs = observe_fabric(example["fabric"], calibration)
        predictions.append({
            "public_id": example["public_id"],
            "features": obs["features"],
            "pred_metric": obs["predictions"]["pred_metric"],
            "pred_mm": obs["predictions"]["pred_mm"],
            "pred_struct": obs["predictions"]["pred_struct"],
        })
    out = {
        "format": FORMAT_OUT,
        "observer": "w7h_multirule_causal_order_observer_v1",
        "predictions": predictions,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")
    self_report = {
        "format": "w7h_observer_self_report_v1",
        "observer": "w7h_multirule_causal_order_observer_v1",
        "pid": os.getpid(),
        "restricted_path_probe": probe,
        "n_predictions": len(predictions),
    }
    with open("observer_self_report.json", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(self_report, sort_keys=True, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
