"""Independent exact collision-set solver/auditor for Round 20.

This module is a second, independent implementation of the finite deterministic
message-network realization problem declared in ``ROUND19_BRIEF.md`` and
documented in the committed Round-19 text/JSON.  It deliberately does **not**
import ``experiments.round19_foundation`` or ``experiments.round19_gap`` and it
does not use restricted-growth-string partition tables for solving.

Representation
--------------
A message function ``m_e: X -> A`` is represented by its *collision set*
``C_e = {(x, y) in X x X : m_e(x) = m_e(y)}``, stored as an ``n*n``-bit Python
integer.  ``C_e`` is always an equivalence relation (reflexive, symmetric and
transitive).  Every model constraint is an inclusion between collision sets:

* source with available inputs ``A``:  ``meet_{I in A} ker(I) subseteq C_e``
  (empty family -> universal relation, so the message is constant);
* vertex producing ``e`` from incoming edges ``In(v)``:
  ``meet_{i in In(v)} C_i subseteq C_e``;
* fanout/copy: consumers read the same ``C_e``; a ``copy_of`` edge shares its
  root group's collision set, capacity and cost;
* output ``j``: ``meet_{i in In(j)} C_i subseteq ker(F_j)`` (for a boundary
  bypass output the meet is over the declared boundary input kernels; an empty
  bypass list has universal meet and therefore only decodes constant outputs);
* capacity: ``class_count(C_e) <= cap_e`` where ``class_count`` is the number of
  distinct rows of ``C_e`` (number of distinct message values, never a label
  maximum);
* forbidden intermediate state: an exact collision set on an edge group is
  excluded;
* budget inequality: exact integer upper bounds on the declared cost
  coordinates.

Because these are pairwise collision implications, inaccessible tuples in a
joint input product are never constrained: a local function is only required to
be well defined on tuples realised by some ``x in X``.

Exactness and determinism
-------------------------
All arithmetic is Python integer arithmetic.  No floats, no random numbers, no
wall clock, no third-party imports and no sibling-lane imports are used.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

# Declared finite audit caps (finite statements only).
MAX_AUDIT_N = 4
MAX_EDGE_GROUPS = 6
MAX_DOMAIN_PRODUCT = 50000
MAX_TABLE_ENTRIES = 4096
MAX_REFUTATION_NODES = 50000

BUDGET_COORDINATES = (
    "total_classes_root_edges",
    "total_communication_bit_ceiling",
    "max_edge_classes",
    "total_classes_all_edges",
)

COST_COORDINATES = (
    "total_classes_root_edges",
    "total_communication_bit_ceiling",
    "max_edge_classes",
    "total_classes_all_edges",
    "root_edge_count",
    "total_edge_count",
)


class AuditCapError(ValueError):
    """Raised when a declared finite audit cap is exceeded."""


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


# ---------------------------------------------------------------------------
# Collision-set primitives
# ---------------------------------------------------------------------------


def universal_relation(n: int) -> int:
    """All pairs of X x X (constant message / top of the inclusion order)."""
    _require(n >= 1, "n must be positive")
    return (1 << (n * n)) - 1


def diagonal_relation(n: int) -> int:
    """Only the diagonal pairs (x, x): fully distinguishing message."""
    _require(n >= 1, "n must be positive")
    rel = 0
    for x in range(n):
        rel |= 1 << (x * n + x)
    return rel


def relation_from_values(values: Sequence[Any]) -> int:
    """Collision set of an arbitrary finite map given by its values on X.

    Labels may repeat and may have gaps; only equality of values matters.
    """
    n = len(values)
    _require(n >= 1, "message domain must be nonempty")
    rel = 0
    for i in range(n):
        vi = values[i]
        for j in range(n):
            if vi == values[j]:
                rel |= 1 << (i * n + j)
    return rel


def relation_rows(rel: int, n: int) -> Tuple[int, ...]:
    mask = (1 << n) - 1
    return tuple((rel >> (i * n)) & mask for i in range(n))


def relation_class_count(rel: int, n: int) -> int:
    """Number of classes = number of distinct rows of the equivalence relation."""
    return len(set(relation_rows(rel, n)))


def relation_canonical_message(rel: int, n: int) -> Tuple[int, ...]:
    """Canonical first-occurrence labels of the quotient X / rel."""
    rows = relation_rows(rel, n)
    seen: Dict[int, int] = {}
    out: List[int] = []
    for row in rows:
        if row not in seen:
            seen[row] = len(seen)
        out.append(seen[row])
    return tuple(out)


def relation_subset(a: int, b: int) -> bool:
    """True iff collision set ``a`` is a subset of collision set ``b``."""
    return (a | b) == b


def relation_meet(a: int, b: int) -> int:
    """Meet = intersection of collision sets = bitwise AND."""
    return a & b


def meet_all_relations(relations: Sequence[int], n: int) -> int:
    """Intersection of a family of collision sets; empty family = universal."""
    acc = universal_relation(n)
    for rel in relations:
        acc &= rel
    return acc


def relation_blocks(rel: int, n: int) -> List[List[int]]:
    msg = relation_canonical_message(rel, n)
    k = max(msg) + 1 if msg else 0
    blocks: List[List[int]] = [[] for _ in range(k)]
    for x, c in enumerate(msg):
        blocks[c].append(x)
    return blocks


def is_equivalence_relation(rel: int, n: int) -> bool:
    rows = relation_rows(rel, n)
    for i in range(n):
        if not ((rows[i] >> i) & 1):
            return False
    for i in range(n):
        for j in range(n):
            if ((rows[i] >> j) & 1) != ((rows[j] >> i) & 1):
                return False
    for i in range(n):
        for j in range(n):
            if not ((rows[i] >> j) & 1):
                continue
            for k in range(n):
                if ((rows[j] >> k) & 1) and not ((rows[i] >> k) & 1):
                    return False
    return True


@lru_cache(maxsize=None)
def enumerate_equivalence_relations(n: int) -> Tuple[int, ...]:
    """Enumerate all equivalence relations on X independently of RGS tables.

    Method: iterate over all subsets of unordered pairs, compute the transitive
    closure of the reflexive-symmetric graph by bitset Floyd-Warshall, encode the
    closure as an ``n*n``-bit collision mask and deduplicate.  This yields every
    equivalence relation exactly once (identical partitions from different pair
    subsets collapse to one mask).
    """
    _require(n >= 1, "n must be positive")
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    p = len(pairs)
    found = set()
    for subset in range(1 << p):
        rows = [1 << i for i in range(n)]
        for bit, (i, j) in enumerate(pairs):
            if (subset >> bit) & 1:
                rows[i] |= 1 << j
                rows[j] |= 1 << i
        for k in range(n):
            kbit = 1 << k
            for i in range(n):
                if rows[i] & kbit:
                    rows[i] |= rows[k]
        rel = 0
        for i in range(n):
            row = rows[i]
            for j in range(n):
                if (row >> j) & 1:
                    rel |= 1 << (i * n + j)
        found.add(rel)
    return tuple(sorted(found))


@lru_cache(maxsize=None)
def relation_table(n: int) -> Dict[str, Any]:
    """Precomputed independent collision-relation table for a fixed n."""
    rels = enumerate_equivalence_relations(n)
    counts = {r: relation_class_count(r, n) for r in rels}
    return {
        "n": n,
        "relations": rels,
        "class_counts": counts,
        "universal": universal_relation(n),
        "discrete": diagonal_relation(n),
        "order": {r: i for i, r in enumerate(rels)},
    }


# ---------------------------------------------------------------------------
# Finite-map tables and inaccessible tuples
# ---------------------------------------------------------------------------


def canonicalize_values(values: Sequence[Any]) -> Tuple[int, ...]:
    """Renumber arbitrary repeated/gapped labels by first occurrence."""
    seen: Dict[Any, int] = {}
    out: List[int] = []
    for v in values:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def accessible_table_info(input_value_lists: Sequence[Sequence[Any]],
                          output_values: Sequence[Any]) -> Dict[str, Any]:
    """Truth table restricted to input tuples actually realized on X.

    Returns whether the output is a well-defined function of the joint input
    tuple on the realised (accessible) tuples, together with exact accessible
    and inaccessible tuple counts.  No condition is placed on inaccessible
    product tuples.
    """
    n = len(output_values)
    norm_inputs: List[Tuple[int, ...]] = []
    alphabets: List[int] = []
    for vals in input_value_lists:
        _require(len(vals) == n, "input function must have length n")
        norm = canonicalize_values(vals)
        norm_inputs.append(norm)
        alphabets.append(max(norm) + 1 if norm else 0)
    product_size = 1
    for k in alphabets:
        product_size *= k
    observed: Dict[Tuple[int, ...], Any] = {}
    conflict = False
    conflict_x = None
    for x in range(n):
        key = tuple(fn[x] for fn in norm_inputs)
        out = output_values[x]
        if key in observed:
            if observed[key] != out:
                conflict = True
                conflict_x = x
        else:
            observed[key] = out
    accessible = len(observed)
    return {
        "input_alphabets": alphabets,
        "observed": observed,
        "accessible_tuples": accessible,
        "inaccessible_tuples": product_size - accessible,
        "product_tuples": product_size,
        "consistent": not conflict,
        "conflict_x": conflict_x,
    }


def build_table_spec(input_value_lists: Sequence[Sequence[Any]],
                     output_values: Sequence[Any]) -> Dict[str, Any]:
    """Build an explicit table spec, filling inaccessible rows with default 0.

    The default value on inaccessible rows is arbitrary; the auditor ignores
    those rows.  Tables larger than ``MAX_TABLE_ENTRIES`` are emitted partially
    on realised tuples only.
    """
    info = accessible_table_info(input_value_lists, output_values)
    alphabets = info["input_alphabets"]
    product_size = info["product_tuples"]
    if product_size <= MAX_TABLE_ENTRIES:
        entries = []
        for tup in product(*[range(k) for k in alphabets]):
            entries.append({"input": list(tup),
                            "output": info["observed"].get(tup, 0)})
        partial = False
        default_filled = info["inaccessible_tuples"]
    else:
        entries = [{"input": list(key), "output": info["observed"][key]}
                   for key in sorted(info["observed"].keys())]
        partial = True
        default_filled = 0
    return {
        "input_alphabets": list(alphabets),
        "table": entries,
        "table_entries": len(entries),
        "partial": partial,
        "default_output": 0,
        "accessible_tuples": info["accessible_tuples"],
        "inaccessible_tuples": info["inaccessible_tuples"],
        "product_tuples": product_size,
        "default_filled_inaccessible": default_filled,
    }


# ---------------------------------------------------------------------------
# Network compilation (independent implementation of the declared schema)
# ---------------------------------------------------------------------------


def compile_network(net: Dict[str, Any]) -> Dict[str, Any]:
    n = int(net["n"])
    _require(n >= 1, "n must be positive")
    table = relation_table(n)
    count = table["class_counts"]

    boundary: Dict[str, Dict[str, Any]] = {}
    for name, vals in net.get("boundary_inputs", {}).items():
        vals_l = list(vals)
        _require(len(vals_l) == n, f"boundary input {name} must have length n")
        rel = relation_from_values(vals_l)
        boundary[name] = {
            "name": name,
            "values": vals_l,
            "relation": rel,
            "class_count": relation_class_count(rel, n),
            "canonical_message": list(relation_canonical_message(rel, n)),
        }

    raw_edges = list(net.get("edges", []))
    raw_ids = [e["id"] for e in raw_edges]
    edges: Dict[str, Dict[str, Any]] = {}
    for e in raw_edges:
        eid = e["id"]
        _require(eid not in edges, f"duplicate edge id {eid}")
        cap_raw = e.get("cap", None)
        if cap_raw is None:
            cap = n
        else:
            _require(isinstance(cap_raw, int) and not isinstance(cap_raw, bool),
                     f"cap of {eid} must be an integer or null")
            _require(cap_raw >= 1, f"cap of {eid} must be >= 1")
            cap = min(n, cap_raw)
        copy_of = e.get("copy_of", None)
        if copy_of is not None:
            _require(copy_of in raw_ids, f"copy_of target {copy_of} missing for edge {eid}")
            _require(copy_of != eid, f"edge {eid} cannot copy itself")
        edges[eid] = {"id": eid, "raw_cap": cap_raw, "cap": cap, "copy_of": copy_of}

    def root_of(eid: str) -> str:
        seen = set()
        cur = eid
        while edges[cur]["copy_of"] is not None:
            _require(cur not in seen, f"copy_of cycle at {eid}")
            seen.add(cur)
            cur = edges[cur]["copy_of"]
        return cur

    for eid in edges:
        edges[eid]["group"] = root_of(eid)
    groups = sorted({edges[eid]["group"] for eid in edges})
    group_members: Dict[str, List[str]] = {
        g: sorted(eid for eid in edges if edges[eid]["group"] == g) for g in groups
    }
    eff_cap = {
        g: max(1, min(edges[m]["cap"] for m in group_members[g])) for g in groups
    }

    vertices: Dict[str, Dict[str, Any]] = {}
    produced: Dict[str, List[Tuple[str, str, Any]]] = {g: [] for g in groups}
    for v in net.get("vertices", []):
        vid = v["id"]
        _require(vid not in vertices, f"duplicate vertex id {vid}")
        ins = list(v["in"])
        outs = list(v["out"])
        _require(len(ins) >= 1, f"internal vertex {vid} must have incoming edges")
        _require(len(outs) >= 1, f"internal vertex {vid} must have outgoing edges")
        for eid in ins + outs:
            _require(eid in edges, f"unknown edge {eid} at vertex {vid}")
        vertices[vid] = {"id": vid, "in": ins, "out": outs}
        for eid in outs:
            _require(edges[eid]["copy_of"] is None,
                     f"vertex {vid} may not produce copy edge {eid}")
            produced[edges[eid]["group"]].append(("vertex", vid, eid))

    sources: Dict[str, Dict[str, Any]] = {}
    for s in net.get("sources", []):
        eid = s["edge"]
        _require(eid in edges, f"unknown source edge {eid}")
        _require(edges[eid]["copy_of"] is None, f"source edge {eid} cannot be a copy edge")
        _require(eid not in sources, f"duplicate source declaration for {eid}")
        avail = list(s.get("available", []))
        for name in avail:
            _require(name in boundary, f"unknown boundary input {name} for source {eid}")
        sources[eid] = {"edge": eid, "available": avail, "group": edges[eid]["group"]}
        produced[edges[eid]["group"]].append(("source", eid, None))

    producer: Dict[str, Dict[str, Any]] = {}
    for g in groups:
        prods = produced[g]
        _require(len(prods) == 1,
                 f"edge group {g} must have exactly one producer, found {prods}")
        kind, ref, out_edge = prods[0]
        if kind == "source":
            src = sources[ref]
            base = universal_relation(n)
            for name in src["available"]:
                base &= boundary[name]["relation"]
            producer[g] = {"kind": "source", "edge": ref,
                           "available": list(src["available"]), "base_relation": base}
        else:
            vinfo = vertices[ref]
            producer[g] = {"kind": "vertex", "vertex": ref,
                           "in_edges": list(vinfo["in"]), "out_edge": out_edge}

    forbidden_groups: Dict[str, List[int]] = {g: [] for g in groups}
    for eid, rel_list in (net.get("forbidden_relations") or {}).items():
        _require(eid in edges, f"forbidden relation for unknown edge {eid}")
        g = edges[eid]["group"]
        for vals in rel_list:
            vals_l = list(vals)
            _require(len(vals_l) == n, f"forbidden relation for {eid} must have length n")
            rel = relation_from_values(vals_l)
            if rel not in forbidden_groups[g]:
                forbidden_groups[g].append(rel)

    fixed_groups: Dict[str, int] = {}
    for eid, vals in (net.get("fixed_relations") or {}).items():
        _require(eid in edges, f"fixed relation for unknown edge {eid}")
        vals_l = list(vals)
        _require(len(vals_l) == n, f"fixed relation for {eid} must have length n")
        rel = relation_from_values(vals_l)
        g = edges[eid]["group"]
        if g in fixed_groups and fixed_groups[g] != rel:
            raise ValueError(f"inconsistent fixed relations on edge group {g}")
        fixed_groups[g] = rel

    outputs: Dict[str, Dict[str, Any]] = {}
    for o in net.get("outputs", []):
        oid = o["id"]
        _require(oid not in outputs, f"duplicate output id {oid}")
        F = list(o.get("F", []))
        _require(len(F) == n, f"behavior F of output {oid} must have length n")
        F_rel = relation_from_values(F)
        F_can = list(relation_canonical_message(F_rel, n))
        if "bypass_inputs" in o:
            _require("in" not in o,
                     f"output {oid} cannot declare both in and bypass_inputs")
            bypass = list(o["bypass_inputs"])
            for name in bypass:
                _require(name in boundary, f"unknown boundary input {name} for output {oid}")
            outputs[oid] = {"id": oid, "kind": "boundary", "bypass_inputs": bypass,
                            "F_raw": F, "F_relation": F_rel, "F_canonical": F_can}
        else:
            ins = list(o.get("in", []))
            _require(len(ins) >= 1,
                     f"output {oid} must have incoming edges or bypass_inputs")
            for eid in ins:
                _require(eid in edges, f"unknown edge {eid} at output {oid}")
            outputs[oid] = {"id": oid, "kind": "edges", "in": ins,
                            "F_raw": F, "F_relation": F_rel, "F_canonical": F_can}

    budgets: Dict[str, int] = {}
    for key, val in (net.get("budgets") or {}).items():
        _require(key in BUDGET_COORDINATES, f"unknown budget coordinate {key}")
        _require(isinstance(val, int) and not isinstance(val, bool) and val >= 0,
                 f"budget {key} must be a nonnegative integer")
        budgets[key] = val

    deps: Dict[str, List[str]] = {g: [] for g in groups}
    for g in groups:
        p = producer[g]
        if p["kind"] == "vertex":
            ds = sorted({edges[eid]["group"] for eid in p["in_edges"]})
            _require(g not in ds, f"vertex {p['vertex']} directly self-loops edge group {g}")
            deps[g] = ds
    order: List[str] = []
    remaining = set(groups)
    while remaining:
        ready = sorted(g for g in remaining
                       if all(d not in remaining for d in deps[g]))
        if not ready:
            raise ValueError("network is cyclic or copy structure unresolved")
        for g in ready:
            order.append(g)
            remaining.remove(g)

    return {
        "n": n,
        "table": table,
        "count": count,
        "boundary": boundary,
        "edges": edges,
        "groups": groups,
        "group_members": group_members,
        "eff_cap": eff_cap,
        "sources": sources,
        "vertices": vertices,
        "outputs": outputs,
        "producer": producer,
        "forbidden_groups": forbidden_groups,
        "fixed_groups": fixed_groups,
        "budgets": budgets,
        "deps": deps,
        "topo_groups": order,
    }


def static_domains(comp: Dict[str, Any]) -> Dict[str, List[int]]:
    """All collision relations satisfying each edge group's unary constraints."""
    n = comp["n"]
    table = comp["table"]
    count = comp["count"]
    domains: Dict[str, List[int]] = {}
    for g in comp["topo_groups"]:
        cap = comp["eff_cap"][g]
        prod = comp["producer"][g]
        cand: List[int] = []
        for rel in table["relations"]:
            if count[rel] > cap:
                continue
            if prod["kind"] == "source" and not relation_subset(prod["base_relation"], rel):
                continue
            if rel in comp["forbidden_groups"][g]:
                continue
            if g in comp["fixed_groups"] and rel != comp["fixed_groups"][g]:
                continue
            cand.append(rel)
        domains[g] = cand
    return domains


