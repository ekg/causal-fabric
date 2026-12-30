"""Lane C: diverse computational worlds, geometric vs low-diameter comparison,
and a small disjoint generator/observer/evaluator blinded lab.

All worlds are finite asynchronous local-event signal fabrics.  The observer
never reads hidden labels or private generator files; it fits a deterministic
depth-2 decision tree on the public training table, commits predictions and the
committed rule before the evaluator reveals the hidden query labels.
"""
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
import json
from typing import Any, Dict, List, Tuple

from core import Event, World, shortest_event_paths
import lab_observer


def _const(v: Any):
    return lambda reads, old: v


def _set_from_read(reads: Tuple[Any, ...], old: Any) -> Any:
    return reads[0] if reads[0] == 1 else None


def _toggle():
    return lambda reads, old: 1 - old


def _edge_event(name: str, src: int, dst: int) -> Event:
    return Event(name, (src,), dst, _set_from_read)


def grid_signal_world(side: int) -> World:
    n = side * side
    events: Dict[str, Event] = {}
    idx = lambda r, c: r * side + c
    for r in range(side):
        for c in range(side):
            u = idx(r, c)
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < side and 0 <= cc < side:
                    v = idx(rr, cc)
                    events[f"p_{u}_{v}"] = _edge_event(f"p_{u}_{v}", u, v)
    initial = tuple(1 if i == 0 else 0 for i in range(n))
    w = World(n=n, initial=initial, events=events, description=f"{side}x{side} bidirectional grid signal fabric")
    w.active_roles = tuple(range(n))  # type: ignore[attr-defined]
    return w


def ring_signal_world(n: int, bidirectional: bool = True) -> World:
    events: Dict[str, Event] = {}
    for i in range(n):
        j = (i + 1) % n
        events[f"p_{i}_{j}"] = _edge_event(f"p_{i}_{j}", i, j)
        if bidirectional:
            events[f"p_{j}_{i}"] = _edge_event(f"p_{j}_{i}", j, i)
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"ring n={n} bidirectional local signal fabric")
    w.active_roles = tuple(range(n))  # type: ignore[attr-defined]
    return w


def path_signal_world(n: int) -> World:
    events = {f"p_{i}_{i+1}": _edge_event(f"p_{i}_{i+1}", i, i + 1) for i in range(n - 1)}
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"path n={n} directed local signal fabric")
    w.active_roles = tuple(range(n))  # type: ignore[attr-defined]
    return w


def star_signal_world(n: int) -> World:
    events: Dict[str, Event] = {}
    for i in range(1, n):
        events[f"down_{i}"] = _edge_event(f"down_{i}", 0, i)
        events[f"up_{i}"] = _edge_event(f"up_{i}", i, 0)
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"star n={n} hub-and-spoke low-diameter fabric")
    w.active_roles = tuple(range(n))  # type: ignore[attr-defined]
    return w


def complete_signal_world(n: int) -> World:
    events = {}
    for i in range(n):
        for j in range(n):
            if i != j:
                events[f"p_{i}_{j}"] = _edge_event(f"p_{i}_{j}", i, j)
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"complete n={n} low-diameter broadcast-like fabric")
    w.active_roles = tuple(range(n))  # type: ignore[attr-defined]
    return w


def dying_control_world(n: int) -> World:
    events = {f"die_{i}": Event(f"die_{i}", (), i, _const(0)) for i in range(n)}
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"dying control n={n}: active marker can only vanish")
    w.active_roles = (0,)  # type: ignore[attr-defined]
    return w


def noisy_control_world(n: int) -> World:
    events = {"hold0": Event("hold0", (), 0, lambda reads, old: old)}
    for i in range(1, n):
        events[f"noise_{i}"] = Event(f"noise_{i}", (), i, _toggle())
    w = World(n=n, initial=tuple(1 if i == 0 else 0 for i in range(n)), events=events,
              description=f"noisy non-generative control n={n}: unmarked toggles only")
    w.active_roles = (0,)  # type: ignore[attr-defined]
    return w


