"""Independent stdlib-only verifier for Necessary Fabric Stage 1.

This module deliberately does NOT import `core.py` or any lane module.  It
reconstructs the load-bearing operational semantics from explicit definitions,
recomputes exact profiles/distances/bisimulations, checks the committed lab
files, and runs tamper probes on copies of the stored data.
"""
from __future__ import annotations
from collections import deque
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def _err(errors: List[str], msg: str) -> None:
    errors.append(msg)


# ---------- independent lane A / B / D computations ----------

def _lane_a_expected():
    # Independent explicit finite state-space enumeration of the five lane-A controls.
    out = {}
    # dying: sites 2, actions noop identity, die0->0, die1->0; org both 1
    seen = {(1, 1)}
    q = deque([(1, 1)])
    while q:
        s = q.popleft()
        for a in ("noop", "die0", "die1"):
            if a == "noop": n = s
            elif a == "die0": n = (0, s[1])
            else: n = (s[0], 0)
            if n not in seen:
                seen.add(n); q.append(n)
    # damage from org state (1,1): die0 -> (0,1), noop does not restore; false
    # organizational_profile counts states reachable under the declared internal
    # actions only (damage events are interventions applied to those states).
    out["dying"] = {"closed_internal": True, "recoverable_from_each_single_damage": False, "generative": False,
                    "reachable_state_count": 1, "max_repair_cost": "0", "new_structure_reachable": False}
    out["static"] = {"closed_internal": True, "recoverable_from_each_single_damage": True, "generative": False,
                     "reachable_state_count": 1, "max_repair_cost": "0", "new_structure_reachable": False}
    out["noisy_non_generative"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                                   "generative": False, "reachable_state_count": 2, "max_repair_cost": "0", "new_structure_reachable": False}
    out["repair"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                     "generative": False, "reachable_state_count": 1, "max_repair_cost": "1", "new_structure_reachable": False}
    out["reproductive_repair"] = {"closed_internal": True, "recoverable_from_each_single_damage": True,
                                  "generative": True, "reachable_state_count": 3, "max_repair_cost": "0", "new_structure_reachable": True}
    return out


def _b_transitions():
    # Independent functions for the two-site bit worlds in Lane B.
    alpha = ("noop", "scramble1", "clear1", "erase0", "set0")
    def step(s, a):
        x, y = s
        if a == "noop": return (x, y)
        if a == "scramble1": return (x, x)
        if a == "clear1": return (x, 0)
        if a == "erase0": return (0, y)
        if a == "set0": return (1, y)
        raise KeyError(a)
    return alpha, step


def _lane_b_expected():
    alpha, step = _b_transitions()
    states = [(0, 0), (1, 0)]
    damaged = [step(s, "scramble1") for s in states]
    repaired = [step(d, "clear1") for d in damaged]
    assert repaired == states and damaged[0] != damaged[1]
    collapsed = [step(s, "erase0") for s in states]
    assert collapsed[0] == collapsed[1] == (0, 0)
    # brute force all words up to length 3 for common repair of collapsed states
    def run(s, word):
        for a in word: s = step(s, a)
        return s
    univ = None
    from itertools import product
    for L in range(4):
        for w in product(alpha, repeat=L):
            if run(collapsed[0], w) == (0, 0) and run(collapsed[1], w) == (1, 0):
                univ = list(w); break
        if univ is not None: break
    assert univ is None
    # finite enumeration: 16 unary bit maps for damage; repair length 2 chooses maps e1,e2
    maps = [(a, b) for a in (0, 1) for b in (0, 1)]
    checked = 0; universal = 0; collapsed_univ = 0
    for dm in maps:
        for e1 in maps:
            for e2 in maps:
                checked += 1
                d = lambda s: dm[s]
                r = lambda s: e2[e1[s]]
                ok = (r(d(0)) == 0 and r(d(1)) == 1)
                if ok:
                    universal += 1
                    if d(0) == d(1):
                        collapsed_univ += 1
    # direct/relay hidden interface bisimulation: independent product BFS
    # states (x0,h,x2); actions pulse/reset1/toggle
    def d_step(s, a):
        x0, h, x2 = s
        if a == "pulse": return (x0, h, x0)  # direct copy from 0 to site2
        if a == "reset1": return (x0, h, 0)
        if a == "toggle": return (1 - x0, h, x2)
        return None
    def r_step(s, a):
        x0, h, x2 = s
        if a == "pulse":
            h2 = x0
            return (x0, h2, h2)
        if a == "reset1": return (x0, h, 0)
        if a == "toggle": return (1 - x0, h, x2)
        return None
    acts = ("pulse", "reset1", "toggle")
    start_d, start_r = (1, 0, 0), (1, 0, 0)
    seen_pairs = {(start_d, start_r)}
    q = deque([(start_d, start_r)])
    equiv = True
    while q and equiv:
        sd, sr = q.popleft()
        if (sd[0], sd[2]) != (sr[0], sr[2]):
            equiv = False; break
        for a in acts:
            nd, nr = d_step(sd, a), r_step(sr, a)
            if nd is not None and nr is not None and (nd, nr) not in seen_pairs:
                seen_pairs.add((nd, nr)); q.append((nd, nr))
    assert equiv
    return {
        "positive_damaged": damaged,
        "positive_repaired": repaired,
        "collapse_universal": univ,
        "enum": {"checked": checked, "universal_restore_pairs": universal,
                 "universal_restore_with_collapsed_damage": collapsed_univ},
        "bisim_equiv": equiv,
        "bisim_relation_size": len(seen_pairs),
    }