def assignment_cost(comp: Dict[str, Any], assign: Dict[str, int]) -> Dict[str, int]:
    n = comp["n"]
    order = comp["topo_groups"]
    total_classes = 0
    total_bits = 0
    max_classes = 0
    total_all_edges = 0
    for g in order:
        k = relation_class_count(assign[g], n)
        total_classes += k
        total_bits += (k - 1).bit_length()  # exact ceil(log2 k) for integer k
        if k > max_classes:
            max_classes = k
        total_all_edges += k * len(comp["group_members"][g])
    return {
        "total_classes_root_edges": total_classes,
        "total_communication_bit_ceiling": total_bits,
        "max_edge_classes": max_classes,
        "total_classes_all_edges": total_all_edges,
        "root_edge_count": len(order),
        "total_edge_count": len(comp["edges"]),
    }


def _prefix_cost(comp: Dict[str, Any], order: List[str], prefix: List[int]) -> Dict[str, int]:
    n = comp["n"]
    total_classes = 0
    total_bits = 0
    max_classes = 0
    total_all_edges = 0
    for pos, rel in enumerate(prefix):
        g = order[pos]
        k = relation_class_count(rel, n)
        total_classes += k
        total_bits += (k - 1).bit_length()
        if k > max_classes:
            max_classes = k
        total_all_edges += k * len(comp["group_members"][g])
    return {
        "total_classes_root_edges": total_classes,
        "total_communication_bit_ceiling": total_bits,
        "max_edge_classes": max_classes,
        "total_classes_all_edges": total_all_edges,
        "root_edge_count": len(order),
        "total_edge_count": len(comp["edges"]),
    }


