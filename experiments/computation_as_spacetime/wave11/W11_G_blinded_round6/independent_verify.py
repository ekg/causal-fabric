"""W11-G independent verifier.

Usage: python3 -I independent_verify.py RUN_DIR

Frozen before the official eval (SHA-256 recorded in PREREGISTRATION.md).
Independently re-verifies frozen hashes, salt reconstruction/commitment order,
schema/leak scan, deterministic generator replay (reusing generator.py),
fresh observer runs on official/permuted/relabelled public bundles, exact
construction invariants and 1-WL blindness, observer feature recomputation,
all frozen-observer metrics, and all pre-registered evaluator check statuses.
Writes RUN_DIR/verification.json.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import generator  # reuse for deterministic replay only (independence limited)

S = 6
CLASSES = ("C", "X", "S", "M")
OBSERVERS = ("untyped", "census1", "motif2", "flow", "ancprot", "prov")
KIND_MAP = {"untyped": "U", "census1": "C1", "motif2": "C2",
            "flow": "F", "ancprot": "P_anc", "prov": "P_prov"}
TOKEN_DOMAIN = "W11G_PUBLIC_TOKEN_v1"
FROZEN_FILES = ["generator.py", "observer.py", "calibrate.py", "evaluator.py",
                "run_experiment.py", "audit_blinding.py", "independent_verify.py",
                "frozen_calibration.json"]
FROZEN_BEGIN = "<!-- W11G_FROZEN_HASHES_BEGIN -->"
FROZEN_END = "<!-- W11G_FROZEN_HASHES_END -->"
BANDS = {
    "S_truth_rate": (0.30, 0.80),
    "M_truth_rate": (0.15, 0.55),
    "prov_three_way_ba": (0.65, 0.92),
    "ancprot_three_way_ba": (0.65, 0.92),
    "prov_truth_agree_S": (0.70, 1.00),
    "prov_truth_agree_M": (0.75, 1.00),
    "untyped_auc_CX": (0.80, 1.00),
}


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sha_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_frozen(prereg):
    txt = Path(prereg).read_text()
    i = txt.index(FROZEN_BEGIN) + len(FROZEN_BEGIN)
    j = txt.index(FROZEN_END)
    blob = txt[i:j].strip()
    if blob.startswith("```"):
        blob = "\n".join(blob.splitlines()[1:-1])
    return json.loads(blob)


def parse(world):
    ev = world["events"]
    n = len(ev)
    id2 = {e["id"]: i for i, e in enumerate(ev)}
    sym = [int(e["sym"]) for e in ev]
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for j, e in enumerate(ev):
        ps = [id2[p] for p in e["preds"]]
        preds[j] = sorted(ps)
        for p in ps:
            succ[p].append(j)
    for v in range(n):
        succ[v].sort()
    return n, sym, preds, succ, id2[world["focus_id"]]


def topo(n, preds, succ):
    indeg = [len(preds[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    order = []
    while avail:
        avail.sort()
        u = avail.pop(0)
        order.append(u)
        for v in succ[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    assert len(order) == n
    return order


def ancestors(n, preds, order):
    anc = [set() for _ in range(n)]
    succ = [[] for _ in range(n)]
    for v in range(n):
        for p in preds[v]:
            succ[p].append(v)
    for u in order:
        for v in succ[u]:
            anc[v] |= anc[u] | {u}
    return anc


def independent_truth(world):
    n, sym, preds, succ, focus = parse(world)
    order = topo(n, preds, succ)
    anc = ancestors(n, preds, order)
    for r in anc[focus] | {focus}:
        if sym[r] != 2 or len(preds[r]) != 2:
            continue
        d, t = preds[r]
        if sym[d] == 4 and sym[t] == 3:
            d, t = t, d
        if sym[d] == 3 and sym[t] == 4:
            if any(sym[a] == 2 for a in anc[d] & anc[t]):
                return True
    return False


def edge_census(n, sym, succ):
    c = [0] * (S * S)
    for u in range(n):
        for v in succ[u]:
            c[sym[u] * S + sym[v]] += 1
    return c


def p2_star_census(n, sym, preds, succ):
    p2 = [0] * (S ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                p2[sym[u] * S * S + sym[v] * S + sym[w]] += 1
    star = [0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                star[a * S * S + sym[v] * S + c] += 1
    pp = [0] * (S ** 3)
    sp = [0] * (S ** 3)
    for v in range(n):
        ps = sorted(sym[p] for p in preds[v])
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                pp[sym[v] * S * S + ps[i] * S + ps[j]] += 1
        cs = sorted(sym[c] for c in succ[v])
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                sp[sym[v] * S * S + cs[i] * S + cs[j]] += 1
    return p2, star, pp, sp


def all_walks(n, sym, preds, succ, order):
    dpl = [1] * n
    for u in order:
        b = 0
        for p in preds[u]:
            if dpl[p] > b:
                b = dpl[p]
        dpl[u] = b + 1
    max_len = max(dpl) - 1 if n else 0
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    counts = {}
    for L in range(1, max_len + 1):
        ndp = [[0] * S for _ in range(n)]
        for u in range(n):
            row = dp[u]
            if any(row):
                for v in succ[u]:
                    nr = ndp[v]
                    for s in range(S):
                        nr[s] += row[s]
        dp = ndp
        mat = [0] * (S * S)
        for v in range(n):
            t = sym[v]
            for s in range(S):
                mat[s * S + t] += dp[v][s]
        counts[L] = mat
    return counts


def recompute_obs_features(world):
    """Independent recomputation of C1, C2, F, P_anc and P_prov blocks."""
    n, sym, preds, succ, focus = parse(world)
    order = topo(n, preds, succ)
    anc = ancestors(n, preds, order)
    desc = [set() for _ in range(n)]
    for v in range(n):
        for u in anc[v]:
            desc[u].add(v)
    indeg = [len(preds[i]) for i in range(n)]
    outdeg = [len(succ[i]) for i in range(n)]
    sym_hist = [sum(1 for s in sym if s == k) for k in range(S)]
    ec = edge_census(n, sym, succ)
    deg_by = [0] * (2 * S)
    for v in range(n):
        deg_by[sym[v]] += indeg[v]
        deg_by[S + sym[v]] += outdeg[v]
    C1 = ([float(x) for x in sym_hist] + [float(x) for x in ec]
          + [float(x) for x in deg_by]
          + [float(n), float(sum(indeg)),
             float(sum(1 for x in indeg if x == 0)),
             float(sum(1 for x in outdeg if x == 0))])
    p2, star, pp, sp = p2_star_census(n, sym, preds, succ)
    C2 = [float(x) for x in p2] + [float(x) for x in pp] + [float(x) for x in sp]
    F = [0.0] * (6 * S * S + 6)
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    for L in range(1, 7):
        ndp = [[0] * S for _ in range(n)]
        for u in range(n):
            row = dp[u]
            if any(row):
                for v in succ[u]:
                    nr = ndp[v]
                    for s in range(S):
                        nr[s] += row[s]
        dp = ndp
        mat = [0.0] * (S * S)
        for v in range(n):
            t = sym[v]
            for s in range(S):
                mat[s * S + t] += float(dp[v][s])
        for k in range(S * S):
            F[(L - 1) * S * S + k] = mat[k]
        F[6 * S * S + (L - 1)] = float(sum(mat))
    src_anc = sorted(v for v in anc[focus] if len(preds[v]) == 0)
    src_hist = [0.0] * S
    for v in src_anc:
        src_hist[sym[v]] += 1.0
    dp_len = [1] * n
    for u in order:
        b = 0
        for p in preds[u]:
            if dp_len[p] > b:
                b = dp_len[p]
        dp_len[u] = b + 1
    P_anc = ([float(sym[focus]), float(len(preds[focus])), float(len(succ[focus]))]
             + [float(sum(1 for p in preds[focus] if sym[p] == k)) for k in range(S)]
             + [float(sum(1 for a in anc[focus] if sym[a] == k)) for k in range(S)]
             + src_hist
             + [float(len(anc[focus])), float(len(src_anc)),
                float(dp_len[focus]), float(len(desc[focus]))])
    common_hist = [0.0] * S
    common_total = 0.0
    pair_events = 0.0
    for v in set(anc[focus]) | {focus}:
        if len(preds[v]) < 2:
            continue
        for i in range(len(preds[v])):
            for j in range(i + 1, len(preds[v])):
                pair_events += 1.0
                common = anc[preds[v][i]] & anc[preds[v][j]]
                common_total += float(len(common))
                for w in common:
                    common_hist[sym[w]] += 1.0
    P_prov = list(P_anc) + common_hist + [common_total, pair_events]
    return {"U": None, "C1": C1, "C2": C2, "F": F,
            "P_anc": P_anc, "P_prov": P_prov}, {
        "anc": anc, "focus": focus, "sym": sym, "preds": preds,
        "succ": succ, "n": n, "order": order}


def wl_dist(world_a, world_b):
    na, sa, pa, ca, _ = parse(world_a)
    nb, sb, pb, cb, _ = parse(world_b)
    n = na + nb
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    syms = sa + sb
    for off, pp, cc in ((0, pa, ca), (na, pb, cb)):
        for v in range(len(pp)):
            for p in pp[v]:
                preds[off + v].append(off + p)
                succ[off + p].append(off + v)
    vocab = {v: i for i, v in enumerate(sorted(set(syms)))}
    col = [vocab[v] for v in syms]
    for _ in range(10):
        sig = [(col[v], tuple(sorted(col[p] for p in preds[v])),
                tuple(sorted(col[c] for c in succ[v]))) for v in range(n)]
        tab = {}
        new = []
        for v in range(n):
            if sig[v] not in tab:
                tab[sig[v]] = len(tab)
            new.append(tab[sig[v]])
        if new == col:
            break
        col = new
    ha = tuple(sorted(collections.Counter(col[:na]).items()))
    hb = tuple(sorted(collections.Counter(col[na:]).items()))
    return ha != hb


def paired_auc(sc, sx):
    wins = 0.0
    for a, b in zip(sc, sx):
        if a > b:
            wins += 1.0
        elif a == b:
            wins += 0.5
    return wins / len(sc) if sc else 0.0


def ratio(x, n):
    return round(x / n, 6) if n else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    args = ap.parse_args()
    run_dir = Path(args.run_dir).resolve()
    prereg = HERE / "PREREGISTRATION.md"
    frozen_expected = load_frozen(prereg)
    self_sha = sha_file(HERE / "independent_verify.py")
    checks = {}
    details = {}

    # ---------- frozen hashes / prereg ----------
    mism = []
    for f in FROZEN_FILES:
        want = frozen_expected.get("files", {}).get(f)
        got = sha_file(HERE / f) if (HERE / f).exists() else None
        if want != got:
            mism.append(f)
    checks["frozen_files_match_prereg"] = not mism
    checks["verifier_self_hash_matches_prereg"] = (
        self_sha == frozen_expected.get("files", {}).get("independent_verify.py"))
    details["frozen_mismatches"] = mism
    details["verifier_self_hash"] = self_sha

    # ---------- load artifacts ----------
    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    preds_obj = json.loads((run_dir / "predictions.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    truth_c = json.loads((run_dir / "commitment/truth_commitment.json").read_text())
    prerev = json.loads((run_dir / "commitment/prereveal_commitment.json").read_text())
    salt_rev = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    evaluation = json.loads((run_dir / "evaluation/evaluation.json").read_text())
    blinding = json.loads((run_dir / "blinding_audit.json").read_text())
    salt = salt_rev["salt_hex"]
    split = truth["split"]
    records = truth["records"]
    n_ex = len(public["examples"])
    n_src = truth["n_sources"]
    sample = {}
    for ex in public["examples"]:
        tr = records[ex["public_id"]]
        sample[(tr["source_index"], tr["class"])] = (ex, tr)
    checks["all_public_ids_have_truth"] = (
        set(records) == {ex["public_id"] for ex in public["examples"]})

    # salt reconstruction
    salt_ok = sum(1 for pid, tr in records.items()
                  if sha_text(f"{TOKEN_DOMAIN}|{salt}|{tr['split']}|{tr['canonical_index']}")[:16] == pid)
    checks["salt_reconstructs_ids"] = salt_ok == n_ex
    checks["salt_hash_matches_commitment"] = (
        hashlib.sha256(bytes.fromhex(salt)).hexdigest()
        == truth_c.get("salt_commitment_sha256"))

    # protocol / timestamps / isolation
    iso = protocol.get("isolation_assertions", {})
    checks["restricted_probes_blocked"] = (
        iso.get("orchestrator_restricted_probe_blocked") is True
        and iso.get("observer_process_restricted_probe_blocked") is True
        and iso.get("audit_permutation_probe") == "PermissionError"
        and iso.get("audit_public_id_relabel_probe") == "PermissionError")
    checks["sandbox_exact_files"] = iso.get("sandbox_files_before_exact") is True
    checks["observer_relative_argv"] = iso.get("observer_command_relative_paths_only") is True
    checks["commitment_before_observer"] = (
        truth_c.get("created_utc", "") <= min(
            p["start_utc"] for p in protocol.get("processes", [])
            if p.get("label") in ("observer", "audit_permutation", "audit_public_id_relabel")))
    checks["salt_revealed_after_observers"] = (
        salt_rev.get("revealed_utc", "") >= salt_rev.get("observer_end_max_utc", ""))
    checks["prereveal_after_salt_before_eval"] = (
        prerev.get("persisted_utc", "") >= salt_rev.get("revealed_utc", "")
        and prerev.get("persisted_utc", "") <= min(
            p["start_utc"] for p in protocol.get("processes", [])
            if p.get("label") == "evaluator"))
    checks["verifier_hashes_committed_consistent"] = (
        self_sha == truth_c.get("verifier_sha256")
        == prerev.get("verifier_sha256")
        == protocol.get("verifier_sha256_at_eval_time"))
    checks["blinding_audit_ok"] = blinding.get("ok") is True
    checks["prereg_hash_matches_protocol"] = (
        sha_file(prereg) == protocol.get("preregistration", {}).get("sha256"))
    checks["calibration_hash_matches_protocol"] = (
        sha_file(HERE / "frozen_calibration.json")
        == protocol.get("calibration", {}).get("sha256"))

    # schema / leak scan
    allowed = {"format", "examples", "public_id", "world", "focus_id",
               "events", "id", "preds", "sym"}
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    keys = set()
    for ex in public["examples"]:
        keys.update(ex.keys())
        keys.update(ex["world"].keys())
        for e in ex["world"]["events"]:
            keys.update(e.keys())
    forb = ["W11G_", "self_maintenance", "catalyst", "template", "truth",
            "private", "generator", "evaluator", "canonical_index", "source_index"]
    checks["schema_and_leak_scan_clean"] = (
        keys <= allowed and not any(t in pub_text for t in forb)
        and salt not in pub_text)
    checks["observer_source_audit_ok"] = (
        protocol.get("observer_source_audit", {}).get("imports_ok") is True
        and protocol.get("observer_source_audit", {}).get("forbidden_strings_ok") is True)

    # ---------- deterministic generator replay ----------
    with tempfile.TemporaryDirectory(prefix="w11g_verify_gen_") as td:
        td = Path(td)
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "PYTHONDONTWRITEBYTECODE": "1", "W11G_SALT_HEX": salt}
        proc = subprocess.run(
            [sys.executable, "-I", str(HERE / "generator.py"), "--split", split,
             "--out-public", str(td / "pub.json"), "--out-truth", str(td / "truth.json")],
            cwd=str(HERE), env=env, capture_output=True, text=True, timeout=300)
        replay_ok = proc.returncode == 0
        if replay_ok:
            replay_pub = json.loads((td / "pub.json").read_text())
            replay_truth = json.loads((td / "truth.json").read_text())
            replay_ok = (replay_pub == public and replay_truth == truth)
        checks["generator_replay_exact"] = replay_ok

    # ---------- fresh observer runs on official/permuted/relabelled ----------
    def run_obs(bundle_obj, tag):
        d = Path(tempfile.mkdtemp(prefix="w11g_verify_obs_" + tag + "_"))
        for f in ("observer.py", "frozen_calibration.json"):
            (d / f).write_bytes((HERE / f).read_bytes())
        (d / "public_fabrics.json").write_text(json.dumps(bundle_obj, sort_keys=True, indent=2) + "\n")
        p = subprocess.run(
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=str(d), env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                             "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            raise RuntimeError("observer run failed: " + p.stderr)
        return json.loads((d / "predictions.json").read_text()), d

    def permute_bundle(bundle, seed):
        rng = __import__("random").Random(seed)
        out = []
        for ex in bundle["examples"]:
            w = ex["world"]
            n = len(w["events"])
            perm = list(range(n))
            rng.shuffle(perm)
            evs = []
            for e in w["events"]:
                ps = [perm[p] for p in e["preds"]]
                rng.shuffle(ps)
                evs.append({"id": perm[e["id"]], "preds": ps, "sym": e["sym"]})
            rng.shuffle(evs)
            out.append({"public_id": ex["public_id"],
                        "world": {"format": w["format"],
                                  "focus_id": perm[w["focus_id"]], "events": evs}})
        rng.shuffle(out)
        return {"format": bundle["format"], "examples": out}

    fresh_official, d1 = run_obs(public, "official")
    perm_b = permute_bundle(public, 20271101)
    fresh_perm, d2 = run_obs(perm_b, "perm")
    relabeled = json.loads(json.dumps(public))
    rng = __import__("random").Random(20271102)
    new_ids = []
    seen = set()
    while len(seen) < n_ex:
        seen.add(sha_text(f"W11G_AUDIT_RELABEL|20271102|{len(seen)}|{rng.random()}")[:16])
    new_ids = sorted(seen)
    rng.shuffle(new_ids)
    rel_map = {}
    rel_examples = []
    for ex, nid in zip(public["examples"], new_ids):
        rel_map[nid] = ex["public_id"]
        rel_examples.append({"public_id": nid, "world": ex["world"]})
    rng.shuffle(rel_examples)
    fresh_rel, d3 = run_obs({"format": public["format"], "examples": rel_examples}, "rel")
    pred_map = {r["public_id"]: r for r in fresh_official["predictions"]}
    perm_map = {r["public_id"]: r for r in fresh_perm["predictions"]}
    rel_map_pred = {r["public_id"]: r for r in fresh_rel["predictions"]}

    def pkey(r):
        return tuple(r["pred_" + o] for o in OBSERVERS)

    perm_same = sum(1 for pid in pred_map
                    if pid in perm_map and pkey(pred_map[pid]) == pkey(perm_map[pid])
                    and pred_map[pid]["features"] == perm_map[pid]["features"])
    rel_same = sum(1 for nid, oid in rel_map.items()
                   if nid in rel_map_pred and
                   pkey(pred_map[oid]) == pkey(rel_map_pred[nid])
                   and pred_map[oid]["features"] == rel_map_pred[nid]["features"])
    checks["fresh_permutation_invariant"] = perm_same == n_ex
    checks["fresh_relabel_invariant"] = rel_same == n_ex
    # official predictions file matches fresh run
    official_file_map = {r["public_id"]: r for r in preds_obj["predictions"]}
    checks["official_predictions_reproduced"] = (
        set(official_file_map) == set(pred_map)
        and all(pkey(official_file_map[p]) == pkey(pred_map[p])
                and official_file_map[p]["features"] == pred_map[p]["features"]
                for p in pred_map))
    for d in (d1, d2, d3):
        __import__("shutil").rmtree(d, ignore_errors=True)

    # ---------- independent construction / feature checks ----------
    count = collections.Counter()
    metric_feature_mismatch = []
    for src in range(n_src):
        worlds = {c: sample[(src, c)][0]["world"] for c in CLASSES}
        trs = {c: bool(sample[(src, c)][1]["truth"]) for c in CLASSES}
        for c in CLASSES:
            if independent_truth(worlds[c]) == trs[c]:
                count["truth_match"] += 1
            if c == "C" and trs[c]:
                count["C_true"] += 1
            if c == "X" and not trs[c]:
                count["X_false"] += 1
        parsed = {c: parse(worlds[c]) for c in CLASSES}
        orders = {c: topo(parsed[c][0], parsed[c][2], parsed[c][3]) for c in CLASSES}
        anc = {c: ancestors(parsed[c][0], parsed[c][2], orders[c]) for c in CLASSES}
        ec = {c: edge_census(parsed[c][0], parsed[c][1], parsed[c][3]) for c in CLASSES}
        sym = {c: sorted(parsed[c][1]) for c in CLASSES}
        deg = {c: sorted((len(parsed[c][2][i]), len(parsed[c][3][i]))
                         for i in range(parsed[c][0])) for c in CLASSES}
        p2 = {}
        star = {}
        allwalk = {}
        for c in CLASSES:
            n, sy, pr, su, _ = parsed[c]
            p2c, stc, ppc, spc = p2_star_census(n, sy, pr, su)
            p2[c] = (p2c, ppc, spc)
            star[c] = stc
            allwalk[c] = all_walks(n, sy, pr, su, orders[c])
        if deg["C"] == deg["X"]:
            count["CX_deg"] += 1
        if sym["C"] == sym["X"]:
            count["CX_sym"] += 1
        if ec["C"] == ec["X"]:
            count["CX_edge"] += 1
        if p2["C"] == p2["X"]:
            count["CX_p2"] += 1
        if star["C"] == star["X"]:
            count["CX_star"] += 1
        if allwalk["C"] == allwalk["X"]:
            count["CX_walk"] += 1
        if deg["C"] == deg["M"] and sym["C"] == sym["M"] and ec["C"] == ec["M"]:
            count["CM_deg_sym_edge"] += 1
        if p2["C"] == p2["M"]:
            count["CM_p2"] += 1
        if star["C"] == star["M"]:
            count["CM_star"] += 1
        if allwalk["C"] == allwalk["M"]:
            count["CM_walk"] += 1
        if deg["C"] == deg["S"] and sym["C"] == sym["S"]:
            count["S_deg_sym"] += 1
        if ec["S"] != ec["C"]:
            count["S_edge_broken"] += 1
        if wl_dist(worlds["C"], worlds["X"]):
            count["WL_CX"] += 1
        if wl_dist(worlds["C"], worlds["M"]):
            count["WL_CM"] += 1
        # independent feature recomputation vs frozen observer output
        for c in CLASSES:
            pid = sample[(src, c)][0]["public_id"]
            rec = pred_map[pid]
            re_f, _ = recompute_obs_features(worlds[c])
            for kind in ("C1", "C2", "F", "P_anc", "P_prov"):
                if re_f[kind] != rec["features"][kind]:
                    metric_feature_mismatch.append([src, c, kind])
        # paired feature equality from predictions
        pc = pred_map[sample[(src, "C")][0]["public_id"]]["features"]
        px = pred_map[sample[(src, "X")][0]["public_id"]]["features"]
        pm = pred_map[sample[(src, "M")][0]["public_id"]]["features"]
        for kind in ("C1", "C2", "F"):
            if pc[kind] == px[kind]:
                count["CX_feat_" + kind] += 1
            if pc[kind] == pm[kind]:
                count["CM_feat_" + kind] += 1
        # diag / P_prov sanity via recompute handled above
    checks["independent_truth_matches"] = count["truth_match"] == n_ex
    checks["independent_construction_CX"] = all(
        count[k] == n_src for k in ("CX_deg", "CX_sym", "CX_edge", "CX_p2",
                                    "CX_star", "CX_walk"))
    checks["independent_construction_CM_S"] = (
        count["CM_deg_sym_edge"] == n_src and count["CM_p2"] == n_src
        and count["CM_star"] == n_src and count["CM_walk"] == n_src
        and count["S_deg_sym"] == n_src and count["S_edge_broken"] == n_src)
    checks["independent_1wl_blind"] = count["WL_CX"] == 0 and count["WL_CM"] == 0
    checks["observer_features_independently_reproduced"] = not metric_feature_mismatch

    # ---------- independent metrics & check status recomputation ----------
    truth_frac = {}
    for c in CLASSES:
        vals = [bool(sample[(src, c)][1]["truth"]) for src in range(n_src)]
        truth_frac[c] = ratio(sum(vals), n_src)
    metrics = {}
    for obs in OBSERVERS:
        m = {}
        data = {}
        for c in CLASSES:
            ids = [sample[(src, c)][0]["public_id"] for src in range(n_src)]
            recs = [pred_map[p] for p in ids]
            trs = [bool(sample[(src, c)][1]["truth"]) for src in range(n_src)]
            ps = [r["pred_" + obs] for r in recs]
            sc = [r["score_" + obs] for r in recs]
            data[c] = (ps, sc)
            m["recall_" + c] = ratio(sum(1 for p in ps if p == c), n_src)
            m["truth_agree_" + c] = ratio(
                sum(1 for p, t in zip(ps, trs) if (p == "C") == t), n_src)
        m["three_way_ba"] = round(
            (m["recall_C"] + m["recall_X"] + m["recall_S"]) / 3.0, 6)
        m["paired_same_CX"] = sum(1 for a, b in zip(data["C"][0], data["X"][0]) if a == b)
        m["paired_same_CM"] = sum(1 for a, b in zip(data["C"][0], data["M"][0]) if a == b)
        m["paired_auc_CX"] = round(paired_auc(data["C"][1], data["X"][1]), 6)
        m["cx_ba"] = round(0.5 * (
            sum(1 for p in data["C"][0] if p == "C") / n_src +
            sum(1 for p in data["X"][0] if p == "X") / n_src), 6)
        metrics[obs] = m

    # recompute every pre-registered check ID
    rc = {}
    rc["h1_C_truth_true"] = truth_frac["C"] == 1.0
    rc["h1_X_truth_false"] = truth_frac["X"] == 0.0
    rc["h1_recomputed_truth_matches"] = count["truth_match"] == n_ex
    rc["h1_S_truth_rate_band"] = BANDS["S_truth_rate"][0] <= truth_frac["S"] <= BANDS["S_truth_rate"][1]
    rc["h1_M_truth_rate_band"] = BANDS["M_truth_rate"][0] <= truth_frac["M"] <= BANDS["M_truth_rate"][1]
    rc["h2_CX_degree_equal"] = count["CX_deg"] == n_src
    rc["h2_CX_symbol_equal"] = count["CX_sym"] == n_src
    rc["h2_CX_edge_type_equal"] = count["CX_edge"] == n_src
    rc["h2_CX_c1_features_equal"] = count["CX_feat_C1"] == n_src
    rc["h2_CX_c2_features_equal"] = count["CX_feat_C2"] == n_src
    rc["h2_CX_flow_features_equal"] = count["CX_feat_F"] == n_src
    rc["h2_CX_p2_equal"] = count["CX_p2"] == n_src
    rc["h2_CX_star_equal"] = count["CX_star"] == n_src
    rc["h2_CX_all_walk_equal"] = count["CX_walk"] == n_src
    rc["h2_CX_1wl_blind"] = count["WL_CX"] == 0
    rc["h2_CM_degree_symbol_edge_equal"] = count["CM_deg_sym_edge"] == n_src
    rc["h2_CM_c1_c2_flow_equal"] = all(count["CM_feat_" + k] == n_src for k in ("C1", "C2", "F"))
    rc["h2_CM_p2_star_walk_equal"] = (
        count["CM_p2"] == n_src and count["CM_star"] == n_src
        and count["CM_walk"] == n_src)
    rc["h2_CM_1wl_blind"] = count["WL_CM"] == 0
    rc["h2_S_symbol_degree_preserved"] = count["S_deg_sym"] == n_src
    rc["h2_S_edge_type_broken"] = count["S_edge_broken"] == n_src
    for obs in ("census1", "motif2", "flow"):
        m = metrics[obs]
        rc["h3_%s_cx_exact_blind" % obs] = (
            m["paired_same_CX"] == n_src
            and abs(m["cx_ba"] - 0.5) <= 0.05
            and m["paired_auc_CX"] == 0.5)
    p = metrics["prov"]
    a = metrics["ancprot"]
    rc["h4_prov_cx_auc_ge_095"] = p["paired_auc_CX"] >= 0.95
    rc["h4_prov_cx_ba_ge_095"] = p["cx_ba"] >= 0.95
    rc["h4_prov_truth_agree_C_ge_095"] = p["truth_agree_C"] >= 0.95
    rc["h4_prov_truth_agree_X_ge_095"] = p["truth_agree_X"] >= 0.95
    rc["h4_prov_truth_agree_M_ge_095"] = p["truth_agree_M"] >= 0.95
    rc["h4_ancprot_cx_auc_ge_095"] = a["paired_auc_CX"] >= 0.95
    rc["h4_ancprot_truth_agree_C_ge_095"] = a["truth_agree_C"] >= 0.95
    rc["h4_ancprot_truth_agree_X_ge_095"] = a["truth_agree_X"] >= 0.95
    rc["h5_lower_typed_observers_3way_ba_le_080"] = all(
        metrics[o]["three_way_ba"] <= 0.80 for o in ("census1", "motif2", "flow"))
    rc["h5_untyped_3way_ba_le_060"] = metrics["untyped"]["three_way_ba"] <= 0.60
    rc["h5_prov_3way_ba_band"] = BANDS["prov_three_way_ba"][0] <= p["three_way_ba"] <= BANDS["prov_three_way_ba"][1]
    rc["h5_ancprot_3way_ba_band"] = BANDS["ancprot_three_way_ba"][0] <= a["three_way_ba"] <= BANDS["ancprot_three_way_ba"][1]
    rc["h5_prov_truth_agree_S_band"] = BANDS["prov_truth_agree_S"][0] <= p["truth_agree_S"] <= BANDS["prov_truth_agree_S"][1]
    rc["h5_prov_truth_agree_M_band"] = BANDS["prov_truth_agree_M"][0] <= p["truth_agree_M"] <= BANDS["prov_truth_agree_M"][1]
    rc["h5_untyped_auc_CX_band"] = BANDS["untyped_auc_CX"][0] <= metrics["untyped"]["paired_auc_CX"] <= BANDS["untyped_auc_CX"][1]
    # protocol checks below recomputed from loaded artifacts
    rc["h6_frozen_hash_check_ok"] = protocol.get("frozen_hash_check", {}).get("ok") is True
    rc["h6_verifier_hash_committed"] = (
        truth_c.get("verifier_sha256") == prerev.get("verifier_sha256")
        == protocol.get("verifier_sha256_at_eval_time"))
    rc["h6_restricted_probes_blocked"] = (
        iso.get("orchestrator_restricted_probe_blocked") is True
        and iso.get("observer_process_restricted_probe_blocked") is True
        and iso.get("audit_permutation_probe") == "PermissionError"
        and iso.get("audit_public_id_relabel_probe") == "PermissionError")
    rc["h6_permutation_identical"] = str(iso.get("permutation_identical")) == f"{n_ex}/{n_ex}"
    rc["h6_relabel_identical"] = str(iso.get("relabel_identical")) == f"{n_ex}/{n_ex}"
    rc["h6_commitment_order"] = (
        truth_c.get("created_utc", "") <= salt_rev.get("observer_end_max_utc", "")
        and salt_rev.get("revealed_utc", "") >= salt_rev.get("observer_end_max_utc", "")
        and prerev.get("persisted_utc", "") >= salt_rev.get("revealed_utc", ""))
    rc["h6_public_schema_clean"] = checks["schema_and_leak_scan_clean"]
    rc["h6_observer_imports_ok"] = protocol.get("observer_source_audit", {}).get("imports_ok") is True
    rc["h6_observer_forbidden_strings_ok"] = protocol.get("observer_source_audit", {}).get("forbidden_strings_ok") is True
    rc["s1_typed_flood_blind_but_truth_flips"] = (
        all(count[k] == n_src for k in ("CX_deg", "CX_sym", "CX_edge", "CX_p2",
                                        "CX_star", "CX_walk", "CX_feat_C1",
                                        "CX_feat_C2", "CX_feat_F"))
        and truth_frac["C"] == 1.0 and truth_frac["X"] == 0.0)
    rc["s2_1wl_fails_to_distinguish_both"] = count["WL_CX"] == 0 and count["WL_CM"] == 0
    rc["s3_prov_and_ancprot_recover"] = (
        p["paired_auc_CX"] >= 0.95 and a["paired_auc_CX"] >= 0.95
        and p["truth_agree_C"] >= 0.95 and p["truth_agree_X"] >= 0.95
        and a["truth_agree_C"] >= 0.95 and a["truth_agree_X"] >= 0.95)
    rc["s4a_prov_3way_ba_band"] = rc["h5_prov_3way_ba_band"]
    rc["s4b_prov_truth_M_band"] = rc["h5_prov_truth_agree_M_band"]
    rc["s4c_untyped_auc_CX_band"] = rc["h5_untyped_auc_CX_band"]
    rc["s4d_prov_truth_S_band"] = rc["h5_prov_truth_agree_S_band"]

    eval_checks = evaluation.get("checks", {})
    status_mismatches = []
    metric_mismatches = []
    for k, v in rc.items():
        want = "pass" if v else "fail"
        if eval_checks.get(k) != want:
            status_mismatches.append({"check": k, "evaluator": eval_checks.get(k), "verifier": want})
    if set(eval_checks) != set(rc):
        status_mismatches.append({"check_set": [sorted(set(rc) - set(eval_checks)),
                                                sorted(set(eval_checks) - set(rc))]})
    # compare metrics stored in evaluation
    ev_metrics = evaluation.get("observer_metrics", {})
    for obs in OBSERVERS:
        for k, v in metrics[obs].items():
            if ev_metrics.get(obs, {}).get(k) != v:
                metric_mismatches.append({"observer": obs, "metric": k,
                                          "evaluator": ev_metrics.get(obs, {}).get(k),
                                          "verifier": v})
    ev_comp = evaluation.get("construction", {})
    comp_expected = {
        "CX_degree_equal": f"{count['CX_deg']}/{n_src}",
        "CX_symbol_equal": f"{count['CX_sym']}/{n_src}",
        "CX_edge_type_equal": f"{count['CX_edge']}/{n_src}",
        "CX_p2_equal": f"{count['CX_p2']}/{n_src}",
        "CX_star_equal": f"{count['CX_star']}/{n_src}",
        "CX_all_walk_equal": f"{count['CX_walk']}/{n_src}",
        "CM_degree_symbol_edge_equal": f"{count['CM_deg_sym_edge']}/{n_src}",
        "CM_p2_equal": f"{count['CM_p2']}/{n_src}",
        "CM_star_equal": f"{count['CM_star']}/{n_src}",
        "CM_all_walk_equal": f"{count['CM_walk']}/{n_src}",
        "S_symbol_degree_preserved": f"{count['S_deg_sym']}/{n_src}",
        "S_edge_type_broken": f"{count['S_edge_broken']}/{n_src}",
        "1WL_distinguishes_CX": f"{count['WL_CX']}/{n_src}",
        "1WL_distinguishes_CM": f"{count['WL_CM']}/{n_src}",
    }
    for k, v in comp_expected.items():
        if ev_comp.get(k) != v:
            metric_mismatches.append({"construction": k, "evaluator": ev_comp.get(k), "verifier": v})
    for kind in ("C1", "C2", "F"):
        if ev_comp.get("CX_feature_equal", {}).get(kind) != f"{count['CX_feat_' + kind]}/{n_src}":
            metric_mismatches.append({"construction": "CX_feature_equal:" + kind})
        if ev_comp.get("CM_c1_c2_flow_equal", {}).get(kind) != f"{count['CM_feat_' + kind]}/{n_src}":
            metric_mismatches.append({"construction": "CM_c1_c2_flow_equal:" + kind})
    if ev_metrics.get("all_truth_rates") is not None:
        pass
    if evaluation.get("truth_rates") != truth_frac:
        metric_mismatches.append({"truth_rates": [evaluation.get("truth_rates"), truth_frac]})

    failures_expected = sorted(k for k, v in rc.items() if not v)
    checks["evaluator_statuses_match_verifier"] = not status_mismatches
    checks["evaluator_metrics_match_verifier"] = not metric_mismatches
    checks["evaluator_n_checks_matches"] = evaluation.get("n_checks") == len(rc)
    checks["evaluator_failures_match_verifier"] = (
        evaluation.get("failures") == failures_expected)
    checks["evaluator_prereg_all_checked_pass_consistent"] = (
        evaluation.get("prereg_all_checked_pass") == (len(failures_expected) == 0))

    all_ok = all(checks.values())
    out = {
        "format": "w11g_verification_v1",
        "lane": "W11-G",
        "verified_utc": utc_now(),
        "ok": all_ok,
        "n_checks": len(checks),
        "checks": checks,
        "n_verified_checks": len(checks),
        "n_statuses_recomputed": len(rc),
        "status_mismatches": status_mismatches,
        "metric_mismatches": metric_mismatches,
        "evaluator_failures": failures_expected,
        "truth_rates_recomputed": truth_frac,
        "construction_recomputed": comp_expected,
        "verifier_self_hash": self_sha,
        "verifier_prereg_hash": frozen_expected.get("files", {}).get("independent_verify.py"),
        "limitations": [
            "generator replay reuses generator.py; generator independence is not claimed",
            "fresh observer runs reuse observer.py; observer implementation independence is not claimed",
            "isolation is local cooperative code hygiene only, not OS confinement",
        ],
    }
    with open(run_dir / "verification.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=2)
        fh.write("\n")
    print(json.dumps({"ok": all_ok, "n_checks": len(checks),
                      "n_statuses_recomputed": len(rc),
                      "status_mismatches": len(status_mismatches),
                      "metric_mismatches": len(metric_mismatches),
                      "verifier_self_hash": self_sha}, sort_keys=True))


if __name__ == "__main__":
    main()
