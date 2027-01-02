"""W9-H independent verifier (separate implementation from evaluator).

Usage: python3 -I independent_verify.py RUN_DIR

Re-verifies hashes, the frozen implementation-hash block in PREREGISTRATION.md
(including the exact preregistered SHA-256 of this verifier file), commitment /
reveal ordering, salt blinding, public schema and leak scans, observer
source/import audit, sandbox isolation assertions, a deterministic replay of the
same generator.py with the revealed salt (reusing generator.py, so this is NOT
an independent reconstruction of the generator), fresh permutation and
public-id-relabel observer runs, independent recomputation of core public
features and diagnostics, independent exact construction checks, and
independently recomputed headline evaluation metrics and pre-registered check
statuses; writes verification.json.
"""

from __future__ import annotations

import argparse
import ast
import collections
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
CLASSES3 = ("J", "Q", "S")
ALL_CLASSES = ("J", "Q", "S", "I")
OBSERVERS = ("untyped", "census1", "motif2", "flow", "anchor2", "anchor4", "prov")
LEVELS = 9
SYMBOLS = 6
TOKEN_DOMAIN = "W9H_PUBLIC_TOKEN_v1"
CLASS_ORDER = ("J", "Q", "S", "I")
TSTAR_CHOICES = (3, 4, 5)
FORBIDDEN_KEYS = {"class", "family", "kind", "pair", "pair_id", "seed",
                  "source", "twin", "null", "split", "truth", "private",
                  "generator", "evaluator", "rule", "construction",
                  "lane", "level", "tstar", "joint", "origin", "arm",
                  "waste", "decay"}
ALLOWED_IMPORTS = {"json", "math", "os", "sys"}
OBSERVER_FORBIDDEN = ["import generator", "from generator", "generator.py",
                      "truth", "private", "evaluator", "run_experiment",
                      "PREREGISTRATION", "pair_index", "source_index",
                      "W9H_", "shuffle", "reattach", "tstar", "salt"]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "PYTHONDONTWRITEBYTECODE": "1"}
FROZEN_BEGIN = "<!-- W9H_FROZEN_HASHES_BEGIN -->"
FROZEN_END = "<!-- W9H_FROZEN_HASHES_END -->"
FROZEN_FILES = ["generator.py", "observer.py", "calibrate.py", "evaluator.py",
                "run_experiment.py", "audit_blinding.py", "independent_verify.py",
                "frozen_calibration.json"]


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


def median(vals):
    return statistics.median(vals) if vals else None


def load_frozen_hashes(prereg_path):
    text = Path(prereg_path).read_text(encoding="utf-8")
    i = text.index(FROZEN_BEGIN) + len(FROZEN_BEGIN)
    j = text.index(FROZEN_END)
    blob = text[i:j].strip()
    if blob.startswith("```"):
        lines = blob.splitlines()
        blob = "\n".join(lines[1:-1])
    return json.loads(blob)


# ---------------------------------------------------------------------------
# Independent public analysis
# ---------------------------------------------------------------------------

def analyze(fabric):
    events = fabric["events"]
    n = len(events)
    idx = {e["id"]: i for i, e in enumerate(events)}
    sym = [int(e["sym"]) for e in events]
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
    focus = idx[fabric["focus_id"]]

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

    anc = reach(preds, focus)
    desc = reach(succ, focus)
    src_types = sorted(sym[v] for v in anc if len(preds[v]) == 0)
    joint = (1 in src_types and 2 in src_types)
    persist = any(sym[v] == 5 and any(sym[w] == 4 for w in succ[v])
                  for v in succ[focus])
    sym_hist = [sum(1 for v in range(n) if sym[v] == s) for s in range(SYMBOLS)]
    level_sym = [sum(1 for v in range(n) if sym[v] == s and level[v] == L)
                 for s in range(SYMBOLS) for L in range(LEVELS)]
    level_hist = [sum(1 for v in range(n) if level[v] == L) for L in range(LEVELS)]
    edge_type = [0] * (SYMBOLS * SYMBOLS)
    edges = set()
    for j in range(n):
        for i in preds[j]:
            edges.add((i, j))
            edge_type[sym[i] * SYMBOLS + sym[j]] += 1
    indeg_v = [len(preds[i]) for i in range(n)]
    outdeg_v = [len(succ[i]) for i in range(n)]
    p2 = [0] * (SYMBOLS ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * 36 + sym[v] * 6 + sym[w]] += 1
    star = [0] * (SYMBOLS ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * 36 + sym[v] * 6 + c] += 1
    anchor = {}
    for name, adj in (("anc", preds), ("desc", succ)):
        cur = {focus}
        for depth in range(1, 6):
            nxt = set()
            for v in cur:
                nxt.update(adj[v])
            anchor[(name, depth)] = tuple(sorted(sym[v] for v in nxt))
            cur = nxt
    walks = typed_walks(preds, succ, sym, n)
    return {
        "n": n, "m": len(edges), "sym": sym, "edges": edges, "idx": idx,
        "idx_to_id": [e["id"] for e in events], "preds": preds, "succ": succ,
        "level": level, "focus": focus, "focus_level": level[focus],
        "anc": anc, "desc": desc, "src_types": src_types,
        "joint": joint, "persist": persist,
        "sym_hist": sym_hist, "level_sym": level_sym, "level_hist": level_hist,
        "edge_type": edge_type, "indeg_v": indeg_v, "outdeg_v": outdeg_v,
        "p2": p2, "star": star, "anchor": anchor, "walks": walks,
        "n_sources": sum(1 for x in indeg_v if x == 0),
        "n_sinks": sum(1 for x in outdeg_v if x == 0),
    }