# ---------------------------------------------------------------------------
# Independent witness audit from explicit message functions
# ---------------------------------------------------------------------------


def _verify_declared_table(declared: Dict[str, Any],
                           info: Dict[str, Any],
                           label: str) -> Tuple[bool, str]:
    """Verify declared table rows on accessible tuples; ignore inaccessible rows."""
    if not isinstance(declared, dict) or "table" not in declared:
        return False, f"{label}: declared table missing"
    dmap: Dict[Tuple[int, ...], Any] = {}
    for entry in declared["table"]:
        key = tuple(int(v) for v in entry["input"])
        if key in dmap:
            return False, f"{label}: duplicate declared input row {key}"
        dmap[key] = entry["output"]
    for key, val in info["observed"].items():
        if key not in dmap:
            return False, f"{label}: accessible row {key} missing from declared table"
        if dmap[key] != val:
            return False, f"{label}: accessible row {key} declared {dmap[key]} != {val}"
    for field in ("accessible_tuples", "inaccessible_tuples", "product_tuples"):
        if field in declared and declared[field] != info[field]:
            return False, f"{label}: {field} declared {declared[field]} != {info[field]}"
    if "input_alphabets" in declared and list(declared["input_alphabets"]) != list(info["input_alphabets"]):
        return False, f"{label}: input_alphabets mismatch"
    return True, "ok"


