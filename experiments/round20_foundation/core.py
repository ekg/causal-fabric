"""Round-20 lane `round20_foundation`: operational semantics and compatibility.

Self-contained exact core.  Everything is finite and exact: finite nonempty set
``X = {0, ..., n-1}``, executable total local tables, typed finite DAGs with a
declared topological order, declared wire codebooks and capacities, sink demand
maps, free fanout and uncharged boundaries, an exact partition-lattice
representation (restricted-growth strings), constructive decoder extension,
capacity coding, an exact bounded backtracking solver/selector and exact
certificate verification over all ``x in X``.

No floating point, no random numbers, no wall clock, no third-party or
sibling-lane imports.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# Declared finite caps.  They bound finite enumerations/solver checks only; the
# local quotient-factorization and DAG correspondence theorems are analytic for
# all finite X and finite typed DAGs.
MAX_SOLVER_N = 4
MAX_SOLVER_WIRES = 6
MAX_TABLE_ENTRIES = 4096


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


# ---------------------------------------------------------------------------
# Partitions of a finite set X = {0, ..., n-1}; canonical RGS representation
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def all_partitions(n: int) -> Tuple[Tuple[int, ...], ...]:
    """All set partitions of ``{0, ..., n-1}`` as canonical RGS tuples."""
    _require(_is_int(n) and n >= 0, "n must be a nonnegative integer")
    if n == 0:
        return ((),)
    out: List[Tuple[int, ...]] = []

    def rec(prefix: List[int], maxv: int) -> None:
        if len(prefix) == n:
            out.append(tuple(prefix))
            return
        for v in range(maxv + 2):
            prefix.append(v)
            rec(prefix, v if v > maxv else maxv)
            prefix.pop()

    rec([0], 0)
    return tuple(out)


def rgs_from_values(values: Sequence[Any]) -> Tuple[int, ...]:
    """Canonical restricted-growth string of the kernel partition of values."""
    seen: Dict[Any, int] = {}
    out: List[int] = []
    for v in values:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def kernel_rgs(values: Sequence[Any]) -> Tuple[int, ...]:
    return rgs_from_values(values)


def is_canonical_rgs(rgs: Sequence[int], n: int) -> bool:
    """True iff ``rgs`` is a canonical restricted-growth string on n points."""
    if not _is_int(n) or n < 0 or len(rgs) != n:
        return False
    if n == 0:
        return True
    if not _is_int(rgs[0]) or rgs[0] != 0:
        return False
    max_seen = 0
    for v in rgs[1:]:
        if not _is_int(v) or v < 0 or v > max_seen + 1:
            return False
        if v > max_seen:
            max_seen = v
    return True


def class_count(rgs: Sequence[int]) -> int:
    if len(rgs) == 0:
        return 0
    _require(all(_is_int(v) for v in rgs), "RGS entries must be integers")
    return max(rgs) + 1


def class_blocks(rgs: Sequence[int]) -> Tuple[Tuple[int, ...], ...]:
    k = class_count(rgs)
    blocks: List[List[int]] = [[] for _ in range(k)]
    for x, c in enumerate(rgs):
        blocks[c].append(x)
    return tuple(tuple(b) for b in blocks)


def universal_rgs(n: int) -> Tuple[int, ...]:
    _require(_is_int(n) and n >= 1, "n must be a positive integer")
    return (0,) * n


def discrete_rgs(n: int) -> Tuple[int, ...]:
    _require(_is_int(n) and n >= 1, "n must be a positive integer")
    return tuple(range(n))


def refines(a: Sequence[int], b: Sequence[int]) -> bool:
    """True iff ``ker(a)`` is a subset of ``ker(b)`` (a is finer than b).

    Equivalently every pair identified by ``a`` is identified by ``b``.
    """
    _require(len(a) == len(b), "partitions must live on the same finite set")
    amap: Dict[int, int] = {}
    for ca, cb in zip(a, b):
        prev = amap.get(ca)
        if prev is None:
            amap[ca] = cb
        elif prev != cb:
            return False
    return True


def meet_rgs(a: Sequence[int], b: Sequence[int]) -> Tuple[int, ...]:
    """Meet = intersection of the two equivalence relations (RGS canonical)."""
    _require(len(a) == len(b), "partitions must live on the same finite set")
    return rgs_from_values([(ca, cb) for ca, cb in zip(a, b)])


def meet_kernels(rsgs: Sequence[Sequence[int]], n: int) -> Tuple[int, ...]:
    """Intersection of a finite family of kernels; empty family = top = X x X."""
    _require(_is_int(n) and n >= 1, "n must be a positive integer")
    cur: Tuple[int, ...] = universal_rgs(n)
    for r in rsgs:
        _require(len(r) == n, "kernel must have length n")
        cur = meet_rgs(cur, r)
    return cur


# ---------------------------------------------------------------------------
# Exact local executable tables and constructive decoder extension
# ---------------------------------------------------------------------------


def _check_alphabet(alphabet: Sequence[Any], label: str) -> Tuple[int, ...]:
    _require(isinstance(alphabet, (list, tuple)), f"{label} must be a list/tuple")
    _require(len(alphabet) >= 1, f"{label} must be nonempty")
    vals = tuple(alphabet)
    _require(all(_is_int(v) for v in vals), f"{label} symbols must be integers")
    _require(len(set(vals)) == len(vals), f"{label} symbols must be distinct")
    return vals


def _check_map_values(values: Sequence[Any], n: int, alphabet: Sequence[int],
                      label: str) -> Tuple[int, ...]:
    _require(isinstance(values, (list, tuple)), f"{label} must be a list/tuple")
    _require(len(values) == n, f"{label} must have length n={n}")
    vals = tuple(values)
    _require(all(_is_int(v) for v in vals), f"{label} values must be integers")
    aset = set(alphabet)
    _require(all(v in aset for v in vals), f"{label} values must lie in declared alphabet")
    return vals


def product_tuples(in_alphabets: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
    """Deterministic ordered full product of declared input alphabets."""
    alphabets = [tuple(a) for a in in_alphabets]
    _require(all(len(a) >= 1 for a in alphabets), "input alphabets must be nonempty")
    if not alphabets:
        return ((),)
    return tuple(tuple(int(v) for v in tup) for tup in product(*alphabets))


def local_table_exists(in_maps: Sequence[Sequence[int]],
                       out_map: Sequence[int]) -> bool:
    """Direct executable test: exists total g with out_map = g(in_maps)?

    ``in_maps`` is a sequence of finite maps X -> A_i represented by value
    tuples of common length n; ``out_map`` is a map X -> A_out.  An empty
    incoming family uses the singleton tuple () for every x, so only constant
    output maps are computable.
    """
    n = len(out_map)
    if any(len(m) != n for m in in_maps):
        raise ValueError("all maps must have the same finite domain")
    table: Dict[Tuple[int, ...], int] = {}
    for x in range(n):
        key = tuple(m[x] for m in in_maps)
        val = out_map[x]
        if key in table:
            if table[key] != val:
                return False
        else:
            table[key] = val
    return True


def local_factorization_condition(in_rgs: Sequence[Sequence[int]],
                                  out_rgs: Sequence[int]) -> bool:
    """Analytic prediction: meet_i ker(in_i) refines ker(out), empty meet = top."""
    n = len(out_rgs)
    _require(n >= 1, "finite nonempty domain required")
    for r in in_rgs:
        _require(len(r) == n, "all kernels must have length n")
    return refines(meet_kernels(in_rgs, n), out_rgs)


def constructive_decoder_extension(
    in_maps: Sequence[Sequence[int]],
    out_map: Sequence[int],
    in_alphabets: Sequence[Sequence[int]],
    out_alphabet: Sequence[int],
    fill_symbol: int | None = None,
) -> Dict[str, Any]:
    """Construct all reachable-tuple table entries and extend arbitrarily off-image.

    Returns a report with ``well_defined``.  When well-defined, ``table`` is a
    total function over the full declared product of ``in_alphabets`` mapping
    into ``out_alphabet``.  The table is unique on the reachable tuple image of
    the input maps; every inaccessible tuple is filled with ``fill_symbol``
    (default: first symbol of ``out_alphabet``).  The exact number of total
    extensions is ``|out_alphabet| ** inaccessible_count``.
    """
    _require(len(in_maps) == len(in_alphabets),
             "one declared alphabet is required per incoming map")
    out_alpha = _check_alphabet(out_alphabet, "out_alphabet")
    in_alphas = tuple(_check_alphabet(a, f"in_alphabets[{i}]")
                      for i, a in enumerate(in_alphabets))
    n = len(out_map)
    _require(n >= 1, "finite nonempty domain required")
    for i, m in enumerate(in_maps):
        _require(len(m) == n, f"in_maps[{i}] must have length n")
        _check_map_values(m, n, in_alphas[i], f"in_maps[{i}]")
    _check_map_values(out_map, n, out_alpha, "out_map")

    reachable: Dict[Tuple[int, ...], int] = {}
    first_x: Dict[Tuple[int, ...], int] = {}
    for x in range(n):
        key = tuple(m[x] for m in in_maps)
        val = out_map[x]
        if key in reachable and reachable[key] != val:
            return {
                "well_defined": False,
                "conflict": {
                    "tuple": list(key),
                    "x": x,
                    "previous_x": first_x[key],
                    "out_values": [reachable[key], val],
                },
                "table": None,
            }
        if key not in reachable:
            reachable[key] = val
            first_x[key] = x

    fill = out_alpha[0] if fill_symbol is None else fill_symbol
    _require(fill in set(out_alpha), "fill_symbol must lie in out_alphabet")
    full = product_tuples(in_alphas)
    reachable_tuples = tuple(k for k in full if k in reachable)
    inaccessible_tuples = tuple(k for k in full if k not in reachable)
    table = {k: reachable.get(k, fill) for k in full}
    return {
        "well_defined": True,
        "table": table,
        "n": n,
        "in_maps_count": len(in_maps),
        "reachable_tuples": reachable_tuples,
        "inaccessible_tuples": inaccessible_tuples,
        "reachable_count": len(reachable_tuples),
        "inaccessible_count": len(inaccessible_tuples),
        "total_domain_size": len(full),
        "out_alphabet_size": len(out_alpha),
        "extension_count": len(out_alpha) ** len(inaccessible_tuples),
        "fill_symbol": fill,
    }


def unary_restricted_gate_exists(in_maps: Sequence[Sequence[int]],
                                 out_map: Sequence[int]) -> bool:
    """Restricted gate class: table may read at most one incoming coordinate."""
    if not in_maps:
        return local_table_exists([], out_map)
    return any(local_table_exists([m], out_map) for m in in_maps)


def unary_restricted_kernel_condition(in_rgs: Sequence[Sequence[int]],
                                      out_rgs: Sequence[int]) -> bool:
    """Kernel prediction for the arity-at-most-1 restricted gate class."""
    n = len(out_rgs)
    _require(n >= 1, "finite nonempty domain required")
    if not in_rgs:
        return refines(universal_rgs(n), out_rgs)
    return any(refines(r, out_rgs) for r in in_rgs)


# ---------------------------------------------------------------------------
# Capacity coding
# ---------------------------------------------------------------------------


def bit_ceiling(class_count_value: int) -> int:
    """Exact ceil(log2 k) for integer k >= 1, as 0 for k=1."""
    _require(_is_int(class_count_value) and class_count_value >= 1,
             "class count must be a positive integer")
    return (class_count_value - 1).bit_length()


def canonical_binary_code(k: int) -> Tuple[Tuple[int, ...], ...]:
    """First k lexicographic binary words of length ceil(log2 k)."""
    b = bit_ceiling(k)
    words = tuple(tuple(int(bit) for bit in w) for w in product((0, 1), repeat=b))
    return words[:k]


def capacity_code_certificate(rgs: Sequence[int]) -> Dict[str, Any]:
    """Exact coding certificate: canonical class/binary code, length, roundtrip."""
    k = class_count(rgs)
    bits = bit_ceiling(k)
    codes = canonical_binary_code(k)
    code_map = {c: codes[c] for c in range(k)}
    inverse = {codes[c]: c for c in range(k)}
    encoded = tuple(code_map[c] for c in rgs)
    decoded = tuple(inverse[w] for w in encoded)
    min_ok = (pow(2, bits) >= k) and (bits == 0 or pow(2, bits - 1) < k)
    return {
        "class_count": k,
        "bit_ceiling": bits,
        "code_count": len(codes),
        "all_code_lengths_equal_bit_ceiling": all(len(w) == bits for w in codes),
        "codes_injective": len(set(codes)) == k,
        "minimal_bit_length": min_ok,
        "roundtrip_ok": decoded == tuple(rgs),
        "codes": [list(w) for w in codes],
    }


def class_codebook(alphabet: Sequence[int], k: int) -> Tuple[int, ...]:
    """Canonical prefix codebook: first k declared symbols, injective iff k fits."""
    alpha = _check_alphabet(alphabet, "alphabet")
    _require(_is_int(k) and k >= 1, "k must be a positive integer")
    _require(k <= len(alpha), "codebook cannot inject k classes into fewer symbols")
    return alpha[:k]


def codebook_fits(k: int, alphabet_size: int) -> bool:
    _require(_is_int(k) and k >= 1, "k must be a positive integer")
    _require(_is_int(alphabet_size) and alphabet_size >= 1,
             "alphabet_size must be a positive integer")
    return k <= alphabet_size


def effective_capacity(n: int, cap: int, alphabet_size: int) -> int:
    """max classes allowed by carrier size, declared capacity and codebook size."""
    _require(_is_int(n) and n >= 1, "n must be positive")
    _require(_is_int(cap) and cap >= 1, "cap must be positive")
    _require(_is_int(alphabet_size) and alphabet_size >= 1,
             "alphabet_size must be positive")
    return min(n, cap, alphabet_size)


# ---------------------------------------------------------------------------
# Table JSON helpers
# ---------------------------------------------------------------------------


def table_to_json(table: Dict[Tuple[int, ...], int]) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    for key in sorted(table.keys()):
        entries.append({"in": list(key), "out": table[key]})
    return entries


def table_from_json(entries: Sequence[Dict[str, Any]]) -> Dict[Tuple[int, ...], int]:
    out: Dict[Tuple[int, ...], int] = {}
    for entry in entries:
        key = tuple(entry["in"])
        _require(key not in out, "duplicate table input tuple")
        out[key] = entry["out"]
    return out


# ---------------------------------------------------------------------------
# Typed finite DAG network: validation and compilation
# ---------------------------------------------------------------------------


_NODE_KEYS = {
    "source": {"id", "kind", "observations", "out"},
    "gate": {"id", "kind", "in", "out"},
    "sink": {"id", "kind", "in", "demand", "demand_alphabet"},
}


def _check_node_keys(node: Dict[str, Any], kind: str, node_id: str) -> None:
    allowed = _NODE_KEYS[kind]
    extra = set(node.keys()) - allowed
    missing = allowed - set(node.keys())
    _require(not extra, f"node {node_id} has unknown keys {sorted(extra)}")
    _require(not missing, f"node {node_id} is missing keys {sorted(missing)}")


def compile_network(net: Dict[str, Any]) -> Dict[str, Any]:
    """Validate a typed finite DAG network and compile its typed structure.

    Network schema (JSON-compatible):
      n: int >= 1
      observations: [{id, alphabet, values(length n)}]
      wires: [{id, alphabet, capacity}]
      nodes:
        {id, kind:"source", observations:[obs ids], out:wire id}
        {id, kind:"gate", in:[wire ids], out:wire id}
        {id, kind:"sink", in:[wire ids], demand(length n), demand_alphabet}
      topo_order: declared permutation of all node ids

    Fanout is free: one wire may occur in any number of consumer input lists
    (and charged once).  Boundary observations and sink demands are uncharged.
    """
    _require(isinstance(net, dict), "network must be a dict")
    allowed_top = {"n", "observations", "wires", "nodes", "topo_order"}
    extra_top = set(net.keys()) - allowed_top
    _require(not extra_top, f"network has unknown keys {sorted(extra_top)}")
    for key in allowed_top:
        _require(key in net, f"network missing key {key}")
    n = net["n"]
    _require(_is_int(n) and n >= 1, "n must be a positive integer")

    # Observations (executable boundary maps, uncharged).
    obs_list = net["observations"]
    _require(isinstance(obs_list, (list, tuple)), "observations must be a list")
    observations: Dict[str, Dict[str, Any]] = {}
    for raw in obs_list:
        _require(isinstance(raw, dict) and set(raw.keys()) == {"id", "alphabet", "values"},
                 "observation must have {id, alphabet, values}")
        oid = raw["id"]
        _require(isinstance(oid, str) and len(oid) > 0, "observation id must be nonempty str")
        _require(oid not in observations, f"duplicate observation id {oid}")
        alpha = _check_alphabet(raw["alphabet"], f"observation {oid} alphabet")
        values = _check_map_values(raw["values"], n, alpha, f"observation {oid} values")
        rgs = kernel_rgs(values)
        observations[oid] = {
            "id": oid,
            "alphabet": alpha,
            "values": values,
            "kernel_rgs": rgs,
            "kernel_class_count": class_count(rgs),
        }

    # Wires with declared codebook alphabet and capacity.
    wire_list = net["wires"]
    _require(isinstance(wire_list, (list, tuple)), "wires must be a list")
    wires: Dict[str, Dict[str, Any]] = {}
    wire_decl_index: Dict[str, int] = {}
    for idx, raw in enumerate(wire_list):
        _require(isinstance(raw, dict) and set(raw.keys()) == {"id", "alphabet", "capacity"},
                 "wire must have {id, alphabet, capacity}")
        wid = raw["id"]
        _require(isinstance(wid, str) and len(wid) > 0, "wire id must be nonempty str")
        _require(wid not in wires, f"duplicate wire id {wid}")
        alpha = _check_alphabet(raw["alphabet"], f"wire {wid} alphabet")
        cap = raw["capacity"]
        _require(_is_int(cap) and cap >= 1, f"wire {wid} capacity must be positive int")
        wires[wid] = {
            "id": wid,
            "alphabet": alpha,
            "capacity": cap,
            "alphabet_size": len(alpha),
            "effective_capacity": effective_capacity(n, cap, len(alpha)),
            "capacity_only_limit": min(n, cap),
        }
        wire_decl_index[wid] = idx

    # Nodes (sources, local gates, sinks).
    node_list = net["nodes"]
    _require(isinstance(node_list, (list, tuple)), "nodes must be a list")
    nodes: Dict[str, Dict[str, Any]] = {}
    for raw in node_list:
        _require(isinstance(raw, dict), "node must be a dict")
        nid = raw.get("id")
        kind = raw.get("kind")
        _require(isinstance(nid, str) and len(nid) > 0, "node id must be nonempty str")
        _require(nid not in nodes, f"duplicate node id {nid}")
        _require(kind in _NODE_KEYS, f"node {nid} has invalid kind {kind!r}")
        _check_node_keys(raw, kind, nid)

        if kind == "source":
            olist = raw["observations"]
            _require(isinstance(olist, (list, tuple)), f"source {nid} observations must be a list")
            _require(len(set(olist)) == len(olist), f"source {nid} duplicate observations")
            for oid in olist:
                _require(oid in observations, f"source {nid} unknown observation {oid}")
            out = raw["out"]
            _require(out in wires, f"source {nid} unknown out wire {out}")
            in_alphabets = tuple(observations[o]["alphabet"] for o in olist)
            out_alpha = wires[out]["alphabet"]
            in_wires: Tuple[str, ...] = ()
            node_rec: Dict[str, Any] = {
                "id": nid,
                "kind": kind,
                "observations": tuple(olist),
                "in": in_wires,
                "out": out,
                "in_alphabets": in_alphabets,
                "out_alphabet": out_alpha,
            }
        elif kind == "gate":
            ins = raw["in"]
            _require(isinstance(ins, (list, tuple)), f"gate {nid} in must be a list")
            _require(len(ins) >= 1, f"gate {nid} needs at least one input wire")
            _require(len(set(ins)) == len(ins), f"gate {nid} duplicate input wires")
            for w in ins:
                _require(w in wires, f"gate {nid} unknown input wire {w}")
            out = raw["out"]
            _require(out in wires, f"gate {nid} unknown out wire {out}")
            in_alphabets = tuple(wires[w]["alphabet"] for w in ins)
            out_alpha = wires[out]["alphabet"]
            node_rec = {
                "id": nid,
                "kind": kind,
                "observations": (),
                "in": tuple(ins),
                "out": out,
                "in_alphabets": in_alphabets,
                "out_alphabet": out_alpha,
            }
        else:  # sink
            ins = raw["in"]
            _require(isinstance(ins, (list, tuple)), f"sink {nid} in must be a list")
            _require(len(ins) >= 1, f"sink {nid} needs at least one input wire")
            _require(len(set(ins)) == len(ins), f"sink {nid} duplicate input wires")
            for w in ins:
                _require(w in wires, f"sink {nid} unknown input wire {w}")
            dalpha = _check_alphabet(raw["demand_alphabet"], f"sink {nid} demand_alphabet")
            dvals = _check_map_values(raw["demand"], n, dalpha, f"sink {nid} demand")
            drgs = kernel_rgs(dvals)
            node_rec = {
                "id": nid,
                "kind": kind,
                "observations": (),
                "in": tuple(ins),
                "out": None,
                "in_alphabets": tuple(wires[w]["alphabet"] for w in ins),
                "out_alphabet": dalpha,
                "demand_values": dvals,
                "demand_rgs": drgs,
            }

        # Table domain size cap and typed signature metadata.
        domain_size = 1
        for a in node_rec["in_alphabets"]:
            domain_size *= len(a)
        _require(domain_size <= MAX_TABLE_ENTRIES,
                 f"node {nid} table domain size {domain_size} exceeds cap {MAX_TABLE_ENTRIES}")
        node_rec["table_domain_size"] = domain_size
        nodes[nid] = node_rec

    # Every wire must have exactly one producer node (source or gate).
    wire_producer: Dict[str, str] = {}
    for nid, rec in nodes.items():
        if rec["kind"] in ("source", "gate"):
            out = rec["out"]
            _require(out not in wire_producer,
                     f"wire {out} has multiple producers ({wire_producer.get(out)}, {nid})")
            wire_producer[out] = nid
    for wid in wires:
        _require(wid in wire_producer, f"wire {wid} has no producer node")

    # Declared topological order must be a valid permutation respecting producers.
    topo = net["topo_order"]
    _require(isinstance(topo, (list, tuple)), "topo_order must be a list")
    _require(len(set(topo)) == len(topo), "topo_order contains duplicate node ids")
    _require(set(topo) == set(nodes.keys()),
             "topo_order must be a permutation of all node ids")
    node_index = {nid: i for i, nid in enumerate(topo)}
    for nid, rec in nodes.items():
        for w in rec["in"]:
            producer = wire_producer[w]
            _require(node_index[producer] < node_index[nid],
                     f"declared topo_order violates producer {producer} before consumer {nid}")

    # Consumers (fanout/free reuse) recorded in topo order for determinism.
    consumers: Dict[str, Tuple[str, ...]] = {wid: tuple() for wid in wires}
    for nid in topo:
        for w in nodes[nid]["in"]:
            consumers[w] = consumers[w] + (nid,)

    # Wire order induced by producer position in declared topo order (strict,
    # because each source/gate produces exactly one wire).
    wire_order = tuple(sorted(wires.keys(),
                              key=lambda w: (node_index[wire_producer[w]],
                                             wire_decl_index[w])))
    for i in range(1, len(wire_order)):
        _require(node_index[wire_producer[wire_order[i - 1]]] <
                 node_index[wire_producer[wire_order[i]]],
                 "wire order not strictly induced by declared topo_order")

    return {
        "n": n,
        "observations": observations,
        "wires": wires,
        "nodes": nodes,
        "topo_order": tuple(topo),
        "node_index": node_index,
        "wire_producer": wire_producer,
        "wire_order": wire_order,
        "consumers": consumers,
        "table_cap": MAX_TABLE_ENTRIES,
    }


# ---------------------------------------------------------------------------
# Operational verification (Problem P1) and derived partition semantics
# ---------------------------------------------------------------------------


def verify_operational_realization(
    net: Dict[str, Any],
    realization: Dict[str, Any],
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Exact checker for one simultaneous assignment: messages, total tables, all x."""
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    errors: List[str] = []
    error_count = 0

    def add_error(msg: str) -> None:
        nonlocal error_count
        error_count += 1
        if len(errors) < 50:
            errors.append(msg)

    _require(isinstance(realization, dict), "realization must be a dict")
    _require("messages" in realization and "tables" in realization,
             "realization must contain messages and tables")
    messages = realization["messages"]
    tables = realization["tables"]
    _require(isinstance(messages, dict), "messages must be a dict")
    _require(isinstance(tables, dict), "tables must be a dict")

    message_checks = 0
    capacity_checks = 0
    image_sizes: Dict[str, int] = {}
    msg_valid: Dict[str, bool] = {}

    if set(messages.keys()) != set(comp["wires"].keys()):
        add_error("messages keys must equal wire ids")
    for wid in comp["wire_order"]:
        wrec = comp["wires"][wid]
        if wid not in messages:
            add_error(f"missing message for wire {wid}")
            msg_valid[wid] = False
            continue
        raw = messages[wid]
        if not isinstance(raw, (list, tuple)) or len(raw) != n:
            add_error(f"message for wire {wid} must have length n={n}")
            msg_valid[wid] = False
            continue
        vals = tuple(raw)
        if not all(_is_int(v) for v in vals):
            add_error(f"message for wire {wid} must contain integers")
            msg_valid[wid] = False
            continue
        if not all(v in set(wrec["alphabet"]) for v in vals):
            add_error(f"message for wire {wid} has value outside declared alphabet")
            msg_valid[wid] = False
            continue
        msg_valid[wid] = True
        message_checks += 1
        k = len(set(vals))
        image_sizes[wid] = k
        capacity_checks += 1
        if k > wrec["capacity"]:
            add_error(f"wire {wid} capacity exceeded: {k} > {wrec['capacity']}")

    table_checks = 0
    table_ok: Dict[str, bool] = {}
    if set(tables.keys()) != set(comp["nodes"].keys()):
        add_error("tables keys must equal node ids")
    full_domains: Dict[str, Tuple[Tuple[int, ...], ...]] = {
        nid: product_tuples(rec["in_alphabets"]) for nid, rec in comp["nodes"].items()
    }
    for nid, rec in comp["nodes"].items():
        if nid not in tables or not isinstance(tables[nid], dict):
            add_error(f"missing or non-dict table for node {nid}")
            table_ok[nid] = False
            continue
        table = tables[nid]
        full = full_domains[nid]
        domain_set = set(full)
        keys = set(table.keys())
        if keys != domain_set:
            missing = len(domain_set - keys)
            extra = len(keys - domain_set)
            add_error(f"table for node {nid} is not total on declared product "
                      f"(missing={missing}, extra={extra})")
            table_ok[nid] = False
            continue
        out_alpha = set(rec["out_alphabet"])
        bad_vals = [v for v in table.values()
                    if not _is_int(v) or v not in out_alpha]
        if bad_vals:
            add_error(f"table for node {nid} has output outside declared alphabet")
            table_ok[nid] = False
            continue
        table_ok[nid] = True
        table_checks += len(full)

    equations = 0
    if all(msg_valid.values()) and all(table_ok.values()):
        for nid in comp["topo_order"]:
            rec = comp["nodes"][nid]
            table = tables[nid]
            if rec["kind"] == "source":
                obs_maps = tuple(comp["observations"][o]["values"]
                                 for o in rec["observations"])
                out_msg = messages[rec["out"]]
                for x in range(n):
                    key = tuple(m[x] for m in obs_maps)
                    expected = out_msg[x]
                    got = table.get(key)
                    equations += 1
                    if got != expected:
                        add_error(f"source node {nid} equation mismatch at x={x}: "
                                  f"table[{list(key)}]={got} expected {expected}")
            elif rec["kind"] == "gate":
                in_msgs = tuple(messages[w] for w in rec["in"])
                out_msg = messages[rec["out"]]
                for x in range(n):
                    key = tuple(m[x] for m in in_msgs)
                    expected = out_msg[x]
                    got = table.get(key)
                    equations += 1
                    if got != expected:
                        add_error(f"gate node {nid} equation mismatch at x={x}: "
                                  f"table[{list(key)}]={got} expected {expected}")
            else:
                in_msgs = tuple(messages[w] for w in rec["in"])
                for x in range(n):
                    key = tuple(m[x] for m in in_msgs)
                    expected = rec["demand_values"][x]
                    got = table.get(key)
                    equations += 1
                    if got != expected:
                        add_error(f"sink node {nid} equation mismatch at x={x}: "
                                  f"table[{list(key)}]={got} expected {expected}")

    return {
        "ok": error_count == 0,
        "error_count": error_count,
        "errors": errors,
        "checks": {
            "messages": message_checks,
            "capacities": capacity_checks,
            "table_entries": table_checks,
            "equations": equations,
            "x_evaluated": n,
        },
        "wire_image_sizes": image_sizes,
        "wire_capacities": {w: comp["wires"][w]["capacity"] for w in comp["wire_order"]},
        "wire_effective_capacities": {
            w: comp["wires"][w]["effective_capacity"] for w in comp["wire_order"]
        },
    }