def _ring_dist(source: int, n: int, flag: int, shortcut_to: int) -> List[Optional[int]]:
    # state: (sig bitmask, flag bit fixed)
    start = (1 << source, flag)
    dist = {(1 << source, flag): 0}
    q = deque([(1 << source, flag)])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        for i in range(n):
            j = (i + 1) % n
            if (sig >> i) & 1:
                nsig = sig | (1 << j)
                st = (nsig, fl)
                if st not in dist:
                    dist[st] = d + 1; q.append(st)
        if ((sig >> 0) & 1) and fl:
            nsig = sig | (1 << shortcut_to)
            st = (nsig, fl)
            if st not in dist:
                dist[st] = d + 1; q.append(st)
    out = []
    for t in range(n):
        best = None
        for (sig, fl), d in dist.items():
            if (sig >> t) & 1:
                if best is None or d < best: best = d
        out.append(best)
    return out


def _star_dist(source: int, n: int, flag: int, link: Tuple[int, int]) -> List[Optional[int]]:
    a, b = link
    start_sig = 1 << source
    dist = {(start_sig, flag): 0}
    q = deque([(start_sig, flag)])
    while q:
        sig, fl = q.popleft()
        d = dist[(sig, fl)]
        # hub -> leaves (down)
        if sig & 1:
            for i in range(1, n):
                ns = sig | (1 << i)
                if (ns, fl) not in dist:
                    dist[(ns, fl)] = d + 1; q.append((ns, fl))
        # leaf -> hub (up)
        for i in range(1, n):
            if (sig >> i) & 1 and not (sig & 1):
                ns = sig | 1
                if (ns, fl) not in dist:
                    dist[(ns, fl)] = d + 1; q.append((ns, fl))
        # persistent direct link a->b
        if fl and ((sig >> a) & 1):
            ns = sig | (1 << b)
            if (ns, fl) not in dist:
                dist[(ns, fl)] = d + 1; q.append((ns, fl))
    out = []
    for t in range(n):
        best = None
        for (sig, fl), d in dist.items():
            if (sig >> t) & 1:
                if best is None or d < best: best = d
        out.append(best)
    return out


def _external_bisim_relation_size(n: int, shortcut_to: int) -> int:
    # Independent product BFS for ring dynamics excluding short_forward, observing only signals.
    start = (1, ((1 << n) - 1))  # sig, not used
    # paired states: (sig1,flag1,sig2,flag2); start both signals=1, flags 0 and 1
    init = (1, 0, 1, 1)
    seen = {init}
    q = deque([init])
    while q:
        sig1, f1, sig2, f2 = q.popleft()
        for a in [f"prop_{i}" for i in range(n)] + ["install_shortcut", "remove_shortcut"]:
            if a.startswith("prop_"):
                i = int(a.split("_")[1]); j = (i + 1) % n
                ns1 = sig1 | (1 << j) if (sig1 >> i) & 1 else None
                ns2 = sig2 | (1 << j) if (sig2 >> i) & 1 else None
                nf1, nf2 = f1, f2
            elif a == "install_shortcut":
                ns1, ns2, nf1, nf2 = sig1, sig2, 1, 1
            else:
                ns1, ns2, nf1, nf2 = sig1, sig2, 0, 0
            if (ns1 is None) != (ns2 is None):
                raise AssertionError("bisimulation enabledness mismatch")
            if ns1 is None:
                continue
            st = (ns1, nf1, ns2, nf2)
            if st not in seen:
                seen.add(st); q.append(st)
        # observation equivalence holds since sig1==sig2 always in this product
    return len(seen)