def audit_witness(net: Dict[str, Any], witness: Dict[str, Any]) -> Dict[str, Any]:
    """Audit an explicit message-function witness without trusting its tables."""
    comp = compile_network(net)
    return audit_witness_from_comp(comp, witness)


def audit_witness_from_comp(comp: Dict[str, Any], witness: Dict[str, Any]) -> Dict[str, Any]:
    n = comp["n"]
    checks = 0

    def fail(msg: str) -> Dict[str, Any]:
        return {"passed": False, "failure": msg, "checks": checks, "x_evaluated": n}

    raw_messages = witness.get("edge_messages")
    if not isinstance(raw_messages, dict):
        return fail("witness missing edge_messages")
    messages: Dict[str, Tuple[int, ...]] = {}
    relations: Dict[str, int] = {}
    for eid in comp["edges"]:
        if eid not in raw_messages:
            return fail(f"missing edge message {eid}")
        vals = list(raw_messages[eid])
        if len(vals) != n:
            return fail(f"edge message {eid} length {len(vals)} != {n}")
        norm = canonicalize_values(vals)
        messages[eid] = norm
        relations[eid] = relation_from_values(vals)
        checks += 1

    edge_alpha: Dict[str, int] = {}
    for eid, info in comp["edges"].items():
        alpha = max(messages[eid]) + 1 if messages[eid] else 0
        edge_alpha[eid] = alpha
        if alpha > info["cap"]:
            return fail(f"capacity exceeded on {eid}: {alpha} > {info['cap']}")
        if witness.get("edge_alphabet_sizes") is not None:
            declared_alpha = witness["edge_alphabet_sizes"].get(eid)
            if declared_alpha != alpha:
                return fail(f"edge_alphabet_sizes mismatch for {eid}: "
                            f"{declared_alpha} != {alpha}")
        checks += 1

    for eid, info in comp["edges"].items():
        root = info["group"]
        if eid != root:
            if messages[eid] != messages[root] or relations[eid] != relations[root]:
                return fail(f"copy fanout mismatch {eid} vs {root}")
            checks += 1

    group_assign: Dict[str, int] = {}
    for g in comp["groups"]:
        root = g
        rel = relations[root]
        for member in comp["group_members"][g]:
            if relations[member] != rel:
                return fail(f"group {g} members disagree on collision set")
        if rel in comp["forbidden_groups"][g]:
            return fail(f"forbidden intermediate relation used on group {g}")
        if g in comp["fixed_groups"] and rel != comp["fixed_groups"][g]:
            return fail(f"fixed relation violated on group {g}")
        group_assign[g] = rel
        checks += 1

    if witness.get("edge_relations") is not None:
        declared_relations = witness["edge_relations"]
        for eid in comp["edges"]:
            if not isinstance(declared_relations, dict) or eid not in declared_relations:
                return fail(f"edge_relations metadata missing {eid}")
            declared = declared_relations[eid]
            rel = relations[eid]
            if declared.get("relation_mask") != rel:
                return fail(f"edge_relations relation_mask mismatch for {eid}")
            if declared.get("class_count") != relation_class_count(rel, n):
                return fail(f"edge_relations class_count mismatch for {eid}")
            if declared.get("canonical_message") != list(relation_canonical_message(rel, n)):
                return fail(f"edge_relations canonical_message mismatch for {eid}")
            checks += 1

    accessible_counts: Dict[str, Dict[str, Any]] = {"sources": {}, "vertices": {}, "outputs": {}}
    inaccessible_counts: Dict[str, Dict[str, Any]] = {"sources": {}, "vertices": {}, "outputs": {}}

    declared_sources = witness.get("source_tables") or {}
    for eid, src in comp["sources"].items():
        in_lists = [comp["boundary"][name]["canonical_message"] for name in src["available"]]
        info = accessible_table_info(in_lists, messages[eid])
        if not info["consistent"]:
            return fail(f"source function mismatch {eid} at x={info['conflict_x']}")
        accessible_counts["sources"][eid] = info["accessible_tuples"]
        inaccessible_counts["sources"][eid] = info["inaccessible_tuples"]
        if eid in declared_sources:
            ok, msg = _verify_declared_table(declared_sources[eid], info, f"source {eid}")
            if not ok:
                return fail(msg)
        checks += 1

    declared_vertices = witness.get("vertex_tables") or {}
    for vid, v in comp["vertices"].items():
        for out_e in v["out"]:
            in_lists = [messages[eid] for eid in v["in"]]
            info = accessible_table_info(in_lists, messages[out_e])
            if not info["consistent"]:
                return fail(f"vertex function mismatch {vid}->{out_e} at x={info['conflict_x']}")
            key = f"{vid}->{out_e}"
            accessible_counts["vertices"][key] = info["accessible_tuples"]
            inaccessible_counts["vertices"][key] = info["inaccessible_tuples"]
            if vid in declared_vertices and out_e in declared_vertices[vid]:
                ok, msg = _verify_declared_table(declared_vertices[vid][out_e],
                                                 info, f"vertex {vid}->{out_e}")
                if not ok:
                    return fail(msg)
            checks += 1

    declared_outputs = witness.get("output_decoders") or {}
    for oid, o in comp["outputs"].items():
        if o["kind"] == "edges":
            in_lists = [messages[eid] for eid in o["in"]]
        else:
            in_lists = [comp["boundary"][name]["canonical_message"]
                        for name in o["bypass_inputs"]]
        info = accessible_table_info(in_lists, o["F_canonical"])
        if not info["consistent"]:
            return fail(f"output decoder mismatch {oid} at x={info['conflict_x']}")
        accessible_counts["outputs"][oid] = info["accessible_tuples"]
        inaccessible_counts["outputs"][oid] = info["inaccessible_tuples"]
        if oid in declared_outputs:
            ok, msg = _verify_declared_table(declared_outputs[oid], info,
                                             f"output {oid}")
            if not ok:
                return fail(msg)
        checks += 1

    cost = assignment_cost(comp, group_assign)
    if witness.get("cost") is not None and witness["cost"] != cost:
        return fail("declared cost mismatch")
    checks += 1
    for key, bound in comp["budgets"].items():
        if cost[key] > bound:
            return fail(f"budget violated on {key}: {cost[key]} > {bound}")
        checks += 1

    return {
        "passed": True,
        "failure": None,
        "checks": checks,
        "x_evaluated": n,
        "edge_count": len(comp["edges"]),
        "vertex_count": len(comp["vertices"]),
        "output_count": len(comp["outputs"]),
        "accessible_tuple_counts": accessible_counts,
        "inaccessible_tuple_counts": inaccessible_counts,
        "cost": cost,
    }