def relation_assignment_from_realization(
    net: Dict[str, Any],
    realization: Dict[str, Any],
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Tuple[int, ...]]:
    """Derive wire kernel partitions from executable wire message maps."""
    comp = compile_network(net) if comp is None else comp
    messages = realization["messages"]
    out: Dict[str, Tuple[int, ...]] = {}
    for wid in comp["wire_order"]:
        _require(wid in messages, f"missing message for wire {wid}")
        vals = tuple(messages[wid])
        _require(len(vals) == comp["n"], f"message for wire {wid} length")
        out[wid] = kernel_rgs(vals)
    return out


def verify_relation_assignment(
    net: Dict[str, Any],
    relations: Dict[str, Sequence[int]],
    comp: Dict[str, Any] | None = None,
    check_codebook: bool = True,
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
) -> Dict[str, Any]:
    """Verify a simultaneous partition assignment against S/G/T/C/(A) and domains."""
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    violations: List[Dict[str, Any]] = []
    checks = {"wires": 0, "capacity_or_codebook": 0,
              "source": 0, "gate": 0, "sink": 0, "local_domains": 0}

    if set(relations.keys()) != set(comp["wires"].keys()):
        violations.append({"kind": "wire_keys",
                           "detail": "relations keys must equal wire ids"})
        return {"ok": False, "violations": violations, "checks": checks,
                "wire_classes": {}, "codebook_checked": check_codebook}

    canon: Dict[str, Tuple[int, ...]] = {}
    for wid in comp["wire_order"]:
        checks["wires"] += 1
        r = tuple(relations[wid])
        if len(r) != n or not is_canonical_rgs(r, n):
            violations.append({"kind": "rgs", "wire": wid,
                               "detail": "relation must be a canonical RGS of length n"})
        canon[wid] = r
    if any(v["kind"] == "rgs" for v in violations):
        return {"ok": False, "violations": violations, "checks": checks,
                "wire_classes": {}, "codebook_checked": check_codebook}

    wire_classes: Dict[str, int] = {}
    for wid in comp["wire_order"]:
        r = canon[wid]
        k = class_count(r)
        wire_classes[wid] = k
        wrec = comp["wires"][wid]
        limit = wrec["effective_capacity"] if check_codebook else wrec["capacity_only_limit"]
        checks["capacity_or_codebook"] += 1
        if k > limit:
            violations.append({
                "kind": "capacity_or_codebook", "wire": wid,
                "detail": (f"class count {k} exceeds "
                           f"{'effective codebook/capacity' if check_codebook else 'capacity-only'}"
                           f" limit {limit}"),
            })

    for nid in comp["topo_order"]:
        rec = comp["nodes"][nid]
        if rec["kind"] == "source":
            checks["source"] += 1
            obs_kernels = tuple(comp["observations"][o]["kernel_rgs"]
                                for o in rec["observations"])
            b = meet_kernels(obs_kernels, n)
            out_r = canon[rec["out"]]
            if not refines(b, out_r):
                violations.append({
                    "kind": "source", "node": nid, "out_wire": rec["out"],
                    "detail": "meet of available observation kernels does not refine output",
                })
        elif rec["kind"] == "gate":
            checks["gate"] += 1
            m = meet_kernels([canon[w] for w in rec["in"]], n)
            out_r = canon[rec["out"]]
            if not refines(m, out_r):
                violations.append({
                    "kind": "gate", "node": nid, "out_wire": rec["out"],
                    "detail": "meet of incoming kernels does not refine output",
                })
        else:
            checks["sink"] += 1
            m = meet_kernels([canon[w] for w in rec["in"]], n)
            if not refines(m, rec["demand_rgs"]):
                violations.append({
                    "kind": "sink", "node": nid,
                    "detail": "meet of incoming kernels does not refine demand kernel",
                })

    if local_domains is not None:
        for wid in comp["wire_order"]:
            checks["local_domains"] += 1
            if wid not in local_domains:
                violations.append({"kind": "local_domain", "wire": wid,
                                   "detail": "missing local domain"})
                continue
            allowed = {tuple(r) for r in local_domains[wid]}
            if canon[wid] not in allowed:
                violations.append({"kind": "local_domain", "wire": wid,
                                   "detail": "relation not in declared local domain"})

    return {
        "ok": len(violations) == 0,
        "violations": violations,
        "checks": checks,
        "wire_classes": wire_classes,
        "codebook_checked": check_codebook,
    }