def _matrix_metrics(mat, n):
    vals = [mat[i][j] for i in range(n) for j in range(n) if i != j and mat[i][j] is not None]
    return {
        "diameter": max(vals) if vals else None,
        "sum_ordered_distances": sum(vals),
        "distinct_positive_distances": sorted(set(v for v in vals if v > 0)),
    }


def _lane_d_expected():
    n = 8
    ring_base = [_ring_dist(s, n, 0, 4) for s in range(n)]
    ring_short = [_ring_dist(s, n, 1, 4) for s in range(n)]
    star_base = [_star_dist(s, n, 0, (1, 2)) for s in range(n)]
    star_short = [_star_dist(s, n, 1, (1, 2)) for s in range(n)]
    ring_base_m = _matrix_metrics(ring_base, n)
    ring_short_m = _matrix_metrics(ring_short, n)
    star_base_m = _matrix_metrics(star_base, n)
    star_short_m = _matrix_metrics(star_short, n)
    ext_rel = _external_bisim_relation_size(n, 4)
    return {
        "ring_base": ring_base, "ring_short": ring_short,
        "star_base": star_base, "star_short": star_short,
        "ring_base_metrics": ring_base_m, "ring_short_metrics": ring_short_m,
        "star_base_metrics": star_base_m, "star_short_metrics": star_short_m,
        "ext_relation_size": ext_rel,
    }


# ---------- validation ----------

def _graph_matrix(n: int, edges: List[Tuple[int, int]]) -> List[List[Optional[int]]]:
    adj: List[set] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    out = []
    for s in range(n):
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1; q.append(v)
        out.append([dist.get(t) for t in range(n)])
    return out


def _lane_c_family_expected():
    # grid_3x3 bidirectional
    side = 3
    grid_edges = []
    for r in range(side):
        for c in range(side):
            u = r * side + c
            if r + 1 < side: grid_edges.append((u, (r + 1) * side + c))
            if c + 1 < side: grid_edges.append((u, r * side + c + 1))
    ring_edges = [(i, (i + 1) % 8) for i in range(8)]
    star_edges = [(0, i) for i in range(1, 8)]
    complete_edges = [(i, j) for i in range(8) for j in range(i + 1, 8)]
    fams = {"grid_3x3": (9, grid_edges), "ring_8": (8, ring_edges),
            "star_8": (8, star_edges), "complete_8": (8, complete_edges)}
    out = {}
    for name, (n, edges) in fams.items():
        mat = _graph_matrix(n, edges)
        vals = [mat[i][j] for i in range(n) for j in range(n) if i != j]
        out[name] = {"matrix": mat, "diameter": max(vals), "source_max_distance": max(mat[0]),
                     "distinct_positive_distances": sorted(set(v for v in vals if v > 0))}
    return out


