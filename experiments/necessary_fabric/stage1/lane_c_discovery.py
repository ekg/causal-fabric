"""Lane C2: diverse local-rule discovery lab with held-out rule families.

Generator builds exact finite local-event worlds from multiple Boolean local
rule families on geometric and non-geometric low-diameter fabrics, writes only
public transition tables (no rule/fabric names, no labels) plus separate private
evaluation labels, disjoint observer discovers persistent organizations and
commits predictions before evaluator reveal.
"""
from __future__ import annotations
from collections import deque
from fractions import Fraction
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from core import Event, World, apply_action
import lab_observer_discovery


def _fabric_graph(name: str) -> Tuple[int, List[List[int]], str]:
    if name == "cycle5":
        n = 5
        edges = [(i, (i + 1) % n) for i in range(n)]
        cls = "geometric_low_dim"
    elif name == "path5":
        n = 5
        edges = [(i, i + 1) for i in range(4)]
        cls = "geometric_low_dim"
    elif name == "grid2x3":
        n = 6
        edges = []
        for r in range(2):
            for c in range(3):
                u = r * 3 + c
                if r + 1 < 2:
                    edges.append((u, (r + 1) * 3 + c))
                if c + 1 < 3:
                    edges.append((u, r * 3 + c + 1))
        cls = "geometric_low_dim"
    elif name == "star5":
        n = 5
        edges = [(0, i) for i in range(1, n)]
        cls = "low_diameter_non_geometric"
    elif name == "complete5":
        n = 5
        edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
        cls = "low_diameter_non_geometric"
    else:
        raise ValueError(name)
    neighbors: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        neighbors[u].append(v)
        neighbors[v].append(u)
    for i in range(n):
        neighbors[i] = sorted(neighbors[i])
    return n, neighbors, cls


def rule_world(fabric: str, rule: str) -> World:
    n, neighbors, _cls = _fabric_graph(fabric)
    events: Dict[str, Event] = {}
    for i in range(n):
        nb = tuple(neighbors[i])
        writes = i
        if rule == "const0":
            ev = Event(f"update_{i}", (), writes, lambda reads, old: 0)
        elif rule == "const1":
            ev = Event(f"update_{i}", (), writes, lambda reads, old: 1)
        elif rule == "identity":
            ev = Event(f"update_{i}", (), writes, lambda reads, old: old)
        elif rule == "copy":
            first = nb[0] if nb else i
            ev = Event(f"update_{i}", (first,), writes, lambda reads, old: reads[0])
        elif rule == "or":
            ev = Event(f"update_{i}", nb, writes, lambda reads, old: 1 if any(v == 1 for v in reads) else 0)
        elif rule == "xor":
            ev = Event(f"update_{i}", nb, writes, lambda reads, old: sum(1 for v in reads if v == 1) % 2)
        elif rule == "majority":
            k = len(nb)
            ev = Event(f"update_{i}", nb, writes, lambda reads, old, kk=k: 1 if (kk > 0 and sum(1 for v in reads if v == 1) * 2 > kk) else 0)
        else:
            raise ValueError(rule)
        events[ev.name] = ev
    initial = tuple(1 if i == 0 else 0 for i in range(n))
    return World(n=n, initial=initial, events=events, description=f"fabric={fabric} rule={rule}")


def _public_world(w: World, wid: str) -> Dict[str, Any]:
    actions = w.actions()
    # BFS reachable states; map states to deterministic indices (initial first).
    states = [w.initial]
    idx = {w.initial: 0}
    q = deque([w.initial])
    while q:
        st = q.popleft()
        for a in actions:
            nxt = apply_action(w, st, a)
            if nxt is not None and nxt not in idx:
                idx[nxt] = len(states)
                states.append(nxt)
                q.append(nxt)
    transitions = []
    for st in states:
        row = []
        for a in actions:
            nxt = apply_action(w, st, a)
            row.append(None if nxt is None else idx[nxt])
        transitions.append(row)
    return {
        "id": wid,
        "n": w.n,
        "action_count": len(actions),
        "initial_index": 0,
        "states": [list(s) for s in states],
        "transitions": transitions,
    }