def typed_walks(preds, succ, sym, n, maxlen=9):
    counts = [collections.Counter() for _ in range(maxlen + 1)]
    end = [collections.defaultdict(int) for _ in range(n)]
    for v in range(n):
        end[v][(sym[v],)] += 1
        counts[0][(sym[v],)] += 1
    for L in range(1, maxlen + 1):
        new = [collections.defaultdict(int) for _ in range(n)]
        for p in range(n):
            if not end[p]:
                continue
            for v in succ[p]:
                for seq, c in end[p].items():
                    ns = seq + (sym[v],)
                    new[v][ns] += c
                    counts[L][ns] += c
        end = new
    return counts


def wl_shared(ap, aq, maxiters=8):
    col_p = {v: ("s", ap["sym"][v]) for v in range(ap["n"])}
    col_q = {v: ("s", aq["sym"][v]) for v in range(aq["n"])}
    for it in range(1, maxiters + 1):
        sigs = {}
        for tag, a, col in ((0, ap, col_p), (1, aq, col_q)):
            for v in range(a["n"]):
                sigs[(tag, v)] = (col[v],
                                  tuple(sorted(col[p] for p in a["preds"][v])),
                                  tuple(sorted(col[u] for u in a["succ"][v])))
        uniq = {s: i for i, s in enumerate(sorted(set(sigs.values())))}
        col_p = {v: uniq[sigs[(0, v)]] for v in range(ap["n"])}
        col_q = {v: uniq[sigs[(1, v)]] for v in range(aq["n"])}
        hp = tuple(sorted(collections.Counter(col_p.values()).items()))
        hq = tuple(sorted(collections.Counter(col_q.values()).items()))
        if hp != hq:
            return it
    return None


def tau_label(lane, level, tstar, decay):
    if lane in (2, 3) and level < tstar:
        return (5 - lane, level)
    if lane in (8, 9) and level == decay + 1:
        return (17 - lane, level)
    return (lane, level)


def labels_to_idx(a, labels):
    return {(labels[pid][0], labels[pid][1]): i
            for i, pid in enumerate(a["idx_to_id"])}


def lab_edges(a, labels):
    lab = {i: (labels[pid][0], labels[pid][1])
           for i, pid in enumerate(a["idx_to_id"])}
    return {(lab[i], lab[j]) for i, j in a["edges"]}


# ---------------------------------------------------------------------------
# Observer reruns
# ---------------------------------------------------------------------------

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
            "focus_id": perm[fab["focus_id"]],
            "events": new_events}})
    rng.shuffle(out)
    return {"format": bundle["format"], "examples": out}


