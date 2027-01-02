"""W10-H evaluator: scores frozen predictions against sealed truth and checks
all pre-registered hypotheses.

Usage: python3 -I evaluator.py --run-dir RUN_DIR

Reads RUN/public/public_fabrics.json, RUN/private/truth_private.json,
RUN/predictions.json, RUN/commitment/*.json, RUN/protocol_log.json and writes
RUN/evaluation/evaluation.json.  Every check is an explicit pass/fail string;
no threshold is chosen after seeing eval outcomes.  Independently recomputed
by independent_verify.py.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

S = 5
FOCUS = 20
SHADOW = 21
CLASSES = ("C", "X", "D", "M")
PRIMARY = ("C", "X", "D")
OBSERVERS = ("untyped", "census1", "motif2", "flow", "anchor", "ancprot", "turn")
KIND_MAP = {"untyped": "U", "census1": "C1", "motif2": "C2", "flow": "F",
            "anchor": "A", "ancprot": "P_anc", "turn": "T_turn"}
TAIL_CHOICES = (2, 3, 4)
TOKEN_DOMAIN = "W10H_PUBLIC_TOKEN_v1"
SALT_HEX_LEN = 32
FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "arm", "role", "decay", "repair", "motif",
    "switch", "shuffle", "tail", "shadow",
}


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Canonical graph utilities (truth side)
# --------------------------------------------------------------------------

def adjacency(edges, n):
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for p, c in edges:
        preds[c].append(p)
        succ[p].append(c)
    for v in range(n):
        preds[v].sort()
        succ[v].sort()
    return preds, succ


def reach(adj, start):
    seen = {start}
    stack = [start]
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen - {start}


def degrees(edges, n):
    preds, succ = adjacency(edges, n)
    return ([len(preds[i]) for i in range(n)], [len(succ[i]) for i in range(n)])


def symbol_hist(sym):
    return [sum(1 for s in sym if s == k) for k in range(S)]


def edge_census(edges, sym):
    c = [0] * (S * S)
    for p, q in edges:
        c[sym[p] * S + sym[q]] += 1
    return c


def p2_census(edges, sym, n):
    preds, succ = adjacency(edges, n)
    out = [0] * (S ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                out[sym[u] * S * S + sym[v] * S + sym[w]] += 1
    return out


def star_census(edges, sym, n):
    preds, succ = adjacency(edges, n)
    out = [0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                out[a * S * S + sym[v] * S + c] += 1
    return out


def walk_census(edges, sym, n):
    preds, succ = adjacency(edges, n)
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
    dpl = [1] * n
    for u in reversed(order):
        b = 0
        for v in succ[u]:
            if dpl[v] > b:
                b = dpl[v]
        dpl[u] = b + 1
    max_len = max(dpl) - 1
    dp = [[0] * S for _ in range(n)]
    for u in range(n):
        dp[u][sym[u]] = 1
    counts = {}
    for L in range(1, max_len + 1):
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
        mat = [0] * (S * S)
        for v in range(n):
            t = sym[v]
            for s in range(S):
                mat[s * S + t] += dp[v][s]
        counts[L] = mat
    return counts


def wl_distinguishes(edges_a, sym_a, n_a, edges_b, sym_b, n_b, max_iter=8):
    n = n_a + n_b
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for p, c in edges_a:
        preds[c].append(p)
        succ[p].append(c)
    for p, c in edges_b:
        preds[c + n_a].append(p + n_a)
        succ[p + n_a].append(c + n_a)
    syms = list(sym_a) + list(sym_b)
    vocab = {v: i for i, v in enumerate(sorted(set(syms)))}
    col = [vocab[v] for v in syms]

    def h(colours):
        return tuple(sorted(collections.Counter(colours).items()))

    if h(col[:n_a]) != h(col[n_a:]):
        return True, 0
    for it in range(1, max_iter + 1):
        sigs = []
        for v in range(n):
            sigs.append((col[v],
                         tuple(sorted(col[u] for u in preds[v])),
                         tuple(sorted(col[u] for u in succ[v]))))
        uniq = {sig: i for i, sig in enumerate(sorted(set(sigs)))}
        newcol = [uniq[sig] for sig in sigs]
        if newcol == col:
            break
        col = newcol
        if h(col[:n_a]) != h(col[n_a:]):
            return True, it
    return False, None


def truth_predicate(edges, sym, focus, n):
    preds, succ = adjacency(edges, n)
    anc = reach(preds, focus)
    for r in anc:
        if sym[r] != 2:
            continue
        ps = preds[r]
        for d in ps:
            if sym[d] != 2:
                continue
            for u in ps:
                if u == d or sym[u] != 4:
                    continue
                for v in succ[d]:
                    if sym[v] == 0 and v != r and v not in anc and v != focus:
                        return True
    return False


def anc_depth_hist(edges, sym, focus, n, depth=3):
    preds, _ = adjacency(edges, n)
    out = []
    cur = {focus}
    for _ in range(depth):
        nxt = set()
        for v in cur:
            nxt.update(preds[v])
        out.append(tuple(sorted(sym[v] for v in nxt)))
        cur = nxt
    return tuple(out)


def check_construction(truth):
    """Independent construction checks from canonical private truth graphs."""
    recs = truth["records"]
    by_src = collections.defaultdict(dict)
    for pid, tr in recs.items():
        by_src[tr["source_index"]][tr["class"]] = (pid, tr)
    n_src = len(by_src)
    counts = collections.Counter()
    symdiff_fracs = []
    wl_iters = []
    for src, d in sorted(by_src.items()):
        _, tc = d["C"]
        _, tx = d["X"]
        _, td = d["D"]
        _, tm = d["M"]
        n = tc["n"]
        ec = [tuple(e) for e in tc["edges"]]
        ex = [tuple(e) for e in tx["edges"]]
        ed = [tuple(e) for e in td["edges"]]
        em = [tuple(e) for e in tm["edges"]]
        sc, sx, sd, sm = tc["sym"], tx["sym"], td["sym"], tm["sym"]
        focus, shadow = tc["focus_canonical"], tc["shadow_canonical"]

        if degrees(ec, n) == degrees(ex, n):
            counts["degree_vectors_equal"] += 1
        if symbol_hist(sc) == symbol_hist(sx) and \
                edge_census(ec, sc) == edge_census(ex, sx):
            counts["symbol_edge_census_equal"] += 1
        # explicit untyped isomorphism tau arm0 <-> arm2 fixing focus
        def tau(v):
            if v < 20:
                a, k = divmod(v, 5)
                if a == 0:
                    return 10 + k
                if a == 2:
                    return k
            return v
        if {tuple(sorted((tau(p), tau(q)))) for p, q in ex} == \
                {tuple(sorted((p, q))) for p, q in ec} and tau(focus) == focus:
            counts["untyped_iso_tau"] += 1
        if p2_census(ec, sc, n) == p2_census(ex, sx, n):
            counts["p2_equal"] += 1
        if star_census(ec, sc, n) == star_census(ex, sx, n):
            counts["star_equal"] += 1
        if walk_census(ec, sc, n) == walk_census(ex, sx, n):
            counts["walks_equal"] += 1
        # ancestor induced typed subgraph equality via phi arm0->arm2
        pc, _ = adjacency(ec, n)
        px, _ = adjacency(ex, n)
        anc_c = reach(pc, focus)
        anc_x = reach(px, focus)

        def phi(v):
            if v < 20 and v // 5 == 0:
                return 10 + (v % 5)
            if v < 20 and v // 5 == 2:
                return v % 5
            return v

        ok = {phi(v) for v in anc_c} == anc_x
        if ok:
            ok = all(sc[v] == sx[phi(v)] for v in anc_c)
        if ok:
            ea = {(phi(p), phi(q)) for p, q in ec if p in anc_c and q in anc_c}
            eb = {(p, q) for p, q in ex if p in anc_x and q in anc_x}
            ok = ea == eb
        if ok:
            counts["ancestor_typed_subgraph_equal"] += 1
        if anc_depth_hist(ec, sc, focus, n) == anc_depth_hist(ex, sx, focus, n):
            counts["anchor_depths_equal"] += 1
        wl, it = wl_distinguishes(ec, sc, n, ex, sx, n)
        if wl:
            counts["wl_distinguishes"] += 1
            wl_iters.append(it if it is not None else -1)
        diff = set(ec) ^ set(ex)
        if len(diff) == 4:
            counts["symdiff_4_edges"] += 1
        symdiff_fracs.append(len(diff) / max(1, len(set(ec) | set(ex))))
        # D invariants
        if symbol_hist(sc) == symbol_hist(sd) and \
                degrees(ec, n) == degrees(ed, n):
            counts["D_preserves_symbol_degree"] += 1
        if edge_census(ec, sc) != edge_census(ed, sd):
            counts["D_breaks_edge_census"] += 1
        # M invariants
        if symbol_hist(sc) == symbol_hist(sm) and \
                degrees(ec, n) == degrees(em, n) and \
                edge_census(ec, sc) == edge_census(em, sm):
            counts["M_preserves_census"] += 1
        if p2_census(ec, sc, n) == p2_census(em, sm, n) and \
                star_census(ec, sc, n) == star_census(em, sm, n) and \
                walk_census(ec, sc, n) == walk_census(em, sm, n):
            counts["M_preserves_motifs_walks"] += 1
        # truth recomputation matches recorded truth
        if truth_predicate(ec, sc, focus, n) == tc["truth"] and \
                truth_predicate(ex, sx, focus, n) == tx["truth"] and \
                truth_predicate(ec, sd, focus, n) == td["truth"] and \
                truth_predicate(em, sm, focus, n) == tm["truth"]:
            counts["truth_recomputed_matches"] += 1
        if truth_predicate(ex, sx, shadow, n) is True:
            counts["X_shadow_motif"] += 1
        if truth_predicate(ec, sc, focus, n) is True:
            counts["C_motif_focus"] += 1
    symdiff_fracs.sort()
    mid = symdiff_fracs[len(symdiff_fracs) // 2] if symdiff_fracs else 0.0
    counts["median_symdiff_fraction"] = round(mid, 6)
    counts["n_sources"] = n_src
    counts["wl_first_iter_hist"] = dict(collections.Counter(
        str(x) for x in wl_iters))
    return counts


# --------------------------------------------------------------------------
# Observer metrics
# --------------------------------------------------------------------------

def metrics_from(truth, predictions):
    recs = truth["records"]
    pred_by_id = {r["public_id"]: r for r in predictions["predictions"]}
    by_src = collections.defaultdict(dict)
    for pid, tr in recs.items():
        by_src[tr["source_index"]][tr["class"]] = (pid, tr)
    out = {"observers": {}}
    for o in OBSERVERS:
        preds = {}
        scores = {}
        for pid, r in pred_by_id.items():
            preds[pid] = r["pred_" + o]
            scores[pid] = r["score_" + o]
        recalls = {}
        for c in PRIMARY:
            pids = [pid for pid, tr in recs.items() if tr["class"] == c]
            recalls[c] = round(sum(1 for pid in pids if preds[pid] == c)
                               / len(pids), 6)
        three_ba = round(sum(recalls[c] for c in PRIMARY) / 3.0, 6)

        def ba2(other):
            pc = [pid for pid, tr in recs.items() if tr["class"] == "C"]
            po = [pid for pid, tr in recs.items() if tr["class"] == other]
            a = sum(1 for pid in pc if preds[pid] == "C") / len(pc)
            b = sum(1 for pid in po if preds[pid] != "C") / len(po)
            return round((a + b) / 2.0, 6)

        def pauc(other):
            vals = []
            for src, d in sorted(by_src.items()):
                pc, _ = d["C"]
                po, _ = d[other]
                if scores[pc] > scores[po]:
                    vals.append(1.0)
                elif scores[pc] == scores[po]:
                    vals.append(0.5)
                else:
                    vals.append(0.0)
            return round(sum(vals) / len(vals), 6)

        def psame(other):
            same = sum(1 for src, d in by_src.items()
                       if preds[d["C"][0]] == preds[d[other][0]])
            return same

        def agree(cls_set):
            pids = [pid for pid, tr in recs.items()
                    if tr["class"] in cls_set]
            ok = sum(1 for pid in pids
                     if (preds[pid] == "C") == recs[pid]["truth"])
            return round(ok / len(pids), 6)

        out["observers"][o] = {
            "three_way_ba": three_ba,
            "recalls": recalls,
            "ba_C_X": ba2("X"), "ba_C_D": ba2("D"), "ba_C_M": ba2("M"),
            "auc_C_X": pauc("X"), "auc_C_D": pauc("D"), "auc_C_M": pauc("M"),
            "paired_same_C_X": psame("X"),
            "paired_same_C_M": psame("M"),
            "agree_C": agree({"C"}), "agree_X": agree({"X"}),
            "agree_D": agree({"D"}), "agree_M": agree({"M"}),
        }
    out["truth_rates"] = {}
    for c in CLASSES:
        pids = [pid for pid, tr in recs.items() if tr["class"] == c]
        out["truth_rates"][c] = round(
            sum(1 for pid in pids if recs[pid]["truth"]) / len(pids), 6)
    # feature-block equality diagnostics
    feat_eq = {}
    for o, kind in KIND_MAP.items():
        eq_cx = 0
        eq_cm = 0
        for src, d in by_src.items():
            fc = pred_by_id[d["C"][0]]["features"][kind]
            fx = pred_by_id[d["X"][0]]["features"][kind]
            fm = pred_by_id[d["M"][0]]["features"][kind]
            if fc == fx:
                eq_cx += 1
            if fc == fm:
                eq_cm += 1
        feat_eq[o] = {"C_eq_X": eq_cx, "C_eq_M": eq_cm}
    out["feature_equality"] = feat_eq
    return out


def protocol_checks(run_dir, protocol, truth_commit, salt_reveal, prerev):
    checks = {}
    checks["h8_frozen_hash_check_ok"] = bool(
        protocol.get("frozen_hash_check", {}).get("ok") is True)
    here = Path(__file__).resolve().parent
    prereg_text = (here / "PREREGISTRATION.md").read_text() \
        if (here / "PREREGISTRATION.md").exists() else ""
    # frozen verifier hash from prereg block
    ver_expected = None
    try:
        i = prereg_text.index("<!-- W10H_FROZEN_HASHES_BEGIN -->") + \
            len("<!-- W10H_FROZEN_HASHES_BEGIN -->")
        j = prereg_text.index("<!-- W10H_FROZEN_HASHES_END -->")
        blob = prereg_text[i:j].strip()
        if blob.startswith("```"):
            blob = "\n".join(blob.splitlines()[1:-1])
        ver_expected = json.loads(blob)["files"].get("independent_verify.py")
    except Exception:
        ver_expected = None
    checks["h8_verifier_hash_matches_prereg"] = bool(
        ver_expected is not None and
        protocol.get("verifier_sha256_at_eval_time") == ver_expected)
    iso = protocol.get("isolation_assertions", {})
    checks["h8_observer_probe_blocked"] = bool(
        iso.get("observer_process_restricted_probe_blocked") is True)
    checks["h8_orchestrator_probe_blocked"] = bool(
        iso.get("orchestrator_restricted_probe_blocked") is True)
    checks["h8_permutation_identical"] = bool(
        protocol.get("audits", {}).get("permutation", {}).get("same") is not None
        and protocol.get("audits", {}).get("permutation", {}).get("same") ==
        protocol.get("audits", {}).get("permutation", {}).get("n"))
    checks["h8_relabel_identical"] = bool(
        protocol.get("audits", {}).get("public_id_relabel", {}).get("same") ==
        protocol.get("audits", {}).get("public_id_relabel", {}).get("n"))
    # public leak scan
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    pub = json.loads(pub_text)
    salt = salt_reveal.get("salt_hex", "")
    leak_keys = [k for k in FORBIDDEN_PUBLIC_KEYS if f'"{k}"' in pub_text]
    schema_keys = set()
    for ex in pub["examples"]:
        schema_keys.update(ex.keys())
        schema_keys.update(ex["fabric"].keys())
        for ev in ex["fabric"]["events"]:
            schema_keys.update(ev.keys())
    allowed_top = {"public_id", "fabric"}
    allowed_fab = {"format", "focus_id", "events"}
    allowed_ev = {"id", "preds", "sym"}
    checks["h8_public_schema_leak_scan_clean"] = bool(
        not leak_keys and salt not in pub_text and
        schema_keys.issubset(allowed_top | allowed_fab | allowed_ev))
    # commitment ordering
    phase = protocol.get("phase_order", [])
    truth_utc = truth_commit.get("created_utc", "")
    observer_entries = [p for p in protocol.get("processes", [])
                        if p.get("label") in
                        ("observer", "audit_permutation", "audit_public_id_relabel")]
    obs_start_min = min((p.get("start_utc", "") for p in observer_entries),
                        default="")
    obs_end_max = max((p.get("end_utc", "") for p in observer_entries),
                      default="")
    salt_utc = salt_reveal.get("revealed_utc", "")
    prerev_utc = prerev.get("persisted_utc", "")
    checks["h8_commitment_order_valid"] = bool(
        truth_utc and obs_start_min and truth_utc < obs_start_min and
        obs_end_max < salt_utc and salt_utc < prerev_utc)
    oa = protocol.get("observer_source_audit", {})
    checks["h8_observer_imports_ok"] = bool(
        oa.get("imports_ok") is True and oa.get("forbidden_strings_ok") is True)
    checks["h8_sandbox_files_exact"] = bool(
        iso.get("sandbox_files_before_exact") is True)
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    truth_commit = json.loads((run_dir / "commitment/truth_commitment.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    prerev = json.loads((run_dir / "commitment/prereveal_commitment.json").read_text())
    n_sources = len({tr["source_index"] for tr in truth["records"].values()})
    n_ex = len(truth["records"])

    cc = check_construction(truth)
    mm = metrics_from(truth, predictions)
    pm = protocol_checks(run_dir, protocol, truth_commit, salt_reveal, prerev)
    obs = mm["observers"]
    feq = mm["feature_equality"]

    checks = []

    def add(cid, ok, observed, rule):
        checks.append({"id": cid, "status": "pass" if ok else "fail",
                       "observed": observed, "rule": rule})

    add("h1_C_truth_true", cc["C_motif_focus"] == n_sources and
        mm["truth_rates"]["C"] == 1.0,
        {"motif_focus": cc["C_motif_focus"], "truth_rate_C": mm["truth_rates"]["C"]},
        f"C repair true {n_sources}/{n_sources}")
    add("h1_X_truth_false", mm["truth_rates"]["X"] == 0.0,
        mm["truth_rates"]["X"], "X repair false 100%")
    add("h1_C_motif_focus", cc["C_motif_focus"] == n_sources,
        cc["C_motif_focus"], f"{n_sources}/{n_sources}")
    add("h1_X_shadow_motif", cc["X_shadow_motif"] == n_sources,
        cc["X_shadow_motif"], f"X shadow motif {n_sources}/{n_sources}")
    add("h2_degree_vectors_equal", cc["degree_vectors_equal"] == n_sources,
        cc["degree_vectors_equal"], f"{n_sources}/{n_sources}")
    add("h2_symbol_edge_census_equal", cc["symbol_edge_census_equal"] == n_sources,
        cc["symbol_edge_census_equal"], f"{n_sources}/{n_sources}")
    add("h2_untyped_iso_tau", cc["untyped_iso_tau"] == n_sources,
        cc["untyped_iso_tau"], f"{n_sources}/{n_sources}")
    add("h2_p2_equal", cc["p2_equal"] == n_sources, cc["p2_equal"], f"{n_sources}/{n_sources}")
    add("h2_star_equal", cc["star_equal"] == n_sources, cc["star_equal"], f"{n_sources}/{n_sources}")
    add("h2_walks_equal_all_lengths", cc["walks_equal"] == n_sources,
        cc["walks_equal"], f"{n_sources}/{n_sources}")
    add("h2_ancestor_typed_subgraph_equal",
        cc["ancestor_typed_subgraph_equal"] == n_sources,
        cc["ancestor_typed_subgraph_equal"], f"{n_sources}/{n_sources}")
    add("h2_anchor_depths_equal", cc["anchor_depths_equal"] == n_sources,
        cc["anchor_depths_equal"], f"{n_sources}/{n_sources}")
    add("h2_wl_distinguishes", cc["wl_distinguishes"] == n_sources,
        {"wl_distinguishes": cc["wl_distinguishes"],
         "iters": cc["wl_first_iter_hist"]}, f"{n_sources}/{n_sources}")
    add("h2_symdiff_4_edges", cc["symdiff_4_edges"] == n_sources,
        cc["symdiff_4_edges"], f"{n_sources}/{n_sources}")
    add("h2_symdiff_fraction_band",
        0.01 <= cc["median_symdiff_fraction"] <= 0.08,
        cc["median_symdiff_fraction"], "median C/X symdiff fraction in [0.01,0.08]")
    add("h2_D_preserves_symbol_degree",
        cc["D_preserves_symbol_degree"] == n_sources,
        cc["D_preserves_symbol_degree"], f"{n_sources}/{n_sources}")
    add("h2_D_breaks_edge_census", cc["D_breaks_edge_census"] == n_sources,
        cc["D_breaks_edge_census"], f"{n_sources}/{n_sources}")
    add("h2_M_preserves_census", cc["M_preserves_census"] == n_sources,
        cc["M_preserves_census"], f"{n_sources}/{n_sources}")
    add("h2_M_preserves_motifs_walks", cc["M_preserves_motifs_walks"] == n_sources,
        cc["M_preserves_motifs_walks"], f"{n_sources}/{n_sources}")
    add("h2_truth_recomputed_matches", cc["truth_recomputed_matches"] == n_sources,
        cc["truth_recomputed_matches"], f"{n_sources}/{n_sources}")

    for o in ("untyped", "census1", "motif2", "flow"):
        m = obs[o]
        add(f"h3_{o}_blind",
            m["paired_same_C_X"] == n_sources and m["auc_C_X"] == 0.5
            and m["ba_C_X"] == 0.5,
            {"paired_same": m["paired_same_C_X"], "auc": m["auc_C_X"],
             "ba": m["ba_C_X"]}, f"paired same {n_sources}/{n_sources}, AUC 0.5, BA 0.5")
    for o in ("anchor", "ancprot"):
        m = obs[o]
        add(f"h4_{o}_blind",
            m["paired_same_C_X"] == n_sources and m["auc_C_X"] == 0.5
            and m["ba_C_X"] == 0.5,
            {"paired_same": m["paired_same_C_X"], "auc": m["auc_C_X"],
             "ba": m["ba_C_X"]}, f"paired same {n_sources}/{n_sources}, AUC 0.5, BA 0.5")

    tm = obs["turn"]
    add("h5_turn_auc_CX_ge_095", tm["auc_C_X"] >= 0.95, tm["auc_C_X"], ">= 0.95")
    add("h5_turn_ba_CX_ge_095", tm["ba_C_X"] >= 0.95, tm["ba_C_X"], ">= 0.95")
    add("h5_turn_three_way_ba_ge_075", tm["three_way_ba"] >= 0.75,
        tm["three_way_ba"], ">= 0.75")
    add("h5_turn_ba_C_D_ge_075", tm["ba_C_D"] >= 0.75, tm["ba_C_D"], ">= 0.75")
    add("h5_turn_agree_C_ge_095", tm["agree_C"] >= 0.95, tm["agree_C"], ">= 0.95")
    add("h5_turn_agree_X_ge_095", tm["agree_X"] >= 0.95, tm["agree_X"], ">= 0.95")

    add("h6_D_truth_rate_band", 0.20 <= mm["truth_rates"]["D"] <= 0.80,
        mm["truth_rates"]["D"], "[0.20,0.80]")
    add("h6_M_truth_rate_band", 0.20 <= mm["truth_rates"]["M"] <= 0.80,
        mm["truth_rates"]["M"], "[0.20,0.80]")
    add("h6_unrooted_features_identical_C_M",
        all(feq[o]["C_eq_M"] == n_sources
            for o in ("untyped", "census1", "motif2", "flow")),
        {o: feq[o]["C_eq_M"] for o in ("untyped", "census1", "motif2", "flow")},
        f"all {n_sources}/{n_sources} for U,C1,C2,F")
    add("h6_motif2_flow_same_pred_C_M",
        obs["motif2"]["paired_same_C_M"] == n_sources and
        obs["flow"]["paired_same_C_M"] == n_sources,
        {"motif2": obs["motif2"]["paired_same_C_M"],
         "flow": obs["flow"]["paired_same_C_M"]}, f"{n_sources}/{n_sources} each")
    add("h6_turn_agree_D_band", 0.50 <= tm["agree_D"] <= 0.90,
        tm["agree_D"], "[0.50,0.90]")
    add("h6_turn_agree_M_band", 0.55 <= tm["agree_M"] <= 0.95,
        tm["agree_M"], "[0.55,0.95]")

    add("h7_untyped_three_way_ba_le_045", obs["untyped"]["three_way_ba"] <= 0.45,
        obs["untyped"]["three_way_ba"], "<= 0.45")
    add("h7_census1_three_way_ba_le_070", obs["census1"]["three_way_ba"] <= 0.70,
        obs["census1"]["three_way_ba"], "<= 0.70")
    add("h7_motif2_three_way_ba_le_085", obs["motif2"]["three_way_ba"] <= 0.85,
        obs["motif2"]["three_way_ba"], "<= 0.85")
    add("h7_flow_three_way_ba_le_085", obs["flow"]["three_way_ba"] <= 0.85,
        obs["flow"]["three_way_ba"], "<= 0.85")
    add("h7_anchor_three_way_ba_le_075", obs["anchor"]["three_way_ba"] <= 0.75,
        obs["anchor"]["three_way_ba"], "<= 0.75")
    add("h7_ancprot_three_way_ba_le_075", obs["ancprot"]["three_way_ba"] <= 0.75,
        obs["ancprot"]["three_way_ba"], "<= 0.75")
    add("h7_turn_recall_C_ge_090", tm["recalls"]["C"] >= 0.90, tm["recalls"]["C"], ">= 0.90")
    add("h7_turn_recall_X_ge_090", tm["recalls"]["X"] >= 0.90, tm["recalls"]["X"], ">= 0.90")
    add("h7_turn_three_way_ba_ge_075", tm["three_way_ba"] >= 0.75,
        tm["three_way_ba"], ">= 0.75")

    for cid, ok in pm.items():
        add(cid, ok, ok, "protocol/audit check")

    add("s1_nonancestral_boundary",
        cc["ancestor_typed_subgraph_equal"] == n_sources and
        cc["walks_equal"] == n_sources and mm["truth_rates"]["C"] == 1.0 and
        mm["truth_rates"]["X"] == 0.0,
        {"anc_equal": cc["ancestor_typed_subgraph_equal"],
         "walks_equal": cc["walks_equal"]}, "ancestor subgraph + walks equal; truth flips")
    add("s2_turnover_recovery",
        tm["auc_C_X"] >= 0.95 and tm["agree_C"] >= 0.95 and tm["agree_X"] >= 0.95,
        {"auc": tm["auc_C_X"], "agree_C": tm["agree_C"], "agree_X": tm["agree_X"]},
        "turn AUC>=0.95 and truth agreement C,X>=0.95")
    add("s3_wl_recovery", cc["wl_distinguishes"] == n_sources,
        cc["wl_distinguishes"], f"{n_sources}/{n_sources}")
    add("s4a_turn_three_way_ba_band", 0.80 <= tm["three_way_ba"] <= 0.98,
        tm["three_way_ba"], "[0.80,0.98]")
    add("s4b_turn_agree_M_band", 0.55 <= tm["agree_M"] <= 0.95,
        tm["agree_M"], "[0.55,0.95]")
    add("s4c_anchor_blind_band",
        0.40 <= obs["anchor"]["ba_C_X"] <= 0.60 and
        0.40 <= obs["anchor"]["auc_C_X"] <= 0.60,
        {"ba": obs["anchor"]["ba_C_X"], "auc": obs["anchor"]["auc_C_X"]},
        "anchor BA and AUC in [0.40,0.60]")

    failed = [c["id"] for c in checks if c["status"] != "pass"]
    out = {
        "format": "w10h_evaluation_v1",
        "lane": "W10-H",
        "n_examples": n_ex,
        "n_sources": n_sources,
        "generated_utc": utc_now(),
        "construction_checks": dict(cc),
        "metrics": mm,
        "protocol_checks": pm,
        "n_checks": len(checks),
        "n_passed": len(checks) - len(failed),
        "failed_checks": failed,
        "prereg_all_checked_pass": len(failed) == 0,
        "checks": checks,
    }
    ev_dir = run_dir / "evaluation"
    ev_dir.mkdir(parents=True, exist_ok=True)
    path = ev_dir / "evaluation.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=1)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(json.dumps({"n_checks": len(checks), "n_passed": len(checks) - len(failed),
                      "failed_checks": failed,
                      "prereg_all_checked_pass": len(failed) == 0}, sort_keys=True))


if __name__ == "__main__":
    main()