def build_witness(comp: Dict[str, Any], group_assign: Dict[str, int]) -> Dict[str, Any]:
    n = comp["n"]
    edge_messages: Dict[str, List[int]] = {}
    edge_relations: Dict[str, Dict[str, Any]] = {}
    for eid, info in comp["edges"].items():
        rel = group_assign[info["group"]]
        msg = list(relation_canonical_message(rel, n))
        edge_messages[eid] = msg
        edge_relations[eid] = {
            "relation_mask": rel,
            "class_count": relation_class_count(rel, n),
            "canonical_message": msg,
            "blocks": relation_blocks(rel, n),
        }
    edge_alphabet_sizes = {
        eid: len(set(msg)) for eid, msg in edge_messages.items()
    }
    source_tables: Dict[str, Any] = {}
    for eid, src in comp["sources"].items():
        in_lists = [comp["boundary"][name]["canonical_message"]
                    for name in src["available"]]
        spec = build_table_spec(in_lists, edge_messages[eid])
        spec.update({"edge": eid, "available": list(src["available"])})
        source_tables[eid] = spec
    vertex_tables: Dict[str, Any] = {}
    for vid, v in comp["vertices"].items():
        per: Dict[str, Any] = {}
        for out_e in v["out"]:
            in_lists = [edge_messages[eid] for eid in v["in"]]
            spec = build_table_spec(in_lists, edge_messages[out_e])
            spec.update({"in_edges": list(v["in"]), "out_edge": out_e})
            per[out_e] = spec
        vertex_tables[vid] = per
    output_decoders: Dict[str, Any] = {}
    for oid, o in comp["outputs"].items():
        if o["kind"] == "edges":
            in_lists = [edge_messages[eid] for eid in o["in"]]
            spec = build_table_spec(in_lists, o["F_canonical"])
            spec.update({"output": oid, "kind": "edges",
                         "in_edges": list(o["in"]),
                         "behavior_canonical": list(o["F_canonical"]),
                         "behavior_raw": list(o["F_raw"])})
        else:
            in_lists = [comp["boundary"][name]["canonical_message"]
                        for name in o["bypass_inputs"]]
            spec = build_table_spec(in_lists, o["F_canonical"])
            spec.update({"output": oid, "kind": "boundary",
                         "bypass_inputs": list(o["bypass_inputs"]),
                         "behavior_canonical": list(o["F_canonical"]),
                         "behavior_raw": list(o["F_raw"])})
        output_decoders[oid] = spec
    cost = assignment_cost(comp, group_assign)
    witness = {
        "kind": "collision_message_function_witness",
        "n": n,
        "edge_messages": edge_messages,
        "edge_relations": edge_relations,
        "edge_alphabet_sizes": edge_alphabet_sizes,
        "group_relations_mask": {g: group_assign[g] for g in comp["topo_groups"]},
        "source_tables": source_tables,
        "vertex_tables": vertex_tables,
        "output_decoders": output_decoders,
        "cost": cost,
        "budgets": dict(comp["budgets"]),
    }
    witness["verification"] = audit_witness_from_comp(comp, witness)
    return witness