def _operational_distances(world: World) -> Dict[str, Any]:
    """Exact all-pairs minimal local-event distances (signal reaches target)."""
    n = world.n
    matrix: List[List[Any]] = [[None] * n for _ in range(n)]
    for src in range(n):
        init = tuple(1 if i == src else 0 for i in range(n))
        paths = shortest_event_paths(world, init)
        for tgt in range(n):
            best = None
            for st, (word, cost) in paths.items():
                if st[tgt] == 1:
                    if best is None or (len(word), word) < best:
                        best = (len(word), word)
            matrix[src][tgt] = None if best is None else best[0]
    finite = [matrix[i][j] for i in range(n) for j in range(n) if i != j and matrix[i][j] is not None]
    return {
        "matrix": matrix,
        "source_max_distance": max([d for d in matrix[0] if d is not None], default=None),
        "diameter": max(finite) if finite else None,
        "distinct_positive_distances": sorted(set(d for d in finite if d > 0)),
        "finite_pair_fraction": str(Fraction(len(finite), n * (n - 1))) if n > 1 else "0",
    }


def world_features(world: World) -> Dict[str, Any]:
    n = world.n
    active = getattr(world, "active_roles", tuple(range(n)))
    # Operational reachable role count from the singleton source state (bounded exact BFS).
    paths = shortest_event_paths(world, world.initial)
    max_roles = 0
    for st in paths:
        max_roles = max(max_roles, sum(1 for i in active if st[i]))
    dist = _operational_distances(world)
    features = {
        "n": n,
        "role_fraction": str(Fraction(max_roles, n)),
        "source_max_distance": dist["source_max_distance"],
        "diameter": dist["diameter"],
        "distinct_distance_count": len(dist["distinct_positive_distances"]),
        "event_density": str(Fraction(len(world.events), n * (n - 1))) if n > 1 else "0",
        "finite_pair_fraction": dist["finite_pair_fraction"],
    }
    return features


def observer_commit(public_dir: Path, out_dir: Path) -> Dict[str, Any]:
    """Observer role wrapper: delegates to stdlib-only `lab_observer.py`."""
    return lab_observer.observer_commit(public_dir, out_dir)


def _predict_tree(tree: Dict[str, Any], row: Dict[str, Any]) -> str:
    return lab_observer._predict_tree(tree, row)


def _fit_tree(rows: List[Dict[str, Any]], labels: List[str], feature_names: List[str], depth: int) -> Dict[str, Any]:
    return lab_observer._fit_tree(rows, labels, feature_names, depth)


def _lab_families():
    # Public training worlds: smaller members of five families + negative controls.
    train = [
        (grid_signal_world(2), "geometric_low_dim"),
        (ring_signal_world(4), "geometric_low_dim"),
        (path_signal_world(4), "geometric_low_dim"),
        (star_signal_world(4), "low_diameter_non_geometric"),
        (complete_signal_world(4), "low_diameter_non_geometric"),
        (dying_control_world(3), "negative_control"),
        (noisy_control_world(3), "negative_control"),
    ]
    # Queries: larger sizes from the same families; descriptions are generic ids
    # and no class/family labels are written to the public query file.
    queries = [
        (grid_signal_world(3), "geometric_low_dim"),
        (ring_signal_world(5), "geometric_low_dim"),
        (path_signal_world(5), "geometric_low_dim"),
        (star_signal_world(6), "low_diameter_non_geometric"),
        (complete_signal_world(5), "low_diameter_non_geometric"),
        (dying_control_world(4), "negative_control"),
        (noisy_control_world(4), "negative_control"),
    ]
    return train, queries


def generate_lab(public_dir: Path, private_dir: Path) -> Dict[str, Any]:
    """Generator role: writes public features and hidden labels separately."""
    public_dir.mkdir(parents=True, exist_ok=True)
    private_dir.mkdir(parents=True, exist_ok=True)
    train, queries = _lab_families()
    feature_names = ["role_fraction", "source_max_distance", "diameter",
                     "distinct_distance_count", "event_density", "finite_pair_fraction"]
    train_rows = []
    for i, (w, label) in enumerate(train):
        row = world_features(w)
        train_rows.append({"id": f"train_{i}", "description": w.description, "features": row, "label": label})
    query_rows = []
    hidden_rows = []
    for i, (w, label) in enumerate(queries):
        row = world_features(w)
        qid = f"query_{i}"
        query_rows.append({"id": qid, "description": f"query world {i}", "features": row})
        hidden_rows.append({"id": qid, "description": w.description, "label": label})
    (public_dir / "train.json").write_text(json.dumps({"feature_names": feature_names, "rows": train_rows}, indent=2) + "\n")
    (public_dir / "queries.json").write_text(json.dumps({"feature_names": feature_names, "rows": query_rows}, indent=2) + "\n")
    (private_dir / "hidden.json").write_text(json.dumps({"rows": hidden_rows}, indent=2) + "\n")
    return {"train_count": len(train_rows), "query_count": len(query_rows), "public_files": ["train.json", "queries.json"], "private_file": "hidden.json"}


