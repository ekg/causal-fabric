"""W11-G evaluator: scores frozen predictions against sealed truth and checks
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
from datetime import datetime, timezone
from pathlib import Path

S = 6
CLASSES = ("C", "X", "S", "M")
PRIMARY = ("C", "X", "S")
OBSERVERS = ("untyped", "census1", "motif2", "flow", "ancprot", "prov")
KIND_MAP = {"untyped": "U", "census1": "C1", "motif2": "C2",
            "flow": "F", "ancprot": "P_anc", "prov": "P_prov"}
TOKEN_DOMAIN = "W11G_PUBLIC_TOKEN_v1"
ALLOWED_PUBLIC_KEYS = {"format", "examples", "public_id", "world",
                       "focus_id", "events", "id", "preds", "sym"}
FORBIDDEN_PUBLIC_KEYS = {
    "class", "family", "kind", "pair", "pair_id", "seed", "source",
    "twin", "null", "split", "truth", "private", "generator", "evaluator",
    "rule", "construction", "pi", "permutation", "template", "repair",
    "maintenance", "tail", "background", "shadow",
}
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


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Public-graph utilities (independent of observer.py)
# ---------------------------------------------------------------------------

def parse_world(world):
    events = world["events"]
    n = len(events)
    id2i = {e["id"]: i for i, e in enumerate(events)}
    sym = [int(e["sym"]) for e in events]
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for j, e in enumerate(events):
        ps = [id2i[p] for p in e["preds"]]
        preds[j] = ps
        for p in ps:
            succ[p].append(j)
    for v in range(n):
        preds[v].sort()
        succ[v].sort()
    focus = id2i[world["focus_id"]]
    return n, sym, preds, succ, focus


def topo_order(n, preds, succ):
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
    if len(order) != n:
        raise ValueError("not acyclic")
    return order


def ancestor_sets(n, preds, order):
    anc = [set() for _ in range(n)]
    succ = [[] for _ in range(n)]
    for v in range(n):
        for p in preds[v]:
            succ[p].append(v)
    for u in order:
        for v in succ[u]:
            anc[v] |= anc[u] | {u}
    return anc


def edge_census(n, sym, succ):
    c = [0] * (S * S)
    for u in range(n):
        for v in succ[u]:
            c[sym[u] * S + sym[v]] += 1
    return c


def p2_census(n, sym, succ):
    out = [0] * (S ** 3)
    for u in range(n):
        for v in succ[u]:
            for w in succ[v]:
                out[sym[u] * S * S + sym[v] * S + sym[w]] += 1
    return out


def star_census(n, sym, preds, succ):
    out = [0] * (S ** 3)
    for v in range(n):
        ins = sorted({sym[p] for p in preds[v]})
        outs = sorted({sym[c] for c in succ[v]})
        for a in ins:
            for c in outs:
                out[a * S * S + sym[v] * S + c] += 1
    return out


def walk_census_all(n, sym, preds, succ, order):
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


def wl_distinguishes(w_a, w_b, max_iter=10):
    na, sa, pa, ca, _ = parse_world(w_a)
    nb, sb, pb, cb, _ = parse_world(w_b)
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
    for _ in range(max_iter):
        sig = [(col[v], tuple(sorted(col[p] for p in preds[v])),
                tuple(sorted(col[c] for c in succ[v]))) for v in range(n)]
        table = {}
        newc = []
        for v in range(n):
            if sig[v] not in table:
                table[sig[v]] = len(table)
            newc.append(table[sig[v]])
        if newc == col:
            break
        col = newc
    ha = tuple(sorted(collections.Counter(col[:na]).items()))
    hb = tuple(sorted(collections.Counter(col[na:]).items()))
    return ha != hb


def truth_predicate(world):
    n, sym, preds, succ, focus = parse_world(world)
    order = topo_order(n, preds, succ)
    anc = ancestor_sets(n, preds, order)
    for r in anc[focus] | {focus}:
        if sym[r] != 2 or len(preds[r]) != 2:
            continue
        d, t = preds[r]
        if sym[d] == 4 and sym[t] == 3:
            d, t = t, d
        if sym[d] != 3 or sym[t] != 4:
            continue
        if any(sym[a] == 2 for a in (anc[d] & anc[t])):
            return True
    return False


def degree_vector(n, preds, succ):
    return sorted((len(preds[i]), len(succ[i])) for i in range(n))


def ratio(x, n):
    return round(x / n, 6) if n else 0.0


def paired_auc(sc, sx):
    wins = 0.0
    for a, b in zip(sc, sx):
        if a > b:
            wins += 1.0
        elif a == b:
            wins += 0.5
    return wins / len(sc) if sc else 0.0


def sample_of(public, truth):
    out = {}
    records = truth["records"]
    for ex in public["examples"]:
        pid = ex["public_id"]
        tr = records[pid]
        key = (tr["source_index"], tr["class"])
        out[key] = {"public_id": pid, "world": ex["world"], "truth": tr}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    truth_commit = json.loads(
        (run_dir / "commitment/truth_commitment.json").read_text())
    salt_reveal = json.loads(
        (run_dir / "commitment/salt_reveal.json").read_text())
    prerev = json.loads(
        (run_dir / "commitment/prereveal_commitment.json").read_text())
    if truth.get("split") != "eval" and truth.get("split") != "dev":
        raise SystemExit("bad split")

    records = truth["records"]
    n_ex = len(public["examples"])
    n_src = truth["n_sources"]
    pred_by_id = {r["public_id"]: r for r in predictions["predictions"]}
    if set(pred_by_id) != set(records):
        raise SystemExit("public_id mismatch predictions/truth")
    sample = sample_of(public, truth)
    classes_present = {c: 0 for c in CLASSES}
    for (src, cls), item in sample.items():
        classes_present[cls] += 1

    # ---------------- construction and truth checks ----------------
    truth_recomputed_ok = 0
    truth_rate = {c: [0, 0] for c in CLASSES}
    deg_eq = sym_eq = edge_eq = p2_eq = star_eq = walk_eq = 0
    cm_edge_eq = cm_p2_eq = cm_star_eq = cm_walk_eq = 0
    s_sym_deg_ok = s_edge_broken = 0
    wl_cx = wl_cm = 0
    cx_features_eq = {k: 0 for k in ("C1", "C2", "F")}
    cm_features_eq = {k: 0 for k in ("C1", "C2", "F")}
    s_pres = {k: 0 for k in ("C1", "C2", "F")}
    cx_walk_max_len = 0

    for src in range(n_src):
        cw = sample[(src, "C")]["world"]
        xw = sample[(src, "X")]["world"]
        mw = sample[(src, "M")]["world"]
        sw = sample[(src, "S")]["world"]
        for cls, w in (("C", cw), ("X", xw), ("M", mw), ("S", sw)):
            rec = sample[(src, cls)]["truth"]
            tr = truth_predicate(w)
            if tr == bool(rec["truth"]):
                truth_recomputed_ok += 1
            truth_rate[cls][0] += int(tr)
            truth_rate[cls][1] += 1
        pc = parse_world(cw)
        px = parse_world(xw)
        pm = parse_world(mw)
        ps = parse_world(sw)
        nc, sc, prc, suc_c, _ = pc
        nx, sx, prx, suc_x, _ = px
        nm, sm, prm, suc_m, _ = pm
        ns, ss, prs, suc_s, _ = ps
        oc = topo_order(nc, prc, suc_c)
        ox = topo_order(nx, prx, suc_x)
        om = topo_order(nm, prm, suc_m)
        os_ = topo_order(ns, prs, suc_s)
        if degree_vector(nc, prc, suc_c) == degree_vector(nx, prx, suc_x):
            deg_eq += 1
        if sorted(sc) == sorted(sx):
            sym_eq += 1
        if edge_census(nc, sc, suc_c) == edge_census(nx, sx, suc_x):
            edge_eq += 1
        if p2_census(nc, sc, suc_c) == p2_census(nx, sx, suc_x):
            p2_eq += 1
        if star_census(nc, sc, prc, suc_c) == star_census(nx, sx, prx, suc_x):
            star_eq += 1
        wc = walk_census_all(nc, sc, prc, suc_c, oc)
        wx = walk_census_all(nx, sx, prx, suc_x, ox)
        if wc == wx:
            walk_eq += 1
        cx_walk_max_len = max(cx_walk_max_len, max(wc.keys()) if wc else 0)
        if degree_vector(nc, prc, suc_c) == degree_vector(nm, prm, suc_m) and \
                sorted(sc) == sorted(sm) and \
                edge_census(nc, sc, suc_c) == edge_census(nm, sm, suc_m):
            cm_edge_eq += 1
        if p2_census(nc, sc, suc_c) == p2_census(nm, sm, suc_m):
            cm_p2_eq += 1
        if star_census(nc, sc, prc, suc_c) == star_census(nm, sm, prm, suc_m):
            cm_star_eq += 1
        if walk_census_all(nm, sm, prm, suc_m, om) == wc:
            cm_walk_eq += 1
        if degree_vector(nc, prc, suc_c) == degree_vector(ns, prs, suc_s) and \
                sorted(sc) == sorted(ss):
            s_sym_deg_ok += 1
        if edge_census(ns, ss, suc_s) != edge_census(nc, sc, suc_c):
            s_edge_broken += 1
        if wl_distinguishes(cw, xw):
            wl_cx += 1
        if wl_distinguishes(cw, mw):
            wl_cm += 1
        pid_c = sample[(src, "C")]["public_id"]
        pid_x = sample[(src, "X")]["public_id"]
        pid_m = sample[(src, "M")]["public_id"]
        pid_s = sample[(src, "S")]["public_id"]
        fc = pred_by_id[pid_c]["features"]
        fx = pred_by_id[pid_x]["features"]
        fm = pred_by_id[pid_m]["features"]
        fs = pred_by_id[pid_s]["features"]
        for k in ("C1", "C2", "F"):
            if fc[k] == fx[k]:
                cx_features_eq[k] += 1
            if fc[k] == fm[k]:
                cm_features_eq[k] += 1
            if fc[k] == fs[k]:
                s_pres[k] += 1

    truth_rate_frac = {c: ratio(v[0], v[1]) for c, v in truth_rate.items()}

    # ---------------- observer metrics ----------------
    metrics = {}
    for obs in OBSERVERS:
        m = {}
        by = {}
        for c in CLASSES:
            ids = [sample[(src, c)]["public_id"] for src in range(n_src)]
            recs = [pred_by_id[p] for p in ids]
            trs = [bool(sample[(src, c)]["truth"]["truth"]) for src in range(n_src)]
            preds = [r["pred_" + obs] for r in recs]
            scores = [r["score_" + obs] for r in recs]
            by[c] = (preds, scores, trs)
            m["recall_" + c] = ratio(sum(1 for p in preds if p == c), n_src)
            m["truth_agree_" + c] = ratio(
                sum(1 for p, t in zip(preds, trs) if (p == "C") == t), n_src)
        m["three_way_ba"] = round(
            (m["recall_C"] + m["recall_X"] + m["recall_S"]) / 3.0, 6)
        m["paired_same_CX"] = sum(
            1 for a, b in zip(by["C"][0], by["X"][0]) if a == b)
        m["paired_same_CM"] = sum(
            1 for a, b in zip(by["C"][0], by["M"][0]) if a == b)
        m["paired_auc_CX"] = round(paired_auc(by["C"][1], by["X"][1]), 6)
        m["cx_ba"] = round(0.5 * (
            sum(1 for p in by["C"][0] if p == "C") / n_src +
            sum(1 for p in by["X"][0] if p == "X") / n_src), 6)
        metrics[obs] = m

    # ---------------- pre-registered checks ----------------
    checks = {}
    checks["h1_C_truth_true"] = truth_rate["C"][0] == n_src
    checks["h1_X_truth_false"] = truth_rate["X"][0] == 0
    checks["h1_recomputed_truth_matches"] = truth_recomputed_ok == n_ex
    checks["h1_S_truth_rate_band"] = (
        BANDS["S_truth_rate"][0] <= truth_rate_frac["S"] <= BANDS["S_truth_rate"][1])
    checks["h1_M_truth_rate_band"] = (
        BANDS["M_truth_rate"][0] <= truth_rate_frac["M"] <= BANDS["M_truth_rate"][1])

    checks["h2_CX_degree_equal"] = deg_eq == n_src
    checks["h2_CX_symbol_equal"] = sym_eq == n_src
    checks["h2_CX_edge_type_equal"] = edge_eq == n_src
    checks["h2_CX_c1_features_equal"] = cx_features_eq["C1"] == n_src
    checks["h2_CX_c2_features_equal"] = cx_features_eq["C2"] == n_src
    checks["h2_CX_flow_features_equal"] = cx_features_eq["F"] == n_src
    checks["h2_CX_p2_equal"] = p2_eq == n_src
    checks["h2_CX_star_equal"] = star_eq == n_src
    checks["h2_CX_all_walk_equal"] = walk_eq == n_src
    checks["h2_CX_1wl_blind"] = wl_cx == 0
    checks["h2_CM_degree_symbol_edge_equal"] = cm_edge_eq == n_src
    checks["h2_CM_c1_c2_flow_equal"] = all(
        cm_features_eq[k] == n_src for k in ("C1", "C2", "F"))
    checks["h2_CM_p2_star_walk_equal"] = (
        cm_p2_eq == n_src and cm_star_eq == n_src and cm_walk_eq == n_src)
    checks["h2_CM_1wl_blind"] = wl_cm == 0
    checks["h2_S_symbol_degree_preserved"] = s_sym_deg_ok == n_src
    checks["h2_S_edge_type_broken"] = s_edge_broken == n_src

    for obs in ("census1", "motif2", "flow"):
        m = metrics[obs]
        checks["h3_%s_cx_exact_blind" % obs] = (
            m["paired_same_CX"] == n_src
            and abs(m["cx_ba"] - 0.5) <= 0.05
            and m["paired_auc_CX"] == 0.5)

    p = metrics["prov"]
    a = metrics["ancprot"]
    checks["h4_prov_cx_auc_ge_095"] = p["paired_auc_CX"] >= 0.95
    checks["h4_prov_cx_ba_ge_095"] = p["cx_ba"] >= 0.95
    checks["h4_prov_truth_agree_C_ge_095"] = p["truth_agree_C"] >= 0.95
    checks["h4_prov_truth_agree_X_ge_095"] = p["truth_agree_X"] >= 0.95
    checks["h4_prov_truth_agree_M_ge_095"] = p["truth_agree_M"] >= 0.95
    checks["h4_ancprot_cx_auc_ge_095"] = a["paired_auc_CX"] >= 0.95
    checks["h4_ancprot_truth_agree_C_ge_095"] = a["truth_agree_C"] >= 0.95
    checks["h4_ancprot_truth_agree_X_ge_095"] = a["truth_agree_X"] >= 0.95

    checks["h5_lower_typed_observers_3way_ba_le_080"] = all(
        metrics[o]["three_way_ba"] <= 0.80 for o in ("census1", "motif2", "flow"))
    checks["h5_untyped_3way_ba_le_060"] = metrics["untyped"]["three_way_ba"] <= 0.60
    checks["h5_prov_3way_ba_band"] = (
        BANDS["prov_three_way_ba"][0] <= p["three_way_ba"] <= BANDS["prov_three_way_ba"][1])
    checks["h5_ancprot_3way_ba_band"] = (
        BANDS["ancprot_three_way_ba"][0] <= a["three_way_ba"] <= BANDS["ancprot_three_way_ba"][1])
    checks["h5_prov_truth_agree_S_band"] = (
        BANDS["prov_truth_agree_S"][0] <= p["truth_agree_S"] <= BANDS["prov_truth_agree_S"][1])
    checks["h5_prov_truth_agree_M_band"] = (
        BANDS["prov_truth_agree_M"][0] <= p["truth_agree_M"] <= BANDS["prov_truth_agree_M"][1])
    checks["h5_untyped_auc_CX_band"] = (
        BANDS["untyped_auc_CX"][0] <= metrics["untyped"]["paired_auc_CX"]
        <= BANDS["untyped_auc_CX"][1])

    # protocol checks (from orchestrator protocol log / commitments)
    iso = protocol.get("isolation_assertions", {})
    frozen = protocol.get("frozen_hash_check", {})
    verifier_sha_prereg = protocol.get("verifier_sha256_at_eval_time_expected")
    checks["h6_frozen_hash_check_ok"] = frozen.get("ok") is True
    checks["h6_verifier_hash_committed"] = (
        truth_commit.get("verifier_sha256") == prerev.get("verifier_sha256")
        and truth_commit.get("verifier_sha256") == protocol.get("verifier_sha256_at_eval_time"))
    checks["h6_restricted_probes_blocked"] = (
        iso.get("orchestrator_restricted_probe_blocked") is True
        and iso.get("observer_process_restricted_probe_blocked") is True
        and iso.get("audit_permutation_probe") == "PermissionError"
        and iso.get("audit_public_id_relabel_probe") == "PermissionError")
    checks["h6_permutation_identical"] = (
        str(iso.get("permutation_identical")) == f"{n_ex}/{n_ex}")
    checks["h6_relabel_identical"] = (
        str(iso.get("relabel_identical")) == f"{n_ex}/{n_ex}")
    phase = protocol.get("phase_order", [])
    times = {}
    for x in phase:
        for k in ("created_utc", "revealed_utc", "persisted_utc", "end_utc"):
            if k in x:
                times[x["phase"] + ":" + k] = x[k]
    checks["h6_commitment_order"] = (
        truth_commit.get("created_utc", "") <= salt_reveal.get("observer_end_max_utc", "")
        and salt_reveal.get("revealed_utc", "") >= salt_reveal.get("observer_end_max_utc", "")
        and prerev.get("persisted_utc", "") >= salt_reveal.get("revealed_utc", ""))
    public_text = (run_dir / "public/public_fabrics.json").read_text()
    schema_keys = set()
    for ex in public["examples"]:
        schema_keys.update(ex.keys())
        schema_keys.update(ex["world"].keys())
        for ev in ex["world"]["events"]:
            schema_keys.update(ev.keys())
    forbidden_found = [k for k in FORBIDDEN_PUBLIC_KEYS if f'"{k}"' in public_text]
    checks["h6_public_schema_clean"] = (
        schema_keys <= ALLOWED_PUBLIC_KEYS and not forbidden_found)
    checks["h6_observer_imports_ok"] = (
        protocol.get("observer_source_audit", {}).get("imports_ok") is True)
    checks["h6_observer_forbidden_strings_ok"] = (
        protocol.get("observer_source_audit", {}).get("forbidden_strings_ok") is True)

    # surprising pre-registered predictions
    checks["s1_typed_flood_blind_but_truth_flips"] = (
        deg_eq == sym_eq == edge_eq == p2_eq == star_eq == walk_eq == n_src
        and cx_features_eq["C1"] == n_src and cx_features_eq["C2"] == n_src
        and cx_features_eq["F"] == n_src
        and truth_rate["C"][0] == n_src and truth_rate["X"][0] == 0)
    checks["s2_1wl_fails_to_distinguish_both"] = (wl_cx == 0 and wl_cm == 0)
    checks["s3_prov_and_ancprot_recover"] = (
        p["paired_auc_CX"] >= 0.95 and a["paired_auc_CX"] >= 0.95
        and p["truth_agree_C"] >= 0.95 and p["truth_agree_X"] >= 0.95
        and a["truth_agree_C"] >= 0.95 and a["truth_agree_X"] >= 0.95)
    checks["s4a_prov_3way_ba_band"] = checks["h5_prov_3way_ba_band"]
    checks["s4b_prov_truth_M_band"] = checks["h5_prov_truth_agree_M_band"]
    checks["s4c_untyped_auc_CX_band"] = checks["h5_untyped_auc_CX_band"]
    checks["s4d_prov_truth_S_band"] = checks["h5_prov_truth_agree_S_band"]

    status = {k: ("pass" if v else "fail") for k, v in checks.items()}
    failures = sorted(k for k, v in status.items() if v != "pass")
    out = {
        "format": "w11g_evaluation_v1",
        "lane": "W11-G",
        "split": truth.get("split"),
        "generated_utc": utc_now(),
        "n_examples": n_ex,
        "n_sources": n_src,
        "effective_sample_note": (
            f"{n_ex} public worlds deterministically derived from {n_src} seeded "
            "sources (4 classes per source); not i.i.d. trials; independent "
            "units are the sources; Wilson/interval diagnostics are illustrative."),
        "class_counts": classes_present,
        "truth_rates": truth_rate_frac,
        "truth_recomputed_matches": f"{truth_recomputed_ok}/{n_ex}",
        "construction": {
            "CX_degree_equal": f"{deg_eq}/{n_src}",
            "CX_symbol_equal": f"{sym_eq}/{n_src}",
            "CX_edge_type_equal": f"{edge_eq}/{n_src}",
            "CX_p2_equal": f"{p2_eq}/{n_src}",
            "CX_star_equal": f"{star_eq}/{n_src}",
            "CX_all_walk_equal": f"{walk_eq}/{n_src}",
            "CX_walk_max_len_observed": cx_walk_max_len,
            "CX_feature_equal": {k: f"{v}/{n_src}" for k, v in cx_features_eq.items()},
            "CM_degree_symbol_edge_equal": f"{cm_edge_eq}/{n_src}",
            "CM_c1_c2_flow_equal": {k: f"{v}/{n_src}" for k, v in cm_features_eq.items()},
            "CM_p2_equal": f"{cm_p2_eq}/{n_src}",
            "CM_star_equal": f"{cm_star_eq}/{n_src}",
            "CM_all_walk_equal": f"{cm_walk_eq}/{n_src}",
            "S_symbol_degree_preserved": f"{s_sym_deg_ok}/{n_src}",
            "S_edge_type_broken": f"{s_edge_broken}/{n_src}",
            "1WL_distinguishes_CX": f"{wl_cx}/{n_src}",
            "1WL_distinguishes_CM": f"{wl_cm}/{n_src}",
        },
        "observer_metrics": metrics,
        "bands": BANDS,
        "checks": status,
        "n_checks": len(status),
        "n_failures": len(failures),
        "failures": failures,
        "prereg_all_checked_pass": len(failures) == 0,
        "verifier_sha256_at_eval_time": protocol.get("verifier_sha256_at_eval_time"),
        "preregistration_sha256": protocol.get("preregistration", {}).get("sha256"),
    }
    with open(run_dir / "evaluation/evaluation.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=2)
        fh.write("\n")
    print(json.dumps({"n_checks": len(status), "failures": failures,
                      "ok": not failures}, sort_keys=True))


if __name__ == "__main__":
    main()