# ---------------------------------------------------------------------------
# Independent exact solver over collision-set domains
# ---------------------------------------------------------------------------


def _partial_budget_violation(comp: Dict[str, Any], prefix_cost: Dict[str, int]):
    for key, bound in comp["budgets"].items():
        if prefix_cost[key] > bound:
            return key
    return None


def solve_network(net: Dict[str, Any], want_tree: bool = False) -> Dict[str, Any]:
    """Exact collision-set solver over declared finite caps.

    Returns feasibility, exact feasible-assignment count, lexicographic min cost
    (total root-edge classes, communication bit ceiling, max classes), a
    verified message-function witness when feasible, and (when ``want_tree``)
    an independently checkable refutation tree when infeasible.
    """
    comp = compile_network(net)
    n = comp["n"]
    if n > MAX_AUDIT_N:
        raise AuditCapError(f"audit cap |X| <= {MAX_AUDIT_N} exceeded: n={n}")
    order = comp["topo_groups"]
    nb = len(order)
    if nb > MAX_EDGE_GROUPS:
        raise AuditCapError(
            f"audit cap edge groups <= {MAX_EDGE_GROUPS} exceeded: {nb}")
    domains_map = static_domains(comp)
    domains = [domains_map[g] for g in order]
    domain_product = 1
    for dom in domains:
        domain_product *= len(dom)
    if domain_product > MAX_DOMAIN_PRODUCT:
        raise AuditCapError(
            f"audit cap domain product <= {MAX_DOMAIN_PRODUCT} exceeded: "
            f"{domain_product}")
    domain_sizes = {order[i]: len(domains[i]) for i in range(nb)}
    pos_of = {g: i for i, g in enumerate(order)}

    # Immediate base conflict from boundary bypass outputs (assignment-free).
    base_output_conflict = None
    for oid, o in comp["outputs"].items():
        if o["kind"] != "boundary":
            continue
        meet = universal_relation(n)
        for name in o["bypass_inputs"]:
            meet &= comp["boundary"][name]["relation"]
        if not relation_subset(meet, o["F_relation"]):
            base_output_conflict = oid
            break

    vertex_reqs_at: Dict[int, List[Tuple[str, List[int], str]]] = {i: [] for i in range(nb)}
    for g in order:
        prod = comp["producer"][g]
        if prod["kind"] == "vertex":
            in_positions = [pos_of[comp["edges"][eid]["group"]] for eid in prod["in_edges"]]
            vertex_reqs_at[pos_of[g]].append((g, in_positions, prod["vertex"]))

    outputs_at: Dict[int, List[Tuple[str, List[int], int]]] = {i: [] for i in range(nb)}
    for oid, o in comp["outputs"].items():
        if o["kind"] != "edges":
            continue
        in_positions = [pos_of[comp["edges"][eid]["group"]] for eid in o["in"]]
        last = max(in_positions)
        outputs_at[last].append((oid, in_positions, o["F_relation"]))

    nodes = 0
    leaves = 0
    pruned = 0
    solution_count = 0
    best_key = None
    best_cost = None
    best_assign: List[int] | None = None
    assign: List[int] = [universal_relation(n)] * nb

    def dfs(pos: int, prefix_cost: Dict[str, int]):
        nonlocal nodes, leaves, pruned, solution_count, best_key, best_cost, best_assign
        nodes += 1
        if pos == nb:
            leaves += 1
            violation = _partial_budget_violation(comp, prefix_cost)
            if violation is not None:
                pruned += 1
                if want_tree:
                    return {"type": "leaf", "reason": "budget_violation",
                            "coordinate": violation, "partial": False}
                return None
            cost = dict(prefix_cost)
            solution_count += 1
            key = (cost["total_classes_root_edges"],
                   cost["total_communication_bit_ceiling"],
                   cost["max_edge_classes"], tuple(assign))
            if best_key is None or key < best_key:
                best_key = key
                best_cost = cost
                best_assign = list(assign)
            return None
        g = order[pos]
        dom = domains[pos]
        if not dom:
            pruned += 1
            if want_tree:
                return {"type": "leaf", "reason": "empty_domain", "group": g}
            return None
        children = [] if want_tree else None
        for rel in dom:
            vfail = None
            for g2, in_positions, vid in vertex_reqs_at[pos]:
                meet = universal_relation(n)
                for p in in_positions:
                    meet &= assign[p]
                if not relation_subset(meet, rel):
                    vfail = (vid, g2, rel)
                    break
            if vfail is not None:
                pruned += 1
                if want_tree:
                    children.append({"relation": rel, "subtree": {
                        "type": "leaf", "reason": "vertex_violation",
                        "vertex": vfail[0], "out_group": vfail[1],
                        "out_relation": rel}})
                continue
            assign[pos] = rel
            ofail = None
            for oid, in_positions, F_rel in outputs_at.get(pos, []):
                meet = universal_relation(n)
                for p in in_positions:
                    meet &= assign[p]
                if not relation_subset(meet, F_rel):
                    ofail = (oid, meet, F_rel)
                    break
            if ofail is not None:
                pruned += 1
                if want_tree:
                    children.append({"relation": rel, "subtree": {
                        "type": "leaf", "reason": "output_violation",
                        "output": ofail[0]}})
                continue
            k = relation_class_count(rel, n)
            new_cost = {
                "total_classes_root_edges": prefix_cost["total_classes_root_edges"] + k,
                "total_communication_bit_ceiling": prefix_cost["total_communication_bit_ceiling"] + (k - 1).bit_length(),
                "max_edge_classes": max(prefix_cost["max_edge_classes"], k),
                "total_classes_all_edges": prefix_cost["total_classes_all_edges"] + k * len(comp["group_members"][g]),
                "root_edge_count": len(order),
                "total_edge_count": len(comp["edges"]),
            }
            bviol = _partial_budget_violation(comp, new_cost) if pos + 1 < nb else None
            if bviol is not None:
                pruned += 1
                if want_tree:
                    children.append({"relation": rel, "subtree": {
                        "type": "leaf", "reason": "budget_violation",
                        "coordinate": bviol, "partial": True}})
                continue
            child = dfs(pos + 1, new_cost)
            if want_tree:
                children.append({"relation": rel, "subtree": child})
        if want_tree:
            return {"type": "split", "group": g, "children": children}
        return None

    root_cost = {
        "total_classes_root_edges": 0,
        "total_communication_bit_ceiling": 0,
        "max_edge_classes": 0,
        "total_classes_all_edges": 0,
        "root_edge_count": len(order),
        "total_edge_count": len(comp["edges"]),
    }
    if base_output_conflict is not None:
        nodes = 1
        pruned = 1
        tree = {"type": "leaf", "reason": "output_violation",
                "output": base_output_conflict} if want_tree else None
    else:
        tree = dfs(0, root_cost)

    result: Dict[str, Any] = {
        "feasible": best_assign is not None,
        "n": n,
        "groups": order,
        "domain_sizes": domain_sizes,
        "domain_product_upper_bound": domain_product,
        "search": {
            "n": n,
            "groups": order,
            "domain_sizes": domain_sizes,
            "domain_product_upper_bound": domain_product,
            "search_nodes": nodes,
            "complete_leaves": leaves,
            "pruned_branches": pruned,
            "exhausted": True,
            "solver_caps": {
                "max_n": MAX_AUDIT_N,
                "max_groups": MAX_EDGE_GROUPS,
                "max_domain_product": MAX_DOMAIN_PRODUCT,
            },
        },
        "solution_count": solution_count,
        "min_cost": None,
        "best_relation_masks": None,
        "best_relation_messages": None,
        "witness": None,
        "refutation_certificate": None,
    }
    if best_assign is not None:
        assign_map = {order[i]: best_assign[i] for i in range(nb)}
        result["min_cost"] = best_cost
        result["best_relation_masks"] = assign_map
        result["best_relation_messages"] = {
            g: list(relation_canonical_message(assign_map[g], n)) for g in order
        }
        witness = build_witness(comp, assign_map)
        if not witness["verification"]["passed"]:
            raise AssertionError(f"internal witness verification failed: "
                                 f"{witness['verification']}")
        result["witness"] = witness
    else:
        if want_tree:
            if tree is None:
                raise AssertionError("infeasible solve did not produce a refutation tree")
            result["refutation_certificate"] = {
                "kind": "collision_refutation_tree",
                "n": n,
                "groups": order,
                "solver_caps": {
                    "max_n": MAX_AUDIT_N,
                    "max_groups": MAX_EDGE_GROUPS,
                    "max_domain_product": MAX_DOMAIN_PRODUCT,
                },
                "tree": tree,
            }
    return result