# ---------------------------------------------------------------------------
# Converse: constructive witness reconstruction (all nodes, total tables)
# ---------------------------------------------------------------------------


def build_operational_witness(
    net: Dict[str, Any],
    relations: Dict[str, Sequence[int]],
    comp: Dict[str, Any] | None = None,
    fill_symbols: Dict[str, int] | None = None,
) -> Dict[str, Any]:
    """Reconstruct an executable operational realization from relation assignment.

    Wire messages use the canonical prefix codebook of each declared wire
    alphabet.  Each source/gate/sink total table is built by constructive
    extension from its reachable tuples; inaccessible tuples are filled with a
    declared symbol (default: first symbol of the node's output alphabet).
    """
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    check = verify_relation_assignment(net, relations, comp=comp, check_codebook=True)
    _require(check["ok"], f"invalid relation assignment: {check['violations'][:3]}")
    fill_symbols = {} if fill_symbols is None else dict(fill_symbols)
    for nid in fill_symbols:
        _require(nid in comp["nodes"], f"fill_symbols refers to unknown node {nid}")

    messages: Dict[str, Tuple[int, ...]] = {}
    for wid in comp["wire_order"]:
        r = tuple(relations[wid])
        k = class_count(r)
        codebook = class_codebook(comp["wires"][wid]["alphabet"], k)
        messages[wid] = tuple(codebook[r[x]] for x in range(n))

    tables: Dict[str, Dict[Tuple[int, ...], int]] = {}
    extension_reports: Dict[str, Dict[str, Any]] = {}
    for nid in comp["topo_order"]:
        rec = comp["nodes"][nid]
        out_alpha = rec["out_alphabet"]
        fill = fill_symbols.get(nid, out_alpha[0])
        if rec["kind"] == "source":
            in_maps = tuple(comp["observations"][o]["values"] for o in rec["observations"])
            in_alphabets = rec["in_alphabets"]
            out_map = messages[rec["out"]]
        elif rec["kind"] == "gate":
            in_maps = tuple(messages[w] for w in rec["in"])
            in_alphabets = rec["in_alphabets"]
            out_map = messages[rec["out"]]
        else:
            in_maps = tuple(messages[w] for w in rec["in"])
            in_alphabets = rec["in_alphabets"]
            out_map = rec["demand_values"]
        ext = constructive_decoder_extension(in_maps, out_map, in_alphabets,
                                             out_alpha, fill_symbol=fill)
        _require(ext["well_defined"],
                 f"relation assignment did not yield well-defined table at node {nid}")
        tables[nid] = ext["table"]
        extension_reports[nid] = {
            "kind": rec["kind"],
            "fill_symbol": ext["fill_symbol"],
            "reachable_count": ext["reachable_count"],
            "inaccessible_count": ext["inaccessible_count"],
            "total_domain_size": ext["total_domain_size"],
            "extension_count": ext["extension_count"],
            "inaccessible_tuples": [list(t) for t in ext["inaccessible_tuples"]],
        }

    return {
        "messages": messages,
        "tables": tables,
        "relations": {wid: tuple(relations[wid]) for wid in comp["wire_order"]},
        "extension_reports": extension_reports,
        "n": n,
    }