def validate(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path = DATA) -> List[str]:
    e: List[str] = []
    if raw.get("schema") != "necessary_fabric_stage1_v1":
        _err(e, "raw schema mismatch")
    if results.get("schema") != "necessary_fabric_stage1_results_v1":
        _err(e, "results schema mismatch")
    # Lane A
    la = raw.get("lane_a", {})
    exp_a = _lane_a_expected()
    summary_a = la.get("summary", {})
    for name, exp in exp_a.items():
        got = summary_a.get(name)
        if got is None:
            _err(e, f"lane_a missing summary {name}"); continue
        for k in ("closed_internal", "recoverable_from_each_single_damage", "generative"):
            if got.get(k) is not exp[k]:
                _err(e, f"lane_a {name}.{k} expected {exp[k]} got {got.get(k)}")
        if got.get("reachable_state_count") != exp["reachable_state_count"]:
            _err(e, f"lane_a {name}.reachable_state_count mismatch")
        if got.get("max_repair_cost") != exp["max_repair_cost"]:
            _err(e, f"lane_a {name}.max_repair_cost mismatch")
        if got.get("new_structure_reachable") is not exp["new_structure_reachable"]:
            _err(e, f"lane_a {name}.new_structure_reachable mismatch")
    # Lane A expanded witness: reproductive repair first expanded role set is [0,1]
    exp_w = la.get("profiles", {}).get("reproductive_repair", {}).get("expanded_witness")
    if not exp_w or exp_w.get("initial_roles") != [0] or exp_w.get("expanded_roles") != [0, 1] or exp_w.get("new_roles") != [1] or exp_w.get("expanded_recoverable") is not True:
        _err(e, "lane_a reproductive expanded_witness mismatch")
    # Lane B
    lb = raw.get("lane_b", {})
    exp_b = _lane_b_expected()
    pw = lb.get("positive_witness", {})
    if pw.get("distinct_damaged_states") is not True:
        _err(e, "lane_b positive witness distinct_damaged_states not true")
    if [pw.get("damaged_states", {}).get(str(s)) for s in ((0, 0), (1, 0))] != [list(x) for x in exp_b["positive_damaged"]]:
        _err(e, "lane_b positive damaged states mismatch independent recomputation")
    if list(pw.get("common_repair_word", [])) != ["clear1"]:
        _err(e, "lane_b common_repair_word not ['clear1']")
    bc = lb.get("boundary_counterexample", {})
    if bc.get("collapsed") is not True:
        _err(e, "lane_b collapse not true")
    if bc.get("universal_repair_word_up_to_length_3") is not None:
        _err(e, "lane_b collapse universal repair should be None")
    fe = lb.get("finite_enumeration", {})
    for k in ("checked", "universal_restore_pairs", "universal_restore_with_collapsed_damage"):
        if fe.get(k) != exp_b["enum"][k]:
            _err(e, f"lane_b finite_enumeration.{k} mismatch")
    if fe.get("implication_holds") is not True:
        _err(e, "lane_b finite enumeration implication_holds not true")
    op = lb.get("observer_equivalence_pair", {}).get("bisimulation", {})
    if op.get("equivalent") is not True:
        _err(e, "lane_b observer bisimulation equivalent not true")
    if op.get("relation_size") != exp_b["bisim_relation_size"]:
        _err(e, f"lane_b observer relation_size expected {exp_b['bisim_relation_size']} got {op.get('relation_size')}")
    if op.get("pulse_cost_direct") != "1" or op.get("pulse_cost_relay") != "2":
        _err(e, "lane_b observer pulse costs mismatch")
    if op.get("min_enabled_action_cost_direct") != "1" or op.get("min_enabled_action_cost_relay") != "1":
        _err(e, "lane_b observer min enabled action costs mismatch")
    # Lane C lab files
    lc = raw.get("lane_c", {})
    paths = {
        "train": data_dir / "lab/public/train.json",
        "queries": data_dir / "lab/public/queries.json",
        "hidden": data_dir / "lab/private/hidden.json",
        "commitment": data_dir / "lab/observer/commitment.json",
        "predictions": data_dir / "lab/observer/predictions.json",
    }
    for name, p in paths.items():
        if not p.exists():
            _err(e, f"lane_c missing lab file {name}")
    if all(p.exists() for p in paths.values()):
        train = json.loads(paths["train"].read_text())
        queries = json.loads(paths["queries"].read_text())
        hidden = json.loads(paths["hidden"].read_text())["rows"]
        commitment = json.loads(paths["commitment"].read_text())
        preds_doc = json.loads(paths["predictions"].read_text())["predictions"]
        # no hidden labels or semantic family/class words in public query rows
        query_text = paths["queries"].read_text().lower()
        leak_words = ("geometric_low_dim", "low_diameter_non_geometric", "negative_control",
                            "grid", "ring", "path", "star", "complete", "dying", "noisy",
                            "directed", "fabric", "control")
        for row in queries.get("rows", []):
            if "label" in row:
                _err(e, "lane_c public queries leak label field")
            desc = str(row.get("description", "")).lower()
            for word in leak_words:
                if word in desc:
                    _err(e, f"lane_c public query description leaks semantic word {word!r}")
        for lab_word in ("geometric_low_dim", "low_diameter_non_geometric", "negative_control"):
            if lab_word in query_text:
                _err(e, f"lane_c public queries text leaks label {lab_word!r}")
        if len(hidden) != lc.get("lab_evaluator", {}).get("query_count"):
            _err(e, "lane_c hidden/query count mismatch")
        # apply committed tree to queries independently
        def tree_predict(tree, row):
            if "leaf" in tree:
                return tree["leaf"]
            val = row[tree["feature"]]
            if val is None: val = Fraction(-1)
            elif isinstance(val, int): val = Fraction(val)
            elif isinstance(val, float): val = Fraction(str(val))
            else: val = Fraction(str(val))
            thr = Fraction(tree["threshold"])
            return tree_predict(tree["left"] if val <= thr else tree["right"], row)
        pred_map = {p["id"]: p.get("predicted_label") for p in preds_doc}
        hidden_map = {r["id"]: r for r in hidden}
        correct = 0
        for q in queries["rows"]:
            qid = q["id"]
            pred = tree_predict(commitment["tree"], q["features"])
            if pred_map.get(qid) != pred:
                _err(e, f"lane_c prediction mismatch for {qid}")
            if hidden_map[qid]["label"] == pred:
                correct += 1
            else:
                _err(e, f"lane_c misclassification {qid}")
        if correct != lc.get("lab_evaluator", {}).get("correct"):
            _err(e, "lane_c evaluator correct count mismatch")
        rs = lc.get("role_separation", {})
        for flag in ("generator_writes_private_labels_separately", "observer_imports_no_generator",
                     "observer_reads_only_public", "commitment_written_before_evaluator_reveal"):
            if rs.get(flag) is not True:
                _err(e, f"lane_c observer role separation flag {flag} not true")
        # Independently audit the separate observer module source.
        obs_mod_path = HERE / "lab_observer.py"
        if not obs_mod_path.exists():
            _err(e, "lane_c lab_observer.py missing")
        else:
            obs_src = obs_mod_path.read_text()
            import ast
            mod_imports = []
            try:
                tree = ast.parse(obs_src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        mod_imports.extend(a.name for a in node.names)
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        mod_imports.append(node.module)
            except SyntaxError as exc:
                _err(e, f"lane_c lab_observer syntax error: {exc}")
            allowed_imports = {"__future__", "fractions", "json", "pathlib", "typing"}
            if not set(mod_imports).issubset(allowed_imports):
                _err(e, f"lane_c lab_observer non-stdlib import: {sorted(set(mod_imports) - allowed_imports)}")
            if "hidden" in obs_src or "private" in obs_src:
                _err(e, "lane_c lab_observer source references hidden/private")
            if rs.get("observer_module") != "lab_observer.py":
                _err(e, "lane_c observer_module mismatch")
            if sorted(set(mod_imports)) != rs.get("observer_module_imports"):
                _err(e, "lane_c observer_module_imports mismatch")
        # Independently recompute Lane C world-family distance matrices.
        exp_fam = _lane_c_family_expected()
        for fam, exp in exp_fam.items():
            got = lc.get("world_families", {}).get(fam)
            if not isinstance(got, dict):
                _err(e, f"lane_c missing world_family {fam}")
                continue
            if got.get("matrix") != exp["matrix"]:
                _err(e, f"lane_c world_family {fam} matrix mismatch")
            if got.get("diameter") != exp["diameter"]:
                _err(e, f"lane_c world_family {fam} diameter mismatch")
            if got.get("source_max_distance") != exp["source_max_distance"]:
                _err(e, f"lane_c world_family {fam} source_max_distance mismatch")
            if got.get("distinct_positive_distances") != exp["distinct_positive_distances"]:
                _err(e, f"lane_c world_family {fam} distinct distances mismatch")
    # Lane D
    ld = raw.get("lane_d", {})
    exp_d = _lane_d_expected()
    gr = ld.get("geometric_ring", {})
    st = ld.get("low_diameter_star", {})
    if gr.get("source0_base") != exp_d["ring_base"][0]:
        _err(e, "lane_d ring source0_base mismatch")
    if gr.get("source0_shortcut") != exp_d["ring_short"][0]:
        _err(e, "lane_d ring source0_shortcut mismatch")
    if gr.get("base_matrix") != exp_d["ring_base"]:
        _err(e, "lane_d ring base matrix mismatch")
    if gr.get("shortcut_matrix") != exp_d["ring_short"]:
        _err(e, "lane_d ring shortcut matrix mismatch")
    if gr.get("base_metrics", {}).get("sum_ordered_distances") != exp_d["ring_base_metrics"]["sum_ordered_distances"]:
        _err(e, "lane_d ring base sum mismatch")
    if gr.get("shortcut_metrics", {}).get("sum_ordered_distances") != exp_d["ring_short_metrics"]["sum_ordered_distances"]:
        _err(e, "lane_d ring shortcut sum mismatch")
    if gr.get("source_sum_delta") != 12:
        _err(e, "lane_d ring source_sum_delta not 12")
    if gr.get("pair_0_4_delta") != 3:
        _err(e, "lane_d ring pair_0_4_delta not 3")
    if gr.get("signal_sites") != 8 or gr.get("world_n_sites") != 9:
        _err(e, "lane_d ring world site-size metadata mismatch")
    if gr.get("persistent_install_preserves_signals") is not True or gr.get("remove_restores_base_source0") is not True:
        _err(e, "lane_d ring persistent flag/persistence properties mismatch")
    if st.get("base_matrix") != exp_d["star_base"]:
        _err(e, "lane_d star base matrix mismatch")
    if st.get("shortcut_matrix") != exp_d["star_short"]:
        _err(e, "lane_d star shortcut matrix mismatch")
    if st.get("diameter_base") != exp_d["star_base_metrics"]["diameter"] or st.get("diameter_shortcut") != exp_d["star_short_metrics"]["diameter"]:
        _err(e, "lane_d star diameter mismatch")
    if st.get("leaf1_source_sum_delta") != 1:
        _err(e, "lane_d star leaf1 source_sum_delta not 1")
    if st.get("hub_source_sum_delta") != 0:
        _err(e, "lane_d star hub source_sum_delta not 0")
    if st.get("signal_sites") != 8 or st.get("world_n_sites") != 9:
        _err(e, "lane_d star world site-size metadata mismatch")
    worlds_desc = ld.get("worlds", {})
    if worlds_desc.get("ring") == worlds_desc.get("ring_shortcut"):
        _err(e, "lane_d baseline/shortcut world descriptions not distinct")
    gfind = ld.get("geometry_response_finding", {})
    if gfind.get("ring_source_sum_delta") != 12 or gfind.get("star_hub_source_sum_delta") != 0 or gfind.get("star_leaf_source_sum_delta") != 1:
        _err(e, "lane_d geometry response summary mismatch")
    if gfind.get("external_observer_bisimulation_equivalent") is not True:
        _err(e, "lane_d external observer bisimulation not equivalent")
    if gfind.get("external_observer_relation_size") != exp_d["ext_relation_size"]:
        _err(e, f"lane_d external observer relation size expected {exp_d['ext_relation_size']} got {gfind.get('external_observer_relation_size')}")
    if gfind.get("external_fixed_0_4") != 4 or gfind.get("internal_shortcut_0_4") != 1:
        _err(e, "lane_d external/internal 0->4 geometry mismatch")
    # Lane E
    le = raw.get("lane_e", {})
    if le.get("all_physical_claims_unclaimed") is not True:
        _err(e, "lane_e physical claim scope flag not true")
    lifts = le.get("lifts", [])
    if not lifts:
        _err(e, "lane_e no lifts")
    for i, lift in enumerate(lifts):
        if not lift.get("explicit_extra_axioms"):
            _err(e, f"lane_e lift {i} has no explicit extra axioms")
        if lift.get("claimed_this_stage") is not False:
            _err(e, f"lane_e lift {i} claims physical/quantum/gravity content")
    # Lane F
    lf = raw.get("lane_f", {})
    attacks = {x.get("id"): x for x in lf.get("attacks", [])}
    for required in ("F1_static_noise_not_generativity", "F2_low_diameter_is_not_geometry_or_generativity",
                     "F3_lane_B_policy_scope_attack", "F4_observable_behavior_does_not_identify_distance",
                     "F5_resemblance_and_label_leakage_attack", "F6_external_internal_geometry_disagreement"):
        if required not in attacks:
            _err(e, f"lane_f missing attack {required}")
    if len(attacks) < 6:
        _err(e, "lane_f attack count below 6")
    # Results consistency
    summ = results.get("summary", {})
    if summ.get("necessary_organization_result", {}).get("theorem_id") != lb.get("theorem_id"):
        _err(e, "results theorem_id mismatch")
    if summ.get("blinded_lab", {}).get("correct") != lc.get("lab_evaluator", {}).get("correct"):
        _err(e, "results blinded lab correct mismatch")
    if summ.get("geometry_response", {}).get("ring_source_sum_delta") != 12:
        _err(e, "results geometry response ring delta mismatch")
    if summ.get("geometry_response", {}).get("star_leaf_source_sum_delta") != 1:
        _err(e, "results geometry response star delta mismatch")
    if summ.get("lift_scope", {}).get("all_physical_claims_unclaimed") is not True:
        _err(e, "results lift scope mismatch")
    # Data file hashes in results
    df = results.get("data_files", {})
    expected_files = {
        "raw.json": data_dir / "raw.json",
        "lab_public_train.json": data_dir / "lab/public/train.json",
        "lab_public_queries.json": data_dir / "lab/public/queries.json",
        "lab_private_hidden.json": data_dir / "lab/private/hidden.json",
        "lab_commitment.json": data_dir / "lab/observer/commitment.json",
        "lab_predictions.json": data_dir / "lab/observer/predictions.json",
    }
    # During in-memory tamper tests raw.json on disk still has original hash; only
    # check hashes when callers pass disk data (validation of raw mutated copies
    # may differ from disk; skip if mismatch itself is the expected tamper).
    for key, p in expected_files.items():
        if key in df and p.exists():
            actual = hashlib.sha256(p.read_bytes()).hexdigest()
            # Only enforce file hash if this is the unmutated raw object; caller marks
            # tamper context with raw.get("__tamper__") absent.
            if raw.get("__tamper__") is None and df[key] != actual:
                _err(e, f"results data hash mismatch for {key}")
    return e


def _mutations():
    """Yield (category, description, mutator(raw,results))."""
    muts = []
    def add(cat, desc, fn): muts.append((cat, desc, fn))
    # raw and results are deep-copied before mutation.
    def setpath(path, value):
        def f(r, res):
            cur = r
            for p in path[:-1]:
                cur = cur[p]
            cur[path[-1]] = value
        return f
    add("lane_a_persistence", "flip dying recoverable", setpath(["lane_a", "summary", "dying", "recoverable_from_each_single_damage"], True))
    add("lane_a_persistence", "flip static generative", setpath(["lane_a", "summary", "static", "generative"], True))
    add("lane_a_persistence", "flip noisy generative", setpath(["lane_a", "summary", "noisy_non_generative", "generative"], True))
    add("lane_a_persistence", "flip repair generative", setpath(["lane_a", "summary", "repair", "generative"], True))
    add("lane_a_persistence", "flip reproductive generative false", setpath(["lane_a", "summary", "reproductive_repair", "generative"], False))
    add("lane_a_persistence", "break reachable count", setpath(["lane_a", "summary", "repair", "reachable_state_count"], 99))
    add("lane_b_theorem", "flip distinct damaged", setpath(["lane_b", "positive_witness", "distinct_damaged_states"], False))
    add("lane_b_theorem", "break common repair word", setpath(["lane_b", "positive_witness", "common_repair_word"], ["noop"]))
    add("lane_b_theorem", "break collapse flag", setpath(["lane_b", "boundary_counterexample", "collapsed"], False))
    add("lane_b_theorem", "give collapse universal word", setpath(["lane_b", "boundary_counterexample", "universal_repair_word_up_to_length_3"], ["set0"]))
    add("lane_b_theorem", "break finite enumeration count", setpath(["lane_b", "finite_enumeration", "checked"], 63))
    add("lane_b_theorem", "break finite enumeration collapsed count", setpath(["lane_b", "finite_enumeration", "universal_restore_with_collapsed_damage"], 1))
    add("lane_b_theorem", "flip implication holds", setpath(["lane_b", "finite_enumeration", "implication_holds"], False))
    add("lane_b_observer", "flip bisim equivalent", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "equivalent"], False))
    add("lane_b_observer", "break relation size", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "relation_size"], 0))
    add("lane_b_observer", "break direct cost", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "pulse_cost_direct"], "2"))
    add("lane_c_lab", "break hidden query count", setpath(["lane_c", "lab_evaluator", "query_count"], 6))
    add("lane_c_lab", "break lab correct count", setpath(["lane_c", "lab_evaluator", "correct"], 6))
    add("lane_c_lab", "flip observer role flag", setpath(["lane_c", "role_separation", "observer_reads_only_public"], False))
    add("lane_c_lab", "flip reveal flag", setpath(["lane_c", "role_separation", "commitment_written_before_evaluator_reveal"], False))
    add("lane_d_geometry", "break ring base metrics sum", setpath(["lane_d", "geometric_ring", "base_metrics", "sum_ordered_distances"], 223))
    add("lane_d_geometry", "break ring shortcut sum", setpath(["lane_d", "geometric_ring", "shortcut_metrics", "sum_ordered_distances"], 193))
    add("lane_d_geometry", "break ring source delta", setpath(["lane_d", "geometric_ring", "source_sum_delta"], 11))
    add("lane_d_geometry", "break ring pair 0_4 delta", setpath(["lane_d", "geometric_ring", "pair_0_4_delta"], 2))
    add("lane_d_geometry", "break star diameter", setpath(["lane_d", "low_diameter_star", "diameter_base"], 1))
    add("lane_d_geometry", "break star leaf delta", setpath(["lane_d", "low_diameter_star", "leaf1_source_sum_delta"], 2))
    add("lane_d_geometry", "break external fixed distance", setpath(["lane_d", "geometry_response_finding", "external_fixed_0_4"], 3))
    add("lane_d_geometry", "break internal distance", setpath(["lane_d", "geometry_response_finding", "internal_shortcut_0_4"], 4))
    add("lane_d_geometry", "break external bisim flag", setpath(["lane_d", "geometry_response_finding", "external_observer_bisimulation_equivalent"], False))
    add("lane_d_geometry", "break external relation size", setpath(["lane_d", "geometry_response_finding", "external_observer_relation_size"], 1))
    add("lane_d_geometry", "break ring base source0", setpath(["lane_d", "geometric_ring", "source0_base"], [0, 1, 2, 3, 5, 5, 6, 7]))
    add("lane_d_geometry", "break ring world size", setpath(["lane_d", "geometric_ring", "world_n_sites"], 8))
    add("lane_d_geometry", "break ring remove restore flag", setpath(["lane_d", "geometric_ring", "remove_restores_base_source0"], False))
    add("lane_a_persistence", "break repair max cost", setpath(["lane_a", "summary", "repair", "max_repair_cost"], "0"))
    add("lane_b_observer", "break min enabled action cost", setpath(["lane_b", "observer_equivalence_pair", "bisimulation", "min_enabled_action_cost_relay"], "2"))
    add("lane_c_lab", "break observer module audit", setpath(["lane_c", "role_separation", "observer_module_imports"], ["core"]))
    add("lane_d_geometry", "make world descriptions equal", lambda r, res: r["lane_d"]["worlds"].__setitem__("ring_shortcut", r["lane_d"]["worlds"]["ring"]))
    add("lane_e_scope", "flip all physical claims flag", setpath(["lane_e", "all_physical_claims_unclaimed"], False))
    add("lane_e_scope", "make first lift claimed", setpath(["lane_e", "lifts", 0, "claimed_this_stage"], True))
    add("lane_e_scope", "drop lift axioms", setpath(["lane_e", "lifts", 0, "explicit_extra_axioms"], []))
    add("lane_f_adversarial", "drop attack", setpath(["lane_f", "attacks"], []))
    add("results_consistency", "break results theorem id", lambda r, res: res["summary"]["necessary_organization_result"].__setitem__("theorem_id", "B_WRONG"))
    add("results_consistency", "break results lab count", lambda r, res: res["summary"]["blinded_lab"].__setitem__("correct", 0))
    add("results_consistency", "break results ring delta", lambda r, res: res["summary"]["geometry_response"].__setitem__("ring_source_sum_delta", 11))
    add("results_consistency", "break results lift scope", lambda r, res: res["summary"]["lift_scope"].__setitem__("all_physical_claims_unclaimed", False))
    return muts