# ---------------------------------------------------------------------------
# Independent checker for refutation-tree negative certificates
# ---------------------------------------------------------------------------


def check_refutation_certificate(net: Dict[str, Any], cert: Dict[str, Any]) -> Dict[str, Any]:
    """Independently check a collision-refutation tree.

    The checker recompiles the network, recomputes every static domain from
    scratch, and verifies that every split covers exactly its full domain and
    every leaf is a genuine violation under the partial assignment of its path.
    """
    comp = compile_network(net)
    n = comp["n"]
    order = comp["topo_groups"]
    nb = len(order)
    if not isinstance(cert, dict) or cert.get("kind") != "collision_refutation_tree":
        return {"passed": False, "failure": "invalid certificate kind",
                "nodes_checked": 0, "leaves_checked": 0}
    if cert.get("n") != n:
        return {"passed": False, "failure": "certificate n mismatch",
                "nodes_checked": 0, "leaves_checked": 0}
    if cert.get("groups") != order:
        return {"passed": False, "failure": "certificate groups mismatch",
                "nodes_checked": 0, "leaves_checked": 0}
    domains = static_domains(comp)
    pos_of = {g: i for i, g in enumerate(order)}
    nodes_checked = 0
    leaves_checked = 0
    failure: List[str] = []

    def bad(msg: str) -> bool:
        failure.append(msg)
        return False

    def verify_node(node: Any, pos: int, prefix: List[int]) -> bool:
        nonlocal nodes_checked, leaves_checked
        nodes_checked += 1
        if not isinstance(node, dict):
            return bad(f"node at pos {pos} is not a dict")
        kind = node.get("type")
        if kind == "leaf":
            leaves_checked += 1
            reason = node.get("reason")
            if reason == "empty_domain":
                if pos >= nb:
                    return bad("empty_domain leaf past end of topological order")
                g = node.get("group")
                if g != order[pos]:
                    return bad(f"empty_domain group {g} != {order[pos]}")
                if domains[g]:
                    return bad(f"empty_domain false: group {g} has {len(domains[g])} values")
                return True
            if reason == "vertex_violation":
                vid = node.get("vertex")
                out_g = node.get("out_group")
                if vid not in comp["vertices"]:
                    return bad(f"vertex_violation unknown vertex {vid}")
                v = comp["vertices"][vid]
                if out_g not in pos_of or pos_of[out_g] >= pos:
                    return bad(f"vertex_violation out_group {out_g} not assigned")
                q = pos_of[out_g]
                if prefix[q] != node.get("out_relation"):
                    return bad("vertex_violation out_relation mismatch")
                meet = universal_relation(n)
                for eid in v["in"]:
                    gp = pos_of[comp["edges"][eid]["group"]]
                    if gp >= pos:
                        return bad(f"vertex_violation input group {gp} not assigned")
                    meet &= prefix[gp]
                if relation_subset(meet, prefix[q]):
                    return bad(f"vertex_violation false at vertex {vid}")
                return True
            if reason == "output_violation":
                oid = node.get("output")
                if oid not in comp["outputs"]:
                    return bad(f"output_violation unknown output {oid}")
                o = comp["outputs"][oid]
                if o["kind"] == "edges":
                    meet = universal_relation(n)
                    for eid in o["in"]:
                        gp = pos_of[comp["edges"][eid]["group"]]
                        if gp >= pos:
                            return bad(f"output_violation input group {gp} not assigned")
                        meet &= prefix[gp]
                else:
                    meet = universal_relation(n)
                    for name in o["bypass_inputs"]:
                        meet &= comp["boundary"][name]["relation"]
                if relation_subset(meet, o["F_relation"]):
                    return bad(f"output_violation false at output {oid}")
                return True
            if reason == "budget_violation":
                coord = node.get("coordinate")
                if coord not in comp["budgets"]:
                    return bad(f"budget_violation unknown budget coordinate {coord}")
                partial = bool(node.get("partial", False))
                if partial:
                    if pos >= nb:
                        return bad("partial budget_violation at complete assignment")
                else:
                    if pos != nb:
                        return bad("full budget_violation before complete assignment")
                pcost = _prefix_cost(comp, order, prefix)
                if pcost[coord] <= comp["budgets"][coord]:
                    return bad(f"budget_violation false on {coord}: "
                               f"{pcost[coord]} <= {comp['budgets'][coord]}")
                return True
            return bad(f"unknown leaf reason {reason}")
        if kind == "split":
            if pos >= nb:
                return bad("split past end of topological order")
            g = node.get("group")
            if g != order[pos]:
                return bad(f"split group {g} != {order[pos]}")
            dom = domains[g]
            children = node.get("children")
            if not isinstance(children, list):
                return bad(f"split children missing for {g}")
            rels = [child.get("relation") for child in children]
            if len(rels) != len(set(rels)):
                return bad(f"duplicate child relation in split {g}")
            if set(rels) != set(dom):
                return bad(f"split {g} children do not cover domain "
                           f"({len(rels)} vs {len(dom)})")
            for child in children:
                rel = child.get("relation")
                if rel not in dom:
                    return bad(f"child relation {rel} not in domain of {g}")
                if not verify_node(child.get("subtree"), pos + 1, prefix + [rel]):
                    return False
            return True
        return bad(f"unknown node type {kind}")

    tree = cert.get("tree")
    ok = verify_node(tree, 0, [])
    return {
        "passed": ok,
        "failure": None if ok else (failure[0] if failure else "unknown failure"),
        "nodes_checked": nodes_checked,
        "leaves_checked": leaves_checked,
    }


