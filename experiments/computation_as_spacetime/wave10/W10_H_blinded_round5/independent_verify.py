"""W10-H independent verifier.

Usage: python3 -I independent_verify.py [RUN_DIR]

Re-verifies frozen preregisteration hashes (including its own hash recorded
before evaluation), commitments, timestamp ordering, isolation assertions,
salt reconstruction, public leak scans, deterministic generator replay
(reusing generator.py; generator independence is not claimed), fresh observer
runs on the official, re-permuted and relabelled bundles (reusing observer.py),
independent feature recomputation from the public bundle, independent exact
construction checks from canonical private truth graphs, and independent
recomputation of every pre-registered metric and check status.
Writes RUN_DIR/verification.json.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREREG = HERE / "PREREGISTRATION.md"
FROZEN_FILES = ["generator.py", "observer.py", "calibrate.py", "evaluator.py",
                "run_experiment.py", "audit_blinding.py", "independent_verify.py",
                "frozen_calibration.json"]
FROZEN_BEGIN = "<!-- W10H_FROZEN_HASHES_BEGIN -->"
FROZEN_END = "<!-- W10H_FROZEN_HASHES_END -->"
S = 5
TOKEN_DOMAIN = "W10H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W10H_PUBLIC_TOKEN_V1_LEGACY"
CLASS_ORDER = ("C", "X", "D", "M")
TAIL_CHOICES = (2, 3, 4)
OBSERVERS = ("untyped", "census1", "motif2", "flow", "anchor", "ancprot", "turn")
KIND_MAP = {"untyped": "U", "census1": "C1", "motif2": "C2", "flow": "F",
            "anchor": "A", "ancprot": "P_anc", "turn": "T_turn"}
FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "arm", "role", "decay", "repair", "motif",
    "switch", "shuffle", "tail", "shadow",
}
FORBIDDEN_TOKENS = ["W10H_", "C_closed", "X_swap", "D_shuffle", "M_switch",
                    "truth", "private", "generator", "evaluator",
                    "canonical_index", "source_index"]


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_prereg_hashes():
    text = PREREG.read_text(encoding="utf-8")
    i = text.index(FROZEN_BEGIN) + len(FROZEN_BEGIN)
    j = text.index(FROZEN_END)
    blob = text[i:j].strip()
    if blob.startswith("```"):
        blob = "\n".join(blob.splitlines()[1:-1])
    return json.loads(blob)


# --------------------------------------------------------------------------
# Independent graph/feature/construction code
# --------------------------------------------------------------------------

def adj(edges, n):
    p = [[] for _ in range(n)]
    s = [[] for _ in range(n)]
    for a, b in edges:
        p[b].append(a)
        s[a].append(b)
    for v in range(n):
        p[v].sort()
        s[v].sort()
    return p, s


def reach(a, start):
    seen = {start}
    st = [start]
    while st:
        u = st.pop()
        for v in a[u]:
            if v not in seen:
                seen.add(v)
                st.append(v)
    return seen - {start}


def hist_sym(sym):
    return [sum(1 for s in sym if s == k) for k in range(S)]


def ecensus(edges, sym):
    c = [0] * (S * S)
    for a, b in edges:
        c[sym[a] * S + sym[b]] += 1
    return c


def p2c(edges, sym, n):
    p, s = adj(edges, n)
    o = [0] * (S ** 3)
    for u in range(n):
        for v in s[u]:
            for w in s[v]:
                o[sym[u] * S * S + sym[v] * S + sym[w]] += 1
    return o


def starc(edges, sym, n):
    p, s = adj(edges, n)
    o = [0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[a] for a in p[v]})
        outs = sorted({sym[b] for b in s[v]})
        for a in ins:
            for b in outs:
                o[a * S * S + sym[v] * S + b] += 1
    return o


def walkc(edges, sym, n):
    p, s = adj(edges, n)
    indeg = [len(p[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    order = []
    while avail:
        avail.sort()
        u = avail.pop(0)
        order.append(u)
        for v in s[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    dl = [1] * n
    for u in reversed(order):
        dl[u] = 1 + max([dl[v] for v in s[u]] + [0])
    maxlen = max(dl) - 1
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    out = {}
    for L in range(1, maxlen + 1):
        nd = [[0] * S for _ in range(n)]
        for u in range(n):
            if any(dp[u]):
                for v in s[u]:
                    for k in range(S):
                        nd[v][k] += dp[u][k]
        dp = nd
        m = [0] * (S * S)
        for v in range(n):
            for k in range(S):
                m[k * S + sym[v]] += dp[v][k]
        out[L] = m
    return out


def wl(edges_a, sym_a, n_a, edges_b, sym_b, n_b, max_iter=8):
    n = n_a + n_b
    p = [[] for _ in range(n)]
    s = [[] for _ in range(n)]
    for a, b in edges_a:
        p[b].append(a)
        s[a].append(b)
    for a, b in edges_b:
        p[b + n_a].append(a + n_a)
        s[a + n_a].append(b + n_a)
    syms = list(sym_a) + list(sym_b)
    mp = {v: i for i, v in enumerate(sorted(set(syms)))}
    col = [mp[v] for v in syms]

    def H(c):
        return tuple(sorted(collections.Counter(c).items()))

    if H(col[:n_a]) != H(col[n_a:]):
        return True, 0
    for it in range(1, max_iter + 1):
        sig = [(col[v], tuple(sorted(col[x] for x in p[v])),
                tuple(sorted(col[x] for x in s[v]))) for v in range(n)]
        mp2 = {x: i for i, x in enumerate(sorted(set(sig)))}
        nc = [mp2[x] for x in sig]
        if nc == col:
            break
        col = nc
        if H(col[:n_a]) != H(col[n_a:]):
            return True, it
    return False, None


def tpred(edges, sym, focus, n):
    p, s = adj(edges, n)
    anc = reach(p, focus)
    for r in anc:
        if sym[r] != 2:
            continue
        for d in p[r]:
            if sym[d] != 2:
                continue
            for u in p[r]:
                if u == d or sym[u] != 4:
                    continue
                for v in s[d]:
                    if sym[v] == 0 and v != r and v not in anc and v != focus:
                        return True
    return False


def anchor_hist(edges, sym, focus, n, depth=3):
    p, _ = adj(edges, n)
    out = []
    cur = {focus}
    for _ in range(depth):
        nxt = set()
        for v in cur:
            nxt.update(p[v])
        out.append(tuple(sorted(sym[v] for v in nxt)))
        cur = nxt
    return tuple(out)


def construction(truth):
    recs = truth["records"]
    by_src = collections.defaultdict(dict)
    for pid, tr in recs.items():
        by_src[tr["source_index"]][tr["class"]] = tr
    c = collections.Counter()
    fracs = []
    iters = []
    for src, d in sorted(by_src.items()):
        tc, tx, td, tm = d["C"], d["X"], d["D"], d["M"]
        n = tc["n"]
        ec = [tuple(e) for e in tc["edges"]]
        ex = [tuple(e) for e in tx["edges"]]
        ed = [tuple(e) for e in td["edges"]]
        em = [tuple(e) for e in tm["edges"]]
        sc, sx, sd, sm = tc["sym"], tx["sym"], td["sym"], tm["sym"]
        focus, shadow = tc["focus_canonical"], tc["shadow_canonical"]
        pc, _ = adj(ec, n)
        px, _ = adj(ex, n)
        dc = ([len(pc[i]) for i in range(n)])
        dx = ([len(px[i]) for i in range(n)])
        # in/out degree vectors
        _, scc = adj(ec, n)
        _, scx = adj(ex, n)
        deg_c = ([len(pc[i]) for i in range(n)], [len(scc[i]) for i in range(n)])
        deg_x = ([len(px[i]) for i in range(n)], [len(scx[i]) for i in range(n)])
        if deg_c == deg_x:
            c["degree_vectors_equal"] += 1
        if hist_sym(sc) == hist_sym(sx) and ecensus(ec, sc) == ecensus(ex, sx):
            c["symbol_edge_census_equal"] += 1

        def tau(v):
            if v < 20:
                a, k = divmod(v, 5)
                if a == 0:
                    return 10 + k
                if a == 2:
                    return k
            return v

        if {tuple(sorted((tau(a), tau(b)))) for a, b in ex} == \
                {tuple(sorted((a, b))) for a, b in ec} and tau(focus) == focus:
            c["untyped_iso_tau"] += 1
        if p2c(ec, sc, n) == p2c(ex, sx, n):
            c["p2_equal"] += 1
        if starc(ec, sc, n) == starc(ex, sx, n):
            c["star_equal"] += 1
        if walkc(ec, sc, n) == walkc(ex, sx, n):
            c["walks_equal"] += 1
        anc_c = reach(pc, focus)
        anc_x = reach(px, focus)

        def phi(v):
            if v < 20 and v // 5 == 0:
                return 10 + (v % 5)
            if v < 20 and v // 5 == 2:
                return v % 5
            return v

        ok = {phi(v) for v in anc_c} == anc_x and \
            all(sc[v] == sx[phi(v)] for v in anc_c)
        if ok:
            ea = {(phi(a), phi(b)) for a, b in ec if a in anc_c and b in anc_c}
            eb = {(a, b) for a, b in ex if a in anc_x and b in anc_x}
            ok = ea == eb
        if ok:
            c["ancestor_typed_subgraph_equal"] += 1
        if anchor_hist(ec, sc, focus, n) == anchor_hist(ex, sx, focus, n):
            c["anchor_depths_equal"] += 1
        okw, it = wl(ec, sc, n, ex, sx, n)
        if okw:
            c["wl_distinguishes"] += 1
            iters.append(it if it is not None else -1)
        diff = set(ec) ^ set(ex)
        c["symdiff_4_edges"] += (len(diff) == 4)
        fracs.append(len(diff) / max(1, len(set(ec) | set(ex))))
        pcd, scd = adj(ed, n)
        deg_d = ([len(pcd[i]) for i in range(n)], [len(scd[i]) for i in range(n)])
        if hist_sym(sc) == hist_sym(sd) and deg_c == deg_d:
            c["D_preserves_symbol_degree"] += 1
        if ecensus(ec, sc) != ecensus(ed, sd):
            c["D_breaks_edge_census"] += 1
        pcm, scm = adj(em, n)
        deg_m = ([len(pcm[i]) for i in range(n)], [len(scm[i]) for i in range(n)])
        if hist_sym(sc) == hist_sym(sm) and deg_c == deg_m and \
                ecensus(ec, sc) == ecensus(em, sm):
            c["M_preserves_census"] += 1
        if p2c(ec, sc, n) == p2c(em, sm, n) and \
                starc(ec, sc, n) == starc(em, sm, n) and \
                walkc(ec, sc, n) == walkc(em, sm, n):
            c["M_preserves_motifs_walks"] += 1
        if tpred(ec, sc, focus, n) == tc["truth"] and \
                tpred(ex, sx, focus, n) == tx["truth"] and \
                tpred(ec, sd, focus, n) == td["truth"] and \
                tpred(em, sm, focus, n) == tm["truth"]:
            c["truth_recomputed_matches"] += 1
        if tpred(ex, sx, shadow, n) is True:
            c["X_shadow_motif"] += 1
        if tpred(ec, sc, focus, n) is True:
            c["C_motif_focus"] += 1
    fracs.sort()
    c["median_symdiff_fraction"] = round(
        fracs[len(fracs) // 2] if fracs else 0.0, 6)
    c["n_sources"] = len(by_src)
    c["wl_first_iter_hist"] = dict(collections.Counter(str(x) for x in iters))
    return c


def metrics(truth, predictions):
    recs = truth["records"]
    pby = {r["public_id"]: r for r in predictions["predictions"]}
    by_src = collections.defaultdict(dict)
    for pid, tr in recs.items():
        by_src[tr["source_index"]][tr["class"]] = pid
    out = {"observers": {}}
    for o in OBSERVERS:
        pr = {pid: r["pred_" + o] for pid, r in pby.items()}
        sc = {pid: r["score_" + o] for pid, r in pby.items()}
        rec = {}
        for cl in ("C", "X", "D"):
            pids = [pid for pid, tr in recs.items() if tr["class"] == cl]
            rec[cl] = round(sum(1 for pid in pids if pr[pid] == cl) / len(pids), 6)
        three = round(sum(rec.values()) / 3.0, 6)

        def ba2(other):
            pc = [pid for pid, tr in recs.items() if tr["class"] == "C"]
            po = [pid for pid, tr in recs.items() if tr["class"] == other]
            a = sum(1 for pid in pc if pr[pid] == "C") / len(pc)
            b = sum(1 for pid in po if pr[pid] != "C") / len(po)
            return round((a + b) / 2.0, 6)

        def pauc(other):
            vals = []
            for src, d in sorted(by_src.items()):
                if sc[d["C"]] > sc[d[other]]:
                    vals.append(1.0)
                elif sc[d["C"]] == sc[d[other]]:
                    vals.append(0.5)
                else:
                    vals.append(0.0)
            return round(sum(vals) / len(vals), 6)

        def psame(other):
            return sum(1 for src, d in by_src.items()
                       if pr[d["C"]] == pr[d[other]])

        def agree(cset):
            pids = [pid for pid, tr in recs.items() if tr["class"] in cset]
            ok = sum(1 for pid in pids if (pr[pid] == "C") == recs[pid]["truth"])
            return round(ok / len(pids), 6)

        out["observers"][o] = {
            "three_way_ba": three, "recalls": rec,
            "ba_C_X": ba2("X"), "ba_C_D": ba2("D"), "ba_C_M": ba2("M"),
            "auc_C_X": pauc("X"), "auc_C_D": pauc("D"), "auc_C_M": pauc("M"),
            "paired_same_C_X": psame("X"), "paired_same_C_M": psame("M"),
            "agree_C": agree({"C"}), "agree_X": agree({"X"}),
            "agree_D": agree({"D"}), "agree_M": agree({"M"}),
        }
    out["truth_rates"] = {}
    for cl in CLASS_ORDER:
        pids = [pid for pid, tr in recs.items() if tr["class"] == cl]
        out["truth_rates"][cl] = round(
            sum(1 for pid in pids if recs[pid]["truth"]) / len(pids), 6)
    feq = {}
    for o, kind in KIND_MAP.items():
        cx = cm = 0
        for src, d in by_src.items():
            fc = pby[d["C"]]["features"][kind]
            if fc == pby[d["X"]]["features"][kind]:
                cx += 1
            if fc == pby[d["M"]]["features"][kind]:
                cm += 1
        feq[o] = {"C_eq_X": cx, "C_eq_M": cm}
    out["feature_equality"] = feq
    return out


def statuses(cc, mm, pm, n_sources):
    obs = mm["observers"]
    feq = mm["feature_equality"]
    st = {}
    st["h1_C_truth_true"] = cc["C_motif_focus"] == n_sources and \
        mm["truth_rates"]["C"] == 1.0
    st["h1_X_truth_false"] = mm["truth_rates"]["X"] == 0.0
    st["h1_C_motif_focus"] = cc["C_motif_focus"] == n_sources
    st["h1_X_shadow_motif"] = cc["X_shadow_motif"] == n_sources
    st["h2_degree_vectors_equal"] = cc["degree_vectors_equal"] == n_sources
    st["h2_symbol_edge_census_equal"] = cc["symbol_edge_census_equal"] == n_sources
    st["h2_untyped_iso_tau"] = cc["untyped_iso_tau"] == n_sources
    st["h2_p2_equal"] = cc["p2_equal"] == n_sources
    st["h2_star_equal"] = cc["star_equal"] == n_sources
    st["h2_walks_equal_all_lengths"] = cc["walks_equal"] == n_sources
    st["h2_ancestor_typed_subgraph_equal"] = \
        cc["ancestor_typed_subgraph_equal"] == n_sources
    st["h2_anchor_depths_equal"] = cc["anchor_depths_equal"] == n_sources
    st["h2_wl_distinguishes"] = cc["wl_distinguishes"] == n_sources
    st["h2_symdiff_4_edges"] = cc["symdiff_4_edges"] == n_sources
    st["h2_symdiff_fraction_band"] = 0.01 <= cc["median_symdiff_fraction"] <= 0.08
    st["h2_D_preserves_symbol_degree"] = \
        cc["D_preserves_symbol_degree"] == n_sources
    st["h2_D_breaks_edge_census"] = cc["D_breaks_edge_census"] == n_sources
    st["h2_M_preserves_census"] = cc["M_preserves_census"] == n_sources
    st["h2_M_preserves_motifs_walks"] = cc["M_preserves_motifs_walks"] == n_sources
    st["h2_truth_recomputed_matches"] = cc["truth_recomputed_matches"] == n_sources
    for o in ("untyped", "census1", "motif2", "flow"):
        m = obs[o]
        st[f"h3_{o}_blind"] = (m["paired_same_C_X"] == n_sources and
                               m["auc_C_X"] == 0.5 and m["ba_C_X"] == 0.5)
    for o in ("anchor", "ancprot"):
        m = obs[o]
        st[f"h4_{o}_blind"] = (m["paired_same_C_X"] == n_sources and
                               m["auc_C_X"] == 0.5 and m["ba_C_X"] == 0.5)
    tm = obs["turn"]
    st["h5_turn_auc_CX_ge_095"] = tm["auc_C_X"] >= 0.95
    st["h5_turn_ba_CX_ge_095"] = tm["ba_C_X"] >= 0.95
    st["h5_turn_three_way_ba_ge_075"] = tm["three_way_ba"] >= 0.75
    st["h5_turn_ba_C_D_ge_075"] = tm["ba_C_D"] >= 0.75
    st["h5_turn_agree_C_ge_095"] = tm["agree_C"] >= 0.95
    st["h5_turn_agree_X_ge_095"] = tm["agree_X"] >= 0.95
    st["h6_D_truth_rate_band"] = 0.20 <= mm["truth_rates"]["D"] <= 0.80
    st["h6_M_truth_rate_band"] = 0.20 <= mm["truth_rates"]["M"] <= 0.80
    st["h6_unrooted_features_identical_C_M"] = all(
        feq[o]["C_eq_M"] == n_sources
        for o in ("untyped", "census1", "motif2", "flow"))
    st["h6_motif2_flow_same_pred_C_M"] = (
        obs["motif2"]["paired_same_C_M"] == n_sources and
        obs["flow"]["paired_same_C_M"] == n_sources)
    st["h6_turn_agree_D_band"] = 0.50 <= tm["agree_D"] <= 0.90
    st["h6_turn_agree_M_band"] = 0.55 <= tm["agree_M"] <= 0.95
    st["h7_untyped_three_way_ba_le_045"] = obs["untyped"]["three_way_ba"] <= 0.45
    st["h7_census1_three_way_ba_le_070"] = obs["census1"]["three_way_ba"] <= 0.70
    st["h7_motif2_three_way_ba_le_085"] = obs["motif2"]["three_way_ba"] <= 0.85
    st["h7_flow_three_way_ba_le_085"] = obs["flow"]["three_way_ba"] <= 0.85
    st["h7_anchor_three_way_ba_le_075"] = obs["anchor"]["three_way_ba"] <= 0.75
    st["h7_ancprot_three_way_ba_le_075"] = obs["ancprot"]["three_way_ba"] <= 0.75
    st["h7_turn_recall_C_ge_090"] = tm["recalls"]["C"] >= 0.90
    st["h7_turn_recall_X_ge_090"] = tm["recalls"]["X"] >= 0.90
    st["h7_turn_three_way_ba_ge_075"] = tm["three_way_ba"] >= 0.75
    for k, v in pm.items():
        st[k] = bool(v)
    st["s1_nonancestral_boundary"] = (
        cc["ancestor_typed_subgraph_equal"] == n_sources and
        cc["walks_equal"] == n_sources and mm["truth_rates"]["C"] == 1.0 and
        mm["truth_rates"]["X"] == 0.0)
    st["s2_turnover_recovery"] = (
        tm["auc_C_X"] >= 0.95 and tm["agree_C"] >= 0.95 and tm["agree_X"] >= 0.95)
    st["s3_wl_recovery"] = cc["wl_distinguishes"] == n_sources
    st["s4a_turn_three_way_ba_band"] = 0.80 <= tm["three_way_ba"] <= 0.98
    st["s4b_turn_agree_M_band"] = 0.55 <= tm["agree_M"] <= 0.95
    st["s4c_anchor_blind_band"] = (
        0.40 <= obs["anchor"]["ba_C_X"] <= 0.60 and
        0.40 <= obs["anchor"]["auc_C_X"] <= 0.60)
    return st


def recompute_protocol(run_dir, protocol, truth_commit, salt_reveal, prerev,
                       prereg_hashes):
    pm = {}
    pm["h8_frozen_hash_check_ok"] = protocol.get(
        "frozen_hash_check", {}).get("ok") is True
    exp_ver = prereg_hashes.get("files", {}).get("independent_verify.py")
    pm["h8_verifier_hash_matches_prereg"] = (
        exp_ver is not None and
        protocol.get("verifier_sha256_at_eval_time") == exp_ver and
        truth_commit.get("verifier_sha256") == exp_ver and
        prerev.get("verifier_sha256") == exp_ver)
    iso = protocol.get("isolation_assertions", {})
    pm["h8_observer_probe_blocked"] = iso.get(
        "observer_process_restricted_probe_blocked") is True
    pm["h8_orchestrator_probe_blocked"] = iso.get(
        "orchestrator_restricted_probe_blocked") is True
    aud = protocol.get("audits", {})
    pm["h8_permutation_identical"] = (
        aud.get("permutation", {}).get("same") ==
        aud.get("permutation", {}).get("n") and
        aud.get("permutation", {}).get("n") is not None)
    pm["h8_relabel_identical"] = (
        aud.get("public_id_relabel", {}).get("same") ==
        aud.get("public_id_relabel", {}).get("n") and
        aud.get("public_id_relabel", {}).get("n") is not None)
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    pub = json.loads(pub_text)
    salt = salt_reveal.get("salt_hex", "")
    leak_keys = [k for k in FORBIDDEN_PUBLIC_KEYS if f'"{k}"' in pub_text]
    keys = set()
    for ex in pub["examples"]:
        keys.update(ex.keys())
        keys.update(ex["fabric"].keys())
        for ev in ex["fabric"]["events"]:
            keys.update(ev.keys())
    pm["h8_public_schema_leak_scan_clean"] = (
        not leak_keys and salt not in pub_text and
        keys.issubset({"public_id", "fabric", "format", "focus_id", "events",
                       "id", "preds", "sym"}))
    obs_entries = [p for p in protocol.get("processes", [])
                   if p.get("label") in
                   ("observer", "audit_permutation", "audit_public_id_relabel")]
    obs_start_min = min((p.get("start_utc", "") for p in obs_entries), default="")
    obs_end_max = max((p.get("end_utc", "") for p in obs_entries), default="")
    pm["h8_commitment_order_valid"] = bool(
        truth_commit.get("created_utc", "") < obs_start_min and
        obs_end_max < salt_reveal.get("revealed_utc", "") and
        salt_reveal.get("revealed_utc", "") < prerev.get("persisted_utc", ""))
    oa = protocol.get("observer_source_audit", {})
    pm["h8_observer_imports_ok"] = bool(
        oa.get("imports_ok") is True and oa.get("forbidden_strings_ok") is True)
    pm["h8_sandbox_files_exact"] = iso.get("sandbox_files_before_exact") is True
    return pm


def recompute_public_features(run_dir, predictions):
    """Independent recomputation of selected public-bundle features."""
    pub = json.loads((run_dir / "public/public_fabrics.json").read_text())
    pby = {r["public_id"]: r for r in predictions["predictions"]}
    checked = 0
    mismatches = []
    for ex in pub["examples"]:
        fabric = ex["fabric"]
        n = len(fabric["events"])
        ids = {e["id"]: i for i, e in enumerate(fabric["events"])}
        sym = [int(e["sym"]) for e in fabric["events"]]
        preds = [[ids[p] for p in e["preds"]] for e in fabric["events"]]
        succ = [[] for _ in range(n)]
        for v in range(n):
            for p in preds[v]:
                succ[p].append(v)
        focus = ids[fabric["focus_id"]]
        # C1: symbol hist, edge census, counts
        sh = [sum(1 for s in sym if s == k) for k in range(S)]
        ec = [0] * (S * S)
        for u in range(n):
            for v in succ[u]:
                ec[sym[u] * S + sym[v]] += 1
        n_edges = sum(len(p) for p in preds)
        n_src = sum(1 for p in preds if not p)
        n_sink = sum(1 for s in succ if not s)
        rec = pby[ex["public_id"]]["features"]
        c1 = rec["C1"]
        if c1[0:5] != [float(x) for x in sh] or \
                c1[45:70] != [float(x) for x in ec] or \
                c1[80:84] != [float(n), float(n_edges), float(n_src), float(n_sink)]:
            mismatches.append(f"C1:{ex['public_id']}")
        # diag: ancestor count, side-out hist, type2-decay ancestors
        seen = set()
        st = [focus]
        while st:
            u = st.pop()
            for p in preds[u]:
                if p not in seen:
                    seen.add(p)
                    st.append(p)
        anc = seen
        side = [0] * S
        t2d = 0
        for v in anc:
            for w in succ[v]:
                if w in anc or w == focus:
                    continue
                side[sym[w]] += 1
                if sym[w] == 0 and sym[v] == 2:
                    t2d += 1
        d = rec["diag"]
        if d["focus_anc_count"] != len(anc) or \
                d["side_out_hist"] != side or d["type2_decay_anc"] != t2d:
            mismatches.append(f"diag:{ex['public_id']}")
        checked += 1
    return checked, mismatches


def run_observer_sandbox(public_obj, truth_path, calib_path, out_dir):
    """Run fresh observer in a temp sandbox with private dir blocked."""
    sb = Path(tempfile.mkdtemp(prefix="w10h_verify_sb_"))
    shutil.copyfile(HERE / "observer.py", sb / "observer.py")
    shutil.copyfile(calib_path, sb / "frozen_calibration.json")
    (sb / "public_fabrics.json").write_text(
        json.dumps(public_obj, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
        cwd=str(sb), env=env, input=str(truth_path) + "\n",
        text=True, capture_output=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError(f"fresh observer failed: {proc.stderr[-500:]}")
    pred = json.loads((sb / "predictions.json").read_text())
    self_rep = json.loads((sb / "observer_self_report.json").read_text())
    shutil.rmtree(sb, ignore_errors=True)
    return pred, self_rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", default="run_eval")
    args = ap.parse_args()
    run_dir = Path(args.run_dir).resolve()
    failures = []
    metric_mismatches = []
    checks = {}
    details = {}

    # 1. frozen hashes (including this verifier)
    prereg_hashes = load_prereg_hashes()
    hash_checks = {}
    for name in FROZEN_FILES:
        p = HERE / name
        act = sha256_file(p) if p.exists() else None
        exp = prereg_hashes.get("files", {}).get(name)
        hash_checks[name] = {"expected": exp, "actual": act, "ok": act == exp}
        if act != exp:
            failures.append(f"frozen_hash:{name}")
    self_hash = sha256_file(HERE / "independent_verify.py")
    details["frozen_hashes"] = hash_checks
    details["verifier_self_hash"] = self_hash
    details["verifier_prereg_hash"] = prereg_hashes.get("files", {}).get(
        "independent_verify.py")

    # 2. load artifacts and check hashes
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    evaluation = json.loads((run_dir / "evaluation/evaluation.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    truth_commit = json.loads(
        (run_dir / "commitment/truth_commitment.json").read_text())
    salt_reveal = json.loads(
        (run_dir / "commitment/salt_reveal.json").read_text())
    prerev = json.loads(
        (run_dir / "commitment/prereveal_commitment.json").read_text())

    def chk(name, ok):
        checks[name] = bool(ok)
        if not ok:
            failures.append("check:" + name)

    chk("truth_sha", truth_commit.get("truth_sha256") ==
        sha256_file(run_dir / "private/truth_private.json"))
    chk("public_sha", truth_commit.get("public_sha256") ==
        sha256_file(run_dir / "public/public_fabrics.json"))
    chk("predictions_sha", prerev.get("predictions_sha256") ==
        sha256_file(run_dir / "predictions.json"))
    chk("salt_reveal_sha", prerev.get("salt_reveal_sha256") ==
        sha256_file(run_dir / "commitment/salt_reveal.json"))
    chk("prereg_hash_recorded",
        protocol.get("preregistration", {}).get("sha256") == sha256_file(PREREG))
    chk("calibration_hash_recorded",
        protocol.get("calibration", {}).get("sha256") ==
        sha256_file(HERE / "frozen_calibration.json"))

    # 3. salt reconstruction and leaks
    salt = salt_reveal["salt_hex"]
    recs = truth["records"]
    id_ok = spec_ok = 0
    for pid, tr in recs.items():
        ci = tr["canonical_index"]
        if sha256_text(f"{TOKEN_DOMAIN}|{salt}|{tr['split']}|{ci}")[:16] == pid:
            id_ok += 1
        exp_cls = CLASS_ORDER[ci % 4]
        exp_src = ci // 4
        exp_tail = TAIL_CHOICES[exp_src % len(TAIL_CHOICES)]
        if (tr["class"] == exp_cls and tr["source_index"] == exp_src
                and tr["tail_len"] == exp_tail):
            spec_ok += 1
    chk("salt_id_reconstruction", id_ok == len(recs))
    chk("truth_spec_reconstruction", spec_ok == len(recs))
    n_ex = len(recs)
    legacy_matches = sum(1 for i in range(n_ex)
                         if sha256_text(f"{LEGACY_TOKEN_DOMAIN}|{i}")[:16] in recs)
    chk("legacy_id_zero", legacy_matches == 0)
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    chk("salt_absent_public", salt not in pub_text)
    chk("no_leak_tokens", not any(tok in pub_text for tok in FORBIDDEN_TOKENS))
    chk("public_id_count", len(json.loads(pub_text)["examples"]) == n_ex)
    details["salt_reconstruction"] = {
        "id_matches": f"{id_ok}/{len(recs)}",
        "spec_matches": f"{spec_ok}/{len(recs)}",
        "legacy_id_matches": legacy_matches,
    }

    # 4. generator replay (reuses generator.py)
    tmp = Path(tempfile.mkdtemp(prefix="w10h_verify_replay_"))
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "PYTHONDONTWRITEBYTECODE": "1", "W10H_SALT_HEX": salt}
    gp = subprocess.run(
        [sys.executable, "-I", str(HERE / "generator.py"),
         "--split", truth["split"], "--out-public", str(tmp / "pub.json"),
         "--out-truth", str(tmp / "truth.json")],
        cwd=str(HERE), env=env, capture_output=True, text=True, timeout=600)
    if gp.returncode != 0:
        failures.append("generator_replay_failed")
        chk("generator_replay_hashes", False)
    else:
        chk("generator_replay_hashes",
            sha256_file(tmp / "pub.json") ==
            sha256_file(run_dir / "public/public_fabrics.json") and
            sha256_file(tmp / "truth.json") ==
            sha256_file(run_dir / "private/truth_private.json"))
    shutil.rmtree(tmp, ignore_errors=True)

    # 5. fresh observer runs (official + permuted + relabelled), private dir 0o0
    private_dir = run_dir / "private"
    old_mode = private_dir.stat().st_mode & 0o777
    fresh = {}
    try:
        os.chmod(private_dir, 0o000)
        pub_obj = json.loads(pub_text)
        fresh_pred, fresh_self = run_observer_sandbox(
            pub_obj, private_dir / "truth_private.json",
            HERE / "frozen_calibration.json", run_dir)
        by_off = {r["public_id"]: r for r in predictions["predictions"]}
        by_fr = {r["public_id"]: r for r in fresh_pred["predictions"]}
        same = 0
        for pid in by_off:
            if pid in by_fr and \
                    all(by_off[pid]["pred_" + o] == by_fr[pid]["pred_" + o]
                        for o in OBSERVERS):
                same += 1
        chk("fresh_official_observer_identical", same == n_ex)
        chk("fresh_observer_probe_blocked",
            fresh_self.get("restricted_path_probe") == "PermissionError")
        # permuted bundle
        rng = random.Random(20271001)
        perm_ex = []
        for ex in pub_obj["examples"]:
            fab = ex["fabric"]
            ev = fab["events"]
            nn = len(ev)
            pm = list(range(nn))
            rng.shuffle(pm)
            nev = []
            for e in ev:
                ps = [pm[p] for p in e["preds"]]
                rng.shuffle(ps)
                nev.append({"id": pm[e["id"]], "preds": ps, "sym": e["sym"]})
            rng.shuffle(nev)
            perm_ex.append({"public_id": ex["public_id"],
                            "fabric": {"format": fab["format"],
                                       "focus_id": pm[fab["focus_id"]],
                                       "events": nev}})
        rng.shuffle(perm_ex)
        perm_pred, perm_self = run_observer_sandbox(
            {"format": pub_obj["format"], "examples": perm_ex},
            private_dir / "truth_private.json", HERE / "frozen_calibration.json",
            run_dir)
        bp = {r["public_id"]: r for r in perm_pred["predictions"]}
        same_p = sum(1 for pid in by_off if pid in bp and
                     all(by_off[pid]["pred_" + o] == bp[pid]["pred_" + o]
                         for o in OBSERVERS))
        chk("fresh_permutation_identical", same_p == n_ex)
        chk("fresh_permutation_probe_blocked",
            perm_self.get("restricted_path_probe") == "PermissionError")
        # relabelled public ids
        rng2 = random.Random(20271002)
        new_ids = sorted({sha256_text(f"W10H_RELABEL|{i}|{rng2.random()}")[:16]
                          for i in range(n_ex)})
        rng2.shuffle(new_ids)
        rel_map = {}
        rel_ex = []
        for ex, nid in zip(pub_obj["examples"], new_ids):
            rel_map[nid] = ex["public_id"]
            rel_ex.append({"public_id": nid, "fabric": ex["fabric"]})
        rng2.shuffle(rel_ex)
        rel_pred, rel_self = run_observer_sandbox(
            {"format": pub_obj["format"], "examples": rel_ex},
            private_dir / "truth_private.json", HERE / "frozen_calibration.json",
            run_dir)
        br = {r["public_id"]: r for r in rel_pred["predictions"]}
        same_r = sum(1 for nid, oid in rel_map.items() if nid in br and
                     all(by_off[oid]["pred_" + o] == br[nid]["pred_" + o]
                         for o in OBSERVERS))
        chk("fresh_relabel_identical", same_r == n_ex)
        chk("fresh_relabel_probe_blocked",
            rel_self.get("restricted_path_probe") == "PermissionError")
        fresh = {"official_same": f"{same}/{n_ex}",
                 "permuted_same": f"{same_p}/{n_ex}",
                 "relabel_same": f"{same_r}/{n_ex}"}
    finally:
        os.chmod(private_dir, old_mode or 0o775)
    details["fresh_observer_runs"] = fresh

    # 6. independent feature recomputation from public bundle
    nfeat, feat_mism = recompute_public_features(run_dir, predictions)
    chk("public_feature_recompute", not feat_mism)
    details["public_feature_recompute"] = {
        "examples_checked": nfeat, "mismatches": feat_mism[:5]}

    # 7. independent construction checks + metrics + statuses
    cc = construction(truth)
    mm = metrics(truth, predictions)
    prereg_meta = prereg_hashes
    pm = recompute_protocol(run_dir, protocol, truth_commit, salt_reveal,
                            prerev, prereg_meta)
    n_sources = cc["n_sources"]
    st = statuses(cc, mm, pm, n_sources)

    # protocol ordering extra checks (verification-only)
    obs_entries = [p for p in protocol.get("processes", [])
                   if p.get("label") in
                   ("observer", "audit_permutation", "audit_public_id_relabel")]
    eval_entries = [p for p in protocol.get("processes", [])
                    if p.get("label") == "evaluator"]
    extra = {}
    extra["prereveal_before_evaluator"] = bool(
        eval_entries and
        prerev.get("persisted_utc", "") < eval_entries[0].get("start_utc", ""))
    extra["all_processes_zero_exit"] = all(
        p.get("exit_code") == 0 for p in protocol.get("processes", []))
    pids = [p.get("pid") for p in protocol.get("processes", [])]
    extra["distinct_pids"] = len(set(pids)) == len(pids) and len(pids) >= 6
    extra["verifier_self_equals_prereg"] = (
        self_hash == prereg_hashes.get("files", {}).get("independent_verify.py"))
    extra["verifier_self_equals_committed"] = (
        self_hash == truth_commit.get("verifier_sha256"))

    # compare recorded vs recomputed checks and metrics
    rec_checks = {c["id"]: c["status"] for c in evaluation["checks"]}
    status_mismatches = []
    for cid in sorted(set(rec_checks) | set(st)):
        exp = "pass" if st.get(cid) else "fail"
        if rec_checks.get(cid) != exp:
            status_mismatches.append(cid)
    for cid, ok in st.items():
        if not ok:
            status_mismatches.append(cid) if False else None
    details["status_mismatches"] = status_mismatches
    if status_mismatches:
        failures.append("check_status_mismatches")

    rec_metrics = evaluation["metrics"]
    for o in OBSERVERS:
        for k, v in mm["observers"][o].items():
            rv = rec_metrics["observers"][o].get(k)
            if rv != v:
                metric_mismatches.append(f"{o}.{k}")
    for c in CLASS_ORDER:
        if rec_metrics["truth_rates"][c] != mm["truth_rates"][c]:
            metric_mismatches.append(f"truth_rate.{c}")
    for o in KIND_MAP:
        if rec_metrics["feature_equality"][o] != mm["feature_equality"][o]:
            metric_mismatches.append(f"feature_equality.{o}")
    if metric_mismatches:
        failures.append("metric_mismatches")

    expected_sources = 40 if truth.get("split") == "eval" else 24
    ok = (not failures) and n_sources == expected_sources and len(rec_checks) == len(st)
    out = {
        "format": "w10h_verification_v1",
        "verified_utc": utc_now(),
        "ok": ok,
        "n_checks": len(rec_checks),
        "n_statuses_recomputed": len(st),
        "n_verified_checks": len(checks),
        "failed_checks_recorded": evaluation.get("failed_checks", []),
        "failures": failures,
        "metric_mismatches": metric_mismatches,
        "status_mismatches": status_mismatches,
        "verifier_self_hash": self_hash,
        "verifier_prereg_hash": prereg_hashes.get("files", {}).get(
            "independent_verify.py"),
        "verifier_self_equals_prereg": extra["verifier_self_equals_prereg"],
        "verifier_self_equals_committed": extra["verifier_self_equals_committed"],
        "frozen_hashes": hash_checks,
        "protocol_checks": checks,
        "extra_checks": extra,
        "salt_reconstruction": details["salt_reconstruction"],
        "fresh_observer_runs": details["fresh_observer_runs"],
        "public_feature_recompute": details["public_feature_recompute"],
        "recomputed_construction_checks": dict(cc),
        "recomputed_truth_rates": mm["truth_rates"],
        "recomputed_headline": {
            o: {"three_way_ba": mm["observers"][o]["three_way_ba"],
                "ba_C_X": mm["observers"][o]["ba_C_X"],
                "auc_C_X": mm["observers"][o]["auc_C_X"],
                "paired_same_C_X": mm["observers"][o]["paired_same_C_X"],
                "agree_M": mm["observers"][o]["agree_M"]}
            for o in OBSERVERS},
        "notes": ("Deterministic replay reuses generator.py and fresh observer "
                  "runs reuse observer.py; independence is recomputation/"
                  "metric/status/protocol auditing, not independent generator "
                  "or observer reconstruction."),
    }
    with open(run_dir / "verification.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=1)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(json.dumps({"ok": ok, "n_checks": len(rec_checks),
                      "failures": failures,
                      "metric_mismatches": metric_mismatches,
                      "status_mismatches": status_mismatches,
                      "verifier_self_equals_prereg": extra["verifier_self_equals_prereg"]},
                     sort_keys=True))


if __name__ == "__main__":
    main()
