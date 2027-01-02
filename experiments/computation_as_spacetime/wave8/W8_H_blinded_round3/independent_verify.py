"""W8-H independent verifier (separate implementation from evaluator).

Usage: python3 -I independent_verify.py RUN_DIR

Re-verifies hashes, commitment/reveal ordering, salt blinding, public schema
and leak scans, observer source/import audit, sandbox isolation assertions, a
deterministic replay of the same generator.py with the revealed salt (reusing
generator.py, so this is NOT an independent reconstruction of the generator),
fresh permutation and public-id-relabel observer runs, independent
recomputation of core public features, and independently recomputed headline
evaluation metrics and pre-registered check statuses; writes verification.json.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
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
CLASSES3 = ("P", "R", "S")
ALL_CLASSES = ("P", "R", "S", "I")
OBSERVERS = ("untyped", "census1", "motif2", "typed")
LEVELS = 8
SYMBOLS = 4
T_GEN = 7
TOKEN_DOMAIN = "W8H_PUBLIC_TOKEN_v1"
CLASS_ORDER = ("P", "R", "S", "I")
TSTAR_CHOICES = (2, 3, 4)
FORBIDDEN_KEYS = {"class", "family", "kind", "pair", "pair_id", "seed",
                  "source", "twin", "null", "split", "truth", "private",
                  "generator", "evaluator", "rule", "construction",
                  "lane", "level", "tstar", "continuity"}
ALLOWED_IMPORTS = {"json", "math", "os", "sys"}
OBSERVER_FORBIDDEN = ["import generator", "from generator", "generator.py",
                      "truth", "private", "evaluator", "run_experiment",
                      "PREREGISTRATION", "pair_index", "source_index",
                      "W8H_", "shuffle", "reattach", "tstar", "salt"]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "PYTHONDONTWRITEBYTECODE": "1"}


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_ts(text):
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def round6(x):
    return None if x is None else round(x, 6)


def mean(vals):
    return sum(vals) / len(vals) if vals else None


def median(vals):
    return statistics.median(vals) if vals else None


# ---------------------------------------------------------------------------
# Independent public analysis
# ---------------------------------------------------------------------------

def analyze(fabric):
    events = fabric["events"]
    n = len(events)
    idx = {e["id"]: i for i, e in enumerate(events)}
    sym = [e["sym"] for e in events]
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for j, e in enumerate(events):
        for p in e["preds"]:
            i = idx[p]
            preds[j].append(i)
            succ[i].append(j)
    indeg = [len(preds[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    level = [0] * n
    count = 0
    while avail:
        avail.sort()
        u = avail.pop(0)
        count += 1
        for v in succ[u]:
            level[v] = max(level[v], level[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    if count != n:
        raise ValueError("cyclic")
    e = idx[fabric["intervention_id"]]

    def reach(adj, s):
        seen = {s}
        st = [s]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        return seen - {s}

    anc = reach(preds, e)
    desc = reach(succ, e)
    a2 = sum(1 for v in anc if sym[v] == 2)
    d2 = sum(1 for v in desc if sym[v] == 2)
    p2_232 = 0
    for u in range(n):
        if sym[u] == 2:
            for v in succ[u]:
                if sym[v] == 3:
                    for w in succ[v]:
                        if sym[w] == 2:
                            p2_232 += 1
    typed_2to2 = 0
    for u in range(n):
        if sym[u] == 2:
            for v in reach(succ, u):
                if sym[v] == 2:
                    typed_2to2 += 1
    sym_hist = [sum(1 for v in range(n) if sym[v] == s) for s in range(SYMBOLS)]
    level_sym = [sum(1 for v in range(n) if sym[v] == s and level[v] == L)
                 for s in range(SYMBOLS) for L in range(LEVELS)]
    level_hist = [sum(1 for v in range(n) if level[v] == L) for L in range(LEVELS)]
    edge_type = [0] * 16
    edges = set()
    for j in range(n):
        for i in preds[j]:
            edges.add((i, j))
            edge_type[sym[i] * 4 + sym[j]] += 1
    indeg_v = [len(preds[i]) for i in range(n)]
    outdeg_v = [len(succ[i]) for i in range(n)]
    return {
        "n": n, "m": len(edges), "sym": sym, "edges": edges, "idx": idx,
        "idx_to_id": [e["id"] for e in events], "level": level, "e": e,
        "sym_hist": sym_hist, "level_sym": level_sym, "level_hist": level_hist,
        "edge_type": edge_type, "indeg_v": indeg_v, "outdeg_v": outdeg_v,
        "a2": a2, "d2": d2, "continuity": a2 > 0 and d2 > 0,
        "p2_232": p2_232, "typed_2to2": typed_2to2,
        "pre2": sum(1 for v in range(n) if sym[v] == 2 and level[v] < level[e]),
        "post2": sum(1 for v in range(n) if sym[v] == 2 and level[v] > level[e]),
        "e_level": level[e],
    }


def metrics_from_records(records, obs):
    def p(r):
        return r["pred_" + obs]
    labels = [r["class"] for r in records]
    idx_primary = [i for i, r in enumerate(records) if r["class"] in CLASSES3]
    recalls = {}
    for c in CLASSES3:
        idxs = [i for i in idx_primary if labels[i] == c]
        recalls[c] = round6(sum(1 for i in idxs if p(records[i]) == c) / len(idxs))
    ba3 = round6(sum(recalls.values()) / 3.0)
    acc3 = round6(sum(1 for i in idx_primary if p(records[i]) == labels[i])
                  / len(idx_primary))
    tba = {}
    for other in ("R", "S", "I"):
        ip = [i for i, r in enumerate(records) if r["class"] == "P"]
        io = [i for i, r in enumerate(records) if r["class"] == other]
        ap = sum(1 for i in ip if p(records[i]) == "P") / len(ip)
        ao = sum(1 for i in io if p(records[i]) != "P") / len(io)
        tba[other] = round6((ap + ao) / 2.0)
    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i
    same, auc = {}, {}
    for other in ("R", "S", "I"):
        s = 0
        w = 0.0
        tot = 0
        for pair, got in by_pair.items():
            if "P" in got and other in got:
                tot += 1
                s += 1 if p(records[got["P"]]) == p(records[got[other]]) else 0
                sP = records[got["P"]]["score_" + obs]
                sO = records[got[other]]["score_" + obs]
                w += 1.0 if sP > sO else (0.5 if sP == sO else 0.0)
        same[other] = {"same": s, "n": tot, "rate": round6(s / tot)}
        auc[other] = round6(w / tot)
    truth_agree = {}
    for cls in ("P", "R", "I"):
        idxs = [i for i, r in enumerate(records) if r["class"] == cls]
        agree = sum(1 for i in idxs if (p(records[i]) == "P") == records[i]["continuity"])
        truth_agree[cls] = {"agree": agree, "n": len(idxs),
                            "rate": round6(agree / len(idxs))}
    return {"three_way_ba": ba3, "three_way_accuracy": acc3,
            "three_way_recalls": recalls, "two_class_ba": tba,
            "paired_same": same, "paired_auc": auc,
            "truth_agreement": truth_agree}


def make_permuted(bundle, seed):
    rng = random.Random(seed)
    out = []
    for ex in bundle["examples"]:
        fab = ex["fabric"]
        n = len(fab["events"])
        perm = list(range(n))
        rng.shuffle(perm)
        new_events = []
        for e in fab["events"]:
            ps = [perm[p] for p in e["preds"]]
            rng.shuffle(ps)
            new_events.append({"id": perm[e["id"]], "preds": ps, "sym": e["sym"]})
        rng.shuffle(new_events)
        out.append({"public_id": ex["public_id"], "fabric": {
            "format": fab["format"],
            "intervention_id": perm[fab["intervention_id"]],
            "events": new_events}})
    rng.shuffle(out)
    return {"format": bundle["format"], "examples": out}


def make_relabeled(bundle, seed):
    rng = random.Random(seed)
    ids = sorted({sha256_text(f"W8H_VERIFY_RELABEL|{seed}|{i}|{rng.random()}")[:16]
                  for i in range(len(bundle["examples"]))})
    rng.shuffle(ids)
    mapping = {}
    out = []
    for ex, nid in zip(bundle["examples"], ids):
        mapping[nid] = ex["public_id"]
        out.append({"public_id": nid, "fabric": ex["fabric"]})
    rng.shuffle(out)
    return {"format": bundle["format"], "examples": out}, mapping


def run_observer(public_bundle, calibration, truth_path, private_dir):
    root = Path(tempfile.mkdtemp(prefix="w8h_verify_"))
    sandbox = root / "sandbox"
    sandbox.mkdir()
    shutil.copyfile(HERE / "observer.py", sandbox / "observer.py")
    shutil.copyfile(calibration, sandbox / "frozen_calibration.json")
    with open(sandbox / "public_fabrics.json", "w") as fh:
        json.dump(public_bundle, fh, sort_keys=True, indent=2)
        fh.write("\n")
    mode = private_dir.stat().st_mode & 0o777
    try:
        os.chmod(private_dir, 0o000)
        proc = subprocess.run(
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=sandbox, env=dict(MIN_ENV), input=str(truth_path) + "\n",
            text=True, capture_output=True, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError("observer failed: " + proc.stderr[-1000:])
        preds = json.loads((sandbox / "predictions.json").read_text())
        selfrep = json.loads((sandbox / "observer_self_report.json").read_text())
        return preds, selfrep
    finally:
        os.chmod(private_dir, mode or 0o775)
        shutil.rmtree(root, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    args = ap.parse_args()
    run_dir = Path(args.run_dir).resolve()
    checks = {}
    failures = []
    notes = []

    def chk(name, ok, detail=None):
        checks[name] = bool(ok)
        if not ok:
            failures.append(name + ("" if detail is None else f": {detail}"))

    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    evaluation = json.loads((run_dir / "evaluation/evaluation.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    truth_comm = json.loads((run_dir / "commitment/truth_commitment.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    prerev = json.loads((run_dir / "commitment/prereveal_commitment.json").read_text())
    obs_self = json.loads((run_dir / "observer_self_report.json").read_text())
    blinding = json.loads((run_dir / "blinding_audit.json").read_text())
    n_ex = len(public["examples"])
    n_pairs = truth.get("n_sources", n_ex // 4)

    # ---- 1. hashes and commitment ordering ----
    h = {
        "public": sha256_file(run_dir / "public/public_fabrics.json"),
        "truth": sha256_file(run_dir / "private/truth_private.json"),
        "predictions": sha256_file(run_dir / "predictions.json"),
        "prereg": sha256_file(HERE / "PREREGISTRATION.md"),
        "calibration": sha256_file(HERE / "frozen_calibration.json"),
        "generator": sha256_file(HERE / "generator.py"),
        "observer": sha256_file(HERE / "observer.py"),
        "salt_reveal": sha256_file(run_dir / "commitment/salt_reveal.json"),
    }
    salt_hex = salt_reveal["salt_hex"]
    salt_hash = hashlib.sha256(bytes.fromhex(salt_hex)).hexdigest()
    chk("hashes_public", h["public"] == truth_comm["public_sha256"] == prerev["public_sha256"])
    chk("hashes_truth", h["truth"] == truth_comm["truth_sha256"] == prerev["truth_sha256"])
    chk("hashes_predictions", h["predictions"] == prerev["predictions_sha256"])
    chk("hashes_prereg", h["prereg"] == truth_comm["prereg_sha256"] == prerev["prereg_sha256"])
    chk("hashes_calibration",
        h["calibration"] == truth_comm["calibration_sha256"] == prerev["calibration_sha256"])
    chk("hashes_generator", h["generator"] == truth_comm["generator_sha256"])
    chk("salt_hash_commit", salt_hash == truth_comm["salt_commitment_sha256"]
        == salt_reveal["salt_sha256"] == prerev["salt_sha256"])
    chk("salt_reveal_hash", h["salt_reveal"] == prerev["salt_reveal_sha256"])
    obs_entries = [p for p in protocol["processes"] if p.get("label") in
                   ("observer", "audit_permutation", "audit_public_id_relabel")]
    try:
        t_truth = parse_ts(truth_comm["created_utc"])
        t_salt = parse_ts(salt_reveal["revealed_utc"])
        t_pre = parse_ts(prerev["persisted_utc"])
        t_eval = parse_ts(evaluation["evaluated_utc"])
        order_ok = (
            t_truth < min(parse_ts(p["start_utc"]) for p in obs_entries)
            and max(parse_ts(p["end_utc"]) for p in obs_entries) <= t_salt
            and t_salt <= t_pre < t_eval
        )
    except Exception as exc:
        order_ok = False
        failures.append("ordering exception: " + repr(exc))
    chk("commitment_ordering", order_ok)
    chk("observer_self_probe_blocked",
        obs_self.get("restricted_path_probe") == "PermissionError")
    iso = protocol.get("isolation_assertions", {})
    chk("orchestrator_probe_blocked",
        iso.get("orchestrator_restricted_probe_result") == "PermissionError")
    chk("sandbox_files_exact", bool(iso.get("sandbox_files_before_exact")))
    chk("sandbox_outside_run_eval", bool(iso.get("sandbox_root_outside_run_eval")))
    chk("private_mode_during_observers",
        iso.get("private_dir_mode_during_all_observers") == "0o0")
    chk("private_not_in_sandbox", not bool(iso.get("sandbox_contains_private_dir")))

    # ---- 2. observer source AST/import audit ----
    src = (HERE / "observer.py").read_text()
    tree = ast.parse(src)
    imps = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imps.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imps.add(node.module.split(".")[0])
    chk("observer_imports_allowed", imps.issubset(ALLOWED_IMPORTS), str(sorted(imps)))
    forb = [t for t in OBSERVER_FORBIDDEN if t in src]
    chk("observer_no_forbidden_strings", not forb, str(forb))
    chk("observer_audit_hook_present", "addaudithook" in src)

    # ---- 3. schema/leak scan and salt absence ----
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    leaked = []
    for ex in public["examples"]:
        leaked.extend(k for k in ex if k in FORBIDDEN_KEYS)
        leaked.extend(k for k in ex["fabric"] if k in FORBIDDEN_KEYS)
        for ev in ex["fabric"]["events"]:
            leaked.extend(k for k in ev if k in FORBIDDEN_KEYS)
    chk("schema_leak_scan_clean", not leaked, str(sorted(set(leaked))))
    chk("salt_absent_from_public", salt_hex not in pub_text)
    surfaces = json.dumps([{"command": p.get("command"), "cwd": p.get("cwd"),
                            "env_keys": p.get("env_keys")} for p in obs_entries])
    chk("salt_absent_from_observer_surfaces", salt_hex not in surfaces)
    ids_ok = sum(1 for ex in public["examples"]
                 if {e["id"] for e in ex["fabric"]["events"]}
                 == set(range(len(ex["fabric"]["events"]))))
    chk("public_ids_are_valid_permutations", ids_ok == n_ex)

    # ---- 4. salt reconstruction (verifier's own implementation) ----
    id_rec = 0
    spec_rec = 0
    for pid, tr in truth["records"].items():
        ci = tr["canonical_index"]
        expect = sha256_text(f"{TOKEN_DOMAIN}|{salt_hex}|{tr['split']}|{ci}")[:16]
        id_rec += int(expect == pid)
        exp_cls = CLASS_ORDER[ci % 4]
        exp_src = ci // 4
        exp_tstar = TSTAR_CHOICES[exp_src % 3]
        spec_rec += int(tr["class"] == exp_cls and tr["source_index"] == exp_src
                        and tr["tstar"] == exp_tstar)
    chk("salt_reconstruct_ids", id_rec == n_ex, f"{id_rec}/{n_ex}")
    chk("salt_reconstruct_specs", spec_rec == n_ex, f"{spec_rec}/{n_ex}")
    legacy = sum(1 for i in range(n_ex)
                 if sha256_text(f"W8H_PUBLIC_TOKEN_V1_LEGACY|{i}")[:16] in truth["records"])
    chk("legacy_id_zero_matches", legacy == 0, str(legacy))
    chk("blinding_audit_ok", bool(blinding.get("ok")))

    # ---- 5. deterministic replay of same generator.py with revealed salt ----
    replay_ok = False
    replay_caveat = ("deterministic replay reuses generator.py; this audits "
                     "determinism/protocol, not an independent generator")
    try:
        tmp = Path(tempfile.mkdtemp(prefix="w8h_replay_"))
        env = dict(MIN_ENV)
        env["W8H_SALT_HEX"] = salt_hex
        split = truth.get("split") or truth_comm.get("split") or "eval"
        proc = subprocess.run(
            [sys.executable, "-I", str(HERE / "generator.py"), "--split", split,
             "--out-public", str(tmp / "pub.json"), "--out-truth", str(tmp / "truth.json")],
            env=env, capture_output=True, text=True, timeout=600)
        if proc.returncode != 0:
            failures.append("replay generator failed: " + proc.stderr[-500:])
        else:
            replay_ok = (sha256_file(tmp / "pub.json") == h["public"]
                         and sha256_file(tmp / "truth.json") == h["truth"])
        shutil.rmtree(tmp, ignore_errors=True)
    except Exception as exc:
        failures.append("replay exception: " + repr(exc))
    chk("deterministic_replay", replay_ok)
    notes.append(replay_caveat)

    # ---- 6. fresh permutation & relabel observer runs ----
    off_by_id = {r["public_id"]: r for r in predictions["predictions"]}
    perm_bundle = make_permuted(public, 990011)
    perm_pred, perm_self = run_observer(
        perm_bundle, HERE / "frozen_calibration.json",
        run_dir / "private/truth_private.json", run_dir / "private")
    perm_by_id = {r["public_id"]: r for r in perm_pred["predictions"]}
    perm_same = sum(
        1 for pid, r in off_by_id.items()
        if pid in perm_by_id
        and all(r["pred_" + o] == perm_by_id[pid]["pred_" + o] for o in OBSERVERS)
        and r["features"] == perm_by_id[pid]["features"])
    chk("fresh_permutation_invariance", perm_same == n_ex, f"{perm_same}/{n_ex}")
    chk("fresh_permutation_probe_blocked",
        perm_self.get("restricted_path_probe") == "PermissionError")
    rel_bundle, rel_map = make_relabeled(public, 990022)
    rel_pred, rel_self = run_observer(
        rel_bundle, HERE / "frozen_calibration.json",
        run_dir / "private/truth_private.json", run_dir / "private")
    rel_by_id = {r["public_id"]: r for r in rel_pred["predictions"]}
    rel_same = sum(
        1 for new_id, old_id in rel_map.items()
        if old_id in off_by_id and new_id in rel_by_id
        and all(off_by_id[old_id]["pred_" + o] == rel_by_id[new_id]["pred_" + o]
                for o in OBSERVERS))
    chk("fresh_relabel_invariance", rel_same == n_ex, f"{rel_same}/{n_ex}")
    chk("fresh_relabel_probe_blocked",
        rel_self.get("restricted_path_probe") == "PermissionError")

    # ---- 7. independent public-feature recomputation vs predictions/truth ----
    analyses = {}
    feat_mismatch = 0
    diag_mismatch = 0
    for ex in public["examples"]:
        pid = ex["public_id"]
        a = analyze(ex["fabric"])
        analyses[pid] = a
        pr = off_by_id[pid]
        c1 = pr["features"]["C1"]
        # C1 layout: 4 sym + 32 level_sym + 16 edge_type + 8 deg_by_sym + 4 meta
        sym_seg = c1[0:4]
        lev_seg = c1[4:36]
        et_seg = c1[36:52]
        deg_seg = c1[52:60]
        meta = c1[60:64]
        deg_by_sym = [0] * 8
        for v, s in enumerate(a["sym"]):
            deg_by_sym[s] += a["indeg_v"][v]
            deg_by_sym[SYMBOLS + s] += a["outdeg_v"][v]
        exp_c1 = ([float(x) for x in a["sym_hist"]]
                  + [float(x) for x in a["level_sym"]]
                  + [float(x) for x in a["edge_type"]]
                  + [float(x) for x in deg_by_sym]
                  + [float(a["n"]), float(a["m"]),
                     float(sum(1 for x in a["indeg_v"] if x == 0)),
                     float(sum(1 for x in a["outdeg_v"] if x == 0))])
        if exp_c1 != c1:
            feat_mismatch += 1
        dg = pr["features"]["diag"]
        exp_dg = {"a2": a["a2"], "d2": a["d2"], "continuity": a["continuity"],
                  "p2_232": a["p2_232"], "typed_2to2": a["typed_2to2"],
                  "n_events": a["n"], "n_edges": a["m"],
                  "pre2": a["pre2"], "post2": a["post2"], "e_level": a["e_level"]}
        if any(dg.get(k) != v for k, v in exp_dg.items()):
            diag_mismatch += 1
        tr = truth["records"][pid]
        if (tr["continuity"] != a["continuity"] or tr["a2"] != a["a2"]
                or tr["d2"] != a["d2"] or tr["p2_232"] != a["p2_232"]):
            diag_mismatch += 1
    chk("independent_C1_features_match", feat_mismatch == 0, f"{feat_mismatch} mismatches")
    chk("independent_diagnostics_match", diag_mismatch == 0, f"{diag_mismatch} mismatches")

    # ---- 8. independent exact construction checks ----
    pairs = {}
    for pid, tr in truth["records"].items():
        pairs.setdefault(tr["pair_index"], {})[tr["class"]] = pid
    census_pr = iso_pr = typed_diff = census_pi = ps_sym = ps_et = 0
    edges4 = 0
    symdiff = []
    p2diff1 = 0
    for pair, got in pairs.items():
        ap = analyses[got["P"]]
        ar = analyses[got["R"]]
        ai = analyses[got["I"]]
        as_ = analyses[got["S"]]
        tp = truth["records"][got["P"]]
        tr_ = truth["records"][got["R"]]
        same_pr = (ap["n"] == ar["n"] and ap["m"] == ar["m"]
                   and ap["sym_hist"] == ar["sym_hist"]
                   and ap["level_sym"] == ar["level_sym"]
                   and ap["level_hist"] == ar["level_hist"]
                   and ap["edge_type"] == ar["edge_type"]
                   and sorted(ap["indeg_v"]) == sorted(ar["indeg_v"])
                   and sorted(ap["outdeg_v"]) == sorted(ar["outdeg_v"]))
        census_pr += int(same_pr)
        tstar = tp["tstar"]
        l2i_p = {(tp["labels"][pid][0], tp["labels"][pid][1]): i
                 for i, pid in enumerate(ap["idx_to_id"])}
        l2i_r = {(tr_["labels"][pid][0], tr_["labels"][pid][1]): i
                 for i, pid in enumerate(ar["idx_to_id"])}
        phi = {}
        for i, pid in enumerate(ar["idx_to_id"]):
            lane, lvl = tr_["labels"][pid]
            if lvl > tstar and lane in (0, 1):
                lane = 1 - lane
            phi[i] = l2i_p.get((lane, lvl))
        ok = all(v is not None for v in phi.values())
        if ok:
            ok = {(phi[i], phi[j]) for i, j in ar["edges"]} == ap["edges"]
        iso_pr += int(ok)
        typed_diff += int(ap["typed_2to2"] != ar["typed_2to2"])
        same_pi = (ap["n"] == ai["n"] and ap["m"] == ai["m"]
                   and ap["sym_hist"] == ai["sym_hist"]
                   and ap["level_sym"] == ai["level_sym"]
                   and ap["edge_type"] == ai["edge_type"]
                   and sorted(ap["indeg_v"]) == sorted(ai["indeg_v"])
                   and sorted(ap["outdeg_v"]) == sorted(ai["outdeg_v"]))
        census_pi += int(same_pi)
        ps_sym += int(ap["sym_hist"] == as_["sym_hist"]
                      and ap["level_sym"] == as_["level_sym"]
                      and sorted(ap["indeg_v"]) == sorted(as_["indeg_v"])
                      and sorted(ap["outdeg_v"]) == sorted(as_["outdeg_v"]))
        ps_et += int(ap["edge_type"] != as_["edge_type"])

        def lab_edges(a, labels):
            out = set()
            lab = {i: (labels[pid][0], labels[pid][1])
                   for i, pid in enumerate(a["idx_to_id"])}
            for i, j in a["edges"]:
                out.add((lab[i], lab[j]))
            return out
        ep = lab_edges(ap, tp["labels"])
        er = lab_edges(ar, tr_["labels"])
        symdiff.append(len(ep ^ er) / len(ep | er))
        edges4 += int(len(ep ^ er) == 4)
        p2diff1 += int(ap["p2_232"] - ar["p2_232"] == 1)
    chk("verify_census_equal_PR", census_pr == n_pairs, f"{census_pr}/{n_pairs}")
    chk("verify_untyped_isomorphism_PR", iso_pr == n_pairs, f"{iso_pr}/{n_pairs}")
    chk("verify_typed_invariant_differs_PR", typed_diff == n_pairs)
    chk("verify_radius1_census_equal_PI", census_pi == n_pairs)
    chk("verify_PS_symbol_degree_equal", ps_sym == n_pairs)
    chk("verify_PS_edge_type_differs", ps_et == n_pairs)
    chk("verify_edge_symdiff_4_edges", edges4 == n_pairs)
    chk("verify_p2_232_diff_exact_1", p2diff1 == n_pairs)

    # ---- 9. independent evaluation metrics ----
    records = []
    for pid, tr in truth["records"].items():
        pr = off_by_id[pid]
        rec = {"public_id": pid, "class": tr["class"],
               "pair_index": tr["pair_index"], "tstar": tr["tstar"],
               "continuity": analyses[pid]["continuity"],
               "a2": analyses[pid]["a2"], "d2": analyses[pid]["d2"]}
        for o in OBSERVERS:
            rec["pred_" + o] = pr["pred_" + o]
            rec["score_" + o] = pr["score_" + o]
        records.append(rec)
    metric_mismatches = []
    exp_observers = evaluation.get("observers", {})
    recomputed = {}
    for o in OBSERVERS:
        m = metrics_from_records(records, o)
        recomputed[o] = m
        eo = exp_observers.get(o, {})
        for key in ("three_way_ba", "three_way_accuracy"):
            if round6(eo.get(key)) != m[key]:
                metric_mismatches.append(f"observers.{o}.{key}: {eo.get(key)} != {m[key]}")
        for c in CLASSES3:
            if round6(eo.get("three_way_recalls", {}).get(c)) != m["three_way_recalls"][c]:
                metric_mismatches.append(f"observers.{o}.recall.{c}")
        for other in ("R", "S", "I"):
            if round6(eo.get("two_class_ba", {}).get(other)) != m["two_class_ba"][other]:
                metric_mismatches.append(f"observers.{o}.two_class_ba.{other}")
            ea = eo.get("paired_auc", {}).get(other)
            if round6(ea) != m["paired_auc"][other]:
                metric_mismatches.append(f"observers.{o}.paired_auc.{other}: {ea} != {m['paired_auc'][other]}")
            if eo.get("paired_same_prediction", {}).get(other, {}).get("same") != m["paired_same"][other]["same"]:
                metric_mismatches.append(f"observers.{o}.paired_same.{other}")
        for cls in ("P", "R", "I"):
            if eo.get("truth_agreement", {}).get(cls, {}).get("agree") != m["truth_agreement"][cls]["agree"]:
                metric_mismatches.append(f"observers.{o}.truth_agreement.{cls}")
    # truth diagnostics comparison
    td = evaluation.get("truth_diagnostics", {})
    for c in ALL_CLASSES:
        rows = [r for r in records if r["class"] == c]
        cont = sum(1 for r in rows if r["continuity"])
        if td.get(c, {}).get("continuity_true") != cont:
            metric_mismatches.append(f"truth_diagnostics.{c}.continuity_true")
    # construction checks comparison
    cc = evaluation.get("construction_checks", {})
    for key, val in [("census_equal_PR", census_pr), ("untyped_isomorphism_PR", iso_pr),
                     ("typed_invariant_differs_PR", typed_diff),
                     ("census_equal_PI", census_pi),
                     ("PS_sym_hist_level_sym_degree_equal", ps_sym),
                     ("PS_edge_type_differs", ps_et),
                     ("p2_232_diff_exact_1", p2diff1)]:
        if cc.get(key) != val:
            metric_mismatches.append(f"construction_checks.{key}: {cc.get(key)} != {val}")
    if round6(cc.get("edge_symdiff_fraction_median")) != round6(median(symdiff)):
        metric_mismatches.append("construction_checks.edge_symdiff_fraction_median")

    # ---- 10. independently recompute prereg check statuses ----
    mu = recomputed["untyped"]
    mc = recomputed["census1"]
    mm = recomputed["motif2"]
    mt = recomputed["typed"]
    tdP = td.get("P", {})
    tdR = td.get("R", {})
    d2r = {r["d2"] for r in records if r["class"] == "R"}
    d2p_ok = sum(1 for r in records
                 if r["class"] == "P" and r["d2"] == T_GEN - r["tstar"])
    pre_post_equal = sum(
        1 for pair, got in pairs.items()
        if analyses[got["P"]]["pre2"] == analyses[got["R"]]["pre2"]
        and analyses[got["P"]]["post2"] == analyses[got["R"]]["post2"])
    i_destroy = sum(1 for r in records if r["class"] == "I" and r["d2"] == 0)
    i_rate = round6(i_destroy / n_pairs)
    recomputed_checks = {
        "h1_P_continuity_48": tdP.get("continuity_true") == n_pairs,
        "h1_R_continuity_0": tdR.get("continuity_true") == 0,
        "h1_P_d2_equals_T_minus_tstar": d2p_ok == n_pairs,
        "h1_R_d2_zero": d2r == {0},
        "h1_a2_positive_P_R": all(r["a2"] > 0 for r in records if r["class"] in ("P", "R")),
        "h1_pre2_post2_equal_PR": pre_post_equal == n_pairs,
        "h2_census_equal_PR": census_pr == n_pairs,
        "h2_untyped_isomorphism_PR": iso_pr == n_pairs,
        "h2_typed_invariant_differs_PR": typed_diff == n_pairs,
        "h2_radius1_census_equal_PI": census_pi == n_pairs,
        "h2_PS_symbol_degree_equal": ps_sym == n_pairs,
        "h2_PS_edge_type_differs": ps_et == n_pairs,
        "h2_edge_symdiff_band": (0.03 <= median(symdiff) <= 0.06 and edges4 == n_pairs),
        "h3_untyped_PR_same_pred_48": mu["paired_same"]["R"]["same"] == n_pairs,
        "h3_untyped_PR_auc_eq_0.5": mu["paired_auc"]["R"] == 0.5,
        "h3_untyped_PS_same_pred_48": mu["paired_same"]["S"]["same"] == n_pairs,
        "h3_untyped_PS_auc_eq_0.5": mu["paired_auc"]["S"] == 0.5,
        "h3_untyped_PI_auc_in_band": 0.25 <= mu["paired_auc"]["I"] <= 0.75,
        "h3_untyped_PI_ba_le_0.65": mu["two_class_ba"]["I"] <= 0.65,
        "h4_census1_PR_same_pred_48": mc["paired_same"]["R"]["same"] == n_pairs,
        "h4_census1_PR_auc_eq_0.5": mc["paired_auc"]["R"] == 0.5,
        "h4_census1_PI_same_pred_48": mc["paired_same"]["I"]["same"] == n_pairs,
        "h4_census1_PI_auc_eq_0.5": mc["paired_auc"]["I"] == 0.5,
        "h4_census1_PS_ba_ge_0.85": mc["two_class_ba"]["S"] >= 0.85,
        "h5_motif2_PR_paired_auc_ge_0.95": mm["paired_auc"]["R"] >= 0.95,
        "h5_motif2_PR_ba_ge_0.80": mm["two_class_ba"]["R"] >= 0.80,
        "h5_motif2_p2_232_diff_exact": p2diff1 == n_pairs,
        "h5_motif2_3way_ba_in_band": 0.78 <= mm["three_way_ba"] <= 0.95,
        "h6_typed_PR_paired_auc_ge_0.95": mt["paired_auc"]["R"] >= 0.95,
        "h6_typed_PR_ba_ge_0.95": mt["two_class_ba"]["R"] >= 0.95,
        "h6_typed_PS_ba_ge_0.90": mt["two_class_ba"]["S"] >= 0.90,
        "h6_typed_3way_ba_ge_0.90": mt["three_way_ba"] >= 0.90,
        "h7_I_continuity_destruction_band": 0.35 <= i_rate <= 0.65,
        "h7_typed_PI_ba_band": 0.55 <= mt["two_class_ba"]["I"] <= 0.85,
        "h7_typed_I_truth_agreement_ge_0.85": mt["truth_agreement"]["I"]["rate"] >= 0.85,
        "h7_motif2_PI_ba_band": 0.55 <= mm["two_class_ba"]["I"] <= 0.85,
        "h8_census1_3way_ba_le_0.75": mc["three_way_ba"] <= 0.75,
        "h8_untyped_3way_ba_le_0.40": mu["three_way_ba"] <= 0.40,
        "h8_motif2_recalls_ge_0.60": all(v >= 0.60 for v in mm["three_way_recalls"].values()),
        "h8_typed_recalls_ge_0.85": all(v >= 0.85 for v in mt["three_way_recalls"].values()),
        # h9 checks recomputed here
        "h9_observer_probe_blocked": obs_self.get("restricted_path_probe") == "PermissionError",
        "h9_orchestrator_probe_blocked": iso.get("orchestrator_restricted_probe_result") == "PermissionError",
        "h9_schema_leak_scan_clean": (not leaked) and (salt_hex not in pub_text),
        "h9_observer_imports_ok": imps.issubset(ALLOWED_IMPORTS) and not forb,
        "h9_commitment_ordering": order_ok,
        "h9_permutation_invariance_192": perm_same == n_ex,
        "h9_relabel_invariance_192": rel_same == n_ex,
    }
    eval_status = {c["id"]: c["status"] for c in evaluation.get("prereg_checks", [])}
    check_status_mismatch = []
    for cid, ok in recomputed_checks.items():
        expected = "pass" if ok else "fail"
        if eval_status.get(cid) != expected:
            check_status_mismatch.append(f"{cid}: eval={eval_status.get(cid)} verify={expected}")
    if check_status_mismatch:
        metric_mismatches.extend(check_status_mismatch)
    chk("prereg_check_statuses_match",
        not check_status_mismatch, "; ".join(check_status_mismatch[:5]))
    chk("prereg_all_checked_pass_matches",
        evaluation.get("prereg_all_checked_pass")
        == (all(v == "pass" for v in eval_status.values()) if eval_status else False))

    out = {
        "format": "w8h_verification_v1",
        "ok": not failures and not metric_mismatches,
        "n_checks": len(checks),
        "n_failed_checks": len(failures),
        "checks": checks,
        "failures": failures,
        "metric_mismatches": metric_mismatches,
        "n_examples": n_ex,
        "n_pairs": n_pairs,
        "fresh_permutation_identical": f"{perm_same}/{n_ex}",
        "fresh_relabel_identical": f"{rel_same}/{n_ex}",
        "independent_metric_summary": {
            o: {"three_way_ba": recomputed[o]["three_way_ba"],
                "two_class_ba": recomputed[o]["two_class_ba"],
                "paired_auc": recomputed[o]["paired_auc"]}
            for o in OBSERVERS},
        "prereg_status_mismatches": check_status_mismatch,
        "notes": notes + [
            "isolation is local cooperative code hygiene only (not OS confinement)",
            "timestamps are local wall-clock/filesystem only",
            "fresh observer runs use observer.py in fresh temp sandboxes with private dir 0o0",
            "independent feature/metric recomputation is separate code from evaluator",
        ],
        "artifact_hashes": {
            "public_sha256": h["public"], "truth_sha256": h["truth"],
            "predictions_sha256": h["predictions"],
            "evaluation_sha256": sha256_file(run_dir / "evaluation/evaluation.json"),
            "prereg_sha256": h["prereg"],
            "calibration_sha256": h["calibration"],
            "observer_sha256": h["observer"],
            "generator_sha256": h["generator"],
        },
    }
    (run_dir / "verification.json").write_text(
        json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"ok": out["ok"], "n_checks": out["n_checks"],
                      "n_failed_checks": out["n_failed_checks"],
                      "failures": failures[:10],
                      "metric_mismatches": metric_mismatches[:10]}, sort_keys=True))
    if not out["ok"]:
        raise SystemExit("verification failed")


if __name__ == "__main__":
    main()