def _truth_profile(w: World) -> Dict[str, Any]:
    """Independent brute-force reachability/SCC ground truth for the generator."""
    actions = w.actions()
    states = [w.initial]
    idx = {w.initial: 0}
    q = deque([w.initial])
    while q:
        st = q.popleft()
        for a in actions:
            nxt = apply_action(w, st, a)
            if nxt is not None and nxt not in idx:
                idx[nxt] = len(states)
                states.append(nxt)
                q.append(nxt)
    m = len(states)
    adj = [[False] * m for _ in range(m)]
    for i, st in enumerate(states):
        for a in actions:
            nxt = apply_action(w, st, a)
            if nxt is not None:
                adj[i][idx[nxt]] = True
    # Transitive closure (Floyd-Warshall) and mutual reachability classes.
    reach = [[adj[i][j] or i == j for j in range(m)] for i in range(m)]
    for k in range(m):
        for i in range(m):
            if reach[i][k]:
                rowi = reach[i]; rowk = reach[k]
                for j in range(m):
                    if rowk[j]:
                        rowi[j] = True
    comps = []
    assigned = [False] * m
    for i in range(m):
        if assigned[i]:
            continue
        comp = [j for j in range(m) if reach[i][j] and reach[j][i]]
        for j in comp:
            assigned[j] = True
        comps.append(sorted(comp))
    terminal = []
    for comp in comps:
        closed = True
        for i in comp:
            for j in range(m):
                if reach_adj := adj[i][j]:
                    if j not in comp:
                        closed = False
                        break
            if not closed:
                break
        if closed:
            terminal.append(comp)
    recs = []
    n = w.n
    for comp in terminal:
        comp_states = [states[i] for i in comp]
        core = [s for s in range(n) if all(st[s] == 1 for st in comp_states)]
        counts = [sum(st) for st in comp_states]
        recs.append({
            "size": len(comp), "core_sites": core, "core_size": len(core),
            "min_active": min(counts), "max_active": max(counts),
            "states": [list(st) for st in comp_states],
        })
    recs.sort(key=lambda r: (-r["max_active"], -r["core_size"], -r["size"], r["states"]))
    initial_active = sum(w.initial)
    persistent = any(r["core_size"] > 0 for r in recs)
    generative = any(r["core_size"] > 0 and r["max_active"] > initial_active for r in recs)
    return {
        "reachable_state_count": len(states),
        "terminal_scc_count": len(terminal),
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "initial_active": initial_active,
        "max_terminal_active": max((r["max_active"] for r in recs), default=0),
        "max_terminal_core_size": max((r["core_size"] for r in recs), default=0),
        "witness_terminal_scc": recs[0] if recs else None,
    }


def _observer_source_audit() -> Dict[str, Any]:
    import ast
    p = Path(__file__).resolve().parent / "lab_observer_discovery.py"
    text = p.read_text()
    tree = ast.parse(text)
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    forbidden = {"core", "lane_c", "lane_c_discovery", "lane_d", "run_all", "verifier"}
    public_only = ("hidden" not in text and "private" not in text and not (set(imports) & forbidden))
    return {"observer_module": "lab_observer_discovery.py", "imports": sorted(set(imports)), "public_only_source": public_only}