def realization_to_json(realization: Dict[str, Any]) -> Dict[str, Any]:
    """Convert an internal realization (tuple keys/tuples) to strict JSON data."""
    out: Dict[str, Any] = {
        "messages": {w: list(realization["messages"][w])
                     for w in sorted(realization["messages"].keys())},
        "tables": {nid: table_to_json(realization["tables"][nid])
                   for nid in sorted(realization["tables"].keys())},
    }
    if "relations" in realization:
        out["relations"] = {w: list(realization["relations"][w])
                            for w in sorted(realization["relations"].keys())}
    if "extension_reports" in realization:
        out["extension_reports"] = {
            nid: dict(realization["extension_reports"][nid])
            for nid in sorted(realization["extension_reports"].keys())
        }
    return out


# ---------------------------------------------------------------------------
# Local admissible domains, exact selection (P2), exact optimization (P3)
# ---------------------------------------------------------------------------


def default_local_domains(
    net: Dict[str, Any],
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Tuple[Tuple[int, ...], ...]]:
    """Wire-local admissible partition sets: capacity/codebook (+ source local).

    For a source-produced wire, local admissibility also requires that the
    message is computable from the source's available observations.  Gate and
    sink constraints involve neighbouring wires and are not unary local
    conditions; that is the source of the selection problem P2.
    """
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    parts = all_partitions(n)
    doms: Dict[str, Tuple[Tuple[int, ...], ...]] = {}
    for wid in comp["wire_order"]:
        wrec = comp["wires"][wid]
        limit = wrec["effective_capacity"]
        cand = [p for p in parts if class_count(p) <= limit]
        prod = comp["nodes"][comp["wire_producer"][wid]]
        if prod["kind"] == "source":
            obs_kernels = tuple(comp["observations"][o]["kernel_rgs"]
                                for o in prod["observations"])
            b = meet_kernels(obs_kernels, n)
            cand = [p for p in cand if refines(b, p)]
        doms[wid] = tuple(cand)
    return doms


