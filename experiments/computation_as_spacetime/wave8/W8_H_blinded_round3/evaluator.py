"""W8-H evaluator subprocess: verify commitments, score frozen observers.

Separate process.  Reads private truth only after the orchestrator persisted
the pre-reveal commitment.  Verifies SHA-256 commitments and timestamp
ordering before scoring; exits nonzero on any commitment/hash/order mismatch.
Recomputes the exact construction checks (census equality, explicit untyped
isomorphism, typed invariant difference) directly from the public fabrics and
the private event labels, scores the four frozen observers, and evaluates all
pre-registered hypothesis bands, preserving honest misses unchanged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES3 = ("P", "R", "S")
ALL_CLASSES = ("P", "R", "S", "I")
OBSERVERS = ("untyped", "census1", "motif2", "typed")
LEVELS = 8
SYMBOLS = 4
T_GEN = 7


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_ts(text: str) -> datetime:
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def median(vals):
    return statistics.median(vals) if vals else None


def mean(vals):
    return sum(vals) / len(vals) if vals else None


# ---------------------------------------------------------------------------
# Independent public-fabric analysis
# ---------------------------------------------------------------------------

def analyze_public(fabric):
    events = fabric["events"]
    n = len(events)
    id_to_idx = {e["id"]: i for i, e in enumerate(events)}
    if len(id_to_idx) != n:
        raise ValueError("duplicate event id")
    sym = [int(e["sym"]) for e in events]
    preds = [[] for _ in range(n)]
    succ = [[] for _ in range(n)]
    for j, e in enumerate(events):
        for p in e["preds"]:
            if p not in id_to_idx:
                raise ValueError("unknown predecessor")
            i = id_to_idx[p]
            if i == j:
                raise ValueError("self loop")
            if i in preds[j]:
                raise ValueError("duplicate predecessor")
            preds[j].append(i)
    for j in range(n):
        for i in preds[j]:
            succ[i].append(j)
    # Kahn levels
    indeg = [len(preds[i]) for i in range(n)]
    avail = [i for i in range(n) if indeg[i] == 0]
    level = [0] * n
    order = 0
    while avail:
        avail.sort()
        u = avail.pop(0)
        order += 1
        for v in succ[u]:
            if level[v] < level[u] + 1:
                level[v] = level[u] + 1
            indeg[v] -= 1
            if indeg[v] == 0:
                avail.append(v)
    if order != n:
        raise ValueError("cyclic fabric")
    e_star = id_to_idx[fabric["intervention_id"]]

    def reach_adj(adj, start):
        seen = {start}
        st = [start]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        return seen - {start}

    anc_e = reach_adj(preds, e_star)
    desc_e = reach_adj(succ, e_star)
    a2 = sum(1 for v in anc_e if sym[v] == 2)
    d2 = sum(1 for v in desc_e if sym[v] == 2)
    p2_232 = 0
    for u in range(n):
        if sym[u] == 2:
            for v in succ[u]:
                if sym[v] == 3:
                    for w in succ[v]:
                        if sym[w] == 2:
                            p2_232 += 1
    # global typed 2-to-2 comparable ordered pairs
    typed_2to2 = 0
    for u in range(n):
        if sym[u] == 2:
            for v in reach_adj(succ, u):
                if sym[v] == 2:
                    typed_2to2 += 1
    sym_hist = [sum(1 for v in range(n) if sym[v] == s) for s in range(SYMBOLS)]
    level_sym = [sum(1 for v in range(n)
                     if sym[v] == s and level[v] == L)
                 for s in range(SYMBOLS) for L in range(LEVELS)]
    level_hist = [sum(1 for v in range(n) if level[v] == L)
                  for L in range(LEVELS)]
    edge_type = [0] * (SYMBOLS * SYMBOLS)
    edges = set()
    for j in range(n):
        for i in preds[j]:
            edges.add((i, j))
            edge_type[sym[i] * SYMBOLS + sym[j]] += 1
    indeg_v = [len(preds[i]) for i in range(n)]
    outdeg_v = [len(succ[i]) for i in range(n)]
    pre2 = sum(1 for v in range(n)
               if sym[v] == 2 and level[v] < level[e_star])
    post2 = sum(1 for v in range(n)
                if sym[v] == 2 and level[v] > level[e_star])
    return {
        "n": n, "m": len(edges), "sym": sym, "edges": edges,
        "id_to_idx": id_to_idx, "idx_to_id": [e["id"] for e in events],
        "level": level, "e_star": e_star, "e_level": level[e_star],
        "sym_hist": sym_hist, "level_sym": level_sym,
        "level_hist": level_hist, "edge_type": edge_type,
        "indeg_v": indeg_v, "outdeg_v": outdeg_v,
        "a2": a2, "d2": d2, "continuity": bool(a2 > 0 and d2 > 0),
        "p2_232": p2_232, "typed_2to2": typed_2to2,
        "pre2": pre2, "post2": post2,
    }


def labeled_edge_set(analysis, labels):
    """Map edges to (label_u, label_v) pairs for cross-presentation checks."""
    labels_by_idx = [None] * analysis["n"]
    for idx, pub_id in enumerate(analysis["idx_to_id"]):
        lab = labels[pub_id]
        labels_by_idx[idx] = (lab[0], lab[1])
    out = set()
    for i, j in analysis["edges"]:
        out.add((labels_by_idx[i], labels_by_idx[j]))
    return out


def labels_to_idx(analysis, labels):
    """Map (lane, level) -> internal idx for the given example."""
    out = {}
    for idx, pub_id in enumerate(analysis["idx_to_id"]):
        lab = labels[pub_id]
        out[(lab[0], lab[1])] = idx
    return out


# ---------------------------------------------------------------------------
# Commitment verification
# ---------------------------------------------------------------------------

def check_commitments(run_dir: Path, evaluator_start: str, protocol: dict):
    failures = []
    truth_comm = json.loads((run_dir / "commitment/truth_commitment.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    prerev = json.loads((run_dir / "commitment/prereveal_commitment.json").read_text())
    public_path = run_dir / "public/public_fabrics.json"
    truth_path = run_dir / "private/truth_private.json"
    pred_path = run_dir / "predictions.json"
    hashes = {
        "public_sha256": sha256_file(public_path),
        "truth_sha256": sha256_file(truth_path),
        "predictions_sha256": sha256_file(pred_path),
        "prereg_sha256": sha256_file(HERE / "PREREGISTRATION.md"),
        "calibration_sha256": sha256_file(HERE / "frozen_calibration.json"),
        "generator_sha256": sha256_file(HERE / "generator.py"),
        "observer_sha256": sha256_file(HERE / "observer.py"),
        "salt_reveal_sha256": sha256_file(run_dir / "commitment/salt_reveal.json"),
    }
    salt_hex = salt_reveal.get("salt_hex", "")
    try:
        salt_hash = hashlib.sha256(bytes.fromhex(salt_hex)).hexdigest()
    except ValueError:
        salt_hash = None
    equalities = {
        "public_hash_truth_commit": hashes["public_sha256"] == truth_comm.get("public_sha256"),
        "public_hash_prerev": hashes["public_sha256"] == prerev.get("public_sha256"),
        "truth_hash_truth_commit": hashes["truth_sha256"] == truth_comm.get("truth_sha256"),
        "truth_hash_prerev": hashes["truth_sha256"] == prerev.get("truth_sha256"),
        "predictions_hash_prerev": hashes["predictions_sha256"] == prerev.get("predictions_sha256"),
        "salt_reveal_hash_prerev": hashes["salt_reveal_sha256"] == prerev.get("salt_reveal_sha256"),
        "salt_hash_matches_commit": salt_hash == truth_comm.get("salt_commitment_sha256"),
        "salt_hash_matches_reveal": salt_hash == salt_reveal.get("salt_sha256"),
        "salt_hash_matches_prerev": salt_hash == prerev.get("salt_sha256"),
        "prereg_hash_prerev": hashes["prereg_sha256"] == prerev.get("prereg_sha256"),
        "prereg_hash_truth_commit": hashes["prereg_sha256"] == truth_comm.get("prereg_sha256"),
        "calibration_hash_prerev": hashes["calibration_sha256"] == prerev.get("calibration_sha256"),
        "calibration_hash_truth_commit": hashes["calibration_sha256"] == truth_comm.get("calibration_sha256"),
        "generator_hash_truth_commit": hashes["generator_sha256"] == truth_comm.get("generator_sha256"),
        "observer_hash_protocol": hashes["observer_sha256"] ==
            protocol.get("observer_source_audit", {}).get("source_sha256"),
    }
    for k, v in equalities.items():
        if not v:
            failures.append("hash equality failed: " + k)
    # timestamp ordering from protocol log process entries
    obs_entries = [p for p in protocol.get("processes", [])
                   if p.get("label") in ("observer", "audit_permutation",
                                         "audit_public_id_relabel")]
    try:
        t_truth = parse_ts(truth_comm["created_utc"])
        t_salt = parse_ts(salt_reveal["revealed_utc"])
        t_pre = parse_ts(prerev["persisted_utc"])
        t_eval = parse_ts(evaluator_start)
        obs_starts = [parse_ts(p["start_utc"]) for p in obs_entries]
        obs_ends = [parse_ts(p["end_utc"]) for p in obs_entries]
        ordering = {
            "n_observer_processes": len(obs_entries),
            "truth_before_first_observer": bool(obs_starts) and t_truth < min(obs_starts),
            "all_observers_before_salt_reveal": bool(obs_ends) and max(obs_ends) <= t_salt,
            "salt_reveal_before_prerev": t_salt <= t_pre,
            "prerev_before_evaluator_start": t_pre < t_eval,
        }
    except Exception as exc:
        ordering = {"error": repr(exc)}
    for k, v in ordering.items():
        if k.startswith(("truth_before", "all_observers", "salt_reveal_before",
                         "prerev_before")) and not v:
            failures.append("timestamp ordering failed: " + k)
    return {
        "ok": not failures,
        "failures": failures,
        "hashes": hashes,
        "salt_hash": salt_hash,
        "equalities": equalities,
        "ordering": ordering,
        "prereg_sha256": hashes["prereg_sha256"],
        "calibration_sha256": hashes["calibration_sha256"],
    }, truth_comm, salt_reveal, prerev


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def observer_metrics(records, obs_name):
    """records: list of dicts with class, pred, score, continuity."""
    preds = [r["pred_" + obs_name] for r in records]
    labels = [r["class"] for r in records]
    # 3-way on P/R/S
    idx_primary = [i for i, r in enumerate(records) if r["class"] in CLASSES3]
    recalls = {}
    for c in CLASSES3:
        idxs = [i for i in idx_primary if labels[i] == c]
        recalls[c] = (sum(1 for i in idxs if preds[i] == c) / len(idxs)) if idxs else None
    recalls = {k: round(v, 6) for k, v in recalls.items()}
    ba3 = round(sum(recalls.values()) / 3.0, 6)
    acc3 = round(sum(1 for i in idx_primary if preds[i] == labels[i]) / len(idx_primary), 6)
    confusion = {a: {b: 0 for b in CLASSES3} for a in CLASSES3}
    for i in idx_primary:
        confusion[labels[i]][preds[i]] += 1

    def two_class_ba(other):
        idx_p = [i for i, r in enumerate(records) if r["class"] == "P"]
        idx_o = [i for i, r in enumerate(records) if r["class"] == other]
        acc_p = sum(1 for i in idx_p if preds[i] == "P") / len(idx_p)
        acc_o = sum(1 for i in idx_o if preds[i] != "P") / len(idx_o)
        return round((acc_p + acc_o) / 2.0, 6)

    # paired metrics
    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i

    def paired_same(other):
        tot = 0
        same = 0
        for pair, got in by_pair.items():
            if "P" in got and other in got:
                tot += 1
                same += 1 if preds[got["P"]] == preds[got[other]] else 0
        return {"same": same, "n": tot, "rate": round(same / tot, 6) if tot else None}

    def paired_auc(other):
        wins = 0.0
        tot = 0
        for pair, got in by_pair.items():
            if "P" in got and other in got:
                sP = records[got["P"]]["score_" + obs_name]
                sO = records[got[other]]["score_" + obs_name]
                wins += 1.0 if sP > sO else (0.5 if sP == sO else 0.0)
                tot += 1
        return round(wins / tot, 6) if tot else None

    # truth agreement on I and P (predict P <=> continuity true)
    truth_agree = {}
    for cls in ("P", "R", "I"):
        idxs = [i for i, r in enumerate(records) if r["class"] == cls]
        agree = sum(1 for i in idxs
                    if (preds[i] == "P") == records[i]["continuity"])
        truth_agree[cls] = {"agree": agree, "n": len(idxs),
                            "rate": round(agree / len(idxs), 6)}
    return {
        "three_way_ba": ba3,
        "three_way_accuracy": acc3,
        "three_way_recalls": recalls,
        "confusion": confusion,
        "two_class_ba": {o: two_class_ba(o) for o in ("R", "S", "I")},
        "paired_same_prediction": {o: paired_same(o) for o in ("R", "S", "I")},
        "paired_auc": {o: paired_auc(o) for o in ("R", "S", "I")},
        "truth_agreement": truth_agree,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    started = utc_now()
    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    obs_self = json.loads((run_dir / "observer_self_report.json").read_text())
    commitment_verification, truth_comm, salt_reveal, prerev = check_commitments(
        run_dir, started, protocol)
    if not commitment_verification["ok"]:
        out = {"format": "w8h_evaluation_v1", "evaluated_utc": started,
               "commitment_verification": commitment_verification,
               "prereg_all_checked_pass": False,
               "error": "commitment verification failed"}
        (run_dir / "evaluation").mkdir(parents=True, exist_ok=True)
        (run_dir / "evaluation/evaluation.json").write_text(
            json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit("commitment verification failed: "
                         + "; ".join(commitment_verification["failures"]))

    # ----- align public analyses, truth and predictions -----
    truth_records = truth["records"]
    pub_by_id = {ex["public_id"]: ex["fabric"] for ex in public["examples"]}
    pred_by_id = {r["public_id"]: r for r in predictions["predictions"]}
    if set(pub_by_id) != set(truth_records) or set(pub_by_id) != set(pred_by_id):
        raise SystemExit("public/truth/predictions key mismatch")
    analyses = {pid: analyze_public(fab) for pid, fab in pub_by_id.items()}

    records = []
    for pid, tr in truth_records.items():
        pr = pred_by_id[pid]
        rec = {
            "public_id": pid,
            "class": tr["class"],
            "pair_index": tr["pair_index"],
            "tstar": tr["tstar"],
            "continuity": analyses[pid]["continuity"],
            "a2": analyses[pid]["a2"],
            "d2": analyses[pid]["d2"],
        }
        for obs in OBSERVERS:
            rec["pred_" + obs] = pr["pred_" + obs]
            rec["score_" + obs] = pr["score_" + obs]
        records.append(rec)

    # ----- construction / exact matching checks from public + labels -----
    pairs = {}
    for pid, tr in truth_records.items():
        pairs.setdefault(tr["pair_index"], {})[tr["class"]] = pid
    construction = {
        "n_pairs": len(pairs),
        "census_equal_PR": 0,
        "untyped_isomorphism_PR": 0,
        "typed_invariant_differs_PR": 0,
        "census_equal_PI": 0,
        "PS_sym_hist_level_sym_degree_equal": 0,
        "PS_edge_type_differs": 0,
        "edge_symdiff_fraction": [],
        "edge_symdiff_edges4": 0,
    }
    p2_diff_exact = 0
    pre_post_equal = 0
    for pair, got in pairs.items():
        pid_p, pid_r, pid_s, pid_i = got["P"], got["R"], got["S"], got["I"]
        ap, ar, as_, ai = analyses[pid_p], analyses[pid_r], analyses[pid_s], analyses[pid_i]
        tp, tr_, ts, ti = (truth_records[p] for p in (pid_p, pid_r, pid_s, pid_i))
        same_census = (
            ap["n"] == ar["n"] and ap["m"] == ar["m"]
            and ap["sym_hist"] == ar["sym_hist"]
            and ap["level_sym"] == ar["level_sym"]
            and ap["level_hist"] == ar["level_hist"]
            and ap["edge_type"] == ar["edge_type"]
            and sorted(ap["indeg_v"]) == sorted(ar["indeg_v"])
            and sorted(ap["outdeg_v"]) == sorted(ar["outdeg_v"])
        )
        construction["census_equal_PR"] += int(same_census)
        # explicit untyped isomorphism phi (swap lanes 0<->1 above t*)
        tstar = tp["tstar"]
        l2i_r = labels_to_idx(ar, tr_["labels"])
        l2i_p = labels_to_idx(ap, tp["labels"])

        def phi_label_of(lane, level):
            if level > tstar and lane in (0, 1):
                return (1 - lane, level)
            return (lane, level)

        phi_map = {}
        for idx, pub_id in enumerate(ar["idx_to_id"]):
            lane, level = tr_["labels"][pub_id]
            target = l2i_p.get(phi_label_of(lane, level))
            phi_map[idx] = target
        iso_ok = all(v is not None for v in phi_map.values())
        if iso_ok:
            mapped = {(phi_map[i], phi_map[j]) for (i, j) in ar["edges"]}
            iso_ok = mapped == ap["edges"]
        construction["untyped_isomorphism_PR"] += int(iso_ok)
        construction["typed_invariant_differs_PR"] += int(
            ap["typed_2to2"] != ar["typed_2to2"])
        same_pi = (
            ap["n"] == ai["n"] and ap["m"] == ai["m"]
            and ap["sym_hist"] == ai["sym_hist"]
            and ap["level_sym"] == ai["level_sym"]
            and ap["edge_type"] == ai["edge_type"]
            and sorted(ap["indeg_v"]) == sorted(ai["indeg_v"])
            and sorted(ap["outdeg_v"]) == sorted(ai["outdeg_v"])
        )
        construction["census_equal_PI"] += int(same_pi)
        ps_same = (ap["sym_hist"] == as_["sym_hist"]
                   and ap["level_sym"] == as_["level_sym"]
                   and sorted(ap["indeg_v"]) == sorted(as_["indeg_v"])
                   and sorted(ap["outdeg_v"]) == sorted(as_["outdeg_v"]))
        construction["PS_sym_hist_level_sym_degree_equal"] += int(ps_same)
        construction["PS_edge_type_differs"] += int(ap["edge_type"] != as_["edge_type"])
        ep = labeled_edge_set(ap, tp["labels"])
        er = labeled_edge_set(ar, tr_["labels"])
        union = ep | er
        frac = len(ep ^ er) / len(union) if union else 0.0
        construction["edge_symdiff_fraction"].append(frac)
        construction["edge_symdiff_edges4"] += int(len(ep ^ er) == 4)
        p2_diff_exact += int(ap["p2_232"] - ar["p2_232"] == 1)
        pre_post_equal += int(ap["pre2"] == ar["pre2"] and ap["post2"] == ar["post2"])
    construction["edge_symdiff_fraction_median"] = round(
        median(construction["edge_symdiff_fraction"]), 6)
    construction["edge_symdiff_fraction"] = [
        round(x, 6) for x in construction["edge_symdiff_fraction"]]
    construction["p2_232_diff_exact_1"] = p2_diff_exact
    construction["pre2_post2_equal_PR"] = pre_post_equal
    n_pairs = len(pairs)

    # ----- truth diagnostics -----
    truth_diag = {}
    for c in ALL_CLASSES:
        rows = [r for r in records if r["class"] == c]
        truth_diag[c] = {
            "n": len(rows),
            "continuity_true": sum(1 for r in rows if r["continuity"]),
            "continuity_rate": round(sum(1 for r in rows if r["continuity"]) / len(rows), 6),
            "a2_values": sorted({r["a2"] for r in rows}),
            "d2_values": sorted({r["d2"] for r in rows}),
            "p2_232_values": sorted({analyses[r["public_id"]]["p2_232"] for r in rows}),
            "p2_232_median": median([analyses[r["public_id"]]["p2_232"] for r in rows]),
            "typed_2to2_median": median([analyses[r["public_id"]]["typed_2to2"] for r in rows]),
        }
    dd2_p = [r["d2"] for r in records if r["class"] == "P"]
    dd2_r = [r["d2"] for r in records if r["class"] == "R"]
    truth_diag["P_d2_equals_T_minus_tstar"] = sum(
        1 for r in records if r["class"] == "P"
        and r["d2"] == T_GEN - r["tstar"])
    truth_diag["P_d2_values_expected"] = sorted(
        {T_GEN - r["tstar"] for r in records if r["class"] == "P"})

    # ----- observer metrics -----
    raw_metrics = {obs: observer_metrics(records, obs) for obs in OBSERVERS}
    # Wilson intervals (i.i.d.-only/illustrative)
    wilson_ci = {}
    for obs in OBSERVERS:
        m = raw_metrics[obs]
        n_primary = 3 * n_pairs
        correct = round(m["three_way_accuracy"] * n_primary)
        wilson_ci[obs + "_three_way_accuracy"] = {
            "k": correct, "n": n_primary, "ci95_iid_only": wilson(correct, n_primary)}
        for other, ba in m["two_class_ba"].items():
            # n = 2 * n_pairs examples in the pair subset
            n_sub = 2 * n_pairs
            k = round(ba * n_sub)
            wilson_ci[obs + "_P_vs_" + other + "_ba"] = {
                "k": k, "n": n_sub, "ci95_iid_only": wilson(k, n_sub)}

    # ----- pre-registered hypothesis checks -----
    checks = []

    def add(cid, desc, passed, observed):
        checks.append({"id": cid, "description": desc,
                       "status": "pass" if passed else "fail",
                       "observed": observed})

    # H1
    add("h1_P_continuity_48",
        "P continuity true 48/48",
        truth_diag["P"]["continuity_true"] == n_pairs,
        {"continuity_true": truth_diag["P"]["continuity_true"], "n": n_pairs})
    add("h1_R_continuity_0",
        "R continuity false 48/48 (0 true)",
        truth_diag["R"]["continuity_true"] == 0,
        {"continuity_true": truth_diag["R"]["continuity_true"], "n": n_pairs})
    add("h1_P_d2_equals_T_minus_tstar",
        "P d2 == T - t* for 48/48",
        truth_diag["P_d2_equals_T_minus_tstar"] == n_pairs,
        {"count": truth_diag["P_d2_equals_T_minus_tstar"], "n": n_pairs,
         "expected_values": truth_diag["P_d2_values_expected"]})
    add("h1_R_d2_zero",
        "R d2 == 0 for 48/48",
        set(dd2_r) == {0},
        {"R_d2_values": sorted(set(dd2_r))})
    add("h1_a2_positive_P_R",
        "a2 > 0 in P and R 48/48",
        all(r["a2"] > 0 for r in records if r["class"] in ("P", "R")),
        {"min_a2_P": min(r["a2"] for r in records if r["class"] == "P"),
         "min_a2_R": min(r["a2"] for r in records if r["class"] == "R")})
    add("h1_pre2_post2_equal_PR",
        "pre2 and post2 counts equal P vs R 48/48",
        pre_post_equal == n_pairs,
        {"count": pre_post_equal, "n": n_pairs})

    # H2
    add("h2_census_equal_PR", "P/R identical on n,m,level,symbol,degree,edge-type census",
        construction["census_equal_PR"] == n_pairs,
        {"count": construction["census_equal_PR"], "n": n_pairs})
    add("h2_untyped_isomorphism_PR", "explicit untyped isomorphism phi maps E_R onto E_P",
        construction["untyped_isomorphism_PR"] == n_pairs,
        {"count": construction["untyped_isomorphism_PR"], "n": n_pairs})
    add("h2_typed_invariant_differs_PR", "typed_2to2 invariant differs P vs R",
        construction["typed_invariant_differs_PR"] == n_pairs,
        {"count": construction["typed_invariant_differs_PR"], "n": n_pairs})
    add("h2_radius1_census_equal_PI", "P/I identical on radius-1 census",
        construction["census_equal_PI"] == n_pairs,
        {"count": construction["census_equal_PI"], "n": n_pairs})
    add("h2_PS_symbol_degree_equal", "P/S symbol and degree census equal",
        construction["PS_sym_hist_level_sym_degree_equal"] == n_pairs,
        {"count": construction["PS_sym_hist_level_sym_degree_equal"], "n": n_pairs})
    add("h2_PS_edge_type_differs", "P/S edge-type census differs",
        construction["PS_edge_type_differs"] == n_pairs,
        {"count": construction["PS_edge_type_differs"], "n": n_pairs})
    add("h2_edge_symdiff_band",
        "median P/R edge symdiff fraction in [0.03, 0.06] and exactly 4 edges 48/48",
        0.03 <= construction["edge_symdiff_fraction_median"] <= 0.06
        and construction["edge_symdiff_edges4"] == n_pairs,
        {"median_fraction": construction["edge_symdiff_fraction_median"],
         "edges4_count": construction["edge_symdiff_edges4"], "n": n_pairs})

    # H3 untyped
    mu = raw_metrics["untyped"]
    add("h3_untyped_PR_same_pred_48",
        "untyped paired same-prediction P vs R 48/48",
        mu["paired_same_prediction"]["R"]["same"] == n_pairs,
        mu["paired_same_prediction"]["R"])
    add("h3_untyped_PR_auc_eq_0.5",
        "untyped paired AUC P vs R == 0.5",
        mu["paired_auc"]["R"] == 0.5, mu["paired_auc"]["R"])
    add("h3_untyped_PS_same_pred_48",
        "untyped paired same-prediction P vs S 48/48",
        mu["paired_same_prediction"]["S"]["same"] == n_pairs,
        mu["paired_same_prediction"]["S"])
    add("h3_untyped_PS_auc_eq_0.5",
        "untyped paired AUC P vs S == 0.5",
        mu["paired_auc"]["S"] == 0.5, mu["paired_auc"]["S"])
    add("h3_untyped_PI_auc_in_band",
        "untyped paired AUC P vs I in [0.25,0.75]",
        mu["paired_auc"]["I"] is not None and 0.25 <= mu["paired_auc"]["I"] <= 0.75,
        mu["paired_auc"]["I"])
    add("h3_untyped_PI_ba_le_0.65",
        "untyped two-class BA P vs I <= 0.65",
        mu["two_class_ba"]["I"] <= 0.65, mu["two_class_ba"]["I"])

    # H4 census1
    mc = raw_metrics["census1"]
    add("h4_census1_PR_same_pred_48",
        "census1 paired same-prediction P vs R 48/48",
        mc["paired_same_prediction"]["R"]["same"] == n_pairs,
        mc["paired_same_prediction"]["R"])
    add("h4_census1_PR_auc_eq_0.5",
        "census1 paired AUC P vs R == 0.5",
        mc["paired_auc"]["R"] == 0.5, mc["paired_auc"]["R"])
    add("h4_census1_PI_same_pred_48",
        "census1 paired same-prediction P vs I 48/48",
        mc["paired_same_prediction"]["I"]["same"] == n_pairs,
        mc["paired_same_prediction"]["I"])
    add("h4_census1_PI_auc_eq_0.5",
        "census1 paired AUC P vs I == 0.5",
        mc["paired_auc"]["I"] == 0.5, mc["paired_auc"]["I"])
    add("h4_census1_PS_ba_ge_0.85",
        "census1 two-class BA P vs S >= 0.85",
        mc["two_class_ba"]["S"] >= 0.85, mc["two_class_ba"]["S"])

    # H5 motif2
    mm = raw_metrics["motif2"]
    add("h5_motif2_PR_paired_auc_ge_0.95",
        "motif2 paired AUC P vs R >= 0.95",
        mm["paired_auc"]["R"] is not None and mm["paired_auc"]["R"] >= 0.95,
        mm["paired_auc"]["R"])
    add("h5_motif2_PR_ba_ge_0.80",
        "motif2 two-class BA P vs R >= 0.80",
        mm["two_class_ba"]["R"] >= 0.80, mm["two_class_ba"]["R"])
    add("h5_motif2_p2_232_diff_exact",
        "P minus R p2(2->3->2) count == 1 in 48/48 pairs",
        construction["p2_232_diff_exact_1"] == n_pairs,
        {"count": construction["p2_232_diff_exact_1"], "n": n_pairs})
    add("h5_motif2_3way_ba_in_band",
        "motif2 three-way BA in [0.78, 0.95]",
        0.78 <= mm["three_way_ba"] <= 0.95, mm["three_way_ba"])

    # H6 typed
    mt = raw_metrics["typed"]
    add("h6_typed_PR_paired_auc_ge_0.95",
        "typed paired AUC P vs R >= 0.95",
        mt["paired_auc"]["R"] is not None and mt["paired_auc"]["R"] >= 0.95,
        mt["paired_auc"]["R"])
    add("h6_typed_PR_ba_ge_0.95",
        "typed two-class BA P vs R >= 0.95",
        mt["two_class_ba"]["R"] >= 0.95, mt["two_class_ba"]["R"])
    add("h6_typed_PS_ba_ge_0.90",
        "typed two-class BA P vs S >= 0.90",
        mt["two_class_ba"]["S"] >= 0.90, mt["two_class_ba"]["S"])
    add("h6_typed_3way_ba_ge_0.90",
        "typed three-way BA >= 0.90",
        mt["three_way_ba"] >= 0.90, mt["three_way_ba"])

    # H7 I-switch null
    i_destroy = sum(1 for r in records if r["class"] == "I" and r["d2"] == 0)
    i_destroy_rate = round(i_destroy / n_pairs, 6)
    add("h7_I_continuity_destruction_band",
        "I continuity-destruction rate (d2==0) in [0.35,0.65]",
        0.35 <= i_destroy_rate <= 0.65,
        {"destroyed": i_destroy, "n": n_pairs, "rate": i_destroy_rate})
    add("h7_typed_PI_ba_band",
        "typed two-class BA P vs I in [0.55,0.85]",
        0.55 <= mt["two_class_ba"]["I"] <= 0.85, mt["two_class_ba"]["I"])
    add("h7_typed_I_truth_agreement_ge_0.85",
        "typed truth agreement on I >= 0.85",
        mt["truth_agreement"]["I"]["rate"] >= 0.85, mt["truth_agreement"]["I"])
    add("h7_motif2_PI_ba_band",
        "motif2 two-class BA P vs I in [0.55,0.85]",
        0.55 <= mm["two_class_ba"]["I"] <= 0.85, mm["two_class_ba"]["I"])

    # H8 baselines/recalls
    add("h8_census1_3way_ba_le_0.75",
        "census1 three-way BA <= 0.75",
        mc["three_way_ba"] <= 0.75, mc["three_way_ba"])
    add("h8_untyped_3way_ba_le_0.40",
        "untyped three-way BA <= 0.40",
        mu["three_way_ba"] <= 0.40, mu["three_way_ba"])
    add("h8_motif2_recalls_ge_0.60",
        "motif2 per-class recalls >= 0.60",
        all(v is not None and v >= 0.60 for v in mm["three_way_recalls"].values()),
        mm["three_way_recalls"])
    add("h8_typed_recalls_ge_0.85",
        "typed per-class recalls >= 0.85",
        all(v is not None and v >= 0.85 for v in mt["three_way_recalls"].values()),
        mt["three_way_recalls"])

    # H9 protocol/audit checks available before audit_blinding/verify
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    salt_hex = salt_reveal["salt_hex"]
    forbidden_keys = {"class", "family", "kind", "pair", "pair_id", "seed",
                      "source", "twin", "null", "split", "truth", "private",
                      "generator", "evaluator", "rule", "construction",
                      "lane", "level", "tstar", "continuity"}
    leaked_keys = []
    for ex in public["examples"]:
        leaked_keys.extend(k for k in ex.keys() if k in forbidden_keys)
        leaked_keys.extend(k for k in ex["fabric"].keys() if k in forbidden_keys)
        for ev in ex["fabric"]["events"]:
            leaked_keys.extend(k for k in ev.keys() if k in forbidden_keys)
    schema_clean = (not leaked_keys) and (salt_hex not in pub_text) and \
        (public["format"] == "w8h_public_bundle_v1") and \
        (len(public["examples"]) == 4 * n_pairs) and \
        (predictions["format"] == "w8h_predictions_v1")
    obs_audit = protocol.get("observer_source_audit", {})
    isolation = protocol.get("isolation_assertions", {})
    perm_ok = None
    relabel_ok = None
    # permutation audit keeps the same public_ids
    perm_path = run_dir / "audits/permutation/predictions.json"
    if perm_path.exists():
        perm_pred = json.loads(perm_path.read_text())
        p_off = {r["public_id"]: r for r in predictions["predictions"]}
        p_perm = {r["public_id"]: r for r in perm_pred["predictions"]}
        same = 0
        for pid in p_off:
            if pid in p_perm and all(
                    p_off[pid]["pred_" + o] == p_perm[pid]["pred_" + o]
                    for o in OBSERVERS):
                same += 1
        perm_ok = {"same_predictions": same, "n": len(p_off),
                   "ok": same == len(p_off)}
    rel_path = run_dir / "audits/public_id_relabel/predictions.json"
    map_path = run_dir / "audits/public_id_relabel/public_id_map.json"
    if rel_path.exists() and map_path.exists():
        rel_pred = json.loads(rel_path.read_text())
        rel_map = json.loads(map_path.read_text())
        p_off = {r["public_id"]: r for r in predictions["predictions"]}
        p_rel = {r["public_id"]: r for r in rel_pred["predictions"]}
        same = 0
        for new_id, old_id in rel_map.items():
            if old_id in p_off and new_id in p_rel and all(
                    p_off[old_id]["pred_" + o] == p_rel[new_id]["pred_" + o]
                    for o in OBSERVERS):
                same += 1
        relabel_ok = {"same_predictions": same, "n": len(p_off),
                      "ok": same == len(p_off)}
    add("h9_observer_probe_blocked",
        "official observer restricted-path probe PermissionError",
        obs_self.get("restricted_path_probe") == "PermissionError",
        obs_self.get("restricted_path_probe"))
    add("h9_orchestrator_probe_blocked",
        "orchestrator restricted-path probe PermissionError",
        isolation.get("orchestrator_restricted_probe_result") == "PermissionError",
        isolation.get("orchestrator_restricted_probe_result"))
    add("h9_schema_leak_scan_clean",
        "public schema/leak scan clean and salt absent from public bundle",
        bool(schema_clean), {"leaked_keys": sorted(set(leaked_keys)),
                             "salt_in_public": salt_hex in pub_text})
    add("h9_observer_imports_ok",
        "observer imports subset {json,math,os,sys} and no forbidden strings",
        bool(obs_audit.get("imports_ok")) and bool(obs_audit.get("forbidden_strings_ok")),
        {"imports": obs_audit.get("imports"),
         "forbidden_found": obs_audit.get("forbidden_strings_found")})
    add("h9_commitment_ordering",
        "commitment/reveal timestamp ordering verified",
        bool(commitment_verification["ordering"].get("truth_before_first_observer"))
        and bool(commitment_verification["ordering"].get("all_observers_before_salt_reveal"))
        and bool(commitment_verification["ordering"].get("salt_reveal_before_prerev"))
        and bool(commitment_verification["ordering"].get("prerev_before_evaluator_start")),
        commitment_verification["ordering"])
    add("h9_permutation_invariance_192",
        "permutation audit predictions identical 192/192",
        bool(perm_ok and perm_ok["ok"]), perm_ok)
    add("h9_relabel_invariance_192",
        "public-id relabel audit predictions identical 192/192",
        bool(relabel_ok and relabel_ok["ok"]), relabel_ok)

    prereg_all = all(c["status"] == "pass" for c in checks)

    # reads used / effective sample honesty
    effective_sample = {
        "n_source_skeletons": n_pairs,
        "primary_examples": 3 * n_pairs,
        "primary_examples_per_class": n_pairs,
        "random_switch_null_examples": n_pairs,
        "total_public_examples": 4 * n_pairs,
        "independent_units": ("the 48 seeded source skeletons; P, R, S, I are "
                              "deterministic derivations of the same skeleton "
                              "(P/R share skeleton and symbols), so the 192 "
                              "public fabrics are not 192 i.i.d. trials"),
        "wilson_intervals": "i.i.d.-only / illustrative, not sampling uncertainty",
        "paired_dependence": ("P vs R share skeleton and symbol assignment; "
                              "P vs S share skeleton and symbol multiset; "
                              "P vs I share skeleton degrees and radius-1 census"),
    }

    evaluation = {
        "format": "w8h_evaluation_v1",
        "evaluated_utc": started,
        "preregistration_sha256": commitment_verification["prereg_sha256"],
        "calibration_sha256": commitment_verification["calibration_sha256"],
        "effective_sample": effective_sample,
        "commitment_verification": commitment_verification,
        "counts": {"pairs": n_pairs,
                   "examples": 4 * n_pairs,
                   "primary_examples": 3 * n_pairs,
                   "per_class": {c: sum(1 for r in records if r["class"] == c)
                                 for c in ALL_CLASSES}},
        "truth_diagnostics": truth_diag,
        "construction_checks": construction,
        "observers": raw_metrics,
        "wilson_intervals_iid_only": wilson_ci,
        "prereg_checks": checks,
        "prereg_all_checked_pass": prereg_all,
        "n_checks": len(checks),
        "n_failed_checks": sum(1 for c in checks if c["status"] == "fail"),
        "failed_check_ids": [c["id"] for c in checks if c["status"] == "fail"],
        "protocol_checks": {
            "observer_self_report": obs_self,
            "isolation_assertions": isolation,
            "permutation_invariance": perm_ok,
            "relabel_invariance": relabel_ok,
        },
    }
    (run_dir / "evaluation").mkdir(parents=True, exist_ok=True)
    eval_path = run_dir / "evaluation/evaluation.json"
    eval_path.write_text(json.dumps(evaluation, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "ok": True,
        "prereg_all_checked_pass": prereg_all,
        "n_checks": len(checks),
        "failed_check_ids": evaluation["failed_check_ids"],
        "three_way_ba": {o: raw_metrics[o]["three_way_ba"] for o in OBSERVERS},
        "two_class_ba_PR": {o: raw_metrics[o]["two_class_ba"]["R"] for o in OBSERVERS},
    }, sort_keys=True))


if __name__ == "__main__":
    main()