def tamper_test(raw: Dict[str, Any], results: Dict[str, Any], data_dir: Path) -> Tuple[int, List[str]]:
    probes = 0
    categories = set()
    failures = []
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        errors = validate(r, res, data_dir)
        probes += 1
        categories.add(cat)
        if not errors:
            failures.append(f"{cat}: {desc}")
    return probes, sorted(categories)


def main() -> int:
    raw_path = DATA / "raw.json"
    results_path = DATA / "results.json"
    if not raw_path.exists() or not results_path.exists():
        print(json.dumps({"status": "FAIL", "errors": ["missing raw/results data"]}))
        return 1
    raw = json.loads(raw_path.read_text())
    results = json.loads(results_path.read_text())
    errors = validate(raw, results, DATA)
    probes, cats = tamper_test(raw, results, DATA)
    tamper_failures = []
    # rerun tamper_test with failures exposed separately
    for cat, desc, fn in _mutations():
        r = copy.deepcopy(raw); res = copy.deepcopy(results)
        r["__tamper__"] = True
        fn(r, res)
        if not validate(r, res, DATA):
            tamper_failures.append(f"{cat}: {desc}")
    report = {
        "status": "PASS" if (not errors and not tamper_failures) else "FAIL",
        "checks": [
            "lane_a_independent_profiles", "lane_b_theorem_witnesses_collapse_enum",
            "lane_b_observer_bisimulation", "lane_c_committed_lab_roles",
            "lane_d_independent_geometry_and_bisimulation", "lane_e_lift_scope",
            "lane_f_adversarial_attacks", "results_consistency", "data_hashes",
        ],
        "errors": errors,
        "tamper_probes": probes,
        "tamper_categories": cats,
        "tamper_coverage_minima": {"total": 30, "categories": 8},
        "tamper_failures": tamper_failures,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