def generate_lab(public_dir: Path, private_dir: Path) -> Dict[str, Any]:
    public_dir.mkdir(parents=True, exist_ok=True)
    private_dir.mkdir(parents=True, exist_ok=True)
    fabrics_geo = ["cycle5", "path5", "grid2x3"]
    fabrics_low = ["star5", "complete5"]
    fabrics = fabrics_geo + fabrics_low
    train_rules = ["const0", "const1", "identity", "copy", "or"]
    heldout_rules = ["xor", "majority"]
    train_worlds = []
    query_worlds = []
    hidden_rows = []
    wid = 0
    for fabric in fabrics:
        for rule in train_rules:
            w = rule_world(fabric, rule)
            pw = _public_world(w, f"train_world_{wid}")
            wid += 1
            train_worlds.append(pw)
    for fabric in fabrics:
        for rule in heldout_rules:
            w = rule_world(fabric, rule)
            qid = f"query_world_{wid}"
            wid += 1
            query_worlds.append(_public_world(w, qid))
            truth = _truth_profile(w)
            hidden_rows.append({
                "id": qid,
                "fabric": fabric,
                "fabric_class": next(
                    "geometric_low_dim" if fabric in fabrics_geo else "low_diameter_non_geometric"
                    for _ in [0]
                ),
                "rule_family": rule,
                "heldout_rule_family": True,
                "truth": truth,
            })
    (public_dir / "train.json").write_text(json.dumps({"worlds": train_worlds}, indent=2, sort_keys=True) + "\n")
    (public_dir / "queries.json").write_text(json.dumps({"worlds": query_worlds}, indent=2, sort_keys=True) + "\n")
    (private_dir / "hidden.json").write_text(json.dumps({"rows": hidden_rows}, indent=2, sort_keys=True) + "\n")
    return {
        "train_world_count": len(train_worlds),
        "query_world_count": len(query_worlds),
        "fabric_families": {"geometric_low_dim": fabrics_geo, "low_diameter_non_geometric": fabrics_low},
        "train_rule_families": train_rules,
        "heldout_rule_families": heldout_rules,
        "public_files": ["train.json", "queries.json"],
        "private_file": "hidden.json",
    }


def observer_commit(public_dir: Path, out_dir: Path) -> Dict[str, Any]:
    return lab_observer_discovery.observer_commit(public_dir, out_dir)


def evaluate_lab(private_dir: Path, observer_dir: Path, gen_info: Dict[str, Any]) -> Dict[str, Any]:
    cpath = observer_dir / "commitment.json"
    ppath = observer_dir / "predictions.json"
    if not cpath.exists() or not ppath.exists():
        raise RuntimeError("observer predictions not committed before reveal")
    hidden_rows = json.loads((private_dir / "hidden.json").read_text())["rows"]
    preds = {p["id"]: p for p in json.loads(ppath.read_text())["predictions"]}
    records = []
    counts = {"persistent_correct": 0, "generative_correct": 0, "core_size_correct": 0, "max_active_correct": 0,
              "persistent_total": 0, "generative_total": 0}
    by_rule: Dict[str, Dict[str, Any]] = {}
    by_class: Dict[str, Dict[str, Any]] = {}
    for h in sorted(hidden_rows, key=lambda r: r["id"]):
        qid = h["id"]
        p = preds.get(qid)
        t = h["truth"]
        if p is None:
            records.append({"id": qid, "missing_prediction": True, "fabric": h["fabric"], "rule_family": h["rule_family"]})
            continue
        rec = {
            "id": qid, "fabric": h["fabric"], "fabric_class": h["fabric_class"],
            "rule_family": h["rule_family"],
            "pred_persistent_org": p["persistent_org"], "truth_persistent_org": t["persistent_org"],
            "pred_generative": p["generative"], "truth_generative": t["generative"],
            "pred_core_size": p["max_terminal_core_size"], "truth_core_size": t["max_terminal_core_size"],
            "pred_max_active": p["max_terminal_active"], "truth_max_active": t["max_terminal_active"],
            "pred_terminal_scc_count": p["terminal_scc_count"], "truth_terminal_scc_count": t["terminal_scc_count"],
        }
        rec["persistent_match"] = rec["pred_persistent_org"] == rec["truth_persistent_org"]
        rec["generative_match"] = rec["pred_generative"] == rec["truth_generative"]
        rec["core_match"] = rec["pred_core_size"] == rec["truth_core_size"]
        rec["max_active_match"] = rec["pred_max_active"] == rec["truth_max_active"]
        records.append(rec)
        counts["persistent_total"] += 1
        counts["generative_total"] += 1
        counts["persistent_correct"] += int(rec["persistent_match"])
        counts["generative_correct"] += int(rec["generative_match"])
        counts["core_size_correct"] += int(rec["core_match"])
        counts["max_active_correct"] += int(rec["max_active_match"])
        for bucket, key in ((by_rule, h["rule_family"]), (by_class, h["fabric_class"])):
            b = bucket.setdefault(key, {"count": 0, "persistent_true": 0, "generative_true": 0,
                                        "persistent_correct": 0, "generative_correct": 0,
                                        "max_active_values": []})
            b["count"] += 1
            b["persistent_true"] += int(t["persistent_org"])
            b["generative_true"] += int(t["generative"])
            b["persistent_correct"] += int(rec["persistent_match"])
            b["generative_correct"] += int(rec["generative_match"])
            b["max_active_values"].append(t["max_terminal_active"])
    n = len(records)
    mismatches = [r for r in records if not (r.get("persistent_match") and r.get("generative_match") and r.get("core_match") and r.get("max_active_match"))]
    return {
        "query_count": n,
        "persistent_correct": counts["persistent_correct"],
        "persistent_total": counts["persistent_total"],
        "generative_correct": counts["generative_correct"],
        "generative_total": counts["generative_total"],
        "core_size_correct": counts["core_size_correct"],
        "max_active_correct": counts["max_active_correct"],
        "exact_all_metrics": (counts["persistent_correct"] == n and counts["generative_correct"] == n and
                              counts["core_size_correct"] == n and counts["max_active_correct"] == n),
        "mismatches": mismatches,
        "by_heldout_rule": by_rule,
        "by_fabric_class": by_class,
        "records": records,
        "reveal_after_commitment": True,
    }