# ---------------------------------------------------------------------------
# Plain product enumeration cross-check and forwards forced finest relations
# ---------------------------------------------------------------------------


def brute_force_feasible(net: Dict[str, Any]) -> Dict[str, Any]:
    """Plain product enumeration over all static collision-set domains."""
    comp = compile_network(net)
    n = comp["n"]
    order = comp["topo_groups"]
    domains_map = static_domains(comp)
    domains = [domains_map[g] for g in order]
    domain_product = 1
    for dom in domains:
        domain_product *= len(dom)
    if domain_product > MAX_DOMAIN_PRODUCT:
        raise AuditCapError(
            f"audit cap domain product <= {MAX_DOMAIN_PRODUCT} exceeded: {domain_product}")
    pos_of = {g: i for i, g in enumerate(order)}

    boundary_ok = True
    for o in comp["outputs"].values():
        if o["kind"] != "boundary":
            continue
        meet = universal_relation(n)
        for name in o["bypass_inputs"]:
            meet &= comp["boundary"][name]["relation"]
        if not relation_subset(meet, o["F_relation"]):
            boundary_ok = False
            break

    checked = 0
    feasible_count = 0
    for combo in product(*domains):
        checked += 1
        if not boundary_ok:
            continue
        ok = True
        for g in order:
            prod = comp["producer"][g]
            if prod["kind"] == "vertex":
                meet = universal_relation(n)
                for eid in prod["in_edges"]:
                    meet &= combo[pos_of[comp["edges"][eid]["group"]]]
                if not relation_subset(meet, combo[pos_of[g]]):
                    ok = False
                    break
        if not ok:
            continue
        for o in comp["outputs"].values():
            if o["kind"] != "edges":
                continue
            meet = universal_relation(n)
            for eid in o["in"]:
                meet &= combo[pos_of[comp["edges"][eid]["group"]]]
            if not relation_subset(meet, o["F_relation"]):
                ok = False
                break
        if not ok:
            continue
        assign = {order[i]: combo[i] for i in range(len(order))}
        cost = assignment_cost(comp, assign)
        if _partial_budget_violation(comp, cost) is not None:
            continue
        feasible_count += 1
    return {
        "feasible": feasible_count > 0,
        "feasible_assignments": feasible_count,
        "assignments_checked": checked,
    }


def finest_forced_relations(net: Dict[str, Any]) -> Dict[str, Any]:
    """Independent forward least-collision (finest allowed) propagation."""
    comp = compile_network(net)
    n = comp["n"]
    order = comp["topo_groups"]
    forced: Dict[str, int] = {}
    for g in order:
        prod = comp["producer"][g]
        if prod["kind"] == "source":
            rel = prod["base_relation"]
        else:
            rel = universal_relation(n)
            for eid in prod["in_edges"]:
                rel &= forced[comp["edges"][eid]["group"]]
        forced[g] = rel
    failures: List[str] = []
    for oid, o in comp["outputs"].items():
        if o["kind"] == "edges":
            meet = universal_relation(n)
            for eid in o["in"]:
                meet &= forced[comp["edges"][eid]["group"]]
        else:
            meet = universal_relation(n)
            for name in o["bypass_inputs"]:
                meet &= comp["boundary"][name]["relation"]
        if not relation_subset(meet, o["F_relation"]):
            failures.append(f"output {oid} not decodable from forced incoming meet")
    return {
        "extendable": len(failures) == 0,
        "failures": failures,
        "forced_relations": {
            g: list(relation_canonical_message(forced[g], n)) for g in order
        },
        "forced_class_counts": {
            g: relation_class_count(forced[g], n) for g in order
        },
    }