def evaluate_lab(private_dir: Path, observer_dir: Path) -> Dict[str, Any]:
    """Evaluator role: reveals hidden labels only after commitment exists."""
    commitment_path = observer_dir / "commitment.json"
    pred_path = observer_dir / "predictions.json"
    if not commitment_path.exists() or not pred_path.exists():
        raise RuntimeError("predictions not committed before reveal")
    hidden = {r["id"]: r for r in json.loads((private_dir / "hidden.json").read_text())["rows"]}
    preds = {p["id"]: p["predicted_label"] for p in json.loads(pred_path.read_text())["predictions"]}
    records = []
    correct = 0
    for qid in sorted(hidden):
        truth = hidden[qid]["label"]
        pred = preds.get(qid)
        ok = pred == truth
        correct += int(ok)
        records.append({"id": qid, "prediction": pred, "truth": truth, "correct": ok,
                        "description": hidden[qid]["description"]})
    return {
        "query_count": len(records),
        "correct": correct,
        "accuracy": str(Fraction(correct, len(records))) if records else None,
        "confident_wrong": [r for r in records if not r["correct"]],
        "records": records,
        "reveal_after_commitment": True,
    }


def _observer_source_audit() -> Dict[str, Any]:
    """Audit the separate observer module source without importing generator/world."""
    import ast
    p = Path(__file__).resolve().parent / "lab_observer.py"
    text = p.read_text()
    tree = ast.parse(text)
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    forbidden_imports = {"core", "lane_c", "lane_d", "run_all", "verifier"}
    public_only = ("hidden" not in text and "private" not in text and not (set(imports) & forbidden_imports))
    return {"observer_module": "lab_observer.py", "imports": sorted(set(imports)), "public_only_source": public_only}


def role_separation(gen: Dict[str, Any], ev: Dict[str, Any], public_dir: Path, private_dir: Path) -> Dict[str, Any]:
    """Compute (not hardcode) role-separation facts from files and observer source."""
    audit = _observer_source_audit()
    queries = json.loads((public_dir / "queries.json").read_text())
    queries_have_label_field = any("label" in row for row in queries.get("rows", []))
    private_exists = (private_dir / "hidden.json").exists()
    return {
        "generator_writes_private_labels_separately": bool(private_exists and not queries_have_label_field),
        "observer_imports_no_generator": bool(audit["public_only_source"]),
        "observer_reads_only_public": bool(audit["public_only_source"]),
        "commitment_written_before_evaluator_reveal": bool(ev.get("reveal_after_commitment") is True),
        "observer_module": audit["observer_module"],
        "observer_module_imports": audit["imports"],
    }


def build_lane(data_dir: Path) -> Dict[str, Any]:
    lab_dir = data_dir / "lab"
    public = lab_dir / "public"
    private = lab_dir / "private"
    obs = lab_dir / "observer"
    gen = generate_lab(public, private)
    oc = observer_commit(public, obs)
    ev = evaluate_lab(private, obs)
    # Geometry-response context values for lanes C/D comparison.
    ring = ring_signal_world(8)
    grid = grid_signal_world(3)
    star = star_signal_world(8)
    complete = complete_signal_world(8)
    return {
        "lane": "C_emergence_diverse_worlds_blinded_lab",
        "world_families": {
            "grid_3x3": _operational_distances(grid),
            "ring_8": _operational_distances(ring),
            "star_8": _operational_distances(star),
            "complete_8": _operational_distances(complete),
        },
        "lab_generator": gen,
        "lab_observer": oc,
        "lab_evaluator": ev,
        "role_separation": role_separation(gen, ev, public, private),
        "lesson": (
            "Low-diameter star/complete fabrics and geometric grid/ring/path fabrics can both propagate a signal "
            "to all sites, but their exact operational distance geometry differs; the blind observer predicts the "
            "(family-class) behavior from public operational features with committed-before-reveal predictions."
        ),
    }