def resolve_local_domains(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Tuple[Tuple[int, ...], ...]]:
    """Default model-local domains optionally restricted by declared local sets."""
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    base = default_local_domains(net, comp)
    if local_domains is None:
        return base
    _require(isinstance(local_domains, dict), "local_domains must be a dict")
    extra = set(local_domains.keys()) - set(base.keys())
    _require(not extra, f"local_domains has unknown wires {sorted(extra)}")
    out: Dict[str, Tuple[Tuple[int, ...], ...]] = {}
    for wid in comp["wire_order"]:
        if wid not in local_domains:
            out[wid] = base[wid]
            continue
        allowed: List[Tuple[int, ...]] = []
        seen = set()
        for raw in local_domains[wid]:
            r = tuple(raw)
            _require(len(r) == n and is_canonical_rgs(r, n),
                     f"local domain for {wid} must contain canonical RGS partitions")
            _require(r in base[wid],
                     f"local domain for {wid} contains non-locally-admissible partition")
            if r not in seen:
                seen.add(r)
                allowed.append(r)
        out[wid] = tuple(p for p in base[wid] if p in seen)
    return out


def _solver_caps(comp: Dict[str, Any]) -> None:
    _require(comp["n"] <= MAX_SOLVER_N,
             f"solver cap |X| <= {MAX_SOLVER_N} exceeded")
    _require(len(comp["wires"]) <= MAX_SOLVER_WIRES,
             f"solver cap wires <= {MAX_SOLVER_WIRES} exceeded")


def _relation_cost(comp: Dict[str, Any],
                   relations: Dict[str, Sequence[int]]) -> Dict[str, Any]:
    per_classes: Dict[str, int] = {}
    per_bits: Dict[str, int] = {}
    total_classes = 0
    total_bits = 0
    max_classes = 0
    for wid in comp["wire_order"]:
        k = class_count(relations[wid])
        per_classes[wid] = k
        per_bits[wid] = bit_ceiling(k)
        total_classes += k
        total_bits += per_bits[wid]
        if k > max_classes:
            max_classes = k
    return {
        "total_message_classes": total_classes,
        "total_bit_ceiling": total_bits,
        "max_wire_classes": max_classes,
        "wire_count": len(comp["wire_order"]),
        "per_wire_classes": per_classes,
        "per_wire_bits": per_bits,
    }


