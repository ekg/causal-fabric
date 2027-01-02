"""W7-H independent verifier (separate implementation from evaluator).

Usage: python3 -I independent_verify.py RUN_DIR

Re-verifies hashes, commitment/reveal ordering, salt blinding, public schema
and leak scans, observer source/import audit, sandbox isolation assertions,
a deterministic replay of the *same* generator.py with the revealed salt
(this reuses generator.py, so it is NOT an independent reconstruction of the
generator), fresh permutation and public-id-relabel observer runs, a core
subset of public feature recomputation, and independently recomputed headline
evaluation metrics; writes verification.json. Independence is limited to
recomputation/observer/protocol auditing; generator independence is not
claimed.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import os
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES4 = ("G2", "G3", "N2", "N3")
GEOM = ("G2", "G3")
FORBIDDEN_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "source_class", "twin", "null", "N", "split", "truth", "private",
    "generator", "evaluator", "rule", "construction", "dimension",
    "minkowski", "hasse", "degree_match", "edge_symdiff",
}
FORBIDDEN_TOKENS = ["G2", "G3", "N2", "N3", "W7H_", "mink", "Mink", "null",
                    "pair", "truth", "private", "generator", "evaluator",
                    "seed", "twin", "source", "hasse", "Hasse"]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONDONTWRITEBYTECODE": "1"}
TOKEN_DOMAIN = "W7H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W7H_PUBLIC_TOKEN_V1_LEGACY"
SANDBOX_FILES = ["frozen_calibration.json", "observer.py", "public_fabrics.json"]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_ts(t: str) -> datetime:
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    return datetime.fromisoformat(t)


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def auc(pos, neg):
    if not pos or not neg:
        return None
    w = 0.0
    for a in pos:
        for b in neg:
            if a > b:
                w += 1.0
            elif a == b:
                w += 0.5
    return w / (len(pos) * len(neg))


def _myrheim_r(d):
    return math.exp(math.lgamma(d + 1.0) + math.lgamma(d / 2.0)
                    - math.log(2.0) - math.lgamma(1.5 * d))


def _d_mm(r):
    if r >= 1.0:
        return 1.0
    if r <= _myrheim_r(30.0):
        return 30.0
    lo, hi = 1.0, 30.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _myrheim_r(mid) > r:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _feature_value(features, name):
    if name == "log1p_m3":
        return math.log(1.0 + features["m3"])
    if name == "log1p_m2":
        return math.log(1.0 + features["m2"])
    if name == "log_L":
        import math as _m
        return _m.log(max(1.0, features["L"]))
    if name == "log1p_num_diamonds":
        return math.log(1.0 + features["num_diamonds"])
    if name == "log1p_num_diamonds_per_N":
        return math.log(1.0 + features["num_diamonds"] / features["n_events"])
    if name == "log1p_mean_inter":
        return math.log(1.0 + features["mean_inter"])
    if name == "log_cone_exp":
        return math.log(max(1e-9, features["cone_exp"] + 0.1))
    return features[name]


def nearest_centroid(features, params, spec):
    mu = params["mu"]
    sd = params["sd"]
    cen = params["centroids"]
    v = [_feature_value(features, n) for n in spec]
    z = [(v[i] - mu[i]) / sd[i] for i in range(len(v))]
    best = None
    best_d = None
    for cls in sorted(cen.keys()):
        d = sum((z[i] - cen[cls][i]) ** 2 for i in range(len(z)))
        if best_d is None or d < best_d:
            best_d = d
            best = cls
    return best


def recompute_rules(feats, cal):
    nk = str(feats["n_events"])
    mb = cal["metric_band"][nk]
    v = feats["ball_exp"]
    if v < mb["lo"] or v > mb["hi"]:
        pm = "NONE"
    else:
        pm = ("G2" if v >= mb["tau"] else "G3") if mb["g2_high"] else ("G2" if v <= mb["tau"] else "G3")
    mm = cal["mm_band"][nk]
    v2 = feats["d_mm"]
    if v2 < mm["lo"] or v2 > mm["hi"]:
        pmm = "NONE"
    else:
        pmm = ("G2" if v2 <= mm["tau"] else "G3") if mm["g2_low"] else ("G2" if v2 >= mm["tau"] else "G3")
    ps = nearest_centroid(feats, cal["struct_nc"][nk], cal["struct_nc"][nk]["feature_spec"])
    return pm, pmm, ps


def _hist(vals):
    out = {}
    for v in vals:
        k = str(v)
        out[k] = out.get(k, 0) + 1
    return out


def core_public_features(fabric):
    """Independent small recomputation: n, edges, degree hists, order_frac, d_mm, L."""
    events = fabric["events"]
    n = len(events)
    idx = {e["id"]: i for i, e in enumerate(events)}
    preds = [[idx[p] for p in e["preds"]] for e in events]
    succ = [[] for _ in range(n)]
    indeg = [len(preds[i]) for i in range(n)]
    for j in range(n):
        for i in preds[j]:
            succ[i].append(j)
    # Kahn
    avail = [i for i in range(n) if indeg[i] == 0]
    deg = indeg[:]
    topo = []
    while avail:
        avail.sort()
        u = avail.pop(0)
        topo.append(u)
        for v in succ[u]:
            deg[v] -= 1
            if deg[v] == 0:
                avail.append(v)
    if len(topo) != n:
        return {"acyclic": False}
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
    comp = sum(rows[i].bit_count() for i in range(n))
    r = comp / (n * (n - 1) / 2.0)
    height = [1] * n
    for u in topo:
        for v in succ[u]:
            if height[u] + 1 > height[v]:
                height[v] = height[u] + 1
    outdeg = [len(succ[i]) for i in range(n)]
    tot = [indeg[i] + outdeg[i] for i in range(n)]
    return {
        "acyclic": True,
        "n_events": n,
        "n_edges": sum(indeg),
        "n_sources": sum(1 for d in indeg if d == 0),
        "n_sinks": sum(1 for d in outdeg if d == 0),
        "in_degree_hist": _hist(indeg),
        "out_degree_hist": _hist(outdeg),
        "total_degree_hist": _hist(tot),
        "max_in_degree": max(indeg),
        "max_out_degree": max(outdeg),
        "order_frac": r,
        "d_mm": _d_mm(r),
        "L": max(height),
    }


def make_perm(doc, seed):
    rng = random.Random(seed)
    out = []
    for ex in doc["examples"]:
        ev = ex["fabric"]["events"]
        n = len(ev)
        perm = list(range(n))
        rng.shuffle(perm)
        ne = []
        for e in ev:
            ps = [perm[p] for p in e["preds"]]
            rng.shuffle(ps)
            ne.append({"id": perm[e["id"]], "preds": ps})
        rng.shuffle(ne)
        out.append({"public_id": ex["public_id"],
                    "fabric": {"format": ex["fabric"]["format"], "events": ne}})
    rng.shuffle(out)
    return {"format": doc["format"], "examples": out}


def make_relabel(doc, seed):
    rng = random.Random(seed)
    n = len(doc["examples"])
    ids = sorted({hashlib.sha256(f"VERIFY_RELABEL|{seed}|{i}".encode()).hexdigest()[:16]
                  for i in range(n)})
    rng.shuffle(ids)
    out = []
    bmap = {}
    for ex, nid in zip(doc["examples"], ids):
        bmap[nid] = ex["public_id"]
        out.append({"public_id": nid, "fabric": ex["fabric"]})
    rng.shuffle(out)
    return {"format": doc["format"], "examples": out}, bmap


def run_obs(sandbox, bundle, seed_tag):
    sandbox.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "observer.py", sandbox / "observer.py")
    shutil.copyfile(HERE / "frozen_calibration.json", sandbox / "frozen_calibration.json")
    (sandbox / "public_fabrics.json").write_text(
        json.dumps(bundle, sort_keys=True, separators=(",", ":")) + "\n")
    proc = subprocess.run(
        [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
        cwd=str(sandbox), env=dict(MIN_ENV), capture_output=True, text=True, timeout=300,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"observer subprocess failed ({seed_tag}): {proc.stderr[-1000:]}")
    return json.loads((sandbox / "predictions.json").read_text())


def pred_key(r):
    return (r["pred_metric"], r["pred_mm"], r["pred_struct"],
            json.dumps(r["features"], sort_keys=True, separators=(",", ":")))


def basic4(records, key):
    true = [r["class"] for r in records]
    pred = [r[key] for r in records]
    conf = {t: {p: 0 for p in CLASSES4} for t in CLASSES4}
    for t, p in zip(true, pred):
        conf[t][p] += 1
    rec = {c: (conf[c][c] / sum(conf[c].values()) if sum(conf[c].values()) else None)
           for c in CLASSES4}
    vals = [v for v in rec.values() if v is not None]
    return {
        "accuracy": sum(1 for t, p in zip(true, pred) if t == p) / len(records),
        "balanced_accuracy": sum(vals) / len(vals) if vals else 0.0,
        "per_class_recall": rec,
        "confusion_matrix": conf,
    }


def geom_stats(records, key):
    geom = [r for r in records if r["class"] in GEOM]
    nulls = [r for r in records if r["class"] not in GEOM]
    return {
        "geometric_2class_accuracy": sum(1 for r in geom if r[key] == r["class"]) / len(geom),
        "null_false_geometry_rate": sum(1 for r in nulls if r[key] in GEOM) / len(nulls),
        "N2_false_geometry_rate": (sum(1 for r in nulls if r["class"] == "N2" and r[key] in GEOM)
                                   / sum(1 for r in nulls if r["class"] == "N2")),
        "N3_false_geometry_rate": (sum(1 for r in nulls if r["class"] == "N3" and r[key] in GEOM)
                                   / sum(1 for r in nulls if r["class"] == "N3")),
    }


def paired_same(records, pairs, key):
    by = {r["public_id"]: r for r in records}
    out = {}
    all_same = 0
    all_ns = 0
    for s, n in pairs:
        if by[s["public_id"]][key] == by[n["public_id"]][key]:
            all_same += 1
        if by[n["public_id"]][key] == s["class"]:
            all_ns += 1
    out["all_pairs"] = {"paired_same_prediction_rate": all_same / len(pairs),
                        "paired_null_pred_source_class_rate": all_ns / len(pairs)}
    return out


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1:
        raise SystemExit("usage: independent_verify.py RUN_DIR")
    run_dir = Path(argv[0]).resolve()
    checks = {}
    failures = []

    def record(name, ok, detail=None):
        checks[name] = {"ok": bool(ok)}
        if detail is not None:
            checks[name]["detail"] = detail
        if not ok:
            failures.append(name)

    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    evaluation = json.loads((run_dir / "evaluation" / "evaluation.json").read_text())
    public_doc = json.loads((run_dir / "public" / "public_fabrics.json").read_text())
    truth_doc = json.loads((run_dir / "private" / "truth_private.json").read_text())
    pred_doc = json.loads((run_dir / "predictions.json").read_text())
    truth_commit = json.loads((run_dir / "commitment" / "truth_commitment.json").read_text())
    pre_commit = json.loads((run_dir / "commitment" / "prereveal_commitment.json").read_text())
    reveal = json.loads((run_dir / "commitment" / "salt_reveal.json").read_text())
    blinding = json.loads((run_dir / "blinding_audit.json").read_text())
    calibration = json.loads((HERE / "frozen_calibration.json").read_text())

    # 1. hashes
    n = len(public_doc["examples"])
    file_hashes = protocol["file_hashes"]
    actual_hashes = {
        "PREREGISTRATION.md": sha256_file(HERE / "PREREGISTRATION.md"),
        "frozen_calibration.json": sha256_file(HERE / "frozen_calibration.json"),
        "generator.py": sha256_file(HERE / "generator.py"),
        "observer.py": sha256_file(HERE / "observer.py"),
        "evaluator.py": sha256_file(HERE / "evaluator.py"),
        "audit_blinding.py": sha256_file(HERE / "audit_blinding.py"),
        "public_fabrics.json": sha256_file(run_dir / "public" / "public_fabrics.json"),
        "truth_private.json": sha256_file(run_dir / "private" / "truth_private.json"),
        "predictions.json": sha256_file(run_dir / "predictions.json"),
        "salt_reveal.json": sha256_file(run_dir / "commitment" / "salt_reveal.json"),
        "blinding_audit.json": sha256_file(run_dir / "blinding_audit.json"),
    }
    for k, v in actual_hashes.items():
        record(f"hash_protocol_{k}", file_hashes.get(k) == v)
    sha_map = {
        "predictions_sha256": "predictions.json",
        "truth_sha256": "truth_private.json",
        "public_sha256": "public_fabrics.json",
        "observer_script_sha256": "observer.py",
        "generator_script_sha256": "generator.py",
        "calibration_sha256": "frozen_calibration.json",
        "prereg_sha256": "PREREGISTRATION.md",
        "salt_reveal_sha256": "salt_reveal.json",
    }
    for k, fname in sha_map.items():
        record(f"precommit_{k}", pre_commit.get(k) == actual_hashes[fname])
    record("precommit_truth_commitment_sha256",
           pre_commit.get("truth_commitment_sha256") == sha256_file(run_dir / "commitment" / "truth_commitment.json"))
    for k in ("truth_sha256", "public_sha256", "generator_script_sha256",
              "calibration_sha256", "prereg_sha256"):
        record(f"truthcommit_{k}", truth_commit.get(k) == actual_hashes[sha_map[k]])

    # 2. salt and ordering
    salt_hex = reveal["salt_hex"]
    salt_bytes = bytes.fromhex(salt_hex)
    record("salt_16_bytes", len(salt_bytes) == 16)
    record("salt_commitment_hash",
           hashlib.sha256(salt_bytes).hexdigest() == truth_commit["salt_commitment_sha256"])
    record("salt_reveal_hash_matches",
           hashlib.sha256(salt_bytes).hexdigest() == reveal["salt_sha256"])
    record("salt_absent_from_public", salt_hex not in json.dumps(public_doc))
    procs = {p["label"]: p for p in protocol["processes"]}
    record("processes_all_exit_0",
           all(p.get("exit_code") == 0 and not p.get("timed_out")
               for p in protocol["processes"]))
    pids = [p.get("pid") for p in protocol["processes"] if p.get("pid") is not None]
    record("processes_distinct_pids", len(pids) == len(set(pids)))
    try:
        t_truth_c = parse_ts(truth_commit["created_utc"])
        t_obs_start = parse_ts(procs["observer"]["start_utc"])
        t_obs_end = max(parse_ts(procs[lbl]["end_utc"])
                        for lbl in ("observer", "audit_observer_permutation",
                                    "audit_observer_public_id_relabel"))
        t_reveal = parse_ts(reveal["created_utc"])
        t_pre = parse_ts(pre_commit["created_utc"])
        t_eval = parse_ts(procs["evaluator"]["start_utc"])
        record("order_truth_before_observer", t_truth_c <= t_obs_start)
        record("order_observers_before_reveal", t_obs_end <= t_reveal)
        record("order_reveal_before_precommit", t_reveal <= t_pre)
        record("order_precommit_before_evaluator", t_pre < t_eval)
    except Exception as exc:
        record("order_timestamps", False, str(exc))
    for lbl in ("observer", "audit_observer_permutation", "audit_observer_public_id_relabel"):
        ctx = json.dumps({k: procs[lbl].get(k) for k in ("command", "cwd", "env_keys")})
        record(f"salt_absent_ctx_{lbl}", salt_hex not in ctx)

    # 3. blinding audit independent core
    with_salt_ids = 0
    legacy_ids = 0
    for i, ex in enumerate(public_doc["examples"]):
        if hashlib.sha256(f"{TOKEN_DOMAIN}|{salt_hex}|{truth_doc['split']}|{i}".encode()).hexdigest()[:16] == ex["public_id"]:
            with_salt_ids += 1
        if hashlib.sha256(f"{LEGACY_TOKEN_DOMAIN}|{truth_doc['split']}|{i}".encode()).hexdigest()[:16] == ex["public_id"]:
            legacy_ids += 1
    record("blinding_with_salt_public_ids_all", with_salt_ids == n)
    record("blinding_legacy_public_ids_zero", legacy_ids == 0)
    record("blinding_audit_with_salt_truth_all",
           blinding["with_revealed_salt"]["truth_records_exact_matches"] == n)
    record("blinding_audit_mapping_unknown",
           blinding["without_secret"]["mapping_unknown_without_secret"] is True)

    # 4. public schema/leak (independent scan)
    text = json.dumps(public_doc, sort_keys=True, separators=(",", ":"))
    leak_tokens = [t for t in FORBIDDEN_TOKENS if t in text]
    record("schema_no_forbidden_tokens", not leak_tokens, leak_tokens[:10])
    record("schema_public_ids_unique",
           len({ex["public_id"] for ex in public_doc["examples"]}) == n)
    record("schema_truth_coverage",
           set(truth_doc["examples"]) == {ex["public_id"] for ex in public_doc["examples"]})
    feature_core = {}
    schema_ok = True
    for ex in public_doc["examples"]:
        fab = ex["fabric"]
        if fab.get("format") != "w7h_causal_dag_v1":
            schema_ok = False
            continue
        events = fab["events"]
        ids = sorted(e["id"] for e in events)
        if ids != list(range(len(events))):
            schema_ok = False
        for e in events:
            if set(e.keys()) != {"id", "preds"}:
                schema_ok = False
            if e["id"] in e["preds"] or len(set(e["preds"])) != len(e["preds"]):
                schema_ok = False
    record("schema_valid_event_sets", schema_ok)
    for ex in public_doc["examples"]:
        cf = core_public_features(ex["fabric"])
        feature_core[ex["public_id"]] = cf
        if not cf.get("acyclic"):
            record("public_acyclic_all", False)
            break
    else:
        record("public_acyclic_all", True)

    # 5. observer source audit
    obs_src = (HERE / "observer.py").read_text()
    tree = ast.parse(obs_src)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    record("observer_imports_whitelist", imports.issubset({"json", "math", "os", "sys"}), sorted(imports))
    record("observer_no_forbidden_strings",
           not any(t in obs_src for t in ["import generator", "from generator", "generator.py",
                                          "truth", "private", "evaluator", "run_experiment",
                                          "PREREGISTRATION", "W7H_"]))
    record("observer_audit_hook_present", "addaudithook" in obs_src)

    # 6. isolation protocol
    summary = protocol["isolation_assertions"]["summary"]
    for k, v in summary.items():
        record(f"isolation_{k}", v is True)
    iso = protocol["isolation_assertions"]["observer"]
    record("isolation_sandbox_files_exact", iso["sandbox_files_before"] == SANDBOX_FILES)
    record("isolation_private_mode_0o0", iso["private_dir_mode_during_all_observers"] == "0o0")
    record("isolation_sandbox_root_outside", iso["sandbox_root_outside_run_eval"] is True)
    record("isolation_sandbox_removed", iso["sandbox_root_removed_after_run"] is True)
    record("audit_permutation_identical", protocol["audits"]["permutation"]["predictions_identical"] is True)
    record("audit_relabel_identical", protocol["audits"]["public_id_relabel"]["predictions_identical"] is True)

    # 7. deterministic generator replay
    tmp = Path(tempfile.mkdtemp(prefix="w7h_verify_"))
    try:
        replay_pub = tmp / "public.json"
        replay_truth = tmp / "truth.json"
        env = dict(MIN_ENV)
        env["W7H_SALT_HEX"] = salt_hex
        proc = subprocess.run(
            [sys.executable, "-I", str(HERE / "generator.py"), "--split", truth_doc["split"],
             "--out-public", str(replay_pub), "--out-truth", str(replay_truth)],
            cwd=str(HERE), env=env, capture_output=True, text=True, timeout=600,
        )
        record("generator_replay_exit_0", proc.returncode == 0)
        record("generator_replay_public_hash",
               proc.returncode == 0 and sha256_file(replay_pub) == actual_hashes["public_fabrics.json"])
        record("generator_replay_truth_hash",
               proc.returncode == 0 and sha256_file(replay_truth) == actual_hashes["truth_private.json"])

        # 8. fresh permutation / relabel observer audits
        perm_bundle = make_perm(public_doc, 99173)
        perm_pred = run_obs(tmp / "sandbox_perm", perm_bundle, "perm")
        p_official = {r["public_id"]: pred_key(r) for r in pred_doc["predictions"]}
        p_perm = {r["public_id"]: pred_key(r) for r in perm_pred["predictions"]}
        record("verify_permutation_invariance",
               set(p_official) == set(p_perm) and all(p_official[k] == p_perm[k] for k in p_official))
        rel_bundle, bmap = make_relabel(public_doc, 55231)
        rel_pred = run_obs(tmp / "sandbox_relabel", rel_bundle, "relabel")
        p_rel = {bmap[r["public_id"]]: pred_key(r) for r in rel_pred["predictions"]}
        record("verify_relabel_invariance",
               set(p_official) == set(p_rel) and all(p_official[k] == p_rel[k] for k in p_official))

        # 9. feature subset check from independent core recomputation
        pred_by_id = {r["public_id"]: r for r in pred_doc["predictions"]}
        feat_ok = True
        max_err = {"order_frac": 0.0, "d_mm": 0.0, "L": 0.0}
        for pid, cf in feature_core.items():
            pf = pred_by_id[pid]["features"]
            for k in ("n_events", "n_edges", "n_sources", "n_sinks",
                      "in_degree_hist", "out_degree_hist", "total_degree_hist",
                      "max_in_degree", "max_out_degree"):
                if cf[k] != pf[k]:
                    feat_ok = False
            for k in ("order_frac", "d_mm"):
                err = abs(cf[k] - pf[k])
                max_err[k] = max(max_err[k], err)
                if err > 1e-9:
                    feat_ok = False
            if cf["L"] != pf["L"]:
                feat_ok = False
        record("independent_core_features_match", feat_ok, max_err)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 10. independent metric recomputation from predictions+truth+calibration
    tmap = truth_doc["examples"]
    records = []
    for pid, tr in sorted(tmap.items()):
        pr = pred_by_id[pid]
        pm, pmm, ps = recompute_rules(pr["features"], calibration)
        records.append({
            "public_id": pid, "class": tr["class"], "source_class": tr["source_class"],
            "kind": tr["kind"], "pair_id": tr["pair_id"], "N": tr["N"],
            "features": pr["features"], "pred_metric": pm, "pred_mm": pmm,
            "pred_struct": ps, "stored_pred_metric": pr["pred_metric"],
            "stored_pred_mm": pr["pred_mm"], "stored_pred_struct": pr["pred_struct"],
        })
    record("stored_predictions_match_recomputed_rules",
           all(r["pred_metric"] == r["stored_pred_metric"]
               and r["pred_mm"] == r["stored_pred_mm"]
               and r["pred_struct"] == r["stored_pred_struct"] for r in records))
    pairs_by = {}
    for r in records:
        pairs_by.setdefault(r["pair_id"], {})[r["kind"]] = r
    pairs = [(v["source"], v["null"]) for _, v in sorted(pairs_by.items())]

    gm = geom_stats(records, "pred_metric")
    gmm = geom_stats(records, "pred_mm")
    gs = basic4(records, "pred_struct")
    pmm = paired_same(records, pairs, "pred_metric")["all_pairs"]
    pmmmm = paired_same(records, pairs, "pred_mm")["all_pairs"]

    def med(vals):
        return statistics.median(vals)

    g2_dmm = [r["features"]["d_mm"] for r in records if r["class"] == "G2"]
    g3_dmm = [r["features"]["d_mm"] for r in records if r["class"] == "G3"]
    all_pairs = pairs
    ball_diffs = [n["features"]["ball_exp"] - s["features"]["ball_exp"] for s, n in all_pairs]
    dmm_diffs = [n["features"]["d_mm"] - s["features"]["d_mm"] for s, n in all_pairs]
    edge_sym = [n["edge_symdiff_fraction"] if "edge_symdiff_fraction" in n
                else tmap[n["public_id"]]["edge_symdiff_fraction"] for s, n in all_pairs]
    degree_matched = 0
    noniso = 0
    matched_keys = ["n_events", "n_sources", "n_sinks", "n_edges",
                    "in_degree_hist", "out_degree_hist", "total_degree_hist",
                    "max_in_degree", "max_out_degree"]
    for s, n in all_pairs:
        sf, nf = s["features"], n["features"]
        if all(sf[k] == nf[k] for k in matched_keys):
            degree_matched += 1
        if any(abs(sf[k] - nf[k]) > 1e-12 for k in ("order_frac", "L", "m2", "m3")):
            noniso += 1
    per_class_auc = {}
    for src_c in GEOM:
        ps = [(s, n) for s, n in pairs if s["class"] == src_c]
        for k in ("ball_exp", "d_mm", "m3"):
            per_class_auc[f"{src_c}_{k}"] = auc([s["features"][k] for s, n in ps],
                                                [n["features"][k] for s, n in ps])
    # metadata baseline
    meta = calibration["metadata_nc"]
    spec = meta["feature_vector_definition"]
    meta_preds = []
    for r in records:
        params = meta["per_N"][str(r["N"])]
        mu, sd, cen = params["mu"], params["sd"], params["centroids"]
        v = [r["features"][k] for k in spec]
        z = [(v[i] - mu[i]) / sd[i] for i in range(len(v))]
        best = None
        bd = None
        for c in sorted(cen):
            d = sum((z[i] - cen[c][i]) ** 2 for i in range(len(z)))
            if bd is None or d < bd:
                bd = d
                best = c
        meta_preds.append(best)
    meta_ba = basic4([{"class": r["class"], "mp": mp} for r, mp in zip(records, meta_preds)], "mp")
    # recomputed checks
    h1 = {
        "geometric_2class_accuracy_ge_0.95": gmm["geometric_2class_accuracy"] >= 0.95,
        "median_dmm_G2_in_1.75_2.25": 1.75 <= med(g2_dmm) <= 2.25,
        "median_dmm_G3_in_2.75_3.25": 2.75 <= med(g3_dmm) <= 3.25,
        "auc_dmm_G2_vs_G3_le_0.10": auc(g2_dmm, g3_dmm) <= 0.10,
    }
    h2 = {
        "metric_geometric_accuracy_ge_0.85": gm["geometric_2class_accuracy"] >= 0.85,
        "metric_null_false_geometry_rate_ge_0.75": gm["null_false_geometry_rate"] >= 0.75,
        "metric_paired_abs_median_ball_shift_le_0.05": abs(med(ball_diffs)) <= 0.05,
        "metric_inversion_G2_gt_G3_all_sizes": all(
            med([r["features"]["ball_exp"] for r in records if r["class"] == "G2" and r["N"] == N])
            > med([r["features"]["ball_exp"] for r in records if r["class"] == "G3" and r["N"] == N])
            for N in (48, 64, 80)),
        "metric_paired_same_prediction_rate_ge_0.70": pmm["paired_same_prediction_rate"] >= 0.70,
        "auc_ball_source_vs_null_G2_in_0.25_0.75": 0.25 <= per_class_auc["G2_ball_exp"] <= 0.75,
        "auc_ball_source_vs_null_G3_in_0.25_0.75": 0.25 <= per_class_auc["G3_ball_exp"] <= 0.75,
    }
    h3 = {
        "paired_abs_median_dmm_shift_le_0.05": abs(med(dmm_diffs)) <= 0.05,
        "auc_dmm_source_vs_null_G2_in_0.25_0.75": 0.25 <= per_class_auc["G2_d_mm"] <= 0.75,
        "auc_dmm_source_vs_null_G3_in_0.25_0.75": 0.25 <= per_class_auc["G3_d_mm"] <= 0.75,
        "mm_paired_same_prediction_rate_ge_0.75": pmmmm["paired_same_prediction_rate"] >= 0.75,
        "auc_m3_source_vs_null_G2_in_0.25_0.75": 0.25 <= per_class_auc["G2_m3"] <= 0.75,
        "auc_m3_source_vs_null_G3_in_0.25_0.75": 0.25 <= per_class_auc["G3_m3"] <= 0.75,
    }
    h4 = {
        "mm_geometric_accuracy_ge_0.95": gmm["geometric_2class_accuracy"] >= 0.95,
        "mm_overall_false_geometry_rate_ge_0.75": gmm["null_false_geometry_rate"] >= 0.75,
        "mm_N2_false_geometry_rate_ge_0.75": gmm["N2_false_geometry_rate"] >= 0.75,
        "mm_N3_false_geometry_rate_ge_0.75": gmm["N3_false_geometry_rate"] >= 0.75,
    }
    rec = gs["per_class_recall"]
    h5 = {
        "struct_4way_balanced_accuracy_ge_0.65": gs["balanced_accuracy"] >= 0.65,
        "struct_4way_accuracy_ge_0.60": gs["accuracy"] >= 0.60,
        "struct_min_class_recall_ge_0.40": all(rec[c] >= 0.40 for c in CLASSES4),
        "metadata_baseline_balanced_accuracy_le_0.60": meta_ba["balanced_accuracy"] <= 0.60,
    }
    h6 = {
        "degree_matched_pairs_eq_48": degree_matched == len(pairs),
        "non_isomorphic_certificate_pairs_eq_48": noniso == len(pairs),
        "median_edge_symdiff_fraction_ge_0.50": med(edge_sym) >= 0.50,
        "metadata_baseline_balanced_accuracy_le_0.60": meta_ba["balanced_accuracy"] <= 0.60,
    }
    re_checks = {"H1_myrheim_meyer_geometry": h1, "H2_naive_metric": h2,
                 "H3_mm_m3_blind_to_matched_null": h3,
                 "H4_mm_band_rejection_fails": h4,
                 "H5_structural_observer": h5,
                 "H6_matched_control_audits": h6}
    mismatches = []
    if evaluation["hypothesis_checks"] != re_checks:
        mismatches.append("hypothesis_checks")
    # compare selected evaluation fields
    exp_cmp = {
        "n_examples": len(records),
        "n_pairs": len(pairs),
        "class_counts": {c: sum(1 for r in records if r["class"] == c) for c in CLASSES4},
        "o_struct_acc": gs["accuracy"],
        "o_struct_ba": gs["balanced_accuracy"],
        "o_metric_geom_acc": gm["geometric_2class_accuracy"],
        "o_mm_geom_acc": gmm["geometric_2class_accuracy"],
        "o_metric_false_geom": gm["null_false_geometry_rate"],
        "o_mm_false_geom": gmm["null_false_geometry_rate"],
        "o_metric_paired_same": pmm["paired_same_prediction_rate"],
        "o_mm_paired_same": pmmmm["paired_same_prediction_rate"],
        "metadata_ba": meta_ba["balanced_accuracy"],
        "degree_matched": degree_matched,
        "noniso": noniso,
        "median_edge_symdiff": med(edge_sym),
    }
    got_cmp = {
        "n_examples": evaluation["n_examples"],
        "n_pairs": evaluation["n_pairs"],
        "class_counts": evaluation["class_counts"],
        "o_struct_acc": evaluation["O_struct"]["accuracy"],
        "o_struct_ba": evaluation["O_struct"]["balanced_accuracy"],
        "o_metric_geom_acc": evaluation["O_metric"]["geometric"]["geometric_2class_accuracy"],
        "o_mm_geom_acc": evaluation["O_MM"]["geometric"]["geometric_2class_accuracy"],
        "o_metric_false_geom": evaluation["O_metric"]["geometric"]["null_false_geometry_rate"],
        "o_mm_false_geom": evaluation["O_MM"]["geometric"]["null_false_geometry_rate"],
        "o_metric_paired_same": evaluation["O_metric"]["paired"]["all_pairs"]["paired_same_prediction_rate"],
        "o_mm_paired_same": evaluation["O_MM"]["paired"]["all_pairs"]["paired_same_prediction_rate"],
        "metadata_ba": evaluation["metadata_baseline"]["balanced_accuracy"],
        "degree_matched": evaluation["matched_feature_matching"]["groups_with_identical_matched_features"],
        "noniso": evaluation["matched_feature_matching"]["non_isomorphic_certificate_pairs"],
        "median_edge_symdiff": evaluation["matched_feature_matching"]["median_edge_symdiff_fraction"],
    }
    for k in exp_cmp:
        a, b = exp_cmp[k], got_cmp[k]
        same = (abs(a - b) <= 1e-12) if isinstance(a, float) and isinstance(b, float) else (a == b)
        if not same:
            mismatches.append(f"{k}: {a!r} != {b!r}")
    record("independent_metrics_match_evaluation", not mismatches, mismatches)
    record("evaluation_prereg_all_checked_pass_matches",
           evaluation["prereg_all_checked_pass"] == all(all(v.values()) for v in re_checks.values()))

    verdict = {
        "format": "w7h_verification_v1",
        "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "run_dir": str(run_dir),
        "ok": not failures and not mismatches,
        "n_checks": len(checks),
        "failures": failures,
        "metric_mismatches": mismatches,
        "checks": checks,
        "independent_recompute": {
            "n_examples": len(records),
            "n_pairs": len(pairs),
            "o_struct_accuracy": gs["accuracy"],
            "o_struct_balanced_accuracy": gs["balanced_accuracy"],
            "o_metric_geometric_accuracy": gm["geometric_2class_accuracy"],
            "o_mm_geometric_accuracy": gmm["geometric_2class_accuracy"],
            "o_metric_null_false_geometry_rate": gm["null_false_geometry_rate"],
            "o_mm_null_false_geometry_rate": gmm["null_false_geometry_rate"],
            "o_metric_paired_same_rate": pmm["paired_same_prediction_rate"],
            "o_mm_paired_same_rate": pmmmm["paired_same_prediction_rate"],
            "metadata_baseline_balanced_accuracy": meta_ba["balanced_accuracy"],
            "degree_matched_pairs": degree_matched,
            "non_isomorphic_pairs": noniso,
            "median_edge_symdiff_fraction": med(edge_sym),
            "prereg_all_checked_pass_recomputed": all(all(v.values()) for v in re_checks.values()),
        },
    }
    out = run_dir / "verification.json"
    out.write_text(json.dumps(verdict, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"ok": verdict["ok"], "n_checks": verdict["n_checks"],
                      "failures": failures, "metric_mismatches": mismatches}, sort_keys=True))
    return 0 if verdict["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