def build_lane(data_dir: Path) -> Dict[str, Any]:
    base = data_dir / "lab_discovery"
    public = base / "public"
    private = base / "private"
    obs = base / "observer"
    gen = generate_lab(public, private)
    oc = observer_commit(public, obs)
    ev = evaluate_lab(private, obs, gen)
    audit = _observer_source_audit()
    role_sep = {
        "generator_writes_evaluation_labels_separately": bool((private / "hidden.json").exists()),
        "observer_imports_no_generator": bool(audit["public_only_source"]),
        "observer_reads_only_public": bool(audit["public_only_source"]),
        "commitment_written_before_evaluator_reveal": bool(ev["reveal_after_commitment"]),
        "observer_module": audit["observer_module"],
        "observer_module_imports": audit["imports"],
    }
    return {
        "lane": "C2_diverse_rule_family_discovery",
        "rule_families": {"train": gen["train_rule_families"], "heldout": gen["heldout_rule_families"]},
        "fabric_families": gen["fabric_families"],
        "generator": gen,
        "observer": oc,
        "evaluator": ev,
        "role_separation": role_sep,
        "discovery_summary": {
            "query_count": ev["query_count"],
            "persistent_correct": ev["persistent_correct"],
            "generative_correct": ev["generative_correct"],
            "core_size_correct": ev["core_size_correct"],
            "max_active_correct": ev["max_active_correct"],
            "exact_all_metrics": ev["exact_all_metrics"],
            "mismatch_count": len(ev["mismatches"]),
            "heldout_rules": gen["heldout_rule_families"],
            "by_rule": ev["by_heldout_rule"],
            "by_fabric_class": ev["by_fabric_class"],
        },
        "scope": "Finite exact async local-rule worlds n<=6; organizational discovery is terminal-SCC core/max active support, not universal emergence or ontology.",
        "lesson": "Diverse nontrivial rule families on geometric vs low-diameter fabrics are analyzed from public transition tables only; held-out xor/majority rule families are discovered and compared without rule/fabric labels.",
    }