def make_relabeled(bundle, seed):
    rng = random.Random(seed)
    ids = sorted({sha256_text(f"W9H_VERIFY_RELABEL|{seed}|{i}|{rng.random()}")[:16]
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
    root = Path(tempfile.mkdtemp(prefix="w9h_verify_"))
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
            cwd=sandbox, env=dict(MIN_ENV),
            input=str(Path(truth_path).resolve()) + "\n",
            text=True, capture_output=True, timeout=900)
        if proc.returncode != 0:
            raise RuntimeError("observer failed: " + proc.stderr[-1000:])
        preds = json.loads((sandbox / "predictions.json").read_text())
        selfrep = json.loads((sandbox / "observer_self_report.json").read_text())
        return preds, selfrep
    finally:
        os.chmod(private_dir, mode or 0o775)
        shutil.rmtree(root, ignore_errors=True)


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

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
    for other in ("Q", "S", "I"):
        ij = [i for i, r in enumerate(records) if r["class"] == "J"]
        io = [i for i, r in enumerate(records) if r["class"] == other]
        aj = sum(1 for i in ij if p(records[i]) == "J") / len(ij)
        ao = sum(1 for i in io if p(records[i]) != "J") / len(io)
        tba[other] = round6((aj + ao) / 2.0)
    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i
    same, auc = {}, {}
    for other in ("Q", "S", "I"):
        s = 0
        w = 0.0
        tot = 0
        for pair, got in by_pair.items():
            if "J" in got and other in got:
                tot += 1
                s += 1 if p(records[got["J"]]) == p(records[got[other]]) else 0
                sJ = records[got["J"]]["score_" + obs]
                sO = records[got[other]]["score_" + obs]
                w += 1.0 if sJ > sO else (0.5 if sJ == sO else 0.0)
        same[other] = {"same": s, "n": tot, "rate": round6(s / tot)}
        auc[other] = round6(w / tot)
    truth_agree = {}
    for cls in ("J", "Q", "I"):
        idxs = [i for i, r in enumerate(records) if r["class"] == cls]
        agree = sum(1 for i in idxs if (p(records[i]) == "J") == records[i]["joint"])
        truth_agree[cls] = {"agree": agree, "n": len(idxs),
                            "rate": round6(agree / len(idxs))}
    return {"three_way_ba": ba3, "three_way_accuracy": acc3,
            "three_way_recalls": recalls, "two_class_ba": tba,
            "paired_same": same, "paired_auc": auc,
            "truth_agreement": truth_agree}


def per_tstar_metrics(records, obs):
    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i
    out = {}
    for tstar in (3, 4, 5):
        pairs = []
        for pair, got in by_pair.items():
            if "J" in got and "Q" in got and records[got["J"]]["tstar"] == tstar:
                pairs.append((got["J"], got["Q"]))
        if not pairs:
            out[str(tstar)] = {"n": 0}
            continue
        same = sum(1 for j, q in pairs
                   if records[j]["pred_" + obs] == records[q]["pred_" + obs])
        wins = 0.0
        acc_j = 0
        acc_q = 0
        for j, q in pairs:
            sJ = records[j]["score_" + obs]
            sQ = records[q]["score_" + obs]
            wins += 1.0 if sJ > sQ else (0.5 if sJ == sQ else 0.0)
            acc_j += 1 if records[j]["pred_" + obs] == "J" else 0
            acc_q += 1 if records[q]["pred_" + obs] != "J" else 0
        n = len(pairs)
        out[str(tstar)] = {
            "n": n, "same": same, "same_rate": round6(same / n),
            "paired_auc": round6(wins / n),
            "acc_J": round6(acc_j / n), "acc_Q": round6(acc_q / n),
            "two_class_ba": round6((acc_j + acc_q) / (2.0 * n)),
        }
    return out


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

    # ---- 1. preregistered frozen hashes including this verifier ----
    frozen_expected = load_frozen_hashes(HERE / "PREREGISTRATION.md")
    frozen_actual = {}
    frozen_bad = []
    for name in FROZEN_FILES:
        actual = sha256_file(HERE / name) if (HERE / name).exists() else None
        frozen_actual[name] = actual
        if actual != frozen_expected.get("files", {}).get(name):
            frozen_bad.append(name)
    chk("frozen_hashes_match_prereg", not frozen_bad, str(frozen_bad))
    self_sha = sha256_file(HERE / "independent_verify.py")
    chk("verifier_self_hash_matches_prereg",
        self_sha == frozen_expected.get("files", {}).get("independent_verify.py"),
        f"{self_sha} vs {frozen_expected.get('files', {}).get('independent_verify.py')}")
    chk("verifier_hash_matches_eval_protocol",
        self_sha == protocol.get("verifier_sha256_at_eval_time")
        == truth_comm.get("verifier_sha256") == prerev.get("verifier_sha256"),
        f"{self_sha} / {protocol.get('verifier_sha256_at_eval_time')}")

    # ---- 2. hashes and commitment ordering ----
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

    # ---- 3. observer source AST/import audit ----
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

    # ---- 4. schema/leak scan and salt absence ----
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

    # ---- 5. salt reconstruction (verifier's own implementation) ----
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
                 if sha256_text(f"W9H_PUBLIC_TOKEN_V1_LEGACY|{i}")[:16]
                 in truth["records"])
    chk("legacy_id_zero_matches", legacy == 0, str(legacy))
    chk("blinding_audit_ok", bool(blinding.get("ok")))

    # ---- 6. deterministic replay of same generator.py with revealed salt ----
    replay_ok = False
    try:
        tmp = Path(tempfile.mkdtemp(prefix="w9h_replay_"))
        env = dict(MIN_ENV)
        env["W9H_SALT_HEX"] = salt_hex
        split = truth.get("split") or truth_comm.get("split") or "eval"
        proc = subprocess.run(
            [sys.executable, "-I", str(HERE / "generator.py"), "--split", split,
             "--out-public", str(tmp / "pub.json"), "--out-truth", str(tmp / "truth.json")],
            env=env, capture_output=True, text=True, timeout=900)
        if proc.returncode != 0:
            failures.append("replay generator failed: " + proc.stderr[-500:])
        else:
            replay_ok = (sha256_file(tmp / "pub.json") == h["public"]
                         and sha256_file(tmp / "truth.json") == h["truth"])
        shutil.rmtree(tmp, ignore_errors=True)
    except Exception as exc:
        failures.append("replay exception: " + repr(exc))
    chk("deterministic_replay", replay_ok)
    notes.append("deterministic replay reuses generator.py; it audits "
                 "determinism/protocol, not an independent generator")

    # ---- 7. fresh permutation & relabel observer runs ----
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

    # ---- 8. independent public analysis + feature/diag recomputation ----
    analyses = {}
    feat_mismatch = 0
    diag_mismatch = 0
    for ex in public["examples"]:
        pid = ex["public_id"]
        a = analyze(ex["fabric"])
        analyses[pid] = a
        pr = off_by_id[pid]
        c1 = pr["features"]["C1"]
        sym_seg = c1[0:6]
        lev_seg = c1[6:60]
        et_seg = c1[60:96]
        deg_seg = c1[96:108]
        meta = c1[108:112]
        deg_by_sym = [0] * 12
        for v, s in enumerate(a["sym"]):
            deg_by_sym[s] += a["indeg_v"][v]
            deg_by_sym[SYMBOLS + s] += a["outdeg_v"][v]
        exp_c1 = ([float(x) for x in a["sym_hist"]]
                  + [float(x) for x in a["level_sym"]]
                  + [float(x) for x in a["edge_type"]]
                  + [float(x) for x in deg_by_sym]
                  + [float(a["n"]), float(a["m"]),
                     float(a["n_sources"]), float(a["n_sinks"])])
        if exp_c1 != c1:
            feat_mismatch += 1
        dg = pr["features"]["diag"]
        exp_dg = {"joint": a["joint"], "persist": a["persist"],
                  "source_anc_symbols": a["src_types"],
                  "n_events": a["n"], "n_edges": a["m"],
                  "n_sources": a["n_sources"], "n_sinks": a["n_sinks"],
                  "focus_level": a["focus_level"],
                  "anc_count": len(a["anc"]), "desc_count": len(a["desc"])}
        if any(dg.get(k) != v for k, v in exp_dg.items()):
            diag_mismatch += 1
        tr = truth["records"][pid]
        if (tr["joint"] != a["joint"] or tr["persist"] != a["persist"]
                or tr["source_anc_symbols"] != a["src_types"]):
            diag_mismatch += 1
    chk("independent_C1_features_match", feat_mismatch == 0, f"{feat_mismatch} mismatches")
    chk("independent_diagnostics_match", diag_mismatch == 0, f"{diag_mismatch} mismatches")

    # ---- 9. independent exact construction checks ----
    pairs = {}
    for pid, tr in truth["records"].items():
        pairs.setdefault(tr["pair_index"], {})[tr["class"]] = pid
    cnt = collections.Counter()
    symdiff = []
    wl_iters = collections.Counter()
    for pair, got in pairs.items():
        pj, pq, ps, pi = got["J"], got["Q"], got["S"], got["I"]
        aj, aq, as_, ai = (analyses[p] for p in (pj, pq, ps, pi))
        tj, tq, ts, ti = (truth["records"][p] for p in (pj, pq, ps, pi))
        tstar = tj["tstar"]
        decay = tj["decay_level"]
        cnt["degree_equal_JQ"] += int(
            sorted(aj["indeg_v"]) == sorted(aq["indeg_v"])
            and sorted(aj["outdeg_v"]) == sorted(aq["outdeg_v"]))
        cnt["census_equal_JQ"] += int(
            aj["n"] == aq["n"] and aj["m"] == aq["m"]
            and aj["sym_hist"] == aq["sym_hist"]
            and aj["level_sym"] == aq["level_sym"]
            and aj["level_hist"] == aq["level_hist"]
            and aj["edge_type"] == aq["edge_type"])
        l2i_j = labels_to_idx(aj, tj["labels"])
        phi = {}
        for i, pid in enumerate(aq["idx_to_id"]):
            lane, lvl = tq["labels"][pid]
            phi[i] = l2i_j.get(tau_label(lane, lvl, tstar, decay))
        iso_ok = all(v is not None for v in phi.values())
        if iso_ok:
            iso_ok = {(phi[i], phi[j]) for i, j in aq["edges"]} == aj["edges"]
        cnt["untyped_isomorphism_JQ"] += int(iso_ok)
        cnt["p2_equal_JQ"] += int(aj["p2"] == aq["p2"])
        cnt["star_equal_JQ"] += int(aj["star"] == aq["star"])
        cnt["full_walk_equal_JQ"] += int(
            all(aj["walks"][L] == aq["walks"][L] for L in range(10)))
        wl = wl_shared(aj, aq)
        cnt["wl_distinguishes_JQ"] += int(wl is not None)
        if wl is not None:
            wl_iters[str(wl)] += 1
        cnt["anchor_depth2_equal_JQ"] += int(
            all(aj["anchor"][(k, d)] == aq["anchor"][(k, d)]
                for k in ("anc", "desc") for d in (1, 2)))
        cnt["anchor_prev_equal_JQ"] += int(
            all(aj["anchor"][(k, d)] == aq["anchor"][(k, d)]
                for k in ("anc", "desc") for d in range(1, tstar)))
        cnt["anchor_tstar_differs_JQ"] += int(
            any(aj["anchor"][(k, d)] != aq["anchor"][(k, d)]
                for k in ("anc", "desc") for d in range(1, tstar + 1)))
        ej = lab_edges(aj, tj["labels"])
        eq_ = lab_edges(aq, tq["labels"])
        diff = ej ^ eq_
        symdiff.append(len(diff) / len(ej | eq_))
        cnt["edge_symdiff_edges4"] += int(len(diff) == 4)
        cnt["S_symbol_level_degree_equal"] += int(
            as_["sym_hist"] == aj["sym_hist"]
            and as_["level_sym"] == aj["level_sym"]
            and sorted(as_["indeg_v"]) == sorted(aj["indeg_v"])
            and sorted(as_["outdeg_v"]) == sorted(aj["outdeg_v"]))
        cnt["S_edge_type_differs"] += int(as_["edge_type"] != aj["edge_type"])
        cnt["I_radius1_equal"] += int(
            ai["sym_hist"] == aj["sym_hist"]
            and ai["level_sym"] == aj["level_sym"]
            and ai["edge_type"] == aj["edge_type"]
            and sorted(ai["indeg_v"]) == sorted(aj["indeg_v"])
            and sorted(ai["outdeg_v"]) == sorted(aj["outdeg_v"])
            and ai["m"] == aj["m"])
        cnt["I_p2_star_equal"] += int(
            ai["p2"] == aj["p2"] and ai["star"] == aj["star"])
        cnt["I_full_walk_equal"] += int(
            all(ai["walks"][L] == aj["walks"][L] for L in range(10)))
        cnt["I_unrooted_features_equal"] += int(
            all(off_by_id[pj]["features"][kind] == off_by_id[pi]["features"][kind]
                for kind in ("U", "C1", "C2", "F")))
        cnt["source_anc_J_exact"] += int(aj["src_types"] == [1, 2])
        cnt["source_anc_Q_exact"] += int(aq["src_types"] == [1, 1])

    cc_exp = evaluation.get("construction_checks", {})
    metric_mismatches = []
    for key in ("degree_equal_JQ", "census_equal_JQ", "untyped_isomorphism_JQ",
                "p2_equal_JQ", "star_equal_JQ", "full_walk_equal_JQ",
                "wl_distinguishes_JQ", "anchor_depth2_equal_JQ",
                "anchor_prev_equal_JQ", "anchor_tstar_differs_JQ",
                "edge_symdiff_edges4", "S_symbol_level_degree_equal",
                "S_edge_type_differs", "I_radius1_equal", "I_p2_star_equal",
                "I_full_walk_equal", "I_unrooted_features_equal",
                "source_anc_J_exact", "source_anc_Q_exact"):
        if cc_exp.get(key) != cnt[key]:
            metric_mismatches.append(f"construction_checks.{key}: "
                                     f"{cc_exp.get(key)} != {cnt[key]}")
    if round6(cc_exp.get("edge_symdiff_fraction_median")) != round6(median(symdiff)):
        metric_mismatches.append("construction_checks.edge_symdiff_fraction_median")

    # ---- 10. records + independently recomputed metrics ----
    records = []
    for pid, tr in truth["records"].items():
        pr = off_by_id[pid]
        rec = {"public_id": pid, "class": tr["class"],
               "pair_index": tr["pair_index"], "tstar": tr["tstar"],
               "joint": analyses[pid]["joint"], "persist": analyses[pid]["persist"],
               "src_types": analyses[pid]["src_types"]}
        for o in OBSERVERS:
            rec["pred_" + o] = pr["pred_" + o]
            rec["score_" + o] = pr["score_" + o]
        records.append(rec)
    recomputed = {}
    recomputed_tstar = {}
    exp_obs = evaluation.get("observers", {})
    for o in OBSERVERS:
        m = metrics_from_records(records, o)
        recomputed[o] = m
        recomputed_tstar[o] = per_tstar_metrics(records, o)
        eo = exp_obs.get(o, {})
        for key in ("three_way_ba", "three_way_accuracy"):
            if round6(eo.get(key)) != m[key]:
                metric_mismatches.append(f"observers.{o}.{key}: {eo.get(key)} != {m[key]}")
        for c in CLASSES3:
            if round6(eo.get("three_way_recalls", {}).get(c)) != m["three_way_recalls"][c]:
                metric_mismatches.append(f"observers.{o}.recall.{c}")
        for other in ("Q", "S", "I"):
            if round6(eo.get("two_class_ba", {}).get(other)) != m["two_class_ba"][other]:
                metric_mismatches.append(f"observers.{o}.two_class_ba.{other}: "
                                         f"{eo.get('two_class_ba', {}).get(other)} != {m['two_class_ba'][other]}")
            ea = eo.get("paired_auc", {}).get(other)
            if round6(ea) != m["paired_auc"][other]:
                metric_mismatches.append(f"observers.{o}.paired_auc.{other}")
            if eo.get("paired_same_prediction", {}).get(other, {}).get("same") != \
                    m["paired_same"][other]["same"]:
                metric_mismatches.append(f"observers.{o}.paired_same.{other}")
        for cls in ("J", "Q", "I"):
            if eo.get("truth_agreement", {}).get(cls, {}).get("agree") != \
                    m["truth_agreement"][cls]["agree"]:
                metric_mismatches.append(f"observers.{o}.truth_agreement.{cls}")
    # per-t* metrics comparison
    exp_tstar = evaluation.get("per_tstar_JQ_metrics", {})
    for o in OBSERVERS:
        for t in ("3", "4", "5"):
            et = exp_tstar.get(o, {}).get(t, {})
            rt = recomputed_tstar[o][t]
            for key in ("n", "same", "paired_auc", "two_class_ba"):
                if et.get(key) != rt.get(key):
                    metric_mismatches.append(f"per_tstar.{o}.{t}.{key}: "
                                             f"{et.get(key)} != {rt.get(key)}")
    # truth diagnostics comparison
    td = evaluation.get("truth_diagnostics", {})
    for c in ALL_CLASSES:
        rows = [r for r in records if r["class"] == c]
        if td.get(c, {}).get("joint_true") != sum(1 for r in rows if r["joint"]):
            metric_mismatches.append(f"truth_diagnostics.{c}.joint_true")
        if td.get(c, {}).get("persist_true") != sum(1 for r in rows if r["persist"]):
            metric_mismatches.append(f"truth_diagnostics.{c}.persist_true")
    if td.get("diag_mismatch_count") != diag_mismatch:
        metric_mismatches.append("truth_diagnostics.diag_mismatch_count")

    # ---- 11. independently recompute all prereg check statuses ----
    mu = recomputed["untyped"]
    mc = recomputed["census1"]
    mm = recomputed["motif2"]
    mf = recomputed["flow"]
    ma2 = recomputed["anchor2"]
    ma4 = recomputed["anchor4"]
    mp = recomputed["prov"]
    a4t = recomputed_tstar["anchor4"]
    tlow_n = a4t["3"]["n"] + a4t["4"]["n"]
    wins_tlow = (a4t["3"]["paired_auc"] * a4t["3"]["n"]
                 + a4t["4"]["paired_auc"] * a4t["4"]["n"])
    auc_tlow = round6(wins_tlow / tlow_n) if tlow_n else None
    ba_tlow = round6((a4t["3"]["two_class_ba"] * a4t["3"]["n"]
                      + a4t["4"]["two_class_ba"] * a4t["4"]["n"]) / tlow_n) \
        if tlow_n else None
    jd = td.get("J", {})
    qd = td.get("Q", {})
    sd = td.get("S", {})
    s_rate = round6(sd.get("joint_true", 0) / n_pairs) if n_pairs else None
    i_false = n_pairs - td.get("I", {}).get("joint_true", 0)
    i_false_rate = round6(i_false / n_pairs) if n_pairs else None
    unrooted_same_all = (mm["paired_same"]["Q"]["same"] == n_pairs
                         and mf["paired_same"]["Q"]["same"] == n_pairs)
    same_ji = {"motif2": mm["paired_same"]["I"]["same"],
               "flow": mf["paired_same"]["I"]["same"]}
    recomputed_checks = {
        "h1_J_joint_n": jd.get("joint_true") == n_pairs,
        "h1_Q_joint_0": qd.get("joint_true") == 0,
        "h1_persist_JQ": (jd.get("persist_true") == n_pairs
                          and qd.get("persist_true") == n_pairs),
        "h1_source_anc_exact": (cnt["source_anc_J_exact"] == n_pairs
                                and cnt["source_anc_Q_exact"] == n_pairs),
        "h2_degree_equal_JQ": cnt["degree_equal_JQ"] == n_pairs,
        "h2_census_equal_JQ": cnt["census_equal_JQ"] == n_pairs,
        "h2_untyped_isomorphism_JQ": cnt["untyped_isomorphism_JQ"] == n_pairs,
        "h2_p2_equal_JQ": cnt["p2_equal_JQ"] == n_pairs,
        "h2_star_equal_JQ": cnt["star_equal_JQ"] == n_pairs,
        "h2_full_walk_equal_JQ": cnt["full_walk_equal_JQ"] == n_pairs,
        "h2_wl_distinguishes_JQ": cnt["wl_distinguishes_JQ"] == n_pairs,
        "h2_anchor_prev_equal_JQ": cnt["anchor_prev_equal_JQ"] == n_pairs,
        "h2_anchor_tstar_differs_JQ": cnt["anchor_tstar_differs_JQ"] == n_pairs,
        "h2_edge_symdiff_band": (cnt["edge_symdiff_edges4"] == n_pairs
                                 and 0.02 <= round6(median(symdiff)) <= 0.06),
        "h2_S_census_equal": cnt["S_symbol_level_degree_equal"] == n_pairs,
        "h2_S_edge_type_differs": cnt["S_edge_type_differs"] == n_pairs,
        "h2_I_radius1_equal": cnt["I_radius1_equal"] == n_pairs,
        "h4_anchor2_JQ_same": ma2["paired_same"]["Q"]["same"] == n_pairs,
        "h4_anchor2_JQ_auc": ma2["paired_auc"]["Q"] == 0.5,
        "h4_anchor4_tlow_auc_ge_0.90": (auc_tlow is not None and auc_tlow >= 0.90),
        "h4_anchor4_tlow_ba_ge_0.90": (ba_tlow is not None and ba_tlow >= 0.90),
        "h4_anchor4_tsharp_same": (a4t["5"]["same"] == a4t["5"]["n"]
                                   and a4t["5"]["paired_auc"] == 0.5),
        "h4_anchor4_overall_ba_band": 0.70 <= ma4["two_class_ba"]["Q"] <= 0.92,
        "h4_anchor4_overall_auc_band": 0.72 <= ma4["paired_auc"]["Q"] <= 0.95,
        "h5_prov_JQ_auc_ge_0.95": (mp["paired_auc"]["Q"] is not None
                                   and mp["paired_auc"]["Q"] >= 0.95),
        "h5_prov_JQ_ba_ge_0.95": mp["two_class_ba"]["Q"] >= 0.95,
        "h5_prov_three_way_ba_ge_0.75": mp["three_way_ba"] >= 0.75,
        "h5_prov_JS_ba_ge_0.75": mp["two_class_ba"]["S"] >= 0.75,
        "h5_prov_truth_J_ge_0.95": mp["truth_agreement"]["J"]["rate"] >= 0.95,
        "h5_prov_truth_Q_ge_0.95": mp["truth_agreement"]["Q"]["rate"] >= 0.95,
        "h6_S_joint_rate_band": (s_rate is not None and 0.25 <= s_rate <= 0.65),
        "h6_I_joint_false_rate_band": (
            i_false_rate is not None and 0.30 <= i_false_rate <= 0.70),
        "h6_prov_I_truth_agreement_band": (
            0.55 <= mp["truth_agreement"]["I"]["rate"] <= 0.85),
        "h6_I_flow_equal": (cnt["I_p2_star_equal"] == n_pairs
                            and cnt["I_full_walk_equal"] == n_pairs),
        "h6_I_unrooted_features_equal": cnt["I_unrooted_features_equal"] == n_pairs,
        "h6_unrooted_JI_same": (same_ji["motif2"] == n_pairs
                                and same_ji["flow"] == n_pairs),
        "h6_prov_JI_ba_ge_0.75": mp["two_class_ba"]["I"] >= 0.75,
        "h7_untyped_3way_ba_le_0.45": mu["three_way_ba"] <= 0.45,
        "h7_census1_3way_ba_le_0.70": mc["three_way_ba"] <= 0.70,
        "h7_motif2_3way_ba_le_0.80": mm["three_way_ba"] <= 0.80,
        "h7_flow_3way_ba_le_0.75": mf["three_way_ba"] <= 0.75,
        "h7_anchor2_3way_ba_le_0.65": ma2["three_way_ba"] <= 0.65,
        "h7_anchor4_3way_ba_band": 0.65 <= ma4["three_way_ba"] <= 0.95,
        "h7_prov_recalls_JQ_ge_0.90": (
            mp["three_way_recalls"]["J"] >= 0.90
            and mp["three_way_recalls"]["Q"] >= 0.90),
        "s1_all_order_flow_census_blind_JQ": (
            cnt["full_walk_equal_JQ"] == n_pairs and cnt["p2_equal_JQ"] == n_pairs
            and cnt["star_equal_JQ"] == n_pairs and unrooted_same_all),
        "s2_anchor_depth_threshold": (
            ma2["paired_same"]["Q"]["same"] == n_pairs
            and ma2["paired_auc"]["Q"] == 0.5
            and auc_tlow is not None and auc_tlow >= 0.90
            and a4t["5"]["same"] == a4t["5"]["n"]
            and a4t["5"]["paired_auc"] == 0.5),
        "s3_wl_unrooted_recovers": cnt["wl_distinguishes_JQ"] == n_pairs,
        "s4a_prov_3way_ba_band": 0.72 <= mp["three_way_ba"] <= 0.92,
        "s4b_prov_I_truth_band": 0.55 <= mp["truth_agreement"]["I"]["rate"] <= 0.85,
        "s4c_anchor4_overall_ba_band": 0.72 <= ma4["two_class_ba"]["Q"] <= 0.92,
        # h8 checks
        "h8_observer_probe_blocked":
            obs_self.get("restricted_path_probe") == "PermissionError",
        "h8_orchestrator_probe_blocked":
            iso.get("orchestrator_restricted_probe_result") == "PermissionError",
        "h8_schema_leak_scan_clean": (not leaked) and (salt_hex not in pub_text),
        "h8_observer_imports_ok": imps.issubset(ALLOWED_IMPORTS) and not forb,
        "h8_commitment_ordering": order_ok,
        "h8_permutation_invariance": perm_same == n_ex,
        "h8_relabel_invariance": rel_same == n_ex,
        "h8_frozen_hashes_prereg_match": not frozen_bad,
        "h8_verifier_hash_prereg_match":
            (self_sha == frozen_expected.get("files", {}).get("independent_verify.py")
             and self_sha == truth_comm.get("verifier_sha256")
             and self_sha == prerev.get("verifier_sha256")),
    }
    # H3 checks for unrooted observers
    for obs, met in (("untyped", mu), ("census1", mc),
                     ("motif2", mm), ("flow", mf)):
        recomputed_checks[f"h3_{obs}_JQ_same"] = \
            met["paired_same"]["Q"]["same"] == n_pairs
        recomputed_checks[f"h3_{obs}_JQ_auc"] = met["paired_auc"]["Q"] == 0.5
        recomputed_checks[f"h3_{obs}_JQ_ba"] = met["two_class_ba"]["Q"] == 0.5

    eval_status = {c["id"]: c["status"] for c in evaluation.get("prereg_checks", [])}
    check_status_mismatch = []
    for cid, ok in recomputed_checks.items():
        expected = "pass" if ok else "fail"
        if eval_status.get(cid) != expected:
            check_status_mismatch.append(f"{cid}: eval={eval_status.get(cid)} verify={expected}")
    for cid in eval_status:
        if cid not in recomputed_checks:
            check_status_mismatch.append(f"unrecomputed check id: {cid}")
    # explicit status-string comparison to avoid truthiness bugs
    eval_all = all(v == "pass" for v in eval_status.values()) if eval_status else False
    if evaluation.get("prereg_all_checked_pass") != eval_all:
        metric_mismatches.append("prereg_all_checked_pass mismatch")
    if evaluation.get("n_checks") != len(eval_status):
        metric_mismatches.append("n_checks mismatch")
    failed_ids = [cid for cid, st in eval_status.items() if st == "fail"]
    if sorted(evaluation.get("failed_check_ids", [])) != sorted(failed_ids):
        metric_mismatches.append("failed_check_ids mismatch")
    if check_status_mismatch:
        metric_mismatches.extend(check_status_mismatch[:10])
    chk("prereg_check_statuses_match", not check_status_mismatch,
        "; ".join(check_status_mismatch[:5]))
    chk("prereg_all_checked_pass_matches", evaluation.get("prereg_all_checked_pass") == eval_all)

    out = {
        "format": "w9h_verification_v1",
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
        "verifier_self_hash": self_sha,
        "verifier_prereg_hash": frozen_expected.get("files", {}).get("independent_verify.py"),
        "frozen_hashes_ok": not frozen_bad,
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
            "verifier_sha256": self_sha,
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