def _precompute_search(comp: Dict[str, Any],
                       domains: Dict[str, Tuple[Tuple[int, ...], ...]]) -> Dict[str, Any]:
    wire_order = comp["wire_order"]
    pos = {w: i for i, w in enumerate(wire_order)}
    gate_reqs: Dict[int, Tuple[Tuple[str, ...], None]] = {}
    # For each wire, if produced by a gate, check meet(inputs) refines output
    # when that wire is assigned.
    gate_at: Dict[int, Tuple[Tuple[str, ...], Tuple[int, ...], str]] = {}
    for i, wid in enumerate(wire_order):
        prod = comp["nodes"][comp["wire_producer"][wid]]
        if prod["kind"] == "gate":
            in_positions = tuple(pos[w] for w in prod["in"])
            _require(all(p < i for p in in_positions),
                     f"declared topological order violated at gate {prod['id']}")
            gate_at[i] = (prod["in"], in_positions, wid)
    sinks_at: Dict[int, List[Tuple[str, Tuple[str, ...], Tuple[int, ...], Tuple[int, ...]]]] = {
        i: [] for i in range(len(wire_order))
    }
    for nid in comp["topo_order"]:
        rec = comp["nodes"][nid]
        if rec["kind"] == "sink":
            in_positions = tuple(pos[w] for w in rec["in"])
            last = max(in_positions)
            sinks_at[last].append((nid, rec["in"], in_positions, rec["demand_rgs"]))
    return {
        "wire_order": wire_order,
        "pos": pos,
        "gate_at": gate_at,
        "sinks_at": sinks_at,
    }


def _search_relations(
    comp: Dict[str, Any],
    domains: Dict[str, Tuple[Tuple[int, ...], ...]],
    stop_on_first: bool = False,
    collect_all: bool = False,
    optimize: bool = False,
) -> Dict[str, Any]:
    """Exact backtracking over declared finite partition domains with pruning."""
    n = comp["n"]
    pre = _precompute_search(comp, domains)
    wire_order = pre["wire_order"]
    gate_at = pre["gate_at"]
    sinks_at = pre["sinks_at"]
    nw = len(wire_order)

    search_nodes = 0
    pruned_branches = 0
    complete_leaves = 0
    feasible_count = 0
    first_assignment: List[Tuple[int, ...]] | None = None
    best_key: Any = None
    best_assignment: List[Tuple[int, ...]] | None = None
    best_cost: Dict[str, Any] | None = None
    all_assignments: List[List[Tuple[int, ...]]] = []
    stopped_early = False
    assign: List[Tuple[int, ...]] = [()] * nw

    def relations_dict(ordered: List[Tuple[int, ...]]) -> Dict[str, Tuple[int, ...]]:
        return {wire_order[i]: ordered[i] for i in range(nw)}

    def check_gate_at(i: int, cand: Tuple[int, ...]) -> bool:
        req = gate_at.get(i)
        if req is None:
            return True
        _, in_positions, _ = req
        m = tuple(assign[p] for p in in_positions)
        return refines(meet_kernels(m, n), cand)

    def check_sinks_at(i: int) -> bool:
        for _, _, in_positions, demand_rgs in sinks_at.get(i, []):
            m = tuple(assign[p] for p in in_positions)
            if not refines(meet_kernels(m, n), demand_rgs):
                return False
        return True

    def dfs(i: int) -> bool:
        nonlocal search_nodes, pruned_branches, complete_leaves, feasible_count
        nonlocal first_assignment, best_key, best_assignment, best_cost
        nonlocal stopped_early
        if i == nw:
            complete_leaves += 1
            feasible_count += 1
            if first_assignment is None:
                first_assignment = list(assign)
            rels = relations_dict(assign)
            if collect_all:
                all_assignments.append(list(assign))
            if optimize:
                cost = _relation_cost(comp, rels)
                key = (
                    cost["total_message_classes"],
                    cost["total_bit_ceiling"],
                    cost["max_wire_classes"],
                    tuple(assign),
                )
                if best_key is None or key < best_key:
                    best_key = key
                    best_assignment = list(assign)
                    best_cost = cost
            if stop_on_first and first_assignment is not None:
                stopped_early = True
                return True
            return False

        for cand in domains[wire_order[i]]:
            search_nodes += 1
            if not check_gate_at(i, cand):
                pruned_branches += 1
                continue
            assign[i] = cand
            if not check_sinks_at(i):
                pruned_branches += 1
                continue
            if dfs(i + 1):
                return True
        return False

    if nw == 0:
        # Degenerate no-wire network: only the single empty assignment is checked.
        search_nodes += 1
        dfs(0)
    else:
        dfs(0)

    return {
        "search": {
            "wire_order": list(wire_order),
            "domain_sizes": {w: len(domains[w]) for w in wire_order},
            "domain_product_upper_bound": (
                1 if nw == 0 else _product_sizes([len(domains[w]) for w in wire_order])
            ),
            "search_nodes": search_nodes,
            "complete_leaves": complete_leaves,
            "pruned_branches": pruned_branches,
            "exhausted": not stopped_early,
            "solver_caps": {"max_n": MAX_SOLVER_N, "max_wires": MAX_SOLVER_WIRES,
                            "max_table_entries": MAX_TABLE_ENTRIES},
        },
        "feasible": feasible_count > 0,
        "feasible_count": feasible_count,
        "first_assignment": (None if first_assignment is None
                             else relations_dict(first_assignment)),
        "best_assignment": (None if best_assignment is None
                            else relations_dict(best_assignment)),
        "best_cost": best_cost,
        "all_assignments": [relations_dict(a) for a in all_assignments],
    }


def _product_sizes(sizes: Sequence[int]) -> int:
    out = 1
    for s in sizes:
        out *= int(s)
    return out


