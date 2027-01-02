"""W9-H evaluator subprocess: verify commitments, score frozen observers.

Separate process.  Reads private truth only after the orchestrator persisted
the pre-reveal commitment.  Verifies SHA-256 commitments, frozen-hash block in
PREREGISTRATION.md (including the preregistered verifier hash), and timestamp
ordering before scoring; exits nonzero on any commitment/hash/order mismatch.
Recomputes the exact construction checks directly from the public fabrics and
the private labels, scores the seven frozen observers, and evaluates all
pre-registered hypothesis bands, preserving honest misses unchanged.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLASSES3 = ("J", "Q", "S")
ALL_CLASSES = ("J", "Q", "S", "I")
OBSERVERS = ("untyped", "census1", "motif2", "flow", "anchor2", "anchor4", "prov")
KINDS = ("U", "C1", "C2", "F", "A2", "A4", "P")
LEVELS = 9
SYMBOLS = 6
FROZEN_BEGIN = "<!-- W9H_FROZEN_HASHES_BEGIN -->"
FROZEN_END = "<!-- W9H_FROZEN_HASHES_END -->"
FROZEN_FILES = ["generator.py", "observer.py", "calibrate.py", "evaluator.py",
                "run_experiment.py", "audit_blinding.py", "independent_verify.py",
                "frozen_calibration.json"]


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


def load_frozen_hashes(prereg_path) -> dict:
    text = Path(prereg_path).read_text(encoding="utf-8")
    i = text.index(FROZEN_BEGIN) + len(FROZEN_BEGIN)
    j = text.index(FROZEN_END)
    blob = text[i:j].strip()
    if blob.startswith("```"):
        lines = blob.splitlines()
        blob = "\n".join(lines[1:-1])
    return json.loads(blob)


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
    focus = id_to_idx[fabric["focus_id"]]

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

    anc = reach_adj(preds, focus)
    desc = reach_adj(succ, focus)
    src_anc = sorted(v for v in anc if len(preds[v]) == 0)
    src_types = sorted(sym[v] for v in src_anc)
    joint = (1 in src_types and 2 in src_types)
    persist = False
    for v in succ[focus]:
        if sym[v] == 5 and any(sym[w] == 4 for w in succ[v]):
            persist = True
    # censuses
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
    # anchor depth hists up to 5
    anchor = {}
    for name, adj in (("anc", preds), ("desc", succ)):
        cur = {focus}
        for depth in range(1, 6):
            nxt = set()
            for v in cur:
                nxt.update(adj[v])
            anchor[(name, depth)] = tuple(sorted(sym[v] for v in nxt))
            cur = nxt
    # typed walk counts by full type sequence, lengths 0..9
    walks = typed_walk_census(preds, succ, sym, n)
    return {
        "n": n, "m": len(edges), "sym": sym, "edges": edges,
        "id_to_idx": id_to_idx, "idx_to_id": [e["id"] for e in events],
        "preds": preds, "succ": succ, "level": level,
        "focus": focus, "focus_level": level[focus],
        "anc": anc, "desc": desc, "src_types": src_types,
        "joint": bool(joint), "persist": bool(persist),
        "sym_hist": sym_hist, "level_sym": level_sym, "level_hist": level_hist,
        "edge_type": edge_type, "indeg_v": indeg_v, "outdeg_v": outdeg_v,
        "p2": p2, "star": star, "anchor": anchor, "walks": walks,
        "n_sources": sum(1 for x in indeg_v if x == 0),
        "n_sinks": sum(1 for x in outdeg_v if x == 0),
    }


def typed_walk_census(preds, succ, sym, n, maxlen=9, maxseq=None):
    """Full typed walk counts by exact type sequence for lengths 0..maxlen."""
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
                    nseq = seq + (sym[v],)
                    new[v][nseq] += c
                    counts[L][nseq] += c
        end = new
        if maxseq is not None and L >= maxseq:
            break
    return counts


def wl_shared_distinguish(ap, aq, maxiters=8):
    """Shared-vocabulary 1-WL on two analyses; first differing iteration."""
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


def labels_to_idx(analysis, labels):
    out = {}
    for idx, pub_id in enumerate(analysis["idx_to_id"]):
        lab = labels[pub_id]
        out[(lab[0], lab[1])] = idx
    return out


def tau_label(lane, level, tstar, decay_level):
    if lane in (2, 3) and level < tstar:
        return (5 - lane, level)
    if lane in (8, 9) and level == decay_level + 1:
        return (17 - lane, level)
    return (lane, level)


def edge_symdiff_fraction(e1, e2):
    union = e1 | e2
    return len(e1 ^ e2) / len(union) if union else 0.0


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
        "verifier_sha256": sha256_file(HERE / "independent_verify.py"),
        "salt_reveal_sha256": sha256_file(run_dir / "commitment/salt_reveal.json"),
    }
    salt_hex = salt_reveal.get("salt_hex", "")
    try:
        salt_hash = hashlib.sha256(bytes.fromhex(salt_hex)).hexdigest()
    except ValueError:
        salt_hash = None
    # frozen hash block in PREREGISTRATION.md
    frozen_failures = []
    frozen_actual = {}
    try:
        frozen_expected = load_frozen_hashes(HERE / "PREREGISTRATION.md")
        if frozen_expected.get("format") != "w9h_frozen_hashes_v1":
            frozen_failures.append("frozen block format")
        for name in FROZEN_FILES:
            actual = sha256_file(HERE / name) if (HERE / name).exists() else None
            frozen_actual[name] = actual
            if actual != frozen_expected.get("files", {}).get(name):
                frozen_failures.append(f"frozen mismatch: {name}")
    except Exception as exc:
        frozen_failures.append("frozen block parse: " + repr(exc))
        frozen_expected = {}
    frozen_ok = not frozen_failures
    verifier_prereg_hash = frozen_expected.get("files", {}).get("independent_verify.py")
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
        "verifier_hash_prereg": hashes["verifier_sha256"] == verifier_prereg_hash,
        "verifier_hash_commit": hashes["verifier_sha256"] == truth_comm.get("verifier_sha256"),
        "verifier_hash_prerev": hashes["verifier_sha256"] == prerev.get("verifier_sha256"),
        "frozen_block_ok": frozen_ok,
    }
    for k, v in equalities.items():
        if not v:
            failures.append("hash equality failed: " + k)
    failures.extend(frozen_failures)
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
        "frozen_hash_check": {"ok": frozen_ok, "failures": frozen_failures,
                              "actual": frozen_actual,
                              "expected": frozen_expected.get("files", {})},
        "verifier_prereg_hash": verifier_prereg_hash,
        "prereg_sha256": hashes["prereg_sha256"],
        "calibration_sha256": hashes["calibration_sha256"],
    }, truth_comm, salt_reveal, prerev


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------

def observer_metrics(records, obs_name):
    preds = [r["pred_" + obs_name] for r in records]
    labels = [r["class"] for r in records]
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
        idx_j = [i for i, r in enumerate(records) if r["class"] == "J"]
        idx_o = [i for i, r in enumerate(records) if r["class"] == other]
        acc_j = sum(1 for i in idx_j if preds[i] == "J") / len(idx_j)
        acc_o = sum(1 for i in idx_o if preds[i] != "J") / len(idx_o)
        return round((acc_j + acc_o) / 2.0, 6)

    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i

    def paired_same(other):
        tot = 0
        same = 0
        for pair, got in by_pair.items():
            if "J" in got and other in got:
                tot += 1
                same += 1 if preds[got["J"]] == preds[got[other]] else 0
        return {"same": same, "n": tot, "rate": round(same / tot, 6) if tot else None}

    def paired_auc(other):
        wins = 0.0
        tot = 0
        for pair, got in by_pair.items():
            if "J" in got and other in got:
                sJ = records[got["J"]]["score_" + obs_name]
                sO = records[got[other]]["score_" + obs_name]
                wins += 1.0 if sJ > sO else (0.5 if sJ == sO else 0.0)
                tot += 1
        return round(wins / tot, 6) if tot else None

    truth_agree = {}
    for cls in ("J", "Q", "I"):
        idxs = [i for i, r in enumerate(records) if r["class"] == cls]
        agree = sum(1 for i in idxs
                    if (preds[i] == "J") == records[i]["joint"])
        truth_agree[cls] = {"agree": agree, "n": len(idxs),
                            "rate": round(agree / len(idxs), 6)}
    return {
        "three_way_ba": ba3,
        "three_way_accuracy": acc3,
        "three_way_recalls": recalls,
        "confusion": confusion,
        "two_class_ba": {o: two_class_ba(o) for o in ("Q", "S", "I")},
        "paired_same_prediction": {o: paired_same(o) for o in ("Q", "S", "I")},
        "paired_auc": {o: paired_auc(o) for o in ("Q", "S", "I")},
        "truth_agreement": truth_agree,
    }


def per_tstar_JQ_metrics(records, obs_name):
    """Paired J-vs-Q metrics restricted to each t* value."""
    out = {}
    by_pair = {}
    for i, r in enumerate(records):
        by_pair.setdefault(r["pair_index"], {})[r["class"]] = i
    for tstar in (3, 4, 5):
        pairs = []
        for pair, got in by_pair.items():
            if "J" in got and "Q" in got and records[got["J"]]["tstar"] == tstar:
                pairs.append((got["J"], got["Q"]))
        if not pairs:
            out[str(tstar)] = {"n": 0}
            continue
        same = sum(1 for j, q in pairs
                   if records[j]["pred_" + obs_name] == records[q]["pred_" + obs_name])
        wins = 0.0
        acc_j = 0
        acc_q = 0
        for j, q in pairs:
            sJ = records[j]["score_" + obs_name]
            sQ = records[q]["score_" + obs_name]
            wins += 1.0 if sJ > sQ else (0.5 if sJ == sQ else 0.0)
            acc_j += 1 if records[j]["pred_" + obs_name] == "J" else 0
            acc_q += 1 if records[q]["pred_" + obs_name] != "J" else 0
        n = len(pairs)
        out[str(tstar)] = {
            "n": n, "same": same, "same_rate": round(same / n, 6),
            "paired_auc": round(wins / n, 6),
            "acc_J": round(acc_j / n, 6), "acc_Q": round(acc_q / n, 6),
            "two_class_ba": round((acc_j + acc_q) / (2.0 * n), 6),
        }
    return out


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
        out = {"format": "w9h_evaluation_v1", "evaluated_utc": started,
               "commitment_verification": commitment_verification,
               "prereg_all_checked_pass": False,
               "error": "commitment verification failed"}
        (run_dir / "evaluation").mkdir(parents=True, exist_ok=True)
        (run_dir / "evaluation/evaluation.json").write_text(
            json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit("commitment verification failed: "
                         + "; ".join(commitment_verification["failures"]))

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
            "joint": analyses[pid]["joint"],
            "persist": analyses[pid]["persist"],
            "src_types": analyses[pid]["src_types"],
        }
        for obs in OBSERVERS:
            rec["pred_" + obs] = pr["pred_" + obs]
            rec["score_" + obs] = pr["score_" + obs]
        records.append(rec)

    # ----- independent diagnostics vs observer diag / truth -----
    diag_mismatch = 0
    for pid, tr in truth_records.items():
        a = analyses[pid]
        dg = pred_by_id[pid]["features"]["diag"]
        exp = {"joint": a["joint"], "persist": a["persist"],
               "source_anc_symbols": a["src_types"], "n_events": a["n"],
               "n_edges": a["m"], "n_sources": a["n_sources"],
               "n_sinks": a["n_sinks"], "focus_level": a["focus_level"]}
        if any(dg.get(k) != v for k, v in exp.items()):
            diag_mismatch += 1
        if tr["joint"] != a["joint"] or tr["persist"] != a["persist"] \
                or tr["source_anc_symbols"] != a["src_types"]:
            diag_mismatch += 1

    # ----- exact construction checks from public analyses + labels -----
    pairs = {}
    for pid, tr in truth_records.items():
        pairs.setdefault(tr["pair_index"], {})[tr["class"]] = pid
    n_pairs = len(pairs)
    cc = {
        "degree_equal_JQ": 0,
        "census_equal_JQ": 0,
        "untyped_isomorphism_JQ": 0,
        "p2_equal_JQ": 0,
        "star_equal_JQ": 0,
        "full_walk_equal_JQ": 0,
        "wl_distinguishes_JQ": 0,
        "anchor_depth2_equal_JQ": 0,
        "anchor_prev_equal_JQ": 0,
        "anchor_tstar_differs_JQ": 0,
        "edge_symdiff_edges4": 0,
        "S_symbol_level_degree_equal": 0,
        "S_edge_type_differs": 0,
        "I_radius1_equal": 0,
        "I_p2_star_equal": 0,
        "I_full_walk_equal": 0,
        "I_unrooted_features_equal": 0,
        "source_anc_J_exact": 0,
        "source_anc_Q_exact": 0,
    }
    symdiff = []
    wl_iters = collections.Counter()
    for pair, got in pairs.items():
        pid_j, pid_q, pid_s, pid_i = got["J"], got["Q"], got["S"], got["I"]
        aj, aq, as_, ai = (analyses[p] for p in (pid_j, pid_q, pid_s, pid_i))
        tj, tq, ts, ti = (truth_records[p] for p in (pid_j, pid_q, pid_s, pid_i))
        tstar = tj["tstar"]
        decay = tj["decay_level"]
        # degree + census equality
        deg_eq = (sorted(aj["indeg_v"]) == sorted(aq["indeg_v"]) and
                  sorted(aj["outdeg_v"]) == sorted(aq["outdeg_v"]))
        cc["degree_equal_JQ"] += int(deg_eq)
        census_eq = (aj["n"] == aq["n"] and aj["m"] == aq["m"]
                     and aj["sym_hist"] == aq["sym_hist"]
                     and aj["level_sym"] == aq["level_sym"]
                     and aj["level_hist"] == aq["level_hist"]
                     and aj["edge_type"] == aq["edge_type"])
        cc["census_equal_JQ"] += int(census_eq)
        # untyped isomorphism tau (labels)
        l2i_q = labels_to_idx(aq, tq["labels"])
        l2i_j = labels_to_idx(aj, tj["labels"])
        phi = {}
        for idx, pub_id in enumerate(aq["idx_to_id"]):
            lane, level = tq["labels"][pub_id]
            target = l2i_j.get(tau_label(lane, level, tstar, decay))
            phi[idx] = target
        iso_ok = all(v is not None for v in phi.values())
        if iso_ok:
            iso_ok = {(phi[i], phi[j]) for i, j in aq["edges"]} == aj["edges"]
        cc["untyped_isomorphism_JQ"] += int(iso_ok)
        # exact invariant equalities
        cc["p2_equal_JQ"] += int(aj["p2"] == aq["p2"])
        cc["star_equal_JQ"] += int(aj["star"] == aq["star"])
        cc["full_walk_equal_JQ"] += int(
            all(aj["walks"][L] == aq["walks"][L] for L in range(10)))
        wl = wl_shared_distinguish(aj, aq)
        cc["wl_distinguishes_JQ"] += int(wl is not None)
        if wl is not None:
            wl_iters[str(wl)] += 1
        # anchors
        cc["anchor_depth2_equal_JQ"] += int(
            all(aj["anchor"][(k, d)] == aq["anchor"][(k, d)]
                for k in ("anc", "desc") for d in (1, 2)))
        prev_ok = all(aj["anchor"][(k, d)] == aq["anchor"][(k, d)]
                      for k in ("anc", "desc") for d in range(1, tstar))
        cc["anchor_prev_equal_JQ"] += int(prev_ok)
        cur_diff = any(aj["anchor"][(k, d)] != aq["anchor"][(k, d)]
                       for k in ("anc", "desc") for d in range(1, tstar + 1))
        cc["anchor_tstar_differs_JQ"] += int(cur_diff)
        # edge symmetric difference via labels
        def lab_edges(a, labels):
            out = set()
            lab = {i: (labels[pid][0], labels[pid][1])
                   for i, pid in enumerate(a["idx_to_id"])}
            for i, j in a["edges"]:
                out.add((lab[i], lab[j]))
            return out
        ej = lab_edges(aj, tj["labels"])
        eq_ = lab_edges(aq, tq["labels"])
        diff = ej ^ eq_
        symdiff.append(len(diff) / len(ej | eq_))
        cc["edge_symdiff_edges4"] += int(len(diff) == 4)
        # S checks
        s_same = (as_["sym_hist"] == aj["sym_hist"]
                  and as_["level_sym"] == aj["level_sym"]
                  and sorted(as_["indeg_v"]) == sorted(aj["indeg_v"])
                  and sorted(as_["outdeg_v"]) == sorted(aj["outdeg_v"]))
        cc["S_symbol_level_degree_equal"] += int(s_same)
        cc["S_edge_type_differs"] += int(as_["edge_type"] != aj["edge_type"])
        # I checks
        i_same = (ai["sym_hist"] == aj["sym_hist"]
                  and ai["level_sym"] == aj["level_sym"]
                  and ai["edge_type"] == aj["edge_type"]
                  and sorted(ai["indeg_v"]) == sorted(aj["indeg_v"])
                  and sorted(ai["outdeg_v"]) == sorted(aj["outdeg_v"])
                  and ai["m"] == aj["m"])
        cc["I_radius1_equal"] += int(i_same)
        cc["I_p2_star_equal"] += int(ai["p2"] == aj["p2"] and ai["star"] == aj["star"])
        cc["I_full_walk_equal"] += int(
            all(ai["walks"][L] == aj["walks"][L] for L in range(10)))
        feat_eq = all(pred_by_id[pid_j]["features"][kind] ==
                      pred_by_id[pid_i]["features"][kind]
                      for kind in ("U", "C1", "C2", "F"))
        cc["I_unrooted_features_equal"] += int(feat_eq)
        cc["source_anc_J_exact"] += int(aj["src_types"] == [1, 2])
        cc["source_anc_Q_exact"] += int(aq["src_types"] == [1, 1])
    cc["edge_symdiff_fraction_median"] = round(median(symdiff), 6)
    cc["edge_symdiff_fraction"] = [round(x, 6) for x in symdiff]
    cc["wl_first_iteration_counts"] = dict(wl_iters)

    # ----- truth diagnostics -----
    truth_diag = {}
    for c in ALL_CLASSES:
        rows = [r for r in records if r["class"] == c]
        truth_diag[c] = {
            "n": len(rows),
            "joint_true": sum(1 for r in rows if r["joint"]),
            "joint_rate": round(sum(1 for r in rows if r["joint"]) / len(rows), 6),
            "persist_true": sum(1 for r in rows if r["persist"]),
            "source_anc_values": sorted({tuple(r["src_types"]) for r in rows}),
        }
    truth_diag["J_joint_true_n"] = sum(1 for r in records
                                       if r["class"] == "J" and r["joint"])
    truth_diag["Q_joint_true_n"] = sum(1 for r in records
                                       if r["class"] == "Q" and r["joint"])
    truth_diag["diag_mismatch_count"] = diag_mismatch
    by_tstar_joint = {}
    for tstar in (3, 4, 5):
        rows = [r for r in records if r["class"] in ("J", "Q") and r["tstar"] == tstar]
        by_tstar_joint[str(tstar)] = {
            "n_pairs": len(rows) // 2,
            "J_joint_true": sum(1 for r in rows if r["class"] == "J" and r["joint"]),
            "Q_joint_true": sum(1 for r in rows if r["class"] == "Q" and r["joint"]),
        }
    truth_diag["by_tstar"] = by_tstar_joint

    # ----- observer metrics -----
    raw_metrics = {obs: observer_metrics(records, obs) for obs in OBSERVERS}
    per_tstar = {obs: per_tstar_JQ_metrics(records, obs) for obs in OBSERVERS}
    wilson_ci = {}
    for obs in OBSERVERS:
        m = raw_metrics[obs]
        n_primary = 3 * n_pairs
        correct = round(m["three_way_accuracy"] * n_primary)
        wilson_ci[obs + "_three_way_accuracy"] = {
            "k": correct, "n": n_primary, "ci95_iid_only": wilson(correct, n_primary)}
        for other, ba in m["two_class_ba"].items():
            n_sub = 2 * n_pairs
            k = round(ba * n_sub)
            wilson_ci[obs + "_J_vs_" + other + "_ba"] = {
                "k": k, "n": n_sub, "ci95_iid_only": wilson(k, n_sub)}

    # ----- pre-registered checks -----
    checks = []

    def add(cid, desc, passed, observed):
        checks.append({"id": cid, "description": desc,
                       "status": "pass" if passed else "fail",
                       "observed": observed})

    # H1
    add("h1_J_joint_n", "J joint true 40/40",
        truth_diag["J"]["joint_true"] == n_pairs,
        {"joint_true": truth_diag["J"]["joint_true"], "n": n_pairs})
    add("h1_Q_joint_0", "Q joint false 40/40 (0 true)",
        truth_diag["Q"]["joint_true"] == 0,
        {"joint_true": truth_diag["Q"]["joint_true"], "n": n_pairs})
    add("h1_persist_JQ", "persist true in J and Q 40/40 each",
        truth_diag["J"]["persist_true"] == n_pairs
        and truth_diag["Q"]["persist_true"] == n_pairs,
        {"J": truth_diag["J"]["persist_true"],
         "Q": truth_diag["Q"]["persist_true"], "n": n_pairs})
    add("h1_source_anc_exact", "J source ancestors [1,2] 40/40 and Q [1,1] 40/40",
        cc["source_anc_J_exact"] == n_pairs and cc["source_anc_Q_exact"] == n_pairs,
        {"J": cc["source_anc_J_exact"], "Q": cc["source_anc_Q_exact"],
         "n": n_pairs})

    # H2
    add("h2_degree_equal_JQ", "J/Q identical degree vectors 40/40",
        cc["degree_equal_JQ"] == n_pairs, cc["degree_equal_JQ"])
    add("h2_census_equal_JQ",
        "J/Q identical on n,m,level,symbol,degree,edge-type census 40/40",
        cc["census_equal_JQ"] == n_pairs, cc["census_equal_JQ"])
    add("h2_untyped_isomorphism_JQ", "explicit untyped isomorphism tau fixing f* 40/40",
        cc["untyped_isomorphism_JQ"] == n_pairs, cc["untyped_isomorphism_JQ"])
    add("h2_p2_equal_JQ", "J/Q 2-path typed motif census equal 40/40",
        cc["p2_equal_JQ"] == n_pairs, cc["p2_equal_JQ"])
    add("h2_star_equal_JQ", "J/Q star-or typed motif census equal 40/40",
        cc["star_equal_JQ"] == n_pairs, cc["star_equal_JQ"])
    add("h2_full_walk_equal_JQ",
        "J/Q full typed walk counts equal for every length 0..9, 40/40",
        cc["full_walk_equal_JQ"] == n_pairs, cc["full_walk_equal_JQ"])
    add("h2_wl_distinguishes_JQ",
        "shared-vocabulary 1-WL distinguishes J from Q 40/40",
        cc["wl_distinguishes_JQ"] == n_pairs,
        {"count": cc["wl_distinguishes_JQ"], "iterations": cc["wl_first_iteration_counts"]})
    add("h2_anchor_prev_equal_JQ",
        "focused anchor depth t*-1 identical J/Q (all depths < t*) 40/40",
        cc["anchor_prev_equal_JQ"] == n_pairs, cc["anchor_prev_equal_JQ"])
    add("h2_anchor_tstar_differs_JQ",
        "focused anchor depth t* differs J/Q 40/40",
        cc["anchor_tstar_differs_JQ"] == n_pairs, cc["anchor_tstar_differs_JQ"])
    add("h2_edge_symdiff_band",
        "exactly 4 edges differ J/Q and median symmetric-difference fraction in [0.02,0.06]",
        cc["edge_symdiff_edges4"] == n_pairs
        and 0.02 <= cc["edge_symdiff_fraction_median"] <= 0.06,
        {"edges4": cc["edge_symdiff_edges4"], "n": n_pairs,
         "median_fraction": cc["edge_symdiff_fraction_median"]})
    add("h2_S_census_equal", "S preserves symbol/level/degree census 40/40",
        cc["S_symbol_level_degree_equal"] == n_pairs, cc["S_symbol_level_degree_equal"])
    add("h2_S_edge_type_differs", "S breaks edge-type census 40/40",
        cc["S_edge_type_differs"] == n_pairs, cc["S_edge_type_differs"])
    add("h2_I_radius1_equal", "I preserves full radius-1 typed census 40/40",
        cc["I_radius1_equal"] == n_pairs, cc["I_radius1_equal"])

    # H3 unrooted global observers blind J vs Q
    for obs in ("untyped", "census1", "motif2", "flow"):
        m = raw_metrics[obs]
        add(f"h3_{obs}_JQ_same", f"{obs} paired same prediction J vs Q 40/40",
            m["paired_same_prediction"]["Q"]["same"] == n_pairs,
            m["paired_same_prediction"]["Q"])
        add(f"h3_{obs}_JQ_auc", f"{obs} paired AUC J vs Q exactly 0.5",
            m["paired_auc"]["Q"] == 0.5, m["paired_auc"]["Q"])
        add(f"h3_{obs}_JQ_ba", f"{obs} two-class BA J vs Q exactly 0.5",
            m["two_class_ba"]["Q"] == 0.5, m["two_class_ba"]["Q"])

    # H4 anchored depth hierarchy
    m2 = raw_metrics["anchor2"]
    add("h4_anchor2_JQ_same", "anchor2 paired same prediction J vs Q 40/40",
        m2["paired_same_prediction"]["Q"]["same"] == n_pairs,
        m2["paired_same_prediction"]["Q"])
    add("h4_anchor2_JQ_auc", "anchor2 paired AUC J vs Q exactly 0.5",
        m2["paired_auc"]["Q"] == 0.5, m2["paired_auc"]["Q"])
    a4 = per_tstar["anchor4"]
    tlow_n = a4["3"]["n"] + a4["4"]["n"]
    wins_tlow = (a4["3"]["paired_auc"] * a4["3"]["n"]
                 + a4["4"]["paired_auc"] * a4["4"]["n"])
    auc_tlow = round(wins_tlow / tlow_n, 6) if tlow_n else None
    ba_tlow = round((a4["3"]["two_class_ba"] * a4["3"]["n"]
                     + a4["4"]["two_class_ba"] * a4["4"]["n"]) / tlow_n, 6) \
        if tlow_n else None
    add("h4_anchor4_tlow_auc_ge_0.90",
        "anchor4 J/Q paired AUC on t* in {3,4} >= 0.90",
        auc_tlow is not None and auc_tlow >= 0.90,
        {"n": tlow_n, "auc": auc_tlow, "per_tstar": {k: a4[k] for k in ("3", "4")}})
    add("h4_anchor4_tlow_ba_ge_0.90",
        "anchor4 J/Q two-class BA on t* in {3,4} >= 0.90",
        ba_tlow is not None and ba_tlow >= 0.90, {"n": tlow_n, "ba": ba_tlow})
    add("h4_anchor4_tsharp_same",
        "anchor4 on t*=5 paired same prediction all pairs and paired AUC exactly 0.5",
        a4["5"]["same"] == a4["5"]["n"] and a4["5"]["paired_auc"] == 0.5,
        a4["5"])
    add("h4_anchor4_overall_ba_band",
        "anchor4 overall J/Q two-class BA in [0.70,0.92]",
        0.70 <= raw_metrics["anchor4"]["two_class_ba"]["Q"] <= 0.92,
        raw_metrics["anchor4"]["two_class_ba"]["Q"])
    add("h4_anchor4_overall_auc_band",
        "anchor4 overall J/Q paired AUC in [0.72,0.95]",
        0.72 <= raw_metrics["anchor4"]["paired_auc"]["Q"] <= 0.95,
        raw_metrics["anchor4"]["paired_auc"]["Q"])

    # H5 focused provenance recovers
    mp = raw_metrics["prov"]
    add("h5_prov_JQ_auc_ge_0.95", "prov paired AUC J vs Q >= 0.95",
        mp["paired_auc"]["Q"] is not None and mp["paired_auc"]["Q"] >= 0.95,
        mp["paired_auc"]["Q"])
    add("h5_prov_JQ_ba_ge_0.95", "prov two-class BA J vs Q >= 0.95",
        mp["two_class_ba"]["Q"] >= 0.95, mp["two_class_ba"]["Q"])
    add("h5_prov_three_way_ba_ge_0.75", "prov three-way BA >= 0.75",
        mp["three_way_ba"] >= 0.75, mp["three_way_ba"])
    add("h5_prov_JS_ba_ge_0.75", "prov two-class BA J vs S >= 0.75",
        mp["two_class_ba"]["S"] >= 0.75, mp["two_class_ba"]["S"])
    add("h5_prov_truth_J_ge_0.95", "prov truth agreement on J >= 0.95",
        mp["truth_agreement"]["J"]["rate"] >= 0.95, mp["truth_agreement"]["J"])
    add("h5_prov_truth_Q_ge_0.95", "prov truth agreement on Q >= 0.95",
        mp["truth_agreement"]["Q"]["rate"] >= 0.95, mp["truth_agreement"]["Q"])

    # H6 negative controls
    s_rate = truth_diag["S"]["joint_rate"]
    add("h6_S_joint_rate_band", "S joint truth rate in [0.25,0.65]",
        0.25 <= s_rate <= 0.65, {"rate": s_rate,
                                 "joint_true": truth_diag["S"]["joint_true"],
                                 "n": truth_diag["S"]["n"]})
    i_false = n_pairs - truth_diag["I"]["joint_true"]
    i_false_rate = round(i_false / n_pairs, 6)
    add("h6_I_joint_false_rate_band", "I joint-false rate in [0.30,0.70]",
        0.30 <= i_false_rate <= 0.70,
        {"joint_false": i_false, "n": n_pairs, "rate": i_false_rate})
    add("h6_prov_I_truth_agreement_band",
        "prov truth agreement on I in [0.55,0.85]",
        0.55 <= mp["truth_agreement"]["I"]["rate"] <= 0.85,
        mp["truth_agreement"]["I"])
    add("h6_I_flow_equal",
        "I preserves 2-path, star and full typed walk census vs J 40/40",
        cc["I_p2_star_equal"] == n_pairs and cc["I_full_walk_equal"] == n_pairs,
        {"p2_star": cc["I_p2_star_equal"], "full_walk": cc["I_full_walk_equal"],
         "n": n_pairs})
    add("h6_I_unrooted_features_equal",
        "observer U/C1/C2/F feature blocks identical J vs I 40/40",
        cc["I_unrooted_features_equal"] == n_pairs, cc["I_unrooted_features_equal"])
    same_ji = {}
    for obs in ("motif2", "flow"):
        m = raw_metrics[obs]
        same_ji[obs] = m["paired_same_prediction"]["I"]["same"]
    add("h6_unrooted_JI_same",
        "motif2 and flow paired same prediction J vs I 40/40 each",
        same_ji["motif2"] == n_pairs and same_ji["flow"] == n_pairs, same_ji)
    add("h6_prov_JI_ba_ge_0.75", "prov two-class BA J vs I >= 0.75",
        mp["two_class_ba"]["I"] >= 0.75, mp["two_class_ba"]["I"])

    # H7 baselines and recalls
    add("h7_untyped_3way_ba_le_0.45", "untyped three-way BA <= 0.45",
        raw_metrics["untyped"]["three_way_ba"] <= 0.45,
        raw_metrics["untyped"]["three_way_ba"])
    add("h7_census1_3way_ba_le_0.70", "census1 three-way BA <= 0.70",
        raw_metrics["census1"]["three_way_ba"] <= 0.70,
        raw_metrics["census1"]["three_way_ba"])
    add("h7_motif2_3way_ba_le_0.80", "motif2 three-way BA <= 0.80",
        raw_metrics["motif2"]["three_way_ba"] <= 0.80,
        raw_metrics["motif2"]["three_way_ba"])
    add("h7_flow_3way_ba_le_0.75", "flow three-way BA <= 0.75",
        raw_metrics["flow"]["three_way_ba"] <= 0.75,
        raw_metrics["flow"]["three_way_ba"])
    add("h7_anchor2_3way_ba_le_0.65", "anchor2 three-way BA <= 0.65",
        raw_metrics["anchor2"]["three_way_ba"] <= 0.65,
        raw_metrics["anchor2"]["three_way_ba"])
    add("h7_anchor4_3way_ba_band", "anchor4 three-way BA in [0.65,0.95]",
        0.65 <= raw_metrics["anchor4"]["three_way_ba"] <= 0.95,
        raw_metrics["anchor4"]["three_way_ba"])
    add("h7_prov_recalls_JQ_ge_0.90",
        "prov per-class recalls for J and Q >= 0.90",
        mp["three_way_recalls"]["J"] >= 0.90 and mp["three_way_recalls"]["Q"] >= 0.90,
        mp["three_way_recalls"])

    # H8 protocol / audit / frozen verifier
    pub_text = (run_dir / "public/public_fabrics.json").read_text()
    salt_hex = salt_reveal["salt_hex"]
    forbidden_keys = {"class", "family", "kind", "pair", "pair_id", "seed",
                      "source", "twin", "null", "split", "truth", "private",
                      "generator", "evaluator", "rule", "construction",
                      "lane", "level", "tstar", "joint", "origin", "arm",
                      "waste", "decay"}
    leaked_keys = []
    for ex in public["examples"]:
        leaked_keys.extend(k for k in ex.keys() if k in forbidden_keys)
        leaked_keys.extend(k for k in ex["fabric"].keys() if k in forbidden_keys)
        for ev in ex["fabric"]["events"]:
            leaked_keys.extend(k for k in ev.keys() if k in forbidden_keys)
    schema_clean = (not leaked_keys) and (salt_hex not in pub_text) and \
        (public["format"] == "w9h_public_bundle_v1") and \
        (len(public["examples"]) == 4 * n_pairs) and \
        (predictions["format"] == "w9h_predictions_v1")
    obs_audit = protocol.get("observer_source_audit", {})
    isolation = protocol.get("isolation_assertions", {})
    perm_ok = None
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
    rel_ok = None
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
        rel_ok = {"same_predictions": same, "n": len(p_off),
                  "ok": same == len(p_off)}
    add("h8_observer_probe_blocked",
        "official observer restricted-path probe PermissionError",
        obs_self.get("restricted_path_probe") == "PermissionError",
        obs_self.get("restricted_path_probe"))
    add("h8_orchestrator_probe_blocked",
        "orchestrator restricted-path probe PermissionError",
        isolation.get("orchestrator_restricted_probe_result") == "PermissionError",
        isolation.get("orchestrator_restricted_probe_result"))
    add("h8_schema_leak_scan_clean",
        "public schema/leak scan clean and salt absent from public bundle",
        bool(schema_clean), {"leaked_keys": sorted(set(leaked_keys)),
                             "salt_in_public": salt_hex in pub_text})
    add("h8_observer_imports_ok",
        "observer imports subset {json,math,os,sys} and no forbidden strings",
        bool(obs_audit.get("imports_ok")) and bool(obs_audit.get("forbidden_strings_ok")),
        {"imports": obs_audit.get("imports"),
         "forbidden_found": obs_audit.get("forbidden_strings_found")})
    add("h8_commitment_ordering",
        "commitment/reveal timestamp ordering verified",
        bool(commitment_verification["ordering"].get("truth_before_first_observer"))
        and bool(commitment_verification["ordering"].get("all_observers_before_salt_reveal"))
        and bool(commitment_verification["ordering"].get("salt_reveal_before_prerev"))
        and bool(commitment_verification["ordering"].get("prerev_before_evaluator_start")),
        commitment_verification["ordering"])
    add("h8_permutation_invariance",
        "permutation audit predictions identical all examples",
        bool(perm_ok and perm_ok["ok"]), perm_ok)
    add("h8_relabel_invariance",
        "public-id relabel audit predictions identical all examples",
        bool(rel_ok and rel_ok["ok"]), rel_ok)
    add("h8_frozen_hashes_prereg_match",
        "all frozen implementation hashes (incl. verifier) match PREREGISTRATION.md",
        bool(commitment_verification["frozen_hash_check"]["ok"]),
        {"failures": commitment_verification["frozen_hash_check"]["failures"],
         "verifier_sha256": commitment_verification["hashes"]["verifier_sha256"],
         "prereg_verifier_sha256": commitment_verification["verifier_prereg_hash"]})
    add("h8_verifier_hash_prereg_match",
        "independent_verify.py hash equals preregistered and committed verifier hash",
        commitment_verification["equalities"].get("verifier_hash_prereg") and
        commitment_verification["equalities"].get("verifier_hash_commit") and
        commitment_verification["equalities"].get("verifier_hash_prerev"),
        {"actual": commitment_verification["hashes"]["verifier_sha256"],
         "prereg": commitment_verification["verifier_prereg_hash"]})

    # S: surprising pre-registered predictions
    unrooted_same_all = all(
        raw_metrics[o]["paired_same_prediction"]["Q"]["same"] == n_pairs
        for o in ("motif2", "flow"))
    add("s1_all_order_flow_census_blind_JQ",
        "surprising S1: all-order typed walk/2-path/star censuses exactly equal J/Q "
        "and motif2/flow paired same predictions 40/40",
        cc["full_walk_equal_JQ"] == n_pairs and cc["p2_equal_JQ"] == n_pairs
        and cc["star_equal_JQ"] == n_pairs and unrooted_same_all,
        {"full_walk": cc["full_walk_equal_JQ"], "p2": cc["p2_equal_JQ"],
         "star": cc["star_equal_JQ"], "motif2_same":
         raw_metrics["motif2"]["paired_same_prediction"]["Q"]["same"],
         "flow_same": raw_metrics["flow"]["paired_same_prediction"]["Q"]["same"],
         "n": n_pairs})
    add("s2_anchor_depth_threshold",
        "surprising S2: anchor2 exactly blind; anchor4 separates t*<5 but is "
        "exactly blind at t*=5",
        m2["paired_same_prediction"]["Q"]["same"] == n_pairs
        and m2["paired_auc"]["Q"] == 0.5
        and auc_tlow is not None and auc_tlow >= 0.90
        and a4["5"]["same"] == a4["5"]["n"] and a4["5"]["paired_auc"] == 0.5,
        {"anchor2_same": m2["paired_same_prediction"]["Q"]["same"],
         "anchor2_auc": m2["paired_auc"]["Q"],
         "anchor4_tlow_auc": auc_tlow, "anchor4_t5": a4["5"]})
    add("s3_wl_unrooted_recovers",
        "surprising S3: shared-vocabulary 1-WL distinguishes J/Q 40/40 "
        "(unrooted colour refinement recovers what all-order walk counts cannot)",
        cc["wl_distinguishes_JQ"] == n_pairs,
        {"count": cc["wl_distinguishes_JQ"],
         "iterations": cc["wl_first_iteration_counts"], "n": n_pairs})
    add("s4a_prov_3way_ba_band",
        "risky S4a: prov three-way BA in [0.72,0.92]",
        0.72 <= mp["three_way_ba"] <= 0.92, mp["three_way_ba"])
    add("s4b_prov_I_truth_band",
        "risky S4b: prov truth agreement on I in [0.55,0.85]",
        0.55 <= mp["truth_agreement"]["I"]["rate"] <= 0.85,
        mp["truth_agreement"]["I"])
    add("s4c_anchor4_overall_ba_band",
        "risky S4c: anchor4 overall J/Q two-class BA in [0.72,0.92]",
        0.72 <= raw_metrics["anchor4"]["two_class_ba"]["Q"] <= 0.92,
        raw_metrics["anchor4"]["two_class_ba"]["Q"])

    prereg_all = all(c["status"] == "pass" for c in checks)

    effective_sample = {
        "n_source_skeletons": n_pairs,
        "primary_examples": 3 * n_pairs,
        "primary_examples_per_class": n_pairs,
        "random_switch_null_examples": n_pairs,
        "total_public_examples": 4 * n_pairs,
        "independent_units": ("the 40 seeded source skeletons; J, Q, S and I "
                              "are deterministic derivations of the same "
                              "skeleton (J/Q share skeleton and symbols; S "
                              "shares skeleton and per-arm-level symbol "
                              "multiset; I shares skeleton, symbols and "
                              "untyped graph), so the 160 public fabrics are "
                              "not 160 i.i.d. trials"),
        "wilson_intervals": "i.i.d.-only / illustrative, not sampling uncertainty",
        "paired_dependence": ("J vs Q share skeleton and symbols; J vs S share "
                              "skeleton and arm-level symbol multiset; J vs I "
                              "share skeleton, symbols and all-order typed "
                              "walk census"),
    }

    evaluation = {
        "format": "w9h_evaluation_v1",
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
        "construction_checks": cc,
        "observers": raw_metrics,
        "per_tstar_JQ_metrics": per_tstar,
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
            "relabel_invariance": rel_ok,
            "frozen_hashes_ok": commitment_verification["frozen_hash_check"]["ok"],
            "verifier_prereg_hash": commitment_verification["verifier_prereg_hash"],
            "verifier_actual_hash": commitment_verification["hashes"]["verifier_sha256"],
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
        "two_class_ba_JQ": {o: raw_metrics[o]["two_class_ba"]["Q"] for o in OBSERVERS},
    }, sort_keys=True))


if __name__ == "__main__":
    main()