def local_minimum_bound(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Sum over wires of the minimum local class count (a valid lower bound)."""
    comp = compile_network(net) if comp is None else comp
    domains = resolve_local_domains(net, local_domains, comp)
    per_min_classes: Dict[str, int] = {}
    per_min_bits: Dict[str, int] = {}
    all_nonempty = True
    for wid in comp["wire_order"]:
        dom = domains[wid]
        if not dom:
            all_nonempty = False
            continue
        per_min_classes[wid] = min(class_count(r) for r in dom)
        per_min_bits[wid] = min(bit_ceiling(class_count(r)) for r in dom)
    return {
        "per_wire_min_classes": per_min_classes,
        "per_wire_min_bits": per_min_bits,
        "sum_min_classes": sum(per_min_classes.values()) if all_nonempty else None,
        "sum_min_bits": sum(per_min_bits.values()) if all_nonempty else None,
        "all_local_domains_nonempty": all_nonempty,
    }


def select_simultaneous(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
    realize: bool = True,
) -> Dict[str, Any]:
    """Problem P2: select one partition from each local set simultaneously.

    Returns a simultaneous selection with an operational witness when feasible,
    or an exhaustive finite-domain infeasibility certificate.  Every local
    domain being nonempty does not imply global feasibility (see broadcast).
    """
    comp = compile_network(net) if comp is None else comp
    _solver_caps(comp)
    domains = resolve_local_domains(net, local_domains, comp)
    local_sizes = {w: len(domains[w]) for w in comp["wire_order"]}
    res = _search_relations(comp, domains, stop_on_first=True, collect_all=False,
                            optimize=False)
    out: Dict[str, Any] = {
        "feasible": res["feasible"],
        "local_domain_sizes": local_sizes,
        "all_local_domains_nonempty": all(v > 0 for v in local_sizes.values()),
        "selection": res["first_assignment"],
        "search": res["search"],
    }
    if res["feasible"]:
        selection = res["first_assignment"]
        out["infeasibility_certificate"] = None
        if realize:
            witness = build_operational_witness(net, selection, comp=comp)
            ver = verify_operational_realization(net, witness, comp=comp)
            _require(ver["ok"], f"internal witness verification failed: {ver['errors'][:3]}")
            out["realization"] = realization_to_json(witness)
            out["operational_verification"] = {
                "ok": ver["ok"],
                "error_count": ver["error_count"],
                "checks": ver["checks"],
            }
            out["roundtrip_relations_match"] = (
                relation_assignment_from_realization(net, witness, comp=comp) == selection
            )
        else:
            out["realization"] = None
            out["operational_verification"] = None
            out["roundtrip_relations_match"] = None
    else:
        out["selection"] = None
        out["realization"] = None
        out["operational_verification"] = None
        out["roundtrip_relations_match"] = None
        out["infeasibility_certificate"] = {
            "kind": "exhaustive_finite_local_domains",
            "exhausted": True,
            "wire_order": list(comp["wire_order"]),
            "local_domain_sizes": local_sizes,
            "domain_product_upper_bound": res["search"]["domain_product_upper_bound"],
            "search_nodes": res["search"]["search_nodes"],
            "pruned_branches": res["search"]["pruned_branches"],
            "statement": (
                "Every simultaneous selection from the declared nonempty local "
                "admissible sets was checked by exact backtracking; none satisfies "
                "all source/gate/sink/capacity constraints."
            ),
        }
    return out


def attain_global_minimum(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
    verify: bool = True,
) -> Dict[str, Any]:
    """Problem P3: attain the global minimum declared cost over simultaneous selections."""
    comp = compile_network(net) if comp is None else comp
    _solver_caps(comp)
    domains = resolve_local_domains(net, local_domains, comp)
    local_sizes = {w: len(domains[w]) for w in comp["wire_order"]}
    res = _search_relations(comp, domains, stop_on_first=False, collect_all=False,
                            optimize=True)
    bound = local_minimum_bound(net, local_domains, comp=comp)
    out: Dict[str, Any] = {
        "feasible": res["feasible"],
        "feasible_count": res["feasible_count"],
        "local_domain_sizes": local_sizes,
        "all_local_domains_nonempty": all(v > 0 for v in local_sizes.values()),
        "search": res["search"],
        "local_minimum_bound": bound,
        "min_cost": res["best_cost"],
        "best_relations": res["best_assignment"],
        "bound_attained": None,
        "organization_gap_classes": None,
        "realization": None,
        "verification": None,
        "roundtrip_relations_match": None,
        "infeasibility_certificate": None,
    }
    if res["feasible"]:
        best = res["best_assignment"]
        min_classes = res["best_cost"]["total_message_classes"]
        if bound["sum_min_classes"] is not None:
            out["bound_attained"] = min_classes == bound["sum_min_classes"]
            out["organization_gap_classes"] = min_classes - bound["sum_min_classes"]
        if verify:
            witness = build_operational_witness(net, best, comp=comp)
            ver = verify_operational_realization(net, witness, comp=comp)
            _require(ver["ok"], f"internal witness verification failed: {ver['errors'][:3]}")
            out["realization"] = realization_to_json(witness)
            out["verification"] = {
                "ok": ver["ok"],
                "error_count": ver["error_count"],
                "errors": ver["errors"][:5],
                "checks": ver["checks"],
                "wire_image_sizes": ver["wire_image_sizes"],
                "wire_capacities": ver["wire_capacities"],
                "wire_effective_capacities": ver["wire_effective_capacities"],
            }
            out["roundtrip_relations_match"] = (
                relation_assignment_from_realization(net, witness, comp=comp) == best
            )
    else:
        out["infeasibility_certificate"] = {
            "kind": "exhaustive_finite_domains",
            "exhausted": True,
            "wire_order": list(comp["wire_order"]),
            "local_domain_sizes": local_sizes,
            "domain_product_upper_bound": res["search"]["domain_product_upper_bound"],
            "search_nodes": res["search"]["search_nodes"],
            "pruned_branches": res["search"]["pruned_branches"],
            "statement": (
                "Every simultaneous partition assignment in the declared finite "
                "product of local admissible domains was checked; none satisfies "
                "all source/gate/sink/capacity constraints within the declared caps."
            ),
        }
    return out


def solve_network(
    net: Dict[str, Any],
    verify: bool = True,
) -> Dict[str, Any]:
    """Exact bounded solver entrypoint: minimum-cost realization or certificate."""
    return attain_global_minimum(net, local_domains=None, comp=None, verify=verify)


def enumerate_feasible_relations(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Enumerate all feasible simultaneous relation assignments (declared caps)."""
    comp = compile_network(net) if comp is None else comp
    _solver_caps(comp)
    domains = resolve_local_domains(net, local_domains, comp)
    res = _search_relations(comp, domains, stop_on_first=False, collect_all=True,
                            optimize=False)
    return {
        "feasible_count": res["feasible_count"],
        "relations": res["all_assignments"],
        "search": res["search"],
    }


def brute_force_relations(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Independent raw product enumeration (no pruning) for solver cross-checks."""
    comp = compile_network(net) if comp is None else comp
    _solver_caps(comp)
    domains = resolve_local_domains(net, local_domains, comp)
    order = comp["wire_order"]
    lists = [domains[w] for w in order]
    feasible_count = 0
    best_key = None
    best_relations = None
    product_size = 0
    if not order:
        combos: Iterable[Tuple[Tuple[int, ...], ...]] = [()]
    else:
        combos = product(*lists)
    for combo in combos:
        product_size += 1
        rels = {order[i]: combo[i] for i in range(len(order))}
        report = verify_relation_assignment(net, rels, comp=comp, check_codebook=True)
        if report["ok"]:
            feasible_count += 1
            cost = _relation_cost(comp, rels)
            key = (
                cost["total_message_classes"],
                cost["total_bit_ceiling"],
                cost["max_wire_classes"],
                tuple(combo),
            )
            if best_key is None or key < best_key:
                best_key = key
                best_relations = rels
    return {
        "feasible": feasible_count > 0,
        "feasible_count": feasible_count,
        "product_size": product_size,
        "best_relations": best_relations,
        "min_classes": (None if best_key is None else best_key[0]),
    }


def coordinatewise_local_minima(
    net: Dict[str, Any],
    local_domains: Dict[str, Sequence[Sequence[int]]] | None = None,
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Feasible assignments with no strictly cost-improving single-wire change."""
    comp = compile_network(net) if comp is None else comp
    _solver_caps(comp)
    domains = resolve_local_domains(net, local_domains, comp)
    enum = enumerate_feasible_relations(net, local_domains, comp=comp)
    order = comp["wire_order"]
    minima: List[Dict[str, Any]] = []
    global_best: int | None = None
    for rels in enum["relations"]:
        cost = _relation_cost(comp, rels)
        if global_best is None or cost["total_message_classes"] < global_best:
            global_best = cost["total_message_classes"]
        is_local = True
        for wid in order:
            cur_k = class_count(rels[wid])
            for cand in domains[wid]:
                if class_count(cand) >= cur_k:
                    continue
                trial = dict(rels)
                trial[wid] = cand
                if verify_relation_assignment(net, trial, comp=comp,
                                              check_codebook=True)["ok"]:
                    is_local = False
                    break
            if not is_local:
                break
        if is_local:
            minima.append({
                "relations": {w: list(rels[w]) for w in order},
                "classes": cost["total_message_classes"],
                "cost": cost,
            })
    minima.sort(key=lambda item: (item["classes"],
                                  tuple(tuple(item["relations"][w]) for w in order)))
    non_global = sum(1 for item in minima
                     if global_best is not None and item["classes"] > global_best)
    return {
        "feasible": enum["feasible_count"] > 0,
        "feasible_count": enum["feasible_count"],
        "global_min_classes": global_best,
        "local_minima_count": len(minima),
        "non_global_local_minima_count": non_global,
        "local_minima": minima,
    }


def unary_restricted_relation_report(
    net: Dict[str, Any],
    relations: Dict[str, Sequence[int]],
    comp: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Check the arity-at-most-1 restricted local-gate class on relation assignment.

    Source and gate nodes must each compute their output from at most one input
    coordinate.  Sink decoders remain unrestricted boundary decoders.
    """
    comp = compile_network(net) if comp is None else comp
    n = comp["n"]
    checks: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    for nid in comp["topo_order"]:
        rec = comp["nodes"][nid]
        if rec["kind"] == "sink":
            continue
        out_r = tuple(relations[rec["out"]])
        if rec["kind"] == "source":
            in_kernels = tuple(comp["observations"][o]["kernel_rgs"]
                               for o in rec["observations"])
            labels = list(rec["observations"])
        else:
            in_kernels = tuple(tuple(relations[w]) for w in rec["in"])
            labels = list(rec["in"])
        witness = None
        if not in_kernels:
            ok = refines(universal_rgs(n), out_r)
        else:
            ok = False
            for i, r in enumerate(in_kernels):
                if refines(r, out_r):
                    ok = True
                    witness = labels[i]
                    break
        entry = {"node": nid, "kind": rec["kind"], "ok": ok,
                 "witness_input": witness}
        checks.append(entry)
        if not ok:
            violations.append({"node": nid, "kind": rec["kind"],
                               "detail": "no single input coordinate refines output kernel"})
    return {"ok": len(violations) == 0, "checks": checks, "violations": violations}


# ---------------------------------------------------------------------------
# Declared templates used by sections and tests
# ---------------------------------------------------------------------------


def template_direct(
    n: int,
    demand_values: Sequence[int],
    demand_alphabet: Sequence[int],
    capacity: int,
    wire_alphabet: Sequence[int] | None = None,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """Single source observation -> one wire -> one sink demand."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    wire_alpha = list(range(n)) if wire_alphabet is None else list(wire_alphabet)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [{"id": "w0", "alphabet": wire_alpha, "capacity": capacity}],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "t0", "kind": "sink", "in": ["w0"],
             "demand_alphabet": list(demand_alphabet), "demand": list(demand_values)},
        ],
        "topo_order": ["s0", "t0"],
    }


def template_broadcast(
    n: int,
    demand1: Sequence[int],
    demand1_alphabet: Sequence[int],
    demand2: Sequence[int],
    demand2_alphabet: Sequence[int],
    capacity: int,
    wire_alphabet: Sequence[int] | None = None,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """One source observation -> one wire with free fanout -> two sinks."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    wire_alpha = list(range(n)) if wire_alphabet is None else list(wire_alphabet)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [{"id": "w0", "alphabet": wire_alpha, "capacity": capacity}],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "t1", "kind": "sink", "in": ["w0"],
             "demand_alphabet": list(demand1_alphabet), "demand": list(demand1)},
            {"id": "t2", "kind": "sink", "in": ["w0"],
             "demand_alphabet": list(demand2_alphabet), "demand": list(demand2)},
        ],
        "topo_order": ["s0", "t1", "t2"],
    }


def template_fanout_separate(
    n: int,
    demand1: Sequence[int],
    demand1_alphabet: Sequence[int],
    demand2: Sequence[int],
    demand2_alphabet: Sequence[int],
    capacity: int,
    wire_alphabet: Sequence[int] | None = None,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """Two separately charged source wires -> one sink demand each."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    wire_alpha = list(range(n)) if wire_alphabet is None else list(wire_alphabet)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [
            {"id": "w0", "alphabet": wire_alpha, "capacity": capacity},
            {"id": "w1", "alphabet": wire_alpha, "capacity": capacity},
        ],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "s1", "kind": "source", "observations": ["obs"], "out": "w1"},
            {"id": "t1", "kind": "sink", "in": ["w0"],
             "demand_alphabet": list(demand1_alphabet), "demand": list(demand1)},
            {"id": "t2", "kind": "sink", "in": ["w1"],
             "demand_alphabet": list(demand2_alphabet), "demand": list(demand2)},
        ],
        "topo_order": ["s0", "s1", "t1", "t2"],
    }


def template_two_source_sink(
    n: int,
    demand_values: Sequence[int],
    demand_alphabet: Sequence[int],
    capacity1: int,
    capacity2: int,
    wire_alphabet1: Sequence[int] | None = None,
    wire_alphabet2: Sequence[int] | None = None,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """Two source wires (free observation reuse) -> one sink demand."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    wa1 = list(range(n)) if wire_alphabet1 is None else list(wire_alphabet1)
    wa2 = list(range(n)) if wire_alphabet2 is None else list(wire_alphabet2)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [
            {"id": "w0", "alphabet": wa1, "capacity": capacity1},
            {"id": "w1", "alphabet": wa2, "capacity": capacity2},
        ],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "s1", "kind": "source", "observations": ["obs"], "out": "w1"},
            {"id": "t0", "kind": "sink", "in": ["w0", "w1"],
             "demand_alphabet": list(demand_alphabet), "demand": list(demand_values)},
        ],
        "topo_order": ["s0", "s1", "t0"],
    }


def template_three_wire_sink(
    n: int,
    demand_values: Sequence[int],
    demand_alphabet: Sequence[int],
    capacity: int,
    wire_alphabet: Sequence[int] | None = None,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """Three source wires (shared observation) -> one sink demand (free fanout)."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    wa = list(range(n)) if wire_alphabet is None else list(wire_alphabet)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [
            {"id": "w0", "alphabet": wa, "capacity": capacity},
            {"id": "w1", "alphabet": wa, "capacity": capacity},
            {"id": "w2", "alphabet": wa, "capacity": capacity},
        ],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "s1", "kind": "source", "observations": ["obs"], "out": "w1"},
            {"id": "s2", "kind": "source", "observations": ["obs"], "out": "w2"},
            {"id": "t0", "kind": "sink", "in": ["w0", "w1", "w2"],
             "demand_alphabet": list(demand_alphabet), "demand": list(demand_values)},
        ],
        "topo_order": ["s0", "s1", "s2", "t0"],
    }


def template_gate_chain(
    n: int,
    demand_values: Sequence[int],
    demand_alphabet: Sequence[int],
    wire_alphabet0: Sequence[int],
    wire_alphabet1: Sequence[int],
    wire_alphabet2: Sequence[int],
    capacity0: int,
    capacity1: int,
    capacity2: int,
    observation_values: Sequence[int] | None = None,
    observation_alphabet: Sequence[int] | None = None,
) -> Dict[str, Any]:
    """Two source wires -> one internal gate -> one sink demand."""
    obs_vals = list(range(n)) if observation_values is None else list(observation_values)
    obs_alpha = list(range(n)) if observation_alphabet is None else list(observation_alphabet)
    return {
        "n": n,
        "observations": [{"id": "obs", "alphabet": obs_alpha, "values": obs_vals}],
        "wires": [
            {"id": "w0", "alphabet": list(wire_alphabet0), "capacity": capacity0},
            {"id": "w1", "alphabet": list(wire_alphabet1), "capacity": capacity1},
            {"id": "w2", "alphabet": list(wire_alphabet2), "capacity": capacity2},
        ],
        "nodes": [
            {"id": "s0", "kind": "source", "observations": ["obs"], "out": "w0"},
            {"id": "s1", "kind": "source", "observations": ["obs"], "out": "w1"},
            {"id": "g0", "kind": "gate", "in": ["w0", "w1"], "out": "w2"},
            {"id": "t0", "kind": "sink", "in": ["w2"],
             "demand_alphabet": list(demand_alphabet), "demand": list(demand_values)},
        ],
        "topo_order": ["s0", "s1", "g0", "t0"],
    }


def template_fixed_codebook_counterexample() -> Dict[str, Any]:
    """Declared cap=3 but fixed wire codebook of size 2 on a 3-class demand."""
    return template_direct(
        n=3,
        demand_values=[0, 1, 2],
        demand_alphabet=[0, 1, 2],
        capacity=3,
        wire_alphabet=[0, 1],
        observation_values=[0, 1, 2],
        observation_alphabet=[0, 1, 2],
    )


def template_broadcast_capacity_counterexample(capacity: int = 2) -> Dict[str, Any]:
    """n=3 broadcast: two 2-class demands with discrete meet; shared cap."""
    return template_broadcast(
        n=3,
        demand1=[0, 1, 1],
        demand1_alphabet=[0, 1],
        demand2=[0, 0, 1],
        demand2_alphabet=[0, 1],
        capacity=capacity,
        wire_alphabet=[0, 1, 2],
        observation_values=[0, 1, 2],
        observation_alphabet=[0, 1, 2],
    )


def template_restricted_gate_network() -> Dict[str, Any]:
    """n=4 gate network forcing crossing binary inputs and a 4-class output."""
    return template_gate_chain(
        n=4,
        demand_values=[0, 1, 2, 3],
        demand_alphabet=[0, 1, 2, 3],
        wire_alphabet0=[0, 1], wire_alphabet1=[0, 1], wire_alphabet2=[0, 1, 2, 3],
        capacity0=2, capacity1=2, capacity2=4,
        observation_values=[0, 1, 2, 3],
        observation_alphabet=[0, 1, 2, 3],
    )


def template_inaccessible_network() -> Dict[str, Any]:
    """n=3 gate network with an inaccessible input tuple at its internal gate."""
    return template_gate_chain(
        n=3,
        demand_values=[0, 1, 1],
        demand_alphabet=[0, 1],
        wire_alphabet0=[0, 1], wire_alphabet1=[0, 1], wire_alphabet2=[0, 1],
        capacity0=2, capacity1=2, capacity2=2,
        observation_values=[0, 1, 2],
        observation_alphabet=[0, 1, 2],
    )
